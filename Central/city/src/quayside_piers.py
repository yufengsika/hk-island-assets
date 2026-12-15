"""Central outer piers | supplementary, metrically fitted facade meshes.

Run detail_piers(details,b,meta) immediately after the survey/stock shell.
The survey supplies all major roofs, terminal volumes, corner setbacks and plant.
Nothing here modifies P7, the pier origin, a berth position, or the sea level.

Calibration: LandsD 3D building shells, sheets 11-SW-8B and 11-SW-9A in
geo/features_v1.0.zip. Stations are local metres in the long-axis frame of
each footprint, Z remains absolute mPD. Major side returns and gallery levels
were sampled against the individual survey triangles. Secondary fenestration,
fender hardware and circulation details are interpretations for this scene.

Appearance references:
https://www.hfc.org.hk/filemanager/files/TFHK_20110830_ppt_item4.pdf
https://www.hfc.org.hk/filemanager/files/meeting_20100721_item2_ppt.pdf
https://www.mardep.gov.hk/filemanager/en/share/publications/pdf/hkmn/hkmn1304.pdf
https://www.tpb.gov.hk/en/papers/MPC/HK/A_H24_26/A_H24_26-Plans.pdf
https://www.tpb.gov.hk/uploads/page/meetings/MPC/A_H24_28_A/A_H24_28_A_Plans.pdf
"""
from math import sin,cos,tau,pi,atan2,hypot,sqrt
from meshkit import table,read
from survey3d import read3d
from functools import lru_cache

LAYER='22 外港 / Central Piers'
TABLE={
# Long axis, pavement, upper slab, sill of opaline clerestory, eaves,
# portal y, seaward wall y, curtain corridor y span, outer cope x left/right.
'P2':(-.249770620749,4.14,7.50,10.84,12.61,-38.24,36.90,(-31.13,32.59),(-13.93,13.58)),
'P3':(-.253433585576,4.14,7.34,11.05,12.88,-38.88,38.59,(-33.76,32.04),(-14.39,14.31)),
'P4':(-.251722907010,4.16,7.24,10.92,13.51,-40.37,39.11,(-31.95,26.65),(-14.26,14.33)),
'P5':(-.293055843131,4.12,7.33,10.94,13.46,-40.58,38.98,(-31.79,28.93),(-14.76,14.62)),
'P6':(-.345609841509,4.32,7.23,10.98,13.53,-40.77,38.78,(-31.91,28.58),(-14.25,14.61)),
'P8':(-.395253457039,4.04,7.57,10.56,14.52,-39.62,35.40,(-33.40,34.94),(-14.52,14.71))}
# x at y=0, and dx/dy on each surveyed flank. Lower galleries on P6
# recess by 3.5 and 5.2 m relative to the upper floors, respectively.
SIDES={
'P2':((-12.48,.0041,-12.48,.0041),(12.71,.0027,12.71,.0027)),
'P3':((-13.32,-.0008,-13.32,-.0008),(13.35,-.0003,13.57,-.00155)),
'P4':((-11.97,.004,-13.38,.0019),(11.91,.0035,13.46,.0035)),
'P5':((-11.79,.00745,-13.45,.0075),(12.13,.004,13.30,.0097)),
'P6':((-9.80,.0045,-13.30,.00221),(8.37,.0061,13.52,.00221)),
'P8':((-12.59,-.0022,-12.59,-.0022),(13.08,-.0021,13.08,-.0021))}
table([('CQP_Pearl','e3e1d6',.53,.032,0,1,'stone'),('CQP_Shell','babeb8',.66,.05,0,1,'stone'),
       ('CQP_Ceramic','dee4e1',.267,.12),('CQP_WetPier','4c5651',.691,.06,0,1,'stone'),
       ('CQP_Algae','3a463a',.85,.02,0,1,'stone'),('CQP_SaltRust','98593e',.739,.12),
       ('CQP_Zinc','92a4a7',.31,.61),('CQP_Rim','c3cdce',.219,.756),
       ('CQP_Hague','224d60',.31,.32),('CQP_Navy','13354e',.34,.33),
       ('CQP_Cerulean','2d6985',.277,.38),('CQP_Cypress','205549',.31,.3),
       ('CQP_Imperial','2b6d63',.294,.366),('CQP_Verdigris','639288',.35,.34),
       ('CQP_Gap','162326',.62,.071),('CQP_GreyLight','c6d4d5',.344,.08),
       ('CQP_SoftLamp','fbe6bc',.337,.04,.49),('CQP_Warm','c6a980',.39,.15),
       ('CQP_Dusk','253a41',.25,.46,0,1,'curtain',.28),
       ('CQP_Tidal','3c5c65',.231,.426,0,1,'curtain',.28),
       ('CQP_Reflection','627e86',.21,.51,0,1,'curtain',.29),
       ('CQP_Azure','2f5c73',.181,.51,0,1,'curtain',.315)])
PEARL='CQP_Pearl';SHELL='CQP_Shell';TILE='CQP_Ceramic';SHADE='CQP_Gap'
ZINC='CQP_Zinc';RIM='CQP_Rim';LAMP='CQP_SoftLamp'
WET='CQP_WetPier';ALGAE='CQP_Algae';RUST='CQP_SaltRust'
GREEN='CQP_Cypress';MINT='CQP_Imperial';PATINA='CQP_Verdigris'
BLUE='CQP_Cerulean';NAVY='CQP_Navy';HAGUE='CQP_Hague'
PANES=('CQP_Tidal','CQP_Tidal','CQP_Dusk','CQP_Reflection','CQP_Tidal','CQP_Azure')

@lru_cache(1)
def anchors():
    return read('anchors')

class Station:
    def __init__(s,world,b,meta):
        s.world=world;s.key=b['key'];s.no=int(s.key[1]);s.meta=dict(meta)
        a=anchors()[s.key];s.cx=a['e']-834450.;s.cy=a['n']-816250.
        s.yaw,s.floor,s.upper,s.head,s.roof,s.front,s.rear,s.span,s.cope=TABLE[s.key]
        s.trim=(HAGUE,BLUE,MINT,GREEN,BLUE,NAVY,NAVY)[s.no-2]
        s.near=s.no in (6,8)
        s.museum=s.no==8
        s.early=s.no in (2,3)
        # Keep this pass compatible with a footprint-only build. A registered
        # height is an absolute elevation, never a height added to the slab.
        src=read3d(b['id'])
        s.stock=src is None
        s.meta.update(detail_pass='pier fittings',pier_number=s.no,
                      source_frame='EPSG:2326 / mPD',survey_skin=not s.stock)
        if s.stock:
            s.floor=b['b'];s.roof=min(b['h']-.14,s.roof)
            s.head=min(s.roof-.42,s.head)
            s.front=-a['length']*.5-.15;s.rear=-s.front
        s.limits=(float(a['width'])*.5,float(a['length'])*.5)
    def mesh(s,label):
        return s.world.mesh(s.key+' · '+label,LAYER,(s.cx,s.cy,0.),s.yaw,**s.meta)
    def position(s,side,y,upper=False):
        if s.stock:return (s.limits[0]+.12)*side
        row=SIDES[s.key][1 if side>0 else 0]
        i=2 if upper else 0
        return row[i]+row[i+1]*y
    def flank(s,m,side,upper=False):
        u,v=s.span
        if side<0:u,v=v,u
        return Face(m,(s.position(side,u,upper),u),(s.position(side,v,upper),v))

class Face:
    """Right-handed local station along an edge. Positive offset is outboard."""
    def __init__(s,m,a,b):
        s.m=m;s.x,s.y=a
        dx=b[0]-a[0];dy=b[1]-a[1]
        s.length=hypot(dx,dy);s.a=atan2(dy,dx)
        s.c=dx/s.length;s.s=dy/s.length
    def p(s,u,d,z):return s.x+u*s.c+d*s.s,s.y+u*s.s-d*s.c,z
    def box(s,u,d,z,w,b,h,k):
        s.m.box(s.p(u,d,z),(w,b,h),k,s.a)
    def bar(s,a,b,w,h,k):
        s.m.bar(s.p(*a),s.p(*b),w,h,k)
    def pipe(s,a,b,r,k,n=8,r2=None,cap=False):
        s.m.pipe(s.p(*a),s.p(*b),r,k,n,r2,cap)
    def fill(s,x0,x1,d,z0,z1,k):
        s.m.quad(s.p(x0,d,z0),s.p(x1,d,z0),s.p(x1,d,z1),s.p(x0,d,z1),k)
    def strip(s,a,b,depth,w,k):
        """Single-sided louvre with a finite leading edge and a shaded return."""
        u0,d0,z0=a;u1,d1,z1=b
        s.m.quad(s.p(u0,d0,z0),s.p(u1,d0,z0),s.p(u1,d1,z1),s.p(u0,d1,z1),k)
        s.m.quad(s.p(u0,d1,z1),s.p(u1,d1,z1),s.p(u1,d1+depth,z1-w),s.p(u0,d1+depth,z1-w),k)

def guard(f,a,b,d,z,colour,n=4,step=1.92,h=1.037):
    count=max(1,round((b-a)/step));pitch=(b-a)/count
    for i in range(count+1):f.box(a+i*pitch,d,z+h*.48,.055,.066,h,colour)
    for h0 in (.115,h*.52,h-.072):f.box((a+b)*.5,d,z+h0,b-a,.048,.043,colour)
    # Thin infill blades have a folded profile visible on oblique views.
    for i in range(count):
        for j in range(n):
            x=a+pitch*(i+(j+1)/(n+1))
            f.fill(x-.012,x+.012,d+.013,z+.121,z+h-.076,colour)
            f.m.quad(f.p(x-.012,d+.013,z+.121),f.p(x-.012,d-.015,z+.121),
                     f.p(x-.012,d-.015,z+h-.076),f.p(x-.012,d+.013,z+h-.076),colour)
    f.pipe((a,d,z+h),(b,d,z+h),.032,RIM,7)

def concrete(st):
    m=st.mesh('Cope, trestles and splash zone')
    xl,xr=st.cope;W=xr-xl;cx=(xl+xr)*.5
    top=st.floor;end=st.rear+(1.87 if st.museum else 1.56 if st.no==2 else .90)
    # The P4/P6 survey has no continuous water-to-track deck. Preserve the
    # solid quay in the other records, detailing only its exposed perimeter.
    open_bay=st.no in (4,6) or st.stock
    if open_bay:
        L=end+35.2
        m.box((cx,(end-35.2)*.5,top-.311),(W,L,.618),SHELL)
        m.box((cx,-37.62,top-.319),(W-.68,4.91,.618),SHELL)
        m.box((cx,-36.84,(top+1.37)*.5),(W-.81,5.23,top-1.37),WET)
        for i in range(11):
            y=-33.25+(end+30.98)*i/10.
            m.box((cx,y,top-.927),(W-.45,.93,.807),SHELL)
            for x in (xl+.834,-4.67,4.67,xr-.834):
                n=11 if st.near else 8
                m.pipe((x,y,.59),(x,y,top-1.18),.388,WET,n,.37,False)
                m.pipe((x,y,1.376),(x,y,1.762),.406,ALGAE,n,.38,False)
                m.pipe((x,y,top-1.58),(x,y,top-.966),.374,SHELL,n,.588,False)
                m.box((x,y,top-1.238),(1.17,1.264,.281),SHELL)
            if i%2==0:
                for s in (-1,1):
                    a=xl+.86 if s<0 else xr-.86
                    m.bar((a,y,1.966),(a-s*2.46,y,top-1.21),.254,.214,SHELL)
        for x in (xl+.248,xr-.248):
            m.box((x,(end-34.71)*.5,top-.756),(.42,end+34.71,.657),WET)
    for side,outer in ((-1,xl),(1,xr)):
        a,b=(-33.3,end-.97) if side>0 else (end-.97,-33.3)
        f=Face(m,(outer,a),(outer,b));L=f.length
        f.box(L*.5,-.303,top-.199,L,.722,.37,SHELL)
        f.box(L*.5,.025,top-.395,L,.071,.092,WET)
        f.box(L*.5,.041,top-.105,L,.113,.142,PEARL)
        if not open_bay:
            # Exposed waterline sill, separated by panel joints.
            for i in range(12):
                x=(i+.5)*L/12.
                f.box(x,-.267,(top+1.57)*.5-.18,L/12.-.031,.56,top-1.93,WET)
                f.fill(x-L/24.,x+L/24.-.031,.019,1.31,1.637+.069*(i%3),ALGAE)
                f.fill(x-.047,x+.037,.023,2.81,top-.387,RUST if i%3 else SHELL)
        for i in range(17):
            q=(i+.5)*L/17.
            f.box(q,.049,top-.21,.084,.099,.313,SHADE)
            if i%2:
                f.box(q,-.21,top+.008,.561,.427,.024,'Iron')
                for j in range(5):
                    f.fill(q-.219+.091*j,q-.188+.091*j,.064,top-.264,top-.131,SHADE)
        if st.museum:
            f.box(L*.5,-.365,top+.049,L,.684,.102,'Stone')
    tail=Face(m,(xr-.65,end),(xl+.65,end))
    tail.box(tail.length*.5,-.304,top-.215,tail.length,.663,.444,SHELL)
    tail.box(tail.length*.5,.044,top-.376,tail.length,.061,.094,WET)
    if st.museum:
        tail.box(tail.length*.5,-1.24,top-.104,tail.length,2.57,.18,'Stone')
    m.done()

def operating_edge(st):
    m=st.mesh('Fenders, ladders and mooring stations')
    top=st.floor
    for side,x in zip((-1,1),st.cope):
        a,b=(-32.33,35.83) if side>0 else (35.83,-32.33)
        f=Face(m,(x,a),(x,b));length=f.length
        for i in range(10):
            u=2.+i*(length-4.)/9.
            # Recessed fixing plates under sacrificial rubber rub strips.
            f.box(u,.085,top-1.34,.92,.146,2.74,'Iron')
            f.box(u,.172,top-1.45,.77,.17,2.59,RUST if i in (3,6) else ZINC)
            for sh in (-1,1):
                v=u+.186*sh
                f.box(v,.328,top-1.407,.337,.24,2.67,'Rubber')
                f.box(v,.44,top-1.407,.246,.054,2.334,SHADE)
                if st.near:
                    for z0 in (1.984,top-.407):
                        f.pipe((v,.438,z0),(v,.472,z0),.034,ZINC,6,None,True)
            if i in (1,4,7,9):
                q=u-1.13
                f.box(q,-.227,top+.041,.73,.459,.082,'Iron')
                f.pipe((q,-.227,top+.08),(q,-.227,top+.442),.146,'Iron',10,.119)
                f.pipe((q-.286,-.227,top+.363),(q+.286,-.227,top+.363),.081,'Iron',10,.086,True)
                for sign in (-1,1):
                    f.pipe((q+.263*sign,-.227,top+.309),(q+.263*sign,-.227,top+.465),.065,'BusYellow',7,.074,True)
            if i%3==1 and st.near:
                # Short ropes sag naturally against the wet coping.
                pts=[(u+1.13+2.61*t,.172+.137*sin(t*pi),top+.068-.782*4*t*(1.-t)) for t in (0.,.12,.27,.405,.61,.76,.895,1.)]
                for p,q in zip(pts,pts[1:]):f.pipe(p,q,.022,'Bronze',5)
                for p in (pts[0],pts[-1]):f.box(p[0],-.027,top-.027,.113,.483,.17,'Iron')
        for u in (7.18,length-12.91):
            for sign in (-1,1):
                v=u+sign*.283
                f.pipe((v,.274,1.06),(v,.274,top+.523),.033,ZINC,7)
                for z0 in (1.962,top-.247):f.box(v,.146,z0,.048,.316,.057,ZINC)
                f.pipe((v,.274,top+.512),(v,-.173,top+.512),.035,'BusYellow',7)
                f.pipe((v,-.173,top+.51),(v,-.173,top),.035,'BusYellow',7)
            for j in range(10):
                z0=1.261+j*(top-1.372)/9
                f.pipe((u-.279,.274,z0),(u+.279,.274,z0),.022,ZINC,6)
        for j in range(4):
            v=length*.5-2.58+j*1.72
            f.box(v,.061,top-.195,1.639,.033,.185,'BusYellow' if j%2 else 'Black')
        # Through passage is retained at each ferry transfer, with actual
        # interruption to both guardrails. P8 is now the enclosed museum.
        sections=[(.6,17.6),(19.4,29.5),(38.91,54.35),(56.17,length-.51)]
        if st.museum:sections=[(.6,17.6),(19.4,31.89),(35.3,54.35),(56.17,length-.51)]
        if st.near:
            if side>0:sections=[(.6,4.48),(14.43,17.6)]+sections[1:]
            else:sections=sections[:2]+[(sections[2][0],52.91),(64.16,length-.51)]
        for a,b in sections:
            guard(f,a,b,-.395,top,GREEN if st.museum else st.trim,4 if st.near else 2,2.34)
    m.done()

def flight(f,start,d,z0,z1,n,w,colour,reverse=False):
    rise=(z1-z0)/n;sign=-1 if reverse else 1;run=.301
    for i in range(n):
        x=start+(i+.5)*sign*run
        f.box(x,d,z0+rise*(i+1)-.067,run+.012,w,.134,SHELL)
        f.box(x-.128*sign,d,z0+rise*(i+1)+.006,.039,w-.054,.016,'Sand')
    for s in (-1,1):
        w0=d+s*(w*.5-.061)
        for i in range(0,n+1,3):
            f.box(start+sign*i*run,w0,z0+rise*i+.489,.046,.046,1.052,colour)
        end=start+sign*n*run
        f.bar((start,w0,z0-.054),(end,w0,z1-.054),.121,.237,ZINC)
        for dz in (.532,1.034):
            f.pipe((start,w0,z0+dz),(end,w0,z1+dz),.032 if dz>1 else .021,colour,8)
    f.box(start+sign*(run*n+.646),d,z1-.089,1.304,w,.178,SHELL)
    for s in (-1,1):
        f.box(start+sign*(run*n+.996),d+s*(w*.5-.154),(z0+z1)*.5,.162,.174,z1-z0,PEARL)
    guard(f,start+sign*(run*n+.021) if not reverse else start+sign*(run*n+1.236),
          start+sign*(run*n+1.236) if not reverse else start+sign*(run*n+.021),d+w*.5-.061,z1,colour)

def joinery(f,u,w,z,h,depth,n,j,trim,near,doors=False,slatted=False):
    left=u-w*.5;right=u+w*.5
    f.fill(left,right,depth,z,z+h,SHADE)
    if slatted:
        f.fill(left+.063,right-.063,depth+.019,z+.055,z+h-.055,HAGUE)
        for i in range(9):
            zz=z+.15+(h-.21)*i/9
            f.strip((left+.076,depth+.041,zz),(right-.076,depth+.172,zz-.079),.01,.022,ZINC if i%2 else SHELL)
        for t in (left+.108,u,right-.108):f.box(t,depth+.081,z+h*.5,.052,.153,h,trim)
        return
    bottom=z+.061;top=z+h-.075;sash=max(.26,h*.218)
    for k in range(n):
        a=left+k*w/n;b=left+(k+1)*w/n
        glass=PANES[(j*5+k//2+(j//3)*2)%len(PANES)]
        f.fill(a+.027,b-.027,depth+.031,bottom,top-sash,glass)
        f.fill(a+.027,b-.027,depth+.025,top-sash,top,'CQP_Reflection' if j%4 else 'CQP_Dusk')
        f.box(a,depth+.082,z+h*.5,.066,.112,h,trim)
        if j%4==0 and not doors:
            f.fill(a+.029,b-.029,depth+.047,top-sash-.176,top-sash-.045,'CQP_Dusk')
        if doors:
            f.box(.5*(a+b),depth+.12,z+.147,b-a-.062,.035,.168,ZINC)
            if near:
                pos=b-.105 if k%2==0 else a+.105
                f.pipe((pos,depth+.184,z+.788),(pos,depth+.184,z+1.313),.018,RIM,6)
                for t in (.814,1.287):f.box(pos,depth+.149,z+t,.03,.081,.031,RIM)
    f.box(right,depth+.082,z+h*.5,.066,.115,h,trim)
    for zz in (bottom,top-sash,top):f.box(u,depth+.092,zz,w,.139,.062,trim)
    if not doors:f.box(u,depth+.122,z-.036,w+.094,.262,.081,SHELL)
    if h>2. and not doors:f.box(u,depth+.102,z+.977,w,.077,.049,RIM if near else ZINC)

def arches(f,u,d,z,w,r,th,k,n=12,top_glass=True):
    """Segmental arched reveals with true side depth and a framed fanlight."""
    last=None
    for i in range(n+1):
        a=i*pi/n;x=u+w*cos(a);y=z+r*sin(a)
        p=(x,d,y)
        if last:
            f.bar(last,p,th,th,k)
            if top_glass:
                f.m.tri(f.p(u,d-.075,z),f.p(x,d-.075,y),f.p(last[0],d-.075,last[2]),'CQP_Tidal')
        if i and i<n and i%(max(1,n//4))==0 and top_glass:
            f.bar((u,d-.033,z),p,.029,.031,ZINC)
        last=p
    f.box(u,d,z,w*2+.049,th,th,k)

def colonnade(st,side):
    m=st.mesh(('East' if side>0 else 'West')+' · recessed boarding gallery')
    f=st.flank(m,side,False);L=f.length;X=st.floor;H=st.upper
    width=abs(st.cope[int(side>0)]-st.position(side,0.,False))
    gallery=max(.525,width-.657)
    n=13 if st.museum else 12
    spacing=L/n;trim=GREEN if st.museum else st.trim
    f.box(.5*L,.295,X+.016,L,.643,.039,SHELL)
    # P6 has deep overhanging structural bays and two distinct lower-deck
    # boarding galleries. Light strips follow the actual soffit line.
    if not st.early:
        f.box(L*.5,gallery*.53,H-.121,L,gallery+.36,.182,PEARL)
        f.box(L*.5,gallery+.038,H-.083,L,.307,.32,SHELL)
        f.box(L*.5,gallery+.181,H-.187,L,.045,.058,trim)
    for j in range(n):
        u=spacing*(j+.5)
        doors=j in (1,5,6,10)
        if st.museum:doors=j in (1,6,11)
        # Do not obscure the existing maritime museum's west gallery or its lift.
        recessed=st.museum and side<0 and f.p(u,0.,0.)[1]<-5.3
        depth=-.488 if recessed else .078
        if doors:joinery(f,u,spacing-.414,X+.047,H-X-.452,depth,4,j,trim,st.near,True)
        elif j==n-1 or (j==2 and st.no in (2,4,6)):
            joinery(f,u,spacing-.637,X+.398,H-X-.823,depth,3,j,trim,False,False,True)
        else:
            joinery(f,u,spacing-.646,X+.703,H-X-1.097,depth,3,j,ZINC,st.near)
            f.box(u,depth+.012,X+.173,spacing-.243,.072,.297,SHELL)
        if st.museum or st.no==6:
            f.box(u,gallery*.62,H-.282,1.625,.116,.068,LAMP)
            f.box(u,gallery*.62,H-.229,1.704,.156,.059,ZINC)
        if st.early:
            f.strip((u-.497*spacing,.093,H-.13),(u+.497*spacing,.811,H-.291),.022,.103,trim)
        if not doors and not st.early and j%3==1:
            f.box(u,depth+.158,H-.647,1.41,.104,.202,trim)
        if j%4==0:
            f.pipe((u-.444*spacing,gallery-.064,X+.012),(u-.444*spacing,gallery-.064,H-.156),.058,ZINC,7)
    for j in range(n+1):
        u=spacing*j
        f.box(u,.116,(X+H)*.5,.245,.297,H-X,TILE)
        if st.early:continue
        f.box(u,gallery*.487,H-.302,.213,gallery+.181,.264,SHELL)
        f.pipe((u,gallery,X),(u,gallery,H-.212),.136 if st.museum else .126,PEARL,10)
        f.box(u,gallery,X+.173,.36,.36,.346,'BaseStone')
        f.box(u,gallery,H-.396,.458,.415,.221,TILE)
        if st.museum:
            f.pipe((u,gallery,H-.62),(u,gallery,H-.471),.144,PEARL,10,.224)
        else:
            f.bar((u,gallery,H-.99),(u,min(.31,gallery*.43),H-.326),.095,.129,ZINC)
    # Pair of diagonal enclosed conduits and curb-level ventilation.
    if gallery>1.09:
        for off in (.271,.443):
            f.pipe((0.,off,H-.367),(L,off,H-.367),.042,ZINC,7)
    if st.no==6 or st.museum:
        stage=st.flank(m,side,True)
        s=side
        start=5.32 if s>0 else stage.length-5.32
        d=max(.96,abs(st.cope[int(s>0)]-st.position(s,0.,True))-.725)+.34
        # A stair outside the footprint ends on a steel threshold that ties
        # directly into the upper storey. The central berth remains clear.
        flight(stage,start,d,X,H,21 if not st.museum else 24,1.51,trim,s<0)
        tip=start+(1. if s>0 else -1.)*((21 if not st.museum else 24)*.301+.651)
        stage.box(tip,.478,H-.088,1.279,1.113,.175,SHELL)
        stage.box(tip,.115,H+.219,1.283,.268,.432,trim)
        stage.box(start-.703*s,d,X-.106,1.59,1.731,.247,SHELL)
        # Continuous return bridge under the first flight.
        stage.box(start-.694*s,.536,X-.094,1.577,1.101,.191,PEARL)
    m.done()

def upper(st,side):
    m=st.mesh(('Port' if side<0 else 'Starboard')+' · upper windows and awnings')
    f=st.flank(m,side,True);L=f.length
    A,B,C=st.upper,st.head,st.roof
    n=(13 if st.museum else 12);pitch=L/n
    trim=GREEN if st.museum else st.trim
    depth=.096 if st.no!=4 else .137
    f.box(L*.5,.13,A+.186,L,.344,.335,PEARL)
    for j in range(n):
        mid=(j+.5)*pitch
        pier_y=f.p(mid,0.,0.)[1]
        if st.museum:
            # Museum: an arcaded lookout, blue glass behind the rail, and
            # a clerestory recessed under the pitched copper-coloured roof.
            joinery(f,mid,pitch-.439,A+.36,B-A-.813,.127,4,j,NAVY,True,j%5==1)
            joinery(f,mid,pitch-.552,B+.492,C-B-1.122,.222,4,j+2,HAGUE,True)
            f.box(mid,.309,B+.035,pitch,.474,.196,PEARL)
            f.box(mid,.324,B-.119,pitch,.438,.081,GREEN)
            if abs(pier_y)>3.35:
                arches(f,mid,.82,C-1.071,(pitch-.392)*.5,.806,.138,PEARL,10,False)
            f.box(mid,.523,C-.051,pitch,1.16,.177,TILE)
            if j not in (0,11):
                f.box(mid,.49,A+.167,pitch,1.076,.212,PEARL)
                guard(f,mid-pitch*.5+.08,mid+pitch*.5-.08,.957,A+.27,GREEN,6,2.61,.91)
        else:
            joinery(f,mid,pitch-.411,A+.575,B-A-1.166,depth,4,j,ZINC,st.near)
            if C-B>.722:
                off=.415 if st.no==5 else .352 if st.no==4 else .123
                joinery(f,mid,pitch-.485,B+.294,C-B-.756,off,3,j+1,trim,False,False,j%5==3)
                f.box(mid,off+.128,B+.068,pitch,.326,.127,TILE)
            # Fins extend beyond each pane. The first and last bays have
            # clear side returns, so a moving camera reads the depth.
            N=4 if st.near else 3
            for t in range(N):
                zz=B-.243-t*.151
                f.strip((mid-pitch*.5+.113,.16,zz),(mid+pitch*.5-.115,.706,zz-.098),.021,.031,SHELL if t%2 else TILE)
            if j%3!=1:
                f.box(mid,.266,B-.963,1.717,.062,.071,trim)
        if j in (2,9) and not st.museum:
            f.pipe((mid+.39*pitch,.374,A-.103),(mid+.39*pitch,.374,C-.166),.076,ZINC,7)
    for j in range(n+1):
        x=j*pitch
        if st.museum:
            f.box(x,.337,(A+C)*.5,.274,.558,C-A,PEARL)
            f.pipe((x,.817,A+.216),(x,.817,C-.168),.145,TILE,10)
            for zz in (A+.391,B+.016,C-.312):f.box(x,.811,zz,.42,.403,.245,SHELL)
        else:
            f.box(x,.221,(A+C)*.5,.213,.434,C-A,PEARL)
            f.bar((x,.123,B-1.144),(x,.698,B-.436),.075,.082,ZINC)
            f.box(x,.153,C-.175,.282,.74,.27,SHELL)
    f.box(L*.5,.323,C-.074,L,.76,.183,MINT if st.museum else trim)
    f.box(L*.5,.481,C+.052,L,.46,.072,RIM)
    m.done()

# A narrow open-outline sign alphabet made of raised metal strokes.
# No corporate marks, glyph image files, decals or external fonts are used.
STROKES={
'A':'00 26 40,12 32','B':'00 06 36 45 44 33 03,33 42 41 30 00',
'C':'45 36 16 05 01 10 30 41','D':'00 06 26 45 41 20 00','E':'46 06 00 40,03 33',
'F':'00 06 46,03 33','G':'45 36 16 05 01 10 30 41 43 23',
'H':'00 06,03 43,46 40','I':'06 46,26 20,00 40','J':'06 46 41 30 10 01',
'K':'00 06,46 02,13 40','L':'06 00 40','M':'00 06 23 46 40','N':'00 06 40 46',
'O':'10 01 05 16 36 45 41 30 10','P':'00 06 36 45 44 33 03','Q':'10 01 05 16 36 45 41 30 10,22 40',
'R':'00 06 36 45 44 33 03,23 40','S':'45 36 16 05 04 13 33 42 41 30 10 01',
'T':'06 46,26 20','U':'06 01 10 30 41 46','V':'06 20 46','W':'06 10 23 30 46',
'X':'06 40,00 46','Y':'06 23 46,23 20','Z':'06 46 00 40','/':'00 46',
'2':'05 16 36 45 44 00 40','3':'06 46 23 33 42 41 30 10 01',
'4':'30 36 02 42','5':'46 06 03 33 42 41 30 00','6':'36 26 05 01 10 30 41 42 33 03',
'8':'13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33'}
ROUTES={2:'MA WAN',3:'DISCOVERY BAY',4:'LAMMA ISLAND',5:'CHEUNG CHAU',6:'PENG CHAU / MUI WO',8:'MARITIME MUSEUM'}

def inscription(f,string,u,d,z,width,height,k,weight=.096):
    unit=min(height/6.,width/(len(string)*6.-2.))
    x=u-unit*(len(string)*6.-2.)*.5
    for i,ch in enumerate(string):
        if ch==' ':continue
        for stroke in STROKES[ch].split(','):
            q=[(x+unit*(i*6+int(t[0])),d,z+unit*(int(t[1])-3)) for t in stroke.split()]
            for p,r in zip(q,q[1:]):
                f.bar(p,r,max(.018,unit*.51),unit*6.*weight,k)

def terminal(st):
    m=st.mesh('Street threshold and ferry destinations')
    front=st.front
    # The P2 high arch projects beyond its doors. P4 has a recessed lobby.
    plane=-41.345 if st.no==2 and not st.stock else front
    entry=-38.286 if st.no==4 and not st.stock else front
    f=Face(m,(-7.5,plane),(7.5,plane))
    g=Face(m,(-7.5,entry),(7.5,entry))
    X=st.floor
    trim=st.trim
    for i in (-1,1):
        joinery(g,7.5+2.03*i,3.91,X+.049,2.493,.062,4,i+2,ZINC,True,True)
        g.box(7.5+4.28*i,.111,X+1.345,.402,.399,2.691,TILE)
        for j in range(3):
            g.box(7.5+4.281*i,.318,X+.27+.213*j,.414,.029,.066,'BaseStone')
    for i in (-1,1):
        x=7.5+5.94*i
        j=1 if i>0 else 0
        if st.no in (2,4):
            f.box(x,-.13,X+1.43,2.661,.361,2.861,PEARL)
        joinery(f,x,2.13,X+.687,1.723,.115,3,j,trim,st.near)
        f.box(x,.235,X+.623,2.291,.419,.168,ZINC)
    f.box(7.5,.231,X+3.034,14.83,.336,.817,trim)
    f.box(7.5,.441,X+2.615,14.845,.106,.066,RIM)
    f.box(7.5,.409,X+3.453,14.845,.106,.066,RIM)
    inscription(f,ROUTES[st.no],7.5,.426,X+3.042,10.69,.359,'White')
    for i in range(12):
        x=.462+i*1.274
        f.m.quad(f.p(x-.611,.047,X+3.523),f.p(x+.611,.047,X+3.523),
                 f.p(x+.611,2.132,X+3.216),f.p(x-.611,2.132,X+3.216),'Clear')
        f.bar((x-.627,.044,X+3.538),(x-.627,2.167,X+3.216),.071,.112,ZINC)
        if i%3==1:
            f.pipe((x-.613,.015,X+4.73),(x-.613,2.079,X+3.217),.033,ZINC,7)
            f.box(x,.822,X+3.121,.861,.071,.063,LAMP)
    f.box(7.49,2.128,X+3.197,15.318,.109,.145,RIM)
    roof=st.roof
    if st.no in (2,4):roof=min(14.518,roof+.745)
    mez=X+3.684
    for sign in (-1,1):
        u=7.5+sign*4.499
        joinery(f,u,5.152,mez,roof-mez-.465,.094,4,2+sign,trim,True)
        f.box(7.5+7.235*sign,.177,(roof+mez)*.5,.338,.473,roof-mez+.21,TILE)
    f.box(7.5,.148,(roof+mez)*.5,3.687,.306,roof-mez+.056,trim)
    maxsize=min(2.66,roof-mez-1.022)
    inscription(f,str(st.no),7.5,.405,(roof+mez)*.5+.414,2.516,maxsize,TILE,.145)
    inscription(f,'PIER',7.5,.337,mez+.489,2.003,.351,'White')
    f.box(7.5,.367,roof-.014,15.147,.776,.218,PEARL)
    for sign in (-1,1):
        for i in range(7):
            x=7.5+sign*(2.23+.716*i)
            f.box(x,.456,(roof+mez)*.5,.091,.485,roof-mez-.064,PEARL)
    if st.no in (2,3):
        arches(f,7.5,.707,roof-.22,7.48,.926,.132,trim,20,False)
        for j in range(1,10):
            x=7.5+7.48*cos(j*pi/10)
            f.box(x,.705,roof-.217+.463*sin(j*pi/10),.063,.096,.926*sin(j*pi/10),ZINC)
    else:
        for j in range(7):
            x=1.5+2*j
            f.box(x,.655,roof-.698,.088,.596,1.027,TILE)
    m.done()

def anchorage(f,u,d,z,large=True):
    scale=1. if large else .58
    def pt(x,y,h):return (u+x*scale,d+y*scale,z+h*scale)
    k='Iron'
    a=pt(.44,0.,.218);b=pt(-.58,0.,5.17)
    f.box(u,d,z+.135,5.01*scale,1.68*scale,.27,'BaseStone')
    f.pipe(a,b,.265*scale,k,12,.175*scale,True)
    f.pipe(pt(-2.116,0.,4.348),pt(1.404,0.,4.9),.146*scale,k,10,.143*scale,True)
    center=pt(-.612,0.,5.671)
    f.m.ring(f.p(*center),(f.s,-f.c,0.),.452*scale,.099*scale,k,24,7)
    for sign in (-1,1):
        path=[pt(.39,0,.558),pt(.34+sign*1.031,0,.743),
              pt(.33+sign*1.778,0,1.281),pt(.325+sign*2.103,0,2.103)]
        for p,q in zip(path,path[1:]):f.bar(p,q,.405*scale,.429*scale,k)
        A,B,C=pt(.325+sign*2.583,0.,1.647),pt(.325+sign*1.353,0.,1.247),pt(.325+sign*1.762,0.,2.824)
        for off in (-.146,.146):
            f.m.tri(*(f.p(t[0],t[1]+off*scale,t[2])for t in (A,B,C)),k)
        for t,q in ((A,B),(B,C),(C,A)):f.bar(t,q,.298*scale,.061*scale,k)
    f.box(u-2.313*scale,d+.381*scale,z+.67*scale,.091,.094,1.241*scale,ZINC)
    f.box(u-2.313*scale,d+.417*scale,z+1.156*scale,.881*scale,.082,.562*scale,PEARL)

def museum(st):
    m=st.mesh('Museum · pediment, public entrance and anchor')
    X=st.floor
    front=Face(m,(-13.,-39.74),(13.,-39.74))
    recess=Face(m,(-13.,-34.07),(13.,-34.07))
    gable=Face(m,(-13.,-40.14),(13.,-40.14))
    # White portico in two depth planes with a set-back two-storey lobby.
    for j in (-1,1):
        joinery(front,13.+j*3.134,5.712,X+.086,2.921,.167,5,j+2,NAVY,True,True)
        joinery(front,13.+j*3.134,5.712,7.871,2.147,.133,5,j+2,HAGUE,True)
        joinery(recess,13.+j*9.454,5.742,10.781,3.004,.123,5,3+j,NAVY,True)
        for i in range(3):
            x=13.+j*(6.284+3.024*i)
            front.pipe((x,.617,X),(x,.617,14.343),.313,PEARL,14)
            for z0,r,t in [(X+.362,.444,.724),(7.451,.467,.218),(13.636,.419,.279),(14.102,.518,.363)]:
                front.box(x,.619,z0,r*2,r*2,t,TILE)
            front.pipe((x,.617,13.388),(x,.617,14.093),.317,SHELL,12,.537)
            if i:
                arches(front,x-j*1.506,.667,11.893,1.343,1.645,.163,TILE,14,False)
    for h,d,t in ((7.234,.319,.232),(7.573,.746,.34),(10.65,.551,.19),(14.531,.387,.406)):
        front.box(13.,d,h,25.527,1.062,t,PEARL)
    front.box(13.,.367,7.008,12.583,.486,.579,NAVY)
    inscription(front,'HONG KONG MARITIME MUSEUM',13.,.664,7.033,11.822,.317,'White')
    front.box(13.,.164,11.981,12.201,.387,3.264,'CQP_Dusk')
    for j in range(11):
        front.box(7.10+1.18*j,.455,11.913,.084,.219,3.654,RIM)
    for i in range(3):front.box(13.,.331,10.856+1.047*i,12.023,.316,.072,RIM)
    front.box(13.,1.751,10.491,13.382,3.537,.13,PEARL)
    front.box(13.,3.502,10.475,13.407,.134,.221,GREEN)
    for i in range(7):
        x=6.36+2.214*i
        front.pipe((x,.132,12.471),(x,3.457,10.492),.047,ZINC,7)
        front.box(x,1.747,10.383,.081,3.426,.106,ZINC)
        front.box(x,2.878,10.314,.542,.163,.061,LAMP)
    for j in (-1,1):
        x=13.+8.873*j
        front.box(x,.813,8.751,2.531,.176,2.424,NAVY)
        inscription(front,'8',x,.946,8.751,1.499,1.769,PEARL,.134)
        guard(front,x-1.794,x+1.794,.871,7.787,GREEN,6)
    # The twin sloping roofs and ridge already exist in the survey. These
    # are dimensional rake boards, louvers and a recessed circular fanlight.
    for u0,u1 in ((.394,13.),(25.606,13.)):
        gable.bar((u0,.158,15.998),(u1,.158,20.431),.287,.263,GREEN)
        gable.bar((u0,.107,15.765),(u1,.107,20.198),.206,.107,TILE)
    gable.box(13.,.123,15.917,26.38,.371,.241,GREEN)
    for j in (-1,1):
        for i in range(7):
            x=13.+j*(2.05+i*.89)
            gable.box(x,.117,16.998,.429,.208,1.427-i*.141,NAVY)
            for k in range(4):gable.box(x,.257,16.757+k*.148,.497,.241,.04,SHELL)
    gable.pipe((13.,.134,18.042),(13.,.251,18.042),1.184,NAVY,36,None,True)
    for r,th in ((1.17,.123),(.921,.053)):
        m.ring(gable.p(13.,.266,18.042),(0,1,0),r,th,PEARL,36,7)
    for j in range(12):
        a=j*tau/12
        gable.bar((13.,.281,18.042),(13.+.916*cos(a),.281,18.042+.916*sin(a)),.063,.064,RIM)
    if not st.stock:anchorage(front,4.23,4.912,X+.047)
    m.done()

def seaface(st):
    m=st.mesh('Harbour face and lookout')
    X,A,B,C=st.floor,st.upper,st.head,st.roof
    trim=GREEN if st.museum else st.trim
    # Ends use the surveyed returns, leaving chamfered stone corners visible.
    half={2:10.918,3:11.03,4:10.726,5:10.721,6:11.411,8:12.572}[st.no]
    f=Face(m,(half,st.rear+.062),(-half,st.rear+.062))
    n=6 if st.museum else 5
    length=f.length;pitch=length/n
    for j in range(n):
        x=pitch*(j+.5)
        joinery(f,x,pitch-.378,X+.538,A-X-.965,.116,3,j,trim,st.near,False,j==n-1 and not st.museum)
        joinery(f,x,pitch-.386,A+.459,B-A-.766,.124,3,j+1,HAGUE if st.museum else ZINC,st.near)
        if st.museum:
            joinery(f,x,pitch-.46,B+.289,C-B-.984,.176,3,j+2,HAGUE,True)
            arches(f,x,.607,C-.985,pitch*.5-.246,.766,.133,PEARL,10,False)
        elif C-B>.79:
            if j==n//2 or st.no in (2,3):
                f.box(x,.214,(B+C)*.5,pitch-.276,.322,C-B-.309,trim)
                inscription(f,str(st.no),x,.421,(B+C)*.5,1.17,min(1.298,C-B-.41),PEARL,.136)
            else:joinery(f,x,pitch-.476,B+.292,C-B-.653,.128,3,j+2,ZINC,st.near)
    for j in range(n+1):
        x=j*pitch
        f.box(x,.222,(X+C)*.5,.235,.462,C-X,PEARL)
        f.box(x,.274,X+.234,.395,.55,.468,'BaseStone')
        if j in (0,n) or st.museum:
            f.pipe((x,.629,X+.437),(x,.629,C-.142),.114,TILE,9)
    for z0 in (A-.136,B-.127,C-.146):
        f.box(half,.233,z0,length+.361,.719,.221,TILE)
        f.box(half,.591,z0-.113,length+.387,.081,.065,trim)
    if st.no in (4,5,6,8):
        f.box(half,.377,A-.092,length+.251,1.163,.213,SHELL)
        guard(f,.113,length-.163,.877,A+.029,trim,5,2.52)
        for j in range(n+1):f.bar((pitch*j,.118,A-.931),(pitch*j,.872,A-.238),.103,.102,ZINC)
    if st.museum:
        f.box(half,.425,15.783,length+.75,.719,.546,NAVY)
        inscription(f,'HONG KONG MARITIME MUSEUM',half,.863,15.781,17.05,.398,TILE)
        # The raised fanlight is between the measured ridge and its lower cornice.
        arches(f,half,1.465,16.419,6.384,2.331,.191,PEARL,28,True)
        for j in (-1,1):
            f.bar((half+j*12.54,1.361,15.994),(half,1.361,20.365),.224,.235,GREEN)
    m.done()

def roof_details(st):
    if st.stock:return
    m=st.mesh('Roof battens, parapets and service walk')
    if st.museum:
        # Fitted to four independent roof planes. The monitor is set higher
        # than the lower pitches; no full second roof is added.
        for x,y,h in ((0.,-1.657,20.821),(-5.73,-1.692,18.893),(5.573,-1.69,18.976)):
            m.box((x,y,h),(.158,63.85,.143),PATINA)
        def pitch(x,y):
            if -5.645<x<5.484:return 20.828-.00165*y-abs(x-.014)*.346
            return 17.951-.333*(abs(x+.037)-5.81)
        for j in range(56):
            y=-33.312+1.146*j
            for lo,hi in [(-13.094,-5.839),(-5.593,.0),(.0,5.461),(5.778,12.972)]:
                m.bar((lo,y,pitch(lo,y)),(hi,y,pitch(hi,y)),.076,.089,PATINA if j%6 else GREEN)
        for x in (-5.775,5.666):
            for j in range(24):
                y=-32.351+2.584*j
                m.box((x,y,18.295),(.121,2.565,.69),'CQP_Azure')
                m.box((x,y+1.267,18.278),(.163,.064,.871),GREEN)
        for side in (-1,1):
            x=-13.39 if side<0 else 13.253
            m.box((x,-1.5,15.376),(.196,73.91,.192),GREEN)
            for y in (-30.,-13.,8.,29.):
                m.pipe((x,y,14.358),(x,y,15.448),.072,PATINA,9)
    else:
        zroof={2:12.64,3:12.90,4:13.91,5:13.93,6:13.95}[st.no]
        for side in (-1,1):
            f=st.flank(m,side,True)
            if st.early:
                guard(f,.284,f.length-.206,-.306,zroof,st.trim,2,3.188,.926)
                continue
            f.box(f.length*.5,-.731,zroof+.136,f.length-.176,.182,.264,SHELL)
            f.box(f.length*.5,-.731,zroof+.278,f.length-.176,.217,.046,ZINC)
            guard(f,.241,f.length-.218,-.849,zroof+.268,ZINC,2,3.91,.811)
            # Shadow slots and maintenance hatches stay inside the measured
            # parapet. Slim twin service runs lead to the existing plant.
            for i in range(9):
                u=3.275+i*6.261
                f.box(u,-1.897,zroof+.069,.245,1.616,.13,WET)
                if i%4==1:
                    f.box(u,-3.402,zroof+.14,1.34,1.534,.261,ZINC)
                    for j in range(8):f.box(u-.522+j*.151,-3.402,zroof+.279,.059,1.373,.034,'Iron')
            for d in (-1.559,-1.942):
                f.pipe((1.,d,zroof+.186),(f.length-1.,d,zroof+.186),.073,ZINC,8,None,True)
        if st.no==3:
            # Discovery Bay has a raised gable at its seaward end.
            f=Face(m,(6.343,36.211),(-6.343,36.211))
            for j in range(9):
                x=.696+j*1.411
                f.box(x,.133,16.612,.124,.193,5.72,PEARL)
                f.fill(x-.647,x+.647,.021,13.863,18.816,'CQP_Tidal')
            inscription(f,'DISCOVERY BAY',6.343,.326,17.174,10.771,.543,'White')
    m.done()

def detail_piers(world,b,meta):
    """Add facade groups to an existing facades Pack, with no filesystem output."""
    if b.get('key') not in TABLE:return False
    st=Station(world,b,meta)
    concrete(st);operating_edge(st)
    for side in (-1,1):
        colonnade(st,side);upper(st,side)
    if st.museum:museum(st)
    else:terminal(st)
    seaface(st);roof_details(st)
    return True
