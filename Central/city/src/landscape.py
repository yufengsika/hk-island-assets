from meshkit import *
import public_piers, western_aprons, queens_road, west_quay
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import Delaunay
from functools import lru_cache
from shapely import affinity as A
@lru_cache(None)
def DEM():
    a=np.load(GEO/'elevation.npz')
    d=gaussian_filter(a['h'].astype('float32').clip(2.8,900),1.28)
    return d,a['x'],a['y']
def grd(xy):
    pp=np.array(xy).reshape(-1,2)
    d,X,Y=DEM()
    x,y=pp.T
    h=map_coordinates(d,((Y-y)/5,(x-X)/5),order=1,mode='nearest')
    # Flatten surveyed pier apron and the engineered Central blocks. Southern hills stay on the DTM.
    reg=np.maximum(np.maximum((-y-236)/112,(abs(x)-630)/222),(y-534)/215)
    # A flat reclaimed shore must stop below the slopes. In particular the old
    # constant plane took 20 m off Graham Street. Feather only outside the ridge.
    west=np.minimum((-x-233.)/243.,(76.-y)/147.)
    reg=np.maximum(reg,west)
    z=np.clip(reg,0,1);z=z*z*(3-2*z)
    # Match the published street section at the setback. Point assignment along
    # each street is inferred; interpolate small local corrections, never grade the tower.
    mask=(x>-664)&(x< -539)&(y>-232)&(y< -118)
    if mask.any():
        a=x[mask];b=y[mask];dh=np.zeros(len(a));wt=np.zeros(len(a))
        for X0,Y0,delta in [(-624.825,-167.035,-.23),(-612.3,-184.7,-1.19),
                (-595.638,-158.634,-.25),(-600.703,-191.854,-.30),
                (-578.1,-168.1,-.71),(-616.41,-174.08,.24),(-591.36,-158.51,.69)]:
            w=np.exp(-((a-X0)**2+(b-Y0)**2)/55.)
            dh+=w*delta;wt+=w
        h[mask]+=dh/np.maximum(1.,wt)
    surface=queens_road.plaza_grade(pp,h*z+(1-z)*3.925)
    # Shun Tak Centre. The coarse samples include a podium return. Limit
    # only the height under the mapped level-one public arcade on reclaimed ground.
    inside=(x<-619)&(x>-889)&(y>274)&(y<377)
    if inside.any():
        a=x[inside];b=y[inside];d=np.full(a.shape,100.)
        run=[(-637.293,302.027),(-642.178,297.244),(-711.695,315.758),(-788.743,336.157),(-861.176,355.017),(-869.343,323.215)]
        for (x0,y0),(x1,y1) in zip(run,run[1:]):
            dx=x1-x0;dy=y1-y0
            t=np.clip(((a-x0)*dx+(b-y0)*dy)/(dx*dx+dy*dy),0.,1.)
            d=np.minimum(d,np.hypot(a-x0-dx*t,b-y0-dy*t))
        t=np.clip((18.-d)/6.,0.,1.)
        surface[inside]-=np.maximum(0.,surface[inside]-4.02)*(t*t*(3.-2.*t))
    return surface
def ground(x,y):return float(grd([(x,y)])[0])
def coast():return [(i,S.orient_polygons(S.Polygon(r[0],r[1:]).buffer(0))) for i,r in read('coast')]
def land():return [p for i,p in coast() if i==2][0]
def grid(bounds,h):
    a,b,c,d=bounds
    if c-a<h or d-b<h:return np.empty((0,2))
    xs,ys=np.meshgrid(np.arange(a+.37*h,c,h),np.arange(b+.47*h,d,h))
    return np.stack([xs.ravel(),ys.ravel()],axis=1)
def terrain(world):
    for j,(i,g) in enumerate(coast()):
        for it,p in enumerate(parts(g)):
            S.prepare(p)
            shore=np.array(p.segmentize(31).exterior.coords)[:-1,:2]
            road=grid(p.bounds,28 if i==2 else 43)
            road=road[S.contains_xy(p,road[:,0],road[:,1])]
            if i==2:
                roads=grid((-820,-830,915,415),9.6);roads=roads[S.contains_xy(p,roads[:,0],roads[:,1])]
                ridge=grid((-2020,-2180,1860,-588),11.28)
                ridge=ridge[S.contains_xy(p,ridge[:,0],ridge[:,1])]
                bank=grid((-12,-580,76,-493),1.019)
                bank=bank[S.contains_xy(p,bank[:,0],bank[:,1])]
                west=grid((-816,-571,-253,64),3.78)
                west=west[S.contains_xy(p,west[:,0],west[:,1])]
                soho=grid((-639,-201,-565,-142),1.69)
                soho=soho[S.contains_xy(p,soho[:,0],soho[:,1])]
                # Preserve DTM grades at the actual hillside stair rails and landings.
                anchors=[]
                for r in read('routes'):
                    if r['tag'].get('highway')!='steps' or len(r['p'])<2:continue
                    path=S.LineString(r['p'])
                    x0,y0,x1,y1=path.bounds
                    if x1< -901 or x0>810 or y0>340 or y1< -788:continue
                    for l in [path,path.offset_curve(-.70),path.offset_curve(.70)]:
                        if not l.is_empty:anchors.append(S.get_coordinates(l.segmentize(1.15)))
                aa=np.vstack(anchors) if anchors else np.zeros((0,2))
                aa=aa[S.contains_xy(p,aa[:,0],aa[:,1])]
                road=np.vstack([road,roads,ridge,bank,west,soho,aa])
            v=np.vstack([shore,road]);n=len(shore)
            f=Delaunay(v).simplices
            center=v[f].mean(axis=1);f=f[S.contains_xy(p,center[:,0],center[:,1])]
            h=grd(v);h[:n]=np.clip(h[:n],2.35,4.18)
            a=np.column_stack((v,h));norms=np.cross(a[f[:,1]]-a[f[:,0]],a[f[:,2]]-a[f[:,0]])
            ff=f[norms[:,2]<0];f[norms[:,2]<0]=ff[:,::-1]
            hd=h[f].mean(axis=1);q=v[f].mean(axis=1)
            w=np.sin(q[:,0]*.014+q[:,1]*.014)+np.cos(q[:,1]*.023)+np.sin(q[:,0]*.0056)
            m=np.where(hd>57+w*11,np.where(w>1.2,3,np.where(w<-.85,4,2)),np.where((hd<5.2)&(i==2),0,1))
            if i==2:m=np.where((q[:,0]>180)&(q[:,0]<430)&(q[:,1]>-166),5,m)
            world.put(('HKI' if i==2 else 'Victoria')+' • terrain %02d-%d'%(j,it),'01 地形 / Elevation',a,f,['WalkGrey','Land','Alpine','Hill','Ridge','Grass'],m,{'data':'LandsD DTM, OSM shoreline','class':'terrain'})
            rim=world.mesh('Sea wall %02d'%j,'01 地形 / Coast')
            for ix,b in enumerate(shore):
                a=shore[ix-1]
                z0,z1=h[ix-1],h[ix]
                rim.quad((*a,-1),(*b,-1),(*b,z1),(*a,z0),'BaseStone')
                if i!=2 or abs(a[0])>670 or a[1]<-110:continue
                dx,dy=b-a;d=hypot(dx,dy)
                if d<.45:continue
                nx,ny=dy/d,-dx/d;mx=(a[0]+b[0])/2;my=(a[1]+b[1])/2
                u=(mx-pier0[0])*cos(pierR)+(my-pier0[1])*sin(pierR)
                isEntry=abs(u)<23 or any(abs(mx-x)<20 for x in [-270,-175,-81,15,110,294])
                z=4.095;rim.box((mx,my,3.99),(d+.07,.49,.22),'Stone',atan2(dy,dx))
                for a0,b0 in [(2.18,2.63),(2.68,3.10),(3.13,3.59),(3.62,3.87)]:
                    for u in np.linspace(0,d,max(2,int(d/2.64)+1))[:-1]:
                        sw=d/max(1,int(d/2.64));f=(u+sw/2)/d
                        rim.box((a[0]+dx*f+nx*.053,a[1]+dy*f+ny*.053,.5*(a0+b0)),(max(.02,sw-.022),.148,b0-a0),'Cliff' if u%3<2 else 'BaseStone',atan2(dy,dx))
                if isEntry or public_piers.replaces_rail(mx,my) or western_aprons.replaces_rail(mx,my) or west_quay.replaces_rail(mx,my):continue
                for hh in [.34,.68,1.056]:
                    rim.pipe((*a,z+hh),(*b,z+hh),.029 if hh>1 else .018,'Marine',7,cap=False)
                for u in np.linspace(0,1,max(2,int(d/1.6)+1))[:-1]:
                    x,y=a+(b-a)*u
                    rim.pipe((x,y,z),(x,y,z+1.06),.041,'Marine',7)
            rim.done()
def water(world):
    # The animation of the near-water grid lives in the pier asset. Do not overlay two water surfaces.
    near=S.Polygon([pxy(x,y)[:2] for x,y in [(-41,-39),(41,-39),(41,135),(-41,135)]])
    s=S.box(-4730,-2720,4780,4090)
    g=s.difference(near)
    p=np.vstack([grid(s.bounds,103),grid((-1110,0,1270,1460),19.8),
                 grid((-450,110,620,598),4.55),grid((90,130,393,450),1.94),S.get_coordinates(s),
                 S.get_coordinates(near.segmentize(1.1))])
    p=p[~S.contains_xy(near,p[:,0],p[:,1])]
    p=np.unique(p.round(4),axis=0);tri=Delaunay(p).simplices
    cent=p[tri].mean(axis=1)
    tri=tri[~S.contains_xy(near,cent[:,0],cent[:,1])]
    x,y=p.T
    a=np.column_stack((x,y,np.ones_like(x)*1.4))
    world.put('Victoria Harbour • Outer swell','02 維港 / Water',a,tri,['Harbour'],np.zeros(len(tri),np.uint16),{'class':'sea','opening':'P7 • floating origin'})
    # close water in the web build, since dynamic shape keys are native to Blender
    u,v=np.meshgrid(np.linspace(-41,41,97),np.linspace(-39,135,197))
    sel=np.arange(u.size,dtype=np.uint32).reshape(u.shape)[:-1,:-1].ravel()
    a=np.array([pxy(x,y,-2.70) for x,y in zip(u.ravel(),v.ravel())])
    f=np.concatenate([np.stack([sel,sel+1,sel+98],axis=1),np.stack([sel,sel+98,sel+97],axis=1)])
    world.put('Victoria Harbour • P7 web tide','02 維港 / Water',a,f,['Harbour'],np.zeros(len(f),np.uint16),{'web':True,'class':'sea'})
if __name__=='__main__':
    world=Pack('island');terrain(world);water(world);world.write()

