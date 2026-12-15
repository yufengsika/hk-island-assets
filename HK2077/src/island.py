"""港島 · HK2077 v2.0. Model in metres, Z up. Independent of viewer and host.
All shapes are geometry. Cables and clamps share a single parabola; cabin frames
are vertical relative to gravity, while their carriages follow the local grade.
"""
from math import cos, sin, atan2, hypot, pi, ceil

class Site:
    def __init__(self,s,x,y,z=0,a=0):
        self.s=s
        self.x,self.y,self.z,self.a=x,y,z,a
        self.c,self.t=cos(a),sin(a)

    def p(self,x,y,z):
        return (self.x+x*self.c-y*self.t,self.y+x*self.t+y*self.c,self.z+z)

    def sub(self,x,y,z=0,a=0):
        return Site(self.s,*self.p(x,y,z),self.a+a)

    def box(self,x,y,z,w,d,h,m,a=0):
        self.s.box(self.p(x,y,z),(w,d,h),m,yaw=self.a+a)

    def beam(self,p,q,w,d,m):
        self.s.beam(self.p(*p),self.p(*q),w,d,m)

    def rod(self,p,q,r,m,n=8):
        self.s.rod(self.p(*p),self.p(*q),r,m,n=n)

    def slab(self,poly,b,t,m):
        self.s.slab([self.p(u,v,0)[:2] for u,v in poly],self.z+b,self.z+t,m)

    def loft(self,levels,m):
        self.s.loft([[self.p(x,y,z) for x,y in pp] for z,pp in levels],m)

    def pane(self,points,m):
        self.s.face([self.p(*p) for p in points],m)

    def cam(self,label,eye,target,lens):
        self.s.camera(label,self.p(*eye),self.p(*target),lens=lens)

    def group(self,label):
        self.s.group('HK.'+label)

def palette(s):
    for name,c,metal,rough in [
        ('hk_satin','#a9afb0',.76,.31),('hk_jade','#297572',.52,.43),
        ('hk_gunmetal','#313f49',.77,.33),('hk_seal','#161f27',.3,.44),
        ('hk_roof','#627383',.71,.35),('hk_maroon','#852134',.53,.27),
        ('hk_lacquer','#b12631',.48,.3),('hk_chrome','#c8bda8',.83,.24),
        ('hk_stone','#7c7d77',.16,.28),('hk_service','#e5a443',.49,.41),
        ('hk_ice','#73949c',.39,.25),('hk_petrol','#285567',.46,.26),
        ('hk_lippo','#20536c',.53,.24),('hk_lipposhadow','#193b51',.43,.28),
        ('hk_band','#63777f',.75,.39),('hk_apron','#474d53',.31,.25),
        ('hk_saffron','#a75a37',.34,.49),('hk_ivory','#e2d9be',.2,.46),
        ('hk_copper','#9b6e52',.57,.41),('hk_panel','#344554',.47,.42),
        ('hk_rain','#91a1a5',.55,.22),
    ]:
        s.mat(name,c,metal=metal,rough=rough)
    for name,c,a in [('hk_smoke','#396274',.39),('hk_vitrine','#7fb3b7',.22),('hk_drip','#b2d2da',.42)]:
        s.mat(name,c,metal=.17,rough=.15,alpha=a)
    for name,c,e in [('hk_redlit','#fe3439',2.6),('hk_office','#e2bf94',.51),
                     ('hk_dim','#9f9285',.19),('hk_guidance','#b6ffe7',1.42)]:
        s.mat(name,c,rough=.35,emit=e)
    for name,c,m,r in [
        ('hk_slate','#495966',.24,.43),('hk_grain','#a4795e',.08,.44),
        ('hk_linen','#c9c2b1',.13,.47),('hk_breeze','#2c676b',.06,.58),
        ('hk_wine','#85333e',.08,.54),('hk_fabric','#789398',.04,.68),
        ('hk_lining','#abb8ba',.21,.41),('hk_bumper','#273037',.11,.58),
        ('hk_bearing','#596775',.69,.34),('hk_milled','#a5b4bc',.79,.24),
        ('hk_paving','#908d84',.18,.35),('hk_cream','#d7ccbb',.06,.53),
        ('hk_leaf','#38735c',.02,.63),('hk_leaf2','#65906a',.02,.71),
        ('hk_ruby','#9b2331',.4,.24),('hk_sea','#245769',.58,.27)]:
        s.mat(name,c,metal=m,rough=r)
    s.mat('hk_cabin_pane','#abc9ce',metal=.131,rough=.116,alpha=.197)
    for name,c,e in [('hk_diffuser','#ffe6c8',2.27),('hk_route','#e4f4ee',1.48),
                     ('hk_menu','#dec3a0',.84),('hk_banner','#698f95',.67)]:
        s.mat(name,c,rough=.43,emit=e)

def cut(w,d,c,x=0,y=0):
    """CCW closed octagonal floor section. w,d are full dimensions."""
    a,b=w/2,d/2
    return [(x+i,y+j) for i,j in [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),
                                 (a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]]

def edge(g,p,q,z,w,h,m):
    x,y=p
    u,v=q
    g.box((x+u)/2,(y+v)/2,z,hypot(x-u,y-v),w,h,m,atan2(v-y,u-x))

def rim(g,poly,z,w,h,m):
    for i,p in enumerate(poly):
        edge(g,p,poly[(i+1)%len(poly)],z,w,h,m)

def railing(g,p,q,h=1.15,detail=0,c='hk_service'):
    x,y,z=p
    u,v,t=q
    n=max(1,ceil(hypot(x-u,y-v)/(1.88 if detail else 3.5)))
    for i in range(n+1):
        a=i/n
        b=(x+a*(u-x),y+a*(v-y),z+a*(t-z))
        g.box(b[0],b[1],b[2]+h*.5,.056,.056,h,'hk_gunmetal')
    for k in ([.15,.54,1] if detail else [.44,1]):
        g.beam((x,y,z+h*k),(u,v,t+h*k),.055,.055,c)
    if detail:
        g.pane([(x,y,z+.11),(u,v,t+.11),(u,v,t+h-.05),(x,y,z+h-.05)],'hk_vitrine')

def digits(g,x,y,z,text,h,mat,side=-1):
    """Geometric stencilled floor/vehicle numbers on a local XZ facade."""
    bars=((0,.49,.5,.109),(.235,.247,.115,.493),(.235,-.247,.115,.493),
          (0,-.49,.5,.109),(-.235,-.247,.115,.493),(-.235,.247,.115,.493),(0,0,.5,.11))
    glyph={'0':'012345','1':'12','2':'01643','3':'01623','4':'5162',
           '5':'05623','6':'056234','7':'012','8':'0123456','9':'051623'}
    for i,ch in enumerate(text):
        a=x-side*(i-(len(text)-1)/2)*h*.7
        for k in glyph[ch]:
            u,v,w,d=bars[int(k)]
            g.box(a-side*u*h,y,z+v*h,w*h,max(.017,h*.019),d*h,mat)

def arrow(g,x,y,z,h,sgn=1):
    g.box(x,y,z,.105*h,.032,h*.84,'hk_guidance')
    for k in (-1,1):
        g.beam((x+k*h*.345,y,z+sgn*h*.12),(x,y,z+sgn*h*.455),.1*h,.04,'hk_guidance')

def fins(g,x,y,z,n,w,dy):
    for j in range(n):
        g.box(x,y+dy*(j-(n-1)/2),z,w,dy*.42,.083,'hk_gunmetal')

def office(g,z0,z1,w,d,chamfer,roof=False,style='hk_petrol',rib=3.6):
    """Facade floors with continuous re-entrant corners and vertical mullions."""
    if z1-z0<1:
        return
    floorcount=max(1,round((z1-z0)/4.22))
    pitch=(z1-z0)/floorcount
    outline=cut(w,d,chamfer)
    g.slab(outline,z0,z1,style)
    for i in range(floorcount):
        z=z0+i*pitch
        if i%8==0:
            g.slab(cut(w+.81,d+.81,chamfer+.19),z,z+.94,'hk_gunmetal')
            g.slab(cut(w+.92,d+.92,chamfer+.24),z+.86,z+.99,'hk_satin')
        else:
            g.slab(cut(w+.25,d+.25,chamfer+.07),z,z+.38,'hk_band')
        for k in range(4):
            n=g.sub(0,0,0,pi/2*k)
            a,b=(w/2,d/2) if k%2==0 else (d/2,w/2)
            bays=max(2,int((a-chamfer)*2/rib))
            unit=(a-chamfer)*2/bays
            # Clusters on one office tenancy, alternating dimmer floors.
            p=(i*7+k*5)%bays
            count=min(bays-p,1+(i*3+k*7)%4)
            if (i+k*3)%4==0:
                continue
            m=['hk_office','hk_ice','hk_dim','hk_lipposhadow','hk_band'][(i*11+k*4)%5]
            n.box(-a+chamfer+(p+count*.5)*unit,-b-.026,z+pitch*.57,unit*count-.2,.067,pitch*.54,m)
    for k in range(4):
        n=g.sub(0,0,0,pi/2*k)
        a,b=(w/2,d/2) if k%2==0 else (d/2,w/2)
        bays=max(2,int((a-chamfer)*2/rib))
        for i in range(bays+1):
            x=(a-chamfer)*(2*i/bays-1)
            n.box(x,-b-.128,(z0+z1)/2,.16 if i%3 else .38,.36,z1-z0,'hk_roof')
        n.box(a-chamfer*.5,-b+chamfer*.5,(z0+z1)/2,.51,.51,z1-z0,'hk_chrome')
    if roof:
        rim(g,outline,z1+.79,.35,1.58,'hk_band')
        g.slab(cut(.58*w,.5*d,2.2),z1,z1+5.8,'hk_panel')
        g.slab(cut(.6*w,.52*d,2.3),z1+5.8,z1+6.13,'hk_band')
        for i in (-1,0,1):
            g.box(i*w*.15,0,z1+6.94,w*.13,d*.25,1.64,'hk_roof')
            for j in (-1,1):
                g.rod((i*w*.15,j*d*.064,z1+7.75),(i*w*.15,j*d*.064,z1+7.96),w*.045,'hk_seal',12)
        for i in (-1,1):
            g.rod((w*.37*i,0,z1),(w*.37*i,0,z1+8+i*2),.175,'hk_satin')
            g.box(w*.37*i,0,z1+8.25+i*2,.4,.4,.53,'hk_redlit')

def _pod_finish(g,p,slant):
    """Thin glazing, individual door leaves, roof seals and upholstered seats."""
    for i,(x,y) in enumerate(p):
        if i in (0,4):
            continue
        u,v=p[(i+1)%len(p)]
        g.pane([(x,y,.143),(u,v,.143),(u,v,2.649),(x,y,2.649)],'hk_cabin_pane')
    g.slab(cut(4.036,2.414,.347),.119,.152,'hk_slate')
    g.slab(cut(4.151,2.527,.354),2.47,2.536,'hk_lining')
    for k in (-1,1):
        g.box(0,k*.924,2.456,3.528,.105,.041,'hk_diffuser')
        g.rod((-1.318,k*.682,2.268),(1.318,k*.682,2.268),.028,'hk_milled')
        for x in (-1.244,1.244):
            g.rod((x,k*.682,2.262),(x,k*.682,2.511),.037,'hk_milled')
        for x in (-.556,.556):
            g.rod((x,k*.682,2.268),(x,k*.682,2.072),.021,'hk_bumper',6)
            g.rod((x-.083,k*.682,2.069),(x+.083,k*.682,2.069),.024,'hk_satin')
        # Split cushioned transverse bench and end-wall crash rail.
        g.box(k*1.742,0,.719,.516,1.802,.149,'hk_breeze')
        for v in (-.449,.449):
            g.slab(cut(.618,.851,.073,k*1.666,v),.777,.869,'hk_fabric')
            g.slab(cut(.127,.831,.04,k*1.937,v),.841,1.423,'hk_breeze')
            g.box(k*1.855,v,1.361,.048,.699,.059,'hk_fabric')
        g.box(k*2.183,0,1.057,.074,1.819,.066,'hk_bearing')
        g.box(k*2.191,0,2.297,.098,1.831,.152,'hk_seal')
        g.box(k*2.247,0,2.275,.021,1.083,.048,'hk_route')
        g.box(k*2.168,0,.329,.111,1.798,.369,'hk_panel')
        for x in (-1,1):
            g.box(k*2.239,.687*x,.336,.043,.207,.132,'hk_redlit' if k<0 else 'hk_route')
        # Moving leaves park on one rail, with stationary side glazing outside it.
        for x0,x1 in ((-1.762,-1.073),(-1.019,-.039),(.039,1.019),(1.073,1.762)):
            v=k*(1.354 if abs(x0+x1)<2.15 else 1.326)
            g.pane([(x0,v,.243),(x1,v,.243),(x1,v,2.526),(x0,v,2.526)]
                   if k<0 else [(x1,v,.243),(x0,v,.243),(x0,v,2.526),(x1,v,2.526)],'hk_cabin_pane')
            for z in (.337,2.37):
                g.box((x0+x1)*.5,v,z,x1-x0,.098,.087,'hk_bearing')
        g.box(0,k*1.364,2.527,3.539,.135,.229,'hk_bumper')
        g.box(0,k*1.438,2.502,1.871,.045,.051,'hk_guidance')
        g.box(0,k*1.377,.182,1.991,.114,.161,'hk_bearing')
        g.box(0,k*1.439,.118,1.976,.058,.031,'hk_milled')
        for u in (-.103,.103):
            g.box(u,k*1.411,1.328,.048,.057,.424,'hk_milled')
        for x in (-.563,.563):
            g.box(x,k*1.388,1.058,.732,.019,.029,'hk_linen')
    # A raised pantograph service panel and wet-seal reveal inside the cap.
    g.slab(cut(3.541,1.925,.193),3.105,3.146,'hk_bumper')
    g.slab(cut(3.422,1.817,.184),3.143,3.187,'hk_roof')
    for k in (-1,1):
        g.box(k*.956,0,3.207,.971,1.289,.051,'hk_seal')
        for j in range(6):
            g.box(k*.956,(j-2.5)*.194,3.237,.824,.092,.045,'hk_bearing')
        g.box(0,k*.803,3.228,2.874,.071,.103,'hk_milled')
        g.box(0,k*.211,3.211,.534,.101,.059,'hk_satin')
    if slant:
        for k in (-1,1):
            for j in range(8):
                a=j*pi/4
                x,z=.294*cos(a),-.72+.294*sin(a)
                g.rod((x,k*1.15,z),(x,k*1.218,z),.047,'hk_milled',6)
            g.box(k*1.246,0,-.488,.911,1.643,.178,'hk_gunmetal')
            for j in range(6):
                g.box(k*1.246,(j-2.5)*.24,-.601,.778,.092,.105,'hk_bearing')


def pod(g,detail=True,slant=False):
    """Door centre at x=0. Car floor z=0, 3.90 × 2.60 m envelope."""
    p=cut(4.36,2.68,.41)
    q=cut(4.14,2.51,.37)
    g.loft([(-.45,q),(-.2,p),(.12,p)],'hk_satin')
    if detail:
        _pod_finish(g,p,slant)
    else:
        g.slab(p,.12,2.65,'hk_smoke')
    g.loft([(2.65,p),(2.88,p),(3.12,q)],'hk_satin')
    for i,(x,y) in enumerate(p):
        g.box(x,y,1.39,.111,.111,2.56,'hk_gunmetal')
    for k in (-1,1):
        g.box(0,k*1.335,1.39,.085,.094,2.51,'hk_seal')
        g.box(0,k*.99,2.6,3.6,.11,.085,'light')
        for x in (-1.06,1.06):
            g.box(x,k*1.345,1.385,.085,.107,2.58,'hk_satin')
        g.box(k*1.72,0,.465,.52,1.81,.42,'hk_apron')
        if detail:
            g.box(0,k*1.344,.231,3.5,.16,.082,'hk_gunmetal')
            n=g.sub(0,0,0,pi if k==1 else 0)
            n.box(1.444,-1.362,1.28,.59,.082,.72,'hk_seal')
            arrow(n,1.444,-1.415,1.28,.52,k)
            for x in (-1.3,1.3):
                n.box(x,-1.36,-.042,.74,.04,.072,'amber')
            for x in (-.99,.99):
                g.rod((x,k*.95,.11),(x,k*.95,2.69),.029,'hk_chrome')
            g.rod((-1.82,k*1.15,1.01),(1.82,k*1.15,1.01),.036,'hk_chrome')
    g.box(0,0,2.57,2.26,1.62,.13,'light')
    if slant:
        g.rod((0,-1.02,-.72),(0,1.02,-.72),.48,'hk_gunmetal',14)
        g.box(0,0,-.56,1.03,2.2,.37,'hk_panel')
        for k in (-1,1):
            g.rod((0,k*1.03,-.72),(0,k*1.16,-.72),.35,'hk_chrome',14)
            g.rod((0,k*1.16,-.72),(0,k*1.21,-.72),.22,'hk_seal',10)

def shaft(g,z0,z1,cars,detail=False,portal=None):
    """Exposed lift shaft; local -Y is the exterior face; rear at y=0."""
    z=(z1+z0)*.5
    h=z1-z0
    g.box(0,0,z,6.14,.78,h,'hk_seal')
    segments=[(z0,z1)] if portal is None else [(z0,portal-3.62),(portal+3.94,z1)]
    for k in (-1,1):
        for lo,hi in segments:
            mid=(lo+hi)*.5
            g.box(2.81*k,-1.87,mid,.36,3.89,hi-lo,'hk_panel')
            g.box(k*2.83,-3.82,mid,.24,.34,hi-lo,'hk_lacquer')
            g.box(k*2.42,-2.12,mid,.31,.41,hi-lo,'hk_gunmetal')
            g.box(k*2.34,-2.34,mid,.15,.19,hi-lo,'hk_satin')
        g.box(k*1.97,-.57,z,.19,.29,h,'hk_maroon')
        g.box(k*1.67,-.64,z,.12,.16,h,'hk_copper')
        g.box(k*.74,-.51,z,.09,.15,h,'hk_roof')
    for i in range(ceil(h/6.4)):
        z=z0+i*6.4
        if portal is not None and abs(z-portal)<4:continue
        g.box(0,-.47,z+.15,5.74,.22,.31,'hk_roof')
        for k in (-1,1):
            g.box(k*2.59,-2.19,z+.18,.42,3.38,.29,'hk_band')
            if i%2==0:
                g.box(k*2.83,-4.014,z+.16,.112,.12,.38,'hk_redlit')
    if portal is not None:
        for h in (portal-3.86,portal+4.18):
            g.box(0,-2.21,h,6.81,4.38,.531,'hk_gunmetal')
            g.box(0,-4.43,h,5.69,.095,.136,'hk_guidance')
        for k in (-1,1):
            g.box(k*2.92,-.891,portal,.62,.724,8.35,'hk_satin')
            g.box(k*2.92,-1.217,portal,.228,.165,7.34,'hk_service')
            g.beam((k*2.92,-.891,portal+2.57),(k*2.92,-3.8,portal+4.12),.261,.266,'hk_gunmetal')
    for z in cars:
        g.box(0,-2.08,z-.49,5.18,2.66,.28,'hk_seal')
        g.box(0,-2.08,z+3.14,5.18,2.66,.26,'hk_roof')
        pod(g.sub(0,-2.11,z),detail)
    for z in (z0,z1):
        g.box(0,-1.92,z,6.38,4.41,1.82,'hk_gunmetal')
        g.box(0,-4.12,z-.55,5.42,.21,.14,'hk_service')

# --- Landing cores.  All z values passed to these helpers are absolute. ---

def _surface(data,g,x,y,default):
    """Interpolate the actual triangular ground, not a nearby building datum."""
    if not data:
        return default
    px,py,_=g.p(x,y,0)
    for _,(rings,idx) in data.get('plates',()):
        if not rings or not rings[0]:
            continue
        ring=rings[0]
        if (px<min(t[0] for t in ring)-.001 or px>max(t[0] for t in ring)+.001 or
            py<min(t[1] for t in ring)-.001 or py>max(t[1] for t in ring)+.001):
            continue
        vv=[p for r in rings for p in r]
        for j in range(0,len(idx)-2,3):
            a,b,c=(vv[k] for k in idx[j:j+3])
            dx,dy=b[0]-a[0],b[1]-a[1]
            ex,ey=c[0]-a[0],c[1]-a[1]
            det=dx*ey-ex*dy
            if abs(det)<1.e-9:
                continue
            u=((px-a[0])*ey-(py-a[1])*ex)/det
            v=(dx*(py-a[1])-dy*(px-a[0]))/det
            if min(u,v,1-u-v)>=-1.e-6:
                return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])
    return default


def _split_poly(p,axis,bound,sign):
    """Axis half-plane clip, including exact points on the boundary."""
    out=[]
    if not p:
        return out
    a=p[-1]
    for b in p:
        u=(a[axis]-bound)*sign
        v=(b[axis]-bound)*sign
        if (u<0)!=(v<0):
            f=u/(u-v)
            out.append((a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f))
        if v>=0:
            out.append(b)
        a=b
    return [q for i,q in enumerate(out) if hypot(q[0]-out[i-1][0],q[1]-out[i-1][1])>.001]


def _pierced(g,p,lo,hi,rect,material):
    """Form a real through-void. Nothing is drawn across the lift opening."""
    a,b,c,d=rect
    for axis,k,s in ((0,a,-1),(0,c,1),(1,b,-1),(1,d,1)):
        panel=_split_poly(p,axis,k,s)
        if len(panel)>2:
            g.slab(panel,lo,hi,material)
        p=_split_poly(p,axis,k,-s)
        if not p:
            break


def _street_door(g,width,height):
    """Lobby glazing along X with a 3.12 m clear sliding doorway."""
    for k in (-1,1):
        u=width*.5
        g.box(k*(u+1.61)*.5,0,height*.5,u-1.61,.052,height,'hk_smoke')
        g.box(k*2.28,-.103,1.594,1.397,.052,3.156,'hk_vitrine')
        for x in (1.591,u):
            g.box(k*x,0,height*.5,.113,.198,height,'hk_chrome')
        for x in (1.573,2.957):
            g.box(k*x,-.143,1.596,.055,.062,3.172,'hk_satin')
        for z in (.105,1.106,3.113):
            g.box(k*2.271,-.132,z,1.426,.068,.058,'hk_chrome')
        g.box(k*1.71,-.206,1.319,.054,.079,.783,'hk_satin')
    g.box(0,0,3.252,width+.136,.372,.198,'hk_gunmetal')
    g.box(0,-.188,3.198,2.826,.111,.058,'hk_guidance')
    g.box(0,0,.021,3.194,.316,.042,'hk_satin')
    if height>3.42:
        g.box(0,0,(height+3.351)*.5,3.131,.081,height-3.351,'hk_vitrine')


def _lift_car(g,level):
    """One parked linear-drive cabin. The outer sill and car sill meet at y=.47."""
    g.box(0,2.017,-.185,3.173,3.137,.386,'hk_panel')
    g.box(0,2.017,.025,3.091,3.115,.037,'hk_stone')
    g.box(0,2.017,2.991,3.162,3.179,.362,'hk_roof')
    g.box(0,2.017,2.786,2.893,2.862,.085,'hk_ivory')
    g.box(0,3.491,1.414,3.066,.084,2.817,'hk_smoke')
    g.box(0,3.333,1.102,2.759,.071,.07,'hk_chrome')
    for k in (-1,1):
        g.box(1.521*k,2.062,1.405,.081,2.997,2.809,'hk_vitrine')
        for y in (.569,3.472):
            g.box(k*1.492,y,1.414,.139,.138,2.82,'hk_satin')
        g.box(1.489*k,2.021,.248,.102,2.958,.381,'hk_ice')
        g.box(1.656*k,2.141,1.404,.243,.356,3.363,'hk_gunmetal')
        g.box(k*1.302,2.046,1.099,.069,2.57,.072,'hk_chrome')
        for y in (.811,3.301):
            g.box(k*1.361,y,1.095,.263,.041,.042,'hk_chrome')
        g.box(k*.889,2.074,2.717,.154,2.631,.066,'light')
        g.box(k*1.218,.515,1.267,.578,.12,2.494,'hk_satin')
        g.box(k*1.257,.329,1.237,.731,.069,2.401,'hk_chrome')
        g.box(k*.949,.264,1.237,.039,.067,2.369,'hk_seal')
        g.box(k*1.157,.607,1.315,.194,.096,.536,'hk_seal')
    g.box(0,.511,2.641,2.933,.208,.338,'hk_panel')
    g.box(0,.192,2.738,1.137,.119,.439,'hk_seal')
    digits(g,0,.119,2.734,level,.287,'hk_guidance')
    g.box(0,.314,2.415,1.808,.192,.051,'hk_guidance')


def _access_core(g,tag,levels,embedded=False):
    """Local Y runs into the well. Continuous side rails, no full back at a door."""
    z0,z1=levels[0][0]-1.145,levels[-1][0]+4.246
    h=z1-z0
    z=(z0+z1)*.5
    g.group(tag+'.Guides')
    g.box(0,2.12,z0+.155,4.164,4.204,.31,'hk_gunmetal')
    g.box(0,2.12,z1-.139,4.168,4.204,.278,'hk_roof')
    g.box(0,4.097,z,4.053,.19,h,'hk_panel' if embedded else 'hk_smoke')
    for k in (-1,1):
        g.box(k*2.019,2.097,z,.117,4.187,h,'hk_panel' if embedded else 'hk_vitrine')
        g.box(k*1.815,2.142,z,.111,.268,h,'hk_chrome')
        g.box(k*1.912,2.142,z,.111,.524,h,'hk_gunmetal')
        g.box(k*1.927,1.287,z,.112,.215,h,'hk_lacquer')
        for v in (.086,4.041):
            g.box(k*1.991,v,z,.189,.225,h,'hk_band')
        g.box(k*1.052,3.943,z,.146,.151,h,'hk_service')
        g.rod((k*.965,1.987,z0+.261),(k*.965,1.987,z0+.721),.106,'hk_satin')
        g.box(k*1.041,2.147,z1-.531,1.114,1.555,.523,'hk_panel')
    for j in range(ceil(h/6.12)):
        t=z0+.428+j*6.12
        g.box(0,4.121,t,4.162,.263,.228,'hk_roof')
        for k in (-1,1):
            g.box(k*2.032,2.049,t,.157,4.234,.207,'hk_gunmetal')
            if j%3==0:
                g.box(k*2.118,2.077,t,.059,.426,.141,'amber')
    # Spandrels between stops. Each stop has its own parked shuttle and a
    # clear aperture on the same side. No plate is continued through the well.
    low=z0+.261
    for stop,num in levels:
        g.group(tag+'.Landings')
        if stop-low>.05:
            g.box(0,.081,(low+stop)*.5,3.991,.129,stop-low,'hk_seal' if embedded else 'hk_smoke')
        low=stop+3.452
        a=g.sub(0,0,stop)
        a.box(0,.126,-.116,4.037,.708,.253,'hk_gunmetal')
        a.box(0,.162,.022,1.954,.657,.036,'hk_satin')
        a.box(0,.182,3.226,4.025,.507,.458,'hk_gunmetal')
        a.box(0,.194,2.704,3.851,.064,.626,'hk_panel')
        for k in (-1,1):
            a.box(k*1.497,.097,1.483,1.043,.243,2.975,'hk_roof')
            a.box(k*.996,-.057,1.217,.088,.146,2.421,'hk_chrome')
            a.box(k*1.732,-.048,1.514,.072,.079,2.955,'hk_chrome')
            a.box(k*1.272,-.042,1.289,.194,.094,.513,'hk_seal')
            arrow(a,k*1.272,-.102,1.286,.149,k)
        a.box(0,-.049,2.487,2.177,.174,.117,'hk_guidance')
        g.group(tag+'.Shuttle.'+num)
        _lift_car(a,num)
    if z1-low>.2:
        g.box(0,.076,(z1+low)*.5,4.021,.127,z1-low,'hk_panel')


# --- 05  Shelley / high level twin track aerial tram ---------------------

def wheel(g,x,y,z,r,w,detail):
    g.rod((x,y-w*.5,z),(x,y+w*.5,z),r,'hk_seal',16 if detail else 8)
    if not detail:
        return
    for k in (-1,1):
        a=y+k*w*.37
        g.rod((x,a,z),(x,a+k*.041,z),r+.033,'hk_gunmetal',16)
        g.rod((x,a+k*.041,z),(x,a+k*.063,z),r*.73,'hk_chrome',14)
        g.rod((x,a+k*.063,z),(x,a+k*.097,z),r*.36,'hk_seal',10)

def _car_body(g,belt,glass,num,close):
    """Faceted safety glazing with two moving central leaves, on the tapered shell."""
    for i,(p,t) in enumerate(zip(belt,glass)):
        if i in (0,4):
            continue
        q= belt[(i+1)%8]
        u=glass[(i+1)%8]
        g.pane([(*p,.68),(*q,.68),(*u,2.61),(*t,2.61)],'hk_cabin_pane')
    g.slab(cut(5.816,2.759,.39),.672,.697,'hk_slate')
    g.slab(cut(5.514,2.571,.398),2.516,2.608,'hk_lining')
    g.box(0,0,2.479,3.996,.534,.086,'hk_seal')
    g.box(0,0,2.429,3.776,.367,.041,'hk_diffuser')
    for k in (-1,1):
        a=g.sub(0,0,0,pi if k>0 else 0)
        # Floor riser and upholstered end seats adjacent to the access vestibule.
        a.box(2.253,0,.852,.673,1.841,.342,'hk_bumper')
        for i in (-1,1):
            a.slab(cut(.686,.828,.081,2.259,i*.435),1.018,1.184,'hk_wine')
            a.slab(cut(.183,.834,.064,2.553,i*.435),1.169,1.746,'hk_breeze')
            a.box(2.451,.435*i,1.682,.051,.728,.098,'hk_fabric')
            a.rod((2.043,i*.908,1.234),(2.483,i*.908,1.234),.034,'hk_milled')
            for x in (2.044,2.481):
                a.rod((x,i*.908,.836),(x,i*.908,1.234),.027,'hk_bearing')
        a.box(2.25,0,2.481,1.043,.891,.071,'hk_cream')
        for i in range(5):
            a.box(1.986+i*.133,0,2.429,.061,.781,.042,'hk_bearing')
        for j,(x,u) in enumerate(((-2.625,-1.14),(-1.14,0),(0,1.14),(1.14,2.625))):
            delta=.022 if j in (1,2) else 0.
            tx=-2.43 if j==0 else x
            tu=2.43 if j==3 else u
            a.pane([(x,-1.56-delta,.68),(u,-1.56-delta,.68),
                    (tu,-1.385-delta,2.61),(tx,-1.385-delta,2.61)],'hk_cabin_pane')
            if close:
                a.box(.5*(x+u),-1.581-delta,.702,u-x-.101,.084,.069,'hk_bumper')
                a.box(.5*(tx+tu),-1.419-delta,2.539,tu-tx-.083,.094,.095,'hk_gunmetal')
        # Door-bottom gasket follows the changing section; polished sill sits below it.
        for x in (-1.142,0.,1.142):
            a.beam((x,-1.335,-.283),(x,-1.589,.586),.043,.056,'hk_seal')
            a.beam((x,-1.589,.586),(x,-1.609,.691),.052,.048,'hk_seal')
            a.beam((x,-1.604,.674),(x,-1.427,2.586),.052,.064,'hk_bumper')
        a.box(0,-1.352,-.272,2.214,.116,.071,'hk_milled')
        a.box(0,-1.441,2.572,2.385,.118,.086,'hk_bumper')
        for i in (-1,1):
            a.box(.538*i,-1.519,1.383,.631,.021,.028,'hk_linen')
            a.box(.536*i,-1.515,1.426,.628,.019,.014,'hk_linen')
            a.beam((.094*i,-1.589,1.064),(.094*i,-1.545,1.554),.038,.044,'hk_milled')
            for h in (1.082,1.531):
                y=-1.56+(h-.68)*.09067
                a.rod((.094*i,y,h),(.094*i,y-.072,h),.024,'hk_bumper')
            a.box(.651*i,-1.526,.397,.205,.071,.071,'hk_bumper')
            a.box(.654*i,-1.566,.399,.131,.024,.027,'hk_milled')
        for x in (-2.192,2.192):
            a.beam((x,-1.568,.734),(.947*x,-1.394,2.58),.064,.062,'hk_bumper')
        a.box(2.472,-1.601,.678,.232,.096,.07,'hk_route')
        a.box(2.445,-1.541,.467,.219,.091,.109,'hk_redlit')
        if close:
            for i in (-1,1):
                a.box(1.442*i,-1.448,2.459,.361,.092,.076,'hk_milled')
                a.box(1.442*i,-1.502,2.457,.154,.039,.033,'hk_seal')
                a.box(1.112*i,-1.497,2.379,.131,.062,.078,'hk_milled')
            for x in (-2.413,-1.836,-1.333,-.833,-.333,.333,.833,1.333,1.836,2.413):
                a.rod((x,-1.583,.574),(x,-1.621,.574),.026,'hk_bearing',6)
            a.box(-1.722,-1.201,1.143,.214,.094,.431,'hk_bumper')
            a.box(-1.722,-1.252,1.188,.149,.038,.141,'hk_guidance')
            for h in (1.05,1.143):
                a.box(-1.722,-1.267,h,.096,.024,.029,'hk_milled')
    if close:
        for side in (-1,1):
            a=g.sub(0,0,0,pi if side>0 else 0)
            # Roof inspection doors with raised seals and recessed latch housings.
            for x in (-1.767,1.767):
                a.slab(cut(1.422,.724,.084,x,-.41),3.028,3.109,'hk_seal')
                a.slab(cut(1.316,.646,.076,x,-.41),3.106,3.169,'hk_lining')
                a.box(x,-.411,3.179,.38,.102,.042,'hk_bearing')
                for k in (-1,1):
                    for j in (-1,1):
                        t=x+.532*j
                        a.rod((t,-.411+.219*k,3.142),(t,-.411+.219*k,3.207),.039,'hk_gunmetal',6)
            a.box(0,-.731,3.211,1.541,.18,.213,'hk_gunmetal')
            for i in range(8):
                a.box(-.62+i*.177,-.837,3.21,.078,.049,.113,'hk_milled')
            a.beam((-.863,-.445,3.198),(-.163,-.393,3.394),.143,.161,'hk_bearing')
            a.beam((.863,-.445,3.198),(.163,-.393,3.394),.143,.161,'hk_bearing')


def _car_truck(g,grade):
    """Independent flange, pivot heads, rocker plates, splice collars and cable clips."""
    for k in (-1,1):
        def p(x,y,z):
            return (x,k*y,z+x*grade)
        for j in (-1,1):
            g.beam(p(.442*j,.849,6.694),p(1.775*j,.849,6.694),.067,.192,'hk_bearing')
            g.beam(p(.468*j,.863,6.59),p(1.643*j,.863,6.59),.062,.043,'hk_milled')
            g.beam(p(.313*j,.838,6.162),p(.761*j,.838,6.646),.094,.131,'hk_gunmetal')
            g.rod(p(1.199*j,.738,6.445),p(1.199*j,.918,6.445),.136,'hk_bearing',14)
            g.rod(p(1.199*j,.914,6.445),p(1.199*j,.952,6.445),.087,'hk_milled',10)
            for x in (.92*j,1.501*j):
                g.rod(p(x,.881,6.778),p(x,.937,6.778),.157,'hk_milled',16)
                g.rod(p(x,.935,6.778),p(x,.99,6.778),.076,'hk_bearing',8)
                for t in range(6):
                    a=t*pi/3.
                    u=x+.111*cos(a)
                    h=6.778+.111*sin(a)
                    g.rod(p(u,.935,h),p(u,.951,h),.017,'hk_seal',6)
            g.rod(p(.787*j,.364,6.034),p(1.242*j,.364,6.034),.072,'hk_milled')
            g.beam(p(.477*j,.367,5.957),p(.842*j,.367,6.039),.109,.14,'hk_bearing')
            g.box(.487*j,.316*k,5.989+.487*j*grade,.399,.22,.186,'hk_panel')
        g.rod((-.468,.211*k,4.097),(-.468,.321*k,4.097),.197,'hk_milled',14)
        for t in range(6):
            a=t*pi/3
            x,z=-.468+.14*cos(a),4.097+.14*sin(a)
            g.rod((x,.318*k,z),(x,.356*k,z),.026,'hk_bumper',6)
        for f in (.1,.24,.78,.92):
            x,h=-.47+.47*f,4.1+2.02*f
            g.box(x,.235*k,h,.423,.075,.055,'hk_milled')
        g.rod((-.714,.214*k,4.149),(-.287,.214*k,5.87),.037,'hk_bumper')
        g.rod((-.717,.214*k,4.149),(-.597,.259*k,3.742),.037,'hk_bumper')
        g.rod((-.597,.259*k,3.742),(-.847,.342*k,3.281),.037,'hk_bumper')
        g.box(-.861,.342*k,3.227,.301,.184,.187,'hk_bearing')


def gondola(g,grade,num,hero=False):
    # Body origin at the level aluminium cabin floor. Roof stays horizontal.
    small=cut(5.22,2.45,.41)
    belt=cut(6.25,3.12,.5)
    glass=cut(5.72,2.77,.43)
    g.loft([(-.38,small),(-.28,cut(5.68,2.62,.44)),(.59,belt)],'hk_lacquer')
    g.slab(cut(5.1,2.07,.24),-.51,-.365,'hk_gunmetal')
    g.slab(belt,.59,.68,'hk_ivory')
    if hero or num==13:
        _car_body(g,belt,glass,num,hero)
    else:
        g.loft([(.68,belt),(2.61,glass)],'hk_vitrine')
    g.slab(cut(5.78,2.81,.44),2.605,2.714,'hk_maroon')
    g.loft([(2.71,cut(5.78,2.81,.44)),(2.984,cut(5.31,2.55,.41)),(3.034,small)],'hk_satin')
    for p,q in zip(belt,glass):
        g.beam((*p,.64),(*q,2.625),.092,.092,'hk_seal')
    for k in (-1,1):
        for x in (-1.14,1.14):
            g.beam((x,k*1.56,.68),(x,k*1.385,2.61),.084,.08,'hk_seal')
            if hero:
                g.beam((x,k*1.57,.61),(x,k*1.354,-.32),.046,.055,'hk_maroon')
        g.box(0,k*.94,2.585,4.42,.096,.09,'light')
        g.box(0,k*.72,3.086,3.76,.57,.136,'hk_roof')
        if not hero:
            g.beam((-1.63,k*.751,6.74-1.63*grade),(1.63,k*.751,6.74+1.63*grade),.198,.183,'hk_gunmetal')
            for u in (-1.163,1.163):
                h=6.777+u*grade
                g.beam((0,.746*k,6.05),(u,.751*k,h),.16,.17,'hk_satin')
                wheel(g,u,k*.52,h,.229,.244,False)
                g.rod((u,.52*k,h),(u,.906*k,h),.092,'hk_band')
            g.rod((-2.641,k*1.255,1.182),(2.641,k*1.255,1.182),.04,'hk_chrome')
            continue
        n=g.sub(0,0,0,pi if k==1 else 0)
        n.beam((0,-1.56,.68),(0,-1.385,2.61),.073,.078,'hk_seal')
        n.box(0,-1.574,.559,5.31,.046,.065,'hk_chrome')
        n.box(.02,-1.418,.051,5.29,.059,.043,'hk_ivory')
        n.box(0,-1.006,.837,4.52,.119,.154,'hk_breeze')
        n.rod((-2.64,-1.226,1.18),(2.64,-1.226,1.18),.038,'hk_chrome')
        n.rod((-2.41,-.74,2.36),(2.41,-.74,2.36),.031,'hk_satin')
        for j in range(9):
            x=-1.98+.495*j
            n.rod((x,-.74,2.36),(x,-.74,2.21),.017,'hk_seal',6)
            for a,b in [((0,2.21),(-.079,2.078)),((-.079,2.078),(.079,2.078)),((.079,2.078),(0,2.21))]:
                n.rod((x+a[0],-.74,a[1]),(x+b[0],-.74,b[1]),.015,'hk_fabric',6)
        for x in (-2.21,-1.16,1.16,2.21):
            n.rod((x,-.74,.57),(x,-.74,2.6),.029,'hk_chrome')
            for i in range(4):
                n.box(x+.061*i,-1.551,.443,.029,.045,.039,'hk_satin')
        # Canted roof vents, inspection plates, red-and-ivory side emblem.
        for x in (-1.74,1.74):
            n.box(x,-1.012,3.11,1.41,.42,.214,'hk_panel')
            for j in range(11):
                n.box(x+(j-5)*.118,-1.021,3.236,.042,.391,.044,'hk_chrome')
            n.box(x,-1.359,-.303,.32,.049,.091,'cyan')
        n.box(0,-1.069,3.091,1.67,.325,.178,'hk_seal')
        n.box(0,-1.252,3.097,1.24,.077,.063,'hk_ice')
        n.box(1.942,-1.37,2.806,.568,.131,.41,'hk_seal')
        digits(n,1.942,-1.449,2.805,str(num),.291,'hk_guidance')
        for j in range(5):
            a=j*pi*.4
            n.pane([(-1.88+r*cos(a+t),-1.472-.28736*r*sin(a+t),.268+r*sin(a+t))
                    for r,t in [(.029,0),(.141,-.4),(.22,.05),(.12,.27)]],'hk_ivory')
        n.box(2.921,0,.374,.122,1.33,.253,'hk_maroon')
        n.box(3.129,0,.64,.037,1.54,.051,'hk_guidance')
        n.beam((3.135,0,.68),(2.865,0,2.607),.082,.093,'hk_gunmetal')
        for j in range(9):
            n.box(-1.8+.45*j,-.843,-.534,.12,.307,.086,'hk_panel')
    _rope_mount(g,grade,hero)

def _rope_mount(g,grade,hero):
    # Physical suspension, articulated running gear and the two track ropes.
    g.box(0,0,3.115,1.62,1.15,.28,'hk_gunmetal')
    g.rod((0,-.51,3.39),(0,.51,3.39),.283,'hk_satin',14)
    g.beam((0,0,3.37),(-.47,0,4.1),.39,.43,'hk_satin')
    g.beam((-.47,0,4.1),(0,0,6.12),.38,.44,'hk_satin')
    g.box(0,0,6.056,.51,1.55,.56,'hk_gunmetal')
    if hero:
        for k in (-1,1):
            y=.22*k
            g.beam((0,y,3.37),(-.47,y,4.1),.07,.22,'hk_panel')
            g.beam((-.47,y,4.1),(0,y,6.12),.07,.22,'hk_panel')
            g.beam((-1.17,y,3.203),(-.18,y,3.55),.16,.22,'hk_chrome')
            g.beam((1.17,y,3.203),(.18,y,3.55),.16,.22,'hk_chrome')
            for x,z in [(0,3.39),(-.468,4.1),(0,6.054)]:
                g.rod((x,0,z),(x,k*.581,z),.114,'hk_gunmetal',14)
                g.rod((x,k*.579,z),(x,k*.602,z),.079,'hk_service',6)
            for j in (-1,1):
                g.beam((0,.747*k,6.02),(1.2*j,.747*k,6.31+1.2*j*grade),.134,.221,'hk_chrome')
                g.beam((.63*j,.747*k,6.74+.63*j*grade),(1.77*j,.747*k,6.74+1.77*j*grade),.183,.163,'hk_satin')
                g.rod((1.2*j,.747*k,6.29+1.2*j*grade),(1.2*j,.747*k,6.81+1.2*j*grade),.096,'hk_gunmetal')
                for x in (.92*j,1.501*j):
                    z=6.778+x*grade
                    wheel(g,x,k*.52,z,.229,.244,True)
                    g.rod((x,.52*k,z),(x,k*.895,z),.102,'hk_roof',10)
                    g.rod((x,.895*k,z),(x,k*.93,z),.072,'hk_bearing',6)
        _car_truck(g,grade)
        for j in (-1,1):
            g.box(.48*j,0,6.094+grade*.48*j,.35,.245,.239,'hk_seal')
            g.beam((.48*j,0,6.075+grade*.48*j),(.26*j,0,5.744),.155,.192,'hk_satin')

def _shelley_access(g,key,floor,base,rich,data):
    """A projecting lift connects the street and four stacked landings."""
    tag='05.'+key+'.PublicLift'
    e=g.sub(29.55,16.64)
    toes=[_surface(data,e,x,y,base) for x in (-1.852,0,1.852) for y in (-3.967,0,4.051)]
    grade=max(toes)+.139
    label=45 if rich else 36
    levels=[(grade,'0')]+[(floor-6*i,str(label-i)) for i in (3,2,1,0)]
    _access_core(e,tag,levels)
    e.group(tag+'.Street')
    toe=min(toes)-1.927
    e.box(0,2.091,(toe+grade-1.121)/2,4.218,4.317,grade-1.121-toe,'hk_apron')
    e.box(0,-2.03,(toe+grade)/2,4.055,4.105,grade-toe,'hk_apron')
    e.box(0,-2.03,grade+.012,4.056,4.122,.024,'hk_stone')
    e.box(0,-2.21,grade+4.257,4.11,4.914,.437,'hk_gunmetal')
    for k in (-1,1):
        e.box(k*1.904,-2.053,grade+2.07,.116,4.071,4.141,'hk_vitrine')
        e.box(k*1.931,-3.886,grade+2.059,.235,.237,4.119,'hk_band')
        e.box(k*.956,-2.242,grade+4.016,.146,3.761,.113,'light')
    _street_door(e.sub(0,-3.872,grade),3.851,4.092)
    # The last forecourt strip lands on the same surface as the district mesh.
    path=[]
    for i in range(7):
        v=-4.051-i*1.21
        t=grade+.015 if not i else max(_surface(data,e,x,v,base) for x in (-1.633,0,1.633))+.097
        path.append((v,t))
    for (a,z),(b,h) in zip(path,path[1:]):
        e.s.loft([[e.p(x,y,l+offset) for x,y,l in
                   ((-1.76,b,h),(1.76,b,h),(1.76,a,z),(-1.76,a,z))]
                  for offset in (-.537,0.)],'hk_stone')
        for k in (-1,1):
            e.beam((k*1.623,a,z+.022),(k*1.623,b,h+.022),.095,.046,'hk_chrome')
    g.group(tag+'.Anchor')
    # Cross ties into the building rather than a freestanding lift mast.
    for j in range(max(1,int((floor-grade)/8.25))):
        t=grade+4.5+j*8.25
        for y in (17.231,20.129):
            g.box(27.116,y,t,1.361,.489,.633,'hk_roof')
            g.beam((26.688,y,t-1.845),(27.648,y,t),.363,.393,'hk_panel')
    for y in (16.958,20.454):
        g.beam((26.69,y,floor+4.03),(31.612,y,floor+12.04),.523,.629,'hk_gunmetal')
        g.box(31.592,y,floor+8.437,.34,.612,8.943,'hk_panel')
    # Glazed wings link to the positive side of the platforms. The link
    # finishes outside the 7.69m cable trough edge at every landing.
    g.group(tag+'.Balconies')
    for i in range(4):
        z=floor-6*i
        start=(14.964,13.692,11.789,9.237)[i]
        g.box(29.55,(start+16.746)*.5,z-.322,2.779,16.746-start,.687,'hk_apron')
        g.box(29.55,(start+16.695)*.5,z+.031,1.657,16.695-start,.021,'hk_stone')
        for x in (28.193,30.907):
            railing(g,(x,start,z+.023),(x,16.536,z+.023),1.217,True,'hk_chrome')
            g.box(x,(start+16.835)*.5,z-.771,.227,16.835-start,.34,'hk_band')
            g.beam((x,16.841,z-2.575),(x,start+.091,z-.824),.252,.31,'hk_gunmetal')
        y=16.25-1.68*i
        end=35.1-1.37*i
        for side in (-1,1):
            if i and side<0:
                railing(g,(27.03,side*(y-.079),z),(end-1.684,side*(y-.079),z),
                        1.17,False,'hk_chrome')
            if i and side>0:
                railing(g,(27.062,y-.093,z),(28.182,y-.093,z),1.17,False,'hk_chrome')
                if end-1.682>30.982:
                    railing(g,(30.915,y-.093,z),(end-1.685,y-.093,z),1.17,False,'hk_chrome')
            if i and (side<0 or i<3):
                railing(g,(end-1.689,side*(y-.092),z),(end-.084,side*(y-1.691),z),1.17,False,'hk_chrome')
    g.group(tag+'.Frame')
    for side in (-1,1):
        y=side*9.819
        for x in (-4.122,11.44,24.197):
            g.box(x,y,floor-9.285,.633,.688,18.562,'hk_band')
            for j in (0,1,2):
                g.box(x,y,floor-6*j-1.22,.868,.896,.49,'hk_gunmetal')
        for j in range(4):
            z=floor-6*j
            g.box(8.931,y,z-.914,43.51,.529,.493,'hk_roof')
            g.beam((24.197,y,z-3.848),(30.183,y,z-.991),.361,.413,'hk_band')
    print('PUBLIC LIFT',key,'mPD',round(grade,3),'street sill',e.p(0,-3.872,grade),
          'car',e.p(0,2.08,grade),'stops',levels,flush=True)


def _wait_seats(g,tint,count=3):
    width=.676*count
    g.box(0,0,.308,width,.148,.154,'hk_roof')
    for k in (-1,1):
        x=k*(width*.5-.253)
        g.box(x,0,.162,.142,.166,.327,'hk_bearing')
        g.box(x,0,.046,.261,.532,.091,'hk_gunmetal')
    for i in range(count):
        x=.676*(i-(count-1)/2)
        g.slab(cut(.627,.593,.052,x,-.043),.376,.462,'hk_lining')
        g.slab(cut(.613,.523,.059,x,-.077),.456,.535,tint)
        g.slab(cut(.609,.111,.03,x,.238),.499,.988,tint)
        g.box(x,.301,.764,.561,.051,.349,'hk_bearing')
        g.box(x,.175,.906,.394,.015,.029,'hk_lining')
        g.box(x+.315,.026,.557,.041,.053,.261,'hk_milled')
        g.box(x+.315,.019,.686,.054,.401,.058,'hk_satin')


def _plant_box(g):
    g.slab(cut(2.682,.856,.091),.021,.166,'hk_panel')
    g.slab(cut(2.558,.767,.056),.166,.631,'hk_stone')
    g.slab(cut(2.403,.692,.056),.63,.644,'hk_seal')
    for j in range(4):
        a=g.sub(-.879+.594*j,0,.633)
        for k in range(8):
            b=a.sub(0,0,0,2.39996*k+j*.247)
            z=.427+.101*((k+j*3)%5)
            d=.213+k*.026
            b.beam((0,0,0),(d*.42,0,z*.776),.019,.021,'hk_leaf')
            for side in (-1,1):
                p=[(d*.36,0,z*.627),(d*.73,side*.106,z*.969),(d*1.211,0,z*.83),(d*.72,0,z*1.085)]
                b.pane(p if side==1 else list(reversed(p)),'hk_leaf' if k%3 else 'hk_leaf2')


def _station_stall(a,index):
    """Food counter, drink cooler and route desk. Front towards local -Y."""
    accent=('hk_breeze','hk_wine','hk_sea')[index-1]
    a.slab(cut(7.484,3.808,.273),.016,.165,'hk_panel')
    a.box(0,1.578,1.871,7.191,.411,3.541,'hk_slate')
    a.box(0,1.334,1.875,6.854,.087,2.986,'hk_menu')
    a.box(0,0,3.589,7.693,4.127,.319,'hk_roof')
    a.box(0,-1.863,3.033,7.571,.317,.862,accent)
    a.box(0,-2.032,2.618,7.459,.068,.058,'hk_route')
    a.box(0,-2.038,3.448,7.379,.066,.043,'hk_milled')
    for i in (-1,1):
        a.box(i*3.504,0,1.751,.12,3.351,3.431,'hk_cabin_pane')
        for y in (-1.617,1.27):
            a.box(i*3.526,y,1.749,.124,.131,3.461,'hk_milled')
        a.box(i*1.846,-.276,3.391,2.839,.144,.077,'hk_diffuser')
    digits(a,2.829,-2.047,3.054,'0'+str(index),.51,'hk_route')
    # Custom pictogram: cup with lid, rising steam and a handle.
    a.box(-2.913,-2.059,3.028,.422,.059,.277,'hk_cream')
    a.box(-2.913,-2.063,2.858,.636,.068,.045,'hk_cream')
    for x in (-3.014,-2.879):
        a.beam((x,-2.071,3.231),(x+.049,-2.071,3.356),.031,.034,'hk_cream')
    for j in range(4):
        x=-1.827+j*1.077
        a.box(x,-2.061,3.107,.749,.052,.072,'hk_linen')
        a.box(x-.12,-2.061,2.974,.501,.055,.051,'hk_linen')
    a.box(-.331,-1.311,.612,5.961,.931,1.122,'hk_grain')
    a.box(-.331,-1.311,1.167,6.126,1.067,.125,'hk_linen')
    for j in range(16):
        a.box(-3.091+.368*j,-1.791,.592,.055,.071,.956,'hk_bearing')
    a.box(-.331,-1.832,1.003,5.774,.053,.063,'hk_diffuser')
    # Shelf bays and a lit refrigerator, scaled to the 3.6 m kiosk.
    for j in range(3):
        x=-1.688+j*1.796
        a.box(x,1.114,1.583,1.684,.247,2.554,'hk_seal')
        a.box(x,.963,2.713,1.542,.083,.157,'hk_diffuser')
        for k in range(3):
            h=.839+.618*k
            a.box(x,.783,h,1.633,.542,.092,'hk_lining')
            for i in range(4):
                a.box(x-.566+.38*i,.759,h+.206,.26,.241,.346,
                      ('hk_cream','hk_wine','hk_fabric','hk_jade')[(i+j+k)%4])
    a.box(-1.057,-1.195,1.627,2.669,.742,.795,'hk_cabin_pane')
    for u in (-2.343,.231):
        a.box(u,-1.519,1.63,.049,.051,.805,'hk_chrome')
    for j in range(2):
        a.box(-1.052,-1.184,1.313+.329*j,2.608,.751,.053,'hk_satin')
        for k in range(4):
            a.box(-1.961+k*.593,-1.213,1.422+.329*j,.422,.341,.167,'hk_grain' if j else 'hk_cream')
    a.box(1.675,-1.168,1.446,.208,.283,.587,'hk_bearing')
    a.box(1.675,-1.219,1.736,.717,.139,.456,'hk_seal')
    a.box(1.675,-1.293,1.737,.615,.019,.357,'hk_banner')
    a.box(0,0,3.929,4.733,1.856,.439,'hk_bearing')
    for j in range(9):
        a.box(-1.817+.454*j,0,4.162,.241,1.586,.091,'hk_panel')


def _station_fit(g,key,floor,rich):
    if not hasattr(g.s,'station_lights'):
        g.s.station_lights=[]
    for i in range(4):
        z=floor-6*i
        label='05.'+key+'.Concourse.'+str(i)
        a=g.sub(0,0,z)
        a.group(label+'.Architecture')
        width=32.5-i*3.36
        depth=47.9-i*1.37
        edge_x=depth-12.8
        # Four under-canopy area emitters per station. World-space metres.
        g.s.station_lights.append((key+' / '+str(i),a.p(21.14 if i else 17.15,0,4.643 if i else 8.69),
                                  (11.52,10.41) if i else (16.15,13.17),1020 if i else 2210,
                                  (1.,.841,.686) if i else (1.,.903,.787)))
        if i:
            # The occupied terrace sits on real deck tiles, behind the fascia.
            a.slab(cut(depth-.197,width-.195,1.693,-12.8+depth/2,0),-.019,.017,'hk_paving')
            for j in range(int((edge_x+9)/2.062)):
                x=-9.64+2.062*j
                a.box(x,0,.021,.029,width-3.746,.011,'hk_slate')
            for j in range(-int((width*.5-1.94)/2.08),int((width*.5-1.94)/2.08)+1):
                a.box(8.711,2.08*j,.021,35.549,.031,.011,'hk_slate')
            for k in (-1,1):
                y=(width*.5-2.27)*k
                a.box(12.123,y,.034,34.316,.113,.018,'hk_linen')
                a.box(9.76,y,4.961,36.145,.311,.331,'hk_gunmetal')
                a.box(9.76,y,4.772,35.891,.144,.069,'hk_route')
            # Warm, shallow ceiling coves seen from outside the canopy.
            for j in range(6):
                x=1.171+j*5.55
                a.box(x,0,5.038,.436,width-3.761,.508,'hk_lining')
                for k in (-1,0,1):
                    a.box(x+.208,k*5.102,4.773,.18,4.424,.134,'hk_diffuser')
            for j in range(4):
                x=12.082+j*4.635
                a.box(x,0,4.928,.077,15.761,.195,'hk_satin')
            # Segmented canopy and an illuminated wayfinding blade.
            a.box(edge_x-.923,0,5.067,.764,width-4.132,.493,'hk_bearing')
            a.box(edge_x-.5,0,4.997,.091,width-4.401,.086,'hk_diffuser')
            for y in (-5.344,5.344):
                a.box(27.094,y,3.869,.19,3.697,.764,'hk_panel')
                a.box(27.195,y,3.53,.053,3.397,.049,'hk_route')
                for k in (-1,1):
                    a.box(27.1,y+k*1.286,4.752,.073,.091,1.162,'hk_milled')
                d=a.sub(27.213,y,3.916,pi/2)
                digits(d,-.559,0,0,str((45 if rich else 36)-i),.396,'hk_route')
                arrow(d,.787,-.01,0,.391,-1)
            for j in range(6):
                y=-7.75+j*3.1
                if abs(y)>2.21:
                    a.box(7.026,y,2.752,.209,2.898,4.344,'hk_sea')
                    a.box(7.164,y,2.879,.126,2.598,3.454,'hk_menu' if (j+i)%3==0 else 'hk_banner')
                    for k in range(5):
                        a.box(7.231,y+.15,1.703+k*.327,.029,1.785-.163*k,.085,'hk_linen')
            a.group(label+'.Shops')
            _station_stall(a.sub(20.71,-1.19+(i-2)*.482,0,pi/2),i)
            a.group(label+'.Waiting')
            for q in (13.61,18.176,23.109):
                _wait_seats(a.sub(q,-7.466,.023,pi),('hk_fabric','hk_wine','hk_breeze')[i-1])
            _wait_seats(a.sub(25.436,4.37,.021,pi/2),'hk_breeze')
            _plant_box(a.sub(26.925,-5.833,.022,pi/2))
            _plant_box(a.sub(14.82,5.66,.022))
            a.box(edge_x-.151,0,-.472,.162,width-3.517,.258,'hk_lining')
            a.box(edge_x-.06,0,-.502,.047,width-3.826,.049,'hk_route')
            a.pane([(edge_x-.038,-width*.5+1.694,.176),(edge_x-.038,width*.5-1.694,.176),
                    (edge_x-.038,width*.5-1.694,1.036),(edge_x-.038,-width*.5+1.694,1.036)],'hk_cabin_pane')
        else:
            # Clear centre line, tactile return and two separate side aisles.
            a.box(11.17,0,.014,47.348,8.314,.026,'hk_paving')
            for j in range(20):
                x=-10.66+2.259*j
                a.box(x,0,.032,.031,8.221,.014,'hk_slate')
            for k in (-1,1):
                a.box(10.41,11.589*k,.013,44.873,7.434,.024,'hk_paving')
                for v in (1.214,2.639,3.834):
                    a.box(10.96,v*k,.033,46.693,.044,.013,'hk_linen')
                a.box(12.043,8.609*k,.028,43.465,.139,.023,'hk_linen')
                for x in (-4.1,5.14,13.34,21.31):
                    _wait_seats(a.sub(x,2.412*k,.028,pi if k>0 else 0),'hk_fabric')
                for x in (9.214,17.442,25.822):
                    a.box(x,6*k,8.111,.265,4.177,1.142,'hk_seal')
                    a.box(x+.149,6*k,7.579,.067,4.03,.104,'hk_guidance')
                    d=a.sub(x+.155,6*k,8.138,pi/2)
                    digits(d,0,0,0,'0'+('1' if k>0 else '2'),.697,'hk_route')
                    for off in (-1.763,1.763):
                        a.box(x,6*k+off,9.396,.123,.116,1.69,'hk_roof')
                # Each ticket bay gets a backlit fascia, counter and cashier screen.
                for j in range(7):
                    x=-9.4+5.73*j
                    n=a.sub(x,13.198*k,0,pi if k<0 else 0)
                    if not rich:
                        n.box(0,0,.576,4.314,1.371,1.151,'hk_bearing')
                        n.box(0,0,1.181,4.414,1.497,.121,'hk_lining')
                        n.box(0,.586,2.447,4.349,.165,2.561,'hk_panel')
                    n.box(0,-1.145 if rich else -.741,1.04,3.626,.098,.519,'hk_breeze')
                    n.box(0,.233,2.758,3.311,.123,.911,'hk_menu')
                    for b in (-1,1):
                        n.box(b*.764,.147,2.941,1.264,.066,.139,'hk_bearing')
                        n.box(b*.764,.15,2.64,1.043,.066,.079,'hk_sea')
                    n.box(0,.074,3.192,3.445,1.491,.122,'hk_lining')
                    n.box(0,-.437,3.114,3.114,.189,.056,'hk_diffuser')
                    for b in (-1,1):
                        n.box(b*1.625,.714,2.116,.107,.142,2.142,'hk_satin')
            a.box(-11.91,0,4.392,.451,8.591,7.952,'hk_bearing')
            a.box(-11.67,0,4.594,.127,7.901,5.143,'hk_banner')
            for k in (-1,1):
                a.box(-11.563,1.826*k,4.813,.059,3.354,3.269,'hk_menu')
                a.box(-11.496,1.826*k,5.887,.042,2.953,.28,'hk_sea')
    if rich:
        g.cam('05.Central.TrackDeck',(1.786,2.106,floor+1.635),(39.61,5.84,floor+2.914),26)
    else:
        g.cam('05.MidLevels.Harbour',(34.153,-10.257,floor+1.708),(164.985,-1.241,floor-21.108),30)


def terminus(g,key,floor,base,top,rich,data=None):
    """Station faces +X. The aperture is clear to x=-12 rather than painted on a mass."""
    g.group('05.'+key+'.Tower')
    office(g,base,floor-18.4,54,55,6,False,'hk_panel',3.96)
    office(g,floor+11.5,top,54,55,6,True,'hk_lipposhadow',3.96)
    g.box(-19.6,0,floor-3.4,14.8,42,30.1,'hk_panel')
    # Side piers, continuous rear wall, riveted surround and exposed diagonal braces.
    a=g.sub(0,0,floor)
    for side in (-1,1):
        a.box(0,20.3*side,-3.48,53.94,10.36,30.05,'hk_panel')
        a.box(-1.15,26.4*side,-3.52,44.31,1.69,30.09,'hk_satin')
        a.box(24.44,15.52*side,5.5,5.89,.82,11.2,'hk_saffron')
        a.beam((27.1,15.46*side,5.73),(27.1,9.99*side,11.42),1.45,1.19,'hk_copper')
        a.beam((26.9,15.86*side,6.71),(26.9,10.51*side,11.95),1.44,.82,'hk_gunmetal')
        a.box(27.53,15.63*side,2.84,.94,1.68,5.88,'hk_copper')
        for i in range(6):
            x=-10.2+i*6.91
            a.box(x,15.11*side,5.67,.58,.81,11.36,'hk_chrome')
            a.beam((x,15*side,6.25),(x,10.31*side,10.94),.46,.56,'hk_gunmetal')
        # Rain screens extend up and down the bare concrete shear webs.
        for i in (-1,1):
            z=12.4 if i==1 else -47.8
            a.box(27.14,16.72*side,z+14,.56,8.46,28.05,'hk_gunmetal')
            for j in range(2):
                t=z+12.7*j
                a.beam((27.61,12.81*side,t),(27.61,20.61*side,t+11.8),.64,3.42,'hk_jade')
                a.beam((27.97,12.81*side,t),(27.97,20.61*side,t+11.8),.12,.126,'hk_copper')
    a.box(27.31,0,11.52,.98,31.73,2.45,'hk_panel')
    a.box(27.86,-5.4,11.28,.19,14.5,.27,'hk_redlit')
    a.box(27.86,4.92,11.28,.19,5.53,.27,'hk_guidance')
    b=a.sub(31.878,18.874,8.297,pi/2)
    b.box(0,0,0,9.38,.48,9.27,'hk_gunmetal')
    digits(b,0,-.33,0,'45' if rich else '36',6.49,'hk_ivory')
    b.box(0,-.32,-5.42,7.1,.36,1.54,'hk_seal')
    b.box(0,-.55,-4.72,6.87,.11,.145,'hk_redlit')
    arrow(b,0,-.59,-5.51,.82,1)
    for k in (-1,1):
        b.box(1.87*k,-.565,-5.494,2.14,.079,.097,'hk_guidance')
    g.group('05.'+key+'.Transfer')
    for i in range(4):
        z=-6*i
        width=32.5-i*3.36
        depth=47.9-i*1.37
        if i:
            a.slab(cut(depth,width,1.68,-12.8+depth/2,0),z-.72,z,'hk_apron')
            a.box(depth-13.05,0,z-.49,1.062,width-3.44,.46,'hk_band')
        else:
            # Actual lowered running troughs beneath the projecting gondola
            # bases. The platform nosings and the inlet fascia stop at both.
            a.slab(cut(depth,width,1.68,-12.8+depth/2,0),-1.13,-.84,'hk_seal')
            a.box(11.15,0,-.42,47.9,8.62,.84,'hk_apron')
            a.box(34.98,0,-.49,.53,8.62,.46,'hk_band')
            for side in (-1,1):
                n=a.sub(0,0)
                strip=[(-12.8,7.69),(35.1,7.69),(35.1,14.57),(33.42,16.25),
                       (-11.12,16.25),(-12.8,14.57)]
                n.slab([(x,y*side) for x,y in strip],-.84,0,'hk_apron')
                n.box(34.98,11.13*side,-.49,.53,6.86,.46,'hk_band')
                for t in (4.304,7.696):
                    n.box(11.15,t*side,-.087,47.9,.046,.174,'hk_chrome')
                    n.box(11.15,t*side,-.244,47.9,.043,.069,'hk_redlit')
        if i:
            railing(a,(depth-12.8,-width*.5+1.69,z),(depth-12.8,width*.5-1.69,z))
            # The previous full-width sheet crossed the narrower decks.
            # End the two leaves at the real slab edge, with an open centre.
            for side in (-1,1):
                limit=width*.5-.146
                a.box(7.39,side*(limit+1.692)*.5,z+2.621,.17,limit-1.692,5.274,'hk_smoke')
                bays=ceil((limit-1.692)/2.9)
                for p in range(bays+1):
                    t=1.692+(limit-1.692)*p/bays
                    a.box(7.502,t*side,z+2.61,.19,.149,5.27,'hk_chrome')
            a.box(7.39,0,z+4.283,.192,3.391,2.017,'hk_panel')
            a.box(7.425,0,z+3.211,.238,3.413,.148,'hk_guidance')
            for y in range(-int(width*.5-1.27),int(width*.5-1.27)+1,3):
                a.box(4.02,y,z+4.62,.36,2.42,.29,'light')
                a.box(21.67,y,z+5.17,7.12,.119,.21,'amber')
        else:
            for y1,y2 in [(-14,-8.31),(-3.69,3.69),(8.31,14)]:
                railing(a,(35.1,y1,z),(35.1,y2,z),1.2,rich,'hk_satin')
            for side in (-1,1):
                if side>0:
                    railing(a,(27.15,15.91,z),(28.171,15.91,z))
                    railing(a,(30.932,15.91,z),(33.62,15.91,z))
                else:
                    railing(a,(27.15,15.91*side,z),(33.62,15.91*side,z))
                for j in range(2):
                    y=6*side+(j*2-1)*1.81
                    a.box(15.41,y,.028,37.66,.28,.053,'hk_service')
                    for x in (14.8,21.1,27.4,33.7):
                        a.box(x,y,.59,.13,.17,1.13,'hk_chrome')
                        a.box(x,y,1.15,.19,.24,.115,'hk_redlit')
        for y in (-11.31,0,11.31):
            if i and i<3:
                a.beam((25.4,y,z-4.58),(depth-14.54,y,z-.71),.49,.68,'hk_band')
    a.box(6.87,0,11.05,39.8,30.28,1.12,'hk_gunmetal')
    for i in range(7):
        x=-9.4+i*5.73
        a.box(x,0,10.18,.71,30.29,.92,'hk_roof')
        for y in (-12,-6,0,6,12):
            a.box(x,y,9.62,.37,4.26,.25,'light' if y%12==0 else 'amber')
        if rich:
            for side in (-1,1):
                a.box(x,side*13.2,1.01,3.97,2.11,1.91,'hk_copper')
                a.box(x,side*13.2,2.07,4.18,2.36,.23,'hk_ivory')
                a.box(x,side*13.2,3.73,4.82,2.48,.88,'hk_seal')
                a.box(x,side*11.92,3.74,3.53,.168,.139,'hk_guidance')
                for j in (-1,1):
                    a.box(x+j*1.93,side*13.96,1.95,.13,.13,3.61,'hk_chrome')
    for side in (-1,1):
        y=6*side
        a.box(7.29,y,8.86,36.43,2.17,.41,'hk_gunmetal')
        for j in range(4):
            x=-6.31+9.49*j
            a.box(x,y,9.33,.25,.38,.91,'hk_chrome')
            a.box(x,y,8.41,.35,2.84,.61,'hk_panel')
            for k in (-1,1):
                wheel(a,x,y+.52*k,6.103,.28,.29,rich)
                a.box(x,y+1.276*k,7.141,.245,.196,2.228,'hk_service')
                a.rod((x,y+.5*k,6.103),(x,y+1.41*k,6.103),.103,'hk_satin')
        for k in (-1,1):
            a.rod((-11.86,y+.52*k,6.46),(27.01,y+.52*k,6.46),.081,'hk_gunmetal')
        a.rod((-11.86,y,6.08),(27.01,y,6.08),.061,'hk_seal')
        a.box(-11.78,y,6.43,1.48,4.58,3.33,'hk_roof')
    g.group('05.'+key+'.ExteriorLifts')
    shaft(g.sub(26.98,-18.93,0,pi*.5),base+2.1,floor+26.32,
          [floor-51.8,floor-12.2,floor+7.1],False)
    _shelley_access(g,key,floor,base,rich,data)
    _station_fit(g,key,floor,rich)

def shelley(s,data=None):
    d=hypot(505,500)
    g=Site(s,-225,-255,0,atan2(-500,-505))
    terminus(g,'Central',206,2,276,True,data)
    terminus(g.sub(d,0,0,pi),'MidLevels',302,0,357,False,data)
    _ropedock(g.sub(0,0,206),'Central',14)
    _ropedock(g.sub(d,0,302,pi),'MidLevels',15)
    span=d-54
    # Lowest rope point is Central, as the rise exceeds four times the 19m sag.
    def height(x):
        r=(x-27)/span
        return 206+96*r-76*r*(1-r)
    def grade(x):
        return (20+152*(x-27)/span)/span
    cabins=[(78,6),(172,-6),(261,6),(348,-6),(446,6),(536,-6),(635,6),(34,-6)]
    g.group('05.Ropeway.Catenary')
    for y in (-6,6):
        for offset,z,radius in [(-.52,6.46,.088),(.52,6.46,.088),(0,6.08,.064)]:
            # Sample at each physical bogie, so the rope under its wheels follows
            # exactly the same ordinate as the hanger rather than a coarse chord.
            knots=sorted(set([27+i*span/72 for i in range(73)]+[c for c,t in cabins if t==y]))
            for x,u in zip(knots,knots[1:]):
                g.rod((x,y+offset,height(x)+z),(u,y+offset,height(u)+z),radius,'hk_gunmetal',7)
    for i,(x,y) in enumerate(cabins):
        g.group('05.Gondola.'+str(i+6).zfill(2))
        gondola(g.sub(x,y,height(x)),grade(x),6+i,i==0)
    z=height(78)
    # Separate camera for the doorway lintel and a second for the complete span.
    g.cam('05.Shelley.06',(89.4,16.14,z+4.245),(75.8,10.421,z+2.725),27)
    g.cam('05.Central.45F',(65.2,-13.41,215.5),(25.56,1.2,209.4),31)
    g.cam('05.Shelley.Line',(411.2,-510.8,477.6),(d*.5,0,210.1),28)

def _ropedock(a,key,num):
    """Local station X points down the line. Boarding from the outer hall
    and alighting to the island are both level, behind the running slots.
    """
    label='05.'+key+'.EndCrossing'
    a.group(label)
    # Cross both slots beyond the last working roller (x=-6.31), below
    # the return heads. A traveller can change sides with both cars away.
    for side in (-1,1):
        q=a.sub(0,6*side)
        q.box(-10.1,0,-.429,4.2,3.38,.822,'hk_apron')
        q.box(-10.1,0,-.002,4.192,3.339,.048,'hk_paving')
        for x in (-11.416,-10.373,-9.33,-8.287):
            q.box(x,0,.024,.022,3.328,.009,'hk_slate')
        for y in (-1.69,1.69):
            q.box(-10.1,y,.012,4.191,.116,.024,'hk_milled')
        railing(q,(-8.086,-1.705,.024),(-8.086,1.705,.024),1.174,True,'hk_milled')
        q.box(-8.142,0,.173,.106,3.375,.249,'hk_bearing')
        q.box(-8.201,0,.202,.038,3.316,.066,'hk_route')
        # Deck-edge fenders and the powered stop share the end of the trough.
        for y in (-.958,.958):
            q.box(-7.896,y,-.259,.202,.408,1.168,'hk_bearing')
            q.beam((-7.928,y,.059),(-7.529,y,-.817),.189,.183,'hk_panel')
            q.rod((-7.871,y,.162),(-7.552,y,.162),.074,'hk_milled')
            q.rod((-7.614,y,.162),(-7.482,y,.162),.162,'hk_bumper')
        q.box(-7.976,0,6.468,.249,1.525,.193,'hk_bearing')
        for y in (-.52,.52):
            q.rod((-8.197,y,6.46),(-7.623,y,6.46),.186,'hk_bumper')
            q.rod((-7.623,y,6.46),(-7.535,y,6.46),.259,'hk_service')
    a.box(-9.302,0,.023,.261,21.59,.029,'hk_linen')
    for x in (-9.384,-9.302,-9.22):
        a.box(x,0,.043,.023,21.568,.013,'hk_service')
    a.box(-9.312,0,4.986,.372,20.842,.381,'hk_bearing')
    for k in (-1,1):
        a.box(-9.312,k*9.994,7.563,.106,.151,5.142,'hk_satin')
        a.box(-9.312,k*5.381,4.773,.179,9.408,.067,'hk_route')
        a.box(-9.095,k*5.518,4.976,.083,5.211,.064,'hk_service')

    # A stopped, detachable, low-floor car under the straight 6.46 m ropes.
    # The moving fleet still uses the sagged section outside the tower.
    g=a.sub(8.60,6)
    tag='05.Gondola.'+str(num)
    g.group(tag+'.Underframe')
    pan=cut(6.25,3.12,.5)
    glass=cut(5.72,2.77,.43)
    g.loft([(-.38,cut(5.22,2.45,.41)),(-.28,cut(5.68,2.62,.44)),(-.041,pan)],'hk_lacquer')
    g.slab(cut(5.1,2.07,.24),-.51,-.365,'hk_gunmetal')
    g.slab(pan,-.041,.028,'hk_lining')
    for j in (-1,1):
        g.box(0,j*.986,-.512,4.677,.16,.119,'hk_bearing')
        for t in range(8):
            g.box((t-3.5)*.537,j*.819,-.522,.122,.217,.096,'hk_milled')
    g.group(tag+'.Glazing')
    for i,(p,t) in enumerate(zip(pan,glass)):
        q=pan[(i+1)%8]
        v=glass[(i+1)%8]
        g.beam((*p,.033),(*p,.683),.082,.079,'hk_maroon')
        g.beam((*p,.664),(*t,2.628),.092,.092,'hk_seal')
        if i in (0,4):
            continue
        edge(g,p,q,.309,.088,.563,'hk_lacquer')
        edge(g,p,q,.636,.105,.097,'hk_ivory')
        g.pane([(*p,.68),(*q,.68),(*v,2.61),(*t,2.61)],'hk_cabin_pane')
    for sign in (-1,1):
        n=g.sub(0,0,0,pi if sign==1 else 0)
        n.group(tag+'.Shell')
        n.beam((3.127,0,.65),(2.864,0,2.613),.069,.089,'hk_bearing')
        n.box(3.171,0,.649,.04,1.573,.041,'hk_route')
        n.box(0,-1.455,2.449,2.46,.174,.313,'hk_maroon')
        n.box(0,-1.558,2.456,2.111,.074,.194,'hk_seal')
        n.box(0,-1.602,2.463,1.589,.018,.048,'hk_guidance')
        n.box(0,-1.33,2.436,1.896,.092,.21,'hk_bumper')
        n.box(0,-1.279,2.417,1.613,.027,.057,'hk_route')
        for k in (-1,1):
            n.box(k*1.874,-1.519,.309,1.512,.082,.565,'hk_lacquer')
            n.box(k*1.873,-1.522,.635,1.509,.104,.097,'hk_ivory')
            n.pane([(k*1.115,-1.56,.68),(k*2.625,-1.56,.68),
                    (k*2.43,-1.385,2.61),(k*1.115,-1.385,2.61)],'hk_cabin_pane')
            n.box(k*1.111,-1.518,.361,.103,.121,.68,'hk_bearing')
            n.beam((k*1.111,-1.517,.665),(k*1.111,-1.37,2.61),.099,.101,'hk_bearing')
            n.box(k*1.057,-1.423,1.189,.053,.069,2.257,'hk_service')
            n.rod((k*1.209,-1.293,.197),(k*1.209,-1.293,1.91),.027,'hk_milled')
            for z in (.205,1.891):
                n.rod((k*1.209,-1.296,z),(k*1.209,-1.478+.082*max(z-.68,0),z),
                      .027,'hk_milled')
            n.box(k*1.886,-1.427,2.449,1.496,.153,.119,'hk_bearing')
            n.box(k*1.894,-1.403,2.371,1.404,.176,.056,'hk_milled')
        n.group(tag+'.SlidingDoors')
        # Plug leaves are completely outside the 2.06 m opening.
        for k in (-1,1):
            x=k*1.631
            n.box(x,-1.602,.353,1.112,.064,.601,'hk_lacquer')
            n.box(x,-1.603,.652,1.126,.071,.079,'hk_ivory')
            n.box(x,-1.486,2.271,1.112,.087,.124,'hk_bearing')
            n.box(x,-1.61,.075,1.129,.073,.085,'hk_milled')
            n.box(x,-1.641,.259,.226,.024,.061,'hk_bumper')
            n.box(x,-1.646,.268,.154,.023,.023,'hk_milled')
            n.pane([(x-.518,-1.604,.681),(x+.518,-1.604,.681),
                    (x+.518,-1.481,2.212),(x-.518,-1.481,2.212)],'hk_vitrine')
            for edge_sign in (-1,1):
                u=x+edge_sign*.529
                n.beam((u,-1.604,.666),(u,-1.486,2.246),.069,.059,'hk_seal')
                n.box(u,-1.603,.349,.059,.084,.598,'hk_bumper')
                n.box(x+edge_sign*.33,-1.473,2.349,.106,.112,.083,'hk_milled')
            n.beam((x-.356,-1.562,1.146),(x+.356,-1.562,1.146),.019,.033,'hk_linen')
            n.beam((x-.356,-1.557,1.214),(x+.356,-1.557,1.214),.017,.024,'hk_linen')
        n.group(tag+'.Gangplates')
        # Platform stripe begins at |y|=1.670 with top +.0545. Bridge the
        # gap to within 5 mm, sloping from +.028 cabin floor to +.052.
        n.s.loft([[n.p(x,y,z+offset) for x,y,z in
                   ((-1.014,-1.665,.052),(1.014,-1.665,.052),
                    (1.014,-1.541,.028),(-1.014,-1.541,.028))]
                  for offset in (-.057,0.)],'hk_milled')
        for t in (.028,.061,.094):
            n.box(0,-1.541-t,.028+.19355*t,1.976,.014,.007,'hk_bumper')
        n.box(0,-1.407,.031,2.041,.181,.009,'hk_satin')
        n.box(0,-1.285,.036,2.047,.049,.012,'hk_service')
        for k in (-1,1):
            n.box(.807*k,-1.401,-.163,.171,.387,.132,'hk_bearing')
            n.beam((.807*k,-1.367,-.177),(.807*k,-1.603,-.019),.072,.06,'hk_milled')

        n.group(tag+'.Passengers')
        # End bench and inset corner seat leave the transverse route clear.
        n.box(2.472,0,.208,.627,1.812,.362,'hk_bearing')
        n.box(2.142,0,.192,.043,1.693,.042,'hk_menu')
        for j in (-1,1):
            n.slab(cut(.637,.847,.077,2.441,j*.442),.364,.496,'hk_wine')
            n.slab(cut(.154,.836,.062,2.719,j*.442),.492,1.119,'hk_breeze')
            n.box(2.632,.442*j,1.039,.043,.76,.086,'hk_fabric')
            n.rod((2.082,j*.907,.701),(2.698,j*.907,.701),.031,'hk_milled')
            for x in (2.141,2.672):
                n.rod((x,j*.907,.331),(x,j*.907,.701),.023,'hk_milled')
        n.rod((1.488,-.919,.028),(1.488,-.919,2.567),.031,'hk_service')
        n.rod((1.488,-.919,.028),(1.488,-.919,.072),.071,'hk_milled')
        n.rod((1.488,-.919,2.258),(1.488,.926,2.258),.029,'hk_milled')
        n.rod((1.488,.917,2.235),(1.488,.917,2.567),.029,'hk_milled')
        for j in (-1,0,1):
            y=j*.534
            n.box(1.488,y,2.149,.038,.048,.219,'hk_bumper')
            for k in (-1,1):
                n.rod((1.488,y,2.041),(1.488,y+.084*k,1.903),.016,'hk_linen',6)
            n.rod((1.488,y-.084,1.903),(1.488,y+.084,1.903),.018,'hk_linen',6)
        n.box(1.281,-1.356,1.264,.159,.081,.431,'hk_seal')
        n.box(1.281,-1.302,1.329,.116,.032,.149,'hk_guidance')
        n.box(1.281,-1.302,1.151,.078,.032,.061,'hk_route')
        n.box(0,-.923,2.497,4.601,.227,.118,'hk_bearing')
        n.box(0,-.923,2.426,4.334,.144,.036,'hk_route')
        n.box(1.948,-1.367,2.787,.627,.121,.389,'hk_seal')
        digits(n,1.948,-1.441,2.795,str(num),.279,'hk_guidance')
        n.box(0,-.781,3.042,3.869,.537,.157,'hk_roof')
        for j in (-1,1):
            n.box(1.599*j,-.914,3.144,1.462,.389,.163,'hk_bearing')
            for i in range(9):
                n.box(1.599*j+(i-4)*.141,-.914,3.232,.058,.345,.051,'hk_milled')
    g.group(tag+'.Roof')
    g.slab(cut(5.53,2.653,.418),2.526,2.608,'hk_lining')
    g.slab(cut(5.78,2.81,.44),2.605,2.714,'hk_maroon')
    g.loft([(2.71,cut(5.78,2.81,.44)),(2.984,cut(5.31,2.55,.41)),
            (3.034,cut(5.22,2.45,.41))],'hk_satin')
    g.box(0,0,2.509,4.318,.461,.072,'hk_seal')
    for i in range(5):
        g.box(0,(i-2)*.085,2.467,4.237,.035,.029,'hk_milled')
    g.s.station_lights.append((tag+'.Interior',g.p(0,0,2.368),(3.418,1.422),
                               63.,(.947,.981,1.)))
    g.group(tag+'.RunningGear')
    # Tread tangent to straight station ropes (81 mm radius, 7 mm
    # smaller than the outer anticorrosion sleeve on the open span).
    _rope_mount(g.sub(0,0,-.008),0.,True)
    if num==14:
        a.cam('05.Central.Boarding',(10.531,11.096,1.553),(7.381,4.826,1.343),25)

# --- 04  Exchange Square / IFC. Orthogonal shafts, graded rail, turning disk.

def ledge(g,start,end,y,z,width,glass=False):
    mid=(start+end)*.5
    span=end-start
    g.box(mid,y,z-.41,span,width,.82,'hk_apron')
    n=ceil(span/4.21)
    step=span/n
    for k in (-1,1):
        t=y+k*(width*.5-.13)
        g.box(mid,t,z-1.18,span,.39,1.3,'hk_gunmetal')
        g.box(mid,t,z-1.81,span,.77,.18,'hk_band')
        if glass:
            g.box(mid,t,z+1.8,span,.065,3.53,'hk_smoke')
            g.box(mid,t,z+3.39,span,.52,.33,'hk_chrome')
        elif k==1 and start < 55.5 < 61.2 < end:
            for l,r in ((start,55.5),(61.2,end)):
                railing(g,(l,t,z),(r,t,z),1.38,True,'hk_chrome')
        else:
            railing(g,(start,t,z),(end,t,z),1.38,True,'hk_chrome')
        for j in range(n):
            x=start+j*step
            g.box(x,t,z-1.002,.2,.56,1.74,'hk_roof')
            if glass:
                g.box(x,t,z+1.72,.147,.178,3.54,'hk_roof')
                g.box(x+step*.5,t,z+1.16,step,.15,.085,'hk_chrome')
            elif j%2==0:
                g.box(x+step*.5,t,z-1.93,step*.52,.13,.113,'amber')
    for j in range(n):
        x=start+j*step
        g.box(x,y,z-1.49,.4,width,.54,'hk_panel')
        if glass:
            g.box(x+step*.5,y,z+3.32,step*.77,.24,.11,'light')
        else:
            g.box(x,y,z+.006,.042,width,.013,'hk_roof')
    if glass:
        g.box(mid,y,z+3.79,span,width+.48,.5,'hk_band')

def guideway(g,x0,x1,y,z,rise):
    def zag(a):
        return z+(a-x0)*rise
    def pair(t,a,b,w,h,m):
        g.beam((x0,t,z+a),(x1,t,zag(x1)+b),w,h,m)
    pair(y,-2.17,-2.17,3.04,1.28,'hk_seal')
    pair(y,-2.931,-2.931,3.7,.28,'hk_gunmetal')
    pair(y,-1.36,-1.36,2.21,.31,'hk_roof')
    for k in (-1,1):
        pair(y+k*1.62,-2.02,-2.02,.31,.93,'hk_lacquer')
        pair(y+k*1.67,-2.58,-2.58,.352,.12,'hk_maroon')
        pair(y+k*.97,-1.51,-1.51,.331,.31,'hk_copper')
        pair(y+k*.97,-1.27,-1.27,.193,.21,'hk_chrome')
        pair(y+k*1.44,-1.29,-1.29,.11,.102,'hk_ice')
        pair(y+k*1.828,-2.03,-2.03,.081,.121,'hk_satin')
    n=ceil((x1-x0)/3.36)
    for j in range(n+1):
        x=x0+j*(x1-x0)/n
        a=zag(x)
        g.box(x,y,a-2.88,.42,3.89,.352,'hk_roof')
        for k in (-1,1):
            g.box(x,y+1.71*k,a-2.096,.28,.393,1.46,'hk_maroon')
            g.box(x,y+1.92*k,a-2.27,.157,.096,.238,'hk_satin')
            if j%2==1:
                g.beam((x-.64,y+1.57*k,a-3.163-.64*rise),(x+.64,y+1.57*k,a-3.163+.64*rise),.124,.102,'amber')
        if j%3==0:
            g.box(x,y,a-3.183,.72,2.55,.39,'hk_panel')

def _pivot_plant(n):
    """Bearing race, divided bolt circle, valve island and a cantilever service walk."""
    n.group('04.Exchange.TurntableService')
    def loop(r,z,h,w,m,count=40):
        for i in range(count):
            a=2*pi*i/count
            t=2*pi*(i+1)/count
            n.beam((r*cos(a),r*sin(a),z),(r*cos(t),r*sin(t),z),w,h,m)
    for r,z,h,w,m in (
        (4.207,-6.441,.145,.157,'hk_satin'),(5.346,-4.921,.142,.211,'hk_bearing'),
        (6.028,-3.887,.187,.166,'hk_milled'),(4.281,-2.891,.177,.521,'hk_gunmetal'),
        (4.447,-2.786,.081,.088,'hk_satin'),(4.121,-2.786,.081,.088,'hk_milled'),
        (3.676,-2.885,.179,.354,'hk_panel'),(2.996,-2.914,.112,.247,'hk_bearing')):
        loop(r,z,h,w,m)
    for i in range(32):
        a=n.sub(0,0,0,i*pi/16.)
        a.rod((4.287,0,-2.81),(4.287,0,-2.711),.103,'hk_satin',6)
        if abs(sin(pi*i/16.))<.595:
            continue
        a.box(3.399,0,-2.801,.488,.121,.179,'hk_roof')
        a.box(3.466,0,-2.672,.241,.084,.114,'hk_milled')
        if i%2:
            a.rod((5.042,0,-2.991),(5.042,0,-2.861),.142,'hk_seal',12)
            a.rod((5.042,0,-2.864),(5.042,0,-2.788),.084,'hk_chrome',6)
    for k in (-1,1):
        # The lateral saddle and paired pin heads carry the split beams.
        for x in (3.21*k,):
            n.box(x,4.478,-2.64,1.372,1.585,.572,'hk_roof')
            n.box(x,4.478,-2.266,1.218,1.492,.19,'hk_seal')
            n.box(x,4.478,-2.069,1.493,1.671,.212,'hk_bearing')
            n.rod((x,3.676,-1.772),(x,5.304,-1.772),.393,'hk_gunmetal',14)
            n.rod((x,3.489,-1.772),(x,3.701,-1.772),.282,'hk_milled',12)
            for i in range(6):
                a=i*pi/3.
                b=x+.22*cos(a)
                t=-1.772+.22*sin(a)
                n.rod((b,3.431,t),(b,3.492,t),.048,'hk_seal',6)
            for z in (1.57,2.87,5.717,8.813):
                n.box(x,4.479,z,1.153,1.654,.283,'hk_roof')
                n.box(x,3.637,z,.875,.058,.076,'hk_milled')
        n.beam((2.352*k,-6.892,-3.168),(1.271*k,-3.291,-6.936),.369,.415,'hk_panel')
        n.beam((2.352*k,-6.892,-3.168),(3.852*k,-3.194,-4.913),.246,.343,'hk_roof')
        n.box(k*2.511,-6.712,-3.294,.217,2.842,.446,'hk_panel')
    n.box(0,-6.882,-3.142,5.483,1.963,.261,'hk_roof')
    n.box(0,-7.841,-3.251,5.692,.246,.413,'hk_panel')
    for i in range(19):
        n.box(-2.521+i*.281,-7.041,-2.994,.209,1.411,.066,'hk_bearing')
    for k in (-1,1):
        railing(n,(k*2.618,-7.711,-3.018),(k*2.618,-5.992,-3.018),1.051,False,'hk_roof')
    railing(n,(-2.618,-7.711,-3.018),(2.618,-7.711,-3.018),1.051,False,'hk_satin')
    for i in range(4):
        x=-1.76+i*1.172
        n.box(x,-6.297,-2.509,.873,.572,.983,'hk_gunmetal')
        n.box(x,-6.595,-2.494,.747,.051,.863,'hk_bearing')
        for j in range(4):
            n.box(x,-6.628,-2.723+.097*j,.593,.047,.037,'hk_seal')
        for k in (-1,1):
            n.box(x+k*.144,-6.651,-2.271,.108,.072,.089,'hk_guidance' if k>0 else 'hk_redlit')
        n.rod((x,-6.392,-3.291),(x,-5.486,-4.114),.078,'hk_milled')
    for k in (-1,1):
        for l in (-1,1):
            # Accessible orbits avoid the transverse and inclined car clearance.
            n.box(1.432*k,3.165*l,-2.527,1.654,.866,.768,'hk_gunmetal')
            n.box(1.432*k,3.165*l,-2.101,1.755,.951,.121,'hk_milled')
            for xoff in (-.59,.59):
                n.rod((1.432*k+xoff,3.165*l,-2.05),(1.432*k+xoff,3.165*l,-1.959),.084,'hk_seal',6)
            n.box(1.432*k,3.617*l,-2.477,1.249,.061,.11,'hk_route')


def bearing(g,x,z):
    # A rotating transfer table seats the horizontal end of both feeder lines.
    n=g.sub(x,0,z)
    for lo,hi,r,m in [(-7.8,-6.94,3.48,'hk_panel'),(-6.94,-5.2,4.22,'hk_gunmetal'),
                      (-5.2,-4.64,5.4,'hk_satin'),(-4.64,-3.56,6.02,'hk_roof'),
                      (-3.56,-3.25,6.29,'hk_service'),(-3.25,-2.98,6.47,'hk_satin')]:
        n.rod((0,0,lo),(0,0,hi),r,m,36)
    for i in range(24):
        a=n.sub(0,0,0,i*pi/12)
        a.box(5.41,0,-2.932,1.65,.169,.153,'hk_panel')
        a.rod((5.72,0,-2.983),(5.72,0,-2.737),.145,'hk_chrome',6)
        a.box(4.67,0,-5.94,1.09,.73,1.68,'hk_panel')
        if i%4==0:
            a.box(4.69,0,-6.293,1.76,1.19,1.66,'hk_roof')
            a.box(5.64,0,-6.19,.16,.42,.226,'amber')
        if abs(sin(pi*i/12))>.43:
            a.box(6.25,0,-2.386,.092,.098,1.21,'hk_service')
            for h in (-2.38,-1.79):
                a.beam((6.25,0,h),(6.25*cos(pi/12),6.25*sin(pi/12),h),.083,.081,'hk_service')
    for side in (-1,1):
        n.box(3.21*side,4.48,4.47,.85,1.31,15.92,'hk_gunmetal')
        n.beam((3.21*side,4.48,6.17),(9.6*side,4.48,12.31),.64,.61,'hk_panel')
        n.beam((3.21*side,4.48,-2.86),(2.42*side,7.63,12.032),.491,.61,'hk_satin')
        n.box(3.21*side,4.48,2.24,1.23,1.86,.79,'hk_copper')
        n.box(3.21*side,3.82,5.843,.143,.08,6.23,'light')
    _pivot_plant(n)

def terrace(g):
    g.group('04.Exchange.Terrace')
    a=g.sub(0,0,112)
    p=[(45.83,9.107),(68.21,9.107),(68.21,18.675),
       (66.732,20.153),(47.308,20.153),(45.83,18.675)]
    a.slab(p,-.84,0,'hk_apron')
    for j in range(1,len(p)):
        u,v=p[j],p[(j+1)%len(p)]
        edge(a,u,v,-.64,.22,.523,'hk_roof')
        railing(a,(*u,0),(*v,0),1.24,True,'hk_satin')
    for x in (47.281,53.034,58.787,64.54,67.281):
        a.box(x,11.63,-1.092,.461,15.1,.572,'hk_gunmetal')
        a.beam((x,5.96,-1.12),(x,9.038,-6.46),.46,.523,'hk_panel')
        a.beam((x,9.038,-6.46),(x,18.74,-1.101),.497,.506,'hk_band')
        a.box(x,9.038,-3.71,.539,.578,5.61,'hk_panel')
        a.box(x,17.6,-1.43,.245,1.056,.152,'amber')
    for y in (9.057,17.82):
        a.box(56.91,y,-1.14,21.88,.55,.57,'hk_roof')
    a.box(56.93,9.04,-6.21,20.62,.45,.565,'hk_panel')
    # Tea room behind the clear walkway, with a service counter and plant roof.
    c=a.sub(51.86,15.8)
    c.box(0,2.354,1.68,8.71,.184,3.36,'hk_panel')
    c.box(0,0,3.523,9.33,5.86,.425,'hk_roof')
    c.box(0,0,3.746,8.55,5.11,.121,'hk_gunmetal')
    c.box(0,-2.776,3.255,9.06,.154,.086,'light')
    c.box(0,-1.793,.533,7.62,.902,1.066,'hk_copper')
    c.box(0,-1.793,1.081,7.89,1.154,.133,'hk_chrome')
    for y in (-.57,.82):
        c.box(0,y,3.251,7.41,.13,.187,'light')
    for k in (-1,1):
        c.box(4.26*k,.13,1.67,.105,4.63,3.34,'hk_vitrine')
        for y in (-2.13,.12,2.36):
            c.box(4.26*k,y,1.663,.126,.13,3.351,'hk_chrome')
        c.box(1.926*k,-2.14,2.733,3.691,.108,1.047,'hk_vitrine')
        c.box(1.926*k,1.544,1.305,3.525,.67,2.611,'hk_saffron')
        for i in range(3):
            c.box(1.926*k,1.146,.701+i*.624,3.479,.562,.095,'hk_chrome')
    for x in (-3.99,-2.03,0,2.03,3.99):
        c.box(x,-2.14,1.704,.162,.164,3.408,'hk_band')
    for x in (-2.9,-1.28):
        c.rod((x,1.43,3.79),(x,1.43,5.751),.611,'hk_chrome',18)
        c.rod((x,1.43,5.745),(x,1.43,5.829),.655,'hk_gunmetal',18)
        for h in (4.093,5.37):
            c.rod((x,1.43,h),(x,1.43,h+.088),.639,'hk_satin',18)
    c.box(1.724,.54,4.26,3.311,2.24,1.07,'hk_band')
    fins(c,1.724,.54,4.831,13,3.206,.158)
    for j in range(6):
        u=48.933+j*1.174
        a.rod((u,12.419,0),(u,12.419,.69),.047,'hk_gunmetal')
        a.rod((u,12.419,.692),(u,12.419,.8),.252,'wood',12)
    for x,y in ((58.23,16.99),(61.72,17.78),(65.42,16.31),(63.54,12.43)):
        n=a.sub(x,y)
        n.rod((0,0,0),(0,0,.089),.313,'hk_gunmetal',12)
        n.rod((0,0,.086),(0,0,.775),.067,'hk_chrome')
        n.rod((0,0,.75),(0,0,.824),.608,'wood',16)
        for i in range(3):
            b=n.sub(0,0,0,2*pi*i/3+.324)
            b.box(0,1.027,.471,.497,.489,.081,'wood')
            b.box(0,1.252,.823,.479,.06,.26,'hk_saffron')
            for k in (-1,1):
                b.box(k*.194,1.247,.453,.041,.049,.898,'hk_gunmetal')
                b.box(k*.194,.843,.213,.041,.049,.432,'hk_gunmetal')
    a.cam('04.Exchange.Terrace',(66.67,10.516,1.64),(52.64,14.09,1.702),30)

def exchange(s):
    d=hypot(89,111)
    g=Site(s,-102,-113,0,atan2(111,89))
    g.group('04.Exchange.ExternalShafts')
    shaft(Site(s,-99.5,-110.88,0,pi),12.4,179.4,[41,75.2,135.2,166.4],True,98)
    shaft(g.sub(d-2.325,0,0,-pi*.5),49.6,214.1,[71.9,122.4,167.5,198.2],True,137.9)
    g.group('04.Exchange.EX32')
    ledge(g,4.32,d+2,6.46,112,5.31)
    # The straight path misses E2's rounded north corner. This cantilever
    # returns across the tangent to a lobby set into the actual surveyed face.
    g.slab([(-5.1,-7.36),(4.32,-7.36),(4.32,9.115),(-2.6,9.115),(-5.1,6.6)],110.44,112,'hk_apron')
    for a,b in [((-5.1,-3.21),(-5.1,6.6)),((-5.1,6.6),(-2.6,9.115)),((-2.6,9.115),(4.32,9.115))]:
        railing(g,(*a,112),(*b,112),1.38,True,'hk_chrome')
    for x in (-4.18,1.48):
        g.beam((x,-4.337,101.76),(x,7.69,110.63),.72,.956,'hk_panel')
        g.box(x,2.51,110.48,.947,13.77,.517,'hk_band')
    for y in (3.87,8.98):
        g.beam((.452,-4.84,146.37),(-1.611,y,153.46),.553,.67,'hk_panel')
        g.beam((.452,-4.84,132.31),(-1.611,y,125.09),.553,.67,'hk_panel')
    for x in (23,61,89,119):
        a=g.sub(x,3.66,110.96)
        a.box(0,0,0,9.54,.42,1.93,'hk_seal')
        digits(a,2.07,-.237,.11,'32',1.28,'hk_ivory')
        a.box(-1.85,-.271,.08,.16,.152,1.26,'hk_ivory')
        for h in (-.54,.08,.69):
            a.box(-1.52,-.271,h,.82,.152,.117,'hk_ivory')
        for h in (-1,1):
            a.beam((-.765,-.261,h*.67),(.23,-.261,-h*.53),.148,.156,'hk_ivory')
        a.box(.19,-.266,-.796,5.36,.137,.086,'hk_guidance')
        arrow(a,-3.34,-.26,0,.91,-1)
    # Transfer truss and upper anchorage bundles. End shapes penetrate only
    # structural collars on the two supplied office outlines.
    for y in (3.87,8.98):
        for x,t,j in [(-1.611,66,1),(d+2,76,-1)]:
            g.box(x,y,139.42,1.94,.756,56.35,'hk_gunmetal')
            for i in range(4):
                a=x+(t-x)*(.4+.2*i)
                h=140.62+i*7.94
                g.rod((x,y,h),(a,y,110.79),.147,'hk_satin',8)
                g.rod((a,y,110.79),(a+.043*(x-a),y,110.79+.043*(h-110.79)),.317,'hk_gunmetal')
                g.box(x,y,h,2.52,1.26,.97,'hk_chrome')
        g.box(71.36,y,110.63,146,.67,.52,'hk_panel')
    g.group('04.Exchange.CrossRail')
    k=72.4
    guideway(g,0,k,0,98,0)
    for x in (14.6,29.54,55.7):
        pod(g.sub(x,0,98),True,True)
    for x in (14.2,42.6,61.4):
        for j in (-1,1):
            g.beam((x+6.5*j,3.94,110.48),(x,2.55,94.42),.31,.4,'hk_gunmetal')
        g.box(x,.29,94.38,.86,5.13,.81,'hk_roof')
    g.group('04.Exchange.Pivot')
    bearing(g,k,98)
    g.group('04.Exchange.Incline')
    slope=42/(d-k)
    guideway(g,k,d,0,98,slope)
    for x in (93.5,114.5,132.3):
        h=98+(x-k)*slope
        # Equalising bogie: lift car is level; guiding shoes follow the inclined rail.
        n=g.sub(x,0,h+.914)
        pod(n,True,True)
        for y in (-.99,.99):
            n.beam((-2.1,y,-1.821-2.1*slope),(2.1,y,-1.821+2.1*slope),.29,.42,'hk_gunmetal')
            n.beam((-2.1,y,-1.821-2.1*slope),(0,y,-.68),.29,.34,'hk_gunmetal')
            n.rod((0,y,-1.81),(0,y,-.68),.22,'hk_chrome')
            for j in range(11):
                a=-1.93+.355*j
                n.box(a,y,-1.67+a*slope,.141,.42,.41,'hk_panel')
    # Secondary diagonals return load to the lower profile of the service deck.
    for x in (78,89,103):
        z=98+(x-k)*slope-3.55
        g.beam((x,2.01,z),(x,5.47,108.61),.43,.46,'hk_band')
        g.box(x,.17,z,.66,4.22,.81,'hk_gunmetal')
    g.group('04.Exchange.LowerConcourse')
    ledge(g,-9,d+4,-2.8,63.3,5.16,True)
    for y in (-5.29,-.27):
        for x,t in ((-5,65.1),(d+1,76.8)):
            g.rod((x,y,88.21),(t,y,61.93),.149,'hk_band')
    terrace(g)
    g.cam('04.Exchange.EX32',(107.84,-13.04,119.6),(69,1.37,100.42),26)
    g.cam('04.Exchange.Switch',(95.8,-21.4,109.4),(70.6,1.14,100.1),34)
    g.cam('04.Exchange.Crossing',(74.1,6.214,113.61),(14.1,6.46,112.6),31)

# --- 07  Queensway / Admiralty, 40th-level weather-enclosed concourse -----
# Surveyed envelope from the project's Hong Kong building data. The small
# breaks beside the east parapet are included in the perimeter frame.
LIPPO_1=[(479.560,-650.003),(480.301,-663.634),(469.963,-677.076),
         (451.454,-678.459),(438.954,-668.658),(437.110,-653.609),
         (436.904,-651.937),(438.450,-649.999),(448.912,-636.834),
         (467.504,-635.750),(479.221,-645.086),(479.560,-649.881)]
LIPPO_2=[(412.985,-646.819),(401.319,-637.516),(398.786,-619.809),
         (410.546,-605.127),(428.643,-603.955),(440.896,-613.778),
         (442.317,-630.975),(430.474,-645.990)]

def lippo(g,num,data=None):
    main=num==1
    survey=LIPPO_1 if main else LIPPO_2
    full=[(x-g.x,y-g.y) for x,y in reversed(survey)]
    # Shoebox facade bays run normal to individual faces of the surveyed plan.
    def profile(scale):
        return [(x*scale,y*scale) for x,y in full]
    top=187.3 if main else 173.4
    g.group('07.Lippo.'+str(num)+'.Podium')
    shaftvoid=(-4.991,-7.917,-.551,7.917)
    street=_surface(data,g,18.23,0,4.1)+.107
    if main:
        # The three wells are physically subtracted from the podium, floor
        # plates, opaque drum and spandrels, including the last arrival deck.
        _pierced(g,profile(.98),3.407,street,shaftvoid,'hk_apron')
        _pierced(g,profile(.63),street,11.817,(-5.491,-9.548,25.,9.548),'hk_petrol')
        _pierced(g,profile(.63),11.817,14.32,shaftvoid,'hk_petrol')
        _pierced(g,profile(.985),14.32,16.5,shaftvoid,'hk_band')
        g.box(-.597,0,street-.109,.139,15.876,.228,'hk_roof')
        g.box(-.597,0,163.898,.139,15.876,.224,'hk_roof')
        for i,y in enumerate((-5.66,0.,5.66)):
            a=g.sub(-.63,y,0,pi/2)
            _access_core(a,'07.Lippo.1.PublicLift.'+str(i+1),[(street,'0'),(164.,'40')],True)
        g.group('07.Lippo.1.StreetLobby')
        for y in (-8.731,-2.83,2.83,8.731):
            w=1.513 if abs(y)>6 else 1.455
            g.box(-2.833,y,(street+164.)/2,4.389,w,164.-street,'hk_gunmetal')
            g.box(-2.833,y,167.262,4.389,w,6.523,'hk_panel')
            for z in (street,164.):
                g.box(-.579,y,z+2.128,.172,w,4.262,'hk_copper')
                g.box(-.466,y,z+1.991,.073,.119,3.426,'light')
        g.box(-5.246,0,(street+11.817)/2,.554,19.121,11.817-street,'hk_panel')
        g.box(5.931,0,11.527,14.053,19.042,.658,'hk_roof')
        for y in (-7.94,-5.66,-2.83,0,2.83,5.66,7.94):
            g.box(6.082,y,11.111,11.857,.189,.175,'light')
        _street_door(g.sub(12.495,0,street,pi/2),17.824,6.919)
        for k in (-1,1):
            g.box(6.76,9.017*k,street+3.569,11.637,.236,7.144,'hk_ice')
            g.box(12.398,8.983*k,street+3.569,.562,.516,7.147,'hk_chrome')
        g.box(13.552,0,street+4.259,3.731,7.924,.492,'hk_roof')
        g.box(15.273,0,street+4.024,.104,6.853,.077,'hk_guidance')
        for y in (-2.923,2.923):
            g.box(14.926,y,street+2.062,.242,.276,4.144,'hk_chrome')
        g.box(11.21,0,street+.023,17.613,.319,.046,'hk_service')
        # Flush kerb over the old raised podium threshold.
        g.s.loft([[g.p(x,y,t+offset) for x,y,t in
                   ((19.317,-2.279,street+.019),(21.621,-2.279,street-.038),
                    (21.621,2.279,street-.038),(19.317,2.279,street+.019))]
                  for offset in (-.243,0.)],'hk_stone')
        print('PUBLIC LIFT Lippo',street,'sill',g.p(12.495,0,street),flush=True)
    else:
        g.slab(profile(.98),3.46,5.68,'hk_apron')
        g.slab(profile(.63),5.68,15.5,'hk_petrol')
        g.slab(profile(.985),14.32,16.5,'hk_band')
    g.group('07.Lippo.'+str(num)+'.Podium')
    rim(g,profile(.986),14.48,.166,.23,'hk_chrome')
    for i,(x,y) in enumerate(full):
        if hypot(x-full[i-1][0],y-full[i-1][1])<3:
            continue
        g.rod((x*.823,y*.823,street-.048 if main else 5.6),(x*.823,y*.823,14.4),.921,'hk_satin',12)
        g.rod((x*.823,y*.823,11.99),(x*.823,y*.823,14.4),1.22,'hk_gunmetal',12)
    g.group('07.Lippo.'+str(num)+'.Facets')
    parts=[(16.5,164,34),(171.31,top,4)] if main else [(16.5,top,42)]
    for z0,z1,n in parts:
        pitch=(z1-z0)/n
        if main and z1<=164:
            _pierced(g,profile(.893),z0,z1,shaftvoid,'hk_lippo')
        else:
            g.slab(profile(.893),z0,z1,'hk_lippo')
        for i in range(n):
            z=z0+i*pitch
            if main and z1<=164:
                _pierced(g,profile(.904),z,z+.38,shaftvoid,'hk_lipposhadow')
            else:
                g.slab(profile(.904),z,z+.38,'hk_lipposhadow')
        # Staggered projecting three-storey blue glass bays on the two towers.
        for j,(p,q) in enumerate(zip(full,full[1:]+full[:1])):
            dx,dy=q[0]-p[0],q[1]-p[1]
            span=hypot(dx,dy)
            if span<4:continue
            a=g.sub((p[0]+q[0])*.4465,(p[1]+q[1])*.4465,0,atan2(dy,dx))
            count=round(span*.89/1.55)
            wide=span*.893
            for k in range(count+1):
                a.box(wide*(k/count-.5),-.016,(z0+z1)*.5,.091,.128,z1-z0,'hk_band')
            for k in range(n):
                t=z0+pitch*k
                if (k+2*j)%5 in (1,2,4):
                    continue
                a.box(wide*.196*(-1 if k%2 else 1),-.019,t+pitch*.59,wide*.49,.047,pitch*.54,
                      'hk_office' if (k+j)%3==1 else 'hk_dim')
            for k in range((j*3+num)%7,n-2,9):
                # Projecting prism sits on a truncated angled corbel.
                z=z0+k*pitch
                a.loft([(z,cut(wide*.65,.92,.28,0,-.19)),
                        (z+1.73,cut(wide*.92,2.73,.63,0,-1.01))],'hk_lipposhadow')
                p2=cut(wide*.92,2.73,.63,0,-1.01)
                a.slab(p2,z+1.73,z+pitch*3,'hk_petrol')
                for h in (1.77,pitch,2*pitch,3*pitch-.24):
                    rim(a,p2,z+h,.099,.215,'hk_band')
                for t in range(count):
                    x=(wide*.92-1.24)*(t/max(1,count-1)-.5)
                    a.box(x,-2.391,z+(3*pitch+1.7)*.5,.081,.139,3*pitch-1.69,'hk_ice')
                a.box(0,-2.382,z+1.55*pitch,wide*.56,.044,pitch*.54,
                      'hk_dim' if (k+j)%2==0 else 'hk_ice')
    rim(g,profile(.899),top-.507,.24,1.006,'hk_satin')
    g.slab(profile(.61),top-.11,top+.18,'hk_roof')
    for k in (-1,1):
        g.box(k*4.33,0,top+.87,7.56,12.36,1.52,'hk_panel')
        for y in (-3.43,0,3.43):
            g.rod((k*4.33,y,top+1.577),(k*4.33,y,top+1.83),1.49,'hk_seal',12)
        g.box(k*13.86,0,top+.43,.49,.49,.89,'hk_redlit')
    if not main:
        return
    g.group('07.Lippo.1.OpenLanding')
    _pierced(g,profile(.929),163.16,164,shaftvoid,'hk_roof')
    g.slab(profile(.929),170.55,171.32,'hk_roof')
    g.box(-8.066,0,167.27,5.998,21.78,6.54,'hk_panel')
    g.box(-2.848,0,169.352,4.41,19.034,2.415,'hk_panel')
    for k in (-1,1):
        g.box(6.87,13.06*k,167.27,7.67,3.43,6.54,'hk_lipposhadow')
        g.box(8.22,11.36*k,167.27,4.24,.24,6.54,'hk_copper')
        for x in (3.3,9.26,15.3):
            g.box(x,k*5.74,170.33,4.71,.16,.24,'light')
        g.box(-2.85,10.191*k,167.27,4.443,1.431,6.54,'hk_panel')
        g.box(-.57,10.191*k,167.23,.117,1.124,.24,'amber')
    for p,q in zip(full,full[1:]+full[:1]):
        if p[0]>16 or q[0]>16:continue
        u,v=[(j[0]*.911,j[1]*.911) for j in (p,q)]
        edge(g,u,v,167.3,.12,6.61,'hk_smoke')
        g.rod((*u,164),(*u,170.58),.32,'hk_chrome')

def station_train(g):
    """Six walk-through skyrail cars. Train frame +Y faces the boarding edge.

    Floor datum is 164 mPD. At a door, y=1.625 car side -> 1.849 step
    -> 1.855 platform. The 280 mm between bodies is a real gangway.
    """
    if not hasattr(g.s,'station_lights'):
        g.s.station_lights=[]
    g.group('07.Train.PowerRail')
    g.box(67,-1.361,-1.097,103.4,.127,.116,'hk_milled')
    g.box(67,-1.446,-1.071,103.4,.059,.196,'hk_service')
    for i in range(52):
        g.box(16+2*i,-1.36,-1.319,.141,.157,.354,'hk_bumper')
    # Mechanical stops inside both receiving towers, beyond the end cars.
    for end in (-1,1):
        q=g.sub(67+end*46.64,0,0,0 if end==1 else pi)
        q.box(.43,0,-.57,.34,2.195,.33,'hk_ruby')
        for y in (-.805,.805):
            q.box(.46,y,-.94,.254,.248,.821,'hk_gunmetal')
            q.beam((.44,y,-.583),(1.591,y,-1.32),.159,.167,'hk_roof')
            q.rod((-.057,y,-.566),(.302,y,-.566),.106,'hk_satin')
            q.rod((-.119,y,-.566),(-.049,y,-.566),.18,'hk_bumper')
    for c in range(6):
        x=30+c*14.8
        a=g.sub(x,0)
        key='07.Train.'+str(c+1).zfill(2)
        a.group(key+'.Body')
        base=cut(14.31,3.08,.35)
        mid=cut(14.52,3.25,.45)
        a.loft([(-.72,base),(-.48,mid),(-.067,mid)],'hk_jade')
        a.slab(mid,-.067,0,'hk_lining')
        a.slab(mid,2.523,2.908,'hk_satin')
        a.loft([(2.908,mid),(3.22,cut(14.07,2.78,.35)),(3.36,cut(13.8,2.31,.35))],'hk_roof')
        # Separate chamfered corners leave both ends open on the centreline.
        for k in (-1,1):
            for j in (-1,1):
                p=(j*6.777,k*1.564)
                q=(j*7.204,k*1.137)
                edge(a,p,q,.456,.142,.912,'hk_jade')
                edge(a,p,q,1.676,.052,1.529,'hk_cabin_pane')
                edge(a,p,q,2.48,.144,.104,'hk_seal')
                a.box(j*7.191,k*1.156,1.266,.139,.119,2.531,'hk_gunmetal')
            _rail_side(a,k,c,key)
        a.group(key+'.Ceiling')
        a.box(0,0,2.51,14.301,2.967,.046,'hk_cream')
        a.box(0,0,2.469,13.935,.348,.048,'hk_bumper')
        for y in (-.126,-.063,0,.063,.126):
            a.box(0,y,2.441,13.823,.028,.023,'hk_milled')
        for k in (-1,1):
            a.box(0,k*.671,2.463,13.925,.403,.074,'hk_gunmetal')
            for i in range(8):
                a.box((i-3.5)*1.726,k*.671,2.419,1.683,.244,.039,'hk_route')
            a.box(0,k*1.083,2.422,13.703,.27,.153,'hk_linen')
            a.box(0,k*1.064,2.341,13.637,.104,.022,'hk_seal')
            for i in range(32):
                a.box((i-15.5)*.424,k*1.064,2.328,.019,.127,.021,'hk_lining')
        g.s.station_lights.append((key+'.Ambient',a.p(0,0,2.352),(12.78,1.434),
                                    154.,(.886,.972,1.)))
        a.group(key+'.Traction')
        _rail_drive(a)
        if c<5:
            a.group(key+'.Bellows')
            _rail_joint(a.sub(7.4,0))
        if c in (0,5):
            a.group(key+'.Observation')
            _rail_nose(a.sub(0,0,0,pi if c==0 else 0),c==5)
    g.cam('07.Queensway.Gangway',(41.631,-.292,1.552),(68.69,.423,1.196),24)
    g.cam('07.Queensway.Boarding',(77.041,-1.012,1.502),(81.181,4.366,1.354),23)

def _rail_side(a,k,c,key):
    """Plug doors slide externally; only the platform pair is open."""
    a.group(key+'.Body')
    y=k*1.564
    for center,w in ((0,7.24),(-6.235,1.15),(6.235,1.15)):
        a.box(center,y,.444,w,.122,.888,'hk_jade')
        a.box(center,k*1.487,.437,w,.044,.874,'hk_linen')
        a.box(center,k*1.629,.516,w,.022,.168,'hk_maroon')
        a.box(center,y,.925,w,.167,.089,'hk_milled')
        a.box(center,y,2.415,w,.156,.219,'hk_linen')
        a.box(center,k*1.637,2.411,w,.028,.229,'hk_seal')
        n=4 if not center else 1
        for i in range(n):
            u=center+w*((i+.5)/n-.5)
            a.box(u,k*1.578,1.635,w/n-.061,.025,1.349,'hk_cabin_pane')
            a.box(u,k*1.575,2.309,w/n,.098,.047,'hk_bumper')
            a.box(u,k*1.578,.971,w/n,.104,.028,'hk_bumper')
        for i in range(n+1):
            u=center+w*(i/n-.5)
            a.box(u,y,1.628,.081,.16,1.391,'hk_gunmetal')
            a.box(u,k*1.476,1.639,.059,.028,1.324,'hk_lining')
    a.box(0,k*1.638,2.732,13.612,.044,.061,'hk_jade')
    for u in (-4.64,4.64):
        a.group(key+'.DoorFrames')
        a.box(u,y,2.371,2.059,.182,.304,'hk_panel')
        a.box(u,k*1.677,2.528,2.382,.167,.169,'hk_bumper')
        a.box(u,k*1.761,2.526,1.824,.037,.049,'hk_guidance' if k>0 else 'amber')
        # Lintel strip and route diagram face the aisle.
        a.box(u,k*1.455,2.35,1.952,.042,.215,'hk_seal')
        a.box(u,k*1.425,2.352,1.563,.022,.019,'hk_route')
        for i in range(6):
            a.box(u+(i-2.5)*.312,k*1.416,2.35,.067,.03,.07,'hk_redlit' if i==c else 'hk_guidance')
        for j in (-1,1):
            a.box(u+j*1.022,k*1.571,1.11,.074,.155,2.222,'hk_bumper')
            a.box(u+j*1.025,k*1.478,1.107,.061,.043,2.202,'hk_service')
        # The gap filler slides under the doors. It stops 6 mm shy of the edge.
        if k>0:
            a.box(u,1.708,-.048,1.961,.282,.095,'hk_milled')
            for v in (1.658,1.713,1.768):
                a.box(u,v,.002,1.914,.017,.005,'hk_bumper')
            a.box(u,1.821,.002,1.944,.052,.006,'hk_service')
        a.box(u,k*1.48,.002,1.975,.24,.007,'hk_satin')
        a.box(u,k*1.332,.004,1.96,.044,.006,'hk_service')
        for j in (-1,1):
            a.group(key+('.OpenLeaves' if k>0 else '.ClosedLeaves'))
            x=u+j*(1.532 if k>0 else .51)
            q=1.695 if k>0 else 1.601
            a.box(x,k*q,.409,1.019,.071,.802,'hk_satin')
            a.box(x,k*q,2.104,1.019,.071,.249,'hk_satin')
            for side in (-1,1):
                a.box(x+side*.453,k*q,1.395,.114,.071,1.169,'hk_satin')
            a.box(x,k*q,1.395,.801,.023,1.173,'hk_cabin_pane')
            a.box(x-j*.491,k*(q+.016),1.111,.043,.082,2.216,'hk_bumper')
            for side in (-1,1):
                a.box(x+side*.394,k*q,1.397,.037,.081,1.17,'hk_seal')
            for z in (.814,1.983):
                a.box(x,k*q,z,.82,.089,.031,'hk_seal')
            a.box(x,k*(q+.04),.502,.943,.018,.104,'hk_maroon')
            a.box(x,k*q,2.331,.119,.064,.217,'hk_milled')
    a.group(key+'.Seats')
    a.box(0,k*1.282,.298,6.31,.429,.261,'hk_gunmetal')
    a.box(0,k*1.034,.348,6.344,.127,.118,'hk_lining')
    a.box(0,k*1.064,.229,6.256,.029,.041,'hk_menu')
    a.box(0,k*1.386,.661,6.298,.152,.577,'hk_slate')
    # Curved seat section swept along X. Individual shells have a real
    # front return, sloping back and a 9 mm reveal between neighbours.
    section=((.973,.371),(.973,.437),(1.014,.474),(1.272,.45),
             (1.322,.487),(1.388,.878),(1.425,.917),(1.461,.903),
             (1.377,.382),(1.314,.359))
    for i in range(12):
        u=(i-5.5)*.524
        m='hk_wine' if (i in (0,1) and c in (0,2,4)) else ('hk_breeze' if i%4 else 'hk_sea')
        # Non-convex cross-section: cap by strips rather than a triangle fan.
        ends=[[a.p(u+t,k*v,z) for v,z in section] for t in (-.2575,.2575)]
        for j in range(len(section)):
            r=[ends[0][j-1],ends[0][j],ends[1][j],ends[1][j-1]]
            a.s.face(r if k<0 else r[::-1],m)
        for j,f in enumerate(ends):
            for ids in ((0,1,2,9),(2,3,9),(3,4,8,9),(4,5,8),(5,6,7,8)):
                a.s.face([f[h] for h in (ids if j==(k<0) else ids[::-1])],m)
    for j in (-1,1):
        a.box(j*3.194,k*1.254,.782,.053,.484,1.379,'hk_vitrine')
        a.box(j*3.194,k*1.254,1.48,.068,.492,.051,'hk_milled')
        # Flip-up perches at the ends keep the accessible bays clear.
        for u in (5.985,6.418):
            a.box(j*u,k*1.421,.597,.409,.108,.46,'hk_fabric')
            a.rod((j*u-.202,k*1.411,.356),(j*u+.202,k*1.411,.356),.036,'hk_milled')
        a.rod((j*5.861,k*1.339,1.011),(j*6.663,k*1.339,1.011),.028,'hk_service')
        for t in (5.861,6.663):
            a.rod((j*t,k*1.339,1.011),(j*t,k*1.565,1.011),.029,'hk_milled')
    a.group(key+'.GrabRails')
    a.rod((-6.791,k*.907,2.103),(6.791,k*.907,2.103),.027,'hk_milled')
    for u in (-6.68,-3.197,-1.043,1.043,3.197,6.68):
        a.rod((u,k*.907,.003),(u,k*.907,2.494),.028,'hk_service')
        a.rod((u,k*.907,0),(u,k*.907,.052),.069,'hk_bearing')
        a.rod((u,k*.907,2.062),(u,k*.907,2.141),.048,'hk_milled')
    for i in range(10):
        x=(i-4.5)*.598
        a.box(x,k*.907,2.014,.042,.046,.192,'hk_bumper')
        for j in (-1,1):
            a.beam((x,k*.907,1.93),(x+j*.078,k*.907,1.787),.024,.024,'hk_linen')
        a.box(x,k*.907,1.786,.166,.028,.034,'hk_linen')
    a.box(0,k*.762,.0018,13.659,.032,.004,'hk_slate')

def _rail_joint(a):
    # At the narrowest point there is 1.84 m clear between the inner linings.
    a.box(0,0,-.226,.28,2.108,.372,'hk_gunmetal')
    a.box(0,0,-.021,.283,1.92,.041,'hk_milled')
    for j in range(5):
        x=(j-2)*.056
        a.box(x,0,.002,.011,1.805,.006,'hk_bumper')
        a.box(x,0,2.603,.041,2.195,.601,'hk_bumper')
        for k in (-1,1):
            a.box(x,k*1.047,1.154,.04,.198,2.327,'hk_bumper')
    a.box(0,0,2.488,.283,2.027,.473,'hk_gunmetal')
    for j in (-1,1):
        a.box(j*.201,0,2.391,.123,1.803,.268,'hk_linen')
        a.box(j*.271,0,2.4,.022,.67,.042,'hk_guidance')
    for k in (-1,1):
        a.box(0,k*.954,1.13,.284,.068,2.268,'hk_gunmetal')
        for j in (-1,1):
            a.box(j*.198,k*1.029,1.159,.12,.23,2.314,'hk_linen')
            a.box(j*.256,k*.908,1.154,.07,.055,2.313,'hk_ice')

def _rail_nose(a,front):
    # Driverless observation end. No opaque sheet behind the windscreen.
    a.box(7.181,0,.45,.158,2.344,.9,'hk_jade')
    a.box(7.169,0,.904,.341,2.364,.087,'hk_milled')
    a.box(7.226,0,1.699,.051,2.291,1.537,'hk_cabin_pane')
    a.box(7.204,0,2.488,.124,2.241,.117,'hk_gunmetal')
    a.box(7.31,0,2.736,.078,1.61,.18,'hk_seal')
    a.box(7.35,0,2.736,.06,1.05,.079,'amber')
    a.rod((6.96,-1.069,1.099),(6.96,1.069,1.099),.029,'hk_milled')
    for k in (-1,1):
        a.rod((6.96,k*1.042,.026),(6.96,k*1.042,1.114),.029,'hk_milled')
        a.box(7.272,k*.839,.451,.117,.56,.193,'hk_seal')
        a.box(7.335,k*.839,.45,.063,.48,.13,'light' if front else 'hk_redlit')
        a.box(7.254,k*1.09,1.697,.054,.071,1.54,'hk_seal')
        a.beam((7.278,k*.81,.902),(7.278,k*.609,1.338),.023,.026,'hk_seal')
        a.beam((7.278,k*.402,1.217),(7.278,k*.946,1.472),.027,.025,'hk_bumper')

def _rail_drive(a):
    """Two powered bogies. Wheel tread at z=-1.308 meets the rail heads."""
    a.box(0,0,-.883,6.926,1.874,.342,'hk_panel')
    for k in (-1,1):
        a.box(0,k*.96,-.883,6.893,.068,.211,'hk_milled')
        for i in range(8):
            a.box((i-3.5)*.791,k*1.004,-.889,.055,.07,.317,'hk_seal')
    for u in (-5.31,5.31):
        a.box(u,0,-.791,2.489,1.137,.267,'hk_bearing')
        for v in (-.74,.74):
            a.rod((u+v,-1.036,-.919),(u+v,1.036,-.919),.077,'hk_milled')
            a.rod((u+v,-.409,-.919),(u+v,.409,-.919),.209,'hk_gunmetal')
            for k in (-1,1):
                wheel(a,u+v,k*.8,-.919,.389,.162,False)
                a.rod((u+v,k*.886,-.919),(u+v,k*1.012,-.919),.142,'hk_bearing')
        for k in (-1,1):
            a.box(u,k*1.031,-.863,2.246,.148,.239,'hk_gunmetal')
            a.rod((u,k*1.027,-.767),(u,k*1.027,-.666),.141,'hk_bumper')
        a.box(u,-1.197,-.879,.195,.417,.125,'hk_bearing')
        a.box(u,-1.355,-.987,.522,.138,.105,'hk_copper')

def counter(a,kind):
    """Compact cha chaan teng kiosks and retail counters facing north (+Y)."""
    w=9.65
    a.box(0,-1.79,2.02,w,.279,4.12,'hk_panel')
    a.box(0,0,.069,w,3.73,.14,'hk_stone')
    a.box(0,0,4.06,w,4.14,.19,'hk_chrome')
    a.box(0,1.816,3.51,w,.363,.938,'hk_copper' if kind%2 else 'hk_jade')
    a.box(0,2.03,3.049,w,.128,.092,'light')
    for k in (-1,1):
        a.box(k*4.698,0,1.99,.142,3.82,4.06,'hk_smoke')
        a.box(k*4.711,1.81,2.071,.169,.168,4.143,'hk_chrome')
        a.box(k*3.31,-1.518,1.67,2.46,.43,3.37,'hk_saffron')
        for j in range(4):
            a.box(k*3.31,-1.14,.671+j*.59,2.52,.77,.09,'hk_chrome')
            for q in range(6):
                t=(kind+j+q)%4
                a.box(k*(2.398+.372*q),-.987,.904+j*.59,.271,.24,.389,
                      ('hk_service','hk_ivory','hk_lacquer','hk_ice')[t])
        a.box(3.51*k,2.007,3.56,1.79,.061,.155,'hk_ivory')
        a.box(2.07*k,.04,3.911,.18,2.61,.114,'light')
    a.box(-1.16,1.33,.559,6.72,.857,1.09,'wood')
    a.box(-1.17,1.33,1.102,6.953,1.112,.12,'hk_chrome')
    a.box(-1.46,1.377,1.524,4.58,.812,.758,'hk_vitrine')
    for j in range(2):
        a.box(-1.46,1.377,1.266+.31*j,4.58,.819,.043,'hk_satin')
        for i in range(7):
            a.box(-3.364+i*.63,1.406,1.341+.31*j,.453,.421,.138,'hk_service' if j==0 else 'hk_ivory')
    a.box(1.41,1.22,1.351,.28,.31,.54,'hk_seal')
    a.box(1.41,1.26,1.649,.683,.13,.445,'hk_panel')
    a.box(1.41,1.339,1.649,.561,.036,.312,'hk_ice')
    for j in range(4):
        a.rod((-3.55+j*1.66,.81,3.98),(-3.55+j*1.66,.81,2.862),.018,'hk_seal',6)
        a.rod((-3.55+j*1.66,.81,2.64),(-3.55+j*1.66,.81,2.862),.145,'amber',10)

def warning(a):
    for k in (-1,1):
        a.beam((0,k*.208,.022),(0,k*.043,.749),.456,.049,'hk_lacquer')
        for side in (-1,1):
            a.beam((side*.158,k*.167,.271),(0,k*.108,.521),.024,.016,'hk_service')
        a.box(0,k*.167,.273,.326,.018,.03,'hk_service')
        a.box(0,k*.132,.381,.027,.022,.114,'hk_service')
        a.box(0,k*.214,.028,.508,.087,.051,'hk_maroon')
    a.rod((-.231,0,.754),(.231,0,.754),.037,'hk_gunmetal')

def weatherwall(g):
    g.group('07.Queensway.StormTracks')
    for z in (.098,5.48):
        g.box(67,11.37,z,104,.781,.197,'hk_gunmetal')
        for i in range(3):
            g.box(67,11.057+i*.252,z+.106,104,.074,.084,'hk_chrome')
    g.box(67,11.392,6.15,104,.77,1.25,'hk_roof')
    for i in range(6):
        g.box(67,11.809,5.72+i*.159,104,.101,.071,'hk_seal')
    for j in range(26):
        # Two northern panes retract along separate tracks to reveal the sill.
        g.group('07.Queensway.MovingSashes' if j in (18,19) else '07.Queensway.RedFrames')
        x=17+j*4
        y=11.057
        if j in (18,19):
            x+=-3.64 if j==18 else 3.64
            y+=.504
        a=g.sub(x,y,0)
        a.box(0,0,2.87,3.849,.057,4.9,'hk_vitrine')
        for k in (-1,1):
            a.box(k*1.943,0,2.878,.113,.135,5.066,'hk_lacquer')
            a.box(k*1.851,0,2.878,.032,.082,4.939,'hk_seal')
            if 60<x<113:
                # Capillary streaks fixed to the external pane, not a particle layer.
                for u in range(24):
                    xx=k*(.085+((j*137+u*191)%171)*.01)
                    v=5.255-((j*57+u*105)%381)*.01
                    h=.141+((j*38+u*69)%69)*.008
                    a.pane([(xx-.004,.03,v),(xx+.003,.03,v-h),(xx+.011,.03,v)],'hk_drip')
                a.box(k*1.602,.029,.371,.496,.213,.232,'hk_roof')
                for u in (-.145,.145):
                    wheel(a,k*1.602+u,.038,.271,.087,.136,False)
                    a.rod((k*1.602+u,.116,.391),(k*1.602+u,.175,.391),.034,'hk_chrome',6)
        for z in (.378,5.34):
            a.box(0,0,z,3.99,.169,.156,'hk_maroon')
        if j%4==0:
            a.box(0,0,1.196,3.72,.074,.036,'hk_ivory')
    g.group('07.Queensway.SillDrain')
    # Transparent fall guard and recessed slotted drain at open storm shutters.
    railing(g,(86.66,10.745,0),(95.33,10.745,0),1.19,True,'hk_chrome')
    g.box(67,10.414,.009,104,.231,.018,'hk_seal')
    for j in range(215):
        g.box(75.6+j*.156,10.415,.021,.041,.22,.018,'hk_band')
    for i in range(5):
        g.box(67,9.17+.089*i,.024,104,.052,.051,'hk_service')

def services(g):
    g.group('07.Queensway.Underdeck')
    for k in (-1,1):
        y=10.79*k
        for z in (-1.99,-9.41):
            g.box(67,y,z,104,1.09,1.1,'hk_gunmetal')
            g.box(67,y,z+.5,104,1.33,.18,'hk_band')
            g.box(67,y,z-.5,104,1.33,.18,'hk_band')
        for i in range(14):
            x=15+104/13*i
            g.box(x,y,-5.722,.65,.793,6.91,'hk_roof')
            for z in (-2.4,-8.92):
                g.box(x,y,z,1.157,1.05,1.566,'hk_panel')
                if k>0:
                    for u in (-.39,.39):
                        for v in (-.56,.56):
                            g.rod((x+u,y+.478,z+v),(x+u,y+.644,z+v),.092,'hk_satin',6)
            if i!=13:
                g.beam((x,y,-2.5 if i%2 else -8.95),(x+8,y,-8.95 if i%2 else -2.5),.64,.711,'hk_panel')
                if k>0:
                    g.box(x,0,-8.896,.612,21.6,.625,'hk_gunmetal')
                    g.box(x,0,-2.361,.735,21.6,.924,'hk_panel')
                    g.beam((x,-10.63,-9.1),(x+8,10.63,-9.1),.34,.45,'hk_roof')
                    g.box(x,9.49,-3.38,.52,.361,.41,'amber')
        g.box(67,8.85*k,-6.182,104,2.61,.247,'hk_gunmetal')
        railing(g,(15,10.03*k,-6.056),(119,10.03*k,-6.056),1.18,False)
        for j in range(3):
            x=15.23
            v=11.44*k
            t=-1.67-j*.38
            g.rod((x,v,t),(118.98,v,t),.137,'hk_chrome' if j==0 else 'hk_roof',10)
            for i in range(29):
                p=x+i*3.684
                g.rod((p,v,t),(p+.173,v,t),.182,'hk_gunmetal',10)
                if j==1:
                    g.box(p,v-.11*k,t,.157,.418,1.22,'hk_gunmetal')
        for i in range(5):
            x=22+20*i
            g.rod((x,k*10.07,-1.4),(x,k*10.07,-8.708),.242,'hk_copper',10)
            g.rod((x,k*10.07,-8.708),(x,k*8.01,-9.88),.242,'hk_roof',10)
    # Keep the deck out of the wheel and pickup envelopes. The track slab
    # bears directly on the same cross-beams as the passenger slab.
    g.box(67,2.576,-1.629,104,17.148,.414,'hk_gunmetal')
    for i in range(9):
        g.box(67,-6.4+i*1.6,-8.91,104,.44,.62,'hk_panel')

def concourse(g):
    g.group('07.Queensway.Structure')
    g.box(67,2.968,-.733,104,17.932,1.409,'hk_panel')
    g.box(67,2.968,-.043,104,17.93,.083,'hk_apron')
    g.box(67,-8.883,-1.709,104,5.77,.416,'hk_roof')
    g.box(67,-11.7,2.66,104,.281,8.17,'hk_smoke')
    g.box(67,0,6.813,104,23.96,.49,'hk_band')
    for y in (-8.653,-7.053):
        g.box(67,y,-1.3795,104,.135,.143,'hk_chrome')
        g.box(67,y,-1.438,104,.224,.027,'hk_bearing')
    for x in range(15,120):
        g.box(x,-7.853,-1.477,.194,3.676,.052,'hk_gunmetal')
        if x%2==0:
            g.box(x,2.968,.0002,.024,17.83,.003,'hk_seal')
    g.box(67,-5.974,-.069,104,.048,.136,'hk_milled')
    for y in (-5.89,-5.784,-5.681,-5.58):
        g.box(67,y,.002,104,.066,.008,'hk_service')
    for j in range(6):
        for side in (-1,1):
            u=30+14.8*j+side*4.64
            for k in (-1,1):
                g.box(u+k*1.12,-5.063,.004,.082,.972,.007,'hk_ivory')
                for y in (-5.411,-5.224):
                    g.box(u+k*1.226,y,.004,.108,.061,.007,'hk_service')
    for y in (-11.6,-5.761,-.06,5.474,10.636):
        g.box(67,y,6.339,104,.27,.431,'hk_panel')
        for j in range(13):
            x=19+j*8
            g.box(x,y,6.085,6.78,.14,.104,'light')
    # Doorways stay on the train's 14.8 m pitch. Offset only the columns
    # falling within a boarding lane; a longitudinal header picks them up.
    g.box(67,-4.898,6.27,104,.581,.488,'hk_roof')
    for i in range(14):
        x=15+i*8
        xp={39:38.23,55:53.02,63:62.3,71:71.7,79:80.98,95:95.78}.get(x,x)
        g.box(x,0,6.326,.413,23.54,.502,'hk_roof')
        g.box(x,-11.521,2.511,.46,.463,7.999,'hk_gunmetal')
        g.box(xp,-4.898,3.128,.452,.452,6.392,'hk_band')
        g.box(x,10.604,3.078,.218,.224,6.169,'hk_gunmetal')
        for xx,y in ((xp,-4.898),(x,10.604)):
            g.box(xx,y,.395,.61,.601,.791,'hk_chrome')
            g.beam((xx,y,4.766),(x,y-2.165,6.155),.29,.29,'hk_panel')
    for i,x in enumerate((25,37,58,76,101,112)):
        g.group('07.Queensway.Kiosks')
        counter(g.sub(x,-.944),i)
    g.group('07.Queensway.Signs')
    for x in (30.9,61.1,85.3,104.8):
        a=g.sub(x,4.46)
        a.box(0,0,4.24,7.12,.409,1.947,'hk_panel')
        a.box(0,.235,3.261,7.01,.141,.1,'hk_copper')
        a.box(0,-.236,3.264,6.84,.143,.114,'light')
        for k in (-1,1):
            a.box(k*2.61,0,5.88,.133,.191,1.741,'hk_chrome')
        digits(a,.725,.239,4.23,'40',1.311,'hk_ivory',1)
        a.box(-1.24,.238,4.253,1.523,.137,.077,'hk_redlit')
        arrow(a,-2.641,.257,4.276,.731,-1)
        warning(g.sub(x+.361,7.95,0,-.79))
    # Seating rails and low furniture leave a clear longitudinal walkway.
    for x in (42.28,52.4,70.63,79.5):
        a=g.sub(x,3.2)
        for y in (-.178,0,.178):
            a.box(0,y,.474,3.56,.144,.074,'wood')
        for u in (-1.46,1.46):
            a.box(u,0,.234,.111,.519,.446,'hk_chrome')
        a.box(2.451,.068,.476,.611,.605,.95,'hk_roof')
        a.box(2.451,.068,.958,.483,.422,.038,'hk_seal')

def _east_entry(h,data):
    """A corner lobby in the west face of the eastern receiving tower.

    Access is from the north pavement and along the part of the bridge
    landing beyond the moving storm panes, not through the glass.
    """
    h.group('07.Eastern.NorthLobby')
    z=_surface(data,h,-14.337,26.328,4.1)+.115
    p=cut(50.2,51.4,7.6)
    h.slab(p,min(3.507,z-.531),z,'hk_apron')
    _pierced(h,p,z,9.807,(-29.,11.906,-10.923,29.),'hk_lipposhadow')
    h.box(-16.841,17.866,9.553,11.904,11.711,.484,'hk_roof')
    h.box(-14.326,24.726,9.594,6.532,2.007,.46,'hk_panel')
    for y in (13.233,16.272,19.311,22.35):
        h.box(-16.839,y,9.248,10.597,.165,.176,'light')
    _street_door(h.sub(-14.337,25.477,z,pi),6.146,9.366-z)
    h.box(-14.339,26.284,z+4.187,6.842,3.536,.414,'hk_roof')
    h.box(-14.346,27.958,z+4.002,5.27,.165,.103,'hk_guidance')
    for x in (-17.199,-11.457):
        h.box(x,25.433,(9.693+z)/2,.292,.427,9.693-z,'hk_chrome')
    a=(-25.043,18.021)
    b=(-17.443,25.621)
    edge(h,a,b,(z+9.809)*.5,.124,9.809-z,'hk_smoke')
    for i in range(6):
        x=a[0]+(b[0]-a[0])*i/5
        y=a[1]+(b[1]-a[1])*i/5
        h.box(x,y,(9.803+z)*.5,.164,.159,9.803-z,'hk_chrome')
    for y in (12.236,17.349):
        h.box(-24.984,y,(9.81+z)*.5,.226,1.048,9.81-z,'hk_panel')
    h.box(-24.986,14.693,9.085,.276,4.651,1.511,'hk_panel')
    h.box(-11.063,16.182,(z+9.807)*.5,.305,8.601,9.807-z,'hk_ice')
    h.box(-14.337,20.057,z+.024,.317,10.961,.047,'hk_service')
    h.box(-19.706,14.693,z+.024,10.831,.317,.047,'hk_service')
    h.s.loft([[h.p(x,y,t+offset) for x,y,t in
               ((-16.934,25.313,z+.024),(-11.731,25.313,z+.024),
                (-11.731,28.243,z-.047),(-16.934,28.243,z-.047))]
              for offset in (-.303,0.)],'hk_stone')
    # Inward-facing front of the lift is flush with the west facade.
    a=h.sub(-25.02,14.693,0,pi*.5)
    _access_core(a,'07.Eastern.PublicLift',[(z,'0'),(164.,'40')])
    h.group('07.Eastern.LiftTies')
    h.box(-27.142,14.693,z-1.219,4.484,4.282,.682,'hk_apron')
    for j in range(24):
        t=8.284+j*6.465
        for y in (12.824,16.541):
            h.box(-25.262,y,t,1.634,.381,.535,'hk_gunmetal')
            h.beam((-24.791,y,t-1.478),(-26.973,y,t),.332,.361,'hk_roof')
    print('PUBLIC LIFT East',z,'sill',h.p(-14.337,25.477,z),flush=True)


def queensway(s,data=None):
    lippo(Site(s,421,-625),2,data)
    lippo(Site(s,459,-655),1,data)
    h=Site(s,600,-655)
    _east_entry(h,data)
    h.group('07.Eastern.Terminus')
    office(h,9.807,164,50.2,51.4,7.6,False,'hk_lipposhadow')
    office(h,170.64,253.5,50.2,51.4,7.6,True,'hk_ice')
    h.box(10.529,0,167.284,23.4,39.82,6.7,'hk_panel')
    h.box(-13.23,0,163.51,21.84,34.5,.968,'hk_roof')
    for k in (-1,1):
        if k<0:
            h.box(-13.24,k*15.52,167.3,22.53,7.02,6.61,'hk_panel')
            shaft(h.sub(-25.02,14.693*k,0,-pi*.5),7.68,218.37,[43.6,136.76,182],False)
        else:
            # Keep x = -19.2 open where the concourse turns into the lobby.
            # Red frame tracks finish at x = -22, west of this passage.
            h.box(-9.807,15.52,167.3,15.666,7.02,6.61,'hk_panel')
            h.box(-21.414,17.966,167.3,7.139,2.129,6.61,'hk_panel')
            h.box(-21.414,14.693,169.566,7.139,4.95,2.087,'hk_roof')
            h.box(-21.614,14.693,168.413,5.751,.162,.128,'light')
            h.box(-19.2,9.824,164.027,.289,9.994,.055,'hk_service')
            h.box(-22.054,14.693,164.027,5.837,.29,.055,'hk_service')
            h.box(-24.987,14.693,169.024,.253,4.762,2.918,'hk_panel')
        for i in range(5):
            h.box(-3.09-i*4.48,k*6.12,170.265,.41,10.11,.492,'light')
    g=Site(s,459,-655,164)
    concourse(g)
    services(g)
    weatherwall(g)
    station_train(g.sub(0,-7.853))
    g.cam('07.Queensway.40F',(102.78,16.76,2.68),(86.47,6.264,6.68),23)
    g.cam('07.Queensway.Concourse',(94.005,8.79,1.612),(72.561,3.15,2.04),27)
    g.cam('07.Queensway.Train',(89.48,-5.424,1.59),(77.5,-7.996,1.431),25)
    g.cam('07.Queensway.Lippo',(135.2,166.7,177.3),(47.1,-3.36,-36.8),34)

def build(s,g=None):
    palette(s)
    exchange(s)
    shelley(s,g)
    queensway(s,g)
