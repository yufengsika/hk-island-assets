"""Central waterfront P2–P5 | garden roofs, pedestrian aprons and goods handling.

Build after public_piers.build(world,marks), before the street sign pass in
quays.dress. Import this module from landscape and skip only the matching rails
via replaces_rail(mx,my) after the granite wall cap has been laid. This module
does not build, rescale or change any terminal body, road, footbridge, public
wheel, P6–P10 object, seawall or water. Coordinates: metres in EPSG:2326 less
(834450,816250); Z is mPD. Roof levels below are tied to the 11-SW-8B survey,
not roof heights added on top of the ground. P2–P3 terrace surfaces are
extracted from the individual upward-facing faces. Existing enclosures,
the shell of each overhang and the oval bed are intentionally left in place.

Sources and distinctions:
  Lands Department individual 3D features, named by source ID on each mesh.
  https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building
  OSM contributors, path, coastline and street positions (ODbL).
  https://www.openstreetmap.org/copyright
  https://www.tpb.gov.hk/uploads/page/meetings/MPC/A_H4_98/A_H4_98_MainPaper.pdf
  https://www.lcsd.gov.hk/clpss/tc/webApp/Facility/Details.do?did=1&fcid=165
  https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=1343
  https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=1342
  https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=1012
  https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=712
The public rooftop gardens, north P2 ventilation structure, promenade, rest
areas and P5 transfer functions are documented. Species, hardware, kerb cuts,
surface patterns, rest bay layouts, goods, colours and signs are interpretations.
No photographic textures, proposed additional storeys or new land reclamation.
"""
from math import pi, tau, atan2, sin, cos, ceil, hypot
from random import Random
from collections import Counter
import numpy as np
import shapely as S
from shapely.geometry import Polygon, LineString, Point, box
from meshkit import table, parts, read

LAYER='27 西碼頭 / Gardens and forecourts'
PAVE=4.096
WEST=(-320.372,329.83)
EAST=(36.116,232.372)
table([
 ('WQ travertine','c6bba8',.49,.047,0,1,'tiles',.13),
 ('WQ ash','999e9a',.47,.063,0,1,'tiles',.18),
 ('WQ bay','867e76',.52,.043,0,1,'tiles',.09),
 ('WQ band','696964',.604,.043,0,1,'stone'),
 ('WQ curb','babab0',.566,.063,0,1,'stone'),
 ('WQ shadow','303d40',.51,.33),('WQ blade','879697',.341,.483),
 ('WQ flash','b4c4c7',.284,.663),('WQ green','195456',.355,.293),
 ('WQ paint','d1d8d3',.375,.293),('WQ oyster','e8e5d9',.342,.163),
 ('WQ amber','dba346',.482,.081),('WQ globe','ffecc4',.246,.11,.89),
 ('WQ cyan','245676',.337,.271),('WQ mint','51968b',.276,.454),
 ('WQ tile','68807c',.555,.084,0,1,'tiles',.17),
 ('WQ asphalt','4e5051',.593,.04,0,1,'asphalt',.155),
 ('WQ rubber','272d31',.68,.045),('WQ ochre','c17e42',.721,.03),
 ('WQ kraft','a0754d',.782,.03),('WQ rattan','c7975c',.665,.042),
 ('WQ paper','dbd5bd',.768,.038),('WQ tape','ceb087',.472,.077),
 ('WQ crate','297a80',.381,.055),('WQ crate red','a64332',.387,.057),
 ('WQ screen','506d70',.215,.251,0,1,'curtain',.39),
 ('WQ leaf','526f32',.695,.025,0,1,'leaf')
])

def replaces_rail(x,y):
    # Only the OSM coastal edge from WEST to EAST (not the retaining wall).
    return WEST[0]<x<EAST[0] and EAST[1]<y<WEST[1] and abs(y-(245.75-.27*x))<5.9

def _world_point(origin,yaw,p):
    x,y=p[:2]
    return (origin[0]+x*cos(yaw)-y*sin(yaw),origin[1]+x*sin(yaw)+y*cos(yaw))

def _divide(a,b,pitch):
    n=max(1,ceil((b-a)/pitch))
    for i in range(n):
        yield a+(b-a)*i/n,a+(b-a)*(i+1)/n

def _edge(m,a,b,h,thick,deep,k):
    m.bar((*a,h),(*b,h),thick,deep,k)

def _sill(m,g,z,w,h,k):
    for p in parts(g):
        line=list(p.exterior.coords)
        for a,b in zip(line,line[1:]):
            if hypot(a[0]-b[0],a[1]-b[1])>.05:
                _edge(m,a,b,z,w,h,k)

class _Site:
    def __init__(self,world,marks,k,anchors,font,stats):
        from quayside_piers import TABLE
        from survey3d import read3d
        self.world,self.marks,self.key,self.font,self.stats=world,marks,k,font,stats
        self.n=int(k[1])
        self.r,self.z=TABLE[k][0:2]
        row=anchors[k]
        self.o=(row['e']-834450.,row['n']-816250.,0.)
        self.ref=row['csuid']
        self.rng=Random(62441+173*self.n)
        raw=read3d(self.ref)
        self.survey=None
        if raw is not None:
            v,f,_=raw
            c,d=cos(self.r),sin(self.r)
            pts=v.copy()
            pts[:,:2]=(v[:,:2]-self.o[:2])@np.array([[c,-d],[d,c]])
            self.survey=pts[f]

    def wp(self,x,y):
        return _world_point(self.o,self.r,(x,y))

    def at(self,x,y,z):
        return tuple(round(a,3) for a in (*self.wp(x,y),z))

    def mesh(self,name,x=0.,y=0.,yaw=0.,domain='forecourt'):
        return self.world.mesh(self.key+' · '+name,LAYER,(*self.wp(x,y),0.),self.r+yaw,
                               csuid=self.ref,source_row=self.key,scope=domain)

    def solid(self,x,y,w,d,yaw=0.):
        self.marks['obstacles'].append([*self.wp(x,y),w*.5,d*.5,self.r+yaw])

    def mask(self,h,tol=.004):
        tri=self.survey
        match=tri[np.max(np.abs(tri[:,:,2]-h),axis=1)<=tol]
        polygons=[]
        for face in match:
            t=Polygon(face[:,:2])
            if t.area>.00002:polygons.append(t)
        return S.union_all(polygons).buffer(0)

    def garden(self,name,x,y,z,w,d,h,kind='low',cost=1230,flowers=False,roof=False):
        from planting import palm,hedge,shade_tree
        m=self.mesh(name,x,y,domain='roof planting' if roof else 'quayside planting')
        if kind=='palm':
            palm(m,0.,0.,z,h,w,False,cost,self.rng)
        elif kind=='shade':
            shade_tree(m,0.,0.,z,h,w,False,cost,self.rng)
        else:
            hedge(m,0.,0.,w,d,z,h,False,flowers,cost,self.rng)
        m.done()
        self.stats[kind]+=1

def _seat(m,x,y,z,turn,length=2.16):
    from public_piers import _bench
    _bench(m,x,y,z,turn,length)

def _banner(m,x,y,z,w,h,side,font,text,sub=None,k='WQ green'):
    from wayfinding import _Face
    m.box((x,y,z),(w,.081,h),k)
    f=_Face(m,font,y-.041*side,side)
    f.plate(side*x,z+h*.427,w*.978,h*.047,'WQ amber')
    f.line(text,side*x,z+(.104*h if sub else -.035*h),
           h*(.353 if sub else .517),w*.86,'WQ oyster',tracking=.077,lift=.009)
    if sub:
        f.line(sub,side*x,z-h*.242,h*.166,w*.843,'WQ oyster',tracking=.067,lift=.009)

def _louvre(m,x,y,z,w,h,turn=0.,pitch=.157):
    c,d=cos(turn),sin(turn)
    def p(a,b,t):return (x+a*c-b*d,y+a*d+b*c,z+t)
    m.box((x,y,z),(w,.062,h),'WQ shadow',turn)
    for s in (-1,1):
        m.box(p(s*(w*.5-.031),-.033,0),(.064,.107,h),'WQ flash',turn)
    for lo,hi in _divide(-h*.5+.042,h*.5-.041,pitch):
        m.box(p(0,-.062,(lo+hi)/2),(w-.119,.146,.046),'WQ blade',turn,roll=.53)
    if w>2.4:m.box(p(0,-.102,0),(.038,.148,h),'WQ flash',turn)


def _north_plant(s):
    """Follow the curved, outward-tapering P2 cowl. No enclosing proxy mesh."""
    m=s.mesh('通風罩 / profiled grilles and standing seams',domain='roof fittings')
    walls=0
    for tri in s.survey:
        a=tri[:,2]
        if min(tri[:,1])<5:continue
        if abs(a.min()-12.644)<.025 and abs(a.max()-15.627)<.012:
            n=np.cross(tri[1]-tri[0],tri[2]-tri[0])
            n=n/max(float(np.linalg.norm(n)),1e-8)
            if np.dot(n[:2],tri[:,:2].mean(axis=0)-[.17,22.52])<0:n=-n
            m.tri(*(tuple(p+n*.017) for p in tri),'WQ shadow')
            for j in range(18):
                z=12.785+j*.156
                seg=[]
                for i in range(3):
                    p,q=tri[i-1],tri[i]
                    if (p[2]-z)*(q[2]-z)<0:
                        seg.append(tuple(p+(q-p)*((z-p[2])/(q[2]-p[2]))+n*.082))
                if len(seg)==2:m.bar(seg[0],seg[1],.146,.049,'WQ blade')
            walls+=1
    # Raised seams cut from the actual double-curvature roof. They terminate
    # at the two tips and do not cross the lower, projecting underside.
    for tri in s.survey:
        if tri[:,1].min()<4.45 or tri[:,2].min()<17.19:continue
        d=np.cross(tri[1]-tri[0],tri[2]-tri[0])
        if d[2]<.052:continue
        for i in range(31):
            y=5.18+1.115*i
            if not tri[:,1].min()<y<tri[:,1].max():continue
            seg=[]
            for j in range(3):
                a,b=tri[j-1],tri[j]
                if (a[1]-y)*(b[1]-y)<0:
                    seg.append(tuple(a+(b-a)*((y-a[1])/(b[1]-a[1]))+[0.,0.,.022]))
            if len(seg)==2:m.bar(*seg,.049,.064,'WQ flash')
    # Secure division between the plant housing and the public terrace.
    for d in (-1,1):
        m.box((d*1.41,4.15,13.224),(2.79,.062,1.18),'WQ green')
        for j in range(19):
            x=d*(.113+j*.145)
            m.box((x,4.103,13.229),(.051,.073,1.012),'WQ flash')
        m.pipe((d*2.832,4.148,12.632),(d*2.832,4.148,13.93),.089,'WQ blade',10)
    s.stats['survey_vent_panels']+=walls
    m.done()

def _garden_two(s):
    """Eight planted plinths on the surveyed 13.005 terrace, between two sheds."""
    raised=s.mask(13.005)
    beds=sorted([p for p in parts(s.mask(13.54)) if 1.6<p.area<2.3],
                key=lambda g:(round(g.centroid.y),g.centroid.x))
    assert len(beds)==8 and 280<raised.area<335,(len(beds),raised.area)
    m=s.mesh('天台花園 / eight measured planter caps',domain='roof garden')
    hard=raised.difference(S.union_all(beds).buffer(.074))
    m.panel(hard,13.013,'WQ travertine')
    for j in range(14):
        a=-6.531+j*1.014
        m.panel(hard.intersection(box(a,-33,a+(.175 if j in (5,8) else .018),-6)),13.019,'WQ band')
    for j in range(24):
        y=-31.162+j*1.031
        m.panel(hard.intersection(box(-8,y,8,y+.024)),13.023,'WQ bay')
    for i,b in enumerate(beds):
        x,y=b.centroid.coords[0]
        m.panel(b.buffer(-.049),13.556,'Earth')
        _sill(m,b,13.571,.153,.102,'WQ curb')
        _sill(m,b.buffer(.015),13.363,.039,.094,'WQ tile')
        h=s.rng.uniform(3.24,4.51)
        # Alternate high crowns with low flowers, keeping the central route open.
        if i not in (2,5):
            s.garden('蒲葵 %02d / fan palms'%(i+1),x,y,13.56,
                     s.rng.uniform(1.10,1.44),0,h,'palm',3550,roof=True)
        s.garden('杜鵑花槽 %02d / flowering shrubs'%(i+1),x,y,13.559,
                 1.116,1.068,.41 if i in (2,5) else .241,'low',888,True,True)
        if i in (2,5):
            _seat(m,x+(1.107 if x>0 else -1.107),y,13.022,
                  pi/2 if x<0 else -pi/2,1.861)
    # The raised plaza sits 368 mm above the earlier roof. Return the step
    # to the original edge on both ends, rather than flooring over the drop.
    for y,d in ((-31.242,-1),(-7.308,1)):
        for j in (0,1):
            z=12.637+(j+1)*.124
            y0=y+d*(1.5-j)*.328
            m.box((0,y0,(z+12.63)/2),(3.56,.328,z-12.63),'WQ curb')
            m.box((0,y0+d*.118,z+.004),(3.51,.056,.008),'WQ band')
        for x in (-1.84,1.84):
            for yy,h in ((y-d*.27,13.007),(y+d*.74,12.633)):
                m.pipe((x,yy,h),(x,yy,h+.961),.032,'WQ flash',8)
            m.pipe((x,y-d*.27,13.962),(x,y+d*.74,13.594),.034,'WQ flash',9)
    # A central access ramp, independent of the roof structure.
    m.quad((3.44,-35.506,12.646),(5.087,-35.506,12.646),
           (5.087,-31.216,13.028),(3.44,-31.216,13.028),'WQ tile')
    for x in (3.44,5.087):
        m.bar((x,-35.506,12.669),(x,-31.216,13.05),.079,.089,'WQ curb')
        for j in range(4):
            y=-35.5+j*1.427; z=12.646+.127*j
            m.pipe((x,y,z),(x,y,z+.983),.031,'WQ blade',7)
        m.pipe((x,-35.5,13.628),(x,-31.219,14.009),.038,'WQ flash',8)
    m.done()
    m=s.mesh('廊下坐凳與梯間 / stair returns and sheltered seats',domain='roof fittings')
    for d in (-1,1):
        # Existing column and canopy geometry already occupies the outside of
        # these strips. Hangers and ceiling baffles stop at the real soffit.
        for j in range(17):
            y=-31.376+j*1.518
            x=d*9.28
            m.box((x,y,15.524),(3.761,.078,.084),'WQ flash')
            m.box((x,y,16.066),(2.72,.049,.049),'WQ mint')
            if j%3==1:
                m.box((x,y,15.435),(1.623,.171,.103),'WQ shadow')
                m.box((x,y,15.368),(1.542,.129,.055),'WQ globe')
        for j in range(4):
            y=-28.76+6.199*j
            _seat(m,d*9.94,y,12.645,d*pi/2,2.437)
        # Channel caps and air intake blades on the two measured stair heads.
        x=d*(4.499 if d>0 else 4.438); turn=-d*pi/2
        _louvre(m,x-d*.088,-19.293,18.53,5.59,2.075,turn,.18)
        _louvre(m,x-d*.09,-20.811,14.411,1.98,1.918,turn,.177)
        m.box((x-d*.094,-17.92,14.087),(.14,1.624,2.163),'WQ green')
        for r in (-1,1):
            m.box((x-d*.181,-17.92+r*.381,14.123),(.067,.691,1.941),'WQ paint')
            m.box((x-d*.225,-17.92+r*.381,14.498),(.055,.406,.537),'WQ screen')
            m.bar((x-d*.274,-17.92+r*.11,13.922),
                  (x-d*.274,-17.92+r*.11,14.232),.042,.035,'WQ flash')
        for z in (15.537,17.045,20.105):
            m.box((x-d*.054,-19.291,z),(.183,6.538,.087),'WQ flash')
        for y in (-21.95,-16.484):
            m.pipe((x-d*.137,y,13.052),(x-d*.137,y,20.29),.052,'WQ blade',8)
        front=-22.653 if d>0 else -22.605
        _louvre(m,d*5.957,front-.052,18.361,2.401,2.08,0,.171)
        m.box((d*5.952,front-.058,15.056),(2.482,.128,3.17),'WQ tile')
        for j in range(9):
            m.box((d*5.952,front-.129,13.643+j*.355),(2.416,.052,.034),'WQ paint')
    _banner(m,-5.953,-22.784,15.107,2.316,.737,1,s.font,'天台花園','ROOF GARDEN')
    m.done()
    s.stats['p2_survey_beds']=len(beds)
    _north_plant(s)


def _garden_three(s):
    # The large, pointed garden bed has notched corners. Keep the original
    # outline in preference to a mathematically perfect ellipse.
    bed=max(parts(s.mask(13.388,.0015)),key=lambda p:p.area)
    assert 153<bed.area<170,bed.area
    m=s.mesh('三號碼頭花園 / roof lawn and coping',domain='roof garden')
    grass=bed.buffer(-.205,quad_segs=3)
    m.panel(grass,13.412,'WQ leaf')
    _sill(m,bed,13.439,.19,.117,'WQ curb')
    _sill(m,bed.buffer(-.165,quad_segs=2),13.419,.122,.038,'WQ tile')
    for side in (-1,1):
        for y in (-24.42,-19.69,-14.03):
            _seat(m,side*7.057,y,12.905,side*pi/2,2.118)
        for j in range(3):
            y=-25.225+4.591*j
            x=side*4.39+.094
            s.garden('花帶 / roof borders %s %s'%(side,j),x,y+.97,13.409,
                     1.088,2.996,.421,'low',1240,True,True)
        for j in range(5):
            y=-25.6+3.43*j
            x=side*8.93+.124
            m.box((x,y,13.185),(1.075,2.982,.151),'WQ tile')
            m.box((x,y,13.275),(.91,2.851,.039),'Earth')
            s.garden('綠籬 / roof hedge %s %s'%(side,j),x,y,13.292,
                     .91,2.81,.479,'low',995,False,True)
    for j,(x,y) in enumerate(((-2.39,-24.35),(2.5,-23.74),(-2.09,-17.36),(2.34,-16.65))):
        assert grass.contains(Point(x,y))
        m.pipe((x,y,13.411),(x,y,13.457),.694,'Earth',14)
        m.ring((x,y,13.48),(0,0,1),.671,.043,'WQ curb',20,5)
        s.garden('樹蔭 / roof canopy %d'%j,x,y,13.451,
                 1.75 if j%2 else 1.91,0,4.41+.157*j,'palm',3930,roof=True)
    s.stats['p3_garden_centi_m2']=round(100*bed.area)
    m.done()

def _flat_roof(s):
    """Restrained membrane joints and panels on the existing 4/5 plant rooms."""
    z=13.905 if s.n==4 else 13.925
    roof=s.mask(z,.002)
    # Exclude shafts and plant above the waterproofing, and both 3.8 m wide
    # strips that are already dressed by quayside_piers.roof_details().
    protrusions=[Polygon(t[:,:2]) for t in s.survey if t[:,2].min()>z+.30]
    mask=S.union_all([p for p in protrusions if p.area>.002]).buffer(.16)
    roof=roof.intersection(box(-8.38,-32.19,8.39,34.79)).difference(mask)
    m=s.mesh('屋面檢修 / roof membrane and service catwalk',domain='roof fittings')
    for i in range(12):
        x=-7.809+i*1.402
        m.panel(roof.intersection(box(x,-35,x+.034,35)),z+.019,'WQ band')
    for j in range(9):
        y=-31.9+j*8.07
        m.panel(roof.intersection(box(-9,y,9,y+.062)),z+.026,'WQ blade')
    for x in (-4.63,4.61):
        for j in range(43):
            y=-31.753+j*1.568
            p=box(x-.501,y-.66,x+.501,y+.66)
            if roof.covers(p):
                m.box((x,y,z+.057),(1.002,1.32,.11),'WQ curb')
    # Louvre faces sit over measured, nearly vertical equipment walls only.
    seen=[]
    for face in s.survey:
        a,b,c=face
        n=np.cross(b-a,c-a)
        area=np.linalg.norm(n)*.5
        if area<2.57 or abs(n[2])>.03*area:continue
        n=n/(area*2)
        lo,hi=face[:,2].min(),face[:,2].max()
        if lo<z-.18 or hi<z+1.12 or hi-lo<1.01:continue
        if np.max(np.abs(face[:,0]))>10.3 or np.max(np.abs(face[:,1]))>29:continue
        dx,dy=-n[1],n[0]
        u=face[:,0]*dx+face[:,1]*dy
        length=u.max()-u.min()
        if length<1.97 or area<.37*length*(hi-lo):continue
        d0=a[0]*n[0]+a[1]*n[1]
        t=(u.min()+u.max())*.5
        x=(d0+.054)*n[0]+t*dx
        y=(d0+.054)*n[1]+t*dy
        if any(hypot(q-x,r-y)<1.63 for q,r in seen):continue
        seen.append((x,y))
        _louvre(m,x,y,(lo+hi)*.5,min(3.72,length-.27),
                 min(1.81,hi-lo-.29),atan2(dy,dx),.153)
    s.stats['plant_grilles']+=len(seen)
    m.done()


def _coast():
    rows=[r[0] for i,r in read('coast') if i==2]
    for ring in rows:
        at=[(x,y) for x,y,*_ in ring]
        if WEST in at and EAST in at:
            a,b=at.index(WEST),at.index(EAST)
            result=at[a:b+1] if a<b else at[b:a+1][::-1]
            assert 9<=len(result)<=49
            return result
    raise ValueError('Check OSM Man Kwong Street shoreline extent')

def _world_paths(marks,g):
    for p in parts(g):
        if p.area<.09:continue
        marks['paths'].append([[[round(x,3),round(y,3)] for x,y in list(r.coords)[:-1]]
                              for r in (p.exterior,*p.interiors)])

def _exclusions(area,sites,ways):
    # The open-sided entries include mapped roofs even where the historic
    # building table has no roof level. Treat all of those as reservations.
    import json
    from meshkit import QA
    obstacles=[]; occupied=[]
    def add(rows,only_roofs):
        for row in rows:
            if not row.get('p'):continue
            for poly in row['p']:
                if not poly or not poly[0]:continue
                x,y=poly[0][0][:2]
                if not (-416<x<116 and 146<y<430):continue
                geom=Polygon(poly[0],poly[1:]).buffer(0)
                if not geom.intersects(area):continue
                occupied.append(geom)
                if not only_roofs and float(row.get('b') or 0.)<6.5:
                    obstacles.append(geom)
    add(read('build'),False)
    qa=QA/'open_structures_v1.0.json'
    if qa.exists():add(json.loads(qa.read_text(encoding='utf-8')),True)
    # The circulation model has raised decks at the P3 branches. The existing
    # span, its posts, and the P4 electrical buildings remain unobstructed.
    for row in ways.values():
        tag=row['tag'];p=row['p']
        if tag.get('highway') and (tag.get('bridge') or tag.get('layer') in ('1','2','3')):
            line=LineString(p)
            if line.intersects(area):occupied.append(line.buffer(2.67,quad_segs=3))
    for s in sites:
        # Keep a clear view of each already-modelled terminal name and awning.
        occupied.append(Polygon([s.wp(x,y) for x,y in ((-8.34,-47.3),(8.34,-47.3),
                                                       (8.34,-37.),(-8.34,-37.))]))
    return S.union_all(obstacles).buffer(.024), S.union_all(occupied).buffer(.19)

def _promenade(world,marks,sites,ways,stats):
    coast=_coast()
    # Inner limit follows the surveyed footways. The bus carriageways continue
    # through the existing street package. No water or shore coping is added.
    inner=[(-321.112,306.844),(-288.382,297.597),(-251.591,288.088),
           (-232.483,282.461),(-191.844,271.853),(-151.339,260.732),
           (-137.459,257.662),(-97.06,246.126),(-56.525,235.113),
           (-43.838,230.98),(-26.537,226.01),(23.365,211.381),(29.60,211.275)]
    extent=Polygon(coast+inner[::-1]).buffer(0)
    obstacles,covered=_exclusions(extent,sites,ways)
    floor=extent.difference(LineString(coast).buffer(.238)).difference(obstacles)
    m=world.mesh('民光街 / western pier forecourts',LAYER)
    m.extrude(floor,3.884,PAVE,'WQ curb','WQ travertine',False)
    _world_paths(marks,floor)
    stats['forecourt_m2']=round(floor.area)
    # Granite bands follow both actual public circulation lines.
    for key,w in ((1047369147,1.331),(174870805,1.232)):
        axis=LineString(ways[key]['p'])
        main=axis.buffer(w,quad_segs=3)
        m.panel(main.intersection(floor),PAVE+.007,'WQ ash')
        for i in (-1,1):
            line=axis.offset_curve(i*(w+.21),quad_segs=3)
            m.panel(line.buffer(.077).intersection(floor),PAVE+.014,'WQ band')
    # Sawn joints run perpendicular to the local tangent on each quay.
    for s in sites:
        for j in range(-16,17):
            x=j*2.79
            seam=LineString([s.wp(x,-65.38),s.wp(x,-38.)])
            m.panel(seam.buffer(.011 if j%4 else .051,cap_style=2).intersection(floor),
                    PAVE+.019,'WQ bay')
    m.done()
    # Retain the existing seawall and cut its handrail to each pier's surveyed
    # landing, rather than using world easting to estimate the opening.
    from public_piers import _handrail
    mouth=S.union_all([Polygon([s.wp(x,y) for x,y in ((-w,-44.8),(w,-44.8),
                          (w,-35.),(-w,-35.))]) for s,w in zip(sites,(18.88,18.97,21.29,21.99))])
    m=world.mesh('靠岸欄杆 / four clear approaches',LAYER)
    for line in S.get_parts(LineString(coast).difference(mouth)):
        v=list(line.coords)
        for p,q in zip(v,v[1:]):
            _handrail(m,p,q,4.101,'Marine',1.611,False)
            dx=q[0]-p[0];dy=q[1]-p[1]
            marks['obstacles'].append([(p[0]+q[0])*.5,(p[1]+q[1])*.5,
                                       hypot(dx,dy)*.5,.072,atan2(dy,dx)])
    m.done()
    return floor,covered

def _shelters(world,marks,ways,floor,covered,stats):
    # The two OSM ground-level covered paths have no roof in roads.line_mesh.
    # All roof geometry is shortened to avoid both measured canopies and bridges.
    for key,w,h in ((1047369147,1.519,7.343),(174870805,1.646,7.577)):
        axis=LineString(ways[key]['p'])
        cut=axis.intersection(floor.buffer(-w-.128,quad_segs=3))
        cut=cut.difference(covered.buffer(w+.264,quad_segs=3))
        for i,seg in enumerate(S.get_parts(cut)):
            if seg.geom_type!='LineString' or seg.length<4.61:continue
            m=world.mesh('有蓋行人道 %d.%02d / folded shelter'%(key,i+1),LAYER,osm=key)
            # Trim at bends without duplicating the area of the peaked roof.
            pts=list(seg.simplify(.193).coords)
            for p,q in zip(pts,pts[1:]):
                L=hypot(q[0]-p[0],q[1]-p[1])
                if L<.51:continue
                a=atan2(q[1]-p[1],q[0]-p[0]); c,d=cos(a),sin(a)
                def r(x,y,z):return (p[0]+x*c-y*d,p[1]+x*d+y*c,z)
                def crown(y):return h+.212*(1.-abs(y/w))
                for s in (-1,1):
                    yt=w*s
                    m.box(r(L*.5,yt*.5,h+.106),(L,hypot(w,.212),.106),
                          'WQ paint',a,roll=-s*atan2(.212,w))
                    m.bar(r(0,yt,h-.045),r(L,yt,h-.045),.105,.223,'WQ green')
                    m.bar(r(0,yt,h-.141),r(L,yt,h-.141),.141,.056,'WQ blade')
                    for j in range(1,4):
                        y=yt*j/4
                        m.bar(r(.018,y,crown(y)+.061),r(L-.018,y,crown(y)+.061),
                              .052,.035,'WQ flash')
                m.bar(r(0,0,h+.219),r(L,0,h+.219),.184,.139,'WQ mint')
                m.bar(r(0,0,h-.079),r(L,0,h-.079),.223,.163,'WQ shadow')
                if L<1.7:continue
                count=max(1,ceil((L-.84)/5.04))
                for j in range(count+1):
                    t=.423+(L-.846)*j/count
                    side=-1 if key==174870805 else 1
                    y=side*(w-.242)
                    for lo,hi,rad,name in ((PAVE,PAVE+.24,.152,'WQ curb'),
                                           (PAVE+.24,h-.192,.079,'WQ green'),
                                           (h-.268,h-.091,.11,'WQ flash')):
                        m.pipe(r(t,y,lo),r(t,y,hi),rad,name,10)
                    m.bar(r(t,-w,h-.139),r(t,w,h-.139),.15,.155,'WQ blade')
                    m.bar(r(t,y,h-1.021),r(t,-y*.347,h-.133),.079,.093,'WQ green')
                    x0,y0,_=r(t,y,0)
                    marks['obstacles'].append([x0,y0,.144,.144,a])
                    stats['posts']+=1
                    if j<count:
                        l=t+.5*(L-.846)/count
                        m.box(r(l,0,h-.184),(min(1.3,.651*L),.164,.066),'WQ globe',a)
            stats['shelter_metres']+=round(seg.length,1)
            m.done()


def _ticket_stand(s,m,x,y,key):
    z=PAVE
    # Timetable cabinet, twin feet, lock seam, map and a rain lip.
    for d in (-1,1):
        x0=x+d*.49
        m.pipe((x0,y,z),(x0,y,z+2.18),.043,'WQ flash',9)
        m.pipe((x0,y,z),(x0,y,z+.113),.086,'WQ shadow',8)
    m.box((x,y,z+1.449),(1.268,.159,1.381),key)
    m.box((x,y-.091,z+1.318),(1.083,.044,.966),'WQ paper')
    m.box((x,y,z+2.181),(1.395,.362,.081),'WQ flash')
    m.box((x,y-.15,z+2.132),(1.23,.072,.047),'WQ globe')
    for j in range(3):
        x0=x+(j-1)*.342
        m.box((x0,y-.114,z+1.698),(.297,.012,.095),key)
        for i in range(9):
            w=.26 if i%4 else .19
            m.box((x0+(w-.26)/2,y-.114,z+.962+i*.076),(w,.014,.024),'WQ blade')
    _banner(m,x,y-.064,z+1.952,1.129,.246,1,s.font,'航班時間表',k=key)
    s.solid(x,y,1.35,.215)

def _post(m,x,y,z,bright=False):
    m.pipe((x,y,z),(x,y,z+.809),.072,'WQ flash',10)
    m.pipe((x,y,z),(x,y,z+.097),.112,'WQ shadow',10)
    m.pipe((x,y,z+.61),(x,y,z+.677),.074,'WQ amber' if bright else 'WQ green',10)
    m.pipe((x,y,z+.794),(x,y,z+.841),.074,'WQ blade',10,r2=.053)

def _entry(s,floor,cover):
    from public_piers import _handrail
    m=s.mesh('入口前地 / pier threshold')
    key=('WQ cyan','WQ cyan','WQ mint','WQ green')[s.n-2]
    # Axial viewing slot and two clear transverse paths along both OSM ways.
    edge={2:-43.636,3:-41.18,4:-42.67,5:-42.84}[s.n]
    # Thin transition to the surveyed pier slab, limited to land not the shell.
    m.quad((-4.45,-46.87,PAVE+.023),(4.45,-46.87,PAVE+.023),
           (4.45,edge,s.z+.013),(-4.45,edge,s.z+.013),'WQ ash')
    for d in (-1,1):
        # Guide strip into each entrance, stopped clear of the hinged thresholds.
        x=d*1.38
        for j in range(35):
            y=-58.27+j*.319
            m.box((x,y,PAVE+.025),(.318,.309,.016),'WQ amber')
            if j%2==0:
                for r in (-1,1):m.box((x+r*.062,y,PAVE+.036),(.029,.268,.011),'BusYellow')
        _handrail(m,(d*3.28,-53.18),(d*3.28,-48.94),PAVE,'WQ flash',1.481)
        s.solid(d*3.28,-51.06,.142,4.29)
        for j in range(3):
            p=d*(2.48+1.387*j)
            _post(m,p,-58.58,PAVE,j==0)
            s.solid(p,-58.58,.147,.147)
    # Signs and queue markers stay below the actual P3 upper bridge.
    _ticket_stand(s,m,4.672,-48.12,key)
    _seat(m,-4.755,-50.93,PAVE,-pi/2,2.458)
    s.solid(-4.755,-50.93,.72,2.46)
    m.done()

    # Island planting beds use the surveyed unobstructed paving only.
    # Do not plant inside the measured approach openings or under low canopies.
    n=0
    for x,y,w,d,h in ((-25.5,-51.647,7.53,2.643,4.67),(26.23,-52.91,6.968,2.692,4.73),
                     (-11.7,-54.06,5.77,2.481,3.98),(12.8,-54.234,5.171,2.327,4.43),
                     (-34.1,-54.29,5.042,2.454,4.47),(33.394,-52.62,5.142,2.524,4.49)):
        if (s.n==3 and x>14) or (s.n==4 and x<-14):continue
        if (s.n==2 and x>14) or (s.n==3 and x<-14):
            # Keep OSM 1047369126 and 1047369128 open between the gardens.
            y=-56.817
        if s.n==3 and -16<x<0:
            # Upper branch 913004386 has a support close to the west seat.
            y=-55.28
        extent=Polygon([s.wp(x+a*w,y+b*d) for a,b in
                       ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))])
        if not floor.covers(extent.buffer(1.025)) or cover.intersects(extent.buffer(.721)):
            continue
        n+=1
        m=s.mesh('樹池 %02d / resting island'%n,x,y)
        # Rounded planter corners with a dark recess and separate cap stones.
        profile=box(-w/2+.386,-d/2+.386,w/2-.386,d/2-.386).buffer(.386,quad_segs=4)
        m.extrude(profile,PAVE-.013,PAVE+.377,'WQ band','Earth')
        _sill(m,profile.buffer(.032,quad_segs=3),PAVE+.389,.143,.131,'WQ curb')
        _seat(m,.61,d*.5+.54,PAVE,0,2.228)
        s.solid(x+.61,y+d*.5+.54,2.26,.73)
        s.solid(x,y,w,d)
        m.done()
        s.garden('花槽 %02d / planter'%n,x,y,PAVE+.377,w-.261,d-.276,
                 .538,'low',1750,True)
        if abs(x)<16:
            s.garden('蒲葵 %02d / palm'%n,x-.626,y,PAVE+.383,1.79,0,
                     h+.761,'palm',3920)
        else:
            s.garden('小喬木 %02d / shade tree'%n,x-.745,y,PAVE+.384,1.98,0,
                     h,'shade',10940)
    s.stats['garden_islands']+=n

def _crates(m,x,y,z,j):
    key=('WQ crate','WQ crate red','WQ paint')[j%3]
    for t in range(3 if j%2 else 2):
        h=z+.128+.254*t
        m.box((x,y,h),(.578,.383,.244),key)
        for q in (-1,1):
            m.box((x+q*.282,y,h+.044),(.023,.135,.054),'WQ shadow')
            m.box((x,y+q*.193,h+.043),(.202,.015,.052),'WQ shadow')
            for i in (-2,-1,0,1,2):
                m.box((x+i*.104,y+q*.201,h-.032),(.014,.017,.136),key)
        for a in (-.088,.105):m.box((x,y,h+a),(.601,.409,.026),key)

def _pallet(m,x,y,z,idx):
    for j in (-1,0,1):
        m.box((x+j*.481,y,z+.065),(.103,.971,.127),'WoodDark')
    for j in range(7):
        m.box((x,y+(j-3)*.141,z+.145),(1.141,.115,.041),'WQ rattan')
    for j in range(6):
        u=x+(.279 if j%2 else -.279)
        v=y+(.236 if j in (2,3) else -.236)
        floor=z+.172+(.382 if j>3 else 0)
        m.box((u,v,floor+.185),(.548,.449,.371),'WQ ochre' if (j+idx)%3 else 'WQ kraft')
        m.box((u,v,floor+.373),(.544,.071,.011),'WQ tape')
        m.box((u,v-.229,floor+.22),(.196,.012,.114),'WQ paper')
        for k in range(4):
            m.box((u-.051+k*.016,v-.237,floor+.219),(.008,.006,.07),'WQ shadow')

def _cart(m,x,y,z,j):
    for a in (-.278,.278):
        for b in (-.432,.432):
            v=(x+a,y+b,z+.103)
            m.pipe((v[0]-.039,v[1],v[2]),(v[0]+.039,v[1],v[2]),.104,'WQ rubber',10)
            m.pipe((v[0]-.052,v[1],v[2]),(v[0]+.052,v[1],v[2]),.051,'WQ flash',10)
            m.box((v[0],v[1],z+.221),(.066,.073,.12),'WQ blade')
    m.box((x,y,z+.293),(.792,1.19,.101),'WQ green')
    m.box((x,y,z+.348),(.717,1.124,.035),'WQ blade')
    for a in (-.326,.326):
        m.pipe((x+a,y+.549,z+.31),(x+a,y+.548,z+1.17),.029,'WQ flash',8)
    for h in (.61,1.17):
        m.pipe((x-.326,y+.548,z+h),(x+.326,y+.548,z+h),.029,'WQ flash',8)
    if j!=2:
        for b in (-.258,.196):_crates(m,x,y+b,z+.365,j+int(b>0))


def _rest_terrace(s,ways,floor,cover):
    """The two mapped stair ways beside the P3/P4 sitting-out area."""
    a=ways[1047369130]['p']; b=ways[1047369131]['p']
    # Three shallow risers at either end and a tapered rear ramp. The height
    # difference was not recorded on OSM, so keep the inferred rise modest.
    origin=a[0]
    yaw=atan2(b[0][1]-a[0][1],b[0][0]-a[0][0])
    length=hypot(b[0][0]-a[0][0],b[0][1]-a[0][1])
    region=Polygon([_world_point(origin,yaw,p) for p in
                    ((-1.27,-4.61),(length+1.27,-4.61),(length+1.27,.3),(-1.27,.3))])
    if not floor.covers(region) or cover.intersects(region):return
    m=s.world.mesh('三四號碼頭之間 / raised garden court',LAYER,(*origin,0.),yaw,osm=1047369129)
    top=PAVE+.413
    m.box((length/2,-2.13,(top+PAVE)*.5),(length+2.52,4.721,top-PAVE),'WQ curb')
    m.box((length/2,-2.13,top+.011),(length+2.442,4.642,.022),'WQ bay')
    m.quad((length*.5-2.1,-9.56,PAVE+.024),(length*.5+2.1,-9.56,PAVE+.024),
           (length*.5+2.1,-4.46,top+.024),(length*.5-2.1,-4.46,top+.024),'WQ tile')
    for s0 in (-1,1):
        x=length*.5+2.083*s0
        m.pipe((x,-9.56,PAVE+.944),(x,-4.46,top+.944),.039,'WQ flash',8)
        for j in range(4):
            y=-9.56+j*1.70; h=PAVE+j*.413/3
            m.pipe((x,y,h),(x,y,h+.948),.031,'WQ flash',7)
    for x in (0.,length):
        for j in range(2):
            z=PAVE+.1377*(j+1);y=.228+(1.5-j)*.36
            m.box((x,y,(PAVE+z)/2),(2.465,.36,z-PAVE),'WQ curb')
            m.box((x,y+.145,z+.008),(2.437,.069,.016),'WQ amber')
        for d in (-1,1):
            m.bar((x+1.14*d,1.142,PAVE+.928),(x+1.14*d,.072,top+.924),.063,.062,'WQ flash')
            for y,z in ((.072,top),(1.142,PAVE)):
                m.pipe((x+1.14*d,y,z),(x+1.14*d,y,z+.926),.032,'WQ flash',8)
    for x in (3.18,7.23,11.29,length-11.29,length-7.23,length-3.18):
        _seat(m,x,-2.39,top+.022,0,2.477)
        p=_world_point(origin,yaw,(x,-2.39))
        s.marks['obstacles'].append([*p,1.247,.356,yaw])
    m.done()
    s.stats['paired_steps']=2

def _loading(s,floor,covered,ways):
    """P5, on the north kerb of the mapped one-way service lane."""
    service=LineString(ways[44574251]['p'])
    v=np.asarray(ways[44574251]['p'])
    a,b=min(zip(v[:-1],v[1:]),key=lambda pair:LineString(pair).distance(Point(s.wp(0,-73))))
    dy,dx=(b-a)[1],(b-a)[0]
    angle=atan2(dy,dx)
    if cos(angle)<0:angle+=pi
    # Anchor 1.85 m from the centre of the original 3.691 m service lane.
    xy=service.interpolate(service.project(Point(s.wp(0,-73))))
    origin=xy.x-1.858*sin(angle),xy.y+1.858*cos(angle)
    def p(x,y):return _world_point(origin,angle,(x,y))
    def rect(x0,y0,x1,y1):return Polygon([p(x0,y0),p(x1,y0),p(x1,y1),p(x0,y1)])
    def hard(x,y,w,d):s.marks['obstacles'].append([*p(x,y),w*.5,d*.5,angle])
    m=s.world.mesh('五號碼頭 / kerb returns and loading pockets',LAYER,osm=44574251)
    main=rect(-32,0,20.68,9.38).difference(floor)
    slots=Polygon([p(x,y) for x,y in ((-12.55,-.1),(-9.13,3.79),(10.96,3.79),
                                       (15.27,-.1))]).intersection(main)
    walk=main.difference(slots)
    m.extrude(walk,3.90,PAVE-.004,'WQ curb','WQ ash',False)
    _world_paths(s.marks,walk)
    m.panel(slots,3.961,'WQ asphalt')
    m.done()
    m=s.world.mesh('五號碼頭 / hand trucks and break-bulk cargo',LAYER,(*origin,0.),angle)
    for a,b in (((-12.47,0),(-9.14,3.79)),((-9.14,3.79),(10.96,3.79)),((10.96,3.79),(15.17,0))):
        _edge(m,a,b,PAVE-.021,.167,.113,'WQ curb')
    for i in range(12):
        x=-8.981+i*1.667
        m.box((x,3.57,3.969),(1.038,.089,.016),'WQ amber')
    for x in (-3.02,4.36):
        for j in range(3):
            m.box((x,.685+j*1.085,3.971),(.107,.771,.019),'WQ oyster')
    for x in (-11.92,-8.62,-5.31,7.32,10.59,13.817):
        _post(m,x,4.345,PAVE-.004,True)
        hard(x,4.345,.16,.16)
    # Cargo marshalling and a passenger transfer sign, kept off the live road.
    for j,(x,y,txt,en) in enumerate(((-19.44,1.177,'上落貨區','LOADING'),(11.822,4.503,'落客區','DROP OFF'))):
        for u in (-.56,.56):
            m.pipe((x+u,y,PAVE-.004),(x+u,y,PAVE+2.522),.042,'WQ flash',9)
        _banner(m,x,y-.064,PAVE+2.085,1.588,.79,1,s.font,txt,en,'WQ green' if j else 'WQ cyan')
        hard(x,y,1.27,.13)
    for j,x in enumerate((-28.51,-26.94,-25.351,-23.53)):
        _pallet(m,x,2.79,PAVE-.004,j)
        hard(x,2.79,1.152,1.014)
    for j,x in enumerate((-27.44,-26.27,-25.132,-23.98,-18.59,-17.52)):
        _cart(m,x,4.86,PAVE-.004,j)
        hard(x,4.86,.792,1.204)
    for x in (-29.86,-22.49,-15.83):
        for y in (.739,2.818,5.118):_post(m,x,y,PAVE-.004,True)
        for z in (PAVE+.236,PAVE+.621):
            m.pipe((x,.739,z),(x,5.118,z),.031,'WQ blade',8)
        hard(x,2.928,.17,4.51)
    m.done()
    s.stats.update(cargo_carts=6,loaded_pallets=4)
    return [*p(-23.55,3.84),PAVE]

def cameras(sites):
    a,b,c,d=sites
    def shot(s,e,t,f):
        return {'eye':s.at(*e),'look':s.at(*t),'mm':f}
    return {
        'west_frontage':shot(a,(123.,-172.,85.),(27.,-27.,9.5),31),
        'P2_south_roof':shot(a,(27.2,-58.9,38.49),(0.,-16.9,14.09),38),
        'P2_garden':shot(a,(-.195,-30.19,14.675),(.082,-11.68,15.46),24),
        'P2_north_grilles':shot(a,(26.17,34.64,19.07),(1.39,22.86,15.98),52),
        'P2_entrance':shot(a,(-11.04,-60.17,5.781),(-.519,-41.21,7.378),28),
        'P3_terrace':shot(b,(20.38,-36.41,27.79),(.19,-19.24,13.79),40),
        'P4_forecourt':shot(c,(-15.1,-58.3,6.57),(-.25,-40.25,8.11),32),
        'P5_goods':shot(d,(-32.564,-78.12,6.24),(-24.07,-67.91,5.381),31),
        'P5_approach':shot(d,(7.82,-69.19,5.802),(.48,-41.57,7.21),31)
    }

def build(world,marks):
    """Return QA and metadata using the same mesh package as the public piers."""
    from wayfinding import _Type
    count=len(world.json); first=world.nf
    font=_Type(); font.limit=0
    stats=Counter()
    try:
        anchors=read('anchors')
        sites=[_Site(world,marks,k,anchors,font,stats) for k in ('P2','P3','P4','P5')]
        ways={int(row['id']):row for row in read('routes')
              if len(row['p'])>1 and any(-366<x<89 and 175<y<380 for x,y,*_ in row['p'])}
        for k in (1047369147,174870805,1047369129,1047369130,1047369131,44574251):
            assert k in ways,k
        floor,covered=_promenade(world,marks,sites,ways,stats)
        _shelters(world,marks,ways,floor,covered,stats)
        for site in sites:
            if site.survey is not None:
                if site.n==2:_garden_two(site)
                elif site.n==3:_garden_three(site)
                else:_flat_roof(site)
            _entry(site,floor,covered)
        _rest_terrace(sites[1],ways,floor,covered)
        goods=_loading(sites[3],floor,covered,ways)
    finally:
        font.close()
    rows=world.json[count:]
    assert rows and max(o['nv'] for o in rows)<65536
    assert min(o['min'][0] for o in rows)>-345
    summary=dict(stats)
    summary.update(pieces=len(rows),triangles=world.nf-first,
                   survey_shells=sum(s.survey is not None for s in sites),
                   goods=goods,cameras=cameras(sites))
    marks['civil']['western_aprons']=summary
    print('WESTERN APRONS',dict(stats),'pieces',len(rows),'faces',world.nf-first,flush=True)
    return summary
