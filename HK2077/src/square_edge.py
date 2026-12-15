"""Two civic edges to Statue Square. Metres in the district origin, Z up.

Original geometric interpretation for the 2077 model, no embedded images.
References for structural grammar and heritage detail:
https://www.arup.com/globalassets/downloads/arup-journal/the-arup-journal-1985-issue-4.pdf
https://www.steelconstruction.info/images/a/a4/1986_-_New_Headquarters_for_HSBC_Hong_Kong.pdf
https://www.amo.gov.hk/filemanager/amo/common/form/HIA_report_Former_LegCo_Bldg.pdf

The museum-grade survey of individual ornaments is outside this model.
The stepped floorplates and column details are interpretations of the sources.
"""
from math import sin, cos, pi, atan2, radians

T=2*pi
AL='sqe_brushed'
ST='sqe_stainless'
GN='sqe_gunmetal'
BL='sqe_blue'
GL='sqe_smoke'
LT='sqe_tube'
GR='sqe_granite'
CA='sqe_carved'
HI='sqe_highlight'
LO='sqe_recess'
TE='sqe_teak'
BR='sqe_bronze'
RO='sqe_roll'


def _materials(s):
    for name,colour,metal,rough in (
        (AL,'#BBC1BF',.65,.37),(ST,'#D8DCD6',.71,.23),(GN,'#3B464C',.57,.55),
        (BL,'#344B54',.41,.22),(GR,'#AC9F8B',.02,.79),(CA,'#CABCA6',.03,.72),
        (HI,'#D8CEBB',.02,.71),(LO,'#796F64',.06,.83),(TE,'#4F3429',.04,.48),
        (RO,'#545760',.12,.59),(BR,'#67513C',.51,.47),
        ('sqe_shutter','#779096',.35,.4),('sqe_onyx','#242B2D',.35,.22),
        ('sqe_patina','#4A655B',.45,.59),('sqe_terrace','#7B8C69',0,.78),
        ('sqe_lion','#584637',.56,.39),('sqe_aisle','#BCA893',.02,.6),
        ('sqe_darkglass','#323F44',.38,.21)):
        s.mat(name,colour,metal=metal,rough=rough)
    s.mat(GL,'#68919B',metal=.28,rough=.18,alpha=.54)
    s.mat(LT,'#FFE2B3',rough=.43,emit=.65)


class Part:
    def __init__(self,s,prefix,x,y,yaw):
        self.s,self.prefix,self.x,self.y,self.yaw=s,prefix,x,y,yaw
        self.c,self.t=cos(yaw),sin(yaw)

    def p(self,x,y,z):
        return self.x+x*self.c-y*self.t,self.y+x*self.t+y*self.c,z

    def frame(self,x,y,yaw=0):
        a,b,_=self.p(x,y,0)
        return Part(self.s,self.prefix,a,b,self.yaw+yaw)

    def group(self,section):
        self.s.group('HK.06.'+self.prefix+'.'+section)

    def box(self,x,y,z,w,d,h,m):
        self.s.box(self.p(x,y,z),(w,d,h),m,yaw=self.yaw)

    def line(self,a,b,w,h,m):
        self.s.beam(self.p(*a),self.p(*b),w,h,m)

    def rod(self,a,b,r,m,n=10):
        self.s.rod(self.p(*a),self.p(*b),r,m,n=n)

    def col(self,x,y,z0,z1,r,m,n=10):
        self.rod((x,y,z0),(x,y,z1),r,m,n)

    def loft(self,layers,m,cap=True):
        self.s.loft([[self.p(*p) for p in layer] for layer in layers],m,cap=cap)

    def turned(self,x,y,profile,m,n=12):
        self.loft([[(x+r*cos(j*T/n),y+r*sin(j*T/n),z) for j in range(n)]
                   for z,r in profile],m)

    def ball(self,x,y,z,rx,ry,rz,m,n=8):
        self.s.ball(self.p(x,y,z),(rx,ry,rz),m,n=n)

    def face(self,points,m):
        self.s.face([self.p(*pt) for pt in points],m)


# HSBC. The 33.6 m clear span and 3.9 m module determine all attachment levels.
_PITCH=3.9
_TRUSSES=(13,21,29,36,44)
_ROWS=(-24.3,-8.1,8.1,24.3)


def _z(level):
    return 4.1+level*_PITCH


def _bank_mast(f,x,y,limit):
    # Four continuous CHS legs linked by haunched Vierendeel beams.
    for u in (-1,1):
        for v in (-1,1):
            a,b=x+u*1.43,y+v*1.46
            f.turned(a,b,[(4.1,.72),(14.9,.71),(_z(limit)-8,.444),
                          (_z(limit)+.34,.434)],AL,12)
            f.col(a,b,4.1,4.52,.89,GN,14)
            f.col(a,b,4.52,4.64,.87,ST,14)
            for z in (5.24,9.18,13.15):
                f.col(a,b,z,z+.074,.733,ST,12)
    for level in range(1,limit+1):
        z=_z(level)
        for side in (-1,1):
            f.box(x,y+1.46*side,z,2.9,.74,.53,AL)
            f.box(x+1.43*side,y,z,.72,2.91,.51,AL)
        if level in _TRUSSES or level==3:
            for side in (-1,1):
                f.box(x,y+side*1.45,z-.07,3.49,.91,.94,ST)
                f.box(x+side*1.43,y,z-.07,.89,3.53,.92,ST)
    f.box(x,y,_z(limit)+.38,3.46,3.5,.22,GN)


def _hangers(f,y,limit):
    lower=_z(3)
    for level in _TRUSSES:
        if level>limit:
            continue
        z=_z(level)
        low=z-7.8
        f.box(0,y,low,55.22,1.18,.82,AL)
        f.box(0,y,low-.39,54.80,.91,.175,GN)
        for side in (-1,1):
            tip=side*16.8
            for x in (0,27.6*side):
                f.line((x,y,low),(tip,y,z),1.14,1.16,AL)
                f.line((x,y+.546,low+.24),(tip,y+.546,z+.24),.125,.21,ST)
            for x in (27.6*side,side*.58):
                f.col(x,y,lower,low,.205,AL)
            for x,zp in ((27.6*side,low),(tip,z)):
                f.rod((x,y-.84,zp),(x,y+.84,zp),.77,ST,12)
                for v in (-1,1):
                    f.rod((x,y+v*.83,zp),(x,y+v*.99,zp),.43,GN,10)
        f.rod((0,y-.85,low),(0,y+.85,low),.91,ST,14)
        f.rod((0,y-.95,low),(0,y+.95,low),.48,GN,12)
        lower=z


def _bank_suspension(f,levels):
    f.group('01_Vierendeel_masts')
    for i,y in enumerate(_ROWS):
        top=max(levels[max(0,i-1):min(i+1,3)])
        for side in (-1,1):
            _bank_mast(f,side*16.8,y,top)
    f.group('02_Suspension_and_pins')
    for i,y in enumerate(_ROWS):
        top=max(levels[max(0,i-1):min(i+1,3)])
        _hangers(f,y,top)
    f.group('03_Lateral_braces')
    for k,limit in enumerate(levels):
        a,b=_ROWS[k],_ROWS[k+1]
        for sign in (-1,1):
            x=sign*18.23
            for level in _TRUSSES:
                if level>limit:
                    continue
                hi=_z(level)
                low=hi-7.8
                f.line((x,a,low),(x,b,hi),.62,.75,AL)
                f.line((x,b,low),(x,a,hi),.62,.75,AL)
            if k==1:
                f.line((x,a,_z(3)),(x,b,_z(6)),.58,.61,AL)
                f.line((x,b,_z(3)),(x,a,_z(6)),.58,.61,AL)


def _bank_skin(f,levels):
    # A tier is physically absent above its own roof. The lower central bay
    # omits levels 4–12, leaving an actual open volume above the entrance.
    for j,top in enumerate(levels):
        f.group('04_Office_plates.'+('South','Atrium','North')[j])
        y=(_ROWS[j]+_ROWS[j+1])*.5
        for i in range(3,top+1):
            z=_z(i)
            east=26.67 if i<=12 else 24.65 if i<=28 else 22.36 if i<=35 else 20.07
            west=-26.69
            cx=(west+east)/2
            w=east-west
            if j==1 and i<13:
                f.box((-26.69-13.08)/2,y,z-.31,13.61,16.19,.62,GN)
                f.box((east+13.08)/2,y,z-.31,east-13.08,16.19,.62,GN)
            elif j==2 and i==3:
                for sign in (-1,1):
                    f.box(sign*14.84,y,z-.31,23.63,16.2,.62,GN)
            else:
                f.box(cx,y,z-.31,w,16.195,.62,GN)
            if j==1 and 3<i<13:
                for x in (-13.1,13.1):
                    f.box(x,0,z+.54,.115,16.12,1.13,GL)
                    f.box(x,0,z+1.13,.163,16.14,.065,AL)
            if i==top:
                f.box(cx,y,z+.13,w-.12,16.14,.27,AL)
                continue
            for side in (-1,1):
                x=west if side<0 else east
                f.box(x,y,z+1.63,.13,15.95,3.39,BL)
                f.box(x+side*.115,y,z+.21,.271,16.01,.37,ST)
            # Inward faces of the atrium and its handrails.
            if i<13 and j!=1:
                p=8.17 if j==2 else -8.17
                f.box(0,p,z+.55,25.98,.101,1.13,GL)
                f.box(0,p,z+1.12,26.03,.155,.073,ST)
    for sign in (-1,1):
        f.group('05_Curtain_wall.'+('North' if sign>0 else 'South'))
        low=levels[2 if sign>0 else 0]
        for i in range(3,45):
            y=sign*(22.21 if i<low else 6.01)
            z=_z(i)
            if i==44:
                continue
            # Recess the double-height transfer lounges behind the truss plane.
            terrace=any(t-2<=i<t for t in _TRUSSES)
            if terrace:
                y-=sign*1.28
            f.box(0,y,z-.21,47.66,.38,.44,AL)
            f.box(0,y+sign*.187,z+.162,47.67,.235,.15,ST)
            for j in range(8):
                x=(j-3.5)*5.95
                m=GL if i<=4 or terrace else (BL,'sqe_shutter','sqe_darkglass',BL)[(j//2+i//4)%4]
                f.box(x,y,z+1.878,5.916,.143,3.27,m)
            if not terrace:
                for k in (-.34,.03,.31):
                    f.box(0,y+sign*.36,z+.94+k,47.61,.61,.106,AL)
            else:
                f.box(0,y+sign*.67,z+3.302,44.87,.103,.126,LT)
                f.box(0,y+sign*1.9,z+.71,47.43,.108,1.12,GL)
                f.box(0,y+sign*1.9,z+1.29,47.43,.16,.074,AL)
            if i in (3,4,5,12,20,28,35,43):
                for k in range(20):
                    x=(k-9.5)*2.35
                    f.box(x,y-sign*.71,z+3.21,1.64,.32,.146,LT)
        for a,b,y in ((3,low,22.21),(low,44,6.01)):
            for i in range(33):
                f.box((i-16)*1.4875,sign*(y+.15),(_z(a)+_z(b))*.5,
                      .091,.266,_z(b)-_z(a),AL)
        # Turning the facade into the service tower at either end.
        for side in (-1,1):
            f.box(24.34*side,sign*23.37,(_z(3)+_z(low))*.5,1.06,
                  2.32,_z(low)-_z(3),GN)


def _service_towers(f,levels):
    for side in (-1,1):
        f.group('06_Service_risers.'+('West' if side<0 else 'East'))
        x=side*29.01
        for j,top in enumerate(levels):
            y=(j-1)*16.2
            h=_z(top)-4.1
            # Vertical service boxes stand beyond the cantilevered truss pins.
            f.box(x,y,4.1+h*.5,8.17,12.95,h,GN)
            for k in range(5):
                f.box(x+side*4.104,y+(k-2)*2.52,4.1+h*.5,.221,
                      2.33,h,AL if (k+j)%3 else 'sqe_shutter')
            for sign in (-1,1):
                f.box(x+side*4.27,y+sign*6.23,4.1+h*.5,.343,.41,h,ST)
                f.box(x,y+sign*6.55,4.1+h*.5,8.13,.195,h,AL)
                f.col(x+side*3.17,y+sign*6.79,4.1,_z(top)+.25,.468,ST,12)
                f.box(x-side*1.79,y+sign*6.697,4.1+h*.5,2.23,.151,h,BL)
            for i in range(1,top+1):
                z=_z(i)
                f.box(x,y,z-.31,8.64,13.61,.176,ST if i%3 else GN)
                for sign in (-1,1):
                    f.box(x-side*1.79,y+sign*6.81,z-.39,2.31,.235,.44,AL)
                if i in _TRUSSES:
                    f.box(x+side*4.36,y,z-3.86,.35,12.28,6.15,GN)
                    for k in range(10):
                        f.box(x+side*4.52,y,z-6.52+k*.61,.42,12.41,.221,AL)
            f.box(x,y,_z(top)+.35,8.85,13.92,.67,ST)
            for k in (-1,1):
                f.box(x,y+k*3.01,_z(top)+.931,6.24,5.1,.731,GN)
                for u in range(7):
                    f.box(x+(u-3)*.823,y+k*3.01,_z(top)+1.356,.57,4.83,.148,AL)
        for y in (-8.1,8.1):
            for k in range(4):
                f.col(x+side*(k-1.5)*1.72,y,4.1,_z(44),.428 if k%2 else .29,AL)
            for z in range(8,176,8):
                f.box(x,y,z,7.51,3.72,.238,GN)


def _lion(g,open_mouth):
    """Bronze seated lions. Separate modelling of paws, haunch, mane and muzzle."""
    g.box(0,0,4.36,1.43,2.22,.44,LO)
    g.box(0,0,4.66,1.33,2.11,.21,GR)
    m='sqe_lion'
    g.ball(0,-.269,5.2,.451,.659,.461,m,12)
    g.ball(0,.168,5.58,.41,.429,.675,m,12)
    g.ball(0,.264,6.061,.452,.45,.493,m,12)
    for k in (-1,1):
        g.ball(k*.347,-.337,5.096,.22,.468,.35,m,10)
        g.rod((k*.237,.33,5.69),(k*.237,.53,4.884),.121,m)
        g.ball(k*.24,.68,4.87,.161,.254,.121,m)
        g.ball(k*.253,.352,6.364,.112,.105,.15,m)
        g.ball(k*.144,.667,6.129,.045,.04,.043,'black')
        for j in range(7):
            t=j*.421
            g.ball(k*.379*sin(t),.319,6.018+.44*cos(t),.117,.265,.164,BR)
    g.ball(0,.688,6.008,.222,.174,.106,m)
    g.ball(0,.815,6.055,.098,.092,.049,GN)
    g.ball(0,.675,5.808 if open_mouth else 5.884,.187,.174,.073,m)
    if open_mouth:
        g.ball(0,.654,5.891,.167,.142,.079,'black')


def _bank_public(f):
    f.group('07_Open_concourse')
    # The sheet of paving meets the station apron only at street level.
    f.box(0,0,4.095,47.96,50.72,.114,'sqe_aisle')
    for k in range(-10,11):
        f.box(k*2.37,0,4.158,.036,50.63,.014,LO)
    for k in range(-10,11):
        f.box(0,k*2.35,4.161,47.93,.036,.014,LO)
    for side in (-1,1):
        for k in range(-4,5):
            if k:
                f.col(k*2.61,side*25.01,4.13,4.85,.143,AL)
                f.col(k*2.61,side*25.01,4.85,4.91,.154,GN)
        _lion(f.frame(side*12.18,24.12),side>0)
        f.box(0,side*24.37,14.84,55.61,.691,1.12,AL)
        for j in range(-10,11):
            x=j*2.37
            if side>0 and abs(x)<3.1:
                continue
            f.box(x,side*16.2,14.938,.149,16.11,.32,AL)
            f.box(x,side*16.2,14.739,.102,14.78,.092,LT)
        for i in range(2):
            y=side*(8.45+i*14.71)
            f.box(0,y,14.71,53.09,.328,.288,ST)
    for x in (-23.29,23.29):
        f.box(x,0,7.516,5.14,27.53,6.65,GL)
        f.box(x,0,11.03,5.41,27.85,.52,ST)
        for j in range(-6,7):
            f.box(x,2.11*j,7.52,5.23,.097,6.72,AL)
        for sign in (-1,1):
            f.box(x,sign*13.947,10.62,4.92,.266,.23,LT)
            for k in (-1,1):
                f.box(x+k*1.22,sign*13.82,6.079,2.32,.15,3.75,BL)
                f.box(x+k*.176,sign*13.96,5.373,.051,.068,1.26,ST)
    f.group('08_Glass_underbelly')
    def zc(x):
        return 13.78+1.41*(x/13.08)**2
    for i in range(-9,9):
        a,b=i*13.08/9,(i+1)*13.08/9
        for k in range(-5,5):
            y0,y1=k*1.62,(k+1)*1.62
            if -2<=i<2 and k>=-1:
                continue
            f.loft([[(a,y,zc(a)),(b,y,zc(b)),(b,y,zc(b)+.096),
                     (a,y,zc(a)+.096)] for y in (y0,y1)],GL)
            f.line((a,y0,zc(a)),(b,y0,zc(b)),.104,.113,ST)
        f.line((a,-8.1,zc(a)),(a,8.1 if abs(i)>=2 else -1.62,zc(a)),.085,.12,AL)
    # A real landing at the head of two continuous escalator flights.
    f.group('09_Escalators')
    f.box(0,-2.64,15.49,5.84,5.28,.62,AL)
    for x in (-1.273,1.273):
        run=20.24
        bottom=4.17
        top=_z(3)
        f.line((x,run,bottom-.33),(x,0,top-.33),1.84,.651,GN)
        f.box(x,run+.914,4.19,1.96,1.92,.076,AL)
        for k in range(65):
            y=run*(1-(k+.5)/65)
            z=bottom+(top-bottom)*(k+1)/65
            f.box(x,y,z-.136,1.49,run/65,.27,AL)
            f.box(x,y+.14,z+.008,1.49,.033,.015,'brass')
        for side in (-1,1):
            xx=x+side*.858
            f.line((xx,run,bottom+.438),(xx,0,top+.438),.127,1.1,GL)
            f.line((xx,run,bottom+.993),(xx,0,top+.993),.151,.119,'rubber')
            f.line((xx,run,bottom+.14),(xx,0,top+.14),.218,.26,ST)
            f.box(xx,run+.71,bottom+.492,.111,1.61,1.003,GL)
            f.box(xx,run+.71,bottom+1.018,.152,1.63,.12,'rubber')
    for x in (-8.12,8.12):
        f.box(x,-3.19,15.49,10.45,3.66,.62,GN)
        for y in (-4.96,-1.41):
            f.box(x,y,16.36,10.45,.11,1.126,GL)
            f.box(x,y,16.94,10.45,.16,.097,AL)
    f.group('10_Reflectors')
    for k in range(16):
        y=-7.75+k*.97
        z=_z(13)-1.32-.69*(y/8)**2
        f.line((0,y-.475,z-.116),(0,y+.475,z+.116),25.77,.17,ST)
        for x in (-11.92,11.92):
            f.col(x,y,z,_z(13)-.58,.082,GN)
    for x in (-9.61,0,9.61):
        f.line((x,-22.28,44.66),(x,-27.16,47.61),.51,.52,AL)
    for j in range(5):
        y=-22.71-j*.99
        f.line((0,y-.45,47.07+j*.056),(0,y+.45,47.48+j*.056),24.85,.186,ST)


def _bank_roof(f,levels):
    f.group('11_Roof_terraces')
    for j in (0,2):
        y=(j-1)*16.2
        z=_z(levels[j])+.262
        for k in range(-3,4):
            x=k*5.15
            f.box(x,y,z+.32,4.51,4.36,.69,GN)
            f.box(x,y,z+.734,4.46,4.27,.17,'sqe_terrace')
            for q in range(6):
                f.box(x+1.164,y-1.74+q*.69,z+.91,1.63,.404,.22,AL)
        for side in (-1,1):
            f.box(-1,y+side*7.78,z+.56,41.83,.116,1.12,GL)
            f.box(-1,y+side*7.78,z+1.13,41.96,.185,.079,ST)
    f.group('12_Crown_and_BMU')
    z=_z(44)
    f.box(0,0,z+.626,34.23,15.88,.87,GN)
    f.box(0,0,z+1.23,33.79,15.37,.423,AL)
    f.col(0,0,z+1.39,z+1.78,7.13,GN,32)
    f.col(0,0,z+1.78,z+1.93,6.87,AL,32)
    for k in range(32):
        a,b=T*k/32,T*(k+1)/32
        f.line((6.29*cos(a),6.29*sin(a),z+1.95),
               (6.29*cos(b),6.29*sin(b),z+1.95),.21,.043,'white')
    for x in (-1.52,1.52):
        f.box(x,0,z+1.958,.43,4.46,.045,'white')
    f.box(0,0,z+1.958,2.61,.43,.045,'white')
    for k in (-1,1):
        for j in (-1,1):
            f.col(j*15.59,k*7.05,z+1.43,z+1.79,.163,'red')
        g=f.frame(11.27,k*4.96,radians(-6))
        g.col(0,0,z+1.42,z+3.03,1.13,ST,14)
        g.box(0,0,z+3.19,3.99,1.82,.61,GN)
        g.box(-2.26,0,z+3.37,1.59,2.13,1.2,AL)
        g.line((0,0,z+3.43),(14.63,0,180.60),.79,.56,ST)
        g.line((0,0,z+3.86),(12.19,0,180.82),.24,.16,GN)
        g.rod((14.61,-.47,180.54),(14.61,.47,180.54),.269,AL)
        for j in range(7):
            x=1.94*j
            g.line((x,0,z+3.47+x*.1),(x+.41,0,z+3.89+x*.1),.34,.134,AL)


def _plinth(f,poly,z0,z1,m):
    """Triangulate small concave survey shoulders without overlapping the paving."""
    pts=list(poly)
    if sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))<0:
        pts.reverse()
    for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
        f.s.face([(x,y,z0),(u,v,z0),(u,v,z1),(x,y,z1)],m)
    def turn(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(pts)>=3:
        for i,b in enumerate(pts):
            a,c=pts[i-1],pts[(i+1)%len(pts)]
            if turn(a,b,c)<=1.e-8:
                continue
            if any(min(turn(a,b,p),turn(b,c,p),turn(c,a,p))>=-1.e-8
                   for p in pts if p not in (a,b,c)):
                continue
            f.s.face([(x,y,z1) for x,y in (a,b,c)],m)
            f.s.face([(x,y,z0) for x,y in (c,b,a)],m)
            del pts[i]
            break
        else:
            # In case of collinear survey runs, their side faces still stand.
            break


def _bank(f):
    f.group('00_Survey_3m7')
    # EPSG:2326 district origin subtracted. The two small shoulders at the
    # service towers and the recessed centre are retained on both street fronts.
    _plinth(f,[(6.83,-501.69),(16.15,-504.32),(16.03,-505.08),(62.13,-517.98),
                (62.37,-517.11),(71.46,-519.65),(57.4,-570.43),(48.44,-567.91),
                (48.66,-566.93),(2.22,-554.02),(1.83,-555.33),(-7.18,-552.81)],
             3.7,4.134,LO)
    levels=(29,44,36)
    _bank_suspension(f,levels)
    _bank_skin(f,levels)
    _service_towers(f,levels)
    f.group('06_Service_risers.End_caps')
    for sign in (-1,1):
        limit=levels[2] if sign>0 else levels[0]
        for side in (-1,1):
            x=side*28.78
            h=_z(limit)-4.1
            f.box(x,sign*24.42,4.1+h*.5,8.84,3.19,h,GN)
            for i in range(4):
                f.box(x+(i-1.5)*2.13,sign*26.11,4.1+h*.5,1.94,.19,h,
                      AL if i!=1 else 'sqe_shutter')
            for i in range(limit):
                f.box(x,sign*26.186,_z(i+1)-.16,8.74,.19,.174,ST)
            f.box(x,sign*24.53,_z(limit)+.28,9.06,3.41,.56,AL)
    _bank_public(f)
    _bank_roof(f,levels)


# The Court of Final Appeal. Local +Y faces west toward Statue Square.
def _column(f,x,ionic):
    f.box(x,0,4.73,1.58,1.58,.66,GR)
    f.box(x,0,5.17,1.67,1.67,.22,CA)
    f.turned(x,0,[(5.28,.771),(5.42,.757),(5.54,.662),(5.67,.705),
                  (5.74,.637),(5.82,.59)],CA,12)
    f.turned(x,0,[(5.82,.584),(7.76,.602),(11.56,.581),(16.66,.532),
                  (19.52,.496)],GR,14)
    f.turned(x,0,[(19.51,.504),(19.59,.568),(19.77,.551),(19.98,.697),
                  (20.03,.749),(20.16,.775)],CA,12)
    f.box(x,0,20.42,1.722,1.534,.40,CA)
    if ionic:
        for sign in (-1,1):
            f.rod((x+sign*.661,-.681,20.186),(x+sign*.661,.682,20.186),.291,CA,10)
            f.rod((x+sign*.661,.672,20.186),(x+sign*.661,.749,20.186),.176,LO,9)
            f.rod((x+sign*.661,.748,20.186),(x+sign*.661,.808,20.186),.092,HI,9)
    else:
        f.box(x,0,20.197,1.65,1.56,.162,CA)


def _vases(f,x,y,z,width,amount,turned):
    f.box(x,y,z+.132,width,.564,.264,GR)
    f.box(x,y,z+1.172,width,.513,.199,CA)
    f.box(x,y,z+1.301,width+.017,.589,.079,HI)
    for k in range(amount):
        u=x+((k+.5)/amount-.5)*width
        if turned:
            f.turned(u,y,[(z+.26,.153),(z+.33,.121),(z+.48,.155),(z+.57,.156),
                          (z+.87,.071),(z+1.08,.143)],CA,7)
        else:
            f.turned(u,y,[(z+.26,.149),(z+.51,.148),(z+.83,.078),(z+1.08,.143)],CA,6)


def _court_bay(f,pitch,entry,show_vases):
    # Voussoirs carry the veranda and keep both galleries open.
    radius=pitch*.5-.348
    for sign in (-1,1):
        f.box(sign*(radius+.183),-.281,6.011,.381,.77,3.222,GR)
        f.box(sign*(radius+.146),-.212,7.557,.469,1.11,.234,CA)
    for j in range(12):
        a,b=pi*j/12,pi*(j+1)/12
        def point(t):
            return radius*cos(t),7.656+radius*sin(t)
        (x,z),(u,v)=point(a),point(b)
        f.loft([[(x,y,z),(x,y,10.391),(u,y,10.391),(u,y,v)] for y in (-.77,.242)],GR)
        f.line((x,.288,z+.068),(u,.288,v+.068),.161,.203,CA)
    f.loft([[(x,y,z) for x,z in [(-.163,7.51+radius),(.163,7.51+radius),
             (.296,10.31),(-.296,10.31)]] for y in (.212,.517)],HI)
    _vases(f,0,-.043,10.771,pitch-1.036,8,show_vases)
    _vases(f,0,-.143,22.31,pitch-.765,8,False)
    # Wood casements sit well behind the colonnade, in their own solid reveals.
    for z0,z1 in ((4.4 if entry else 5.07,8.08),(11.19,16.29)):
        w=2.71 if entry else 2.064
        z=(z0+z1)/2
        height=z1-z0
        f.box(0,-4.007,z,w+.54,.143,height+.443,LO)
        f.box(0,-3.9,z,w,.108,height,TE if entry and z<9 else 'sqe_darkglass')
        for sign in (-1,1):
            f.box(sign*(w/2+.142),-3.786,z,.261,.57,height+.15,CA)
            f.box(sign*(w/2-.048),-3.789,z,.083,.161,height,TE)
        f.box(0,-3.805,z0-.026,w+.62,.592,.198,HI)
        f.box(0,-3.793,z1+.116,w+.769,.647,.245,CA)
        f.box(0,-3.693,z1+.29,w+.887,.746,.123,HI)
        f.box(0,-3.799,z,.089,.123,height,TE)
        if entry and z<9:
            for u in (-.661,.661):
                f.box(u,-3.796,z+.366,1.066,.11,1.92,'sqe_darkglass')
                f.box(u,-3.765,z-1.063,1.006,.128,.626,'wood')
                f.col(.22*u,-3.696,z-.71,z-.09,.033,'brass')
        else:
            for k in range(1,5):
                f.box(0,-3.804,z0+k*height/5,w,.108,.067,TE)
    f.box(0,-3.976,18.178,2.182,.214,1.409,'sqe_darkglass')
    for j in range(-2,3):
        f.box(j*.467,-3.845,18.178,.063,.089,1.422,TE)
    f.box(0,-3.784,17.428,2.576,.432,.176,CA)
    f.box(0,-3.816,18.996,2.553,.426,.157,CA)
    f.box(0,-2.511,10.213,.53,.53,.154,LT)


def _gallery(f,width,count,west=False):
    step=width/count
    for j in range(count):
        x=-width/2+step*j
        _column(f,x,west)
        f.box(x,-.143,22.916,.831,.831,1.217,GR)
        f.box(x,-.143,23.571,.924,.924,.152,CA)
        _court_bay(f.frame(x+step/2,0),step,west and j in (count//2-1,count//2),west)
    # Separate cornice steps and dentils cast shadows into the walkways.
    for z,w,h,m in ((10.418,1.002,.259,CA),(10.577,1.247,.115,HI),
                    (10.709,1.045,.154,GR),(20.696,1.741,.256,CA),
                    (21.013,1.506,.435,GR),(21.289,1.755,.173,CA),
                    (21.616,1.626,.492,GR),(21.937,1.958,.153,HI),
                    (22.126,2.026,.241,CA),(22.277,1.871,.095,HI)):
        f.box(0,0,z,width+w,w,h,m)
    for i in range(count*7):
        f.box(((i+.5)/(count*7)-.5)*width,.84,21.797,.264,.287,.211,CA)


def _justice(f):
    # Small limestone statuary on the apex. The scale pans are actual dishes.
    f.box(0,0,28.049,1.48,1.37,.481,GR)
    f.box(0,0,28.378,1.179,1.067,.182,CA)
    f.turned(0,0,[(28.461,.487),(28.59,.439),(29.69,.311),
                  (29.92,.259),(30.17,.379),(30.36,.301)],CA,12)
    for k in range(10):
        t=k*T/10
        f.rod((.436*cos(t),.436*sin(t),28.614),(.266*cos(t+.13),.266*sin(t+.13),29.88),
              .048,HI,6)
    f.col(0,.028,30.29,30.652,.137,CA)
    f.ball(0,.061,30.787,.203,.22,.272,HI,12)
    f.ball(0,-.065,30.869,.231,.219,.269,CA,12)
    f.col(0,.08,30.78,30.851,.221,LO,12)
    for a,b in [((-.253,0,30.211),(-.51,.17,29.859)),
                ((-.51,.17,29.859),(-.786,.29,30.492)),
                ((.245,0,30.211),(.467,.132,29.763)),
                ((.467,.132,29.763),(.431,.226,29.39))]:
        f.rod(a,b,.111,CA,8)
        f.ball(*b,.112,.111,.123,HI)
    f.rod((-.786,.29,30.486),(-.786,.29,30.237),.037,BR)
    f.rod((-1.227,.29,30.23),(-.345,.29,30.23),.029,BR)
    for x in (-1.227,-.345):
        for k in range(3):
            a=k*T/3
            f.rod((x,.29,30.23),(x+.162*cos(a),.29+.162*sin(a),29.784),.011,BR,5)
        f.turned(x,.29,[(29.709,.049),(29.784,.175)],BR,9)


def _pediment(g):
    g.group('04_West_pediment')
    f=g.frame(0,18.10)
    f.box(0,0,22.53,28.88,1.807,.46,GR)
    # A real semi-circular fanlight and recessed radial glazing.
    r=2.446
    def pitch(x):
        return 27.72-4.89*abs(x)/14.28
    for side in (-1,1):
        f.loft([[(x*side,y,z) for x,z in ((r,22.76),(14.28,22.76),
                (14.28,pitch(14.28)),(r,pitch(r)))] for y in (-.56,.73)],CA)
        for y,width,h,m,z in ((0,2.03,.354,GR,27.784),(.989,.237,.151,HI,27.855),
                               (.821,.284,.151,CA,27.478)):
            f.line((0,y,z),(side*14.47,y,z-4.94),width,h,m)
        # Stone reliefs are modelled in shallow layers with the fanlight between.
        f.ball(side*5.27,.73,23.458,2.185,.246,.397,GR,12)
        f.line((side*4.94,.864,23.387),(side*3.61,.967,24.261),.43,.78,CA)
        f.ball(side*3.54,.948,24.566,.331,.23,.348,HI,10)
        f.rod((side*4.14,1.039,24.13),(side*4.68,1.179,23.669),.126,HI)
        f.rod((side*4.68,1.179,23.669),(side*5.39,1.053,23.94),.132,HI)
        for j in range(9):
            f.ball(side*(6.59+.522*j),.775,23.167+.125*sin(j),.498,.184,.215,GR)
    for j in range(16):
        a,b=pi*j/16,pi*(j+1)/16
        x,z=r*cos(a),22.76+r*sin(a)
        u,v=r*cos(b),22.76+r*sin(b)
        f.loft([[(x,y,z),(x,y,pitch(x)),(u,y,pitch(u)),(u,y,v)]
                for y in (-.56,.73)],CA)
        f.line((x,.724,z),(u,.724,v),.27,.286,HI)
        f.face([(0,.503,22.76),(u,.503,v),(x,.503,z)],'sqe_darkglass')
        if j%2==0:
            f.line((0,.532,22.76),(x,.532,z),.091,.073,TE)
    f.rod((0,.48,22.812),(0,.687,22.812),.368,CA)
    f.box(0,.821,26.22,1.429,.365,1.375,GR)
    for k in range(5):
        f.box(0,1.05,25.744+k*.23,1.39-.13*k,.222,.091,HI)
    _justice(f)
    for side in (-1,1):
        g.line((0,13.82,27.53),(side*13.79,13.82,22.89),8.73,.193,GR)
        for k in range(12):
            y=9.52+k*.77
            g.rod((0,y,27.638),(side*13.79,y,22.979),.103,CA,7)


def _rolled_tiles(f):
    f.group('05_Pitched_roofs')
    for side in (-1,1):
        x=side*21.17
        for sign in (-1,1):
            f.line((x,0,27.66),(x,sign*14.57,22.711),19.96,.281,RO)
            for j in range(51):
                u=x+(j-25)*.395
                f.rod((u,0,27.811),(u,sign*14.57,22.86),.08,GN,6)
            f.rod((x-9.98,sign*14.54,22.687),(x+9.98,sign*14.54,22.687),.135,BR)
        for wall in (x-9.89,x+9.89):
            f.loft([[(a,y,z) for y,z in ((-14.49,22.306),(14.49,22.306),(0,27.605))]
                    for a in (wall-.16,wall+.16)],GR)
        f.rod((x-10.17,0,27.716),(x+10.17,0,27.716),.247,RO)
        for j in (-1,1):
            cx=x+j*6.02
            f.box(cx,-5.405,25.66,1.88,1.789,6.51,GR)
            f.box(cx,-5.405,28.646,2.14,2.14,.311,CA)
            f.box(cx,-5.405,29.008,1.69,1.68,.467,LO)
            f.box(cx,-5.405,29.331,2.17,2.11,.202,CA)


def _dome(f):
    f.group('06_Drum_and_pinnacles')
    f.box(0,0,23.383,22.677,22.677,2.46,GR)
    f.box(0,0,24.706,23.104,23.104,.366,CA)
    for x in (-10.104,10.104):
        for y in (-10.104,10.104):
            f.box(x,y,25.879,1.739,1.739,1.991,GR)
            f.box(x,y,26.891,2.091,2.091,.226,CA)
            f.turned(x,y,[(27.004,.714),(27.224,.758),(27.407,.486),
                          (27.946,.589),(28.511,.253),(28.721,.12)],CA,10)
            f.ball(x,y,28.826,.196,.196,.203,HI)
    f.col(0,0,24.887,25.24,10.235,CA,32)
    f.col(0,0,25.24,29.861,8.304,LO,32)
    for j in range(24):
        t=j*T/24
        x,y=9.54*cos(t),9.54*sin(t)
        f.turned(x,y,[(25.24,.41),(25.547,.425),(25.653,.311),
                      (29.428,.277),(29.587,.43),(29.798,.437)],CA,10)
        # Radial windows turn individually. The ring between wall and drum is air.
        u=(j+.5)*T/24
        p=f.frame(8.31*cos(u),8.31*sin(u),u-pi/2)
        p.box(0,0,27.422,1.372,.171,3.49,'sqe_darkglass')
        p.box(0,.107,27.422,.069,.088,3.49,TE)
        p.box(0,.123,28.328,1.479,.095,.102,TE)
        p.box(0,0,29.208,1.642,.28,.18,CA)
    f.col(0,0,29.772,30.18,10.187,GR,40)
    f.col(0,0,30.18,30.46,10.311,CA,40)
    f.group('07_Segmented_dome')
    # The 23.0 mPD footprint describes the main cornice. The c. 40 m height
    # above street to the Tudor finial follows the HKU heritage description.
    profile=[(30.46+8.33*sin(j*pi/20),9.846*cos(j*pi/20)) for j in range(10)]
    f.turned(0,0,profile,GR,48)
    for k in range(24):
        t=k*T/24
        for (z,r),(v,u) in zip(profile,profile[1:]):
            f.rod((r*cos(t),r*sin(t),z),(u*cos(t),u*sin(t),v),.098,CA,6)
    for j in (2,4,6,8):
        z,r=profile[j]
        for k in range(48):
            a,b=T*k/48,T*(k+1)/48
            f.line((r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),.086,.084,LO)
    f.group('08_Lantern_and_Tudor_finial')
    f.turned(0,0,[(38.524,1.637),(38.927,1.91),(39.142,1.734),
                  (39.301,1.678)],CA,20)
    f.col(0,0,39.29,41.51,1.047,'sqe_darkglass',16)
    for k in range(8):
        t=T*k/8
        f.turned(1.41*cos(t),1.41*sin(t),
                 [(39.3,.228),(39.493,.19),(41.349,.161),(41.538,.246)],CA,8)
    f.turned(0,0,[(41.498,1.804),(41.741,1.821),(41.964,1.471),
                  (42.307,1.022),(42.422,.574)],CA,24)
    f.turned(0,0,[(42.422,.664),(42.701,.83),(42.863,.72)],BR,16)
    for k in range(8):
        a=T*k/8
        f.rod((.67*cos(a),.67*sin(a),42.84),(.82*cos(a),.82*sin(a),43.176),.083,BR,7)
        f.rod((.82*cos(a),.82*sin(a),43.176),(0,0,43.535),.079,BR,7)
        f.ball(.812*cos(a),.812*sin(a),43.172,.121,.123,.131,BR)
    f.ball(0,0,43.586,.197,.197,.19,BR,12)
    f.col(0,0,43.674,44.10,.057,BR,8)
    f.box(0,0,43.946,.382,.096,.081,BR)


def _court(f):
    f.group('00_Survey_4m4')
    _plinth(f,[(143.82,-439.25),(124.73,-506.91),(87.81,-496.51),
             (91.70,-482.14),(91.89,-481.46),(92.07,-480.84),(106.90,-428.86)],
             4.08,4.4,GR)
    f.group('01_Enclosure_and_verandas')
    f.box(0,0,12.51,60.11,28.02,16.22,GR)
    f.box(0,0,10.485,68.67,36.623,.569,GR)
    f.box(0,0,21.456,68.43,36.43,1.692,GR)
    f.box(0,0,22.643,61.45,28.788,.714,LO)
    for i in (-1,1):
        for j in (-1,1):
            f.box(i*31.679,j*12.61,12.52,3.251,2.776,16.24,LO)
            f.box(i*28.61,j*15.64,12.52,2.78,3.282,16.24,LO)
        f.box(0,i*16.101,10.782,67.41,3.934,.028,'sqe_aisle')
        f.box(i*32.113,0,10.782,3.841,27.981,.028,'sqe_aisle')
    # One end column is shared across perpendicular faces. No doubled corners.
    for x,y,angle,w,count,tag in [
        (0,18.10,0,68.08,14,'West'),(0,-18.10,pi,68.08,14,'East'),
        (34.04,0,-pi/2,36.20,8,'North'),(-34.04,0,pi/2,36.20,8,'South')]:
        f.group('02_Gallery.'+tag)
        _gallery(f.frame(x,y,angle),w,count,tag=='West')
    f.group('03_Jackson_Road_steps')
    for i in range(3):
        f.box(0,20.143-.363*i,4.15+.098*i,17.45,.369,.104,GR)
    for x in (-8.29,8.29):
        f.box(x,19.68,4.574,.806,1.868,.932,CA)
        f.box(x,19.68,5.066,.945,1.958,.124,HI)
        f.col(x,19.68,5.09,7.168,.122,BR)
        f.col(x,19.68,7.158,7.398,.267,BR)
        f.ball(x,19.68,7.66,.251,.251,.349,LT,10)
        f.col(x,19.68,7.959,8.058,.263,BR)
    _pediment(f)
    _rolled_tiles(f)
    _dome(f)


def build(s):
    _materials(s)
    _bank(Part(s,'HSBC',32.1,-536.0,atan2(-17.96,64.63)))
    _court(Part(s,'Court',115.8,-467.9,atan2(67.66,19.09)))
