"""HK2077 / WK.01.ICC — International Commerce Centre and public podium.

Control: 20 outline vertices and +29.4 / +490.0 supplied from the site layer.
Design reference: KPF, ArchDaily 250681 (module proportions and splays),
Building Journal 2011_0517icc (atrium, overlapping glass and corner baffles).
The upper setbacks, individual lites, fit-out and podium circulation are
reconstructions. Ground = 5.0. No photos or projected facade sheets are used.
"""
from math import hypot, sin, cos, pi, tan, radians, atan2

X,Y=102.3,2019.9
BOTTOM,ROOF=29.4,490.
OUTLINE=[(141,2030),(109,2059),(103,2060),(101,2056),(98,2060),
         (90,2058),(63,2028),(62,2021),(66,2018),(62,2015),
         (64,2009),(95,1981),(102,1980),(104,1984),(107,1980),
         (115,1982),(141,2011),(143,2019),(138,2022),(143,2025)]
COATS={
    'sea':      ('#446379',.53,.23,0),
    'gulf':     ('#5c798e',.48,.24,0),
    'glacier':  ('#7894a6',.55,.21,0),
    'air':      ('#8399a5',.56,.26,0),
    'pond':     ('#385365',.43,.26,0),
    'shadow':   ('#233847',.46,.32,0),
    'blind':    ('#889299',.41,.34,0),
    'band':     ('#587282',.68,.34,0),
    'alloy':    ('#b6c4c9',.75,.31,0),
    'trim':     ('#94a6ae',.72,.28,0),
    'core':     ('#34434b',.28,.57,0),
    'gun':      ('#384452',.49,.42,0),
    'apricot':  ('#bd9f75',.28,.28,.27),
    'lamp':     ('#ffe8bb',.1,.32,1.24),
    'lobby':    ('#ddcdb8',.23,.45,.23),
    'hotel':    ('#edc38b',.28,.27,.53),
    'opale':    ('#cdc9b7',.15,.42,.31),
    'mica':     ('#94938f',.11,.65,0),
    'plinth':   ('#a9a698',.1,.58,0),
    'bronze':   ('#816347',.64,.4,0),
    'stone':    ('#cdc5b3',.2,.37,0),
    'wool':     ('#8c6f60',.19,.62,0),
    'foliage':  ('#526637',.02,.81,0),
    'red':      ('#ff453d',.21,.27,1.37)
}

def build(s):
    for k,(col,m,r,e) in COATS.items():
        s.mat('icc_'+k,col,metal=m,rough=r,emit=e)
    s.mat('icc_clear','#9fc1cb',metal=.14,rough=.14,alpha=.32)
    s.mat('icc_frit','#b6d4d8',metal=.31,rough=.22,alpha=.61)
    envelope(s)
    crown(s)
    lobby(s)
    podium(s)
    s.camera('01.ICC_DragonTail',(167.9,2099,31.25),(122,2043,42.1),lens=24)
    s.camera('01.ICC_Street',(42,2027.5,6.83),(74,2029.7,10.8),lens=24)
    s.camera('01.ICC_Reception',(127.92,2037.46,31.08),(111.54,2031.77,32.011),24.3)
    s.camera('01.ICC_Mall',(70.61,2025.09,6.79),(53.24,2011.71,8.18),24)
    s.camera('01.ICC_Outline',(-329,1634,202),(104,2021,237),lens=21)

def group(s,label):s.group('WK.01.ICC.'+label)

def cut(x,y,w,d,r):
    a,b=w*.5,d*.5
    return [(x+u,y+v) for u,v in ((-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r))]

def factor(z):
    # Piecewise-linear interpolation keeps the reveal faces planar between floors.
    profile=[(29.4,1.),(56.,.994),(120.,.973),(245.,.952),(408.,.947),(490.,.944)]
    for (a,p),(b,q) in zip(profile,profile[1:]):
        if z<=b:return p+(q-p)*(z-a)/(b-a)
    return profile[-1][1]

def point(i,z,f=1.):
    x,y=OUTLINE[i%20]
    r=f*factor(z)
    return (X+(x-X)*r,Y+(y-Y)*r,z)

def ring(z,f=1.):
    return [point(i,z,f) for i in range(20)]

def cap(s,z,f,t,up=True):
    # The supplied return corners are concave. Fan from the interior core rather
    # than spanning the notches with a convex polygon extrusion.
    for i in range(20):
        a,b=point(i,z,f),point(i+1,z,f)
        s.face([(X,Y,z),a,b] if up else [(X,Y,z),b,a],t)

class Facade:
    def __init__(self,i):
        self.i=i
        a,b=OUTLINE[i],OUTLINE[(i+1)%20]
        self.d=hypot(b[0]-a[0],b[1]-a[1])
        self.dx=(b[0]-a[0])/self.d
        self.dy=(b[1]-a[1])/self.d
    def p(self,u,z,off=0.):
        x,y,_=point(self.i,z)
        v=u*self.d*factor(z)
        return (x+self.dx*v+self.dy*off,y+self.dy*v-self.dx*off,z)
    def band(self,s,l,r,a,b,near,far,t):
        s.face([self.p(l,a,near),self.p(r,a,near),self.p(r,b,far),self.p(l,b,far)],t)

def envelope(s):
    """Four independently editable curtain walls. Vent slots mark paired service bands."""
    group(s,'Shaft')
    levels=[(43.,396.,84),(396.,479.,20)]
    s.loft([ring(z,.994) for z in (43.,56.,120.,245.,408.,479.)],'icc_shadow',False)
    cap(s,43,.994,'icc_gun',False)
    cap(s,479,.994,'icc_gun')
    facades=[Facade(i) for i in range(20)]
    for side,i in enumerate((0,5,10,15)):
        wall=facades[i]
        tag=['NE','NW','SW','SE'][side]
        group(s,'Curtain.'+tag)
        for k in range(1,5):
            f=facades[i+k]
            m='icc_shadow' if k in (2,3) else ['icc_pond','icc_gulf','icc_sea','icc_pond'][side]
            for lo,hi in [(43,56),(56,120),(120,245),(245,408),(408,479)]:
                f.band(s,0,1,lo,hi,.035,.035,m)
                s.beam(f.p(0,lo,.083),f.p(0,hi,.083),.171,.171,'icc_alloy' if k!=3 else 'icc_band')
        for tier,(lo,hi,count) in enumerate(levels):
            group(s,('Office.' if tier==0 else 'Hotel.')+tag)
            d=(hi-lo)/count
            for floor in range(count):
                a=lo+floor*d
                b=lo+(floor+1)*d
                u=round(wall.d*factor(a)/3)*2
                # A fixed 3 m spandrel spans two nominal 1.5 m glazing modules.
                # Overlap gives each curtain board a real return under the nose.
                slope=tan(radians(8 if a<66 else 6 if a<121 else 5))
                lip=d*slope+.082
                split=a+.86
                root=.082
                delta=lip-.86*slope
                plant=(tier==0 and floor in (17,18,38,39,60,61,82,83)) or (tier==1 and floor in (0,18,19))
                if plant:
                    wall.band(s,0,1,a,b,.15,.12,'icc_shadow')
                    for j in range(6):
                        z=a+(j+.5)*d/6
                        wall.band(s,0,1,z-.072,z+.072,.34,.17,'icc_band')
                    for j in range(1,11):
                        s.beam(wall.p(j/11.,a,.24),wall.p(j/11.,b,.24),.145,.19,'icc_trim')
                else:
                    for j in range(0,u,2):
                        wall.band(s,j/u,(j+2)/u,a,split,lip,delta,'icc_band' if j%6 else 'icc_gulf')
                    for j in range(u):
                        # Adjacent rooms share one tenant and a blind setting.
                        k=(j//(2 if tier else 4)+4*(floor//3)+side*3)%11
                        v=(j//3+side+floor*3)%7
                        if tier:
                            m=['icc_pond','icc_sea','icc_apricot','icc_gulf','icc_pond','icc_hotel','icc_air','icc_glacier','icc_pond','icc_opale','icc_sea'][k]
                        else:
                            m=['icc_sea','icc_gulf','icc_glacier','icc_gulf','icc_pond','icc_pond','icc_air','icc_gulf','icc_sea','icc_sea','icc_gulf'][k]
                            if k==4 and v in (0,1,3) and floor%9<7:m='icc_opale'
                            if k==6 and v==2:m='icc_blind'
                        l,r=j/u,(j+1)/u
                        wall.band(s,l,r,split,b,delta,root,m)
                        e=.024/wall.d
                        wall.band(s,l-e,l+e,a,b,lip+.014,root+.014,'icc_trim')
                    wall.band(s,0,1,a,a,.014,lip,'icc_gun')
                    wall.band(s,0,1,a,a+.073,lip+.014,lip+.014,'icc_alloy')
                    wall.band(s,0,1,split,split+.063,delta+.013,delta+.013,'icc_trim')
                    for j in (0,1):
                        s.beam(wall.p(j,a,lip),wall.p(j,b,root),.138,.132,'icc_alloy')
                # Creased return glazing and horizontal sun baffles at all four re-entrant corners.
                for k in (1,4):
                    f=facades[i+k]
                    f.band(s,0,1,a,a+.66,.13,.13,'icc_band' if not plant else 'icc_gun')
                for k in (2,3):
                    f=facades[i+k]
                    f.band(s,0,1,a+.09,a+.33,.31,.03,'icc_trim')
                p,q=point(i+2,a+.25),point(i+4,a+.25)
                s.beam(p,q,.376,.168,'icc_trim')

def crown(s):
    group(s,'Crown.Parapet')
    # Roof equipment sits behind a horizontal screen. No invented spire.
    s.loft([ring(479,.989),ring(486.9,.989)],'icc_gun',False)
    cap(s,486.9,.989,'icc_core')
    for i in range(20):
        f=Facade(i)
        for j in range(3):
            z=479+j*3.48
            f.band(s,0,1,z,z+3.48,.15,.095,'icc_gulf' if i%5==0 else 'icc_pond')
            f.band(s,0,1,z,z+.23,.198,.195,'icc_band')
        f.band(s,0,1,489.44,490,.25,.235,'icc_alloy')
        f.band(s,0,1,490,490,.235,-1.18,'icc_trim')
        f.band(s,1,0,486.9,490,-1.18,-1.18,'icc_gun')
        n=max(1,round(f.d/1.62))
        for j in range(n):
            s.beam(f.p(j/n,479,.19),f.p(j/n,489.94,.156),.077,.124,'icc_alloy')
    group(s,'Crown.Service')
    for i in (2,7,12,17):
        a,b,_=point(i,489.61,.966)
        s.rod((a,b,487),(a,b,489.64),.17,'icc_alloy',n=8)
        s.ball((a,b,489.76),(.148,.148,.15),'icc_red',n=6)
    s.slab(cut(X,Y,19,17,2.6),486.9,488.65,'icc_band')
    for j in (-1,1):
        for i in range(5):
            a=X+(i-2)*4.1
            b=Y+j*12.15
            s.box((a,b,487.52),(3.61,4.01,1.24),'icc_gun')
            s.rod((a,b,488.14),(a,b,488.45),1.53,'icc_alloy',n=14)
            s.rod((a,b,488.44),(a,b,488.47),1.36,'icc_shadow',n=14)
            for k in range(5):
                r=2*pi*k/5
                s.beam((a,b,488.49),(a+1.24*cos(r),b+1.24*sin(r),488.49),.31,.061,'icc_trim')

def door(s,center,r,base,yaw):
    x,y=center
    for z in (base+.043,base+3.49):
        s.rod((x,y,z-.04),(x,y,z+.04),r+.11,'icc_bronze',n=24)
    s.rod((x,y,base),(x,y,base+3.49),.076,'icc_trim',n=8)
    def edge(a,z):
        return (x+r*cos(yaw+a),y+r*sin(yaw+a),base+z)
    for i in range(4):
        a=.41+pi*i/2
        s.face([(x,y,base+.11),edge(a,.11),edge(a,3.41),(x,y,base+3.41)],'icc_clear')
        s.beam(edge(a,.1),edge(a,3.42),.054,.052,'icc_bronze')
        s.beam((x,y,base+1.1),edge(a,1.1),.033,.036,'icc_trim')
    for k in (0,pi):
        for i in range(9):
            a=k+(i-4.5)*.19
            s.face([edge(a,.12),edge(a+.19,.12),edge(a+.19,3.41),edge(a,3.41)],'icc_clear')
            s.beam(edge(a,3.4),edge(a+.19,3.4),.079,.09,'icc_trim')

def canopy(s,index,distance,width):
    """Curved steel spine with secondary seam bars, glass roof tiles and exposed soffit."""
    f=Facade(index)
    big=index==0
    group(s,'Lobby.DragonTail' if big else 'Lobby.Dropoff')
    # Sweep from the vertical facade, round to horizontal and scallop the corners.
    def P(u,t,dz=0.):
        if big:
            # 3458318302T20090317 describes the taper, not a second solid
            # rising through the public concourse. Honour all four control corners.
            v=(1+u)*.5
            A=(135.468*(1-v)+114.533*v,2034.850*(1-v)+2054.021*v)
            B=(160.800*(1-v)+153.516*v,2076.417*(1-v)+2083.073*v)
            k=1-cos(t*pi/2)
            z=41.4+18.9*(1-t)**2.15+.63*(1-u*u)*t
            return (A[0]+k*(B[0]-A[0]),A[1]+k*(B[1]-A[1]),z+dz)
        z=41.4+11.47*(1-t)**2.15+.52*(1-u*u)*t
        offset=.36+distance*(1-cos(t*pi/2))
        offset-=u*u*(1.69 if big else .96)*t*t
        return f.p(.5+u*width*(1-.126*t)/f.d,z+dz,offset)
    rails=12 if big else 10
    n=15 if big else 11
    for i in range(rails+1):
        u=2*i/rails-1
        v=u+2/rails
        for j in range(n):
            a,b=j/n,(j+1)/n
            if i<rails:
                s.face([P(u,a),P(v,a),P(v,b),P(u,b)],'icc_frit' if big else 'icc_band')
                if j%2==0 or j==n-1:
                    s.beam(P(u,b,-.135),P(v,b,-.135),.17,.18,'icc_alloy')
            if i in (0,rails):
                s.beam(P(u,a,-.54),P(u,b,-.54),.59,1.21,'icc_band')
                s.beam(P(u,a,.073),P(u,b,.073),.62,.12,'icc_alloy')
                s.beam(P(u,a,-1.04),P(u,b,-1.04),.65,.06,'icc_lamp')
            elif i%2==0:
                s.beam(P(u,a,-.34),P(u,b,-.34),.31,.65,'icc_stone')
                if j>n//2 and not j%3:
                    x,y,z=P(u,b,-.692)
                    s.rod((x,y,z-.044),(x,y,z+.042),.138,'icc_lamp',n=8)
            else:
                s.beam(P(u,a,-.063),P(u,b,-.063),.097,.15,'icc_trim')
        if i<rails:
            s.beam(P(u,1,-.48),P(v,1,-.48),.88,1.03,'icc_alloy')
            for j in range(4):
                s.beam(P(u,1,-.23-j*.18),P(v,1,-.23-j*.18),1.01,.065,'icc_trim')
    for j in (-1,1):
        xp,yp,_=P(j,.79)
        foot=(xp-f.dy*3.79,yp+f.dx*3.79,BOTTOM)
        for t in (.61,.84):
            s.rod(foot,P(j,t,-.61),.31,'icc_alloy',n=10)
        s.rod(foot,(foot[0],foot[1],BOTTOM+.32),.71,'icc_trim',n=12)
        for k in range(7):
            a=.22+k*.078
            b=a+.078
            A=P(j,a,-.99); D=P(j,b,-.99)
            s.face([(A[0],A[1],BOTTOM),(D[0],D[1],BOTTOM),D,A],'icc_clear')
            s.beam((A[0],A[1],BOTTOM),A,.13,.17,'icc_trim')

def lobby(s):
    B=s.box
    group(s,'Lobby.Core')
    # Retain the surveyed corner reveals at the actual start elevation.
    s.loft([ring(BOTTOM),ring(BOTTOM+.28)],'icc_stone',False)
    s.loft([ring(42.51),ring(43)],'icc_alloy',False)
    s.slab(cut(X,Y,26,23,3.5),BOTTOM,43,'icc_stone')
    for sx in (-1,1):
        B((X+sx*13.18,Y,35.54),(.41,15.6,12.19),'icc_wool')
        for j in (-1,0,1):
            B((X+sx*13.53,Y+j*4.4,31.23),(.38,3.59,3.66),'icc_bronze')
            B((X+sx*13.73,Y+j*4.4,31.11),(.22,3.05,3.41),'icc_trim')
            B((X+sx*13.86,Y+j*4.4,31.11),(.03,.064,3.4),'icc_gun')
        B((X+sx*13.44,Y,39.91),(.24,15.23,.15),'icc_lamp')
    group(s,'Lobby.Structure')
    for i in (0,5,10,15):
        f=Facade(i)
        for u in (.182,.818):
            foot=f.p(u,BOTTOM,-2.25)
            head=f.p(u,43,-2.25-tan(radians(3))*(43-BOTTOM))
            s.rod(foot,head,1.43,'icc_plinth',n=16)
            s.rod(foot,(foot[0],foot[1],29.77),1.56,'icc_alloy',n=16)
        for j in range(1,5):
            ret=Facade(i+j)
            ret.band(s,0,1,BOTTOM+.3,42.57,.03,.03,'icc_frit')
            s.beam(ret.p(0,BOTTOM),ret.p(0,42.53),.29,.23,'icc_trim')
        bays=16
        for j in range(bays+1):
            t=j/bays
            s.beam(f.p(t,BOTTOM),f.p(t,42.53),.129,.21,'icc_alloy')
            if j==bays:continue
            low=33.4 if 6<=j<10 else BOTTOM+.3
            f.band(s,t,(j+1)/bays,low,42.54,-.09,-.09,'icc_clear')
            for z in (33.4,37.62,41.87):
                s.beam(f.p(t,z),f.p((j+1)/bays,z),.138,.153,'icc_alloy')
                if z>40:
                    s.beam(f.p(t,z,-2.2),f.p((j+1)/bays,z,-2.2),.18,.099,'icc_lamp')
        for u in (.419,.58):
            x,y,_=f.p(u,BOTTOM)
            door(s,(x,y),1.71,BOTTOM+.02,atan2(f.dy,f.dx))
    canopy(s,0,47.7,14.2)
    canopy(s,10,16.74,14.41)
    group(s,'Lobby.Desks')
    for x,y,r in [(114,2034,.741),(84,2011,.741)]:
        B((x,y,29.96),(9.31,1.51,1.12),'icc_wool',yaw=r)
        B((x,y,30.57),(9.56,1.69,.18),'icc_stone',yaw=r)
        for j in (-2.86,0.,2.86):
            a=x+j*cos(r); b=y+j*sin(r)
            B((a,b,30.84),(.115,.23,.44),'icc_trim',yaw=r)
            B((a,b,31.13),(.94,.118,.51),'icc_gun',yaw=r)
    for i in range(20):
        a=i*2*pi/20
        x=122+cos(a)*2.46; y=2036+sin(a)*2.46
        z=38.23+1.21*sin(a*3)
        s.rod((x,y,z),(x,y,43),.015,'icc_bronze',n=5)
        s.rod((x,y,z-.73),(x,y,z),.086,'icc_lamp',n=7)

def escalator(s,x,y,z,rise,direction):
    """Open double escalator between atrium floors, each step has a distinct riser."""
    run=rise*1.747
    for side in (-1,1):
        start=(x,y+side*.98,z-.37)
        end=(x+direction*run,y+side*.98,z+rise-.37)
        s.beam(start,end,1.91,.66,'icc_trim')
        count=round(rise/.179)
        for k in range(count):
            px=x+(k+.5)*direction*run/count
            zz=z+(k+1)*rise/count
            s.box((px,y+side*.98,zz-.111),(run/count+.012,1.53,.222),'icc_gun')
            s.box((px-direction*run/(count*2),y+side*.98,zz),(.037,1.48,.021),'icc_apricot')
    for i in (-1,0,1):
        yy=y+i*1.946
        s.beam((x,yy,z+.46),(x+direction*run,yy,z+rise+.46),.123,.98,'icc_clear')
        s.beam((x,yy,z+1.05),(x+direction*run,yy,z+rise+1.05),.159,.089,'icc_gun')
        for a,b in ((x,z),(x+direction*run,z+rise)):
            s.box((a,yy,b+.53),(.18,.18,1.07),'icc_trim')

def podium(s):
    B=s.box
    group(s,'Elements.Floorplates')
    # Preserve the escalator well through the entire lower concourse.
    deck=cut(109.5,2037.5,127.2,152.4,9.35)
    s.slab(deck,4.92,5.13,'icc_mica')
    top=[5.13,11.19,17.26,23.33,BOTTOM]
    for j,a in enumerate(top[1:]):
        front=2016.48 if j<3 else 2033.16
        back=2038.3
        l,r=52.29,63.19
        s.slab([deck[0],deck[1],deck[2],(173.1,front),(45.9,front),deck[7]],a-.49,a,'icc_stone')
        s.slab([(45.9,back),(173.1,back),deck[3],deck[4],deck[5],deck[6]],a-.49,a,'icc_stone')
        for x1,x2 in ((45.9,l),(r,173.1)):
            B(((x1+x2)/2,(front+back)/2,a-.245),(x2-x1,back-front,.49),'icc_stone')
        for y in (front,back):
            B(((l+r)/2,y,a+.52),(r-l,.094,1.03),'icc_clear')
            B(((l+r)/2,y,a+1.06),(r-l,.131,.086),'icc_alloy')
        for i in range(4):
            if j==3 and i<3:continue
            if i==j or i==j+1:continue
            for x in (l,r):
                B((x,2019.03+i*5.54,a+.51),(.075,5.36,1.03),'icc_clear')
                B((x,2019.03+i*5.54,a+1.06),(.11,5.43,.09),'icc_trim')
    group(s,'Elements.Atrium')
    for j,(a,b) in enumerate(zip(top,top[1:])):
        escalator(s,52.47 if not j%2 else 63.07,2019.05+j*5.56,a+.025,b-a,1 if not j%2 else -1)
    for x in (48.3,67.13,83.4,113.42,140.18,167.4):
        for y in (1971.64,1993,2012.72,2043.94,2066.92,2090,2102):
            s.rod((x,y,5.09),(x,y,29.24),.67,'icc_plinth',n=12)
            s.rod((x,y,5.12),(x,y,5.64),.73,'icc_trim',n=12)
    # The internal retail volume is deep enough for visible shop frontage, bays and fins.
    group(s,'Elements.Retail')
    for i,(a,b) in enumerate(zip(top,top[1:])):
        z=(a+b-.49)*.5
        for k in (-1,1):
            y=2027.21+18.86*k
            for j in range(11):
                x=51.53+j*7.16
                B((x,y+3.5*k,z),(6.94,.33,5.47),['icc_apricot','icc_lobby','icc_wool','icc_opale'][(i+j)%4])
                B((x,y,z+2.01),(7.12,.91,1.12),'icc_bronze' if j%2 else 'icc_gun')
                B((x,y-.49*k,z+1.99),(3.07,.059,.152),'icc_lamp')
                for side in (-1,1):
                    B((x+side*2.21,y,a+2.09),(2.36,.071,4.17),'icc_clear')
                    B((x+side*3.42,y,a+2.14),(.14,.24,4.26),'icc_trim')
                B((x,y-k*2.2,b-.58),(5.86,.211,.18),'icc_lamp')
        B((138.51,2027.24,z),(26.85,36.45,b-a-.55),'icc_wool')
        for j in range(3):
            B((124.82,2019.5+7.21*j,a+1.78),(.53,4.66,3.56),'icc_bronze')
            B((124.46,2019.5+7.21*j,a+1.65),(.27,4.19,3.25),'icc_trim')
    group(s,'Elements.Wrap')
    for a,b in zip(deck,deck[1:]+deck[:1]):
        dx=b[0]-a[0];dy=b[1]-a[1]
        length=hypot(dx,dy)
        n=max(2,round(length/3.06))
        def at(i,z,off=0.):
            return (a[0]+dx*i/n+off*dy/length,a[1]+dy*i/n-off*dx/length,z)
        west=abs(a[0]-45.9)<.01 and abs(b[0]-45.9)<.01
        for i in range(n):
            entry=west and 2017.8<at(i+.5,0)[1]<2037.21
            low=10.52 if entry else 5.12
            s.beam(at(i,low),at(i,29.4),.179,.24,'icc_trim')
            s.face([at(i,low),at(i+1,low),at(i+1,29.4),at(i,29.4)],'icc_clear' if west else 'icc_pond')
            if not west:
                for j,(p,q) in enumerate(zip(top,top[1:])):
                    if (j+i)%5:
                        s.face([at(i+.07,p+.65,.038),at(i+.93,p+.65,.038),at(i+.93,q-1.51,.038),at(i+.07,q-1.51,.038)],'icc_gulf' if (i//4+j)%3 else 'icc_apricot')
        for z in top[1:]:
            s.beam(at(0,z-.48,.11),at(n,z-.48,.11),.51,1.26,'icc_plinth')
            s.beam(at(0,z-.07,.27),at(n,z-.07,.27),.39,.15,'icc_bronze')
        s.beam(at(0,30.57),at(n,30.57),.11,.087,'icc_trim')
        s.face([at(0,29.41),at(n,29.41),at(n,30.54),at(0,30.54)],'icc_clear')
        for i in range(n):
            s.beam(at(i,29.41),at(i,30.57),.075,.1,'icc_alloy')
    group(s,'Elements.WestEntrance')
    for y in (2021.58,2033.45):
        door(s,(46.51,y),1.73,5.14,pi/2)
    for y in (2018.05,2025.14,2029.64,2037.11):
        B((45.94,y,7.72),(.55,.65,5.21),'icc_bronze')
    B((45.91,2027.5,9.58),(.39,19.12,1.88),'icc_gun')
    B((45.64,2027.5,8.64),(.26,19.04,.11),'icc_lamp')
    # Numbered west entrance, geometric blades and soffit lights.
    for j in range(12):
        yy=2006.37+j*3.81
        s.beam((46.31,yy,10.88),(40.36,yy,9.72),.171,.244,'icc_alloy')
        s.rod((45.91,yy,13.35),(40.71,yy,9.79),.044,'icc_trim',n=7)
        if j<11:
            s.face([(40.36,yy,9.72),(46.31,yy,10.88),(46.31,yy+3.81,10.88),(40.36,yy+3.81,9.72)],'icc_frit')
            B((40.36,yy+1.905,9.65),(.177,3.83,.29),'icc_trim')
            B((40.45,yy+1.905,9.49),(.081,3.17,.06),'icc_lamp')
    for yy in (1997.8,2054.3):
        B((43.6,yy,6.24),(2.19,5.02,2.19),'icc_plinth')
        for j in range(3):
            s.ball((43.63,yy+(j-1)*1.34,7.41),(.97,1.07,.71),'icc_foliage',n=8)
    group(s,'Elements.RoofGarden')
    for x,y in [(58,2071),(74,2084),(92,2098),(151,1986),(143,1975),(93,1973)]:
        s.slab(cut(x,y,12.81,5.16,1.33),29.4,30.04,'icc_plinth')
        s.slab(cut(x,y,12.41,4.76,1.26),30.04,30.16,'icc_foliage')
        for dx in (-3.29,3.29):
            s.rod((x+dx,y,30.12),(x+dx,y,33.17),.122,'wood',n=8)
            for j in range(5):
                r=j*2.41+dx
                s.ball((x+dx+.88*cos(r),y+.8*sin(r),33.11+j*.56),(1.18,1.21,1.43),'icc_foliage',n=7)
