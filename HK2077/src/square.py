"""06 · Statue Square. Deep concourse with through platforms, louvers and suspended passenger lifts."""
from math import sin,cos,pi,tau,hypot,atan2,sqrt,ceil
from wayfinding import _Face, _Type
from district import cham
LEVEL=-28.20
def mats(s):
    for n,c,r,m in [
     ('liner','686a64',.77,.07),('basalt','43494b',.87,.05),('cast','96978c',.8,.04),
     ('granite','9b967e',.52,.03),('ceramic','8a2821',.27,.24),('lacquer','a53828',.34,.42),
     ('duct','6d211d',.42,.34),('casing','b44031',.39,.35),('black','111b20',.59,.23),
     ('pearl','ece1bd',.62,.11),('rib','a9b6b4',.32,.72),('baluster','e8a73b',.42,.43),
     ('deck','79756a',.66,.08),('rail','434f58',.24,.84),('al','96a3a1',.29,.67),
     ('tyre','27282a',.79,.05),('glazed','245854',.26,.2),('ox','79382b',.61,.3),
     ('smoke','172e36',.23,.35),('pool','197361',.27,.34),('shutter','29414b',.49,.29)]:
        s.mat('sq_'+n,c,metal=m,rough=r)
    for n,c,e in [('stripe','f5432c',.71),('bulb','ffd296',1.25),('cool','cee3db',1.04),('dot','ffb232',.65),('stem','9ef3ab',.93),('aqua','18ba9d',.52)]:
        s.mat('sq_'+n,c,rough=.45,emit=e)
    s.mat('sq_window','83b3b5',metal=.13,rough=.15,alpha=.26)
class Letter:
    def __init__(self,scene,face,at):
        self.s=scene;self.face=face;self.origin=at
    def add(self,V,F,key):
        x,y,z=self.origin
        vx,vy=self.face
        self.s.mesh([(x+u*vx-v*vy,y+u*vy+v*vx,z+w) for u,v,w in V],[i for q in F for i in q],key)
def sign(s,font,word,centre,axis,w,h,mat,t=.012):
    _Face(Letter(s,axis,centre),font,0).line(word,0,0,h,w,mat,tracking=.066,lift=t+.003,relief=t)
def rail(s,a,b,kind='sq_rib',high=1.17,pitch=2.3,glass=False):
    x,y,z=a;u,v,w=b
    div=max(1,ceil(hypot(x-u,y-v)/pitch))
    def at(t,h):return (x+(u-x)*t,y+(v-y)*t,z+(w-z)*t+h)
    for ht in (.10,.59,high):
        s.beam(at(0,ht),at(1,ht),.058,.053,kind)
    for j in range(div+1):
        s.beam(at(j/div,0),at(j/div,high),.049,.065,kind)
    if glass:s.face([at(0,.09),at(1,.09),at(1,high-.05),at(0,high-.05)],'sq_window')
def bridge(s,a,b,width,conveyor=False):
    x,y,z=a;u,v,w=b
    d=hypot(x-u,y-v);dx,dy=(u-x)/d,(v-y)/d
    def at(t,h,o=0):return (x+(u-x)*t-dy*o,y+(v-y)*t+dx*o,z+(w-z)*t+h)
    s.beam(at(0,-.6),at(1,-.6),width,1.06,'sq_liner')
    s.beam(at(0,-.058),at(1,-.058),width,.128,'sq_deck')
    for p in (-1,1):
        r=p*(width/2-.11)
        rail(s,at(0,0,r),at(1,0,r),glass=True)
        s.beam(at(0,-.37,r),at(1,-.37,r),.35,.614,'sq_basalt')
        s.beam(at(0,-.3,r+p*.183),at(1,-.3,r+p*.183),.048,.052,'sq_bulb')
        if conveyor:
            q=p*width*.22
            s.beam(at(0,.064,q),at(1,.064,q),width*.38,.12,'sq_rail')
            for off in (q-width*.19,q+width*.19):
                rail(s,at(0,0,off),at(1,0,off),'sq_rib',.894,3,True)
            for i in range(ceil(d/.8)):
                t=i/ceil(d/.8)
                s.beam(at(t,.13,q-width*.187),at(t,.13,q+width*.187),.052,.037,'sq_al')
    for i in range(ceil(d/5)):
        t=(i+.5)/ceil(d/5)
        s.beam(at(t,-1.2,-width*.486),at(t,-1.2,width*.486),.22,.33,'sq_rib')
        s.beam(at(t,-1.4,-width*.29),at(t,-1.4,width*.29),.13,.063,'sq_bulb')
def tube_wall(s,y):
    # Full bore cutouts around each approach. An arched lining continues past the wall.
    z=-28.64;R=3.51
    s.box((33,y,(-22.83+4.12)/2),(96,1.84,26.95),'sq_liner')
    for a,b in [(-15,30.94),(37.96,39.64),(46.66,81)]:
        s.box(((a+b)/2,y,-27.39),(b-a,1.84,9.16),'sq_basalt')
    for x in (34.45,43.15):
        way=1 if y>-410 else -1
        for j in range(24):
            t=j*pi/24;u=(j+1)*pi/24
            def at(a,r,b):return (x+r*cos(a),y+way*b,z+r*sin(a))
            pa=at(t,R,-1.02);pb=at(u,R,-1.02)
            s.face([pa,pb,(pb[0],pb[1],-22.80),(pa[0],pa[1],-22.80)],'sq_basalt')
            s.face([pa,pb,at(u,R,9.),at(t,R,9.)],'sq_black')
            s.beam(at(t,R+.06,-1.04),at(u,R+.06,-1.04),.35,.38,'sq_cast')
        s.box((x,y+way*9,-28.56),(7.17,.41,7.38),'sq_black')
        for side in (-1,1):
            s.box((x+side*3.56,y+way*3.86,-30.15),(.31,10.3,3.31),'sq_basalt')
        for i in range(3):
            s.box((x+3.15,y+way*(.24+i*3),-27.87),(.16,.45,.31),'sq_dot')
def hull(s,font):
    B=s.box
    s.group('HK.06.Excavation.Walls')
    B((33,-429.5,-32.3),(98,139,1.3),'sq_basalt')
    for y in (-498,-361):tube_wall(s,y)
    for side in (-1,1):
        x=33+side*47.84
        B((x,-429.5,-13.84),(2.38,139,35.86),'sq_liner')
        for i in range(30):
            a=-496+4.58*i
            for j in range(6):
                c=('sq_liner','sq_basalt','sq_cast','sq_liner')[(i//6+j//2+i%2)%4]
                B((x-side*1.23,a,-28.81+5.90*j),(.12,4.554,5.848),c)
            if i%3==0:
                B((x-side*1.51,a,-13.6),(.66,.84,35.34),'sq_liner')
                s.rod((x-side*1.9,a-.89,-30),(x-side*1.9,a-.89,3.98),.185,'sq_rail')
                for k in range(8):
                    B((x-side*1.96,a-.89,-29+4.55*k),(.57,.6,.12),'sq_rib')
        x=33+side*40.55
        B((x,-429.5,3.08),(16.93,139,2.04),'sq_cast')
        B((x,-429.5,4.05),(16.93,139,.16),'sq_granite')
        for a,b in [(-492,-459),(-451,-387),(-376,-364)]:
            rail(s,(x-side*8.41,a,4.16),(x-side*8.41,b,4.16),glass=True)
        for i in range(10):
            y=-491+i*13.81
            B((x,y,1.81),(17.6,1.13,1.06),'sq_basalt')
            s.beam((x+side*6,y,-5.1),(x-side*4,y,1.67),1.14,1.6,'sq_liner')
            B((x,y,1.22),(11.53,.19,.1),'sq_cool')
    for y in (-493,-366):
        B((33,y,3.08),(64.25,11.93,2.04),'sq_liner')
        B((33,y,4.055),(64.25,11.93,.15),'sq_granite')
        r=y+5.88*(1 if y<-460 else -1)
        rail(s,(1,r,4.146),(65,r,4.146),glass=True)
    # Raised ceramic wayfinding with open counters and water drip lines.
    s.group('HK.06.Signs.B5')
    B((48,-496.94,-11.37),(38,.21,16.53),'sq_basalt')
    sign(s,font,'B5',(48,-496.79,-11.5),(-1,0),25.4,13.1,'sq_pearl',.056)
    for k in range(3):
        B((40+8*k,-496.23,-4.4),(2.82,.68,.21),'sq_bulb')
    s.group('HK.06.Trackbed.Rails')
    for x in (34.45,43.15):
        B((x,-429.5,-30.64),(5.35,153,1.97),'sq_liner')
        B((x,-429.5,-29.61),(4.6,153,.12),'sq_black')
        for i in range(195):
            B((x,-505+i*.779,-29.507),(2.75,.246,.174),'sq_cast')
        for o in (-.746,.746):
            for t,w,h in [(-29.404,.19,.05),(-29.332,.071,.106),(-29.253,.106,.054)]:
                B((x+o,-429.5,t),(w,154,h),'sq_rail')
            B((x+o*1.93,-429.5,-29.26),(.12,154,.075),'sq_al')
    s.group('HK.06.Platforms.Edge')
    for left,right in [(-14.8,32.68),(44.92,80.6)]:
        B(((left+right)/2,-429.5,-29.97),(right-left,134.74,3.48),'sq_liner')
        B(((left+right)/2,-429.5,-28.255),(right-left,134.74,.11),'sq_deck')
        xx=right if left<0 else left;side=-1 if left<0 else 1
        B((xx+side*.6,-429.5,-28.178),(.37,132,.033),'sq_baluster')
        for k in range(4):
            B((xx+side*(.46+k*.088),-429.5,-28.15),(.023,132,.031),'sq_dot')
        for j in range(81):
            B((xx+side*.16,-495+j*1.641,-28.182),(.31,1.624,.055),'sq_pearl')
        for j in range(15):
            y=-490+j*8.92
            B((xx+side*5.5,y,-24.346),(.92,.88,7.71),'sq_cast')
            B((xx+side*5.5,y,-27.992),(1.13,1.06,.414),'sq_basalt')
            B((xx+side*5.5,y,-20.94),(1.81,1.32,.81),'sq_liner')
            B((xx+side*4.57,y,-21.27),(7.65,.267,.157),'sq_bulb')
    s.group('HK.06.Platforms.Red_mosaic')
    B((13.02,-429.5,-22.21),(.49,132.5,11.96),'sq_duct')
    for z in (-26.72,-23.8,-20.87,-17.94):
        for j in range(46):
            B((13.291,-494.1+j*2.862,z),(.099,2.847,2.913),'sq_ceramic' if j%7 else 'sq_duct')
    for i in range(7):
        z=-23.22+i*.413
        B((13.356,-429.5,z),(.015,132.42,.022),'sq_ox')
    sign(s,font,'中環',(13.38,-436,-21.56),(0,1),14.,5.8,'sq_pearl',.056)
    for i in range(16):
        B((13.98,-491+i*8.15,-17.12),(1.31,1.61,.24),'sq_black')
        B((14.43,-491+i*8.15,-17.29),(.34,1.228,.106),'sq_bulb')

def escalator(s,A,B,width):
    x,y,z=A;u,v,w=B
    d=hypot(u-x,v-y);vx=(u-x)/d;vy=(v-y)/d
    def p(t,h,q):return (x+(u-x)*t-vy*q,y+(v-y)*t+vx*q,z+(w-z)*t+h)
    n=int(max(abs(w-z)/.166,d/.444)) or 1
    s.beam(p(0,-.64,0),p(1,-.64,0),width,.94,'sq_basalt')
    for j in range(n):
        pt=p((j+.5)/n,-.107,0)
        s.box(pt,(d/n+.004,width-.27,.19),'sq_rail',yaw=atan2(vy,vx))
        at=p((j+.949)/n,-.012,0)
        s.box(at,(.027,width-.263,.019),'sq_baluster',yaw=atan2(vy,vx))
    for q in (-width*.5,0,width*.5):
        s.beam(p(0,.19,q),p(1,.19,q),.144,.572,'sq_rib')
        s.beam(p(0,.455,q),p(1,.455,q),.152,.044,'sq_bulb')
        s.face([p(0,.44,q),p(1,.44,q),p(1,1.009,q),p(0,1.009,q)],'sq_window')
        s.beam(p(0,1.01,q),p(1,1.01,q),.131,.088,'sq_tyre')
        for t in (0,1):
            s.beam(p(t,0,q),p(t,1.03,q),.11,.12,'sq_al')
            s.ball(p(t,.92,q),(.113,.135,.127),'sq_tyre',8)
def vent(s):
    # Paired returns, switching chamber and inclined supply blades.
    s.group('HK.06.Supply_stack.Shell')
    B=s.box;x,y=17.8,-458.4
    s.slab(cham(x-2.86,y,8.08,11.86,1.21),-31.7,5.82,'sq_duct')
    s.slab(cham(x+.91,y,13.72,12.7,2.25),-19.07,5.5,'sq_lacquer')
    B((x+7.81,y,-6.5),(.25,8.61,21.08),'sq_black')
    for j in range(4):
        z=4.26-j*2.61
        s.beam((x+7.78,y,z),(x+11.72,y,z-1.42),9.22,.553,'sq_casing')
        s.beam((x+7.92,y,z-.368),(x+11.41,y,z-1.64),8.91,.218,'sq_duct')
        for k in (-4.46,4.46):
            s.face([(x+7.82,y+k,z+.15),(x+11.8,y+k,z-1.25),(x+11.8,y+k,z-1.58),(x+7.82,y+k,z-2.2)],'sq_lacquer')
        for k in range(12):
            B((x+8.12,y-4.17+k*.76,z-1.64),(.44,.12,1.6),'sq_rail')
    for j in range(9):
        z=5.43-j*2.925
        for a,b in [(-4,5.4)]:
            s.beam((x+a,y+6.404,z),(x+b,y+6.404,z),.094,.124,'sq_ox')
        for i in range(5):
            B((x-3.85+i*2.24,y+6.42,z-1.41),(.048,.084,2.815),'sq_duct')
    s.group('HK.06.Supply_stack.Pressure_headers')
    for j in range(3):
        ox=x-4.55+j*1.11;oy=y+7.04
        pipe=[(ox-.58,oy,-28.2),(ox-.58,oy,-17),(ox,oy,-15.6),(ox,oy,-10.1),(ox+1.48,oy,-8.31),(ox+1.48,oy,3.13),(ox+1.48,oy-.21,3.87),(ox+1.48,oy-.74,4.21),(ox+1.48,oy-2.81,4.21)]
        for a,b in zip(pipe,pipe[1:]):
            s.rod(a,b,.324,'sq_al',14)
            s.rod(a,tuple(aa+(bb-aa)*min(1,.141/max(.001,hypot(b[2]-a[2],b[1]-a[1]))) for aa,bb in zip(a,b)),.405,'sq_rail',14)
        for p in pipe[1:-1]:s.ball(p,(.346,.346,.346),'sq_rib',10)
    s.group('HK.06.Supply_stack.Inspection')
    for z in (-20.77,-9.19,5.64):
        B((x+1,y,z-.16),(17.18,17.49,.31),'sq_rail')
        for p,q in [((-7.5,8.58),(9.4,8.58)),((9.4,8.58),(9.4,-8.58)),((9.4,-8.58),(-7.5,-8.58))]:
            rail(s,(x+p[0],y+p[1],z),(x+q[0],y+q[1],z),'sq_baluster',1.128,1.47)
        for j in range(6):
            B((x-6+j*2.95,y+8.73,z-.186),(.82,.081,.173),'sq_dot')
            s.beam((x-6+j*2.95,y+8.41,z-.34),(x-6+j*2.95,y+5.9,z-2.188),.09,.13,'sq_rail')
    for j in range(42):
        B((x-7.84,y+5.7,-20.61+j*.596),(.104,1.07,.086),'sq_baluster')
    for t in (5.19,6.21):
        B((x-7.84,y+t,-7.56),(.1,.129,27.58),'sq_rail')
def lifts(s):
    # Ten independent tracks and simultaneous arrival positions.
    B=s.box
    for i in range(10):
        y=-482.44+11.61*i
        s.group('HK.06.Lift.%02d.Guides'%(i+1))
        B((-10.61,y,-12.1),(6.79,7.68,32.24),'sq_black')
        for p in (-1,1):
            B((-6.82,y+p*3.33,-12.15),(1.22,.64,32.46),'sq_rail')
            B((-6.18,y+p*3.3,-12.15),(.11,.22,32.46),'sq_rib')
            B((-6.93,y+p*1.91,-12.15),(.53,.35,32.46),'sq_al')
            B((-7.51,y+p*4.876,-12.1),(.82,.74,32.4),'sq_liner')
            for k in range(7):
                h=-26.17+k*4.57
                B((-6.3,y+p*3.792,h),(.78,1.47,.437),'sq_al')
                B((-5.96,y+p*4.56,h),(.24,.144,.421),'sq_bulb')
        for k in range(2):
            z=[[-24.3,-22.0,-27.22,-18.16,-24.66,-20.44,-25.22,-18.62,-24.96,-19.75],
               [-6.31,-10.86,-4.14,-8.1,-7.9,-3.81,-5.94,-12.5,-9.21,-1.72]][k][i]
            s.group('HK.06.Lift.%02d.%s'%(i+1,'A' if k==0 else 'B'))
            for zz in (z-.221,z+3.31):
                s.slab(cham(-4.021,y,4.89,6.28,.9),zz-.233,zz+.233,'sq_rib')
                s.slab(cham(-4.021,y,4.94,6.319,.937),zz-.08,zz-.028,'sq_rail')
            p=cham(-4.021,y,4.734,6.08,.87)
            for j,(xx,yy) in enumerate(p):
                ux,uy=p[(j+1)%8]
                B((xx,yy,z+1.52),(.133,.133,3.08),'sq_al')
                s.face([(xx,yy,z),(ux,uy,z),(ux,uy,z+3.128),(xx,yy,z+3.128)],'sq_window')
                for h in (1.014,2.927):s.beam((xx,yy,z+h),(ux,uy,z+h),.066,.063,'sq_rib')
            for j in (-1,1):
                B((-4.13,y+j*2.01,z+3.014),(2.88,.144,.091),'sq_bulb')
                B((-4.62,y+j*2.451,z+.447),(2.91,.459,.161),'sq_deck')
                B((-4.61,y+j*2.53,z+.247),(2.72,.13,.362),'sq_rail')
            B((-5.944,y,z+1.54),(.21,4.6,3.08),'sq_al')
            for k2 in (-1,1):B((-1.626,y+k2*.996,z+1.518),(.061,.064,3.048),'sq_al')
            B((-1.506,y,z+2.87),(.135,2.178,.161),'sq_bulb')

def trains(s,font):
    B=s.box
    for ix,(x,y0) in enumerate([(34.45,-480.18),(43.15,-466.65)]):
        for i in range(6):
            y=y0+i*17.86
            s.group('HK.06.Line_%s.Unit%02d'%('West' if ix==0 else 'East',i+1))
            B((x,y,-28.644),(2.98,17.51,.664),'sq_rail')
            B((x,y,-28.289),(3.102,17.48,.171),'sq_al')
            for r in (-1,1):
                for h in (-1,1):
                    for j in (-1,1):
                        yy=y+6*r+h*.965
                        s.rod((x+j*.611,yy,-28.843),(x+j*1.069,yy,-28.843),.382,'sq_tyre')
                        s.rod((x+j*.716,yy,-28.843),(x+j*1.09,yy,-28.843),.22,'sq_al')
                B((x+r*1.519,y,-27.795),(.112,17.39,.94),'sq_al')
                B((x+r*1.524,y,-26.021),(.122,17.406,.34),'sq_al')
                B((x+r*1.581,y,-27.351),(.026,17.401,.116),'sq_lacquer')
                B((x+r*1.529,y,-26.738),(.031,17.419,1.108),'sq_smoke')
                for j in range(4):
                    yy=y-6.47+j*4.29
                    B((x+r*1.568,yy,-27.096),(.056,1.632,2.26),'sq_lacquer')
                    for j2 in (-1,1):
                        B((x+r*1.602,yy+.39*j2,-26.794),(.025,.627,1.061),'sq_smoke')
                        B((x+r*1.578,yy+j2*1.92,-26.722),(.084,.157,1.207),'sq_al')
                    B((x+r*1.603,yy,-27.081),(.027,.031,2.194),'sq_rail')
                    B((x+r*1.602,yy,-25.954),(.036,1.487,.044),'sq_bulb')
                for yy in (y-5.42,y+5.42):
                    B((x+r*1.005,yy,-25.644),(.181,4.34,.15),'sq_rail')
            crown=[(x+1.576*cos(pi*j/14),-25.864+.46*sin(pi*j/14)) for j in range(15)]
            s.loft([[(u,y+v,h) for u,h in crown] for v in (-8.684,8.684)],'sq_rib')
            for j in (-1,1):
                yy=y+j*5.17
                B((x,yy,-25.298),(1.711,3.146,.287),'sq_cast')
                for k in range(7):B((x,yy-.878+k*.295,-25.143),(1.42,.112,.063),'sq_rail')
                B((x,y+j*8.691,-27.062),(3.024,.197,2.338),'sq_rib')
            if i<5:B((x,y+8.94,-27.036),(2.43,.417,2.39),'sq_tyre')
            if i in (0,5):
                d=1 if i==5 else -1
                yy=y+d*8.835
                B((x,yy,-26.985),(2.86,.19,1.944),'sq_black')
                for j in (-1,1):
                    B((x+1.095*j,yy+d*.114,-27.773),(.36,.13,.108),'sq_bulb' if i==5 else 'sq_stripe')
                    B((x+.873*j,yy+d*.12,-26.939),(.746,.122,1.032),'sq_smoke')
                B((x,yy+d*.104,-26.99),(.673,.194,1.861),'sq_rib')
                B((x,yy+d*.214,-26.934),(.544,.042,1.068),'sq_smoke')
                B((x,yy+d*.196,-26.186),(1.81,.069,.256),'sq_black')
                sign(s,font,'中環' if i==5 else '九龍',(x,yy+d*.244,-26.188),(-d,0),1.27,.168,'sq_dot',.006)

def circulation(s,font):
    B=s.box
    s.group('HK.06.Walkways.West')
    # Four landside galleries, notched for the lift thresholds, paired with the bridge landings.
    for i,(z,x,w) in enumerate([(4.1,.58,7.2),(-6.3,5.7,14.41),(-16.62,5.71,14.39),(-28.2,4.72,12.34)]):
        if i>0:
            B((x,-429.3,z-.58),(w,130,1.082),'sq_basalt')
            B((x,-429.3,z-.056),(w,130,.109),'sq_granite')
        if i==0:continue
        if i<3:
            for a,b in [(-491,-472),(-460,-438),(-428,-402),(-394,-365)]:
                rail(s,(x+w/2-.2,a,z),(x+w/2-.2,b,z),'sq_al',glass=True)
            for k in range(17):
                yy=-490+k*7.51
                B((x+2.73,yy,z-.91),(w-.37,.544,.742),'sq_liner')
                B((x+4.428,yy,z-1.33),(7.035,.16,.1),'sq_bulb')
        for j in range(10):
            y=-482.44+j*11.61
            B((-1.17,y,z-.17),(.816,5.864,.332),'sq_rail')
            for r in (-1,1):
                B((-.78,y+1.927*r,z+1.602),(.338,.211,3.206),'sq_al')
            B((-.76,y,z+3.22),(.43,4.11,.266),'sq_basalt')
            B((-.526,y,z+3.22),(.042,2.16,.08),'sq_dot')
    s.group('HK.06.Walkways.Crossing')
    bridge(s,(66.5,-458.9,4.1),(10.71,-470.,-6.3),5.83,True)
    bridge(s,(64.76,-380.98,4.1),(8.4,-395.87,-6.3),5.74,True)
    bridge(s,(13.24,-435.66,-6.3),(71.74,-432.14,-6.3),5.22,True)
    bridge(s,(64.78,-479.6,-15.44),(10.47,-479.6,-16.62),4.49,False)
    bridge(s,(5.34,-399.96,-16.62),(19.66,-386.1,-16.62),4.16,False)
    for x,y,z in [(65.,-479.6,-15.44),(66.4,-432.14,-6.3),(10.76,-470,-6.3),(12,-435.76,-6.3)]:
        B((x,y,z-.69),(5.8,6.02,1.38),'sq_liner')
        for dx in (-1.9,1.9):
            B((x+dx,y,(z-32.18)/2),(.573,.868,z+31.12),'sq_rail')
    s.group('HK.06.Walkways.Escalators')
    # Continuous 32.3 m descent to the platform via two intermediate landings.
    for p,q in [((56,-385,4.1),(56,-405,-6.3)),((56,-411,-6.3),(56,-432,-16.62)),((56,-438,-16.62),(56,-462,-28.2))]:
        escalator(s,p,q,4.7)
    for yy,z in [(-378.48,4.1),(-408,-6.3),(-435,-16.62),(-465,-28.2)]:
        B((56,yy,z-.664),(6.18,13.06 if z==4.1 else 6.08,1.34),'sq_liner')
        if z==-28.2:continue
        for k in (-1,1):
            rail(s,(56+3*k,yy-3,z),(56+3*k,yy+3,z),glass=True)
            B((56+3*k,yy,(z-29.6)*.5),(.44,.644,z+26.8),'sq_rail')
    bridge(s,(56,-408,-6.3),(70.38,-408,-6.3),4.852)
    bridge(s,(69.774,-408,-6.3),(69.774,-432,-6.3),4.852)
    escalator(s,(9.31,-428,-6.3),(9.31,-407.61,-16.62),4.11)
    escalator(s,(20.56,-388,-16.62),(20.56,-411.66,-28.2),4.512)
    B((20.5,-385.75,-17.30),(5.144,5.24,1.36),'sq_liner')
    for j in range(18):
        yy=-490+j*7.16
        B((21.027,yy,-20.838),(15.579,.537,.594),'sq_rail')
        B((21.057,yy,-21.256),(10.81,.14,.136),'sq_bulb')
    s.group('HK.06.Oriental_screen')
    B((77.262,-435.37,-14.7),(1.584,52.461,10.56),'sq_black')
    for i in range(13):
        for j in range(3):
            B((76.443,-459.16+i*3.97,-18.01+j*3.374),(.184,3.934,3.334),'sq_pool' if (i+j)%4 else 'sq_glazed')
    for k in range(7):
        a=k*tau/7
        poly=[]
        for i in range(32):
            t=i*tau/32
            u=1.86*(1-cos(t));v=1.12*sin(t)*(1-.37*cos(t))
            poly.append((76.306-.003*k,-435+3.4*(u*cos(a)-v*sin(a)),-14.7+u*sin(a)+v*cos(a)))
        for i,p in enumerate(poly):s.beam(p,poly[(i+1)%len(poly)],.059,.074,'sq_stem')
        for j in range(1,15):
            s.beam((76.258,-435,-14.7),poly[j],.029,.041,'sq_aqua')
    for y in (-443,-411,-384):
        B((26.4,y,-23.602),(6.82,.21,1.43),'sq_black')
        sign(s,font,'往 九龍',(26.4,y+.113,-23.51),(-1,0),4.177,.684,'sq_pearl')
        B((26.4,y+.115,-24.06),(6.68,.066,.117),'sq_stripe')
        for t in (-1,1):B((26.4+t*2.94,y,-22.01),(.067,.067,2.37),'sq_al')
def build(s):
    mats(s);font=_Type()
    try:
        hull(s,font);vent(s);lifts(s);trains(s,font);circulation(s,font)
    finally:font.close()
    s.camera('06.Statue_Square.Lightwell',(54.86,-389.65,4.16),(32,-451,-13.2),23.6)
    s.camera('06.Statue_Square.Atrium',(58.02,-420,-7.42),(7.4,-449.,-10.38),19.5)
    s.camera('06.Statue_Square.Platform',(29.36,-404.76,-26.55),(31.3,-448.65,-25.83),29.4)
    s.camera('06.Statue_Square.Pit',(25.8,-424,99.),(33,-430,-5),20.)
