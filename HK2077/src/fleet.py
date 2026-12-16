"""Historic HK urban taxis retained on the 2077 network. Shared metre assets, no photos.
Design envelope from Toyota vehicle lineage 60005626: 4695x1695x1515 mm,
2785 mm wheelbase. Panel shapes, running gear and fittings are interpretations.
Asset axes point forward, left and up. Z=0 on the road.
"""
from math import pi,sin,cos,sqrt,hypot,atan2
from lobbies import Frame,octagon
from wayfinding import _Type
from square import sign
TAU=2*pi
COACH='cab_red';SILVER='cab_silver';BLACK='cab_seal';CHROME='cab_chrome'
GLASS='cab_glass';TYRE='cab_tyre';TINT='cab_tint';FOAM='cab_trim'
AMBER='cab_amber';RED='cab_tail';PLATE='cab_yellow';LOW='cab_clear'
def register(f,kind,x,y,tag,heading=0.):
    h=f.s
    while not hasattr(h,'instances'):h=h.s
    if not hasattr(h,'fleet'):h.fleet=[]
    ident='WK.02.Traffic.' if hasattr(f,'xy') else 'WK.01.Ground.'
    p=f.pt((x,y,.087 if hasattr(f,'xy') else .096 if kind=='taxi' else .08))
    h.fleet.append((kind,*p,f.angle+pi+heading,ident+tag))
def palette(s):
    for tag,color,metal,rough in [
        ('red','cd1423',.162,.207),('edge','7b1417',.32,.226),('silver','c6c8c6',.53,.255),
        ('seal','222225',.026,.546),('dark','1b2429',.085,.36),('chrome','c0cbce',.859,.158),
        ('tyre','151619',.023,.753),('liner','363c42',.017,.614),('wool','6d7779',.023,.798),
        ('trim','3f464a',.06,.66),('amber','e17c0e',.286,.205),('yellow','f4b809',.078,.311),
        ('clear','d2e3df',.548,.159),('jade','0a513a',.148,.423),('cream','dad2b9',.085,.323),
        ('brake','641718',.236,.317),('asphalt','252d32',.12,.611),('bus','bf2030',.285,.275),
        ('fairing','baa582',.413,.318),('grille','4a535a',.682,.312),('cloud','949da2',.677,.295)]:
        s.mat('cab_'+tag,color,metal,rough)
    s.mat(GLASS,'7995a3',.143,.112,alpha=.211)
    s.mat(TINT,'5c707d',.142,.146,alpha=.283)
    s.mat(RED,'ce0f1d',.25,.19,emit=.293)
    s.mat('cab_read','f2efdd',.06,.4)
    s.mat('cab_capsule','fff5d1',.1,.34,emit=.245)
    s.mat('cab_head','fdf2cf',.18,.213,emit=1.254)
    s.mat('bus_pixel','ffae43',.126,.44,emit=1.629)
def panel(s,rows,m,reverse=False):
    for p,q in zip(rows,rows[1:]):
        for a,b,c,d in zip(p,p[1:],q[1:],q):
            s.face([a,d,c,b] if reverse else [a,b,c,d],m)
def cord(s,path,r,m,n=6):
    for a,b in zip(path,path[1:]):s.rod(a,b,r,m,n=n)
def tire(s,cx,cy,cz,r,k,side,bus=False):
    n=32
    def p(d,f,a):return (cx+r*f*cos(a),cy+k*d*side,cz+r*f*sin(a))
    def axis(v):return (cx,cy+k*v*side,cz)
    def band(seg,m):
        rows=[[p(d,f,TAU*i/n) for i in range(n+1)] for d,f in seg]
        panel(s,rows,m,side<0)
    band([(-.9,.55),(-1.015,.668),(-1.016,.871),(-.938,.934),(-.775,.984),(-.56,1.),(.56,1.),(.775,.984),
          (.938,.934),(1.016,.871),(1.015,.668),(.9,.55)],TYRE)
    for v in (-.51,.0,.51):band([(v-.047,1.002),(v+.047,1.002)],'cab_dark')
    for i in range(24):
        a=TAU*i/24
        for d in (-1,1):s.beam(p(d*.43,1.,a),p(d*.892,.954,a+.123),.006,.005,'cab_dark')
    for f in (.73,.866):band([(1.019,f),(1.018,f+.014)],'cab_liner')
    band([(.928,.54),(.96,.578),(.991,.607),(.993,.631),(.84,.641)],CHROME)
    s.rod(axis(-.899),axis(.835),r*.612,'cab_dark',n=24)
    band([(.845,.321),(.954,.416),(.971,.544),(.971,.61)],'cab_cloud')
    for i in range(10 if bus else 12):
        a=TAU*i/(10 if bus else 12)
        s.rod(p(.972,.495,a),p(.989,.495,a),r*.062,'cab_grille',n=8)
        s.rod(p(.989,.495,a),p(.996,.495,a),r*.048,'cab_dark',n=8)
    s.rod(axis(.86),axis(1.003),r*.349,'cab_chrome',n=20)
    s.rod(axis(.993),axis(1.049),r*.175,'cab_grille',n=16)
    for j in range(8 if bus else 5):
        a=TAU*j/(8 if bus else 5)
        s.rod(p(1.005,.247,a),p(1.072,.247,a),r*.047,'cab_grille',n=6)
def cab(s,font):
    """Wheel clearances are cut into the side profile first, prior to trim."""
    B=s.box
    def group(t):s.group('WK.02.Taxi.'+t)
    group('Shell')
    ax=(-1.319,1.466)
    def lin(x,pts):
        for (a,b),(c,d) in zip(pts,pts[1:]):
            if a<=x<=c:return b+(d-b)*(x-a)/(c-a)
        return pts[0][1] if x<pts[0][0] else pts[-1][1]
    def shoulder(x):return lin(x,[(-2.276,.868),(-2.177,.931),(-1.67,.983),(-1.36,.991),(-.47,.968),(.47,.942),(1.179,.904),(1.581,.862),(2.115,.795),(2.268,.729)])
    def side(x):return lin(x,[(-2.276,.697),(-2.226,.777),(-2.057,.816),(-1.46,.841),(-.61,.8475),(.52,.8475),(1.38,.841),(1.94,.812),(2.193,.787),(2.268,.707)])
    def sill(x):
        b=.232
        for a in ax:
            u=abs(x-a)
            if u<.375:b=max(b,.293+.378*sqrt(1-(u/.375)**2))
        return b
    xs=sorted(set([-2.276,-2.226,-2.132,-2.057,-1.768,-1.38,-1.215,-1.017,-.92,-.474,-.09,.162,.553,.966,1.128,1.48,1.761,1.94,2.077,2.193,2.268]+
        [round(axle+.3751*cos(i*pi/22),6) for axle in ax for i in range(23)]))
    for k in (-1,1):
        strips=[]
        for x in xs:
            w,h,b=side(x),shoulder(x),sill(x)
            es=.004 if b>.25 else .057
            strips.append([(x,k*y,z) for y,z in [(w-es,b),(w-.012,b+.035),(w-.004,b+(h-b)*.28),
                           (w,b+(h-b)*.676),(w-.008,h-.064),(w-.025,h-.024),(w-.064,h-.002)]])
        panel(s,strips,COACH,k==1)
        for a in ax:
            def arch(x,y):return (x,k*(side(x)+.002),y)
            path=[arch(a+.371,.223)]+[arch(a+.373*cos(i*pi/22),.303+.369*sin(i*pi/22)) for i in range(23)]+[arch(a-.371,.223)]
            cord(s,path,.0124,COACH)
            panel(s,[path,[(x,y-k*.248,z-.01) for x,y,z in path]],'cab_liner')
        for x0,x1,z in [(-2.064,-1.735,.509),(-.941,1.085,.516),(1.852,2.19,.507)]:
            for r,m,h in [(0,BLACK,.059),(.024,CHROME,.012)]:
                s.beam((x0,k*(side(x0)+.004),z+r),(x1,k*(side(x1)+.004),z+r),.027,h,m)
        for start,end in [(-1.092,-.948),(-.068,-.071),(.948,.978)]:
            cord(s,[(start,k*(side(start)-.021),shoulder(start)-.006),
                    (start,k*(side(start)+.002),.761),(end,k*(side(end)+.002),.523),
                    (end,k*(side(end)-.009),.29)],.0054,'cab_dark')
        for x in (-.913,.084):
            B((x,k*(side(x)+.005),.843),(.189,.019,.061),BLACK)
            B((x,k*(side(x)+.023),.851),(.168,.028,.029),CHROME)
            s.rod((x+.063,k*.84,.819),(x+.063,k*.865,.819),.008,'cab_grille',n=8)
        # Individually extruded letters on the rear door.
        sign(s,font,'的士',(-.515,k*.849,.772),(-k,0),.502,.171,'cab_read',.0027)
        sign(s,font,'TAXI',(-.515,k*.849,.623),(-k,0),.536,.084,'cab_read',.0027)
        for x,y,z in [(1.428,.787,.901)]:
            s.rod((x,.762*k,z-.024),(x-.056,.871*k,z+.1),.023,BLACK,n=9)
            s.ball((x-.073,.882*k,z+.136),(.081,.117,.072),BLACK,n=14)
            s.ball((x-.131,.882*k,z+.139),(.028,.105,.061),CHROME,n=12)
    B((0,0,.273),(4.41,1.21,.166),BLACK)
    for end in (-1,1):
        sections=[]
        for x in ([1.006,1.152,1.444,1.887,2.128,2.228,2.268] if end>0 else [-2.276,-2.226,-2.164,-1.975,-1.826,-1.634,-1.417]):
            y=side(x)-.064;h=shoulder(x)
            sections.append([(x,q*y,h+.039*(1-q*q)) for q in [-1,-.936,-.865,-.77,-.5,0,.5,.77,.865,.936,1]])
        panel(s,sections,COACH)
        for k in (-1,1):
            cord(s,[(x,.909*k*(side(x)-.064),shoulder(x)+.008) for x in
                   ([1.01,1.581,1.94,2.251] if end>0 else [-2.246,-2.057,-1.664,-1.433])],.004,'cab_edge')
        bumper=[(x*end,y) for x,y in [(2.038,-.822),(2.195,-.817),(2.31,-.763),(2.341,-.647),(2.3475,-.393),
                 (2.3475,.393),(2.341,.647),(2.31,.763),(2.195,.817),(2.038,.822)]]
        def level(z,scale):return [(end*2.026+(x-end*2.026)*scale,y*scale,z) for x,y in bumper]
        s.loft([level(.231,.9),level(.284,.973),level(.347,1),level(.517,1.),level(.548,.989)],BLACK)
        cord(s,level(.493,1.),.0084,'cab_cloud')
        h=.747 if end==1 else .911
        B((end*2.239,0,(.522+h)/2),(.074,1.43,h-.522),COACH)
    # Front crowns have a clear human scale and rely on geometry, not a decal.
    group('Fascia')
    B((2.282,0,.671),(.028,.883,.189),'cab_dark')
    for z in (.568,.764):B((2.302,0,z),(.035,.908,.017),CHROME)
    for i in range(5):B((2.301,0,.597+.031*i),(.027,.852,.009),'cab_cloud')
    for k in (-1,1):
        B((2.294,k*.441,.665),(.034,.019,.19),CHROME)
        B((2.274,k*.573,.659),(.066,.246,.181),LOW)
        for j in range(8):
            B((2.308,k*(.468+j*.028),.657),(.01,.006,.166),CHROME)
        B((2.307,k*.563,.646),(.008,.153,.063),'cab_head')
        B((2.227,k*.739,.657),(.107,.098,.16),AMBER,yaw=-k*.443)
        for y in (.48,.59,.706):
            B((2.325,k*y,.402),(.018,.085,.073),'cab_dark')
        for j in range(15):
            B((-2.281,k*(.516+j*.015),.703),(.032,.013,.35),'cab_brake')
        for z,h,material in [(.592,.079,RED),(.673,.069,LOW),(.755,.076,AMBER),(.845,.088,RED)]:
            B((-2.307,k*.624,z),(.039,.252,h),material)
            B((-2.197,k*.773,z),(.202,.035,h),material,yaw=k*.31)
            for j in range(4):B((-2.329,k*(.547+.052*j),z),(.006,.003,h*.91),'cab_brake' if material==RED else 'cab_clear')
        B((-2.309,k*.488,.736),(.023,.013,.398),BLACK)
    B((-2.296,0,.864),(.073,.924,.025),CHROME)
    B((-2.301,0,.820),(.064,.17,.042),BLACK)
    def crown(f,z,small=1.):
        # Five-piece enamel inset and nickel crest.
        X=2.328 if f==1 else -2.326
        s.rod((X-.022*f,0,z),(X+.002*f,0,z),.061*small,'cab_dark',n=18)
        path=[(X+.008*f,y*small,z+h*small) for y,h in
              ((-.035,-.022),(-.047,.027),(-.022,.006),(-.019,.041),(-.009,.014),(0,.051),(.01,.014),(.019,.041),(.022,.006),(.047,.027),(.035,-.022),(-.035,-.022))]
        cord(s,path,.00376*small,CHROME,6)
        B((X+.007*f,0,z-.034*small),(.012,.067*small,.008*small),CHROME)
    crown(1,.668);crown(-1,.927,.527)
    # Extended silver collar joins the A, B and C pillars to the crown panel.
    group('Cabin')
    for k in (-1,1):
        lower=[(-1.49,k*.766,.982),(-1.265,k*.791,.981),(-.106,k*.794,.958),(.862,k*.79,.918),(1.106,k*.771,.916)]
        upper=[(-.956,k*.65,1.413),(-.858,k*.67,1.455),(-.084,k*.689,1.473),(.513,k*.677,1.439),(.594,k*.658,1.414)]
        strips=[]
        for t in (0,.44,.73,1.):
            strips.append([(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])+k*.014*sin(pi*t),a[2]+t*(b[2]-a[2])) for a,b in zip(lower,upper)])
        panel(s,strips,GLASS,k>0)
        for p,q,w in zip(lower,upper,(.143,.046,.079,.044,.061)):
            s.beam(p,q,w,.061,BLACK)
            s.beam((p[0],p[1]+k*.022,p[2]),(q[0],q[1]+k*.021,q[2]),w*.69,.043,SILVER if w>.088 else 'cab_dark')
        for path,r,m in [(upper,.046,SILVER),(lower,.032,COACH)]:cord(s,path,r,m,10)
        cord(s,[(x,y+.025*k,z+.02) for x,y,z in lower],.012,CHROME,8)
        s.face([(-1.507,.761*k,.957),(-1.224,.785*k,.958),(-.804,.679*k,1.47),(-.957,.659*k,1.477)],SILVER)
        for a in (0,1,2,3):
            b=lower[a];c=lower[a+1]
            s.face([b,c,(c[0],c[1],.307),(b[0],b[1],.307)],FOAM)
    for k,top,bottom,z,tz in [(1,.573,1.089,.926,1.434),(-1,-.949,-1.485,.997,1.432)]:
        def pane(u,v):
            x=bottom+(top-bottom)*v+k*.049*(1-u*u)
            return (x,u*(.765-.114*v),z+(tz-z)*v+.028*(1-u*u))
        rows=[[pane(i/6,t) for i in range(-6,7)] for t in (0,.5,1.)]
        panel(s,rows,GLASS,k<0)
        for i,p in enumerate([rows[0],rows[-1]]):
            cord(s,p,.02 if i==0 else .035,BLACK if not i else SILVER,8)
        if k<0:
            for j in range(9):cord(s,[pane(i/6,.168+j*.079) for i in range(-5,6)],.0014,'cab_liner',4)
        else:
            for i in (-.76,.14):
                cord(s,[pane(i,.047),pane(i+.527,.157)],.007,BLACK)
                cord(s,[pane(i+.244,.139),pane(i+.819,.164)],.009,BLACK)
    roof=[]
    for x,h,w in [(-1.001,1.421,.651),(-.912,1.473,.676),(-.683,1.498,.698),(-.486,1.512,.701),
                  (-.168,1.515,.701),(.179,1.512,.699),(.442,1.489,.689),(.56,1.443,.667),(.613,1.423,.655)]:
        roof.append([(x,w*t,h-.044*t*t) for t in (-1,-.891,-.753,-.337,0,.337,.753,.891,1)])
    panel(s,roof,SILVER)
    B((-.205,0,1.508),(.226,.592,.066),BLACK)
    s.loft([[(x,y,z) for x,y in octagon(-.205,0,.202,w,.037)] for z,w in [(1.533,.558),(1.671,.461),(1.682,.428)]],'cab_capsule')
    for k in (-1,1):
        sign(s,font,'TAXI',(-.205+.104*k,0,1.606),(0,k),.406,.097,COACH,.004)
    # Right-hand steering, seat backs, headrests and grab straps behind the glass.
    group('Trim')
    for x,y,a in [(-.814,-.422,1),(-.814,.422,1),(.145,-.397,0),(.145,.411,0)]:
        w=.712 if a else .57
        B((x+.12,y,.55),(.492,w,.147),FOAM)
        s.loft([[(u,v,z) for u,v in octagon(k,y,.147,w*f,.046)]
                for z,k,f in [(.541,x-.129,1.),(.818,x-.219,1.),(1.067,x-.267,.89),(1.099,x-.263,.823)]],'cab_wool')
        for i in (-1,1):s.rod((x-.27,y+i*.075,1.043),(x-.27,y+i*.075,1.141),.008,CHROME)
        s.ball((x-.269,y,1.184),(.092,.144,.102),FOAM,n=14)
    B((.86,0,.752),(.359,1.442,.252),FOAM)
    B((.796,.096,.924),(.124,.247,.105),BLACK)
    B((.727,.096,.923),(.021,.219,.084),'cab_jade')
    B((-.0,0,1.391),(.239,.209,.037),'cab_trim')
    B((.516,0,1.305),(.059,.231,.079),'cab_dark')
    s.rod((.536,0,1.42),(.536,0,1.293),.012,BLACK)
    s.rod((.792,-.37,.644),(.529,-.37,.826),.027,BLACK)
    ring=[(.543+.081*sin(j*pi/12),-.37+.173*cos(j*pi/12),.821+.151*sin(j*pi/12)) for j in range(25)]
    cord(s,ring,.015,BLACK,8)
    for j in (3,9,18):s.beam((.539,-.37,.823),ring[j],.029,.027,FOAM)
    s.ball((.546,-.37,.821),(.051,.072,.069),BLACK)
    B((-1.24,0,.95),(.395,1.462,.107),BLACK)
    B((-1.286,0,1.026),(.081,.343,.066),RED)
    B((1.818,0,.538),(.713,1.395,.321),'cab_liner')
    B((-1.859,0,.598),(.692,1.421,.47),'cab_liner')
    for n,x in enumerate(ax):
        for k in (-1,1):
            group(('Front' if n else 'Rear')+('Left' if k>0 else 'Right'))
            tire(s,x,k*.716,.31,.31,.101,k)

def bus(s,font):
    """Three-axle electric double-decker. Aisles, step edges and front/back
    obscuration bands are inside the glass rather than printed on the body."""
    B=s.box
    def grp(t):s.group('WK.02.DoubleDecker.'+t)
    grp('Body')
    red='cab_bus';gold='cab_fairing'
    def sheet(w,d,a,b,r,m):s.slab(octagon(0,0,w,d,r),a,b,m)
    sheet(11.61,1.754,.23,.385,.194,BLACK)
    for w,d,a,b,r,m in [(11.976,2.467,.316,.432,.153,FOAM),(11.973,2.481,.815,.96,.175,red),
                          (11.955,2.473,2.033,2.169,.182,FOAM),(11.954,2.501,2.145,2.473,.181,red),
                          (11.831,2.484,3.934,4.146,.229,BLACK),(11.803,2.434,4.132,4.258,.25,gold),
                          (11.683,2.361,4.257,4.299,.264,SILVER)]:
        sheet(w,d,a,b,r,m)
    s.slab(octagon(-2.916,0,4.871,1.952,.263),4.298,4.425,'cab_cream')
    for j in range(3):
        xx=-4.396+1.448*j
        s.rod((xx,0,4.422),(xx,0,4.439),.529,BLACK,n=20)
        s.rod((xx,0,4.433),(xx,0,4.476),.103,'cab_grille',n=8)
        for i in range(8):
            a=TAU*i/8
            s.beam((xx,0,4.463),(xx+.507*cos(a),.507*sin(a),4.457),.03,.016,'cab_cloud')
        for r in (.167,.269,.389,.488):
            cord(s,[(xx+r*cos(i*pi/12),r*sin(i*pi/12),4.472) for i in range(25)],.006,CHROME,4)
    for i in range(9):
        B((-.034+i*.43,0,4.328),(.178,1.327,.061),'cab_cloud')
    wheels=[-4.113,-2.69,3.531]
    for k in (-1,1):
        for x0,x1 in [(-5.751,-4.669),(-3.547,-3.248),(-2.114,2.948),(4.112,5.775)]:
            B(((x0+x1)/2,k*1.179,.583),(x1-x0,.124,.673),red)
            B(((x0+x1)/2,k*1.248,.367),(x1-x0,.043,.069),gold)
        for x in wheels:
            rows=[]
            for i in range(18):
                a=pi*i/17
                rows.append([(x+r*cos(a),k*1.251,.472+r*sin(a)) for r in (.523,.573)])
            panel(s,rows,BLACK)
        B((0,k*1.254,2.46),(11.533,.024,.058),gold)
        B((0,k*1.249,4.137),(11.391,.029,.069),red)
        for z,h in [(1.491,1.159),(3.2,1.442)]:
            for i in range(9):
                x=-5.136+1.284*i
                door=z<2 and i in (5,8) and k==1
                if not door:
                    B((x,1.218*k,z),(1.241,.029,h),TINT)
                    B((x,1.244*k,z+h*.452),(1.271,.036,h*.086),BLACK)
                    B((x,1.244*k,z-h*.475),(1.271,.039,h*.049),BLACK)
                else:
                    for d in (-1,1):
                        B((x+d*.313,1.249,1.233),(.594,.039,1.804),GLASS)
                        B((x+d*.316,1.262,1.106),(.616,.069,.085),BLACK)
                        B((x+d*.029,1.268,1.197),(.054,.066,1.801),BLACK)
                        B((x+d*.489,1.289,1.19),(.034,.036,.609),AMBER)
                B((x-.628,1.247*k,z),(.068,.052,h+.048),BLACK)
                B((x-.596,1.213*k,z),(.027,.069,h),'cab_cloud')
        for x in (-5.802,5.802):
            B((x,k*1.187,2.208),(.183,.149,3.715),red)
            B((x,k*1.223,2.234),(.079,.084,3.69),'cab_grille')
        for j in range(7):
            B((-5.289,1.255*k,.504+.058*j),(.751,.026,.026),BLACK)
        for x in (-5.731,-2.098,2.493,5.624):
            B((x,1.284*k,.512),(.105,.024,.052),AMBER)
        sign(s,font,'西九龍   /   金鐘',(.645,1.259*k,2.316),(-k,0),4.819,.18,'cab_read',.004)
        B((5.729,1.277*k,1.997),(.083,.135,.098),BLACK)
        s.rod((5.74,1.29*k,2.022),(6.111,1.426*k,2.095),.033,BLACK,n=9)
        s.rod((6.111,1.426*k,2.095),(6.111,1.426*k,1.836),.031,BLACK,n=9)
        B((6.107,1.426*k,1.802),(.098,.175,.368),BLACK)
        B((6.049,1.426*k,1.802),(.021,.134,.325),CHROME)
    grp('Display')
    for k in (-1,1):
        for z,h in [(1.432,1.137),(3.195,1.368)]:
            B((5.934*k,0,z),(.054,2.193,h),GLASS if k==1 else TINT)
            for d in (-1,1):
                B((5.876*k,d*1.116,z),(.144,.155,h+.061),BLACK,yaw=-d*k*.679)
        B((5.986*k,0,.621),(.121,2.262,.544),red)
        B((6.023*k,0,2.274),(.073,2.276,.501),'cab_dark')
        B((6.062*k,0,2.274),(.031,2.197,.414),TYRE)
        sign(s,font,'09   金鐘',(6.086*k,0,2.344),(0,k),1.87,.199,'bus_pixel',.005)
        sign(s,font,'ADMIRALTY',(6.086*k,0,2.174),(0,k),1.698,.073,'bus_pixel',.004)
        for d in (-1,1):
            B((6.064*k,d*.901,.691),(.092,.537,.173),BLACK)
            B((6.114*k,d*.822,.706),(.022,.322,.105),'cab_head' if k==1 else RED)
            B((6.114*k,d*1.091,.712),(.029,.143,.117),AMBER)
            B((6.109*k,d*1.032,.515),(.021,.137,.068),LOW if k==1 else RED)
            for j in range(4):B((5.931*k,d*1.073,4.011+j*.023),(.021,.087,.013),RED if k<0 else 'cab_read')
        B((6.058*k,0,.379),(.079,1.293,.159),BLACK)
    for j in range(2):
        x0=-.938+j*1.102
        s.rod((5.979,x0,1.007),(5.978,x0+.421,1.397),.021,BLACK,n=7)
        s.beam((5.981,x0+.391,1.079),(5.981,x0+.419,1.861),.025,.027,BLACK)
    grp('PassengerDecks')
    for k in (-1,1):
        for z in (1.979,3.91):
            B((0,k*.683,z),(11.33,.059,.036),'cab_read')
            s.rod((-5.356,k*.923,z-.173),(5.413,k*.923,z-.173),.023,gold,n=7)
    for j in (0,1):
        h=.452+1.97*j
        for k in (-1,1):
            for n in range(12):
                x=-4.936+n*.838
                if j==0 and (x>3.7 or (k==1 and (x< -1.811 or .413<x<2.72))):continue
                for m in (0,1):
                    y=k*(.457+.417*m)
                    B((x,y,h+.346),(.424,.394,.151),'cab_jade' if j else 'cab_wool')
                    B((x-.214,y,h+.634),(.135,.396,.673),'cab_jade' if j else 'cab_wool')
                    B((x-.214,y,h+.954),(.138,.331,.073),gold)
                if n%2==0:
                    s.rod((x-.216,k*.258,h),(x-.216,k*.258,h+1.557),.016,AMBER,n=6)
    B((5.452,-.591,.926),(.581,1.026,.246),BLACK)
    for x in (-4.47,1.066,4.94):
        B((x,0,1.844),(.182,.631,.248),BLACK)
    for i,x in enumerate(wheels):
        for k in (-1,1):
            grp('Axle%d%s'%(i+1,'L' if k>0 else 'R'))
            tire(s,x,1.087*k,.476,.476,.158,k,True)
def id_plates(s,font,label,x,y,z,heading,key,number):
    """Individual plates belong to vehicles rather than shared template geometry."""
    f=Frame(s,x,y,z,heading)
    s.group(label+'.Registration')
    for k in (-1,1):
        flag=k>0
        bus=key=='bus'
        d=(6.061 if bus else 2.353 if flag else 2.308)*k
        z0=(.603 if bus else .397 if flag else .683)
        w,h=(.452,.131) if flag or bus else (.408,.199)
        f.box(d,0,z0,.021,w+.022,h+.019,BLACK)
        f.box(d+k*.013,0,z0,.016,w,h,'cab_read' if flag else PLATE)
        a=(-k*sin(heading),k*cos(heading))
        for j in (-1,1):s.rod(f.p(d+k*.023,.171*j,z0),f.p(d+k*.029,.171*j,z0),.0055,'cab_grille',n=6)
        if flag or bus:
            sign(s,font,number,f.p(d+k*.023,0,z0),a,w-.039,h-.051,BLACK,.002)
        else:
            sign(s,font,number[:2],f.p(d+k*.023,0,z0+.048),a,.179,.064,BLACK,.002)
            sign(s,font,number[-4:],f.p(d+k*.023,0,z0-.04),a,.321,.081,BLACK,.002)
            f.pipe((d,.332,z0),(d-.036,.332,z0),.086, 'cab_jade',18)
            sign(s,font,'5',f.p(d-.039,.332,z0+.021),a,.053,.064,'cab_read',.002)
            sign(s,font,'SEATS',f.p(d-.039,.332,z0-.029),a,.115,.026,'cab_read',.002)
def build(s,g):
    palette(s)
    f=_Type()
    try:
        cars={}
        for k,shape in [('taxi',cab),('bus',bus)]:
            before=set(s.groups);shape(s,f)
            cars[k]=[group for group in s.groups if group not in before]
        pool=list(s.fleet)
        pool.extend((k,x,y,z,yaw,'HK.07.Admiralty.Stand%02d'%j)
                    for j,(k,x,y,z,yaw) in enumerate(getattr(s,'admiralty_fleet',[])))
        for i,(kind,x,y,z,yaw,t) in enumerate(pool):
            n=t+'.'+kind.title()+'%02d'%i
            for part in cars[kind]:
                s.instances[part].append((n+'.'+part.split('.')[-1],(x,y,z),yaw,1.))
            plate='HK 0729' if not i else '%s %04d'%(['WK','KV','JR','NX','EU','KL'][i%6],(1021+i*741)%10000)
            id_plates(s,f,n,x,y,z,yaw,kind,plate)
            if i==0:
                c=Frame(s,x,y,z,yaw)
                s.camera('02.Austin_Crown',c.p(-5.29,2.47,1.287),c.p(-.35,.04,.932),37.)
                s.camera('02.Austin_Crown_Front',c.p(5.264,2.742,1.227),c.p(.79,.05,.854),36.)
                s.camera('02.Austin_Lane',c.p(-6.85,-.114,2.263),c.p(26.,2.4,3.923),24.)
            if i==3:
                r=Frame(s,x,y,z,yaw)
                s.camera('02.Austin_DoubleDecker',r.p(12.641,-5.14,1.688),r.p(2.04,.22,2.481),27.)
        print('FLEET',sum(k[0]=='taxi' for k in pool),'cabs',sum(k[0]=='bus' for k in pool),'buses',flush=True)
    finally:f.close()
