"""West Kowloon Art Park and the harbour-facing museums. Static metre-scale model.

The five site identifiers are from the project building survey. Footprints are
kept in district space. Display modules and architectural details are original.
Reference dimensions and material descriptions:
https://www.mplus.org.hk/en/the-building/design/
https://www.mplus.org.hk/en/the-building/facts-stats/
https://www.hkpm.org.hk/en/about/the-building
https://www.asiainfrasolutions.com/ais-project/art-park-west-kowloon-cultural-district/
"""
from math import pi, sin, cos, acos, hypot, ceil, atan2

TAU=2*pi
PALACE='3401818070T20220621'
FREESPACE='3415817888T20210326'
PAVILION='3423517931T20170627'
MPLUS='3444117991T20210408'
PODIUM='3443918016P20210521'
_SURVEY={
    PALACE:[(-391.915,1824.299),(-391.989,1810.635),(-388.239,1810.634),
            (-388.232,1786.461),(-420.371,1783.298),(-442.175,1783.279),
            (-473.973,1786.374),(-473.974,1853.534),(-444.524,1856.708),
            (-427.759,1856.727),(-388.15,1853.632),(-388.153,1829.293),
            (-389.885,1829.282),(-389.885,1824.299)],
    PODIUM:[(42.889,1881.804),(55.626,1702.313),(48.619,1701.815),
            (50.09,1680.731),(-66.371,1673.359),(-74.106,1784.393),
            (-84.957,1784.35),(-95.518,1786.865),(-105.193,1791.772),
            (-109.521,1795.05),(-111.457,1798.45),(-77.759,1824.845),
            (-27.13,1860.827),(-5.582,1878.565)],
    MPLUS:[(-64.58,1743.309),(45.193,1750.959),(46.026,1739.033),(-63.747,1731.383)],
    FREESPACE:[(-324.572,1633.306),(-304.845,1666.059),(-282.95,1652.901),
               (-279.673,1658.437),(-259.715,1646.453),(-269.217,1631.405),
               (-266.909,1629.987),(-280.669,1607.023)],
    PAVILION:[(-212.219,1667.253),(-215.887,1670.399),(-217.258,1668.871),
              (-227.839,1677.93),(-214.813,1693.121),(-201.604,1681.803),
              (-202.717,1680.474),(-201.512,1679.466)]
}
_PUBLIC_IDS=tuple(_SURVEY)

TILE='wfr_celadon'
SEAM='wfr_iron'
RIDGE='wfr_jade'
BRONZE='wfr_bronze'
GLASS='wfr_foyer'
RIB='wfr_glaze'
SAND='wfr_sand'
COPPER='wfr_copper'
RED='wfr_lacquer'
PAVE='wfr_granite'
TIMBER='wfr_deck'
STONE='wfr_cast'
RAMP='wfr_tarmac'
LINE='wfr_linear'
PARK='wfr_meadow'
LAWN='wfr_fescue'
FERN='wfr_fern'
CANOPY=('wfr_camphor','wfr_banyan','wfr_pongamia','wfr_bauhinia')


def _mats(s):
    for name,rgb,metal,rough in [
        (TILE,'#234748',.18,.35),(SEAM,'#1E2A30',.46,.41),
        (RIDGE,'#446761',.21,.24),(RIB,'#315853',.22,.31),
        (BRONZE,'#B6884A',.49,.35),(COPPER,'#9C663D',.58,.46),
        (RED,'#A44731',.22,.51),(SAND,'#D9AE6F',.42,.34),
        (PAVE,'#B2A99A',.02,.68),(TIMBER,'#946B4A',.02,.72),
        (STONE,'#A09685',.02,.71),(RAMP,'#545B5C',.05,.83),
        (PARK,'#7D965A',.0,.83),(LAWN,'#65834C',.0,.84),
        (FERN,'#496C42',.0,.85),('wfr_bark','#5B4838',.0,.81),
        ('wfr_solar','#263D50',.41,.21),('wfr_tidal','#536B6B',.25,.49),
        (CANOPY[0],'#537746',0,.79),(CANOPY[1],'#365D43',0,.8),
        (CANOPY[2],'#69884D',0,.81),(CANOPY[3],'#4F754C',0,.8)]:
        s.mat(name,rgb,metal=metal,rough=rough)
    s.mat(GLASS,'#5A8284',metal=.27,rough=.15,alpha=.59)
    s.mat(LINE,'#F9D191',emit=.82,rough=.38)
    s.mat('wfr_display1','#8BCDBF',emit=.55,rough=.34)
    s.mat('wfr_display2','#E5D59A',emit=.59,rough=.34)


class _Base:
    def __init__(self,s,x=0,y=0,yaw=0):
        self.s,self.x,self.y,self.a=s,x,y,yaw
        self.c,self.t=cos(yaw),sin(yaw)

    def p(self,x,y,z):
        return self.x+x*self.c-y*self.t,self.y+x*self.t+y*self.c,z

    def frame(self,x,y,a=0):
        u,v,z=self.p(x,y,0)
        return _Base(self.s,u,v,self.a+a)

    def group(self,name):
        self.s.group('WK.01.Shore.'+name)

    def box(self,x,y,z,w,d,h,m):
        self.s.box(self.p(x,y,z),(w,d,h),m,yaw=self.a)

    def rod(self,a,b,r,m,n=8):
        self.s.rod(self.p(*a),self.p(*b),r,m,n=n)

    def pole(self,x,y,a,b,r,m,n=8):
        self.rod((x,y,a),(x,y,b),r,m,n)

    def beam(self,a,b,w,h,m):
        self.s.beam(self.p(*a),self.p(*b),w,h,m)

    def face(self,points,m):
        self.s.face([self.p(*p) for p in points],m)

    def loft(self,layers,m,cap=True):
        self.s.loft([[self.p(*p) for p in layer] for layer in layers],m,cap=cap)

    def slab(self,pts,a,b,m):
        self.s.slab([self.p(u,v,0)[:2] for u,v in pts],a,b,m)

    def oval(self,x,y,z0,z1,w,d,m,n=16):
        self.slab([(x+w*cos(TAU*i/n),y+d*sin(TAU*i/n)) for i in range(n)],z0,z1,m)

    def barrier(self,a,b,m='silver',pitch=2.6,h=1.16):
        dx,dy,dz=(b[i]-a[i] for i in range(3))
        length=hypot(dx,dy)
        if length<.12:
            return
        n=max(1,ceil(length/pitch))
        for k in range(n+1):
            t=k/n
            self.box(a[0]+dx*t,a[1]+dy*t,a[2]+dz*t+h/2,.072,.073,h,m)
        for z in (.46*h,h):
            self.beam((a[0],a[1],a[2]+z),(b[0],b[1],b[2]+z),.078,.073,m)


def _footprints(g):
    footprints=dict(_SURVEY)
    for row in g.get('sites',[]):
        if row[2] in _PUBLIC_IDS and row[8]:
            ring=row[8][0][0][0]
            if len(ring)>=3:
                footprints[row[2]]=[(p[0],p[1]) for p in ring]
    return footprints


def _solid(f,poly,base,top,m):
    """Ear clip actual concave walls, including the tapered HKPM entrance recess."""
    a=list(poly)
    if a[0]==a[-1]:
        a.pop()
    if sum(x*v-y*u for (x,y),(u,v) in zip(a,a[1:]+a[:1]))<0:
        a.reverse()
    for (x,y),(u,v) in zip(a,a[1:]+a[:1]):
        f.face([(x,y,base),(u,v,base),(u,v,top),(x,y,top)],m)
    def turn(p,q,r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    while len(a)>=3:
        for i,q in enumerate(a):
            p,r=a[i-1],a[(i+1)%len(a)]
            if turn(p,q,r)<=1e-7:
                continue
            if any(min(turn(p,q,t),turn(q,r,t),turn(r,p,t))>=-1.e-8
                   for t in a if t not in (p,q,r)):
                continue
            f.face([(x,y,top) for x,y in (p,q,r)],m)
            f.face([(x,y,base) for x,y in (r,q,p)],m)
            del a[i]
            break
        else:
            break


def _tree(f,x,y,z,scale,k):
    """Branched trunk and irregular broadleaf crown, with open space below."""
    phase=k*2.39996
    a,b=x+.24*scale*cos(phase),y+.24*scale*sin(phase)
    f.rod((x,y,z-.09),(a,b,z+3.43*scale),.235*scale,'wfr_bark',7)
    for j in range(3):
        t=phase+j*2.0944
        u,v=cos(t),sin(t)
        cx=a+1.39*scale*u
        cy=b+1.39*scale*v
        cz=z+(4.37+.51*j+.46*sin(k*1.74))*scale
        f.rod((a,b,z+2.31*scale),(cx,cy,cz),.104*scale,'wfr_bark',5)
        rings=[]
        for dz,r in [(-.89,.61),(.39,1.04),(1.76,.81),(2.49,.33)]:
            pts=[]
            for n in range(7):
                angle=TAU*n/7+t
                size=scale*r*(2.36+.43*sin(n*3.76+t))
                pts.append((cx+size*cos(angle),cy+size*sin(angle),
                            cz+scale*(dz+.19*sin(n*5.88+phase))))
            rings.append(pts)
        f.loft(rings,CANOPY[(k+j)%4])


def _plant(f,x,y,z,w,d,k):
    f.box(x,y,z+.21,w,d,.43,STONE)
    f.box(x,y,z+.447,w-.27,d-.23,.09,FERN)
    n=max(1,int(w/2.4))
    for i in range(n):
        u=x+w*((i+.5)/n-.5)
        f.s.ball(f.p(u,y,z+.654),(min(1.53,.58*w),.43*d,.4+.24*cos(k+i)**2),CANOPY[(i+k)%4],n=7)


def _track_lights(f,x,y,z,direction):
    g=f.frame(x,y,direction)
    g.pole(0,0,z,z+.54,.206,SEAM)
    g.pole(0,0,z+.54,z+5.58,.113,'steel')
    g.beam((0,0,z+5.26),(1.46,0,z+5.85),.19,.17,'steel')
    g.box(1.59,0,z+5.845,1.22,.46,.174,SEAM)
    g.box(1.62,0,z+5.73,1.07,.377,.075,LINE)


def _plant_room(f,x,y,z,w,d,count):
    f.box(x,y,z+.26,w,d,.52,SEAM)
    for i in range(count):
        u=x+w*((i+.5)/count-.5)
        f.box(u,y,z+.961,w/count-.287,d-.215,1.08,'steel')
        f.pole(u,y,z+1.49,z+1.64,min(d*.37,w/count*.381),SEAM,12)
        f.pole(u,y,z+1.63,z+1.66,min(d*.25,w/count*.262),'silver',10)
        for j in (-1,0,1):
            f.box(u,y+j*d*.12,z+1.69,min(d*.52,w/count*.49),.087,.069,SEAM)


def _rooftop_pv(f,x,y,z,cols,rows):
    for j in range(rows):
        v=y+4.41*(j-(rows-1)/2)
        for i in range(cols):
            u=x+5.8*(i-(cols-1)/2)
            f.box(u,v,z+.35,3.54,.55,.72,'steel')
            f.beam((u,v-1.85,z+.19),(u,v+1.85,z+1.32),5.66,.144,'wfr_solar')
            f.beam((u,v-1.85,z+.24),(u,v+1.85,z+1.37),.076,.188,'silver')
            f.box(u,v,z+.869,5.65,.086,.075,'silver')


def _media(f):
    # 118 x 48 tubes span the south 110 m x 65.8 m media field. The bands are
    # an original still motif carried on the mullions, with no image plane.
    f.group('Mplus.04_South_display')
    dx=110/118
    dz=65.8/48
    for k in range(118):
        x=-55+dx*(k+.5)
        f.box(x,-6.079,67.65,.299,.285,65.80,RIDGE if k%3 else TILE)
        f.box(x,-6.249,67.65,.178,.061,65.80,SEAM)
        for j in range(48):
            z=34.75+dz*j+.086
            a=(j-21.1)-6.8*sin(k*.051)-3.4*cos(k*.113)
            active=abs(a)<.82 or abs(a+5.1)<.63 or abs(a-4.6)<.56
            m='wfr_display1' if active else 'wfr_display2' if abs(a-1.94)<.39 else RIB
            f.face([(x-.059,-6.288,z),(x+.059,-6.288,z),
                    (x+.059,-6.288,z+dz-.172),(x-.059,-6.288,z+dz-.172)],m)
    f.box(0,-6.126,34.13,109.97,.283,1.14,TILE)
    f.box(0,-6.117,101.34,109.97,.291,1.49,RIDGE)


def _mplus(f,p):
    g=f.frame(-9.277,1741.17,atan2(7.65,109.773))
    f.group('Mplus.01_Survey_plinth')
    _solid(f,p[PODIUM],4.932,6.0,STONE)
    # The service forecourt extends to both separate buildings at the north
    # edge. Its upper surface stops at the original 12.7 m service threshold.
    north=[(42.889,1881.804),(48.719,1799.64),(-74.106,1784.393),
           (-84.957,1784.35),(-95.518,1786.865),(-105.193,1791.772),
           (-109.521,1795.05),(-111.457,1798.45),(-77.759,1824.845),
           (-27.13,1860.827),(-5.582,1878.565)]
    _solid(f,north,5.998,12.694,'wfr_tidal')
    for i in range(5):
        g.box(0,-65.69+i*.43,5.1+i*.198,44.2,.441,.201,PAVE)
    f.group('Mplus.02_Ground_loggia')
    g.box(0,0,12.98,89.75,108.41,13.96,SEAM)
    for j in range(4):
        d,w=(54.25,89.94) if j%2==0 else (45.09,108.46)
        a=g.frame(0,0,j*pi/2)
        a.box(0,-d,12.81,w,.339,13.58,GLASS)
        for side in (-1,1):
            a.box(side*w*.351,-d-.23,12.901,w*.276,.64,13.65,STONE)
            for k in range(9):
                a.box(side*(w*.224+k*w*.031),-d-.565,12.91,.29,.474,13.69,'concrete')
        for k in range(-8,9):
            a.box(k*w*.026,-d-.305,12.94,.149,.302,13.823,'silver')
        for k in range(-4,5):
            x=k*9.88
            a.box(x,-d-5.28,12.95,.979,1.47,13.92,STONE)
            a.box(x,-d-5.27,18.982,3.647,2.31,1.881,STONE)
            if k in (-4,4):
                continue
            x+=3.88
            a.pole(x,-d-4.27,16.97,19.98,.044,'black')
            a.loft([[(x+r*cos(t*TAU/12),-d-4.27+r*sin(t*TAU/12),z)
                     for t in range(12)] for z,r in [(16.19,.82),(16.64,.64),(16.99,.16)]],TILE)
            a.pole(x,-d-4.27,16.126,16.201,.72,LINE,12)
        a.box(0,-d-.415,12.575,w,.391,.385,SEAM)
        a.box(0,-d-.492,9.89,18.96,.665,.497,'steel')
        for k in range(-4,5):
            a.box(k*2.18,-d-.537,7.96,.096,.269,3.91,'silver')
    g.group('Mplus.03_Terracotta_podium')
    g.box(0,0,20.104,109.97,127.24,.474,'concrete')
    g.box(0,0,26.08,109.94,127.20,11.82,TILE)
    g.box(0,0,32.095,110.08,127.41,.409,STONE)
    for j in range(4):
        a=g.frame(0,0,j*pi/2)
        d,w=(63.598,109.97) if j%2==0 else (54.97,127.2)
        count=int(w/.665)
        step=w/count
        for i in range(count):
            x=(i+.5)*step-w/2
            # Half-round ceramic ridges with exposed soffit end returns.
            cut=(int((x+72)//13)+j*3)%7
            profile=[(x+step*.456*cos(t*pi/4),-d-.017-step*.428*sin(t*pi/4)) for t in range(5)]
            low=22.86 if cut in (0,1) else 20.201
            a.loft([[(u,v,z) for u,v in profile] for z in (low,31.96)],RIDGE if i%5 else RIB)
            if low>21:
                a.box(x,-d-.102,21.519,step-.014,.168,2.311,'glass')
                a.box(x,-d-.242,21.513,.067,.22,2.478,SEAM)
        a.box(0,-d-.22,31.977,w,.531,.281,RIDGE)
        a.barrier((-w/2,-d+1,32.31),(w/2,-d+1,32.31),'steel',3.1)
    f.group('Mplus.04_Survey_tower')
    _solid(f,p[MPLUS],32.3,102.7,TILE)
    _media(g)
    g.group('Mplus.05_Office_fins')
    for j in range(14):
        z=33.06+4.89*j
        g.box(0,6.024,z+2.14,109.88,.178,3.868,'glass' if j%4 else 'wfr_tidal')
        g.box(0,6.233,z,110.13,.578,.31,RIDGE)
        for side in (-1,1):
            g.box(side*55.09,0,z+2.135,.211,11.74,3.698,'glass')
            g.box(side*55.21,0,z,.372,11.89,.31,RIB)
    for k in range(98):
        x=(k-48.5)*1.12
        g.box(x,6.42,67.48,.19,.801,69.88,RIDGE)
    for k in range(-4,5):
        for side in (-1,1):
            g.box(side*55.37,k*1.29,67.48,.583,.247,69.88,RIDGE)
    g.group('Mplus.06_Roof_gardens')
    for sign in (-1,1):
        g.box(0,sign*34.01,32.32,107,52.69,.09,'wfr_tidal')
        for k in (-1,1):
            g.box(26*k,sign*34.31,32.392,39.87,40.67,.139,LAWN)
            for i in range(6):
                y=sign*(18.89+6.01*i)
                _plant(g,39.06*k,y,32.41,7.91,3.14,2*i+k)
                _tree(g,39.06*k,y,32.81,.69+.09*cos(2*i),i+4*k)
        for x in (-49.89,-.21,49.89):
            g.box(x,sign*34.21,32.456,4.74,52.33,.145,TIMBER)
        for i in range(43):
            g.box(0,sign*(57.22+i*.073),32.47,101.37,.06,.097,TIMBER)
        for x in (-23,23):
            g.box(x,sign*38.4,32.57,18.94,6.63,.29,SEAM)
            g.box(x,sign*38.4,32.799,18.74,6.42,.17,GLASS)
            for i in range(8):
                g.box(x+(i-3.5)*2.31,sign*38.4,32.91,.14,6.39,.166,'silver')
    g.group('Mplus.07_Park_escalator')
    for i in range(148):
        y=-58+(i+.5)*52/148
        z=6.0+(i+1)*26.30/148
        g.box(-58.09,y,z-.112,4.316,.356,.233,'silver')
    g.beam((-58.09,-58,5.69),(-58.09,-6,31.99),4.54,.69,SEAM)
    g.box(-57.99,-4.49,31.963,6.29,3.119,.674,STONE)
    for k in (-1,0,1):
        x=-58.09+2.224*k
        g.beam((x,-58,6.533),(x,-6,32.833),.159,1.064,GLASS)
        g.beam((x,-58,7.089),(x,-6,33.389),.191,.112,SEAM)
    for i in range(1,6):
        y=-58+i*8.66
        z=5.76+i*4.38
        g.box(-58.1,y,(z+6)/2,2.625,1.267,z-6,STONE)


def _palace(f,p):
    f.group('Palace.01_Footprint')
    poly=p[PALACE]
    _solid(f,poly,4.958,5.61,STONE)
    g=f.frame(-431.06,1820.003)
    def level(z):
        a=(z-11.7)/38.7
        return .755+.245*a,.886+.114*a
    def outline(z):
        a,b=level(z)
        return [(g.x+(x-g.x)*a,g.y+(y-g.y)*b) for x,y in poly]
    foot=outline(11.7)
    _solid(f,foot,5.60,11.7,STONE)
    f.group('Palace.02_Sloping_walls')
    # Faceted ribs follow the actual plan, tapering up from the entrance.
    # The east entrance indentation is retained all the way to the roof.
    upper=outline(50.4)
    inner=[(g.x+.871*(x-g.x),g.y+.878*(y-g.y)) for x,y in upper]
    _solid(f,inner,47.29,47.63,STONE)
    for j,(x,y) in enumerate(upper):
        k=(j+1)%len(upper)
        u,v=upper[k]
        ix,iy=inner[j]
        iu,iv=inner[k]
        rim=[(x,y,50.4),(u,v,50.4),(iu,iv,50.4),(ix,iy,50.4)]
        ccw=(u-x)*(iy-y)-(v-y)*(ix-x)>0
        f.face(rim if ccw else rim[::-1],SAND)
        inside=[(ix,iy,47.58),(ix,iy,50.4),(iu,iv,50.4),(iu,iv,47.58)]
        f.face(inside if ccw else inside[::-1],COPPER)
    for z0,z1,m in [(11.7,17.88,STONE),(17.88,24.77,COPPER),
                    (24.77,35.91,BRONZE),(35.91,50.4,BRONZE)]:
        for j in range(len(poly)):
            k=(j+1)%len(poly)
            x,y=poly[j]
            u,v=poly[k]
            mx,my=(x+u)/2-g.x,(y+v)/2-g.y
            # Across measured sides only. Small returns retain their own trim.
            edge='east' if mx>34 else 'west' if mx<-34 else 'north' if my>0 else 'south'
            cut=(edge=='east' and z0<24 and abs(my)<14) or +                (edge=='south' and z0==24.77 and abs(mx)<16) or +                (edge=='west' and z0==35.91)
            # Normals are chosen independently of the orientation supplied by GIS.
            dx,dy=u-x,v-y
            length=max(.001,hypot(dx,dy))
            outward=(dy*mx-dx*my)/length
            normal=(dy/length,-dx/length)
            if outward<0:
                normal=(-normal[0],-normal[1])
            def pt(t,a,d=0):
                xx=x+t*dx
                yy=y+t*dy
                sx,sy=level(a)
                return (g.x+(xx-g.x)*sx+d*normal[0],g.y+(yy-g.y)*sy+d*normal[1],a)
            def panel(s,t,b,h,d,mat):
                q=[pt(s,b,d),pt(t,b,d),pt(t,h,d),pt(s,h,d)]
                f.face(q if outward>0 else list(reversed(q)),mat)
            def strip(s,t,b,h,d,width,mat):
                if t-s<.001:
                    return
                f.loft([[pt(s,z,d),pt(t,z,d),pt(t,z,d+width),pt(s,z,d+width)]
                       for z in (b,h)],mat)
            if cut:
                t0,t1=(.19,.77) if edge=='west' else (.054,.943)
                top=z1-1.54
                bottom=z0 if edge=='east' else z0+1
                panel(0,t0,z0,z1,0,m)
                panel(t1,1,z0,z1,0,m)
                panel(t0,t1,top,z1,0,m)
                if bottom>z0:
                    panel(t0,t1,z0,bottom,0,m)
                panel(t0,t1,bottom,top,-3.33,GLASS)
                panel(t0,t1,bottom,top,-4.68,SEAM)
                for t in (t0,t1):
                    f.face([pt(t,bottom),pt(t,top),pt(t,top,-4.69),pt(t,bottom,-4.69)],RED)
                for z in (bottom,top):
                    f.face([pt(t0,z),pt(t1,z),pt(t1,z,-4.69),pt(t0,z,-4.69)],RED)
                count=max(2,round(length*(t1-t0)/2.33))
                for j0 in range(count+1):
                    t=t0+(t1-t0)*j0/count
                    f.beam(pt(t,bottom,-3.21),pt(t,top,-3.21),.172,.217,'silver')
                strip(t0,t1,top-.161,top,-.615,.213,LINE)
            else:
                panel(0,1,z0,z1,0,RED if edge=='east' and z0<18 else m)
            bands=max(1,round((z1-z0)/.86))
            for n in range(bands):
                base=z0+(z1-z0)*n/bands
                c=base+.53
                tone=(COPPER,BRONZE,BRONZE,SAND,BRONZE)[(n+j)%5]
                if z0<17 and edge!='east':
                    tone=STONE
                if cut and c>=bottom and base<top:
                    strip(0,t0,base,c,.016,.291,tone)
                    strip(t1,1,base,c,.016,.291,tone)
                else:
                    strip(0,1,base,c,.016,.291,tone)
            count=max(1,int(length/5.41))
            for t0i in range(1,count):
                t=t0i/count
                if not cut or t<t0 or t>t1:
                    f.beam(pt(t,z0,.29),pt(t,z1,.29),.055,.046,COPPER)
    g.group('Palace.03_Plaza_stairs')
    # Plaza ramps and a slatted red portal in front of the east atrium.
    for j in range(38):
        z=5+(j+1)*6.7/38
        g.box(47.98-j*.427,-.28,(z+4.99)/2,.437,19.77,z-4.99,PAVE)
    for y in (-9.76,0,9.2):
        g.barrier((48.32,y,5.15),(32.14,y,11.7),'steel',2.03)
    for y in (-12.72,12.72):
        g.box(36.47,y,10.788,7.987,3.33,11.576,RED)
        for j in range(9):
            g.box(40.54,y-1.45+j*.36,10.804,.25,.138,11.416,COPPER)
    g.box(36.72,0,17.114,9.39,28.61,1.288,RED)
    for j in range(29):
        g.box(36.89,(j-14)*.92,16.417,9.38,.183,.167,SAND)
    g.group('Palace.04_Crown')
    # All plant is recessed below the registered 50.4 mPD upper outline.
    for x in (-23.96,23.96):
        for y in (-17.6,17.6):
            _plant_room(g,x,y-5.41,47.63,17.96,5.32,4)
            _rooftop_pv(g,x,y+3.21,47.63,3,2)
    for y in (-13.71,13.71):
        g.box(0,y,48.168,18.14,14.611,1.078,SEAM)
        g.box(0,y,48.795,18.14,14.611,.182,'glass')
        for k in range(8):
            g.box((k-3.5)*2.437,y,48.986,.16,14.66,.216,SAND)
    g.box(0,0,47.715,65.4,5.655,.172,COPPER)


def _freestanding(f,p):
    f.group('Freespace.01_Theatre')
    _solid(f,p[FREESPACE],4.957,5.42,STONE)
    _solid(f,p[FREESPACE],11.3,23.4,SEAM)
    g=f.frame(-292,1636,atan2(-26.283,43.903))
    g.box(-1,-1.46,8.334,46.19,32.93,5.941,'glass')
    for k in range(-10,11):
        g.box(k*2.21,-17.96,8.33,.151,.327,5.97,'silver')
    for i in range(59):
        x=-26.18+i*.862
        g.box(x,-19.15,17.38,.237,.402,11.91,'wfr_tidal')
    for i in range(8):
        g.box(7.66+i*1.82,-19.43,14.21,1.43,.119,3.88,'glass')
    for side in (-1,1):
        for j in range(7):
            g.box(side*22.33,-15.28+j*4.79,8.312,.773,.84,5.996,STONE)
    g.group('Freespace.02_Open_stage')
    g.box(-8,-22.53,5.626,21.84,11.92,1.25,TIMBER)
    g.box(-8,-22.94,11.172,23.18,11.26,.754,SEAM)
    for i in range(5):
        g.box(-8,-28.72-i*.398,6.119-i*.245,17.42,.411,.25,STONE)
    for sign in (-1,1):
        x=-8+10.16*sign
        g.box(x,-26.31,8.53,.44,.472,4.59,SEAM)
        g.beam((x,-26.31,8.31),(x,-22.31,10.93),.243,.291,'steel')
    for i in range(9):
        g.box(-17.06+i*2.25,-27.65,10.667,.47,.57,.27,LINE)
    g.group('Freespace.03_Roof')
    for x in (-19.08,-13.56,-8.04,-2.52,3,8.52,14.04,19.56):
        g.box(x,.04,23.403,5.06,31.02,.023,'wfr_tidal')
    f.group('Pavilion.01_Mirror_gallery')
    _solid(f,p[PAVILION],4.8,5.57,PAVE)
    _solid(f,p[PAVILION],12.83,14.2,SEAM)
    g=f.frame(-214.5,1680,atan2(-11.318,13.209))
    g.box(.29,-.36,9.197,16.22,15.82,7.267,'glass')
    for k in range(4):
        a=g.frame(0,0,k*pi/2)
        for j in range(-4,5):
            a.box(j*1.779,8.319,9.18,.129,.169,7.365,'silver')
        a.box(0,8.331,12.773,15.24,.296,.143,LINE)
        for j in (-1,1):
            a.box(j*6.28,7.38,9.19,.286,.36,7.312,SEAM)
    for i in range(3):
        g.box(0,-10.47-i*.39,5.461-.185*i,11.37,.4,.216,STONE)


_SHORE=[(485,1715),(244,1684),(102,1670),(-11,1626),(-62,1587),(-93,1552),
        (-114,1507),(-140,1496),(-356,1496),(-405,1497),(-448,1533),
        (-490.4,1579.9),(-498,1592),(-501.7,1602.3),(-502.9,1615.2),
        (-501.7,1779.4),(-503.4,1792),(-502.6,1796.1),(-504.3,1813),
        (-503.3,1833.3),(-502.3,1841.2),(-502.1,1852.2),(-501.1,1863),
        (-500.3,1865.3),(-495.1,1885.1),(-492,1893.1),(-486.2,1904.5),
        (-468.8,1935),(-446.7,1958.4)]


def _coast(g):
    for chain in g.get('edges',[]):
        if len(chain)<3:
            continue
        def near(p):
            return min(range(len(chain)),key=lambda i:hypot(chain[i][0]-p[0],chain[i][1]-p[1]))
        a,b=near(_SHORE[0]),near(_SHORE[-1])
        if a==b or max(hypot(chain[i][0]-p[0],chain[i][1]-p[1])
                        for i,p in ((a,_SHORE[0]),(b,_SHORE[-1])))>26:
            continue
        section=chain[a:b+1] if a<b else list(reversed(chain[b:a+1]))
        if not section or not all(-526<x[0]<545 and 1470<x[1]<1980 for x in section):
            continue
        points=[tuple(section[0][:2])]
        for p in section[1:]:
            if hypot(p[0]-points[-1][0],p[1]-points[-1][1])>2.48:
                points.append((p[0],p[1]))
        return points
    return _SHORE


def _smooth(path,n=5):
    """C1 cubic centreline through the chosen plaza crossings."""
    out=[]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        l=path[max(0,i-1)]
        r=path[min(len(path)-1,i+2)]
        for j in range(n):
            t=j/n
            out.append(tuple(a[k]+(b[k]-a[k])*t*t*(3-2*t)+
                             .5*(b[k]-l[k])*t*(1-t)**2+
                             .5*(r[k]-a[k])*t*t*(t-1) for k in range(2)))
    return out+[path[-1]]


def _offset(path,d):
    norms=[]
    for a,b in zip(path,path[1:]):
        x,y=b[0]-a[0],b[1]-a[1]
        r=max(.001,hypot(x,y))
        norms.append((y/r,-x/r))
    points=[]
    for i,(x,y) in enumerate(path):
        u,v=norms[max(i-1,0)],norms[min(i,len(norms)-1)]
        factor=d/max(1.24,1+u[0]*v[0]+u[1]*v[1])
        points.append((x+factor*(u[0]+v[0]),y+factor*(u[1]+v[1])))
    return points


def _ribbon(f,path,d0,d1,z,m,bottom=None):
    a,b=_offset(path,d0),_offset(path,d1)
    for i in range(len(path)-1):
        pts=[a[i],b[i],b[i+1],a[i+1]]
        if bottom is None:
            f.face([(x,y,z) for x,y in pts],m)
        else:
            f.slab(pts,bottom,z,m)


def _at(path,interval,initial=0.):
    """Equal-distance fixtures. A short spur or a coastline break adds no duplicates."""
    d=initial
    for (x,y),(u,v) in zip(path,path[1:]):
        length=hypot(u-x,v-y)
        if length<.08:
            continue
        while d<length:
            yield x+(u-x)*d/length,y+(v-y)*d/length,atan2(v-y,u-x)
            d+=interval
        d-=length


def _seat(f,x,y,z,t):
    g=f.frame(x,y,t)
    for i in (-1,1):
        g.box(i*1.12,0,z+.214,.266,.663,.428,'steel')
    for k in range(4):
        g.box(0,k*.176-.264,z+.494,3.22,.154,.133,TIMBER)
    for i in (-1,1):
        g.box(i*1.12,-.286,z+.73,.097,.094,.57,'steel')
    for k in range(2):
        g.box(0,-.229,z+.787+.168*k,3.15,.119,.147,TIMBER)


def _shore(f,coast):
    f.group('ArtPark.01_Waterfront')
    # Leave the district shoreline in place. Every strip is inset toward land.
    for a,b,m,z in ((.75,1.54,STONE,5.21),(1.54,4.73,TIMBER,5.14),
                    (4.73,5.16,'wfr_tidal',5.14),(5.16,10.26,PAVE,5.14),
                    (10.26,10.92,STONE,5.19)):
        _ribbon(f,coast,a,b,z,m,4.985)
    f.group('ArtPark.02_Safety_rail')
    edge=_offset(coast,1.158)
    for a,b in zip(edge,edge[1:]):
        f.barrier((*a,5.21),(*b,5.21),'steel',2.54,1.24)
        f.beam((*a,6.49),(*b,6.49),.125,.086,TIMBER)
        f.beam((*a,5.494),(*b,5.494),.045,.067,'silver')
    for i,(x,y,t) in enumerate(_at(_offset(coast,3.12),4.7,2.3)):
        g=f.frame(x,y,t)
        g.box(0,0,5.146,.029,3.12,.017,SEAM)
        if i%8==0:
            g.box(0,-1.22,5.203,.54,.253,.142,LINE)
    f.group('ArtPark.03_Street_furniture')
    for i,(x,y,t) in enumerate(_at(_offset(coast,9.22),24,11)):
        _track_lights(f,x,y,5.14,t+pi/2)
        if i%3:
            _seat(f,x+2.83*cos(t),y+2.83*sin(t),5.14,t)
        else:
            f.pole(x+1.11*cos(t),y+1.11*sin(t),5.14,6.06,.328,SEAM,10)
            f.pole(x+1.11*cos(t),y+1.11*sin(t),6.06,6.22,.366,'silver',10)
    for x,y,t,width in [(-470,1588,2.33,52),(-260,1517,pi,76),
                        (-480,1708,pi/2,63),(14,1658,3.51,49),(184,1698,3.24,73)]:
        # Three shallow terraces overlook the unobstructed seafront walk.
        q=f.frame(x,y,t)
        q.group('ArtPark.04_Harbour_steps')
        for j in range(4):
            q.box(0,4.33-j*2.58,5.106+j*.159,width-1.67*j,2.598,.221+j*.32,STONE)
            q.box(0,4.33-j*2.58,5.263+j*.319,width-1.79*j,2.416,.11,TIMBER)
        for i in range(8):
            q.box((i-3.5)*width/9,-4.32,6.558,3.69,.631,.601,TIMBER)
        q.barrier((-width/2+4,-5.97,6.261),(width/2-4,-5.97,6.261),'steel',2.63)
        for sign in (-1,1):
            q.barrier((sign*(width/2-.53),5.28,5.279),
                      (sign*(width/2-3.13),-4.54,6.247),'steel',1.66)


def _park_link(f):
    f.group('AerialEntrance.01_Exchange')
    # Fictional raised approach to the west cheek of the M+ service court.
    # It terminates on the 12.7 mPD datum, clear of both freestanding museums.
    t=atan2(45,77)
    g=f.frame(-178,1761,t)
    g.oval(0,0,5.028,5.164,36.91,22.13,PAVE,28)
    for w,d,z0,z1,m in [(28.18,12.47,12.163,12.683,'steel'),
                         (27.98,12.22,12.683,12.711,STONE)]:
        a=acos(-16.16/w)
        g.slab([(w*cos(a*i/13),d*sin(a*i/13)) for i in range(-13,14)],z0,z1,m)
    for sign in (-1,1):
        g.box(1,sign*5.237,8.679,29.08,.514,7.056,GLASS)
        for j in range(-2,3):
            x=j*8.59
            g.pole(x,sign*5.36,5.135,12.23,.484,SEAM,10)
            for dx in (-1,1):
                g.beam((x,sign*5.31,8.06),(x+dx*3.32,sign*7.36,12.16),.396,.475,'silver')
        for k in range(7):
            x=(k-3)*6.02+3.21
            g.pole(x,sign*6.744,12.7,17.472,.166,'silver')
        g.barrier((-15.96,sign*9.25,12.71),(17,sign*9.25,12.71),'silver')
    for j in range(42):
        g.box(-30+(j+.5)*.329,0,5.23+j*.181,.338,5.51,.196,'silver')
    g.beam((-30,0,4.983),(-16.16,0,12.418),5.56,.518,SEAM)
    for sign in (-1,1):
        g.barrier((-30,sign*2.79,5.235),(-16.18,sign*2.79,12.715),'steel',2.07)
    g.group('AerialEntrance.02_Folded_canopy')
    for i in range(25):
        x=(i-12)*2.04
        z=17.67+1.72*cos(.14*x)
        for sign in (-1,1):
            g.beam((x,0,z),(x,sign*9.73,17.14),2.0,.35,'silver' if i%6 else GLASS)
            g.beam((x,0,z-.21),(x,sign*9.75,16.918),.105,.16,SEAM)
        g.box(x,0,z+.07,1.99,1.02,.214,RED)
    for side in (-1,1):
        g.box(0,side*9.822,17.115,51.17,.389,.55,COPPER)
        g.box(0,side*9.974,17.075,51.09,.158,.129,LINE)
        g.box(0,side*6.76,17.322,45.96,.318,.416,SEAM)
    g.group('AerialEntrance.03_Garden_bridge')
    end=hypot(77,45)+1.31
    g.box((end+25.11)*.5,0,12.329,end-25.11,6.38,.73,STONE)
    for sign in (-1,1):
        y=sign*3.06
        g.barrier((25.25,y,12.694),(end,y,12.694),SEAM,2.16,1.19)
        g.box((end+25.16)*.5,y,11.13,end-25.16,.382,.331,'steel')
        for j in range(24):
            x=25.16+(end-25.16)*j/24
            x2=25.16+(end-25.16)*(j+1)/24
            a,b=(11.16,12.16) if j%2 else (12.16,11.16)
            g.beam((x,y,a),(x2,y,b),.232,.2,'silver')
    for x in (31,53,76):
        g.pole(x,0,5.043,11.61,.726,STONE,12)
        for sign in (-1,1):
            g.beam((x,0,8.2),(x,sign*2.91,11.909),.861,.727,SEAM)
    for j in range(12):
        x=28.38+5.175*j
        g.box(x,0,12.736,1.079,4.53,.081,PAVE)
        for sign in (-1,1):
            g.box(x,sign*2.95,13.29,.167,.125,.37,LINE)


def _patch(f,poly,m,z):
    """Round a planting outline by two iterations of corner cutting."""
    points=poly
    for j in range(2):
        q=[]
        for a,b in zip(points,points[1:]+points[:1]):
            for t in (.18,.82):
                q.append(((1-t)*a[0]+t*b[0],(1-t)*a[1]+t*b[1]))
        points=q
    _solid(f,points,4.978,z,m)


def _ground(f,coast):
    f.group('ArtPark.05_Ground')
    # General ground is below the supplied street mesh and above the base plate.
    land=[p for p in _offset(coast,8.07) if p[0]<58 and p[1]<1916]
    if len(land)>=5:
        land.extend([(-411,1891),(-300,1877),(-190,1856),(-126,1828),
                     (-82,1791),(-77,1707),(-70,1667),(42,1666)])
        _solid(f,land,4.984,5.018,PARK)
    plots=[
        [(-393,1520),(-319,1517),(-270,1536),(-287,1570),(-339,1600),(-380,1593),(-418,1551)],
        [(-288,1577),(-266,1535),(-235,1521),(-178,1523),(-172,1552),(-188,1601),(-224,1610)],
        [(-350,1681),(-319,1663),(-252,1678),(-239,1726),(-268,1751),(-333,1746),(-365,1713)],
        [(-481,1653),(-438,1638),(-400,1653),(-381,1706),(-419,1737),(-461,1730)],
        [(-360,1807),(-300,1772),(-235,1777),(-203,1810),(-276,1844),(-344,1853)],
        [(-248,1639),(-232,1616),(-170,1606),(-144,1637),(-153,1665),(-186,1661)],
        [(-193,1680),(-146,1661),(-97,1672),(-94,1734),(-153,1728)],
        [(65,1688),(84,1692),(137,1702),(153,1733),(117,1768),(68,1758)],
        [(162,1720),(207,1711),(271,1715),(306,1751),(249,1771),(172,1768)],
        [(302,1716),(380,1721),(404,1746),(397,1777),(333,1787),(312,1750)]]
    for j,points in enumerate(plots):
        _patch(f,points,LAWN if j%3 else PARK,5.029+j*.001)
    for j,(x,y,rx,ry) in enumerate([(-352,1545,19,12),(-213,1557,29,14),
                                     (-303,1713,37,13),(-432,1696,19,27),
                                     (-273,1813,41,12),(-136,1699,26,14)]):
        layers=[]
        for a,z in ((1,5.031),(.81,5.62),(.48,5.94),(.216,6.084)):
            layers.append([(x+rx*a*cos(TAU*i/17),y+ry*a*sin(TAU*i/17),z)
                           for i in range(17)])
        f.loft(layers,LAWN if j%2 else PARK)
    f.group('ArtPark.06_Access_drive')
    drive=_smooth([(-366,1883),(-346,1854),(-332,1793),(-366,1758),(-382,1678),
                   (-369,1645),(-346,1643),(-334,1659),(-328,1692),(-303,1757),
                   (-222,1787),(-180,1827),(-118,1849)],4)
    _ribbon(f,drive,-5.61,5.61,5.099,RAMP,4.987)
    for a,b in ((-5.61,-5.29),(5.29,5.61)):
        _ribbon(f,drive,a,b,5.158,PAVE)
    for a,b in ((-4.92,-4.78),(4.78,4.92)):
        _ribbon(f,drive,a,b,5.117,'white')
    for x,y,t in _at(drive,5.23,.74):
        f.frame(x,y,t).box(0,0,5.116,2.22,.126,.021,'white')
    links=[
        [(-482,1639),(-447,1634),(-401,1634),(-359,1610),(-286,1589),
         (-244,1598),(-224,1642),(-176,1659),(-99,1656),(-31,1664)],
        [(-456,1548),(-407,1565),(-388,1601),(-360,1612),(-342,1603),
         (-294,1576),(-261,1531),(-209,1515),(-126,1525)],
        [(-351,1508),(-316,1520),(-294,1558),(-266,1582),(-240,1619),
         (-235,1663),(-218,1719),(-176,1753)],
        [(-171,1510),(-183,1550),(-174,1586),(-157,1625),(-106,1653),(-80,1725)],
        [(-478,1746),(-438,1735),(-379,1713),(-334,1675),(-272,1660),
         (-214,1654),(-153,1669),(-111,1715),(-72,1744)],
        [(-354,1821),(-293,1777),(-241,1724),(-223,1686),(-207,1645),(-170,1624)],
        [(-464,1763),(-398,1756),(-321,1759),(-282,1778),(-233,1783),(-188,1780),
         (-157,1773),(-112,1771),(-89,1787)],
        [(56,1729),(67,1693),(100,1685),(173,1702),(266,1713),(350,1723),(444,1721)],
        [(56,1808),(81,1774),(133,1753),(166,1712),(237,1698)],
        [(-375,1820),(-356,1818),(-324,1829),(-244,1852),(-187,1846),(-118,1849)]]
    f.group('ArtPark.07_Paths')
    walks=[]
    for j,link in enumerate(links):
        path=_smooth(link,6)
        w=3.74 if j in (0,4,6,7) else 2.325
        z=5.06+j*.0031
        _ribbon(f,path,-w,w,z,PAVE if j%3 else STONE,4.993)
        _ribbon(f,path,-w,-w+.184,z+.02,'wfr_tidal')
        _ribbon(f,path,w-.184,w,z+.02,'wfr_tidal')
        walks.append(path)
    return drive,walks


def _clear(x,y,pad,lines,blocks):
    for l,b,r,t in blocks:
        if l-pad<x<r+pad and b-pad<y<t+pad:
            return False
    for radius,path in lines:
        R=radius+pad
        for (u,v),(a,b) in zip(path,path[1:]):
            if not (min(u,a)-R<x<max(u,a)+R and min(v,b)-R<y<max(v,b)+R):
                continue
            dx,dy=a-u,b-v
            k=min(1,max(0,((x-u)*dx+(y-v)*dy)/max(.001,dx*dx+dy*dy)))
            if (u+dx*k-x)**2+(v+dy*k-y)**2<R*R:
                return False
    return True


def _forest(f,g,coast,drive,walks):
    f.group('ArtPark.08_Woodland')
    blocks=[(-477,1776,-377,1862),(-443,1577,-389,1628),(-329,1599,-253,1668),
            (-233,1660,-198,1696),(-172,1532,-89,1619),(-111,1670,57,1885),
            (-218,1736,-139,1787),(-90,1871,-24,1947),(-314,1510,-217,1528),
            (-490,1671,-468,1744),(-491,1565,-456,1612),(-12,1642,46,1673),
            (139,1681,228,1713),(-423,1660,-389,1682),(-263,1614,-227,1646),
            (66,1719,108,1747)]
    for row in g.get('sites',[]):
        if row[2] in _PUBLIC_IDS:
            continue
        if -580<row[6]<464 and 1430<row[7]<1990:
            ring=[p for part in row[8] for p in part[0][0]]
            if ring:
                blocks.append((min(p[0] for p in ring),min(p[1] for p in ring),
                               max(p[0] for p in ring),max(p[1] for p in ring)))
    lines=[(12.41,coast),(5.81,drive),(4,[(-179,1761),(-101,1806)])]
    lines.extend((3.18,path) for path in walks)
    for route in g.get('roads',[]):
        if not route:
            continue
        # Prepared chart stores paths directly. An unprocessed chart row
        # carries type, lane count and names ahead of the point sequence.
        pts=route if isinstance(route[0],(list,tuple)) else route[-1]
        if not pts or not isinstance(pts[0],(list,tuple)):
            continue
        if pts and any(-535<p[0]<464 and 1440<p[1]<1950 for p in pts):
            lines.append((4.82,[(p[0],p[1]) for p in pts]))
    seen=[]
    def grow(x,y,k,h):
        if not _clear(x,y,1.37,lines,blocks):
            return
        if any((a-x)**2+(b-y)**2<26 for a,b in seen):
            return
        seen.append((x,y))
        _tree(f,x,y,5.017,h,k)
    for i,(x,y,t) in enumerate(_at(_offset(coast,15.79),10.63,4.72)):
        grow(x,y,i,.83+.31*cos(i*1.66)**2)
    for j,path in enumerate(walks):
        for side in (-1,1):
            for k,(x,y,t) in enumerate(_at(_offset(path,side*6.41),12.16,3.84)):
                if (k+2*j+side)%5:
                    grow(x,y,k+19*j,.877+.27*sin(j+k*1.28)**2)
    for i,(x,y,rx,ry,count) in enumerate([
            (-462,1668,20,33,19),(-376,1656,15,45,12),(-432,1756,36,14,19),
            (-331,1698,19,37,15),(-259,1734,35,25,24),(-311,1821,42,19,22),
            (-161,1698,29,19,12),(-226,1573,43,14,17),(-128,1631,29,11,13),
            (125,1731,22,14,12),(273,1738,63,22,23),(361,1746,35,14,16)]):
        for k in range(count):
            t=2.39996*k+i
            d=((k+.5)/count)**.5
            grow(x+rx*d*cos(t),y+ry*d*sin(t),i+k,.76+.57*sin(t)**2)


def _kiosk(f,x,y,a,number):
    g=f.frame(x,y,a)
    g.group('ArtPark.09_Cafe_%02d' % number)
    g.box(0,0,5.204,29.48,16.88,.413,PAVE)
    g.box(0,1.055,7.498,21.44,9.218,4.182,'glass')
    g.box(0,5.458,7.501,21.46,.67,4.23,SEAM)
    g.box(-3,1.836,7.279,11.897,5.228,3.669,TIMBER)
    for i in range(9):
        g.box((i-4)*2.646,-3.669,7.427,.186,.187,4.127,'silver')
    for sign in (-1,1):
        for j in range(5):
            g.box(sign*10.626,-3.53+j*2.31,7.482,.16,.173,4.08,'silver')
    g.box(0,0,9.685,26.16,12.748,.453,SEAM)
    for i in range(19):
        u=(i-9)*1.416
        g.beam((u,-7.35,9.845),(u,6.52,10.847),1.387,.221,RED if i%7==1 else 'silver')
        g.beam((u,6.26,9.58),(u,6.26,10.75),.213,.177,SEAM)
        g.box(u,-6.32,9.43,1.025,.391,.158,LINE)
    for k in range(5):
        u=(k-2)*4.41
        g.pole(u,-5.601,5.403,6.157,.125,'steel')
        g.pole(u,-5.601,6.151,6.292,.764,TIMBER,10)
        for side in (-1,1):
            g.pole(u+side*1.14,-5.602,5.389,5.974,.327,RED,8)


def build(s,g):
    _mats(s)
    f=_Base(s)
    p=_footprints(g)
    _mplus(f,p)
    _palace(f,p)
    _freestanding(f,p)
    coast=_coast(g)
    _shore(f,coast)
    _park_link(f)
    drive,walks=_ground(f,coast)
    for j,(x,y,a) in enumerate([(-406,1671,.11),(-245,1630,-.548),(86,1735,.17)]):
        _kiosk(f,x,y,a,j+1)
    _forest(f,g,coast,drive,walks)
