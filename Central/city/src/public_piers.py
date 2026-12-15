"""Central public piers 9 and 10 | marine approaches and promenade.

Coordinates: EPSG:2326 minus (834450,816250), Z in mPD. Call build(world,marks)
after harbourwheel.structure in quays.dress. Skip WALK_IDS in roads.build,
skip this shore's existing *rail only* via replaces_rail(mx,my) in landscape.
Do not re-extrude the four roof FEATURES in the low open-structure pass.

Lands Department open-sided-structure boundaries in qa/open_structures_v1.0.json
are the actual eaves, including both approach canopies. The deck plan and the
middle pair of P9 landings come from OpenStreetMap contributors (ODbL).
All elevations, spacing away from those stairs, framing, seating, colour,
finishes and lettering are scenic reconstructions, not engineering measurements.
Six landing steps per pier; existing rounded roofs retained. No water, second
seawall, moored vessels, textures, billboard imagery or proposed Queen's Pier.

https://www.openstreetmap.org/copyright
https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building
https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=1467
https://www.mardep.gov.hk/filemanager/en/share/notices/pdf/mdn26028.pdf
https://www.mardep.gov.hk/filemanager/en/share/notices/pdf/mdn26113.pdf
https://www.tlb.gov.hk/eng/legislative/transport/special/land/TLB-1-e1_2026.pdf#page=702
https://www.districtcouncils.gov.hk/central/doc/2016_2019/sc/dc_meetings_doc/11115/20160608_DC_Paper_105_2016.pdf#page=4
"""
from math import atan2, sin, cos, pi, ceil, hypot
import json
import shapely as S
from shapely.geometry import Polygon, LineString, box
from meshkit import QA, read, table, parts, triang

WALK_IDS = frozenset((1448583867,1448583868,1448583869,1448583870,
                      1448583871,1483823686,1483823687))
FEATURES = {
    9: ('3480216354T20080325','3475616339T20080325',389896949,37.004),
    10:('3482116274T20091228','3478416260T20091228',389896948,119.9)}
CSUID = frozenset(k for r in FEATURES.values() for k in r[:2])
BASE = (300.416,125.519)
SPAN = hypot(59.508,173.792)
R = atan2(-173.792,59.508)
C, D = cos(R), sin(R)
Z = 4.124
GROUP = '26 公眾碼頭 / Central public piers'
LANDINGS = (7.21,28.50,49.79)
table([
 ('CP pearl','d5d5c9',.34,.38), ('CP wing','b3bdbe',.362,.51),
 ('CP air','93afba',.225,.22,0,.48,'glass',.4),
 ('CP soffit','c5c3b9',.53,.17), ('CP arm','e6e3d6',.38,.38),
 ('CP joints','536569',.43,.47), ('CP shadow','314952',.48,.33),
 ('CP blue','17435c',.3,.32), ('CP lantern','ffeecd',.29,.1,.88),
 ('CP graphite','384440',.4,.32), ('CP amber','ebb24d',.47,.06),
 ('CP granite','b4aca0',.56,.045,0,1,'tiles',.18),
 ('CP pearl tile','c7c4b8',.44,.06,0,1,'tiles',.1),
 ('CP sill','a8aba6',.67,.06,0,1,'stone'),
 ('CP tide','626963',.68,.034,0,1,'stone'), ('CP salt','606254',.49,.033,0,1,'stone'),
 ('CP anode','b6bdbd',.275,.74), ('CP ebon','272929',.678,.04),
 ('CP seat','99613d',.38,.07,0,1,'wood'), ('CP plank','ac754b',.417,.05,0,1,'wood'),
 ('CP rescue','e66631',.348,.05), ('CP red','ac372b',.43,.18)
])

def replaces_rail(x,y):
    return 300.416 < x < 359.924 and abs(173.792*(x-300.416)+59.508*(y-125.519)) < 3

def _world(u,v,z=0.):
    return (BASE[0]+u*C-v*D,BASE[1]+u*D+v*C,z)

def _local(pt,u):
    x,y = pt[0]-BASE[0],pt[1]-BASE[1]
    return (x*C+y*D-u,y*C-x*D)

def _outline(raw,u):
    shapes=[]
    for poly in raw:
        rings=[[_local(q,u) for q in r] for r in poly]
        shapes.append(Polygon(rings[0],rings[1:]))
    g=S.orient_polygons(S.union_all(shapes).buffer(0))
    assert not g.is_empty and g.area>2
    return g

def _runs(g,v,across=True):
    line=LineString([(-250,v),(250,v)] if across else [(v,-22),(v,94)])
    cut=g.intersection(line)
    for seg in S.get_parts(cut):
        if seg.geom_type=='LineString' and seg.length>.06:
            i=0 if across else 1
            yield seg.bounds[i],seg.bounds[i+2]

def _bands(a,b,step):
    n=max(1,ceil((b-a)/step))
    for i in range(n):
        yield a+(b-a)*i/n,a+(b-a)*(i+1)/n

def _path(marks,g,u):
    for geom in parts(g):
        rings=[geom.exterior,*geom.interiors]
        marks['paths'].append([[[round(t,3) for t in _world(u+x,y)[:2]]
                                 for x,y in list(r.coords)[:-1]] for r in rings])

def _hard(marks,u,y,w,d):
    marks['obstacles'].append([*_world(u,y)[:2],w*.5,d*.5,R])

def _handrail(m,p,q,z=Z,key='CP anode',pitch=1.53,screen=True):
    x,y=p; dx,dy=q[0]-x,q[1]-y
    d=hypot(dx,dy)
    if d<.08:return
    n=max(1,ceil(d/pitch))
    for h in ((.19,.51,.84,1.09) if screen else (.34,.68,1.056)):
        m.pipe((*p,z+h),(*q,z+h),.037 if h>1 else .018,key,8,cap=False)
    for j in range(n+1):
        a,b=x+j*dx/n,y+j*dy/n
        m.pipe((a,b,z),(a,b,z+1.073),.039,key,7,cap=False)
        m.pipe((a,b,z),(a,b,z+.064),.077,'CP joints',8)

def _mesh(world,k,label,csuid,origin,yaw=R):
    return world.mesh('P%s · '%k+label,GROUP,origin,yaw,csuid=csuid,
                      site='P'+str(k),detail='scenic / reconstructed Z')


def _vault(world,marks,k,u,g,ref,entry):
    """Build a continuous curved soffit inside the surveyed roof silhouette."""
    m=_mesh(world,k,'上蓋連廊 / entrance' if entry else '弧面上蓋 / rolled roof',ref,_world(u,0))
    x0,y0,x1,y1=g.bounds
    cx=(x1+x0)/2
    w=(x1-x0)*.5
    assert 1.2<w<13 and (entry or (y1>74 and 8<w<10))
    ymid=(y0+y1)/2
    # The entrance and the outer pier have different clearances and rhythms.
    def curve(x):
        return (8.63 if entry else 10.37)-(.72 if entry else 2.00)*((x-cx)/w)**2
    seams=16 if entry else 24
    for i in range(seams*2):
        a,b=cx+w*(i/seams-1),cx+w*((i+1)/seams-1)
        glass=(abs(i+.5-seams)<(5 if entry else 3))
        for p in parts(g.intersection(box(a,y0-1,b,y1+1))):
            v,f=triang(p)
            if v is None or len(f)==0:continue
            m.add([(x,y,curve(x)) for x,y in v],f,'CP air' if glass else 'CP wing')
            if not glass:
                m.add([(x,y,curve(x)-.132) for x,y in v],f[:,::-1],'CP soffit')
        if i>0:
            for l,r in _runs(g,a,False):
                m.bar((a,l,curve(a)+.011),(a,r,curve(a)+.011),
                      .048 if glass else .025,.061 if glass else .036,'CP pearl')
                if abs(i-seams)==(5 if entry else 3):
                    m.bar((a,l,curve(a)-.081),(a,r,curve(a)-.081),.107,.187,'CP joints')
    # Folded returns. Curved perimeter follows the true arc of each pier head.
    for p in parts(g):
        for ring in (p.exterior,*p.interiors):
            rim=list(ring.coords)
            for (x,y),(xx,yy) in zip(rim,rim[1:]):
                for a,b in _bands(0,1, .42/max(abs(xx-x),.001)):
                    A=x+(xx-x)*a; B=x+(xx-x)*b
                    U=y+(yy-y)*a; V=y+(yy-y)*b
                    top=curve(A); end=curve(B)
                    m.quad((A,U,top-.272),(B,V,end-.272),(B,V,end),(A,U,top),'CP pearl')
                    m.bar((A,U,top-.238),(B,V,end-.238),.124,.072,'CP shadow')
                    m.bar((A,U,top-.096),(B,V,end-.096),.151,.16,'CP arm')
    # Interior stringers and tubular trims under both shoulders.
    for ratio in (-.94,-.71,-.476,-.231,.231,.476,.71,.94):
        x=cx+ratio*w
        for l,r in _runs(g,x,False):
            m.bar((x,l,curve(x)-.18),(x,r,curve(x)-.18),.097,.14,'CP pearl')
    if entry:
        grids=[y0+.58,ymid,y1-.58] if y1-y0>5 else [ymid]
    else:
        grids=[y0+.65+i*(67.4-y0-.65)/11 for i in range(12)]+[71.14,74.55,76.15]
    # Distinct structural frames: lower tension chord and paired tubular forks.
    for i,y in enumerate(grids):
        for a,b in _runs(g,y):
            if b-a<.51:continue
            for l,r in _bands(a,b,.71):
                m.bar((l,y,curve(l)-.265),(r,y,curve(r)-.265),.172,.276,'CP arm')
                m.bar((l,y,curve(l)-.415),(r,y,curve(r)-.415),.244,.044,'CP pearl')
            reach=min((b-a)*.36,4.04 if not entry else w*.72)
            if b-a<(2.25 if entry else 5.6) or y>72 or (entry and len(grids)==3 and i==1):
                continue
            # Pairs set inboard of all recessed landing flights.
            for s in (-1,1):
                x=(a+b)*.5+s*reach
                foot=(4.004 if entry else Z)
                cap=curve(x)-(1.04 if entry else 1.64)
                m.pipe((x,y,foot-.03),(x,y,cap),.175,'CP arm',14,r2=.155)
                m.pipe((x,y,foot-.023),(x,y,foot+.32),.254,'CP sill',14,r2=.228)
                m.pipe((x,y,foot+.32),(x,y,foot+.387),.224,'CP anode',14)
                m.pipe((x,y,cap-.089),(x,y,cap+.069),.194,'CP joints',14)
                _hard(marks,u+x,y,.46,.46)
                for t in (-1,1):
                    v=max(a+.09,min(b-.09,x+s*t*(.95 if entry else 1.91)))
                    m.pipe((x,y,cap-.14),(v,y,curve(v)-.371),.11,'CP arm',10,r2=.085)
                    m.box((v,y,curve(v)-.42),(.32,.3,.074),'CP joints')
                # Individual drain stacks, collars and recessed luminaires.
                if i%3==0:
                    drain=x+s*.208
                    m.pipe((drain,y,foot+.11),(drain,y,curve(drain)-.38),.052,'CP pearl',8)
                    for z in (foot+.65,foot+1.98,cap-.51):
                        m.pipe((drain,y,z),(drain,y,z+.055),.063,'CP joints',8)
                if i+1<len(grids) and y<67:
                    nxt=grids[i+1]
                    xx=x*.659; z=curve(xx)-.66
                    m.bar((xx,y,z),(xx,nxt,z),.076,.073,'CP joints')
                    for t in (y+.1,nxt-.1):
                        m.bar((xx,t,z),(xx,t,curve(xx)-.305),.04,.042,'CP anode')
                    mid=(y+nxt)*.5
                    m.box((xx,mid,z-.078),(.212,1.391,.119),'CP arm')
                    m.box((xx,mid,z-.147),(.164,1.313,.035),'CP lantern')
    m.done()
    return dict(uid=ref,area_m2=round(g.area,2),crown_mPD=curve(cx),frame_count=len(grids))


def _life(m,x,y,h,normal=1):
    m.box((x,y,h),(.125,.82,.85),'CP arm')
    m.box((x-normal*.072,y,h),(.045,.779,.802),'CP red')
    center=x-normal*.14,y,h
    m.ring(center,(1,0,0),.301,.064,'CP rescue',28,7)
    m.ring((center[0],y,h),(1,0,0),.401,.009,'CP pearl',28,4)
    for a in (.24*pi,.74*pi,1.24*pi,1.74*pi):
        m.box((center[0],y+cos(a)*.303,h+sin(a)*.303),(.137,.133,.102),'White',roll=a)

def _bollard(m,x,y,h):
    m.box((x,y,h+.032),(.34,.39,.064),'Iron')
    m.pipe((x,y,h+.057),(x,y,h+.341),.099,'CP ebon',10,r2=.077)
    m.pipe((x,y-.164,h+.324),(x,y+.164,h+.324),.077,'Iron',10)
    m.pipe((x,y,h+.36),(x,y,h+.416),.109,'CP amber',10)
    for dx in (-.124,.124):
        for dy in (-.137,.137):
            m.pipe((x+dx,y+dy,h+.061),(x+dx,y+dy,h+.086),.021,'CP anode',6)

def _inset(k,s,j):
    # P9 middle pair are separately surveyed by OSM contributors.
    if k==9 and j==1:
        return 4.770 if s<0 else 4.676
    return 4.79

def _flight(m,s,y,edge,num,font,inner):
    """Two-level tide landing. P9 middle run corresponds to ways 1448583867–70."""
    from wayfinding import _Face
    outer=inner+2.2
    n=11; stride=3.4/n
    d=.17; low=Z-n*d
    corner=y+3.4; end=y+6.29
    for j in range(n):
        z=Z-(j+1)*d
        mid=y+(j+.5)*stride
        m.box((s*(inner+outer)*.5,mid,z-.188),(outer-inner,stride,.376),'CP sill')
        m.box((s*(inner+outer)*.5,mid+stride*.5-.037,z+.005),
              (outer-inner-.085,.071,.012),'CP amber' if j in (0,n-1) else 'CP joints')
        for a in (.046,.078,.11):
            m.box((s*(inner+outer)*.5,mid+stride*.5-a,z+.011),(outer-inner-.134,.011,.008),'CP ebon')
    # Solid side web down to the half landing and a protective outer cheek.
    m.box((s*inner,y+3.13,(Z+low-.29)/2),(.143,6.26,Z-low+.29),'CP sill')
    m.box((s*(outer+edge)*.5,y+1.7,(Z+low-.46)/2),(edge-outer,3.4,Z-low+.46),'CP sill')
    m.box((s*(outer+edge)*.5,y+1.7,Z+.019),(edge-outer,3.4,.044),'Stone')
    m.box((s*(inner+1.11),corner+(end-corner)*.5,low-.25),(2.22,end-corner,.5),'CP tide')
    # Second flight descends across the width of the pier, short of the fenders.
    for j,(l,r) in enumerate(_bands(outer+.02,edge,.42)):
        z=low-.145*(j+1)
        m.box((s*(l+r)*.5,(end+corner)*.5,z-.217),(r-l,end-corner,.434),'CP tide')
        m.box((s*(r-.039),(end+corner)*.5,z+.005),(.071,end-corner-.07,.011),'CP amber')
    m.box((s*(edge+inner)*.5,end-.077,(low+Z-.51)/2),(edge-inner,.155,Z-low+.51),'CP sill')
    for x in (inner+.088,outer-.09):
        for h in (.64,.984):
            m.pipe((s*x,y-.29,Z+h),(s*x,y,Z+h),.029,'CP anode',9)
            m.pipe((s*x,y,Z+h),(s*x,corner,low+h),.029,'CP anode',9)
            m.pipe((s*x,corner,low+h),(s*x,corner+.347,low+h),.029,'CP anode',9)
        for t in (0,1/3,2/3,1):
            z=Z+(low-Z)*t
            m.pipe((s*x,y+3.4*t,z-.174),(s*x,y+3.4*t,z+.979),.03,'CP anode',8)
    _handrail(m,(s*(inner-.038),y),(s*(inner-.038),end),Z)
    _handrail(m,(s*inner,end),(s*(edge-.08),end),Z)
    _handrail(m,(s*(edge-.154),y),(s*(edge-.154),corner),Z+.034)
    _bollard(m,s*(edge-.49),y+1.68,Z+.043)
    # Tall bay identifiers read from the longitudinal aisle. No texture labels.
    h=Z+3.049
    x=s*5.774
    m.box((x,y-.38,h),(1.21,.11,.781),'CP blue')
    m.box((x,y-.443,h+.34),(1.21,.031,.055),'CP amber')
    f=_Face(m,font,y-.436)
    f.line(str(num),x,h-.02,.47,.72,'CP arm',lift=.014)
    # End frame from side guard to an overhead square hollow section.
    m.bar((s*4.343,y-.38,h+.418),(s*6.52,y-.38,h+.418),.089,.097,'CP joints')
    m.bar((s*4.343,y-.38,Z),(s*4.343,y-.38,h+.408),.12,.13,'CP joints')
    m.bar((s*4.343,y-.38,h-.27),(s*5.012,y-.38,h+.403),.055,.06,'CP joints')
    for j in range(9):
        x0=s*(inner+.14+j*.239)
        m.box((x0,y-.48,Z+.009),(.223,.495,.018),'CP amber')
        for i in range(2):
            m.box((x0+s*(i-.5)*.103,y-.48,Z+.02),(.023,.39,.008),'BusYellow')

def _edge_at(deck,y,s):
    spans=list(_runs(deck,y))
    assert spans
    return max(t[1] if s>0 else -t[0] for t in spans)

def _deck(world,marks,k,u,deck,ref,font):
    m=_mesh(world,k,'登岸台 / tidal platform',ref,_world(u,0))
    wells=S.union_all([box(min(_inset(k,s,j)*s,12*s),y,max(_inset(k,s,j)*s,12*s),y+6.29)
                       for s in (-1,1) for j,y in enumerate(LANDINGS)])
    dry=deck.difference(wells)
    _path(marks,dry,u)
    m.extrude(dry,3.285,Z,'CP sill','CP granite')
    # Recessed construction joints, paired bands and rain-water channels.
    for y in (2.38,6.27,14.54,20.69,26.7,35.62,41.74,47.12,56.91,62.8,68.11,73.9):
        for a,b in _runs(dry,y):
            m.box(((a+b)/2,y,Z+.003),(b-a,.034,.006),'CP joints')
    for s in (-1,1):
        for d,w,key in ((2.28,.228,'CP pearl tile'),(3.477,.075,'CP joints'),(4.50,.09,'CP tide')):
            for a,b in _runs(dry,s*d,False):
                m.box((s*d,(a+b)*.5,Z+.008),(w,b-a,.016),key)
        for y in (2.51,15.26,25.47,36.56,46.21,57.83,67.42):
            m.box((s*3.48,y,Z+.011),(.298,.692,.022),'CP joints')
            for i in range(11):
                m.box((s*3.48,y+(i-5)*.06,Z+.027),(.27,.023,.012),'CP anode')
    # Pile bents, each clear of the stair wells. Colour breaks at tidal splash zone.
    for y in (2.32,6.27,14.64,20.71,26.7,35.62,41.74,47.12,56.93,62.8,68.11,74.23):
        ext=min(_edge_at(deck,y,s) for s in (-1,1))-.48
        m.box((0,y,3.132),(2*ext,.817,.449),'CP tide')
        for x in (-ext+.83,-2.58,2.58,ext-.83):
            if ext<6 and abs(x)>3:continue
            for a,b,r,key in ((-.3,1.774,.487,'CP salt'),(1.774,2.173,.477,'CP tide'),
                              (2.173,2.982,.47,'CP sill'),(2.81,3.092,.563,'CP tide')):
                m.pipe((x,y,a),(x,y,b),r,key,12,cap=False)
    # The deck nose tracks mapped points rather than an invented semicircle.
    tip=list(deck.exterior.coords)
    for p,q in zip(tip,tip[1:]):
        if min(p[1],q[1])>65:
            P=(.975*p[0],p[1]-.107); Q=(.975*q[0],q[1]-.107)
            _handrail(m,P,Q,Z)
            m.bar((*p,3.334),(*q,3.334),.098,.189,'CP tide')
            dx,dy=Q[0]-P[0],Q[1]-P[1]
            marks['obstacles'].append([*_world(u+(P[0]+Q[0])*.5,(P[1]+Q[1])*.5)[:2],
                                       hypot(dx,dy)*.5,.05,R+atan2(dy,dx)])
    m.done()
    bays=[]
    for s in (-1,1):
        m=_mesh(world,k,'西側靠泊 / north-west' if s<0 else '東側靠泊 / south-east',ref,_world(u,0))
        for j,y in enumerate(LANDINGS):
            n=1+j+(3 if s>0 else 0)
            e=_edge_at(deck,y+4.15,s)-.04
            assert e>7.92
            inner=_inset(k,s,j)
            _flight(m,s,y,e,n,font,inner)
            _hard(marks,u+s*4.343,y-.38,.14,.155)
            _hard(marks,u+s*(e+inner)/2,y+3.145,e-inner,6.29)
            bays.append(dict(number=n,top=_world(u+s*(inner+1.1),y,Z),
                             sill=_world(u+s*(inner+1.1),y+4.63,Z-1.87),
                             basis='OSM P9 steps' if k==9 and j==1 else 'inferred from six-step layout'))
        stop=min(p[1] for p in tip if p[1]>65 and s*p[0]>6)-.107
        for a,b in ((.27,7.21),(13.5,28.5),(34.79,49.79),(56.08,stop)):
            A=s*(_edge_at(deck,a,s)-.198); B=s*(_edge_at(deck,b,s)-.198)
            _handrail(m,(A,a),(B,b))
            marks['obstacles'].append([*_world(u+(A+B)*.5,(a+b)*.5)[:2],
                                       .081,hypot(B-A,b-a)*.5,R+atan2(A-B,b-a)])
            for start,end in _bands(a+.18,b-.18,4.15):
                y=(start+end)*.5; x=s*_edge_at(deck,y,s)
                m.box((x-s*.32,y,2.611),(.604,.608,1.586),'CP tide')
                m.box((x+s*.054,y,2.441),(.198,.449,2.419),'CP ebon')
                for d in (-.123,.123):
                    m.box((x+s*.17,y+d,2.468),(.073,.112,2.178),'Iron')
                for z in (1.74,2.35,3.09):
                    m.pipe((x+s*.15,y,z),(x+s*.183,y,z),.05,'CP anode',7)
                m.box((x+s*.151,y,3.432),(.042,.45,.087),'CP amber')
        for y in (17.7,38.8,60.07):
            _life(m,s*(_edge_at(deck,y,s)-.32),y,Z+.688,s)
        m.done()
    return bays


def _bench(m,x,y,z,yaw,span=2.24):
    """Slotted timber seat and eased back on three bent-metal end frames."""
    c,d=cos(yaw),sin(yaw)
    def p(u,v,h):
        return (x+u*c-v*d,y+u*d+v*c,z+h)
    for j in range(5):
        m.box(p(0,-.162+.094*j,.461+.0024*(j-1.6)**2),
              (span,.081,.039),'CP seat' if j%3 else 'CP plank',yaw)
    for j in range(4):
        m.box(p(0,-.212-j*.021,.566+.098*j),(span,.038,.083),
              'CP plank' if j==1 else 'CP seat',yaw,roll=.21)
    for a in (-.418,0,.418):
        l=a*span
        m.box(p(l,0,.033),(.135,.495,.066),'CP graphite',yaw)
        for t in (-1,1):
            m.bar(p(l,t*.182,.054),p(l,t*.101,.411),.077,.091,'CP graphite')
        m.bar(p(l,-.256,.407),p(l,.26,.421),.078,.071,'CP graphite')
        m.bar(p(l,-.219,.403),p(l,-.329,.909),.063,.064,'CP graphite')
        path=[(-.26,.678),(.105,.678),(.163,.654),(.195,.59),(.195,.442)]
        for q,r in zip(path,path[1:]):
            m.pipe(p(l,*q),p(l,*r),.022,'CP anode',7,cap=False)
        for t in (-1,1):
            m.pipe(p(l,t*.183,.064),p(l,t*.183,.086),.022,'CP anode',6)

def _fitout(world,marks,k,u,deck,canopy,cr,ref,font):
    from wayfinding import _Face
    m=_mesh(world,k,'等候區 / waiting hall',ref,_world(u,0))
    for s in (-1,1):
        for y in (3.06,18.52,21.21,39.61,42.32,60.33,63.03):
            x=s*5.752
            _bench(m,x,y,Z,s*pi/2)
            _hard(marks,u+x,y,.68,2.25)
        # Outboard equipment cabinets, recessed intake and a fire service stripe.
        for y in (24.18,45.64,66.14):
            x=s*6.48
            m.box((x,y,Z+.574),(.521,.925,1.148),'CP anode')
            m.box((x-s*.26,y,Z+.598),(.043,.879,1.049),'CP blue')
            m.box((x-s*.284,y,Z+.885),(.024,.813,.071),'CP red')
            m.box((x-s*.3,y-.247,Z+.641),(.036,.106,.049),'CP pearl')
            for j in range(5):
                m.box((x-s*.283,y,Z+.166+j*.048),(.037,.71,.024),'CP joints')
            _hard(marks,u+x,y,.59,.95)
    # A clear sight line from the covered approach to the seaward end.
    for j,y in enumerate((4.55,25.74,46.86)):
        m.box((0,y,7.693),(3.81,.153,.623),'CP shadow')
        m.box((0,y,7.947),(3.817,.163,.069),'CP amber')
        m.bar((-2.75,y,10.028),(2.75,y,10.028),.087,.086,'CP joints')
        for x in (-1.48,1.48):
            m.pipe((x,y,7.981),(x,y,10.03),.027,'CP joints',7)
            m.bar((x,y,10.03),(x,y,10.229),.078,.071,'CP anode')
        for side in (-1,1):
            f=_Face(m,font,y-side*.077,side)
            if side>0:
                f.line('%d     /     %d'%(j+1,j+4),0,7.648,.304,1.6,'CP arm',lift=.011)
                for s in (-1,1):
                    for h in (-1,1):
                        m.bar((s*1.56,y-.095,7.65),(s*1.377,y-.095,7.65+h*.157),.028,.04,'CP arm')
            else:
                f.line('EXIT',0,7.643,.271,1.85,'CP arm',lift=.012)
    m.done()

    # The low roof stays an independent selectable object, including its signage.
    m=_mesh(world,k,'公眾碼頭 / entrance sign and handrails',cr,_world(u,0))
    x0,y0,x1,y1=canopy.bounds
    front=y0+.411
    runs=list(_runs(canopy,front))
    if not runs:
        front=y0+(y1-y0)*.3
        runs=list(_runs(canopy,front))
    a,b=max(runs,key=lambda t:t[1]-t[0])
    x=(a+b)*.5
    width=min(6.8,x1-x0-.24)
    assert width>2
    m.box((x,front,7.128),(width,.194,1.191),'CP shadow')
    m.box((x,front-.102,7.129),(width-.114,.027,1.105),'CP blue')
    m.box((x,front-.128,7.628),(width-.113,.027,.048),'CP amber')
    m.box((x,front-.115,6.576),(width-.117,.039,.035),'CP lantern')
    for s in (-1,1):
        l=x+s*width*.353
        m.bar((l,front,7.673),(l,front,8.532),.076,.071,'CP joints')
    f=_Face(m,font,front-.118)
    f.line(str(k),x-width*.354,7.083,.728,width*.228,'CP lantern',lift=.054,relief=.037)
    f.plate(x-width*.219,7.072,.026,.782,'CP pearl',lift=.027)
    f.line('中環%s號公眾碼頭'%('九' if k==9 else '十'),x+width*.113,7.267,
           .331,width*.59,'CP arm',tracking=.074,lift=.039)
    f.line('CENTRAL PUBLIC PIER',x+width*.113,6.86,.158,width*.577,
           'CP arm',tracking=.111,lift=.025)
    # Entry barrier posts flank the clear center; no turnstiles at public piers.
    for s in (-1,1):
        for offset in (1.93,3.18):
            X=s*offset
            m.pipe((X,-1.05,4.06),(X,-1.05,5.02),.074,'CP anode',12)
            m.pipe((X,-1.05,4.826),(X,-1.05,4.911),.076,'CP amber',12)
            m.pipe((X,-1.05,4.06),(X,-1.05,4.158),.13,'CP joints',10)
            _hard(marks,u+X,-1.05,.18,.18)
        _handrail(m,(s*7.53,-2.92),(s*7.53,.318),4.04,'CP anode',1.39)
    m.done()

def _promenade(world,marks,openings):
    # On the land side of the retained stone cap; follows OSM ways 389896957,
    # 960155308, 1114868229 and the eastern path 174870806.
    G=4.007
    floor=Polygon([(0,-.24),(0,-6.14),(15.72,-7.18),(30,-13.09),(42,-15.92),
                   (128.6,-15.866),(138.87,-14.88),(141.31,-5.64),
                   (SPAN,-4.213),(SPAN,-.24)])
    _path(marks,floor,0)
    m=world.mesh('海濱步道 / foreshore and two transitions',GROUP,_world(0,0),R)
    m.extrude(floor,3.909,G,'CP sill','CP granite',False)
    # The two ramps just clear the existing 4.10 mPD cap and meet the deck.
    for a,b in openings:
        u=(a+b)*.5
        m.quad((a,-3.48,G+.001),(b,-3.48,G+.001),(b,-.28,Z),(a,-.28,Z),'CP pearl tile')
        m.box((u,-.128,4.056),(b-a,.304,2*(Z-4.056)),'CP sill')
        for x in (a,b):
            m.bar((x,-3.48,G+.005),(x,-.28,Z+.003),.14,.045,'CP joints')
        for t in (-1,1):
            x=u+t*1.04
            for l,r in _bands(-9.31,-3.48,.316):
                m.box((x,(l+r)*.5,G+.008),(.311,r-l-.009,.016),'CP amber')
                for j in (-1,0,1):
                    m.box((x+.092*j,(l+r)*.5,G+.021),(.031,r-l-.03,.012),'BusYellow')
            for j in (-1,0,1):
                m.bar((x+j*.089,-3.48,G+.015),(x+j*.089,-.28,Z+.018),.046,.024,'CP amber')
    outer=floor.difference(S.union_all([box(a,-3.49,b,.01) for a,b in openings]))
    for y,w,key in ((-.62,.18,'CP joints'),(-3.58,.17,'CP pearl tile'),(-4.13,.07,'CP tide'),
                    (-7.57,.205,'CP sill'),(-9.58,.32,'CP pearl tile'),(-12.72,.12,'CP joints')):
        for a,b in _runs(outer,y):
            m.box(((a+b)*.5,y,G+.003),(b-a,w,.006),key)
    for l,r in _bands(0,SPAN,6.12):
        for a,b in _runs(outer,r-.07,False):
            m.box((r-.07,(a+b)*.5,G+.005),(.036,b-a,.01),'CP tide')
    m.done()
    m=world.mesh('海旁欄杆 / three open shore runs',GROUP,_world(0,0),R)
    breaks=[(0,openings[0][0]-.09),(openings[0][1]+.09,openings[1][0]-.09),
            (openings[1][1]+.09,SPAN)]
    for a,b in breaks:
        _handrail(m,(a,0),(b,0),4.101,'Marine',1.61,False)
        _hard(marks,(a+b)*.5,0,b-a,.139)
    for x in (14.41,56.63,92.62,146.22,172.98):
        # Rectangular support and ring on the land side of the rails.
        m.box((x,-.123,4.694),(.845,.111,.868),'CP arm')
        m.box((x,-.188,4.694),(.801,.038,.82),'CP red')
        m.ring((x,-.246,4.695),(0,1,0),.321,.057,'CP rescue',24,7)
        for t in (-1,1):
            m.box((x+t*.32,-.246,4.695),(.125,.124,.099),'White')
            m.box((x,-.246,4.695+t*.32),(.099,.124,.125),'White')
    m.done()
    m=world.mesh('海旁座椅 / shoreline seats and lamps',GROUP,_world(0,0),R)
    for x in (7.18,10.42,19.01,22.17,51.81,55.13,66.89,70.23,86.89,90.21,100.28,103.62,137.52):
        _bench(m,x,-4.81,G,0,2.47)
        _hard(marks,x,-4.81,2.49,.693)
    for x in (4.51,24.07,48.77,62.81,78.58,94.23,107.69,131.88,152.4,174.93):
        y=-.967
        m.pipe((x,y,G),(x,y,G+.319),.181,'CP graphite',12,r2=.151)
        m.pipe((x,y,G+.318),(x,y,G+4.41),.096,'CP joints',10,r2=.054)
        for h in (.39,.48,3.75,4.29):
            m.pipe((x,y,G+h),(x,y,G+h+.05),.112 if h<1 else .075,'CP anode',10)
        m.pipe((x,y,G+4.41),(x,y,G+4.536),.098,'CP joints',12,r2=.214)
        m.pipe((x,y,G+4.533),(x,y,G+4.82),.214,'CP lantern',12,r2=.258)
        m.pipe((x,y,G+4.821),(x,y,G+4.865),.362,'CP shadow',16)
        m.pipe((x,y,G+4.865),(x,y,G+4.959),.361,'CP anode',16,r2=.087)
        _hard(marks,x,y,.35,.35)
    m.done()


def cameras(marks=None):
    """World XYZ in mPD; focal lengths on a 36 mm sensor."""
    wheel=((marks or {}).get('civil',{}).get('wheel') or {})
    hub=(wheel.get('e',262.),wheel.get('n',24.),28.)
    def shot(a,b,f):
        return {'eye':[round(t,3) for t in a],
                'look':[round(t,3) for t in b],'mm':f}
    return {
        'both_and_wheel':shot(_world(177,156,107),_world(65,15,6.1),35),
        'covered_entry_9':shot(_world(43.2,-20.31,5.82),_world(36.95,-2.63,6.44),32),
        'pier9_axis':shot(_world(36.32,4.22,5.736),_world(37.25,36,6.18),24),
        'pier9_steps':shot(_world(14.35,40.19,3.36),_world(30.7,32.98,4.68),38),
        'pier10_berths':shot(_world(91,72.77,5.63),_world(112,48.46,5.07),32),
        'wheel_backshore':shot(_world(78.9,31.44,7.64),hub,30)}

def build(world,marks):
    """Public Piers 9/10. All meshes go in the existing roads pack."""
    from wayfinding import _Type
    data=json.loads((QA/'open_structures_v1.0.json').read_text(encoding='utf-8'))
    roofs={str(t['id']):t['p'] for t in data if str(t['id']) in CSUID}
    assert CSUID==set(roofs),('Missing LandsD eaves',CSUID-set(roofs))
    deck_ids={r[2] for r in FEATURES.values()}
    ways={int(t['id']):t['p'] for t in read('routes') if int(t['id']) in deck_ids}
    assert set(ways)==deck_ids
    for key in ('paths','obstacles'):marks.setdefault(key,[])
    civil=marks.setdefault('civil',{})
    first=len(world.json)
    nf=world.nf
    openings=[]; details={}
    font=_Type()
    font.limit=4800
    try:
        for k,(ref,cr,osm,u) in FEATURES.items():
            deck=_outline([[ways[osm]]],u)
            roof=_outline(roofs[ref],u)
            entrance=_outline(roofs[cr],u)
            assert 1290<deck.area<1370 and 1290<roof.area<1370
            overlap=deck.intersection(roof).area/roof.area
            assert overlap>.935,(k,overlap,roof.bounds,deck.bounds)
            a,b=max(_runs(deck,.10),key=lambda ab:ab[1]-ab[0])
            openings.append((u+a,u+b))
            bays=_deck(world,marks,k,u,deck,ref,font)
            outer=_vault(world,marks,k,u,roof,ref,False)
            inner=_vault(world,marks,k,u,entrance,cr,True)
            _fitout(world,marks,k,u,deck,entrance,cr,ref,font)
            details['P'+str(k)]=dict(deck_osm=osm,deck_m2=round(deck.area,2),
                deck_mPD=Z,roof=outer,approach=inner,roof_over_deck=round(overlap,4),
                entry=_world(u,0,Z),tip=_world(u,deck.bounds[3]-1.9,Z),
                landing_steps=bays,walk_axis=[_world(u,y,z) for y,z in
                    ((-10.,4.007),(-3.48,4.007),(-.28,Z),(3,Z),(26.6,Z),(56.9,Z),(75,Z))])
        _promenade(world,marks,openings)
        details.update(cameras=cameras(marks),lettering=font.name,
                       triangles=world.nf-nf,pieces=len(world.json)-first)
    finally:
        font.close()
    batch=world.json[first:]
    assert batch and all(o['nv']<65536 and o['min'][0]>292. and o['max'][2]<12.8
                         for o in batch),[(o['name'],o['nv'],o['min'],o['max']) for o in batch]
    assert all(len(details[s]['landing_steps'])==6 for s in ('P9','P10'))
    civil['public_piers']=details
    print('PUBLIC PIERS',details['pieces'],'meshes',details['triangles'],'triangles',
          [(k,details[k]['deck_m2'],details[k]['roof']['area_m2']) for k in ('P9','P10')],
          'deck / eaves m2',flush=True)
    return details
