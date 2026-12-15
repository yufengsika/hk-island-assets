"""Playable Exchange Square interiors / Central, Hong Kong.

The existing five LandsD bodies remain in place. cut_exchange() works on the
same toaxis() array used by buildings.survey_mesh. The public arrival follows
the actual sloping void to the northeast of the bus station. Its base is
4.117 mPD at the station kerb and the surveyed concourse is 10.817/10.818 mPD.
A 40 mm finish is added; the 12.833 mPD strip south of the Forum receives an
equivalent finish. Tower 1 and 2 share a glazed atrium under the round
measured roof. The upper office level is a section of the actual facade.
No original road, bus island, station pier, or Forum building is moved.

Measured: HKSAR Lands Department / 3D Map survey and registered features.
https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building
https://portal.csdi.gov.hk/csdi-webpage/doc/TNC
Architectural evidence: tower arrangement and connection over the bus
station, glass curtain walls, high atrium glazing, mature trees in circular
pits, polished flooring, a curved gold ceiling, mahogany granite lift reveals.
https://web.p-t-group.com/en/project-detail.php?projects_id=2
https://webfile.hkland.com/assets/presentations-and-webcasts/2022/en/intpre.pdf#page=19
https://www.mplus.org.hk/en/collection/archives/drawings-exchange-square-19831988-hong-kong-ca12-2/
https://www.gmpmarmiegraniti.it/uk/projects/exchange-square.asp
The circulation, new public lift, clearances, landing and desk positions are
original playable layouts, not plans for access to a real building. No floor
plan, photo, commercial logo or real tenant content is copied or embedded.

Integration: skip only office index 12 for E1, E2 and E3 in the supplementary
central_elevations._survey bay pass. Keep buildings.fins and all normal roofs.
furnish_exchange_rooms(Pack("exchange_inside"),out) writes project coordinates.
"""
from math import sin,cos,pi,hypot,atan2,ceil,tau
from functools import lru_cache
import numpy as np
import shapely as S
from shapely.geometry import Polygon,Point,LineString,box
from meshkit import table,parts,triang,mxy,angle
from survey3d import read3d

PSI=-.01557
ROT=angle+PSI
ORIGIN=mxy(0.,-120.)
CS,SS=cos(ROT),sin(ROT)
BASE=4.117
P=10.858
BR=12.873
BASE_ID='3432516118'
DRUM='3436216090'
ID={'E1':'3434916064','E2':'3433916108','E3':'3424916181'}
IDS=frozenset((*ID,BASE_ID,DRUM))
TITLES={'E1':'交易廣場一座','E2':'交易廣場二座','E3':'交易廣場三座','EX':'交易廣場公共升降機'}
GRID={'E1':(87.74,-37.32,-1.),'E2':(53.8,14.62,1.),'E3':(-66.,17.39,1.)}
OFFICE_INDEX=12
def office(k):
    h=(138.5-21.4)/31 if k=='E3' else (182.-21.4)/42
    return (21.4+h*OFFICE_INDEX,h)

def _pt(x,y,z=None):
    a=[round(ORIGIN[0]+x*CS-y*SS,4),round(ORIGIN[1]+x*SS+y*CS,4)]
    if z is not None:a.append(round(float(z),5))
    return a
def _vec(x,y):return [round(x*CS-y*SS,8),round(x*SS+y*CS,8)]
def _local(v):
    v=np.array(v,dtype=np.float64,copy=True)
    v[:,:2]=(v[:,:2]-ORIGIN[:2])@np.array([[CS,-SS],[SS,CS]])
    return v

@lru_cache(5)
def _survey(k):
    source=read3d(ID.get(k,k))
    if source is None:raise ValueError('Missing Exchange survey '+k)
    v,f,mi=source
    return _local(v)[f]

def _slice(k,z):
    tri=_survey(k)
    a=tri[(tri[:,:,2].min(1)<z)&(tri[:,:,2].max(1)>=z)]
    b=np.roll(a,-1,axis=1)
    mask=(a[:,:,2]<z)!=(b[:,:,2]<z)
    p=a[mask];q=b[mask]
    pts=p[:,:2]+(q[:,:2]-p[:,:2])*((z-p[:,2])/(q[:,2]-p[:,2]))[:,None]
    lines=pts.reshape(-1,2,2)
    return lines[np.linalg.norm(lines[:,0]-lines[:,1],axis=1)>1.e-5]
def _profile(k,z):
    # Weld only contour intersections for polygonization. The source vertex
    # positions, including the curved corner faces, remain unchanged.
    seg=_slice(k,z)
    lines=S.union_all(S.linestrings(seg),grid_size=.001)
    cells=list(parts(S.polygonize(S.get_parts(lines))))
    poly=max(cells,key=lambda a:a.area) if cells else None
    if poly is None or poly.area<(215 if k==DRUM else 870):
        # If an edge lies within a rounding bin on this elevation,
        # recover the ordered chain with a second tolerance.
        lines=S.union_all(S.linestrings(seg),grid_size=.005)
        cells=list(parts(S.polygonize(S.get_parts(lines))))
        poly=max(cells,key=lambda a:a.area) if cells else None
    if poly is None or poly.area<(215 if k==DRUM else 870):
        raise ValueError('Open tower perimeter '+k+' '+str(z))
    return S.orient_polygons(Polygon(poly.exterior).simplify(.002))

# Boxes are in the station bearings, not the GIS or the street bearings.
# Width includes wall reveals. The historic station underside is left intact
# except at its existing stair slot and the adjacent new accessible lift.
def _cuts(k):
    if k in ID:
        z,h=office(k)
        yield (-101,-55,z+.245*h+.008),(121,40,z+h-.106)
    if k in (BASE_ID,'E3'):
        yield (-84.97,-5.64,10.827),(-81.64,24.71,14.26)
        yield (-84.97,-6.08,9.822),(-70.09,-2.39,14.26)
        yield (-73.52,-3.02,10.826),(-70.08,-1.88,14.26)
        yield (-84.64,23.49,10.828),(35.65,27.72,14.28)
        yield (-79.74,26.93,10.828),(-75.21,30.1,14.28)
    if k==BASE_ID:
        yield (-44.68,26.96,10.828),(-39.82,30.15,14.28)
        yield (-8.06,26.94,10.828),(-3.42,34.01,14.28)
        yield (25.94,26.96,10.828),(30.52,34.14,14.28)
        yield (-46.62,13.19,10.828),(-42.16,24.42,14.28)
        yield (97.92,27.18,10.828),(114.48,30.29,14.28)
        yield (110.16,-23.31,10.828),(114.49,28.49,14.28)
        yield (111.42,-23.31,10.828),(118.72,-19.22,14.28)
    if k in (BASE_ID,'E2'):
        yield (64.54,27.18,10.828),(75.76,30.29,14.28)
    if k=='E1':
        yield (110.16,-23.31,10.828),(118.72,-19.22,14.28)
    if k==BASE_ID:
        yield (61.742,28.613,9.745),(66.38,48.41,13.987)
        yield (46.92,22.774,4.081),(61.818,25.412,10.883)
        yield (61.69,22.704,4.085),(64.87,25.555,14.171)
        yield (44.87,25.332,4.094),(61.86,27.195,7.779)
        yield (43.,20.24,10.834),(65.48,29.15,14.292)
        yield (25.169,-17.919,10.833),(35.249,28.01,15.601)
        yield (-46.696,-17.914,10.831),(-42.106,13.811,15.144)
        yield (-42.128,-17.914,10.83),(-38.116,-14.061,16.251)
        yield (-38.126,-17.914,12.839),(20.266,-14.061,16.335)
        yield (20.245,-17.914,10.829),(25.176,-14.061,16.319)
        yield (73.303,-11.793,10.832),(99.972,14.17,18.926)
        yield (75.296,13.651,10.829),(98.282,31.37,18.869)
        yield (76.1,-7.951,18.892),(99.424,15.094,19.445)
        yield (63.66,.048,10.824),(74.04,6.303,17.286)
        yield (84.215,-19.886,10.824),(90.981,-10.966,17.288)
    if k==DRUM:
        yield (75.574,-8.419,19.108),(99.882,15.586,31.904)
    if k=='E1':
        yield (68.775,-42.601,10.821),(107.281,-18.615,17.391)
        yield (84.225,-19.872,10.824),(90.974,-10.98,17.287)
    if k=='E2':
        yield (38.621,-13.09,10.821),(64.471,18.966,17.361)
        yield (33.881,4.862,10.828),(39.038,10.15,16.124)
        yield (63.669,.052,10.825),(74.026,6.302,17.286)
        yield (40.102,18.731,10.829),(45.519,23.024,15.511)
        yield (43.0,20.24,10.834),(65.48,29.15,14.292)
    if k=='E3':
        yield (-81.652,-2.366,10.82),(-51.097,22.65,16.991)
        yield (-51.35,8.206,10.825),(-45.011,13.792,16.262)

def cut_exchange(k,v,f,mi,excise):
    if k not in IDS:return v,f,mi
    c,s=cos(PSI),sin(PSI)
    T=np.array(((c,-s),(s,c)))
    v=np.array(v,dtype=np.float64,copy=True)
    v[:,1]+=120.
    v[:,:2]=v[:,:2]@T
    for lo,hi in _cuts(k):
        v,f,mi=excise(v,f,mi,lo,hi)
    v[:,:2]=v[:,:2]@T.T
    v[:,1]-=120.
    return v,f,mi

table([
 ('XR pearl','dedacc',.338,.126),
 ('XR calcite','c5bcaa',.228,.096,0,1,'stone',.304),
 ('XR granite','997971',.293,.098,0,1,'stone',.32),
 ('XR mahogany','75534b',.216,.125,0,1,'stone',.413),
 ('XR jasper','4b3734',.268,.127,0,1,'stone',.285),
 ('XR travertine','cdc8ba',.238,.125,0,1,'tiles',.34),
 ('XR polished','aba799',.152,.185,0,1,'tiles',.457),
 ('XR seam','655b54',.515,.119),
 ('XR brass','c6a373',.289,.668),
 ('XR gilt','e2ba7d',.25,.605),
 ('XR bronze','89694c',.289,.581),
 ('XR steel','b9beb8',.278,.689),
 ('XR smoke','586264',.354,.518),
 ('XR anthracite','283031',.396,.258),
 ('XR gasket','1c2325',.534,.082),
 ('XR glass','84a8af',.11,.156,0,.219,'glass',.48),
 ('XR coolglass','86a3a9',.103,.184,0,.358,'glass',.57),
 ('XR prism','8bb4ae',.094,.277,0,.428,'glass',.482),
 ('XR solar','47616a',.208,.331,0,1,'curtain',.375),
 ('XR light','ffe4af',.246,.104,1.246),
 ('XR ice','e6eeee',.224,.11,.819),
 ('XR led','ffd798',.246,.084,1.861),
 ('XR indicator','6fc9ab',.25,.08,1.376),
 ('XR ash','8b674b',.403,.078,0,1,'wood'),
 ('XR walnut','604530',.386,.116,0,1,'wood'),
 ('XR bark','664d3a',.734,.04,0,1,'bark'),
 ('XR jade','33624e',.68,.012,0,1,'leaf'),
 ('XR leaves','53804e',.671,.016,0,1,'leaf'),
 ('XR fern','214b3a',.747,.021,0,1,'leaf'),
 ('XR tip','8aa856',.648,.017,0,1,'leaf'),
 ('XR book','873d31',.621,.046),
 ('XR linen','aa9d89',.756,.029),
 ('XR navy','35444d',.793,.037),
 ('XR teal','315354',.651,.083),
 ('XR carpet','667073',.785,.031),
 ('XR blue','294451',.257,.292,.081),
 ('XR paper','f2ead5',.627,.023),
 ('XR warning','cda456',.453,.12)
])
def _pairs(row):
    return zip(row,row[1:]+row[:1])
def _loop(x):
    return [_pt(a,b) for a,b in list(x.coords)[:-1]]
def _polys(items):
    if not items:return []
    return [[_loop(p.exterior)]+[_loop(i) for i in p.interiors]
            for p in parts(S.union_all(items,grid_size=.0005))]
def _div(a,b,n):
    for j in range(n):
        yield a+(b-a)*j/n,a+(b-a)*(j+1)/n
def _lerp(a,b,k):
    return tuple(x+(y-x)*k for x,y in zip(a,b))
def _rail(m,a,b,z,w,d,key):m.bar((*a,z),(*b,z),w,d,key)
def _ceiling(m,g,z,key):
    for p in parts(g):
        xy,ff=triang(p)
        if xy is not None and len(ff):
            m.add([(*q,z) for q in xy],ff[:,::-1],key)
def _angles(n):return (tau*i/n for i in range(n))

class _Level:
    def __init__(self,w,out,key,label,level,z):
        self.w=w;self.out=out;self.id=key;self.label=label
        self.level=level;self.z=z;self.a=[];self.b=[];self.l=[]
    def mesh(self,title):
        return self.w.mesh(self.id+' · '+title,'33 交易廣場 / '+self.label,ORIGIN,ROT,
                           interior=self.id,room_level=self.level,grade=self.z)
    def area(self,*rect):
        self.a.append(box(*rect) if len(rect)==4 else rect[0])
    def block(self,*rect):
        self.b.append(box(*rect) if len(rect)==4 else rect[0])
    def circle(self,x,y,r):
        self.block(Point(x,y).buffer(r,quad_segs=7))
    def path(self,*positions):
        self.out['paths'].append([_pt(*p,self.z) if len(p)==2 else _pt(*p) for p in positions])
    def stop(self,k,x,y,dx,dy):
        a=next((item for item in self.out['lifts'] if item['id']==k),None)
        if a is None:
            a=dict(id=k,label=TITLES[k],stops=[]);self.out['lifts'].append(a)
        a['stops'].append(dict(id=self.id,level=self.level,
                               at=_pt(x-1.1*dx,y-1.1*dy,self.z),facing=_vec(dx,dy)))
        return a['stops'][-1]
    def finish(self):
        self.out['floors'].append(dict(id=self.id,label=self.label,level=self.level,
                                      z=self.z,areas=_polys(self.a),blocks=_polys(self.b)))

def _wall(m,a,b,z,h,tag='XR granite',depth=.143,mod=1.772):
    """Stone cassette wall, dark recessed reveals and separate brass skirting."""
    span=hypot(b[0]-a[0],b[1]-a[1])
    if span<.06:return
    _rail(m,a,b,z+.5*h,depth*.744,h,'XR jasper')
    n=max(1,round(span/mod))
    for s,t in _div(0.,1.,n):
        p=_lerp(a,b,s+.008/span);q=_lerp(a,b,t-.008/span)
        _rail(m,p,q,z+h*.5,depth,h-.042,tag)
    _rail(m,a,b,z+.119,depth+.028,.216,'XR jasper')
    _rail(m,a,b,z+.236,depth+.031,.024,'XR brass')
    _rail(m,a,b,z+h-.092,depth+.026,.141,'XR bronze')

def _glass(m,a,b,z,h,frame='XR steel',pane='XR glass',pitch=1.552,cap=True):
    span=hypot(b[0]-a[0],b[1]-a[1])
    if span<.058:return
    n=max(1,round(span/pitch))
    for s,t in _div(0.,1.,n):
        p=_lerp(a,b,s);q=_lerp(a,b,t)
        m.quad((*p,z),(*q,z),(*q,z+h),(*p,z+h),pane)
        m.bar((*p,z),(*p,z+h),.063,.089,frame)
    if cap:
        m.bar((*b,z),(*b,z+h),.063,.089,frame)
        _rail(m,a,b,z+.052,.113,.104,frame)
        _rail(m,a,b,z+h-.056,.126,.108,frame)

def _jamb(m,cen,axis,z,w,h):
    # A pair of moving door leaves, parked behind the fixed side glazing.
    # Their geometry never occupies the clear middle path.
    ux,uy=axis
    def at(x,y,d):return cen[0]+x*ux-y*uy,cen[1]+x*uy+y*ux,z+d
    for s in (-1.,1.):
        x=s*(w-.108)
        m.bar(at(x,0,0),at(x,0,h),.190,.205,'XR bronze')
        m.bar(at(x,.094,0),at(x,.094,h),.091,.045,'XR brass')
        u=1.425*s
        m.quad(at(u,-.081,.029),at(x,-.081,.029),at(x,-.081,3.096),at(u,-.081,3.096),'XR coolglass')
        m.bar(at(u,-.081,.035),at(u,-.081,3.096),.073,.064,'XR brass')
        m.bar(at(u,.038,.823),at(u,.038,1.875),.061,.068,'XR brass')
        for r in (.87,1.824):
            m.pipe(at(u,-.085,r),at(u,.047,r),.023,'XR steel',8)
        m.bar(at(x,0,.058),at(u,0,.058),.105,.091,'XR steel')
        for y in (1.007,1.08):
            m.bar(at(x,-.097,y),at(u,-.097,y),.011,.021,'XR pearl')
    m.bar(at(-w,0,3.173),at(w,0,3.173),.241,.173,'XR bronze')
    m.bar(at(-1.371,0,3.067),at(1.371,0,3.067),.162,.037,'XR light')
    if h>3.35:
        m.quad(at(-w,0,3.26),at(w,0,3.26),at(w,0,h),at(-w,0,h),'XR coolglass')
        for x in (-1.4,1.4):m.bar(at(x,0,3.26),at(x,0,h),.049,.039,'XR brass')

def _column(level,m,x,y,r,h):
    z=level.z;level.circle(x,y,r+.092)
    m.pipe((x,y,z),(x,y,z+h),r-.01,'XR jasper',20)
    for i,(a,b) in enumerate(_div(0.,h,max(1,round(h/1.438)))):
        m.pipe((x,y,z+a+.008),(x,y,z+b-.008),r,'XR mahogany' if i%3 else 'XR granite',24)
    for top in (.052,.29,h-.486):
        m.pipe((x,y,z+top),(x,y,z+top+.035),r+.034,'XR brass',24)
    m.pipe((x,y,z+.034),(x,y,z+.222),r+.082,'XR jasper',24)
    m.pipe((x,y,z+h-.43),(x,y,z+h-.062),r+.005,'XR granite',24,r+.218)
    m.pipe((x,y,z+h-.066),(x,y,z+h),r+.229,'XR bronze',24)

def _reception(level,m,x,y,w=4.8):
    z=level.z
    level.block(x-w/2-.068,y-.574,x+w/2+.068,y+.574)
    for h,a,d,c in ((.069,.138,.809,'XR jasper'),(.559,.846,.98,'XR walnut'),
                    (.969,.059,1.031,'XR brass'),(1.016,.068,1.097,'XR calcite')):
        m.box((x,y,z+h),(w,d,a),c)
    for j in range(-6,7):
        m.box((x+j*(w-.269)/12,y-.496,z+.556),(.029,.031,.784),'XR bronze')
    for s in (-1.,1.):
        a=x+s*.957
        m.box((a,y,z+1.073),(.273,.229,.032),'XR smoke')
        m.pipe((a,y,z+1.072),(a,y,z+1.289),.036,'XR steel',8)
        m.box((a,y,z+1.351),(.584,.06,.344),'XR gasket')
        m.box((a,y+.032,z+1.351),(.563,.009,.31),'XR blue')
        m.box((a,y+.308,z+1.059),(.447,.137,.019),'XR anthracite')
    m.box((x,y-.534,z+.829),(w-.238,.025,.027),'XR light')

def _exchange_car(level,m,k,pt,cube,yaw,dx,dy,stop,slot,back,public):
    # Different cores have different internal wall thicknesses. The exterior
    # arrival and the longitudinal centreline stay common to every stop.
    door=(.629,2.358,2.451,2.633) if public else (.813,2.358,2.739,2.633)
    C=1.186 if public else 1.362
    metal,heel,tint,dark='XR steel','XR bronze','XR brass','XR gasket'
    stone,base='XR jasper','XR mahogany'
    floor,ceiling,reflect='XR polished','XR pearl','XR steel'
    timber='XR granite' if public else 'XR walnut'
    light,status='XR light','XR indicator'
    def sidefinish(i):
        if public:return ('XR steel','XR granite','XR steel','XR granite','XR steel')[i]
        return ('XR mahogany','XR walnut','XR granite','XR walnut','XR mahogany')[i]
    buttons=(('G','G'),('1F','1')) if public else (('1F','1'),('15F','15'))
    prefix='EX_CAR_'+k+'_'
    def move(q):return _vec(q*dy,-q*dx)+[0.]
    def world(a,b,h):return _pt(*pt(a,b,h))
    def new_leaf(tag,p):
        return level.w.mesh(tag,'33 交易廣場 / '+level.label,ORIGIN,ROT,rig=tag,
                            pivot=_pt(*p),interior=level.id,room_level=level.level,grade=level.z)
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

def _lift(level,m,k,x,y,dx,dy,n=3):
    """A landing, with the centre opening directly in line with its stop."""
    z=level.z
    yaw=atan2(-dx,dy)
    def pt(u,v,h):return (x+u*dy+v*dx,y-u*dx+v*dy,z+h)
    def cube(u,v,h,w,d,b,key):m.box(pt(u,v,h),(w,d,b),key,yaw)
    width=2.874 if n==1 else 10.843
    back=2.62 if n==1 else 3.036
    stop=level.stop(k,x,y,dx,dy)
    def footprint(half,start,end):
        return Polygon([pt(i,j,0)[:2] for i,j in
                        ((-half,start),(half,start),(half,end),(-half,end))])
    # Frame the shaft around a real pocket. Neither a solid backing nor
    # a decorative static door is left behind the working leaves.
    slot=1.389 if n==1 else 1.767
    cheek=.5*width-slot
    for s in (-1.,1.):
        cube(s*(slot+.5*cheek),back*.5,1.447,cheek,back,2.894,'XR mahogany')
    cube(0.,back*.5,2.7635,2*slot,back,.261,'XR mahogany')
    _exchange_car(level,m,k,pt,cube,yaw,dx,dy,stop,slot,back,n==1)
    # Public car EXG projects beyond the original waiting-lobby floor.
    # Carry the walkable finish into the body and keep both side shafts
    # blocked. Leave a straight throat matching the physical door.
    throat=footprint(stop['clearWidth']*.5-.006,-.51,.336)
    car=footprint(stop['cabWidth']*.5-.171,.254,.208+stop['cabDepth']-.174)
    free=throat.union(car)
    level.area(free)
    level.block(footprint(.5*width,-.209,back).difference(free))
    cube(0,0,2.824,width+.037,.188,.227,'XR jasper')
    cube(0,-.121,2.738,width-.111,.093,.056,'XR brass')
    for i in range(n):
        if i==(n-1)//2:continue
        r=(i-(n-1)/2)*3.374
        cube(r,-.048,1.306,2.116,.119,2.612,'XR jasper')
        cube(r,-.112,1.217,1.824,.074,2.434,'XR gasket')
        for sign in (-1.,1.):
            cube(r+sign*.933,-.127,1.24,.124,.119,2.48,'XR brass')
            cube(r+sign*.439,-.148,1.185,.863,.039,2.367,'XR steel')
            cube(r+sign*.436,-.173,.177,.823,.014,.141,'XR smoke')
            cube(r+sign*.83,-.172,1.177,.019,.016,2.313,'XR bronze')
            cube(r+sign*1.027,-.094,1.32,.046,.101,2.629,'XR bronze')
        cube(r,-.127,2.45,1.899,.128,.124,'XR brass')
        cube(r,-.176,2.372,1.731,.06,.027,'XR light')
        cube(r,-.183,.019,1.827,.22,.038,'XR steel')
        cube(r,-.119,2.612,.517,.08,.153,'XR gasket')
        # Up chevron, and a seven-segment landing number set into smoked glass.
        lamps='XR indicator' if i==(n-1)//2 else 'XR led'
        for sign in (-1.,1.):
            m.bar(pt(r-.127,-.164,2.651),pt(r-.127+sign*.045,-.164,2.595),.012,.012,lamps)
        digit=0 if level.id=='EXG' else 1 if level.id=='EXP' else 5
        bits={0:'abcdef',1:'bc',5:'afgcd'}[digit]
        for bit,a,b,c,d in (('a',-.028,.049,.028,.049),('b',.028,.049,.028,0.),
                            ('c',.028,0.,.028,-.049),('d',-.028,-.049,.028,-.049),
                            ('e',-.028,0.,-.028,-.049),('f',-.028,.049,-.028,0.),('g',-.028,0.,.028,0.)):
            if bit in bits:m.bar(pt(r+.098+a,-.165,2.612+b),pt(r+.098+c,-.165,2.612+d),.009,.009,lamps)
        cube(r+1.21,-.059,1.118,.168,.124,.482,'XR smoke')
        for h in (1.046,1.198):
            m.pipe(pt(r+1.21,-.108,h),pt(r+1.21,-.149,h),.045,'XR brass',12)
            m.pipe(pt(r+1.21,-.149,h),pt(r+1.21,-.152,h),.029,'XR light',12)
    cube(0,-.482,2.923,width+.379,1.491,.135,'XR brass')
    cube(0,-1.121,2.851,width+.213,.071,.031,'XR light')
    level.out['doorways'].append(dict(lift=k,floor=level.id,plane=stop['plane'],inside=_vec(dx,dy),
                                      bottom=z,clear=stop['clear'],panels=stop['panels'],cabin=stop['cabin']))

def _stair(lo,hi,name,x0,x1,y,width,n):
    m=lo.mesh(name)
    dz=hi.z-lo.z;rise=dz/n;run=abs(x1-x0)/n
    s=1 if x1>x0 else -1
    lo.out['slopes'].append({'id':name,'label':hi.label,'level':hi.level,
                      'from':_pt(x0,y,lo.z),'to':_pt(x1,y,hi.z),'width':width-.204})
    for j in range(n):
        x=x0+(j+.5)*(x1-x0)/n
        z=lo.z+(j+1)*rise
        m.box((x,y,z-.5*rise-.033),(run+.003,width,rise+.066),'XR granite')
        m.box((x,y,z-.025),(run+.007,width+.008,.05),'XR calcite')
        m.box((x-s*(run*.5-.038),y,z+.003),(.049,width-.027,.006),'XR warning')
        if j%3==0:
            m.box((x-s*run*.51,y,z-.089),(.011,width-.342,.022),'XR light')
    m.bar((x0,y,lo.z-.126),(x1,y,hi.z-.126),width,.22,'XR jasper')
    for side in (-1.,1.):
        w=y+side*(width*.5-.044)
        p=(x0,w,lo.z);q=(x1,w,hi.z)
        m.quad(p,q,(x1,w,hi.z+.916),(x0,w,lo.z+.916),'XR coolglass')
        for h in (.084,.913):
            m.pipe((x0,w,lo.z+h),(x1,w,hi.z+h),.041,'XR steel',9)
        for i in range(0,n+1,3):
            x,v,z=_lerp(p,q,i/n);m.pipe((x,v,z),(x,v,z+.918),.028,'XR steel',8)
        for x,z,sg in ((x0,lo.z,-s),(x1,hi.z,s)):
            m.pipe((x,w,z+.913),(x+sg*.364,w,z+.913),.041,'XR steel',9)
    for x,z,sg in ((x0,lo.z,-s),(x1,hi.z,s)):
        for i in range(3):
            m.box((x+sg*(.23+.072*i),y,z+.006),(.039,width-.181,.012),'XR warning')
    m.done()

def _guards(level,m,x0,y0,x1,y1,h=1.139):
    _glass(m,(x0,y0),(x1,y1),level.z,h,'XR bronze','XR glass',1.461)
    m.pipe((x0,y0,level.z+h),(x1,y1,level.z+h),.043,'XR steel',9)
    level.block(LineString([(x0,y0),(x1,y1)]).buffer(.067,cap_style=2))

def _approach(ground,plaza,bridge):
    m=ground.mesh('Terminal arrival and lift')
    ground.area(34.524,22.135,37.25,27.107)
    ground.area(34.524,25.488,61.621,27.107)
    ground.area(57.825,22.798,61.821,27.107)
    # The service link stops at the actual end of the boarding island.
    apron=S.union_all(ground.a).intersection(box(43.41,22.794,61.81,27.117))
    m.extrude(apron,BASE-.132,BASE,'XR granite','XR travertine',False)
    for i in range(3):
        m.bar((43.47,26.27+i*.079,BASE+.008),(59.59,26.27+i*.079,BASE+.008),.042,.015,'XR warning')
    _lift(ground,m,'EX',61.746,24.105,1.,0.,1)
    m.box((63.05,24.105,(BASE+P)*.5+1.443),(2.688,2.776,P-BASE-2.911),'XR bronze')
    m.box((63.05,24.105,P-.094),(2.774,2.85,.183),'XR steel')
    m.done()
    plaza.area(26.471,-17.758,34.64,23.21)
    plaza.area(25.134,-17.758,32.501,-14.15)
    plaza.area(34.18,21.15,46.607,27.753)
    plaza.area(29.66,20.68,36.546,27.753)
    foyer=box(44.802,21.27,65.18,28.712).difference(box(48.,22.775,58.38,25.398))
    plaza.area(foyer)
    plaza.area(40.265,18.194,45.37,23.198)
    plaza.area(33.061,4.976,39.046,10.019)
    plaza.area(63.85,.185,73.875,6.184)
    plaza.area(84.326,-19.348,90.86,-11.192)
    plaza.area(-46.562,-17.753,-42.092,13.626)
    plaza.area(-51.525,8.315,-45.762,13.681)
    bridge.area(-38.84,-17.756,20.929,-14.181)
    # The stairs overlap surfaces at the ends only. A radial standing probe
    # on the level side is never required to cross a rail or a door leaf.
    bridge.path((-37.91,-15.96),(19.73,-15.96))
    m=bridge.mesh('Forum south walk / two rising flights')
    m.extrude(bridge.a[0],BR-.244,BR,'XR granite','XR travertine',False)
    for y in (-17.722,-14.233):
        _guards(bridge,m,-38.18,y,20.28,y)
        m.bar((-38.15,y,BR-.061),(20.28,y,BR-.061),.112,.078,'XR brass')
    for x in range(-38,21,2):
        m.bar((x,-17.697,BR+.003),(x,-14.227,BR+.003),.016,.006,'XR seam')
    m.done()
    _stair(ground,plaza,'EX-ST',58.38,48.,24.083,2.478,39)
    _stair(plaza,bridge,'EX-W',-42.693,-38.236,-15.962,3.375,12)
    _stair(plaza,bridge,'EX-E',25.774,20.312,-15.962,3.375,12)
    m=plaza.mesh('Arrival court and public lift')
    _lift(plaza,m,'EX',61.746,24.105,1.,0.,1)
    _guards(plaza,m,48.074,22.736,58.421,22.736)
    _guards(plaza,m,48.074,25.445,58.421,25.445)
    _guards(plaza,m,58.432,22.736,58.432,25.445)
    _guards(plaza,m,-42.194,-13.91,-42.194,13.57)
    _guards(plaza,m,26.596,-13.91,26.596,19.38)
    # Side returns conceal the old raised podium riser, not a second slab.
    _wall(m,(-42.189,-13.881),(-42.189,13.57),P,.792,'XR granite')
    _wall(m,(26.558,-13.875),(26.558,18.412),P,.794,'XR granite')
    _ceiling(m,box(43.02,20.32,65.47,29.07),14.188,'XR pearl')
    for j in range(9):
        x=44.115+2.51*j
        m.box((x,25.01,14.12),(.103,6.924,.113),'XR ice')
    m.done()

def _tree(level,m,x,y,r,h,seed):
    """Circular floor pit, tapered trunk, forks, branchlets and folded leaves."""
    z=level.z;level.circle(x,y,r+.098)
    level.l.append(Point(x,y).buffer(r*.986,quad_segs=12))
    m.pipe((x,y,z-.103),(x,y,z-.014),r,'XR walnut',32)
    m.ring((x,y,z+.032),(0,0,1),r,.068,'XR bronze',32,6)
    m.ring((x,y,z+.036),(0,0,1),r+.078,.026,'XR brass',32,6)
    for a in _angles(21):
        m.bar((x+.342*r*cos(a),y+.342*r*sin(a),z+.019),(x+.949*r*cos(a),y+.949*r*sin(a),z+.019),.022,.031,'XR smoke')
    def vec(t,q,w):
        return x+q*cos(t),y+q*sin(t),z+w
    for i in range(5):
        m.pipe(vec(seed+i*1.257,r*.41,.01),vec(seed,.11,.639),r*.095,'XR bark',7,r*.139)
    base=(x,y,z-.012);fork=vec(seed,h*.03,h*.329)
    m.pipe(base,fork,r*.163,'XR bark',10,r*.109)
    for j in range(8):
        a=seed+j*2.399963
        H=h*(.567+.048*j)
        spread=h*(.215+.066*sin(2.5*a)-.009*j)
        t=vec(a,spread*.565,H*.831)
        m.pipe(fork,t,r*.071,'XR bark',7,r*.036)
        for side in (-1,1):
            ang=a+side*.39
            v=vec(ang,spread,H)
            m.pipe(t,v,r*.041,'XR bark',6,.011*r)
            for l in range(3):
                b=ang+.883*l
                p=(v[0]+.591*r*cos(b),v[1]+.591*r*sin(b),v[2]+r*(.16+.219*l))
                m.pipe(v,p,.02*r,'XR bark',5,.008*r)
                for k in range(15):
                    d=b+2.39996*k
                    rad=r*(.248+.566*abs(sin(k*.27+l+j)))
                    q=(p[0]+rad*cos(d),p[1]+rad*sin(d),p[2]+r*.492*sin(1.94*d))
                    a0=_lerp(p,q,.35)
                    y0=_lerp(p,q,.769)
                    tip=(y0[0],y0[1],y0[2]+.073*r)
                    key=('XR fern','XR jade','XR leaves','XR tip','XR jade')[(k+j+l)%5]
                    for sign in (-1,1):
                        edge=(y0[0]-sign*.071*r*sin(d),y0[1]+sign*.071*r*cos(d),y0[2])
                        if sign>0:m.quad(a0,tip,q,edge,key)
                        else:m.quad(a0,edge,q,tip,key)

def _pendant(m,x,y,z,d,r):
    m.pipe((x,y,z),(x,y,z-d),.013,'XR bronze',6)
    m.pipe((x,y,z-d),(x,y,z-d-.11),r*.47,'XR brass',10,r)
    m.pipe((x,y,z-d-.111),(x,y,z-d-.124),r*.943,'XR light',10)
def _portico(level,m,a,b,w,h,door=None):
    # a,b are end points of the public connector centreline.
    L=hypot(b[0]-a[0],b[1]-a[1]);dx=(b[0]-a[0])/L;dy=(b[1]-a[1])/L
    side=(-dy,dx)
    def p(v,u):return a[0]+v*dx-dy*u,a[1]+v*dy+dx*u
    for s in (-1,1):
        q=p(0,s*w);r=p(L,s*w)
        _wall(m,q,r,P,h,'XR granite',.11)
        _rail(m,q,r,P+h-.292,.122,.063,'XR brass')
        level.block(LineString([q,r]).buffer(.069,cap_style=2))
    m.bar((*a,P+h),(*b,P+h),2*w,.107,'XR pearl')
    for g in (-1,1):
        _rail(m,p(.017,g*(w-.334)),p(L-.017,g*(w-.334)),P+h-.087,.109,.082,'XR light')
    if door is not None:
        center=p(door,0)
        _jamb(m,center,side,P,w,h)
        for s in (-1,1):
            level.block(LineString([p(door,s*1.424),p(door,s*w)]).buffer(.153,cap_style=2))

def _dome(t,m):
    # Re-use the official circular drum itinerary rather than a freehand
    # ellipse. Its centre lies directly over the rotunda, not tower 1.
    ring=_profile(DRUM,29.73)
    coords=list(ring.exterior.coords)[:-1]
    cx,cy=ring.centroid.x,ring.centroid.y
    ringArea=round(float(ring.area),2)
    t.out['atrium']={'at':_pt(cx,cy,P),'sectionAreaM2':ringArea,'surveyCeiling':33.205}
    for a,b in _pairs(coords):
        _glass(m,a,b,19.105,12.811,'XR steel','XR coolglass',1.929,False)
        _rail(m,a,b,25.327,.187,.331,'XR bronze')
        _rail(m,a,b,26.279,.223,.21,'XR brass')
        _rail(m,a,b,31.78,.242,.295,'XR steel')
    # Finish the stepped original roof around the new high-level opening.
    h=box(75.97,-8.198,99.587,15.219).difference(ring.buffer(-.071))
    m.extrude(h,18.877,19.194,'XR bronze','XR granite')
    # No floating deck beyond the diameter of the measured lantern.
    # The surrounding roof is retained except for the clipped slot.
    m.extrude(ring.buffer(.20).difference(ring.buffer(-.118)),26.129,26.278,'XR smoke','XR steel')
    for z,r,c in ((31.777,11.22,'XR bronze'),(30.22,8.682,'XR brass'),(29.9,2.733,'XR gilt')):
        m.ring((cx,cy,z),(0,0,1),r,.119,c,60,6)
    for a in _angles(32):
        m.bar((cx+2.749*cos(a),cy+2.749*sin(a),29.90),(cx+11.323*cos(a),cy+11.323*sin(a),31.803),.144,.151,'XR brass')
    # A gilded, shallow inverted canopy with an open centre. Polished lips
    # and the shadow gaps are geometry, and the upper glazing remains visible.
    for j in range(11):
        lo=8.22+j*.271;hi=lo+.255
        z0=17.363+(lo-8.22)**2*.164;z1=17.363+(hi-8.22)**2*.164
        for a in _angles(72):
            v=a+tau/72
            def pt(angle,r,z):return cx+r*cos(angle),cy+r*sin(angle),z
            m.quad(pt(a,lo,z0),pt(v,lo,z0),pt(v,hi,z1),pt(a,hi,z1),'XR brass' if j%3 else 'XR gilt')
        if j in (0,4,9):
            m.ring((cx,cy,z0-.026),(0,0,1),lo,.037,'XR light',72,5)
    for a in _angles(12):
        m.pipe((cx+9.47*cos(a),cy+9.47*sin(a),17.564),(cx+9.47*cos(a),cy+9.47*sin(a),19.074),.026,'XR bronze',7)
    return ring

def _atrium(t):
    m=t.mesh('Rotunda / glass lantern and gilded canopy')
    r=_dome(t,m)
    lower=box(73.48,-11.523,99.736,13.914).union(box(75.47,13.733,98.113,30.798))
    t.area(lower)
    _ceiling(m,lower.difference(r.buffer(-.23)),18.791,'XR brass')
    # Harbour glass wall above the outside station wall; do not carry any
    # partitions down to the service lanes below.
    _glass(m,(98.,30.748),(75.57,30.748),P,7.892,'XR bronze','XR glass',1.509)
    for side in (75.564,98.024):
        _wall(m,(side,13.895),(side,27.18),P,7.89,'XR granite')
        _wall(m,(side,30.29),(side,30.74),P,7.89,'XR granite')
        _wall(m,(side,27.18),(side,30.29),P+3.378,4.512,'XR granite')
        for j in range(5):_pendant(m,side+(.471 if side<80 else -.471),15.973+3.03*j,18.776,1.631,.24)
    for y in (15.56,20.821,26.084):
        for x in (77.117,96.343):_column(t,m,x,y,.476,7.933)
    for p,q in (((73.58,-11.426),(84.405,-11.426)),((90.738,-11.426),(99.668,-11.426)),
                ((73.58,-11.426),(73.58,.248)),((73.58,6.054),(73.58,13.83)),
                ((99.623,-11.426),(99.623,13.831)),((73.578,13.828),(75.553,13.828)),
                ((98.033,13.822),(99.618,13.822))):
        _wall(m,p,q,P,7.936,'XR mahogany')
    for i,(x,y) in enumerate(((76.69,-8.671),(97.347,-8.631),(76.37,11.361),(97.23,11.36))):
        _column(t,m,x,y,.571,7.933)
    for j,y in enumerate((-.451,2.526,5.503)):
        m.box((98.876,y,P+3.027),(1.317,2.796,5.942),'XR bronze')
        m.box((98.159,y,P+3.063),(.122,2.521,5.633),'XR solar')
        m.box((98.074,y,P+5.422),(.126,2.013,.137),'XR light')
    t.block(97.953,-1.916,99.739,6.978)
    _reception(t,m,85.861,23.113,5.987)
    for y in (18.69,27.44):
        m.box((85.934,y,18.66),(13.73,.184,.154),'XR light')
    m.done()
    m=t.mesh('Atrium / individual tree wells and branching canopies')
    for j,(x,y,r,h) in enumerate(((81.912,-3.113,1.28,6.866),(92.537,2.83,1.505,8.073),
                                  (82.195,9.125,1.166,6.637),(89.963,16.76,1.183,6.616))):
        _tree(t,m,x,y,r,h,1.315*j+.3)
    m.done()
    t.path((73.436,3.2),(87.64,3.2),(87.64,-11.851))
    t.path((87.64,3.2),(87.64,12.99),(85.88,18.977),(90.61,19.96),(92.134,24.795),(91.332,28.634))

# x0,y0,x1,y1, ceiling height and door intervals on each wall.
ROOMS={
 'E1':(68.965,-42.419,107.121,-18.792,6.269,{'N':[(84.427,90.72)]}),
 'E2':(38.789,-12.902,64.313,18.778,6.27,{'N':[(40.331,45.294)],'E':[(.286,6.028)],'W':[(5.088,9.934)]}),
 'E3':(-81.47,-2.192,-51.262,22.486,5.895,{'E':[(8.435,13.552)],'S':[(-73.49,-70.15)]}),
}
def _seat(level,m,x,y,width=2.84):
    z=level.z
    level.block(x-width*.5-.082,y-.43,x+width*.5+.082,y+.43)
    for s in (-1.,1.):
        m.box((x+s*(width*.5-.216),y,z+.174),(.151,.527,.348),'XR bronze')
        m.box((x+s*width*.5,y,z+.479),(.084,.761,.408),'XR ash')
    for j in range(3):
        q=x+width*(j-1)/3.
        m.box((q,y,z+.407),((width-.073)/3,.714,.143),'XR teal')
        m.box((q,y+.322,z+.664),((width-.073)/3,.132,.493),'XR navy',0.,0.,-.123)
    m.box((x,y-.359,z+.294),(width,.084,.081),'XR brass')

def _lobbies(t):
    m=t.mesh('Open entrances / rail carriers, door leaves and gallery')
    # Centre axes share their endpoints with the actual lobby wall gaps.
    _portico(t,m,(34.891,7.501),(38.851,7.501),2.439,5.047,.382)
    _portico(t,m,(42.811,18.677),(42.811,22.204),2.474,3.118,None)
    _portico(t,m,(64.191,3.161),(73.669,3.161),2.884,6.117,None)
    _portico(t,m,(87.575,-18.862),(87.575,-11.33),3.136,6.112,None)
    _portico(t,m,(-51.356,10.97),(-46.429,10.97),2.573,5.152,4.421)
    m.done()
    for k,(x0,y0,x1,y1,h,openings) in ROOMS.items():
        m=t.mesh(k+' / polished stone hall and lift vestibule')
        t.area(x0,y0,x1,y1)
        z=P
        for side,a,b in (('N',x0,x1),('S',x0,x1),('E',y0,y1),('W',y0,y1)):
            def p(v):
                if side=='N':return v,y1
                if side=='S':return v,y0
                if side=='E':return x1,v
                return x0,v
            last=a
            for f,g in openings.get(side,[])+[(b,b)]:
                if f-last>.061:
                    _wall(m,p(last),p(f),z,h,'XR granite',1.886*.083,1.845)
                    t.block(LineString([p(last),p(f)]).buffer(.092,cap_style=2))
                if g>f:
                    clear=3.091 if k=='E2' and side=='N' else 5.013 if (side=='W' or k=='E3') else 6.063
                    _rail(m,p(f),p(g),z+.5*(clear+h),.176,h-clear,'XR mahogany')
                last=g
        m.box(((x0+x1)/2,(y0+y1)/2,z+h+.054),(x1-x0,y1-y0,.109),'XR pearl')
        for side in (1.24,1.562):
            for x in (x0+side,x1-side):
                _rail(m,(x,y0+.65),(x,y1-.65),z+h-.072,.186,.142,'XR brass' if side<1.5 else 'XR light')
            for y in (y0+side,y1-side):
                _rail(m,(x0+1.872,y),(x1-1.872,y),z+h-.066,.13,.116,'XR brass' if side<1.5 else 'XR light')
        for x in (x0+3.016,x1-3.016):
            for y in (y0+3.32,y1-3.32):_column(t,m,x,y,.591,h)
        u,v,d=GRID[k]
        _lift(t,m,k,u,v,0.,d)
        # A tall polished stone shaft behind the active landing bank.
        a=v+d*1.529
        m.box((u,a,z+2.893+(h-2.893)*.5),(10.843,3.04,h-2.893),'XR mahogany')
        for j in range(-4,5):
            m.box((u+j*1.171,v-d*.076,z+(h+3.071)*.5),(.025,.163,h-3.071),'XR bronze')
        for j in (-1.,0.,1.):_pendant(m,u+3.287*j,v-d*3.737,z+h,1.197,.266)
        for j in range(-6,7):
            m.box((u+j*.659,v-d*3.197,z+h-.138),(.178,5.28,.212),'XR brass')
        if k=='E1':
            _reception(t,m,97.361,-28.744,5.719)
            _seat(t,m,75.827,-27.721,3.739);_seat(t,m,75.827,-31.493,3.739)
            _tree(t,m,100.651,-23.632,.886,4.392,1.26)
        elif k=='E2':
            _reception(t,m,49.1,-3.214,5.237)
            _seat(t,m,56.37,-5.203);_seat(t,m,60.444,-5.203)
            _tree(t,m,60.593,8.718,.831,4.319,1.67)
        else:
            _reception(t,m,-58.577,4.677,5.23)
            _seat(t,m,-74.02,6.41);_seat(t,m,-74.02,10.48)
            _tree(t,m,-58.504,16.728,.982,4.49,2.37)
        m.done()
    t.path((60.646,24.105),(60.616,26.711),(46.415,26.711),(46.353,23.375),(42.795,22.496),(42.814,18.399),(46.291,12.005),(53.8,12.005),(53.8,13.52))
    t.path((48.,24.083),(42.795,24.083),(42.795,18.379),(42.751,7.521),(31.256,7.521),(31.168,-15.962),(25.774,-15.962))
    t.path((53.8,13.52),(53.8,3.16),(73.796,3.16),(87.595,3.16),(87.595,-18.914),(87.74,-36.22))
    t.path((-42.693,-15.962),(-44.473,-15.962),(-44.473,10.972),(-52.099,10.972),(-66.,10.972),(-66.,16.29))

def _finishes(t):
    """One continuous walking surface, including true circular planting holes."""
    m=t.mesh('Concourse / limestone, circular wells and expansion joints')
    g=S.union_all(t.a,grid_size=.0005)
    if t.l:g=g.difference(S.union_all(t.l))
    # Keep the grade clear where the original staircase rises through it.
    m.extrude(g,P-.127,P,'XR jasper','XR polished',False)
    for axis in (0,1):
        for j in range(-55 if axis==0 else -27,65 if axis==0 else 20):
            a=j*1.789
            path=LineString([(a,-47.),(a,32.)] if axis==0 else [(-86,a),(111.,a)])
            for piece in S.get_parts(path.intersection(g)):
                if piece.geom_type!='LineString' or piece.length<.086:continue
                _rail(m,piece.coords[0],piece.coords[-1],P+.002,.012,.004,'XR seam')
    for k,(x0,y0,x1,y1,h,gaps) in ROOMS.items():
        x,y,d=GRID[k]
        for a in (-5.6,5.6):
            _rail(m,(x+a,y-d*.438),(x+a,y-d*5.77),P+.005,.102,.007,'XR jasper')
        for c in (5.84,5.997):
            _rail(m,(x-5.663,y-c*d),(x+5.663,y-c*d),P+.006,.076,.009,'XR brass')
    m.done()

def _chair(m,x,y,z,side=1):
    # The seat faces along +t (side=1) or -t (side=-1).
    for a in _angles(5):
        p=x+.317*cos(a);q=y+.317*sin(a)
        m.bar((x,y,z+.168),(p,q,z+.089),.057,.059,'XR smoke')
        m.pipe((p-.036,q,z+.045),(p+.036,q,z+.045),.045,'XR gasket',9)
    m.pipe((x,y,z+.115),(x,y,z+.382),.052,'XR steel',10)
    m.pipe((x,y,z+.228),(x,y,z+.416),.081,'XR anthracite',10)
    m.box((x,y,z+.426),(.566,.539,.061),'XR anthracite')
    m.box((x,y,z+.478),(.528,.508,.074),'XR navy')
    for s in (-1,1):
        m.bar((x+s*.258,y,z+.426),(x+s*.304,y+.03,z+.683),.034,.042,'XR smoke')
        m.box((x+s*.296,y,z+.69),(.064,.286,.034),'XR anthracite')
        m.bar((x+s*.192,y-side*.224,z+.409),(x+s*.223,y-side*.316,z+1.081),.037,.047,'XR anthracite')
    m.box((x,y-side*.289,z+.849),(.476,.066,.49),'XR teal',0,0,.115*side)
    for a in range(6):
        m.box((x,y-side*(.314+.0092*a),z+.638+a*.077),(.446,.013,.014),'XR anthracite')

def _desk(f,m,x,y,n):
    z=f.z
    f.block(x-1.122,y-1.484,x+1.122,y+.502)
    m.box((x,y,z+.745),(2.168,.898,.059),'XR ash')
    m.box((x,y,z+.772),(2.181,.902,.028),'XR pearl')
    m.box((x,y+.383,z+.935),(2.136,.089,.315),'XR linen')
    for s in (-1.,1.):
        x1=x+s*.932
        m.box((x1,y,z+.358),(.071,.65,.717),'XR steel')
        m.box((x1,y,z+.052),(.156,.769,.104),'XR anthracite')
    _chair(m,x,y-1.036,z)
    m.box((x,y+.158,z+.811),(.358,.208,.039),'XR smoke')
    m.pipe((x,y+.184,z+.806),(x,y+.184,z+1.111),.044,'XR steel',8)
    m.box((x,y+.123,z+1.156),(.697,.059,.424),'XR gasket')
    m.box((x,y+.091,z+1.158),(.661,.011,.379),'XR blue')
    m.box((x+.302,y+.081,z+.96),(.017,.009,.008),'XR indicator')
    m.box((x,y-.203,z+.804),(.497,.181,.035),'XR gasket')
    for j in range(4):
        for i in range(14):
            m.box((x-.216+.033*i,y-.266+.039*j,z+.824),(.028,.033,.011),'XR smoke')
    m.box((x+.345,y-.172,z+.813),(.085,.137,.047),'XR smoke')
    m.box((x-.752,y-.041,z+.795),(.246,.322,.023),'XR paper',-.21)
    if n%2:
        m.pipe((x+.728,y+.092,z+.788),(x+.728,y+.092,z+.906),.049,'XR paper',11,.056)
        m.pipe((x+.728,y+.092,z+.905),(x+.728,y+.092,z+.908),.044,'XR walnut',11)
    # Anchors refer to the visible geometry; no fictitious UI or active logic.
    f.out['workstations'].append(dict(id=f.id+'-PC'+str(n),floor=f.id,
        at=_pt(x,y-1.974,z),seat=_pt(x,y-1.036,z+.515),facing=_vec(0.,1.),
        monitor=_pt(x,y+.084,z+1.158),display_m=[.661,.379],keyboard=_pt(x,y-.203,z+.824)))

def _meeting(f,m):
    z=f.z;x=-66.081;y=4.807
    for a,b in (((-78.,.217),(-54.,.217)),((-78.,.217),(-78.,9.368)),((-54.,.217),(-54.,9.368)),
                ((-78.,9.368),(-67.508,9.368)),((-64.519,9.368),(-54.,9.368))):
        _glass(m,a,b,z,3.175,'XR bronze','XR glass',1.398)
        _rail(m,a,b,z+1.053,.033,.078,'XR pearl')
        f.block(LineString([a,b]).buffer(.065,cap_style=2))
    m.box((x,y,z+.736),(10.828,2.196,.114),'XR walnut')
    for j in (-1.,0.,1.):
        m.box((x+j*3.918,y,z+.345),(.413,1.311,.69),'XR bronze')
        m.box((x+j*3.918,y,z+.796),(.637,.22,.018),'XR anthracite')
    f.block(x-5.607,y-2.341,x+5.607,y+2.341)
    for j in range(-3,4):
        for s in (-1.,1.):
            _chair(m,x+1.497*j,y+1.763*s,z,-s)
    m.box((x,.371,z+1.503),(5.819,.197,2.533),'XR gasket')
    m.box((x,.476,z+1.503),(5.69,.024,2.387),'XR blue')
    f.block(x-2.918,.19,x+2.918,.496)
    _seat(f,m,-75.911,4.886,3.18)
    f.path((-66.,16.29),(-66.,9.391),(-66.,8.029),(-72.99,8.03),(-73.318,2.361))

def _office(w,out,k):
    low,h=office(k);z=low+.04
    level=_Level(w,out,'EX'+k[-1]+'O',TITLES[k],'15F',z)
    g=_profile(k,low+.585*h)
    out['sections'][k]=dict(area_m2=round(g.area,2),survey_mpd=round(low+.585*h,6),
        office_floor=round(z,6),survey_id=ID[k],window_index=OFFICE_INDEX)
    room=g.buffer(-.21,join_style=2)
    level.area(room)
    m=level.mesh(k+' / true floor section and perimeter glass')
    m.extrude(g,low-.106,z,'XR seam','XR carpet',False)
    h1=low+h-.191
    _ceiling(m,g,h1,'XR pearl')
    # Full measured curvature retained, with a low stone sill behind the
    # existing survey spandrel and a clear view through the replaced band.
    row=list(g.exterior.coords)[:-1]
    for a,b in _pairs(row):
        if hypot(a[0]-b[0],a[1]-b[1])<.007:continue
        lip=low+.245*h
        _glass(m,a,b,lip-.015,low+h-.079-lip,'XR bronze','XR glass',1.64,False)
        _rail(m,a,b,lip,.217,.103,'XR granite')
        _rail(m,a,b,h1,.164,.229,'XR pearl')
        _rail(m,a,b,z+(lip-z)*.48,.163,(lip-z)*.989,'XR mahogany')
    x,y,d=GRID[k]
    _lift(level,m,k,x,y,0.,d)
    m.box((x,y+d*1.51,(z+h1+2.895)*.5),(10.844,3.008,h1-z-2.896),'XR mahogany')
    # Coffered ceiling and recessed linear luminaires follow the perimeter.
    x0,y0,x1,y1=room.bounds
    for i in range(1,ceil((x1-x0)/2.44)):
        xq=x0+i*2.44
        clipped=room.intersection(LineString([(xq,y0-.3),(xq,y1+.3)]))
        for a in S.get_parts(clipped):
            if a.geom_type!='LineString' or a.length<.43:continue
            u,v=a.bounds[1],a.bounds[3]
            _rail(m,(xq,u),(xq,v),h1-.014,.029,.027,'XR smoke')
            for lo,hi in _div(u,v,max(1,round((v-u)/5.7))):
                if hi-lo>2.58:
                    _rail(m,(xq,lo+.692),(xq,hi-.692),h1-.048,.238,.069,'XR steel')
                    _rail(m,(xq,lo+.732),(xq,hi-.732),h1-.086,.181,.024,'XR ice')
    m.done()
    m=level.mesh(k+' / workstations and fitted rooms')
    if k=='E3':
        _meeting(level,m)
        for i,u in enumerate((-76.8,-72.871,-59.108,-55.183)):
            _desk(level,m,u,17.946,i)
    elif k=='E1':
        for j,v in enumerate((-39.74,-33.613,-27.486,-21.359)):
            for i,u in enumerate((74.353,79.021,97.081,101.749)):
                _desk(level,m,u,v,4*j+i)
        _seat(level,m,86.769,-21.931,3.187)
        _tree(level,m,64.964,-30.318,.647,2.861,.7)
        level.path((87.74,-36.22),(87.74,-30.027),(79.021,-30.027))
    else:
        for j,v in enumerate((-12.551,-6.651,-.751,5.149)):
            for i,u in enumerate((42.29,46.573,59.778,64.062)):
                _desk(level,m,u,v,4*j+i)
        _seat(level,m,54.817,23.103,3.143)
        _tree(level,m,40.126,17.804,.763,2.724,.4)
        level.path((53.8,13.52),(53.8,3.174),(46.573,3.174))
    m.done()
    level.finish()

def furnish_exchange_rooms(w,out):
    """Write interior geometry to its own pack and extend the route manifest."""
    for key in ('floors','slopes','lifts','entries','paths','doorways','workstations'):
        out.setdefault(key,[])
    out['sections']={}
    out['source']={'measured':['Five LandsD survey meshes','original global mPD elevations',
                               'stair incline, podium, office sections, rotunda perimeter'],
                   'inferred':['circulation in the public halls','new accessible lift','office and furniture layouts'],
                   'units':'metres, EPSG:2326 minus (834450,816250), z in mPD'}
    start=w.nf
    ground=_Level(w,out,'EXG','交易廣場巴士總站','G',BASE)
    plaza=_Level(w,out,'EXP','交易廣場','1F',P)
    bridge=_Level(w,out,'EXW','富臨閣南廊','平台',BR)
    _approach(ground,plaza,bridge)
    _lobbies(plaza)
    _atrium(plaza)
    _finishes(plaza)
    for x,y in ((35.895,22.823),(44.108,26.306),(59.41,26.351),(60.646,24.105)):
        out['entries'].append(_pt(x,y,BASE))
    ground.path((35.896,22.664),(35.896,26.296),(59.408,26.296),(59.408,24.105),(60.646,24.105))
    ground.path((59.408,24.105),(58.38,24.083),(48.,24.083,P),(46.464,24.083,P))
    plaza.path((27.4,-15.962),(25.774,-15.962),(20.312,-15.962,BR),
               (-38.236,-15.962,BR),(-42.693,-15.962),(-44.473,-15.962))
    for area in (ground,plaza,bridge):area.finish()
    for k in ID:_office(w,out,k)
    for lift in out['lifts']:
        if lift['id'] not in TITLES:continue
        for stop in lift['stops']:
            out['paths'].append([stop['at'],stop['plane'],stop['insideAt']])
    out['cuts']={k:[[a,b] for a,b in _cuts(k)] for k in sorted(IDS)}
    out['frames']={'x':_vec(1,0),'y':_vec(0,1),'origin':_pt(0.,0.,0.)}
    out['cameras']={
        'street':[_pt(44.28,26.348,5.774),_pt(59.333,25.47,5.77),28],
        'stair':[_pt(59.703,24.176,5.784),_pt(48.081,24.117,11.856),24],
        'rotunda':[_pt(74.155,3.303,12.556),_pt(88.616,4.125,16.226),24],
        'arrival':[_pt(86.376,-10.763,12.582),_pt(87.129,5.1,15.936),24],
        'harbour':[_pt(91.822,17.494,12.452),_pt(89.629,30.817,14.61),32],
        'bank':[_pt(87.549,-24.651,12.451),_pt(87.774,-37.616,12.69),35],
        'office':[_pt(87.713,-31.149,office('E1')[0]+1.675),_pt(74.271,-28.63,office('E1')[0]+1.46),28]}
    out['triangles']=int(w.nf-start)
    _survey.cache_clear()
    return int(w.nf-start)
