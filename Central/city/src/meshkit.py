"""Metric scene interchange used by Blender and the stand-alone viewer. Z up.
Each piece is an independently addressable, indexed triangle mesh.
"""
from pathlib import Path
import json,struct, gzip, math, os, collections,sys, random,io
import numpy as np
from math import sin, cos, pi, tau, radians, sqrt, atan2, hypot
import shapely as S
import mapbox_earcut as ear
ROOT=Path(__file__).resolve().parents[1]
GEO=ROOT/'geo';OUT=ROOT/'build';QA=ROOT/'qa'
def read(k):
    loc=GEO/(k+'.json')
    return json.loads(loc.read_text() if loc.exists() else gzip.decompress(Path(str(loc)+'.gz').read_bytes()))
OUT.mkdir(exist_ok=True,parents=True)
QA.mkdir(exist_ok=True,parents=True)
P={}
def shade(name,hexval,r=.58,m=.04,emit=0.,alpha=1.,cls='',coat=0.):
    P[name]=[hexval,r,m,emit,alpha,cls,coat];return name
def table(l):
    for row in l:shade(*row)
table([
('Road','414449',.58,.04,0,1,'asphalt',.18),('Lane','515253',.6,.03,0,1,'asphalt',.11),
('Paver','a39f95',.43,.08,0,1,'tiles',.24),('Walk','988d81',.56,.05,0,1,'tiles',.19),('WalkGrey','859198',.42,.088,0,1,'tiles',.19),
('Stone','bcb5a8',.58,.031,0,1,'stone'),('Porcelain','e1dfd3',.32,.16,0,1,'stone'),('BaseStone','675e54',.36,.14,0,1,'stone'),('Coarse','747978',.64,.04,0,1,'stone'),
('Cliff','635d54',.76,.01),('Land','716d61',.85,.02,0,1,'earth'),('Earth','454735',.91),('Roof','747a77',.62,.11,0,1,'stone'),
('Rock','87837d',.78),('Wood','925739',.48,.055,0,1,'wood'),('WoodDark','543d32',.53,.035,0,1,'wood'),
('Mastic','272f31',.6,.12),('Seal','141e20',.43,.19),('Well','101a20',.65),('Iron','383e41',.45,.46),
('Black','151c22',.48,.14),('Steel','9ba4a4',.32,.7),('Chrome','cad2d6',.19,.82),('Alloy','adafaf',.335,.57),
('Clad','c3c3bb',.45,.43),('Sand','cbbba3',.54,.15),('AmberTrim','a98b5e',.325,.68),('Bronze','775036',.27,.58),
('Vermilion','bf3828',.29,.29,0,1,'',.45),('Cobalt','245481',.35,.16),('Marine','184f4d',.325,.26),
('White','ecece3',.375,.12),('Stripes','e3dfcd',.45,.09),('BusYellow','f4bd36',.41,.13),('Safety','db8030',.4,.08),
('SkyGlass','6b92a2',.157,.42,0,1,'curtain',.5),('CoolGlass','365565',.187,.38,0,1,'curtain',.65),('PaleGlass','788f97',.21,.37,0,1,'curtain',.48),('BlueGlass','446878',.164,.5,0,1,'curtain',.6),
('JadeGlass','376966',.159,.43,0,1,'curtain',.5),('Mirror','6e8289',.12,.61,0,1,'mirror',.65),
('Transom','28414c',.2,.39,0,1,'mirror',.4),('Clear','668683',.107,.18,0,.225,'glass',.54),
('Tint','3d605f',.125,.18,0,.48,'glass',.7),('Lightbox','ffdfad',.315,.05,1.65),('LightCool','dbe7e5',.31,.06,1.15),
('Fluor','ffe6bd',.21,.12,3.28),('Beacon','ff7760',.29,.11,1.8),('Mint','68e2c4',.29,.13,1.6),
('Green','405933',.66,.01,0,1,'leaf'),('Grass','475634',.89,.01,0,1,'earth'),('Root','4c4132',.81),
('Canopy','416034',.68,.014,0,1,'leaf'),('Sap','69803d',.71,.032,0,1,'leaf'),('Lime','8f9f4b',.62,.035,0,1,'leaf'),('Deep','1b402e',.8,.0,0,1,'leaf'),
('Alpine','314b38',.92,.02,0,1,'earth'),('Hill','2a473a',.92,.01,0,1,'earth'),('Ridge','40543e',.94,.02,0,1,'earth'),
('Harbour','245b66',.17,.118,0,1,'water',.12),('Foam','a3c1bb',.45,.1,0,.6,'foam'),
('SandClad','b2a595',.67,.081,0,1,'apart'),('OldBlock','9b9a8d',.62,.042,0,1,'apart'),('CreamWall','c8c2b4',.57,.06,0,1,'apart'),
('Wheat','bbaa93',.63,.04,0,1,'apart'),('Terra','946855',.58,.1,0,1,'apart'),('Slate','757f80',.56,.11,0,1,'apart'),
('WhiteTower','c9cdcb',.52,.13,0,1,'apart'),('OfficeBand','7b888e',.275,.31,0,1,'office'),('BlueBand','48738a',.25,.36,0,1,'office'),
('PearlBand','a7aaab',.33,.27,0,1,'office'),('BronzeBand','966f5c',.32,.25,0,1,'office'),
('P7White','e3d9bd',.48,.075,0,1,'stone'),('PierGreen','225447',.4,.19),('Burgundy','983729',.37,.18),('Sail','cbd0cf',.38,.18),('Pump','537772',.34,.27),
('Rubber','222426',.56,.021),('Post','b4b9b0',.36,.43),('SignalGreen','38845b',.3,.17),
('DarkFern','344830',.88),('CityBlue','20394f',.35,.17),('Dress','414f58',.58,.01),
('Neon','f9a948',.3,.055,.95),('Teal','20a29b',.3,.16),('Ink','1a343e',.52,.2)
])
def norm(v):
    n=math.sqrt(sum(a*a for a in v)); return tuple(k/max(n,1e-10) for k in v)
def add(a,b):return tuple(c+d for c,d in zip(a,b))
def sub(a,b):return tuple(c-d for c,d in zip(a,b))
def mul(a,k):return tuple(c*k for c in a)
def unit(a,b):return norm(sub(b,a))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def triang(p):
    rings=[np.array(r.coords,dtype=float)[:-1,:2] for r in [p.exterior,*p.interiors] if len(r.coords)>3]
    if not rings:return None,None
    xy=np.vstack(rings);f=ear.triangulate_float64(xy,np.asarray(np.cumsum(list(map(len,rings))),dtype='uint32')).reshape(-1,3)
    return xy,f
def parts(g):
    for p in S.get_parts(g):
        if p.geom_type=='Polygon' and p.area>1.e-5: yield S.orient_polygons(p)
def pad(b):return b+b'\0'*((-len(b))%4)
class Pack:
    def __init__(s,key):
        s.key=key;s.json=[];s.dat=bytearray();s.nv=0;s.nf=0;s.used=set()
    def mesh(s,name,group='District',origin=(0,0,0),angle=0,**attrs):return Mesh(s,name,group,origin,angle,attrs)
    def put(s,name,group,v,f,tags,idx,attrs={}):
        if len(f)==0:return
        from public_portals import trim_public
        v,f,idx=trim_public(s.key,name,attrs,v,f,idx)
        if len(f)==0:return
        from western_portals import trim_west
        v,f,idx=trim_west(s.key,name,attrs,v,f,idx)
        if len(f)==0:return
        from market_links import trim_market
        v,f,idx=trim_market(s.key,name,attrs,v,f,idx)
        from generic_portals import trim_generic
        v,f,idx=trim_generic(s.key,name,attrs,v,f,idx)
        if len(f)==0:return
        from station import trim_station
        v,f,idx=trim_station(s.key,name,attrs,v,f,idx)
        if len(f)==0:return
        from jardine_rooms import trim_jardine
        v,f,idx=trim_jardine(s.key,name,attrs,v,f,idx)
        if len(f)==0:return
        assert all(k in P for k in tags),str([k for k in tags if k not in P])
        # One local origin per asset, float32 precision even at hinge distance.
        v=np.asarray(v,np.float64).reshape(-1,3)
        f=np.asarray(f,np.uint32).reshape(-1,3);idx=np.asarray(idx,np.uint16).reshape(-1)
        assert np.isfinite(v).all() and len(f)==len(idx) and f.max()<len(v) and idx.max()<len(tags)
        mn=v.min(axis=0);mx=v.max(axis=0)
        o=np.array(attrs.get('pivot',np.round((mn+mx)*.5,3)))
        f=f.astype('<u2' if len(v)<65536 else '<u4')
        off=len(s.dat);s.dat.extend(np.asarray(v-o,dtype='<f4').tobytes());s.dat.extend(pad(f.tobytes()));s.dat.extend(pad(idx.astype('<u2').tobytes()))
        meta={'name':name,'layer':group,'o':o.tolist(),'min':np.round(mn,4).tolist(),'max':np.round(mx,4).tolist(),'nv':len(v),'nf':len(f),'tags':tags,'off':off,**attrs}
        s.json.append(meta);s.nv+=len(v);s.nf+=len(f);s.used.update(tags)
    def write(s):
        head={'src':s.key,'objs':s.json,'count':[len(s.json),s.nv,s.nf],'mats':{k:P[k] for k in sorted(s.used)},'origin':[834450,816250,0]}
        h=pad(json.dumps(head,separators=(',',':'),ensure_ascii=True).encode())
        path=OUT/(s.key+'.bin')
        with open(path,'wb') as f:f.write(struct.pack('<I',len(h)));f.write(h);f.write(s.dat)
        with gzip.GzipFile(str(path)+'.gz','wb',compresslevel=3,mtime=0) as f:
            f.write(struct.pack('<I',len(h)));f.write(h);f.write(s.dat)
        print(s.key,len(s.json),'meshes',s.nv,'vertices',s.nf,'triangles',round(len(s.dat)/1e6,2),'MB',flush=True)
        (QA/(s.key+'.json')).write_text(json.dumps(head,ensure_ascii=False,separators=(',',':')))
boxFaces=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
class Mesh:
    def __init__(s,scene,name,group,origin,angle,attrs):
        s.v=[];s.f=[];s.tag=[];s.tags={};s.i=0;s.chunks=[]
        s.scene=scene;s.name=name;s.group=group;s.o=origin;s.r=angle;s.attrs=attrs
    def id(s,k):
        return s.tags.setdefault(k,len(s.tags))
    def add(s,v,f,k):
        n=len(s.v)
        s.v.extend(v);s.f.extend((int(x)+n,int(y)+n,int(z)+n) for x,y,z in f)
        if isinstance(k,str):s.tag.extend([s.id(k)]*len(f))
        else:s.tag.extend(s.id(t)for t in k)
    def quad(s,a,b,c,d,k):
        n=len(s.v);s.v.extend((a,b,c,d));s.f.extend(((n,n+1,n+2),(n,n+2,n+3)));i=s.id(k);s.tag.extend((i,i))
    def tri(s,a,b,c,k):
        n=len(s.v);s.v.extend([a,b,c]);s.f.append((n,n+1,n+2));s.tag.append(s.id(k))
    def box(s,q,d,k,yaw=0,pitch=0,roll=0):
        x,y,z=q;dx,dy,dz=(i*.5 for i in d)
        a,b,c,e=x-dx,x+dx,y-dy,y+dy
        if not(yaw or pitch or roll):
            s.add([(a,c,z-dz),(b,c,z-dz),(b,e,z-dz),(a,e,z-dz),(a,c,z+dz),(b,c,z+dz),(b,e,z+dz),(a,e,z+dz)],boxFaces,k);return
        pts=[];C=cos(yaw);D=sin(yaw);ca=cos(roll);sa=sin(roll);cb=cos(pitch);sb=sin(pitch)
        for w in [-dz,dz]:
            for u,v in [(-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy)]:
                j=v*ca-w*sa;l=v*sa+w*ca;i=u*cb+l*sb
                pts.append((x+i*C-j*D,y+i*D+j*C,z-u*sb+l*cb))
        s.add(pts,boxFaces,k)
    def bar(s,a,b,w,h,k):
        dx,dy,dz=sub(b,a);r=hypot(dx,dy)
        if r+abs(dz)<.00001:return
        s.box(mul(add(a,b),.5),(hypot(r,dz),w,h),k,atan2(dy,dx),-atan2(dz,r))
    def pipe(s,a,b,r,k,n=8,r2=None,cap=True):
        dr=unit(a,b)
        if not any(dr):return
        x=norm(cross((0,0,1) if abs(dr[2])<.99 else (0,1,0),dr));y=cross(dr,x)
        point=[add(mul(x,cos(j*tau/n)),mul(y,sin(j*tau/n))) for j in range(n)]
        v=[add(pt,mul(deg,rad)) for pt,rad in [(a,r),(b,r if r2 is None else r2)] for deg in point]
        f=[]
        for j in range(n):
            l=(j+1)%n;f.extend([(j,l,l+n),(j,l+n,j+n)])
        if cap:
            for j in range(1,n-1):f.extend([(0,j+1,j),(n,n+j,n+j+1)])
        s.add(v,f,k)
    def ring(s,o,normal,rad,r,k,n=32,w=6):
        normal=norm(normal);x=norm(cross((0,0,1) if abs(normal[2])<.99 else (0,1,0),normal));y=cross(normal,x)
        vs=[];faces=[]
        for j in range(n):
            q=add(mul(x,cos(j*tau/n)),mul(y,sin(j*tau/n)))
            for i in range(w):
                v=add(add(o,mul(q,rad+r*cos(tau*i/w))),mul(normal,r*sin(tau*i/w)))
                vs.append(v);a=j*w+i;b=j*w+(i+1)%w;c=(b+w)%(n*w);d=(a+w)%(n*w)
                faces.extend([(a,d,c),(a,c,b)])
        s.add(vs,faces,k)
    def panel(s,g,z,k):
        for p in parts(g):
            xy,f=triang(p)
            if xy is None:continue
            s.add([(*v,z(*v) if callable(z) else z)for v in xy],f,k)
    def extrude(s,g,z0,z1,k,roof=None,bottom=True):
        for p in parts(g):
            xy,f=triang(p);n=len(xy)
            if n<3:continue
            q=[(*v,z)for z in [z0,z1]for v in xy];ff=(f+n).tolist();kk=[roof or k]*len(ff)
            if bottom:ff+=f[:,::-1].tolist();kk+=[k]*len(f)
            off=0
            for v in [p.exterior,*p.interiors]:
                l=len(v.coords)-1
                for a in range(l):
                    i=a+off;j=(a+1)%l+off;ff.extend([(i,j,j+n),(i,j+n,i+n)]);kk.extend([k,k])
                off+=l
            s.add(q,ff,kk)
    def chunksubmit(s):
        if len(s.v)==0:return
        s.chunks.append((np.asarray(s.v,dtype=np.float64),np.asarray(s.f,np.uint32)+s.i,np.asarray(s.tag,np.uint16)))
        s.i+=len(s.v);s.v=[];s.f=[];s.tag=[]
    def done(s):
        s.chunksubmit()
        if not s.chunks:return
        v,f,k=[np.concatenate(t,axis=0) for t in zip(*s.chunks)]
        if s.r:
            c=cos(s.r);p=sin(s.r);v[:,:2]=v[:,:2]@np.array([[c,p],[-p,c]])
        v+=s.o
        s.scene.put(s.name,s.group,v,f,list(s.tags),k,s.attrs)
        s.chunks=[];s.i=0
angle=-math.atan2(.52385,.8518)
def mxy(x,y,z=0):return (-85+x*cos(angle)-y*sin(angle),-10+x*sin(angle)+y*cos(angle),z)
def ml(x,y):return ((x+85)*cos(angle)+(y+10)*sin(angle),-(x+85)*sin(angle)+(y+10)*cos(angle))
pier0=(203.67,215.22,4.10);pierR=radians(-22.578291)
def pxy(x,y,z=0):return (pier0[0]+x*cos(pierR)-y*sin(pierR),pier0[1]+x*sin(pierR)+y*cos(pierR),4.10+z)

