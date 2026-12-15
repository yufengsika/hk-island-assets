"""Harbour works for NICHAO HK2077 2.0. Metres, Z up. Geometry only.

Georeferenced Pier 7 envelope. Ferry and new infrastructure are original
interpretations of plates 08–10. No baked frames, external textures or fonts.
"""
from math import sin, cos, pi, atan2, hypot, sqrt, radians

TAU = 2 * pi
IV, JA, FE, RN = 'vh_ivory', 'vh_jade', 'vh_ferry', 'vh_ruby'
LT, LT2, CR, SA, AM = 'vh_redlight', 'vh_cabin', 'vh_crane', 'vh_fabric', 'vh_ochre'
BR, AL, AQ, CO, TI = 'vh_rust', 'vh_alloy', 'vh_pressureglass', 'vh_coal', 'vh_titanium'


def _materials(s):
    for name, colour, metal, rough in [
        (IV, '#E1D9B7', .12, .42), (JA, '#185049', .32, .52),
        (FE, '#15654F', .29, .44), (RN, '#B72625', .47, .36),
        (CR, '#E5AC29', .42, .42), (SA, '#D8552F', .02, .83),
        (AM, '#E18922', .41, .47), (BR, '#824737', .63, .66),
        (AL, '#9BAFB0', .7, .26), (CO, '#22333E', .52, .57),
        (TI, '#596E78', .75, .32), ('vh_solar', '#19304A', .49, .22),
        ('vh_fruit', '#CC8F42', 0, .62), ('vh_foliage', '#486E48', 0, .78),
        ('vh_canopy', '#B23728', .03, .75), ('vh_turquoise', '#366F75', .25, .38)
    ]:
        s.mat(name, colour, metal=metal, rough=rough)
    s.mat(LT, '#FF3628', emit=2.8, rough=.33)
    s.mat(LT2, '#F7C889', emit=.79, rough=.44)
    s.mat(AQ, '#489790', rough=.14, alpha=.13)


class _Frame:
    """Rotate subassemblies without separating the world anchors from the meshes."""
    def __init__(self, s, centre, yaw=0):
        self.s, self.o, self.yaw = s, centre, yaw
        self.c, self.t = cos(yaw), sin(yaw)

    def p(self, x, y, z):
        return (self.o[0] + self.c*x - self.t*y,
                self.o[1] + self.t*x + self.c*y, self.o[2] + z)

    def child(self, x, y, z=0, a=0):
        return _Frame(self.s, self.p(x, y, z), self.yaw+a)

    def g(self, name):
        self.s.group('VH.' + name)

    def cam(self, name, eye, target, lens):
        self.s.camera(name, self.p(*eye), self.p(*target), lens=lens)

    def box(self, x, y, z, w, d, h, m, a=0):
        self.s.box(self.p(x, y, z), (w, d, h), m, yaw=self.yaw+a)

    def rod(self, a, b, r, m, n=8):
        self.s.rod(self.p(*a), self.p(*b), r, m, n=n)

    def pole(self, x, y, z0, z1, r, m, n=8):
        self.rod((x, y, z0), (x, y, z1), r, m, n)

    def beam(self, a, b, w, h, m):
        self.s.beam(self.p(*a), self.p(*b), w, h, m)

    def ball(self, x, y, z, rx, ry, rz, m, n=8):
        self.s.ball(self.p(x, y, z), (rx, ry, rz), m, n=n)

    def face(self, points, m):
        self.s.face([self.p(*p) for p in points], m)

    def loft(self, layers, m, cap=True):
        self.s.loft([[self.p(*p) for p in raw] for raw in layers], m, cap=cap)

    def slab(self, pts, z0, z1, m):
        self.s.slab([self.p(x, y, 0)[:2] for x,y in pts], self.o[2]+z0, self.o[2]+z1, m)

    def clipped(self, x, y, z0, z1, w, d, c, m):
        a, b = w/2, d/2
        self.slab([(x+i,y+j) for i,j in
                   [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),
                    (-a+c,b),(-a,b-c),(-a,-b+c)]], z0, z1, m)

    def rim(self, x, y, z, r, size, m, n=14, axis='y', aspect=1):
        """Open ring in axial section. Every face is a real sloped facet."""
        def at(t):
            u, v = r*cos(t), r*sin(t)*aspect
            if axis == 'x':
                return (x,y+u,z+v)
            if axis == 'z':
                return (x+u,y+v,z)
            return (x+u,y,z+v)
        for i in range(n):
            self.beam(at(i*TAU/n), at((i+1)*TAU/n), size, size, m)

    def rail(self, a, b, mat='silver', spacing=2.4, height=1.04, twin=False):
        x, y, z = a
        dx, dy, dz = (b[i]-a[i] for i in range(3))
        steps = max(1, int(hypot(dx,dy)/spacing + .5))
        for i in range(steps+1):
            self.box(x+i*dx/steps,y+i*dy/steps,z+i*dz/steps+height/2,
                     .055,.055,height,mat)
        for h in ([height, height*.49] if twin else [height]):
            self.beam((x,y,z+h),(b[0],b[1],b[2]+h),.069,.069,mat)


def _train(f, first, count, pitch, prefix, cabin_detail):
    """Along X. Roof crowns, skirts, open luminous passenger bays and tapered cabs."""
    outline = [(-1.28,.40),(1.28,.40),(1.60,.76),(1.60,3.06),
               (1.42,3.52),(1.04,3.69),(-1.04,3.69),(-1.42,3.52),
               (-1.60,3.06),(-1.60,.76)]
    for i in range(count):
        f.g(prefix+'.Car_%02d' % (i+1))
        g = f.child(first+i*pitch,0)
        half = pitch*.5-.23
        sections = [(-half,.97),(-half+.35,1),(half-.35,1),(half,.97)]
        g.loft([[(x, y*k, z) for y,z in outline] for x,k in sections], 'silver')
        g.box(0,0,.36,pitch-1.6,2.23,.5,CO)
        for a in (-1,1):
            g.box(a*half*.51,0,3.76,half*.54,1.86,.18,TI)
            for j in range(3):
                g.box(a*half*.51+(j-1)*.91,0,3.86,.54,1.63,.035,CO)
            g.box(a*(half-1.95),0,.25,2.5,2.45,.59,CO)
            for t in (-1,1):
                x = a*(half-1.95) + t*.78
                g.rod((x,-1.28,.24),(x,1.28,.24),.256,'rubber',10)
        for side in (-1,1):
            g.box(0,side*1.61,2.31,2*half-.58,.035,1.38,'dark')
            g.box(0,side*1.61,1.46,2*half-.45,.021,.16,RN)
            g.box(0,side*1.608,3.039,2*half-.4,.022,.067,RN)
            for n in range(9):
                dx = (2*half-.92)/9
                x = dx*(n-4)
                is_door = n in (1,4,7)
                if is_door:
                    g.box(x,side*1.642,1.879,dx-.31,.047,2.32,AL)
                    g.box(x,side*1.671,1.881,.055,.04,2.32,'dark')
                    for k in (-1,1):
                        g.box(x+k*dx*.20,side*1.679,2.307,dx*.31,.032,1.004,LT2)
                    g.box(x,side*1.681,1.46,dx-.31,.028,.16,RN)
                    g.box(x,side*1.681,.71,dx-.35,.081,.06,CR)
                else:
                    g.box(x,side*1.642,2.307,dx-.25,.047,1.029,LT2)
                    g.box(x,side*1.671,2.332,.038,.029,1.073,'dark')
                    if cabin_detail and side==1:
                        for k in (-1,1):
                            if (i+n+k)%4:
                                xx = x + k*(.22+.055*((n+2*i)%3))
                                top = 2.2 + ((n+2*i+k)%4)*.094
                                g.box(xx,1.675,(1.79+top)/2,.31,.025,top-1.79,CO)
                                g.rod((xx,1.66,top+.068),(xx,1.707,top+.068),.117,CO,9)
        if i+1<count:
            for j in range(5):
                g.box(half+.046+j*.092,0,1.93,.092,2.88-.08*(j%2),3.04,'rubber' if j%2 else TI)
        for direction in (-1,1):
            if (i==count-1 and direction==1) or (i==0 and direction==-1):
                h = g.child(direction*half,0,0,0 if direction==1 else pi)
                h.loft([[(x,y*k,.47+(z-.47)*u) for y,z in outline]
                        for x,k,u in [(0,.97,1),(.48,.94,.968),(1.3,.76,.74)]], AL)
                h.beam((.60,0,3.155),(1.37,0,1.95),2.26,.15,'black')
                for side in (-1,1):
                    h.rod((1.26,side*.84,1.13),(1.36,side*.84,1.13),.146,
                          LT if direction==1 else 'light',12)
                h.box(1.32,0,1.44,.07,2.09,.165,RN)


def _ferry(p):
    """Independent double-ended hull with shear, belt strakes and open decks."""
    f=p.child(9,66,0,radians(-17))
    f.g('08.Ferry.01_Hull_keel')
    # Continuous convex waterlines, following stations from aft to forward.
    stations=[(-1,.045),(-.985,.26),(-.94,.51),(-.84,.74),(-.70,.9),
              (-.44,.982),(0,1),(.44,.982),(.70,.9),(.84,.74),
              (.94,.51),(.985,.26),(1,.045)]
    def shell(dx,dy,z,sheer=0):
        side=[(x*dx,-y*dy,z+sheer*abs(x)**3) for x,y in stations]
        return side+[(x,-y,z) for x,y,z in reversed(side)]
    def strake(a,b,m):
        f.loft([shell(*a),shell(*b)],m)
    f.loft([shell(14,.55,-2.24),shell(15.8,2.02,-1.81),
            shell(16.53,3.59,-1.12),shell(17.14,4.05,-.36)],BR)
    strake((17.14,4.05,-.36),(17.47,4.52,.21,.12),CO)
    strake((17.47,4.52,.21,.12),(17.79,4.94,1.51,.21),FE)
    strake((17.86,5.05,1.5,.21),(17.88,5.05,1.78,.21),'rubber')
    strake((17.83,4.96,1.78,.21),(17.73,4.89,2.01,.17),FE)
    strake((17.73,4.89,2.01,.17),(17.68,4.87,2.09,.17),IV)
    f.box(0,0,-2.16,24,.48,.34,CO)
    for a in (-1,1):
        f.box(16.1*a,0,-1.37,1.3,.18,1.46,TI)
        f.rod((13*a,0,-1.49),(15.65*a,0,-1.49),.153,'brass')
        for k in range(3):
            t=TAU*k/3
            f.beam((15*a,0,-1.49),(15.25*a,.65*cos(t),-1.49+.65*sin(t)),.125,.275,'brass')
    f.g('08.Ferry.02_Rubbing_strakes')
    for side in (-1,1):
        for k in (-12,-9,-5,0,5,9,12):
            y=side*(5.10-.45*(abs(k)/12)**2.6)
            f.rim(k,y,1.25,.455,.21,'rubber',12)
            f.rod((k,y,1.74),(k+.13,y-side*.38,2.20),.053,'wood')
        for x in (-15.0,-13.1,13.1,15.0):
            f.box(x,side*1.86,2.274,.28,.36,.35,CO)
            f.box(x,side*1.86,2.485,.51,.41,.09,TI)
    f.g('08.Ferry.03_Promenades')
    strake((16.09,4.75,4.35,.13),(16.11,4.77,4.58,.13),IV)
    strake((16.17,4.78,4.58,.13),(16.17,4.78,4.66,.13),JA)
    strake((15.69,4.67,6.87,.14),(15.72,4.71,7.06,.14),IV)
    strake((15.76,4.74,7.04,.14),(15.75,4.71,7.14,.14),FE)
    f.loft([shell(15.62,4.6,7.14,.14),shell(14.88,3.3,7.32,.04),
            shell(14.49,.55,7.42)],IV)
    for deck in range(2):
        m,z=(FE,2.09) if deck==0 else (IV,4.66)
        w=4.47-deck*.13
        for side in (-1,1):
            for i in range(-7,8):
                x=1.70*i
                y=side*(w-.57*(x/12)**4)
                f.box(x,y,z+1.17,.117,.13,2.37,m)
                if i<7:
                    x2=x+1.70
                    y2=side*(w-.57*(x2/12)**4)
                    f.beam((x,y,z+.34),(x2,y2,z+.34),.116,.68,m)
                    f.beam((x,y,z+.691),(x2,y2,z+.691),.168,.064,'wood')
                    f.beam((x,y,z+2.09),(x2,y2,z+2.09),.15,.32,m)
                    f.beam((x,y,z+1.84),(x2,y2,z+1.84),.083,.055,'brass')
            for i in (-5,-2,2,5):
                f.rim(i*1.7,side*(w+.054-.57*(i*1.7/12)**4),z+.68,.347,.12,
                      RN if i%2 else AM,12)
                for k in (-1,1):
                    f.box(i*1.70+k*.34,side*(w+.054-.57*(i*1.7/12)**4),z+.68,.143,.139,.099,IV)
            f.rail((-10.2,side*3.66,z),(10.2,side*3.66,z),'brass',3.3,.96)
            for x in range(-9,10,2):
                f.box(x,2*side,z+.40,.54,2.44,.114,'wood')
                f.box(x+.253,2*side,z+.71,.089,2.44,.555,'wood')
                f.box(x,2*side,z+.19,.35,1.82,.38,JA)
                f.box(x,2*side,z+2.17,1.21,.22,.085,'light')
        for side in (-1,1):
            g=f.child(side*13.36,0,z,pi if side<0 else 0)
            g.clipped(0,0,.055,1.05,2.91,6.0,.75,m)
            g.clipped(0,0,1.05,2.07,2.855,5.94,.75,'glass')
            g.clipped(0,0,2.07,2.33,3.03,6.09,.80,m)
            for y in (-2.19,-1.055,0,1.055,2.19):
                g.box(1.44,y,1.56,.101,.081,1.10,m)
            for y in (-2.97,2.97):
                g.box(0,y,1.56,.095,.139,1.08,m)
            g.box(1.47,0,1.03,.13,4.34,.09,'wood')
            g.rail((1.65,-2.14,.103),(1.65,2.14,.103),m,1.03,.83,True)
    f.g('08.Ferry.04_Funnel_bridge_rig')
    for x in (-11.80,11.80):
        h=f.child(x,0,0,pi if x<0 else 0)
        h.clipped(0,0,7.25,8.10,3.42,5.12,.64,IV)
        h.clipped(0,0,8.10,9.11,3.37,5.1,.63,'glass')
        h.clipped(0,0,9.11,9.36,3.81,5.66,.79,JA)
        h.clipped(0,0,9.35,9.41,3.85,5.70,.79,IV)
        for y in (-1.91,-.96,0,.96,1.91):
            h.box(1.70,y,8.60,.129,.103,1.05,IV)
        for side in (-1,1):
            for xx in (-1,0,1):
                h.box(xx,2.55*side,8.60,.09,.11,1.04,IV)
            h.rail((-2.1,3*side,7.25),(1.9,3*side,7.25),IV,1.22,.81,True)
        h.pole(0,0,9.39,12.03,.062,IV)
        h.rod((0,-.94,10.33),(0,.94,10.33),.064,IV)
        h.pole(0,0,11.98,12.24,.107,'light')
        h.rod((0,0,11.74),(-7.81,0,12.93),.023,CO,6)
    f.pole(0,0,7.25,10.38,1.059,IV,20)
    f.pole(0,0,10.36,11.15,1.064,CO,20)
    f.pole(0,0,11.13,11.23,1.126,'black',20)
    f.pole(0,0,11.22,11.26,.85,'rubber',20)
    for side in (-1,1):
        f.pole(side*4,0,7.37,13.11,.076,IV)
        f.pole(side*4,0,13.11,13.37,.133,LT)
        f.box(0,side*2.54,7.58,6.3,.96,.676,AL)
        for j in range(8):
            f.box((j-3.5)*.77,side*2.54,7.924,.56,.77,.039,JA)
        for y in (-2.65,2.65):
            f.rod((4*side,0,12.99),(6.59*side,y,7.28),.023,CO,6)
        f.rail((-9.3,3.6*side,7.20),(9.3,3.6*side,7.20),IV,1.62,.79,True)
    f.cam('08b.Ferry', (32,39,7.2), (1,0,5.2), 44)


def _arcade(f, width, count, z, h, gates=()):
    """Extruded masonry spandrels with actual air below the springing."""
    bay = width/count
    for i in range(count+1):
        x = -width/2 + i*bay
        f.box(x,0,z+(h-1.47)/2,.49,.67,h-1.47,IV)
        f.box(x,0,z+.35,.65,.78,.71,JA)
        f.box(x,0,z+h-1.52,.72,.87,.25,IV)
    for i in range(count):
        x=-width/2+(i+.5)*bay
        def edge(j):
            t=pi*j/10
            return x+(bay-.47)*.5*cos(t), z+h-1.47+1.17*sin(t)
        for j in range(10):
            a,b=edge(j),edge(j+1)
            f.loft([[(u,y,w) for u,w in (a,(a[0],z+h),(b[0],z+h),b)]
                    for y in (-.29,.29)],IV)
        if i in gates:
            # The two street openings share the new sloping structural sill.
            f.box(x,0,z+h-.33,2.11,.72,.29,JA)
        else:
            f.box(x,0,z+.287,bay-.48,.16,.572,JA)
            f.rail((x-bay/2+.22,0,z+.52),(x+bay/2-.22,0,z+.52),IV,1.35,.59)
        f.box(x,-.95,z+h-.235,1.41,.31,.116,'light')
    f.box(0,0,z+h+.055,width+.68,.93,.18,JA)


def _shore_link(f,width,ys,exit_z,piles,wall):
    """Fixed, pile-supported threshold from the 4.1 mPD street over the quay.

    f is centred on the walkway with +Y seaward. The central steel plate
    clears the existing 4.308 mPD cap. Rubber bearings follow the surveyed
    angle of the seawall, independently of the direction of travel.
    """
    start,crest,lip,end=ys
    half=width*.5
    street,high=4.112,4.430
    def section(y,lo,hi):
        return [(-half,y,lo),(half,y,lo),(half,y,hi),(-half,y,hi)]
    # A wedge on grade, a thin bridge over the existing quay, and an apron
    # pitching down to the hinge. No new retaining wall or duplicated land.
    f.loft([section(start,4.1,street),section(crest,4.1,high)],'concrete')
    f.loft([section(crest,4.328,high),section(lip,4.328,high)],TI)
    f.loft([section(lip,4.328,high),section(end,exit_z-.102,exit_z)],AL)
    for a,b in zip(wall,wall[1:]):
        f.beam((*a,4.318),(*b,4.318),.54,.020,'rubber')
    def level(y):
        return high+(exit_z-high)*(y-lip)/(end-lip)
    # The underside of the launch apron follows the slope onto a full-depth
    # crosshead. Piles sit wholly outside the retained seawall.
    support=end-.76
    f.loft([section(y,3.365,level(y)-.102) for y in (support-.32,support+.32)],
           'concrete')
    for x in piles:
        f.pole(x,support,-36.2,3.08,.359,'concrete',10)
        f.pole(x,support,-.69,1.56,.401,JA,10)
        f.pole(x,support,3.055,3.365,.435,TI,12)
        f.box(x,support,3.298,.937,.731,.134,'steel')
    route=[(start,street),(crest,high),(lip,high),(end,exit_z)]
    for sign in (-1,1):
        x=sign*(half-.151)
        for (y,z),(v,w) in zip(route,route[1:]):
            f.beam((x,y,z+.057),(x,v,w+.057),.212,.114,JA)
            for h in (.568,1.109):
                f.rod((x,y,z+h),(x,v,w+h),.045,AL)
            for t in (0.,.5):
                f.pole(x,y+(v-y)*t,z+(w-z)*t,z+(w-z)*t+1.108,.046,TI)
            # Contrasting side strips leave the centre of both lanes clear.
            sx=x-sign*.312
            f.beam((sx,y,z+.008),(sx,v,w+.008),.096,.015,CR)
        f.pole(x,end,exit_z,exit_z+1.109,.046,TI)
        f.box(x,crest,high+.847,.116,.18,.164,LT2)


def _pier(p):
    p.g('08.P7.01_Foundation')
    # Retain the measured 28.07 x 77.91 footprint. Replace only the centre
    # of its southernmost 2.85 m with the sloping stone sill of the portal.
    south,north,join,half=-38.955,38.955,-36.105,6.28
    p.box(0,(north+join)*.5,3.68,28.07,north-join,.84,'concrete')
    for sign in (-1,1):
        p.box(sign*(14.035+half)*.5,(south+join)*.5,3.68,14.035-half,join-south,.84,'concrete')
    for i in range(11):
        y=(i-5)*7.48
        p.box(0,y,2.91,27.48,1.34,.72,CO)
        for x in (-12.92,-5.1,5.1,12.92):
            p.pole(x,y,-36.2,2.65,.58,'concrete',10)
            p.pole(x,y,-.56,1.48,.624,JA)
        for side in (-1,1):
            p.box(side*13.77,y,1.54,.661,.88,4.55,'rubber')
    for side in (-1,1):
        for y in (-32,-16,0,16,32):
            p.pole(side*14.8,y,-36.2,4.4,.475,'wood')
            p.pole(side*14.8,y,3.82,4.51,.50,IV)
    p.g('08.P7.01b_Quay_approach')
    # Transform of the 167.226,184.697 to 208.126,167.983 quay segment
    # into the local pier axes. The two portal edges meet the wall obliquely.
    bearings=[(x,-42.37781453-.126822*x) for x in (-6.04,6.04)]
    crest_end=-40.535
    sill=4.43+(4.10-4.43)*(south-crest_end)/(join-crest_end)
    _shore_link(p,half*2,(-48.76,-44.255,crest_end,south),sill,
                (-5.03,-1.82,1.82,5.03),bearings)
    p.loft([[(-half,y,3.26),(half,y,3.26),(half,y,z),(-half,y,z)]
            for y,z in ((south,sill),(join,4.1))],'concrete')
    for sign in (-1,1):
        # Recessed shoe plates and threshold edge markers on each side of
        # the centre post. Their crowns follow the ramp, avoiding a high lip.
        x=sign*3.286
        y=-37.98
        def sill_plate(u,v,w,d,h,mat):
            rows=[]
            for t in (v-d*.5,v+d*.5):
                z=4.1+(sill-4.1)*(join-t)/(join-south)
                rows.append([(u-w*.5,t,z-.004),(u+w*.5,t,z-.004),
                             (u+w*.5,t,z+h),(u-w*.5,t,z+h)])
            p.loft(rows,mat)
        sill_plate(x,y,5.762,.217,.014,AL)
        sill_plate(x,y-.146,5.762,.058,.012,CR)
        for j in range(8):
            sill_plate(x+(j-3.5)*.662,y-.31,.46,.114,.009,TI)
    p.g('08.P7.02_Arcades')
    for side in (-1,1):
        for z,h in ((4.10,4.02),(8.36,4.39)):
            _arcade(p.child(0,37.98*side,0,0 if side>0 else pi),26.54,4,z,h,
                    (1,2) if side<0 and z<6 else ())
            _arcade(p.child(13.28*side,0,0,-side*pi/2),75.94,11,z,h)
    p.box(0,0,8.23,27.69,76.99,.26,IV)
    p.box(0,0,12.86,27.76,77.34,.24,IV)
    p.g('08.P7.03_Island_ticket_hall')
    for z in (4.10,8.36):
        for y in (-22,-13,-4,5,14,23):
            for x in (-7.6,7.6):
                p.pole(x,y,z,z+4.46,.216,IV)
                p.pole(x,y,z,z+.79,.253,JA)
                for j in (-1,1):
                    p.box(x+j*1.19,y,z+.43,1.12,4.67,.17,'wood')
                    p.box(x+j*1.55,y,z+.664,.13,4.67,.55,JA)
                    p.box(x+j*1.19,y,z+.19,.62,3.63,.39,CO)
        for x in (-4.42,4.42):
            p.clipped(x,-24,z,z+1.06,3.87,6.09,.32,JA)
            p.clipped(x,-24,z+1.06,z+2.91,3.76,6.0,.29,'clear')
            p.clipped(x,-24,z+2.90,z+3.44,4.06,6.2,.4,JA)
            p.box(x,-27.106,z+3.119,3.19,.135,.195,LT2)
        for i in range(-5,6):
            x=i*1.28
            p.box(x,-16.2,z+.49,.45,1.48,.98,AL)
            p.box(x,-16.65,z+1.02,.31,.365,.09,'cyan')
            p.box(x,-16.955,z+.71,.272,.047,.172,'cyan')
    p.g('08.P7.04_Green_hip_roof')
    for i in (-1,1):
        for j in (-1,1):
            p.beam((i*6.86,0,15.73),(i*6.86+j*6.97,0,12.95),77.62,.17,JA)
            for k in range(-14,15):
                p.beam((i*6.86,k*2.69,15.79),
                       (i*6.86+j*6.97,k*2.69,13.03),.097,.13,FE)
        p.box(i*6.86,0,15.78,.32,77.65,.26,JA)
        p.loft([[(i*6.86-6.9,y,12.98),(i*6.86+6.9,y,12.98),(i*6.86,y,15.74)]
                for y in (-38.52,38.52)],IV)
    for sign in (-1,1):
        a=p.child(0,37.88*sign,0,pi if sign<0 else 0)
        a.box(0,0,14.15,6.67,1.78,2.75,IV)
        a.loft([[(x,y,z) for x,z in ((-3.35,15.49),(3.35,15.49),(0,16.95))]
               for y in (-.89,.89)],IV)
        for j in (-1,1):
            a.beam((0,0,17.00),(j*3.65,0,15.47),2.15,.178,JA)
        a.rod((0,.86,14.93),(0,1.00,14.93),1.19,JA,24)
        a.rod((0,.99,14.93),(0,1.04,14.93),1.01,LT2,24)
        for j in range(12):
            t=TAU*j/12
            a.beam((.79*cos(t),1.059,14.93+.79*sin(t)),
                   (.91*cos(t),1.059,14.93+.91*sin(t)),.049,.05,JA)
        a.beam((0,1.06,14.93),(.17,1.06,15.69),.065,.08,CO)
        a.beam((0,1.06,14.93),(-.49,1.06,14.73),.072,.09,CO)


def _hub(p):
    p.g('08.Transfer.01_Rakers')
    for x in (-18.26,18.26):
        for y in (-31,-4,22):
            p.clipped(x,y,-36.2,3.85,5.86,6.6,.87,'concrete')
            p.clipped(x,y,3.85,24.1,4.15,4.8,.69,CO)
            for dx in (-1.83,1.83):
                p.box(x+dx,y,13.86,.31,4.36,19.97,TI)
            for s in (-1,1):
                p.beam((x,y+s*1.71,11.7),(x,y+s*9.18,23.89),1.88,1.79,TI)
                p.beam((x,y+s*1.95,12.05),(x,y+s*9.61,24),.61,.57,RN)
            p.box(x,y,19.68,4.5,5.62,1.03,TI)
        p.box(x,-4,24.56,3.49,73.48,2.05,'steel')
        p.box(x,-4,23.76,3.11,73.68,.419,AL)
    for i in range(9):
        y=-35+8*i
        for z in (23.4,26.85):
            p.box(0,y,z,43.95,1.11,.63,TI)
        for j in range(10):
            a=23.45 if j%2 else 26.94
            p.beam((-21.5+j*4.3,y,a),(-17.2+j*4.3,y,50.34-a),.58,.53,'steel')
        for x in (-10.5,10.5):
            p.box(x,y,23.35,5.37,.4,.158,LT2)
    p.g('08.Transfer.02_Triangular_concourse')
    p.clipped(0,-3.7,27.1,27.82,44.71,73.25,4.9,'steel')
    p.clipped(0,-3.7,27.82,28.19,44.77,73.35,5.1,AL)
    p.clipped(0,-3.7,33.98,34.6,44.78,73.61,5.6,TI)
    p.clipped(0,-3.7,34.62,35.18,44.64,73.31,5.6,RN)
    for side in (-1,1):
        for i in range(9):
            y=-31.7+7.0*i
            x=side*21.6
            p.box(x,y,31.09,.38,.52,5.82,CO)
            p.box(x,y,29.43,.446,.485,.21,LT2)
            if i<8:
                p.box(x,y+3.5,31.09,.098,6.90,5.75,'clear')
                p.beam((x,y,28.3),(x,y+7,33.97),.22,.29,TI)
                p.box(x*.92,y+3.5,33.83,.32,4.95,.162,'light')
        p.box(0,-3.7+35.99*side,31.10,33.34,.125,5.77,'clear')
        for i in range(-5,6):
            x=i*3.29
            p.box(x,-3.7+36.02*side,31.03,.19,.34,5.94,TI)
            p.box(x,-3.7+34.6*side,33.8,2.65,.24,.138,LT2)
    for x in (-18,18):
        for y in (-28,-12):
            p.clipped(x,y,34.72,42.27,4.29,5.08,.67,CO)
            for sign in (-1,1):
                p.beam((x,y,36.15),(x+sign*5,y,42.14),1.25,1.4,TI)
    p.g('08.Transfer.03_Skyline_seven')
    p.clipped(-10,15.85,26.18,58.95,18.75,19.43,2.03,CO)
    p.clipped(-10,15.85,58.95,60.26,19.01,19.65,2.32,RN)
    p.clipped(-10,15.85,60.26,62.05,14.21,14.89,2.32,TI)
    p.box(-10,25.69,40.28,14.43,.73,25.11,RN)
    p.box(-10,26.11,40.42,13.51,.18,24.27,'dark')
    for x in (-16.44,-3.57):
        p.box(x,26.33,40.40,.153,.32,23.44,BR)
        for i in range(7):
            p.box(x,26.6,29.52+3.61*i,.43,.35,.39,AL)
    # The numeral is a three dimensional marquee, without raster lettering.
    seven=[(-15.39,49.85),(-4.62,49.85),(-4.62,47.33),(-11.58,30.45),
           (-14.45,30.45),(-7.27,47.23),(-15.39,47.23)]
    for j,(x,z) in enumerate(seven):
        x2,z2=seven[(j+1)%len(seven)]
        for y,d,m in ((26.63,.55,RN),(27.03,.215,LT)):
            p.beam((x,y,z),(x2,y,z2),d,d,m)
    for x in (-13.31,-6.69):
        p.rod((x,25.42,55.99),(x,26.35,55.99),3.0,'black',24)
        p.rim(x,26.49,55.99,2.94,.31,TI,20)
        p.rod((x,26.27,55.99),(x,26.74,55.99),.726,AL,12)
        for i in range(10):
            a=TAU*i/10
            p.beam((x+.51*cos(a),26.47,55.99+.51*sin(a)),
                   (x+2.74*cos(a+.43),26.60,55.99+2.74*sin(a+.43)),.69,.17,TI)
        for j in range(-4,5):
            w=sqrt(2.84**2-(.62*j)**2)
            p.box(x,26.91,55.99+.62*j,w*2,.085,.079,CO)
    for i in (-1,0,1):
        p.box(-10+i*3.69,16,62.48,3.08,10.5,1.12,CO)
        for n in range(9):
            p.box(-10+i*3.69,12+n,63.09,2.76,.67,.19,AL)
    p.g('08.Transfer.04_Twin_lift_rails')
    for x in (4.94,11.06):
        p.clipped(x,19.89,26.72,52.13,5.63,9.17,.58,TI)
        p.box(x,24.52,40.82,4.48,.32,22.49,'black')
        for side in (-1,1):
            p.box(x+side*2.5,25.36,40.03,.438,2.06,24.96,CO)
            p.box(x+side*2.26,26.08,40.23,.141,.146,24.38,AL)
            p.box(x+side*1.36,24.81,40.05,.062,.063,24.39,'silver')
        z=31.05 if x<8 else 42.19
        p.clipped(x,26.18,z,z+1.11,4.45,3.09,.55,CO)
        p.clipped(x,26.18,z+1.11,z+5.17,4.45,3.09,.55,'clear')
        p.clipped(x,26.18,z+5.17,z+5.66,4.45,3.09,.55,RN)
        p.box(x,26.36,z+5.03,3.81,2.41,.21,'light')
        for i in range(-2,3):
            p.box(x+i*.842,27.708,z+3.13,.099,.125,4.22,AL)
        p.box(x,27.79,z+2.81,3.55,.12,.078,TI)
        for i in range(5):
            p.box(x,20.07,52.25+i*.23,4.5,7.66-i*.54,.27,'steel')
    # Pair of enclosed passenger shafts from pavement to interchange.
    p.g('08.Transfer.05_Landside_elevators')
    for x in (-15.7,15.7):
        p.clipped(x,-40.75,-36.2,4.1,7.29,7.54,.78,'concrete')
        p.clipped(x,-40.75,4.1,35.26,6.12,6.14,.7,'clear')
        for dx in (-2.93,2.93):
            for dy in (-2.21,2.21):
                p.box(x+dx,-40.75+dy,19.8,.39,.42,31.32,CO)
        for z in (4.1,8.36,14.9,21.6,28.19,34.96):
            p.clipped(x,-40.75,z-.34,z,6.32,6.54,.76,JA if z<13 else RN)
        p.box(x,-40.75,13.3,5.24,4.92,4.28,TI)
        p.box(x,-43.23,13.3,4.91,.094,3.34,LT2)
        for side in (-1,1):
            p.box(x+side*2.88,-40.75,19.6,.091,3.13,30.97,'steel')
    p.g('08.Transfer.06_Elevated_way')
    for x in (-76,-48,48,76):
        p.clipped(x,-20,-36.2,4.1,6.56,6.92,.99,'concrete')
        p.clipped(x,-20,4.1,41.2,3.88,4.12,.74,TI)
        for side in (-1,1):
            p.beam((x,-20,34.85),(x,-20+side*6.37,42.07),1.93,1.79,CO)
    p.box(0,-20,42.42,166,15.17,.924,TI)
    for side in (-1,1):
        y=-20+side*7.13
        p.box(0,y,40.96,166,.66,.76,'steel')
        p.box(0,y,42.88,166,.52,.25,RN)
        for i in range(42):
            xx=-83+i*(166/42)
            zz=41.04 if i%2 else 42.42
            p.beam((xx,y,zz),(xx+166/42,y,83.46-zz),.29,.31,TI)
        p.rail((-83,y,42.89),(83,y,42.89),AL,3.5,1.28)
        for d in (-.82,.82):
            p.box(0,-20+side*3+d,42.984,166,.141,.225,'silver')
    for i in range(0,165,2):
        p.box(i-82,-20,42.908,.254,9.88,.146,'steel')
    p.box(0,-20,48.86,46.69,17.67,.68,CO)
    p.box(0,-20,49.32,46.22,17.34,.24,RN)
    for x in range(-21,22,7):
        for sign in (-1,1):
            p.box(x,-20+sign*7,45.81,.55,.6,5.84,TI)
            p.box(x,-20+sign*5.8,48.45,5.23,.28,.129,LT2)
    _train(p.child(0,-17,43.12), -58, 4, 18, '08.Train', False)


def _gangway(f, a, b, width, covered=False):
    """Articulated gangways, a pin on each shore, trusses on the longer spans."""
    x,y,z=a
    dx,dy,dz=b[0]-x,b[1]-y,b[2]-z
    length=hypot(dx,dy)
    n = max(1,int(length/5+.5))
    g=f.child(x,y,z,atan2(dy,dx))
    g.beam((0,0,-.21),(length,0,dz-.21),width,.42,IV if covered else TI)
    for j in (0,1):
        t=length*j
        k=dz*j
        if not covered:
            g.rod((t,-width*.59,k-.41),(t,width*.59,k-.41),.43,CO,12)
            g.box(t,0,k+.021,.48,width,.05,CR)
            continue
        g.rod((t,-width*.59,k-.438),(t,width*.59,k-.438),.43,CO,12)
        # Feathered cover at the pin allows a continuous footpath at both ends.
        g.loft([[(t+dx,v,k+dz) for dx,dz in
                 ((-.31,-.024),(.31,-.024),(.31,.006),(.11,.019),
                  (-.11,.019),(-.31,.006))] for v in (-width*.5,width*.5)],CR)
    for sign in (-1,1):
        e=sign*(width/2-.09)
        g.rail((0,e,0),(length,e,dz),IV,2.5,1.23,True)
        if covered:
            g.beam((0,e,3.93),(length,e,dz+3.93),.37,.44,AL)
            for i in range(n):
                u=i*length/n
                k=dz*i/n
                shift=3.92 if i%2 else 0
                g.beam((u,e,k+shift),(u+length/n,e,k+dz/n+3.92-shift),.24,.33,IV)
                g.beam((u,e,k),(u,e,k+3.93),.26,.29,JA)
                if sign>0:
                    g.beam((u,-e,k+3.94),(u,e,k+3.94),.26,.28,AL)
                    g.beam((u,0,k+4.11),(u+length/n,0,k+dz/n+4.11),
                           width+.57,.16,IV if i%4 else 'clear')
            g.box(length,e,dz+1.98,.29,.3,4.02,JA)
    if covered:
        for i in range(1,4):
            u=length*i/4
            k=dz*i/4
            g.clipped(u,0,-z-2.7,k-.42,6.5,width+4.5,1.32,CO)
            g.clipped(u,0,k-.82,k-.4,6.56,width+4.56,1.36,RN)
            for side in (-1,1):
                g.pole(u,side*(width/2+1.1),-z-3.08,k+.32,.43,'rubber')
                g.pole(u,side*(width/2+1.1),k+.32,k+.78,.43,CR)


def _pontoon(f,w,d,label):
    f.g('09.Pontoon.'+label)
    f.clipped(0,0,-3.74,-.27,w-1.7,d-1.7,2.8,BR)
    f.clipped(0,0,-.35,2.43,w,d,2.21,CO)
    f.clipped(0,0,2.43,2.66,w+.05,d+.05,2.16,AL)
    f.clipped(0,0,2.66,3.12,w-.41,d-.41,1.94,'concrete')
    for k in range(4):
        side=f.child(0,0,0,pi*k/2)
        a,b=(w,d/2) if not k%2 else (d,w/2)
        n=max(3,int(a/6.0))
        for i in range(n):
            x= (i-(n-1)/2)*(a-5.5)/n
            side.box(x,b+.085,1.97,(a-5.5)/n-.09,.22,.72,
                     IV if i in (1,n-2) else RN)
            if i%2==0:
                side.rim(x,b+.38,1.33,1.01,.53,'rubber',10)
                side.rod((x,b+.38,2.19),(x+.25,b-.58,3.18),.095,TI,6)
            else:
                side.box(x,b+.04,.65,.35,.21,2.32,TI)
        for sign in (-1,1):
            x=sign*(a/2-3.72)
            side.pole(x,b-1,3.08,3.95,.28,CO)
            side.pole(x,b-1,3.91,4.08,.39,CR)
            side.box(x,b-.69,3.14,3.52,.84,.075,CR)
            side.rail((x,b-1.02,3.12),(sign*(a/2-9.6),b-1.02,3.12),AL,1.62,1.11,True)
        if k%2==1:
            # Twin tensioned moorings from the outside cleats to the seabed.
            for end in (-1,1):
                u=end*(a/2-5.01)
                side.rod((u,b+.59,1.9),(u,b+2.58,-35.9),.102,CO)
                side.rod((u,b+.59,1.9),(u,b-.86,3.35),.10,CO)
                side.clipped(u,b+2.58,-36.2,-35.63,2.4,2.1,.3,TI)


def _solar(f,x0,y0,z,n,m,step=4.8):
    for i in range(n):
        for j in range(m):
            x=x0+step*(i-(n-1)/2)
            y=y0+3.56*(j-(m-1)/2)
            f.box(x,y,z+.24,step-.26,.59,.51,AL)
            f.beam((x,y-1.64,z+.22),(x,y+1.64,z+.9),step-.13,.142,'vh_solar')
            f.beam((x,y+1.65,z+.91),(x,y-1.65,z+.23),.074,.191,AL)
            f.box(x,y,z+.645,step-.13,.067,.055,TI)


def _fish_market(f,rows,stalls):
    """Sloping fabric ridge tents over separate trestles, catch boxes and stalls."""
    for i in range(rows):
        row=f.child((i-(rows-1)*.5)*10.08,0)
        for j in range(stalls):
            y=(j-(stalls-1)*.5)*6.47
            shade=('vh_canopy',SA,SA,IV,RN,'vh_canopy',SA)[(3*i+j)%7]
            z=7.25+.28*((3*j+i)%3)
            for side in (-1,1):
                row.box(3.34*side,y-2.73,5.06,.14,.16,3.91,TI)
                row.box(3.34*side,y+2.73,5.06,.14,.16,3.91,TI)
                row.beam((0,y,z+.81),(3.86*side,y,z-.23),6.27,.102,shade)
                row.box(3.83*side,y,z-.41,.12,6.25,.42,shade)
                row.beam((0,y-3.09,z+.78),(3.85*side,y-3.09,z-.29),.11,.14,IV)
                row.box(side*2.07,y,3.8,1.46,4.8,1.37,JA if (j+i)%2 else 'wood')
                row.box(side*2.07,y,4.53,1.66,4.97,.145,AL)
                for k in range(3):
                    m=(AM,FE,IV,'vh_fruit')[(k+j+side)%4]
                    row.box(side*2.07,y+(k-1)*1.52,4.78,1.33,1.36,.39,m)
                    row.box(side*2.07,y+(k-1)*1.52,4.98,1.13,1.20,.05,AL if k%2 else 'wood')
                if (j+i)%2:
                    row.box(side*2.5,y-.5,z-.53,.49,2.62,.17,LT2)
            row.box(0,y,z+.805,.14,6.35,.132,IV)


def _cafe(f,number):
    f.g('09.Restaurant.%02d' % number)
    f.clipped(0,0,3.12,4.12,24.9,19.1,2.26,JA)
    f.clipped(0,0,4.12,8.35,24.67,19.02,2.17,'glass')
    f.clipped(0,0,8.34,9.11,26.61,20.28,2.57,RN)
    f.clipped(0,0,9.11,9.45,26.98,20.66,2.63,IV)
    f.clipped(-2.81,1.61,9.45,13.3,15.82,11,1.89,JA)
    for k in range(4):
        g=f.child(0,0,0,k*pi/2)
        d,w=(9.5,19.98) if k%2==0 else (12.33,14.5)
        for i in range(7):
            g.box((i-3)*w/6,d,6.27,.13,.25,4.4,AL)
        g.box(0,d+.54,8.28,w,.39,.175,LT2)
        g.rail((-w/2,d+.67,9.45),(w/2,d+.67,9.45),TI,1.71,1.12)
    _solar(f,-2.8,1.55,13.3,3,3)
    for i in range(4):
        x=-9+6*i
        f.pole(x,-14.24,3.12,4.1,.154,CO)
        f.pole(x,-14.24,4.08,4.27,1.27,'wood',10)
        f.pole(x,-14.24,4.26,6.71,.059,TI)
        f.loft([[(x+r*cos(t*TAU/10),-14.24+r*sin(t*TAU/10),z) for t in range(10)]
                for r,z in ((2.12,6.35),(.32,6.98))],IV if i%2 else SA)
        for j in range(4):
            u=x+1.57*cos(j*pi/2)
            v=-14.24+1.57*sin(j*pi/2)
            f.pole(u,v,3.12,3.54,.145,CO)
            f.pole(u,v,3.54,3.72,.35,JA)
    for i in range(5):
        x=-10+5*i
        f.clipped(x,13.15,3.12,4.15,4.47,3.58,.33,TI)
        f.pole(x,13.15,4.15,7.29,.26,'wood')
        for j in range(4):
            t=TAU*j/4+i
            a=x+1.46*cos(t)
            b=13.15+1.11*sin(t)
            f.rod((x,13.15,5.6),(a,b,7.36),.13,'wood',6)
            f.ball(a,b,7.16+.37*cos(t),2,1.67,1.54,'vh_foliage',8)
        f.ball(x,13.15,8.61,1.97,2.01,1.5,'green',8)


def _terminal(f):
    f.g('09.Market.Curved_arrivals')
    def shell(w,r,d,z0,z1,m):
        f.slab([(-w,-d),(w,-d)]+[(w*cos(pi*i/24),r*sin(pi*i/24)) for i in range(25)],z0,z1,m)
    for z in (3.12,8.93):
        shell(21,13.5,10.8,z,z+.85,RN)
        shell(20.93,13.46,10.66,z+.85,z+5.01,'glass')
        shell(22.98,14.94,11.25,z+5.01,z+5.81,IV)
        for j in range(25):
            t=pi*j/24
            f.pole(20.93*cos(t),13.46*sin(t),z+.85,z+5.03,.139,AL)
            if j<24:
                u=pi*(j+1)/24
                f.beam((21.86*cos(t),14.23*sin(t),z+4.88),
                       (21.86*cos(u),14.23*sin(u),z+4.88),.26,.14,LT2)
        for k in (-1,1):
            for j in range(4):
                f.box(k*21,-j*2.94,z+2.9,.23,.18,4.24,AL)
    shell(22.56,14.64,11.12,14.74,15.2,RN)
    _solar(f,0,-1.85,15.2,7,4)
    _solar(f,0,7.3,15.2,5,1)
    for sign in (-1,1):
        f.rail((sign*24.39,-10.44,3.12),(sign*24.39,6.02,3.12),JA,1.93,1.2,True)
        f.box(sign*22.97,-12.21,3.51,2.13,10.95,.73,CO)
    for i in range(9):
        f.box((i-4)*3.85,-10.81,5.55,.29,.38,4.92,AL)
        f.box((i-4)*3.85,-10.81,11.65,.29,.38,4.92,AL)
    f.box(0,-13.46,7.87,34.83,5.72,.41,JA)


def _sortower(f):
    f.g('09.Market.Cold_storage')
    f.clipped(0,-10,3.12,11.08,30.5,27.05,1.98,JA)
    for x in (-11,-5.5,0,5.5,11):
        f.box(x,-23.6,6.49,4.79,.21,6.4,TI)
        for i in range(6):
            f.box(x,-23.78,4.5+i*.68,4.47,.18,.094,AL)
        f.box(x,-23.93,9.99,3.4,.24,.23,LT2)
        f.beam((x-2.75,-10,11.21),(x+2.75,-10,13.91),27.9,.23,AL)
        f.box(x+2.74,-10,12.34,.21,27.88,2.9,'glass')
        for y in (-23.39,3.39):
            f.loft([[(x-2.68,q,11.08),(x+2.73,q,13.89),(x+2.73,q,11.08)] for q in (y-.11,y+.11)],IV)
    f.g('09.Market.Sorting_tower')
    f.clipped(-4,13.01,3.12,30.68,17.11,16.7,1.5,CO)
    for i in range(5):
        z=6.76+4.89*i
        f.clipped(-4,13.01,z,z+.79,18.37,18.17,1.86,RN)
        f.box(-4,21.47,z-1.4,14.21,.27,2.44,'glass')
        f.box(9.91,13.01,z,11.52,11.03,.59,AL)
        for k in (-1,1):
            f.beam((4.32,13.01+k*4.31,z-2.79),(12.45,13.01+k*4.31,z-.26),.54,.55,TI)
            f.rail((4.69,13.01+k*5.35,z+.3),(15.53,13.01+k*5.35,z+.3),CR,2.3,1.14)
        for k in range(2):
            f.box(8.53,10.63+4.81*k,z+1.36,4.69,3.06,2.18,TI if (k+i)%2 else IV)
    for j in range(4):
        f.pole(-10.21+4.37*j,7.85,30.68,31.94,1.71,TI,12)
        f.pole(-10.21+4.37*j,7.85,31.94,32.12,1.40,'black',12)
    _solar(f,-4,15.83,30.68,3,2)
    f.box(6.23,-3.87,7.84,21.68,1.08,.64,AL)
    for j in range(7):
        f.box(16.72,-18.2+3.23*j,4.42,2.92,2.32,2.61,(RN,JA,IV)[j%3])


def _drone(g,idx):
    g.g('09.Cargo.VTOL_%02d' % idx)
    g.clipped(0,0,-.38,1.21,5.26,3.64,.66,RN)
    g.clipped(.47,0,1.19,1.61,3.77,2.69,.54,TI)
    g.box(2.65,0,.47,.14,2.02,.43,'black')
    g.box(2.74,0,.236,.16,1.31,.121,'light')
    for u in (-1,1):
        for v in (-1,1):
            x,y=u*3.46,v*3.02
            g.beam((u*1.3,v,.14),(x,y,.54),.46,.53,RN)
            g.rim(x,y,.67,1.82,.209,RN,16,'z')
            g.pole(x,y,.31,1.02,.321,CO,10)
            g.box(x,y,.91,3.22,.199,.071,TI,(u+v+idx)*.94)
            g.box(x,y,.94,.199,3.22,.071,TI,(u+v+idx)*.94)
            g.beam((u*1.87,v*1.24,-.29),(u*2.21,v*1.31,-1.02),.119,.19,CO)
    g.clipped(0,0,-3.45,-.99,4.77,3.06,.2,AL)
    for v in (-1,1):
        for i in range(8):
            g.box((i-3.5)*.53,v*1.533,-2.19,.106,.081,2.36,TI)
        g.box(v*1.8,0,-2.18,.166,3.24,2.57,CR)


def _power(f):
    f.g('09.Energy.Converter_tower')
    f.clipped(0,0,3.12,8.31,47,48,3.37,'steel')
    f.clipped(0,0,8.31,9.02,47.52,48.67,3.42,CR)
    f.clipped(-6,-2,9.02,57.23,23.82,33,2.44,CO)
    f.clipped(-6,-2,57.23,61.76,24.16,33.34,2.11,CR)
    f.clipped(-6,-2,61.76,68.67,20.45,30.07,2.01,TI)
    f.clipped(-12,3,65,72.3,6.8,16.12,.96,CO)
    for i in range(5):
        z=11.7+9.80*i
        f.clipped(-6,-2,z,z+.83,25.81,34.57,2.67,TI)
        for y in (-18.91,14.93):
            f.rail((-16.77,y,z+.83),(4.21,y,z+.83),CR,2.34,1.27,True)
        for x in (-18.21,6.08):
            f.rail((x,-16.43,z+.83),(x,12.46,z+.83),CR,2.2,1.21)
            for j in range(6):
                f.box(x,1.79,z+3.81+.79*j,.66,18.46,.432,'black')
        f.box(-6,-18.59,z+6.72,17.5,.35,3.16,'glass')
        for j in range(-4,5):
            f.box(-6+j*1.93,-18.91,z+6.72,.15,.39,3.41,TI)
        for y in (-16.22,12.34):
            f.box(-18.09,y,z+5.04,.85,1.1,8.28,CR)
    f.g('09.Energy.Transformers')
    for y in (-13.81,-.25,13.33):
        f.clipped(14.73,y,9.02,19.02,12.43,10.98,1.21,AL)
        for i in range(9):
            f.box(20.92,y-4.04+i,13.84,1.89,.23,8.65,TI)
        for j in (-1,0,1):
            x=14.16+j*3.31
            f.pole(x,y,18.96,24.57,.56,BR,10)
            for k in range(6):
                f.pole(x,y,19.42+k*.68,19.77+k*.68,.91,IV)
            f.rod((x,y,24.48),(x-3,y,27.99),.23,'black')
            f.rod((x-3,y,27.99),(5.91,y,27.99),.23,'black')
    for i in range(7):
        x=-6+1.67*(i%2)
        y=-14+3.92*i
        f.pole(x,y,68.66,70.17,1.8,CO,12)
        f.rim(x,y,70.18,1.7,.19,AL,12,'z')
        for j in range(5):
            f.box(x,y,70.16,3.04,.16,.19,TI,pi*j/5)
    for x,y,z in ((-13,6,82),(-13,-1,78),(-1,-14,74)):
        f.pole(x,y,68,z,.167,TI)
        f.pole(x,y,z,z+.66,.32,LT)
    # Hand-drawn traditional 潮. The frame faces the harbour, local +X reads left.
    f.g('09.Energy.Tide_marquee')
    f.box(-6,15.98,37.61,18.32,1.32,20.27,CO)
    paths=[[(0,13),(2.1,11)],[(0,8.9),(2,7.4)],[(.18,.9),(2.3,4.42)],
           [(3.6,12.15),(9,12.15)],[(6.18,14.13),(6.18,10.42)],
           [(3.95,4.94),(3.95,10.14),(8.7,10.14),(8.7,4.94),(3.95,4.94)],
           [(4,7.61),(8.7,7.61)],[(3.27,3.21),(9.28,3.21)],[(6.28,4.9),(6.28,0)],
           [(9.12,.09),(10.3,2.81),(10.66,13.1),(14.42,13.1),
            (14.42,.72),(13.41,.41),(12.29,.74)],[(10.61,9.41),(14.45,9.41)],
           [(10.47,5.66),(14.43,5.66)]]
    for path in paths:
        for a,b in zip(path,path[1:]):
            for y,q,m in ((16.83,.665,BR),(17.19,.37,LT)):
                f.beam((1.21-a[0],y,30.46+a[1]),(1.21-b[0],y,30.46+b[1]),q,q,m)
    for x in (-17,-8,1):
        for off in (0,1.47):
            x0=x+off
            path=[(x0,14.56,21.2),(x0,20.2,21.2),(x0,24.2,15.2),
                  (x0,24.2,8.1),(x0,26.1,6.9),(x0,30.43,5.57),(x0,34.21,-3.86)]
            for a,b in zip(path,path[1:]):
                f.rod(a,b,.432,'rubber',8)


def _rollers(f):
    """Five articulated rolling chambers. Each shares a butt joint with the next."""
    t0=radians(180)
    step=radians(-16.5)
    def pt(a,r,h):
        return 8+r*cos(a),-24+r*sin(a),h
    for i in range(5):
        t=t0+(i+.5)*step
        f.g('09.Energy.Wave_%02d' % (i+1))
        # Local +X follows the arc clockwise. Local +Y points out to sea.
        g=f.child(*pt(t,104,0),a=t-pi/2)
        for r0,r1,z0,z1,m in [(99,107,-4.2,1.64,CO),(99,107,1.64,2.13,TI),
                               (99.6,106.5,2.13,2.31,'concrete')]:
            for k in range(3):
                a=t0+(i+k/3)*step
                b=a+step/3
                f.slab([pt(a,r0,0)[:2],pt(a,r1,0)[:2],pt(b,r1,0)[:2],
                        pt(b,r0,0)[:2]],z0,z1,m)
        for k in range(3):
            a=t0+(i+k/3)*step
            b=a+step/3
            f.rail(pt(a,100,2.31),pt(b,100,2.31),CR,2.23,1.04)
            f.rod(pt(a,101.31,2.67),pt(b,101.31,2.67),.32,'rubber')
            f.rod(pt(a,102.18,2.67),pt(b,102.18,2.67),.32,'rubber')
        for side in (-1,1):
            x=side*13.24
            g.rod((x,12,.68),(x+side*1.11,12,.68),3.64,AM,24)
            g.rod((x+side*1.11,12,.68),(x+side*1.48,12,.68),3.11,CO,24)
            g.rod((x+side*1.48,12,.68),(x+side*1.70,12,.68),1.63,TI,16)
            g.rod((x+side*1.70,12,.68),(x+side*1.78,12,.68),.96,CR,12)
            g.rod((x-side*1.95,12,.68),(x-side*.12,12,.68),4.12,CO,24)
            g.box(x,-.49,3.38,2.53,4.54,2.11,TI)
            g.rod((x-1.59,.22,4.44),(x+1.59,.22,4.44),.85,CR,12)
            g.rod((x+side*1.24,.22,4.44),(x+side*1.24,7.32,2.21),.64,CR,12)
            g.rod((x+side*1.24,7.27,2.24),(x+side*1.24,12,.68),.392,AL,12)
            g.rod((x+side*1.24,6.91,2.34),(x+side*1.24,7.37,2.18),.74,TI,12)
            g.pole(side*10.51,-1.55,2.26,4.31,.145,CR)
            g.pole(side*10.51,-1.55,4.31,4.76,.217,LT)
        g.rod((-13.28,12,.68),(13.28,12,.68),4.08,CR,24)
        for j in (-8,-4,0,4,8):
            g.rod((j-.14,12,.68),(j+.14,12,.68),4.16,AM,24)
        for j in range(8):
            a=TAU*j/8
            g.rod((-10.73,12+4.036*cos(a),.68+4.036*sin(a)),
                  (10.73,12+4.036*cos(a),.68+4.036*sin(a)),.076,AM,6)
        for x in (-6.82,6.82):
            g.pole(x,.48,2.29,4.76,1.13,TI,12)
            g.pole(x,.48,4.76,5.32,1.26,CR,12)
            g.rod((x,.58,5.1),(x,4.83,6.61),.45,CO)
            g.rod((x,4.83,6.61),(x,8.44,3.01),.35,AL)
        g.clipped(0,.76,2.31,4.71,6.81,2.73,.37,CO)
        for j in range(5):
            g.box(-2.55+1.24*j,.82,4.78,.68,1.79,.18,AL)
        if not i:
            _gangway(f,(-96,-25,3.12),(-96,-19,2.31),3.6)


def _launch(f,utility=True):
    def line(dx,w,z):
        return [(dx*x,w*y,z) for x,y in
                ((-1,-.75),(-.88,-1),(.49,-1),(.8,-.76),(.99,-.17),
                 (.99,.17),(.8,.76),(.49,1),(-.88,1),(-1,.75))]
    f.loft([line(5.89,.89,-1.11),line(6.27,1.96,-.05),line(6.88,2.21,1.42)],FE if utility else TI)
    f.loft([line(6.91,2.24,1.42),line(6.92,2.24,1.54)],IV)
    f.clipped(1.66,0,1.54,2.26,5.3,3.86,.36,IV)
    f.clipped(1.66,0,2.26,3.53,5.18,3.84,.36,'glass')
    f.clipped(1.66,0,3.53,3.72,5.45,4.13,.41,JA if utility else AL)
    for sign in (-1,1):
        for i in range(4):
            f.box(i*1.29-.25,sign*1.92,2.89,.12,.15,1.31,IV)
        if utility:
            for i in range(4):
                f.rim(-4+i*2.27,sign*2.26,1.01,.44,.19,'rubber',8)
        f.rail((-5.9,sign*1.83,1.54),(-1.06,sign*1.83,1.54),IV,1.7,.79)
    if utility:
        f.box(-3.31,0,2.21,3.89,3.04,1.35,'wood')
        f.box(-3.31,0,2.91,3.95,3.14,.103,JA)
    f.pole(.56,0,3.72,5.68,.087,IV)
    f.pole(.56,0,5.68,5.92,.12,LT)


def _market(f):
    blocks=[(-96,-57,57,64,'Power'),(-36,-50,42,64,'Freight'),
            (23,-38,58,87,'Market_A'),(23,41,58,43,'Arrivals'),
            (96,47,68,52,'Diners'),(96,-24,68,77,'Market_B'),
            (-36,15,41,42,'Diner_C')]
    for x,y,w,d,name in blocks:
        _pontoon(f.child(x,y),w,d,name)
    # Both former start points were inside the mainland and the quay capping
    # crossed the deck. Put the articulation outboard of the existing wall.
    for name,x,y,d in (('West',-90,-209.69847848,-88.795),
                       ('East',29,-241.25241424,-81.295)):
        f.g('09.Pontoon.'+name+'_abutment')
        g=f.child(x,y)
        slope1=-53.857/203.112
        slope2=-44.822/161.411
        wall=[(-3.036,-3.036*slope1)]
        if name=='East':
            # The real shoreline turns at easting -1190.681.
            wall.extend([(.319,.319*slope1),(3.036,.319*slope1+2.717*slope2)])
        else:
            wall.append((3.036,3.036*slope1))
        _shore_link(g,6.44,(-6.37,-1.97,1.97,5.60),4.275,(-2.02,2.02),wall)
        f.g('09.Pontoon.'+name+'_gangway')
        _gangway(f,(x,y+5.60,4.275),(x,d,3.12),6.0,True)
    f.g('09.Pontoon.Articulated_links')
    for a,b,c,d in [(-68,-56,-56,-56),(-15.77,-39,-5.26,-39),
                  (-36,-18.61,-36,-5.43),(-16.21,21,-5.29,25),
                  (17,4.92,17,20.16),(51.21,-28,62.74,-28),
                  (51.21,45,62.74,45),(96,13.67,96,21.83)]:
        _gangway(f,(a,b,3.12),(c,d,3.12),4.78)
    _power(f.child(-96,-57))
    _rollers(f)
    _sortower(f.child(-36,-50))
    _terminal(f.child(23,41))
    f.g('09.Market.Fish_hall_A')
    _fish_market(f.child(23,-37),5,10)
    f.g('09.Market.Fish_hall_B')
    _fish_market(f.child(96,-24,0,pi/2),6,8)
    _cafe(f.child(79.5,46),1)
    _cafe(f.child(112.5,46),2)
    _cafe(f.child(-36,15),3)
    for i,(x,y,z,t) in enumerate(((-19,-30,38,.27),(39,-47,24,-.28),
                                 (77,2,31,-1.18))):
        _drone(f.child(x,y,z,t),i+1)
    for i,(x,y,t) in enumerate(((-61.91,-61,pi/2),(-36.9,42.57,.1),
                               (39,68,.03),(138,42,-pi/2),(117,92,-.37))):
        f.g('09.Watercraft.%02d' % (i+1))
        _launch(f.child(x,y,0,t),i<4)
    f.cam('09.Western_Water',(10,170,458),(-2,-45,0),33)
    f.cam('09b.Wave_array',(-168,79,27),(-77,39,5),41)


# Undersea line: cubic Hermite alignment in plan with a level station chord.
# Each knot stores easting, northing, tube axis z, dx/dy and dz/dy.
_SLOPE=.395
_TANGENT=atan2(1,_SLOPE)
_DY=72*sin(_TANGENT)
_DX=72*cos(_TANGENT)
_ALIGNMENT=((-120.,0.,-22.,.29,-.003),(-42.,300.,-23.,.21,-.0037),
            (50.,970.,-25.,.265,0.),(290-_DX,1500-_DY,-22.,_SLOPE,0.),
            (290+_DX,1500+_DY,-22.,_SLOPE,0.),(483.,2060.,-22.,.31,0.))


def _axis(y):
    for a,b in zip(_ALIGNMENT,_ALIGNMENT[1:]):
        if y<=b[1]:
            break
    h=b[1]-a[1]
    t=(y-a[1])/h
    def blend(i,j):
        l=(b[i]-a[i])/h
        v=3*l-2*a[j]-b[j]
        u=a[j]+b[j]-2*l
        return a[i]+h*t*(a[j]+t*(v+t*u)), a[j]+t*(2*v+3*t*u)
    x,m=blend(0,3)
    z,_=blend(2,4)
    return (x,y,z), atan2(1,m)


def _band(f,x,y,z,outer,inner,w,m,n=24):
    """Axial ring with solid ends and an open bore. X is the longitudinal axis."""
    ring=[(cos(TAU*j/n),sin(TAU*j/n)) for j in range(n)]
    profiles=[(-w/2,outer),(w/2,outer),(w/2,inner),(-w/2,inner),(-w/2,outer)]
    f.loft([[(x+d,y+r*a,z+r*b) for a,b in ring] for d,r in profiles],m,False)


def _tube_support(f,h):
    # f is at the local tube axis. h is seabed elevation in this frame.
    f.clipped(0,0,h,h+1.21,10.24,11.21,1.24,'concrete')
    for side in (-1,1):
        f.clipped(0,side*3.36,h+1.19,-4.87,3.04,2.84,.47,'concrete')
        f.box(0,side*3.36,-5.29,3.33,3.21,.72,TI)
        f.beam((0,side*2.31,-5.48),(0,side*4.61,-2.88),3.21,.71,TI)
    f.box(0,0,-5.49,4.53,10.27,.75,'concrete')


def _approach(s,side):
    world=_Frame(s,(0,0,0))
    world.g('10.'+side+'.01_Concrete_immersion')
    north=side=='Kowloon'
    ys=[k[1] for k in (_ALIGNMENT[-2:] if north else _ALIGNMENT[:4])]
    frames=[]
    for a,b in zip(ys,ys[1:]):
        n=int((b-a)/19+.75)
        for k in range(n):
            frames.append(_Frame(s,*_axis(a+(b-a)*k/n)))
    frames.append(_Frame(s,*_axis(ys[-1])))
    n=24
    s.loft([[f.p(0,5.07*cos(TAU*j/n),5.07*sin(TAU*j/n)) for j in range(n)]
            for f in frames],'concrete',False)
    # Turn the bore lining inward. A plain loft would face the water on both skins.
    liner=[(4.47*cos(TAU*j/n),4.47*sin(TAU*j/n)) for j in range(n)]
    for a,b in zip(frames,frames[1:]):
        for u,v in zip(liner,liner[1:]+liner[:1]):
            s.face([a.p(0,*u),b.p(0,*u),b.p(0,*v),a.p(0,*v)],TI)
    world.g('10.'+side+'.02_Expansion_joints')
    for i,f in enumerate(frames):
        _band(f,0,0,0,5.24,5.00,.79,CO,n)
        if i%2==0 and min(abs(f.o[1]-260.618),abs(f.o[1]-1699.285))>7:
            _tube_support(f,-36.2-f.o[2])
    end = frames[-1] if north else frames[0]
    _band(end,0,0,0,5.30,4.27,.87,AL)
    end.rod((-.10,0,0),(.10,0,0),4.46,CO,24)
    for j in range(-5,6):
        end.box(0,j*.68,-.41,.28,.43,4.78,TI)
    world.g('10.'+side+'.03_Continuous_rails')
    for x,w,h,z,m in [(0,6.37,1.22,-2.59,CO),(0,6.35,.21,-1.92,TI),
                      (-.82,.16,.198,-1.67,AL),(.82,.16,.198,-1.67,AL),
                      (-3.37,.47,.21,-1.59,CR),(3.37,.47,.21,-1.59,CR)]:
        s.loft([[f.p(0,x+a*w/2,z+b*h/2) for a,b in
                [(-1,-1),(1,-1),(1,1),(-1,1)]] for f in frames],m)
    # Service plinth under track bed, terminating above the shell invert.
    s.loft([[f.p(0,x,z) for x,z in [(-.56,-4.45),(.56,-4.45),(2.72,-3.2),(-2.72,-3.2)]]
            for f in frames],'concrete')
    for a,b in zip(frames,frames[1:]):
        for y in (-3.64,3.64):
            s.beam(a.p(0,y,-.95),b.p(0,y,-.95),.141,.129,TI)
            s.beam(a.p(0,y,.01),b.p(0,y,.01),.08,.097,AM)
        length=hypot(a.o[0]-b.o[0],a.o[1]-b.o[1])
        n=max(1,round(length/2.38))
        for k in range(n):
            u=(k+.5)/n
            pt=tuple(a.o[j]*(1-u)+b.o[j]*u for j in range(3))
            f=_Frame(s,pt,a.yaw*(1-u)+b.yaw*u)
            f.box(0,0,-1.776,.34,3.35,.097,'concrete')
    world.g('10.'+side+'.04_Portal_masks')
    # These radial collars land on both sides of the cut in the primary seawall.
    y=1699.2853707568258 if north else 260.6176533122453
    g=_Frame(s,*_axis(y))
    _band(g,0,0,0,5.58,5.05,5.88 if north else 2.16,TI)
    for k in (-1,1):
        _band(g,k*(2.95 if north else 1.13),0,0,5.93,5.01,.4,CO)


def _glazed_line(f):
    f.g('10.Midchannel.01_Transparent_shell')
    for i in range(24):
        a=-72+6*i
        # Single optical surface. Keep the bore open and do not fill the tube.
        f.loft([[(x,4.79*cos(TAU*j/32),4.79*sin(TAU*j/32)) for j in range(32)]
                for x in (a,a+6)],AQ,False)
        f.box(a+3,0,4.79,5.99,.71,.246,TI)
        f.box(a+3,0,4.94,1.02,.39,.089,'cyan' if i%3==0 else AL)
        for sign in (-1,1):
            f.box(a+3,4.06*sign,-2.46,6,.325,.356,TI)
            f.box(a+3,3.36*sign,3.41,6,.257,.231,CO)
            f.box(a+3,3.1*sign,3.23,5.62,.135,.126,LT2)
    f.g('10.Midchannel.02_Stainless_hoops')
    for i in range(25):
        x=-72+i*6
        _band(f,x,0,0,5.18,4.51,.586,AL,32)
        for sign in (-1,1):
            _band(f,x+sign*.36,0,0,4.96,4.74,.141,'rubber',24)
        if -54 < x < 54:
            for k in range(-4,5):
                t=k*pi/12
                f.rod((x,5.1*cos(t),5.1*sin(t)),(x,5.273*cos(t),5.273*sin(t)),
                      .112,CO,6)
        if i%3==0:
            _tube_support(f,-14.2)
        if i%4==0:
            f.box(x,0,5.26,.52,.52,.208,LT)
    f.g('10.Midchannel.03_Track')
    f.box(0,0,-2.59,144,6.37,1.22,CO)
    f.box(0,0,-1.92,144,6.35,.21,TI)
    f.loft([[(x,y,z) for y,z in [(-.6,-4.72),(.6,-4.72),(3.13,-3.2),(-3.13,-3.2)]]
            for x in (-72,72)],'concrete')
    for side in (-1,1):
        f.box(0,side*.82,-1.67,144,.16,.198,AL)
        f.box(0,side*3.37,-1.59,144,.47,.21,CR)
        f.box(0,side*3.64,-.95,144,.141,.129,TI)
        f.box(0,side*3.64,.01,144,.08,.097,AM)
        for i in range(24):
            x=-69+6*i
            f.box(x,side*3.67,-.81,.12,.13,1.62,'steel')
            f.box(x,side*3.56,-1.42,2.85,.21,.14,'amber')
    for j in range(144):
        f.box(-71.5+j,0,-1.776,.29,3.31,.097,'concrete')
    _train(f.child(0,0,-1.57),-52.5,4,20,'10.Express',True)


def _bay(f):
    # Junction B9, a dry walk-in observation chamber on the west side of the tube.
    g=f.child(0,16.6,0)
    g.g('10.B9.01_Viewing_port')
    for x in (-10,-4,4,11):
        _band(g,x,0,0,5.55,4.64,.501,TI,32)
        for sign in (-1,1):
            _band(g,x+sign*.334,0,0,5.29,4.58,.17,'rubber',32)
        for j in range(-5,6):
            t=j*pi/17
            g.rod((x,-4.62*cos(t),4.62*sin(t)),
                  (x,-4.46*cos(t),4.46*sin(t)),.099,AL,6)
    for a,b in ((-10,-4),(-4,4),(4,11)):
        for j in range(-4,28):
            u=j*pi/16
            v=(j+1)*pi/16
            glass= -2<=j<=3
            def p(x,t,r):
                return (x,-r*cos(t),r*sin(t))
            if glass:
                g.face([p(a,u,5.04),p(a,v,5.04),p(b,v,5.04),p(b,u,5.04)],AQ)
            else:
                g.loft([[p(x,u,4.88),p(x,v,4.88),p(x,v,5.24),p(x,u,5.24)]
                        for x in (a,b)],TI if j<7 else CO)
    for x in (-10.2,11.2):
        g.rod((x-.19,0,0),(x+.19,0,0),5.12,CO,32)
        _tube_support(g.child(x,0),-14.2)
    g.box(.51,0,-1.85,21.01,9.07,.53,TI)
    g.g('10.B9.02_Interior')
    for j in range(8):
        g.box(.44,-3.43+j*.98,-1.546,20.98,.922,.107,CO)
    g.box(.48,-2.77,-1.484,20.88,.175,.027,CR)
    for j in range(38):
        g.box(-9.38+j*.52,-2.35,-1.479,.245,.43,.033,'rubber',-.48)
    g.rail((-9.43,-3.54,-1.49),(10.5,-3.54,-1.49),TI,1.61,1.12,True)
    g.rod((-9.43,-3.54,-.36),(10.5,-3.54,-.36),.061,'brass',10)
    for i in range(15):
        g.box(-9.11+1.38*i,-3.67,-1.43,.7,.157,.11,'amber')
    for sign in (-1,1):
        x=sign*6.68
        g.box(x,1.01,.91,3.55,2.92,4.83,CO)
        for i in range(11):
            g.box(x,-.49,-.91+.373*i,3.48,.15,.133,TI)
        g.box(x,-.55,2.95,2.96,.27,.155,LT)
    for k in range(4):
        y=-1.74+.61*k
        g.rod((-10.19,y,4.23),(11.12,y,4.23),.167,BR if k==0 else TI)
        for x in (-8,-5,-2,1,4,7,10):
            g.rod((x-.08,y,4.23),(x+.08,y,4.23),.216,AL)
    g.g('10.B9.03_Utility_jamb')
    g.box(-4,-2.92,.54,1.32,1.17,4.06,CO)
    g.box(-4,-2.27,.41,1.21,.16,2.08,TI)
    for x in (-4.51,-3.51):
        g.pole(x,-2.18,-1.43,2.56,.088,BR)
        for z in (-1.28,-.61,1.49,2.13):
            g.pole(x,-2.18,z,z+.077,.117,AL)
    for j in range(5):
        g.box(-4.02,-2.1,1.62+.188*j,.79,.29,.072,'rubber')
    g.rod((-4,-2.07,1.2),(-4,-1.92,1.2),.19,LT,12)
    # B9 in short stencilled metal strokes.
    for k,strokes in enumerate(('abcdefg','abcdfg')):
        x=-4.23+.45*k
        for seg,(a,b,c,d) in zip('abcdefg',[
                (-.15,.38,.15,.38),(.15,.38,.15,0),(.15,0,.15,-.38),
                (-.15,-.38,.15,-.38),(-.15,-.38,-.15,0),(-.15,0,-.15,.38),
                (-.15,0,.15,0)]):
            if seg in strokes:
                g.beam((x+a,-2.16,.34+b),(x+c,-2.16,.34+d),.055,.048,IV)
    g.g('10.B9.04_Access_neck')
    # Short coupling to a pressure-sealed access and lift caisson.
    g.rod((11.17,0,0),(27.63,0,0),3.11,TI,24)
    for x in (13,18,23):
        _band(g,x,0,0,3.31,3.09,.46,AL)
    g.pole(30,0,-14.2,1.15,4.01,CO,24)
    g.pole(30,0,1.15,21.74,3.41,TI,24)
    for z in (2,8,14,20):
        g.pole(30,0,z,z+.42,3.73,CO,24)
    g.pole(30,0,21.72,23.05,4.11,CR,24)
    g.pole(30,0,23.03,23.66,3.8,AL,24)
    for n in range(8):
        t=n*TAU/8
        g.pole(30+3.2*cos(t),3.2*sin(t),23.58,24.73,.091,TI)
    g.rim(30,0,24.73,3.20,.12,TI,16,'z')
    g.pole(30,0,23.57,26.49,.21,TI)
    g.pole(30,0,26.47,26.96,.33,LT)
    g.cam('10.B9_Observation',(-2.17,.76,.33),(5.13,-16.6,.25),27)
    g.cam('10b.Port_window',(2.04,-.34,.01),(10.73,-16.6,.24),34)


def _service_diver(f):
    """Scale cues in the six metre channel between the two pressure shells."""
    f.g('10.B9.05_Inspection_ROV')
    g=f.child(6.6,8.63,-2.64,radians(22))
    g.clipped(0,0,-.238,.257,1.43,.77,.16,CR)
    g.clipped(0,0,.24,.44,1.18,.61,.094,AM)
    g.rod((.61,0,-.03),(.83,0,-.03),.21,TI,12)
    g.rod((.83,0,-.03),(.87,0,-.03),.152,'glass',12)
    for side in (-1,1):
        g.box(0,side*.34,-.458,1.51,.106,.111,TI)
        for k in (-1,1):
            g.rod((k*.47,side*.29,-.146),(k*.47,side*.34,-.442),.061,AL)
        g.rim(-.4,side*.51,.03,.244,.091,CO,12,'x')
        g.rod((-.48,side*.51,.03),(-.31,side*.51,.03),.066,TI)
        g.box(-.4,side*.51,.03,.06,.394,.046,CO)
        g.rod((.66,side*.28,.16),(.76,side*.28,.16),.078,'light',10)
    # Slim braided tether, returning to a real cable guide on the bay.
    path=[(5.93,8.4,-2.58),(5.22,8.55,-2.50),(4.66,9.33,-2.25),
          (4.27,10.39,-1.88),(4,11.71,-1.30)]
    for a,b in zip(path,path[1:]):
        f.rod(a,b,.028,TI,6)
    f.g('10.Channel.Shoal')
    for i in range(14):
        t=1.31*i
        x=2.9+.49*i
        y=7.77+1.06*sin(t)
        z=2.31+.51*sin(t*2.47)+.23*cos(t)
        u=.83+.23*sin(t)
        f.loft([[(x+dx*u,y+w*u*cos(k*pi/3),z+h*u*sin(k*pi/3)) for k in range(6)]
                for dx,w,h in ((-.24,.012,.016),(-.081,.048,.089),(.14,.055,.076),(.253,.018,.024))],AL)
        f.loft([[(x-.212*u,yy,z),(x-.33*u,yy,z+.086*u),(x-.33*u,yy,z-.079*u)]
                for yy in (y-.008,y+.008)],TI)


def _technician(f):
    """Unrigged, anonymous scale figure on the dry side of the guardrail."""
    f.g('10.B9.06_Shift_worker')
    g=f.child(-2.76,13.53,-1.49,.124)
    def ellipse(x,y,z,w,d):
        return [(x+w*cos(j*TAU/12),y+d*sin(j*TAU/12),z) for j in range(12)]
    g.loft([ellipse(0,0,.78,.212,.161),ellipse(0,.02,.99,.205,.146),
            ellipse(0,-.018,1.32,.247,.155),ellipse(0,-.039,1.43,.213,.138),
            ellipse(0,-.054,1.49,.119,.103)],AM)
    g.loft([ellipse(0,.005,1.14,.234,.154),ellipse(0,-.006,1.19,.242,.158)],IV)
    g.loft([ellipse(0,-.024,1.37,.239,.156),ellipse(0,-.03,1.411,.23,.147)],IV)
    g.pole(0,-.054,1.43,1.59,.075,CO)
    g.ball(0,-.073,1.631,.108,.117,.136,'wood',12)
    g.ball(0,-.046,1.682,.12,.122,.112,CO,12)
    g.loft([ellipse(0,-.041,1.706,.139,.152),ellipse(0,-.041,1.763,.121,.125),
            ellipse(0,-.041,1.821,.06,.065)],CR)
    g.loft([ellipse(0,-.052,1.706,.152,.181),ellipse(0,-.052,1.724,.151,.178)],CR)
    for k in (-1,1):
        dx=.128*k
        y=.093*k
        g.clipped(dx,y-.04,0,.135,.166,.298,.039,'rubber')
        knee=(dx,y*.51-.054,.485)
        g.rod((dx,y,.09),knee,.094,CO,10)
        g.rod(knee,(k*.101,0,.858),.106,CO,10)
        elbow=(k*.27,-.154,1.073)
        g.rod((.196*k,-.03,1.39),elbow,.087,AM,10)
        g.ball(*elbow,.086,.081,.085,AM,8)
        g.rod(elbow,(k*.26,-.443,1.148),.071,AM if k<0 else TI)
        g.rod((k*.26,-.396,1.135),(k*.26,-.455,1.155),.073,AL)
        g.ball(k*.26,-.49,1.155,.056,.079,.054,CO,8)


def build(s):
    """Insert all three harbour districts into a shared metre-scale scene."""
    _materials(s)
    pier=_Frame(s,(203.67,215.22,0),radians(-15))
    pier.cam('08.Central_Pier_7',(-31,148,5.31),(0,0,28.1),34)
    _pier(pier)
    _hub(pier)
    _ferry(pier)
    _market(_Frame(s,(-1220.,780.,0.)))
    _approach(s,'Central')
    _approach(s,'Kowloon')
    station=_Frame(s,(290.,1500.,-22.),_TANGENT)
    _glazed_line(station)
    _bay(station)
    _service_diver(station)
    _technician(station)
