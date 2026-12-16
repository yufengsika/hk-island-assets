"""01 | South stay promenade, tea room and the Line 09 forecourt.

Incremental detail on the 328.50 mPD plate. X/Y use the shared survey frame.
Only the local z values below are relative to that plate. The shop front,
shop steps, the original cable sockets, sky lobby and deck are retained.
"""
from math import sin, cos, pi, hypot, atan2, ceil

Z = 328.50
PREFIX = 'WK.01.PromenadeLife.'
TAU = 2*pi
TEA = 143.+18.5*335./23.


def _materials(s):
    for key,albedo,metal,rough in [
        ('pave','a9a699',.07,.68),('stone','8c918e',.06,.69),
        ('sand','c7bb9d',.08,.61),('pearl','cccabe',.14,.52),
        ('grain','aca698',.09,.66),('brick','a7836b',.04,.68),
        ('slate','697377',.13,.64),('flint','536062',.13,.6),
        ('basalt','414d50',.16,.61),('joint','747b76',.08,.68),
        ('iron','35414a',.52,.41),('frame','485861',.6,.37),
        ('rubber','1d2529',.04,.78),('grate','374143',.42,.45),
        ('alum','88989c',.61,.353),('nickel','bdc6c2',.73,.258),
        ('zinc','6d787b',.73,.44),('copper','a97b54',.58,.35),
        ('brass','bba06c',.57,.31),('indigo','233f54',.33,.33),
        ('jade','145851',.18,.39),('teal','28686a',.23,.31),
        ('leaf','2d513f',.09,.63),('hedge','486945',.01,.83),
        ('lime','748b4a',.02,.77),('wine','852d35',.27,.34),
        ('red','bb4532',.25,.38),('coral','d36244',.36,.31),
        ('amber','de9e36',.12,.48),('yellow','dec15b',.11,.57),
        ('plaster','e0d8bc',.11,.52),('tile','b2c2b1',.12,.34),
        ('cream','e6e1ce',.12,.42),('linen','d4c7a9',.03,.66),
        ('porcelain','f0e5cf',.04,.186),('pot','c3896c',.13,.51),('crust','c9803d',.04,.53),
        ('grain2','825943',.06,.49),('oak','b3825a',.11,.51),
        ('walnut','603f31',.05,.45),('leather','34645c',.04,.5),
        ('screen','13262e',.27,.276),('navy','233440',.31,.32),
        ('pool','326d73',.29,.211),('enamel','e1dfd5',.33,.335),
        ('ink','ede5d1',.04,.4),('display','365966',.34,.37),
    ]:
        s.mat('dl_'+key,'#'+albedo,metal,rough)
    s.mat('dl_glaze','#70a5ad',.2,.237,alpha=.219)
    s.mat('dl_smoke','#3c636b',.28,.231,alpha=.45)
    for key,rgb,emit in [('warm','ffe5ad',1.35),('white','e5f1e8',1.13),
                         ('mint','7addc8',.81),('sun','ffad53',1.18),('pink','ff6858',1.16)]:
        s.mat('dl_'+key,'#'+rgb,.13,.33,emit=emit)


def _blend(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _octo(x,y,w,d,c):
    a,b,c0,d0=x-w/2,x+w/2,y-d/2,y+d/2
    return [(a+c,c0),(b-c,c0),(b,c0+c),(b,d0-c),
            (b-c,d0),(a+c,d0),(a,d0-c),(a,c0+c)]


def _ellipse(x,y,rx,ry,n=12):
    return [(x+rx*cos(TAU*j/n),y+ry*sin(TAU*j/n)) for j in range(n)]


class _Kit:
    """Keep an estimate of non-text geometry during the cloud build."""
    def __init__(self,s,font,sign):
        self.s=s
        self.font=font
        self.sign=sign
        self.nt=0
        self.labels=0

    def group(self,name):
        self.s.group(PREFIX+name)

    def p(self,q):
        return q[0],q[1],q[2]+Z

    def B(self,x,y,z,l,w,h,m,yaw=0.):
        self.nt+=12
        self.s.box((x,y,z+Z),(l,w,h),'dl_'+m,yaw=yaw)

    def F(self,pts,m):
        self.nt+=len(pts)-2
        self.s.face([self.p(p) for p in pts],'dl_'+m)

    def beam(self,a,b,w,d,m):
        self.nt+=12
        self.s.beam(self.p(a),self.p(b),w,d,'dl_'+m)

    def rod(self,a,b,r,m,n=7):
        self.nt+=4*n-4
        self.s.rod(self.p(a),self.p(b),r,'dl_'+m,n=n)

    def slab(self,poly,a,b,m):
        self.nt+=4*len(poly)-4
        self.s.slab(poly,Z+a,Z+b,'dl_'+m)

    def top(self,poly,z,m):
        self.F([(x,y,z) for x,y in poly],m)

    def rect(self,x,y,z,w,d,m):
        self.top([(x+a*w*.5,y+b*d*.5) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],z,m)

    def strip(self,a,b,z,width,m):
        x,y=a
        u,v=b
        t=.5*width/max(hypot(u-x,v-y),.0001)
        dx,dy=-(v-y)*t,(u-x)*t
        self.top([(x-dx,y-dy),(u-dx,v-dy),(u+dx,v+dy),(x+dx,y+dy)],z,m)

    def text(self,string,x,y,z,w,h,m='warm',axis=(1,0)):
        self.labels+=len(string)
        self.sign(self.s,self.font,string,(x,y,z+Z),axis,w,h,'dl_'+m,.008)

    def light(self,key,x,y,z,w,d,power,temp=(1.,.795,.577)):
        self.s.deck_lights.append(('Deck.'+key,(x,y,z+Z),(w,d),power,temp))

    def tree(self,x,y,h,scale,angle):
        self.s.deck_trees.append((x,y,Z+h,scale,angle))


def _pavers(f):
    f.group('Walk.Stone')
    # Isolate the new paving between existing basement edges. The sky-access
    # ramp is at 471.16..497.16 and its bridge continues to 513.77.
    strips=[
        (125.,549.,2150.16,2159.83,'stone',3.45),
        (127.,557.,2159.83,2162.76,'slate',2.14),
        (134.,505.,2162.76,2166.31,'pave',1.83),
        (135.,481.,2166.31,2167.51,'grain',1.64),
        (137.,489.,2191.53,2199.47,'pave',2.4),
        (140.,486.,2199.47,2203.02,'stone',3.18),
        (141.,485.,2203.02,2207.28,'grain',1.97),
        (479.57,496.44,2166.32,2191.5,'pave',2.48),
        (488.98,496.44,2191.5,2207.27,'slate',2.48),
        (382.,495.,2207.30,2285.06,'pave',3.41),
        (495.,504.,2207.30,2285.06,'stone',2.25),
        (376.,572.,2285.06,2296.34,'stone',3.11),
        (376.,572.,2296.34,2306.03,'pave',2.27),
        (376.,572.,2306.03,2311.2,'grain',1.98),
    ]
    for i,(x0,x1,y0,y1,t,spacing) in enumerate(strips):
        x,y=(x0+x1)*.5,(y0+y1)*.5
        w,h=x1-x0,y1-y0
        f.rect(x,y,.009+i*.00037,w,h,t)
        n=max(1,round(w/spacing))
        for j in range(n):
            u=x0+j*w/n
            if j%7==0:
                f.rect(u+w/(2*n),y,.017,w/n-.03,h-.04,'grain' if t!='grain' else 'stone')
            f.rect(u,y,.021,.024,h,'joint')
        for j in range(max(1,round(h/1.06))):
            f.rect(x,y0+1.06*j,.022,w,.021,'joint')
    for x0,x1,y in [(128,468,2159.875),(140,482,2162.65),(144,476,2166.07),
                    (143,481,2192.404),(144,378,2206.72),(381,568,2285.23),
                    (381,570,2296.33),(389,569,2305.59)]:
        m=(x0+x1)*.5
        f.rect(m,y,.025,x1-x0,.189,'grate')
        for k in (-1,1):
            f.rect(m,y+.116*k,.026,x1-x0,.049,'alum')
        for j in range(int((x1-x0)/3.73)):
            f.rect(x0+.8+j*3.73,y,.027,.068,.171,'nickel')
    # Slip-resistant guide with return branches on both sides of the station.
    f.group('Walk.Tactile')
    for a,b in [((145,2164.68),(487.16,2164.68)),((486.95,2164.68),(486.95,2299)),
                ((144,2205),(486.95,2205)),((400.055,2205),(400.055,2298)),
                ((400.055,2298),(535.05,2298)),((432.95,2298),(432.95,2305.37)),
                ((529.12,2298),(529.12,2305.37))]:
        f.strip(a,b,.028,.341,'yellow')
        for u in (-.101,0,.101):
            dx,dy=(0,u) if a[1]==b[1] else (u,0)
            f.strip((a[0]+dx,a[1]+dy),(b[0]+dx,b[1]+dy),.031,.029,'amber')
    for x,y in [(486.95,2164.68),(400.055,2205),(486.95,2205),
                (400.055,2298),(432.95,2298),(486.95,2298),(529.12,2298),
                (432.95,2305.24),(529.12,2305.24)]:
        f.rect(x,y,.033,.832,.817,'amber')
        for i in range(7):
            for j in range(7):
                f.rect(x-.333+i*.111,y-.333+j*.111,.037,.059,.061,'yellow')


def _rail(f,pts,h,glazed=True):
    for x,y,z in pts:
        f.B(x,y,z+.086,.217,.183,.172,'iron')
        f.B(x,y,z+h*.51,.069,.075,h,'alum')
    for a,b in zip(pts,pts[1:]):
        def p(q,dz):
            return q[0],q[1],q[2]+dz
        f.beam(p(a,h),p(b,h),.081,.078,'nickel')
        f.beam(p(a,.146),p(b,.146),.102,.118,'frame')
        if glazed:
            f.F([p(a,.178),p(b,.178),p(b,h-.044),p(a,h-.044)],'glaze')
            f.beam(p(a,h-.156),p(b,h-.156),.039,.052,'copper')
        else:
            f.beam(p(a,h*.56),p(b,h*.56),.048,.063,'zinc')


def _stay(f,j):
    # Use exactly the west.anchor axis, section and clevis pitch.
    x,y=128.+28*j,2153.5
    dx,dy,dz=431.5+j*2.75-x,2362.7-y,650.-7.6*j-329.
    run=hypot(dx,dy)
    length=hypot(run,dz)
    ax,ay=dx/run,dy/run
    yaw=atan2(ay,ax)
    def pad(u,v,z):
        return x+ax*u-ay*v,y+ay*u+ax*v,z
    def socket(t,v=0):
        return pad(1.21*t*run/length,v,.5+1.21*t*dz/length)
    f.group('Stay.%02d.Shoe'%(j+1))
    # Stiffening shoe extends beyond the old fascia beneath the actual pad.
    left=x-7.54
    right=x+7.54
    f.slab([(left,2149.86),(left,2146.11),(left+1.77,2144.67),
            (right-1.77,2144.67),(right,2146.11),(right,2149.86)],-1.52,-.447,'frame')
    f.B(x,2144.617,-.877,11.43,.153,.421,'zinc')
    f.B(x,2144.526,-1.063,10.89,.089,.07,'sun')
    for k in (-1,1):
        xx=x+k*4.971
        f.beam((xx,2149.74,-9.41),(xx,2145.24,-1.42),.847,.912,'iron')
        f.beam((xx,2149.32,-5.04),(xx,2145.12,-1.49),.375,.413,'zinc')
        f.B(xx,2149.03,-9.12,1.29,.92,1.79,'frame')
        f.rod((xx-.763,2148.57,-8.99),(xx+.763,2148.57,-8.99),.438,'alum',8)
    # The anchor pad top is 329 minus .121*sin(slope), plus .9075.
    top=1.4075-.121*dz/length
    for side in (-1,1):
        u0=-.121*run/length
        f.B(*pad(u0,side*3.719,top+.068),10.41,.694,.142,'iron',yaw)
        f.B(*pad(u0,side*3.737,top+.148),10.15,.423,.062,'alum',yaw)
        for i in range(6):
            u=u0-4.622+i*1.85
            f.rod(pad(u,side*3.751,top+.169),pad(u,side*3.751,top+.287),
                  .137,'frame',6)
        # Cotter, thrust washers and oiling flats on the exposed pin ends.
        f.rod(socket(3,3.943*side),socket(3,4.11*side),.821,'iron',12)
        f.rod(socket(3,4.11*side),socket(3,4.225*side),.633,'alum',12)
        f.rod(socket(3,4.225*side),socket(3,4.33*side),.337,'copper',8)
        f.rod(socket(3,4.327*side),socket(3,4.434*side),.217,'frame',6)
    f.rod(socket(10.18),socket(10.49),1.086,'amber',14)
    f.rod(socket(14.31),socket(14.55),1.088,'zinc',14)
    f.rod(socket(15.09),socket(15.44),.709,'copper',12)
    # Follow the *rotated* footprint with a chamfered service fence. Leave
    # y=2163..2165.9 to the through promenade, including all door approaches.
    f.group('Stay.%02d.Guard'%(j+1))
    extent=5.445*ax+4.235*ay
    left=x-extent-.61
    right=x+extent+.61
    north=min(2159.97,y+5.445*ay+4.235*ax+.45)
    if j==0:
        left=max(121.,left)
    pts=[(left,2154.38 if j==0 else 2150.21,.02),
         (left,north-.82,.02),(left+.86,north,.02),(x-1.26,north,.02)]
    _rail(f,pts,1.21)
    _rail(f,[(x+1.26,north,.02),(right-.86,north,.02),
             (right,north-.82,.02),(right,2150.21,.02)],1.21)
    f.B(x,north,.574,2.45,.086,1.016,'iron')
    f.B(x,north+.048,.619,2.221,.038,.719,'teal')
    f.B(x,north+.077,.932,2.082,.026,.067,'amber')
    f.B(x,north,.135,2.332,.123,.12,'frame')
    for k in (-1,1):
        f.B(x+1.23*k,north,1.196,.151,.147,.133,'sun')
        f.B(x+.945*k,north+.079,.557,.124,.046,.462,'alum')
    for u in (-.525,-.267,-.009,.249,.507):
        f.beam((x+u,north+.095,.416),(x+u+.164,north+.095,.766),.078,.032,'yellow')


def _apron(f):
    for j in range(13):
        _stay(f,j)
    # Edge trench, curtain anchors and a continuous lower maintenance rail.
    # The external bridge crosses the old railing at x 497.2..513.8.
    f.group('Stay.Fascia')
    for a,b in [(124.,469.6),(516.1,549.)]:
        n=ceil((b-a)/6.82)
        for i in range(n):
            x=a+(i+.5)*(b-a)/n
            dx=(b-a)/n
            f.B(x,2150.109,.121,dx-.03,.18,.221,'zinc')
            f.B(x,2149.956,.872,dx-.02,.082,.062,'warm')
            f.B(x,2149.021,-1.919,dx-.034,.29,1.438,'iron' if i%4 else 'frame')
            f.B(x,2148.838,-2.438,dx-.069,.131,.139,'brass')
            f.B(x-dx*.45,2148.83,-1.967,.103,.218,1.325,'alum')
            if i%2==0:
                f.B(x,2148.77,-2.587,dx*.71,.127,.067,'white')
    for i in range(12):
        x=142.+i*28.
        f.B(x,2149.11,-11.44,14.1,2.06,.311,'frame')
        f.B(x,2148.097,-10.859,14.079,.071,.064,'alum')
        f.B(x,2148.097,-10.204,14.079,.078,.088,'alum')
        for k in range(6):
            f.B(x-6.86+k*2.744,2148.064,-10.85,.069,.081,1.24,'zinc')
        for k in (-1,1):
            f.beam((x+k*6.36,2149.82,-13.714),(x+k*6.36,2148.151,-11.55),
                    .213,.234,'zinc')


_FONT={
    'A':'00 49 59 90/23 73','B':'00 09 79 97 85 04/74 92 70 00',
    'C':'98 79 29 07 02 20 70 91','D':'00 09 69 97 92 60 00',
    'E':'99 09 00 90/05 75','F':'00 09 99/05 75','G':'98 79 29 07 02 20 90 94 54',
    'H':'00 09/05 95/99 90','I':'09 99/59 50/00 90','J':'09 99 92 70 20 02',
    'K':'09 00/99 04 90','L':'09 00 90','M':'00 09 53 99 90','N':'00 09 90 99',
    'O':'02 07 29 79 97 92 70 20 02','P':'00 09 79 97 95 74 04',
    'Q':'02 07 29 79 97 92 70 20 02/43 90','R':'00 09 79 97 95 74 04/54 90',
    'S':'98 79 29 07 05 94 92 70 20 01','T':'09 99/59 50','U':'09 02 20 70 92 99',
    'V':'09 40 50 99','W':'09 20 55 70 99','X':'09 90/00 99','Y':'09 54 99/54 50',
    'Z':'09 99 00 90','0':'20 02 07 29 79 97 92 70 20',
    '1':'26 59 50/10 90','2':'07 29 79 97 95 00 90','3':'09 79 97 85 74 92 70 00/34 74',
    '4':'09 04 94/79 70','5':'99 09 05 95 90 00','6':'99 09 00 90 95 05',
    '7':'09 99 30','8':'09 00 90 99 09/04 94','9':'00 90 99 09 05 95','.':'50 51',
    ':':'56 57/52 53','-':'05 95','>':'05 95/59 95 51'
}


def _letter(f,text,x,y,z,h,m='ink',axis=(1,0)):
    """Flush enamel marker strokes, with a separate carrier behind them."""
    start=-.5*(.833*len(text)-.225)
    for j,c in enumerate(text):
        if c not in _FONT:
            continue
        for path in _FONT[c].split('/'):
            seq=[((start+.833*j+.608*int(t[0])/9)*h,h*(int(t[1])/9-.5)) for t in path.split()]
            for (u,v),(a,b) in zip(seq,seq[1:]):
                q=.047*h/max(.0001,hypot(a-u,b-v))
                du,dv=q*(a-u),q*(b-v)
                pts=[(u-du+dv,v-dv-du),(a+du+dv,b+dv-du),
                     (a+du-dv,b+dv+du),(u-du-dv,v-dv+du)]
                f.F([(x+p*axis[0],y+p*axis[1],z+r) for p,r in pts],m)


def _bench(f,x,y,w,side=-1,back=True):
    for k in (-1,1):
        f.B(x+.351*w*k,y,.241,.175,.571,.419,'iron')
        f.B(x+.351*w*k,y,.094,.328,.621,.137,'zinc')
    for j in range(4):
        f.B(x,y+.15*(j-1.5),.481,w,.132,.076,'oak' if j%3 else 'grain2')
    if back:
        for k in (-1,1):
            u=x+k*(.5*w-.137)
            f.beam((u,y-.21*side,.41),(u,y-.347*side,.952),.042,.052,'iron')
            f.B(u,y,.705,.043,.496,.055,'alum')
            f.B(u,y+side*.217,.612,.043,.051,.201,'alum')
        for j in range(2):
            f.B(x,y-side*(.287+.032*j),.728+.153*j,w,.064,.125,'oak')


def _bin(f,x,y,side=1):
    f.slab(_octo(x,y,.741,.544,.089),.039,.871,'frame')
    f.B(x,y,.76,.752,.569,.132,'alum')
    f.B(x,y+.299*side,.765,.496,.044,.145,'rubber')
    f.B(x,y+.276*side,.289,.202,.038,.176,'teal')
    f.B(x,y,.88,.667,.47,.059,'zinc')


def _scope(f,x,y):
    f.rod((x,y,.039),(x,y,.129),.257,'iron',10)
    f.rod((x,y,.116),(x,y,1.217),.091,'zinc',9)
    f.rod((x,y,1.183),(x,y,1.357),.147,'alum',10)
    for k in (-1,1):
        f.B(x+.151*k,y,1.402,.062,.249,.276,'zinc')
        f.rod((x+.081*k,y-.227,1.446),(x+.081*k,y+.23,1.518),.087,'frame',8)
        f.rod((x+.081*k,y+.198,1.509),(x+.081*k,y+.268,1.529),.066,'rubber',8)
    f.rod((x-.206,y,1.404),(x+.206,y,1.404),.053,'brass',7)


def _garden(f,x,y,w,d,z,scale=None,colour='slate'):
    f.slab(_octo(x,y,w,d,.33),.021,z-.108,colour)
    f.slab(_octo(x,y,w+.13,d+.13,.37),z-.119,z,'pearl')
    f.slab(_octo(x,y,w-.357,d-.357,.23),z,z+.102,'hedge')
    if scale:
        f.tree(x,y,z+.06,scale,1.17*x+.19*y)


def _lookouts(f):
    for j in range(12):
        x=142.+j*28
        f.group('Lookout.%02d'%(j+1))
        f.top(_octo(x,2154.87,11.54,8.791,.873),.026,'grain' if j%3 else 'sand')
        for i in range(8):
            f.rect(x+(i-3.5)*1.27,2154.82,.03,.043,8.265,'brass')
        for k in (-1,1):
            f.rect(x+k*5.369,2154.86,.032,.071,7.76,'grate')
            _bench(f,x+k*3.424,2157.83,3.404)
            f.B(x+k*5.18,2155.65,.613,.227,.26,1.134,'iron')
            f.B(x+k*5.18,2155.65,1.056,.248,.265,.164,'warm')
        if j%2==1:
            _scope(f,x+3.67,2151.259)
            _bin(f,x-5.086,2158.49)
        if j%3!=1:
            _garden(f,x-3.512,2155.174,2.969,1.824,.54,.473)
        if j in (1,4,7,10):
            for k in (-1,1):
                f.B(x+5.441*k,2152.577,1.164,.094,3.47,2.267,'glaze')
                for b in (2150.913,2154.252):
                    f.B(x+5.441*k,b,1.197,.111,.109,2.34,'zinc')
                f.B(x+5.441*k,2152.577,2.303,.111,3.497,.104,'nickel')
            f.B(x-3.62,2150.177,.789,2.352,.069,.499,'teal')
            _letter(f,'VICTORIA',x-3.62,2150.226,.832,.214,'ink',(-1,0))
            _letter(f,'328.5',x-3.62,2150.227,.644,.102,'yellow',(-1,0))
    f.group('Lookout.SocketMarkers')
    for j in range(13):
        x=128.+j*28
        dx,dy=431.5+2.75*j-x,209.2
        y=min(2159.97,2153.95+(5.445*dy+4.235*dx)/hypot(dx,dy))
        f.B(x,y+.108,.644,1.774,.067,.544,'iron')
        _letter(f,'WK-%02d'%(j+1),x,y+.151,.641,.247,'warm',(-1,0))
    # Sleeves and service connections around the existing planters.
    f.group('Lookout.Parterres')
    for i in range(18):
        x=155.+i*18.87
        for y in (2161.13,2201.34):
            f.B(x,y+1.01,.342,5.849,.106,.401,'zinc')
            f.B(x,y+1.053,.541,5.89,.144,.099,'oak')
            f.B(x,y+1.019,.748,5.863,.038,.045,'warm')
            f.B(x,y,.089,6.156,2.039,.121,'basalt')
            for k in (-1,1):
                f.B(x+k*1.515,y,1.134,2.076,1.39,.211,'hedge')
                f.B(x+k*2.102,y,1.239,.789,1.281,.174,'lime')


_SHOPS=(
    ('SOUTH PIER','jade'),('HING KEE','wine'),('MINT','indigo'),
    ('LAI TEA','teal'),('HARBOUR','grain2'),('NOON','red'),
    ('TIM LEE','navy'),('PACIFIC','teal'),('MING KEE','wine'),
    ('BAKE','copper'),('STUDIO 09','indigo'),('TIDE','jade'),
    ('LEE OPTICAL','navy'),('NEW LUCK','red'),('YAT SING','teal'),
    ('PORT 77','copper'),('ORBIT','indigo'),('KOWLOON','jade'),
    ('MAN CHEONG','wine'),('VISTA','indigo'),('SHUN HING','red'),
    ('RIVER','teal'),('TELECOM','navy'))


def _storefront(f,x0,x1,y,n,row):
    bay=(x1-x0)/n
    f.group('Frontage.'+str(row))
    for i in range(n+1):
        u=x0+bay*i
        # Physical returns for the original curtain-wall piers. The lower
        # band meets the existing .56 m plinth, not the public walkway.
        f.B(u,y-.44,.938,.796,.212,.729,'slate')
        f.B(u,y-.513,1.307,.787,.129,.066,'nickel')
        f.B(u,y-.49,2.981,.479,.121,3.237,'frame')
        f.B(u,y-.563,2.951,.153,.042,2.919,'zinc')
        f.B(u,y-.693,4.504,.568,.632,.288,'iron')
        if i==n:
            break
        m=u+bay*.5
        featured=(row==0 and i==18)
        title,tint=_SHOPS[(i+row*7)%len(_SHOPS)]
        plane=y-.936
        if featured:
            f.text('萬昌冰室',m,y-.787,5.489,5.77,.877,'warm')
            _letter(f,title,m+4.673,y-.787,5.461,.268,'cream')
            _letter(f,'EST 2032',m-4.785,y-.787,5.442,.206,'cream')
        else:
            f.B(m,plane+.081,5.444,bay-.658,.163,1.058,tint)
            chinese={4:'海景',9:'餅家',14:'日昇',17:'西九',20:'順興'}.get(i) if row==0 else None
            if chinese:
                f.text(chinese,m-1.442,plane-.014,5.441,2.18,.711,'white')
                _letter(f,title,m+1.53,plane-.013,5.407,.31,'warm')
            else:
                _letter(f,title,m,plane-.017,5.459,min(.621,(bay-1.41)/(.833*len(title))),'warm')
            f.B(m,plane+.006,4.942,bay-.685,.462,.123,'copper' if i%4 else 'alum')
        for k in (-1,1):
            q=m+k*bay*.307
            f.B(q,y+.165,.698,.307*bay,.327,.216,'frame')
            f.B(q,y+.06,.829,.307*bay,.154,.067,'alum')
            f.B(q,y+.071,3.927,.307*bay,.199,.147,'alum')
            f.B(q,y+.104,2.163,.307*bay,.049,.041,'brass')
            if featured:
                continue
            # Glazed counters are built behind the existing real window,
            # leaving the centre of the first shop bay open for entry.
            f.B(q,y+1.272,.879,2.34,.85,.594,'walnut' if i%2 else 'teal')
            f.B(q,y+1.269,1.207,2.421,.911,.087,'porcelain')
            f.B(q,y+.859,1.501,2.334,.044,.569,'glaze')
            f.B(q,y+1.268,1.802,2.393,.908,.042,'glaze')
            f.B(q,y+1.251,4.484,2.289,.252,.094,'warm')
            for l in (-1,1):
                f.B(q+l*.548,y+1.216,1.414,.81,.469,.324,
                    ('red','amber','tile','navy','jade')[(i+l)%5])
        if not featured:
            f.B(m,y+5.742,3.79,6.24,.111,1.312,'display' if i%2 else 'tile')
            f.B(m,y+5.668,3.938,4.071,.06,.084,'white')
            f.B(m,y+5.668,3.658,2.863,.061,.078,'brass')
        # Casing and luminaire run beneath the existing projecting slab.
        f.B(m,y-2.565,5.884,bay-.128,.303,.158,'frame')
        f.B(m,y-2.565,5.792,bay-1.87,.166,.037,'white' if i%2 else 'warm')
        if i%3==0 or featured:
            f.beam((u,y-.302,4.446),(u,y-3.948,5.872),.142,.213,'iron')
            f.B(u,y-1.947,4.13,.239,1.607,1.429,tint)
            f.B(u,y-2.736,4.13,.278,.073,1.307,'warm')
            _letter(f,'%02d'%(i+1),u+.142,y-1.961,4.169,.552,'white',(0,1))
            _letter(f,'%02d'%(i+1),u-.142,y-1.961,4.169,.552,'white',(0,-1))
        if row==0 and i in (2,7,11,15,17,18,19,20,21):
            f.light('Shop.%02d'%i,m,y-2.28,5.603,7.84,1.39,412.)


def _teacup(f,x,y,z,k):
    f.rod((x,y,z),(x,y,z+.017),.089,'cream',9)
    f.rod((x,y,z+.013),(x,y,z+.112),.062,'enamel',10)
    f.rod((x,y,z+.113),(x,y,z+.117),.052,'grain2',9)
    f.B(x+.069*k,y,z+.067,.049,.028,.054,'enamel')


def _pastry(f,x,y,z,t):
    f.slab(_octo(x,y,.61,.416,.052),z,z+.021,'alum')
    for i in (-1,0,1):
        for j in (-1,1):
            u,v=x+.186*i,y+.098*j
            f.slab(_octo(u,v,.173,.139,.038),z+.021,z+.075,'grain2')
            f.slab(_octo(u,v,.151,.123,.042),z+.074,z+.099,
                   'crust' if (i+j+t)%3 else 'amber')


def _booth(f,x,y,i):
    # Raised platform is the original floor, +0.560 above the promenade.
    f.B(x,y,.633,1.22,.512,.082,'frame')
    for k in (-1,1):
        f.B(x+k*.54,y,.991,.074,.329,.716,'nickel')
    f.slab(_octo(x,y,1.951,.825,.091),1.298,1.338,'copper')
    f.slab(_octo(x,y,1.946,.814,.09),1.337,1.359,'cream')
    f.B(x+.61,y,1.437,.258,.139,.157,'iron')
    f.B(x+.61,y,1.526,.227,.121,.036,'linen')
    for k in (-1,1):
        v=y+.841*k
        f.B(x,v,.771,1.993,.508,.389,'walnut')
        f.B(x,v+.282*k,1.1,2.035,.141,1.055,'grain2')
        f.B(x,v+.282*k,1.634,2.073,.161,.067,'brass')
        f.slab(_octo(x,v-.048*k,1.941,.539,.064),.941,1.079,'leather' if i%2 else 'wine')
        for j in range(3):
            f.B(x+.627*(j-1),v+.169*k,1.337,.611,.162,.507,
                'leather' if i%2 else 'wine')
        f.B(x-.952,v+.262*k,1.062,.114,.154,.967,'copper')
    if i%2==0:
        _teacup(f,x-.62,y-.181,1.362,1)
        _teacup(f,x+.179,y+.202,1.362,-1)
        f.rod((x-.203,y,1.361),(x-.203,y,1.389),.172,'porcelain',11)
        f.slab(_octo(x-.203,y,.21,.191,.042),1.389,1.443,'crust')
    f.rod((x,y,3.187),(x,y,5.978),.017,'iron',5)
    f.rod((x,y,3.072),(x,y,3.298),.172,'copper',9)
    f.rod((x,y,2.92),(x,y,3.134),.297,'wine' if i%2 else 'jade',12)
    f.rod((x,y,2.889),(x,y,2.93),.264,'warm',12)


def _tea(f):
    # One complete bay in west.shops, i=18. The original 4 x 140 mm steps,
    # door opening and top light are retained. The central route stays open.
    x,y=TEA,2169.
    f.group('TeaRoom.Threshold')
    f.rect(x,y+8.77,.568,13.84,19.91,'tile')
    f.rect(x,y-.487,.57,3.15,1.571,'grate')
    f.rect(x,y+8.294,.571,3.204,15.96,'cream')
    for i in range(45):
        f.rect(x,y-1.379+.451*i,.573,13.742,.017,'stone')
    for i in range(31):
        f.rect(x-6.75+.45*i,y+8.39,.574,.017,19.54,'stone')
    for k in (-1,1):
        for i in range(14):
            f.top([(x+k*1.64,y+.281+i*1.12),(x+k*1.64+.146,y+.427+i*1.12),
                   (x+k*1.64,y+.573+i*1.12),(x+k*1.64-.146,y+.427+i*1.12)],.576,'wine')
        f.rect(x+k*1.814,y+8.066,.577,.076,15.733,'copper')
        f.B(x+k*6.772,y+9.75,3.281,.164,18.493,5.443,'plaster')
        f.B(x+k*6.669,y+9.781,1.264,.112,18.412,1.394,'tile')
        f.B(x+k*6.649,y+9.781,1.976,.134,18.472,.072,'copper')
        for n in range(6):
            v=y+2.167+n*2.91
            f.B(x+k*6.598,v,2.898,.066,2.636,1.628,'smoke' if k>0 else 'teal')
            for j in (-1,1):
                f.B(x+k*6.541,v+j*1.334,2.896,.089,.068,1.749,'walnut')
        f.B(x+k*1.698,y+.243,2.311,.127,.131,3.446,'brass')
        f.B(x+k*1.497,y+.065,2.012,.074,.132,.764,'alum')
        f.B(x+k*1.527,y+.117,2.399,.161,.189,.061,'brass')
        # Lever boxes, twin grille and glazed lower rail.
        f.B(x+k*1.824,y+.189,.876,.207,.099,.507,'copper')
        for j in range(5):
            f.B(x+k*1.824,y+.129,.751+.066*j,.167,.051,.027,'iron')
        f.B(x+k*5.671,y-.128,3.414,.78,.093,1.003,'wine')
        _letter(f,'09',x+k*5.671,y-.184,3.445,.303,'white')
    f.group('TeaRoom.Ceiling')
    f.B(x,y+9.661,5.683,13.411,18.516,.197,'cream')
    for i in range(6):
        v=y+1.648+i*3.018
        f.B(x,v,5.464,13.389,.188,.282,'grain2')
        f.B(x-1.518,v,5.286,6.808,.198,.094,'warm')
    for i in range(8):
        f.B(x-5.427+i*1.476,y+9.67,5.512,.063,18.314,.124,'brass')
    for i in range(3):
        v=y+3.871+i*5.606
        f.rod((x,v,4.17),(x,v,5.576),.034,'iron',7)
        f.rod((x,v,4.149),(x,v,4.398),.17,'jade',10)
        for k in range(4):
            a=.35*i+k*pi/2
            f.B(x+.612*cos(a),v+.612*sin(a),4.246,1.029,.173,.043,'walnut',a)
        f.rod((x,v,4.117),(x,v,4.171),.156,'warm',10)
    f.group('TeaRoom.Booths')
    for i in range(5):
        v=y+3.497+2.863*i
        _booth(f,x+5.267,v,i)
        f.light('Booth.%d'%i,x+5.267,v,2.808,1.51,1.052,42.)

    f.group('TeaRoom.Bakery')
    # Window case, with glass on three sides, four trays per shelf.
    u=x-4.38
    f.B(u,y+1.16,.904,3.207,1.174,.662,'jade')
    f.B(u,y+1.16,1.249,3.309,1.268,.093,'nickel')
    for k in (-1,1):
        f.B(u+1.595*k,y+1.16,1.96,.043,1.117,1.352,'glaze')
        for j in (-1,1):
            f.B(u+1.61*k,y+1.16+.58*j,1.969,.057,.044,1.429,'alum')
    f.B(u,y+.577,1.959,3.158,.029,1.354,'glaze')
    for j in range(3):
        z=1.331+.411*j
        f.B(u,y+1.138,z,3.168,1.121,.049,'nickel')
        f.B(u,y+.599,z+.045,3.16,.039,.064,'brass')
        f.B(u,y+.764,z+.29,3.042,.058,.054,'warm')
        for k in range(4):
            _pastry(f,u+(k-1.5)*.779,y+.989,z+.029,k+j)
    f.B(u,y+1.171,2.662,3.324,1.268,.096,'frame')
    f.B(u,y+.566,2.823,3.272,.057,.348,'wine')
    _letter(f,'HK  18',u,y+.523,2.819,.206,'warm')
    f.B(x+4.517,y+1.007,.974,3.479,.863,.786,'jade')
    f.B(x+4.517,y+1.01,1.395,3.568,.939,.079,'cream')
    for i in range(5):
        p=x+3.238+.608*i
        f.rod((p,y+1,1.431),(p,y+1,1.497),.222,'tile',10)
        f.rod((p,y+1,1.499),(p,y+1,1.651),.167,'crust' if i%2 else 'amber',10)
    f.group('TeaRoom.Counter')
    # A stainless-steel tea station, a waiter aisle and a genuine return
    # behind the till. The counter faces east along the length of the bay.
    f.B(x-3.156,y+8.144,1.059,1.132,10.41,.988,'jade')
    f.B(x-3.121,y+8.144,1.599,1.348,10.601,.129,'cream')
    f.B(x-2.482,y+8.144,1.529,.087,10.479,.142,'brass')
    f.B(x-2.464,y+8.144,1.435,.043,10.431,.057,'warm')
    f.B(x-2.481,y+8.144,.71,.121,10.474,.214,'frame')
    for i in range(13):
        f.B(x-2.556,y+3.186+.814*i,1.099,.089,.061,.686,'tile')
    for i in range(5):
        v=y+5.018+i*1.628
        f.rod((x-1.918,v,.584),(x-1.918,v,.655),.258,'alum',10)
        f.rod((x-1.918,v,.631),(x-1.918,v,1.273),.063,'nickel',7)
        f.rod((x-1.918,v,1.211),(x-1.918,v,1.315),.227,'wine',10)
        _teacup(f,x-2.714,v,1.667,1)
    f.B(x-2.981,y+3.731,1.814,.351,.596,.306,'frame')
    f.B(x-2.922,y+3.731,2.045,.071,.654,.369,'screen')
    f.B(x-2.874,y+3.731,2.053,.032,.592,.288,'display')
    for i in range(4):
        f.B(x-2.844,y+3.603,2.129-.057*i,.022,.271-.044*i,.017,'mint')
    f.B(x-5.873,y+9.376,1.104,1.205,13.17,1.057,'zinc')
    f.B(x-5.87,y+9.376,1.651,1.265,13.272,.067,'alum')
    for i in range(7):
        v=y+3.712+i*1.844
        f.B(x-5.225,v,1.116,.074,1.768,.898,'alum')
        f.B(x-5.151,v,1.44,.078,1.207,.045,'nickel')
        if i<3:
            f.rod((x-5.668,v,1.712),(x-5.668,v,2.543),.319,'alum',14)
            f.rod((x-5.668,v,2.521),(x-5.668,v,2.579),.349,'frame',14)
            f.B(x-5.311,v,1.969,.234,.127,.061,'nickel')
            f.B(x-5.204,v,1.931,.071,.089,.106,'brass')
        else:
            for j in range(3):
                f.B(x-5.964,v,2.083+.361*j,.939,1.637,.049,'porcelain')
                f.B(x-5.924,v,2.234+.361*j,.678,1.153,.256,('tile','teal','pot')[j])
    f.B(x-3.15,y+3.303,3.71,4.623,.168,1.162,'jade')
    _letter(f,'MILK  TEA',x-3.15,y+3.205,3.941,.309,'warm')
    _letter(f,'18   22   36',x-3.15,y+3.206,3.417,.22,'ink')
    for k in (-1,1):
        f.B(x-3.15+k*1.886,y+3.303,4.628,.057,.059,1.141,'iron')
    f.group('TeaRoom.Kitchen')
    f.B(x,y+18.726,3.061,12.976,.278,4.858,'tile')
    f.B(x,y+18.561,3.767,7.675,.212,1.225,'wine')
    _letter(f,'MAN CHEONG',x,y+18.431,3.825,.543,'cream')
    f.B(x,y+16.674,1.097,6.549,1.122,1.063,'jade')
    f.B(x,y+16.674,1.693,6.731,1.198,.152,'alum')
    for i in range(5):
        f.B(x-2.624+i*1.311,y+16.49,2.09,.089,.079,.723,'nickel')
    f.B(x,y+16.478,2.485,5.451,.88,.089,'alum')
    f.B(x,y+16.029,2.409,5.141,.079,.051,'warm')
    for i in range(4):
        f.light('Tea.%d'%i,x-1.34,y+2.433+i*4.266,4.93,6.3,3.7,234.)
    f.light('Pastry',x-4.411,y+1.192,3.19,3.12,.521,63.)


def _service(f):
    # North face of the south shop bar, behind its original solid rear wall.
    f.group('Arcade.Delivery')
    for j in range(17):
        x=154.+18.85*j
        y=2190.
        f.B(x,y+.128,3.297,15.76,.233,5.472,'slate' if j%3 else 'grain2')
        f.B(x,y+.191,1.031,15.86,.401,.829,'basalt')
        for k in (-1,1):
            f.B(x+k*6.71,y+.285,3.651,.377,.46,6.064,'alum')
            f.B(x+k*6.71,y+.379,1.237,.601,.619,1.372,'zinc')
            f.B(x+k*4.509,y+.278,3.486,3.09,.071,3.496,'display')
            f.B(x+k*4.509,y+.357,4.722,2.963,.136,.17,'warm')
            for i in range(4):
                f.B(x+k*4.509,y+.346,2.073+i*.262,2.987,.108,.077,'frame')
        # Recessed louvred plant access and small clerestory.
        f.B(x,y+.281,2.181,4.377,.169,3.093,'iron')
        for i in range(8):
            f.B(x,y+.403,1.007+.326*i,4.173,.134,.103,'zinc')
        f.B(x,y+.341,4.366,3.333,.103,.787,'teal')
        _letter(f,'L-%02d'%(j+1),x,y+.416,4.381,.357,'ink',(-1,0))
        f.B(x,y+1.513,5.185,15.647,2.894,.215,'zinc')
        f.B(x,y+2.918,5.098,15.623,.272,.241,'frame')
        f.B(x,y+2.728,5.033,13.782,.148,.061,'white')
        for k in (-1,1):
            f.beam((x+6.71*k,y+.239,3.916),(x+6.71*k,y+2.757,5.136),.109,.163,'alum')
            f.B(x+k*5.379,y+.207,8.811,4.936,.497,3.973,'display')
            f.B(x+k*5.379,y+.469,8.827,.153,.108,3.841,'nickel')
        if j%3==2:
            f.light('Lane%02d'%j,x,y+2.6,4.882,7.11,1.382,327.)
    # Existing Y-shaped columns carry a narrow gallery at y=2197 & 2289.
    f.group('Arcade.ColumnShoes')
    for x0,n,y in ((150.,23,2197.),(396.,15,2289.)):
        for i in range(n+1):
            x=x0+i*8.11
            f.rod((x,y,.014),(x,y,.274),.362,'basalt',8)
            f.rod((x,y,.265),(x,y,.569),.241,'zinc',8)
            f.rod((x,y,.539),(x,y,.586),.259,'brass',8)
            f.B(x,y-.189,1.42,.171,.091,.68,'indigo')
            f.B(x,y-.236,1.523,.138,.017,.139,'warm')
            if i%4==1:
                f.B(x,y-1.576,3.176,.147,1.713,.752,'indigo')
                _letter(f,'09' if y>2250 else 'WK',x+.092,y-1.576,3.176,.397,'ink',(0,1))
                _letter(f,'09' if y>2250 else 'WK',x-.092,y-1.576,3.176,.397,'ink',(0,-1))


def _clock(f,x,y):
    # Two-sided clock at the end of the northbound public hall. Set to 18:42,
    # matching the first departure on the existing Line 09 signs.
    f.group('Court.Clock')
    f.slab(_octo(x,y,3.631,1.87,.356),.026,.347,'basalt')
    f.slab(_octo(x,y,3.776,1.992,.412),.327,.524,'stone')
    for k in (-1,1):
        f.beam((x+.466*k,y,.48),(x+.501*k,y,3.53),.284,.37,'teal')
        f.beam((x+.501*k,y,3.47),(x+1.539*k,y,5.72),.28,.377,'teal')
        f.beam((x+.466*k,y-.192,.48),(x+.501*k,y-.192,3.494),.045,.051,'brass')
        f.rod((x+1.33*k,y,5.731),(x+1.695*k,y,5.731),.131,'copper',8)
    z=5.732
    f.rod((x,y-.337,z),(x,y+.337,z),1.472,'teal',36)
    for j in (-1,1):
        f.rod((x,y+.335*j,z),(x,y+.381*j,z),1.34,'brass',36)
        f.rod((x,y+.382*j,z),(x,y+.399*j,z),1.291,'cream',36)
        for i in range(60):
            a=TAU*i/60.
            r=1.11 if i%5 else .971
            f.beam((x-r*sin(a)*j,y+j*.411,z+r*cos(a)),
                   (x-1.213*sin(a)*j,y+j*.411,z+1.213*cos(a)),
                   .023 if i%5 else .078,.023,'iron')
        for a,r,w,m in [(TAU*6.7/12,.715,.094,'teal'),(TAU*.7,1.007,.061,'wine')]:
            f.beam((x+.179*sin(a)*j,y+.457*j,z-.179*cos(a)),
                   (x-r*sin(a)*j,y+.457*j,z+r*cos(a)),w,.042,m)
        f.rod((x,y+.452*j,z),(x,y+.507*j,z),.103,'copper',10)
        _letter(f,'WK',x,y+.415*j,z+.478,.173,'wine',(-j,0))
    f.B(x,y,2.723,3.23,.719,.721,'iron')
    _letter(f,'18:42',x,y-.371,2.724,.38,'warm')
    _letter(f,'18:42',x,y+.371,2.724,.38,'warm',(-1,0))


def _court_roof(f,x,y,n,step,tint):
    # The rain canopy springs from two rows of branched piers. Glass strips
    # between the ribs admit skylight. The gutters return to the downpipes.
    f.group('Court.Canopy.'+str(round(x)))
    for i in range(n+1):
        v=y+step*i
        def q(j,dv=0):
            a=j*.25
            return (x+6.22*a,v+dv,5.131+.817*abs(a)**1.64)
        for k in (-1,1):
            u=x+k*4.117
            f.slab(_octo(u,v,1.03,.997,.227),.018,.33,'basalt')
            f.rod((u,v,.31),(u,v,.752),.337,'alum',8)
            f.rod((u,v,.711),(u,v,3.851),.169,tint,9)
            f.rod((u,v,3.733),(u,v,3.994),.209,'nickel',8)
            for j in (1,4):
                f.beam((u,v,3.828),q(j*k),.144,.243,'alum')
            if i%3==0:
                f.rod((u+k*.241,v,.045),(u+k*.241,v,5.231),.061,'copper',7)
                f.beam((u+k*.241,v,5.217),q(0),.104,.131,'zinc')
            if i<n:
                f.B(x+k*6.258,v+step*.5,5.931,.254,step,.344,tint)
                f.B(x+k*6.163,v+step*.5,5.763,.143,step-.223,.061,'white')
        for j in range(-4,4):
            f.beam(q(j),q(j+1),.161,.208,'frame')
            if i==n:
                continue
            p=[q(j),q(j+1),q(j+1,step),q(j,step)]
            f.F(p,'glaze' if j in (-3,-1,0,2) else 'enamel')
            f.beam(q(j),q(j,step),.087,.109,'zinc')
        if i==n:
            continue
        f.B(x,v+step*.5,5.077,.367,step,.241,'grate')
        f.B(x,v+step*.5,4.913,.108,step-.311,.086,'warm')
        if i%2==0:
            f.light('Canopy.%d.%d'%(round(x),i),x,v+step*.5,4.72,7.828,step-.153,
                    326.,(.895,.913,1.))


def _terminal(f,x,y,j):
    """Ticket or map pedestal seen at walking distance, facing the centre."""
    f.slab(_octo(x,y,1.329,1.194,.137),.021,.212,'basalt')
    f.slab(_octo(x,y,1.188,1.042,.164),.175,2.421,'teal' if j%2 else 'wine')
    f.B(x,y-.483,1.414,1.032,.195,1.832,'iron')
    f.B(x,y-.601,1.621,.884,.067,.728,'screen')
    f.B(x,y-.642,1.843,.812,.038,.128,'display')
    _letter(f,'09',x-.254,y-.668,1.851,.097,'mint')
    for i in range(4):
        for k in (-1,1):
            f.B(x+k*.182,y-.644,1.365+.107*i,.328,.026,.082,'teal' if i!=j%4 else 'copper')
    f.B(x,y-.65,1.111,1.04,.358,.116,'alum')
    f.B(x+.264,y-.682,1.177,.157,.168,.03,'screen')
    f.B(x+.264,y-.703,1.199,.118,.077,.018,'mint')
    f.B(x-.056,y-.616,.73,.752,.146,.16,'rubber')
    f.B(x-.052,y-.689,.667,.609,.121,.031,'nickel')
    f.B(x,y-.625,2.174,.821,.088,.124,'warm')
    f.B(x,y,2.407,1.277,1.136,.126,'zinc')


def _street_cart(f,x,y,name,tint,rev):
    """Small shop or service stall facing the public cross-aisle."""
    f.group('Court.'+name.replace(' ','_'))
    k=1 if rev else -1
    f.slab(_octo(x,y,7.37,3.723,.301),.014,.141,'basalt')
    f.B(x,y-k*1.453,1.691,7.013,.327,3.153,'frame')
    f.B(x,y-k*1.241,1.533,6.457,.132,2.364,tint)
    for i in range(4):
        v=x-2.56+1.709*i
        f.B(v,y-k*1.119,2.065,1.516,.157,.839,'display')
        f.B(v,y-k*.999,2.213,1.166,.072,.099,'warm')
        f.B(v,y-k*.999,1.931,.711,.077,.069,'cream')
        f.B(v,y-k*.913,1.018,1.568,.53,.823,'alum')
        f.B(v,y-k*.875,1.455,1.655,.548,.083,'nickel')
    for j in (-1,1):
        f.B(x+3.438*j,y,1.719,.187,3.117,3.175,'glaze')
        for a in (-1,1):
            f.B(x+3.417*j,y+1.547*a,1.776,.194,.184,3.341,'alum')
    f.B(x,y+1.045*k,.699,6.64,.94,1.131,tint)
    f.B(x,y+1.04*k,1.296,6.703,1.01,.114,'cream')
    f.B(x,y+1.548*k,1.207,6.527,.087,.077,'brass')
    for i in range(7):
        f.B(x-2.64+.878*i,y+1.501*k,.692,.073,.049,.904,'brass')
    f.B(x-1.939,y+1.171*k,1.713,2.383,.63,.711,'glaze')
    f.B(x-1.939,y+1.171*k,2.088,2.482,.718,.068,'alum')
    f.B(x+2.323,y+1.159*k,1.541,.683,.328,.419,'frame')
    f.B(x+2.323,y+1.331*k,1.624,.611,.041,.178,'screen')
    f.B(x+2.323,y+1.354*k,1.618,.213,.014,.04,'mint')
    for i in range(3):
        f.B(x-2.689+.784*i,y+1.151*k,1.489,.604,.397,.279,
            ('amber','pot','tile')[i])
    f.slab(_octo(x,y,7.913,4.37,.371),3.19,3.46,'frame')
    f.B(x,y+2.16*k,3.33,7.413,.243,.661,tint)
    _letter(f,name,x,y+2.309*k,3.331,.397,'warm',(-k,0))
    f.B(x,y+1.969*k,3.041,7.093,.142,.103,'white')
    for i in range(8):
        f.B(x-3.137+.895*i,y,3.532,.541,3.91,.146,'zinc')
    f.light('Stall.'+name,x,y+k*1.131,2.863,5.537,1.476,139.)


def _bed(f,x,y,rx,ry,alt):
    """A planted perimeter and precast coping wrap the retention bed."""
    n=18
    def rim(t,w,z):
        return (x+(rx+w)*cos(t),y+(ry+w)*sin(t),z)
    f.slab(_ellipse(x,y,rx,ry,n),.023,.481,'slate')
    f.slab(_ellipse(x,y,rx+.148,ry+.148,n),.474,.579,'pearl')
    f.slab(_ellipse(x,y,rx-.361,ry-.357,n),.578,.773,'hedge')
    for j in range(n):
        a,b=j*TAU/n,(j+1)*TAU/n
        f.beam(rim(a,-.131,.581),rim(b,-.131,.581),.334,.069,'oak')
        f.beam(rim(a,.017,.314),rim(b,.017,.314),.088,.041,'warm' if j%3==0 else 'alum')
        if j%3!=1:
            u,v,_=rim(a,-.923,.788)
            f.slab(_ellipse(u,v,.493,.638,7),.751,.963,'lime')
    for k in (-1,1):
        f.tree(x+k*rx*.254,y+k*ry*.503,.703,.714+.147*((k+alt)%3),alt*.343+k*2.113)
    if alt%2==0:
        f.tree(x-rx*.386,y,.738,.851,alt*1.809)


def _heading(f,x,y,body,word,ident):
    # The curb-facing side uses physical Chinese type, the rear the alternate
    # air terminal and 09 transfer markings. Set well above walking height.
    f.B(x,y,3.824,8.117,.398,1.363,'iron')
    f.B(x,y-.206,3.813,8.017,.054,1.227,'teal')
    f.B(x-3.177,y-.243,3.81,1.577,.055,1.237,'wine')
    _letter(f,ident,x-3.171,y-.283,3.817,.691,'white')
    f.text(body,x-.371,y-.261,3.966,2.541,.482,'white')
    _letter(f,word,x-.326,y-.273,3.482,.21,'ink')
    _letter(f,'>',x+2.681,y-.257,3.872,.693,'white')
    _letter(f,'P09   >',x,y+.209,3.82,.581,'ink',(-1,0))
    f.B(x,y,3.083,7.97,.179,.073,'warm')
    for k in (-1,1):
        f.rod((x+3.254*k,y,4.504),(x+3.254*k,y,5.542),.052,'alum',7)


def _guide(f,x,y):
    """Sloped district directory, based on the actual circulation diagram."""
    f.slab(_octo(x,y,2.673,1.077,.142),.043,.266,'basalt')
    for k in (-1,1):
        f.B(x+k*.931,y,.783,.161,.611,1.141,'zinc')
    f.B(x,y,1.187,2.712,1.04,.171,'frame')
    def surface(u,v):
        return x+u,y+v,1.519+.434*v
    f.F([surface(a,b) for a,b in [(-1.317,-.539),(1.317,-.539),(1.317,.539),(-1.317,.539)]],
        'screen')
    for k in (-1,1):
        f.beam(surface(-1.334,.562*k),surface(1.334,.562*k),.061,.086,'nickel')
        f.beam(surface(1.334*k,-.562),surface(1.334*k,.562),.061,.086,'nickel')
    f.B(x,y+.511,1.509,2.624,.083,.471,'frame')
    for a,b,m in [
        ((-1.24,.361),(1.24,.361),'pink'),((-.676,.28),(.39,.28),'white'),
        ((-.31,.302),(-.31,-.215),'mint'),((.652,.302),(.652,-.363),'mint'),
        ((-1.14,-.363),(.991,-.363),'mint'),((-1.14,-.217),(.652,-.217),'mint'),
        ((.654,-.363),(.94,-.487),'sun')]:
        f.beam(surface(*a),surface(*b),.021,.018,m)
    for i in range(8):
        a=-1.029+i*.192
        f.beam(surface(a,.139),surface(a,.019),.112,.031,'teal')
        f.beam(surface(a,-.259),surface(a,-.312),.114,.029,'copper')
    for i in range(4):
        f.beam(surface(.812,.258-i*.112),surface(1.161,.258-i*.112),.043,.029,'ink')


def _court(f):
    # Preserve the two original northbound lines at 400.055 and 487.16.
    # A third crossing at 437.65 is continuous to the gallery at y=2281.
    f.group('Court.Inlay')
    for x in (401.96,421.53,433.1,442.17,457.23,475.75):
        f.rect(x,2245.82,.024,1.069,68.76,'slate')
        for k in (-1,1):
            f.rect(x+k*.433,2245.82,.026,.047,68.77,'brass')
    for j in range(8):
        y=2213.233+j*9.116
        f.rect(440.11,y,.027,67.44,.167,'pearl')
        for i in range(5):
            f.rect(436.942+i*.344,y,.031,.129,.307,'brass')
    for u in (437.51,437.65,437.79):
        f.rect(u,2242.966,.032,.064,75.868,'yellow')
    f.rect(443.182,2281.,.033,11.323,.265,'yellow')
    f.rect(448.715,2289.451,.034,.265,17.197,'yellow')
    for x,y in [(437.65,2205.),(437.65,2281.),(448.715,2281.),(448.715,2298.)]:
        f.rect(x,y,.036,.737,.734,'amber')
        for j in range(7):
            f.rect(x-.302+j*.102,y,.04,.039,.601,'yellow')
    _court_roof(f,413.73,2220.3,6,8.714,'teal')
    _court_roof(f,466.04,2221.12,6,7.338,'wine')
    _street_cart(f,413.73,2225.07,'EAST PIER','wine',True)
    _street_cart(f,413.73,2251.492,'HOP YICK','jade',False)
    _street_cart(f,466.04,2260.213,'AIR TAXI','indigo',False)
    _street_cart(f,466.04,2224.542,'P09','wine',True)
    f.group('Court.Tickets')
    _heading(f,413.73,2220.3,'西九龍','WEST KOWLOON','09')
    _heading(f,466.04,2221.12,'空中港','AIR TAXI','A')
    for i in range(4):
        _terminal(f,463.23+1.859*i,2240.16,i)
    _guide(f,413.73,2238.86)
    _guide(f,466.11,2245.26)
    f.group('Court.Waiting')
    for x,y in [(413.73,2233.04),(413.73,2243.61),(413.73,2261.92),
                (413.73,2266.41),(466.04,2231.49),(466.04,2251.86)]:
        _bench(f,x,y,5.17)
        _bench(f,x,y+.958,5.17,1,False)
        _bin(f,x-3.064,y+.36,-1)
    _clock(f,466.91,2273.606)
    f.group('Court.Gardens')
    for i,(x,y,rx,ry) in enumerate([(426.74,2226.22,3.63,8.84),(450.39,2223.91,4.54,5.81),
                                      (427.01,2251.49,3.85,6.73),(449.83,2242.02,4.23,8.51),
                                      (426.28,2270.12,3.86,5.0),(451.21,2265.83,4.37,8.64)]):
        _bed(f,x,y,rx,ry,i)
    for i,(x,y) in enumerate([(427.,2214.),(449.41,2212.97),(427.28,2239.648),
                                (450.69,2233.4),(426.818,2262.108),(450.33,2254.34)]):
        _bench(f,x,y,4.114,1 if i%2 else -1)
    for i,(x,y) in enumerate([(403.752,2210.93),(402.6,2230.61),(402.73,2263.918),
                                (481.36,2220.31),(480.83,2242.78),(481.223,2268.72),
                                (517.661,2184.66),(533.298,2184.66),(549.211,2184.66)]):
        _garden(f,x,y,2.916,3.07,.51,.73+.08*(i%4),'zinc')
        _bin(f,x,y+2.341)
    f.group('Court.Lamps')
    for x in (404.61,480.49):
        for i in range(5):
            y=2215.451+15.056*i
            f.rod((x,y,.064),(x,y,.571),.196,'frame',8)
            f.rod((x,y,.552),(x,y,4.607),.079,'alum',7)
            for k in (-1,1):
                f.beam((x,y,4.306),(x+k*1.296,y,4.951),.108,.101,'alum')
                f.B(x+k*1.583,y,4.951,.947,.311,.152,'frame')
                f.B(x+k*1.583,y,4.863,.876,.253,.071,'white')


def _south(f):
    f.group('Walk.SouthEnd')
    # Keep the north/south transfer on x=487.16 and the south staircase on
    # x=509.5 clear. These bands lie to the east of the arrival gangway.
    for j in range(8):
        u=500.586+j*8.49
        f.rect(u,2176.66,.021,8.429,20.973,'stone' if j%3 else 'grain')
        for i in range(5):
            f.rect(u-3.387+i*1.699,2176.66,.023,.034,20.944,'joint')
    for j in range(4):
        u=517.86+j*11.397
        _garden(f,u,2170.58,6.231,2.473,.511,.64+.084*j)
        _bench(f,u,2172.43,4.978,1)
    for i in range(5):
        u=505.05+i*12.25
        f.rect(u,2189.15,.017,12.19,3.973,'pave')
        f.rect(u,2188.061,.019,12.23,.117,'brass')


def build(s,g):
    """Fit out the existing WK deck, preserving its elevations and platform connections."""
    from wayfinding import _Type
    from square import sign
    _materials(s)
    if getattr(s,'deck_trees',None) is None:
        s.deck_trees=[]
    if getattr(s,'deck_lights',None) is None:
        s.deck_lights=[]
    font=_Type()
    try:
        f=_Kit(s,font,sign)
        _pavers(f)
        _apron(f)
        _lookouts(f)
        _storefront(f,143.,478.,2169.,23,0)
        _storefront(f,145.,382.,2210.,19,1)
        _storefront(f,498.,584.,2195.,8,2)
        _tea(f)
        _service(f)
        _court(f)
        _south(f)
        print('WK promenade | geometry before Chinese signs and trees',f.nt,
              'glyphs',f.labels,'tree locations',len(s.deck_trees),
              'area lights',len(s.deck_lights),flush=True)
    finally:
        font.close()
    # From the harbour rail towards the gap between the southern stays and ICC.
    s.camera('01.WK09_StayView',(421.86,2152.67,330.184),(143.2,1868.46,335.92),lens=18.7)
    s.camera('01.WK09_HarbourStreet',(427.32,2163.31,330.146),(404.68,2168.68,331.78),lens=21.4)

    s.camera('01.WK09_BingSutt',(412.796,2170.117,330.63),(410.61,2180.554,330.917),lens=19.8)
    s.camera('01.WK09_TeaWindow',(411.85,2178.725,330.55),(413.411,2168.75,330.856),lens=22.5)
    s.camera('01.WK09_Plaza',(436.915,2213.737,330.16),(411.51,2241.367,331.71),lens=25.5)
