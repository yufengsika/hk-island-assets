"""HK2077, B9 marine works. All heights here are metres above the -36.20 m bed.

An art-directed sediment drape and engineering details for the local study.
This geometry is not surveyed bathymetry. The station, railway and the datum
plane are already present in the assembly and remain untouched.
"""
from bisect import bisect_right
from math import atan2, cos, exp, hypot, pi, sin, sqrt
from random import Random


TAU = 2*pi
ANGLE = atan2(1, .395)
COS, SIN = cos(ANGLE), sin(ANGLE)
BASES = tuple((float(x), 0.) for x in range(-72, 73, 18)) + ((-10.2, 16.6), (11.2, 16.6))
SHAFT = (30., 16.6)
SILT, SAND, MUD = 'sb_silt', 'sb_sand', 'sb_mud'
SHALE, STONE, GRIT = 'sb_shale', 'sb_stone', 'sb_grit'
ARMOUR, EDGE, CAST = 'sb_armour', 'sb_edge', 'sb_cast'
INK, LINE, IRON, ZINC = 'sb_cable', 'sb_trace', 'sb_iron', 'sb_zinc'
FOUL, SHELL, WEED, KELP = 'sb_growth', 'sb_oyster', 'sb_weed', 'sb_deep'
LAMP, WORK = 'sb_lamp', 'sb_work'


def _materials(s):
    for key, rgb, metal, rough in (
        (SILT, '#6E7263', .01, .95), (SAND, '#797966', .01, .92),
        (MUD, '#515D54', .01, .98), (SHALE, '#455552', .03, .86),
        (STONE, '#6A756E', .02, .82), (GRIT, '#8A8571', .02, .87),
        (ARMOUR, '#879087', .08, .8), (EDGE, '#737F7E', .09, .78),
        (CAST, '#929C95', .07, .78), (INK, '#263939', .02, .61),
        (LINE, '#AB6F2F', .17, .64), (IRON, '#435558', .56, .49),
        (ZINC, '#95A5A0', .67, .33), (FOUL, '#454C37', .05, .88),
        (SHELL, '#B1A68B', .12, .69), (WEED, '#6B6C30', .03, .79),
        (KELP, '#405335', .02, .84)
    ):
        s.mat(key, rgb, metal=metal, rough=rough)
    s.mat(LAMP, '#AEE3D4', emit=.94, rough=.32)
    s.mat(WORK, '#FFCB85', emit=1.06, rough=.39)


def _p(x,y,z):
    return (290+COS*x-SIN*y, 1500+SIN*x+COS*y, -36.2+z)


def _box(s,x,y,z,w,d,h,mat,a=0):
    s.box(_p(x,y,z),(w,d,h),mat,yaw=ANGLE+a)


def _rod(s,a,b,r,mat,n=8):
    s.rod(_p(*a),_p(*b),r,mat,n=n)


def _beam(s,a,b,w,h,mat):
    s.beam(_p(*a),_p(*b),w,h,mat)


def _cut(x,y,z,w,d,q,angle=0):
    a,b=w*.5,d*.5
    c,t=cos(angle),sin(angle)
    return [_p(x+c*u-t*v,y+t*u+c*v,z) for u,v in
            ((-a+q,-b),(a-q,-b),(a,-b+q),(a,b-q),
             (a-q,b),(-a+q,b),(-a,b-q),(-a,-b+q))]


def _ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def _bed_level(x,y):
    # All four borders join the master datum. The banks rise towards the
    # channel shoulders. Leave small scour hollows around the surveyed bases.
    fade=_ease(min(108-abs(x),66+y,90-y)/18)
    if not fade:
        return 0.
    distance=hypot(x-SHAFT[0],y-SHAFT[1])-4.01
    wakes=0.
    for px,py in BASES:
        u,v=x-px,y-py
        distance=min(distance,max(abs(u)-5.12,abs(v)-5.605))
        if -6<v<27 and abs(u)<18:
            streak=abs(u+.18*v)-5.74+.117*v
            wakes+=exp(-.43*streak*streak-.009*(v-9)**2)
    bank=_ease((abs(y-6)-12)/32)
    rolling=2.17+.68*sin(.113*x+.092*y)+.34*cos(.052*x-.29*y)
    cross=y+.141*x+.94*sin(.119*x)+.231*cos(.413*y-.32*x)
    bed=(.74+.14*cos(.22*x-.31*y)+.149*sin(.37*x+.27*y)
         +.088*cos(1.42*cross)+.047*sin(2.73*cross)+bank*rolling-.28*wakes)
    scour=.104+.024*sin(.8*x)*cos(.63*y)
    return fade*(scour+_ease((distance-.035)/3.22)*(max(.18,bed)-scour))


class _Ground:
    """The same triangle interpolation is used to set blocks, cables and growth."""
    def __init__(self,s):
        self.x=list(range(-108,-42,3))+list(range(-42,43))+list(range(45,109,3))
        self.y=list(range(-66,-18,3))+list(range(-18,31))+list(range(33,91,3))
        self.z=[[_bed_level(x,y) for x in self.x] for y in self.y]
        s.group('VH.10.Bed.01_Channel_slopes')
        w=len(self.x)
        verts=[_p(x,y,self.z[j][i]) for j,y in enumerate(self.y)
               for i,x in enumerate(self.x)]
        tris={SILT:[],SAND:[],MUD:[]}
        for j,y in enumerate(self.y[:-1]):
            for i,x in enumerate(self.x[:-1]):
                a=i+j*w
                z=(self.z[j][i]+self.z[j+1][i+1])*.5
                mark=sin(.27*x+.53*y+.91*sin(.31*x))
                mat=MUD if z<.204 else (SAND if z>1.56 and mark>.15 else SILT)
                tris[mat].extend((a,a+1,a+w+1,a,a+w+1,a+w))
        for mat,indices in tris.items():
            if not indices:
                continue
            # Share each vertex within a material, without exporting orphan points.
            ordered=dict.fromkeys(indices)
            remap={a:b for b,a in enumerate(ordered)}
            s.mesh([verts[v] for v in ordered],[remap[i] for i in indices],mat)

    def __call__(self,x,y):
        i=max(0,min(len(self.x)-2,bisect_right(self.x,x)-1))
        j=max(0,min(len(self.y)-2,bisect_right(self.y,y)-1))
        u=(x-self.x[i])/(self.x[i+1]-self.x[i])
        v=(y-self.y[j])/(self.y[j+1]-self.y[j])
        a,b=self.z[j][i],self.z[j+1][i+1]
        if u>=v:
            return (1-u)*a+(u-v)*self.z[j][i+1]+v*b
        return (1-v)*a+(v-u)*self.z[j+1][i]+u*b


def _apron(s,ground,rng,x,y,hero):
    # Wear blocks are keyed into the sediment outside each existing pad.
    for side in (-1,1):
        for axis in range(2):
            count=9 if axis else 8
            for j in range(count):
                d=(j-.5*(count-1))*1.254
                u,v=(6.007*side,d) if axis else (d,6.503*side)
                a=(pi*.5 if axis else 0)+rng.uniform(-.025,.025)
                z=ground(x+u,y+v)
                top=z+rng.uniform(.465,.621)
                mat=(ARMOUR,EDGE,CAST,ARMOUR)[(j+axis+side)%4]
                s.loft([_cut(x+u,y+v,max(.006,z-.196),1.188,1.56,.128,a),
                        _cut(x+u,y+v,top,1.058,1.432,.179,a)],mat)
                if hero and not axis and j%2==0:
                    _rod(s,(x+u,y+v,top-.007),(x+u,y+v,top+.019),.132,IRON)
                    _rod(s,(x+u,y+v,top+.013),(x+u,y+v,top+.046),.065,ZINC,6)
        # Outboard toe of each concrete column. No new continuation through the cap.
        yy=y+side*3.36
        s.loft([_cut(x,yy,1.21,4.09,3.784,.446),
                _cut(x,yy,1.513,4.036,3.742,.427),
                _cut(x,yy,1.879,3.285,3.041,.442)],EDGE)
        s.loft([_cut(x,yy,1.877,3.305,3.068,.422),
                _cut(x,yy,1.989,3.305,3.068,.422)],IRON)
        for end in (-1,1):
            for dx in (-1.239,1.239):
                _rod(s,(x+dx,yy+end*1.469,1.952),
                     (x+dx,yy+end*1.469,2.071),.085,ZINC,6)
        if not hero:
            continue
        # Outboard sacrificial anodes and their bolted steel backing strips.
        for dx in (-.964,.964):
            _box(s,x+dx,y+side*4.81,4.898,.27,.092,5.696,IRON)
            for j in range(4):
                z=2.92+j*1.33
                _box(s,x+dx,y+side*4.938,z,.193,.193,.839,ZINC)
                for dz in (-.506,.506):
                    _rod(s,(x+dx,y+side*4.813,z+dz),
                         (x+dx,y+side*4.933,z+dz),.063,LINE,6)
        for z in (2.271,6.941):
            _box(s,x,y+side*4.853,z,2.061,.183,.127,IRON)
        for j in range(4):
            _box(s,x,y+side*4.815,4.144+j*.317,1.138,.094,.116,
                 LINE if j in (0,3) else ARMOUR)


def _caisson(s):
    s.group('VH.10.Bed.03_Caisson_shoe')
    x,y=SHAFT
    # A swept annular collar, leaving the original 4.01 m shaft untouched.
    sections=[(4.009,.012),(5.084,.012),(5.084,.61),(4.597,1.308),
              (4.344,1.39),(4.344,1.776),(4.009,1.776),(4.009,.012)]
    s.loft([[_p(x+r*cos(TAU*i/24),y+r*sin(TAU*i/24),z) for i in range(24)]
            for r,z in sections],ARMOUR,False)
    for j in range(24):
        t=TAU*j/24
        u,v=x+4.188*cos(t),y+4.188*sin(t)
        _rod(s,(u,v,1.767),(u,v,1.907),.084,IRON,6)
        if j%3==0:
            _box(s,x+4.039*cos(t),y+4.039*sin(t),4.267,.194,.412,5.062,IRON,t)
    for dx in (-.267,.267):
        _rod(s,(x+dx,y-4.264,1.753),(x+dx,y-4.264,8.31),.122,INK,10)
        for i in range(6):
            z=2.188+i*1.116
            _rod(s,(x+dx,y-4.264,z),(x+dx,y-4.264,z+.128),.164,ZINC,10)
            _box(s,x+dx,y-4.134,z+.062,.17,.384,.116,IRON)
    _box(s,x,y-4.116,8.543,1.492,.781,.979,IRON)
    _box(s,x,y-4.521,8.53,1.261,.091,.671,EDGE)
    _box(s,x,y-4.581,8.543,.865,.051,.146,LINE)


def _bundle(s,points,radius,mat):
    """Swept armour sheath with a transverse section normal to its centreline."""
    rings=[]
    for i,(x,y,z) in enumerate(points):
        a=points[max(0,i-1)]
        b=points[min(len(points)-1,i+1)]
        u,v,w=(b[j]-a[j] for j in range(3))
        angle=atan2(v,u)
        pitch=atan2(w,hypot(u,v))
        c,t=cos(angle),sin(angle)
        l,k=cos(pitch),sin(pitch)
        rings.append([_p(x-radius*(t*cos(q)+c*k*sin(q)),
                         y+radius*(c*cos(q)-t*k*sin(q)),z+radius*l*sin(q))
                      for q in (0,pi/4,pi/2,3*pi/4,pi,5*pi/4,3*pi/2,7*pi/4)])
    s.loft(rings,mat)


def _cables(s,ground):
    s.group('VH.10.Bed.04_Armoured_feeders')
    def line(x):
        return -10.054+.362*sin(x*.139)+.236*sin(x*.294)
    # The jackets rest in a shallow rut. Sealed ends terminate in concrete
    # splice vaults well beyond the nearest two stations of the camera path.
    for x in (-69.,6.24,69.):
        y=line(x)
        h=ground(x,y)
        s.loft([_cut(x,y,.012,3.364,2.644,.314),_cut(x,y,h+.576,3.289,2.553,.294)],EDGE)
        _box(s,x,y,h+.612,2.669,1.882,.097,IRON)
        for j in (-1,1):
            _box(s,x+j*.626,y,h+.674,1.181,1.728,.071,ZINC)
            _box(s,x+j*.626,y,h+.713,.705,.146,.027,INK)
    for offset,radius,mat in ((-.366,.147,INK),(0,.124,LINE),(.299,.097,INK)):
        points=[]
        for i in range(-69,70):
            y=line(i)+offset
            points.append((i,y,ground(i,y)+radius*.79))
        _bundle(s,points,radius,mat)
    for x in range(-64,66,5):
        if abs(x-6.24)<2.72:
            continue
        y=line(x)
        h=max(ground(x,y+offset) for offset in (-.488,0,.488))+.29
        _box(s,x,y,h,.192,1.588,.095,IRON)
        for sign in (-1,1):
            _rod(s,(x,y+sign*.666,.013),(x,y+sign*.666,h+.123),.068,ZINC,6)
        _box(s,x,y,h+.056,.142,.517,.017,LINE)
    # Meander between the abutments, above the bed and below the rail deck.
    inland=[(6.23,-9.71),(7.711,-7.944),(8.838,-5.519),(9.239,-2.52),
            (9.338,1.987),(9.957,4.596),(11.619,6.769),(13.775,7.819),
            (16.809,8.311),(21.84,8.564),(25.387,8.751),
            (27.65,9.326),(29.12,10.383),(30.00,11.751)]
    for offset,mat in ((-.239,INK),(.239,LINE)):
        points=[]
        for (x,y),(a,b) in zip(inland,inland[1:]):
            n=max(1,int(hypot(a-x,b-y)/.679+.5))
            for k in range(n):
                u=x+offset+(a-x)*k/n
                v=y+(b-y)*k/n
                points.append((u,v,ground(u,v)+.101))
        u=30+offset
        points.extend([(u,11.442,.302),(u,11.491,.771),(u,11.632,1.226),
                       (u,11.875,1.551),(u,12.187,1.868),(u,12.338,2.172)])
        _bundle(s,points,.119,mat)


def _stone(s,rng,x,y,h,size):
    ang=rng.random()*TAU
    n=6
    rx=size*rng.uniform(.77,1.169)
    ry=size*rng.uniform(.493,.827)
    verts=[]
    for j in range(n):
        t=j*TAU/n
        a,b=rx*cos(t)*rng.uniform(.79,1.14),ry*sin(t)*rng.uniform(.8,1.15)
        verts.append((a*cos(ang)-b*sin(ang),a*sin(ang)+b*cos(ang)))
    # Slightly buried broad foot, broken ridgeline. No detached pebble cards.
    height=size*rng.uniform(.412,.973)
    s.loft([[_p(x+u,y+v,max(.008,h-height*.648)) for u,v in verts],
            [_p(x+u*.86,y+v*.86,h+height*rng.uniform(.243,.488)) for u,v in verts],
            [_p(x+u*.473+size*.164,y+v*.419,h+height) for u,v in verts]],
           rng.choice((GRIT,STONE,SHALE,STONE,SHALE)))


def _bottom_life(s,ground,rng):
    s.group('VH.10.Bed.05_Scour_and_riprap')
    # Uneven outcrops follow the tidal stream, leaving the utility trench bare.
    for px,py,u,v,count in ((-19,-16,12,4,22),(9,-19,14,5,42),(1,-27,22,7,25),
                            (28,-16,9,4,29),(43,-26,12,8,23),(-35,12,14,4,29),
                            (-23,25,11,6,38),(1,29,16,5,29),(29,32,13,7,29),
                            (18,14,1.43,4,18),(-23,-6,2.26,1.92,15)):
        for i in range(count):
            x=px+u*rng.uniform(-1,1)
            y=py+v*rng.uniform(-1,1)
            if -11.86<y<-8.249 or any(abs(x-a)<7.19 and abs(y-b)<7.56 for a,b in BASES):
                continue
            size=.117+.879*rng.random()**2
            _stone(s,rng,x,y,ground(x,y),size)
    for x,y in ((0.,0.),(-18.,0.),(18.,0.),(-10.2,16.6),(11.2,16.6)):
        for k in range(17):
            u=x+rng.uniform(-5.521,5.521)
            v=y-7.78+rng.uniform(-.324,.39)
            if y and u>9:
                continue
            _stone(s,rng,u,v,ground(u,v),rng.uniform(.112,.327))
    # A few hydroid fans at the edges of the light pool, not a tropical reef.
    s.group('VH.10.Bed.06_Hydroids')
    for px,py in ((2.,-13.208),(10.142,-15.32),(15.892,-11.987),
                  (18.141,-7.738),(24.54,-14.303),(-8.54,8.821),(-18.,-7.857)):
        for j in range(6):
            x=px+rng.uniform(-1.818,1.818)
            y=py+rng.uniform(-.598,.598)
            z=ground(x,y)
            for k in range(5):
                a=k*TAU/5+rng.uniform(-.3,.3)
                height=rng.uniform(.22,.618)
                leaf=[]
                for t in (0.,.43,.78,1.):
                    d=height*.46*t
                    u=x+d*cos(a)+.058*sin(pi*t)
                    v=y+d*sin(a)+.137*t*t
                    w=max(.012,z-.065+height*t)
                    halfwidth=.034*(1-.969*t**3)
                    leaf.append((_p(u-halfwidth*sin(a),v+halfwidth*cos(a),w),
                                 _p(u+halfwidth*sin(a),v-halfwidth*cos(a),w)))
                for (a1,b1),(a2,b2) in zip(leaf,leaf[1:]):
                    s.face([a1,b1,b2,a2],KELP if k%2 else WEED)
    s.group('VH.10.Bed.07_Footing_growth')
    for px,py in ((0.,0.),(18.,0.),(-18.,0.),(11.2,16.6),(-10.2,16.6)):
        for sign in (-1,1):
            for i in range(3):
                x=px+(-.765+i*.622)
                y=py+sign*4.78
                z=rng.uniform(2.589,3.773)
                for j in range(10):
                    u=x+rng.uniform(-.244,.244)
                    v=z+rng.uniform(-.258,.331)
                    rad=rng.uniform(.028,.113)
                    s.loft([[_p(u+r*cos(t*TAU/5),y+sign*offset,v+r*sin(t*TAU/5)*.8)
                             for t in range(5)] for r,offset in ((rad,-.016),(.551*rad,rad*.778))],
                           SHELL if j%3==0 else FOUL)


def _lamps(s):
    s.group('VH.10.Bed.08_Inspection_floods')
    lamps=[]
    for i,(x,y,side,power,warm) in enumerate((
            (-18.,0.,-1,462,False),(0.,0.,-1,615,False),(18.,0.,-1,684,True),
            (36.,0.,-1,351,False),(18.,0.,1,422,False),
            (-10.2,16.6,-1,396,True),(11.2,16.6,-1,384,False))):
        # Luminaire yokes are carried by the lower outer faces of the piers.
        for dx in (-.41,.41):
            _beam(s,(x+dx,y+side*4.729,7.427),(x+dx,y+side*5.62,7.506),.114,.135,IRON)
        _box(s,x,y+side*5.566,7.579,1.095,.536,.263,IRON)
        _box(s,x,y+side*5.566,7.426,1.008,.475,.074,ZINC)
        _box(s,x,y+side*5.582,7.369,.88,.373,.051,WORK if warm else LAMP)
        colour=(1.,.76,.491) if warm else (.503,.861,.942)
        lamps.append(('B9_Inspection_%02d'%(i+1),_p(x,y+side*5.64,7.299),
                      _p(x-1.84,y+side*9.599,.755),(.864,.349),power,colour))
    s.seabed_lights=lamps


def build(s,g):
    """Add the independent B9 seabed to the shared, registered harbour scene."""
    _materials(s)
    rng=Random(73021)
    ground=_Ground(s)
    s.group('VH.10.Bed.02_Scour_mattress')
    for x,y in BASES:
        if abs(x)<=36:
            _apron(s,ground,rng,x,y,abs(x)<21)
    _caisson(s)
    _cables(s,ground)
    _bottom_life(s,ground,rng)
    _lamps(s)
    s.camera('10e.B9_Seabed',_p(6.78,-22.4,4.38),_p(17.64,-1.9,7.34),lens=21)
