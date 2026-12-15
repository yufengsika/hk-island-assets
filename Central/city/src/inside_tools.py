"""Shared measured interior geometry. Author in aligned local metres, save ordinary HK1980 local vertices and navigation."""
from meshkit import *
from shapely.geometry import box, Polygon, LineString, Point
from shapely import affinity as AF
from shapely.ops import transform
import hashlib
table([
('IN_limestone','c6bca9',.31,.065,0,1,'stone',.18),('IN_cream','d7cfbd',.46,.021,0,1,'stone'),
('IN_paving','c4beb1',.29,.112,0,1,'tiles',.27),('IN_grain','4a4d49',.56,.014,0,1,'stone'),
('IN_felt','4d6369',.821,.012),('IN_sand','b8aa95',.93,.013),('IN_brick','974338',.851,.012),
('IN_seagrass','758788',.87,.021),('IN_shade','262f31',.415,.09),('IN_suede','9b6248',.63,.037),
('IN_lacquer','202e2c',.197,.246,0,1,'',.65),('IN_pearl','eee8dd',.307,.11),
('IN_bronze','947349',.258,.73),('IN_brass','c09660',.246,.72),('IN_champagne','bcaf95',.252,.69),
('IN_frame','42413b',.286,.674),('IN_aluminium','b2bbbc',.315,.675),('IN_walnut','6a4332',.43,.04,0,1,'wood'),
('IN_oak','ab8055',.43,.05,0,1,'wood'),('IN_shadow','101d23',.277,.12),('IN_table','d9d3c6',.36,.08),
('IN_glass','7da9ac',.081,.135,0,.194,'glass',.48),('IN_crystal','afccce',.084,.115,0,.125,'glass',.42),
('IN_mullion','929e9d',.276,.58),('IN_edge','335958',.147,.42),('IN_sill','b8baae',.328,.412,0,1,'stone'),
('IN_strip','ffdfab',.334,.055,2.67),('IN_day','f2f5f2',.332,.088,1.23),
('IN_indicator','95dbd3',.328,.069,.84),('IN_desktop','315966',.196,.22,.11,1,'',.41),
('IN_paper','ede7da',.72,.021),('IN_tray','686b62',.37,.34),('IN_leaf','36532e',.619,.021,0,1,'leaf'),
('IN_leaflit','63773f',.65,.01,0,1,'leaf'),('IN_bark','69513e',.78,.015,0,1,'bark')
])
def local_poly(g,origin=(0.,0.),a=0.):
    return AF.translate(AF.rotate(g,a,origin=(0,0),use_radians=True),*origin[:2])
def path_block(a,b,r):return LineString((a,b)).buffer(r,cap_style='flat')
def obj(name,pack,group,frame=mxy,a=angle,z=0.,**attrs):
    return pack.mesh(name,group,frame(0.,0.,z),a,**attrs)
def xyz(p):return [round(float(k),4) for k in p]
def plan(g,frame=mxy):
    def pts(r):
        return [xyz(frame(x,y,0.)[:2]) for x,y in r.coords[:-1]]
    return [[pts(p.exterior),*[pts(h) for h in p.interiors]] for p in parts(g)]
def schema():
    return dict(floors=[],slopes=[],lifts=[],entries=[],paths=[],doors=[],seats=[],actions=[])
class Floor:
    def __init__(self,o,id,label,level,z,g,frame=mxy,rot=angle):
        self.g=g;self.o=o;self.z=z;self.frame=frame;self.rot=rot
        self.data=dict(id=id,label=label,level=level,z=round(z,4),areas=plan(g,frame),blocks=[])
        self.id=id;self.blocks=[];o['floors'].append(self.data)
    def point(self,x,y,h=0.):return xyz(self.frame(x,y,self.z+h))
    def block(self,g):
        if not g.is_empty:self.blocks.append(g)
    def rect(self,x,y,w,d,a=0.):
        self.block(local_poly(box(-w*.5,-d*.5,w*.5,d*.5),(x,y),a))
    def post(self,x,y,r):self.block(Point(x,y).buffer(r,quad_segs=3))
    def path(self,*pts):self.o['paths'].append([self.point(*p) for p in pts])
    def entry(self,x,y):self.o['entries'].append(self.point(x,y))
    def action(self,x,y,label,kind='info',**kw):
        self.o['actions'].append(dict(at=self.point(x,y),id=self.id,label=label,kind=kind,**kw))
    def seat(self,x,y,yaw,h=.463,**kw):
        self.o['seats'].append(dict(id=self.id,at=self.point(x,y,h),yaw=round(self.rot+yaw,7),**kw))
    def stop(self,x,y,yaw):
        return dict(id=self.id,level=self.data['level'],at=self.point(x,y),facing=xyz([-sin(yaw+self.rot),cos(yaw+self.rot)]))
    def finish(self):
        solids=S.union_all(self.blocks,grid_size=.001)
        self.data['blocks']=plan(solids.simplify(.003),self.frame)
        area=self.g.difference(solids).area
        self.data['floor_m2']=round(self.g.area,2);self.data['clear_m2']=round(area,2)
        print('OCCUPIED',self.id,self.data['floor_m2'],'m2 | clear',round(area,2),'blocks',len(self.data['blocks']),flush=True)
def ribbon(m,q,z,h,k,closed=False):
    chain=list(q)
    if closed:chain.append(chain[0])
    for a,b in zip(chain,chain[1:]):
        if math.dist(a,b)>.004:m.quad((*a,z),(*b,z),(*b,z+h),(*a,z+h),k)
def metal_edge(m,g,z,w,h,k,skip=None):
    for p in parts(g):
        for ring in (p.exterior,*p.interiors):
            pts=list(ring.coords)
            for a,b in zip(pts,pts[1:]):
                if math.dist(a,b)<.01 or skip and skip(a,b):continue
                m.bar((*a,z),(*b,z),w,h,k)
def line(m,a,b,z,w,h,k):m.bar((*a,z),(*b,z),w,h,k)
def pillar(m,fl,x,y,h,r=.34,mat='IN_limestone'):
    m.pipe((x,y,0),(x,y,h),r,mat,20)
    for z,t,s,k in [(0,.086,.035,'IN_frame'),(.088,.018,.032,'IN_bronze'),(h-.19,.092,.047,'IN_aluminium'),(h-.096,.027,.054,'IN_strip')]:
        m.pipe((x,y,z),(x,y,z+t),r+s,k,20)
    fl.post(x,y,r+.052)
def pot(m,fl,x,y,r=.39,h=1.67,tall=False):
    rng=random.Random(round(731*x+331*y))
    z=min(.91,.44+.288*r)
    m.pipe((x,y,.012),(x,y,z),r*.77,'IN_grain',16,r)
    m.pipe((x,y,z-.046),(x,y,z),r+.007,'IN_brass',16)
    m.pipe((x,y,z),(x,y,z+.009),r*.912,'Earth',16)
    n=11 if tall else 5
    for i in range(n):
        phi=i*2.39996;ht=z+(h-z)*(.611+.389*rng.random())
        reach=r*(.41+rng.random()*(1.35 if tall else .68))
        a=x+reach*cos(phi);b=y+reach*sin(phi)
        start=(x+r*.284*sin(phi),y+r*.262*cos(phi),z)
        m.pipe(start,(a,b,ht),.063 if tall else .017,'IN_bark',6,.012 if tall else .006,False)
        for j in range(10 if tall else 6):
            ang=phi+2.4*j;d=reach*(.34+.069*j);u=x+d*cos(phi);v=y+d*sin(phi);t=ht-.057*j
            q=(.27+rng.random()*.32)*(1.66 if tall else .775)
            tip=u+q*cos(ang),v+q*sin(ang),t+.133+rng.random()*.18
            ridge=mul(add((u,v,t),tip),.5);kx,ky=-q*.23*sin(ang),q*.23*cos(ang)
            a1=(ridge[0]+kx,ridge[1]+ky,ridge[2]+.047);a2=(ridge[0]-kx,ridge[1]-ky,ridge[2]+.019)
            mid=(ridge[0],ridge[1],ridge[2]+.112)
            m.add([(u,v,t),a1,a2,mid,tip],[(0,3,1),(0,2,3),(1,3,4),(3,2,4)],'IN_leaflit' if j%4==0 else 'IN_leaf')
    fl.post(x,y,r)
def pane(m,fl,a,b,top,k='IN_glass',trim='IN_frame',pitch=1.33,opaque=False):
    w=math.dist(a,b);n=max(1,round(w/pitch));dx=(b[0]-a[0])/n;dy=(b[1]-a[1])/n
    for j in range(n):
        A=(a[0]+j*dx,a[1]+j*dy);B=(A[0]+dx,A[1]+dy)
        m.quad((*A,.081),(*B,.081),(*B,top-.071),(*A,top-.071),k)
        if not opaque:
            for h in (1.029,1.075):line(m,A,B,h,.018,.016,'IN_sill')
        m.box((*A,top/2),(.046,.046,top),trim)
    m.box((*b,top/2),(.046,.046,top),trim)
    line(m,a,b,.047,.095,.094,trim);line(m,a,b,top-.039,.086,.082,trim)
    if fl:fl.block(path_block(a,b,.052))

def chair(m,fl,x,y,a=0.,task=True,cloth='IN_suede',computer=False):
    c=cos(a);s=sin(a)
    def p(u,v,z):return (x+c*u-s*v,y+s*u+c*v,z)
    if task:
        for j in range(5):
            ang=tau*j/5.;u=.298*cos(ang);v=.298*sin(ang)
            m.bar(p(0,0,.123),p(u,v,.074),.042,.039,'IN_frame')
            m.pipe(p(u-.026,v,.047),p(u+.026,v,.047),.041,'IN_shadow',6)
        m.pipe(p(0,0,.104),p(0,0,.415),.041,'IN_aluminium',8)
        m.box(p(0,-.23,.598),(.084,.048,.42),'IN_frame',a,-.01,.152)
    else:
        for i in (-1,1):
            for j in (-1,1):m.bar(p(.236*i,.226*j,.012),p(.19*i,.19*j,.44),.033,.037,'IN_walnut')
    m.box(p(0,0,.423),(.49,.472,.052),'IN_frame' if task else 'IN_oak',a)
    m.box(p(0,.007,.46),(.488,.471,.063),cloth,a)
    # Curved back with a separate upholstered face.
    h=1.064 if task else .865
    for j in range(5):
        phi=-.786+j*.3144;phi2=phi+.3144
        def edge(b,z):
            return p(.3645*sin(b),.113-.368*cos(b)-(z-.45)*.123,z)
        A=edge(phi,.527);B=edge(phi2,.527);C=edge(phi2,h);D=edge(phi,h)
        m.quad(A,B,C,D,cloth)
        m.bar(D,C,.027,.026,'IN_frame' if task else 'IN_walnut')
    if task:
        for i in (-1,1):
            m.box(p(i*.271,-.027,.561),(.031,.047,.237),'IN_frame',a)
            m.box(p(i*.27,-.025,.685),(.058,.272,.033),'IN_shadow',a)
    fl.rect(x,y,.52,.51,a)
    fl.seat(x,y,a,.49,computer=computer)

def screen(m,x,y,a,dark=False):
    c=cos(a);s=sin(a)
    def p(u,v,z):return (x+c*u-s*v,y+s*u+c*v,z)
    m.box(p(0,.1,.769),(.251,.213,.024),'IN_aluminium',a)
    m.pipe(p(0,.161,.773),p(0,.161,1.135),.029,'IN_frame',8)
    m.box(p(0,.108,1.159),(.64,.057,.377),'IN_shadow',a,0,.085)
    m.box(p(0,.078,1.159),(.618,.007,.348),'IN_lacquer' if dark else 'IN_desktop',a,0,.085)
    m.box(p(-.067,-.194,.767),(.415,.151,.017),'IN_frame',a)
    m.box(p(.23,-.192,.777),(.061,.105,.031),'IN_aluminium',a)
    if not dark:m.box(p(-.274,.064,.958),(.024,.008,.004),'IN_indicator',a)
def pod(m,fl,x,y,n=3,a=0):
    c=cos(a);s=sin(a);width=1.54*n
    def p(u,v,z):return (x+c*u-s*v,y+s*u+c*v,z)
    for i in range(n+1):
        b=-width/2+i*1.54
        for j in [-1,1]:m.box(p(b,j*.529,.365),(.046,.062,.73),'IN_frame',a)
        m.box(p(b,0,.659),(.056,1.367,.083),'IN_frame',a)
    m.box(p(0,0,1.024),(width-.09,.028,.534),'IN_seagrass',a)
    m.box(p(0,0,.55),(width,.205,.071),'IN_aluminium',a)
    fl.rect(x,y,width,1.393,a)
    for i in range(n):
        b=-width/2+(i+.5)*1.54
        for j in (-1,1):
            m.box(p(b,j*.354,.735),(1.528,.701,.041),'IN_table' if i%3 else 'IN_oak',a)
            m.box(p(b+j*.56,j*.411,.338),(.35,.458,.677),'IN_cream',a)
            for h in (.264,.479):m.box(p(b+j*.56,j*.641,h),(.342,.011,.011),'IN_frame',a)
            t=a+(pi if j==1 else 0.)
            screen(m,*p(b,j*.372,0)[:2],t,((i+j+int(x))%5==0))
            if (i+int(y))%2:
                m.box(p(b-j*.534,j*.529,.771),(.235,.292,.026),'IN_paper',a+.1)
                m.pipe(p(b+j*.447,j*.372,.758),p(b+j*.447,j*.372,.875),.04,'IN_brick',10)
            chair(m,fl,*p(b,j*1.234,0)[:2],t,True,'IN_felt',True)
    m.box(p(0,0,.012),(width+.94,3.341,.024),'IN_seagrass',a)
    m.box(p(0,0,3.161),(width-.28,.118,.073),'IN_frame',a)
    m.box(p(0,0,3.124),(width-.298,.087,.008),'IN_day',a)
    for k in [-1,1]:m.pipe(p(k*width*.375,0,3.17),p(k*width*.375,0,3.51),.009,'IN_frame',6)

def conference(m,fl,x,y,bays=3):
    length=bays*1.156
    m.box((x,y,.729),(length,1.341,.069),'IN_walnut')
    m.box((x,y,.764),(length-.086,1.259,.009),'IN_oak')
    fl.rect(x,y,length,1.34)
    for j in [-1,1]:
        m.box((x+j*length*.315,y,.352),(.095,1.02,.7),'IN_frame')
        for i in range(bays):
            u=x-length/2+(i+.5)*length/bays
            chair(m,fl,u,y+j*1.19,0 if j<0 else pi,False)
            if (i+j)%2:m.box((u,y+j*.34,.779),(.292,.209,.019),'IN_paper',.079*i)
    m.box((x,y,3.034),(length-.39,.139,.101),'IN_bronze')
    m.box((x,y,2.98),(length-.41,.096,.009),'IN_strip')
    for j in (-1,1):m.pipe((x+j*length*.31,y,3.058),(x+j*length*.31,y,3.47),.01,'IN_bronze',6)
def bank(m,fl,x,y,yaw=0.,n=3):
    c=cos(yaw);s=sin(yaw);w=n*.69
    def p(u,v,z):return (x+c*u-s*v,y+s*u+c*v,z)
    m.box(p(0,0,.203),(w,.72,.301),'IN_walnut',yaw)
    m.box(p(0,-.318,.514),(w,.121,.714),'IN_suede',yaw)
    for i in range(n):
        u=(i+.5)*.69-w*.5
        m.box(p(u,.051,.407),(.677,.61,.112),'IN_suede',yaw)
        m.box(p(u,-.207,.666),(.672,.118,.376),'IN_suede',yaw,0,.09)
        fl.seat(*p(u,.047,0)[:2],yaw)
    fl.rect(x,y,w,.732,yaw)
def entrance(m,fl,x,y,yaw,name,span=3.48):
    # Sliding leaves each get their own mechanical centre. Local +Y points into the building.
    c=cos(yaw);s=sin(yaw);frame=fl.frame
    def p(u,v,z):return (x+c*u-s*v,y+s*u+c*v,z)
    d=dict(id=name,at=fl.point(x,y),panels=[],width=span)
    for sign,t in [(-1,'L'),(1,'R')]:
        u=sign*span/4; pivot=frame(*p(u,0.,fl.z));key=name+'_'+t
        a=m.scene.mesh(name+' · sliding '+t,m.group,pivot,fl.rot+yaw,pivot=pivot,rig=key)
        a.box((0,0,1.508),(span/2-.024,.032,2.978),'IN_crystal')
        for h in [.076,.992,1.037,2.949]:
            a.box((0,0,h),(span/2,.067,.121 if h<.1 or h>2 else .019),'IN_bronze' if h>.9 else 'IN_frame')
        for j in (-1,1):a.box((j*(span*.25-.017),0,1.501),(.031,.054,2.978),'IN_aluminium')
        a.done()
        a=fl.rot+yaw
        d['panels'].append(dict(rig=key,delta=xyz([sign*(span/2+.04)*cos(a),sign*(span/2+.04)*sin(a),0.])))
        m.box(p(sign*(span/2+.052),-.021,1.572),(.098,.247,3.144),'IN_frame',yaw)
    m.box(p(0,.018,3.13),(span*2.07,.302,.244),'IN_champagne',yaw)
    m.box(p(0,-.139,3.161),(.27,.127,.062),'IN_shadow',yaw)
    m.box(p(0,-.199,3.16),(.039,.014,.015),'IN_indicator',yaw)
    for i in (-1,1):m.box(p(0,.073*i,.008),(span,.022,.016),'IN_frame',yaw)
    fl.o['doors'].append(d)
