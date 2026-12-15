"""The outer city is for geographic context. All tower elevations remain in metres."""
import numpy as np
import gzip, json
from scipy.interpolate import RegularGridInterpolator
from district import volume
from scenery import TERRAIN, CITY, X0,X1,Y0,Y1
def build(s,g):
    m=np.load(TERRAIN)
    x,y,z=m['x'],m['y'],m['z']
    # Ocean pixels are encoded as elevation zero. Submerge their support terrain
    # beneath the continuous harbour shader rather than leaving two coincident surfaces.
    z=np.where(z<=.42,np.minimum(z,-.55),z)
    pts=np.column_stack([q.ravel() for q in (*np.meshgrid(x,y),z)])
    u,v=np.meshgrid(np.arange(len(x)-1),np.arange(len(y)-1))
    reject=(x[u]>=X0)&(x[u+1]<=X1)&(y[v]>=Y0)&(y[v+1]<=Y1)
    a=(u+v*len(x))[~reject]
    faces=np.vstack((np.column_stack((a,a+1,a+len(x)+1)),np.column_stack((a,a+len(x)+1,a+len(x)))))
    faces=faces[(pts[faces,2].max(axis=1)>-.08)]
    for name,c,r in [('moss','425f4e',.94),('wall','66675d',.79),('granite','597068',.83),
                     ('shore','888a7f',.82),('summit','5a755a',.92),('low','465e47',.96)]:
        s.mat('outer_'+name,c,rough=r)
    s.group('MAP.03.Horizon.Terrarium')
    used,ix=np.unique(faces.ravel(),return_inverse=True)
    s.mesh(pts[used].tolist(),ix.ravel().tolist(),'outer_moss')
    # Quay grade at the edge of the inner marine chart, never a second water plane under Central.
    s.group('MAP.03.Horizon.Sea')
    for x0,y0,x1,y1 in [(-42000,-42000,X0,42000),(X1,-42000,42000,42000),
                         (X0,-42000,X1,Y0),(X0,Y1,X1,42000)]:
        s.face([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],'city_sea')
    s.group('MAP.03.Horizon.Seams')
    # Close land-edge T joints with a narrow terrain skirt. Keep ocean gaps open.
    for chain in g['edges']:
        for a,b in zip(chain,chain[1:]):
            if (a[0]==b[0] and a[0] in (X0,X1)) or (a[1]==b[1] and a[1] in (Y0,Y1)):
                s.face([a,b,(*b[:2],-4),(*a[:2],-4)],'outer_wall')
    elev=RegularGridInterpolator((y,x),z,method='linear',bounds_error=False,fill_value=0.)
    with gzip.open(CITY,'rt') as raw:d=json.load(raw)
    roof=['city_roof','city_roofs','city_warmroof','city_tin']
    skin=['city_housing','city_town','city_cement','city_sand','city_pinstripe','city_plinth','city_cement','city_town']
    glass=['city_cool','city_smoke','city_glacier','city_flint','city_pinstripe']
    samples=[(sum(y for x,y in r[3])/len(r[3]),sum(x for x,y in r[3])/len(r[3])) for r in d['records']]
    grades=elev(samples);n=0
    for j,(uid,b,h,xy,f) in enumerate(d['records']):
        y0,x0=samples[j];k=sum((i+1)*ord(q) for i,q in enumerate(uid))
        if h<=grades[j]+.1:continue
        group='MAP.04.Distance.%02d_%02d'%(int((x0+14000)//1350),int((y0+14000)//1350))
        s.group(group)
        body=glass[k%len(glass)] if h-b>116 and k%5<2 else skin[k%len(skin)]
        volume(s,([xy],f),max(-1.,min(float(grades[j])-4.,b)),h,body,roof[k%4]);n+=1
    s.outer_count=n
    s.terrain_credits=dict(samples=len(pts),triangles=len(faces),outer_parts=n,dataset=d['source'],revision=d['revision'],tiles=len(json.loads(str(m['tiles']))))
    print('OUTER',s.terrain_credits,flush=True)
