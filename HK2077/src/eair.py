"""West Kowloon 03 | Pearl / HK, an original ducted electric harbour taxi.

Static modelling library. Place the call before the old passenger branch in
west.taxi and retain the cargo branch. Units are metres in the WK apron frame.
Local X runs aft, Y points to the boarding stair and Z to the cabin roof.
"""
from math import pi, sin, cos, asin, atan2, hypot, sqrt, ceil


TAU = 2*pi
FLOOR = .692
HALF_DOOR = .796
LOW = -.918
HIGH = .966
BELT = -.207
LINTEL = .589
RADIUS = 1.395


def _palette(s):
    # The same taxi colours are shared between bays. Distinct lacquers keep
    # the three aircraft related without using the cargo vehicles' livery.
    for k,col,metal,rough in [
        ('A','bc1632',.48,.234),('B','a5192a',.44,.256),('C','ca2431',.42,.238),
        ('claret','7f1725',.37,.314),('foil','e3e1d8',.65,.246),
        ('silver','bbc3c6',.68,.25),('alloy','828f97',.74,.31),
        ('machined','a3aaae',.81,.265),('nickel','c5ced2',.8,.21),
        ('copper','996248',.61,.295),('sand','c4a078',.17,.47),
        ('frame','364552',.48,.326),('black','17242d',.32,.345),
        ('gasket','12191b',.04,.7),('hinge','4a5962',.69,.325),
        ('sump','253038',.37,.423),('mesh','48575d',.51,.382),
        ('grip','313c40',.045,.728),('rubber','20272a',.025,.89),
        ('tyre','182027',.023,.81),('carbon','2c363d',.37,.307),
        ('blade','3a4b54',.6,.283),('tape','e5e2d3',.11,.38),
        ('rescue','e19632',.21,.35),('stripe','ddb063',.37,.26),
        ('umber','644939',.032,.68),('leather','aa7354',.056,.50),
        ('hide','c39672',.046,.558),('stitch','f0d1a0',.02,.61),
        ('seat','34464b',.028,.65),('cloth','6e7674',.015,.86),
        ('ash','808b89',.03,.71),('cream','dbd5c5',.064,.55),
        ('belt','344447',.044,.612),('pad','a4503b',.07,.51),
        ('mirror','244151',.69,.156),('ceramic','132b35',.44,.23),
        ('display','12212b',.19,.236),('visor','375257',.45,.215),
    ]:
        s.mat('ea_'+k,'#'+col,metal,rough)
    s.mat('ea_wind','#60899a',.33,.15,alpha=.307)
    s.mat('ea_lite','#829fa8',.31,.155,alpha=.188)
    s.mat('ea_smoke','#34586a',.35,.202,alpha=.49)
    for k,col,lum in [('led','fff3dd',1.32),('warm','ffd996',1.12),
                      ('tail','fd3740',1.94),('green','45efb7',1.73),
                      ('nav','bfe9fa',1.58),('map','7ececb',.74),
                      ('orange','ff9e4c',1.56),('taxi','fbf1d6',.74)]:
        s.mat('ea_'+k,'#'+col,.13,.284,emit=lum)


def _lerp(a,b,t):
    return tuple(u+(v-u)*t for u,v in zip(a,b))


def _rounded(x,y,w,d,r,z,n=3):
    r = min(w*.49,d*.49,r)
    out = []
    for j,(i,k) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for u in range(n):
            a = (j+u/(n-1))*pi/2
            out.append((x+i*(w/2-r)+r*cos(a),y+k*(d/2-r)+r*sin(a),z))
    return out


def _strip(start,end,n):
    return [start+(end-start)*i/n for i in range(n+1)]


def _knots(table,hero):
    out=[table[0][0]]
    for x,hi,lo in table[1:]:
        out.extend(_strip(out[-1],x,hi if hero else lo)[1:])
    return out


class _Air:
    def __init__(self,s,name,x,y,z):
        self.s=s
        self.name=name
        self.origin=(x,y,z)
        self.id=name.rsplit('.',1)[-1]
        if self.id not in ('A','B','C'):
            self.id='B'
        self.hero=self.id=='A'
        self.parked=self.id!='C'
        self.sign=-1 if self.hero else 1
        self.nt=0

    def group(self,part):
        self.s.group(self.name+'.'+part)

    def material(self,m):
        return 'ea_'+(self.id if m=='red' else m)

    def p(self,pt):
        x,y,z=self.origin
        u,v,h=pt
        return (x+self.sign*u,y+v,z+h)

    def face(self,pts,m):
        self.nt+=len(pts)-2
        self.s.face([self.p(a) for a in pts[::self.sign]],self.material(m))

    def loft(self,rings,m,cap=True):
        n=len(rings[0])
        self.nt+=2*n*(len(rings)-1)+(2*n-4 if cap else 0)
        self.s.loft([[self.p(p) for p in ring[::self.sign]] for ring in rings],
                    self.material(m),cap)

    def box(self,p,size,m,yaw=0):
        self.nt+=12
        self.s.box(self.p(p),size,self.material(m),yaw=self.sign*yaw)

    def rod(self,a,b,r,m,n=7):
        self.nt+=4*n-4
        self.s.rod(self.p(a),self.p(b),r,self.material(m),n=n)

    def beam(self,a,b,w,h,m):
        self.nt+=12
        self.s.beam(self.p(a),self.p(b),w,h,self.material(m))

    def path(self,points,w,h,m):
        for a,b in zip(points,points[1:]):
            self.beam(a,b,w,h,m)

    def pill(self,x,y,z,w,d,h,r,m):
        self.loft([_rounded(x,y,w,d,r,z+i*h/2,3 if self.hero else 2) for i in (-1,1)],m)


# Longitudinal mould stations: width radius, keel height, crown height.
# Shape-preserving tangents keep the narrow ends from overshooting. The
# asymmetric waist is drawn on a second parameter so window pillars can rake.
_HULL = (
    (-4.52,.051,1.18,1.248),(-4.437,.423,1.016,1.387),
    (-4.238,.739,.867,1.524),(-3.973,.926,.743,1.747),
    (-3.541,1.123,.613,2.114),(-3.02,1.274,.513,2.478),
    (-2.342,1.386,.432,2.771),(-1.68,1.447,.391,2.966),
    (-.81,1.477,.377,3.066),(0,1.489,.376,3.082),
    (.82,1.466,.397,3.027),(1.62,1.389,.469,2.839),
    (2.31,1.255,.613,2.577),(2.95,1.061,.854,2.314),
    (3.52,.774,1.102,2.096),(3.994,.483,1.34,1.959),
    (4.277,.237,1.494,1.839),(4.35,.038,1.623,1.72))


def _slope(i,j):
    a=_HULL[max(0,i-1)]
    b=_HULL[i]
    c=_HULL[min(len(_HULL)-1,i+1)]
    if i==0 or i==len(_HULL)-1:
        return (c[j]-a[j])/(c[0]-a[0])
    l=(b[j]-a[j])/(b[0]-a[0])
    r=(c[j]-b[j])/(c[0]-b[0])
    return (2*l*r/(l+r)) if l*r>0 else 0.


_D = [tuple(_slope(i,j) for j in (1,2,3)) for i in range(len(_HULL))]


def _shape(u):
    u=max(_HULL[0][0],min(u,_HULL[-1][0]))
    for i,(a,b) in enumerate(zip(_HULL,_HULL[1:])):
        if u<=b[0]:
            w=b[0]-a[0]
            t=(u-a[0])/w
            out=[]
            for j in range(3):
                value=(1-t*t*(3-2*t))*a[j+1]+t*t*(3-2*t)*b[j+1]
                out.append(value+w*t*(1-t)*((1-t)*_D[i][j]-t*_D[i+1][j]))
            return out


def _skin(u,t,k,offset=0.):
    # Smooth sweep-back at the windscreen. Door edges remain at fixed stations.
    rake=0.
    if u < -HALF_DOOR:
        rake=.255*sin(pi*(u+4.52)/(4.52-HALF_DOOR))
    if u > HALF_DOOR:
        rake=-.157*sin(pi*(u-HALF_DOOR)/(4.35-HALF_DOOR))
    x=u+rake*sin(t)
    w,a,b=_shape(x)
    power=.741+.244*min(1.,(abs(x)/4.36)**2)
    c=max(0.,cos(t)) if abs(t)<pi/2-.0000001 else 0.
    h=sin(t)
    sign=1 if h>=0 else -1
    return (x,k*(w*c**power+offset*c),
            .5*(a+b)+.5*(b-a)*sign*abs(h)**power+offset*h)


def _point(u,t,k,offset=0.,opened=False):
    p=_skin(u,t,k,offset)
    if not opened:
        return p
    # Gullwing hinge is a real straight axis between the two arch brackets.
    x,y,z=p
    dy,dz=y-1.013,z-2.863
    theta=1.99
    return x,1.013+dy*cos(theta)-dz*sin(theta),2.863+dy*sin(theta)+dz*cos(theta)


def _patch(f,k,us,ts,m,bias=.0,opened=False):
    prev=None
    for u in us:
        line=[_point(u,t,k,bias,opened) for t in ts]
        if prev:
            for a,b,c,d in zip(prev,prev[1:],line[1:],line):
                f.face([a,b,c,d][::k],m)
        prev=line


def _across(f,k,u0,u1,t,width,m,n=7,bias=.009,opened=False):
    """Narrow, flush bands on the compound-curved skins."""
    _patch(f,k,_strip(u0,u1,n),[t-width/2,t+width/2],m,bias,opened)


def _upright(f,k,u,t0,t1,width,m,n=8,bias=.009,opened=False):
    _patch(f,k,[u-width/2,u+width/2],_strip(t0,t1,n),m,bias,opened)


def _windows(u,t):
    # The windscreen wraps over the shoulders to a single narrow centre rib.
    if -3.954<u<-2.067 and t>BELT:
        return 'wind' if t<1.12 else 'smoke'
    if BELT<t<LINTEL and -2.067<u<2.216:
        return 'lite' if t<.46 else 'wind'
    if 2.216<u<2.594 and -.041<t<.393:
        return 'smoke'
    if t< -1.165:
        return 'frame'
    if t< -.862:
        return 'silver'
    if t<BELT:
        return 'red'
    if t<LINTEL:
        return 'red' if u<=-3.954 or u>2.594 else 'black'
    if t<.662 and -2.067<u<2.594:
        return 'black'
    return 'foil' if abs(u)<3.69 else 'silver'


def _fuselage(f):
    f.group('Body.StressedSkin')
    us=_knots([(-4.52,0,0),(-4.437,3,2),(-4.238,3,2),(-3.954,3,2),
               (-3.45,4,3),(-2.92,4,3),(-2.067,6,4),(-1.42,4,3),
               (-HALF_DOOR,3,2),(HALF_DOOR,8,5),(1.48,4,3),
               (2.216,4,3),(2.594,3,2),(3.12,3,2),(3.55,3,2),
               (3.97,3,2),(4.277,3,2),(4.35,2,1)],f.hero)
    ts=_knots([(-pi/2,0,0),(-1.165,5,4),(LOW,3,2),(-.862,1,1),
               (-.485,4,3),(BELT,4,3),(-.041,2,2),(.393,5,3),
               (LINTEL,3,2),(.662,1,1),(HIGH,4,3),(1.23,4,3),(pi/2,5,3)],f.hero)
    for k in (-1,1):
        prev=None
        for i,u in enumerate(us):
            line=[_skin(u,t,k) for t in ts]
            if prev:
                um=(us[i-1]+u)/2
                for j,(a,b,c,d) in enumerate(zip(prev,prev[1:],line[1:],line)):
                    tm=(ts[j]+ts[j+1])/2
                    # The door is a separate, operable assembly, never a graphic
                    # on top of a second, sealed body.
                    if k>0 and abs(um)<HALF_DOOR and LOW<tm<HIGH:
                        continue
                    f.face([a,b,c,d][::k],_windows(um,tm))
            prev=line
    for j,u in ((-1,-4.52),(1,4.35)):
        ring=[_skin(u,t,1) for t in ts]+[_skin(u,t,-1) for t in ts[-2:0:-1]]
        # The axial end caps are small enough for a centre fan to meet every
        # edge of the loft. Nothing seals the passenger volume transversely.
        w,low,high=_shape(u)
        centre=(u,0.,(low+high)/2)
        for a,b in zip(ring,ring[1:]+ring[:1]):
            f.face([centre,a,b][::j],'frame')

    f.group('Body.GlazingBars')
    for k in (-1,1):
        rich=f.hero
        for u,ta,tb,w in [(-3.954,BELT,pi/2,.103),(-2.067,BELT,pi/2,.145),
                         (-HALF_DOOR,BELT,.671,.087),(HALF_DOOR,BELT,.671,.087),
                         (2.216,BELT,.662,.124),(2.594,-.041,.393,.066)]:
            # Outside the glazed panels there is a darker gasket first, then
            # the narrower metal on top. Offset metal to preserve the cut-out.
            u0=u
            if k>0 and abs(abs(u)-HALF_DOOR)<.001:
                u0+=.055*(1 if u>0 else -1)
            n=15 if rich else 8
            _upright(f,k,u0,ta,tb,w+.044,'gasket',n,.013)
            _upright(f,k,u0,ta,tb,w,'black' if u!=-2.067 else 'silver',n,.024)
            if rich:
                _upright(f,k,u0+.29*w,ta,tb,.012,'machined',n,.029)
        for a,b in ((-3.954,-2.067),(-2.067,-HALF_DOOR),(HALF_DOOR,2.216)):
            n=14 if rich else 7
            _across(f,k,a,b,BELT,.063,'gasket',n,.015)
            _across(f,k,a,b,BELT-.022,.019,'nickel',n,.026)
            if a>-3.95:
                _across(f,k,a,b,LINTEL,.058,'gasket',n,.014)
                _across(f,k,a,b,LINTEL+.042,.017,'silver',n,.019)
        if k<0:
            _across(f,k,-HALF_DOOR,HALF_DOOR,BELT,.059,'gasket',7,.015)
            _across(f,k,-HALF_DOOR,HALF_DOOR,BELT-.029,.018,'nickel',7,.025)
            _across(f,k,-HALF_DOOR,HALF_DOOR,LINTEL,.064,'gasket',7,.016)
        _across(f,k,2.193,2.613,-.041,.06,'gasket',4,.013)
        _across(f,k,2.193,2.613,.393,.067,'gasket',4,.013)
        for a,b in ((-3.84,-HALF_DOOR),(HALF_DOOR,3.43)):
            _across(f,k,a,b,-.774,.064,'claret',18 if rich else 9,.013)
            _across(f,k,a,b,-.797,.019,'foil',18 if rich else 9,.021)
        if k<0:
            _across(f,k,-HALF_DOOR,HALF_DOOR,-.797,.02,'foil',8,.014)
        _across(f,k,-2.067,2.39,.703,.028,'machined',25 if rich else 14,.011)
    f.path([_skin(u,pi/2,1,.019) for u in _strip(-3.946,-2.04,14 if f.hero else 8)],
           .062,.058,'black')


_LETTERS={
    '0':('20 02 07 29 79 97 92 70 20',),
    '1':('26 59 50','20 80'), '2':('07 29 79 97 95 00 90',),
    '3':('09 79 97 85 74 92 70 00','34 74'),
    '7':('09 99 30',),'A':('00 49 59 90','23 73'),
    'B':('00 09 79 97 84 04','74 92 70 00'),
    'C':('98 79 29 07 02 20 70 92',),
    'T':('09 99','59 50'),'X':('09 90','00 99'),'I':('19 89','59 50','10 80'),
    '的':('29 17 07 01 31 37 17','04 34','69 56 45','57 97 90 70','55 73'),
    '士':('05 95','59 51','11 91'),
}


def _label(f,text,height,point,m):
    # Flush enamel strokes. The surface evaluator also carries lettering onto
    # the raised door so there is no floating, fixed decal in the opening.
    widths=[.96 if ord(c)>255 else .66 for c in text]
    cursor=-(sum(widths)+.227*(len(text)-1))*.5
    for c,w in zip(text,widths):
        for path in _LETTERS[c]:
            p=[(height*(cursor+w*int(a[0])/9),height*(int(a[1])/9-.5)) for a in path.split()]
            for (x,y),(a,b) in zip(p,p[1:]):
                scale=height*(.037 if ord(c)>255 else .057)/max(hypot(a-x,b-y),.001)
                u,v=(a-x)*scale,(b-y)*scale
                poly=[point(x-u+v,y-u-v),point(a+u+v,b+v-u),
                      point(a+u-v,b+v+u),point(x-u-v,y-v+u)]
                f.face(poly[::f.sign],m)
        cursor+=w+.227


def _passenger_hatch(f):
    f.group('Entry.HingedShell')
    active=f.hero
    m=12 if active else 6
    left,right=-HALF_DOOR+.013,HALF_DOOR-.013
    us=_strip(left,right,m)
    def pt(u,t,a=0.):
        return _point(u,t,1,a,active)
    # Separate outer skin, trim, window and inner door card.
    for a,b,mat,n in [(LOW,-.861,'silver',2),(-.861,BELT,'red',8),
                      (BELT,LINTEL,'lite',11),(LINTEL,.667,'black',2),
                      (.667,HIGH,'foil',5)]:
        _patch(f,1,us,_strip(a,b,n if active else max(1,n//2)),mat,0.,active)
    if active:
        for a,b,mat in [(LOW,BELT,'seat'),(LINTEL,HIGH,'cream')]:
            for u,v in zip(us,us[1:]):
                points=_strip(a,b,6)
                for j,t in zip(points,points[1:]):
                    f.face([pt(u,j,-.049),pt(v,j,-.049),pt(v,t,-.049),pt(u,t,-.049)],mat)
        for a in (LOW,BELT,LINTEL,HIGH):
            for u,v in zip(us,us[1:]):
                f.face([pt(u,a),pt(v,a),pt(v,a,-.052),pt(u,a,-.052)],'hinge')
    for t,w,mat in [(BELT,.063,'gasket'),(LINTEL,.056,'gasket'),
                    (BELT-.025,.018,'silver'),(-.797,.019,'foil')]:
        _across(f,1,left,right,t,w,mat,m,.016,active)
    for side in (-1,1):
        u=side*.741
        _upright(f,1,u,LOW,HIGH,.077,'silver',22 if active else 11,.019,active)
        _upright(f,1,side*.699,BELT,LINTEL,.036,'black',10,.013,active)
        _upright(f,1,side*.813,LOW,HIGH,.035,'gasket',24 if active else 12,.018)
        if active:
            p=_strip(LOW,HIGH,22)
            for a,b in zip(p,p[1:]):
                f.face([pt(.78*side,a),pt(.78*side,b),pt(.78*side,b,-.052),
                        pt(.78*side,a,-.052)],'frame')
                f.face([_skin(.8*side,a,1),_skin(.8*side,b,1),
                        _skin(.8*side,b,1,-.102),_skin(.8*side,a,1,-.102)],'claret')
            f.path([_skin(.791*side,t,1,-.089) for t in p],.074,.059,'silver')
            f.path([_skin(.769*side,t,1,-.128) for t in p],.035,.038,'gasket')
            # Telescoping hold-opens outside the passenger's shoulder width.
            a=_skin(.794*side,.138,1,-.063)
            b=pt(.748*side,.403,-.042)
            f.rod(a,_lerp(a,b,.58),.038,'frame',9)
            f.rod(_lerp(a,b,.55),b,.022,'nickel',8)
            f.rod(_lerp(a,b,.49),_lerp(a,b,.547),.043,'red',8)
            for c in (a,b):
                f.rod((c[0]-.053,c[1],c[2]),(c[0]+.053,c[1],c[2]),.049,'hinge',9)
            f.rod((.543*side,1.01,2.863),(.765*side,1.01,2.863),.065,'machined',10)
            f.beam((.632*side,1.006,2.861),pt(.632*side,.783,-.019),.078,.096,'hinge')
            # Positive grip at the door jamb, aligned with the existing stair rail.
            f.rod((.696*side,1.349,.702),(.696*side,1.349,1.856),.029,'nickel',8)
            f.rod((.696*side,1.349,1.039),(.696*side,1.349,1.488),.035,'rescue',8)
            f.beam((.696*side,1.349,1.861),_skin(.81*side,.231,1,-.04),.052,.05,'silver')
    for t in (LOW,HIGH):
        _across(f,1,-.805,.805,t,.032,'gasket',m,.023)
    f.path([pt(u,-.289,.029) for u in _strip(.333,.594,3)],.053,.038,'nickel')
    if active:
        f.path([pt(u,-.362,-.081) for u in _strip(-.225,.224,4)],.048,.05,'ash')
        for i in (-1,1):
            f.beam(pt(i*.225,-.362,-.08),pt(i*.225,-.38,-.04),.054,.073,'ash')
        f.path([_skin(u,HIGH,1,-.042) for u in us],.103,.065,'cream')
        f.path([_skin(u,HIGH,1,-.091) for u in us[2:-2]],.037,.026,'warm')
    if f.parked:
        f.group('Entry.Sill')
        # Top exactly 280.720. Outboard edge +1.950 meets the old upper tread.
        f.box((0,1.48,FLOOR-.058),(1.558,.94,.116),'machined')
        f.box((0,1.444,FLOOR-.143),(1.254,.724,.069),'frame')
        f.box((0,1.918,FLOOR+.002),(1.349,.061,.004),'rescue')
        for j in range(9):
            f.box((0,1.297+.065*j,FLOOR+.002),(1.263,.021,.004),'grip')
        for j in (-1,1):
            f.box((j*.703,1.673,FLOOR+.013),(.051,.499,.026),'led')
            f.beam((j*.602,1.042,.424),(j*.602,1.858,.608),.084,.097,'hinge')
            f.rod((j*.655,1.278,.72),(j*.655,1.278,.633),.04,'gasket')


def _livery(f):
    f.group('Body.ServiceMarks')
    for k in (-1,1):
        _label(f,'的士',.227,
               lambda a,b: _point(-f.sign*k*a,-.433+.875*b,k,.024,f.hero and k>0),
               'tape')
        if k<0:
            for u in (-.786,.786):
                _upright(f,k,u,-.841,BELT,.012,'claret',9,.013)
        _label(f,{'A':'A07','B':'B21','C':'C32'}[f.id],.118,
               lambda a,b:_skin(1.304-f.sign*k*a,-.467+b,k,.023),'tape')
        if f.hero:
            for a in (-1.51,-1.387,1.587,1.911):
                _upright(f,k,a,-.72,-.645,.023,'silver',2,.021)
        for a in (-3.64,1.803,3.307):
            ta=-.935 if a<3 else -1.151
            _upright(f,k,a,ta,-.229 if a<3 else .511,.014,'gasket',11 if f.hero else 7,.015)
        # Main inspection cover and latch marks ahead of the aft pylon.
        for t in (-.663,-.327):
            _across(f,k,1.026,1.623,t,.011,'claret',7,.02)
        for a in (1.026,1.623):
            _upright(f,k,a,-.663,-.327,.013,'claret',5,.02)
        for j in range(6):
            x=2.682+.098*j
            _upright(f,k,x,.207,.559,.056,'sump',5,.014)
            _upright(f,k,x+.026,.237,.515,.013,'silver',5,.024)
        # Paired front position lights follow the chine into the nose.
        arc=[_skin(u,-.128+.206*t,k,.034) for t,u in enumerate(_strip(-4.37,-4.073,4))]
        f.path(arc,.076,.127,'black')
        f.path([(u,v+.022*k,z+.026) for u,v,z in arc],.052,.067,'nav')
        f.path([_skin(u,-.357+.042*t,k,.038) for t,u in enumerate(_strip(-4.25,-3.798,4))],
               .052,.047,'orange')
        f.path([_skin(u,-.067+.093*t,k,.018) for t,u in enumerate(_strip(3.806,4.227,5))],
               .074,.117,'claret')
        f.path([_skin(u,-.067+.093*t,k,.046) for t,u in enumerate(_strip(3.806,4.227,5))],
               .045,.076,'tail')
    f.rod((-4.453,0,1.217),(-4.564,0,1.217),.099,'black',12)
    f.rod((-4.552,0,1.217),(-4.572,0,1.217),.066,'mirror',10)
    f.rod((-4.568,0,1.217),(-4.58,0,1.217),.022,'nav',8)
    # Roof light box is set back from the hinge and has a curved, lit diffuser.
    f.pill(-.253,0,3.085,1.043,.391,.113,.079,'black')
    f.loft([_rounded(-.253,0,1.016,.349,.091,3.129),
            _rounded(-.253,0,.947,.332,.089,3.322),
            _rounded(-.253,0,.887,.291,.077,3.349)],'taxi')
    for k in (-1,1):
        _label(f,'TAXI',.123,lambda a,b:(-.253-f.sign*k*a,k*(.175-b*.043),3.227+b),'claret')
        if f.hero:
            f.rod((-.088,.316*k,3.018),(-.088,.316*k,3.094),.062,'hinge',9)
            f.rod((-.088,.316*k,3.085),(.061,.316*k,3.337),.017,'carbon',6)


def _floor_radius(u):
    w,a,b=_shape(u)
    d=(2*FLOOR-a-b)/(b-a)
    power=.741+.244*min(1.,(abs(u)/4.36)**2)
    return w*max(.01,1-abs(d)**(2/power))**(.5*power)


def _lining(f):
    f.group('Cabin.Lining')
    sheets=[]
    for u in _strip(-2.951,2.357,28 if f.hero else 15):
        v=_floor_radius(u)
        sheets.append([(u,-v+.03,FLOOR-.061),(u,v-.03,FLOOR-.061),
                       (u,v+.009,FLOOR),(u,-v-.009,FLOOR)])
    f.loft(sheets,'cloth')
    for u in (-2.17,-.912,.827,2.006):
        f.box((u,0,FLOOR+.002),(.018,1.55,.004),'ash')
    if f.hero:
        # The tread and aisle floor share one height all the way to the seats.
        for k in (-1,1):
            f.box((k*.601,.516,FLOOR+.003),(.023,1.15,.006),'sand')
        for j in range(8):
            f.box((.027,.428+.066*j,FLOOR+.003),(1.004,.011,.006),'seat')
        f.box((0,1.12,FLOOR+.003),(1.184,.042,.006),'warm')
    for k in (-1,1):
        # Interior cards follow the same mould as the exterior. Preserve
        # the open boarding aperture with a real cut at the crown.
        for lo,hi in ((-2.885,-HALF_DOOR),(HALF_DOOR,2.203),(-HALF_DOOR,HALF_DOOR)):
            if k>0 and abs(lo+HALF_DOOR)<.001:
                continue
            steps=11 if f.hero else 5
            _patch(f,k,_strip(hi,lo,steps),_strip(-.826,BELT,5 if f.hero else 3),'seat',-.05)
            _across(f,k,hi,lo,BELT-.097,.138,'sand',steps,-.061)
            _across(f,k,hi,lo,BELT-.144,.031,'warm',steps,-.069)
        _patch(f,k,_strip(2.077,-1.962,17 if f.hero else 9),
               _strip(1.046,pi/2,6 if f.hero else 4),'cream',-.074)
        for angle,width,mat,depth in ((1.261,.082,'ash',-.091),
                                     (1.261,.044,'warm',-.099)):
            _across(f,k,1.94,-1.903,angle,width,mat,19 if f.hero else 9,depth)
        for u in (-2.04,2.16):
            f.path([_skin(u,t,k,-.071) for t in _strip(-.607,pi/2,13 if f.hero else 7)],
                   .085,.081,'frame')
    # A rear acoustic bulkhead sits aft of the head restraints.
    def bulk(u,sx,sz):
        return [(u,sx*y,1.541+sz*(z-1.541)) for y,z in [
            (-.486,.67),(.486,.67),(.881,.874),(1.142,1.372),
            (1.073,1.942),(.73,2.34),(0,2.491),(-.73,2.34),(-1.073,1.942),
            (-1.142,1.372),(-.881,.874)]]
    f.loft([bulk(2.219,1.,1.),bulk(2.36,.937,.96)],'seat')
    f.box((2.191,0,1.57),(.063,.271,1.277),'frame')
    f.box((2.145,0,1.759),(.039,.211,.428),'display')
    for i in range(3):
        f.box((2.119,0,1.88-i*.069),(.017,.138-.022*i,.023),'map')
    if f.hero:
        for u in (-1.37,.182,1.148):
            z=_shape(u)[2]-.106
            f.pill(u,0,z,.51,.199,.052,.068,'ash')
            for k in (-1,1):
                f.rod((u+.134*k,0,z-.023),(u+.134*k,0,z-.052),.057,'machined',12)
                f.rod((u+.134*k,0,z-.049),(u+.134*k,0,z-.055),.039,'led',10)


def _chair(f,u,v,angle,index,width):
    f.group('Cabin.Seat.%02d'%index)
    c,t=cos(angle),sin(angle)
    def p(a,b,z):
        return (u+c*a-t*b,v+t*a+c*b,z)
    def cushion(sections,mat):
        f.loft([[p(*q) for q in _rounded(a,0,l,w,r,h,4 if f.hero else 2)]
                for h,a,l,w,r in sections],mat)
    def box(a,b,z,l,w,h,m):
        f.box(p(a,b,z),(l,w,h),m,angle)
    # Hidden runner, seat pan, high side bolsters, shoulder roll and floating headrest.
    box(0,0,.833,.439,width*.63,.268,'sump')
    for k in (-1,1):
        box(.017,.234*k*width,.75,.61,.052,.09,'machined')
        box(.018,.271*k*width,.883,.536,.06,.103,'hinge')
    cushion([(.893,.014,.447,width*.797,.076),(.967,.008,.635,width,.108),
             (1.015,.01,.681,width,.102)],'seat')
    fabric='leather' if index>1 else 'seat'
    insert='hide' if index>1 else 'cloth'
    cushion([(.986,0,.63,width*.98,.088),(1.089,0,.702,width,.117),
             (1.131,-.014,.634,width*.938,.098)],fabric)
    cushion([(1.077,-.009,.518,width*.659,.08),(1.146,-.057,.545,width*.713,.095),
             (1.159,-.071,.492,width*.657,.079)],insert)
    cushion([(1.079,.251,.13,width*.91,.055),(1.257,.255,.202,width,.088),
             (1.503,.292,.226,width*.937,.087),(1.813,.352,.163,width*.834,.07),
             (1.873,.346,.127,width*.689,.059)],fabric)
    cushion([(1.153,.193,.131,width*.595,.042),(1.464,.197,.163,width*.719,.074),
             (1.76,.267,.139,width*.637,.054),(1.807,.299,.109,width*.54,.049)],insert)
    for k in (-1,1):
        f.rod(p(.336,.117*k,1.826),p(.349,.117*k,1.978),.017,'nickel',6)
    cushion([(1.933,.316,.113,width*.53,.049),(1.984,.321,.216,width*.632,.083),
             (2.121,.329,.209,width*.589,.087),(2.155,.337,.153,width*.489,.062)],fabric)
    if not f.hero:
        return
    for k in (-1,1):
        b=(width*.5-.027)*k
        box(.049,b,1.197,.096,.063,.277,'hinge')
        box(-.046,b,1.358,.373,.075,.064,'umber')
        f.rod(p(.141,b,1.178),p(.141,b+.021*k,1.178),.045,'alloy',9)
        # Piping and seat-cover seams are visible through the open door.
        f.path([p(x,k*width*.332,z) for x,z in
                [(-.318,1.118),(-.274,1.15),(.082,1.141),(.138,1.286),
                 (.141,1.474),(.195,1.663),(.231,1.762)]],.009,.009,'stitch')
        f.path([p(.206,k*width*.399,1.823),p(.174,k*width*.426,1.516),
                p(.119,k*width*.403,1.241)],.037,.048,'belt')
        box(.114,k*width*.391,1.21,.071,.062,.106,'black')
        box(.094,k*width*.392,1.263,.047,.051,.02,'red')
    for j in range(3):
        box(-.197+.104*j,0,1.163,.007,.336,.006,'umber')
        f.beam(p(.115+j*.016,-.167,1.46+.081*j),
               p(.115+j*.016,.167,1.46+.081*j),.009,.008,'umber')


def _flightdeck(f):
    f.group('Cabin.Cockpit')
    # Swept instrument coaming and a shallow padded glare shield beneath the
    # continuous windshield. Forward face stays well inside the lower shell.
    rings=[]
    for u,w,z in [(-3.481,.76,1.365),(-3.204,.916,1.453),
                  (-2.937,1.014,1.52),(-2.711,1.067,1.49)]:
        rings.append([(u,v,h) for v,h in [
            (-w*.72,1.012),(w*.72,1.012),(w,1.238),(w*.93,z-.017),
            (w*.72,z+.026),(0,z+.089),(-w*.72,z+.026),(-w*.93,z-.017),(-w,1.238)]])
    f.loft(rings,'frame')
    f.pill(-2.912,0,1.569,.411,1.22,.109,.097,'seat')
    f.box((-2.681,0,1.438),(.116,1.067,.361),'black')
    f.box((-2.614,0,1.453),(.031,.939,.286),'display')
    for k in (-1,1):
        f.box((-2.686,.762*k,1.356),(.093,.399,.248),'black',yaw=k*.16)
        f.box((-2.625,.756*k,1.358),(.026,.343,.178),'ceramic',yaw=k*.16)
        f.box((-2.607,.753*k,1.414),(.01,.189,.02),'map',yaw=k*.16)
        f.box((-2.653,.297*k,1.106),(.098,.415,.144),'hinge')
        for j in range(3):
            v=.196+.09*j
            f.rod((-2.606,k*v,1.101),(-2.571,k*v,1.101),.031,'machined',8)
            f.rod((-2.571,k*v,1.101),(-2.565,k*v,1.101),.023,'gasket',7)
        f.rod((-2.48,.148*k,.717),(-2.597,.148*k,.869),.028,'frame',7)
        f.box((-2.582,.148*k,.864),(.063,.166,.143),'grip')
        # Armrest controllers and curved welcome display.
        u=-1.834
        f.pill(u,.446*k,1.008,.65,.217,.338,.054,'sump')
        f.pill(u,.446*k,1.192,.598,.209,.061,.048,'alloy')
        f.rod((u-.129,.446*k,1.214),(u-.119,.446*k,1.34),.038,'grip',8)
        f.rod((u-.119,.446*k,1.312),(u-.073,.446*k,1.44),.049,'seat',8)
        f.rod((u-.073,.446*k,1.434),(u-.071,.446*k,1.45),.024,'rescue',8)
        f.box((u+.061,.446*k,1.226),(.151,.128,.018),'ceramic')
    if f.hero:
        for k in (-1,1):
            for i in range(19):
                a=pi*(.072+i*.047)
                y=.311*k
                f.beam((-2.595,y+.091*cos(a),1.429+.091*sin(a)),
                       (-2.595,y+.107*cos(a),1.429+.107*sin(a)),.007,.007,
                       'map' if i>4 else 'warm')
            f.box((-2.594,.31*k,1.367),(.008,.136,.016),'map')
        f.box((-2.593,0,1.451),(.012,.31,.011),'map')
        for i in range(8):
            f.box((-2.592,.026*cos(i*.63),1.377+.022*i),(.009,.032,.006),'warm')
        # A shallow central visor at the head of the windscreen.
        f.box((-2.064,0,2.667),(.094,.387,.142),'black')
        f.box((-2.006,0,2.67),(.027,.341,.098),'mirror')
    _chair(f,-1.632,0.,0.,1,.736)
    _chair(f,1.327,-.453,0.,2,.716)
    _chair(f,1.327,.453,0.,3,.716)
    _chair(f,-.092,-.714,-pi/2,4,.742)


def _circle(x,y,z,r,n):
    return [(x+r*cos(TAU*i/n),y+r*sin(TAU*i/n),z) for i in range(n)]


def _turn(f,o,profile,n,cap=False):
    """Surface of revolution with a separate finish on every meridian strip."""
    x,y,z=o
    prev=None
    for r,h,m in profile:
        ring=_circle(x,y,z+h,r,n)
        if prev:
            f.loft([prev,ring],m,False)
        elif cap:
            f.face(ring[::-1],m)
        prev=ring
    if cap:
        f.face(prev,m)


def _polar(o,r,a,h):
    return (o[0]+r*cos(a),o[1]+r*sin(a),o[2]+h)


def _blade(f,o,a,direction):
    # These are modelled swept blades, with a rolled leading edge, broad
    # root and independent tip paint. All stay inside the annular liner.
    rich=f.hero
    base=[(.189,.041,.42),(.273,.071,.41),(.46,.095,.28),
          (.69,.087,.18),(.89,.071,.12),(.977,.058,.089),(1.017,.036,.072)]
    if not rich:
        base=[base[i] for i in (0,1,2,3,5,6)]
    stations=[]
    for r,width,pitch in base:
        theta=a+direction*(.236*r*r-.031*r)
        dy,dz=cos(pitch)*width,sin(pitch)*width*direction
        x,y,z=_polar(o,r,theta,-.038+.031*r)
        form=([(-.97,-.022),(-.34,-.113),(.97,-.04),(1.,.013),
               (.64,.086),(-.26,.16),(-.91,.102)] if rich else
              [(-1.,0.),(-.16,-.106),(.963,-.072),(1.,.027),(-.11,.143),(-.87,.093)])
        stations.append([(x-q*dy*sin(theta),y+q*dy*cos(theta),z+q*dz+v*width)
                         for q,v in form])
    f.loft(stations[:-1],'blade' if direction==1 else 'carbon',False)
    f.loft(stations[-2:],'tape',False)
    f.face(stations[0][::-1],'carbon')
    f.face(stations[-1],'tape')


def _duct(f,i,k):
    rich=f.hero
    o=(2.67*i,3.32*k,1.967 if i<0 else 2.038)
    x,y,z=o
    phase=.141*i+.297*k
    tag='LiftFan.'+('F' if i<0 else 'R')+('N' if k>0 else 'S')
    f.group(tag+'.Inlet')
    n=60 if rich else 40
    # One sealed meridian, open through the middle. Inside diameter 2.10 m.
    profile=[(1.069,-.204,'black'),(1.096,-.238,'frame'),(1.229,-.228,'frame'),
             (1.315,-.187,'alloy'),(1.363,-.139,'silver'),(1.389,-.089,'silver'),
             (RADIUS,.013,'red'),(1.389,.079,'red'),(1.382,.097,'claret'),
             (1.356,.149,'foil'),(1.306,.204,'foil'),(1.227,.233,'silver'),
             (1.152,.229,'machined'),(1.092,.206,'silver'),(1.059,.16,'hinge'),
             (1.049,.081,'gasket'),(1.051,-.144,'black'),(1.069,-.204,'black')]
    if not rich:
        profile=[profile[j] for j in (0,2,4,5,6,7,9,11,13,15,16,17)]
    _turn(f,o,profile,n)
    if rich:
        for a in range(12):
            angle=a*TAU/12.+phase
            f.beam(_polar(o,1.135,angle,.231),_polar(o,1.269,angle,.228),.009,.012,'frame')
            for k1 in (-1,1):
                p=_polar(o,1.214,angle+.027*k1,.232)
                f.rod(p,(p[0],p[1],p[2]+.011),.016,'hinge',6)
        _turn(f,o,[(1.358,.142,'sump'),(1.351,.17,'sump')],n)
    # Side-facing lights and a darker service band around its back edge.
    t=atan2(k,.62*i)
    for m in range(-3,3):
        a,b=t+m*.073,t+(m+1)*.073
        f.beam(_polar(o,1.397,a,.016),_polar(o,1.397,b,.016),.043,.112,'black')
        f.beam(_polar(o,1.421,a+.002,.016),_polar(o,1.421,b-.002,.016),.019,.061,
               'green' if k>0 else 'tail')
    for a in (t-1.07,t+.95):
        f.beam(_polar(o,1.39,a,.059),_polar(o,1.39,a+.16,.059),.028,.044,'tape')

    f.group(tag+'.Motor')
    # Three stators sit below the rotor; the motor axle is held from below.
    for j in range(3):
        a=phase+j*TAU/3
        p=_polar(o,.171,a,-.162)
        q=_polar(o,1.078,a+.197,-.151)
        f.beam(p,q,.119,.075,'hinge')
        if rich:
            f.beam(_polar(o,.23,a,-.205),_polar(o,1.067,a+.196,-.197),.043,.034,'silver')
            f.rod(_polar(o,.8,a+.119,-.168),q,.028,'black',6)
    _turn(f,o,[(.128,-.283,'frame'),(.198,-.225,'hinge'),(.212,-.16,'hinge'),
               (.212,.013,'black'),(.232,.067,'machined'),(.228,.115,'hinge'),
               (.201,.147,'sump'),(.167,.223,'silver'),(.113,.261,'silver'),
               (.056,.273,'foil')],24 if rich else 12,True)
    if rich:
        for j in range(12):
            a=phase+TAU*j/12
            f.rod(_polar(o,.222,a,.082),_polar(o,.222,a,.127),.014,'frame',6)
        f.rod((x,y,z+.265),(x,y,z+.279),.062,'black',12)
        f.rod((x,y,z+.276),(x,y,z+.289),.036,'stripe',8)
    f.group(tag+'.Impeller')
    for j in range(9):
        _blade(f,o,phase+j*TAU/9,i*k)
    f.group(tag+'.Guard')
    # Rim-to-hub bowed static safety cage with welded concentric hoops.
    # The wire radii are small enough to leave the blades legible in close-up.
    for radius in ((.371,.609,.839,1.008) if rich else (.489,.848)):
        h=.225-.043*radius
        w=.008 if rich else .012
        _turn(f,o,[(radius-w,h,'mesh'),(radius,h-w,'mesh'),
                   (radius+w,h,'mesh'),(radius,h+w,'alloy'),(radius-w,h,'mesh')],
              38 if rich else 23)
    spokes=28 if rich else 16
    for j in range(spokes):
        a=phase+j*TAU/spokes
        p=_polar(o,.167,a,.2187)
        q=_polar(o,1.089,a,.178)
        f.rod(p,q,.012 if j%4==0 else .006,'alloy' if j%4==0 else 'mesh',5 if rich else 4)
    f.group(tag+'.Yoke')
    # The fairings land on the lower fuselage below the windows; the two
    # outer clevises meet the metal lip, outside the rotor swept circle.
    sections=[]
    for u,v,h,w,thick in [(1.516,1.048,1.068,.456,.236),
                          (1.739,1.439,1.263,.459,.185),
                          (2.101,1.752,1.56,.412,.138),
                          (2.402,1.974,o[2]-.08,.398,.132),
                          (2.566,2.109,o[2],.423,.133)]:
        # Clockwise in XZ gives an outward normal along +Y.
        r=[(i*u+w*a,k*v,h+b*thick) for a,b in [
            (-1.,-.07),(-.91,.51),(-.46,.921),(.17,1.),
            (.87,.49),(1.,.07),(.52,-.72),(-.49,-1.),(-.86,-.59)]]
        sections.append(r[::k])
    f.loft(sections,'silver')
    f.beam((i*1.537,k*1.07,.747),(i*2.622,k*2.147,z-.178),.172,.159,'frame')
    f.beam((i*1.415,k*1.297,1.217),(i*2.092,k*1.806,1.69),.213,.088,'red')
    f.beam((i*2.092,k*1.806,1.69),(i*2.526,k*2.067,z+.107),.201,.084,'red')
    f.rod((i*2.003,k*2.13,z-.126),(i*2.958,k*2.13,z-.126),.094,'hinge',9)
    if rich:
        f.rod((i*2.014,k*2.13,z-.126),(i*1.981,k*2.13,z-.126),.116,'machined',10)
        f.rod((i*2.958,k*2.13,z-.126),(i*2.994,k*2.13,z-.126),.116,'machined',10)
        f.rod((i*1.44,k*1.369,.879),(i*2.431,k*2.086,z-.208),.032,'copper',6)
        f.rod((i*1.399,k*1.417,.831),(i*2.373,k*2.117,z-.231),.042,'black',6)


def _fin(f,k):
    f.group('Tail.'+('N' if k>0 else 'S'))
    # Rounded leading edge and a thin trailing seam on each swept stabiliser.
    profile=[(-.5,0),(-.459,-.606),(-.339,-.918),(-.171,-1.),
             (.118,-.719),(.461,-.173),(.5,-.08),(.5,.08),
             (.461,.173),(.118,.719),(-.171,1.),(-.339,.918),(-.459,.606)]
    data=[
        (3.033,.497,1.796,1.912,.177,'frame'),
        (3.175,.634,2.053,1.673,.155,'silver'),
        (3.342,.704,2.24,1.491,.131,'silver'),
        (3.629,.784,2.52,1.228,.108,'red'),
        (4.058,.883,2.962,.885,.086,'red'),
        (4.404,.994,3.353,.701,.07,'red'),
        (4.508,1.023,3.482,.642,.061,'foil'),
        (4.608,1.045,3.624,.577,.054,'red'),
        (4.653,1.051,3.68,.513,.047,'black'),
        (4.675,1.057,3.709,.394,.034,'tail'),
    ]
    last=None
    for u,v,h,c,t,m in data:
        ring=[(u+a*c,v*k+b*t,h) for a,b in profile]
        if last:
            f.loft([last,ring],m,False)
        else:
            f.face(ring[::-1],'hinge')
        last=ring
    f.face(last,'tail')
    f.path([(u+.298*c,k*(v+.435*t),h) for u,v,h,c,t,m in data[1:-1]],.016,.015,'frame')
    f.path([(u-.449*c,k*(v+.707*t),h) for u,v,h,c,t,m in data[1:-2]],.026,.022,'silver')
    f.beam((3.11,.741*k,2.076),(3.64,.824*k,2.173),.067,.042,'black')
    f.beam((3.56,.742*k,2.077),(4.021,.674*k,2.098),.076,.066,'tail')
    # Low, continuous rear plane joins both fin roots to the pressure shell.
    r=[]
    for x,y,z,w,t in [(3.176,.11,1.929,1.428,.139),
                       (3.551,.527,1.934,1.143,.098),
                       (3.696,.797,1.954,.909,.069),
                       (3.894,1.226,2.042,.718,.057)]:
        r.append([(x+u*w,k*y,z-v*t) for u,v in profile[::k]])
    f.loft(r,'silver')
    f.beam((3.847,.719*k,1.969),(4.196,1.218*k,2.034),.079,.058,'claret')
    if f.hero:
        for j in range(7):
            t=j/6.
            a=3.277+.804*t
            b=k*(.802+.144*t)
            c=2.364+.821*t
            f.rod((a,b-.019*k,c),(a,b+.028*k,c),.019,'machined',7)
        # Root actuators in a recessed service bay.
        f.rod((3.11,.771*k,2.022),(3.676,.879*k,2.442),.051,'black',8)
        f.rod((3.54,.85*k,2.341),(3.902,.932*k,2.731),.028,'nickel',7)


def _tail(f):
    for k in (-1,1):
        _fin(f,k)
    f.group('Tail.Radiator')
    f.loft([[(2.194,-.309,2.487),(2.194,.309,2.487),
             (2.194,.27,2.68),(2.194,-.27,2.68)],
            [(3.541,-.266,1.972),(3.541,.266,1.972),
             (3.541,.213,2.249),(3.541,-.213,2.249)]],'frame')
    for j in range(10):
        u=2.283+j*.124
        h=2.68-(u-2.194)*.32
        f.box((u,0,h+.014),(.046,.478-.009*j,.051),'alloy')
    for k in (-1,1):
        f.beam((2.206,k*.282,2.667),(3.54,k*.221,2.244),.069,.069,'silver')
    f.rod((4.197,0,1.675),(4.399,0,1.675),.135,'hinge',12)
    f.rod((4.381,0,1.675),(4.413,0,1.675),.098,'black',12)
    f.rod((4.405,0,1.675),(4.425,0,1.675),.056,'tail',12)


def _wheel(f,x,y,radius,halfwidth,ground):
    # Tyre carcass with a short ground contact, rounded shoulders and two
    # recessed circumferential grooves in the tread. Wheel axis is local Y.
    z=ground+radius*.962
    n=26 if f.hero else 16
    prof=[(-.952,.558),(-1.,.674),(-.937,.86),(-.725,.97),
          (-.523,1.),(-.31,1.),(-.254,.975),(-.193,1.),(.193,1.),
          (.254,.975),(.31,1.),(.523,1.),(.725,.97),(.937,.86),
          (1.,.674),(.952,.558)]
    if not f.hero:
        prof=[prof[i] for i in (0,1,2,4,11,13,14,15)]
    rings=[]
    for a,r in prof:
        rings.append([(x+radius*r*cos(j*TAU/n),y+a*halfwidth,
                       max(ground,z-radius*r*sin(j*TAU/n))) for j in range(n)])
    for i in range(len(rings)-1):
        # Omit the inside of the tyre where the closed alloy hub overlaps.
        shade='tyre' if not f.hero or i in (4,5,6,8,9,10) else 'rubber'
        f.loft(rings[i:i+2],shade,False)
    f.rod((x,y-halfwidth,z),(x,y+halfwidth,z),.599*radius,'machined',18 if f.hero else 10)
    for k in (-1,1):
        def at(d):
            return (x,y+k*(halfwidth+d),z)
        f.rod(at(-.004),at(.013),.502*radius,'sump',14 if f.hero else 8)
        f.rod(at(.011),at(.029),.268*radius,'alloy',12 if f.hero else 8)
        if f.hero:
            f.rod(at(.027),at(.038),.123*radius,'black',9)
            for j in range(6):
                a=TAU*j/6
                f.beam((x+.251*radius*cos(a),at(.015)[1],z+.251*radius*sin(a)),
                       (x+.531*radius*cos(a+.147),at(.015)[1],z+.531*radius*sin(a+.147)),
                       .018,.021,'silver')
                u,v=x+.211*radius*cos(a),z+.211*radius*sin(a)
                f.rod((u,at(.03)[1],v),(u,at(.039)[1],v),.008,'hinge',5)


def _chock(f,x,y,r,ground,w,k):
    out=[]
    # One wedge each side of the tyre. The service aircraft alone is chocked.
    for j in (-1,1):
        side=[(x+k*r*.843,y+j*w,ground),(x+k*r*.943,y+j*w,ground+.078),
              (x+k*r*1.166,y+j*w,ground+.126),(x+k*r*1.321,y+j*w,ground+.127),
              (x+k*r*1.33,y+j*w,ground)]
        out.append(side[::k])
    f.loft(out,'rescue')
    for d in (-1,1):
        f.box((x+k*1.239*r,y+d*.56*w,ground+.13),(.047,.069,.009),'gasket')


def _landing(f):
    f.group('Landing.Fairings')
    # The airborne unit has flush doors, while both parked aircraft retain
    # the same wheel/ground contact datum as the existing marked landing pads.
    for k in (-1,1):
        f.loft([_rounded(1.681,.926*k,.546,.321,.149,.48),
                _rounded(1.663,.968*k,.82,.526,.2,.597),
                _rounded(1.519,.987*k,1.061,.572,.234,.81),
                _rounded(1.572,.945*k,.741,.492,.169,.913)],'silver')
        f.pill(1.672,1.008*k,.531,.51,.345,.079,.12,'frame')
        f.beam((1.048,1.164*k,.793),(1.91,1.192*k,.824),.043,.038,'claret')
        f.rod((1.263,1.226*k,.792),(1.263,1.254*k,.792),.047,'nav',8)
    f.pill(-2.51,0,.534,.89,.468,.191,.151,'silver')
    if not f.parked:
        for k in (-1,1):
            f.pill(1.677,.992*k,.465,.638,.402,.121,.116,'foil')
            f.pill(1.682,1.004*k,.406,.573,.321,.036,.11,'hinge')
        f.pill(-2.582,0,.47,.804,.388,.103,.104,'frame')
        return
    f.group('Landing.Nose')
    for k in (-1,1):
        _wheel(f,-2.735,.129*k,.262,.084,-.023)
    f.rod((-2.735,-.27,.229),(-2.735,.27,.229),.045,'hinge',9)
    f.rod((-2.735,0,.229),(-2.489,0,.732),.074,'alloy',9)
    f.rod((-2.636,0,.397),(-2.438,0,.808),.089,'frame',9)
    f.rod((-2.731,0,.238),(-2.662,0,.387),.038,'nickel',8)
    for k in (-1,1):
        f.beam((-2.737,.249*k,.244),(-2.471,.206*k,.534),.05,.056,'alloy')
        if f.hero:
            _chock(f,-2.735,0,.262,.0,.251,k)
    for k in (-1,1):
        f.group('Landing.Main.'+('N' if k>0 else 'S'))
        x,y=1.819,1.159*k
        _wheel(f,x,y,.294,.115,.036)
        f.rod((x,y-.182,.319),(x,y+.182,.319),.063,'machined',9)
        lower=(x,1.*k,.319)
        upper=(1.443,.822*k,.872)
        f.rod(lower,upper,.064,'nickel',9)
        f.rod(_lerp(lower,upper,.34),upper,.102,'hinge',9)
        f.rod(_lerp(lower,upper,.283),_lerp(lower,upper,.391),.114,'black',9)
        f.beam(lower,(1.025,.914*k,.726),.094,.079,'frame')
        f.beam((1.816,1.305*k,.317),(1.865,1.221*k,.724),.053,.047,'hinge')
        if f.hero:
            f.path([lower,(1.683,.927*k,.516),(1.634,.887*k,.595),
                    (1.469,.861*k,.618),(1.282,1.08*k,.712)],.022,.023,'gasket')
            for j in (-1,1):
                _chock(f,x,y,.294,.036,.157,j)


def _service(f):
    f.group('Body.Fittings')
    for k in (-1,1):
        # Hinged nose hatch, two windshield wipers parked at the rain gutter
        # and temperature probes on the cheek below the cockpit.
        _across(f,k,-4.028,-3.642,-.718,.014,'gasket',5,.015)
        _upright(f,k,-4.024,-.72,-.335,.016,'claret',5,.018)
        a=_skin(-3.815,-.196,k,.046)
        b=_skin(-3.401,.114,k,.055)
        f.path([_skin(u,-.196+(u+3.815)*.747,k,.057)
                for u in _strip(-3.815,-3.401,5)],.029,.031,'hinge')
        f.path([_skin(-3.401+.095*t,.114+t,k,.058)
                for t in _strip(-.231,.52,9)],.025,.029,'gasket')
        f.rod((a[0],a[1]-.033*k,a[2]),(a[0],a[1]+.029*k,a[2]),.043,'sump',9)
        f.rod((b[0],b[1]+.016*k,b[2]),(b[0],b[1]+.046*k,b[2]),.027,'machined',7)
        p=_skin(-3.295,-.448,k,.013)
        q=(p[0]-.16,p[1]+.132*k,p[2]-.06)
        f.rod(p,q,.043,'alloy',7)
        f.rod(q,(q[0]-.205,q[1],q[2]),.013,'silver',6)
        f.pill(-2.75,1.36*k,1.215,.267,.106,.094,.042,'black')
        f.beam((-2.654,1.357*k,1.204),(-2.537,1.192*k,1.247),.056,.077,'silver')
        f.rod((-2.851,1.36*k,1.215),(-2.902,1.36*k,1.215),.033,'mirror',7)
        # Rear dorsal thermal outlet, micro-louvres aligned to the mould.
        for a in (1.166,1.927):
            _upright(f,k,a,.892,1.284,.012,'hinge',6,.014)
        for j in range(6):
            x=1.247+j*.114
            _upright(f,k,x,.964,1.231,.047,'black',6,.011)
            _upright(f,k,x+.019,.985,1.222,.012,'machined',6,.018)
        if f.hero:
            for x in (-2.141,2.278,3.331):
                for j in range(5):
                    t=-.767+j*.117
                    p,q=_skin(x,t,k,.018),_skin(x,t,k,.029)
                    f.rod(p,q,.013,'machined',6)
            for x in (-.94,.94):
                for j in range(4):
                    t=.796+j*.096
                    f.rod(_skin(x,t,k,.009),_skin(x,t,k,.022),.014,'hinge',7)
            for j in range(5):
                u=-2.427+.165*j
                f.path([_skin(u+.125*t,-.683+.218*t,k,.02)
                        for t in (0.,.5,1.)],.035,.027,'claret')
            # Jamb latch hooks are on the side frames, not across the aisle.
            if k>0:
                for i in (-1,1):
                    for z in (.842,1.597):
                        f.box((i*.781,1.291,z),(.091,.075,.112),'black')
                        f.rod((i*.748,1.309,z-.041),(i*.748,1.309,z+.042),.012,'nickel',7)
                f.path([_point(u,.739,1,-.071,True) for u in _strip(-.493,.493,6)],
                       .039,.054,'led')
    # Flush dorsal aerial with its rear position light.
    f.loft([_rounded(.818,0,.644,.279,.124,2.966),
            _rounded(.82,0,.587,.257,.113,3.051),
            _rounded(.867,0,.417,.178,.076,3.11),
            _rounded(.906,0,.219,.116,.053,3.134)],'silver')
    f.pill(.953,0,3.137,.102,.091,.024,.038,'orange')
    if f.hero:
        f.group('Cabin.Trim')
        # Etched cabin-floor strips and fasteners are below the clear walkway.
        for i in (-1,1):
            for j in range(7):
                v=.119+j*.153
                f.rod((i*.603,v,FLOOR+.004),(i*.603,v,FLOOR+.009),.012,'nickel',6)
            for j in range(3):
                v=1.369+j*.173
                f.rod((i*.666,v,FLOOR+.001),(i*.666,v,FLOOR+.009),.017,'hinge',7)
        for x in (.817,-.921):
            f.box((x,-1.156,1.11),(.169,.077,.133),'seat')
            f.box((x,-1.103,1.113),(.105,.037,.077),'black')
            f.box((x,-1.083,1.12),(.082,.009,.012),'map')
        # Seat-back pockets and latch buckles visible beyond the stair.
        f.pill(-1.223,0,1.402,.144,.436,.361,.044,'seat')
        f.box((-1.148,0,1.455),(.028,.393,.177),'ceramic')
        for j in range(3):
            f.box((-1.131,-.058+.054*j,1.458),(.008,.018,.083-.014*j),'map')
        for k in (-1,1):
            f.pill(.939,.796*k,1.216,.248,.094,.08,.041,'umber')
            f.rod((1.016,k*.849,1.188),(1.016,k*.849,1.248),.017,'nickel',7)


def taxi(s,name,x,y,z,colour='wk_rubine',cargo=False):
    """Replacement passenger branch of west.taxi; cargo remains in west.py.

    The caller retains its original colour argument for the service vehicles.
    Aircraft A, B and C share red/silver carrier colours and different hull IDs.
    """
    if cargo:
        return False
    _palette(s)
    f=_Air(s,name,x,y,z)
    _fuselage(f)
    _passenger_hatch(f)
    _livery(f)
    _lining(f)
    _flightdeck(f)
    for i in (-1,1):
        for k in (-1,1):
            _duct(f,i,k)
    _tail(f)
    _landing(f)
    _service(f)
    if f.hero:
        s.camera('03.WK03_ElectricTaxi',f.p((-8.17,-9.22,7.68)),
                 f.p((.03,.11,1.52)),lens=30.5)
        s.camera('03.WK03_BoardCabin',f.p((-.29,2.09,1.987)),
                 f.p((.46,-.327,1.559)),lens=19.7)
    print('WK harbour taxi',name,'triangle estimate',f.nt,flush=True)
    return True
