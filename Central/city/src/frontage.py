"""Man Cheung Street, +/-110 m. Supplemental architectural geometry in metres.

The shop bays, sloping floor plates, zinc roof, bridge and lobby own their
primary surfaces. This module uses their control lines, not a second facade.
No images, brand marks, generated textures, remote data or new dependencies.

Visual references (observation only, no image content is distributed)
https://commons.wikimedia.org/wiki/File:Man_Cheung_Street_near_Hong_Kong_Station_towards_East.jpg
https://commons.wikimedia.org/wiki/File:Man_Cheung_Street_near_Hong_Kong_Station_towards_West.jpg
https://commons.wikimedia.org/wiki/File:Hong_Kong_Station_near_Man_Cheung_Street.jpg
https://commons.wikimedia.org/wiki/File:Man_Cheung_Street_20-09-2024.jpg
https://commons.wikimedia.org/wiki/File:Man_Cheung_Street_towards_IFC.jpg
https://www.eocengineers.com/projects/apple-ifc-mall-72/

The original commercial interiors, details and skin profiles are an
interpretation fitted to the scene. They are not a survey or construction set.
"""
from math import pi, tau, sin, cos, atan2
from meshkit import Pack, table, norm, add, sub, mul, unit, cross

# New names are deliberately isolated from the palette shared with other packs.
table([
    ('MC_Patina','69736a',.36,.32), ('MC_Ink','24343b',.32,.39),
    ('MC_Cobalt','22527b',.165,.36,0,1,'mirror',.51),
    ('MC_Frit','739099',.28,.22,0,.37,'glass',.39),
    ('MC_Sea','7dadae',.221,.27,0,1,'mirror',.32),
    ('MC_Smoke','486468',.21,.36,0,1,'mirror',.30),
    ('MC_Jade','639994',.19,.27,0,1,'mirror',.37),
    ('MC_Lip','a0c2bb',.25,.28), ('MC_Olive','455249',.43,.25),
    ('MC_Fold','acaba0',.35,.44), ('MC_Ceiling','c6beb0',.36,.30),
    ('MC_Shade','898a80',.34,.40), ('MC_Nickel','c9ccb9',.26,.62),
    ('MC_Satin','989a8d',.36,.53), ('MC_Diffuse','f5d3a0',.43,.18,.49),
    ('MC_Quartz','dfddd3',.44,.13,0,1,'stone'), ('MC_Slate','514a44',.39,.16,0,1,'stone'),
    ('MC_Ceramic','b8805b',.28,.12,0,1,'',.23), ('MC_Algae','24463d',.26,.14,0,1,'',.21),
    ('MC_Flax','b9a98f',.71,.03), ('MC_Leather','924933',.46,.05),
    ('MC_Clay','93482d',.51,.08), ('MC_Night','1d2c38',.54,.07),
    ('MC_Tube','f0f2df',.32,.13,1.17), ('MC_Parchment','edddbc',.49,.13,.11)
])

# Local coordinates match avenue.shop exactly. t points away from the road.
NORTH=(-151.,110.75,21.84,1,42)
SOUTH=(-119.75,110.71,-34.17,-1,37)
LOW,HIGH=-109.966,109.966
SKIP_A,SKIP_B=49.2,74.2
WEST,EAST=76.04,97.8
PIERS=((-93.,9.86),(-15.181,2.37),(45.48,5.6),(75.012,1.54),(109.44,2.87))
ZP=4.115

def _cut(a,b,holes):
    """Subtract solid piers and the automatic-door opening from a span."""
    x=max(a,LOW)
    b=min(b,HIGH)
    for c,d in sorted(holes):
        if c>=b:break
        if d<=x:continue
        if c-x>.11:yield x,c
        x=max(x,d)
    if b-x>.11:yield x,b

def _bands(a,b,count):
    for j in range(count):
        yield a+(b-a)*j/count,a+(b-a)*(j+1)/count

def _batch(world,layer,title,number):
    # Delayed import supports both python avenue.py and import avenue.
    from avenue import along
    return along(world,'MC %02d | '%number+title,layer)

def _skin(m,rows,material,reverse=False,wrap=False):
    n=len(rows[0])
    vertices=[p for row in rows for p in row];tris=[]
    for j in range(len(rows)-1):
        for i in range(n if wrap else n-1):
            a=j*n+i;b=j*n+(i+1)%n
            if reverse:tris.extend(((a,a+n,b+n),(a,b+n,b)))
            else:tris.extend(((a,b,b+n),(a,b+n,a+n)))
    m.add(vertices,tris,material)

def _profile(m,x,y,z,profile,k,n=10,stretch=1.,bore=False):
    """Profile in (elevation,radius), optionally elliptical in the y direction."""
    arc=[(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
    loops=[[(x+u*r,y+v*r*stretch,z+h) for u,v in arc] for h,r in profile]
    _skin(m,loops,k,wrap=True)
    if not bore:
        m.add(loops[-1],[(0,i,i+1) for i in range(1,n-1)],k)
        m.add(loops[0],[(0,i+1,i) for i in range(1,n-1)],k)

def _sweep(m,pts,r,k,n=5):
    out=[];v=None
    for i,p in enumerate(pts):
        t=unit(pts[max(0,i-1)],pts[min(i+1,len(pts)-1)])
        if v is None:v=norm(cross(t,(0,0,1) if abs(t[2])<.84 else (0,1,0)))
        else:v=norm(cross(cross(t,v),t))
        w=cross(t,v)
        out.append([add(p,add(mul(v,r*cos(tau*j/n)),mul(w,r*sin(tau*j/n)))) for j in range(n)])
    _skin(m,out,k,wrap=True)

def _beam(m,x1,x2,y,z,w,h,k):
    m.box(((x1+x2)*.5,y,z),(x2-x1,w,h),k)

def _shell(m,x,y,s,z0,z1,r0,r1,k,arc=1.34,n=10):
    # Front sector only. Winding is corrected for the opposite footway.
    rows=[[(x+r*sin(t),y-s*r*cos(t),z) for t in
           (-arc+2.*arc*i/n for i in range(n+1))] for z,r in ((z0,r0),(z1,r1))]
    _skin(m,rows,k,s<0)

def _fittings(m,i,a,b,v,d):
    """Seating flange, glass return, first reveal, sill and transom shadow."""
    mid=(a+b)*.5
    ty=v-d*.342
    mount='AmberTrim' if i%3==0 else 'MC_Satin'
    if LOW+.40<a<HIGH-.40 and not(d>0 and SKIP_A-.4<a<SKIP_B+.4):
        # The existing drum has r=.309, foot=.334, chrome collars=.320.
        _shell(m,a,ty,d,4.129,4.186,.352,.344,'MC_Slate')
        _shell(m,a,ty,d,4.186,4.208,.344,.336,'MC_Nickel')
        _shell(m,a,ty,d,7.74,8.098,.314,.381,'MC_Fold')
        _shell(m,a,ty,d,8.098,8.158,.381,.382,'MC_Ink')
        for side in [-1,1]:
            angle=side*.962
            m.bar((a+.311*sin(angle),ty-d*.311*cos(angle),4.427),
                  (a+.311*sin(angle),ty-d*.311*cos(angle),7.718),.008,.009,'Iron')
        for z in (4.74,6.817):
            _shell(m,a,ty,d,z,z+.011,.312,.312,'MC_Shade')
    # Separately flashed stone plinth, with a return under the glazed sill.
    _beam(m,a+.299,b-.299,v-.073*d,4.148,.092,.054,'MC_Slate')
    _beam(m,a+.307,b-.307,v-.097*d,4.183,.077,.013,mount)
    _beam(m,a+.310,b-.310,v-.049*d,4.304,.044,.010,'MC_Nickel')
    _beam(m,a+.255,b-.255,v+.147*d,7.551,.182,.041,'MC_Ink')
    _beam(m,a+.267,b-.267,v+.055*d,7.544,.015,.016,mount)
    for j in (1,2,3):
        u=a+(b-a)*j/4
        m.box((u,v-d*.070,5.822),(.026,.021,3.069),'MC_Nickel')
        m.box((u,v+d*.130,5.828),(.051,.138,3.075),'MC_Ink')
        for h in (4.391,7.280):
            m.box((u,v-.089*d,h),(.081,.029,.071),mount)
    if i%4==0:
        # The two handles themselves are furnished by avenue.shop.
        for s in (-1,1):
            u=mid+.135*s
            for z in [4.93,5.89]:
                m.pipe((u,v-.017*d,z),(u,v-.043*d,z),.050,'MC_Nickel',8)
            u=mid+1.498*s
            for h in [4.409,7.233]:
                m.box((u,v-.077*d,h),(.105,.029,.138),mount)
            m.box((mid+s*.715,v-.024*d,5.229),(1.283,.006,.036),'MC_Frit')
            m.box((mid+s*.715,v-.026*d,5.276),(1.283,.006,.008),'MC_Lip')
        m.box((mid,v+.466*d,4.130),(2.806,.842,.021),'MC_Ink')
        for n in range(6):
            m.box((mid,v+d*(.104+n*.138),4.143),(2.72,.026,.006),'MC_Shade')
    # A deep, suspended transom, independent of the warm fascia behind it.
    width=b-a-.724
    mat=('MC_Slate','MC_Night','MC_Algae','Bronze','MC_Satin')[i%5]
    m.box((mid,v-.087*d,7.674),(width,.108,.366),mat)
    m.box((mid,v-.153*d,7.828),(width-.013,.031,.028),mount)
    m.box((mid,v-.147*d,7.493),(width-.052,.023,.022),'MC_Diffuse')
    # A continuous dropped cove under the floor above leaves the rear light slots visible.
    m.box((mid,v+1.426*d,8.246),(width+.32,.477,.126),'MC_Fold')
    m.box((mid,v+1.662*d,8.164),(width+.308,.035,.034),'MC_Diffuse')
    for j in range(3):
        y=v+d*(2.019+j*.671)
        m.box((mid,y,8.311),(width+.338,.068,.050),'MC_Shade')
    if i%3==2:
        for j in range(11):
            x=mid-2.452+j*.49
            m.box((x,v+1.420*d,8.127),(.043,.469,.113),'WoodSilk')

def _canopy(m,i,a,b,v,d):
    """Laminated glass spider node and tensile hanger shoes on existing canopy."""
    step=(b-a)/3.
    def p(x,t,z=0.):return (x,v-d*t,8.106-.039*(t-2.764)+z)
    for j in range(3):
        u=a+j*step
        if u<LOW+.324 or u>HIGH-.324:continue
        if d>0 and (SKIP_A-.361<u<SKIP_B+.361):continue
        # Clamped through four pads, reaching across the central transverse seam.
        t=2.812
        m.pipe(p(u,t,-.240),p(u,t,-.039),.054,'MC_Satin',7)
        m.pipe(p(u,t,-.264),p(u,t,-.230),.069,'MC_Nickel',7)
        for s in (-1,1):
            for f in (-1,1):
                x=u+s*.195;y=t+f*.181
                m.bar(p(u,t,-.205),p(x,y,-.076),.032,.043,'MC_Nickel')
                m.pipe(p(x,y,-.095),p(x,y,.038),.033,'Chrome',6,cap=False)
                m.pipe(p(x,y,.025),p(x,y,.048),.050,'MC_Satin',6)
        end=min(u+step-.044,HIGH)
        if d>0 and u<SKIP_A:end=min(end,SKIP_A-.011)
        if end-u>.132:
            m.bar(p(u+.044,t,-.035),p(end,t,-.035),.030,.022,'GlassEdge')
            m.bar(p(u+.043,5.302,-.054),p(end,5.302,-.054),.051,.026,'MC_Ink')
            m.bar(p(u+.045,.387,-.049),p(end,.387,-.049),.049,.028,'MC_Satin')
    if not (LOW+.328<a<HIGH-.328) or (d>0 and SKIP_A-.33<a<SKIP_B+.33):return
    # Retain the avenue tie line and finish both ends with articulated sockets.
    m.box(p(a,4.975,.061),(.218,.317,.087),'MC_Fold')
    for side in (-1,1):m.box(p(a+side*.068,4.970,.123),(.026,.188,.154),'Steel')
    m.pipe((a-.122,v-d*4.959,8.161),(a+.122,v-d*4.959,8.161),.037,'Chrome',8)
    if 75.27<a<98.23:return
    if -120.29<a< -85.09:
        # West bridge: the existing tie is re-anchored under its crossbeam.
        m.pipe((a,v-1.079*d,9.014),(a,v-.698*d,9.103),.064,'MC_Satin',9,.082)
        m.pipe((a-.146,v-.864*d,9.067),(a+.146,v-.864*d,9.067),.049,'Chrome',10)
        for side in (-1,1):
            m.box((a+.082*side,v-.796*d,9.109),(.031,.222,.169),'MC_Ink')
        return
    m.pipe((a,v-.312*d,10.755),(a,v+.068*d,10.968),.066,'MC_Satin',8,.088)
    m.bar((a,v+d*.027,10.947),(a,v+d*(.742 if d>0 else .347),10.97),.096,.126,'MC_Ink')
    m.pipe((a-.152,v+.076*d,10.960),(a+.152,v+.076*d,10.960),.051,'Chrome',9)


def _satchel(m,x,y,d,z,width,k):
    """A soft, reinforced-shop display prop with tucked gussets and loop handle."""
    rows=[]
    for h,w,t in [(0,.423,.165),(.071,.504,.192),(.491,.464,.155),(.553,.39,.111)]:
        r=[]
        for j in range(12):
            a=tau*(j+.5)/12
            u=cos(a);v=sin(a)
            soft=lambda q: (1 if q>=0 else -1)*abs(q)**.49
            r.append((x+width*w*soft(u),y+width*t*soft(v),
                      z+width*(h-.038*abs(v)**2 if h>.51 else h)))
        rows.append(r)
    _skin(m,rows,k,wrap=True)
    m.add(rows[-1],[(0,j,j+1) for j in range(1,11)],'MC_Night')
    pts=[(x+.21*width*cos(j*pi/7),y-.105*d*width,
          z+width*(.520+.276*sin(j*pi/7))) for j in range(8)]
    _sweep(m,pts,.014,k,5)
    m.box((x,y-d*.171*width,z+width*.418),(width*.152,.016,width*.076),'AmberTrim')
    for s in [-1,1]:
        m.box((x+.21*s*width,y-.137*d*width,z+width*.47),(.022,.024,.066),'Bronze')

def _vase(m,x,y,z,s,colour):
    profile=[(h*s,r*s) for h,r in ((0,.17),(.071,.225),(.314,.289),(.463,.274),
                 (.621,.099),(.71,.091),(.729,.101),(.736,.073),(.650,.062))]
    _profile(m,x,y,z,profile,colour,9,bore=True)
    m.pipe((x,y,z+.641*s),(x,y,z+.648*s),.067*s,'MC_Night',8)

def _plant(m,x,y,z,yaw):
    _profile(m,x,y,z,[(0,.163),(.038,.171),(.343,.239),(.381,.235),(.402,.217)],'MC_Quartz',10)
    m.pipe((x,y,z+.395),(x,y,z+.409),.197,'Earth',9)
    for j in range(9):
        a=yaw+j*2.4
        length=.18+.151*cos(j*1.723)**2
        h=.63+.35*sin(j*3.09+2.011)**2+.067*(j%3)
        if j%2:h-=.129
        r=[]
        for t,w in ((0,.012),(.384,.042),(.75,.067),(.997,.004)):
            k=length*(.186+t*t*.82)
            r.append([(x+k*cos(a)-u*w*sin(a),y+k*sin(a)+u*w*cos(a),
                    z+.401+h*t-.27*k*t-abs(u)*w*.32) for u in (-1,0,1)])
        _skin(m,r,('Sap','Canopy','Green','Deep')[j%4],True)

def _dress(m,i,x,v,d):
    # Existing shop inventory starts 2.38 m behind glass. Keep 1.45 m clear
    # at the pairs of doors. Each trade has a different first metre.
    trade=(i+(0 if d>0 else 2))%5
    side=-1 if ((i//2+d)%3) else 1
    h=ZP+.004
    if trade in (0,2,4):
        u=x+side*1.903
        shelf=v+.835*d
        tall=(.616,.753,.687,.574)[i%4]
        m.box((u,shelf,h+.081),(1.131,.636,.155),'MC_Slate')
        m.box((u,shelf,h+(tall+.153)*.5),(1.240,.702,tall-.153),'MC_Quartz' if trade!=2 else 'WoodSilk')
        m.box((u,shelf,h+tall+.024),(1.271,.728,.048),'MC_Nickel')
        m.box((u,v+d*.480,h+.179),(1.179,.018,.018),'MC_Diffuse')
        top=h+tall+.048
        if trade==4:
            _vase(m,u-.234,shelf,top,.831,'MC_Algae')
            _vase(m,u+.229,shelf-.118*d,top,.558,'MC_Ceramic')
        else:
            _satchel(m,u-.198,shelf,d,top,.563,'MC_Leather' if trade==2 else 'MC_Night')
            _satchel(m,u+.273,shelf+.092*d,d,top,.377,'MC_Algae' if i%3 else 'MC_Clay')
        # Side vignette is layered in front of the deeper cased shelves.
        u=x-side*1.980
        if trade==2:
            m.box((u,v+d*1.31,5.814),(1.064,.094,3.299),'MC_Flax')
            for j in range(8):
                m.box((u-.462+.132*j,v+d*1.241,5.814),(.049,.091,3.282),'WoodSilk')
            _plant(m,u,v+d*.684,h,i)
        else:
            _profile(m,u,v+d*.830,h,[(0,.384),(.090,.391),(.124,.325),(.858,.325),(.884,.344)],
                      'MC_Slate' if i%2 else 'MC_Flax',12)
            _vase(m,u,v+d*.83,h+.884,.71,'White' if trade!=4 else 'MC_Clay')
        # Discreet adjustable spot with a small stepped bezel.
        for s in (-1,1):
            xx=x+s*1.916
            m.pipe((xx,v+1.533*d,8.187),(xx,v+1.533*d,7.901),.013,'Iron',5)
            p=(xx,v+1.531*d,7.918);q=(xx,v+1.394*d,7.660)
            m.pipe(p,q,.067,'MC_Ink',8,.097)
            m.pipe(q,(xx,v+1.384*d,7.641),.077,'MC_Diffuse',8)
    else:
        # Curved low bench ends, with a separate plinth, seat and upholstered back.
        u=x+1.919*side
        y=v+d*.724
        m.box((u,y,h+.170),(1.199,.458,.331),'Walnut')
        m.box((u,y,h+.386),(1.294,.524,.117),'MC_Leather')
        m.box((u,y-.222*d,h+.646),(1.295,.096,.622),'MC_Leather',roll=d*.120)
        for j in range(7):
            xx=u-.55+j*.183
            m.bar((xx,y-.296*d,h+.427),(xx,y-.357*d,h+.913),.012,.016,'Bronze')
        m.box((u,y-.298*d,h+.948),(1.306,.083,.029),'AmberTrim')
        # Printed menus are suggested by raised sheets. No brand names or text.
        u=x-1.932*side;y=v+.708*d
        m.pipe((u,y,h+.003),(u,y,h+.039),.243,'MC_Ink',12,.204)
        m.pipe((u,y,h+.038),(u,y,h+1.222),.029,'AmberTrim',7)
        m.box((u,y,h+1.153),(.519,.050,.653),'Walnut',roll=-d*.15)
        m.box((u,y-d*.030,h+1.158),(.464,.012,.587),'MC_Parchment',roll=-d*.15)
        for j in range(7):
            dh=.21-j*.056
            m.box((u-.035,y+d*(.150*dh-.039),h+1.158+dh),
                  (.306-.026*(j%3),.007,.016 if j==0 else .005),'MC_Slate',roll=-d*.15)
        if i%4:
            _plant(m,x+.883*side,v+d*.932,h,.627*i)
        else:
            _plant(m,x+2.556*side,v+1.064*d,h,.627*i)
        for j in (0,1):
            xx=x+side*(1.597+.564*j);yy=v+d*1.173
            z=6.703+j*.214
            m.pipe((xx,yy,z+.197),(xx,yy,8.340),.008,'Bronze',5)
            _profile(m,xx,yy,z,[(0,.174),(.046,.177),(.142,.138),(.186,.066),(.223,.031)],
                     'MC_Algae' if j else 'AmberTrim',10,bore=True)
            m.pipe((xx,yy,z-.012),(xx,yy,z+.017),.139,'Lightbox',9)
    # Intermittent walnut bays and books behind the existing shelf edges.
    for row in (1,3):
        z=(4.58,5.263,5.98,6.72)[row]+.045
        x0=x+1.764*side*(-1 if row==3 else 1)
        for j in range(6):
            xx=x0-.384+.144*j
            hh=.176+.112*sin(.617*i+j*1.241+row)**2
            yy=v+d*(5.002+.021*sin(j))
            m.box((xx,yy,z+hh*.5),(.123,.192,hh),
                  ('MC_Flax','Walnut','MC_Leather','MC_Olive','MC_Parchment')[(j+i+row)%5])
            if j%3==0:m.box((xx,yy-.099*d,z+hh*.62),(.080,.008,.034),'Paper')

def _shops(world,group,grid):
    start,stop,v,d,n=grid
    gap=(stop-start)/n
    first=7 if d>0 else 2
    for idx,j0 in enumerate(range(first,n,5),1):
        title='IFC' if d>0 else 'HK station'
        lower=_batch(world,group,title+' | shopfront reveals and fittings',idx)
        contents=_batch(world,group,title+' | window vignettes and joinery',idx)
        roof=_batch(world,group,title+' | canopy castings',idx)
        for i in range(j0,min(j0+5,n)):
            a=start+i*gap;b=a+gap
            if d>0 and a<SKIP_B and b>SKIP_A:continue
            if a<LOW or b>HIGH:continue
            if d<0 and i==2:continue
            _fittings(lower,i,a,b,v,d)
            _dress(contents,i,(a+b)*.5,v,d)
            _canopy(roof,i,a,b,v,d)
        lower.done();contents.done();roof.done()


def _incision(m,x,v,z,hinge):
    # Deep stainless point-bearing bracket outside the shaded end wall.
    m.bar((x,v+.326,z),(x,v-.198,z+.039),.095,.132,'MC_Satin')
    m.bar((x,v+.249,z-.228),(x,v-.181,z-.017),.058,.071,'MC_Shade')
    if hinge:
        m.pipe((x-.089,v-.189,z+.016),(x+.089,v-.189,z+.016),.053,'MC_Nickel',8)

def _crown(m,a,b,v):
    # A thin laminated return with a dark inner interlayer, over the top floor.
    w=b-a
    n=max(1,round(w/1.77))
    _beam(m,a,b,v,30.259,.512,.126,'MC_Shade')
    _beam(m,a,b,v-.174,30.386,.185,.142,'MC_Nickel')
    _beam(m,a,b,v-.188,30.482,.087,.037,'MC_Ink')
    _beam(m,a,b,v-.018,31.512,.076,.044,'Steel')
    for p,q in _bands(a,b,n):
        m.quad((p+.010,v,30.404),(q-.010,v,30.404),(q-.010,v,31.508),
               (p+.010,v,31.508),'MC_Frit')
        m.box((p+.023,v-.019,30.984),(.028,.054,1.058),'MC_Lip')
    for j in range(3):
        _beam(m,a,b,v+.671,30.493+j*.084,.076,.040,'Armour')

def _airside(m,a,b):
    """IFC vertical end bays, diffusing spandrels and exposed blade screens."""
    n=max(1,round((b-a)/2.011))
    y=21.142;z0=8.630;top=30.206
    # MCW has a 4.598 m deck, skewed about 3 degrees relative to the
    # bay grid. A full three-bay recess accepts its edge posts and canopy.
    landing=(a< -104. and -99.<b< -97.)
    edge=b-3*(b-a)/n if landing else b
    cap=13.446
    for j,(p,q) in enumerate(_bands(a,b,n)):
        x=.5*(p+q)
        neck=landing and j>=n-3
        first=cap if neck else 8.620
        m.box((p+.024,y-.167,(30.182+first)*.5),(.048,.120,30.182-first),'MC_Nickel')
        for level,z in enumerate((8.67,13.020,17.37,21.72,26.07)):
            high=min(z+4.309,top)
            if neck and not level:continue
            if neck and level==1:z=cap
            mat=['MC_Jade','MC_Sea','MC_Smoke','MC_Sea','MC_Lip'][(level+j//3)%5]
            if level==4 or (j%7==1 and level==0):
                # Closely pitched return ventilation in the penthouse bay.
                for l in range(14):
                    h=z+.114+l*(high-z-.132)/14.
                    m.box((x,y-.035,h),(q-p-.064,.218,.156),'MC_Fold',roll=-.351)
                _beam(m,p+.022,q-.022,y+.120,(z+high)*.5,.051,high-z,'MC_Ink')
            elif (level+j)%4:
                m.quad((p+.031,y,z),(q-.019,y,z),(q-.019,y,high),(p+.031,y,high),mat)
                _beam(m,p+.027,q-.015,y-.053,z+.257,.061,.469,'MC_Fold')
            else:
                m.quad((p+.031,y,z),(q-.019,y,z),(q-.019,y,high),
                       (p+.031,y,high),'MC_Frit')
            _beam(m,p+.034,q-.028,y-.109,high-.068,.131,.086,'MC_Shade')
        for h in (9.014,15.225,21.588,27.704):
            if not (neck and h<cap):_incision(m,x,y,h,j%3==0)
    if landing:
        _beam(m,edge,b,y,9.127,.438,.283,'MC_Satin')
        _beam(m,edge,b,y,8.839,.224,.307,'MC_Shade')
        _beam(m,edge,b,y,13.407,.429,.124,'MC_Nickel')
        _beam(m,edge,b,y-.218,13.472,.038,.113,'MC_Satin')
        for u in (edge+.092,b-.084):
            m.box((u,y,11.255),(.181,.422,4.194),'MC_Quartz')
            m.box((u,y-.232,11.255),(.118,.052,4.194),'MC_Satin')
            m.box((u,y-.264,11.202),(.024,.016,3.849),'MC_Diffuse')
        for u in (-103.389,-99.279):
            m.box((u,y,9.204),(.534,.603,.134),'MC_Ink')
            m.box((u,y,9.113),(.673,.687,.066),'MC_Fold')
            for side in (-1.,1.):
                m.pipe((u+side*.212,y-.348,9.109),(u+side*.212,y-.378,9.109),.028,'Chrome',8)
    # Close the wedge against the rake, with proper profile depth at both ends.
    for s,x in [(-1,a),(1,b)]:
        for i in range(5):
            z=8.628+i*4.31
            yy=21.84+.29*(z-8.48)
            verts=[(x,y,z),(x,yy,z),(x,yy+1.25,z+4.30),(x,y,z+4.30)]
            m.quad(*(verts if s>0 else verts[::-1]),'MC_Slate')
        m.box((x+s*.058,y-.096,19.429),(.088,.177,21.601),'MC_Nickel')
    for j in range(14):
        z=z0+.376+j*1.553
        end=edge if landing and z<cap else b
        _beam(m,a,end,y-.273,z,.107,.086,'MC_Satin')
        _beam(m,a,end,y-.329,z-.026,.027,.023,'MC_Nickel')

def _rake(m,i,a,b):
    """Raking trusses at structural bay centres. Intermediate fins are laminated."""
    gap=b-a
    y=lambda z:21.84+.29*(z-8.48)
    for j in range(3):
        x=a+j*gap/3.
        if any(abs(x-p)<w*.50+.273 for p,w in PIERS):continue
        # First and last deck corners respect existing steel edge beams.
        for deck in range(5):
            z=8.48+4.35*deck
            lo=z+.353;hi=z+4.142
            m.bar((x,y(lo)-.148,lo),(x,y(hi)-.148,hi),
                  .086 if j==0 else .041,.047,'MC_Nickel' if j==0 else 'MC_Satin')
            if j==0:
                # Slim split wishbone on the outboard edge of each primary.
                p=(x,y(z+2.313)-.431,z+2.313)
                m.bar((x,y(lo)-.146,lo),p,.049,.072,'MC_Fold')
                m.bar(p,(x,y(hi)-.146,hi),.049,.072,'MC_Fold')
                m.pipe((x,y(z+2.313)-.088,z+2.313),p,.046,'Steel',6)
                m.pipe((x-.104,p[1],p[2]),(x+.104,p[1],p[2]),.068,'MC_Nickel',8)
            elif deck<3:
                m.quad((x+.012,y(lo)+.074,lo),(x+.012,y(lo)+.44,lo),
                       (x+.012,y(hi)+.414,hi),(x+.012,y(hi)+.073,hi),'MC_Frit')
                m.bar((x+.012,y(lo)+.434,lo),(x+.012,y(hi)+.413,hi),.023,.027,'GlassEdge')
                for t in (.225,.788):
                    h=z+t*4.35
                    m.bar((x,y(h)+.065,h),(x,y(h)+.456,h),.053,.054,'MC_Satin')
    # Exposed ceiling catches and an interior balustrade behind the glazing.
    for deck in range(5):
        z=8.48+4.35*deck;p=a+.130;q=b-.130
        if any(min(q,x+w*.5)-max(p,x-w*.5)>.21 for x,w in PIERS):continue
        _beam(m,p,q,y(z)-.502,z+.082,.042,.108,'MC_Satin')
        _beam(m,p,q,y(z)-.488,z-.050,.066,.061,'MC_Ink')
        if deck==4:continue
        _beam(m,p,q,y(z)+2.691,z+3.984,.264,.123,'MC_Shade')
        _beam(m,p+.196,q-.196,y(z)+2.648,z+3.912,.109,.028,
              'LightCool' if (i+deck)%5 else 'MC_Diffuse')
        if deck<2:
            r=y(z)+1.224
            _beam(m,p,q,r,z+1.319,.074,.067,'MC_Nickel')
            _beam(m,p,q,r,z+.393,.101,.149,'MC_Shade')
            for u,v in _bands(p,q,3):
                m.box((u+.039,r,z+.844),(.047,.044,.876),'MC_Satin')
                m.quad((u+.064,r,z+.479),(v-.011,r,z+.479),
                       (v-.011,r,z+1.288),(u+.064,r,z+1.288),'Clear')
        if (deck+i)%4==0:
            # Spaced timber acoustic fins. Keep the existing furniture silhouettes.
            for j in range(8):
                u=a+.755+j*.668
                m.box((u,y(z)+4.878,z+2.11),(.085,.289,3.277),'WoodSilk',yaw=.34)
            _beam(m,p+.38,q-.38,y(z)+4.612,z+3.861,.039,.032,'MC_Diffuse')

def _ifc(world,group):
    # Distinct raked halls are separated by end-wall louvres, not a random pattern.
    start,stop,v,d,n=NORTH
    pitch=(stop-start)/n;at=lambda i:start+i*pitch
    solid=[(x-w*.5-.142,x+w*.5+.142) for x,w in PIERS]+[(SKIP_A,SKIP_B),(75.38,98.246)]
    screens=[(LOW+.144,-98.18),(-87.809,at(12)),(at(21),-16.679),
             (-11.641,at(24)-.052),(at(30)+.052,42.372),(98.368,107.691)]
    for j,(a,b) in enumerate(screens,1):
        m=_batch(world,group,'IFC | return ventilation and fritted end walls',j)
        if b> -85.08:_airside(m,max(a,-85.16),b)
        m.done()
    for slot,i0 in enumerate(range(7,n,5),1):
        g=_batch(world,group,'IFC | raked truss and mezzanine return',slot)
        m=_batch(world,group,'IFC | coping, jambs and glazed roof rail',slot)
        for i in range(i0,min(n,i0+5)):
            a=at(i);b=at(i+1)
            if min(b,-85.15)>max(a,-120.25):continue
            if a<LOW or b>HIGH:continue
            if not any(min(b,hi)-max(a,lo)>.243 for lo,hi in solid+screens):
                _rake(g,i,a,b)
            for p,q in _cut(a,b,solid):
                if q-p>.684:_crown(m,p+.015,q-.015,27.619)
        for x,w in PIERS:
            if not at(i0)<=x<at(min(n,i0+5)):continue
            # Stone quoins, individually folded into the first reveal.
            for s in (-1,1):
                u=x+s*(w*.5-.041)
                if not LOW+.12<u<HIGH-.12:continue
                m.box((u,21.609,20.520),(.134,.123,24.194),'MC_Quartz')
                m.box((u+s*.084,21.606,20.523),(.013,.076,24.130),'MC_Ink')
            p=max(LOW,x-w*.5+.12);q=min(HIGH,x+w*.5-.12)
            if q-p>.15:
                _beam(m,p,q,21.672,32.546,.455,.193,'MC_Fold')
                for z in (8.62,12.73,16.82,20.91,25.0,29.09):
                    _beam(m,p,q,21.743,z,.074,.102,'MC_Shade')
        g.done();m.done()


def _zinc(world,group):
    """Return of the rolled eaves, and standing seams on the swept sheet.
    Each new seam interpolates between the existing roof generators. A direct
    evaluation of the analytic curve would float above the panel chords.
    """
    def point(u,t):return (u,-33.064-t*29.1,21.495+10.948*sin(t*pi*.803)**1.22+.75*sin(u*.048))
    for idx,start in enumerate(range(4,72,9),1):
        m=_batch(world,group,'Station | rolled eaves and drainage reveals',idx)
        for k in range(start,min(72,start+9)):
            a=-120.+3.2*k;b=min(110.7,a+3.2)
            if b>HIGH:continue
            if min(b,98.54)-max(a,75.31)>.1 or a< -85.29:continue
            p=point(a,0);q=point(b,0)
            # Large continuous elliptical rolled nose with a crisp underside.
            arc=[(-.134,-.244),(.113,-.227),(.293,-.267),(.378,-.383),
                 (.384,-.532),(.318,-.654),(.199,-.719),(.038,-.732),
                 (-.232,-.648),(-.671,-.502),(-1.067,-.458)]
            front=[[add(x,(0,dy,h)) for dy,h in arc] for x in (p,q)]
            _skin(m,front,'MC_Satin',True)
            m.bar(add(p,(0,.361,-.279)),add(q,(0,.361,-.279)),.086,.056,'MC_Nickel')
            m.bar(add(p,(0,.322,-.675)),add(q,(0,.322,-.675)),.027,.030,'MC_Ink')
            m.bar(add(p,(0,-.398,-.614)),add(q,(0,-.398,-.614)),.149,.126,'MC_Shade')
            m.bar(add(p,(0,-.716,-.528)),add(q,(0,-.716,-.528)),.141,.047,'MC_Ink')
            for dx in (.025,1.603):
                z=p[2]+dx*(q[2]-p[2])/(b-a)
                _sweep(m,[(a+dx,p[1]+dy,z+h) for dy,h in arc[1:9]],.013,'Armour',4)
            # Alternate faceted folded ribs and fine creases, with a distinct
            # apron at each foot. The zinc sheets remain the original geometry.
            for f in (.20,.4,.6,.8):
                rows=[]
                for l in range(18):
                    t=l/17.
                    center=add(mul(point(a,t),1-f),mul(point(b,t),f))
                    rows.append([add(center,(-.028,0,.004)),
                                 add(center,(-.009,0,.038)),
                                 add(center,(.012,0,.038)),
                                 add(center,(.024,0,.004))])
                _skin(m,rows,'MC_Fold' if f==.4 else 'MC_Shade',True)
        m.done()

def _bluebay(m,a,b):
    # Short blue pitched lip over the glass canopy on the rail side.
    n=3
    for j,(p,q) in enumerate(_bands(a,b,n)):
        x=.5*(p+q)
        u=p+.022;t=q-.022
        v=-31.673;w=-34.121;z=8.367;h=9.858
        # Folded base and top lips retain the plywood and rubber returns.
        m.quad((u,v,z),(u,w,h),(t,w,h),(t,v,z),'MC_Cobalt')
        m.quad((u,v,z-.072),(t,v,z-.072),(t,w,h-.072),(u,w,h-.072),'MC_Ink')
        m.quad((u,v,z-.073),(u,v,z),(t,v,z),(t,v,z-.073),'MC_Smoke')
        m.bar((p,v+.014,z-.024),(p,w-.012,h-.023),.049,.119,'MC_Satin')
        _beam(m,u,t,v+.011,z-.052,.071,.074,'MC_Nickel')
        _beam(m,u,t,v-.009,z-.144,.121,.098,'MC_Cobalt')
        _beam(m,u,t,w,h+.015,.073,.074,'MC_Ink')
        if not j:
            m.bar((x-.537,-34.207,8.647),(x-.537,-32.024,8.459),.079,.062,'MC_Satin')
            m.bar((x-.537,-33.774,9.311),(x-.537,-33.018,8.551),.054,.051,'MC_Satin')
            _beam(m,x-.643,x+.652,-32.361,8.569,.062,.038,'MC_Diffuse')

def _hall(m,i,a,b):
    """Continuous structural cylinder, spherical joint and forked bearing.
    A large single solar screen interrupts the apparent grid of the ticket hall.
    """
    shade=(4<=i<=11 or 14<=i<=27)
    if 3<=i<=29:_bluebay(m,a,b)
    zcap=21.495+.75*sin(a*.048)-.526
    x=a+.067;v=-33.825
    m.pipe((x,v,8.556),(x,v,zcap),.116,'MC_Nickel',10)
    m.pipe((x,v,zcap-.364),(x,v,zcap+.015),.127,'MC_Satin',10,.284)
    for t in (10.384,12.011,15.614,19.378):
        m.pipe((x,v,t-.083),(x,v,t+.083),.142,'MC_Shade',10)
        m.bar((x,v-.026,t),(x,-34.349,t),.147,.099,'MC_Nickel')
        for s in (-1,1):
            m.bar((x,v-.128,t),(x+s*.717,-34.339,t+.316*s),.034,.068,'MC_Fold')
        m.pipe((x,v+.138,t),(x,v+.162,t),.066,'Chrome',7)
    beamz=21.495+.75*sin(b*.048)-.526
    m.bar((a,-33.929,zcap),(b,-33.929,beamz),.225,.223,'MC_Ink')
    for p,q in _bands(a,b,3):
        # Vertical stainless spider rails with dark green polished glass edges.
        m.box((p+.092,-34.282,15.468),(.052,.096,10.723),'MC_Satin')
        m.box((p+.086,-34.162,15.471),(.020,.145,10.696),'GlassEdge')
        if shade:
            # Frit is segmented in finite panels and set back behind the
            # tension rails. Narrow gaps allow interior light to escape.
            for n,(lo,hi) in enumerate(_bands(12.328,20.158,5)):
                u=p+.144;x=q-.048
                tag='MC_Patina' if (i+n)%5 else 'MC_Olive'
                m.quad((u,-34.014,lo+.046),(u,-34.014,hi-.035),
                       (x,-34.014,hi-.035),(x,-34.014,lo+.046),tag)
                _beam(m,u,x,-33.979,lo+.014,.068,.051,'MC_Ink')
                _beam(m,u,x,-33.953,hi-.018,.039,.024,'MC_Shade')
            m.box((p+.117,-33.973,16.237),(.051,.095,7.917),'MC_Patina')
        else:
            # The open sections retain views of the station gallery.
            m.quad((p+.134,-33.996,18.288),(p+.134,-33.996,19.462),
                   (q-.022,-33.996,19.462),(q-.022,-33.996,18.288),'MC_Frit')
            for z in (11.973,15.592,19.375):
                m.box(((p+q)*.5,-34.174,z),(q-p-.116,.090,.064),'MC_Nickel')
                m.box((p+.09,-34.081,z),(.155,.162,.126),'MC_Fold')
            for z in (9.819,14.172,18.512):
                m.box(((p+q)*.5,-35.474,z),(q-p-.068,.052,.070),'MC_Nickel')
                m.box((p+.080,-35.465,z-.428),(.047,.041,.871),'MC_Fold')
    for z in [11.876,20.197]:
        _beam(m,a+.151,b-.085,-33.999,z,.163,.104,'MC_Shade')
    # The three display-head supports are inside the curtain pocket.
    # A beam at y=-36.65 would intrude into the occupied shop interiors.
    for z in [11.714,15.84,20.034]:
        _beam(m,a+.166,b-.156,-35.773,z,.44,.171,'MC_Ceiling')
        _beam(m,a+.214,b-.214,-35.636,z-.105,.076,.033,'MC_Tube')
    # Broad dark reveal framing the ends of the screen.
    if i in (3,12,13,28):
        x=b-.183 if i in (3,13) else a+.249
        m.box((x,-33.964,16.221),(.184,.214,7.924),'MC_Shade')
        m.box((x,-33.852,16.221),(.060,.018,7.872),'MC_Nickel')

def _station(world,group):
    start,stop,v,d,n=SOUTH
    gap=(stop-start)/n
    for j,i0 in enumerate(range(2,n,5),1):
        m=_batch(world,group,'Station | cable rails, sun screen and folded blue lip',j)
        for i in range(i0,min(i0+5,n)):
            a=start+i*gap;b=a+gap
            if a<LOW or b>HIGH or min(b,98.25)-max(a,75.46)>.10:continue
            if min(b,-85.25)>max(a,-120.22):continue
            if i==2:continue
            _hall(m,i,a,b)
        m.done()
    _zinc(world,group)


def _bridge_wrap(m,side,i0,i1):
    """Asymmetric elevations. West faces the street axis and its brises-soleil.
    The east gallery remains clear, with concealed clamps and a lit retail room.
    """
    x=EAST if side>0 else WEST
    width=1.924
    y0=-35.94+i0*width
    y1=-35.94+i1*width
    for j in range(i0,i1):
        a=-35.94+j*width;b=a+width;y=a+.962
        # 24 clear bays in the source, returning to metal at the abutments.
        if not 4<=j<=27:
            for t in range(19):
                m.box((x+side*.189,y,11.387+t*.717),(.129,width-.025,.152),
                      'MC_Shade',roll=0,pitch=side*.307)
            continue
        for deck,z in enumerate((10.934,15.808,20.682)):
            # An internal reinforcement strip with flush edge fittings. The
            # outer glass here does not carry visible point bolts.
            xi=x-side*.265
            for lo in (.478,3.489):
                m.box((xi,a+.084,z+lo),(.324,.092,.117),'MC_Satin')
            m.box((xi,a+.078,z+1.993),(.304,.029,3.256),'MC_Frit')
            m.box((x-side*.411,a+.078,z+1.989),(.022,.042,3.288),'MC_Lip')
            if side<0:
                # Keep the two merchant galleries open. Frit groups read in
                # continuous areas, never a random scattering of blue panes.
                clear=(8<=j<=12 or 15<=j<=17 or 22<=j<=24)
                opaque=4<=j<=6 or j>=26
                if opaque:
                    for r in range(8):
                        m.box((x-.266,y,z+.561+.397*r),(.146,width-.105,.239),
                              'MC_Shade',pitch=-.247)
                elif not clear or (deck==2 and j not in (16,17)):
                    tint='MC_Sea' if j<15 else 'MC_Jade'
                    xx=x-.225
                    for lo,hi in [(.262,1.945),(2.093,3.537)]:
                        if j in [13,14] and deck==1:continue
                        m.quad((xx,a+.051,z+lo),(xx,a+.051,z+hi),
                               (xx,b-.053,z+hi),(xx,b-.053,z+lo),
                               tint if (lo<1 or deck==0) else 'MC_Frit')
                else:
                    m.box((x-.283,y,z+.642),(.101,width-.110,.612),'MC_Frit')
                if j%2==0:
                    m.bar((x-.057,a,z+1.395),(x-.632,a,z+1.585),.064,.068,'MC_Fold')
                    m.bar((x-.074,a,z+2.891),(x-.612,a,z+2.891),.060,.061,'MC_Nickel')
            else:
                # A pale perimeter light cove reflected in the clear frontage.
                m.box((x-1.025,y,z+3.907),(1.049,width-.019,.092),'MC_Ceiling')
                m.box((x-.731,y,z+3.849),(.126,width-.067,.023),'MC_Tube')
                if j%2==0:m.box((x-.511,a,z+1.359),(.047,.046,2.275),'MC_Shade')
                if 9<=j<=23:
                    m.box((x-.789,y,z+1.153),(.062,width-.010,.055),'MC_Nickel')
                    m.quad((x-.796,a+.013,z+.191),(x-.796,b-.013,z+.191),
                           (x-.796,b-.013,z+1.122),(x-.796,a+.013,z+1.122),'Clear')
        if side<0 and j%2==0:
            m.box((x-.582,a,18.132),(.088,.098,14.622),'MC_Shade')
            m.box((x-.634,a,18.132),(.022,.049,14.622),'MC_Nickel')
    if side<0:
        for r in range(14):
            z=11.425+r*1.006
            m.box((x-.681,(y0+y1)*.5,z),(.132,y1-y0-.010,.079),'MC_Fold')
            m.box((x-.752,(y0+y1)*.5,z+.005),(.015,y1-y0-.018,.025),'MC_Nickel')
    for z,t,dx,k in [(10.077,.179,.277,'MC_Satin'),(10.193,.044,.315,'MC_Ink'),
                      (10.433,.358,.287,'MC_Fold'),(10.736,.169,.370,'MC_Shade'),
                      (25.502,.192,.177,'MC_Shade'),(25.655,.027,.236,'MC_Nickel')]:
        m.box((x+side*dx,(y0+y1)*.5,z),(.174,y1-y0-.015,t),k)
    # The slim rib is outside the load-bearing cladding, leaving a shadow slot.
    for j in range(i0,i1):
        y=-35.94+width*(j+.5)
        m.box((x+side*.362,y,10.436),(.044,width-.012,.295),'MC_Ceiling')
        m.box((x+side*.308,y,9.978),(.221,width-.013,.037),'MC_Ink')

def _gallery(m,i0,i1):
    for j in range(i0,i1):
        if j not in range(1,8):continue
        y=-34.95+j*6.6+3.180
        for level,z in enumerate((10.934,15.808,20.682)):
            # Keep warm display cases clear of columns and existing ceiling bars.
            for x in (92.497,94.489):
                for side in (-1,1):
                    m.box((x,y+.808*side,z+.425),(.636,.087,.823),'WoodSilk')
                    m.box((x,y+.808*side,z+.092),(.659,.092,.114),'MC_Slate')
                m.box((x,y,z+.874),(.798,2.613,.116),'WoodSilk')
                m.box((x,y,z+.951),(.683,2.469,.041),'MC_Flax')
                for n in range(4):
                    b=y-.902+.604*n
                    if level==0:
                        m.box((x,b,z+.997),(.202,.314,.043),'MC_Shade')
                        m.box((x-.066,b,z+1.107),(.027,.217,.247),'MC_Night',pitch=.293)
                        m.box((x-.046,b,z+1.107),(.009,.195,.232),'MC_Smoke',pitch=.293)
                    else:
                        h=.101+.091*cos(n+j)**2
                        m.box((x,b,z+.973+h*.5),(.242,.347,h),
                              ('MC_Leather','MC_Algae','Sand','MC_Flax')[(n+level)%4])
                # Indirect cove over the existing illuminated rows.
                m.box((x,y,z+3.788),(1.236,4.753,.102),'MC_Ceiling')
                for v in (y-.971,y+.971):
                    m.box((x,v,z+3.728),(.908,1.760,.035),'MC_Tube' if level<2 else 'MC_Diffuse')
            # Set-back wall treatments give the west face a second silhouette.
            m.box((82.678,y,z+1.165),(.290,4.570,2.312),'MC_Slate')
            for v in range(9):
                m.box((82.491,y-2.054+v*.511,z+1.258),(.123,.327,1.944),
                      'WoodSilk' if v%3 else 'MC_Diffuse')
            m.box((81.705,y,z+3.637),(1.651,5.801,.047),'MC_Shade')
            m.box((81.019,y,z+3.591),(.127,5.680,.049),'MC_Diffuse')
    # Sculptural ribbon in the central double shop scene. Separate rings at each
    # floor preserve the original structural slab, with no fake stair opening.
    if i0<=5<i1:
        for level,z in enumerate((10.934,15.808)):
            for j in range(24):
                f=j*tau/24.
                x=96.212+.537*cos(f)
                y=-5.20+1.830*sin(f)
                h=z+1.983+.714*sin(f+level*.9)+.217*sin(f*3)
                m.pipe((x,y,h+.257),(x,y,z+3.928),.008,'MC_Satin',4)
                m.pipe((x,y,h-.327),(x,y,h+.267),.044,'AmberTrim',6,.036)
                m.pipe((x,y,h-.349),(x,y,h-.294),.047,'MC_Diffuse',6)

def _soffit(m,i0,i1):
    """Staggered aluminium cassettes between, not across, the lamp channels."""
    for j in range(14):
        x=WEST+.840+j*1.53
        channel=j%4==1
        for k in range(i0,i1):
            y=-33.+4*k
            if channel:
                spans=[(-.741,-.163),(.163,.741)]
            else:
                spans=[(-.741,.741)]
            # Square calcium-silicate panels, 12 mm acoustic reveals.
            for l,r in spans:
                for n in range(2):
                    xx=x+(l+r)/2
                    yy=y+(-1 if n==0 else 1)*.999
                    m.box((xx,yy,9.872),(r-l,1.980,.028),'MC_Ceiling')
                m.box((xx,y,9.867),(r-l-.004,.010,.014),'MC_Shade')
            if channel:
                # The original light emits from z=9.784. Keep that lower face open.
                for s in (-1,1):
                    m.box((x+s*.137,y,9.829),(.048,2.970,.076),'MC_Ink')
                    m.box((x+s*.104,y,9.798),(.024,2.843,.015),'MC_Nickel')
                    m.box((x,y+s*1.465,9.825),(.278,.094,.061),'MC_Ink')
                    m.box((x,y+s*1.752,9.873),(.297,.469,.031),'MC_Ceiling')
            if j in (0,13):
                u=x+(-.768 if j==0 else .768)
                m.box((u,y,9.799),(.078,3.994,.129),'MC_Ink')
                m.box((u,y,9.737),(.088,3.984,.025),'MC_Nickel')
            # Shallow expansion folds are interrupted at the panel boundaries.
            if k%3==1:m.box((x,y-1.985,9.849),(1.497,.032,.053),'MC_Satin')

def _capital(m,u,v):
    # Bearings, flared ribs and drainage behind each existing splayed support.
    m.pipe((u,v,9.338),(u,v,9.407),.939,'MC_Shade',20,.975,False)
    m.pipe((u,v,9.681),(u,v,9.729),1.155,'MC_Nickel',20,1.182,False)
    for j in range(12):
        a=tau*(j+.5)/12
        c,s=cos(a),sin(a)
        m.bar((u+.756*c,v+.756*s,9.071),(u+1.239*c,v+1.239*s,9.809),.042,.054,'MC_Satin')
    # A split shadow arris near the top of the unflared barrel.
    m.pipe((u,v,8.802),(u,v,8.833),.731,'MC_Shade',20,.731,False)
    m.pipe((u,v,8.834),(u,v,8.854),.736,'MC_Nickel',20,.736,False)
    for j in range(8):
        a=tau*j/8
        x=u+.708*cos(a);y=v+.708*sin(a)
        m.pipe((x,y,8.701),(x,y,8.807),.023,'MC_Satin',6)
    for sign in (-1,1):
        m.box((u+sign*1.222,v,9.951),(.084,2.274,.224),'MC_Fold')
        m.box((u+sign*1.258,v,9.894),(.042,2.278,.057),'MC_Ink')
    # Ribbing follows the diameter change of the source column.
    for j in range(4):
        a=(j+.5)*pi*.5
        m.bar((u+.664*cos(a),v+.664*sin(a),4.429),
              (u+.722*cos(a),v+.722*sin(a),8.771),.014,.023,'MC_Shade')

def _bridge(world,group):
    for j,side in enumerate((-1,1)):
        for k in (0,1):
            m=_batch(world,group,'Bridge | '+('screened west elevation' if j==0 else
                      'clear east elevation'),1+k)
            _bridge_wrap(m,side,k*16,k*16+16)
            m.done()
    for i in range(2):
        m=_batch(world,group,'Bridge | recessed shop gallery',i+1)
        _gallery(m,4*i+1,4*i+5)
        m.done()
        m=_batch(world,group,'Bridge | underside coffers and lighting reveals',i+1)
        _soffit(m,i*7,(i+1)*7)
        m.done()
        m=_batch(world,group,'Bridge | tapered capital collars',i+1)
        for v in ((-31.377,-15.66) if i==0 else (0.,17.74)):
            for u in (79.2,94.14):_capital(m,u,v)
        m.done()

def enrich(world:Pack,points):
    """Call once after avenue.bridge, before the avenue manifest and Pack.write.
    Public-space clearance and interactive entrance controls remain unchanged.
    """
    from avenue import F,S,B
    before=(len(world.json),world.nv,world.nf)
    _shops(world,F,NORTH)
    _shops(world,S,SOUTH)
    _ifc(world,F)
    _station(world,S)
    _bridge(world,B)
    after=(len(world.json),world.nv,world.nf)
    delta=tuple(b-a for a,b in zip(before,after))
    assert 150_000<=delta[2]<=450_000,delta
    print('Man Cheung | frontage added',*delta,'meshes / vertices / triangles',flush=True)
    return delta
