"""Measured intersections of Central's public walkways with the built fabric.

Sources: Lands Department 3D map model and building data via CSDI, survey3d
and geometry_atlas. Route nodes from the city's OpenStreetMap / Geofabrik
extract, © OpenStreetMap contributors (ODbL 1.0). Crossing checks are based on
the clearance/1.0 swept volume report for 49612107241. The exchange elevation
10.858 mPD = measured 10.818 mPD plus a finish. Hong Kong Station uses
9.88 mPD matched to the elevated route, not the underground paid platform.

https://www.mtr.com.hk/archive/en/services/layouts/hok.pdf
https://ifc.com.hk/en/office/location/
https://commons.wikimedia.org/wiki/Category:Harbour_View_Street
https://web.p-t-group.com/en/project-detail.php?projects_id=2

Measured: retained tower and podium triangles, crossing faces and bends.
Inferred: localized reveals, internal portals, soffit ribs, screening,
transfer lintels, bearings and lights. Existing bridge slabs, finish levels,
navigation and stair profiles stay with footbridges. No through-route is
inferred beyond an isolated bridge endpoint. Model only, no structural rating.

Called at the world-coordinate Pack.put boundary. A cut is authorized by both
a named source element and a finite, oriented corridor section. All trims use
the actual walk grade, including both ends of the two staircases.
"""
from math import cos,sin,atan2,hypot,ceil,pi
from functools import lru_cache
import numpy as np
from meshkit import mxy,angle,table

LA='36 中環 / Public gallery thresholds'
L=9.88
P=10.858
BASE='3432516118'
STATION='3432516207'
POD='3421916245'
HOTEL='3417916354'
E1='3434916064'
JARDINE='3444516024'
HALL='ONE_L1'
# Input data stored in the Man Cheung axis; Z is absolute mPD.
# Start and end are snapped to the actual occupied first floor and arcade.
RAMPS=(
    ((1229261628,148554980,1229261632),(-76.75,-69.23,L),(-76.75,-74.587,L),
        (-77.0117,-89.3768,P),(-77.019,-89.7872,P),(-77.0731,-93.2667,P)),
    ((1229261629,148554976,1229261631),(-42.3,-70.37,L),(-42.3,-74.587,L),
        (-41.8821,-89.7439,P),(-41.8705,-90.1645,P),(-41.9274,-93.8141,P)),
    ((148554991,1229261627),(-5.55,-70.54,L),(-5.55,-74.587,L),
        (-5.3773,-86.3956,P),(-5.3726,-86.7233,P),(-5.4918,-94.3814,P)),
    ((1229261626,849116696,1229261625),(28.,-70.70,L),(28.,-74.587,L),
        (28.5785,-86.7691,P),(28.5946,-87.1072,P),(28.4731,-94.9102,P)))
EAST=((112.6131,-93.0601,P),(111.8345,-143.065,P),(114.4441,-143.1057,P))
SOUTH=((63.4679,-173.7705,L),(64.2663,-161.9448,L),(65.0394,-152.6951,3.938))
JH=((156.9152,-160.202,L),(210.1288,-160.3332,L),
    (210.1487,-158.3956,L),(210.2992,-144.0828,3.9497))
# Platform route 32511953 with its west, north and south arms.
NW=((-160.4,-63.0984),(-157.1816,-63.6732),(-154.0843,-64.2255),
    (-146.4274,-69.9297),(-149.3126,-78.9311),(-138.4691,-84.7429))
NORTH=((-159.,-41.957),(-151.0069,-50.4781),(-149.8213,-51.7377),
       (-142.9157,-61.9472),NW[3])
SW=((-143.2226,-103.7709),(-141.1886,-93.7598),NW[-1])
FOUR=((-185.7936,-13.396,L),(-181.725,-17.733,L))
TRACKS=(NW,NORTH,SW)

def pairs(q):
    return zip(q,q[1:])

class Run:
    """Right-handed (distance, left, height above graded floor)."""
    def __init__(self,a,b):
        self.a=a
        self.b=b
        dx,dy=b[0]-a[0],b[1]-a[1]
        self.d=hypot(dx,dy)
        self.x=dx/self.d
        self.y=dy/self.d
        self.grade=(b[2]-a[2])/self.d
        self.o=mxy(*a)
        self.c=self.x*cos(angle)-self.y*sin(angle)
        self.s=self.x*sin(angle)+self.y*cos(angle)
    def __call__(self,t,d=0.,z=0.):
        return (self.o[0]+self.c*t-self.s*d,self.o[1]+self.s*t+self.c*d,
                self.o[2]+t*self.grade+z)
    def local(self,xyz):
        t=xyz-self.o
        d=t[:,0]*self.c+t[:,1]*self.s
        return np.column_stack((d,t[:,1]*self.c-t[:,0]*self.s,t[:,2]-self.grade*d))
    def world(self,xyz):
        u,v,w=xyz.T
        return np.column_stack((self.c*u-self.s*v,self.s*u+self.c*v,w+self.grade*u))+self.o

@lru_cache(1)
def _sections():
    cuts={}
    def add(keys,a,b,w,h,under=.154,lead=.045,tail=.045):
        r=Run(a,b)
        lo=(-lead,-w/2,-under)
        hi=(r.d+tail,w/2,h)
        pts=np.asarray([r(t,d,z) for t in (lo[0],hi[0]) for d in (lo[1],hi[1]) for z in (lo[2],hi[2])])
        for key in keys:
            cuts.setdefault(key,[]).append((r,lo,hi,pts.min(0),pts.max(0)))
    for ids,a,b,c,d,e in RAMPS:
        add((STATION,BASE),a,b,4.221,3.151)
        add((STATION,BASE),b,c,4.241,3.187)
        add((BASE,),c,e,4.206,3.176)
    # The east gallery returns behind the bottom edge of E1. Its highest
    # transfer web remains above the public ceiling; do not cut the tower body.
    add((E1,BASE),(111.985,-133.40,P),EAST[1],4.211,3.124,.119,.033,.22)
    add((E1,BASE),EAST[1],EAST[2],4.194,3.12,.119,.15,.098)
    add((BASE,E1),SOUTH[0],SOUTH[1],4.176,3.143,.288,.038,.303)
    add((BASE,E1),SOUTH[1],SOUTH[2],2.893,3.128,.61,.173,.145)
    # J1 porthole wall starts above 14.1 mPD. Keep its entire module grid.
    add((JARDINE,),JH[0],JH[1],4.124,3.096,.217,.173,.372)
    add((JARDINE,),JH[1],JH[2],3.326,3.103,.282,.208,.165)
    add((JARDINE,),JH[2],JH[3],3.032,3.089,.44,.18,.095)
    for arm in TRACKS:
        for a,b in pairs(arm):
            add((POD,),(*a,L),(*b,L),4.158,3.132,.146,.897,.897)
            # Preserve the polished floor and overhead cove of the fitted L1.
            add((HALL,),(*a,L),(*b,L),3.989,3.10,-.011,.668,.46)
    add((HOTEL,),FOUR[0],FOUR[1],4.168,3.088,.205,.37,.09)
    return cuts

def _source(key,name,attrs):
    if key=='one_inside' and name.startswith('IFC L1 · north and east'):
        return HALL
    if key not in ('central','facades','skyline') or attrs.get('rig'):
        return None
    item=str(attrs.get('csuid',''))[:10]
    if item in (BASE,STATION,POD,E1,HOTEL,JARDINE):
        return item
    if name.endswith(' · E1'):return E1
    if name.startswith('J1 · '):return JARDINE
    item=name.split(' · ')[-1][:10]
    if item in (BASE,STATION,POD,HOTEL):return item
    return None

def trim_public(pack,name,attrs,v,f,idx):
    """Clip a small active subset of each object. The attribute and tag
    dictionaries and all unaffected topology are preserved by the caller."""
    key=_source(pack,name,attrs)
    if key is None:return v,f,idx
    # Existing production face splitter works for the sheared local section
    # too. Import here to keep meshkit's import order independent of GIS.
    from buildings import excise
    v=np.asarray(v,dtype=np.float64)
    f=np.asarray(f,dtype=np.int64).reshape((-1,3))
    idx=np.asarray(idx).reshape(-1)
    if not len(f):return v,f,idx
    a0,a1=v.min(0),v.max(0)
    changed=False
    for r,lo,hi,b0,b1 in _sections().get(key,()):
        if not len(f):break
        if np.any(b0>a1) or np.any(b1<a0):continue
        use=np.ones(len(f),dtype=bool)
        for axis in range(3):
            axisvals=v[:,axis]
            use&=~((axisvals>b1[axis])[f].all(1)|(axisvals<b0[axis])[f].all(1))
        if not use.any():continue
        ids,remap=np.unique(f[use].ravel(),return_inverse=True)
        points=r.local(v[ids])
        faces=remap.reshape((-1,3))
        pv,pf,pi0=excise(points,faces,idx[use],lo,hi)
        changed=True
        if len(pf):
            ff=pf+len(v)
            v=np.vstack((v,r.world(pv)))
            f=np.vstack((f[~use],ff))
            idx=np.r_[idx[~use],pi0]
        else:
            f,idx=f[~use],idx[~use]
    if changed and len(f):
        use,back=np.unique(f.ravel(),return_inverse=True)
        v,f=v[use],back.reshape((-1,3))
    return v,f,idx

def _finish():
    table([
        ('PH oyster','dfd5c0',.407,.048,0,1,'stone',.13),
        ('PH cool','b3b5ae',.53,.05,0,1,'stone'),
        ('PH burnish','a6957d',.27,.57),
        ('PH brass','bd965d',.244,.73,0,1,'metal',.17),
        ('PH dark','372f28',.372,.36),
        ('PH bronze','76553d',.31,.66),
        ('PH rib','77878a',.292,.66),
        ('PH strip','fff4d8',.24,.08,1.05),
        ('PH pin','ffdfaa',.323,.052,.91),
        ('PH glass','8eb1b7',.169,.147,0,.248,'glass',.39),
        ('PH jade','427071',.205,.265,0,.536,'glass',.364),
        ('PH ink','294848',.427,.397),
        ('PH mahogany','754939',.325,.196,0,1,'stone',.22),
        ('PH seam','535455',.478,.189),
        ('PH calcite','d7c3a8',.376,.094,0,1,'stone',.33)])

def _bar(m,r,t,u,y,h,w,d,k):
    if u-t>.004:m.bar(r(t,y,h),r(u,y,h),w,d,k)

def _arch(m,r,t,half=2.029,h=3.065,warm=False,ground=None):
    """Two bearing cheeks, gasket, ceiling pocket and recessed light."""
    k='PH bronze' if warm else 'PH rib'
    body='PH mahogany' if warm else 'PH cool'
    for sign in (-1,1):
        y=sign*half
        low=ground-r(t)[2] if ground is not None else -.363
        m.bar(r(t,y,low),r(t,y,h+.064),.257,.257,body)
        m.bar(r(t,y-sign*.112,.106),r(t,y-sign*.112,h-.153),.063,.067,k)
        m.bar(r(t,y-sign*.141,.313),r(t,y-sign*.141,h-.194),.019,.021,'PH brass')
        for z in (.111,h-.211):
            _bar(m,r,t-.153,t+.153,y,z,.298,.036,'PH dark')
        if ground is not None:
            m.pipe(r(t,y,low),r(t,y,low+.373),.213,'PH cool',10,.179)
        for j in range(3):
            u=t-.078+j*.078
            _bar(m,r,u-.011,u+.011,y-sign*.131,h*.47,.028,h*.601,k)
        m.bar(r(t,y,h-.453),r(t,y-sign*.327,h-.115),.147,.114,k)
    for off,depth,z,bh,key in ((0.,.32,h-.041,.241,k),
            (-.172,.039,h-.094,.059,'PH brass'),(.172,.039,h-.094,.059,'PH brass')):
        m.bar(r(t+off,-half-.173,z),r(t+off,half+.173,z),depth,bh,key)
    m.bar(r(t,-half+.292,h-.179),r(t,half-.292,h-.179),.149,.039,'PH dark')
    m.bar(r(t,-half+.315,h-.206),r(t,half-.315,h-.206),.091,.021,'PH strip')
    # Fully recessed threshold strip. Ends sit on the already graded slab.
    for dx in (-.041,.041):
        m.bar(r(t+dx,-half+.197,.006),r(t+dx,half-.197,.006),.014,.012,'PH burnish')

def _tube(m,r,t0,t1,half=2.037,h=3.087,warm=False,roof=True,opaque=False,sides=(-1,1),slab=False):
    D=t1-t0
    if D<.04:return
    n=max(1,round(D/1.563))
    metal='PH brass' if warm else 'PH rib'
    stone='PH mahogany' if warm else 'PH cool'
    if slab:
        # Independent structural cradle below the existing walkable surface.
        _bar(m,r,t0,t1,0.,-.509,2*half,.108,stone)
        for s in (-1,1):
            _bar(m,r,t0,t1,s*(half-.21),-.535,.198,.217,metal)
    if roof:
        _bar(m,r,t0,t1,0,h+.021,half*2+.049,.128,'PH oyster')
        for sign in (-1,1):
            _bar(m,r,t0,t1,sign*(half-.272),h-.067,.189,.068,'PH dark')
            _bar(m,r,t0,t1,sign*(half-.272),h-.106,.097,.016,'PH pin')
            _bar(m,r,t0,t1,sign*(half-.151),h-.072,.052,.044,metal)
    for sign in sides:
        y=sign*half
        for z,w,d,k in ((-.121,.139,.319,stone),(.086,.137,.128,metal),
                        (h-.173,.135,.217,stone),(h-.319,.09,.026,metal)):
            _bar(m,r,t0,t1,y,z,w,d,k)
    for j in range(n):
        a=t0+j*D/n
        b=t0+(j+1)*D/n
        if roof:
            u=(a+b)*.5
            m.bar(r(a,-half,h-.074),r(a,half,h-.074),.056,.071,metal)
            if j%2==0:
                m.pipe(r(u,0,h-.103),r(u,0,h-.041),.131,'PH dark',12)
                m.pipe(r(u,0,h-.111),r(u,0,h-.104),.096,'PH strip',12)
        for sign in sides:
            y=sign*half
            if opaque:
                _bar(m,r,a+.008,b-.008,y,h*.5,.143,h-.186,'PH calcite' if warm else 'PH oyster')
                _bar(m,r,a,b,y-sign*.086,.17,.071,.088,metal)
                m.bar(r(a,y,.116),r(a,y,h-.122),.024,.024,'PH seam')
            else:
                m.quad(r(a,y,.108),r(b,y,.108),r(b,y,h-.192),r(a,y,h-.192),'PH glass')
                for z,t,k in ((.296,.256,'PH jade'),(1.19,.028,'PH burnish')):
                    _bar(m,r,a,b,y-sign*.018,z,.018,t,k)
                m.bar(r(a,y,.095),r(a,y,h-.146),.103,.09,metal)
                m.bar(r(a,y-sign*.057,.184),r(a,y-sign*.057,h-.227),.031,.026,'PH dark')

def _four(w):
    for i,(ids,a,b,c,d,e) in enumerate(RAMPS):
        m=w.mesh('Harbour View Street · threshold '+str(i+1)+' / '+str(ids[1]),LA)
        approach=Run(a,b)
        bridge=Run(b,c)
        # Three mouths pierce a high-side web outside the original station
        # face. The west end also crosses the Exchange podium's thin return.
        _tube(m,approach,max(.12,approach.d-2.248),approach.d,2.053,3.082,
              False,True,True,slab=True)
        _arch(m,approach,approach.d-1.705,2.029,3.043)
        far=bridge.d-(5.36 if i==0 else 2.118 if i!=2 else 1.369)
        _tube(m,bridge,0,3.514,2.058,3.083,False,slab=False)
        _arch(m,bridge,2.988,2.058,3.105)
        _tube(m,bridge,far,bridge.d,2.053,3.117,True,opaque=False)
        _arch(m,bridge,far+.192,2.061,3.078,True)
        land=Run(c,e)
        stop=min(land.d-.412,1.139)
        if stop>.034:
            _tube(m,land,0,stop,2.041,3.091,True,slab=True)
        _arch(m,land,.477,2.037,3.058,True)
        # Recessed bearing blocks and shear ribs below the original slab.
        for x in (3.124,far+.204):
            m.bar(bridge(x,-2.018,-.679),bridge(x,2.018,-.679),.324,.247,'PH cool')
            for s in (-1,1):
                y=s*1.43
                _bar(m,bridge,x-.209,x+.209,y,-.505,.327,.137,'PH dark')
                _bar(m,bridge,x-.222,x+.222,y,-.433,.362,.03,'PH rib')
        m.done()

def _east(w):
    r=Run(EAST[0],EAST[1])
    m=w.mesh('Exchange Square · eastern lobby soffit and return / 728778434',LA)
    # The gallery plate and its illuminated soffit already exist. Side bays
    # screen the office return and a clearly legible turn into Jardine.
    _tube(m,r,r.d-10.218,r.d-1.941,2.042,3.079,True,roof=False,opaque=False,slab=True)
    for t in (r.d-8.326,r.d-5.997,r.d-3.967):
        _arch(m,r,t,2.01,3.073,True)
    for y in (-1,1):
        _bar(m,r,r.d-10.225,r.d-1.899,y*1.577,3.10,.069,.064,'PH brass')
    # Inner-corner cheek at the terminus, kept outside the direction change.
    m.bar(r(r.d+1.919,-1.756,1.487),r(r.d+1.919,1.985,1.487),.135,2.959,'PH mahogany')
    for h,k in ((.092,'PH bronze'),(2.499,'PH brass'),(2.864,'PH pin')):
        m.bar(r(r.d+1.836,-1.751,h),r(r.d+1.836,1.989,h),.027,.046,k)
    m.done()
    m=w.mesh('Exchange Square · Connaught stair return / 1092047760–61',LA)
    run=Run(SOUTH[0],SOUTH[1])
    # Original rails and level deck are retained. Side cladding finishes
    # below the underside of the podium to keep the measured rise intact.
    _tube(m,run,3.193,run.d-.117,2.013,3.07,True,slab=True)
    _arch(m,run,4.272,1.997,3.027,True)
    _arch(m,run,run.d-.537,1.997,3.027,True)
    stair=Run(SOUTH[1],SOUTH[2])
    _tube(m,stair,.178,stair.d-.163,1.369,3.064,True,opaque=True)
    _arch(m,stair,stair.d-.496,1.339,3.061,True)
    m.done()

def _jardine(w):
    m=w.mesh('Jardine House · first-floor public passage / 665110070',LA)
    hall=Run(JH[0],JH[1])
    _tube(m,hall,.167,hall.d-1.63,1.991,3.048,False,slab=True)
    for t in (1.907,13.968,26.626,39.054,hall.d-2.304):
        _arch(m,hall,t,1.981,3.022)
    # Louvered mid-height privacy layer to the office-facing side.
    for j in range(52):
        a=2.14+.905*j
        _bar(m,hall,a,a+.843,-2.026,1.473,.073,.607,'PH jade')
        _bar(m,hall,a,a+.843,-2.037,1.139,.103,.023,'PH rib')
    m.done()
    m=w.mesh('Jardine House · eastern stair transfer / 665110072',LA)
    r=Run(JH[2],JH[3])
    _tube(m,r,.206,r.d-.081,1.43,3.035,False,roof=True,opaque=False)
    for t in (1.569,10.695):
        _arch(m,r,t,1.416,2.967,False,ground=3.965)
        m.bar(r(t,-1.619,3.048),r(t,1.619,3.048),.416,.26,'PH cool')
    _arch(m,r,r.d-.292,1.417,2.97)
    m.done()

def _north(w):
    import shapely as sg
    # Only the west/south outline participates in this junction. Reuse the
    # original IFC rotated coordinates, never make a second lobby slab.
    from one_ifc import _street
    hall=sg.Polygon([_street(x) for x in ((8.,-17.608),(-8.78,-17.34),(-13.26,-13.14),
          (-13.71,-1.14),(-12.2,12.62),(-8.26,15.196),(7.96,18.31))])
    lines=[sg.LineString(q) for q in TRACKS]
    outline=sg.union_all([u.buffer(2.025,join_style=2,cap_style=2) for u in lines]).buffer(0)
    land=sg.union_all([sg.LineString([a,b]).buffer(1.937,cap_style=2) for q in TRACKS for a,b in pairs(q)])
    # Complete mitred corners left by the straight segment plates. Keep the
    # walking face and furniture of the original hall and the open knuckles.
    deck=outline.difference(hall)
    edge=deck.difference(land)
    skin=w.mesh('One IFC · western public passage / podium and suspended lining',LA,mxy(0.,0.),angle)
    skin.extrude(edge,L-.444,L-.002,'PH cool','PH calcite')
    skin.extrude(deck,L+2.97,L+3.098,'PH oyster')
    skin.extrude(deck,L-.714,L-.57,'PH cool')
    skin.done()
    m=w.mesh('One IFC · curved gallery returns / 32511953,148554927,905355580',LA)
    ports=sg.union_all([sg.Point(q[0]).buffer(2.212,quad_segs=6) for q in TRACKS])
    # At the Connaught Road T, 148461465 / 107302759 cross the mouth of
    # 878894209. Keep their v-shaped clear strip plus the two upstands.
    cross=sg.LineString(((-155.49853,-99.07358),SW[0],(-134.8463,-106.96648)))
    ports=ports.union(cross.buffer(2.112,cap_style=2))
    sides=outline.boundary.difference(hall.buffer(.049)).difference(ports)
    for k,line in enumerate(sg.get_parts(sides)):
        if line.geom_type!='LineString':continue
        for a,b in pairs(list(line.coords)):
            r=Run((*a,L),(*b,L)) if hypot(a[0]-b[0],a[1]-b[1])>.053 else None
            if r is None:continue
            _tube(m,r,0,r.d,0.,2.951,False,roof=False,opaque=(k%3==1),sides=(1,))
            _bar(m,r,0,r.d,0.,1.056,.083,.066,'PH burnish')
            _bar(m,r,0,r.d,0.,2.866,.192,.08,'PH brass')
    for line in sg.get_parts(hall.boundary.intersection(outline)):
        if line.geom_type!='LineString' or line.length<.071:continue
        for a,b in pairs(list(line.coords)):
            if hypot(a[0]-b[0],a[1]-b[1])<.041:continue
            r=Run((*a,L),(*b,L))
            _bar(m,r,0,r.d,0,3.031,.263,.233,'PH bronze')
            _bar(m,r,0,r.d,0,2.902,.117,.026,'PH pin')
    for arm in TRACKS:
        for j,(a,b) in enumerate(pairs(arm)):
            r=Run((*a,L),(*b,L))
            if j==0:_arch(m,r,2.842 if arm==SW else .37,1.993,2.922)
            mid=sg.Point((a[0]+b[0])*.5,(a[1]+b[1])*.5)
            if hall.contains(mid):continue
            for sign in (-1,1):
                _bar(m,r,.114,r.d-.112,sign*.686,2.928,.103,.088,'PH dark')
                _bar(m,r,.157,r.d-.15,sign*.686,2.873,.064,.024,'PH strip')
            n=max(1,round(r.d/2.274))
            for i in range(n):
                x=(i+.5)*r.d/n
                m.bar(r(x,-1.832,2.92),r(x,1.832,2.92),.042,.095,'PH burnish')
    m.done()
    # 148554992 is covered and has a mapped connection on the hotel side.
    # Preserve its original awning and deck. The two jambs close only the
    # actual thickness of the arrival wall.
    m=w.mesh('Four Seasons · western crossing / 148554992',LA)
    r=Run(*FOUR)
    _tube(m,r,.119,3.715,2.017,3.025,False,roof=False,opaque=False)
    _arch(m,r,2.74,2.001,3.01)
    m.done()

def fit_portals(w,out):
    """Do not re-register any route or fill over a flight. The authoritative
    elevated walk network owns the finished walking surface and clear widths."""
    _finish()
    _four(w)
    _east(w)
    _jardine(w)
    _north(w)
    out['portalQA']={
        'basis':'Survey sections and OpenStreetMap public path alignments. Reveals and support treatment inferred.',
        'axis':'Man Cheung Street local XY, absolute mPD',
        'station_to_exchange':[{'ways':list(ids),'from':list(a),'to':list(e)}
                               for ids,a,b,c,d,e in RAMPS],
        'east_return':[728778434,107302753],
        'exchange_stair':[1092047760,1092047761],
        'jardine':[665110070,665110072],
        'north_gallery':[32511528,32511953,148554992,148554927,878894209,905355580]}
