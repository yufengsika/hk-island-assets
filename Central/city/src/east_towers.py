"""Central east / The Henderson and Cheung Kong Center II.

Two office towers absent from the surveyed 11-SW-9C building listing.
This module takes the project's registered polygon g, mPD base and top
unchanged. The original CSDI podium and two additional structures at CKC II
remain separate. Call furnish_east(dest,b,g,cx,cy,meta) instead of stock().
If a new official tower survey appears, use the survey before this fallback.

Measured: Lands Department, HKSAR, building polygons and mPD endpoints
https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building
https://portal.csdi.gov.hk/csdi-webpage/dataset/landsd_rcd_1742809441342_98380
https://portal.csdi.gov.hk/csdi-webpage/doc/TNC
Public references for floor use and envelope construction, not textures
https://www.zha.com/projects/architecture/the-henderson
https://www.thehenderson.com.hk/architecture/
https://seele.com/project/the-henderson-hong-kong
https://www.eocengineers.com/projects/banquet-hall-the-henderson/
https://www.cibsejournal.com/case-studies/shaping-the-future-the-henderson-building/
https://www.ckc2.com/en/exquisite-architecture.html
https://www.ckc2.com/feature-highlights.html
https://commons.wikimedia.org/wiki/Category:The_Henderson
https://commons.wikimedia.org/wiki/Category:Cheung_Kong_Center_phase_TWO
Modelling assumptions: interpolated intermediate elevations, glass radius
between plan points, crown and garden geometry, details and finishes. The
architectural heights in press material use different conventions. The
registered mPD endpoints govern here. All meshes are original geometry.
"""
from math import sin,cos,atan2,hypot,pi,ceil,exp,sqrt
import shapely as S
from meshkit import table,parts,triang

H='3474915699'
CK='3479515799'
IDS=frozenset((H,CK))
THETA=-16*pi/180.
CT,ST=cos(THETA),sin(THETA)
table([
 ('ET petal','608298',.169,.361,0,1,'curtain',.481),
 ('ET warm','748e9a',.172,.355,0,1,'curtain',.454),
 ('ET shaft','465e71',.184,.358,0,1,'curtain',.426),
 ('ET cap','7c9aa7',.152,.335,0,1,'curtain',.491),
 ('ET seal','20333c',.421,.197),
 ('ET split','385060',.197,.413,0,1,'curtain',.337),
 ('ET marine','405e75',.169,.383,0,1,'curtain',.485),
 ('ET dusk','354e64',.164,.373,0,1,'curtain',.475),
 ('ET shade','243946',.253,.296,0,1,'curtain',.284),
 ('ET veil','8cafbf',.127,.14,0,.273,'glass',.532),
 ('ET double','7897a4',.149,.195,0,.442,'glass',.52),
 ('ET reveal','394349',.424,.316),
 ('ET alu','98a7ae',.292,.562),
 ('ET silver','c6ced0',.254,.635),
 ('ET nickel','abbfc3',.181,.675,0,1,'mirror',.42),
 ('ET pearl','dfded4',.291,.325),
 ('ET ivory','cfc9b6',.436,.104),
 ('ET eave','626d74',.288,.544),
 ('ET mullion','53606a',.307,.492),
 ('ET pan','7f8787',.619,.183),
 ('ET stone','bdb4a6',.471,.075,0,1,'stone'),
 ('ET deck','aea68f',.571,.079,0,1,'tiles',.09),
 ('ET shadow','252e32',.62,.171),
 ('ET teak','8f6844',.433,.12),
 ('ET gold','ba9461',.308,.49),
 ('ET light','ffe2aa',.278,.173,.53),
 ('ET mint','e2f1ed',.242,.172,.402),
 ('ET olive','657639',.669,.062,0,1,'leaf'),
 ('ET garden','386440',.676,.024,0,1,'leaf'),
 ('ET palm','2c5134',.729,.018,0,1,'leaf'),
 ('ET young','95a94a',.681,.032,0,1,'leaf')
])

def _limits(x):
    return min(max(float(x),0.),1.)
def _ease(x):
    u=_limits(x)
    return u*u*(3.-2.*u)
def _blend(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))
def _move(p,z):
    return p[0],p[1],z
def _angle_ring(n):
    return (i*2*pi/n for i in range(n))
def _fragments(a,b,spacing):
    n=max(1,round(hypot(a[0]-b[0],a[1]-b[1])/spacing))
    for j in range(n):
        yield _blend(a,b,j/n),_blend(a,b,(j+1)/n)
def _edges(r):
    return zip(r,r[1:]+r[:1])

class _Tower:
    def __init__(self,world,b,g,meta):
        self.world=world
        self.z0=float(b['b'])
        self.z1=float(b['h'])
        self.hs=b['id'][:10]==H
        self.attr={k:v for k,v in (meta or {}).items() if k not in
                   ('name','group','layer','angle','origin','off','nf','nv','o','pivot','tags','max','min')}
        self.attr.update(csuid=b['id'],model_bottom=self.z0,model_top=self.z1,
                         source_class='Registered footprint + architectural interpretation')
        self.x=float(g.centroid.x);self.y=float(g.centroid.y)
        p=max(parts(g),key=lambda t:t.area)
        ring=[self.local(x,y) for x,y in list(p.exterior.coords)[:-1]]
        if S.LinearRing(ring).is_ccw:ring.reverse()
        self.outline=ring
        self.label='The Henderson' if self.hs else 'CKC II'
        self.layer='31 美利道 / Curved petals' if self.hs else '32 夏慤道 / Harbour offices'
    def local(self,x,y):
        x-=self.x;y-=self.y
        return (x*CT+y*ST,y*CT-x*ST)
    def mesh(self,title):
        return self.world.mesh(self.label+' · '+title,self.layer,(self.x,self.y,0.),THETA,**self.attr)

def _cap(m,ring,z,tag,reverse=False):
    for p in parts(S.Polygon(ring).buffer(0)):
        v,f=triang(p)
        if v is not None and len(f):
            m.add([(x,y,z) for x,y in v],f[:,::-1] if reverse else f,tag)
def _join(m,lower,upper,k):
    # Rings clockwise in plan. Vertical tangent cross perimeter tangent
    # gives an outward normal. Share the very same sample at each corner.
    for (a,b),(c,d) in zip(_edges(lower),_edges(upper)):
        m.quad(a,c,d,b,k)
def _rim(m,r,w,h,tag):
    for a,b in _edges(r):
        if hypot(a[0]-b[0],a[1]-b[1])>.002:m.bar(a,b,w,h,tag)

class _Flower:
    """Plan is resampled at all original corner stations plus intermediate
    bays on long spans. The five plan cusps are retained at every storey.
    Variable return depths and non-planar reveals define the three waists.
    """
    def __init__(self,h):
        self.t=h
        self.z0=h.z0
        self.z1=h.z1
        self.pts=[a for p,q in _edges(h.outline) for a,b in _fragments(p,q,1.29)]
        # Three silvered lobes face west over Chater Garden, two to the east.
        self.station=[]
        for x,y in self.pts:
            side=_ease((x-3.)/14.)
            cusp=max(exp(-((x+.53)**2+(abs(y)-22.07)**2)/6.31),
                     exp(-((x+18.105)**2+(abs(y)-8.367)**2)/5.44),
                     exp(-((x-18.833)**2+(y-.383)**2)/8.53))
            theta=atan2(y,x)
            lift=abs(sin(2.45*theta+.44))**4
            self.station.append((side,cusp,lift,theta))
        self.Z=(h.z1-h.z0)/168.6
        self.z=lambda q:h.z0+(q-6.5)*self.Z
    def ring(self,q,offset=0.,ratio=1.,dz=0.):
        surface=[]
        for (x,y),(e,c,l,phi) in zip(self.pts,self.station):
            # Crown, weather lips and plantroom recesses stay entirely within
            # the measured envelope. The six principal columns stay vertical.
            p=exp(-((q-(28.6+2.*l))/4.72)**2)
            m=exp(-((q-(70.79+2.22*l-.9*c))/4.35)**2)
            g=exp(-((q-(105.84-1.3*c+1.67*l))/5.62)**2)
            neck=(1.-.26*e)*((1.49+1.16*c)*p+(1.31+1.21*c)*m+(1.78+1.25*c)*g)
            lower=5.02*(1.-_ease((q-13.84)/7.45))
            crown=1.69*_ease((q-157.4)/12.35)
            contraction=neck+lower+crown
            # A filleted vertical profile, varying along the principal bays.
            shift=.108+contraction+.093*(1.+sin(.15*q+phi*2.))
            k=ratio*(1.+(offset-shift)/hypot(x,y))
            surface.append((x*k,y*k,self.z(q)+dz))
        return surface

def _glaze(m,low,high,glass,bar='ET mullion',w=.041,depth=.071,shell=.05):
    for j,((a,b),(c,d)) in enumerate(zip(_edges(low),_edges(high))):
        tag=glass[j] if isinstance(glass,list) else glass
        m.quad(a,c,d,b,tag)
        if bar:
            r=hypot(a[0],a[1])
            v=(shell*a[0]/r,shell*a[1]/r,0.)
            m.bar(tuple(a[i]+v[i] for i in range(3)),tuple(c[i]+v[i] for i in range(3)),w,depth,bar)
def _band(m,k,q,a,b,tag,offset=0.,ratio=1.):
    _join(m,k.ring(q+a,offset,ratio),k.ring(q+b,offset,ratio),tag)

def _petals(t,k):
    # 25 office modules of 5 m and two technical breaks. Mid-height lighting
    # and interlayer shadows follow real facade returns, including the east core.
    for j,(q0,count) in enumerate(((29.1,8),(72.6,5),(106.6,12))):
        m=t.mesh(('Lower','Central','Upper')[j]+' office petals')
        for l in range(count):
            if l==6 and count>10:
                m.done()
                m=t.mesh('Upper office petals / crown')
            q=q0+l*5.
            _band(m,k,q,0.,.65,'ET split')
            _band(m,k,q,.65,.736,'ET alu',.011)
            _band(m,k,q,.736,.914,'ET shaft')
            _band(m,k,q,4.56,4.92,'ET shaft')
            _band(m,k,q,4.92,5.,'ET seal')
            for a,b in ((.914,2.766),(2.766,4.56)):
                low=k.ring(q+a);high=k.ring(q+b)
                for i,((p,u),(s,v)) in enumerate(zip(_edges(low),_edges(high))):
                    e,c,lift,angle=k.station[i]
                    tag=('ET shaft' if e>.92 and abs(p[1])<13.7 else
                         'ET warm' if sin(.19*p[1]+angle*2.+.253*q)>.862 else 'ET petal')
                    m.quad(p,s,v,u,tag)
            low=k.ring(q,.034);high=k.ring(q+5.,.034);mid=k.ring(q+2.5,.034)
            for i,(a,b) in enumerate(zip(low,high)):
                e,c,lift,phi=k.station[i]
                if c>.947:
                    m.bar(a,b,.138,.137,'ET nickel')
                    continue
                # Slim gasket and a compact cover plate, fitted to the curved
                # glass. Finer segmentation at the actual changes in curvature.
                if min(abs(q-29.),abs(q-69.),abs(q-73.),abs(q-98.),abs(q-107.))<8.:
                    m.bar(a,mid[i],.052,.076,'ET alu')
                    m.bar(mid[i],b,.052,.076,'ET alu')
                else:
                    m.bar(a,b,.052,.083,'ET alu')
            _band(m,k,q,4.82,4.882,'ET silver',.051)
        m.done()
    # Open intake between the two lower petal clusters.
    m=t.mesh('Recessed plantroom and folded ribbon')
    _cap(m,k.ring(69.1),k.z(69.1),'ET eave')
    _cap(m,k.ring(72.6),k.z(72.6),'ET shadow',True)
    _band(m,k,69.1,0.,3.5,'ET shadow',-.33)
    for j in range(9):
        q=69.289+j*.381
        _join(m,k.ring(q,-.214),k.ring(q+.176,.014),'ET eave')
        _band(m,k,q,.176,.215,'ET alu',.011)
    for q,sign in ((69.1,1),(72.6,-1)):
        r0=k.ring(q,.091);r1=k.ring(q+sign*.324,.116)
        _join(m,*( (r0,r1) if sign>0 else (r1,r0) ),'ET nickel')
    for a,b in zip(k.ring(69.1,.066)[::3],k.ring(72.6,.066)[::3]):
        m.bar(a,b,.075,.127,'ET silver')
    m.done()

def _planter(m,x,y,z,a,size=.82):
    # Independent pots and two overlapping bands of broad subtropical leaves.
    m.pipe((x,y,z),(x,y,z+.42*size),.39*size,'ET stone',10,.54*size)
    m.pipe((x,y,z+.42*size),(x,y,z+.452*size),.547*size,'ET shadow',10)
    for j in range(23):
        b=a+j*2.39996
        r=(.41+.398*abs(sin(5.*b)))*size
        h=(.58+1.24*abs(cos(2.29*b)))*size
        x0=x+.23*r*cos(b);y0=y+.23*r*sin(b)
        end=(x+r*cos(b),y+r*sin(b),z+h*.897+.364*size)
        mid=(x+.62*r*cos(b),y+.62*r*sin(b),z+h*.886+.453*size)
        base=(x0,y0,z+.408*size)
        tag=('ET palm','ET garden','ET olive','ET garden','ET young')[j%5]
        for sign in (-1,1):
            w=sign*(.099+.054*abs(sin(b*1.2)))*size
            out=(mid[0]-w*sin(b),mid[1]+w*cos(b),mid[2]-.119*size)
            if sign>0:m.quad(base,mid,end,out,tag)
            else:m.quad(base,out,end,mid,tag)

def _railing(m,base,top,frequency=2):
    _join(m,base,top,'ET veil')
    _rim(m,top,.058,.073,'ET silver')
    for a,b in zip(base[::frequency],top[::frequency]):m.bar(a,b,.041,.062,'ET alu')

def _sky(t,k):
    m=t.mesh('Garden 22 / eastern core, planters and observation edge')
    z=k.z(97.6)
    _cap(m,k.ring(97.6),z,'ET deck')
    _cap(m,k.ring(106.6),k.z(106.6),'ET ivory',True)
    _band(m,k,97.6,0.,.309,'ET nickel',.026)
    _band(m,k,106.6,-.326,0.,'ET pearl',.041)
    _railing(m,k.ring(97.6,-.21),k.ring(97.6,-.21,dz=1.335))
    # Open west terrace, east lift core, two concentric walking bands.
    _glaze(m,k.ring(97.6,ratio=.595),k.ring(106.6,ratio=.595),'ET shaft','ET silver')
    for o in (.699,.778):
        _rim(m,k.ring(97.6,ratio=o,dz=.012),.065,.02,'ET ivory')
    for x,y in ((-12.393,-9.51),(-12.393,9.51),(-1.76,-16.4),(-1.76,16.4),(12.77,-11.),(12.77,11.)):
        m.pipe((x,y,z),(x,y,k.z(106.6)),.512,'ET pearl',14,.443)
        m.pipe((x,y,z),(x,y,z+.383),.56,'ET nickel',14)
    for i,(x,y,h) in enumerate(k.ring(97.6,ratio=.877)[::6]):
        if abs(y)<5.62 and x>0:continue
        _planter(m,x,y,z,i*.31,.726+.29*abs(cos(2.66*i)))
    for i in range(-5,6):
        q=i*2.55
        m.box((-13.49,q,k.z(106.6)-.064),(.226,1.462,.12),'ET light')
    # The service core is located on the east. It backs the open terrace.
    m.box((11.91,0,z+(k.z(106.6)-z)/2),(7.29,14.25,k.z(106.6)-z),'ET shaft')
    for j in range(-6,7):
        m.box((15.591,j*1.127,z+4.43),(.121,.088,8.856),'ET alu')
    m.done()

def _cloud(t,k):
    m=t.mesh('Cloud 39 / curved skylight and glass fins')
    floor=k.z(166.6)
    _cap(m,k.ring(166.6),floor,'ET deck')
    _railing(m,k.ring(166.6,-.139),k.ring(166.6,-.139,dz=1.234),3)
    # Around 600 square metres, with 17 m primary members. Glass roof
    # panels are curved within each bay. There are 132 subdivisions as
    # documented by the cladding contractor. Their layout is interpreted.
    a,b=-15.871,1.129
    width=b-a;span=35.27
    def roof(u,v,dz=0.):
        x=a+width*u;y=span*(v-.5)
        # Crown elevation remains exactly at the registry maximum.
        sag=.848*(2*u-1)**2+.152*(2*v-1)**2
        return x,y,t.z1-sag+dz
    for i in range(6):
        for j in range(22):
            for d in (0,.5):
                u=(i+d)/6;w=(i+d+.5)/6
                m.quad(roof(u,j/22),roof(w,j/22),roof(w,(j+1)/22),roof(u,(j+1)/22),'ET double')
    for j in range(23):
        v=j/22
        for i in range(12):
            m.bar(roof(i/12,v,-.025),roof((i+1)/12,v,-.025),.042,.039,'ET alu')
            if j in (1,11,21):
                m.bar(roof(i/12,v,-.272),roof((i+1)/12,v,-.272),.235,.432,'ET pearl')
        if j in (1,11,21):
            for u in (.014,.986):
                x,y,h=roof(u,v,-.365)
                m.pipe((x,y,floor),(x,y,h),.149,'ET nickel',16)
    for i in range(7):
        u=i/6
        for j in range(22):
            v=j/22;w=(j+1)/22
            m.bar(roof(u,v,-.026),roof(u,w,-.026),.057,.044,'ET alu')
            if i in (0,6):
                m.bar(roof(u,v,-.127),roof(u,w,-.127),.21,.241,'ET nickel')
            else:
                m.bar(roof(u,v,-.23),roof(u,w,-.23),.065,.389,'ET double')
    # Low-iron, frameless vertical perimeter. Hairline seals only.
    sides=[((0.,0.),(0.,1.),18),((0.,1.),(1.,1.),9),((1.,1.),(1.,0.),18),((1.,0.),(0.,0.),9)]
    for start,end,n in sides:
        for i in range(n):
            u,v=_blend(start,end,i/n);w,r=_blend(start,end,(i+1)/n)
            x=roof(u,v);y=roof(w,r)
            m.quad(_move(x,floor),x,y,_move(y,floor),'ET veil')
            m.bar(_move(x,floor),x,.017,.021,'ET silver')
            m.bar(_move(x,floor+.073),_move(y,floor+.073),.132,.129,'ET nickel')
    for sign in (-1.,1.):
        m.bar((a+.08,17.63*sign,t.z1-1.092),(b-.08,17.63*sign,t.z1-1.092),.109,.087,'ET light')
    # The eastern core is behind the transparent room, with its curved
    # technical parapet and set-back rooftop screens below the glass crown.
    s=S.Polygon([p[:2] for p in k.ring(166.6,-.617)]).intersection(S.box(1.151,-23,21,23))
    for part in parts(s):
        row=list(part.exterior.coords)[:-1][::-1]
        z=t.z1-1.22
        m.extrude(part,floor,z-.563,'ET shaft','ET pan',False)
        for p,q in _edges(row):
            for u,v in _fragments(p,q,1.316):
                m.bar(_move(u,floor),_move(u,z),.086,.077,'ET silver')
        for j in range(11):
            _rim(m,[_move(p,z-j*.218) for p in row],.145,.091,'ET eave' if j else 'ET nickel')
    for x in (5.82,11.884):
        for y in (-11.21,-3.74,3.74,11.21):
            m.box((x,y,t.z1-1.514),(4.727,5.318,.469),'ET alu')
            m.pipe((x,y,t.z1-1.28),(x,y,t.z1-1.09),1.827,'ET shadow',18)
            m.ring((x,y,t.z1-1.09),(0,0,1),1.709,.065,'ET alu',18,5)
            for r in _angle_ring(10):
                m.bar((x,y,t.z1-1.093),(x+1.661*cos(r),y+1.661*sin(r),t.z1-1.093),.13,.065,'ET mullion')
    m.done()

def _lower(t,k):
    m=t.mesh('Public court / six mega-columns and double-height entry')
    z=t.z0
    # Low lobby and the open public arcade are independent of the upper
    # envelope. The east service core frees most of the west forecourt.
    m.box((7.88,.0,z+5.446),(8.137,20.944,10.892),'ET ivory')
    six=((-10.69,-10.036),(-10.69,10.036),(-1.453,-15.142),(-1.453,15.142),(12.435,-11.086),(12.435,11.086))
    for i,(x,y) in enumerate(six):
        a,b=(x,y,z),(x*1.074,y*1.044,k.z(18.127))
        m.pipe((x,y,z+.127),b,.78,'ET pearl',24,1.028)
        for q in (.089,.223,.409,.612,.794,.937):
            ring=_blend(a,b,q)
            m.ring(ring,(b[0]-x,b[1]-y,b[2]-z),.779+.248*q,.018,'ET alu',24,5)
        m.pipe(a,(x,y,z+.316),.858,'ET nickel',24)
        m.pipe(_blend(a,b,.843),b,1.012,'ET pearl',24,1.593)
    # Lobby facade is convex and recessed, with a clear double portal
    # towards the park. The rail sits at both sides of the actual opening.
    def arrival(h):
        r=[]
        for i in range(68):
            phi=-i*pi/34.
            x=2.78+(9.52+.18*sin(h*.389))*cos(phi)
            y=12.507*sin(phi)
            if x<0 and abs(y)<2.34:x=-6.39
            r.append((x,y,z+h))
        return r
    r0,r1,r2=arrival(0),arrival(4.78),arrival(11.)
    for i,((a,b),(c,d),(e,f)) in enumerate(zip(_edges(r0),_edges(r1),_edges(r2))):
        if not (a[0]<-6.1 and max(abs(a[1]),abs(b[1]))<2.38):
            m.quad(a,c,d,b,'ET veil')
            m.bar(_move(a,z+.003),c,.056,.076,'ET nickel')
            m.bar(_move(a,z+.104),_move(b,z+.104),.081,.208,'ET alu')
        m.quad(c,e,f,d,'ET double')
        m.bar(c,e,.071,.086,'ET nickel')
        m.bar(c,d,.115,.133,'ET alu')
    _cap(m,r0,z+.019,'ET stone')
    for sign in (-1.,1.):
        m.box((-6.421,sign*2.306,z+2.404),(.307,.124,4.808),'ET nickel')
        m.box((-6.51,sign*3.38,z+1.612),(.041,2.036,3.225),'ET veil')
        m.box((-6.562,sign*2.491,z+1.622),(.055,.049,3.244),'ET silver')
        m.box((-6.625,sign*2.491,z+1.406),(.07,.07,.813),'ET nickel')
    m.box((-6.622,0,z+3.334),(.439,4.727,.172),'ET nickel')
    m.box((-6.64,0,z+3.224),(.17,4.548,.046),'ET light')
    m.box((-6.435,0,z+4.073),(.043,4.539,1.30),'ET double')
    m.box((-3.07,5.9,z+1.2),(.829,4.562,2.4),'ET stone')
    for i in range(17):
        m.box((3.731,-9.722+i*1.208,z+5.449),(.221,.142,10.893),'ET gold')
    for i,(x,y) in enumerate(((-9.,14.),(-10.7,14.3),(-11.23,-13.61),(-9.4,-14.16),(4.,-15.39),(6.2,15.46))):
        _planter(m,x,y,z,.423*i,1.137)
    m.done()

    m=t.mesh('Sculpted lobby / elliptical soffit and rising glass')
    # Continuous double-curved lower surface from court ceiling to office
    # ribbon. Shallow stepped reflections are the edges of the real geometry.
    levels=(17.5,17.78,18.37,19.4,20.86,22.74,24.64,26.34,27.76,28.68,29.1)
    def contour(q,plus=0.):
        r=k.ring(q,plus)
        out=[]
        for (x,y,h),(e,c,l,phi) in zip(r,k.station):
            k0=(q-17.5)/(29.1-17.5)
            out.append((x,y,h+.653*sin(pi*k0)*(1.-2.*c)))
        return out
    _cap(m,contour(17.5),k.z(17.5),'ET pearl',True)
    for q,w in zip(levels,levels[1:]):
        l=contour(q);u=contour(w)
        tag='ET nickel' if q<18.3 or q>28.4 else 'ET double'
        _join(m,l,u,tag)
        if tag=='ET double':
            for a,b in zip(contour(q,.048),contour(w,.048)):
                m.bar(a,b,.056,.097,'ET silver')
    for q in (18.37,22.74,28.68):
        _rim(m,contour(q,.063),.158,.094,'ET nickel')
    for j in range(3):
        r=k.ring(17.5,ratio=.775+.063*j,dz=-.063)
        _rim(m,r,.089,.058,'ET light' if j==0 else 'ET alu')
    _cap(m,k.ring(29.1),k.z(29.1),'ET ivory',True)
    for x,y in six:
        m.pipe((x*1.074,y*1.044,k.z(17.5)),(x*1.141,y*1.10,k.z(29.1)),1.03,'ET pearl',16,.78)
    _glaze(m,k.ring(17.5,ratio=.611),k.ring(29.1,ratio=.611),'ET shaft',None)
    for x in (-8.2,-5.4,-2.6,.2,3.,5.8,8.6):
        m.box((x,.0,k.z(28.94)),(.142,27.9,.108),'ET light')
    m.done()

def _offset(row,d):
    """Parallel edge pullback, intersecting adjacent lines at each corner."""
    q=[]
    for i,(a,b) in enumerate(_edges(row)):
        c=row[i-1]
        u,v=a[0]-c[0],a[1]-c[1];w,r=b[0]-a[0],b[1]-a[1]
        L=hypot(u,v);R=hypot(w,r)
        u,v,w,r=u/L,v/L,w/R,r/R
        denom=max(.34,1.+u*w+v*r)
        q.append((a[0]+d*(v+r)/denom,a[1]-d*(u+w)/denom))
    return q

def _ck_offices(t,plan,z0,z1,count,title):
    m=t.mesh(title)
    # A single six-metre collinear survey segment is retained at the
    # southwest corner. No generic box across the chamfered floorplate.
    for edge,(A,B) in enumerate(_edges(plan)):
        du,dv=B[0]-A[0],B[1]-A[1]
        span=hypot(du,dv)
        if span<.21:continue
        u,v=du/span,dv/span
        def pt(s,z,d=0.):return (A[0]+u*s-v*d,A[1]+v*s+u*d,z)
        def horiz(a,b,z,d,w,h,tag):
            m.bar(pt(a,z,d),pt(b,z,d),w,h,tag)
        def panel(a,b,l,h,tag,d=0.):
            m.quad(pt(a,l,d),pt(a,h,d),pt(b,h,d),pt(b,l,d),tag)
        n=max(1,round(span/1.496))
        pitch=span/n
        corner=span<2.7
        for i in range(n+1):
            s=i*pitch
            if i==n:continue
            # Continuous extrusion from storey to storey. The high-polish
            # cap is narrower than the shadow gasket behind it.
            core=i%5==0
            m.bar(pt(s,z0,.044),pt(s,z1,.044),.128,.128,'ET reveal')
            m.bar(pt(s,z0,.121),pt(s,z1,.121),.074 if core else .051,.077,
                  'ET silver' if core or i==0 else 'ET alu')
        for j in range(count):
            a=z0+(z1-z0)*j/count;b=z0+(z1-z0)*(j+1)/count
            ds=min(1.18,(b-a)*.265)
            panel(0,span,a,a+.214,'ET shade')
            panel(0,span,a+.214,b-ds,'ET marine' if not corner else 'ET warm')
            panel(0,span,b-ds,b-.274,'ET dusk')
            panel(0,span,b-.274,b,'ET split')
            horiz(0,span,a+.17,.059,.181,.056,'ET mullion')
            horiz(0,span,b-ds,.043,.11,.081,'ET alu')
            horiz(0,span,b-.166,.072,.184,.192,'ET eave')
            horiz(0,span,b-.256,.17,.039,.055,'ET silver')
            if b-a>5.15:horiz(0,span,a+3.329,.03,.109,.052,'ET alu')
            # A small number of contiguous tenant blind banks. Avoid
            # stochastic per-window tinting or checkerboard lighting.
            for i in range(0,n,5):
                if n<3:continue
                ref=.53*sin(.72*j+1.211*edge+.334*i)+.32*cos(.54*i-.412*j)
                if ref<.423:continue
                l=i*pitch+.077;r=min(n,i+5)*pitch-.077
                panel(l,r,b-ds-.224-1.387*ref,b-ds-.041,'ET shaft',.013)
                horiz(l,r,b-ds-.265-1.387*ref,.018,.026,.038,'ET split')
        # Narrow inset corner joints rather than heavy corner pillars.
        if corner:
            m.bar(pt(span*.5,z0,.049),pt(span*.5,z1,.049),.056,.08,'ET alu')
    m.done()

def _ck_lobby(t,plan,z0,z1,sky):
    m=t.mesh('26F / recessed sky garden and promenade' if sky else '6F / harbour lift hall')
    def path(d,z):return [_move(p,z) for p in _offset(plan,d)]
    slab=path(0.,z0)
    _cap(m,slab,z0,'ET deck' if sky else 'ET stone')
    _cap(m,slab,z1,'ET ivory',True)
    _rim(m,path(.006,z0+.101),.139,.201,'ET silver')
    _rim(m,path(.008,z1-.137),.169,.264,'ET alu')
    # Full ocean-facing corner glazing at the lobby. At garden level the
    # continuous window enclosure is recessed behind the walking circuit.
    d=5.81 if sky else .23
    def enclosure(r,z):
        return [_move(a,z) for p,q in _edges(r) for a,b in _fragments(p,q,1.551)]
    inner=([(x,y) for x,y in ((-20.13,-8.4),(-20.13,8.4),(20.13,8.4),(20.13,-8.4))] if sky else _offset(plan,d))
    _glaze(m,enclosure(inner,z0),enclosure(inner,z1),'ET double' if sky else 'ET veil','ET nickel',.056,.094)
    _rim(m,[_move(p,z0+(z1-z0)*.694) for p in inner],.078,.052,'ET alu')
    # Deep arrival hall, visible columns and six independent lift recesses.
    height=z1-z0
    m.box((0,-1.476,z0+.5*height),(34.15,10.277,height),'ET ivory')
    for i in range(6):
        x=-12.61+5.04*i
        m.box((x,3.732,z0+1.761),(2.83,.19,3.522),'ET reveal')
        for s in (-1.,1.):
            m.box((x+s*.597,3.842,z0+1.665),(1.173,.074,3.327),'ET alu')
        m.box((x,3.866,z0+3.382),(1.317,.083,.058),'ET light')
    for s in (-1.,1.):
        for i in range(-2,3):
            x,y=i*11.388,s*10.738
            m.pipe((x,y,z0),(x,y,z1),.596 if sky else .671,'ET pearl',16)
            m.pipe((x,y,z0),(x,y,z0+.24),.694,'ET nickel',16)
            m.pipe((x,y,z1-.132),(x,y,z1),.762,'ET alu',16)
        m.box((s*22.884,.015,z0+.5*height),(1.132,1.144,height),'ET pearl')
        for i in range(11):
            y=-10.+i*2.
            m.box((s*20.996,y,z1-.069),(5.94,.117,.119),'ET light')
    for y in (-11.794,-8.316,7.762,12.577):
        m.box((0,y,z1-.089),(39.43,.166,.131),'ET light')
    if sky:
        outer=_offset(plan,.223);chain=[a for p,q in _edges(outer) for a,b in _fragments(p,q,1.42)]
        _railing(m,[_move(p,z0+.014) for p in chain],[_move(p,z0+1.274) for p in chain])
        # Radiused jogging line with no mitres on the 1.8 m corner bevels.
        for i,dst in enumerate((.0,1.013,1.102)):
            track=S.box(-19.88,-7.433,19.88,7.433).buffer(4.793+dst,quad_segs=10)
            q=list(track.exterior.coords)[:-1]
            _rim(m,[_move(p,z0+.018) for p in q],.057,.024,'ET ivory' if i!=1 else 'ET gold')
        for s in (-1.,1.):
            for i in (-4,-3,-1,0,1,3,4):
                _planter(m,4.338*i,s*9.42,z0,i*.43+s,.917+.149*cos(i*1.883))
            for i in (-1,1):
                x=i*7.94;y=s*10.345
                m.box((x,y,z0+.228),(3.65,.704,.456),'ET stone')
                for j in range(-2,3):m.box((x,y+j*.138,z0+.489),(3.802,.119,.068),'ET teak')
    m.done()

def _ck_roof(t,plan,low):
    m=t.mesh('Cooling terrace / screened crown')
    h=t.z1
    def ring(d,z):return [_move(p,z) for p in _offset(plan,d)]
    _cap(m,plan,low,'ET pan')
    _join(m,ring(.209,low),ring(.209,h-.229),'ET shade')
    for i in range(27):
        b=low+.213+(h-low-.563)*i/26.
        _join(m,ring(.116,b-.078),ring(.036,b+.082),'ET mullion')
        _rim(m,ring(.022,b+.075),.055,.047,'ET alu')
    for A,B in _edges(plan):
        for a,b in _fragments(A,B,1.498):
            m.bar(_move(a,low),_move(a,h-.064),.11,.129,'ET silver')
    _rim(m,ring(.036,h-.091),.331,.182,'ET silver')
    _rim(m,ring(.039,h-.442),.24,.14,'ET eave')
    # Twin banks of heat rejection plant and a stepped lift overrun.
    m.box((0,-1.143,low+2.626),(10.416,19.14,5.252),'ET alu')
    m.box((0,-1.143,low+5.317),(10.721,19.409,.186),'ET silver')
    for s in (-1.,1.):
        for y in (-8.004,0.,8.004):
            for x in (10.687,19.861):
                cx=s*x
                m.box((cx,y,low+1.787),(7.85,6.86,3.574),'ET alu')
                for i in range(7):
                    m.box((cx,y-3.457,low+.486+i*.434),(7.436,.081,.226),'ET reveal')
                m.pipe((cx,y,low+3.572),(cx,y,low+4.248),2.815,'ET eave',22)
                m.pipe((cx,y,low+4.249),(cx,y,low+4.263),2.599,'ET shadow',22)
                m.ring((cx,y,low+4.279),(0,0,1),2.631,.078,'ET alu',22,5)
                for a in _angle_ring(8):
                    end=(cx+2.535*cos(a),y+2.535*sin(a),low+4.285)
                    m.bar((cx,y,low+4.285),end,.201,.04,'ET eave')
                m.pipe((cx,y,low+4.276),(cx,y,low+4.55),.536,'ET alu',12)
        for i in (-1,1):
            x=15.327*s
            m.pipe((x,-11.326,low+1.08+i*.286),(x,11.326,low+1.08+i*.286),.172,'ET silver',8)
    m.done()

def _ckc(t):
    # The surveyed podium B347941579502063C1 includes the whole tower
    # footprint. Its upper deck is 20.924 mPD. Its 21.539 upstand is on
    # the southern return. Do not add a second ground lobby through it.
    # B347661578001063C1 and B347681580601063C1 remain separate too.
    plan=t.outline
    deck=20.924
    hall=31.424
    garden=101.774
    office=109.454
    top=184.494
    plant=t.z1-10.0
    _ck_lobby(t,plan,deck,hall,False)
    _ck_offices(t,plan,hall,garden,15,'Office curtain / lower')
    _ck_lobby(t,plan,garden,office,True)
    _ck_offices(t,plan,office,top,16,'Office curtain / upper')
    _ck_offices(t,plan,top,plant,1,'45F / raised ceiling')
    _ck_roof(t,plan,plant)

def furnish_east(dest,b,g,cx,cy,meta):
    """Return added triangle count on match, otherwise zero. Project metres."""
    gid=str(b.get('id',''))[:10]
    if gid not in IDS or g.is_empty:return 0
    # Reject another register part, a distorted local frame, or a changed
    # height class. Remain in the project coordinate system throughout.
    dx,dy,h0,h1=(298.864,-551.256,6.5,175.1) if gid==H else (344.660,-451.018,3.865,202.5)
    low_err=min(abs(b['b']-h0),abs(b['b']-5.1)) if gid==CK else abs(b['b']-h0)
    if hypot(cx-dx,cy-dy)>2.1 or low_err>.31 or abs(b['h']-h1)>.31:return 0
    if not (1270.<g.area<1950.):return 0
    before=dest.nf
    t=_Tower(dest,b,g,meta)
    if gid==H:
        k=_Flower(t)
        _lower(t,k)
        _petals(t,k)
        _sky(t,k)
        _cloud(t,k)
    else:
        _ckc(t)
    return int(dest.nf-before)

# QA seed poses in project coordinates, horizontal full-frame focal lengths.
# Verify the view through trees and surrounding structures in the assembled city.
CAMERAS={
    'Henderson / Chater Garden':((139.3,-461.2,10.2),(298.9,-552.1,79.8),24),
    'Henderson / public lobby':((258.4,-542.7,9.1),(294.2,-551.6,19.7),28),
    'Henderson / roof':((238.7,-505.1,212.3),(298.9,-551.3,159.6),45),
    'CKC II / harbour':((394.1,-216.3,39.8),(345.,-450.9,97.),24),
    'CKC II / garden':((373.,-376.,105.2),(344.,-449.,104.),50)
}
