"""P09 | stopped 7-car working on the south track, West Kowloon.

All dimensions in metres PD. The existing track and platform are retained.
Bodywork is assembled around the apertures, including the six gangways.
Local car coordinates are X along the line, Y across, Z above the saloon.
"""
from math import hypot


GROUP = 'WK.01.Line09.Local.'
CENTRES = tuple(419.+18*i for i in range(7))
DOORS = (-5.,0.,5.)
TRACK = 2331.92
# Existing raised warning strip: 331.08 + .11/2. Keep its top visible.
FLOOR = 331.135
SCREEN = 2329.72
EDGE = 2329.946


def _palette(s):
    for key,rgb,metal,rough in [
        ('alum','a9b4b6',.72,.32),('sill','808e91',.63,.41),
        ('enamel','ede8db',.27,.37),('stove','d3d6cf',.33,.43),
        ('liner','ede7d7',.06,.58),('shoal','a4b0b0',.09,.68),
        ('flint','607075',.29,.59),('trim','40545d',.52,.34),
        ('gasket','20282e',.04,.74),('bellows','2c353b',.04,.69),
        ('panel','12262f',.41,.26),('grille','475253',.43,.45),
        ('salmon','c0443b',.28,.41),('wine','872e36',.2,.44),
        ('pole','bc5841',.58,.27),('gold','ecae44',.14,.42),
        ('pad','346f80',.13,.47),('pad2','42687b',.09,.51),
        ('priority','b6683d',.09,.53),('porcelain','ccc7b7',.1,.52),
        ('pave','9b9e98',.12,.59),('slab','7a8585',.29,.54),
        ('hatch','3c5d66',.23,.57),('stripe','e0ce7f',.07,.57),
        ('ink','e3eee6',.13,.43),('teal','126366',.2,.4),
        ('edge','c39950',.31,.51),('wind','254252',.52,.2),
        ('rubber','172126',.01,.8),('groove','4d595c',.11,.58),
        ('foot','969b93',.01,.7)]:
        s.mat('l9_'+key,'#'+rgb,metal,rough)
    s.mat('l9_glass','#78a8b0',.26,.19,alpha=.195)
    s.mat('l9_tint','#598593',.28,.2,alpha=.317)
    s.mat('l9_led','#fff2d6',.04,.31,emit=1.76)
    s.mat('l9_tube','#e0f4f0',.04,.33,emit=1.34)
    s.mat('l9_open','#60ecc5',.04,.33,emit=1.4)
    s.mat('l9_stop','#ff7959',.04,.34,emit=1.23)
    s.mat('l9_time','#ffd68b',.04,.36,emit=1.26)


class _Room:
    def __init__(self,s,x,y=TRACK):
        self.s = s
        self.x = x
        self.y = y

    def p(self,a,b,z):
        return self.x+a,self.y+b,FLOOR+z

    def box(self,x,y,z,w,d,h,m):
        self.s.box(self.p(x,y,z),(w,d,h),'l9_'+m)

    def beam(self,a,b,w,h,m):
        self.s.beam(self.p(*a),self.p(*b),w,h,'l9_'+m)

    def rod(self,a,b,r,m,n=7):
        self.s.rod(self.p(*a),self.p(*b),r,'l9_'+m,n=n)

    def yz(self,x0,x1,profile,m):
        # Profile normal is +X, suitable for either side of the coach.
        area = sum(y*z1-z*y1 for (y,z),(y1,z1) in zip(profile,profile[1:]+profile[:1]))
        if area<0:
            profile=profile[::-1]
        self.s.loft([[self.p(u,y,z) for y,z in profile] for u in (x0,x1)],'l9_'+m)

    def light(self,key,x,y,z,w,d,power,rgb):
        self.s.line09_lights.append((key,self.p(x,y,z),(w,d),power,rgb))


# Strokes on physical enamel and dot-matrix panels. No font dependency.
_GLYPHS = {
    '0':('09 99 90 00 09',), '1':('27 59 50','10 90'),
    '2':('09 99 95 05 00 90',), '3':('09 99 90 00','05 95'),
    '4':('09 04 94','79 70'), '5':('99 09 05 95 90 00',),
    '6':('99 09 00 90 95 05',), '7':('09 99 40',),
    '8':('09 99 90 00 09','05 95'), '9':('90 99 09 05 95','90 00'),
    'P':('00 09 99 95 05',), 'M':('00 09 54 99 90',),
    'K':('09 00','99 05 90'), 'W':('09 20 54 70 99',),
    'S':('99 09 05 95 90 00',), 'E':('99 09 00 90','05 75'),
    'X':('09 90','00 99'), 'T':('09 99','59 50'),
    'I':('09 99','59 50','00 90'), 'R':('00 09 99 95 05','45 90'),
    'A':('00 49 59 90','23 73'), 'C':('99 09 00 90',),
    ':':('56 57','52 53'), '→':('05 95','59 95 51'),
    '←':('95 05','49 05 41'),
    '西':('09 99','06 96 90 00 06','39 35 23','69 63 83'),
    '九':('39 34 21 00','06 76 70 90 91'),
    '龍':('18 48','39 38','27 36','47 36','05 45','10 14 44 40 30',
          '13 43','12 42','59 57 97 95 65 61 70 90','68 98','64 94','62 92'),
    '南':('08 98','59 56','00 06 96 90 80','25 34','75 64','14 84','22 82','54 50'),
    '月':('00 12 19 89 80 70','16 86','13 83'),
    '台':('49 16 05 95 77','10 13 83 80 10'),
}


def _type(f,text,x,y,z,h,m='ink',side=-1):
    """Vector strokes flush with the sign, with no protruding text solids."""
    widths = [1.05 if ord(c)>20000 else .27 if c==':' else .573 for c in text]
    cursor = -.5*(sum(widths)+.23*(len(text)-1))*h
    for c,w in zip(text,widths):
        for stroke in _GLYPHS.get(c,()):
            p = [(x-side*(cursor+h*w*int(i[0])/9),z+h*(int(i[1])/9-.5))
                 for i in stroke.split()]
            for (a,b),(u,v) in zip(p,p[1:]):
                length = hypot(u-a,v-b)
                t = h*(.036 if ord(c)>20000 else .051)/max(length,.001)
                du,dv = (u-a)*t,(v-b)*t
                q = [(a-du+dv,b-dv-du),(u+du+dv,v+dv-du),
                     (u+du-dv,v+dv+du),(a-du-dv,b-dv+du)]
                f.s.face([f.p(xx,y,zz) for xx,zz in q[::(-side)]],'l9_'+m)
        cursor += (w+.23)*h


def _body(f,left,right,index):
    B = f.box
    mid,span = (left+right)/2,right-left
    B(mid,0,-.17,span,2.99,.278,'trim')
    B(mid,0,-.022,span,3.021,.044,'foot')
    B(mid,0,2.556,span,2.71,.144,'liner')
    B(mid,0,2.694,span,2.52,.129,'enamel')
    B(mid,0,2.812,span*.62,2.27,.157,'sill')
    for j in (-1,1):
        # Angled cantrails and waist below the extruded side sills.
        f.yz(left,right,[(j*y,z) for y,z in [(1.206,2.452),(1.406,2.251),
             (1.565,2.251),(1.565,2.433),(1.285,2.748),(1.206,2.748)]],'enamel')
        f.yz(left,right,[(j*y,z) for y,z in [(1.186,-.419),(1.474,-.419),
             (1.578,-.239),(1.578,-.043),(1.393,-.043)]],'sill')
        B(mid,1.51*j,2.207,span,.156,.218,'panel')
        B(mid,1.603*j,2.251,span,.056,.147,'salmon')
        B(mid,1.594*j,-.136,span,.039,.103,'salmon')
        B(mid,.731*j,2.449,span-.16,.158,.067,'led')
        B(mid,.915*j,2.456,span-.18,.11,.058,'sill')
        B(mid,1.081*j,2.449,span-.15,.139,.066,'grille')
        for q in (-1,1):
            B(mid,(1.079+q*.037)*j,2.414,span-.15,.018,.017,'stove')
        B(mid,1.342*j,2.342,span-.14,.088,.122,'stove')
        B(mid,1.116*j,.005,span-.12,.043,.01,'stripe')
        for k in (-1,1):
            B(mid+k*span*.28,.54*j,2.952,2.81,.81,.169,'trim')
            for t in range(8):
                B(mid+k*span*.28+.31*(t-3.5),.54*j,3.054,.14,.762,.058,'sill')
    for i in range(9):
        u = left+(i+.5)*span/9
        B(u,0,2.47,.03,1.19,.037,'sill')
    for j in (-1,1):
        f.light('L09.%02d.%s'%(index+1,'A' if j<0 else 'B'),
                mid+span*j*.225,0,2.307,span*.415,1.68,225.,(1.,.885,.742))


def _bogies(f):
    B = f.box
    B(0,0,-.549,6.37,2.38,.391,'gasket')
    for k in (-1,1):
        x=5.17*k
        B(x,0,-.573,2.71,2.43,.301,'trim')
        B(x,0,-.396,1.01,2.69,.24,'gasket')
        for j in (-1,1):
            u=x+.879*j
            f.rod((u,-1.24,-.811),(u,1.24,-.811),.085,'gasket',8)
            for n in (-1,1):
                f.rod((u,.967*n,-.811),(u,1.16*n,-.811),.332,'grille',12)
                f.rod((u,1.163*n,-.811),(u,1.274*n,-.811),.231,'sill',10)
                f.rod((u,1.271*n,-.811),(u,1.31*n,-.811),.119,'trim',8)
            B(x,1.278*j,-.703,2.53,.115,.165,'trim')
            B(x,1.339*j,-.537,1.07,.064,.137,'edge')
            B(0,1.226*j,-.526,5.85,.079,.335,'sill')
            for q in range(10):
                B(-2.51+.54*q,1.276*j,-.515,.403,.044,.215,'grille')


def _window(f,a,b,side):
    """Real glazing into the cabin. Recessed inner sill and separate gaskets."""
    B = f.box
    m,w = (a+b)/2,b-a
    B(m,side*1.512,.411,w,.123,.821,'enamel')
    B(m,side*1.605,.329,w,.078,.43,'salmon')
    B(m,side*1.502,2.003,w,.135,.293,'panel')
    B(m,side*1.428,2.072,w,.041,.437,'liner')
    B(m,side*1.492,.829,w,.194,.068,'gasket')
    B(m,side*1.405,.792,w,.094,.097,'sill')
    n = 2 if w>2.31 else 1
    for i in range(n):
        u=a+(i+.5)*w/n
        B(u,side*1.547,1.371,w/n-.092,.047,1.077,'glass')
        B(u,side*1.544,1.902,w/n,.136,.078,'gasket')
        B(u,side*1.53,1.773,w/n-.072,.079,.062,'trim')
    for i in range(n+1):
        B(a+i*w/n,side*1.528,1.374,.104,.148,1.081,'gasket')
        B(a+i*w/n,side*1.422,1.36,.081,.074,1.114,'stove')


def _door(f,u,side):
    B = f.box
    opened = side<0
    y = side*(1.638 if opened else 1.555)
    for k in (-1,1):
        x = u+k*(1.235 if opened else .407)
        B(u+k*.869,side*1.512,1.108,.117,.175,2.205,'alum')
        B(u+k*.813,side*1.437,1.068,.035,.052,2.105,'gasket')
        B(x,y,.408,.797,.087,.794,'alum')
        B(x,y+side*.047,.342,.796,.031,.341,'salmon')
        B(x,y,1.998,.804,.098,.201,'alum')
        B(x,y,1.366,.654,.061,1.109,'tint')
        for j in (-1,1):
            B(x+.362*j,y,1.363,.083,.096,1.15,'alum')
        B(x-.401*k,y,1.041,.047,.09,2.062,'gasket')
    B(u,side*1.413,2.226,1.86,.092,.201,'stove')
    B(u,side*1.353,2.213,1.41,.037,.078,'open' if opened else 'stop')
    B(u,side*1.539,.014,1.64,.224,.028,'sill')
    for j in (-1,1):
        B(u,side*1.42+.059*j,.031,1.58,.018,.009,'gold')
    if opened:
        # Telescoping tread across the actual body/platform gap.
        B(u,-1.801,-.058,1.658,.488,.113,'trim')
        B(u,-1.794,.007,1.606,.494,.014,'alum')
        for i in range(6):
            B(u,-1.995+.08*i,.019,1.59,.023,.012,'groove')


def _seats(f,u,k,priority=False):
    """Five-place side bench. Canted shells with grab loops clear the aisle."""
    B=f.box
    B(u,1.226*k,.23,2.702,.387,.386,'sill')
    B(u,1.208*k,.41,2.763,.503,.089,'stove')
    for i in range(5):
        x = u+(i-2)*.535
        tint = 'priority' if priority and i>2 else ('pad2' if i==2 else 'pad')
        f.yz(x-.259,x+.259,[(k*y,z) for y,z in [
            (.919,.472),(.982,.431),(1.324,.404),(1.379,.452),(1.039,.504),(.964,.511)]],tint)
        f.yz(x-.259,x+.259,[(k*y,z) for y,z in [
            (1.263,.49),(1.347,.49),(1.423,.852),(1.405,.937),(1.334,.908)]],tint)
        B(x,1.321*k,.821,.229,.024,.029,'stove')
    for j in (-1,1):
        x = u+j*1.423
        f.rod((x,.89*k,.017),(x,.89*k,2.409),.029,'pole',8)
        f.rod((x,.89*k,.656),(x,1.438*k,.656),.03,'alum')
        B(x,1.172*k,1.069,.025,.462,.732,'glass')
        B(x,.897*k,.126,.119,.112,.129,'sill')
        f.rod((x,.659*k,2.047),(x,.897*k,2.047),.028,'alum')
    f.rod((u-1.45,.672*k,2.053),(u+1.45,.672*k,2.053),.025,'alum')
    for j in range(5):
        x=u+(j-2)*.504
        B(x,.672*k,1.997,.053,.042,.143,'gasket')
        for side in (-1,1):
            f.beam((x,.672*k,1.931),(x+side*.09,.672*k,1.809),.021,.022,'gold')
        B(x,.672*k,1.803,.185,.026,.026,'gold')


def _map(f,u,k,n):
    # Physical line diagram above a priority bay; blank space for localisation.
    B = f.box
    B(u,1.352*k,2.066,2.998,.097,.295,'panel')
    B(u+.135*k,1.293*k,2.066,2.37,.05,.034,'salmon')
    for i in range(8):
        x = u+(i-3)*.307*k
        B(x,1.256*k,2.066,.059,.035,.081,'open' if i==3 else 'ink')
        B(x+.057*k,1.261*k,2.147 if i%2==0 else 1.986,.106,.021,.024,'ink')
    _type(f,'09',u-1.255*k,1.291*k,2.076,.143,'time',-k)
    _type(f,str(n+1),u+1.354*k,1.291*k,2.076,.146,'ink',-k)


def _cab(f,k):
    """Identical running envelope to the earlier units, with a hollow saloon
    ending at the crew bulkhead. The tapered nose alone is a closed loft."""
    B=f.box
    s=f.s
    def ring(u,w,a,b):
        c=min(.231,(b-a)/3)
        return [f.p(k*u,y,z) for y,z in [
            (-w+c,a),(w-c,a),(w,a+c),(w,b-c),(w-c,b),(-w+c,b),
            (-w,b-c),(-w,a+c)]]
    sets=[ring(6.55,1.538,-.401,2.733),ring(6.89,1.527,-.397,2.668),
          ring(8.34,1.404,-.206,1.461),ring(8.86,1.154,-.072,.751)]
    s.loft(sets[::k],'l9_enamel')
    s.loft([ring(6.77,1.551,1.344,2.765),ring(8.421,1.442,1.04,1.58)][::k],
           'l9_wind')
    B(k*6.522,0,1.228,.102,2.925,2.454,'stove')
    B(k*6.449,0,1.079,.088,.928,2.139,'sill')
    B(k*6.387,0,1.445,.039,.696,.719,'wind')
    B(k*6.391,.368,.906,.062,.076,.305,'alum')
    B(k*6.436,0,2.282,.101,1.821,.223,'panel')
    for j in (-1,1):
        B(k*6.447,j*.841,1.466,.094,.474,.765,'panel')
        B(k*6.385,j*.841,1.633,.045,.303,.066,'open')
        f.beam((6.83*k,1.531*j,.351),(8.78*k,1.128*j,.289),.094,.327,'salmon')
        f.beam((6.81*k,1.335*j,2.73),(8.474*k,1.301*j,1.498),.082,.091,'alum')
        B(8.873*k,j*.801,.356,.16,.41,.134,'led' if k>0 else 'stop')
        B(8.881*k,j*.801,.171,.131,.313,.074,'trim')
        f.rod((6.96*k,.306*j,2.673),(7.96*k,.902*j,1.921),.023,'rubber',6)
    f.beam((6.80*k,0,2.756),(8.47*k,0,1.605),.073,.102,'trim')
    B(8.872*k,0,.568,.129,.779,.164,'panel')
    B(8.913*k,0,.568,.049,.429,.068,'time')
    B(8.801*k,0,-.025,.092,.601,.127,'gasket')


def _end(f,k):
    B=f.box
    x=k*8.642
    for j in (-1,1):
        B(x,j*1.12,1.219,.108,.734,2.437,'liner')
        B(x-k*.067,j*.741,1.069,.092,.092,2.12,'alum')
        B(x-k*.059,j*1.117,1.512,.033,.499,.592,'teal')
        B(x-k*.093,j*1.129,1.566,.031,.32,.101,'ink')
        f.rod((x-k*.146,j*.861,.36),(x-k*.146,j*.861,1.771),.024,'pole')
    B(x,0,2.357,.116,1.624,.435,'liner')
    B(x-k*.047,0,2.123,.144,1.531,.112,'trim')
    B(x-k*.119,0,2.246,.069,.996,.11,'led')


def _gangway(s,index,x):
    s.group(GROUP+'Gangway.%02d'%(index+1))
    f = _Room(s,x)
    B = f.box
    B(0,0,-.066,.677,1.523,.129,'trim')
    B(0,0,2.161,.816,1.596,.166,'bellows')
    B(0,0,-.399,.961,.362,.209,'gasket')
    for k in (-1,1):
        B(0,k*.766,1.051,.689,.078,2.14,'bellows')
        B(0,k*1.249,1.187,.629,.109,2.967,'gasket')
        B(k*.179,0,.004,.337,1.433,.01,'sill')
    for i in range(6):
        u=-.278+i*.111
        B(u,0,.013,.027,1.372,.012,'groove')
        B(u,0,2.61,.062,2.632,.117,'bellows')
        B(u,0,2.084,.071,1.54,.063,'gasket')
        for k in (-1,1):
            B(u,k*1.294,1.197,.056,.183,2.909,'bellows')
            B(u,k*.735,1.016,.059,.083,2.072,'trim')


def _coach(s,index):
    x = CENTRES[index]
    f = _Room(s,x)
    tag=GROUP+'Coach.%02d.'%(index+1)
    left = -6.55 if index==0 else -8.67
    right = 6.55 if index==len(CENTRES)-1 else 8.67
    s.group(tag+'Body')
    _body(f,left,right,index)
    s.group(tag+'Bogie')
    _bogies(f)
    for k in (-1,1):
        s.group(tag+('South' if k<0 else 'North'))
        for a,b in ((left,-5.908),(-4.092,-.908),(.908,4.092),(5.908,right)):
            if b-a > 1.:
                _window(f,a,b,k)
            else:
                f.box((a+b)*.5,1.516*k,1.091,b-a,.171,2.203,'enamel')
        for u in DOORS:
            _door(f,u,k)
        s.group(tag+'Saloon')
        for j in (-1,1):
            _seats(f,2.5*j,k,priority=(k>0 and j<0))
        _map(f,2.5*k,k,index)
        if (k<0 and index==0) or (k>0 and index==6):
            s.group(tag+'Cab')
            _cab(f,k)
        else:
            s.group(tag+'Vestibule')
            _end(f,k)
            # Cycle and wheelchair area by the inter-car door; rails stay at
            # the wall. The outer width of the gangway is not an aisle width.
            for j in (-1,1):
                f.rod((6.36*k,1.312*j,.97),(8.09*k,1.312*j,.97),.028,'alum')
                f.box(7.124*k,1.363*j,.645,1.439,.123,.199,'pad')
                for u in (6.36,8.09):
                    f.rod((u*k,j*1.399,.97),(u*k,j*1.31,.97),.028,'alum')
                f.box(7.224*k,1.229*j,.012,1.72,.126,.024,'gold')


def _platform(s):
    s.group(GROUP+'Platform.Nosing')
    f=_Room(s,483.,0.)
    B=f.box
    # Small entry apron meets the real 120 mm high yellow tactile strip
    # without leaving either a vertical kerb or coplanar decorative surfaces.
    f.yz(-92.5,92.5,[(2324.84,-.122),(2326.56,-.122),(2326.56,0.)],'pave')
    B(0.,2326.70,-.06,185.,.16,.12,'pave')
    B(0.,2328.59,-.06,185.,2.62,.12,'pave')
    B(0.,(2328.2+EDGE)/2,-.397,185.,EDGE-2328.2,.554,'slab')
    B(0.,EDGE-.064,-.145,185.,.128,.28,'alum')
    B(0.,2328.216,.004,185.,.128,.008,'sill')
    B(0.,2329.035,.004,185.,.157,.008,'stripe')
    B(0.,2329.337,.004,185.,.059,.008,'flint')
    for j in range(62):
        u=-91.5+j*3.
        # Cantilever corbels terminate above the existing track stringer.
        f.yz(u-.151,u+.151,[(2328.182,-.96),(2329.763,-.664),(2328.182,-.664)],'trim')
        B(u,2328.58,.005,.034,2.576,.01,'slab')
        for k in (-1,1):
            B(u+k*.554,2328.82,.007,.901,.081,.014,'porcelain')
    for i in range(15):
        u=393+12*i-483
        B(u+6.,2324.11,-.112,11.67,.05,.007,'flint')
        B(u+6.,2322.71,-.112,11.67,.102,.007,'porcelain')


def _fixed_screen(f,a,b):
    """Transparent stationary panel between pairs of pocket doors."""
    B=f.box
    span=b-a
    n=max(1,round(span/1.67))
    for j in range(n):
        u = a+(j+.5)*span/n
        w = span/n
        B(u,0,1.116,w-.052,.049,1.921,'glass')
        B(u,0,.113,w,.143,.197,'trim')
        B(u,-.031,1.11,w,.037,.054,'stove')
        B(u,-.046,.974,w,.025,.034,'teal')
        B(u,0,2.159,w,.119,.176,'sill')
        if j:
            B(u-w*.5,0,1.12,.094,.127,2.24,'alum')
    B((a+b)/2,0,2.355,span,.284,.296,'panel')
    B((a+b)/2,-.144,2.437,span,.044,.071,'salmon')


def _gate(s,x,car,j):
    f=_Room(s,x,SCREEN)
    B=f.box
    for k in (-1,1):
        # The two blades are fully retracted on the train side. Do not
        # retain a pane or centre post across the passenger opening.
        B(k*.921,0,1.119,.136,.214,2.238,'sill')
        B(k*.921,-.117,1.123,.081,.032,1.931,'groove')
        B(k*.923,-.142,1.768,.066,.023,.47,'open')
        B(k*1.354,.116,1.147,.892,.046,1.97,'glass')
        B(k*1.354,.116,.147,.894,.094,.187,'trim')
        B(k*1.354,.116,2.103,.894,.094,.158,'alum')
        B(k*1.354,.081,1.103,.942,.021,.064,'gold')
        B(k*1.801,.116,1.102,.096,.121,2.146,'sill')
        B(k*.963,-.153,.495,.057,.027,.34,'salmon')
        B(k*1.162,-.566,.015,.109,.81,.03,'gold')
        # Queue channel plus two arrows opening out, north points to the car.
        B(k*1.013,-1.35,.019,.092,.846,.027,'teal')
        for v in (-1,1):
            f.beam((k*1.014,-.95,.019),(k*1.014+v*.194,-1.24,.019),
                   .078,.032,'teal')
    B(0,0,2.331,2.002,.357,.389,'trim')
    B(0,-.201,2.345,1.893,.059,.306,'panel')
    B(0,-.259,2.107,1.714,.089,.059,'open')
    B(0,0,.013,1.72,.374,.026,'sill')
    for k in (-1,1):
        B(0,.101*k,.03,1.715,.024,.008,'groove')
    _type(f,'09',-.599,-.237,2.334,.158,'time')
    _type(f,'%d:%d'%(car+1,j+1),.498,-.237,2.334,.154,'ink')
    B(0,-1.416,.014,.139,.699,.028,'ink')
    for k in (-1,1):
        f.beam((0,-1.779,.016),(k*.261,-1.473,.016),.101,.028,'ink')


def _platform_doors(s):
    f = _Room(s,0.,SCREEN)
    s.group(GROUP+'Platform.Screen')
    prev = 390.52
    for i,x in enumerate(CENTRES):
        for j,u in enumerate(DOORS):
            start=x+u-.981
            _fixed_screen(f,prev,start)
            _gate(s,x+u,i,j)
            prev = x+u+.981
    _fixed_screen(f,prev,575.48)
    for i in range(2):
        u = 390.585 if not i else 575.415
        f.box(u,0,1.253,.205,.241,2.506,'trim')


def _wayfinding(s,x):
    # Readable from both directions. One face carries the route and the
    # opposing face carries the station name visible from the car windows.
    f=_Room(s,x,2326.663)
    B=f.box
    for k in (-1,1):
        B(k*2.36,0,4.254,.071,.084,1.121,'alum')
        B(k*2.36,0,4.718,.28,.264,.092,'trim')
    B(0,0,3.401,5.753,.211,.967,'trim')
    B(0,0,3.894,5.892,.255,.079,'alum')
    B(0,0,2.898,5.84,.198,.088,'trim')
    B(0,0,2.851,5.711,.122,.04,'led')
    for side in (-1,1):
        B(0,.113*side,3.412,5.69,.052,.881,'panel')
        B(2.343*side,.149*side,3.407,.966,.032,.846,'salmon')
        _type(f,'09',side*2.332,.178*side,3.404,.525,'ink',side)
        _type(f,'西九龍',side*.978,.171*side,3.517,.327,'ink',side)
        _type(f,'南月台',side*.979,.171*side,3.14,.19,'open',side)
        _type(f,'18:42',-side*.925,.171*side,3.533,.291,'time',side)
        _type(f,'18:49',-side*.925,.171*side,3.146,.219,'ink',side)
        _type(f,'→' if side<0 else '←',-side*2.253,.171*side,3.39,.531,'open',side)
        B(-.017*side,.163*side,3.424,.024,.015,.724,'sill')


def _canopy(s):
    s.group(GROUP+'Platform.Raft')
    # Hanger rods meet the solid underside at 349.68 mPD. Recessed panels
    # leave a daylight slot over the screen doors.
    for j in range(15):
        x = 399.+j*12.
        f=_Room(s,x,2327.15)
        B=f.box
        for k in (-1,1):
            y=k*1.681
            f.rod((0,y,4.89),(0,y,18.568),.065,'trim',7)
            f.rod((0,y,12.42),(0,y,13.094),.094,'alum',7)
            B(0,y,18.44,.67,.487,.245,'sill')
            f.beam((0,y,8.64),(2.419*k,y,5.03),.116,.116,'alum')
            B(0,y,4.871,11.98,.198,.352,'trim')
            B(0,y-.159*k,4.656,11.86,.221,.094,'tube')
            B(0,2.16*k,4.89,11.976,.176,.528,'sill')
            B(0,2.256*k,4.906,11.917,.056,.122,'salmon')
        B(0,0,5.07,.372,4.353,.322,'trim')
        for i in range(6):
            u=-5+i*2
            B(u,-.972,4.866,1.972,2.08,.166,'stove' if i%3 else 'flint')
            B(u,1.011,4.848,1.968,1.766,.104,'alum' if i%3 else 'stove')
            B(u+.971,0,4.735,.055,4.05,.117,'grille')
        for k in (-1,1):
            B(k*3.14,.269,4.74,4.161,.442,.136,'trim')
            for t in range(7):
                B(k*3.14,.134+t*.044,4.666,4.048,.02,.026,'alum')
        if j%2==1 or j in (0,14):
            f.light('L09.South.%02d'%j,0,-.97,4.38,11.51,3.53,784.,(.932,.965,1.))
    s.group(GROUP+'Platform.Headsigns')
    for x in (406.,434.,469.,503.,534.,563.):
        _wayfinding(s,x)
    s.group(GROUP+'Platform.Identification')
    for x in (401.,429.,465.,501.,537.,567.):
        f = _Room(s,x,SCREEN)
        B = f.box
        # Placards are under the transom. Hold the open screen zones clear.
        B(0,-.192,1.587,2.419,.076,.627,'panel')
        B(0,-.237,1.319,2.401,.031,.063,'salmon')
        B(-.858,-.239,1.607,.575,.03,.51,'teal')
        _type(f,'09',-.853,-.273,1.613,.304,'ink')
        _type(f,'西九龍',.294,-.269,1.65,.245,'ink')
        _type(f,'WK',.273,-.269,1.423,.103,'open')


def build(s,g):
    _palette(s)
    if getattr(s,'line09_lights',None) is None:
        s.line09_lights=[]
    _platform(s)
    _platform_doors(s)
    for i,x in enumerate(CENTRES):
        _coach(s,i)
        if i:
            _gangway(s,i-1,x-9.)
    _canopy(s)
    s.camera('01.WK09_Saloon',(470.61,2331.77,332.711),(484.47,2332.28,332.401),lens=19.)
    s.camera('01.WK09_Boarding',(470.07,2323.43,332.746),(473.31,2330.21,333.346),lens=20.35)
    s.camera('01.WK09_ThroughDoor',(473.22,2333.07,332.608),(472.76,2326.48,332.738),lens=21.)
