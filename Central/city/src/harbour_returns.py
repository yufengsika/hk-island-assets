"""IFC north return, Finance Street and the footbridge towards Pier 3.
Coordinates in the existing Man Cheung basis (metres, mPD).
Source: LandsD 3428516348P20050905, sampled outside arrises from features_v1.0,
and 3431016375T20050430 for the lift enclosure. The original meshes stay put.
OSM ways 32511520 / 816482296 / 816482297 replace the three generic road
ribbons of those IDs ONLY. 364280155 and 907228280 retain their deck ends.
The 5.28 m height difference is distributed along the long span, not applied
at a shared OSM node. Do not equate the OSM layer with an absolute floor.
Finish, panel rhythm, tenancy, landscaping, deck section and grades are art
direction. Public context: ifc.com.hk/en/mall/location/ and the Development
Bureau's Central & Western tree map, hk1_20150202_c.pdf (podium garden).
"""
from math import atan2, hypot, cos, sin, pi
from meshkit import mxy, angle, table, ml, read

FM = '3428516348'
REPLACED = (32511520, 816482296, 816482297)
LAYER = '06 金融街 / Harbour returns'
table([
    ('HN_Pelmet','8c948f',.35,.52),
    ('HN_Pewter','657176',.32,.61),
    ('HN_Silver','c5cacc',.252,.64),
    ('HN_Pearl','d0c8b5',.46,.085,0,1,'stone'),
    ('HN_Gneiss','87837d',.56,.06,0,1,'stone'),
    ('HN_Baffle','304147',.32,.38),
    ('HN_Patina','4c6c70',.28,.44,0,1,'mirror',.39),
    ('HN_Sea','315359',.151,.43,0,1,'mirror',.69),
    ('HN_Haze','69888e',.172,.47,0,1,'mirror',.56),
    ('HN_Smoke','42646a',.157,.46,0,1,'mirror',.66),
    ('HN_Lining','564c41',.54,.08,0,1,'wood'),
    ('HN_Oyster','a69474',.342,.52),
    ('HN_Wash','ffdc99',.319,.14,.72),
    ('HN_Frit','729296',.186,.16,0,.36,'glass',.49),
    ('HN_Emerald','367569',.29,.48),
    ('HN_Deck','958d81',.59,.08,0,1,'tiles'),
])
def _mesh(world, label, a=(0.,0.), yaw=0., **attrs):
    return world.mesh('Finance St · '+label, LAYER, mxy(*a), angle+yaw, **attrs)


class Edge:
    """Local x follows a measured edge. +y faces the street."""
    def __init__(self, world, label, a, b, **attrs):
        u,v=b[0]-a[0],b[1]-a[1]
        self.w=hypot(u,v)
        self.m=_mesh(world,label,a,atan2(v,u),**attrs)
    def band(self,z,h,d,front,k):
        self.m.box((self.w/2,front-d/2,z),(self.w-.004,d,h),k)
    def sheet(self,x0,x1,y,z0,z1,k):
        self.m.quad((x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0),k)
    def floor(self,z,h,k):
        self.band(z,h,.31,.252,k)
        self.band(z-h/2+.037,.067,.39,.32,'HN_Baffle')
        self.band(z+h/2-.04,.063,.403,.35,'HN_Silver')


def _gallery(e,j,n):
    """Two tall retail levels. The bay transoms step over the service joints."""
    m=e.m
    pitch=e.w/n
    # Behind the rain screen: opaque interior shade, not a second wall of glass.
    e.sheet(.001,e.w-.001,.079,12.31,23.245,'HN_Baffle')
    for z,h,k in [(12.61,.588,'HN_Pearl'),(17.78,.81,'HN_Pelmet'),(22.77,.928,'HN_Pearl')]:
        e.floor(z,h,k)
    for i in range(n):
        w=pitch
        mid=(i+.5)*w
        deep=(i+j*2)%5==0
        frame=i*w+.048
        m.box((frame,.265,17.794),(.099,.282,10.93),'HN_Pewter')
        m.box((frame,.433,17.78),(.078,.072,10.962),'HN_Silver')
        if deep:
            m.box((frame,.519,17.788),(.209,.278,10.86),'HN_Pearl')
            for dz in (12.975,17.235,18.304,22.15):
                m.box((frame,.675,dz),(.224,.075,.144),'HN_Oyster')
        for level,(a,b) in enumerate(((12.927,17.35),(18.205,22.27))):
            l,r=i*w+.112,(i+1)*w-.018
            glass=('HN_Sea','HN_Smoke','HN_Haze','HN_Smoke')[(j+(i//4)+level)%4]
            warm=(i+3*j+5*level)%14 in (3,4,5,6)
            top=b-.69
            # Staggered bronze blind rails under the clerestory. A real air space
            # between inner shade and glass makes the reveals legible in motion.
            e.sheet(l,r,.106,a,top,'HN_Lining' if warm else glass)
            e.sheet(l,r,.123,top,b,'HN_Patina' if level==0 else 'HN_Haze')
            if warm:
                for s in (-.24,.24):
                    m.box((mid+w*s,.165,a+1.41),(.049,.077,2.795),'HN_Oyster')
                m.box((mid,.187,a+.796),(w-.16,.104,.493),'WoodDark')
                m.box((mid,.192,a+1.081),(w-.12,.119,.067),'Sand')
                m.box((mid,.19,top-.112),(w-.186,.091,.083),'HN_Wash')
                e.sheet(l,r,.295,a,b,'HN_Frit')
            elif (i+j)%7 in (1,2) and level==1:
                for q in range(6):
                    m.box((mid,.167,top-.106-.153*q),(w-.172,.082,.113),'HN_Oyster',roll=-.48)
            m.box((mid,.28,top),(w-.11,.186,.086),'HN_Pelmet')
            m.box((mid,.267,a+.26),(w-.104,.145,.09),'HN_Pewter')
            if deep:
                m.box((frame,.566,a+1.76),(.045,.252,3.393),'HN_Pewter')
        if i%2==0:
            m.bar((frame,.366,18.322),(frame,1.234,17.301),.057,.055,'HN_Pewter')
    m.box((e.w-.032,.244,17.754),(.065,.398,10.804),'HN_Silver')
    # Horizontal fins pitched to catch the sky along the promenade.
    for i in range(4):
        y=.431+.259*i
        m.box((e.w*.5,y,17.366-.032*i),(e.w-.012,.247,.072),'HN_Silver',roll=-.13)
    e.band(17.223,.101,.137,1.407,'HN_Pewter')
    e.band(17.147,.035,.094,1.373,'HN_Wash' if j in (1,4,5) else 'HN_Oyster')
    m.done()


def _service(e,j,n,gate=False):
    """Stone base, dark shop entry or screened service plenum under the cantilever."""
    m=e.m
    w=e.w/n
    e.sheet(.012,e.w-.012,.082,3.92,12.279,'HN_Baffle')
    e.band(7.275,.266,.37,.321,'HN_Pewter')
    e.band(11.981,.547,.466,.375,'HN_Pearl')
    for i in range(n):
        a=i*w
        x=a+w*.5
        k=(i+j)%5
        m.box((a+.14,.215,7.962),(.27,.472,8.077),'HN_Gneiss')
        m.box((a+.14,.442,8.864),(.251,.093,5.923),'HN_Silver')
        if k in (0,1):
            for q in range(21):
                m.box((x+.123,.233,7.55+q*.197),(w-.319,.162,.109),'HN_Pelmet',roll=-.51)
        else:
            e.sheet(a+.302,a+w-.03,.137,7.465,11.693,'HN_Sea' if k==3 else 'HN_Smoke')
            m.box((x+.121,.278,9.56),(.088,.212,4.208),'HN_Silver')
            m.box((x+.121,.266,10.63),(w-.252,.19,.104),'HN_Pewter')
        if gate and i in (0,1):
            e.sheet(a+.33,a+w-.026,.147,4.13,7.09,'Well')
            for q in (-.295,.295):
                m.box((x+.103+w*q,.174,5.68),(.104,.124,3.),'HN_Gneiss')
            m.box((x+.121,.42,7.063),(w-.227,.422,.095),'HN_Wash')
        else:
            e.sheet(a+.314,a+w-.017,.175,4.147,7.104,'HN_Patina' if k in (2,4) else 'HN_Gneiss')
            for h in (4.242,5.178,6.140,7.041):
                m.box((x+.123,.203,h),(w-.285,.062,.042),'HN_Pewter')
    e.band(4.045,.291,.512,.417,'BaseStone')
    m.done()


def _hotel(e,j):
    """Faceted Western return under two towers. Alignment follows the survey."""
    m=e.m
    n=max(2,round(e.w/2.07))
    w=e.w/n
    hi=37.11 if j>=7 else 42.486
    bottom=13.075
    levels=5 if j>=7 else 6
    h=(hi-bottom)/levels
    e.sheet(.012,e.w-.012,.119,bottom,hi,'HN_Patina')
    for i in range(n+1):
        x=.068+(e.w-.136)*i/n
        col=(i%3==0)
        m.box((x,.199,(bottom+hi)/2),(.153 if col else .077,.458 if col else .286,hi-bottom),
              'HN_Pearl' if col else 'HN_Pewter')
        if col:
            m.box((x,.445,(bottom+hi)/2),(.123,.059,hi-bottom),'HN_Oyster')
    for k in range(levels):
        z=bottom+k*h
        e.floor(z+.503,.986,'HN_Pearl' if j<7 else 'HN_Gneiss')
        e.band(z+h-.658,.083,.145,.291,'HN_Silver')
        for i in range(n):
            x=i*w+.11
            right=x+w-.224
            material=('HN_Haze','HN_Smoke','HN_Sea','HN_Patina')[(j+(i//3)+k//3)%4]
            if k==2 and (j<3 or 6<=j<=8):
                material='HN_Baffle'
                for s in range(12):
                    m.box(((x+right)/2,.267,z+1.237+s*.238),(right-x,.142,.114),'HN_Pelmet',roll=-.52)
            e.sheet(x,right,.172,z+1.047,z+h-.072,material)
    e.band(hi-.083,.152,.373,.345,'HN_Pearl')
    m.done()


def _pavilion(m,low,high,n):
    # Sloping glazed bays on the occupied roof. Interpolate both splayed jambs.
    def p(f,t,offset):
        xy=[]
        for k in range(3):
            a=(1-f)*low[0][k]+f*low[1][k]
            b=(1-f)*high[0][k]+f*high[1][k]
            xy.append((1-t)*a+t*b)
        xy[1]+=offset
        return tuple(xy)
    for i in range(n):
        l=i/n
        r=(i+1)/n
        m.quad(p(l,0,.231),p(l,1,.231),p(r,1,.231),p(r,0,.231),
               'HN_Smoke' if i%5<2 else 'HN_Haze')
        for t in (.107,.76,.928):
            m.bar(p(l,t,.346),p(r,t,.346),.283,.115,'HN_Silver')
    for i in range(n+1):
        k=i/n
        m.bar(p(k,0,.231),p(k,1,.231),.105,.404,'HN_Pewter')
        m.bar(p(k,.005,.455),p(k,.996,.455),.084,.067,'HN_Silver')
        if i%3==1:
            m.bar(p(k,.27,.275),p(k,.74,.649),.085,.069,'HN_Oyster')


def _roof(world,meta):
    # The surveyed parapet is a solid 2.3 m upstand. Louvred screens cover only
    # its outer face. The planted areas sit entirely on the z=23.27 roof plane.
    a=[(-148.58,78.82),(-114.13,81.79),(-83.9,84.38),(-54.,86.922),
       (-25.03,89.21),(2.,91.53),(28.02,93.76)]
    for j,(l,r) in enumerate(zip(a,a[1:])):
        e=Edge(world,'Terrace screens %02d'%j,l,r,**meta)
        m=e.m
        e.sheet(.004,e.w-.004,.223,24.035,26.347,'HN_Baffle')
        e.band(23.573,.593,.666,.471,'HN_Pewter')
        e.band(23.884,.092,.777,.534,'HN_Pearl')
        for i in range(11):
            m.box((e.w*.5,.414,24.14+.208*i),(e.w-.01,.193,.084),
                  'HN_Pelmet' if i%3 else 'HN_Silver',roll=-.446)
        n=max(1,round(e.w/3.74))
        for i in range(n):
            x=(i+.032)*e.w/n
            m.box((x,.215,25.134),(.118,.597,2.535),'HN_Pewter')
        e.band(26.357,.083,.703,.557,'HN_Silver')
        m.done()
    for j,(x0,x1) in enumerate([(-132.,-108.),(-85.5,-72.4),(-54.5,-39.2),(-26.9,-8.8)]):
        e=Edge(world,'Roof planting %02d'%j,(x0,89.63+.084*x0),(x1,89.63+.084*x1),**meta)
        m=e.m
        m.box((e.w*.5,0,23.338),(e.w,1.958,.144),'HN_Deck')
        for y in (-.636,.636):
            m.box((e.w*.5,y,23.631),(e.w-.45,.159,.508),'HN_Pearl')
        m.box((e.w*.5,0,23.594),(e.w-.456,1.18,.411),'Earth')
        # Compact fan palm clusters, shaped leaf by leaf around tapered trunks.
        count=round(e.w/3.33)
        for i in range(count):
            x=(i+.49)*e.w/count
            shift=.174*sin(j*2+i*5.67)
            top=26.24+1.93*(.52+.48*sin(i*3.806+j))
            m.pipe((x,0,23.733),(x+shift,0,top),.162,'Root',8,.109)
            for k in range(22):
                theta=2.39996*k+i*.69
                u,v=cos(theta),sin(theta)
                length=1.412+.377*sin(k*2.62+j)
                slope=.392+.053*k
                def leaf(s,d):
                    off=.206*sin(pi*s)*d
                    return (x+shift+u*length*s-v*off,v*length*s+u*off,
                            top-.184+s*(slope+1.06)-1.833*s*s-.116*abs(off)*4)
                for q in range(4):
                    s,t=q*.25,(q+1)*.25
                    for side in (-1,1):
                        a,b,c,d=leaf(s,0),leaf(t,0),leaf(t,side),leaf(s,side)
                        kf=('Green','Canopy','Sap','Deep','Lime')[(k+j+q//3)%5]
                        if q==0:
                            m.tri(a,b,c,kf) if side>0 else m.tri(c,b,a,kf)
                        elif q==3:
                            m.tri(a,b,d,kf) if side>0 else m.tri(d,b,a,kf)
                        else:
                            m.quad(a,b,c,d,kf) if side>0 else m.quad(d,c,b,a,kf)
        m.done()
    m=_mesh(world,'Garden clerestories',**meta)
    _pavilion(m,((-4.47,85.56,23.30),(17.17,85.,23.30)),
              ((-3.75,89.14,37.83),(18.28,88.99,37.78)),13)
    for j in range(3):
        x=-100.52+31.52*j
        y=80.438-.189*j
        _pavilion(m,((x,y,27.46),(x+9.29,y-.247,27.46)),
                  ((x+.566,y+2.78,36.58),(x+9.82,y+2.708,36.58)),6)
    m.done()


def _quay(world,meta):
    # End points from outside arrises at 12.30 / 23.27 mPD. Split long parts
    # for culling. The subtle changes of bearing are intentional.
    seen=[(-147.08,79.38),(-130.42,80.87),(-118.52,81.99),(-92.36,84.165),
          (-66.2,86.34),(-38.2,88.67),(-10.2,91.),(5.78,92.33),(21.79,93.70),(25.81,94.04),(29.95,94.44)]
    for j,(a,b) in enumerate(zip(seen,seen[1:])):
        _gallery(Edge(world,'Glazed retail %02d'%j,a,b,**meta),j,round(hypot(b[0]-a[0],b[1]-a[1])/1.86))
    _gallery(Edge(world,'Lift court return',(30.13,90.766),(36.46,90.708),**meta),10,4)
    # On this vertical return the outward normal is east, so reverse the local
    # baseline before adding glazing.
    e=Edge(world,'Eastern bay reveal',(28.02,93.76),(28.04,90.77),**meta)
    e.sheet(0,e.w,.128,12.334,23.235,'HN_Smoke')
    for z in (12.587,17.803,22.817):
        e.floor(z,.443,'HN_Pearl')
    for u in (0.07,1.52,2.88):
        e.m.box((u,.173,17.76),(.078,.421,10.835),'HN_Silver')
    e.m.done()
    # Service-drive recesses centred on u=-50.0, +9.8 and the portal at -123.38
    # are left open. No skin is added in front of the real returns.
    base=[((-145.53,79.38),(-129.97,80.85)),((-129.97,80.85),(-125.63,81.2)),
          ((-121.5,81.53),(-105.53,82.94)),((-100.,83.36),(-84.82,84.6)),
          ((-84.82,84.60),(-68.17,85.99)),((-68.17,85.99),(-56.36,86.96)),
          ((-56.36,76.77),(-47.68,77.5)),((-42.12,88.01),(-26.98,89.24)),
          ((-26.98,89.24),(-10.91,90.53)),((-10.61,90.55),(5.88,91.88)),
          ((5.77,78.79),(12.26,79.32)),((28.03,90.77),(36.53,90.7))]
    for j,(a,b) in enumerate(base):
        e=Edge(world,'Service level %02d'%j,a,b,**meta)
        _service(e,j,max(2,round(e.w/3.5)),j in (2,4,6,8,10))
    e=Edge(world,'Finance Street east bays',(12.82,92.48),(25.05,93.62),**meta)
    e.band(12.012,.442,.525,.367,'HN_Pearl')
    e.band(9.742,.159,2.103,.172,'HN_Silver')
    for i in range(6):
        x=(i+.5)*e.w/6
        e.sheet(x-.969,x+.969,.167,9.853,11.742,'HN_Patina')
        e.sheet(x-.928,x+.928,-1.81,4.092,9.647,'HN_Smoke')
        e.m.box((x-.998,-.853,7.944),(.124,2.017,8.009),'HN_Gneiss')
        e.m.box((x-.993,.176,9.601),(.143,.172,4.751),'HN_Oyster')
        e.m.box((x,-.441,9.615),(1.59,.122,.036),'HN_Wash')
    e.m.done()
    _service(Edge(world,'Dock pier',(25.06,93.61),(28.04,93.90),**meta),2,1)
    # Existing hotel tower fins begin at the western podium. End the new
    # screens below the tower base; the slots and plant deck stay untouched.
    west=[((-277.57,49.37),(-272.81,53.4)),((-273.44,55.33),(-268.08,57.95)),
          ((-268.3,58.72),(-263.42,60.86)),((-263.64,61.6),(-259.06,63.65)),
          ((-259.06,63.65),(-251.48,66.57)),((-251.48,66.57),(-239.41,70.31)),
          ((-239.41,70.31),(-228.66,72.67)),((-222.83,73.32),(-204.3,75.)),
          ((-203.02,74.06),(-199.17,72.98)),((-188.28,74.81),(-167.04,74.75))]
    for j,(a,b) in enumerate(west):
        _hotel(Edge(world,'Hotel return %02d'%j,a,b,**meta),j)
    e=Edge(world,'West terrace plant room',(-167.15,76.74),(-107.8,76.37),**meta)
    e.sheet(.003,e.w-.003,.33,27.09,37.41,'HN_Baffle')
    for x in range(29):
        d=(x+.5)*e.w/29
        e.m.box((d,.362,32.25),(.159,.81,10.45),'HN_Gneiss')
        e.m.box((d,.797,32.25),(.129,.084,10.45),'HN_Silver')
    for q in range(28):
        e.band(27.17+q*.371,.169,.197,.674,'HN_Pelmet')
    e.m.done()
    _roof(world,meta)


DECK=9.88
BERTH=15.16
GROUND=3.938
HALF=1.865
PLAZA_S=89.536
PLAZA_N=92.628


def _unit(a,b):
    d=hypot(b[0]-a[0],b[1]-a[1])
    return (b[0]-a[0])/d,(b[1]-a[1])/d


def _span(world,pts,short=False):
    """Continuous variable-grade slab. Shared mitres keep underside and rail
    shoes closed through the two bends even when separate tiles are culled."""
    direct=[_unit(a,b) for a,b in zip(pts,pts[1:])]
    lengths=[hypot(v[0]-w[0],v[1]-w[1]) for v,w in zip(pts,pts[1:])]
    run=[0.]
    for d in lengths:
        run.append(run[-1]+d)
    L=run[-1]
    d0=(0.,1.)
    end=d0 if short else _unit(pts[-1],(-192.233835,199.074761))
    offsets=[]
    for a,b in zip([d0]+direct,direct+[end]):
        n=1.+a[0]*b[0]+a[1]*b[1]
        offsets.append((-(a[1]+b[1])/n,(a[0]+b[0])/n))
    # Both rectangular plaza seams are perpendicular to +v.
    offsets[0]=(-1.,0.)
    if short:
        offsets[-1]=(-1.,0.)
    else:
        offsets[-1]=(-end[1],end[0])
    def elevation(s):
        if short:
            return DECK
        # Two 5-m parabolic transitions and a constant grade in between.
        length=5.
        d=s-length*.5
        if s<length:
            d=.5*s*s/length
        elif s>L-length:
            d=L-length-.5*(L-s)**2/length
        return DECK+(BERTH-DECK)*d/(L-length)
    def p(s,t=0.,z=0.):
        s=max(0.,min(L,s))
        j=0
        while j<len(lengths)-1 and s>run[j+1]:
            j+=1
        f=(s-run[j])/lengths[j]
        xy=[pts[j][k]*(1.-f)+pts[j+1][k]*f+
            (offsets[j][k]*(1.-f)+offsets[j+1][k]*f)*t for k in (0,1)]
        return xy[0],xy[1],elevation(s)+z
    # Plan positions selected against carriageway polygons. Piers in the central
    # reservations carry a shared twin-girder crosshead on two bearing pads.
    supports=[5.75] if short else [10.28,29.24,54.24,74.24,103.44,116.36]
    for i,s in enumerate(supports):
        x,y,z=p(s)
        m=_mesh(world,('Apron' if short else 'Harbour span')+' · bearing %02d'%i,
                centreline=32511520,grade='inferred')
        r=.478 if short else .521
        m.pipe((x,y,3.823),(x,y,z-1.656),r,'HN_Gneiss',12,r*.916)
        m.pipe((x,y,3.904),(x,y,4.418),r+.12,'HN_Pearl',12,r+.068)
        m.pipe((x,y,z-1.71),(x,y,z-1.183),r*.914,'HN_Gneiss',12,r*1.45)
        m.bar(p(s,-1.616,-1.056),p(s,1.616,-1.056),1.075,.341,'HN_Pearl')
        for side in (-1,1):
            a=side*1.09
            m.bar(p(s,-.224+a,-.826),p(s,.224+a,-.826),.545,.143,'Rubber')
            m.bar(p(s,.18*side,-1.773),p(s,a,-1.209),.65,.305,'HN_Gneiss')
        m.done()
    for j,length in enumerate(lengths):
        n=max(1,round(length/3.818))
        for start in range(0,n,8):
            m=_mesh(world,('Mall link' if short else 'Pier connection')+' · %02d.%02d'%(j,start),
                    centreline=32511520,grade='inferred')
            for i in range(start,min(n,start+8)):
                a=run[j]+length*i/n
                b=run[j]+length*(i+1)/n
                c=(a+b)/2
                def strip(t0,z0,t1,z1,k):
                    m.quad(p(a,t0,z0),p(b,t0,z0),p(b,t1,z1),p(a,t1,z1),k)
                def rib(x,z,k,w=.078,h=.073):
                    m.bar(p(a,x,z),p(b,x,z),w,h,k)
                strip(-HALF,0,HALF,0,'HN_Deck')
                strip(HALF,-.537,-HALF,-.537,'HN_Pearl')
                for side in (-1,1):
                    # Deep concrete fascia with aluminium skirt and separate drain.
                    edge=side*HALF
                    strip(edge,0,edge,-.537,'HN_Gneiss')
                    rib(side*1.09,-.629,'HN_Gneiss',.38,.261)
                    rib(edge,-.371,'HN_Pewter',.105,.166)
                    rib(edge,-.216,'HN_Silver',.14,.111)
                    rib(side*1.625,.082,'HN_Pearl',.376,.207)
                    rib(side*1.701,.681,'HN_Frit',.032,1.013)
                    for z in (.214,.743,1.172):
                        rib(side*1.709,z,'HN_Silver' if z>1 else 'HN_Pelmet',.099,.077)
                    m.bar(p(c,side*1.724,.102),p(c,side*1.724,1.184),.072,.073,'HN_Pewter')
                    # Inverted vee ceiling with free-standing light trays.
                    rib(side*.923,3.099,'HN_Pewter',.215,.109)
                    m.bar(p(a+.195,side*.923,3.038),p(b-.195,side*.923,3.038),.113,.035,
                          'HN_Wash' if (i+j)%3 else 'LightCool')
                    rib(side*2.07,3.055,'HN_Emerald',.159,.263)
                    rib(side*2.155,3.184,'HN_Silver',.067,.099)
                    for h in (0.,.312,.57,.90,1.29,1.66):
                        rib(h*side if h else side*.108,3.388-h*.132,'HN_Pelmet',.059,.083)
                    if i==0 or i%2==0:
                        m.pipe(p(a,side*1.66,.165),p(a,side*1.66,3.178),.088,'HN_Emerald',9)
                        m.bar(p(a,side*1.66,2.171),p(a,side*.668,3.222),.127,.126,'HN_Pewter')
                    m.bar(p(a,side*1.999,3.093),p(a,0,3.339),.141,.149,'HN_Silver')
                strip(-2.132,3.15,0.,3.43,'Sail')
                strip(0.,3.43,2.132,3.15,'Sail')
                strip(2.092,3.092,0.,3.354,'Clad')
                strip(0.,3.354,-2.092,3.092,'Clad')
                m.bar(p(a,-1.48,.004),p(a,1.48,.004),.028,.006,'HN_Gneiss')
                for k in range(3):
                    rib((k-1)*.102,.007,'Sand',.043,.011)
                if i==0 or i%4==1:
                    m.bar(p(a,-1.564,-.648),p(a,1.564,-.648),.216,.199,'HN_Pewter')
            m.done()


def _stairs(world,way):
    """True treads, three flights and two rests to the ground footpath."""
    a,b=way[0],way[-1]
    L=hypot(b[0]-a[0],b[1]-a[1])
    m=_mesh(world,'Finance Street · steps',a,atan2(b[1]-a[1],b[0]-a[0]),
            centreline=816482297,section='inferred')
    h=(DECK-GROUND)/36.
    run=.296
    ground=.36
    rest=(L-36*run-ground-.202)*.5
    def slope(x0,z0,x1,z1):
        m.bar((x0,0,z0-.283),(x1,0,z1-.283),2.513,.273,'HN_Gneiss')
        for sign in (-1,1):
            y=1.213*sign
            for dz,width,height,k in ((-.07,.17,.342,'HN_Pearl'),(.53,.077,.063,'Steel'),
                                      (.976,.085,.082,'HN_Silver')):
                m.bar((x0,y,z0+dz),(x1,y,z1+dz),width,height,k)
            m.quad((x0,y,z0+.092),(x1,y,z1+.092),(x1,y,z1+.939),(x0,y,z0+.939),'HN_Frit')
            for t in range(max(1,round((x1-x0)/1.2))):
                f=t/max(1,round((x1-x0)/1.2))
                x,z=x0*(1.-f)+x1*f,z0*(1.-f)+z1*f
                m.pipe((x,y,z),(x,y,z+.98),.037,'HN_Pewter',7)
    x=.202
    z=DECK
    m.box((.03,0,z-.179),(.353,2.549,.351),'HN_Deck')
    for i in range(3):
        xa,za=x,z
        for q in range(12):
            z-=h
            m.box((x+run*.5,0,z-.124),(run+.003,2.473,.249),'HN_Gneiss')
            m.box((x+.044,0,z+.006),(.061,2.229,.014),'Sand' if q else 'BusYellow')
            x+=run
        slope(xa,za,x,z)
        if i<2:
            m.box((x+.5*rest,0,z-.117),(rest+.004,2.51,.236),'HN_Deck')
            m.box((x+.5*rest,0,(z+3.72)/2),(.426,1.62,z-3.94),'HN_Gneiss')
            slope(x,z,x+rest,z)
            x+=rest
    assert abs(z-GROUND)<1.e-6 and abs(x+ground-L)<1.e-5
    m.done()


def _landing(world,ways):
    x,y=ways[816482296][1]
    x0=ways[816482296][0][0]
    x1=-115.48
    y0,y1=PLAZA_S,PLAZA_N
    u=(x0+x1)*.5
    v=(y0+y1)*.5
    m=_mesh(world,'Lift lobby and stairs head',centreline=816482296,section='inferred')
    m.box((u,v,DECK-.264),(x1-x0,y1-y0,.528),'HN_Gneiss')
    m.box((u,v,DECK+.003),(x1-x0-.023,y1-y0-.022,.006),'HN_Deck')
    m.box((u,v,13.032),(x1-x0+.712,y1-y0+.351,.198),'HN_Pewter')
    m.box((u,v,13.171),(x1-x0+.812,y1-y0+.611,.107),'Sail')
    m.box((u,v,12.91),(x1-x0-.234,.245,.064),'LightCool')
    for a in (x0+.144,x+2.027,x1-.193):
        for b in (y0+.145,y1-.145):
            m.pipe((a,b,DECK-.051),(a,b,13.058),.087,'HN_Emerald',9)
    def railing(a,b):
        for h,width,k in ((.076,.167,'HN_Gneiss'),(.194,.078,'HN_Pewter'),(1.14,.081,'HN_Silver')):
            m.bar((*a,DECK+h),(*b,DECK+h),width,width,k)
        m.quad((*a,DECK+.202),(*b,DECK+.202),(*b,DECK+1.121),(*a,DECK+1.121),'HN_Frit')
    railing((x+1.926,y1-.136),(x1-.123,y1-.136))
    railing((x1-.123,y1-.136),(x1-.123,y0))
    railing((x+1.926,y0+.142),(-119.038,y0+.142))
    # A surveyed 3.0 x 2.6 m rectangle already provides the shaft body at
    # z=7.3..18.0. Only the missing undercroft, sill and outer jambs are added.
    m.box((-117.486,88.922,DECK-.256),(3.069,1.238,.507),'HN_Gneiss')
    m.box((-117.486,88.90,13.046),(3.247,1.177,.191),'Sail')
    m.done()
    edge=Edge(world,'Lift wall 3431016375',(-119.10,88.10),(-116.10,88.40),
              csuid='3431016375T20050430',section='inferred')
    m=edge.m
    m.box((1.512,-1.296,5.577),(2.981,2.589,3.457),'HN_Gneiss')
    for a,b in [(3.913,DECK-.538),(DECK,17.964)]:
        for x in (.064,.427,2.62,2.973):
            m.box((x,.133,(a+b)/2),(.091,.219,b-a),'HN_Silver')
        edge.sheet(.117,2.931,.109,a,b,'HN_Patina')
        for k in (-1,1):
            m.box((1.516+k*.398,.212,a+1.18),(.781,.094,2.335),'HN_Pewter')
            m.box((1.516+k*.398,.264,a+1.391),(.621,.028,1.246),'HN_Sea')
        m.box((1.516,.263,a+2.423),(1.836,.19,.159),'HN_Silver')
        m.box((1.516,.365,a+2.417),(.402,.04,.097),'HN_Wash')
        for q in range(3):
            m.box((1.51,.211,a+2.776+q*.819),(2.898,.107,.065),'HN_Silver')
    m.done()


def _drive(world,meta):
    # Keep open the real recessed hotel taxi forecourt and the two car entrances.
    # Ground faces are art infill beneath recorded lower arrises, not a new plot.
    edges=[((-277.51,49.32),(-272.79,53.42)),((-273.47,55.31),(-268.08,57.95)),
           ((-268.3,58.72),(-263.42,60.86)),((-263.64,61.60),(-258.96,63.43)),
           ((-257.2,64.11),(-252.98,65.73)),((-250.1,62.12),(-245.7,63.49)),
           ((-245.29,68.14),(-241.,69.48)),((-239.32,69.92),(-234.86,70.87)),
           ((-232.98,70.81),(-228.5,71.77)),((-224.29,73.15),(-219.25,73.97)),
           ((-219.25,73.97),(-214.18,74.47)),((-208.89,74.84),(-203.04,75.12)),
           ((-195.67,75.49),(-190.21,75.78)),((-190.21,75.78),(-180.79,76.26)),
           ((-180.18,57.36),(-167.75,57.45)),((-167.13,77.27),(-162.45,77.69)),
           ((-163.15,71.54),(-156.01,72.19))]
    for j,(a,b) in enumerate(edges):
        e=Edge(world,'Hotel undercroft %02d'%j,a,b,**meta)
        _service(e,j+1,max(2,round(e.w/2.884)),j in (5,13,14))
    # Deep soffit and colonnade at 1350403467 / 1350403470's common node.
    # Supports are outside the taper to the service loop.
    m=_mesh(world,'Hotel drive soffit and bearing shoes',**meta)
    for x in (-180.312,-167.42):
        for y in (61.02,68.08,75.157):
            m.pipe((x,y,3.86),(x,y,10.737),.544,'HN_Pearl',14,.452)
            m.pipe((x,y,10.675),(x,y,11.307),.447,'HN_Pearl',14,1.023)
            m.pipe((x,y,3.919),(x,y,4.634),.581,'HN_Gneiss',14)
            for z in (4.626,10.565):
                m.pipe((x,y,z),(x,y,z+.071),.593 if z<5 else .491,'HN_Oyster',14)
    for i in range(23):
        x=-181.07+.648*i
        m.box((x,67.324,11.345),(.633,19.425,.147),'HN_Lining')
        if i%4==1:
            for y in (61.73,67.43,73.13):
                m.box((x,y,11.245),(.179,4.216,.073),'HN_Oyster')
                m.box((x,y,11.211),(.082,4.104,.037),'HN_Wash')
    for z,y,d,h,k in [(11.614,77.01,.619,.677,'HN_Gneiss'),
                      (12.083,76.91,.918,.333,'HN_Pearl'),
                      (12.384,76.84,1.232,.19,'HN_Silver')]:
        m.box((-173.952,y,z),(14.912,d,h),k)
    m.done()


def _entrance(world,ways):
    """Recess and visor at the junction of the two OSM levels. No replacement
    of the neighbouring measured storage bays or of the southern lobby."""
    start=ways[32511520][-1]
    x,y=start
    m=_mesh(world,'Podium bridge threshold',centreline=364280155,section='inferred')
    for d in (-1,1):
        u=x+d*2.263
        m.box((u,81.733,8.079),(.491,.693,8.404),'HN_Pearl')
        m.box((u,82.081,7.281),(.518,.096,.202),'HN_Oyster')
        m.box((x+d*1.564,81.831,11.169),(.106,.298,2.692),'HN_Silver')
        # Bridge access is a through route. Stack both glass panels
        # into the jamb on their own tracks, clear of the walking line.
        for leaf in (0,1):
            u0=x+d*(1.602-.094*leaf)
            v0=81.662-.092*leaf
            m.box((u0,v0,11.074),(.782,.027,2.345),'HN_Frit')
            for sign in (-1.,1.):
                m.box((u0+sign*.387,v0,11.074),(.034,.066,2.373),'HN_Pewter')
            for h in (9.935,12.211):
                m.box((u0,v0,h),(.786,.065,.082),'HN_Silver')
            for h in (10.918,10.992):
                m.box((u0,v0-.017,h),(.743,.009,.023),'HN_Pearl')
        m.box((x+d*1.197,81.487,11.017),(.037,.046,.619),'HN_Oyster')
        for z in (10.761,11.28):
            m.pipe((x+d*1.197,81.472,z),(x+d*1.197,81.583,z),.014,'HN_Silver',8)
        m.bar((u,82.,14.283),(u,84.42,13.448),.079,.061,'HN_Pewter')
        m.box((u,83.19,13.411),(.119,3.21,.147),'HN_Pelmet')
    for yy in (81.569,81.661):
        m.box((x,yy,12.306),(3.976,.073,.097),'HN_Baffle')
        m.box((x,yy,9.884),(3.979,.036,.009),'HN_Pewter')
    m.box((x,81.798,12.397),(3.991,.593,.223),'HN_Silver')
    m.box((x,82.134,12.387),(2.899,.082,.056),'HN_Wash')
    m.box((x,83.185,13.474),(5.195,3.35,.075),'HN_Frit')
    m.box((x,84.899,13.442),(5.17,.145,.158),'HN_Pewter')
    m.done()


def _connection(world):
    ids=set(REPLACED).union((364280155,907228280))
    ways={r['id']:[ml(*p[:2]) for p in r['p']] for r in read('routes') if r['id'] in ids}
    if set(ways)!=ids:
        raise ValueError('Finance Street bridge requires the five source ways')
    # A changed source should fail explicitly rather than leave a floating end.
    def same(a,b):
        return hypot(a[0]-b[0],a[1]-b[1])<.03
    stem=ways[32511520]
    arm=ways[816482296]
    assert same(stem[-1],ways[364280155][-1]) and same(stem[0],ways[907228280][-1])
    assert same(stem[-2],arm[1]) and same(arm[0],ways[816482297][0])
    x,y=arm[1]
    _span(world,[stem[-1],(x,PLAZA_S)],True)
    _span(world,[(x,PLAZA_N),*reversed(stem[:-2])])
    _landing(world,ways)
    _stairs(world,ways[816482297])
    _entrance(world,ways)


def detail_ifc(details,b,meta):
    """Call once per building in buildings.build_all after detail_city."""
    if not b['id'].startswith(FM):
        return
    start=details.nf
    _quay(details,meta)
    _drive(details,meta)
    _connection(details)
    print('FINANCE STREET',b['id'],details.nf-start,'additional triangles',flush=True)
