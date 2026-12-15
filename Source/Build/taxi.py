import math
from studio import *
# X forward. Right hand drive. All lengths in metres.
R=.311; ax1=1.339;ax2=-1.34
# Monotone cubic sections give continuous reflections across the door skins.
profile=[(-2.304,.592,.801),(-2.295,.658,.829),(-2.268,.731,.852),
         (-2.204,.788,.869),(-2.058,.816,.884),(-1.67,.842,.904),
         (-1.36,.848,.922),(-1.18,.847,.94),(-.64,.842,.94),
         (.18,.84,.926),(.955,.838,.903),(1.32,.845,.87),
         (1.74,.838,.826),(2.067,.811,.788),(2.194,.793,.772),
         (2.261,.747,.754),(2.296,.684,.744),(2.305,.519,.737)]
def interp(x,segment=profile):
    if x<=segment[0][0]:return segment[0][1:]
    if x>=segment[-1][0]:return segment[-1][1:]
    def slope(a,b,j):
        return (b[j]-a[j])/(b[0]-a[0])
    def tangent(i,j):
        if i==0:return slope(segment[0],segment[1],j)
        if i+1==len(segment):return slope(segment[i-1],segment[i],j)
        a,b,c=segment[i-1:i+2];u=slope(a,b,j);v=slope(b,c,j)
        return 2*u*v/(u+v) if u*v>0 else 0.
    for i,(a,b) in enumerate(zip(segment,segment[1:])):
        if x<=b[0]:
            span=b[0]-a[0];t=(x-a[0])/span
            return [(1-t*t*(3-2*t))*a[j]+t*t*(3-2*t)*b[j]+span*t*(1-t)*((1-t)*tangent(i,j)-t*tangent(i+1,j)) for j in range(1,len(a))]
def road(x):return interp(x)[1]
def width(x,z):
    b,h=interp(x)
    def ease(u):u=min(1,max(0,u));return u*u*(3-2*u)
    # Sparkle line above the swage and a convex skin under the handles.
    belly=(1-((z-.571)/.487)**2)*.0102
    shoulder=.0056*exp(-((z-(h-.084))/.026)**2)
    return (b+belly-.008+shoulder-.035*ease((z-h+.087)/.087)
            -.023*ease((.303-z)/.102)-.027*ease((.224-z)/.065))
def bottom(x):
    u=min(abs(x-ax1),abs(x-ax2))
    if u<=.348:return .33+sqrt(max(.348**2-u*u,0))
    if u<.376:return .33-(u-.348)*4.89
    return .193+max(0,abs(x)-1.79)*.123
def patch(m,rows,k,wrap=False,smooth=True):
    w=len(rows[0]);faces=[]
    for j in range(len(rows)-1):
        for i in range(w if wrap else w-1):
            a=j*w+i;b=j*w+(i+1)%w;faces.append((a,b,b+w,a+w))
    m.add([v for a in rows for v in a],faces,k,smooth)
def capped(m,rows,k):
    """Sweep a polygonal closed profile with explicit end faces."""
    w=len(rows[0]);n=len(rows)*w;f=[]
    for j in range(len(rows)-1):
        for i in range(w):
            a=j*w+i;b=j*w+(i+1)%w;f.append((a,b,b+w,a+w))
    f.extend([tuple(range(w-1,-1,-1)),tuple(range(n-w,n))])
    m.add([v for row in rows for v in row],f,k,[True]*(len(f)-2)+[False,False])
def skin(m,sign,x1,x2,top,bot,fill='Red'):
    cuts=[x1,x2]+[p[0] for p in profile if x1<p[0]<x2]
    for base in [ax1,ax2]:
        cuts+=[base+.348*cos(t*pi/42) for t in range(43) if x1<base+.348*cos(t*pi/42)<x2]
        cuts+=[base+j for j in [-.376,.376] if x1<base+j<x2]
    for a,b in zip(profile,profile[1:]):
        if abs(a[0])>2:
            cuts+=[a[0]+(b[0]-a[0])*j/8 for j in range(1,8) if x1<a[0]+(b[0]-a[0])*j/8<x2]
    xs=sorted(set(round(x,6) for x in cuts+[x1+(x2-x1)*i/32 for i in range(33)]))
    def points(x):
        l=bot(x);h=top(x)
        pts=[l,l+.009]+[l+(h-l-.119)*j/9 for j in range(1,10)]+[h-t for t in [.104,.095,.084,.071,.052,.036,.024,.011,0]]
        pts=sorted(set(round(z,6) for z in pts if l<=z<=h+.00001))
        if len(pts)!=20:
            # Keep the ring index stable where the arch nearly meets the shoulder.
            pts=[l+(h-l)*t for t in [0,.02,.08,.15,.22,.29,.36,.43,.50,.57,.64,.69,.74,.79,.84,.89,.93,.96,.984,1.]]
        a=[(x,sign*width(x,z),z) for z in pts]
        return a+[(x,sign*(width(x,h)-.05),h-.008),(x,sign*(width(x,l)-.063),l+.008)]
    capped(m,[points(x) for x in xs],fill)

def _taxi_materials():
    pal.update({
        'Red':('b7071c',.173,.275),'Cherry':('a80c1e',.229,.22),
        'RedDark':('540e1a',.32,.18),'RedLight':('940b12',.143,.19),
        'Clear':('79918d',.122,.18),'PaintedSilver':('d2d4d1',.216,.49),
        'DoorReveal':('35151b',.48,.06),'WindowChrome':('bdc5c6',.194,.79),
        'Taillight':('a60912',.164,.24),'TaillightEdge':('54080e',.165,.27),
        'TailAmber':('c66912',.166,.23),'TailReflect':('bb141b',.137,.37),
        'AmberGlass':('a16326',.159,.34),'PrismWarm':('d28c3a',.187,.33),
        'ReverseLens':('b4ad9d',.159,.46),'PrismSilver':('dadad3',.153,.54),
        'Headlamp':('bfc8c4',.151,.49),'LightEdge':('252724',.214,.32),
        'Refractor':('e1dcd0',.158,.37),'TyreWall':('232522',.615,.02),
        'TyreStamp':('313330',.64,.02),'WheelWell':('1b1d1c',.73,.04),
        'RimPearl':('c2bcae',.286,.577),'WheelShade':('7d7770',.36,.49),
        'Disc':('564e44',.51,.49),'Bumper':('222426',.413,.031),
        'BumperLip':('393b3a',.397,.087),'LensWhite':('e8e6d8',.22,.21),
        'Wiper':('202121',.51,.16),'PlateGold':('f8bc31',.35,.14),
        'BadgeGreen':('0d533f',.41,.05),'Rocker':('910f1e',.267,.23),
        'Moulding':('292a29',.451,.07),'GearCloth':('545757',.72,.0),
        'WarmMirror':('a5bfbe',.083,.88),'MeterRed':('eb5236',.306,.09),'Gunmetal':('455050',.34,.72)})
    for key in ['Red','PaintedSilver','Cherry','Rocker','Taillight','TaillightEdge','TailReflect','TailAmber',
                'PrismWarm','ReverseLens','PrismSilver','Headlamp','Refractor','AmberGlass','WindowChrome']:
        p=material(key).node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat Weight'].default_value=.497 if key in ('Red','PaintedSilver') else .383
        p.inputs['Coat Roughness'].default_value=.102 if key in ('Red','PaintedSilver') else .144
    p=material('Clear').node_tree.nodes.get('Principled BSDF')
    p.inputs['Alpha'].default_value=.363;p.inputs['Transmission Weight'].default_value=.24
    p.inputs['IOR'].default_value=1.474
    p=material('LensWhite').node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(*rgb('e6e3da'),1)
    p.inputs['Emission Strength'].default_value=.29

def tire(x,y,sign,label,r=R,half=.095):
    m=Mesh(label);s=sign
    def polar(t,d,p):
        return x+d*cos(t),y+s*p,r+d*sin(t)
    def lathe(seq,k,n=72,closed=True):
        # Circumferential welding gives a single smooth contour on the tyre.
        v=[polar(tau*i/n,d,p) for i in range(n) for d,p in seq]
        w=len(seq);f=[]
        for i in range(n):
            for j in range(w if closed else w-1):
                a=i*w+j;b=i*w+(j+1)%w
                f.append((a,b,(b+w)%len(v),(a+w)%len(v)))
        m.add(v,f,k,True)
    def disc(d,p0,p1,k,n=56):
        m.tube((x,y+s*p0,r),(x,y+s*p1,r),d,k,n)
    def ring(d,p,a,k,n=64):
        lathe([(d+a*cos(tau*j/8),p+a*sin(tau*j/8)) for j in range(8)],k,n)
    lathe([(.165,-.069),(.184,-.091),(.215,-.099),(.246,-.098),(.27,-.093),
           (.289,-.086),(.303,-.073),(.308,-.063),(.308,.063),(.303,.073),
           (.29,.086),(.27,.093),(.254,.097),(.227,.0995),(.211,.099),
           (.197,.094),(.187,.087),(.177,.081),(.165,.059)],'TyreWall')
    for p,d in [(.079,.298),(.093,.273),(.098,.25),(.1,.225),(.098,.21),(.095,.2)]:
        ring(d,p,.00091,'TyreStamp')
    # Recessed longitudinal grooves and staggered, diagonally cut tread bands.
    for a in range(56):
        t=tau*a/56
        for j,(u,v) in enumerate([(-.083,-.058),(-.055,-.022),(-.018,.018),(.022,.055),(.058,.083)]):
            offset=.009*(j%2)
            def layer(p):
                h= .31095-.012*max(0,(abs(p)-.061)/.024)**1.5
                t0=t+offset+.741*abs(p)
                return [polar(t0,h-.007,p),polar(t0,h-.001,p),polar(t0+.012,h,p),
                        polar(t0+.081,h,p),polar(t0+.092,h-.001,p),polar(t0+.092,h-.007,p)]
            capped(m,[layer(u),layer((u+v)/2),layer(v)],'Rubber')
        if a%7!=0:
            p=.09821;t=tau*a/56
            m.tube(polar(t,.24,p),polar(t+.029,.253,p-.0006),.00091,'TyreStamp',5)
    disc(.071,-.083,.056,'Graphite');disc(.165,-.043,.049,'WheelWell')
    disc(.136,.043,.057,'Disc');disc(.118,.052,.06,'Graphite')
    for rad,p in [(.121,.058),(.128,.058),(.135,.057)]:
        ring(rad,p,.00081,'WheelShade')
    lathe([(.173,-.091),(.184,-.089),(.189,-.084),(.188,.082),(.192,.087),
           (.192,.092),(.187,.097),(.169,.097),(.166,.093),(.169,.085)],'Steel')
    # Dished five-hole wheel. The cutouts are actual openings, with a rolled
    # back edge and view through to the brake rotor rather than dark stickers.
    lathe([(.152,.078),(.157,.088),(.168,.095),(.176,.096),
           (.18,.099),(.183,.101),(.187,.098),(.188,.092),(.183,.087),(.169,.076)],'RimPearl')
    ring(.184,.1,.0019,'WindowChrome');ring(.191,.093,.0027,'WheelShade')
    for j in range(5):
        angle=tau*j/5+.115
        seq=[(.064,.103,.0),(.075,.104,.0),(.083,.104,.0),(.087,.103,.084),(.092,.1,.151),
             (.104,.095,.24),(.125,.089,.289),(.145,.086,.307),(.153,.086,.27),
             (.158,.088,.207),(.162,.09,.14),(.165,.092,0)]
        rows=[]
        for rad,p,notch in seq:
            rows.append([polar(angle+(pi/5-notch)*q,rad,p+.0041*(1-q*q))
                         for q in np.linspace(-1,1,13)])
        patch(m,rows,'RimPearl')
        for sign2 in (0,-1):
            verts=[]
            for row in rows[2:]:
                q=row[sign2]
                verts.append([q,(q[0],q[1]-.0024*s,q[2]),(q[0],q[1]-.012*s,q[2])])
            patch(m,verts,'WheelShade')
        q=polar(angle,.048,.106)
        m.tube(q,(q[0],q[1]+s*.004,q[2]),.01,'WheelShade',10)
        m.tube((q[0],q[1]+s*.004,q[2]),(q[0],q[1]+s*.011,q[2]),.0083,'Rim',6)
    disc(.081,.064,.101,'RimPearl')
    disc(.069,.093,.106,'RimPearl');ring(.068,.106,.0022,'WheelShade')
    ring(.023,.108,.0022,'Chrome',36);disc(.019,.103,.107,'WheelShade')
    for a in [0.,pi/3,tau/3]:
        m.tube(polar(a,.017,.109),polar(a+pi,.017,.109),.0017,'RimPearl',6)
    m.tube(polar(1.84,.161,.078),polar(1.84,.155,.105),.0042,'Seal',8)
    return m.finish(0,pivot=(x,y,r))
def label3(name,word,pos,height,k,yaw=0,typ=None,thick=.001):
    return text3(name,word,pos,height,k,(pi*.5,0,yaw),typ,thick)


from functools import lru_cache
@lru_cache(maxsize=8192)
def _station(s,absy):
    """Invert the real body envelope. Lamp casings come back around each flank."""
    lo,hi=1.918,(2.305 if s>0 else 2.304)
    if width(s*hi,.612)>=absy:return hi
    for _ in range(19):
        t=(lo+hi)*.5
        if width(s*t,.612)>=absy:lo=t
        else:hi=t
    return (lo+hi)*.5
def _lamps(m,trim,front,side):
    e=1 if front else -1
    def point(u,v,b=0.):
        # Shape the outer corner, limiting lens wrap as it meets the deck lid.
        if front:
            z=.446+.286*v+.0025*sin(pi*u)
            y=.39+.429*u-.014*u*v*v+.01*v
            face=.013+.007*sin(pi*v)+.004*sin(pi*u)
        else:
            z=.441+.352*v-.0025*u+.0011*sin(pi*v)
            y=.543+.267*u+.011*v-.017*v*v-.112*u*max(0,(v-.487)/.513)**2.85
            face=.015+.004*sin(pi*v)+.003*sin(pi*u)
        # A normal offset at the outermost flank prevents radial seams.
        normal= min(1.,max(0.,(y-.685)/.126))
        normal=normal*normal*(3-2*normal)
        x=_station(e,round(y,6))+face*(1-.81*normal)+b*(1-.89*normal)
        return (e*x,side*(y+normal*(face*.28+b)),z)
    def field(u0,u1,v0,v1,col,relief,nx=23,ny=9):
        rows=[]
        for v in np.linspace(v0,v1,ny+1):
            rows.append([point(float(u),float(v),relief) for u in np.linspace(u0,u1,nx+1)])
        patch(m,rows,col)
    def line(points,r,col):
        trim.path(points,r,col,7)
    def upright(u,v0,v1,b,r,col):
        line([point(float(u),float(t),b) for t in np.linspace(v0,v1,12)],r,col)
    def across(v,u0,u1,b,r,col):
        line([point(float(t),float(v),b) for t in np.linspace(u0,u1,25)],r,col)
    field(0.,1.,0.,1.,'LightEdge',.0001,36,18)
    # Rubber reveal and a return flange close the lamp body against coachwork.
    for u in [0.,1.]:
        sidewall=[]
        for v in np.linspace(0.,1.,22):
            p=point(u,float(v),0.)
            sidewall.append([p,(p[0]-e*.022,p[1]-side*.026,p[2])])
        patch(m,sidewall,'LightEdge')
        upright(u,0.,1.,.0021,.0043,'LightEdge')
    for v in [0.,1.]:
        cap=[]
        for u in np.linspace(0.,1.,36):
            p=point(float(u),v,0.)
            cap.append([p,(p[0]-e*.026,p[1]-side*.005,p[2])])
        patch(m,cap,'LightEdge')
        across(v,0.,1.,.0017,.0041,'LightEdge')
    if front:
        field(.019,.773,.038,.958,'Headlamp',.0038,32,8)
        # Scalloped reflector cups with horizontal prism features.
        for u0,u1 in [(.038,.412),(.418,.756)]:
            for v0,v1,k in [(.053,.182,'PrismSilver'),(.19,.343,'ReverseLens'),(.349,.49,'PrismSilver'),
                            (.496,.811,'Refractor'),(.818,.938,'Headlamp')]:
                field(u0,u1,v0,v1,k,.0043,12,2)
        for u in np.linspace(.056,.748,32):
            upright(u,.082,.935,.0056,.00093,'Headlamp')
        for v in (.113,.173,.397,.651,.849,.923):
            across(v,.026,.766,.0057,.0009,'PrismSilver')
        for u in (.023,.767):
            upright(u,.053,.95,.0054,.0034,'WindowChrome')
        field(.797,.979,.04,.946,'AmberGlass',.0037,12,8)
        field(.813,.965,.284,.634,'TailAmber',.0041,11,4)
        for u in np.linspace(.811,.972,10):
            upright(u,.073,.916,.005,.00114,'PrismWarm')
        for v in np.linspace(.116,.902,10):
            across(v,.802,.971,.0055,.00087,'AmberGlass')
    else:
        for v0,v1,k,glint,groove in [(.032,.42,'Taillight','TailReflect','TaillightEdge'),
                                    (.451,.62,'ReverseLens','PrismSilver','LightEdge'),
                                    (.647,.964,'TailAmber','PrismWarm','AmberGlass')]:
            field(.029,.974,v0,v1,k,.0039,29,10)
            for j,v in enumerate(np.linspace(v0+.018,v1-.018,4 if v0>.44 else 7)):
                across(v,.03,.973,.0048,.00124,glint if j%2==0 else groove)
            for u in np.linspace(.044,.954,23):
                upright(u,v0+.01,v1-.008,.0053,.00091,glint)
        across(.132,.059,.922,.0066,.0027,'TailReflect')
        for v in (.024,.431,.636,.972):
            across(v,.009,.992,.0034,.00237,'LightEdge')

def _curved_ends(body,edge,bump,f,l):
    # The long, high crease of the rear panel flows into a recessed plate well.
    ys=[-.557,-.553,-.529,-.474,-.426,-.351,-.262,-.236,-.217,-.206,-.193,-.177,-.168,-.132,-.09,0.]
    ys=ys+[-v for v in ys[-2::-1]]
    def ease(t):t=max(0,min(t,1));return t*t*(3-2*t)
    def deckface(y,z):
        dy=ease((.228-abs(y))/.044)
        dz=ease((z-.483)/.038)*ease((.736-z)/.033)
        k=(z-.441)/.362
        return -2.304+.034*dy*dz-.009*(1-(y/.567)**2)*sin(pi*k)-.003*z
    zs=[.409,.43,.444,.456,.469,.483,.491,.5,.508,.517,.527,.557,.599,.634,.689,.701,.711,.721,.73,.74,.754,.77,.781,.793,.798]
    rows=[]
    for z in zs:
        rows.append([(deckface(y,z),y,z+.023*ease((z-.765)/.039)*(1-(y/.557)**2)) for y in ys])
    # Finish at exactly the same crown as the lid.
    rows.append([(-2.303,y,.802+.025*(1-(y/.557)**2)) for y in ys])
    patch(body,rows,'Red')
    edge.path([(deckface(y,.463)-.001,y,.462) for y in ys],.0026,'Cherry',6)
    for sy in (-1,1):
        edge.path([(deckface(sy*.539,z)-.003,sy*(.539+.007*(z-.444)),z) for z in zs[2:]],
                  .0038,'DoorReveal',6)
        _lamps(l,edge,False,sy)
        _lamps(l,edge,True,sy)
    # Concealed inner end wall and shaped brow at the bonnet lip.
    patch(body,[[(2.287,y,z) for y in np.linspace(-.454,.454,13)] for z in (.234,.45,.68,.732)],'WheelWell')
    # Pressed bumpers are swept continuously around both corners, with a
    # fine seam separating the energy absorber and the body-colour valance.
    for s in (-1,1):
        a=2.366 if s<0 else 2.369
        feed=[(.844,2.038),(.845,2.052),(.846,2.106),(.844,2.148),
              (.839,2.193),(.827,2.242),(.809,2.279),(.784,2.306),
              (.751,2.331),(.708,2.346),(.658,2.354),(.552,a-.007),
              (.394,a-.004),(.233,a-.002),(.102,a-.0005),(0.,a)]
        feed=[(-y,x) for y,x in feed[:-1]]+list(reversed(feed))
        def sweep(contour,col,m):
            rings=[]
            for j,(y,x) in enumerate(feed):
                p,q=feed[max(0,j-1)]
                t,u=feed[min(len(feed)-1,j+1)]
                n=V((t-p,q-u)).normalized()
                rings.append([(s*(x+n.x*dx),y+n.y*dx,z) for dx,z in contour])
            capped(m,rings,col)
            return rings
        shell=sweep([(-.12,.268),(-.041,.267),(-.019,.268),(-.009,.272),(-.004,.28),
                     (-.001,.291),(.002,.368),(.001,.376),(-.001,.383),(-.003,.386),
                     (-.001,.391),(-.002,.407),(-.004,.42),(-.009,.428),(-.017,.435),
                     (-.038,.441),(-.062,.442),(-.131,.439)],'Bumper',bump)
        for ix,r,k in [(9,.0023,'Black'),(13,.0022,'BumperLip'),(16,.0017,'Seal')]:
            bump.path([row[ix] for row in shell],r,k,7)
        apron=sweep([(-.15,.179),(-.123,.178),(-.103,.178),(-.088,.181),(-.064,.19),
                     (-.034,.207),(-.021,.224),(-.017,.246),(-.018,.261),
                     (-.025,.265),(-.047,.267),(-.111,.268)],'Red',bump)
        bump.path([row[4] for row in apron],.0023,'Cherry',7)
        for v in (-1,1):
            edge.path([(s*2.039,v*.833,.234),(s*2.039,v*.844,.268),
                       (s*2.039,v*.845,.412),(s*2.039,v*.834,.435)],.002,'DoorReveal',7)
        # License numbers and through-fixings. Front is externally mounted.
        x=s*(2.375 if s>0 else 2.2825)
        z=.324 if s>0 else .612
        f.box((x,0,z),(.012,.338,.204),'Moulding')
        f.box((x+s*.007,0,z),(.004,.324,.193),'LensWhite' if s>0 else 'PlateGold')
        for y in [-.134,.134]:
            f.tube((x,y,z+.068),(x+s*.012,y,z+.068),.0054,'Rim',10)
            f.tube((x,y,z-.069),(x+s*.012,y,z-.069),.0054,'Rim',10)
        for h,t in [(.039,'HK'),(-.042,'0729')]:
            label3('Plate_Inscription',t,(x+s*.0106,0,z+h),.103 if h>0 else .109,'Black',s*pi*.5)
    # Chrome boot finger pull with downward-facing plate illumination.
    f.box((-2.314,0,.74),(.023,.379,.031),'WindowChrome')
    f.box((-2.315,0,.724),(.017,.351,.009),'DoorReveal')
    for y in (-.106,.106):f.box((-2.314,y,.718),(.016,.064,.009),'LensWhite')
    f.tube((-2.307,0,.778),(-2.321,0,.778),.027,'Moulding',28)
    f.ring((-2.322,0,.778),(1,0,0),.028,.0033,'Chrome',32,7)
    f.tube((-2.323,-.019,.786),(-2.323,.019,.786),.0031,'Rim',7)
    f.tube((-2.323,0,.786),(-2.323,0,.762),.0031,'Rim',7)
    # Rounded green passenger-capacity medallion, plus restrained original trim.
    for yy,col,rad,depth in [(.353,'Pearl',.112,.0016),(.353,'BadgeGreen',.107,.003)]:
        arc=[(yy+rad*cos(t),.536+rad*sin(t)) for t in np.linspace(0,pi,28)]
        f.prism([(yy-rad,.517),(yy+rad,.517)]+arc,-2.3148-depth,-2.3148-depth+.0012,col,axis=0)
    label3('Capacity_5','5',(-2.319,.353,.597),.088,'Pearl',-pi*.5)
    label3('Capacity_Seats','SEATS',(-2.319,.353,.544),.036,'Pearl',-pi*.5)
    label3('SaloonMark','HARBOUR',(-2.316,-.378,.744),.042,'WindowChrome',-pi*.5)
    # Recessed radiator. Radiused ribs curve toward the front corner lamps.
    f.box((2.302,0,.585),(.032,.799,.294),'LightEdge')
    def grid(y,z,p):return (2.319+p-.008*(y/.401)**2,y,z+.0061*(1-(y/.401)**2))
    for j in range(11):
        row=[grid(y,.464+j*.023,.004) for y in np.linspace(-.397,.397,21)]
        edge.path(row,.0043,'Graphite',8)
    for z,w in [(.444,.007),(.719,.012),(.731,.007)]:
        edge.path([grid(y,z,.0058) for y in np.linspace(-.404,.404,21)],w,'WindowChrome',9)
    for sy in (-1,1):
        edge.path([grid(sy*(.392+.006*t),.448+t*.273,.003) for t in np.linspace(0,1,8)],.0078,'WindowChrome',8)
        f.box((2.334,sy*.605,.235),(.014,.188,.06),'LightEdge')
        f.box((2.342,sy*.604,.235),(.009,.166,.044),'AmberGlass')
        for j in range(7):
            f.box((2.347,sy*(.542+.021*j),.235),(.002,.002,.034),'PrismWarm')
    f.box((2.34,0,.235),(.018,.904,.067),'LightEdge')
    f.box((2.351,0,.236),(.005,.897,.007),'Graphite')
    f.ring((2.336,0,.592),(1,0,0),.049,.0058,'Rim',36,8)
    f.tube((2.336,0,.558),(2.336,0,.622),.0048,'Silver',8)
    f.tube((2.336,-.028,.622),(2.336,.028,.622),.0048,'Silver',8)


def _roof_and_glass(body,pillars,trim,glass,edge):
    # Deck lids share each station with the side skins. Cowl and rear shelf
    # disappear below the rubber, avoiding any holes at the glass corners.
    for x1,x2 in [(-2.304,-1.376),(.933,2.305)]:
        rows=[]
        xs=sorted(set([x1+(x2-x1)*i/58 for i in range(59)]+[p[0] for p in profile if x1<p[0]<x2]))
        for x in xs:
            h=road(x);w=width(x,h)
            rows.append([(x,t*w,h+.025*(1-t*t)+.0058*exp(-((abs(t)-.783)*23)**2))
                         for t in [i/24 for i in range(-24,25)]])
        patch(body,rows,'Red')
        for i in (4,44):
            trim.path([row[i] for row in rows],.0029,'DoorReveal',7)
            trim.path([(row[i][0],row[i][1]+(.006 if i>24 else -.006),row[i][2]-.0005) for row in rows],
                      .0017,'Cherry',6)
        if x1<0:
            # Rear tonneau tray, integral upper brake lamp, and antenna.
            body.box((-1.286,0,.904),(.314,1.485,.059),'GearCloth')
            trim.box((-1.314,0,.962),(.088,.309,.037),'Wiper')
            trim.box((-1.36,0,.966),(.009,.271,.021),'Taillight')
            trim.cyl(-1.582,.513,.929,.029,.036,'Wiper',18,.022)
            trim.cyl(-1.582,.513,.955,.018,.023,'Black',13,.011)
            trim.tube((-1.582,.513,.96),(-1.653,.513,1.369),.0041,'Wiper',9,.0029)
        else:
            trim.box((.965,0,.901),(.158,1.446,.046),'Wiper')
            for j in range(27):
                trim.box((.966,(j-13)*.046,.923),(.088,.031,.005),'LightEdge')
    def roof(t,q):
        u=2*t-1
        return (-.97+1.373*t,q*(.676-.026*u**4),1.466-.026*u**4+.041*(1-q*q))
    xs=[i/32. for i in range(33)]
    cover=[[roof(t,q) for q in np.linspace(-1,1,35)] for t in xs]
    patch(pillars,cover,'PaintedSilver')
    for side in [-1,1]:
        lip=[]
        for t in xs:
            x,y,z=roof(t,side)
            lip.append([(x,y,z),(x,y+.006*side,z-.002),(x,y+.012*side,z-.008),
                        (x,y+.016*side,z-.016),(x,y+.017*side,z-.026),
                        (x,y-.038*side,z-.036),(x,y-.039*side,z-.014)])
        capped(pillars,lip,'PaintedSilver')
        trim.path([r[4] for r in lip],.0046,'WindowChrome',8)
        trim.path([(x,y,z-.005) for x,y,z in [r[4] for r in lip]],.0041,'Seal',7)
        # Pressed B pillar with rubber-covered forward and rear channels.
        rail=[]
        for t in np.linspace(0,1,17):
            z=.914+.524*t;y=side*(.797-.109*t);x=-.113+.013*t
            rail.append([(x+dx,y+side*dy,z) for dx,dy in [
                (-.056,-.058),(-.058,-.009),(-.052,.005),(-.037,.008),
                (.027,.008),(.043,.005),(.045,-.013),(.039,-.052)]])
        capped(pillars,rail,'PaintedSilver')
        for i in (1,6):trim.path([r[i] for r in rail],.005,'Seal',7)
    def screen(e,t,q):
        front=e>0
        x0,x1=(.982,.403) if front else (-1.428,-.97)
        z0=.906 if front else .925
        w=(.738 if front else .721)*(1-t)+.61*t
        twist=.053*sin(pi*t)*.44
        dx=(.044*(1-t)+twist)*(1-q*q)
        return x0+(x1-x0)*t+e*dx,w*q,z0+(1.44-z0)*t+(.025+.016*t)*(1-q*q)
    for e in (-1,1):
        rows=[[screen(e,t,q) for q in np.linspace(-1,1,39)] for t in np.linspace(0.,1.,21)]
        patch(glass,rows,'Clear')
        for i in [0,-1]:
            trim.path(rows[i],.0105 if i else .0131,'Seal',9)
        # The crown transitions into a partly concealed silver return under glass.
        head=[[(x,y,z),(x+.007*e,y,z-.004),(x+.009*e,y,z-.012),
               (x-.017*e,y,z-.027),(x-.025*e,y,z-.014)] for x,y,z in rows[-1]]
        capped(pillars,head,'PaintedSilver')
        for s in (-1,1):
            # Each column is a compound-curved, closed stamped shell.
            # The broad C-pillar flows into quarter panel and rear window frame.
            cross=[]
            for t in np.linspace(0.,1.,29):
                a=screen(e,t,s);z=a[2]
                if e>0:
                    sx=.907-.523*t
                    sy=.799-.126*t
                else:
                    sx=-1.038+.267*t-.039*sin(pi*t)
                    sy=.8-.125*t
                sz=z+(.011 if e>0 else .014)*(1-t)+.005*t
                midx=a[0]+(sx-a[0])*(.535 if e>0 else .184)
                over=.004 if e>0 else .009
                seq=[]
                for u in np.linspace(0,1,14):
                    x=(1-u)**2*a[0]+2*u*(1-u)*midx+u*u*sx
                    y=(1-u)**2*abs(a[1])+2*u*(1-u)*(sy+over)+u*u*sy
                    seq.append((x,s*y,z*(1-u)+sz*u+.004*sin(pi*u)))
                inner=[(x-e*.022,y-s*.023,z1-.006) for x,y,z1 in reversed(seq)]
                cross.append(seq+inner)
            capped(pillars,cross,'PaintedSilver')
            # Form the lower painted return directly onto the wing moulding.
            rows0=cross[0][:14]
            foot=[]
            for x,y,z in rows0:
                w=width(x,road(x))
                foot.append([(x,y,z+.0006),(x,(y+s*w)*.5,z-.003),
                             (x,s*w,road(x)-.001),(x,s*(w-.037),road(x)-.046)])
            patch(body,foot,'Red')
            trim.path([(a[0]+e*.004,a[1]+s*.005,a[2]+.002) for a in [r[0] for r in cross]],.0091,'Seal',8)
            trim.path([r[13] for r in cross],.0057,'WindowChrome',8)
            trim.path([r[12] for r in cross],.0031,'Seal',8)
            # Upper shoulder patch closes the underside of the roof overhang.
            shoulder=[]
            for x,y,z in cross[-1][:14]:
                top=roof(max(0,min(1,(x+.97)/1.373)),s)
                shoulder.append([(x,y,z),(x,(y+top[1])*.5,(z+top[2])*.5+.002),top])
            patch(pillars,shoulder,'PaintedSilver')
        if e<0:
            for j in range(2,18,2):
                trim.path([(x+.0028,y,z-.001) for x,y,z in rows[j][1:-1]],.00086,'Copper',6)
        else:
            for a in [-.668,-.026]:
                trim.tube((1.017,a,.946),(.984,a+.354,.986),.0063,'Wiper',8)
                trim.tube((.999,a+.095,.974),(.981,a+.593,1.001),.0078,'Black',8)
                trim.tube((1.01,a,.944),(1.026,a,.957),.012,'Wiper',9)

def _sills_and_liners(edge,base):
    for sign in (-1,1):
        for x in [ax1,ax2]:
            lip=[];liner=[];shadow=[]
            for t in np.linspace(0.,pi,53):
                xx=x+.348*cos(t);z=.33+.348*sin(t);y=sign*width(xx,z)
                lip.append((xx,y+.001*sign,z))
                liner.append([(xx,y-.005*sign,z),(xx,y-.064*sign,z+.011),(xx,sign*.49,z+.011)])
                shadow.append((xx,sign*.49,z+.011))
            edge.path(lip,.0063,'Cherry',8)
            patch(base,liner,'WheelWell')
            base.add(shadow,[list(range(len(shadow)))],'WheelWell')
            base.cyl(x-.08,sign*.578,.47,.043,.378,'Graphite',10)
            base.tube((x,-.691,.302),(x,.691,.302),.054,'Black',12)
            # Mud flaps have a tapered, three-part section with bolt heads.
            flap=[(x-.393,.092),(x-.389,.147),(x-.376,.269),
                  (x-.36,.354),(x-.346,.357),(x-.366,.181),(x-.378,.094)]
            base.prism(flap,sign*.627,sign*.835,'TyreWall',axis=1)
            for j in range(3):
                yy=sign*(.679+j*.063)
                base.tube((x-.393,yy,.239),(x-.371,yy,.239),.0079,'WheelShade',7)
        rocker=[]
        for x in np.linspace(-.955,.958,21):
            rocker.append([(x,sign*d,z) for d,z in [(.769,.187),(.8,.183),(.81,.185),(.82,.194),
                           (.828,.209),(.829,.221),(.823,.228),(.796,.228)]])
        capped(edge,rocker,'Rocker')
        trimline=[(x,sign*(width(x,.44)+.001),.44+.023*(abs(x)-1.72)) for x in np.linspace(-2.038,-1.741,15)]
        edge.path(trimline,.0034,'Cherry',6)
    # Driver-side fuel flap. The edges follow body camber instead of hovering.
    def cap(t):
        a=cos(t);b=sin(t)
        x=-1.416+.107*math.copysign(abs(a)**.477,a)
        z=.786+.074*math.copysign(abs(b)**.477,b)
        return (x,width(x,z)+.0012,z)
    edge.path([cap(tau*i/48) for i in range(48)],.00221,'DoorReveal',6,True)

def _mirrors(seal,s):
    # Door-mounted mirror with a triangular sail, swept neck and recessed glass.
    seal.prism([(.696,.922),(.901,.913),(.746,1.067)],s*.761,s*.798,'Seal',axis=1)
    neck=[]
    for t in np.linspace(0.,1.,8):
        x=.803-.049*t;y=s*(.776+.114*t);z=.949+.022*t
        neck.append([(x+.0391*cos(a),y,z+.0184*sin(a)) for a in np.linspace(0,tau,15)[:-1]])
    capped(seal,neck,'Seal')
    xc=.743;yc=s*.943;zc=1.016
    def profilepoint(t,offset,w,h):
        a=cos(t);b=sin(t)
        dy=w*math.copysign(abs(a)**.605,a);dz=h*math.copysign(abs(b)**.654,b)
        return (xc+offset-.0813*dy,yc+s*dy,zc+dz+.032*dy)
    rings=[]
    for d,w,h in [(-.0532,.092,.057),(-.058,.098,.06),(-.056,.108,.066),
                  (-.043,.112,.069),(-.005,.113,.07),(.027,.106,.067),(.051,.079,.052),
                  (.064,.044,.029),(.068,.021,.013)]:
        rings.append([profilepoint(tau*j/28.,d,w,h) for j in range(28)])
    capped(seal,rings,'Seal')
    back=[[profilepoint(tau*j/32.,d,w,h) for j in range(32)] for d,w,h in [
        (-.052,.091,.055),(-.055,.092,.055),(-.058,.057,.033),(-.060,.023,.013)]]
    capped(seal,back,'WarmMirror')


def _doors(edge):
    doors={};children=[];typ=cjk()
    for s in (-1,1):
        for rear in (True,False):
            x1,x2=(-1.029,-.126) if rear else (-.118,.909)
            prefix='Door_'+('R' if rear else 'F')+('L' if s>0 else 'R')
            m=Mesh(prefix);seal=Mesh(prefix+'_Trim');seal0=Mesh(prefix+'_Glass')
            skin(m,s,x1,x2,road,bottom)
            mid=(x1+x2)/2
            # Large armrest with a recessed pull, speaker and lower map pocket.
            seal.box((mid+.043 if rear else mid,s*.766,.623),(.775 if rear else .948,.043,.528),'GearCloth')
            seal.box(((mid if rear else .255),s*.737,.576),(.337,.077,.057),'Graphite')
            seal.box(((mid+.083 if rear else .307),s*.717,.702),(.145,.041,.052),'Seal')
            seal.box(((mid+.088 if rear else .312),s*.694,.712),(.09,.014,.014),'Silver')
            seal.box((mid+.08,s*.737,.43),(.492,.066,.09),'Graphite')
            seal.box((mid+.08,s*.731,.448),(.451,.066,.033),'Seal')
            seal.tube((mid+.27,s*.739,.503),(mid+.27,s*.718,.503),.059,'Graphite',13)
            seq=([(-1.017,.951),(-.885,1.28),(-.837,1.383),(-.796,1.421),(-.744,1.436),
                  (-.214,1.444),(-.162,1.417),(-.157,.94)] if rear else [
                  (-.071,.941),(-.069,1.428),(-.049,1.443),(.284,1.433),(.341,1.416),
                  (.406,1.366),(.875,.926)])
            def p3(u,z,dy=0):return (u,s*(.793-.217*(z-.92)+dy),z)
            pg=[p3(x,z) for x,z in seq]
            seal0.add(pg,[list(range(len(pg)))],'Clear')
            seal.path([p3(x,z,.001) for x,z in seq],.013,'Seal',8,True)
            seal.path([p3(x,z,.0133) for x,z in seq[:-1]],.0049,'WindowChrome',7)
            seal.path([p3(x,z,.008) for x,z in seq[1:-1]],.0068,'PaintedSilver',8)
            seal.path([p3(x,road(x)+.006,.003) for x in np.linspace(x1+.007,x2-.007,15)],.012,'Seal',8)
            seal.path([p3(x,road(x)+.01,.011) for x in np.linspace(x1+.007,x2-.007,15)],.0042,'Rim',8)
            if rear:
                seal.tube(p3(-.819,.95),p3(-.737,1.433),.012,'Seal',8)
                seal.tube(p3(-.817,.95,.009),p3(-.735,1.433,.009),.003,'Gunmetal',7)
            for u in [x1+.003,x2-.003]:
                z1=bottom(u)+.004;z2=road(u)-.013
                seal.path([(u,s*(width(u,z)+.001),z) for z in np.linspace(z1,z2,24)],.0025,'DoorReveal',6)
            # Rolled rubbing strips run along the surface, including the
            # shallow waist and wheel-arch relief at the rear door.
            section=[]
            for x in np.linspace(max(x1+.024,-.962),x2-.011,14):
                z=.43+.016*abs(x)
                h=width(x,z)
                section.append([(x,s*(h+dy),z+dz) for dy,dz in [
                    (-.005,-.036),(.006,-.036),(.01,-.033),(.012,-.027),(.013,.021),
                    (.009,.029),(.006,.033),(-.005,.034)]])
            capped(seal,section,'Moulding')
            seal.path([r[5] for r in section],.0022,'WindowChrome',7)
            xx=x1+.158
            a=width(xx,.796)+.001
            seal.box((xx,s*a,.794),(.165,.014,.061),'WindowChrome')
            seal.box((xx,s*(a+.007),.79),(.143,.009,.042),'LightEdge')
            seal.box((xx,s*(a+.015),.801),(.13,.016,.021),'WindowChrome')
            seal.box((xx,s*(a+.015),.808),(.129,.014,.006),'Chrome')
            seal.tube((xx+.105,s*a,.792),(xx+.105,s*(a+.008),.792),.0087,'Steel',10)
            if not rear:_mirrors(seal,s)
            pivot=(x2,s*.806,.748)
            parent=m.finish(0,pivot=pivot);doors[prefix]=parent
            children.extend([(seal.finish(.0017),parent),(seal0.finish(),parent)])
            if rear:
                ysign=s*.8461
                if typ:children.append((label3('TaxiHK','的士',(-.462,ysign,.71),.255,'Pearl',pi if s>0 else 0,typ),parent))
                children.append((label3('TaxiType','TAXI',(-.462,s*.8481,.564),.132,'Pearl',pi if s>0 else 0),parent))
            if not rear:
                # Small fictional service decal with independent background,
                # border and green seal. It moves with the door.
                xx=.767
                y=width(xx,.627)+.001
                seal2=Mesh('HK_Shuttle_Certificate')
                seal2.box((xx,s*y,.632),(.171,.002,.216),'SandGold')
                seal2.box((xx,s*(y+.0014),.632),(.157,.001,.2),'Pearl')
                seal2.box((xx,s*(y+.0023),.7),(.141,.0011,.049),'BadgeGreen')
                for j in range(4):
                    seal2.box((xx,s*(y+.0025),.554+.014*j),(.117-.016*(j%2),.001,.005),'Gunmetal')
                seal2.tube((xx,s*(y+.0021),.641),(xx,s*(y+.0031),.641),.023,'SandGold',13)
                children.append((seal2.finish(),parent))
                children.append((label3('HK_Service','HK',(.767,s*(y+.0034),.697),.047,'Pearl',pi if s>0 else 0),parent))
    return doors,children

def _roof_lamp(c):
    # Overmoulded, slightly tapered housing with a recessed black pedestal.
    def rounded(xr,yr,z,corner):
        points=[]
        for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(6):
                t=(i+j/5)*pi/2.
                points.append((-.284+(xr-corner)*u+corner*cos(t),(yr-corner)*v+corner*sin(t),z))
        return points
    capped(c,[rounded(a,b,h,r) for a,b,h,r in [(.124,.213,1.493,.023),(.126,.217,1.505,.023),
                 (.126,.217,1.517,.023),(.12,.21,1.524,.019)]],'Moulding')
    capped(c,[rounded(a,b,h,r) for a,b,h,r in [(.114,.206,1.518,.017),(.114,.208,1.524,.019),
                 (.109,.201,1.55,.02),(.093,.183,1.634,.018),(.087,.178,1.644,.016),
                 (.079,.169,1.648,.014)]],'LensWhite')
    for side in (-1,1):
        text3('Taxi_Light','TAXI',(-.284+side*.106,0,1.58),.126,'Cherry',
              (pi*.5-.184,0,side*pi*.5),None,.0016)

def _steering():
    """Rotating rim and horn. The wheel axis points aft, up the column."""
    m=Mesh('Steering_Wheel')
    centre=V((.31,-.41,.947));normal=V((-.82,0,.56)).normalized()
    up=V((.56,0,.82)).normalized();lateral=V((0,1,0))
    def q(y,z,d=0):
        return centre+lateral*y+up*z+normal*d
    m.ring(centre,normal,.174,.0178,'Moulding',64,14)
    m.ring(centre+normal*.012,normal,.173,.0033,'Wiper',64,7)
    for s in (-1,1):
        # Padded wings, rolled fingertip grips and thumb recesses.
        for ang in np.linspace(-.26,.28,7):
            a=.174*cos(ang)*s;b=.174*sin(ang)
            m.tube(q(a,b,-.013),q(a,b,.006),.0152,'Moulding',9)
        spoke=[]
        for t in np.linspace(0.,1.,13):
            y=s*(.047+.117*t)
            width=.034-.013*t+.004*sin(t*pi)
            spoke.append([q(y,width*cos(a)-.004,-.0126+.009*t+.014*sin(a))
                          for a in np.linspace(0,tau,11)[:-1]])
        capped(m,spoke,'Graphite')
        m.tube(q(.114*s,.013,.003),q(.133*s,.014,.006),.0033,'Rim',8)
        spoke=[]
        for t in np.linspace(0.,1.,9):
            spoke.append([q(s*(.039+.028*t)+.013*cos(a),-.014-.144*t,-.017+.012*t+.01*sin(a))
                          for a in np.linspace(0,tau,11)[:-1]])
        capped(m,spoke,'Moulding')
    pad=[]
    for dy,w,h in [(-.039,.072,.052),(-.036,.079,.061),(-.013,.084,.062),
                  (.004,.078,.057),(.009,.064,.049),(.012,.053,.04)]:
        pad.append([q(w*math.copysign(abs(cos(t))**.681,cos(t)),h*math.copysign(abs(sin(t))**.827,sin(t)),dy)
                    for t in np.linspace(0,tau,33)[:-1]])
    capped(m,pad,'Wiper')
    m.ring(centre+normal*.014,normal,.0192,.0019,'WindowChrome',34,7)
    m.tube(q(0,-.012,.016),q(0,.009,.016),.0017,'WindowChrome',6)
    m.tube(q(.011,.009,.016),q(-.011,.009,.016),.0017,'WindowChrome',6)
    return m.finish(0,pivot=tuple(centre))

def build(reset=True):
    if reset:clean()
    _taxi_materials()
    body=Mesh('Coachwork');edge=Mesh('Body_Mouldings');pillars=Mesh('Silver_Roof_Pillars');trim=Mesh('Window_Seals')
    glass=Mesh('Cabin_Glazing');dash=Mesh('Right_Hand_Drive');cush=Mesh('Seat_Leather')
    f=Mesh('Front_Grille');l=Mesh('Dual_Lamps');c=Mesh('Taxi_Sign');base=Mesh('Undertray')
    bump=Mesh('Wrap_Bumpers')
    body.box((0,0,.176),(3.93,1.237,.061),'Graphite')
    base.box((-.04,0,.182),(1.92,1.51,.055),'Seal')
    base.tube((-2.317,-.535,.174),(-1.44,-.535,.174),.031,'Steel',16)
    base.tube((-2.32,-.535,.174),(-2.31,-.535,.174),.027,'Black',16)
    for s in (-1,1):
        for a,b in [(-2.304,-1.038),(.917,2.305)]:skin(body,s,a,b,road,bottom)
    _roof_and_glass(body,pillars,trim,glass,edge)
    _sills_and_liners(edge,base)
    _curved_ends(body,edge,bump,f,l)
    doors,children=_doors(edge)
    _roof_lamp(c)

    dash.box((.708,0,.758),(.383,1.436,.256),'Graphite')
    dash.box((.81,0,.873),(.349,1.51,.081),'Seal')
    dash.box((.404,.02,.738),(.151,.37,.21),'Black')
    dash.box((.343,.02,.751),(.057,.304,.142),'Screen')
    dash.box((.556,.1,.955),(.119,.226,.103),'Black')
    dash.box((.494,.1,.96),(.018,.202,.073),'Panel')
    dash.tube((.544,-.41,.717),(.31,-.41,.947),.035,'Black')
    _steering()
    for y in (-.398,.398):
        cush.box((-.119,y,.363),(.489,.502,.141),'Fabric')
        cush.box((-.414,y,.766),(.142,.485,.627),'Fabric',(0,-.12,0))
        cush.box((-.433,y,1.152),(.13,.29,.162),'Fabric',(0,-.12,0))
        for dy in [-.099,.099]:dash.cyl(-.436,y+dy,1.072,.008,.119,'Chrome')
        cush.box((-1.195,y,1.106),(.115,.29,.161),'Felt')
    cush.box((-.884,0,.472),(.474,1.411,.15),'Felt')
    cush.box((-1.17,0,.786),(.16,1.39,.583),'Felt',(0,-.15,0))
    for m,w in [(bump,0),(body,0),(edge,0),(pillars,0),(trim,0),(glass,0),(f,.002),(l,0),(c,0),(base,.0031),(cush,.039),(dash,.012)]:
        m.finish(w)
    wheels={}
    for x,ax in [(ax1,'F'),(ax2,'R')]:
        for sign,side in [(-1,'R'),(1,'L')]:
            label='Wheel_'+ax+side
            wheels[label]=tire(x,sign*.733,sign,label)
    bpy.context.view_layer.update()
    for ob,parent in children:
        world=ob.matrix_world.copy();ob.parent=parent;ob.matrix_world=world
    bpy.context.view_layer.update()
    return wheels,doors

def rig_car(mapping,bodyName='Coachwork'):
    bpy.context.view_layer.update();obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    pivot={k:ob.matrix_world.translation.copy() for k,ob in mapping.items()}
    for ob in obs:
        parent=ob
        while parent.parent:parent=parent.parent
        name=parent.name if parent.name in pivot else 'Root'
        matrix=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=matrix
        g=ob.vertex_groups.new(name=name);g.add(list(range(len(ob.data.vertices))),1,'REPLACE')
        ob.select_set(True)
    main=bpy.data.objects[bodyName];bpy.context.view_layer.objects.active=main
    bpy.ops.object.join()
    main.name='HKI_VehicleSkin'
    data=bpy.data.armatures.new('Vehicle');obj=bpy.data.objects.new('Armature',data);bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    parent=None
    for k,v in [('Root',V((0,0,0))),*pivot.items()]:
        b=data.edit_bones.new(k);b.head=v;b.tail=v+V((.151,0,0));b.align_roll(V((0,0,1)))
        if parent:b.parent=parent
        else:parent=b
    bpy.ops.object.mode_set(mode='OBJECT');main.parent=obj
    mod=main.modifiers.new('RigidSkin','ARMATURE');mod.object=obj
    return {k:[round(i,5) for i in v] for k,v in pivot.items()}
def produce():
    try:
        import subprocess
        subprocess.run(['curl','--retry','1','-fLsS','--max-time','22','-o','/tmp/HKFont.otf','https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/OTF/TraditionalChineseHK/NotoSansCJKhk-Medium.otf'],check=True)
    except:pass
    wheels,doors=build()
    id='SM_HK_UrbanTaxi'
    inf={'wheel_radius_m':R,'wheelbase_m':ax1-ax2,'track_m':1.466,'axis_source':'+X forward, Z up; driver at -Y','hinges':list(doors.keys())}
    export('Transport',id,'市区红的 · 可拆分','Right-hand-drive four-door saloon, independent wheel and door origins. Body and hardware reconstructed with photographs as visual guides.',extras=inf)
    render(id,(-5.81,4.603,1.351),(-.09,.021,.812),44,1312,1.78,env='motor',samples=11)
    render(id+'_Front',(6.22,-4.556,2.09),(0,0,.76),49,1090,1.74,env='motor',samples=11)
    inf['bones_m']=rig_car({**wheels,**doors})
    export('Transport','SK_HK_UrbanTaxi','市区红的 · 车体骨架','Root, four wheels and four independent door hinge bones. Rigid skinning. Configure vehicle movement in the target engine.',rig=True,extras=inf)
    # Inspect the rig from a third view, keeping the exported bind pose untouched.
    obj=bpy.data.objects['Armature']
    for k,a in [('Door_RL',-55),('Door_FR',53),('Wheel_FL',19),('Wheel_FR',21)]:
        bone=obj.pose.bones[k];p=bone.head.copy();bone.matrix=Mat.Translation(p)@Mat.Rotation(radians(a),4,'Z')@Mat.Translation(-p)@bone.matrix
    bpy.context.view_layer.update()
    render('SK_HK_UrbanTaxi_Open',(2.827,7.01,2.771),(-.18,0,.674),46,1104,1.72,env='motor',samples=10,inspect=turntable)
def turntable(scene,cam):
    import shutil,subprocess,sys
    exe=shutil.which('ffmpeg')
    if not exe:
        subprocess.run([sys.executable,'-m','pip','install','--quiet','imageio-ffmpeg==0.6.0'],check=True)
        import imageio_ffmpeg
        exe=imageio_ffmpeg.get_ffmpeg_exe()
    obj=bpy.data.objects['Armature']
    scene.cycles.samples=3;scene.render.resolution_x=624;scene.render.resolution_y=352
    scene.render.image_settings.file_format='PNG'
    cam.data.lens=47
    folder=Path('/tmp/doorcheck');folder.mkdir(exist_ok=True)
    for j in range(32):
        t=tau*j/32
        a=1.56-1.043*cos(t)
        cam.location=(8*cos(a),8*sin(a),2.03+.56*sin(t+.31))
        cam.rotation_euler=(V((0,0,.767))-cam.location).to_track_quat('-Z','Y').to_euler()
        amt=sin(t/2)**4
        for k,u in [('Door_RL',-63*amt),('Door_FR',0),('Wheel_FL',23*sin(t)),('Wheel_FR',21*sin(t))]:
            bone=obj.pose.bones[k];q=bone.bone.head_local
            bone.matrix=Mat.Translation(q)@Mat.Rotation(radians(u),4,'Z')@Mat.Translation(-q)@bone.bone.matrix_local
        bpy.context.view_layer.update()
        scene.render.filepath=str(folder/f'{j:03d}.png')
        bpy.ops.render.render(write_still=True)
    subprocess.run([exe,'-loglevel','warning','-framerate','9','-i',str(folder/'%03d.png'),'-filter_complex','[0:v]split[i][q];[q]palettegen=stats_mode=diff[p];[i][p]paletteuse=dither=bayer:bayer_scale=3','-loop','0','-y',str(OUT/'Previews/SK_HK_UrbanTaxi_Hinge.gif')],check=True)

