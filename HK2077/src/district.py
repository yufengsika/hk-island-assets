"""HK2077 2.0 | georeferenced district and buildings. No scene-level scaling."""
import math as m, json, gzip, os, collections
from math import cos,sin,pi,atan2,hypot,sqrt,ceil

def read_map():
    with gzip.open(os.path.join(os.path.dirname(__file__),'chart.gz'),'rt',encoding='utf8') as f:return json.load(f)
def setup(s):
    for name,col,me,r in [
      ('sea','216168',.28,.24),('bed','55625b',.01,.97),('basalt','3f4947',.1,.88),('quay','8b9289',.1,.72),
      ('plaza','aaab9d',.02,.67),('land','848578',.03,.9),('slope','52654c',0,.92),('tarmac','465052',.05,.79),
      ('whitepaint','e3d7b6',.06,.52),('roof','8e9189',.08,.72),('warmroof','b6ae97',.01,.76),('roofs','626f72',.24,.68),
      ('plinth','68787f',.26,.52),('town','b9bcb4',.08,.7),('housing','b6afa4',.04,.74),('sand','cebca6',.09,.69),
      ('cement','9fa8a6',.09,.76),('pinstripe','99a8a6',.31,.51),('smoke','3c555e',.46,.28),('porcelain','d9d8c8',.12,.59),
      ('glacier','6b8fa0',.56,.23),('shade','264254',.42,.25),('cool','536d7b',.52,.31),('flint','475961',.47,.29),
      ('tin','76848b',.76,.32),('linen','c0baa7',.27,.48),('beige','c3a888',.31,.43),('silk','ddd9c9',.42,.38),
      ('teal','2c555f',.42,.23),('bronze','745747',.65,.29),('fin','9da8a9',.69,.34),('crown','c0c6c1',.51,.36),
      ('alum','90a6ab',.78,.27),('cement2','666d6b',.04,.76),('green','405f42',.01,.89),('granite','958469',.07,.65)]:
        s.mat('city_'+name,'#'+col,me,r)
    s.mat('city_reveal','#efc888',.24,.35,emit=.45)
    s.mat('city_porthole','#263943',.32,.24)
    s.mat('city_lobby','#709b9f',.16,.22,alpha=.51)
    s.mat('city_leaf','#355a43',rough=.9)
    s.mat('city_ceramic','#006562',.19,.43)
    s.mat('city_ribbon','#7c706c',.55,.32)
    s.mat('city_pavement','#727779',.04,.76)

def flatten(part):return [p for ring in part[0] for p in ring]
def volume(s,part,base,top,mat,roof=None):
    rings,t=part
    p=flatten(part)
    n=len(p)
    if top-base<.01:return
    v=[(x,y,z) for z in (base,top) for x,y in p]
    idx=[]
    off=0
    for ring in rings:
        for j in range(len(ring)):
            a=off+j;b=off+(j+1)%len(ring)
            idx.extend((a,b,b+n,a,b+n,a+n))
        off+=len(ring)
    idx.extend(t[::-1])
    if not roof or roof==mat:idx.extend(i+n for i in t)
    else:s.mesh(v[n:],t,roof)
    s.mesh(v,idx,mat)

def rim(s,ring,z0,z1,mat,dist=0):
    # Narrow profile at a nearly constant offset around a surveyed polygon.
    n=len(ring)
    p=[]
    for j,(x,y) in enumerate(ring):
        a,b=ring[j-1];c,d=ring[(j+1)%n]
        u,v=c-a,d-b;scale=dist/max(.0001,hypot(u,v))
        p.append((x+v*scale,y-u*scale))
    s.loft([[(x,y,z) for x,y in p] for z in (z0,z1)],mat,cap=False)
def walls(s,part,z0,z1,mat):
    for ring in part[0]:rim(s,ring,z0,z1,mat)
def basis(a,b):
    x,y=a;u,v=b;d=hypot(u-x,v-y)
    if d<.001:return 1.,0.,0.
    return (u-x)/d,(v-y)/d,d
def each(ring):
    for i,a in enumerate(ring):yield a,ring[(i+1)%len(ring)]
def point(a,b,l,r=0):
    u,v,d=basis(a,b)
    return a[0]+l*u+r*v,a[1]+l*v-r*u
def profile(ring,x,y,sx,sy=None):
    if sy is None:sy=sx
    return [(x+(a-x)*sx,y+(b-y)*sy) for a,b in ring]
def cham(x,y,w,h,r):
    a=w/2;b=h/2
    return [(x+u,y+v) for u,v in ((-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r))]
def cover(s,poly,z,mat):
    s.mesh([(x,y,z) for x,y in flatten(poly)],poly[1],mat)
def water_relief(s,wet):
    """Static harbour surface, in metres. Support every edge on the same zero tide plane."""
    import numpy as np
    from scipy.ndimage import distance_transform_edt
    name,oe,on,size,count,m0=wet
    active=np.repeat(np.repeat(np.array(m0,dtype=bool),count,axis=0),count,axis=1)
    h,w=active.shape
    used=np.zeros((h+1,w+1),dtype='u1')
    for j,i in ((0,0),(0,1),(1,1),(1,0)):
        used[j:j+h,i:i+w]+=active
    d=distance_transform_edt(used==4)*size/count
    j,i=np.nonzero(used)
    index=np.full_like(used,-1,dtype='i4')
    index[j,i]=np.arange(len(i))
    x=oe+i*size/count
    y=on+j*size/count
    along=x*.84-y*.542
    across=x*.542+y*.84
    edge=np.clip(d[j,i]/6.4,0.,1.)
    edge=edge*edge*(3-2*edge)
    # Superpose several non-aligned wave trains, then taper to the old planar mesh.
    waves=[(.071,19.7,.08,2.805),(.038,12.43,-.29,1.266),(.027,7.32,.74,1.01),
           (.018,6.61,-1.16,3.74),(.013,4.97,1.43,1.8)]
    z=np.zeros_like(x)
    for amp,L,ang,phase in waves:
        axis=along*np.cos(ang)+across*np.sin(ang)
        z+=amp*np.sin(axis*(2*np.pi/L)+phase+.428*np.sin(across*.097+phase))
    z*=edge*(.673 if name=='Pier07' else 1.)
    assert not np.any(z[used[j,i]!=4]) and max(abs(z))<.18
    v=np.column_stack((x,y,z))
    a,b=np.nonzero(active)
    q=np.column_stack((index[a,b],index[a,b+1],index[a+1,b+1],index[a+1,b]))
    assert q.min()>=0
    tri=q[:,[0,1,2,0,2,3]].ravel()
    s.group('MAP.00.Harbour.Swell.'+name)
    s.mesh(v.tolist(),tri.tolist(),'city_sea')
    data=dict(m2=round(float(active.sum())*(size/count)**2,3),spacing_m=size/count,
              vertices=len(v),triangles=len(tri)//3,zmin_m=round(float(z.min()),4),zmax_m=round(float(z.max()),4))
    print('TIDAL_MESH',name,data,flush=True)
    return name,data
def stationslope(x,y):
    return 4.1 if y<840 else 5.

def base(s,d):
    for zone,part in d['plates']:
        s.group('MAP.00.Terrain.'+zone)
        pts=flatten(part)
        mat={'ridge':'city_slope','island':'city_plaza','kowloon':'city_land','islet':'city_quay'}[zone]
        if zone=='ridge' and sum(p[2] for p in pts)<28*len(pts):mat='city_land'
        s.mesh(pts,part[1],mat)
    s.group('MAP.00.Seawalls')
    for chain in d['edges']:
        for a,b in zip(chain,chain[1:]):
            x,y,z=a;u,v,w=b
            if (x==u and x in (-3420,3760)) or (y==v and y in (-2130,3500)):continue
            # Tide-resistant liners where the cross-harbour bore intersects the two seawalls.
            opening=None
            for xx,yy,width,zlo,zhi in [(-50.61861,260.61765,11.61,-28.66,-17.05),(365.92287,1699.28537,13.0,-27.8,-16.2)]:
                length=hypot(u-x,v-y)
                if length<.01:continue
                along=((xx-x)*(u-x)+(yy-y)*(v-y))/length
                gap=abs((xx-x)*(v-y)-(yy-y)*(u-x))/length
                if gap<.025 and width*.5<along<length-width*.5:
                    opening=(along-width*.5,along+width*.5,zlo,zhi,length)
            if opening:
                l,r,lo,hi,L=opening
                def at(t,zz):
                    return (x+t/L*(u-x),y+t/L*(v-y),zz)
                for p,q,h0,h1 in [(0,l,-36.2,z),(r,L,-36.2,z),(l,r,-36.2,lo),(l,r,hi,z)]:
                    s.face([at(p,h0),at(q,h0),at(q,h1),at(p,h1)],'city_basalt')
                s.group('MAP.00.Subsea_ports')
                for h0 in [lo,hi]:s.beam(at(l,h0),at(r,h0),1.2,.22,'city_fin')
                for t0 in [l,r]:s.beam(at(t0,lo),at(t0,hi),.23,1.23,'city_fin')
                print('Seawall cut at',at((l+r)/2,(lo+hi)/2),flush=True)
                s.group('MAP.00.Seawalls')
            else:s.face([(x,y,-36.2),(u,v,-36.2),b,a],'city_basalt')
            if -1540<x<1130 and -160<y<2510 and hypot(u-x,v-y)>.65:
                s.beam((x,y,z-.63),(u,v,w-.63),1.57,1.55,'city_quay')
                s.beam((x,y,z+.155),(u,v,w+.155),1.65,.106,'city_silk')
    s.group('MAP.00.Harbour.Seafloor')
    s.face([(-3420,-2130,-36.2),(3760,-2130,-36.2),(3760,3500,-36.2),(-3420,3500,-36.2)],'city_bed')
    s.group('MAP.00.Harbour.Tidal_surface')
    for poly in d['sea']:cover(s,poly,0,'city_sea')
    s.swell=dict(water_relief(s,item) for item in d.get('patches',[]))
    s.group('MAP.00.Streets.Asphalt')
    for poly in d['roadmesh']:
        s.mesh([(x,y,z+.046) for x,y,z in flatten(poly)],poly[1],'city_tarmac')
    s.group('MAP.00.Streets.Lane_markings')
    for path in d['roads']:
        gap=0.
        for (x,y,z),(u,v,w) in zip(path,path[1:]):
            length=hypot(u-x,v-y)
            if length<.05:continue
            dx,dy,dz=(u-x)/length,(v-y)/length,(w-z)/length
            while gap<length:
                a=gap;b=min(gap+2.2,length)
                if b>a+.17:
                    pts=[(x+dx*k+dy*o,y+dy*k-dx*o,z+.065+dz*k) for k,o in ((a,-.068),(a,.068),(b,.068),(b,-.068))]
                    s.face(pts,'city_whitepaint')
                gap+=6.0
            gap-=length

def infill(s,row,registry,plan):
    k,typ,uid,name,b,h,x,y,parts,grade=row
    district='WestKowloon' if y>900 and x<670 else 'Kowloon' if y>900 else 'SheungWan' if x<-450 else 'Central' if x<360 else 'Admiralty'
    tile=f'{int((x+2400)//240):02d}_{int((y+1360)//240):02d}'
    group='MAP.01.'+district+'.'+tile
    # Identifiable landmarks keep an independent pivot. Context is tiled in GLB and recorded by ID.
    landmark=h-grade>=157 or (name and h>=140)
    if landmark:group='MAP.02.'+district+'.'+(name[:19] or 'Tower')+'_'+uid[:9]
    s.group(group)
    n=sum((j+3)*ord(c) for j,c in enumerate(uid))
    height=h-grade;high=height>=74
    if typ=='Po':body='city_plinth' if (h-b)>20 else 'city_cement'
    elif high and (x>-330 and y<240 or y>1380 and x<600):body=['city_glacier','city_flint','city_cool','city_smoke','city_pinstripe'][n%5]
    elif high:body=['city_pinstripe','city_cement','city_town','city_cool'][n%4]
    else:body=['city_housing','city_sand','city_town','city_cement','city_town','city_housing'][n%6]
    roof=['city_roof','city_roofs','city_warmroof'][n%3]
    # Preserve absolute roof and plinth data; add an infill foundation only below it.
    registry.append((uid,group,round(b,2),round(h,2)))
    max_h=h
    for jpart,part in enumerate(parts):
        h=plan.get((uid,jpart),max_h)
        ring=part[0][0]
        if h<grade+.08:continue
        if b>grade+.52:volume(s,part,grade-.3,b,'city_plinth')
        if b>grade+4 and typ=='To':
            volume(s,part,b,h,body,roof)
        else:
            volume(s,part,b if b>grade+.52 else min(grade-.26,b),h,body,roof)
        if (uid,jpart) in plan or not high or typ=='Po':continue
        rim(s,ring,h-.94,h-.08,'city_roofs',.15)
        if len(ring)>90:continue
        if landmark:
            # Surveyed shape, service floors, a shallow rooftop parapet and visible setbacks.
            for j in range(1,4):
                z=b+(h-b)*j/4
                rim(s,ring,z-.65,z+.35,'city_tin',.14)
            for a,c in each(ring):
                u,v,l=basis(a,c)
                if l<5:continue
                for j in range(1,ceil(l/6.1)):
                    px,py=point(a,c,j*l/ceil(l/6.1),.11)
                    s.box((px,py,(b+h)/2),(.23,.28,h-b-.6),'city_fin',yaw=atan2(v,u))
        elif n%2==0:
            rim(s,ring,h-3,h-2.3,'city_pinstripe',.1)
def run_context(s,g):
    import fabric
    plan=fabric.plan(g)
    registry=[]
    setup(s)
    base(s,g)
    for row in g['sites']:
        if row[0]=='FM1' and row[2][:10] not in g['measured']:
            s.group('SURVEY.F1.Foundation')
            for part in row[8]:
                volume(s,part,16.35,33.9,'city_plinth')
                for a,b in each(part[0][0]):
                    ux,uy,ll=basis(a,b)
                    if ll<2:continue
                    for i in range(3):
                        z=18.48+i*5.18
                        px,py=point(a,b,ll/2,.06)
                        s.box((px,py,z),(ll,.15,3.34),'city_teal',yaw=atan2(uy,ux))
        if not row[0] and row[2] not in fabric.WATER and row[2][:10] not in g.get('measured',[]):infill(s,row,registry,plan)
    s.registry=registry
    return {row[0]:row for row in g['sites'] if row[0]}

