"""Install known tower parts before generic envelopes, so no parcel is counted twice."""
from pathlib import Path
from survey import Source,old,buildings
import numpy as np
from district import volume,rim
import east_towers
import geometry_atlas
import garden_road
def retrofit(s,g):
    rows=old.read('build')
    by_id={r[2]:r for r in g['sites']}
    registered=[]
    from archive import Archive
    atlas=Archive()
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
    details=[]
    used={i[0] for i in registered}
    # A podium and a tower can share a ten-digit prefix. Keep the full CSUID of
    # every unmodelled podium, and use its own skirt instead of the tower's plan.
    s.podium_register={}
    seats={row[2][:10]:row for row in g['sites'] if row[1]=='Po' and not row[0]
           and row[2] not in atlas.index and row[2][:10] not in g['measured']}
    for b in rows:
        uid=b['id']
        if uid=='3458318302T20090317' or uid not in atlas.index or uid in used:continue
        v,f,e=atlas.load(b,None)
        tags,idx=geometry_atlas.labels(b,v,f,geometry_atlas.choose(b,buildings.mat(b)))
        token='MEASURED.'+e['sheet']+'.'+uid
        w=Source(s,token)
        w.put(b['name'] or 'Survey','GLTF0',v,f,tags,idx)
        # Keep the lidar profile in place. Close the gap to a sloped DTM independently.
        entry=by_id[uid]
        lo=e['min'][2]
        pad=seats.get(uid[:10])
        if pad and entry[1]=='To' and abs(pad[5]-entry[4])<.15 and lo>pad[4]+.8:
            code='BASES.'+e['sheet']+'.'+pad[2]
            z=min(pad[5],lo)-.008
            start=max(pad[4],min(z-1.5,pad[9]))
            rows0=max(1,round((z-start)/4.7))
            s.group(code)
            for p in pad[8]:
                volume(s,p,min(pad[9],pad[4])-.23,z,'city_smoke','city_roofs')
                rim(s,p[0][0],min(pad[9],pad[4])-.22,start+.29,'city_plinth',.038)
                for i in range(rows0):
                    head=start+(z-start)*(i+1)/rows0
                    rim(s,p[0][0],head-.68,head-.12,'city_granite',.087)
                    rim(s,p[0][0],head-.12,head,'city_alum',.141)
            if lo>z+.018:
                for p in entry[8]:volume(s,p,z+.001,lo-.004,'city_plinth')
            s.podium_register[pad[2]]=code
            print('PODIUM',uid,pad[2],len(pad[8]),z,lo,flush=True)
        elif lo>entry[9]+.24:
            s.group('BASES.'+e['sheet']+'.'+uid)
            for p in entry[8]:volume(s,p,entry[9]-.4,lo,'city_plinth')
        details.append((uid,token,int(len(f))))
    print('ATLAS DISTRICT',len(details),'modelled parts',sum(t[2] for t in details),'triangles',flush=True)
    g['measured']=list(g['measured'])+[k[0][:10] for k in details]
    s.context_register=details
    assert {'BOC','Henderson','CKC2'}<={x[1] for x in registered}
    g['measured']=list(g['measured'])+[item[0][:10] for item in registered]
    s.reintegrated=registered
    s.camera('06.Chater_Garden',(153.38,-471.1,13.5),(260.91,-593.10,91.5),20.5)
