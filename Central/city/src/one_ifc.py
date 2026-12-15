"""One IFC / Hong Kong Station. Geometry in metres, Z in mPD.

Reference frames
  LandsD F1 42..128 mPD slice, 3421916245 drop-off and 3432516207 junction.
  OSM 774929920 + 768584577 (Harbour View St drive), 364280155 (L1).
  https://ifc.com.hk/en/office/location/
  https://ifc.com.hk/en/office/one-ifc-services/
  https://ifc.com.hk/en/assets/images/office/bg-one-services.jpg
  https://ifc.com.hk/en/office/office-leasing/
  https://ifc.com.hk/media/files_mf/floorplan_tc.pdf
  https://www.mtr.com.hk/archive/en/services/layouts/hok.pdf

The ground vehicle arrival follows the measured recessed arcade. The station
retail threshold and public stair are an inferred connection to the mapped
L1 passage, NOT a claimed MTR exit, paid concourse or platform. The L1 fit-out,
lift assignment and sample tenant suite are original. 23/F is a representative
level registered to the existing facade datum, not a surveyed floor number.
"""
from math import sin,cos,atan2,pi,tau,hypot,ceil
import numpy as np
import shapely as S
from shapely import affinity as AF
from meshkit import angle,mxy,table,parts

TURN=atan2(-9.04,24.086)
ORG=(-131.765,-72.266)
R=np.array([[cos(TURN),sin(TURN)],[-sin(TURN),cos(TURN)]])
G,ST,L=4.131,4.115,9.875
Z=36.6+18*(194.8-36.6)/39+.417
GL0,GL1=Z+.244,Z+2.694
ENTRY=-104.178378
# Street-axis vertices. Keep the short return near the south end.
ARC=((-123.479,-67.485),(-122.994,-69.268),(-122.348,-70.995),
     (-121.543,-72.655),(-120.587,-74.232),(-119.487,-75.714),
     (-118.256,-77.090),(-116.902,-78.344),(-115.437,-79.466),
     (-113.877,-80.445),(-112.229,-81.275),(-110.510,-81.952),
     (-108.738,-82.462),(-107.208,-82.930))
LARC=((-105.025,-71.530),(-105.358,-76.312),(-106.303,-80.777),
      (-108.111,-85.085),(-109.036,-86.475))
# Survey in tower axes. Full stepped corners, including shallow curved returns.
PLATE=(
    (25.848,-12.863),(25.847,12.914),(23.334,12.914),(23.334,17.353),
    (19.921,17.353),(19.123,18.291),(18.262,19.173),(17.341,19.99),
    (17.341,23.361),(12.839,23.371),(12.84,25.877),(-12.887,25.878),
    (-12.888,23.361),(-17.359,23.361),(-17.358,19.989),(-18.497,18.966),
    (-19.193,18.281),(-20.036,17.351),(-23.357,17.351),(-23.358,12.913),
    (-25.867,12.913),(-25.867,-12.852),(-23.307,-12.851),(-23.306,-17.298),
    (-20.034,-17.298),(-19.195,-18.235),(-18.302,-19.119),(-17.357,-19.95),
    (-17.357,-23.266),(-12.887,-23.265),(-12.886,-25.874),(12.841,-25.873),
    (12.841,-23.311),(17.297,-23.311),(17.298,-19.988),(18.419,-18.937),
    (19.295,-18.036),(19.954,-17.312),(23.309,-17.313),(23.309,-12.864))

def _loc(a):
    return tuple((np.asarray(a)-ORG)@R.T)
def _street(a):
    return tuple(np.asarray(a)@R+ORG)

def cut_one(k,v,f,mi,excise):
    """Called after toaxis, prior to shading. All returned v are in street axes."""
    if k=='F1':
        return excise(v,f,mi,(-161.,-102.,GL0),(-102.,-42.8,GL1))
    if k not in ('3432516207','3421916245'):
        return v,f,mi
    if k=='3432516207':
        # Eastern bridge and the five verified southern returns along the station.
        for lo,hi in [((98.,-58.17,9.78),(141.5,-51.2,13.30)),
                      ((62.45,-74.6,9.86),(66.55,-72.5,13.68)),
                      ((-78.83,-74.4,9.86),(-74.67,-71.95,13.68)),
                      ((-44.38,-74.4,9.86),(-40.22,-71.95,13.68)),
                      ((-7.63,-74.4,9.86),(-3.47,-71.95,13.68)),
                      ((26.,-74.6,9.86),(30.,-72.5,13.68))]:
            v,f,mi=excise(v,f,mi,lo,hi)
    # West junction with 728778430. The bridge continues on the east
    # side of the x=-103.00 section; its existing centreline stays clear.
    v,f,mi=excise(v,f,mi,(-108.45,-67.65,9.735),(-94.,-62.71,13.30))
    if k=='3421916245':
        # Select only the upright single-storey glazed ribbon, not the drum
        # column in the drop-off or its slab. Tolerate a sub-cm reprojection.
        arc=np.zeros(len(v),dtype=bool)
        for x,y in ARC:
            arc|=((v[:,0]-x)**2+(v[:,1]-y)**2)<.012**2
        zs=v[f,2]
        rem=arc[f].all(1)&(abs(zs.min(1)-4.119)<.014)&(abs(zs.max(1)-8.91)<.014)
        f,mi=f[~rem],mi[~rem]
        # First-floor curtain opening, confined to the five sampled returns.
        v,f,mi=excise(v,f,mi,(-109.038,-86.474,L+.187),(-104.95,-71.531,L+4.405))
    # Two measured skins meet here, roughly 76 mm apart. Cut both at once
    # on their actual orientation. No check-in hall or track-level alteration.
    v=v.copy()
    v[:,:2]=(v[:,:2]-ORG)@R.T
    for lo,hi in [((10.58,16.35,9.05),(16.01,26.03,13.36)),
                  ((16.01,16.35,5.51),(20.65,24.8,13.36))]:
        v,f,mi=excise(v,f,mi,lo,hi)
    v[:,:2]=v[:,:2]@R+ORG
    return v,f,mi

def _materials():
    table([
        ('OI_Cloud','eeeae0',.52,.03,0,1,'stone'),
        ('OI_Rice','e2d8c3',.28,.08,0,1,'stone',.31),
        ('OI_Pearl','d6cbb7',.31,.08,0,1,'stone',.29),
        ('OI_Trav','c2b8a5',.39,.06,0,1,'stone',.17),
        ('OI_Grain','978571',.46,.08,0,1,'stone'),
        ('OI_Grout','766a58',.49,.06),
        ('OI_Cold','9ca6a6',.51,.09,0,1,'tiles'),
        ('OI_Jade','314b48',.21,.24,0,1,'stone',.27),
        ('OI_Clear','94b7b7',.11,.11,0,.15,'glass',.54),
        ('OI_Ice','739eaa',.14,.18,0,.23,'glass',.58),
        ('OI_Mint','456e6c',.21,.24,.03,.59,'glass',.41),
        ('OI_Pattern','c4d6ce',.31,.12,0,.58,'glass',.18),
        ('OI_Dark','21282a',.34,.17),
        ('OI_Wire','151919',.58,.05),
        ('OI_Glue','414646',.53,.12),
        ('OI_Silver','b9c3c3',.21,.83,0,1,'metal',.31),
        ('OI_Satin','938d80',.28,.65),
        ('OI_Gold','bf9a66',.24,.78,0,1,'metal',.25),
        ('OI_Bronze','816347',.33,.69),
        ('OI_Ginger','5f4837',.37,.55),
        ('OI_Oak','ac805b',.47,.05),
        ('OI_Walnut','704c35',.38,.04),
        ('OI_Deep','49342a',.47,.04),
        ('OI_Lamp','fff4d9',.24,.04,1.18),
        ('OI_Cove','ffcf82',.27,.02,.95),
        ('OI_Cool','e2f3ff',.28,.04,.78),
        ('OI_Status','98eed6',.24,.06,.81),
        ('OI_Slate','2b444d',.65,.03),
        ('OI_Felt','5c686a',.86,.02),
        ('OI_Linen','89847d',.81,.01),
        ('OI_Pile','777974',.84,.01),
        ('OI_Bark','695648',.75,.02),
        ('OI_Grass','355a40',.62,.01),
        ('OI_Leaf','658952',.59,.01),
        ('OI_Clay','9e6248',.61,.05),
        ('OI_Paper','e2e4db',.77,.01),
        ('OI_LCD','192d37',.19,.14,.04,1,'',.29),
        ('OI_LightOak','d2b28c',.39,.08),
        ('OI_Blind','d4d2c8',.7,.01,0,.51,'glass',.03)])

def _vec(a,t=0):
    return [round(-sin(a)*cos(t)-cos(a)*sin(t),7),
            round(cos(a)*cos(t)-sin(a)*sin(t),7)]

class _Frame:
    def __init__(self,w,out,o,yaw,layer):
        self.w,self.out,self.o,self.a,self.layer=w,out,o,yaw,layer
        self.c,self.s=cos(yaw),sin(yaw)
    def xyz(self,x,y,z):
        return [round(float(self.o[0]+x*self.c-y*self.s),5),
                round(float(self.o[1]+x*self.s+y*self.c),5),round(float(z),5)]
    def mesh(self,k,pivot=None):
        a={'rig':k,'pivot':self.xyz(*pivot)} if pivot is not None else {}
        return self.w.mesh(k,self.layer,self.o,self.a,**a)
    def polys(self,g):
        def loop(r):
            return [self.xyz(x,y,0)[:2] for x,y in list(r.coords)[:-1]]
        return [[loop(p.exterior)]+[loop(x) for x in p.interiors] for p in parts(g) if p.area>.00005]
    def floor(self,key,name,level,z,g):
        d={'id':key,'label':name,'level':level,'z':round(z,5),'areas':self.polys(g),'blocks':[]}
        self.out['floors'].append(d)
        return d
    def block(self,d,g):
        d['blocks'].extend(self.polys(g))
    def path(self,z,*ps):
        self.out['paths'].append([self.xyz(*p,z) if len(p)==2 else self.xyz(*p) for p in ps])
    def seat(self,d,x,y,z,r):
        self.out['seats'].append({'id':d['id'],'at':self.xyz(x,y,z),'yaw':round(self.a+r,7)})
    def slope(self,d,a,b,width):
        self.out['slopes'].append({'id':d['id'],'label':d['label'],'level':d['level'],
            'from':self.xyz(*a),'to':self.xyz(*b),'width':width})

def _pair(a,b):
    return ((a[0]+b[0])*.5,(a[1]+b[1])*.5)
def _at(a,b,t):
    return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def _length(a,b):
    return hypot(a[0]-b[0],a[1]-b[1])
def _chain(q,closed=False):
    return zip(q,q[1:]+q[:1] if closed else q[1:])
def _off(p,a,x,y):
    return (p[0]+x*cos(a)-y*sin(a),p[1]+y*cos(a)+x*sin(a))
def _shape(p,a,w,d):
    return S.Polygon([_off(p,a,x*w/2,y*d/2) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))])
def _bar(m,a,b,z,w,h,k):
    m.bar((*a,z),(*b,z),w,h,k)
def _post(m,p,z0,z1,r,k,n=12):
    m.pipe((*p,z0),(*p,z1),r,k,n)
def _tile(m,g,z,dx,dy,ks,j=.006):
    m.panel(g,z-.006,'OI_Grout')
    a,b,c,d=g.bounds
    for i in range(int(a//dx),ceil(c/dx)):
        for t in range(int(b//dy),ceil(d/dy)):
            rect=S.box(i*dx+j*.5,t*dy+j*.5,(i+1)*dx-j*.5,(t+1)*dy-j*.5)
            pg=g.intersection(rect)
            if pg.area>.0001:
                m.panel(pg,z,ks[(i*73+t*107+i*t*11)%len(ks)])

def _glass(m,a,b,z,top,kind='OI_Clear',d=1.52,post='OI_Satin',mark=False):
    n=max(1,round(_length(a,b)/d))
    rot=atan2(b[1]-a[1],b[0]-a[0])
    for i in range(n):
        p,q=_at(a,b,i/n),_at(a,b,(i+1)/n)
        m.quad((*p,z),(*q,z),(*q,top),(*p,top),kind)
        if mark:
            for off,h in ((1.096,.014),(1.138,.031),(1.205,.006)):
                _bar(m,p,q,z+off,.012,h,'OI_Pattern')
        m.box((*p,(z+top)*.5),(.042,.116,top-z),post,rot)
    for h in (z+.032,top-.038):
        _bar(m,a,b,h,.126,.066,post)
def _wall(m,a,b,z,top,kind='OI_Rice',d=1.27):
    h=top-z
    n=max(1,round(_length(a,b)/d))
    _bar(m,a,b,z+h*.5,.112,h,'OI_Grout')
    for i in range(n):
        dx=.004/_length(a,b)
        p,q=_at(a,b,i/n+dx),_at(a,b,(i+1)/n-dx)
        _bar(m,p,q,z+.182+(h-.417)*.5,.139,h-.417,kind)
    _bar(m,a,b,z+.083,.152,.156,'OI_Bronze')
    _bar(m,a,b,top-.118,.174,.184,'OI_Cloud')
    _bar(m,a,b,top-.226,.147,.027,'OI_Cove')
def _soffit(m,a,b,z):
    _bar(m,a,b,z-.08,.146,.154,'OI_Cloud')
    _bar(m,a,b,z-.161,.089,.018,'OI_Grain')
    _bar(m,_at(a,b,.06),_at(a,b,.94),z-.17,.061,.018,'OI_Lamp')

def _portal(f,d,m,key,a,b,z,top,width):
    """A telescoping pair. Leaves run behind fixed glass and return pilasters."""
    p=_pair(a,b)
    n=atan2(b[1]-a[1],b[0]-a[0])
    def point(x,y=0):return _off(p,n,x,y)
    def loc(x,y,h):return (*point(x,y),z+h)
    def box(x,y,h,w,l,t,k):m.box(loc(x,y,h),(w,l,t),k,n)
    half=_length(a,b)*.5
    w=width*.5
    for side in (-1,1):
        q=point(side*w)
        end=point(side*half)
        _glass(m,q,end,z,z+2.735,'OI_Clear',1.32,'OI_Bronze',True)
        f.block(d,S.LineString([q,end]).buffer(.055))
        box(side*w,0,1.39,.068,.178,2.78,'OI_Gold')
    _glass(m,a,b,z+2.88,top,'OI_Clear',1.27,'OI_Gold')
    box(0,0,2.786,2*half,.268,.214,'OI_Bronze')
    box(0,.125,2.81,half*1.99,.04,.061,'OI_Gold')
    box(0,.156,2.67,.267,.106,.059,'OI_Dark')
    box(0,.208,2.673,.046,.018,.012,'OI_Status')
    box(0,-.097,.003,2*half,.186,.009,'OI_Satin')
    for off in (-.061,-.117):
        box(0,off,.008,half*1.98,.011,.004,'OI_Glue')
    panels=[]
    for s in (-1,1):
        name=key+('_L' if s<0 else '_R')
        pivot=loc(s*w/2,-.132,0)
        leaf=f.mesh(name,pivot)
        def piece(x,y,h,dx,dy,dz,k):
            leaf.box(loc(x,y,h),(dx,dy,dz),k,n)
        mid=s*(w*.5+.0025)
        piece(mid,-.132,1.331,w-.028,.018,2.53,'OI_Clear')
        for x in (s*.025,s*(w-.014)):
            piece(x,-.132,1.338,.035,.054,2.641,'OI_Gold')
        for h in (.073,2.599):
            piece(mid,-.132,h,w-.009,.068,.119,'OI_Bronze')
        for h in (1.096,1.147):
            piece(mid,-.132,h,w-.02,.021,.022,'OI_Pattern')
        leaf.done()
        delta=s*(w+.027)
        panels.append({'rig':name,'delta':[round(delta*cos(f.a+n),6),round(delta*sin(f.a+n),6),0.]})
    f.out['doors'].append({'id':key,'at':f.xyz(*loc(0,-.132,0)),'panels':panels})

def _elevator(m,x,y,z,side=1,active=False):
    # side = +1 on the north side of a corridor, surfaces face south
    def b(X,Y,H,W,D,T,K):
        m.box((x+X,y-side*Y,z+H),(W,D,T),K)
    b(0,.028,1.187,1.83,.059,2.374,'OI_Wire')
    for s in (-1,1):
        b(.367*s,.076,1.133,.721,.061,2.266,'OI_Satin')
        for j in (0,1):
            b(s*(.492+.032*j),.11,1.133,.007,.008,2.236,'OI_Bronze')
        b(.784*s,.097,1.159,.108,.208,2.318,'OI_Bronze')
        b(.839*s,.202,1.159,.019,.012,2.318,'OI_Gold')
        b(.882*s,.136,1.183,.052,.115,2.366,'OI_Ginger')
    b(0,.124,2.313,1.696,.158,.09,'OI_Gold')
    b(0,.144,.008,1.573,.272,.014,'OI_Silver')
    b(0,.156,2.45,.383,.079,.119,'OI_Dark')
    for s in (-1,1):
        m.bar((x+.046*s,y-side*.199,z+2.429),(x,y-side*.199,z+2.479),
              .012,.013,'OI_Status' if active else 'OI_Satin')
    b(.966,.126,1.083,.158,.107,.411,'OI_Bronze')
    b(.966,.184,1.084,.099,.017,.243,'OI_Dark')
    for h in (1.028,1.14):
        m.pipe((x+.966,y-side*.194,z+h),(x+.966,y-side*.201,z+h),
               .025,'OI_Status' if active else 'OI_Silver',10)

def _ifc_car(f,d,m,z,stop,slot,back):
    # Main passenger car, centred on the same surveyed tower axes at G, L1
    # and 23F. The outer reveal on each floor belongs to its own landing.
    x,y=5.74,-4.15
    yaw=0.
    door=(.71,2.263,2.572,2.573)
    C=1.29
    metal,heel,tint,dark='OI_Silver','OI_Bronze','OI_Gold','OI_Dark'
    stone,base='OI_Trav','OI_Jade'
    floor,ceiling,reflect='OI_Pearl','OI_Cloud','OI_Satin'
    timber='OI_Oak'
    light,status='OI_Cove','OI_Status'
    def sidefinish(i):return ('OI_Walnut','OI_Oak','OI_Rice','OI_Oak','OI_Walnut')[i]
    buttons=(('G','G'),('L1','L1'),('23','23'))
    prefix='ONE_CAR_'
    def pt(i,j,h):return x+i,y+j,z+h
    def cube(i,j,h,w,d,t,k):m.box(pt(i,j,h),(w,d,t),k)
    def move(q):return [round(f.c*q,7),round(f.s*q,7),0.]
    def world(i,j,h):return f.xyz(*pt(i,j,h))
    def new_leaf(tag,p):return f.mesh(tag,p)
    # The aperture, the door pocket, and the inner return are three
    # distinct planes. A closed pair occupies v=.084 and slides entirely
    # between the two fixed returns, without sweeping through the jamb.
    a,clear,depth,H=door
    sill=.006
    leafkey=prefix+stop['id']
    panels=[]
    travel=a+.027
    reach=2*a+.048
    assert reach<slot-.012 and (depth+.075)<back
    for s in (-1,1):
        tag=leafkey+('_L' if s<0 else '_R')
        u=s*(a*.5+.009)
        moving=new_leaf(tag,pt(u,.084,0.))
        def plate(i,j,h,w,d,t,k):
            moving.box(pt(i,j,h),(w,d,t),k,yaw)
        b=clear-.021
        plate(u,.084,b*.5+.013,a+.012,.054,b,metal)
        for q in (-1.,1.):
            face=.084+q*.0285
            plate(u,face,.103,a+.006,.004,.094,heel)
            plate(u,face,clear-.118,a-.031,.004,.039,heel)
            # Fine fluting at the opening edge is built on both faces.
            for offset in (.045,.063,.105):
                plate(s*offset,face,b*.5+.012,.006,.005,b-.039,tint)
            plate(s*(a-.049),face,clear*.5,.009,.005,clear-.05,heel)
        plate(s*.0025,.084,clear*.5,.005,.057,clear-.049,dark)
        moving.done()
        panels.append(dict(rig=tag,delta=move(s*travel)))
    # Fixed reveals. The outer cheeks are in front of the moving leaves;
    # the inner cabinet begins behind them. All heights are sill-relative.
    for s in (-1.,1.):
        w=slot-a
        cube(s*(a+.5*w),-.046,H*.5,w,.128,H,stone)
        cube(s*(a+.5*w),.174,H*.5,w,.068,H,heel)
        cube(s*(a+.053),-.121,clear*.5,.102,.162,clear,tint)
        cube(s*(a+.112),-.193,clear*.5,.019,.025,clear,metal)
        cube(s*(a+.018),-.017,clear*.5,.036,.084,clear,metal)
        cube(s*(a+.034),.207,clear*.5,.069,.062,clear,metal)
        cube(s*(a+.136),.215,1.15,.121,.014,2.29,tint)
        cube(s*(slot-.018),.08,H*.5,.035,.136,H,dark)
    cube(0.,.044,(H+clear)*.5,2*a,.321,H-clear,heel)
    cube(0.,-.153,clear+.039,2*a+.217,.109,.078,tint)
    cube(0.,-.113,clear+.003,2*a-.043,.081,.019,light)
    cube(0.,.196,clear+.029,2*a+.141,.095,.062,metal)
    cube(0.,-.011,sill-.014,2*a+.012,.436,.028,metal)
    for y0 in (-.107,-.073,.024,.067,.105,.157,.193):
        cube(0.,y0,sill,2*a-.014,.01,.003,dark)
    # Six millimetre flush steel sill over the finished landing. The car
    # floor meets the inner edge with no co-planar material overlap.
    # A sealed car, including the rear of the door pocket. Front running
    # joint at .13 is kept empty up to the top of both moving leaves.
    for s in (-1.,1.):
        cube(s*(C+slot)*.5,(depth+.208)*.5,H*.5,slot-C,depth-.208,H,dark)
    cube(0.,(depth+back)*.5,H*.5,slot*2,back-depth,H,dark)
    cube(0.,(depth+.207)*.5,-.052,2*C,depth-.207,.11,base)
    cube(0.,(depth+.207)*.5,.003,2*C-.006,depth-.207,.006,floor)
    for s in (-1.,1.):
        cube(s*(C-.129),(depth+.207)*.5,.007,.025,depth-.426,.003,tint)
    for wall in (.321,depth-.123):
        cube(0,wall,.007,2*C-.228,.031,.003,tint)
    for s in (-1.,1.):
        cube(s*(C-.024),(depth+.208)*.5,.104,.049,depth-.214,.207,heel)
        cube(s*(C-.026),(depth+.208)*.5,.215,.053,depth-.214,.022,tint)
        for i in range(5):
            step=(depth-.241)/5
            cy=.219+(i+.5)*step
            cube(s*(C-.018),cy,H*.5+.081,.036,step-.013,H-.304,sidefinish(i))
            if i:
                cube(s*(C-.038),cy-step*.5,H*.5+.081,.011,.012,H-.308,tint)
        # Only the far half of the control wall has a grab bar.
        low=1.292 if s>0 else .411
        for y0 in (low+.077,depth-.32):
            m.pipe(pt(s*(C-.028),y0,.903),pt(s*(C-.123),y0,.903),.016,metal,8)
        m.pipe(pt(s*(C-.119),low,.903),pt(s*(C-.119),depth-.247,.903),.023,tint,12)
        for y0 in (low,depth-.247):
            m.pipe(pt(s*(C-.12),y0,.903),pt(s*(C-.035),y0,.903),.023,tint,10)
    # Rear panels and full-width rail. Avoid unlit, perfectly black corners.
    cube(0.,depth-.033,.108,2*C-.068,.067,.217,heel)
    for i in range(5):
        pitch=(2*C-.083)/5
        u=(i-2)*pitch
        cube(u,depth-.028,.61,pitch-.013,.055,.787,base if i%2 else timber)
        cube(u,depth-.031,(1.021+H-.11)*.5,pitch-.013,.061,H-1.131,
             reflect if i in (1,2,3) else timber)
        if i<4:cube(u+pitch*.5,depth-.052,H*.5+.044,.011,.023,H-.344,tint)
    for y0 in (.224,.997,1.044,H-.134):
        cube(0.,depth-.065,y0,2*C-.078,.03,.022,tint)
    for u in (-C+.33,0.,C-.33):
        m.pipe(pt(u,depth-.061,.899),pt(u,depth-.169,.899),.018,heel,9)
    m.pipe(pt(-C+.177,depth-.169,.899),pt(C-.177,depth-.169,.899),.023,tint,12)
    # A dropped luminous raft and slotted perimeter air returns.
    mid=(depth+.208)*.5
    cube(0.,mid,H+.034,2*C+.003,depth-.208,.069,base)
    cube(0.,mid,H-.028,2*C-.077,depth-.285,.061,heel)
    cube(0.,mid,H-.078,2*C-.383,depth-.596,.062,ceiling)
    for s in (-1.,1.):
        cube(s*(C-.139),mid,H-.085,.069,depth-.557,.031,light)
        cube(0.,mid+s*(depth-.49)*.5,H-.085,2*C-.218,.072,.028,light)
        for j in range(3):
            cube(s*(C-.327+j*.034),mid,H-.111,.014,depth-.817,.007,dark)
        for q in (-1.,1.):
            u=s*(C-.483);v=mid+q*.58
            m.pipe(pt(u,v,H-.103),pt(u,v,H-.124),.071,tint,12)
            m.pipe(pt(u,v,H-.123),pt(u,v,H-.129),.052,light,12)
    # Tactile call panel. The two registers are visible in the corridor and
    # from inside the cabin, with the actual stop level rendered as inlay.
    bars=((0,1,1,1),(1,1,1,0),(1,0,1,-1),(1,-1,0,-1),
          (0,-1,0,0),(0,0,0,1),(0,0,1,0))
    letters={'G':'acdefg','0':'abcdef','1':'bc','2':'abdeg','3':'abcdg',
             '5':'acdfg','L':'def','F':'aefg'}
    def legend(code,u,v,h,t,where=0,colour=None):
        def mark(i,j):
            a0=t*(i-.5+(k0-.5*len(code)+.5)*1.425);z0=h+j*t
            if where==1:return pt(u,v+a0,z0)
            return pt(u+(a0 if where==0 else -a0),v,z0)
        for k0,ch in enumerate(code):
            for bit,(i,j,k1,l1) in zip('abcdefg',bars):
                if bit in letters[ch]:
                    m.bar(mark(i,j),mark(k1,l1),t*.207,t*.207,colour or status)
    active=next((i for i,(name,_) in enumerate(buttons) if name==stop['level']),0)
    mark=buttons[active][1];indicator=clear+.147
    for face,sgn,view in ((-.16,-1.,0),(.247,1.,2)):
        cube(0.,face,indicator,.508,.064,.119,dark)
        legend(mark,0.,face+.039*sgn,indicator,.042,view)
        sign=1. if active!=len(buttons)-1 else -1.
        for e in (-1.,1.):
            m.bar(pt(-.155+e*.037,face+.039*sgn,indicator-.016*sign),
                  pt(-.155,face+.039*sgn,indicator+.019*sign),.011,.011,status)
    call=a+.289
    cube(call,-.136,1.166,.184,.077,.523,heel)
    cube(call,-.178,1.166,.137,.011,.408,dark)
    for s in (-1.,1.):
        h=1.163+s*.079
        m.pipe(pt(call,-.182,h),pt(call,-.197,h),.046,metal,14)
        m.pipe(pt(call,-.196,h),pt(call,-.201,h),.037,heel,14)
        for e in (-1.,1.):
            m.bar(pt(call+e*.02,-.203,h-s*.009),pt(call,-.203,h+s*.012),.006,.006,status)
    cube(C-.055,.804,1.173,.052,.427,1.254,heel)
    cube(C-.085,.804,1.173,.014,.376,1.183,metal)
    cube(C-.101,.804,1.562,.021,.319,.245,dark)
    legend(mark,C-.116,.804,1.577,.061,1)
    for j in range(7):
        cube(C-.096,.804,1.407+j*.011,.009,.173,.004,dark)
    controls=[]
    for i,(name,code) in enumerate(buttons):
        h=1.011+i*.134
        m.pipe(pt(C-.088,.775,h),pt(C-.114,.775,h),.048,tint,16)
        m.pipe(pt(C-.113,.775,h),pt(C-.118,.775,h),.039,status if i==active else heel,16)
        legend(code,C-.122,.775,h,.018,1,dark if i==active else light)
        for rx in range(2):
            for ry in range(3):
                if (i+rx*2+ry)%3!=2:
                    v=.868+rx*.014
                    m.pipe(pt(C-.091,v,h-.014+ry*.014),pt(C-.098,v,h-.014+ry*.014),.004,heel,6)
        controls.append({'level':name,'at':world(C-.122,.775,h)})
    for s in (-1.,1.):
        v=.803+s*.079
        m.pipe(pt(C-.087,v,.851),pt(C-.114,v,.851),.046,heel,16)
        for e in (-1.,1.):
            for k1 in (-1.,1.):
                m.bar(pt(C-.116,v+e*(.016-.01*s),.851+.019*k1),
                      pt(C-.116,v+e*(.016+.01*s),.851),.005,.005,light)
    stop.update(cabin=world(0.,mid,0.),panels=panels,
                plane=world(0.,.084,0.),clear=[2*a,clear],
                controls=controls,call=world(call,-.205,1.166))
    # One animated pair per landing. Keep it out of the general proximity
    # doors table so dispatch, occupancy and travel own the actuator.
    stop.update(insideAt=stop['cabin'],threshold=stop['plane'],door=leafkey,
                cabWidth=round(2*C,4),cabDepth=round(depth-.208,4),clearWidth=2*a)

def _bank(f,d,m,z,top):
    # Main guest car at exactly the same centre on all three floors.
    core=S.box(.45,-4.15,10.14,-.48)
    face=core.buffer(-.376).buffer(.376,quad_segs=7)
    slot,back=1.526,2.838
    opening=S.box(5.74-slot,-4.385,5.74+slot,-4.15+back)
    m.extrude(face.difference(opening),z,top,'OI_Trav')
    m.extrude(face.intersection(opening),z+2.573,top,'OI_Trav')
    m.extrude(face.buffer(.046).difference(opening),z+.025,z+.146,'OI_Ginger')
    m.extrude(face.buffer(.135).difference(opening),top-.34,top-.304,'OI_Cove')
    m.extrude(face.buffer(.168).difference(opening),top-.292,top-.035,'OI_Cloud')
    for x in (2.69,8.79):_elevator(m,x,-4.15,z)
    stop={'id':d['id'],'level':d['level'],'at':f.xyz(5.74,-5.54,z),'facing':_vec(f.a)}
    _ifc_car(f,d,m,z,stop,slot,back)
    # Remove only the usable car, not the whole shaft, from the wall mask.
    # The 17 cm setback accounts for rails and timber returns. Player radius
    # is applied by the runtime, not baked into the clear opening twice.
    half=stop['clearWidth']*.5-.006
    inner=stop['cabWidth']*.5-.171
    throat=S.box(5.74-half,-4.15-.44,5.74+half,-4.15+.337)
    car=S.box(5.74-inner,-4.15+.254,5.74+inner,-4.15+.208+stop['cabDepth']-.174)
    free=throat.union(car)
    f.block(d,face.buffer(.118).difference(free))
    for x in (1.167,4.212,7.268,9.86):
        count=7 if x<9 else 3
        for j in range(count):
            m.box((x+(j-(count-1)*.5)*.088,-4.23,z+(top-z-.35)*.5),
                  (.044,.112,top-z-.373),'OI_Bronze')
    for s in (-1,1):
        for j in range(12):
            x=.824 if s<0 else 9.764
            a=(j+.5)*pi/24
            m.box((x+.433*cos(a)*s,-3.774-.433*sin(a),(top+z-.34)/2),
                  (.098,.027,top-z-.395),'OI_Bronze',-a if s>0 else a)
    for i in range(8):
        m.box((1.138+i*1.182,-.437,(top+z-.225)/2),
              (1.17,.094,top-z-.489),'OI_Rice')
    return stop

def _palm(f,d,m,x,y,z,h,seed):
    f.block(d,S.Point(x,y).buffer(.338,quad_segs=5))
    m.pipe((x,y,z+.022),(x,y,z+.54),.218,'OI_Jade',18,.301)
    _post(m,(x,y),z+.51,z+.548,.308,'OI_Satin',18)
    _post(m,(x,y),z+.548,z+.557,.279,'OI_Bark',18)
    for i in range(11):
        a=i*2.40+seed
        t=h*(.51+.046*(i%8))
        tip=_off((x,y),a,h*(.145+.019*(i%4)),0)
        u=_off((x,y),a,.12,0)
        v=_off((x,y),a,h*.087,0)
        m.pipe((*u,z+.557),(*v,z+.53+t*.62),.013,'OI_Grass',5,.009)
        base=(*v,z+.53+t*.62)
        shoulders=(*_at(v,tip,.63),z+.59+t)
        for s in (-1,1):
            p=(*_off(shoulders[:2],a,0,s*.066),shoulders[2]-.056)
            m.tri(base,p,shoulders,'OI_Grass' if s>0 else 'OI_Leaf')
            m.tri(shoulders,p,(*tip,z+.49+t*.8),'OI_Leaf' if s>0 else 'OI_Grass')

def _desk(f,d,m,x,y,z,w,conference=False):
    v=.95 if not conference else 1.26
    shape=S.box(x-w/2,y-v/2,x+w/2,y+v/2).buffer(-.171).buffer(.171,quad_segs=6)
    f.block(d,shape)
    m.extrude(shape.buffer(-.119),z,z+.099,'OI_Dark')
    m.extrude(shape.buffer(-.082),z+.1,z+.135,'OI_Cove')
    m.extrude(shape.buffer(-.057),z+.138,z+.777,'OI_Walnut')
    m.extrude(shape,z+.779,z+.837,'OI_Rice')
    for j in range(int((w-.43)/.068)):
        xx=x-w*.5+.23+j*.068
        m.box((xx,y+v/2-.033,z+.457),(.029,.068,.607),'OI_Oak')
    if not conference:
        for j in range(3):
            m.box((x+.41+.012*j,y-.175,z+.848+j*.01),(.33,.224,.009),'OI_Paper',.16*j)
        m.box((x-.37,y-.063,z+.926),(.139,.15,.204),'OI_Satin')
        m.box((x-.37,y-.038,z+1.144),(.511,.058,.305),'OI_Dark')
        m.box((x-.37,y-.068,z+1.144),(.477,.006,.271),'OI_LCD')
        m.box((x-.37,y-.311,z+.851),(.423,.138,.021),'OI_Glue')
        m.box((x,y+v*.44,z+.952),(w-.51,.12,.246),'OI_Trav')
        m.box((x,y+v*.44,z+1.099),(w-.405,.17,.05),'OI_Jade')

def _chair(f,d,m,x,y,z,r=0,work=False,computer=False):
    H=.474 if work else .45
    def p(a,b,h):
        return (*_off((x,y),r,a,b),z+h)
    f.block(d,_shape((x,y),r,.594,.614))
    f.seat(d,x,y,z+H,r)
    if computer:
        f.out['seats'][-1]['computer']=True
        f.out['actions'].append({'id':d['id'],'kind':'computer','label':'辦公電腦',
            'at':f.xyz(*p(0,.82,1.057)),'yaw':round(f.a+r,7)})
    _post(m,(x,y),z+.08,z+H-.104,.045,'OI_Dark',8)
    if work:
        for i in range(5):
            a=i*tau/5+r
            end=(*_off((x,y),a,.274,0),z+.068)
            m.bar((x,y,z+.165),end,.041,.037,'OI_Silver')
            m.pipe((*_off(end[:2],a,0,-.021),z+.039),(*_off(end[:2],a,0,.021),z+.039),.039,'OI_Wire',8)
    else:
        _post(m,(x,y),z+.014,z+.056,.27,'OI_Satin',18)
        m.pipe((x,y,z+.054),(x,y,z+.133),.261,'OI_Dark',18,.071)
    pad=_shape((x,y),r,.53 if work else .579,.496).buffer(-.081).buffer(.081,quad_segs=4)
    m.extrude(pad,z+H-.123,z+H-.082,'OI_Wire')
    m.extrude(pad.buffer(.012,quad_segs=3),z+H-.082,z+H,'OI_Felt' if work else 'OI_Slate')
    for s in (-1,1):
        m.bar(p(s*.254,-.084,H-.098),p(s*.281,-.129,H+.18),.026,.039,'OI_Dark')
        m.bar(p(s*.273,-.195,H+.197),p(s*.273,.133,H+.197),.057,.044,'OI_Glue')
    h=.554 if work else .674
    for j in range(5):
        x0=(j-2)*.099
        shift=-.258+.85*x0*x0
        m.box(p(x0,shift-.041,H+h*.518),(.108,.057,h),'OI_Felt' if work else 'OI_Slate',r+x0*1.24,0,.139)
    m.bar(p(0,-.216,H-.081),p(0,-.34,H+.354),.077,.043,'OI_Glue')
    if not work:
        m.box(p(0,-.345,H+.589),(.316,.091,.148),'OI_Dark',r,0,.164)

def _ground(f):
    z=G
    top=8.772
    arc=[_loc(p) for p in ARC]
    end=arc[-1]
    rear=[end,(25.53,-8.43),(18.7,-10.6),(-9.6,-10.6),(-10.14,-5.2),(-9.8,6.04),
          (-3.38,7.17),arc[0]]
    hall=S.Polygon(arc+rear[1:-1])
    # Ramped open forecourt. The existing survey includes the circular column
    # outside the curve; its measured drum remains visible in the cut shell.
    porch=S.Polygon(arc[:11]+[(22.5,1.46),(22.5,8.465),(9.49,11.57)])
    shape=hall.union(porch)
    d=f.floor('ONEG','國金一期 · 港景街迎賓大堂','G',z,shape)
    d['note']='港景街車輛落客區。弧形後退輪廓據測繪，玻璃門位與室內為推定。'
    m=f.mesh('Harbour View Street · scalloped arcade / arrival')
    m.extrude(shape,z-.12,z-.007,'OI_Trav')
    _tile(m,hall,z,1.32,1.32,['OI_Rice','OI_Rice','OI_Pearl','OI_Rice'])
    _tile(m,porch,z,1.32,.66,['OI_Cold','OI_Trav','OI_Trav'])
    m.extrude(hall,top,top+.089,'OI_Cloud')
    for a,b in _chain(rear):
        _wall(m,a,b,z,top)
    for j,(a,b) in enumerate(_chain(arc)):
        if j not in (4,5):
            _glass(m,a,b,z,top,'OI_Clear',1.84,'OI_Gold',True)
            f.block(d,S.LineString([a,b]).buffer(.046))
            _bar(m,a,b,z+2.845,.119,.056,'OI_Bronze')
        # Inboard radial blade and narrow concealed wall washer.
        t=_at(a,(-1.9,-10.45),.52)
        _soffit(m,t,a,top)
        _bar(m,_at(a,t,.027),_at(a,t,.248),top-.227,.048,.117,'OI_Gold')
    _portal(f,d,m,'ONE_ARRIVAL',arc[4],arc[6],z,top,2.65)
    pier=_loc((-115.796,-69.684))
    f.block(d,S.Point(*pier).buffer(1.376,quad_segs=9))
    for h,r in ((z+.138,1.382),(8.645,1.4),(8.752,1.375)):
        m.ring((*pier,h),(0,0,1),r,.032,'OI_Satin',32,6)
    for i in range(13):
        a=2.3+i*.34
        t=_off(pier,a,2.48,0)
        if porch.contains(S.Point(t)):
            _post(m,t,8.838,8.905,.118,'OI_Bronze')
            _post(m,t,8.829,8.839,.079,'OI_Lamp')
    # Landing and stone ramp terminate at the surveyed turnout, clear of
    # Harbour View Street through traffic. Slight overlap on the seaward seam.
    s0=(25.51,4.27,3.963)
    s1=(22.5,4.27,z)
    width=2.96
    for j in range(7):
        p=tuple(s0[i]+(s1[i]-s0[i])*j/7 for i in range(3))
        q=tuple(s0[i]+(s1[i]-s0[i])*(j+1)/7 for i in range(3))
        m.bar((p[0],p[1],p[2]-.035),(q[0],q[1],q[2]-.035),width,.07,
              'OI_Cold' if j%2==0 else 'OI_Trav')
    f.slope(d,s0,s1,width)
    f.out['entries'].append(f.xyz(*s0))
    door=_pair(arc[4],arc[6])
    f.path(z,s0,s1,(17.25,4.24),(13.66,2.807),door,(11.738,-.897),
           (11.743,-5.54),(5.74,-5.54))
    for x in (-8.,-3.92,.15,4.18,8.25,12.32,16.39,20.46):
        for y in (-9.43,-6.81,-3.23,.91,4.31):
            if hall.buffer(-.5).contains(S.Point(x,y)):
                _post(m,(x,y),top-.022,top+.023,.117,'OI_Grout')
                _post(m,(x,y),top-.027,top-.021,.092,'OI_Lamp')
    m.done()
    m=f.mesh('One IFC G · bronze elevator canopy / two concierge islands')
    stop=_bank(f,d,m,z,top)
    _desk(f,d,m,-3.9,2.29,z,4.66)
    _desk(f,d,m,16.58,-6.76,z,3.93)
    for x,y,r in ((7.12,3.91,2.33),(5.2,5.07,2.86),(20.17,-3.54,-2.49),(22.12,-3.51,2.629),
                  (-5.31,-7.93,-.73),(-7.32,-6.08,-1.27)):
        _chair(f,d,m,x,y,z,r)
    for x,y in ((6.25,4.1),(21.19,-3.83),(-6.15,-6.733)):
        f.block(d,S.Point(x,y).buffer(.347,quad_segs=6))
        _post(m,(x,y),z+.041,z+.398,.084,'OI_Satin')
        _post(m,(x,y),z+.021,z+.048,.256,'OI_Dark',16)
        _post(m,(x,y),z+.397,z+.431,.345,'OI_Jade',18)
    for i,(x,y) in enumerate(((-7.85,4.66),(2.91,5.84),(8.911,2.52),(18.11,-2.595),(23.29,-6.792))):
        _palm(f,d,m,x,y,z,2.1,i)
    m.done()
    return stop

# The inferred stair is set 730 mm west inside its own recess to give G
# a lateral exit, without moving either skywalk threshold or the arrival.
SX=17.84
STAIR0,STAIR1=32.3,19.4
SOUTH=(SX,STAIR1,L)
NORTH=(SX,STAIR0,ST)
LAND=(18.57,16.707)
W1,W2=_loc((-106.9,-41.055)),_loc((-102.3,-41.055))
B1,B2=_loc((-103.,-67.46)),_loc((-103.,-63.06))

def _station(f):
    z=ST
    a,b=_loc((ENTRY-2.934,-34.53)),_loc((ENTRY+2.934,-34.53))
    c,e=_loc((ENTRY+2.934,-46.32)),_loc((ENTRY-2.934,-46.32))
    start=(SX+1.62,STAIR0)
    end=(SX-1.62,STAIR0)
    # Recess behind the street portal. A continuous floor follows the east
    # cheek of the existing stair down to the station's unpaid concourse.
    # Its east reveal stops short of the separate mall escalator and hands
    # off on x=-100.58 between y=-51.33 and -54.65, clear width 3.32 m.
    turn=[_loc(p) for p in ((ENTRY+2.934,-42.58),(-100.488,-42.58),
             (-100.184,-42.632),(-99.921,-42.812),(-99.745,-43.085),
             (-99.698,-43.362),(-99.698,-48.285),(-99.763,-48.601),
             (-99.933,-48.861),(-100.312,-49.192),(-100.529,-49.435),
             (-100.58,-49.821),(-100.58,-51.33),(-100.58,-54.65))]
    rail=(start[0],start[1]+(-54.65-_street(start)[1])/cos(TURN))
    floor=S.Polygon([a,b,*turn,rail,start,end,e])
    assert floor.is_valid

    d=f.floor('ONEST','香港站 · 民祥街接駁廳','G',z,floor)
    d['note']='地面接駁口與室內樓梯按現有鋪距及高架通道中心線推定，非港鐵付費區。'
    m=f.mesh('Station G · Man Cheung public passage')
    m.extrude(floor,z-.091,z-.009,'OI_Grain')
    _tile(m,floor,z,.915,.61,['OI_Cold','OI_Cold','OI_Trav'])
    m.extrude(floor,8.243,8.328,'OI_Cloud')
    for p,q in [(a,e),(e,end),(turn[0],b),(rail,turn[-1])]:
        _wall(m,p,q,z,8.243,'OI_Pearl')
    for i,(p,q) in enumerate(_chain(turn[:-1])):
        _wall(m,p,q,z,8.243,'OI_Pearl' if i not in (1,8,10) else 'OI_Satin')
        _bar(m,p,q,z+1.092,.154,.037,'OI_Gold')
    # Fill the triangular underside of the stair. The finished return lies
    # beyond the handrail, never in the walking run. Conceal the join with a
    # black skirting and a series of narrow stainless-steel battens.
    length=start[1]-rail[1]
    m.box((start[0]+.048,start[1]-length/2,(z+8.243)/2),
          (.076,length,8.243-z),'OI_Trav')
    for i in range(24):
        y=start[1]-(i+.5)*length/24
        m.box((start[0]+.099,y,z+2.025),(.029,.038,3.897),
              'OI_Gold' if i%6==0 else 'OI_Satin')
    for h,t,k in ((.086,.125,'OI_Grain'),(1.105,.056,'OI_Gold'),
                  (3.69,.083,'OI_Cove')):
        m.box((start[0]+.119,start[1]-length/2,z+h),(.034,length,t),k)
    # A raised transom frames the west transfer. The sill is flush.
    p,q=turn[-2:]
    _bar(m,p,q,7.863,.241,.752,'OI_Pearl')
    _bar(m,p,q,7.455,.171,.037,'OI_Gold')
    _bar(m,p,q,7.427,.104,.019,'OI_Lamp')
    for y,x0,x1 in ((-43.672,-101.969,-100.014),(-47.247,-101.916,-99.967),
                    (-49.851,-102.086,-100.865),(-52.521,-103.176,-100.911)):
        _soffit(m,_loc((x0,y)),_loc((x1,y)),8.218)
    guide=[_loc(p) for p in ((ENTRY,-44.81),(-102.098,-44.81),
            (-101.436,-44.974),(-101.014,-45.496),(-100.983,-47.114),
            (-101.233,-48.603),(-101.526,-49.846),(-101.843,-51.574),
            (-101.87,-52.418),(-101.602,-52.864),(-101.256,-52.99),
            (-100.58,-52.99))]
    for p,q in _chain(guide):
        _bar(m,p,q,z+.011,.06,.013,'OI_Gold')
    for i in range(4):
        for j in range(3):
            s=_loc((-100.819-i*.119,-53.093+j*.103))
            _post(m,s,z,z+.016,.024,'OI_Gold',8)

    ga,gb=_loc((ENTRY-2.934,-36.44)),_loc((ENTRY+2.934,-36.44))
    _portal(f,d,m,'ONE_STATION',ga,gb,z,8.243,2.77)
    for t in (.16,.49,.84):
        p,q=_at(a,b,t),_at(e,c,t)
        _soffit(m,p,q,8.227)
    for y in (-35.09,-41.15,-44.33):
        p,q=_loc((ENTRY-2.59,y)),_loc((ENTRY+2.59,y))
        _bar(m,p,q,z+.006,.031,.012,'OI_Satin')
    for x in (-.19,-.064,.064,.19):
        a0=_loc((ENTRY+x,-34.54))
        a1=_loc((ENTRY+x,-44.88))
        a2=(SX+x,STAIR0+.514)
        _bar(m,a0,a1,z+.009,.038,.018,'OI_Gold')
        _bar(m,a1,a2,z+.009,.038,.018,'OI_Gold')
    for i in range(16):
        for j in range(3):
            _post(m,(SX-.972+i*.129,STAIR0+.239+j*.1),z,z+.015,.027,'OI_Gold',8)
    m.done()
    m=f.mesh('Station G to L1 · step lighting, continuous timber rails')
    n=34
    rise=(L-z)/n
    run=(STAIR0-STAIR1)/n
    for i in range(n):
        y=STAIR0-i*run
        h=z+(i+1)*rise
        m.box((SX,y-run*.5,h-rise*.5-.093),(3.206,run+.0001,rise+.186),'OI_Trav')
        m.box((SX,y-.034,h+.004),(3.18,.063,.008),'OI_Grain')
        for j in (0,1):
            m.box((SX,y-.016-j*.024,h+.008),(3.18,.009,.006),'OI_Silver')
        if i%3==1:
            for sign in (-1,1):
                x=SX+sign*1.558
                m.box((x,y-run*.47,h+.119),(.102,.162,.038),'OI_Cove')
    m.bar((SX,STAIR0,z-.165),(SX,STAIR1,L-.165),3.271,.256,'OI_Grain')
    for sign in (-1,1):
        x=SX+sign*1.62
        top=12.96
        # Cladding starts on the sloping waist. There is no solid riser
        # spanning the stair exit or slab over its upper half.
        m.quad((x,STAIR0,z-.273),(x,STAIR1,L-.279),(x,STAIR1,top),(x,STAIR0,top),'OI_Pearl')
        for j in range(10):
            t=j/9
            y=STAIR0*(1-t)+STAIR1*t
            base=z+(L-z)*t
            _post(m,(x,y),base-.11,top,.018,'OI_Satin',6)
            m.pipe((x,y,base+.874),(x-sign*.144,y,base+.874),.018,'OI_Silver',7)
        for h,k,r in [(.897,'OI_Oak',.048),(.661,'OI_Silver',.023),(.26,'OI_Grain',.013)]:
            x0=x-sign*.144
            m.pipe((x0,STAIR0,z+h),(x0,STAIR1,L+h),r,k,10)
            m.pipe((x0,STAIR0+.27,z+h),(x0,STAIR0,z+h),r,k,10)
            m.pipe((x0,STAIR1,L+h),(x0,STAIR1-.269,L+h),r,k,10)
        m.bar((x,STAIR0,z+.185),(x,STAIR1,L+.185),.114,.359,'OI_Grain')
    # First 2 m under station overhang, extended soffit to landing.
    m.box((SX,(STAIR0+STAIR1)/2,13.042),(3.256,STAIR0-STAIR1,.164),'OI_Cloud')
    for i in range(7):
        y=STAIR1+(i+.5)*(STAIR0-STAIR1)/7
        _soffit(m,(SX-.95,y),(SX+.95,y),12.944)
    m.done()
    f.slope(d,NORTH,SOUTH,2.796)
    p0=_loc((ENTRY,-34.533))
    p1=_loc((ENTRY,-36.57))
    p2=_loc((ENTRY,-44.81))
    f.out['entries'].append(f.xyz(*p0,z))
    f.path(z,p0,p1,p2,(SX,STAIR0+.65),NORTH,SOUTH,(*LAND,L))
    f.path(z,p0,p1,*guide)

def _upper(f):
    z=L
    top=L+4.479
    arc=[_loc(a) for a in LARC]
    top1=(SX+1.62,STAIR1)
    top2=(SX-1.62,STAIR1)
    nw=(10.899,18.829)
    ne=(15.861,STAIR1)
    inner=(21.98,11.695)
    rear=[arc[-1],(25.661,-11.698),(18.23,-16.8),(11.01,-17.627),
          (-8.78,-17.34),(-13.26,-13.14),(-13.71,-1.14),(-12.2,12.62),
          (-8.26,15.196),nw]
    loop=rear+[W1,W2,ne,top2,top1,B2,B1,inner]+arc[:-1]
    hall=S.Polygon(loop)
    assert hall.is_valid
    d=f.floor('ONE1','國金一期 · 香港站行人廊','L1',z,hall)
    d['note']='364280155 由北接入，東接 728778430。平面取自 OSM，首層地坪按鄰橋銜接。'
    m=f.mesh('IFC L1 · north and east stations / illuminated arrivals')
    m.extrude(hall,z-.247,z-.007,'OI_Trav')
    _tile(m,hall,z,1.77,1.18,['OI_Rice','OI_Pearl','OI_Rice','OI_Rice','OI_Rice'])
    west=S.Polygon([nw,W1,W2,ne])
    east=S.Polygon([B1,B2,top1,LAND,(17.35,12.003),inner])
    roof=hall.difference(west.union(east))
    m.extrude(roof,top,top+.116,'OI_Cloud')
    for a,b in _chain(rear):
        _wall(m,a,b,z,top,'OI_Pearl',1.56)
    for a,b in _chain(arc):
        _glass(m,a,b,z+.187,z+4.405,'OI_Clear',1.528,'OI_Gold',True)
        _bar(m,a,b,z+.105,.169,.214,'OI_Trav')
        _bar(m,a,b,z+4.434,.239,.09,'OI_Cloud')
        for j in range(3):
            s=_at(a,b,(j+.5)/3)
            _soffit(m,_at(s,(3,1),.531),s,top)
    _wall(m,inner,arc[0],z,top)
    # Keep a continuous 4.60 m horizontal splice to the covered footbridge.
    m.extrude(west,12.758,12.784,'OI_Cloud')
    for a,b in [(W1,nw),(W2,ne)]:
        _glass(m,a,b,z,12.75,'OI_Pattern',2.21,'OI_Satin',True)
        _bar(m,a,b,z+.333,.157,.661,'OI_Trav')
        _bar(m,a,b,z+.687,.178,.041,'OI_Gold')
        _bar(m,a,b,z+2.624,.171,.246,'OI_Cloud')
        for j in range(9):
            p=_at(a,b,j/9)
            m.box((*p,z+1.471),(.132,.132,2.937),'OI_Cloud')
    for t in (.228,.772):
        _soffit(m,_at(W1,W2,t),_at(nw,ne,t),12.756)
    for a,b,t in ((nw,ne,12.758),(top1,top2,12.96),(top2,ne,12.758)):
        _bar(m,a,b,(t+top)/2,.133,top-t,'OI_Cloud')
        _bar(m,a,b,t+.027,.159,.048,'OI_Cove')
    _wall(m,top2,ne,z,12.76)
    m.extrude(east,13.01,13.132,'OI_Cloud')
    for a,b in ((B1,inner),(B2,top1)):
        _wall(m,a,b,z,13.01,'OI_Pearl')
    for a,b in ((inner,(17.35,12.003)),((17.35,12.003),LAND),(LAND,top1)):
        _bar(m,a,b,(13.01+top)/2,.137,top-13.01,'OI_Cloud')
        _bar(m,a,b,13.038,.156,.042,'OI_Cove')
    for t in (.23,.77):
        _soffit(m,_at(B1,B2,t),_at((17.35,12.003),LAND,t),13.005)
    # The uninterrupted stone band follows the public path into the concourse.
    line=[_pair(W1,W2),_loc((-115.016,-64.864)),_loc((-125.449,-90.790)),_loc((-138.469,-84.743))]
    for off in (-1.72,-1.62,1.62,1.72):
        for a,b in _chain(line):
            p,q=(a[0]+off,a[1]),(b[0]+off,b[1])
            _bar(m,p,q,z+.005,.026,.01,'OI_Gold' if abs(off)>1.7 else 'OI_Grain')
    for i in range(8):
        x=i*4.17-10
        for j in range(9):
            y=j*3.57-14.55
            if roof.buffer(-.56).contains(S.Point(x,y)):
                _post(m,(x,y),top-.014,top+.031,.109,'OI_Grout')
                _post(m,(x,y),top-.019,top-.013,.074,'OI_Lamp')
    m.done()
    m=f.mesh('IFC L1 · stone fins, waiting lounge and specimen planters')
    stop=_bank(f,d,m,z,top)
    for x,y in ((-7.57,11.98),(-9.97,-10.42),(16.85,-10.73),(17.06,8.29)):
        f.block(d,S.Point(x,y).buffer(.567,quad_segs=7))
        _post(m,(x,y),z,top,.516,'OI_Cloud',24)
        for h in (.034,.148,top-z-.235,top-z-.14):
            _post(m,(x,y),z+h,z+h+.039,.563,'OI_Gold',24)
        m.ring((x,y,top-.075),(0,0,1),.595,.031,'OI_Cove',24,6)
    for i in range(6):
        x,y=24.412-.047*i*i,3.712-1.609*i
        _chair(f,d,m,x,y,z,pi*.5-.09+i*.04)
        if i in (1,3):
            _palm(f,d,m,x+.293,y-.837,z,1.96,i)
    for x,y in ((-8.532,3.267),(-8.45,-5.078),(3.128,11.852)):
        for side in (-1,1):
            _chair(f,d,m,x+side*.673,y,z,pi-side*.158)
    for i,(x,y) in enumerate(((6.62,11.628),(20.78,7.189),(21.58,-9.581),(-9.745,7.386))):
        _palm(f,d,m,x,y,z,2.64,i+4)
    _desk(f,d,m,-2.487,6.092,z,5.768)
    m.done()
    f.path(z,line[0],line[1],(12.96,-5.54),(5.74,-5.54))
    f.path(z,_pair(B1,B2),LAND,line[1],(12.96,-5.54),(5.74,-5.54))
    f.path(z,*line)
    return stop

def _office_shell(f):
    z=Z
    g=S.Polygon(PLATE)
    assert g.is_valid and 2307<g.area<2311
    skin=g.buffer(-.162,join_style=2)
    d=f.floor('ONE23','國金一期 · 海景辦公層','23',z,skin)
    d['note']='業主平面參考。保留原有轉角和外柱，150 mm 架空地台，淨高 2.70 m。租戶裝修與樓層編號為代表性設定。'
    m=f.mesh('One IFC · 40 measured perimeter breaks / vision glazing')
    m.extrude(g.buffer(-.014,join_style=2),z-.307,z-.161,'OI_Trav')
    m.extrude(g.buffer(-.038,join_style=2),z-.15,z-.012,'OI_Grain')
    m.extrude(g.buffer(-.026,join_style=2),z+2.7,z+2.836,'OI_Cloud')
    for j,(a,b) in enumerate(_chain(PLATE,True)):
        _glass(m,a,b,GL0,GL1,'OI_Ice',1.554,'OI_Satin')
        q=atan2(b[1]-a[1],b[0]-a[0])
        p=_pair(a,b)
        D=_length(a,b)
        for off,h,w,t,k in ((.083,.115,.135,.231,'OI_Grain'),(.112,.241,.213,.042,'OI_Cloud'),
                             (.092,2.655,.185,.083,'OI_Cloud'),(.186,2.539,.126,.097,'OI_Satin')):
            m.box((*_off(p,q,0,off),z+h),(D,w,t),k,q)
        if D>2.447:
            n=max(1,round(D/1.554))
            for t in range(n):
                ph=(j*13+t*29)%17
                if ph in (2,5,8,11,16) and p[1]<20:
                    h=.42+(ph%7)*.171
                    u=_at(a,b,(t+.5)/n)
                    m.box((*_off(u,q,0,.177),z+2.515-.5*h),(D/n-.081,.007,h),'OI_Blind',q)
                    m.box((*_off(u,q,0,.177),z+2.513-h),(D/n-.073,.021,.033),'OI_Satin',q)
    for direction in range(4):
        a=direction*pi*.5
        for side in (-1,1):
            x,y=_off((0,0),a,side*6.558,24.457)
            shaft=_shape((x,y),a,1.252,1.61).buffer(-.127).buffer(.127,quad_segs=4)
            f.block(d,shaft)
            m.extrude(shaft,z,z+2.7,'OI_Cloud')
            m.extrude(shaft.buffer(.025),z+.012,z+.102,'OI_Satin')
            for offset in (-.388,.388):
                u=_off((x,y),a,offset,-.809)
                m.box((*u,z+1.385),(.009,.013,2.535),'OI_Satin',a)
    m.done()
    m=f.mesh('Office · raised floor, lift stone and recessed luminaires')
    liftfloor=S.box(-12.746,-12.729,12.746,12.729)
    ring=g.buffer(-.093,join_style=2).difference(liftfloor)
    _tile(m,liftfloor,z,1.25,1.25,['OI_Rice','OI_Pearl','OI_Rice'])
    for j in range(-18,18):
        y0=j*1.5
        strip=ring.intersection(S.box(-27,y0,27,y0+1.5))
        if strip.area>.003:
            m.panel(strip,z,'OI_Pile' if j%5 else 'OI_Linen')
    for a,b in _chain(list(liftfloor.exterior.coords)):
        _bar(m,a,b,z+.004,.017,.009,'OI_Gold')
    for i in range(-14,15):
        x=i*1.79
        l=skin.intersection(S.LineString([(x,-27),(x,27)]))
        for line in S.get_parts(l):
            if line.geom_type=='LineString' and line.length>.084:
                _bar(m,line.coords[0],line.coords[-1],z+2.694,.017,.018,'OI_Satin')
        for j in range(-9,9):
            y=(j+.5)*2.815
            if (i+j)%2 or not skin.contains(S.Point(x,y)) or (abs(x)<11.8 and abs(y)<11.8):
                continue
            if not skin.contains(S.Point(x,y+1.14)) or not skin.contains(S.Point(x,y-1.14)):
                continue
            m.box((x,y,z+2.682),(.157,2.144,.053),'OI_Cloud')
            m.box((x,y,z+2.652),(.098,2.039,.019),'OI_Cool')
            if i%4==0:
                for t in (-1,1):
                    m.box((x+.276+t*.034,y,z+2.69),(.029,1.468,.024),'OI_Satin')
    m.done()
    return d

def _core(f,d):
    z=Z
    top=Z+2.7
    m=f.mesh('Office · central core and twin cross-aisles')
    # Measured diagram proportions: two cross halls and a longitudinal
    # link. Mechanical areas are solid, not room plans or fake entrances.
    def unit(x0,y0,x1,y1):
        a=S.box(x0,y0,x1,y1)
        f.block(d,a.buffer(.055))
        m.extrude(a,z,top,'OI_Pearl')
        m.extrude(a.buffer(.032,join_style=2),z+.013,z+.106,'OI_Satin')
        m.extrude(a.buffer(.052,join_style=2),top-.138,top-.102,'OI_Cove')
        m.extrude(a.buffer(.081,join_style=2),top-.091,top-.01,'OI_Cloud')
        for x in (x0-.009,x1+.009):
            count=max(1,round((y1-y0)/1.231))
            for i in range(count):
                m.box((x,y0+(i+.5)*(y1-y0)/count,z+1.324),
                      (.027,(y1-y0)/count-.011,2.404),'OI_Rice')
        for y in (y0,y1):
            if abs(y)>11:
                count=round((x1-x0)/1.225)
                for i in range(count):
                    m.box((x0+(i+.5)*(x1-x0)/count,y,z+1.318),
                          ((x1-x0)/count-.021,.076,2.407),'OI_Pearl' if i%4 else 'OI_Trav')
    for x0,x1 in ((-11.412,-4.706),(-2.546,11.412)):
        unit(x0,-11.357,x1,-6.937)
        unit(x0,6.937,x1,11.357)
    unit(-11.412,-4.15,-4.706,4.15)
    unit(-2.546,-4.15,.372,4.15)
    unit(.372,-.316,10.197,4.15)
    unit(10.269,-4.15,11.412,4.15)
    stop=_bank(f,d,m,z,top)
    for y,side in ((-6.937,-1),(-4.15,1),(4.15,-1),(6.937,1)):
        for x in (-9.433,-6.503):
            _elevator(m,x,y,z,side)
        if y!=-4.15:
            for x in (2.69,5.74,8.79):
                _elevator(m,x,y,z,side)
    for y in (-5.54,5.54):
        for x0,x1 in ((-11.373,-4.706),(-2.546,11.383)):
            for off in (-.823,.823):
                m.box(((x0+x1)*.5,y+off,z+2.67),(x1-x0,.109,.069),'OI_Lamp')
            for off in (-.992,.992):
                m.box(((x0+x1)*.5,y+off,z+.004),(x1-x0,.019,.009),'OI_Gold')
    for x in (-4.144,-3.17):
        m.box((x,0,z+2.671),(.079,22.61,.069),'OI_Cove')
    for y in (-2.021,.112,2.235):
        for x in (-11.466,11.466):
            m.box((x,y,z+1.223),(.124,2.077,2.443),'OI_Walnut')
            for j in range(17):
                m.box((x*1.007,y+(j-8)*.119,z+1.247),(.091,.035,2.312),'OI_Oak')
    m.done()
    return stop

def _bench(f,d,m,x,y,n,axis=0):
    z=Z
    span=1.632*n
    def p(u,v,h):
        return (*_off((x,y),axis,u,v),z+h)
    def b(u,v,h,w,l,t,k):
        m.box(p(u,v,h),(w,l,t),k,axis)
    f.block(d,_shape((x,y),axis,span,1.474))
    for u in [-span*.5+.136,span*.5-.136]:
        for v in (-.62,.62):
            b(u,v,.362,.063,.058,.724,'OI_Cloud')
            b(u,v,.024,.078,.076,.048,'OI_Dark')
        b(u,0,.643,.066,1.314,.078,'OI_Cloud')
    b(0,0,.556,span-.271,.329,.122,'OI_Satin')
    b(0,0,.908,span-.025,.053,.491,'OI_Felt')
    for j in range(n):
        u=(j-(n-1)*.5)*1.632
        if j%2==0:
            b(u,0,.271,.134,.132,.546,'OI_Cloud')
            b(u,0,.024,.247,.218,.048,'OI_Satin')
        for sign in (-1,1):
            b(u,-sign*.382,.719,1.624,.709,.042,'OI_LightOak')
            b(u,-sign*.527,.753,.477,.149,.019,'OI_Dark')
            b(u+.329,-sign*.522,.754,.064,.099,.021,'OI_Glue')
            b(u,-sign*.142,.754,.256,.179,.028,'OI_Satin')
            b(u,-sign*.136,.859,.069,.067,.218,'OI_Satin')
            b(u,-sign*.174,1.063,.626,.055,.374,'OI_Dark')
            b(u,-sign*.204,1.067,.594,.009,.338,'OI_LCD')
            b(u+.272,-sign*.211,.889,.012,.008,.004,'OI_Status')
            m.pipe(p(u+.127,-sign*.141,.982),p(u+.143,-sign*.077,.742),.008,'OI_Wire',5)
            r=axis+(0 if sign==1 else pi)
            px,py,_=p(u,-sign*1.013,0)
            _chair(f,d,m,px,py,z,r,True,True)
            if (j+sign+n)%3==0:
                b(u-.549,-sign*.438,.751,.246,.323,.021,'OI_Paper')
                b(u-.543,-sign*.425,.772,.241,.321,.021,'OI_Clay')
            if (j+sign+n)%4==1:
                m.pipe(p(u+.508,-sign*.348,.742),p(u+.508,-sign*.348,.849),.039,'OI_Cloud',9,.043)
                m.pipe(p(u+.508,-sign*.348,.849),p(u+.508,-sign*.348,.852),.036,'OI_Deep',9)
            if (j+sign+n)%5==0:
                b(u-.588,-sign*.261,.333,.319,.473,.615,'OI_Cloud')
                for i in range(3):
                    b(u-.588,-sign*.505,.154+i*.177,.303,.036,.165,'OI_Trav')
                    b(u-.588,-sign*.53,.198+i*.177,.119,.031,.011,'OI_Satin')

def _partition(f,d,m,a,b):
    f.block(d,S.LineString([a,b]).buffer(.062))
    _glass(m,a,b,Z,Z+2.695,'OI_Clear',1.514,'OI_Silver',True)
    _bar(m,a,b,Z+.921,.018,.219,'OI_Pattern')
    _bar(m,a,b,Z+.765,.012,.018,'OI_Pattern')
    _bar(m,a,b,Z+2.604,.093,.097,'OI_Walnut')

def _office(f):
    d=_office_shell(f)
    stop=_core(f,d)
    m=f.mesh('23 · east and west tenant studios, cable spines and task seating')
    for side in (-1,1):
        for x in (16.962,21.386):
            for y in (-6.663,6.663):
                if (x<19 and y<0 and side>0):
                    continue
                _bench(f,d,m,side*x,y,5,pi*.5)
        for i,y in enumerate((-11.92,.278,11.92)):
            _palm(f,d,m,side*22.817,y,Z,1.762,i+2*side)
        m.chunksubmit()
    for x in (-8.736,0,8.736):
        _bench(f,d,m,x,-17.472,4)
        _bench(f,d,m,x,-21.756,4)
    m.done()
    m=f.mesh('23 · Harbour boardroom and glass perimeter')
    # Doorways remain open and at grade all the way from the accessible car.
    for a,b in [((-9.8,15.284),(-3.078,15.284)),((-1.203,15.284),(9.8,15.284)),
                ((-9.8,15.284),(-9.8,25.61)),((9.8,15.284),(9.8,25.61))]:
        _partition(f,d,m,a,b)
    board=S.box(-4.631,19.105,4.631,20.825).buffer(-.721).buffer(.721,quad_segs=8)
    f.block(d,board)
    m.extrude(board,Z+.703,Z+.775,'OI_Walnut')
    for x in (-3.7,-1.221,1.221,3.7):
        m.pipe((x,19.965,Z+.064),(x,19.965,Z+.717),.261,'OI_Ginger',14,.172)
        _post(m,(x,19.965),Z+.008,Z+.066,.351,'OI_Satin',16)
        m.box((x,19.965,Z+.785),(.397,.151,.022),'OI_Satin')
        m.box((x,19.965,Z+.799),(.371,.018,.009),'OI_Dark')
    for sign in (-1,1):
        for i in range(7):
            x=(i-3)*1.157
            _chair(f,d,m,x,19.965+sign*1.185,Z,pi if sign>0 else 0,True)
            m.box((x,19.965+sign*.546,Z+.781),(.32,.227,.01),'OI_Paper',.077*(i%3-1))
        _chair(f,d,m,sign*4.948,19.965,Z,sign*pi*.5,True)
        _palm(f,d,m,sign*8.512,23.735,Z,1.971,sign)
    for y in (19.386,20.544):
        for x in (-3.49,3.49):
            _post(m,(x,y),Z+2.286,Z+2.7,.008,'OI_Wire',5)
        m.box((0,y,Z+2.299),(7.951,.064,.084),'OI_Bronze')
        m.box((0,y,Z+2.247),(7.887,.048,.021),'OI_Lamp')
    _desk(f,d,m,16.95,-8.062,Z,3.935)
    for side in (-1,1):
        for i in range(3):
            _chair(f,d,m,side*(12.147+1.341*i),20.936,Z,pi+side*.16)
        _palm(f,d,m,side*15.891,21.791,Z,1.79,side+7)
        _desk(f,d,m,side*13.606,19.534,Z,3.684,True)
        # Fluted joinery, writing ledge, drawers and pin lights.
        center=(side*16.631,14.836)
        f.block(d,_shape(center,0,4.66,.594))
        m.box((*center,Z+.514),(4.66,.55,1.028),'OI_Walnut')
        m.box((*center,Z+1.058),(4.69,.579,.061),'OI_Rice')
        for j in range(6):
            px=center[0]+(j-2.5)*.76
            m.box((px,center[1]-.28,Z+.515),(.749,.043,.977),'OI_Oak')
            m.box((px,center[1]-.315,Z+.82),(.239,.046,.014),'OI_Satin')
            if j%3==1:
                for k in range(5):
                    m.box((px+.058*k,center[1],Z+1.211),(.052,.195,.245+.016*(k%2)),
                          ('OI_Clay','OI_Slate','OI_Paper')[k%3])
    # Arrival sightline, atrium corner, meeting suite and north window.
    f.path(Z,(5.74,-5.54),(13.627,-5.54),(13.627,12.918),(-2.133,12.918),
           (-2.133,16.929),(-5.875,17.431),(-5.875,22.854),(-4.617,24.693),(0.,24.693))
    f.path(Z,(5.74,-5.54),(-3.647,-5.54),(-3.647,12.925),(-2.133,12.925),
           (-2.133,16.934),(0.,17.506))
    f.path(Z,(5.74,-5.54),(13.627,-5.54),(13.627,-13.43),(.217,-13.43),(.217,-15.323))
    m.done()
    return stop

def furnish_one(w,out):
    """Append to the global interior manifest, retaining previously added keys."""
    _materials()
    for key in ('floors','slopes','paths','entries','seats','doors','lifts','actions'):
        out.setdefault(key,[])
    def floorframe(title):
        return _Frame(w,out,mxy(*ORG,0.),angle+TURN,title)
    g=_ground(floorframe('國金一期 / Harbour View Street'))
    _station(floorframe('香港站 / Man Cheung Street'))
    h=_upper(floorframe('國金一期 / L1 interchange'))
    z=_office(floorframe('國金一期 / 23F office'))
    out['lifts'].append({'id':'ONE','label':'國金一期','stops':[g,h,z]})
    for stop in (g,h,z):
        out['paths'].append([stop['at'],stop['plane'],stop['insideAt']])
    return out
