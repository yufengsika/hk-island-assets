"""Horizontal building sections in metres. Report outer envelope, never infer net areas from the bounding box."""
from buildings import *
from landscape import DEM
def inspect():
    forms={}
    for k,r in lookup().items():
        name=r.get('key') or k
        if name not in ('F1','F2','FM','E1','E2','E3','3432516118','3432516207'):continue
        v,f,m=read3d(k)
        if name[0]=='F' or name=='3432516207':v=toaxis(v)
        zs={'F1':[37.36,42.1,85.64,133.1], 'F2':[8.24,15.239,24.521,36.022,46.401,83.21,127.12,195.026,324.51,378.446], 'FM':[7.45,10.15,12.35,16.89,19.8,22.69,26.18,32.81], '3432516207':[7.45,12.35,16.89,19.8,22.69,26.18,32.81],'3432516118':[6.15,9.99,11.29,12.25,13.5,14.7,16.4,17.5,18.26,19.81,21.21,22.91,24.7]}.get(name,[11.4,13.86,16.141,18.12,20.31,23.43,25.711,88.76,124.213])
        forms[name]={}
        for z in zs:
            lines=np.array(list(slices(v,f,z)))
            if not len(lines):continue
            net=S.union_all(S.linestrings(np.round(lines,3)))
            polys=[g for g in parts(S.polygonize(S.get_parts(net))) if g.area>2]
            shape=S.union_all(polys)
            hull=S.MultiPoint(lines.reshape(-1,2)).convex_hull
            if shape.is_empty:shape=hull
            forms[name][str(z)]={'area':round(shape.area,3),'hull':round(hull.area,3),'loops':len(polys),'geometry':S.to_geojson(shape.simplify(.045))}
            rings=[]
            for poly in sorted(parts(shape),key=lambda g:-g.area)[:2]:
                if poly.area<9:continue
                rings.append(np.round(np.array(poly.simplify(.84).exterior.coords)[:-1],2).tolist()[:58])
            print('SECTION',name,z,round(shape.area,3),round(hull.area,3),len(polys),json.dumps(rings,separators=(',',':')),flush=True)
    (QA/'sections_v1.0.json').write_text(json.dumps(forms,separators=(',',':')))
    d,X,Y=DEM()
    q=[(-624.825,-167.035),(-612.3,-184.7),(-595.638,-158.634),(-600.703,-191.854),(-578.1,-168.1),(-616.41,-174.08),(-591.36,-158.51)]
    q.extend([(x,y) for x in range(-870,171,55) for y in (-450,-300,-230,-190,-150,-110,-70,-25,10,80)])
    from scipy.ndimage import map_coordinates
    x,y=np.array(q).T
    h=map_coordinates(d,((Y-y)/5,(x-X)/5),order=1,mode='nearest')
    print('SLOPE',json.dumps(np.column_stack((q,h,grd(q))).round(2).tolist(),separators=(',',':')),flush=True)
if __name__=='__main__':inspect()
