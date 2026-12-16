"""Prepare indexed, metric city plates from project source sheets. Build stage only."""
from pathlib import Path
import shapely as S, numpy as np, math, collections,json,gzip,base64
from scipy.ndimage import gaussian_filter
GEO=Path(__file__).resolve().parents[2]/'Central'/'city'/'geo'
def read_map(name):
    with gzip.open(GEO/(name+'.json.gz'),'rt') as f:return json.load(f)
src=dict(coast=[r[1] for r in read_map('coast')],anchors=read_map('anchors'),roads=[])
for segment in read_map('routes'):
    tt=segment.get('tag',{})
    kind=tt.get('highway')
    if kind in [None,'path','steps','pedestrian','service','footway']:continue
    if not any(-3420<x<3760 and -2130<y<3500 for x,y in segment['p']):continue
    try:lanes=int(tt.get('lanes',0))
    except (ValueError,TypeError):lanes=0
    src['roads'].append((kind,lanes,tt.get('bridge'),tt.get('tunnel'),segment['p']))
db=read_map('build')
for r in db:
    if r['name'] in ['終審法院','滙豐總行大廈','環球貿易廣場','中銀大廈']:
        print('Outline',r['name'],r['b'],r['h'],[(round(x,2),round(y,2)) for x,y in r['p'][0][0]],flush=True)
extent=S.box(-3420,-2130,3760,3500)
isles=[S.Polygon(p[0],p[1:]).buffer(0).intersection(extent) for p in src['coast']]
land=S.union_all(isles)
hole=S.box(-16,-499,82,-360)
def parts(poly):
    if poly.is_empty:return
    if poly.geom_type=='Polygon':
        if poly.area>.10:yield poly
    elif hasattr(poly,'geoms'):
        for p in poly.geoms:yield from parts(p)
def make_poly(g):
    return S.union_all([S.Polygon(a[0],a[1:]).buffer(0) for a in g])
def code(r):
    k=r['key']
    if k:return k
    if r['id']=='3458318302T20090317':return 'ICCTail'
    if r['name']=='環球貿易廣場' and r['h']>400:return 'ICC'
    if r['name']=='中銀大廈':return 'BOC'
    if r['name']=='滙豐總行大廈':return 'HSBC'
    return {'3421916245P20060312':'FM1','3432516118P20060312':'EM'}.get(r['id'],'')
def store(poly):
    # List of rings with vertices, then triangulation of top (including holes).
    poly=S.orient_polygons(poly)
    rings=[];index={}
    for ring in [poly.exterior]+list(poly.interiors):
        pts=[]
        for a,b in list(ring.coords)[:-1]:
            p=(round(a,3),round(b,3))
            if pts and p==pts[-1]:continue
            index[(a,b)]=sum(map(len,rings))+len(pts)
            pts.append(p)
        if len(pts)<3:return None
        rings.append(pts)
    if not len(rings):return None
    if len(rings)==1 and len(rings[0])==3:return [rings,[0,1,2]]
    if len(rings)==1 and len(rings[0])<=10 and poly.equals(poly.convex_hull):
        return [rings,[u for j in range(1,len(rings[0])-1) for u in (0,j,j+1)]]
    triangles=S.constrained_delaunay_triangles(poly)
    f=[]
    for t in triangles.geoms:
        a,b,c=list(t.exterior.coords)[:3]
        if (b[0]-a[0])*(c[1]-a[1])<(b[1]-a[1])*(c[0]-a[0]):b,c=c,b
        f+= [index[a],index[b],index[c]]
    return [rings,f]
def packed(g,res=.025):
    result=[]
    g=S.set_precision(g,.01)
    for p in parts(g.simplify(res)):
        d=store(p)
        if d:result.append(d)
    return result
def gate(x,y,w,h):
    return S.box(x-w/2,y-h/2,x+w/2,y+h/2)
pads=[gate(*t) for t in [(440,2630,147,139),(-32,2114,102,113),(930,2410,120,124),(531,2190,84,85),(453,2386,70,72),(725,2053,174,96),(708,1905,127,67),(-225,-255,84,84),(-730,-755,84,84),(421,-625,44,44),(459,-655,45,45),(600,-655,57,57)]]
pads += [hole.buffer(1.2,join_style=2),S.box(599,1942,850,1991)]
reserved=S.union_all(pads)
# limit replacements to the shared new sites, retain the remainder of each historic parcel.
important={code(r):make_poly(r['p']) for r in db if code(r)}
exclude={'3436216090T20050430'}
tallpath=S.LineString([(-225,-255),(-730,-755)]).buffer(12)
landing=S.LineString([(-102,-111),(-13,-2)]).buffer(7)
high=S.LineString([(459,-655),(600,-655)]).buffer(13)
sites=[];samples=[];cuts=[];clipped=[];N=0
for r in db:
    a=r['p'][0][0][0]
    g=make_poly(r['p'])
    if not extent.covers(g.centroid) or g.area<6 or r['h']-r['b']<.4:continue
    k=code(r)
    if r['id'] in exclude or k=='P7' or r['name']=='終審法院':continue
    x,y=g.centroid.coords[0]
    if r['type']=='Po' or (r['type']=='To' and r['b']<r['h']*.65):
        samples.append((x,y,r['b']))
    if k=='FM':
        g=g.difference(important['F2'])
    if k=='EM':
        g=g.difference(S.union_all([important[o] for o in ('E1','E2','E3')]))
    if not k:
        if r['name'].startswith('力寶中心') and r['type']=='To':continue
        if reserved.intersects(g):
            if g.intersection(reserved).area>g.area*.32:
                cuts.append(r['id']);continue
            clipped.append(r['id']);g=g.difference(reserved)
        if r['h']>198 and tallpath.intersects(g) or r['h']>92 and landing.intersects(g) or r['h']>157 and high.intersects(g):
            cuts.append(r['id']);continue
    if g.is_empty:continue
    comps=packed(g,.15 if k else (.52 if r['core'] or r['h']>125 else 1.1))
    if not comps:continue
    sites.append([k,r['type'],r['id'],r['name'] if k or r['h']>140 else '',r['b'],r['h'],round(x,1),round(y,1),comps])
print('db',len(sites),'replaced',len(cuts),'anchors',[(a[0],sum(len(p[0][0]) for p in a[8])) for a in sites if a[0]],flush=True)
# The stored five-metre grid is in the same local projection. Preserve quay datums,
# blend natural relief in the south and keep surveyed roofs in absolute metres.
from functools import lru_cache
demo=np.load(GEO/'elevation.npz')
Z=gaussian_filter(np.clip(demo['h'].astype(float),2.8,600),1.15)
X0=float(np.asarray(demo['x']).ravel()[0]);Y0=float(np.asarray(demo['y']).ravel()[0])
print('Terrain',Z.shape,X0,Y0,'grid 5m',flush=True)
@lru_cache(None)
def h(x,y):
    if y>830:return 5.
    if y>-35:return 4.1
    a=max(0.,min(1.,(-y-398)/270))
    if -142<x<875:a=max(0.,min(1.,(-y-730)/172))
    if x < -310:
        a=max(a,min(1.,(-310-x)/270)*min(1.,(-y-35)/120))
    if a==0:return 4.1
    a=a*a*(3-2*a)
    fx=min(Z.shape[1]-1.001,max(0.,(x-X0)/5));fy=min(Z.shape[0]-1.001,max(0.,(Y0-y)/5))
    i=int(fx);j=int(fy);f=fx-i;t=fy-j
    z=(Z[j,i]*(1-f)+Z[j,i+1]*f)*(1-t)+(Z[j+1,i]*(1-f)+Z[j+1,i+1]*f)*t
    return round(4.1+(float(z)-4.1)*a,3)
for e in sites:e.append(h(e[6],e[7]))
plates=[];edges=[]
def groundpieces(shape,step,kind):
    for poly in parts(shape):
        for a in packed(poly,.14):
            for qi,ring in enumerate(a[0]):a[0][qi]=[(x,y,h(x,y)) for x,y in ring]
            plates.append([kind,a])
for i,g in enumerate(isles):
    if g.is_empty:continue
    pol=g.difference(hole)
    for p in parts(pol):
        edges.append([(round(x,3),round(y,3),h(x,y)) for x,y in p.exterior.coords])
    if i==5:
        groundpieces(pol.intersection(S.box(-3420,-30,3760,3500)),0,'island')
        for x in range(-3420,3760,40):
            for y in range(-2150,-30,40):
                sub=pol.intersection(S.box(x,y,x+40,y+40))
                if not sub.is_empty:groundpieces(sub,40,'ridge')
    else:groundpieces(pol,0,'kowloon' if i==4 else 'islet')
# Remove whole tiles from the background before inserting the modelled water.
# Only use fully wet tiles and keep the sea polygon around the quay intact.
water=S.set_precision(extent.difference(land),.01).simplify(.12)
wet=[];patches=[]
for name,oe,on,nx,ny,size,div in [('Pier07',162,198,27,23,6,9),('Western',-1416,666,33,19,12,10)]:
    xx,yy=np.meshgrid(oe+np.arange(nx)*size,on+np.arange(ny)*size)
    boxes=S.box(xx,yy,xx+size,yy+size)
    mask=S.contains_properly(water,boxes)
    assert mask.sum()>8,(name,mask.sum())
    wet.extend(boxes[mask].tolist())
    patches.append([name,oe,on,size,div,mask.astype('i1').tolist()])
    print('TIDAL_PATCH',name,int(mask.sum())*(size**2),'m2',size/div,'m pitch',flush=True)
wet_union=S.union_all(wet)
rest=water.difference(wet_union)
assert abs(rest.area+wet_union.area-water.area)<.1
sea=packed(rest,0.)
# Context roads; carve out modelled custom streets and stop before subway cut.
roads=[];asphalt=[];used=0
access=land.difference(hole.buffer(1.0)).difference(S.box(596,1932,849,1994))
for typ,lanes,bridge,tunnel,p in src['roads']:
    if tunnel and tunnel!='no' or len(p)<2:continue
    w=max(4.4,min(17.,3.23*(lanes or (3 if 'motorway' in typ or 'trunk' in typ else 2))))
    l=S.LineString(p).simplify(.38)
    if l.length<1 or not access.intersects(l):continue
    used+=1
    asphalt.append(l.buffer(w*.5,cap_style='square',join_style='mitre',mitre_limit=2))
    if typ in ['trunk','primary','motorway','secondary'] and w>=6 and l.length>25:
        for seg in S.get_parts(l.intersection(access)):
            if seg.geom_type=='LineString':
                roads.append([[round(x,2),round(y,2),h(x,y)] for x,y in seg.coords])
surface=S.union_all(asphalt,grid_size=.06).intersection(access).simplify(.28)
roadmesh=[]
for tile in S.get_parts(surface):
    if tile.area<1:continue
    for poly in packed(tile,.15):
        for j,ring in enumerate(poly[0]):poly[0][j]=[(x,y,h(x,y)) for x,y in ring]
        roadmesh.append(poly)
print('plates',len(plates),'road paths',used,'markings',len(roads),'sea islands',len(sea),'road mesh',len(roadmesh),flush=True)
output=dict(measured=list(json.loads((GEO/'features_v1.0.json').read_text())),sites=sites,plates=plates,edges=edges,roads=roads,roadmesh=roadmesh,sea=sea,patches=patches,paths=used,replaced=cuts,clipped=clipped,anchors=src['anchors'])
with gzip.open(Path(__file__).with_name('chart.gz'),'wt',encoding='utf8',compresslevel=8) as f:json.dump(output,f,ensure_ascii=False,separators=(',',':'))

