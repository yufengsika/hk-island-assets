from pathlib import Path
import struct,json
def section(src,dest,key):
    b=Path(src).read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n])
    i=next(j for j,k in enumerate(d['nodes']) if k.get('name')==key)
    d["scene"]=0;d["scenes"]=[{"name":key,"nodes":[i]}]
    # Keep only the selected sub-tree. Repack its accessor views without changing values.
    ids=set()
    def collect(j):
        ids.add(j)
        for k in d['nodes'][j].get('children',[]):collect(k)
    collect(i)
    def group(sets,table):
        indices=sorted(sets);data=d[table];d[table]=[data[j] for j in indices]
        return {j:k for k,j in enumerate(indices)}
    nodes=group(ids,'nodes');d['scenes'][0]['nodes']=[nodes[i]]
    meshes=group({x['mesh'] for x in d['nodes'] if 'mesh'in x},'meshes')
    acc=set();mats=set();ref=[]
    for o in d['nodes']:
        if 'children'in o:o['children']=[nodes[k]for k in o['children']]
        if 'mesh'in o:o['mesh']=meshes[o['mesh']]
        for k in o.get('extensions',{}).values():
            if 'attributes'in k:ref.append(k['attributes'])
    for m in d['meshes']:
        for prim in m['primitives']:
            ref.append(prim['attributes'])
            acc.add(prim['indices']);mats.add(prim['material'])
    for arr in ref:acc.update(arr.values())
    ma=group(mats,'materials')
    al=group(acc,'accessors')
    for m in d['meshes']:
        for prim in m['primitives']:
            prim['indices']=al[prim['indices']];prim['material']=ma[prim['material']]
    for arr in ref:
        for k,v in arr.items():arr[k]=al[v]
    vlist={a['bufferView'] for a in d['accessors']}
    for k in d.get('images',[]):vlist.add(k['bufferView'])
    vw=group(vlist,'bufferViews')
    for a in d['accessors']+d.get('images',[]):a['bufferView']=vw[a['bufferView']]
    raw=b[28+n:];data=bytearray()
    for vv in d['bufferViews']:
        off=vv.get('byteOffset',0);vv['byteOffset']=len(data)
        data.extend(raw[off:off+vv['byteLength']]);data.extend(b'\x00'*(-len(data)%4))
    d['buffers']=[{'byteLength':len(data)}]
    header=json.dumps(d,separators=(',',':')).encode();header+=b' '*(-len(header)%4)
    final=struct.pack('<4sIIII',b'glTF',2,28+len(header)+len(data),len(header),0x4e4f534a)+header+struct.pack('<II',len(data),0x004e4942)+data
    assert not dest.exists()
    dest.write_bytes(final)
    print(dest,len(final))
if __name__=='__main__':
    o=Path('gallery')
    section('traffic/Traffic.glb',o/'Bus.glb','TR_Bus12M')
    section('marine/Marine_web.glb',o/'Ferry.glb','Tideway_Ferry')
