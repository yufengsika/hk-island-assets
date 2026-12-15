"""Test the exported glTF node graph, controls and actual inventory bounds."""
from pathlib import Path
import json,numpy as np
from vendor_points import point_table,check_table,ITEMS
from pack_glb import read

def summary(file,j):
    meshes=j['meshes']
    faces=[sum(j['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in meshes]
    return dict(bytes=file.stat().st_size,nodes=len(j['nodes']),meshes=len(meshes),materials=len(j['materials']),
        unique_triangles=sum(faces),instance_triangles=sum(faces[n['mesh']] for n in j['nodes'] if 'mesh' in n),
        root_nodes=[j['nodes'][i]['name'] for i in j['scenes'][0]['nodes']])

def verify(folder):
    folder=Path(folder)
    pts=json.loads((folder/'vending_points.json').read_text(encoding='utf-8'))
    check_table(pts)
    assert pts==point_table()
    file=folder/pts['asset'];j,body=read(file)
    report={file.name:summary(file,j)}
    nodes=j['nodes'];index={n['name']:i for i,n in enumerate(nodes)}
    assert len(index)==len(nodes)
    assert report[file.name]['root_nodes']==['Vending']
    parents={child:idx for idx,n in enumerate(nodes) for child in n.get('children',[])}
    def anchored(record,point):
        i=index[record['node']]
        assert parents.get(i,-1)==index[record['parent']],record
        p=np.zeros(3)
        while i>=0:
            node=nodes[i]
            assert 'matrix' not in node,node
            p+=np.array(node.get('translation',[0.,0.,0.]))
            i=parents.get(i,-1)
            if i>=0:
                assert np.allclose(nodes[i].get('rotation',[0.,0.,0.,1.]),[0.,0.,0.,1.])
        actual=[p[0],-p[2],p[1]]
        np.testing.assert_allclose(actual,point,atol=1.e-5,err_msg=record['node'])
    for k in ('flap','service_door'):anchored(pts[k],pts[k]['pivot'])
    for k in ('screen','digits','reader','coin','refund','coin_return'):
        anchored(pts[k],pts[k]['center'])
    for entry in pts['display_inventory']:anchored(entry,entry['origin'])
    for product in pts['products']:
        anchored(product['button'],product['button']['center'])
        anchored(product['dispense'],product['dispense']['stored'])
        name=product['standalone'];f=folder/name
        solo,_=read(f);report[name]=summary(f,solo)
        assert report[name]['root_nodes']==[product['root']],name
        idx=solo['scenes'][0]['nodes'][0];ob=solo['nodes'][idx]
        assert np.allclose(ob.get('translation',[0.,0.,0.]),[0.,0.,0.])
        assert ob['extras']['sku']==product['id']
        mesh=solo['meshes'][ob['mesh']]
        positions=[solo['accessors'][p['attributes']['POSITION']] for p in mesh['primitives']]
        low=np.min([q['min'] for q in positions],axis=0)
        high=np.max([q['max'] for q in positions],axis=0)
        assert abs(low[1])<.0006 and abs(high[1]-ITEMS[product['id']]['h'])<.0006,(name,low,high)
        assert max(abs(low[0]),abs(low[2]),abs(high[0]),abs(high[2]))<.035
        roots={nodes[index[x['node']]]['mesh'] for x in pts['display_inventory'] if x['id']==product['id']}
        assert roots=={nodes[index[product['root']]]['mesh']}
    return report

if __name__=='__main__':
    print(json.dumps(verify(Path(__file__).resolve().parent),indent=2))

