"""Install known tower parts before generic envelopes, so no parcel is counted twice."""
from pathlib import Path
from survey import Source,old,buildings
import numpy as np
from district import volume
import east_towers
import geometry_atlas
import garden_road
def retrofit(s,g):
    rows=old.read('build')
    by_id={r[2]:r for r in g['sites']}
    registered=[]
    atlas=geometry_atlas.Register(rows)
    for b in rows:
        id=b['id'];stem=id[:10]
        if id not in by_id:continue
        r=by_id[id]
        key='BOC' if stem in garden_road.IDS else 'Henderson' if stem==east_towers.H else 'CKC2' if stem==east_towers.CK else 'IFC1base' if id=='3421916245P20060312' else ''
        if not key:continue
        parcel=buildings.gpoly(b)
        cx,cy=parcel.centroid.coords[0]
        meta=dict(csuid=id,bottom=b['b'],top=b['h'],key=b['key'])
        dest=Source(s,'LANDMARK.'+key)
        if stem in east_towers.IDS:
            nf=east_towers.furnish_east(dest,b,parcel,cx,cy,meta)
            assert nf>1000,(key,id,b['h'],cx,cy)
            if key=='Henderson' and r[9]<r[4]:
                s.group('LANDMARK.Henderson.Plinthed_court')
                for p in r[8]:volume(s,p,r[9]-.21,r[4]-.004,'city_roof')
        else:
            ok=atlas.match(dest,dest,b,parcel,cx,cy,meta,buildings.mat(b))
            if not ok:
                if key=='BOC':raise ValueError('Required GLTF0 tower unavailable '+id)
                continue
        print('RESTORED',key,id,dest.nf,round(cx,1),round(cy,1),flush=True)
        registered.append((id,key,dest.nf))
    for z in atlas.zip.values():z.close()
    assert {'BOC','Henderson','CKC2'}<={x[1] for x in registered}
    g['measured']=list(g['measured'])+[item[0][:10] for item in registered]
    s.reintegrated=registered
    s.camera('06.Chater_Garden',(153.38,-471.1,13.5),(260.91,-593.10,91.5),20.5)
