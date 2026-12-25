"""PORT 77 • Ground approach and the two glazed atria.

The station coordinate system and layout are supplied by the main sail model.
All local design lengths below are in elevation units, converted to metres by
w.K on emission. The recess is bay 7 of the surveyed shell, from datum to +11u.
No proxy building, adjacent roadway, vehicle or bridge is included.
"""
from studio import *

class Frame:
    """A tangent frame in the plan. +D always points inwards."""
    def __init__(self,w,origin,xaxis):
        self.w=w;self.k=w.K
        self.o=Vector(origin);self.x=Vector(xaxis).normalized()
        self.z=Vector((0,0,1));self.d=self.z.cross(self.x)
        self.angle=atan2(self.x.y,self.x.x)
    def p(self,x,d,h):
        return self.o+self.k*(self.x*x+self.d*d+self.z*h)
    def offset(self,x,d,h,rot=0):
        return Frame(self.w,self.p(x,d,h),self.x*cos(rot)+self.d*sin(rot))
    def box(self,mat,p,size,r=0,rot=0):
        box(mat,self.p(*p),[v*self.k for v in size],r*self.k,self.angle+rot)
    def line(self,mat,a,b,w,h=None):
        beam(mat,self.p(*a),self.p(*b),w*self.k,(h or w)*self.k)
    def cyl(self,mat,p,r,h,n=10,r2=None):
        cyl(mat,self.p(*p),r*self.k,h*self.k,n,None if r2 is None else r2*self.k)
    def text(self,mat,txt,p,h,depth=.055,font='sign',spacing=1.08):
        text3(mat,txt,self.p(*p),h*self.k,rot=self.angle,depth=depth*self.k,
              spacing=spacing,font=font)
    def poly(self,mat,pts):
        face(mat,[self.p(*v) for v in pts])
    def strip(self,mat,rows,closed=False,smooth=False,caps=False):
        rows=[list(r) for r in rows];m=len(rows[0]);vv=[self.p(*v) for row in rows for v in row]
        faces=[]
        for j in range(len(rows)-1):
            for i in range(m if closed else m-1):
                a=j*m+i;b=j*m+(i+1)%m
                faces.append((a,b,b+m,a+m))
        if caps:
            faces += [tuple(reversed(range(m))),tuple(range(len(vv)-m,len(vv)))]
        mesh(mat,vv,faces,smooth)

def _bay(w,j,floor=0,s=.5):
    line=w.hull(w.val(floor))
    a,b=[w.A(q) for q in line[j:j+2]]
    F=Frame(w,a.lerp(b,s),b-a)
    F.span=(b-a).length/w.K
    return F

def _gate(w):
    group('Plaza · 01 harbour entrance')
    f=_bay(w,7)
    p0,p1=[w.A(p) for p in w.hull(1242)[7:9]]
    q0,q1=[w.A(p) for p in w.hull(1231)[7:9]]
    # Match all four edges of the trimmed panel including the tower lean.
    def edge(t,h,d=0):
        return p0.lerp(p1,t).lerp(q0.lerp(q1,t),h/11)+d*w.K*f.d
    def lite(lo,hi,z,v,d=0):
        face('glass',[edge(lo,z,d),edge(hi,z,d),edge(hi,v,d),edge(lo,v,d)])
    def stile(t,h,v,d=0,m='titanium',ww=.165,dd=.215):
        beam(m,edge(t,h,d),edge(t,v,d),ww*w.K,dd*w.K)
    def course(a,b,h,d,m,depth,height):
        beam(m,edge(a,h,d),edge(b,h,d),depth*w.K,height*w.K)
    for n in range(9):
        t=n/8
        stile(t,0,11,-.43,'graphite',.61,.94)
        stile(t,.035,10.92,-.921,'nickel',.19,.12)
        stile(t,.081,1.633,-.932,'bronze',.41,.13)
        if n%2==0:stile(t,1.654,8.375,-.964,'warm',.063,.065)
    for i in range(8):
        a=i/8;b=(i+1)/8
        if i in (0,7):
            lite(a,b,.126,10.96)
            for n in (1,2):stile(a+n/24,.126,10.96,-.108)
            for h in (.162,5.714):course(a,b,h,-.142,'bronze',.31,.264)
            continue
        lite(a,b,5.831,10.975)
        for n in (1,2):stile(a+n/24,5.811,11,-.105)
        course(a+.006,b-.006,5.584,-.599,'warm',.084,.046)
        # Two glazed side screens and two leaves. Three pairs stand open
        # outboard of the main arrival stream. The others retain a centre seal.
        for side in (0,1):
            z=a if not side else b;sgn=1 if not side else -1
            end=z+sgn*.03125
            lite(z,end,.106,5.595)
            stile(end,.048,5.643,-.126)
            slide=(.0295 if i in (2,4,5) else .0005)*sgn
            u=end-slide;t=(a+b)*.5-slide
            lite(u,t,.127,5.593,-.294)
            for pos in (u,t):
                stile(pos,.066,5.612,-.322,'bronze',.119,.123)
            stile(t-.0025*sgn,1.055,3.444,-.469,'nickel',.068,.073)
            course(u,t,.161,-.294,'nickel',.11,.129)
            course(u,t,2.152,-.328,'ivory',.044,.044)
    course(.125,.875,5.737,-.237,'graphite',.689,.395)
    course(.125,.875,5.796,-.591,'gold',.071,.145)
    course(.125,.875,.097,-.219,'steel',1.107,.09)
    course(0,1,10.89,-.528,'graphite',1.068,.365)
    group('Plaza · 02 arrival canopy')
    # A tapering shallow visor, folded in plan and chamfered on both faces.
    def profile(t):
        x=f.span*(t-.5);reach=6.91+7.675*sin(pi*t)**1.12
        h=10.355+.306*cos(tau*t)
        return [(x,-.064,h+.294),(x,-reach+.4,h+.477),(x,-reach,h+.197),
                (x,-reach+.626,h-.342),(x,-2.51,h-1.132),(x,-.064,h-.796)]
    stations=[i/24 for i in range(25)]
    strips=[profile(t) for t in stations]
    for j,mat in enumerate(('graphite','pearl','titanium','ceiling','steel')):
        f.strip(mat,[[p[j],p[j+1]] for p in strips])
    f.poly('pearl',strips[0]);f.poly('pearl',strips[-1][::-1])
    rim=[p[3] for p in strips]
    for a,b in zip(rim,rim[1:]):
        f.line('warm',(a[0],a[1]+.072,a[2]-.043),(b[0],b[1]+.072,b[2]-.043),.117,.148)
    for i,(x,d,h) in enumerate(rim):
        f.line('bronze',(x,d+.281,h-.136),(x,-1.24,h-.952),.144,.164)
        if i%3==0:
            f.line('warm',(x,d+.601,h-.218),(x,-2.267,h-1.071),.124,.063)
    for n in (1,3,5,7):
        x=f.span*(n/8-.5);dx=-1 if x<0 else 1
        f.cyl('steel',(x,-7.356,.472),.719,.82,10,.59)
        f.cyl('gold',(x,-7.356,.901),.572,.119,10)
        f.cyl('titanium',(x,-7.356,3.68),.374,5.49,10,.281)
        for side in (-1,1):
            reach=profile((n*3+side*2)/24)[3]
            f.line('aluminium',(x,-7.351,5.694),(x+side*4.25,reach[1]+.611,reach[2]-.144),.374,.344)
            f.line('bronze',(x,-7.343,6.031),(x+side*2.241,-1.859,9.38),.329)
    # Directional lettering is tucked beneath the canopy, clear of the glass.
    f.box('graphite',(0,-13.645,8.754),(20.13,.557,2.684),.143)
    f.box('bronze',(0,-13.986,7.422),(19.942,.147,.128))
    _wordmark(f)
    for k in (-1,1):
        f.box('warm',(8.453*k,-13.942,8.741),(2.015,.07,.095))
    # Separate, open pairs are legible from the quay. The clipped central
    # axis leaves both the pickup court and the internal arcade unobstructed.
    group('Plaza · 03 passenger approach')
    for i in range(7):
        x=(i-3)*f.span/8
        f.line('bronze',(x,-1.322,.087),(x,-20.453,.087),.157,.082)
        if i%2:
            f.box('graphite',(x,-20.712,1.06),(.486,.484,2.006),.064)
            f.box('warm',(x,-20.706,1.878),(.519,.519,.103))
    for k in (-1,1):
        F=f.offset(43.24*k,-15.45,.021,-k*.28)
        F.box('steel',(0,0,2.215),(2.456,.656,4.382),.142)
        F.box('darkglass',(0,-.356,2.654),(2.214,.059,3.248))
        F.text('warm','77',(0,-.419,2.97),1.025,.037,'bold')
        for i,L in enumerate((1.628,1.365,1.463,1.198,1.188)):
            F.box('white' if i==0 else 'amber',((L-1.628)*.5,-.413,2.599-.207*i),(L,.051,.039))


def _crown(f,center,radii,r,mat):
    # Broken silhouettes hold up at tower scale. Each cluster is a rough,
    # asymmetric volume with a fringe of individually folded leaf pairs.
    x,d,z=center;rx,rd,h=radii
    mid=r.uniform(0,tau);n=7
    ring=[]
    for k,(shift,width) in enumerate(((-.674,.665),(.04,1),(.685,.703))):
        row=[]
        for i in range(n):
            t=tau*i/n+mid+k*.243
            a=r.uniform(.787,1.137)*width
            row.append((x+a*rx*cos(t),d+a*rd*sin(t),z+h*(shift+r.uniform(-.17,.159))))
        ring.append(row)
    f.strip(mat,ring,True,True,True)
    sides=[];tri=[]
    for i in range(9):
        a=ring[1+i%2][i%n];t=tau*(i%n)/n+mid+.37
        l=r.uniform(.126,.357)
        b=(a[0]+rx*l*cos(t),a[1]+rd*l*sin(t),a[2]+h*r.uniform(-.119,.392))
        k=len(sides)
        sides.extend([f.p(*a),f.p(a[0]+rx*.103*sin(t),a[1]-rd*.103*cos(t),a[2]+h*.025),
                      f.p(*b),f.p(a[0]-rx*.104*sin(t),a[1]+rd*.104*cos(t),a[2]+h*.026)])
        tri.extend(((k,k+1,k+2),(k+2,k+3,k)))
    mesh('moss' if r.random()>.68 else 'leaf',sides,tri)

def _tree(f,H,R,D,seed):
    rng=random.Random(seed);q=rng.uniform
    def branch(a,b,r0,r1,n=6):
        rod('bark',f.p(*a),f.p(*b),r0*f.k,n,r1*f.k)
    t=rng.uniform(0,tau)
    a=(0,0,0)
    b=(q(-.051,.029)*R,q(-.042,.036)*D,H*.294)
    c=(b[0]+.084*R*cos(t),b[1]+.09*D*sin(t),H*.503)
    branch(a,b,R*.083,R*.055,8)
    branch(b,c,R*.056,R*.041,8)
    for i in range(6):
        t+=2.39996
        spread=(.639-i*.073)*q(.79,1.03)
        start=b if i==0 else c
        h=(.578+.061*i)*H
        mid=(R*spread*.56*cos(t),D*spread*.52*sin(t),h-H*.158)
        end=(R*spread*cos(t),D*spread*sin(t),h)
        branch(start,mid,R*.044,R*.023,5)
        branch(mid,end,R*.024,R*.009,5)
        for j in range(3):
            v=t+(j-1)*1.77;X=end[0]+.147*R*cos(v);Y=end[1]+.154*D*sin(v)
            Z=end[2]+q(-.044,.082)*H
            if j==1:
                branch(end,(X,Y,Z),R*.019,R*.006,4)
            _crown(f,(X,Y,Z),(.313*R*q(.81,1.163),D*.346,H*q(.10,.164)),rng,
                   'moss' if i>2 and rng.random()>.74 else 'leaf')

def _basin(f,r=3.63):
    for h,height,rr,mat in ((.13,.219,r*.88,'bronze'),(.271,.075,r*.923,'warm'),
                            (.704,.784,r,'marble'),(1.092,.063,r*1.017,'gold'),
                            (1.126,.052,r*.924,'moss')):
        f.cyl(mat,(0,0,h),rr,height,14)
    # Clusters of sword-shaped leaves under the canopy.
    vs=[];fs=[]
    for i in range(18):
        t=tau*i/18;a=.784*r
        x=a*cos(t);y=a*sin(t)
        for j in range(3):
            k=len(vs);v=t+j*2.4
            vs.extend([f.p(x,y,1.129),f.p(x+.174*cos(v)-.163*sin(v),y+.174*sin(v)+.163*cos(v),1.465),
                       f.p(x+.542*cos(v),y+.542*sin(v),1.703+.205*cos(t+j)),
                       f.p(x+.139*cos(v)+.131*sin(v),y+.139*sin(v)-.131*cos(v),1.393)])
            fs.append((k,k+1,k+2,k+3))
    mesh('leaf',vs,fs)

def _bench(f):
    for x in (-2.59,2.59):
        f.box('graphite',(x,0,.406),(.214,1.102,.788))
        f.box('nickel',(x,0,.118),(.409,1.326,.141))
        f.line('titanium',(x,.428,.416),(x,.734,1.676),.145,.118)
    f.box('bronze',(0,-.063,.717),(6.629,1.046,.17))
    f.box('warm',(0,-.605,.684),(6.309,.044,.036))
    for i in range(5):
        f.box('oak',(0,-.536+.225*i,.867),(6.532,.202,.128))
    for j in range(3):
        f.line('oak',(-3.244,.474+j*.064,1.058+j*.239),
               (3.244,.474+j*.064,1.058+j*.239),.123,.201)
    for x in (-2.854,2.854):
        f.line('bronze',(x,-.396,.832),(x,-.396,1.209),.074)
        f.line('bronze',(x,-.396,1.209),(x,.555,1.209),.087)

def _promenade(w):
    group('Plaza · 04 promenade trees')
    # The 460–590 interval intentionally opens into the water-facing entry.
    # Tree centres are staggered around the two white buttress landings.
    specs=[(338,-234,13.2,5.87,.06),(366,-219,17.3,7.2,.16),(393,-238,15.4,6.81,.091),
           (459,-240,11.7,5.46,.184),(474,-208,15.2,6.44,.132),(487,-248,13.2,5.88,.178),
           (597,-212,15.1,6.76,.22),(617,-181,13.79,5.96,.24),(641,-164,14.8,6.89,.368),
           (654,-134,11.8,5.076,.77)]
    for i,(u,d,h,r,a) in enumerate(specs):
        F=Frame(w,w.A((u,1241.991,d)),w.RIGHT*cos(a)+w.REAR*sin(a))
        _basin(F.offset(0,0,-.0235),3.14+.119*(i%4))
        _tree(F.offset(0,0,1.117),h,r,r*.877,70881+i*101)
        if i in (0,2,4,6,8):_bench(F.offset(0,-4.54,0))
    # Inset lit wayfinding at the edge of the main pavement.
    group('Plaza · 05 court furniture')
    for i in range(14):
        u=349.4+i*22.616;d=-254.64+max(0,u-488)*.487
        F=Frame(w,w.A((u,1241.993,d)),w.RIGHT)
        if 493<u<585:continue
        F.cyl('graphite',(0,0,.868),.253,1.699,9,.197)
        F.cyl('warm',(0,0,1.712),.211,.163,9)
        F.cyl('bronze',(0,0,1.826),.233,.099,9)
        F.cyl('nickel',(0,0,.117),.361,.229,9)
    for k in (-1,1):
        F=_bay(w,7)
        p=[(k*(34.861+13.22*t*t),-17.03-66.72*t,.064) for t in w.seg(0,1,24)]
        for i,(a,b) in enumerate(zip(p,p[1:])):
            F.line('bronze',a,b,.175,.085)
            if i%3==0:
                F.box('warm',(a[0]+k*.351,a[1],.059),(.166,.849,.058))


def _garden(w):
    # Floor and soffit strips are cut to each fold of the glazing. They stay
    # inside the 17.5 unit thermal envelope and leave the main bay see-through.
    for floor,top in ((0,2),(2,5)):
        clear=(top-floor)*w.PITCH-2.2
        group('Plaza · 06 double-height galleries')
        for j in (5,6,7,8,9):
            f=_bay(w,j,floor)
            e=f.span*.495
            f.box('travertine',(0,7.73,.051),(2*e,14.699,.086))
            f.box('gold',(0,2.914,.102),(2*e,.137,.045))
            f.box('warm',(0,14.623,.166),(2*e,.082,.206))
            # Separate timber ribs on the underside of each high canopy.
            c=_bay(w,j,top)
            for q in (4.06,5.21,6.364,7.531,8.69,9.85,11.027,12.22):
                c.box('oak',(0,q,-2.813),(c.span*.991,.94,1.213))
            for q in (3.577,12.887):
                c.box('warm',(0,q,-3.448),(c.span*.987,.342,.244))
            # Slender paired portal columns, with flared capitals and a
            # geometric, folded understory. The centre is reserved for light.
            n=1 if j==5 else 3 if j in (6,9) else 4
            for t in range(n):
                u=(t+.5)/n-.5
                if j==7 and abs(u)<.301:continue
                x=u*f.span
                foot=f.p(x,12.92,.142);stem=f.p(x,12.93,clear*.652)
                rod('bronze',foot,stem,.691*w.K,8,.467*w.K)
                rod('gold',foot,foot+w.UP*1.14,1.007*w.K,9,.91*w.K)
                for k in (-1,1):
                    head=c.p(u*c.span+min(c.span/(2*n)-1.04,8.35)*k,9.414,-3.474)
                    beam('bronze',stem,head,.547*w.K,.623*w.K)
                    beam('gold',stem-w.REAR*.093,head-w.REAR*.093,.171*w.K,.181*w.K)
        group('Plaza · 07 indoor grove')
        # Trees vary in profile and height. They are planted in both atria,
        # with the denser crown layer on the upper viewing terrace.
        locations=([(6,.249,16.93,6.17),(6,.718,20.75,7.88),(8,.289,17.11,6.439),
                    (8,.707,20.19,7.145),(9,.521,14.291,6.759)] if floor==0 else
                   [(6,.182,21.27,7.364),(6,.594,25.21,9.98),(6,.883,20.07,7.889),
                    (7,.121,29.22,10.624),(7,.363,21.78,8.493),(7,.851,18.12,7.881),
                    (8,.548,23.52,7.843)])
        for i,(j,s,h,r) in enumerate(locations):
            f=_bay(w,j,floor,s).offset(0,8.59 if j<8 else 9.68,.0735)
            _basin(f,3.59)
            _tree(f.offset(0,0,1.13),h,r,min(4.075,r*.681),12211+19*i+floor*192)
            if i in (0,3):_bench(f.offset(0,-4.531,0))
    group('Plaza · 08 boarding desks')
    for j,s in ((6,.499),(8,.502),(7,.137),(7,.731)):
        f=_bay(w,j,0,s).offset(0,9.136,.109)
        f.box('bronze',(0,0,.25),(10.595,1.813,.461),.082)
        f.box('warm',(0,0,.466),(10.731,1.874,.101))
        f.strip('marble',[[(-r,-d,h),(r,-d,h),(r,d,h),(-r,d,h)] for r,d,h in
                    ((5.388,.963,.531),(5.634,1.077,1.64),(5.675,1.177,2.087))],True,False,True)
        f.box('gold',(0,0,2.098),(11.394,2.399,.054))
        for k in (-1,1):
            f.box('steel',(2.998*k,.119,2.291),(.154,.135,.443))
            f.box('black',(2.998*k,.117,2.682),(1.343,.136,.792),.044)
            f.box('screen',(2.998*k,.039,2.682),(1.212,.045,.66))
            f.box('warm',(2.998*k,-.004,2.616),(.479,.042,.053))
    # The suspended artwork follows the roll of a ferry wake. Its anchorage
    # is split at the deck, preserving the slab and the occupied upper floor.
    group('Plaza · 09 suspended wake')
    for floor,top,x0,x1,count in ((0,2,-37.485,34.669,81),(2,5,-14.29,20.958,36)):
        f=_bay(w,7,floor)
        support=(top-floor)*w.PITCH-3.547
        f.box('bronze',((x0+x1)*.5,8.86,support),(x1-x0+.41,8.991,.246))
        for i in range(count):
            t=i/(count-1);x=x0+(x1-x0)*t
            y=8.925+2.279*sin(t*tau*1.536)+.443*cos(t*tau*4)
            h=support-(14.173+3.225*cos(t*tau*1.62-.615)+.83*sin(t*tau*.84))
            length=2.974+1.778*cos(t*3*pi)**2
            f.line('bronze',(x,y,h+length),(x,y,support),.061)
            f.cyl('gold',(x,y,h+.5*length),.204,length,6)
            f.cyl('warm' if i%3 else 'white',(x,y,h-.381),.209,.874,6)
        for k in (-1,1):
            f.box('warm',((x1+x0)*.5,8.86+k*4.226,support-.166),
                  (x1-x0+.27,.197,.113))


def _traveller(f,i,rng):
    """Small public figures with independently articulated limbs and luggage."""
    k=rng.uniform(.913,1.076)
    f.k*=k
    coat=('graphite','office','bronze','steel','shadow','cherry','ivory','black')[i%8]
    legs=('slate','black','office')[i%3];skin=('leather','travertine','oak')[i%3]
    def taper(mat,profiles,n=5,smooth=False):
        f.strip(mat,[[(x+a*cos(tau*j/n),d+b*sin(tau*j/n),z)
                      for j in range(n)]for x,d,z,a,b in profiles],True,smooth,True)
    phase=sin(i*2.499+.446)
    reach=phase*(.51 if i%5 else .104)
    for s in (-1,1):
        x=s*.188
        d=s*reach
        knee=.924+.091*d
        taper(legs,[(x,d,.129,.098,.131),(x,d*.48-.108,knee,.124,.129),
                    (x,-.04,1.727,.166,.196)],5)
        f.box('black',(x,d-.071,.095),(.219,.482,.164))
        wrist=1.614 if i%4 or s==1 else 2.113
        stretch=-.624 if wrist>1.9 else -.76*d
        if s==1 and i%4==0:stretch=.309
        taper(coat,[(s*.482,stretch,wrist+.034,.077,.089),
                    (s*.49,-.277*d+.055,2.092,.123,.112),
                    (s*.343,-.067,2.562,.137,.163)],5,True)
        f.box(skin,(s*.482,stretch,wrist-.039),(.137,.14,.189))
    skirt=1.231 if i%7==1 else 1.537
    taper(coat,[(0,-.039,skirt,.399,.322),(0,-.018,1.959,.324,.261),
                (0,-.086,2.523,.456,.279),(0,-.079,2.722,.26,.193)],6,True)
    taper(skin,[(0,-.113,2.68,.106,.123),(0,-.142,2.794,.12,.118),
                (0,-.182,2.935,.172,.184),(0,-.118,3.14,.192,.218)],6,True)
    taper('black' if i%4 else 'bark',[(0,-.088,3.008,.202,.168),
          (0,-.118,3.166,.214,.233),(0,-.107,3.249,.133,.152)],6,True)
    if i%4==0:
        # Compact wheeled case and paired brushed rails meet the right hand.
        f.box(('steel','cherry','oak')[i%3],(.582,.808,.614),(.627,.379,1.065),.045)
        for dx in (-.144,.144):
            f.line('nickel',(.56+dx,.793,1.053),(.497+dx,.338,1.551),.035)
            f.box('black',(.58+dx,.812,.083),(.079,.129,.149))
        f.line('black',(.361,.338,1.551),(.633,.338,1.551),.064)

def _flows(w):
    rng=random.Random(7723077)
    group('Plaza · 10 travellers')
    promenade=Frame(w,w.A((405,1241.988,0)),w.RIGHT)
    for i,(x,d) in enumerate([(362,-247),(365,-247.8),(386,-220),(388,-221.7),
                        (468,-227),(469.4,-225.9),(471,-229.8),(508,-236),
                        (518,-228.4),(519.4,-228.6),(536,-223),(546,-218.7),
                        (547.8,-216.7),(562,-204.8),(589,-200),(591,-196.4),
                        (592,-197.7),(614,-192.2),(633,-178.3),(635.3,-178.8)]):
        angle=(1 if i%7<4 else -1)*1.47+rng.uniform(-.461,.461)
        _traveller(promenade.offset(x-405,d,0,angle),i,rng)
    gate=_bay(w,7)
    for i in range(24):
        bay=(2,4,5)[i%3];row=i//3
        a=((bay+.5)/8-.5)*gate.span
        x=a+rng.uniform(-1.031,1.074)*(1.92 if row>3 else 1)
        d=2.594-row*4.267+rng.uniform(-.652,.638)
        theta=(pi if bay!=5 else 0)+rng.uniform(-.315,.346)
        _traveller(gate.offset(x,d,.109 if row==0 else .019,theta),i+30,rng)
    for i,(j,t,h) in enumerate(((6,.33,0),(6,.41,0),(6,.551,0),(6,.576,0),
                             (8,.423,0),(8,.464,0),(8,.58,0),(8,.623,0),
                             (7,.207,2),(7,.242,2),(7,.59,2),(7,.619,2),
                             (8,.226,2),(8,.272,2),(8,.745,2),(8,.781,2))):
        F=_bay(w,j,h,t)
        _traveller(F.offset(0,4.821+rng.uniform(-.366,.341),.101,rng.uniform(-1.136,1.009)),i+64,rng)


def _wordmark(f):
    """Fabricated PORT 77 lettering. The counters are through-holes."""
    def cut(x,outer,inner=None):
        verts=[];faces=[]
        for d in (-14.092,-13.916):
            verts.extend(f.p(x+u,d,7.943+h) for u,h in outer)
            if inner:verts.extend(f.p(x+u,d,7.943+h) for u,h in inner)
        q=len(outer);stride=q*(2 if inner else 1)
        for i in range(q):
            j=(i+1)%q
            faces.append((i,i+stride,j+stride,j))
            if inner:
                faces.extend([(i,j,j+q,i+q),(i+q+stride,j+q+stride,j+stride,i+stride),
                              (i+q,j+q,j+q+stride,i+q+stride)])
        if not inner:faces+=[tuple(range(q)),tuple(reversed(range(q,2*q)))]
        mesh('white',verts,faces)
    def chamber(x,stem):
        z0=.589 if stem else 0
        outer=[(0,z0),(.972,z0),(1.188,z0+.223),(1.188,1.438),
               (.967,1.651),(0,1.651)]
        inner=[(.252,z0+.209),(.877,z0+.209),(.933,z0+.298),(.933,1.363),
               (.868,1.432),(.252,1.432)]
        cut(x,outer,inner)
        if stem:cut(x,[(0,0),(.254,0),(.254,z0),(0,z0)])
    chamber(-5.188,True);chamber(-3.57,False);chamber(-1.942,True)
    cut(-1.942,[(.987,0),(1.29,0),(.843,.589),(.568,.589)])
    cut(-.236,[(.471,0),(.747,0),(.747,1.409),(1.26,1.409),(1.26,1.651),
               (0,1.651),(0,1.409),(.471,1.409)])
    for x in (2.273,3.957):
        cut(x,[(.126,0),(.448,0),(1.183,1.416),(1.183,1.651),(0,1.651),
               (0,1.41),(.863,1.41)])


# ---------------------- sheltered transfer gates ---------------------------
def _display(f,n):
    """The flight-deck number is a recessed seven-segment fixture."""
    f.box('graphite',(0,0,0),(11.34,.456,2.168),.089)
    f.box('black',(0,-.254,0),(11.148,.087,1.956))
    f.box('gold',(0,-.311,-.97),(11.039,.041,.073))
    seg=[((-.409,.704),(.409,.704)),((.431,.695),(.431,.051)),
         ((.431,-.05),(.431,-.691)),((-.409,-.703),(.409,-.703)),
         ((-.431,-.05),(-.431,-.691)),((-.431,.695),(-.431,.051)),
         ((-.409,0),(.409,0))]
    glyph={1:(1,2),2:(0,1,6,4,3),3:(0,1,6,2,3),6:(0,5,6,4,2,3),9:(0,5,1,6,2,3)}
    for x,digit in zip((-.718,.718),map(int,str(n))):
        for k in glyph[digit]:
            (a,b),(c,d)=seg[k]
            f.line('white',(x+a,-.339,b),(x+c,-.339,d),.098,.135)
    for k in (-1,1):
        f.box('amber',(3.391*k,-.336,0),(2.91,.056,.108))
        for z in (-.346,.346):
            f.line('amber',(4.851*k,-.336,0),(4.393*k,-.336,z),.081,.091)

def _airlock(w,n):
    f=_bay(w,7,n);v=w.val(n)
    group('Gate · %02d sliding glass'%n)
    width=f.span
    p,q=[w.A(vv) for vv in w.hull(v)[7:9]]
    a,b=[w.A(vv) for vv in w.hull(v-7.6)[7:9]]
    def point(t,h,d=0):return p.lerp(q,t).lerp(a.lerp(b,t),h/7.6)+w.K*d*f.d
    def stem(t,lo=.04,hi=7.59,d=-.251,m='titanium',ww=.137):
        beam(m,point(t,lo,d),point(t,hi,d),ww*w.K,ww*1.096*w.K)
    def lintel(A,B,z,depth,mat,hh,dd):
        beam(mat,point(A,z,depth),point(B,z,depth),dd*w.K,hh*w.K)
    def panel(l,r,h0,h1,depth):
        face('glass',[point(l,h0,depth),point(r,h0,depth),point(r,h1,depth),point(l,h1,depth)])
    for j in range(9):
        stem(j/8,0,7.59,-.38,'graphite',.434)
        stem(j/8,.751,7.59,-.615,'gold',.087)
    # Two active doors, each flanked by two fixed sidelights.
    for l,r,windows in ((0,.25,3),(.375,.625,3),(.75,1,3)):
        panel(l,r,.061,7.576,.017)
        lintel(l,r,2.606,-.187,'bronze',.153,.171)
        lintel(l,r,2.869,-.118,'amber',.042,.074)
        for j in range(1,windows):
            stem(l+(r-l)*j/windows)
    for lo,hi in ((.25,.375),(.625,.75)):
        panel(lo,hi,5.863,7.573,0)
        lintel(lo,hi,5.757,-.324,'graphite',.178,.581)
        lintel(lo,hi,5.641,-.632,'warm',.082,.084)
        for start,end in ((lo-.061,lo+.005),(hi-.005,hi+.061)):
            panel(start,end,.951,5.627,-.721)
            for x in (start,end):stem(x,.926,5.618,-.718,'titanium',.148)
            lintel(start,end,1.079,-.737,'nickel',.261,.097)
            lintel(start,end,2.727,-.749,'white',.048,.069)
        # Gate saddle rises over the screen rail, tapering to both floor levels.
        x0=(lo-.5)*width-.195;x1=(hi-.5)*width+.195
        f.strip('nickel',[[(x,d,h) for x in (x0,x1)] for d,h in
                ((-7.681,.056),(-1.905,1.118),(1.537,1.118),(6.421,.132))])
        for xx in (x0,x1):
            f.line('amber',(xx,-7.686,.082),(xx,-1.905,1.139),.085,.049)
    lintel(.001,.999,7.401,-.462,'bronze',.321,.724)
    lintel(.001,.999,7.276,-.823,'warm',.102,.106)
    group('Gate · %02d fan canopy'%n)
    def section_at(t):
        x=(t-.5)*width
        z=8.386+.792*cos(t*tau+pi)
        r=8.781+4.799*sin(t*pi)
        return [(x,.977,z+.919),(x,-r-.208,z+.52),(x,-r-.44,z+.144),
                (x,-r+.081,z-.387),(x,-r+1.549,z-.779),(x,-1.1,z-1.206),(x,1,z-.242)]
    net=[section_at(i/16) for i in range(17)]
    for j,mat in enumerate(('titanium','pearl','aluminium','graphite','ceiling','steel')):
        f.strip(mat,[[p[j],p[j+1]]for p in net])
    for side in (0,-1):f.poly('bronze',net[side])
    for p,q in zip(net,net[1:]):
        a,b=p[3],q[3]
        f.line('warm',(a[0],a[1],a[2]-.087),(b[0],b[1],b[2]-.087),.174,.187)
    for i,p in enumerate(net):
        x,d,h=p[4]
        f.line('gold',(x,d,h-.21),(x,-.833,h-.677),.182,.212)
        if i%2==1:f.line('warm',(x,d+.273,h-.347),(x,-1.584,h-.764),.107,.062)
    for k in (-1,1):
        for j in (1,3,5):
            x=k*width*j/16
            if j==3:continue
            f.cyl('bronze',(x,-7.227,2.956),.241,5.911,8,.183)
            f.cyl('steel',(x,-7.227,.354),.338,.684,8)
            for a in (-1,1):
                xx=x+a*width*.051
                q=section_at(.5+xx/width)
                f.line('nickel',(x,-7.227,5.423),(xx,q[4][1],q[4][2]-.03),.204)
    _display(f.offset(0,-13.274,7.514),n)
    # Short wind screens face the two loading lanes. Both outward ends stay
    # open, and there is always a complete passage between each screen pair.
    group('Gate · %02d wind rails'%n)
    for s in (-1,1):
        for a in (-1,1):
            x=s*width*.1875+a*width*.067
            y=-18.502
            f.line('steel',(x,-2.565,.271),(x,y,.271),.208,.271)
            f.line('gold',(x,-2.565,2.249),(x,y,2.249),.126,.161)
            f.line('amber',(x,-2.565,.126),(x,y,.126),.125,.069)
            for i in range(5):
                z=-2.565+(y+2.565)*i*.25
                f.box('nickel',(x,z,1.121),(.136,.154,2.228))
                if i:
                    t=z-(y+2.565)*.25
                    f.poly('glass',[(x,z+.08,.357),(x,t-.08,.357),(x,t-.08,2.153),(x,z+.08,2.153)])
        f.box('graphite',(s*width*.032,-16.644,1.482),(1.003,1.336,2.941),.076)
        f.box('cyan',(s*width*.032,-17.323,2.104),(.719,.061,.143))
        f.box('nickel',(s*width*.032,-16.657,2.966),(1.102,1.438,.094))
    return f

def _coffer(w,n,upper):
    """Three curved gold reflectors. Jewellery-scale metal leaf follows the
    glazing fold from the gate around to the side of the tower."""
    level=n+upper
    group('Gate · %02d illuminated coves'%n)
    h=w.PITCH-2.2
    for j in (6,7,8,9):
        floor=_bay(w,j,level);roof=_bay(w,j,level+1)
        # The folded wall is tapered. The soffit and columns use the section
        # of the actual floor above, independent of the occupied floor below.
        roof.box('bronze',(0,8.956,-2.498),(roof.span*.995,10.365,.482))
        roof.box('warm',(0,13.974,-2.821),(roof.span*.987,.513,.229))
        floor.box('travertine',(0,8.834,.054),(floor.span*.99,11.477,.092))
        floor.box('amber',(0,14.593,.275),(floor.span*.989,.149,.206))
        count=3 if j==7 else 2
        for u in range(count):
            a=(u+.052)/count-.5;b=(u+.948)/count-.5
            path=[]
            for i in range(9):
                t=i/8;x=(a+(b-a)*t)*roof.span
                z=-3.015-.765*cos(t*tau)
                d=6.842+1.648*sin(pi*t)
                path.append([(x,d-.992,z),(x,d-.789,z-.316),
                            (x,d+.406,z-.372),(x,d+1.736,z+.198)])
            for q,mat in enumerate(('gold','warm','bronze')):
                roof.strip(mat,[[p[q],p[q+1]] for p in path])
            for pos in (a,b):
                z=pos*roof.span
                roof.cyl('nickel',(z,6.804,-3.412),.095,1.803,5)
                roof.cyl('white',(z,6.804,-4.338),.236,.139,8)
        # Recessed fin returns, landmark grid and forked metal ceiling supports.
        for k in (-.337,0,.337):
            foot=floor.p(k*floor.span,12.124,.118)
            shoulder=floor.p(k*floor.span,11.98,h*.637)
            rod('bronze',foot,shoulder,.487*w.K,8,.287*w.K)
            for s in (-1,1):
                head=roof.p(k*roof.span+s*min(.127*roof.span,5.66),9.177,-2.561)
                beam('titanium',shoulder,head,.319*w.K,.314*w.K)
        for k in range(6):
            x=roof.span*((k+.5)/6-.5)
            roof.cyl('gold',(x,10.962,-2.908),.35,.319,7)
            roof.cyl('white',(x,10.962,-3.109),.257,.139,7)


def _seats(f,m='graphite'):
    # Four cantilevered shells sharing a single rail. Cushions rake away
    # from the apron and the upper rim has a separate warm metal finish.
    f.box('steel',(0,.276,.676),(6.341,.274,.179))
    for x in (-2.193,2.193):
        f.box('titanium',(x,.191,.362),(.117,.46,.691))
        f.box('bronze',(x,.087,.075),(.395,1.101,.149))
    for x in (-2.325,-.775,.775,2.325):
        f.strip(m,[[ (x+s*.674,d,h) for d,h in
                 ((-.641,.748),(-.632,.901),(.348,.973),(.573,2.302),
                  (.722,2.337),(.546,.799),(.389,.671),(-.523,.606))]
                 for s in (-1,1)],True,False,True)
        f.line('gold',(x-.658,.548,2.284),(x+.658,.548,2.284),.118,.081)
        f.line('nickel',(x-.713,-.404,1.296),(x-.713,.516,1.296),.092,.083)
        f.line('nickel',(x-.713,.015,.687),(x-.713,.015,1.288),.077)

def _skyroom(w,n,add):
    f=_airlock(w,n)
    rng=random.Random(n*1997)
    for upper in (0,1):
        _coffer(w,n,upper)
        group('Gate · %02d waiting room'%n)
        for j,t in ((6,.312),(6,.621),(8,.314),(8,.663),(9,.452)):
            F=_bay(w,j,n+upper,t).offset(0,7.544,.115)
            _seats(F,'bronze' if (upper+j)%2 else 'graphite')
        if upper:
            for t in (.221,.779):
                _seats(_bay(w,7,n+upper,t).offset(0,8.429,.117),'leather')
            # A departures board over the upper-level observation windows.
            F=_bay(w,7,n+1)
            _display(F.offset(0,7.61,6.891),n)
            for x in (-4.353,4.353):
                F.line('bronze',(x,7.61,7.873),(x,7.61,15.416),.118)
        for j in (6,8):
            F=_bay(w,j,n+upper)
            # The small wall lights are on stalks above the paired seats.
            for x in (-.37,.34):
                F.line('bronze',(x*F.span,8.484,.109),(x*F.span,8.484,4.612),.117)
                F.cyl('gold',(x*F.span,8.484,4.559),.771,.535,9,.261)
                F.cyl('warm',(x*F.span,8.484,4.273),.681,.104,9)
    # Young trees on the lower apron. The basin base is 0.0205u above
    # its local origin. The upper room's travertine finish is at +0.100u.
    group('Gate · %02d boarding garden'%n)
    for i,(x,d,h) in enumerate(((-.394*f.span,-17.411,7.849),(.414*f.span,-18.192,8.981))):
        F=f.offset(x,d,-.0205)
        _basin(F,2.492)
        _tree(F.offset(0,0,1.133),h,4.091,3.458,8214+17*n+i)
    F=_bay(w,7,n+1).offset(0,7.116,.0795)
    _basin(F,2.119)
    _tree(F.offset(0,0,1.124),8.261,3.764,3.082,583114+n)

    # Both doors feed the same diagonal departure court, with the glass
    # wind screens ending well before the two aircraft service envelopes.
    K=w.K;Z=w.UP;v=w.val(n)
    A,B,C=[w.A((u,v,d)) for u,d in w.boardwalk(n)]
    craft=[w.A((u,v,d)) for u,d in w.berths(n)]
    def route(t):
        out=((B-A)*(1-t)+(C-B)*t).normalized()
        return (A*(1-t)**2+B*(2*t*(1-t))+C*t*t,Z.cross(out).normalized())
    def station(t,x=0,h=0):
        p,r=route(t)
        return p+K*(x*r+h*Z)
    def step(p,q):
        beam('gold',p,q,.220*K,.036*K)
    def light(p,q):
        beam('warm',p+Z*(.015*K),q+Z*(.015*K),.318*K,.049*K)
    def distance(p):
        return min((p-q).length for q in craft)/K
    length=((B-A).length+(C-B).length)/K
    segments=max(16,ceil(length/7.1))
    stop=1.-9./length
    group('Gate · %02d guideway'%n)
    for side in (-1,1):
        lane=side*3.21
        # A cubic fillet is tangent to the door and to the sweep at A.
        a=f.p(side*.1875*f.span,-18.502,.017)
        b=a-f.d*(6.3*K)
        d=station(0,lane,.017);c=d-(B-A).normalized()*(6.2*K)
        path=[a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3 for t in w.seg(0,1,10)]
        path.extend(station(t,lane,.017) for t in w.seg(0,stop,segments)[1:])
        for j,(p,q) in enumerate(zip(path,path[1:])):
            assert min(distance(p),distance(q))>48, 'Departure guide enters aircraft zone'
            step(p,q)
            if j%3==1:light(p,p.lerp(q,.258))
        # A short horizontal stop line and two inset chevrons in each lane.
        for t in (.19,.49):
            a=station(t,lane,.041);b=station(t+.012*side,lane,.041)
            for k in (-1,1):
                beam('white',a+route(t)[1]*(k*.784*K),b,.133*K,.031*K)
        step(station(stop,lane-1.48,.017),station(stop,lane+1.48,.017))
        # Individual glazing lights between anchored posts follow the curve.
        # Leave a clear opening at the entrance, both ends and the garden.
        x=side*6.61
        for i in range(segments+1):
            t=.055+.676*i/segments
            p=station(t,x);s=1.83+.786*sin(i*pi/segments)
            rod('nickel',p,p+Z*(s*K),.089*K,6)
            cyl('bronze',p+Z*(.111*K),.195*K,.222*K,8)
            if i:
                face('glass',[a+Z*(.313*K),p+Z*(.313*K),p+Z*((s-.069)*K),a+Z*((h-.069)*K)])
                beam('steel',a+Z*(.202*K),p+Z*(.202*K),.194*K,.219*K)
                beam('gold',a+Z*(h*K),p+Z*(s*K),.161*K,.142*K)
                if i%2:light(a+Z*(.311*K),p+Z*(.311*K))
            a=p;h=s
    group('Gate · %02d passengers'%n)
    for j in range(8):
        side=1 if j%2 else -1
        x=(.1875*f.span+rng.uniform(-.85,1.154))*side
        d=-9.033-j//2*2.978+rng.uniform(-.38,.35)
        theta=(pi if side<0 else 0)+rng.uniform(-.184,.245)
        _traveller(f.offset(x,d,-.013,theta),j+n,rng)
    # Leave the final holding area empty. The first group faces the planes,
    # the second walks back toward the opposite sliding door.
    for j,(t,x) in enumerate(((.053,2.13),(.065,4.34),(.119,-3.72),(.163,-2.08),
                              (.251,2.20),(.277,4.21),(.366,-2.14),(.415,-4.31))):
        p=station(t,x,-.013);axis=route(t)[1]
        assert distance(p)>65, 'Passengers outside the protected queue'
        _traveller(Frame(w,p,axis if x>0 else -axis),j+143+n,rng)

    for j,(k,t,u) in enumerate(((6,.228,0),(6,.513,0),(8,.341,0),(8,.408,0),
                               (6,.443,1),(7,.273,1),(7,.348,1),(7,.58,1),
                               (7,.663,1),(8,.437,1),(8,.593,1),(9,.541,1))):
        F=_bay(w,k,n+u,t).offset(0,4.281+rng.uniform(-.211,.516),.087,rng.uniform(-1.01,1.413))
        _traveller(F,n+j+61,rng)


def build(w):
    _gate(w)
    _garden(w)
    _promenade(w)
    _flows(w)
    for n,delta in ((13,90),(19,45),(26,0)):
        _skyroom(w,n,delta)
