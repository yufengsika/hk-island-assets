"""K77 • nine berths, eight parked electric passenger shuttles, apron crew.
The berth anchors are in the elevation's station units. Every dimension in
the model below the build() entry point (airframe, crew, markings) is metric.
The aircraft group can be hidden independently of ground service and lights.
"""
from studio import *

# Local axes are forward (+X), port (+Y) and up (+Z). All nine parking marks
# face the same way on a deck, regardless of the individual parking heading.
class Placement:
    def __init__(self,o,front,left,up):
        self.o=o;self.x=front;self.y=left;self.z=up
        self.rot=Matrix((front,left,up)).transposed()
    def __call__(self,p):
        return self.o+self.x*p[0]+self.y*p[1]+self.z*(p[2] if len(p)>2 else 0)
    def turn(self,xyz,angle):
        a=radians(angle);c,s=cos(a),sin(a)
        return Placement(self(xyz),self.x*c+self.y*s,self.y*c-self.x*s,self.z)
    def block(self,m,xyz,size):box(m,self(xyz),size,rot=self.rot)
    def pin(self,m,p,q,r,n=6,end=None):rod(m,self(p),self(q),r,n,end)
    def cable(self,m,pts,r,n=5):tube(m,[self(p) for p in pts],r,n)
    def shell(self,m,p,f,smooth=False):mesh(m,[self(q) for q in p],f,smooth)
    def patch(self,m,p):face(m,[self(q) for q in p])

def _surface(a,rings,finish,cap=None,flip=False,smooth=True):
    # Cross-sections may be noncircular or sheared. Avoid duplicated sheets
    # by partitioning one outer skin into disjoint finish regions.
    n=len(rings[0]);v=[a(p) for ring in rings for p in ring]
    cells=defaultdict(list)
    for j in range(len(rings)-1):
        for i in range(n):
            h=j*n+i;l=j*n+(i+1)%n
            cells[finish(j,i)].append((h,l,l+n,h+n))
    if cap:
        cells[cap].extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    for m,fs in cells.items():
        indices={i:None for f in fs for i in f}
        remap={k:j for j,k in enumerate(indices)}
        mesh(m,[v[k] for k in indices],
             [tuple(remap[k] for k in (reversed(f) if flip else f)) for f in fs],
             [smooth and len(f)==4 for f in fs])

def _duct(a,x,y,z,side,lead):
    # Enclosed four-corner lift fans. The intake lip, inner graphite liner
    # and lower titanium return are one folded annulus, open in the centre.
    n=20
    profile=[(1.642,.164),(1.603,-.094),(1.691,-.19),(1.846,-.153),
             (1.917,-.077),(1.931,.079),(1.858,.163),(1.642,.164)]
    skins=['graphite','steel','titanium','graphite','pearl','pearl','aluminium']
    def pt(r,t,d):return (x+r*cos(t),y+r*sin(t),z+d)
    rings=[[pt(r,i*tau/n,d) for i in range(n)] for r,d in profile]
    def finish(j,i):
        if j in (4,5) and i in ((4,5) if side>0 else (14,15)):
            return 'red' if lead>0 else 'graphite'
        return skins[j]
    _surface(a,rings,finish)
    for j in range(6):
        t=j*tau/6+lead*.17
        # Swept blade, visible from both the promenade and above the apron.
        back=[pt(.144,t-.27,-.058),pt(1.54,t-.18,-.075),
              pt(1.54,t-.054,-.022),pt(.144,t+.30,.029)]
        front=[(px,py,h+.029) for px,py,h in back]
        a.shell('graphite',back+front,[(3,2,1,0),(4,5,6,7),
            (0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for i in range(3):
        t=i*tau/3+.4
        a.pin('steel',pt(.066,t,-.154),pt(1.68,t,-.149),.042,4)
    a.pin('steel',(x,y,z-.251),(x,y,z+.022),.24,10,.206)
    a.pin('pearl',(x,y,z+.022),(x,y,z+.199),.206,10,.091)
    # Recessed two-tone navigation beacons. No luminous line around the fan.
    a.block('graphite',(x,y+side*1.92,z-.001),(.61,.19,.23))
    a.block('ruby' if side>0 else 'cyan',(x,y+side*2.03,z+.017),(.372,.063,.127))
    a.block('white' if lead>0 else 'ruby',(x+lead*1.93,y,z),(.072,.28,.085))

def _gear(a,x,y,forward):
    # The tyres touch the datum and the nose shock strut is centre-mounted.
    z=.277 if forward else .326
    ty=.13 if forward else .181
    a.pin('steel',(x-.325,y*.72,1.27),(x,y,z),.082,7,.057)
    a.pin('nickel',(x+.296,y*.69,1.08),(x,y,z+.106),.061,6,.036)
    a.pin('shadow',(x,y-ty,z),(x,y+ty,z),z,12)
    for sign in [-1,1]:
        a.pin('aluminium',(x,y+sign*ty,z),(x,y+sign*(ty+.017),z),z*.624,10,z*.55)
        a.pin('steel',(x,y+sign*(ty+.017),z),(x,y+sign*(ty+.044),z),z*.284,7)
    # A low sloped pair of chocks only at the main gear.
    if not forward:
        for s in [-1,1]:
            a.block('gold',(x+s*.318,y,.061),(.224,.407,.122))
            a.block('graphite',(x+s*.322,y,.126),(.16,.124,.01))

def _fin(a,side):
    # Raked V-tail, with an inset terminal identification diamond.
    def section(x,z,w):return (x,side*(1.067+(z-2.52)*.49+w),z)
    def outline(w):
        return [section(x,z,w) for x,z in
            [(-5.49,2.485),(-7.194,4.878),(-6.51,4.875),(-3.385,2.5)]]
    out=outline(.098);inside=outline(-.098)
    fs=[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)]
    a.shell('pearl',out+inside,fs if side>0 else [tuple(reversed(f)) for f in fs])
    def tag(m,pts):
        coords=[section(x,z,.111) for x,z in pts]
        a.patch(m,coords if side>0 else coords[::-1])
    tag('red',[(-7.126,4.806),(-7.192,4.88),(-6.512,4.876),(-6.221,4.655)])
    for h in [-6.339,-5.947]:
        tag('graphite',[(h,4.09),(h+.345,4.09),(h+.286,3.726),(h+.17,3.726),(h+.229,4.003),(h+.047,4.003)])
    a.pin('ruby',section(-7.168,4.846,-.043),section(-7.168,4.846,.051),.062,6)

def _taxi(a):
    # A common longitudinal datum ties glass, pearl side belt and underside
    # together. Broad shoulders at the doors taper into a low wraparound nose.
    stations=[
        (-6.79,.24,2.64,.187),(-6.30,.561,2.52,.439),(-5.45,.89,2.42,.694),
        (-4.03,1.294,2.259,1.115),(-3.05,1.481,2.196,1.367),
        (-1.62,1.526,2.187,1.46),(.29,1.526,2.187,1.46),
        (1.93,1.506,2.19,1.413),(3.137,1.44,2.184,1.326),
        (4.38,1.337,2.124,1.137),(5.48,1.157,2.041,.875),
        (6.269,.914,1.949,.594),(6.855,.548,1.874,.306),(7.11,.154,1.866,.097)]
    profile=[(1.,0),(.972,.485),(.762,.809),(.452,.967),(0,1),
             (-.452,.967),(-.762,.809),(-.972,.485),(-1,0),(-.955,-.329),
             (-.76,-.654),(-.443,-.904),(0,-1),(.443,-.904),(.76,-.654),(.955,-.329)]
    rings=[[(x,y*b,z+t*h) for y,t in profile] for x,b,z,h in stations]
    def coat(j,i):
        if 10<=i<=13 and j<11:return 'graphite'
        if 3<=j<=7 and i in (0,1,6,7):return 'darkglass'
        if 8<=j<=10 and i<8:return 'darkglass'
        if j==1 and i in (0,1,6,7):return 'red'
        if i in (9,14) and 3<=j<=9:return 'titanium'
        return 'pearl'
    _surface(a,rings,coat,'pearl')
    for side in [-1,1]:
        def side_frame(row,door=False):
            x,b,z,h=stations[row]
            line=[(x,side*(b*c+.025),z+h*t) for c,t in
                [(1.0,0),(.972,.485),(.762,.809)]]
            a.cable('pearl' if row==8 else 'graphite',line,.062 if row==8 else .044)
            if door:
                a.cable('graphite',[(x,side*(b*c+.014),z+h*t) for c,t in
                                  [(.777,-.633),(.955,-.329),(1.,0)]],.017,4)
        for row in [4,5,6,7,8]:side_frame(row,row in (5,6))
        a.cable('titanium',[(x,side*(b+.013),z) for x,b,z,h in stations[3:12]],.03,4)
        a.cable('red',[(x,side*(b*.961+.014),z-h*.324) for x,b,z,h in stations[3:10]],.039,4)
        a.block('graphite',(-1.256,side*1.526,2.016),(.372,.049,.079))
        a.block('cyan',(-1.26,side*1.553,2.025),(.156,.008,.031))
        a.block('steel',(-.698,side*1.236,1.221),(1.847,.384,.102))
        a.block('pearl',(-.698,side*1.437,1.221),(1.858,.044,.084))
        a.pin('white',(6.09,side*.996,1.947),(6.706,side*.672,1.904),.052,6)
        a.pin('ruby',(-6.108,side*.675,2.55),(-6.54,side*.419,2.65),.061,6)
        for lead in [-1,1]:
            # Slender swept wing spars meet the ducts on the inner quadrant.
            x0=2.384 if lead>0 else -2.745
            x1=4.64 if lead>0 else -4.96
            z1=3.608 if lead>0 else 3.496
            sec=[(x0,.66,3.133,1.685,.489),(x0+lead*.693,1.63,3.408,1.314,.33),
                 (x1-lead*.242,2.81,z1,.826,.233),(x1,3.52,z1,.676,.225)]
            wing=[[(x+width*r,side*y,z+height*h) for r,h in
                [(-.64,.0),(-.17,.49),(.32,.419),(.464,.036),(.276,-.348),(-.239,-.287)]]
                  for x,y,z,width,height in sec]
            _surface(a,wing,lambda j,i:'pearl' if i<=2 else 'titanium','steel',side<0)
            a.pin('steel',(x0,side*1.085,2.149),(x1,side*3.48,z1-.083),.104,6,.075)
            _duct(a,x1,side*5.227,z1,side,lead)
        a.pin('pearl',(-4.21,side*.65,2.605),(-5.258,side*1.694,2.532),.277,8,.121)
        _fin(a,side)
        _gear(a,-2.684,side*1.372,False)
    _gear(a,4.024,0,True)
    a.block('graphite',(-.096,0,3.661),(2.91,.557,.157))
    for i in range(6):
        a.block('titanium',(-1.284+i*.337,0,3.752),(.106,.506,.031))
    a.pin('pearl',(1.045,0,3.708),(1.045,0,3.856),.176,9,.115)
    a.pin('ruby',(1.045,0,3.849),(1.045,0,3.921),.109,8,.078)

def _markings(a,w,n,pad,occupied):
    # Guide rings are inlays. Tiny heights separate overlapping graphic layers.
    def band(m,ri,ro,t0,t1,z,div):
        vs=[]
        for i in range(div+1):
            t=t0+(t1-t0)*i/div
            vs.extend([(ri*cos(t),ri*sin(t),z),(ro*cos(t),ro*sin(t),z)])
        a.shell(m,vs,[(j,j+1,j+3,j+2) for j in range(0,2*div,2)])
    def rectangle(m,x,y,b,h,z):
        a.patch(m,[(x-b,y-h,z),(x+b,y-h,z),(x+b,y+h,z),(x-b,y+h,z)])
    band('graphite',23.96*w.K,25.87*w.K,0,tau,.013,72)
    band('pearl',24.131*w.K,24.408*w.K,0,tau,.019,72)
    band('titanium',25.657*w.K,25.803*w.K,0,tau,.018,72)
    for i in range(12):
        t=i*tau/12
        band('gold' if occupied else 'pearl',11.804,11.951,t+.076,t+.447,.017,5)
        if i%3==0:
            band('cyan' if not occupied else 'warm',24.91*w.K,25.16*w.K,t-.114,t+.114,.022,4)
        for j in range(3):
            angle=t+j*tau/36
            pt=(13.093*cos(angle),13.093*sin(angle))
            if not j:
                a.pin('steel',(*pt,.018),(*pt,.069),.162,7,.114)
                a.pin('ruby' if i in (3,9) else 'cyan',(*pt,.069),(*pt,.122),.075,7,.051)
            else:
                band('aluminium',24.81*w.K,25.22*w.K,angle-.0041,angle+.0041,.023,1)
    # Landing aim point and four corner cues.
    band('aluminium',4.551,4.772,0,tau,.014,36)
    for phi in range(4):
        q=a.turn((0,0,.016),90*phi)
        q.patch('pearl',[(-1.77,6.195),(0,5.339),(1.77,6.195),
                         (1.77,6.629),(0,5.772),(-1.77,6.629)])
    for x in [-1.067,1.067]:rectangle('pearl',x,0,.179,1.895,.019)
    rectangle('pearl',0,0,.889,.18,.019)
    # Front registration plate. Seven-segment stencils remain legible at LOD.
    rectangle('graphite',0,-10.076,3.608,1.12,.015)
    rectangle('gold',0,-10.076,.052,.835,.022)
    digits=['abcedf','bc','abged','abgcd','fgbc','afgcd','afgcde','abc','abcdefg','abcdfg']
    bars=dict(a=(0,.695,.466,.074),b=(.392,.352,.074,.286),c=(.392,-.352,.074,.286),
              d=(0,-.695,.466,.074),e=(-.392,-.352,.074,.286),f=(-.392,.352,.074,.286),g=(0,0,.466,.074))
    for num,x in zip((n//10,n%10,0,pad+1),(-2.454,-1.17,1.17,2.454)):
        for seg in digits[num]:
            dx,dy,b,h=bars[seg];rectangle('pearl',x+dx,dy-10.076,b,h,.021)

def _crew(a,guide=False):
    for side in (-1,1):
        p=(0,side*.097,.92)
        knee=(.055,side*.126,.508)
        foot=(-.012,side*.173,.096)
        a.pin('graphite',p,knee,.089,6,.076)
        a.pin('graphite',knee,foot,.077,6,.06)
        a.block('black',(.059,side*.173,.065),(.26,.122,.126))
        shoulder=(0,side*.195,1.406)
        elbow=(.171,side*.294,1.58 if guide else 1.191)
        hand=(.233,side*.433 if guide else side*.214,1.831 if guide else 1.04)
        a.pin('graphite',shoulder,elbow,.066,5,.053)
        a.pin('graphite',elbow,hand,.056,5,.047)
        if guide:a.pin('ruby' if side>0 else 'cyan',hand,(.25,side*.511,2.114),.021,5)
    a.pin('graphite',(0,0,.87),(0,0,1.433),.152,7,.217)
    a.pin('red',(0,0,.993),(0,0,1.342),.173,7,.216)
    a.pin('pearl',(0,0,1.117),(0,0,1.16),.197,7,.199)
    a.pin('leather',(0,0,1.404),(0,0,1.682),.092,7,.113)
    a.pin('pearl',(0,0,1.626),(0,0,1.754),.143,7,.087)
    a.block('darkglass',(.103,0,1.603),(.049,.178,.07))

def _cart(a):
    a.block('steel',(0,0,.253),(1.72,.832,.235))
    a.block('pearl',(-.218,0,.62),(1.264,.791,.627))
    a.block('graphite',(-.217,0,.944),(1.137,.674,.09))
    for s in [-1,1]:
        for x in [-.537,.538]:
            a.pin('shadow',(x,s*.288,.167),(x,s*.455,.167),.166,8)
            a.pin('nickel',(x,s*.455,.167),(x,s*.472,.167),.083,7)
        a.block('cyan',(-.31,s*.4,.769),(.804,.017,.056))
    a.cable('steel',[(.422,-.31,.33),(.745,-.31,1.13),(.745,.31,1.13),(.422,.31,.33)],.038)
    a.block('amber',(-.734,0,1.026),(.121,.136,.115))

def build(w):
    # Keep all geometry inside the agreed radius of 27 station units.
    for n,delta,headings in [(26,0,(-16,-37,None)),(19,45,(-23,-5,-36)),(13,90,(-35,-12,-24))]:
        for pad,((u,d),angle) in enumerate(zip([(574,-185),(636,-161),(700,-187)],headings)):
            a=Placement(w.A((u+delta,w.val(n),d)),w.RIGHT,w.REAR,w.UP)
            group('Craft · Berth markings')
            _markings(a,w,n,pad,angle is not None)
            if angle is not None:
                group('Craft · Passenger shuttle')
                _taxi(a.turn((0,0,0),angle))
            group('Craft · Ground service')
            _crew(a.turn((-9.72,-4.26,.0),26),pad!=1)
            if pad==1 or n==13:
                _cart(a.turn((-10.07,1.75,.0),-76))
                _crew(a.turn((-9.19,1.31,0),163))
