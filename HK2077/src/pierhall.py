"""Pier 7, lower ticket hall. Static additions to the retained VH.08 shell.

The two kiosk headbands, fare gates, deck slab and columns remain in place.
Only the lower kiosks receive an open perimeter wall and staff vestibule.
All heights below are measured from the 4.10 mPD hall floor.
"""
from math import atan2, cos, hypot, pi, radians, sin

TAU = 2*pi
PINE, TEAL, ENAMEL = 'ph_green', 'ph_teal', 'ph_enamel'
JOINT, IVORY, WALL = 'ph_grout', 'ph_ivory', 'ph_wall'
BRASS, NICKEL, STEEL = 'ph_brass', 'ph_nickel', 'ph_steel'
IRON, INK, GRIP = 'ph_iron', 'ph_ink', 'ph_rubber'
OAK, WOOD, BEECH = 'ph_wood', 'ph_mahogany', 'ph_beech'
PAPER, YELLOW, RED = 'ph_paper', 'ph_yellow', 'ph_red'
GLOW, SIGNAL, LAMP, METER = 'ph_lit_type', 'ph_greenlight', 'ph_tube', 'ph_screen'
PANE = 'ph_booth_glass'
TILES = ('ph_jade', 'ph_jade_worn', 'ph_jade_deep', 'ph_jade_sage')
FLOOR = ('ph_fawn','ph_fawn_cool','ph_fawn_light','ph_fawn_umber')


def _materials(s):
    for key,hexcode,metal,rough in (
        (PINE,'#0E3E38',.27,.37),(TEAL,'#205D53',.18,.39),
        (ENAMEL,'#A8B7A3',.12,.34),(JOINT,'#948B6D',.01,.88),
        (IVORY,'#DFDFCB',.04,.46),(WALL,'#D4CFB9',.03,.76),
        (BRASS,'#BD8F44',.77,.34),(NICKEL,'#C2C4AE',.82,.25),
        (STEEL,'#8B9C9B',.71,.38),(IRON,'#303E42',.53,.49),
        (INK,'#171F21',.08,.47),(GRIP,'#292724',.02,.83),
        (OAK,'#955331',.03,.37),(WOOD,'#653A25',.04,.44),
        (BEECH,'#AE744B',.05,.42),(PAPER,'#F2E6C6',.01,.72),
        (YELLOW,'#C79837',.04,.48),(RED,'#A34132',.18,.47),
        (TILES[0],'#115752',.08,.257),(TILES[1],'#206156',.06,.322),
        (TILES[2],'#10504B',.08,.279),(TILES[3],'#26635B',.06,.303),
        (FLOOR[0],'#928778',.03,.41),(FLOOR[1],'#888376',.03,.40),
        (FLOOR[2],'#998D7D',.03,.38),(FLOOR[3],'#8B7E6E',.03,.43),
        ('ph_joint_floor','#5C584D',.01,.74),('ph_aged','#958B76',.26,.64),
        ('ph_cork','#A38656',.02,.83),('ph_coat','#294549',.08,.78),
        ('ph_ticket','#E9B158',.04,.61)
    ):
        s.mat(key,hexcode,metal=metal,rough=rough)
    s.mat(GLOW,'#F8E6BD',rough=.43,emit=.34)
    s.mat(SIGNAL,'#83F682',rough=.26,emit=1.19)
    s.mat(LAMP,'#FFE5B8',rough=.32,emit=1.52)
    s.mat(METER,'#72C6BA',rough=.21,emit=.48)
    s.mat(PANE,'#93B7AB',metal=.045,rough=.147,alpha=.17)


class _Bay:
    """Plan transform shared by all reusable detail assemblies."""
    def __init__(self,s,origin=(203.67,215.22,4.10),yaw=radians(-15)):
        self.s,self.o,self.yaw=s,origin,yaw
        self.c,self.t=cos(yaw),sin(yaw)

    def p(self,x,y,z):
        return (self.o[0]+self.c*x-self.t*y,self.o[1]+self.t*x+self.c*y,self.o[2]+z)

    def sub(self,x,y,z=0,a=0):
        return _Bay(self.s,self.p(x,y,z),self.yaw+a)

    def group(self,key):
        self.s.group('VH.08.Hall.'+key)

    def box(self,x,y,z,w,d,h,m,a=0):
        self.s.box(self.p(x,y,z),(w,d,h),m,yaw=self.yaw+a)

    def cut(self,x,y,z0,z1,w,d,c,m):
        a,b=w*.5,d*.5
        points=[(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
        self.s.slab([self.p(x+u,y+v,0)[:2] for u,v in points],self.o[2]+z0,self.o[2]+z1,m)

    def rod(self,a,b,r,m,n=8):
        self.s.rod(self.p(*a),self.p(*b),r,m,n=n)

    def bar(self,a,b,w,h,m):
        self.s.beam(self.p(*a),self.p(*b),w,h,m)

    def post(self,x,y,z0,z1,r,m,n=8):
        self.rod((x,y,z0),(x,y,z1),r,m,n)

    def sweep(self,rows,m,cap=True):
        self.s.loft([[self.p(*v) for v in row] for row in rows],m,cap=cap)

    def face(self,pts,m):
        self.s.face([self.p(*p) for p in pts],m)

    def trim(self,x,y,z,r,wire,m,n=24,k=4):
        # A true open rim, seen along the local Y axis.
        rows=[[(x+(r+wire*cos(a))*cos(t),y+wire*sin(a),z+(r+wire*cos(a))*sin(t))
               for t in (TAU*j/n for j in range(n))]
              for a in (-TAU*i/k for i in range(k))]
        self.sweep(rows+[rows[0]],m,False)

    def disc(self,x,y,z,r,d,m,n=20):
        self.rod((x,y+d*.5,z),(x,y-d*.5,z),r,m,n)

    def cable(self,pts,r,m,n=6):
        for a,b in zip(pts,pts[1:]):
            self.rod(a,b,r,m,n)


# Lettering is cut from narrow enamel strips. CJK and Latin are authored
# independently so their weight and spacing survive grazing views.
_HAN = {
    '售': (((3.56,.34),(.6,4.32)),((2.61,1.73),(2.61,8.34)),
           ((6.78,.31),(8.07,2.09)),((2.57,2.06),(13.01,2.06)),
           ((7.85,2.08),(7.85,7.64)),((2.65,3.86),(12.28,3.86)),
           ((2.65,5.72),(12.28,5.72)),((2.56,7.57),(13.21,7.57)),
           ((2.96,13.66),(2.96,9.48),(11.92,9.48),(11.92,13.66)),
           ((2.97,13.04),(11.92,13.04))),
    '票': (((.83,.84),(13.18,.84)),((5.18,.83),(5.18,5.77)),
           ((8.82,.83),(8.82,5.77)),((2.18,2.82),(11.82,2.82),(11.82,5.82),
                                      (2.18,5.82),(2.18,2.82)),
           ((2.36,7.54),(11.64,7.54)),((.73,9.35),(13.28,9.35)),
           ((7,9.35),(7,13.12),(6.69,13.4),(4.93,13.18)),
           ((4.16,10.58),(2.98,11.86),(.96,13.03)),
           ((9.85,10.58),(11.48,11.61),(13.04,12.93))),
    '處': (((6.69,.3),(6.69,3.35)),((6.61,1.39),(11.53,1.39)),
           ((.64,13.26),(1.78,10.58),(2.28,7.27),(2.28,3.36),(13.18,3.36),(12.13,5.12)),
           ((3.44,5.92),(10.91,5.02)),((5.99,4.03),(5.99,6.24),(6.53,6.86),
                                        (10.94,6.86),(11.53,6.44),(11.73,5.68)),
           ((5.22,7.58),(4.47,9.12),(3.11,10.82)),
           ((4.69,8.65),(7.58,8.65),(6.89,10.57),(5.47,12.22),(2.81,13.46)),
           ((4.04,9.52),(5.89,11.57),(8.06,12.88),(10.74,13.22),(13.46,13.22)),
           ((7.83,11.72),(8.86,10.5),(8.86,8.22),(11.34,8.22),
            (11.34,11.19),(11.73,11.51),(12.92,11.51),(13.31,10.22))),
    '入': (((4.01,.98),(6.21,2.36),(8.34,7.74),(10.41,10.96),(13.2,13.19)),
           ((6.98,4.42),(5.11,8.74),(3.19,11.47),(.87,13.19))),
    '閘': (((1.16,13.71),(1.16,.74),(5.93,.74),(5.93,5.01),(1.16,5.01)),
           ((1.16,2.83),(5.91,2.83)),((12.84,2.83),(8.1,2.83)),
           ((12.84,5.01),(8.07,5.01),(8.07,.74),(12.84,.74),(12.84,13.01),
            (12.48,13.41),(10.59,13.19)),
           ((3.52,11.77),(3.52,6.83),(10.48,6.83),(10.48,11.77)),
           ((3.52,8.99),(10.48,8.99)),((3.52,11.17),(10.48,11.17)),
           ((7,6.83),(7,13.68)))
}
_LATIN = {
    'A':(((0,12),(3.6,0),(7.2,12)),((1.36,7.78),(5.84,7.78))),
    'B':(((0,12),(0,0),(5,0),(7,1.78),(7,4.34),(5.35,5.88),
          (0,5.88)),((5.35,5.88),(7.18,7.58),(7.18,10.44),(5.28,12),(0,12))),
    'C':(((7.13,2.26),(5.31,.1),(2,.1),(.21,2.16),(.21,9.77),(2.05,11.9),
          (5.52,11.9),(7.13,9.91)),),
    'D':(((.2,0),(.2,12),(4.36,12),(7.1,9.31),(7.1,2.55),(4.36,0),(.2,0)),),
    'E':(((7.1,0),(.29,0),(.29,12),(7.1,12)),((.29,5.94),(6.23,5.94))),
    'F':(((7.1,0),(.29,0),(.29,12)),((.29,5.94),(6.23,5.94))),
    'G':(((7.1,2.1),(5.38,0),(1.86,0),(.21,2.07),(.21,10),(1.96,12),
          (5.36,12),(7.1,10),(7.1,6.19),(3.81,6.19)),),
    'I':(((3.61,0),(3.61,12)),),
    'K':(((.23,0),(.23,12)),((7.22,0),(.26,7.25)),((2.81,4.56),(7.18,12))),
    'N':(((.23,12),(.23,0),(7.1,12),(7.1,0)),),
    'O':(((2.16,0),(5.12,0),(7.07,1.91),(7.07,10),(5.12,12),
          (2.16,12),(.16,10),(.16,1.91),(2.16,0)),),
    'R':(((.23,12),(.23,0),(5.27,0),(7.14,1.89),(7.14,4.75),
          (5.44,6.29),(.23,6.29)),((3.47,6.31),(7.16,12))),
    'S':(((7.08,1.73),(5.46,.08),(1.86,.08),(.16,1.77),(.16,4.13),
          (1.62,5.52),(5.57,6.42),(7.05,7.72),(7.05,10.17),(5.33,11.93),
          (1.77,11.93),(.12,10.18)),),
    'T':(((0,0),(7.23,0)),((3.61,0),(3.61,12))),
    'W':(((0,0),(1.08,12),(3.61,4.78),(6.11,12),(7.23,0)),),
    'Y':(((0,0),(3.62,5.87),(7.23,0)),((3.62,5.87),(3.62,12))),
    '0':(((1.76,0),(5.43,0),(7.13,1.72),(7.13,10.29),(5.43,12),
          (1.76,12),(.11,10.29),(.11,1.72),(1.76,0)),),
    '1':(((.71,2.77),(3.86,.18),(3.86,11.93)),((.81,12),(6.91,12))),
    '2':(((.12,2.21),(2.12,0),(5.47,0),(7.12,1.62),(7.12,4.39),(.06,11.95),(7.24,11.95)),),
    '5':(((7.14,.08),(.49,.08),(.49,5.78),(5.47,5.78),(7.05,7.43),
          (7.05,10.33),(5.35,12),(1.69,12),(.12,10.38)),),
    '7':(((0,0),(7.23,0),(2.09,12)),),
    ':':(((3.61,3.53),(3.61,4.18)),((3.61,8.62),(3.61,9.27))),
    ' ':()
}


def _legend(f,label,x,y,z,size,material,han=False):
    glyphs=_HAN if han else _LATIN
    units=14 if han else 12
    pitch=(17.13 if han else 10.49)*size/units
    stroke=size*(.063 if han else .095)
    for index,ch in enumerate(label):
        mid=x+(index-(len(label)-1)*.5)*pitch
        for path in glyphs[ch]:
            for (a,b),(c,d) in zip(path,path[1:]):
                u=mid+(a-(7 if han else 3.61))*size/units
                v=z+(.5-b/units)*size
                dx,dz=(c-a)*size/units,(b-d)*size/units
                norm=hypot(dx,dz)
                tx,tz=dx/norm*stroke*.46,dz/norm*stroke*.46
                f.bar((u-tx,y,v-tz),(u+dx+tx,y,v+dz+tz),stroke,stroke,material)


def _star(f,x,y,z,r,m):
    pts=[]
    for k in range(10):
        t=pi*.5+k*pi/5
        scale=r*(.422 if k%2 else 1.)
        pts.append((x+scale*cos(t),y,z+scale*sin(t)))
    for a,b in zip(pts,pts[1:]+pts[:1]):
        f.face([(x,y,z),a,b],m)


def _floor(p):
    p.group('01_Fired_floor_tiles')
    p.box(0,1,.002,26.48,73.8,.004,'ph_joint_floor')
    for j in range(85):
        y=-35.90+j*.30
        for i in range(60):
            x=(i-30)*.44
            seed=((i+13)*541+(j+37)*173+i*j*29)%139
            m=FLOOR[0 if seed<79 else 1 if seed<101 else 2 if seed<123 else 3]
            p.face([(x+.003,y+.003,.008),(x+.437,y+.003,.008),
                    (x+.437,y+.297,.008),(x+.003,y+.297,.008)],m)
    for j in range(80):
        y=-10.40+j*.60
        for i in range(30):
            x=(i-15)*.88
            seed=(31*i+13*j+23*i*j)%79
            m=FLOOR[0 if seed<43 else 1 if seed<66 else 2 if seed<72 else 3]
            p.face([(x+.003,y+.003,.008),(x+.877,y+.003,.008),
                    (x+.877,y+.597,.008),(x+.003,y+.597,.008)],m)
    for y in (-29.91,-19.713,-10.41,4.59,19.59,34.59):
        p.box(0,y,.009,26.39,.043,.006,STEEL)
        p.box(0,y,.012,26.39,.012,.003,GRIP)
    for side in (-1,1):
        x=side*12.513
        p.box(x,.853,.009,.232,72.79,.013,IRON)
        for i in range(14):
            p.box(x,-34.11+i*5.325,.017,.206,5.285,.012,STEEL)
            for j in (-1,1):
                p.box(x+j*.053,-34.11+i*5.325,.025,.038,5.271,.005,INK)
    p.group('02_Cane_guide')
    # The studs and longitudinal ribs stay below 30 mm above the base deck.
    for x,y,length,angle in ((.64,-35.841,17.94,0),(.64,-31.441,5.025,pi/2),
                              (-4.385,-31.441,3.318,0)):
        g=p.sub(x,y,0,angle)
        g.box(0,length*.5,.012,.284,length,.012,YELLOW)
        for i in range(4):
            g.box((i-1.5)*.069,length*.5,.021,.029,length,.009,YELLOW)
        for j in range(int(length/.32)):
            g.box(0,.315+j*.32,.026,.283,.006,.003,'ph_aged')
    for x,y in ((.64,-31.441),(-4.385,-31.441),(-4.385,-28.123)):
        p.box(x,y,.019,.328,.328,.018,YELLOW)
        for dx in (-.104,0,.104):
            for dy in (-.104,0,.104):
                p.post(x+dx,y+dy,.027,.03,.019,YELLOW,6)
    for i in range(11):
        x=(i-5)*1.28
        p.box(x,-17.863,.014,1.263,.355,.012,YELLOW)
        for k in range(-5,6):
            for y in (-17.957,-17.77):
                p.post(x+k*.113,y,.019,.027,.022,YELLOW,6)


def _tile_band(f,a,b,n):
    length=hypot(b[0]-a[0],b[1]-a[1])
    bay=f.sub(a[0],a[1],0,atan2(b[1]-a[1],b[0]-a[0]))
    bay.box(length/2,-.003,.562,length,.012,.923,JOINT)
    bay.box(length/2,-.014,.057,length,.034,.097,STEEL)
    bay.box(length/2,-.028,.112,length,.016,.018,NICKEL)
    w=length/n
    for i in range(n):
        for j in range(6):
            key=(17*i+29*j+37*i*j+19*n)%113
            mat=TILES[0 if key<73 else 1 if key<94 else 2 if key<106 else 3]
            x=(i+.5)*w
            z=.1915+j*.153
            def profile(y,bevel):
                dx,dz=w*.5-.0025-bevel,.074-bevel
                return [(x-dx,y,z-dz),(x+dx,y,z-dz),(x+dx,y,z+dz),(x-dx,y,z+dz)]
            bay.sweep([profile(-.008,0),profile(-.019,0),
                       profile(-.023-key*.000009,.004)],mat)


def _wall_band(f,z0,z1,inner,outer,m):
    """Mitred C-shaped wall, interrupted by a 1.24 m rear doorway."""
    def path(d):
        w=1.935+d
        depth=3.045+d
        side=2.725+.4142135624*d
        front=1.615+.4142135624*d
        return ((.62,depth),(front,depth),(w,side),(w,-side),(front,-depth),
                (-front,-depth),(-w,-side),(-w,side),(-front,depth),(-.62,depth))
    sections=[[(x,y,z0),(u,v,z0),(u,v,z1),(x,y,z1)]
              for (x,y),(u,v) in zip(path(inner),path(outer))]
    for a,b in zip(sections,sections[1:]):
        f.sweep([a,b],m)


def _glazing(f):
    """Single sheets, outward normals. Leave the serving slot and door open."""
    def pane(a,b,bottom,top):
        f.face([(*a,bottom),(*b,bottom),(*b,top),(*a,top)],PANE)
    # Three sliding lights. The one over the tray has a low rectangular notch.
    for u,v,lo in ((-1.591,-.917,1.154),(-.917,-.486,1.154),
                   (-.486,.074,1.312),(.074,.743,1.154),(.743,1.591,1.154)):
        pane((u,-3.),(v,-3.),lo,2.578)
    pane((-1.591,-3.),(1.591,-3.),2.579,2.9)
    f.box(-.206,-3.003,1.307,.583,.062,.032,NICKEL)
    for x in (-.486,.074):
        f.box(x,-3.003,1.231,.027,.051,.181,STEEL)
    for sign in (-1,1):
        branch=[(1.591,-3.),(1.88,-2.711),(1.88,-1.31),(1.88,.04),
                (1.88,1.421),(1.88,2.711),(1.591,3.),(.62,3.)]
        chain=[(x*sign,y) for x,y in branch]
        if sign<0:
            chain=chain[::-1]
        for a,b in zip(chain,chain[1:]):
            pane(a,b,1.154,2.899)
        for z in (1.155,2.591,2.872):
            f.bar((sign*1.881,2.712,z),(sign*1.585,3.008,z),.094,.074,NICKEL)
            f.box(sign*1.133,3.009,z,1.015,.105,.074,STEEL)
        f.box(sign*1.591,3.006,2.009,.079,.097,1.82,NICKEL)
        f.box(sign*1.737,2.858,2.012,.043,.047,1.788,STEEL,sign*pi/4)
    # The glazed transom is entirely above the rear passage.
    pane((.623,3.),(-.623,3.),2.288,2.902)


def _staff_entry(f):
    """A parked sliding leaf on the inside west wall, behind the clear jamb."""
    for sign in (-1,1):
        f.box(sign*.622,3.0,1.456,.079,.194,2.884,PINE)
        f.box(sign*.622,3.107,1.145,.048,.034,2.244,NICKEL)
        f.box(sign*.616,3.001,.092,.107,.246,.161,STEEL)
    f.box(0,3.012,2.276,1.302,.177,.094,PINE)
    f.box(-.509,2.716,2.284,2.587,.118,.119,IRON)
    f.box(-.509,2.654,2.255,2.595,.04,.03,NICKEL)
    for x in (-1.566,-.622,.622):
        f.box(x,2.856,2.297,.064,.331,.068,STEEL)
    f.box(0,3.019,.013,1.22,.247,.015,NICKEL)
    for y in (2.951,3.093):
        f.box(0,y,.021,1.126,.017,.006,GRIP)
    g=f.sub(-1.134,2.688,.019)
    for x in (-.583,.583):
        g.box(x,0,1.105,.064,.063,2.179,TEAL)
    for z,h in ((.064,.079),(.938,.079),(2.148,.092)):
        g.box(0,0,z,1.159,.064,h,TEAL)
    g.box(0,0,.502,1.121,.048,.813,ENAMEL)
    g.face([(.555,0,.973),(-.555,0,.973),(-.555,0,2.107),(.555,0,2.107)],PANE)
    for x in (-.462,.462):
        g.disc(x,-.009,2.208,.047,.037,STEEL,12)
        g.box(x,0,2.174,.044,.061,.111,IRON)
    g.post(.562,-.073,.831,1.219,.016,NICKEL)
    for z in (.852,1.197):
        g.rod((.562,-.079,z),(.562,.005,z),.017,STEEL)
    # Staff credential reader on the fixed jamb, clear of the door.
    f.box(.733,3.096,1.277,.148,.092,.238,IRON)
    f.box(.733,3.149,1.281,.113,.022,.182,INK)
    f.box(.733,3.164,1.343,.073,.011,.016,SIGNAL)
    f.box(0,3.072,2.584,.926,.043,.249,PINE)
    h=f.sub(0,3.099,0,pi)
    _legend(h,'STAFF',0,-.012,2.587,.144,GLOW)


def _enclosure(f,west):
    # Only the plinth and perimeter are solid. The interior floor continues
    # through the northern opening to the staff side of the sales counter.
    f.cut(0,0,.008,.018,3.728,5.994,.261,'ph_joint_floor')
    _wall_band(f,.008,1.041,-.109,0,TEAL)
    _wall_band(f,.015,.138,-.127,-.097,STEEL)
    _wall_band(f,.144,.984,-.116,-.104,ENAMEL)
    for a,b,n in (((-1.615,-3.045),(1.615,-3.045),21),
                  ((1.615,-3.045),(1.935,-2.725),3),
                  ((-1.935,-2.725),(-1.615,-3.045),3),
                  ((1.615,3.045),(.62,3.045),7),
                  ((-.62,3.045),(-1.615,3.045),7),
                  ((1.935,-2.725),(1.935,2.725),35),
                  ((-1.935,2.725),(-1.935,-2.725),35)):
        _tile_band(f,a,b,n)
    _tile_band(f,(1.935,2.725),(1.615,3.045),3)
    _tile_band(f,(-1.615,3.045),(-1.935,2.725),3)
    # Stainless steel over stone. Shallow folds give the lip a continuous highlight.
    _wall_band(f,1.029,1.085,-.153,.0495,NICKEL)
    _wall_band(f,1.083,1.099,-.146,.0415,IRON)
    _wall_band(f,1.095,1.124,-.152,.0475,STEEL)
    f.cut(0,-3.144,1.061,1.114,3.191,.435,.08,NICKEL)
    f.cut(0,-3.126,1.113,1.129,3.154,.413,.076,STEEL)
    f.box(0,-3.356,1.079,3.019,.018,.026,IRON)
    for x in (-1.247,1.247):
        f.bar((x,-3.065,.895),(x,-3.284,1.073),.048,.043,STEEL)
        f.box(x,-3.072,.902,.087,.033,.091,NICKEL)
    # Frame recesses, gaskets, sliding tracks and brass finger pulls.
    for x in (-1.584,-.917,.743,1.584):
        f.box(x,-3.005,2.009,.081,.09,1.821,IRON)
        f.box(x,-3.049,2.009,.052,.041,1.821,NICKEL)
    for z in (1.145,2.579,2.879):
        f.box(0,-3.005,z,3.256,.089,.078,GRIP)
        f.box(0,-3.054,z,3.256,.032,.041,NICKEL)
    for j in range(3):
        f.box(0,-3.058-j*.024,1.152,3.168,.014,.049,STEEL)
    for sign in (-1,1):
        x=sign*1.879
        for y in (-2.681,-1.31,.04,1.421,2.681):
            f.box(x,y,2.016,.103,.064,1.819,IRON)
            f.box(x+sign*.059,y,2.016,.028,.044,1.816,NICKEL)
        for z in (1.155,2.591,2.872):
            f.box(x,0,z,.102,5.472,.074,STEEL)
            a=(sign*1.879,-2.711,z)
            b=(sign*1.581,-3.007,z)
            f.bar(a,b,.098,.079,NICKEL)
        f.box(sign*1.735,-2.852,2.014,.048,.039,1.781,NICKEL,-sign*pi/4)
        x=-.087+sign*.732
        f.post(x,-3.121,1.379,1.592,.014,BRASS)
        for z in (1.385,1.587):
            f.rod((x,-3.121,z),(x,-3.019,z),.016,BRASS)
    _glazing(f)
    _staff_entry(f)
    # The old strip is recessed behind the new enamel marquee.
    f.box(0,-3.169,3.163,3.567,.16,.517,PINE)
    f.box(0,-3.254,3.163,3.493,.029,.477,BRASS)
    f.box(0,-3.277,3.163,3.472,.024,.444,PINE)
    for sign in (-1,1):
        f.box(0,-3.196,3.162+sign*.259,3.621,.264,.042,NICKEL)
        for x in (-1.646,1.646):
            f.disc(x,-3.294,3.161+sign*.142,.015,.019,BRASS,8)
    _legend(f,'售票處',-.732,-3.298,3.162,.307,GLOW,True)
    _legend(f,'TICKETS',.634,-3.302,3.161,.235,GLOW)
    f.box(-.075,-3.298,3.163,.014,.017,.283,BRASS)
    f.box(0,-3.173,2.888,3.081,.103,.032,LAMP)
    for sign in (-1,1):
        f.box(2.014*sign,-.002,3.159,.061,5.399,.444,PINE)
        f.box(2.049*sign,-.002,3.356,.021,5.395,.019,BRASS)
        f.box(2.049*sign,-.002,2.963,.021,5.395,.019,BRASS)
    f.box(1.169,-3.085,2.317,.492,.043,.365,PINE)
    _legend(f,'01' if west else '02',1.169,-3.112,2.322,.214,GLOW)


def _clock(f,x,y,z,r):
    g=f.sub(x,y,z)
    g.disc(0,-.061,0,r,.132,PINE,40)
    g.disc(0,-.131,0,r*.954,.027,BRASS,40)
    g.disc(0,-.145,0,r*.899,.013,PAPER,40)
    g.trim(0,-.155,0,.881*r,.019*r,IRON,40)
    for j in range(60):
        a=TAU*j/60
        length=(.165 if j%5==0 else .063)*r
        width=(.046 if j%5==0 else .015)*r
        g.bar((.827*r*sin(a),-.158,.827*r*cos(a)),
              ((.827*r-length)*sin(a),-.158,(.827*r-length)*cos(a)),
              width,width,INK)
    # Same 10:09 indication as the seaward gable.
    for a,h,d,w,m in ((-55.5,.487,.17,.073,INK),(54,.722,.185,.05,INK),
                      (146,.786,.198,.019,RED)):
        u,v=sin(radians(a))*r,cos(radians(a))*r
        g.bar((-.16*u,-d,-.16*v),(h*u,-d,h*v),r*w,r*w,m)
    g.disc(0,-.184,0,r*.076,.069,BRASS,12)
    g.disc(0,-.223,0,r*.033,.012,INK,10)


def _intercom(f):
    g=f.sub(-.196,-3.014,1.641)
    g.disc(0,.037,0,.138,.055,IRON,32)
    g.disc(0,-.016,0,.143,.051,NICKEL,32)
    g.disc(0,-.047,0,.114,.014,IRON,32)
    g.trim(0,-.057,0,.111,.008,BRASS,32)
    for count,radius in ((1,0),(6,.03),(12,.059),(18,.088)):
        for i in range(count):
            a=i*TAU/count
            g.disc(radius*cos(a),-.056,radius*sin(a),.0072,.008,INK,6)
    for i in range(6):
        a=i*TAU/6
        g.disc(.127*cos(a),-.046,.127*sin(a),.006,.012,STEEL,6)
    # Brushed sliding tray, a projecting fare ticket, and queue microphone.
    f.box(-.206,-3.194,1.132,.571,.251,.011,IRON)
    f.box(-.206,-3.187,1.143,.504,.233,.013,GRIP)
    f.box(-.206,-3.072,1.212,.533,.152,.147,STEEL)
    f.box(-.206,-3.152,1.208,.454,.02,.077,INK)
    f.box(-.206,-3.169,1.197,.464,.038,.013,NICKEL)
    for i in (-1,1):
        f.box(-.206+i*.268,-3.209,1.154,.023,.225,.041,NICKEL)
    f.bar((-.188,-3.159,1.211),(-.188,-3.282,1.165),.113,.008,'ph_ticket')
    f.bar((-.188,-3.224,1.192),(-.188,-3.237,1.187),.108,.005,RED)
    for j in range(6):
        x=-.218+.011*j
        f.bar((x,-3.244,1.185),(x,-3.266,1.176),.005,.005,INK)
    # Small cashless reader, angled up towards the customer.
    h=f.sub(.714,-3.204,1.126,-.115)
    h.cut(0,0,.0,.055,.316,.191,.027,IRON)
    h.sweep([[(-.133,y,a),(.133,y,a),(.133,y,b),(-.133,y,b)]
             for y,a,b in ((-.11,.038,.082),(.119,.07,.231))],INK)
    def panel(x,y,w,d,offset,mat):
        h.face([(a,b,.082+(b+.11)*.149/.229+offset)
                for a,b in ((x-w*.5,y-d*.5),(x+w*.5,y-d*.5),
                            (x+w*.5,y+d*.5),(x-w*.5,y+d*.5))],mat)
    panel(0,.055,.222,.092,.002,METER)
    panel(0,-.043,.193,.077,.002,IRON)
    for y in (-.067,-.048,-.029):
        panel(0,y,.103,.005,.004,IVORY)
    panel(.095,.096,.021,.009,.004,SIGNAL)
    h.box(0,.092,.021,.303,.04,.029,BRASS)
    h.cable([(.111,.107,.048),(.161,.148,.05),(.228,.176,.064),(.247,.216,.064)],
            .008,GRIP)
    # Damped gooseneck and fine grille on the inside of the booth.
    u=f.sub(-.395,-2.576,1.125)
    u.cut(0,0,.0,.047,.18,.213,.023,INK)
    u.box(.033,.066,.051,.023,.047,.01,SIGNAL)
    mic=[(0,-.05,.042),(0,-.071,.217),(.02,-.043,.329),
         (.057,.036,.409),(.114,.16,.469)]
    u.cable(mic,.013,GRIP)
    u.rod((.109,.154,.466),(.148,.228,.504),.027,INK,10)
    for i in range(3):
        t=i*.27
        u.rod((.116+.032*t,.166+.062*t,.472+.032*t),
              (.118+.032*t,.17+.062*t,.474+.032*t),.028,STEEL,8)


def _staff_room(f):
    # Two short returns, leaving a straight 1.11 m staff aisle. A single
    # lintel spans the opening well above the clear head height.
    for side in (-1,1):
        x=side*1.187
        f.box(x,.346,1.459,1.229,.114,2.882,WALL)
        f.box(x,.282,.493,1.214,.037,.944,TEAL)
        for i in (-1,0,1):
            f.box(x+.357*i,.279,1.954,.017,.024,1.871,ENAMEL)
        for z in (.097,.966,2.841):
            f.box(x,.252,z,1.229,.076,.091,WOOD)
        f.box(side*.591,.337,1.251,.072,.173,2.457,PINE)
    f.box(0,.345,2.683,1.166,.122,.432,WALL)
    f.box(0,.343,2.455,1.241,.162,.072,PINE)
    # Shallow rear storage, with sliding clearance behind the parked door.
    f.cut(1.423,1.426,.019,1.809,.67,1.583,.058,TEAL)
    f.box(1.416,1.426,1.819,.69,1.617,.035,OAK)
    for j in range(4):
        z=.298+j*.404
        f.box(1.071,1.426,z,.052,1.438,.361,ENAMEL)
        for k in (-1,1):
            f.box(1.026,1.426+k*.479,z,.054,.194,.042,BRASS)
            f.box(1.033,1.426+k*.274,z,.022,.129,.062,PINE)
    f.cut(-1.446,1.422,.019,.903,.613,1.362,.046,TEAL)
    f.box(-1.446,1.422,.924,.646,1.393,.051,'ph_aged')
    for j in range(4):
        f.box(-1.439,.998+j*.257,1.103,.322,.21,.315,
              (PAPER,ENAMEL,OAK,'ph_ticket')[j])
        f.box(-1.274,.998+j*.257,1.119,.026,.111,.064,PINE)
    # Compact loop over the rear staff entry, with a downlight and release.
    f.box(0,1.621,2.857,1.274,.249,.104,TEAL)
    f.box(0,1.621,2.788,1.131,.154,.036,LAMP)
    f.box(.716,2.897,1.314,.114,.081,.229,IRON)
    f.disc(.716,2.846,1.308,.039,.031,SIGNAL,10)


def _stool(f):
    """Foot ring, adjustable stem and castors. Parked off the staff route."""
    for i in range(5):
        u,v=cos(TAU*i/5),sin(TAU*i/5)
        f.bar((0,0,.168),(.274*u,.274*v,.107),.047,.051,IRON)
        f.post(.274*u,.274*v,.075,.119,.038,NICKEL)
        f.rod((.274*u+.034*v,.274*v-.034*u,.057),
              (.274*u-.034*v,.274*v+.034*u,.057),.039,GRIP,8)
    f.post(0,0,.097,.388,.064,IRON,12)
    f.post(0,0,.364,.723,.045,NICKEL,12)
    for i in range(16):
        a,b=TAU*i/16,TAU*(i+1)/16
        f.rod((.222*cos(a),.222*sin(a),.327),(.222*cos(b),.222*sin(b),.327),
              .015,NICKEL,6)
        if i%4==0:
            f.rod((0,0,.327),(.222*cos(a),.222*sin(a),.327),.016,IRON,6)
    f.cut(0,0,.697,.743,.47,.444,.067,IRON)
    f.cut(0,0,.741,.814,.486,.47,.075,'ph_coat')
    f.bar((0,.176,.71),(0,.252,1.302),.076,.05,STEEL)
    f.cut(0,.241,1.044,1.388,.469,.094,.036,'ph_coat')
    f.box(0,.191,1.227,.381,.026,.239,TEAL)


def _desk(f,west):
    # Real writing surface with drawer pedestals on either side of the
    # operator's knees. Its inner edge is 1.84 m south of the booth centre.
    f.box(0,-2.413,1.12,3.592,1.146,.053,'ph_aged')
    f.box(0,-1.838,1.101,3.628,.047,.068,OAK)
    for side in (-1,1):
        x=side*1.454
        f.cut(x,-2.422,.018,1.098,.658,1.046,.043,TEAL)
        for j in range(3):
            z=.249+j*.32
            f.box(x,-1.891,z,.577,.034,.289,ENAMEL)
            f.box(x,-1.856,z+.054,.199,.053,.029,BRASS)
    f.box(0,-2.82,.853,2.264,.146,.164,IRON)
    f.cable([(.61,-2.562,1.128),(.61,-2.562,.922),(.61,-2.796,.857),
             (1.17,-2.796,.857)],.014,GRIP)
    _stool(f.sub(-.962,-1.093,0,-.214))
    _clock(f,-1.131,.252,2.177,.354)
    # Pin board with a folded fare schedule and route-strip insert.
    board=f.sub(.963,1.181)
    board.box(.228,-.941,2.148,1.036,.069,1.008,WOOD)
    board.box(.228,-.985,2.148,.992,.026,.95,'ph_cork')
    for idx,(x,z) in enumerate(((-.042,2.21),(.421,2.155))):
        board.box(x,-1.008,z,.389,.677,.016,PAPER)
        board.box(x,-1.022,z+.271,.363,.016,.081,PINE if idx else RED)
        for j in range(7):
            board.box(x-.033,-1.021,z+.151-.061*j,.235 if j%3 else .191,.011,.014,IRON)
            board.box(x+.129,-1.021,z+.151-.061*j,.056,.011,.014,IRON)
        board.disc(x,-1.036,z+.321,.015,.019,BRASS,8)
    # Terminal back, vent slots, pivot, stand and a real keyboard.
    g=f.sub(.417,-2.467,1.147,.296 if west else -.157)
    g.cut(0,.009,.0,.037,.481,.304,.042,IRON)
    g.post(0,0,.028,.354,.038,NICKEL,10)
    g.rod((-.094,0,.304),(.094,0,.304),.046,IRON,10)
    g.cut(0,0,.186,.576,.611,.079,.025,INK)
    g.box(0,.043,.378,.569,.011,.335,METER)
    g.box(0,-.047,.376,.324,.039,.23,IRON)
    for i in range(10):
        g.box(-.221+i*.049,-.044,.51,.027,.009,.042,GRIP)
    g.box(0,-.069,.361,.171,.017,.051,INK)
    g.box(.261,-.044,.213,.017,.011,.01,SIGNAL)
    g.cable([(.114,-.054,.274),(.162,-.089,.172),(.083,-.111,.071),
             (.173,-.168,.026),(.33,-.188,.013)],.009,GRIP)
    g.cut(0,.311,.0,.019,.456,.167,.015,INK)
    for j in range(4):
        for i in range(10):
            g.box(-.194+.043*i,.254+.035*j,.024,.037,.03,.011,STEEL)
    # Side-loading ticket printer and visible paper spindle.
    g=f.sub(-1.016,-2.486,1.145)
    g.cut(0,0,0,.195,.431,.381,.043,ENAMEL)
    g.cut(0,0,.189,.23,.448,.398,.047,IRON)
    g.box(0,-.199,.166,.36,.034,.071,INK)
    g.box(0,-.228,.142,.381,.079,.023,NICKEL)
    g.box(.137,-.216,.271,.064,.031,.033,SIGNAL)
    for x in (-.178,.178):
        g.box(x,.024,.339,.031,.112,.251,STEEL)
    g.rod((-.219,.024,.419),(.219,.024,.419),.041,IRON,12)
    for x in (-.071,.071):
        g.rod((x-.059,.024,.419),(x+.059,.024,.419),.118,PAPER,20)
        g.rod((x-.061,.024,.419),(x+.061,.024,.419),.046,'ph_cork',14)
    g.bar((-.067,-.095,.418),(-.067,-.151,.239),.119,.006,PAPER)
    g.box(-.067,-.151,.23,.154,.033,.022,GRIP)
    g.bar((.021,-.21,.155),(.021,-.31,.128),.121,.009,'ph_ticket')
    for i in range(3):
        x=1.421
        y=-2.596+i*.301
        f.post(x,y,1.145,1.284,.118,PAPER,16)
        f.post(x,y,1.283,1.287,.049,'ph_cork',10)
        f.post(x,y,1.286,1.288,.037,INK,10)
    f.box(0,-1.811,2.873,2.491,.226,.064,TEAL)
    f.box(0,-1.811,2.829,2.268,.157,.039,LAMP)


def _booths(p):
    for sign,label in ((-1,'03_West'),(1,'04_East')):
        f=p.sub(sign*4.42,-24)
        f.group(label+'_Glazed_booth')
        _enclosure(f,sign<0)
        f.group(label+'_Staff_aisle')
        _staff_room(f)
        f.group(label+'_Ticket_office')
        _desk(f,sign<0)
        f.group(label+'_Fare_tray')
        _intercom(f)


def _gates(p):
    p.group('05_Interchange')
    # The clear width between old stiles remains 830 mm. Readers and folded
    # leaves stay within the original 450 mm pedestal width on either side.
    for i in range(-5,6):
        f=p.sub(i*1.28,-16.20)
        f.cut(0,0,.928,1.007,.448,1.505,.044,STEEL)
        f.box(0,-.749,.486,.407,.043,.856,NICKEL)
        f.box(0,-.774,.486,.34,.019,.776,STEEL)
        f.box(0,-.788,.18,.321,.016,.131,GRIP)
        f.box(0,-.791,.707,.327,.031,.231,INK)
        for sign in (-1,1):
            f.bar((0,-.814,.788),(.092*sign,-.814,.701),.024,.023,
                  SIGNAL if i<4 else RED)
            f.box(sign*.198,-.059,.973,.039,1.277,.053,IRON)
            f.box(sign*.197,.172,1.041,.033,.718,.098,NICKEL)
        f.box(0,-.816,.697,.026,.017,.137,SIGNAL if i<4 else RED)
        f.disc(0,-.801,.377,.047,.021,IRON,10)
        f.box(0,-.814,.377,.036,.009,.012,NICKEL)
        # The factory light strip remains visible through a narrow bezel.
        f.cut(0,-.45,.989,1.078,.368,.434,.041,IRON)
        f.box(0,-.466,1.083,.316,.347,.019,INK)
        f.box(0,-.384,1.098,.246,.128,.012,METER)
        f.box(0,-.536,1.102,.223,.137,.019,PINE)
        for n in range(3):
            f.box(0,-.496-n*.03,1.113,.124-.021*n,.012,.007,GLOW)
        f.box(0,.23,1.011,.323,.738,.017,IRON)
        for n in range(5):
            f.box(0,.014+n*.116,1.023,.262,.052,.01,STEEL)
        f.box(0,.699,.824,.321,.142,.248,INK)
        f.box(0,.775,.836,.182,.021,.031,RED)
    p.group('06_Gate_header')
    g=p.sub(0,-17.485,0)
    g.box(0,0,2.826,5.763,.169,.586,IRON)
    g.box(0,-.087,2.827,5.694,.023,.535,ENAMEL)
    g.box(0,-.107,2.827,5.658,.029,.502,PINE)
    _legend(g,'入閘',-.737,-.133,2.825,.333,GLOW,True)
    _legend(g,'WAY IN',.528,-.134,2.825,.276,GLOW)
    for sign in (-1,1):
        x=sign*2.22
        g.box(x,-.144,2.826,.046,.04,.309,GLOW)
        for k in (-1,1):
            g.bar((x,-.143,2.982),(x+.139*k,-.143,2.834),.041,.041,GLOW)
        g.post(x,0,3.114,3.993,.023,STEEL)
        g.post(x,0,3.965,4.01,.087,IRON)
        g.post(x,0,3.113,3.218,.044,NICKEL)
    # Small electronic sailing board above the right bank of stiles.
    h=p.sub(4.982,-17.458,0)
    h.box(0,0,2.827,3.169,.206,.581,PINE)
    h.box(.238,-.109,2.827,2.563,.034,.495,INK)
    h.box(-1.299,-.121,2.827,.447,.044,.485,RED)
    _legend(h,'7',-1.299,-.153,2.835,.293,GLOW)
    _legend(h,'TST',-.583,-.134,2.831,.246,METER)
    _legend(h,'10:15',.779,-.135,2.831,.246,GLOW)
    for x in (-1.098,1.098):
        h.post(x,0,3.114,3.995,.027,IRON)
        h.box(x,0,3.982,.175,.132,.036,STEEL)
    # Larger counter-level departure strip for the close view.
    for sign in (-1,1):
        f=p.sub(sign*4.42,-24)
        f.box(1.155,-3.052,1.779,.628,.091,.502,IRON)
        f.box(1.155,-3.109,1.779,.589,.034,.46,INK)
        f.box(1.155,-3.135,1.763,.486,.009,.013,TEAL)
        _legend(f,'TST',1.194,-3.137,1.891,.104,METER)
        _star(f,.956,-3.141,1.895,.061,GLOW)
        _legend(f,'10:15',1.163,-3.138,1.662,.102,GLOW)


def _fan(g):
    """A guarded three blade circulating fan. The rotor is static."""
    g.disc(0,.188,0,.109,.201,PINE,16)
    g.disc(0,.291,0,.096,.033,IRON,16)
    for j in range(4):
        g.disc(0,.159+j*.028,0,.119,.011,STEEL,16)
    g.disc(0,.049,0,.047,.149,BRASS,12)
    for i in range(3):
        v=TAU*i/3-.38
        def blade(r,width,turn,twist):
            c,t=cos(v+turn),sin(v+turn)
            return [(r*c-a*t,b+twist*a,r*t+a*c)
                    for a,b in ((-width,-.005),(width,-.005),(width,.005),(-width,.005))]
        g.sweep([blade(.037,.022,-.11,.14),blade(.143,.062,.043,.26),
                 blade(.259,.087,.27,.384),blade(.314,.06,.351,.423),
                 blade(.336,.016,.396,.467)],IRON)
    for radius,y in ((.357,.062),(.357,-.063),(.315,-.098),(.242,-.116),(.161,-.134)):
        g.trim(0,y,0,radius,.0056 if radius<.35 else .009,INK,24)
    for j in range(18):
        a=TAU*j/18
        u,v=cos(a),sin(a)
        g.rod((u*.046,-.153,v*.046),(u*.317,-.1,v*.317),.0044,INK,5)
        g.rod((u*.317,-.1,v*.317),(u*.358,-.062,v*.358),.0052,INK,5)
        if j%3==0:
            g.rod((u*.353,-.064,v*.353),(u*.353,.064,v*.353),.008,INK,6)
            g.rod((u*.353,.064,v*.353),(u*.087,.121,v*.087),.007,INK,6)
    g.disc(0,-.143,0,.071,.034,IRON,16)
    g.disc(0,-.164,0,.052,.013,BRASS,16)
    g.disc(0,-.174,0,.038,.014,PINE,16)
    _star(g,0,-.182,0,.031,GLOW)


def _ventilation(p):
    p.group('07_Wharf_fans')
    # The canopy bracket bolts into the outside return of the east kiosk.
    p.box(6.687,-26.526,3.238,.754,.147,.126,PINE)
    p.bar((6.453,-26.526,3.067),(6.947,-26.526,3.24),.064,.068,STEEL)
    p.post(6.886,-26.526,2.618,3.323,.038,IRON)
    p.post(6.886,-26.526,3.273,3.301,.078,BRASS)
    g=p.sub(6.872,-26.894,2.605,-.462)
    _fan(g)
    p.s.rod(g.p(0,.238,.002),p.p(6.886,-26.526,2.668),.049,STEEL,n=8)
    p.cable([(6.886,-26.529,3.318),(6.886,-26.529,3.644),
             (6.886,-26.386,3.727),(6.886,-22.16,3.727)],.019,IRON)
    for sign,y in ((-1,-13),(1,5)):
        x=sign*7.6
        p.box(x,y-.217,2.58,.219,.076,.51,TEAL)
        p.rod((x,y-.251,2.61),(x,y-.553,2.68),.051,IRON)
        p.cable([(x,y-.27,2.779),(x,y-.27,2.92),(x,y-.209,2.988),
                 (x,y-.209,3.775)],.018,STEEL)
        g=p.sub(x,y-.757,2.668,-sign*.293)
        _fan(g)
        p.s.rod(g.p(0,.239,0),p.p(x,y-.519,2.67),.034,STEEL,n=8)


def _seats(p):
    p.group('08_Varnished_benches')
    for j,y in enumerate((-13,-4,5,14,23)):
        for x in (-7.6,7.6):
            # The structural timbers already exist. Add separate slats to
            # exposed seating faces, bronze end stops and cast metal arms.
            for direction in (-1,1):
                f=p.sub(x,y,0,0 if direction>0 else pi)
                for i in range(5):
                    a=.714+i*.161
                    f.box(a,0,.526,.148,4.59,.027,OAK if (i+j)%3 else BEECH)
                for i in range(3):
                    f.box(1.463,0,.613+i*.125,.044,4.589,.111,WOOD if i==0 else OAK)
                f.box(1.549,0,.952,.161,4.638,.046,WOOD)
                f.box(.623,0,.473,.029,4.591,.124,WOOD)
                for sign in (-1,1):
                    u=sign*2.167
                    f.bar((.776,u,.522),(.692,u,.718),.062,.061,PINE)
                    f.bar((.691,u,.719),(.828,u,.788),.062,.062,PINE)
                    f.box(1.16,u,.793,.681,.077,.069,PINE)
                    f.box(1.139,u,.839,.638,.096,.031,WOOD)
                    f.box(1.11,u,.291,.707,.104,.104,TEAL)
                    f.box(.817,u,.142,.096,.102,.284,TEAL)
                    for n in range(2):
                        f.post(.791+n*.56,u,.531,.547,.017,BRASS,6)
            # Painted collars at the column foot and capital.
            p.post(x,y,.803,.856,.233,NICKEL,12)
            p.post(x,y,3.291,3.414,.257,TEAL,12)
            p.post(x,y,3.413,3.511,.309,IVORY,12)
            p.post(x,y,3.497,3.734,.373,IVORY,12)


def _services(p):
    p.group('09_Soffit_and_conduit')
    supports=(-31.38,-22,-13,-4,5,14,23,32)
    for y in supports:
        p.box(0,y,3.869,26.49,.449,.263,WALL)
        p.box(0,y,3.738,26.443,.423,.039,IVORY)
        for sign in (-1,1):
            p.box(sign*12.37,y,3.679,1.45,.54,.107,ENAMEL)
            p.bar((sign*13.106,y,3.158),(sign*11.94,y,3.681),.317,.21,WALL)
    for x in (-10.876,-7.608,-1.446,1.446,7.608,10.876):
        p.box(x,0,3.927,.201,75.946,.147,WALL)
    for x,z,r,m in ((-3.278,3.587,.066,IVORY),(-3.028,3.586,.035,ENAMEL),
                    (3.266,3.602,.047,WALL),(7.117,3.584,.029,STEEL),
                    (-10.182,3.488,.071,TEAL)):
        p.rod((x,-31.381,z),(x,33.661,z),r,m,12)
        for i,y in enumerate(supports):
            p.post(x,y,z+r*.52,3.773,.024,STEEL)
            p.rod((x,y-.064,z),(x,y+.064,z),r+.013,STEEL,10)
            if i<4:
                p.rod((x,y+.936,z),(x,y+1.063,z),r+.012,
                      RED if x==-3.278 and i%2==0 else IVORY,10)
                p.rod((x,y+.99,z),(x,y+1.011,z),r+.021,IRON,8)
        # Turn into a transverse header through the end beams.
        p.post(x,33.661,z,3.986,r,m,10)
    for x,y,z,sign,r,size in ((-3.278,-31.381,3.587,-1,.066,.554),
                              (-3.028,-31.381,3.586,-1,.035,.829),
                              (3.266,-31.381,3.602,1,.047,.829),
                              (7.117,-31.381,3.584,1,.029,.446),
                              (-10.182,-31.381,3.488,-1,.071,.283)):
        # Continuous elbows joining the vertical services at the arcade.
        route=[(x+sign*size*(1-cos(t)),y-size*sin(t),z)
               for t in (pi*k/12 for k in range(7))]
        end=12.79*sign
        route.append((end,y-size,z))
        p.cable(route,r,IVORY if r>.03 else STEEL,10)
        p.post(end,y-size,z,3.986,r,IVORY)
    # Main branch and a clearly visible bronze valve wheel near the counter.
    p.rod((-3.266,-29.136,3.586),(-8.88,-29.136,3.586),.062,IVORY,10)
    for x in (-3.339,-4.736,-6.041,-8.792):
        p.rod((x-.083,-29.136,3.586),(x+.083,-29.136,3.586),.084,STEEL,10)
        p.post(x,-29.136,3.647,3.99,.018,STEEL,6)
    p.rod((-5.637,-29.136,3.586),(-5.292,-29.136,3.586),.105,RED,12)
    p.rod((-5.461,-29.137,3.586),(-5.461,-29.371,3.586),.036,BRASS,8)
    p.trim(-5.461,-29.362,3.586,.123,.013,RED,16)
    for i in range(3):
        t=i*TAU/3
        p.rod((-5.461,-29.362,3.586),(-5.461+.121*cos(t),-29.362,3.586+.121*sin(t)),
              .009,RED,6)
    p.post(-8.88,-29.136,3.586,3.991,.062,IVORY)
    for sign in (-1,1):
        x=sign*4.388
        p.box(x,-23.29,3.511,.477,.781,.141,PINE)
        p.box(x,-23.29,3.591,.509,.792,.024,STEEL)
        p.rod((x,-23.29,3.541),(sign*3.103,-23.29,3.541),.026,STEEL)
        p.cable([(x,-23.596,3.546),(x,-24.31,3.598),
                 (x,-25.781,3.598),(x,-26.102,3.432)],.027,IRON)
        # Covered electrical tray behind the fare-line headers.
        p.box(sign*6.648,-17.105,3.645,13.249,.262,.129,TEAL)
        for j in range(5):
            u=sign*(.928+j*2.688)
            p.post(u,-17.106,3.693,3.996,.022,STEEL)
            p.box(u,-17.106,3.579,.071,.276,.034,STEEL)
    for x in (-2.22,2.22,3.884,6.08):
        p.cable([(x,-17.107,3.592),(x,-17.446,3.561),
                 (x,-17.482,3.388),(x,-17.482,3.083)],.013,INK)


def _luminaire(f,length,hang):
    """Double fluorescent tubes below a folded, painted metal reflector."""
    z=4.-hang
    for sign in (-1,1):
        y=sign*(length*.5-.165)
        f.post(0,y,z+.061,3.979,.016,STEEL)
        f.post(0,y,3.968,3.999,.071,IVORY,8)
    f.box(0,0,z+.086,.209,length,.111,ENAMEL)
    f.box(0,0,z+.023,.306,length+.049,.038,IVORY)
    for sign in (-1,1):
        f.box(.143*sign,0,z-.013,.021,length+.049,.088,STEEL)
        f.box(0,sign*(length*.5-.024),z-.033,.284,.069,.092,IVORY)
        f.rod((.059*sign,-length*.5+.047,z-.039),
              (.059*sign,length*.5-.047,z-.039),.027,LAMP,10)


def _lighting(p):
    p.group('10_Station_lighting')
    points=[]
    def area(name,eye,target,w,h,watts,color):
        points.append(('P7_'+name,p.p(*eye),p.p(*target),(w,h),watts,color))
    neutral=(1.,.864,.69)
    warm=(1.,.779,.533)
    for i,y in enumerate((-33.951,-25.066,-19.534,-10.295,-1.27,7.696,16.736,25.674,34.659)):
        _luminaire(p.sub(.031,y),2.233,.432)
        if i in (0,1,2,4,6,8):
            area('Axis_%02d'%i,(.031,y,3.438),(.031,y,.43),.284,2.2,
                 125 if i<3 else 146,neutral)
    for sign,name in ((-1,'West'),(1,'East')):
        x=sign*4.42
        _luminaire(p.sub(sign*4.68,-30.174,0,pi*.5),2.373,.451)
        area(name+'_Window',(sign*4.68,-30.174,3.415),(x,-27.373,1.484),2.324,.297,112,warm)
        area(name+'_Clerk',(x,-25.811,2.771),(x,-26.019,1.187),2.086,.18,46,warm)
        for j,y in enumerate((-14.93,-6.28,2.69,11.61,20.69,29.73)):
            _luminaire(p.sub(sign*5.076,y),1.827,.477)
            if j in (0,3):
                area(name+'_Benches_%02d'%j,(sign*5.076,y,3.386),
                     (sign*6.443,y,.634),.259,1.796,97,neutral)
    p.s.pierhall_lights=points


def build(s,g):
    """Add the new layer after the main harbour structures. No replacement meshes."""
    _materials(s)
    p=_Bay(s)
    _floor(p)
    _booths(p)
    _gates(p)
    _seats(p)
    _services(p)
    _ventilation(p)
    _lighting(p)
    s.camera('08e.P7_Ticket_Hall',p.p(-.82,-35.70,1.621),p.p(.75,-12.6,1.626),lens=22)
    s.camera('08f.P7_Ticket_Window',p.p(-2.19,-32.35,1.62),
             p.p(-4.23,-26.60,1.759),lens=28)
