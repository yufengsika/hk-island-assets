"""Connect the existing LandsD geometry to the six sky lobbies. All cuts are in metres."""
from pathlib import Path
import math, sys, numpy as np, shapely as S, mapbox_earcut
from district import volume
SRC=Path(__file__).resolve().parents[2]/'Central'/'city'/'src'
sys.path.append(str(SRC))
import meshkit as old
import buildings
from survey3d import lookup, read3d
from inside_tools import schema
M=math.hypot(89,111)
R=np.array([[89.,-111.],[111.,89.]])/M
OFFSET=np.array([-102.,-113.])
def grid(u,v):
    x,y=R@np.array([u,v])+OFFSET
    return float(x),float(y)
def region(u0,v0,u1,v1):
    return S.Polygon([grid(u,v) for u,v in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]])
SHAFT={'E2':(-29.06,-19.01,-17.94,-15.31),'F2':(M+14.01,-5.56,M+17.71,5.56)}
FLOORS={'E2':(63.30,98.,112.),'F2':(63.30,112.,140.)}
def apertures(k):
    a,b=(-11.,10.) if k=='E2' else (M-8,M+7)
    yield (a,-5.6,63.28),(b,-.02,67.61)
    if k=='E2':
        yield (-4.35,-7.35,111.98),(.85,5.5,116.31)
        yield (a,-6.6,97.98),(b,3.3,102.31)
    else:
        yield (a,3.66,111.98),(b,9.24,116.31)
        yield (a,-6.6,139.98),(b,3.3,144.31)
        yield (M-2.85,-1.4,136.7),(M+4.75,1.4,140.01)
def windows(key,v,f,t):
    q=v.astype('float64',copy=True)
    q[:,:2]=(v[:,:2]-OFFSET)@R
    for lo,hi in apertures(key):
        q,f,t=buildings.excise(q,f,t,lo,hi)
    q[:,:2]=q[:,:2]@R.T+OFFSET
    return q,f,t
def polydata(poly):
    p=S.orient_polygons(poly)
    rings=[list(a.coords)[:-1] for a in [p.exterior]+list(p.interiors)]
    ind=mapbox_earcut.triangulate_float64(np.array([q for r in rings for q in r]),np.cumsum([len(r) for r in rings],dtype='uint32'))
    return rings,ind.tolist()
def plate(scene,shape,lo,hi,mat):
    for p in S.get_parts(shape):
        if p.geom_type=='Polygon' and p.area>.005:volume(scene,polydata(p),lo,hi,mat)
def slab_profile(verts,faces,z,outline):
    edges=np.array(list(buildings.slices(verts,faces,z)))
    if len(edges):
        network=S.union_all(S.linestrings(np.round(edges,3)),grid_size=.002)
        polys=S.get_parts(S.polygonize(S.get_parts(network)))
        if len(polys):
            p=max(polys,key=lambda p:p.area)
            if p.area>.45*outline.area:
                return S.Polygon(p.exterior).simplify(.045)
    return outline
def floors(s,b):
    k=b['key']
    v,f,idx=read3d(b['id'])
    base=buildings.gpoly(b)
    shaft=region(*SHAFT[k])
    for z in FLOORS[k]:
        s.group('HK.04.'+k+'.Deck.'+str(round(z,1))+'m')
        envelope=slab_profile(v,f,z+.69,base)
        edge=envelope.buffer(-.028).difference(shaft)
        import interfaces as fit
        if (k=='F2' and z<126.5) or (k=='E2' and z<67.3):
            edge=edge.difference(fit.legacy(k))
        under=edge
        if k=='F2' and z==140:under=under.difference(region(M-2.85,-1.4,M+4.75,1.4))
        plate(s,under,z-.38,z-.06,'city_cement2')
        plate(s,under,z-.06,z,'city_silk' if k=='E2' else 'city_linen')
        if k=='E2' and z==63.3:plate(s,edge,z+3.67,z+3.835,'city_porcelain')
        else:plate(s,edge,z+4.30,z+4.64,'city_porcelain')
        print('LOBBY',k,z,round(envelope.area,2),'m2, shaft inside',round(shaft.intersection(envelope).area/shaft.area,3),flush=True)
def compatible_mat(s,tag):
    k='hk0_'+tag
    if k not in s.mats:
        if tag not in old.P:raise KeyError('Unknown Central finish '+tag)
        color,rough,metal,glow,alpha=old.P[tag][:5]
        s.mat(k,color,metal,rough,alpha,glow)
    return k
class Source:
    def __init__(self,s,prefix):
        self.s=s;self.prefix=prefix;self.nf=0;self.nv=0;self.seq=0;self.cut='';self.key='hk2077';self.json=[]
    def mesh(self,*args,**kw):return old.Pack.mesh(self,*args,**kw)
    def put(self,name,family,v,f,tags,idx,attrs=None):
        idx=np.asarray(idx).ravel();v=np.asarray(v,dtype='float64');f=np.asarray(f,dtype='int32')
        if not len(f):return
        if self.cut in ['F2','E2']:v,f,idx=windows(self.cut,v,f,idx)
        if self.prefix.startswith('ROOMS.'):
            from interfaces import fit_existing
            v,f,idx=fit_existing(self.prefix,name,v,f,idx,attrs)
        if not len(f):return
        self.seq+=1
        self.nv+=len(v);self.nf+=len(f)
        title=self.prefix+'.%03d.'%self.seq+str(name).strip().replace('/','-')[:32]
        self.s.group(title)
        for row in np.unique(idx):
            it,remap=np.unique(f[idx==row].ravel(),return_inverse=True)
            if len(it):self.s.mesh(v[it].tolist(),remap.ravel().tolist(),compatible_mat(self.s,tags[row]))
def assets(s):
    import central_elevations,harbour_returns,quayside_piers
    rows=old.read('build')
    done=[]
    for b in rows:
        base=b['id'][:10];key=b['key'] or base
        if base not in lookup():continue
        if key=='3436216090':continue
        writer=Source(s,'SURVEY.'+key)
        writer.cut=key
        meta={'csuid':b['id'],'bottom':b['b'],'top':b['h'],'key':b['key']}
        if key=='J1':buildings.jardine(writer,b,meta)
        else:
            buildings.survey_mesh(writer,b,meta)
            if key in ('E1','E2','E3','F1','F2','3423516385','3418416414'):
                buildings.fins(writer,b)
            if key in ('E2','F2'):floors(s,b)
        if key in ('E1','E2','E3','F1','F2'):
            parcel=buildings.gpoly(b)
            central_elevations.detail_city(writer,b,parcel,*parcel.centroid.coords[0],meta)
        if key in ('P2','P3','P4','P5','P6','P8'):
            quayside_piers.detail_piers(writer,b,meta)
        if key=='FM':harbour_returns.detail_ifc(writer,b,meta)
        done.append([key,b['id'],writer.nf])
    print('SURVEY kept',done,flush=True)
    s.source_log=done
def interiors(s):
    import ifc_mall,station,exchange_rooms,one_ifc,two_office,interior
    for key,func in [('IFC2',interior.foyer),('IFC2atrium',interior.atrium),('IFC2lift',interior.elevator),
                     ('Exchange',exchange_rooms.furnish_exchange_rooms),('IFC1',one_ifc.furnish_one),
                     ('IFC2office',two_office.suite),('HKStation',station.furnish_station),('Mall',ifc_mall.furnish_mall)]:
        w=Source(s,'ROOMS.'+key)
        out=schema()
        func(w,out)
        if key=='Exchange':
            for label in ('street','bank','office','rotunda'):
                e,t,l=out['cameras'][label]
                s.camera('04.Exchange.'+label,e,t,l)
        if key=='IFC2lift':s.ground=out['lift']['ground']
        print('FITTED',key,w.seq,w.nf,'triangles',flush=True)
