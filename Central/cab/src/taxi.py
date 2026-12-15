import math
from studio import *
# X forward. Right hand drive. All lengths in metres.
R=.311
# Front and rear overhangs estimated from image proportions.
ax1,ax2=1.4525,-1.3325
back_seam,centre_seam,front_seam=-.999,-.046,.964
def rear_fold(x,z):
    weight=max(0.,1.-abs(x-back_seam)/.239)**1.1
    t=min(1.,max(0.,(z-.488)/.26))
    return x-weight*.119*t*t*(3.-2.*t)

# Monotone cubic sections give continuous reflections across the door skins.
profile=[(-2.304,.592,.801),(-2.295,.658,.829),(-2.268,.731,.852),
         (-2.204,.788,.869),(-2.058,.816,.884),(-1.67,.842,.904),
         (-1.3325,.8453,.927),(-1.104,.8452,.94),(-.642,.842,.942),
         (-.046,.8431,.936),(.233,.842,.93),(.962,.837,.906),(1.4525,.843,.867),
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
        a=[(rear_fold(x,z),sign*width(rear_fold(x,z),z),z) for z in pts]
        return a+[(rear_fold(x,h),sign*(width(x,h)-.052),h-.008),(rear_fold(x,l),sign*(width(x,l)-.064),l+.008)]
    capped(m,[points(x) for x in xs],fill)

def _taxi_materials():
    pal.update({
        'Red':('c9182b',.197,.239),'Cherry':('a80c1e',.229,.22),
        'RedDark':('540e1a',.32,.18),'RedLight':('940b12',.143,.19),
        'Clear':('728b99',.096,.178),'PaintedSilver':('d2d4d1',.216,.49),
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
        'Moulding':('292a29',.451,.07),'GearCloth':('505a62',.72,.0),
        'WarmMirror':('a5bfbe',.083,.88),'MeterRed':('eb5236',.306,.09),'Gunmetal':('455050',.34,.72)})
    for key in ['Red','PaintedSilver','Cherry','Rocker','Taillight','TaillightEdge','TailReflect','TailAmber',
                'PrismWarm','ReverseLens','PrismSilver','Headlamp','Refractor','AmberGlass','WindowChrome']:
        p=material(key).node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat Weight'].default_value=.497 if key in ('Red','PaintedSilver') else .383
        p.inputs['Coat Roughness'].default_value=.102 if key in ('Red','PaintedSilver') else .144
    p=material('Clear').node_tree.nodes.get('Principled BSDF')
    p.inputs['Alpha'].default_value=.296;p.inputs['Transmission Weight'].default_value=.145
    p.inputs['IOR'].default_value=1.474
    p=material('LensWhite').node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(*rgb('e6e3da'),1)
    p.inputs['Emission Strength'].default_value=.0
    cab_materials()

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
                h= .311-.012*max(0,(abs(p)-.061)/.024)**1.5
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
    disc(.014,.106,.109,'RimPearl',26)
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

    if front:
        # A clear curved cover with a turned lip, in front of the glass prisms.
        field(.008,.783,.019,.974,'LampCover',.0087,26,11)
        field(.788,.983,.025,.972,'LampCover',.0086,12,9)
        field(.144,.609,.492,.72,'Beam',.0071,12,4)
        across(.964,.026,.766,.0096,.0019,'WindowChrome')
    else:
        field(.019,.982,.021,.979,'LampCover',.0086,29,13)
        field(.053,.945,.045,.31,'BrakeLit',.0068,18,4)
        across(.96,.027,.976,.0091,.0019,'WindowChrome')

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
        a=2.3455 if s<0 else 2.3335
        feed=[(.844,2.038),(.845,2.052),(.846,2.106),(.844,2.148),
              (.839,2.193),(.827,2.242),(.809,2.279),(.784,2.306),
              (.751,2.318),(.708,2.323),(.658,2.326),(.552,a-.007),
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
        x=s*(2.3355 if s>0 else 2.287)
        z=.324 if s>0 else .612
        f.box((x,0,z),(.012,.338,.204),'Moulding')
        f.box((x+s*.007,0,z),(.004,.324,.193),'LensWhite' if s>0 else 'PlateGold')
        for y in [-.134,.134]:
            f.tube((x,y,z+.068),(x+s*.012,y,z+.068),.0054,'Rim',10)
            f.tube((x,y,z-.069),(x+s*.012,y,z-.069),.0054,'Rim',10)
        for h,t in [(.039,'HK'),(-.042,'0729')]:
            mark=flat_label('Plate_Inscription',t,(x+s*.0107,0,z+h),.099,'Black',s*pi*.5)
            align_flat(mark,.133 if t=='HK' else .246,.062)
    # Chrome boot finger pull with downward-facing plate illumination.
    f.box((-2.314,0,.74),(.023,.379,.031),'WindowChrome')
    f.box((-2.315,0,.724),(.017,.351,.009),'DoorReveal')
    for y in (-.106,.106):f.box((-2.314,y,.718),(.016,.064,.009),'LensWhite')
    # Three nested ellipses on a dark oval boot plinth.
    def oval(x,y,z,w,h,r,k):
        f.path([(x,y+w*cos(t),z+h*sin(t))for t in np.linspace(0,2*pi,49)[:-1]],r,k,10,True)
    f.ell((-2.314,0,.78),(.006,.045,.030),'Black',36,12)
    oval(-2.321,0,.78,.043,.028,.00215,'Silver')
    oval(-2.322,0,.789,.034,.0125,.00195,'Chrome')
    oval(-2.3225,0,.78,.0126,.0264,.00225,'Silver')
    capacity_badge(f,False)
    capacity_badge(f,True)
    rear_certificate(f)
    # Recessed radiator. Radiused ribs curve toward the front corner lamps.
    f.box((2.302,0,.585),(.032,.799,.294),'LightEdge')
    def grid(y,z,p):return (2.319+p-.008*(y/.401)**2,y,z+.0061*(1-(y/.401)**2))
    for j in range(13):
        z=.4585+j*.0207
        row=[grid(y,z,.004) for y in np.linspace(-.397,.397,27)]
        edge.path(row,.0049,'Moulding',9)
        edge.path([(x+.0026,y,z+.00334)for x,y,z in row],.00114,'WheelShade',8)
    for sgn in (-1,1):
        for col in (.102,.204,.306):
            line=[grid(sgn*col,q,-.0007)for q in np.linspace(.447,.726,17)]
            edge.path(line,.0049,'LightEdge',8)
            edge.path([(x+.0040,y,z)for x,y,z in line],.00095,'Gunmetal',6)
    # Deep bright pressed strip across the bonnet edge, with lower black seam.
    for dz,k,w in [(0,'WindowChrome',.0065),(-.009,'Silver',.0058),(-.016,'Chrome',.0023)]:
        edge.path([grid(y,.735+dz,.0095-.062*dz) for y in np.linspace(-.401,.401,34)],w,k,10)
    for z,w in [(.444,.007),(.719,.012),(.731,.007)]:
        edge.path([grid(y,z,.0058) for y in np.linspace(-.404,.404,21)],w,'WindowChrome',9)
    for sy in (-1,1):
        edge.path([grid(sy*(.392+.006*t),.448+t*.273,.003) for t in np.linspace(0,1,8)],.0078,'WindowChrome',8)
        f.box((2.318,sy*.605,.235),(.014,.188,.06),'LightEdge')
        f.box((2.326,sy*.604,.235),(.009,.166,.044),'AmberGlass')
        for j in range(7):
            f.box((2.331,sy*(.542+.021*j),.235),(.002,.002,.034),'PrismWarm')
    f.box((2.321,0,.235),(.018,.904,.067),'LightEdge')
    f.box((2.332,0,.236),(.005,.897,.007),'Graphite')
    crown_insert()

def crown_insert():
    """Hand modelled silver family crest. Front local +X, dimensions below in mm."""
    m=Mesh('Crown_Grille_Emblem')
    def p(y,z,d=0):return (2.329+d*.001,y*.001,.594+z*.001)
    def emboss(loop,lo,hi,mat):
        q=list(loop)
        if sum(x*y1-x1*y for (x,y),(x1,y1) in zip(q,q[1:]+q[:1]))<0:q.reverse()
        m.prism([(y*.001,.594+z*.001) for y,z in q],2.329+lo*.001,2.329+hi*.001,mat,axis=0)
    def ribbon(loop,d,w,k):
        m.path([p(y,z,d) for y,z in loop],w*.001,k,10,True)
    # The dark excised backing follows the open crown. There is no circular badge.
    shield=[(-33,-50),(-35,-34),(-57,21),(-55,26),(-32,13),(-31,44),(-26,46),(-12,29),(-3,57),(3,57),(12,29),(26,46),(31,44),(32,13),(55,26),(57,21),(35,-34),(33,-50)]
    emboss(shield,-4,2,'Seal')
    ribbon(shield,2.1,1.08,'Graphite')
    for side in (-1,1):
        m.tube(p(22*side,-13,-5),p(22*side,-13,3),.0031,'Moulding',12)
    # Five sharply chased spires. Each has a satin light plane, darker
    # return, machined edge and its own diamond at the top.
    rays=[(0,51,0,8.0), (27,40,10.9,8.4),(52,20,21.3,9.6)]
    for j,(x,z,b,h) in enumerate(rays):
        for sign in ([1] if not j else [-1,1]):
            x*=sign;b*=sign
            c=np.array((b,-25.6));v=np.array((x,z-6))-c
            tip=c+v;u=np.array((v[1],-v[0]))/np.linalg.norm(v)
            a=c-u*h*.52;g=c+u*h*.52
            left=c+v*.32-u*(h*.94);right=c+v*.32+u*(h*.94)
            L=c+v*.73-u*(h*.47);R=c+v*.73+u*(h*.47)
            path=[a,g,right,R,tip,L,left];path=[tuple(q) for q in path]
            emboss(path,1.6,4.1,'Silver')
            ridge=p(*(c+v*.35),8.45)
            vv=[p(y,w,4.18) for y,w in path]+[ridge]
            for n in range(7):
                mm=['Rim','WindowChrome','Silver','PaintedSilver','Enamel','PaintedSilver','Chrome'][n]
                m.add([vv[n],vv[(n+1)%7],vv[7]],[(0,1,2)],mm)
            ribbon(path,4.22,.65,'Chrome')
            octagon=[(x+4.34*cos(t),z+4.8*sin(t)) for t in np.linspace(0,2*pi,9)[:-1]]
            emboss(octagon,2,4.32,'Silver')
            m.add([p(a,g,4.32) for a,g in octagon]+[p(x,z,8.5)],[(i,(i+1)%8,8) for i in range(8)],'WindowChrome')
            x*=sign;b*=sign
    for j in (-1,1):
        # Curved crown rim flows up into its lateral points.
        trail=[(j*y,z)for y,z in [(0,-24),(10,-23),(19,-21),(27,-16),(36,-8),(46,6),(52,17)]]
        m.path([p(y,z,5.6)for y,z in trail],.0023,'Chrome',12)
    for z,w,h in [(-25,34,5.8),(-34,32,7.0),(-43,30,5.4)]:
        arc=[(q,z+2.04*(q/w)**2) for q in np.linspace(-w,w,19)]
        m.path([p(y,a,5) for y,a in arc],h*.0005,'PaintedSilver',14)
        m.path([p(y,a+1.18,7.03) for y,a in arc],.00076,'Chrome',8)
    em=m.finish(.00024)
    em['part']='Silver crown and moulded recess'
    em['source']='Illustrative shape, not a factory part scan'
    em['nominal_mm']=[114,107]
    return em


def _roof_and_glass(body,pillars,trim,glass,edge):
    # Deck lids share each station with the side skins. Cowl and rear shelf
    # disappear below the rubber, avoiding any holes at the glass corners.
    for x1,x2 in [(-2.304,-1.421),(.974,2.305)]:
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
        return (-1.015+1.465*t,q*(.676-.026*u**4),1.474-.034*u**4+.041*(1-q*q))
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
            z=.914+.524*t;y=side*(.797-.109*t);x=centre_seam+.02*t
            rail.append([(x+dx,y+side*dy,z) for dx,dy in [
                (-.056,-.058),(-.058,-.009),(-.052,.005),(-.037,.008),
                (.027,.008),(.043,.005),(.045,-.013),(.039,-.052)]])
        capped(pillars,rail,'PaintedSilver')
        for i in (1,6):trim.path([r[i] for r in rail],.005,'Seal',7)
    def screen(e,t,q):
        front=e>0
        x0,x1=(1.008,.45) if front else (-1.45,-1.015)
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
                    sx=.968-.53*t
                    sy=.799-.126*t
                else:
                    sx=-1.113+.281*t-.022*sin(pi*t)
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
                top=roof(max(0,min(1,(x+1.015)/1.465)),s)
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
        for x in np.linspace(-.962,1.074,21):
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
    seal.prism([(.748,.918),(.956,.911),(.792,1.063)],s*.761,s*.798,'Seal',axis=1)
    neck=[]
    for t in np.linspace(0.,1.,8):
        x=.856-.049*t;y=s*(.776+.114*t);z=.949+.022*t
        neck.append([(x+.0391*cos(a),y,z+.0184*sin(a)) for a in np.linspace(0,tau,15)[:-1]])
    capped(seal,neck,'Seal')
    xc=.798;yc=s*.943;zc=1.016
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
            x1,x2=(back_seam+.003,centre_seam-.003) if rear else (centre_seam+.003,front_seam-.003)
            prefix='Door_'+('R' if rear else 'F')+('L' if s>0 else 'R')
            m=Mesh(prefix);seal=Mesh(prefix+'_Trim');seal0=Mesh(prefix+'_Glass')
            skin(m,s,x1,x2,road,bottom)
            mid=(x1+x2)/2
            # Large armrest with a recessed pull, speaker and lower map pocket.
            # The shaped inner card is built by door_detail below.
            seal.box(((mid if rear else .255),s*.737,.576),(.337,.077,.057),'Graphite')
            seal.box(((mid+.083 if rear else .307),s*.717,.702),(.145,.041,.052),'Seal')
            seal.box(((mid+.088 if rear else .312),s*.694,.712),(.09,.014,.014),'Silver')
            seal.box((mid+.08,s*.737,.43),(.492,.066,.09),'Graphite')
            seal.box((mid+.08,s*.731,.448),(.451,.066,.033),'Seal')
            seal.tube((mid+.279,s*.739,.501),(mid+.279,s*.718,.501),.059,'Graphite',24)
            seq=([(-1.089,.94),(-.934,1.274),(-.885,1.374),(-.838,1.419),(-.785,1.436),
                  (-.136,1.446),(-.079,1.42),(-.096,.938)] if rear else [
                  (.002,.935),(.018,1.428),(.041,1.443),(.343,1.436),(.393,1.416),
                  (.461,1.35),(.937,.904)])
            def p3(u,z,dy=0):return (u,s*(.793-.217*(z-.92)+dy),z)
            pg=[p3(x,z) for x,z in seq]
            seal0.add(pg,[list(range(len(pg)))],'Clear')
            seal.path([p3(x,z,.001) for x,z in seq],.013,'Seal',8,True)
            seal.path([p3(x,z,.0133) for x,z in seq[:-1]],.0049,'WindowChrome',7)
            seal.path([p3(x,z,.008) for x,z in seq[1:-1]],.0068,'PaintedSilver',8)
            seal.path([p3(rear_fold(x,road(x)),road(x)+.006,.003) for x in np.linspace(x1+.007,x2-.007,15)],.012,'Seal',8)
            seal.path([p3(rear_fold(x,road(x)),road(x)+.01,.011) for x in np.linspace(x1+.007,x2-.007,15)],.0042,'Rim',8)
            if rear:
                seal.tube(p3(-.868,.947),p3(-.779,1.433),.012,'Seal',8)
                seal.tube(p3(-.866,.947,.009),p3(-.777,1.433,.009),.003,'Gunmetal',7)
            for u in [x1+.003,x2-.003]:
                z1=bottom(u)+.004;z2=road(u)-.013
                seal.path([(rear_fold(u,z),s*(width(rear_fold(u,z),z)+.0004),z) for z in np.linspace(z1,z2,24)],.0025,'DoorReveal',6)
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
            xx=x1+.142
            a=width(xx,.796)+.001
            seal.box((xx,s*a,.794),(.165,.014,.061),'WindowChrome')
            seal.box((xx,s*(a+.007),.79),(.143,.009,.042),'LightEdge')
            seal.box((xx,s*(a+.015),.801),(.13,.016,.021),'WindowChrome')
            seal.box((xx,s*(a+.015),.808),(.129,.014,.006),'Chrome')
            seal.tube((xx+.105,s*a,.792),(xx+.105,s*(a+.008),.792),.0087,'Steel',10)
            if not rear:_mirrors(seal,s)
            door_detail(seal,seal0,p3,seq,x1,x2,s,rear)
            pivot=(x2+.003,s*.823,.741)
            parent=m.finish(0,pivot=pivot);doors[prefix]=parent
            children.extend([(seal.finish(.0017),parent),(seal0.finish(),parent)])
            if rear:
                for label,word,z,h in [('TaxiHK','的士',.726,.171),('TaxiType','TAXI',.576,.132)]:
                    ob=flat_label(prefix+'_'+label,word,(-.506,0,z),h,'Pearl',pi if s>0 else 0)
                    drape(ob,s,1.2 if label=='TaxiHK' else 1.)
                    children.append((ob,parent))
            if not rear:
                # Small fictional service decal with independent background,
                # border and green seal. It moves with the door.
                xx=.838
                y=width(xx,.627)+.001
                seal2=Mesh('HK_Shuttle_Certificate')
                seal2.box((xx,s*y,.632),(.171,.002,.216),'SandGold')
                seal2.box((xx,s*(y+.0014),.632),(.157,.001,.2),'Pearl')
                seal2.box((xx,s*(y+.0023),.7),(.141,.0011,.049),'BadgeGreen')
                for j in range(4):
                    seal2.box((xx,s*(y+.0025),.554+.014*j),(.117-.016*(j%2),.001,.005),'Gunmetal')
                seal2.tube((xx,s*(y+.0021),.641),(xx,s*(y+.0031),.641),.023,'SandGold',13)
                children.append((seal2.finish(),parent))
                children.append((label3('HK_Service','HK',(.838,s*(y+.0034),.697),.047,'Pearl',pi if s>0 else 0),parent))
    return doors,children

def _roof_lamp(c):
    # Overmoulded, slightly tapered housing with a recessed black pedestal.
    def rounded(xr,yr,z,corner):
        points=[]
        for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(6):
                t=(i+j/5)*pi/2.
                points.append((-.277+(xr-corner)*u+corner*cos(t),(yr-corner)*v+corner*sin(t),z))
        return points
    capped(c,[rounded(a,b,h,r) for a,b,h,r in [(.124,.213,1.495,.023),(.126,.217,1.511,.023),
                 (.126,.217,1.517,.023),(.12,.21,1.524,.019)]],'Moulding')
    capped(c,[rounded(a,b,h,r) for a,b,h,r in [(.114,.206,1.518,.017),(.114,.208,1.524,.019),
                 (.109,.201,1.55,.02),(.093,.183,1.634,.018),(.087,.178,1.644,.016),
                 (.079,.169,1.648,.014)]],'LensWhite')
    for side in (-1,1):
        roof_type(side)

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


def cab_materials():
    pal.update({
       'LampCover':('dce8e5',.112,.051),'BrakeLit':('962026',.182,.13),
       'Beam':('d6d4c7',.17,.57),'Oxblood':('611a21',.36,.18),
       'Liner':('b7b7ab',.78,.0),'LeatherGrey':('45515a',.373,.057),
       'LeatherLight':('65707a',.438,.035),'Upholstery':('56616a',.691,.0),
       'SeatStitch':('a4a59d',.748,.0),'Instruments':('172023',.31,.093),
       'Telltale':('96ac92',.31,.09),'FareGlass':('132524',.23,.15),
       'FareYellow':('f5cb53',.392,.07),'Clasp':('9b2e20',.31,.08),
       'TyreDust':('424341',.573,.08),'Gauge':('f6efd6',.35,.12),
       'RearGlass':('507077',.157,.24),'Sill':('b6bcb5',.35,.6)})
    lamp=material('LampCover');lamp.surface_render_method='DITHERED'
    lamp.diffuse_color=(*rgb('d6dfda'),.146)
    b=lamp.node_tree.nodes.get('Principled BSDF')
    b.inputs['Transmission Weight'].default_value=.35
    b.inputs['Alpha'].default_value=.145;b.inputs['IOR'].default_value=1.484
    for name,col in [('BrakeLit','ed1711'),('Beam','ffe4bf'),('MeterRed','ff5731')]:
        b=material(name).node_tree.nodes.get('Principled BSDF')
        b.inputs['Emission Color'].default_value=(*rgb(col),1)
        b.inputs['Emission Strength'].default_value=.0
    # Micron-scale orange peel, grain and weave. All data remains procedural.
    for k,scale,d,rough in [('Red',182,.000038,.19),('Cherry',163,.000035,.21),('PaintedSilver',307,.000028,.215),
        ('LeatherGrey',362,.00041,.43),('LeatherLight',374,.00031,.43),('Upholstery',421,.00059,.72),
        ('Bumper',246,.00016,.39),('GearCloth',377,.00053,.68),('TyreWall',344,.00024,.63),
        ('RimPearl',141,.00005,.26),('Moulding',294,.00021,.46),('Wiper',189,.00013,.52)]:
        nt=material(k).node_tree;pr=nt.nodes.get('Principled BSDF')
        nv=nt.nodes.new('ShaderNodeTexCoord');nv.location=(-930,15)
        no=nt.nodes.new('ShaderNodeTexNoise');no.location=(-704,15)
        no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=2.65
        nt.links.new(nv.outputs['Object'],no.inputs['Vector'])
        bump=nt.nodes.new('ShaderNodeBump');bump.location=(-236,-343)
        bump.inputs['Distance'].default_value=d;bump.inputs['Strength'].default_value=.38
        nt.links.new(no.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],pr.inputs['Normal'])
        var=nt.nodes.new('ShaderNodeMath');var.location=(-272,65);var.operation='MULTIPLY_ADD'
        var.inputs[1].default_value=.061;var.inputs[2].default_value=rough-.03
        nt.links.new(no.outputs[0],var.inputs[0]);nt.links.new(var.outputs[0],pr.inputs['Roughness'])

def flat_label(name,word,position,size,k,yaw=0):
    return text3(name,word,position,size,k,(pi*.5,0,yaw),cjk(),0.)
def align_flat(ob,w,h):
    # Resolve actual glyph bounds, including the TC font's ideographic bearing.
    points=np.array([tuple(p.co) for p in ob.data.vertices])
    if not len(points):raise ValueError(ob.name+' empty type')
    l,r=points.min(0),points.max(0)
    for p in ob.data.vertices:
        p.co.x=(p.co.x-(r[0]+l[0])*.5)*w/(r[0]-l[0])
        p.co.y=(p.co.y-(r[1]+l[1])*.5)*h/(r[1]-l[1])
    ob.data.update()
def drape(ob,sign,zh):
    align_flat(ob,.234,.123 if zh>1 else .115)
    for v in ob.data.vertices:
        x=ob.location.x-sign*v.co.x
        z=ob.location.z+v.co.y
        v.co.z=width(x,z)+.0019
    ob.data.update()
def roof_type(side):
    ob=flat_label('Taxi_Light','TAXI',(-.277+side*.104,0,1.584),.11,'Cherry',side*pi*.5)
    align_flat(ob,.309,.089)
    # Local z follows the tapered face of the sign rather than a floating card.
    for v in ob.data.vertices:v.co.z=.0012-v.co.y*.189
    ob.data.update()
    ob=flat_label('Taxi_Roof_HK','的士',(-.277,side*.195,1.582),.071,'Cherry',pi if side>0 else 0)
    align_flat(ob,.143,.073)
    for v in ob.data.vertices:v.co.z=.00135-v.co.y*.213
    ob.data.update()
def capacity_badge(f,front):
    s=1 if front else -1
    x=.0+(2.335 if front else -2.316)
    y=-.221 if front else .351
    z=.554 if front else .557
    def rim(radius,mat,d):
        arc=[(y+radius*cos(t),z+radius*sin(t)) for t in np.linspace(0,pi,32)]
        x0=x+s*d
        f.prism([(y-radius,z-.044),(y+radius,z-.044)]+arc,x0-s*.0011,x0,mat,axis=0)
    rim(.111,'Pearl',.001);rim(.106,'BadgeGreen',.0024)
    # Arc lettering and the capacity below it are separate editable meshes.
    for i,ch in enumerate('TAXI'):
        t=(-1.5+i)*.362
        obj=flat_label(('Front' if front else 'Rear')+'_Arc_'+ch,ch,(x+s*.0035,y+s*.082*sin(t),z+.082*cos(t)),.028,'Pearl',s*pi*.5)
        align_flat(obj,.0195,.022)
        obj.rotation_euler=(Mat.Rotation(s*pi*.5,4,'Z')@Mat.Rotation(pi*.5,4,'X')@Mat.Rotation(-t,4,'Z')).to_euler()
    for word,dy,dz,w,h in [('5',0,.022,.048,.058),('SEATS',0,-.024,.131,.019)]:
        obj=flat_label('Capacity_'+word,word,(x+s*.0038,y+dy,z+dz),h,'Pearl',s*pi*.5)
        align_flat(obj,w,h)
def rear_certificate(f):
    x=-2.317;y=-.355;z=.598
    f.box((x,y,z),(.003,.145,.181),'Sill')
    f.box((x-.002,y,z),(.002,.138,.176),'Pearl')
    f.box((x-.0035,y,z+.059),(.002,.128,.023),'FareYellow')
    f.box((x-.0035,y,z-.059),(.002,.128,.016),'BadgeGreen')
    for u in (-1,0,1):f.tube((x-.005,y+u*.028,z),(x-.008,y+u*.028,z),.014,'BadgeGreen',13)
    lab=flat_label('Service_Mark','5 SEATS',(x-.006,y,z+.059),.023,'Instruments',-pi*.5);align_flat(lab,.105,.016)
    for s in (-1,1):
        f.box((x+.002,s*.407,.759),(.007,.171,.017),'WindowChrome')
        f.box((x-.003,s*.408,.76),(.004,.116,.005),'Gunmetal')
def cushion_section(p,hw,hh,fillet,N=4):
    for idx,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(N+1):
            t=(idx+i/N)*pi*.5
            yield p[0]+sx*(hw-fillet)+fillet*cos(t),p[1]+sy*(hh-fillet)+fillet*sin(t)
def rounded_panel(m,p,w,h,d,k,axis=0,r=.016):
    others=[j for j in (0,1,2) if j!=axis]
    ring=list(cushion_section((p[others[0]],p[others[1]]),w*.5,h*.5,min(r,w*.48,h*.48)))
    m.prism(ring,p[axis]-d*.5,p[axis]+d*.5,k,axis=axis)

def door_detail(g,glass,p,seq,x1,x2,s,rear):
    mid=(x1+x2)*.5
    # Stepped perimeter panel and recessed door pull. The hem, channel and
    # interior finish are attached to the same hinge as the exterior sheet.
    w=.833 if rear else .924;cx=mid+.037 if rear else mid
    for dy,dw,h,dz,k in [(.767,w,.593,.574,'Moulding'),(.748,w-.041,.546,.582,'LeatherGrey'),(.736,w-.095,.199,.7,'Upholstery')]:
        rounded_panel(g,(cx,dy*s,dz),dw,h,.023,k,1,.046)
    for z in [.807,.837]:
        g.path([(x,.731*s,z-.022*((x-cx)/w)**2) for x in np.linspace(cx-w*.429,cx+w*.429,9)],.002,'SeatStitch',6)
    for t in (.35,.649):
        x=mid-.321+t*.254
        g.box((x,s*.687,.614),(.047,.024,.016),'Moulding')
        g.box((x,s*.685,.626),(.029,.018,.012),'Black')
    for u in np.linspace(-.041,.041,9):
        h=sqrt(.049**2-u**2)
        g.tube((mid+.279+u,s*.715,.501-h),(mid+.279+u,s*.715,.501+h),.0019,'Moulding',6)
    g.ring((mid+.279,s*.716,.501),(0,1,0),.056,.004,'Gunmetal',24,6)
    for x in [x1+.056,x2-.056]:
        g.tube((x,s*.759,.857),(x,s*.756,.921),.009,'Wiper',10)
        g.tube((x,s*.756,.907),(x,s*.755,.941),.006,'Gunmetal',9)
    glass_path=[]
    for x,z in seq:
        glass_path.append([p(x,z,-.042),p(x,z,-.018),p(x,z,.004)])
    patch(g,glass_path,'Wiper')
    g.path([p(x,z,-.026) for x,z in seq],.012,'Moulding',8,True)
    g.path([p(x,z,-.04) for x,z in seq[:-1]],.008,'LeatherGrey',7)
    for z in (.327,.763):
        g.box((x2-.02,s*.784,z),(.05,.063,.061),'Oxblood')
        g.cyl(x2-.002,s*.798,z,.011,.062,'Steel',12)
        g.cyl(x2-.002,s*.798,z+.009,.014,.018,'Rim',13)
    for z in (.463,.659):
        x=x1+.003 if z<.48 else rear_fold(x1,z)+.009
        g.tube((x-.005,s*.793,z),(x+.018,s*.793,z),.008,'Steel',10)
    hem=[]
    for t in np.linspace(0,1,23):
        x=x1+.029+t*(x2-x1-.058);z=bottom(x)+.025
        hem.append((x,s*(width(x,z)-.057),z))
    g.path(hem,.009,'Wiper',8)


def headrests(obj,X,y,z):
    rings=[]
    for h,w,d in [(-.1,.103,.034),(-.082,.134,.052),(-.038,.15,.066),(.038,.151,.068),(.074,.137,.053),(.097,.102,.029)]:
        rings.append([(X+xx-.083*h,y+yy,z+h) for xx,yy in cushion_section((0,0),d,w,.021)])
    capped(obj,rings,'LeatherGrey')
    for off in (-.082,.082):obj.cyl(X,y+off,z-.105,.0063,.13,'WindowChrome')
    for side in (-1,1):
        obj.path([(X+.054,y+t,z+side*(.061-.018*(t/.119)**4)) for t in np.linspace(-.119,.119,11)],.0015,'SeatStitch',5)
def seats_and_cabin():
    g=Mesh('Cabin_Trim');a=Mesh('Seat_Leather');sashes=Mesh('Cabin_Belts')
    g.box((-.143,0,.234),(2.075,1.462,.042),'GearCloth')
    g.box((-.073,0,.313),(1.571,.251,.139),'Moulding')
    for s in (-1,1):
        y=.393*s
        for d in [-.17,.17]:
            g.box((-.104,y+d,.288),(.561,.029,.043),'Gunmetal')
            for x in (-.348,.099):g.cyl(x,y+d,.316,.008,.013,'Rim',6)
        # Three independently lofted zones per front seat. The wings dip toward
        # the backrest, with a lower channel for the belt receiver.
        seat=[]
        for xx,hw,z,h in [(-.423,.184,.383,.049),(-.395,.217,.391,.077),(-.353,.249,.393,.089),(-.172,.257,.409,.104),(.064,.25,.406,.092),(.113,.225,.406,.078),(.139,.184,.398,.041)]:
            seat.append([(xx,y+t,z+v+.026*(abs(t)/hw)**4) for t,v in cushion_section((0,0),hw,h,.032)])
        capped(a,seat,'LeatherGrey')
        bolster=[]
        for z,w,d in [(.465,.184,.039),(.487,.217,.059),(.581,.251,.069),(.696,.249,.075),(.927,.231,.068),(1.029,.203,.061),(1.061,.169,.028)]:
            close=-.358-.154*(z-.467)
            bolster.append([(close+v+.044*(abs(t)/w)**3,y+t,z) for v,t in cushion_section((0,0),d,w,.026)])
        capped(a,bolster,'LeatherGrey')
        patch(a,[[(-.283-.155*(z-.47)+.009*cos(v*pi/.165),y+v,z) for v in np.linspace(-.165,.165,9)] for z in np.linspace(.581,1.013,7)],'Upholstery')
        for u in (-1,1):
            a.path([(-.276-.158*(z-.47),y+u*.173,z) for z in np.linspace(.562,1.023,9)],.00175,'SeatStitch',6)
            a.path([(xx,y+u*.168,z) for xx,z in [(-.296,.501),(-.172,.514),(.055,.509),(.112,.485)]],.0017,'SeatStitch',6)
        for j in range(4):
            z=.655+j*.069
            a.path([(-.283-.155*(z-.47)+.009*cos(v*pi/.165)+.001,y+v,z) for v in np.linspace(-.159,.159,9)],.0027,'LeatherLight',6)
        headrests(a,-.467,y,1.163)
        g.box((-.222,s*.115,.536),(.072,.043,.108),'Moulding',(0,.133,0))
        g.box((-.213,s*.115,.591),(.061,.037,.012),'Clasp',(0,.133,0))
        sashes.box((-.032,s*.691,1.281),(.058,.036,.087),'Moulding')
        sashes.rail((-.032,s*.685,1.291),(-.044,s*.686,.306),.048,.008,'Seal')
        g.box((-.066,s*.703,.69),(.072,.055,1.059),'GearCloth')
        g.box((-.061,s*.713,1.218),(.063,.045,.398),'Liner')
        # Rear footwell, small map pocket and grab handle.
        rounded_panel(g,(-.507,y,.706),.323,.16,.025,'Upholstery',0,.026)
        g.rail((-.522,y-.143,.758),(-.522,y+.143,.758),.011,.016,'LeatherLight')
        for x0 in (.174,-.645):
            g.path([(x0-.093,.638*s,1.4),(x0-.093,.609*s,1.373),(x0-.061,.591*s,1.36),(x0+.063,.591*s,1.36),(x0+.096,.608*s,1.373),(x0+.096,.637*s,1.4)],.011,'Liner',10)
    # Full-width rear bench and three sculpted squabs, separate belt buckles.
    a.box((-.921,0,.416),(.487,1.378,.145),'LeatherGrey')
    for j,y in enumerate([-.448,.0,.448]):
        zbase=.484
        a.box((-.909,y,zbase),(.446,.428,.081),'Upholstery')
        back=[]
        for h,w,d in [(.488,.19,.048),(.54,.214,.074),(.716,.219,.079),(.889,.218,.067),(1.035,.203,.064),(1.071,.185,.023)]:
            back.append([(-1.102+xx-.201*(h-.488),y+yy,h) for xx,yy in cushion_section((0,0),d,w,.018)])
        capped(a,back,'LeatherGrey')
        for dy in (-.16,.16):a.path([(-1.018-.207*(z-.488),y+dy,z) for z in np.linspace(.53,1.024,11)],.0024,'SeatStitch',7)
        if j!=1:headrests(a,-1.228,y,1.115)
    for y in [-.216,.216]:
        g.box((-.963,y,.544),(.069,.039,.047),'Moulding')
        g.box((-.957,y,.568),(.047,.033,.009),'Clasp')
    liner=[]
    for t in np.linspace(.011,.996,21):
        liner.append([(-1.015+t*1.465,v*.643,1.414-.029*(t*2-1)**4+.042*(1-v*v)) for v in np.linspace(-1,1,17)])
    patch(g,liner,'Liner')
    rounded_panel(g,(-.188,0,1.441),.157,.234,.022,'Sill',2,.032)
    rounded_panel(g,(-.188,0,1.426),.107,.183,.013,'LensWhite',2,.024)
    for s in (-1,1):
        g.box((.314,s*.391,1.404),(.177,.356,.02),'Liner',(0,.176,0))
        g.cyl(.331,s*.564,1.403,.011,.048,'Chrome')
    g.tube((.426,0,1.409),(.354,0,1.338),.011,'Moulding')
    rounded_panel(g,(.337,.006,1.311),.269,.073,.037,'Moulding',0,.021)
    rounded_panel(g,(.315,.006,1.311),.249,.058,.009,'WarmMirror',0,.014)
    g.finish(.0031);a.finish(.015);sashes.finish(.0016)
def instrument_cluster(g):
    # Primary instruments have individual faces, bezels, ticks, pointers and hubs.
    for j,(y,r,a) in enumerate([(-.54,.047,2.52),(-.413,.074,3.42),(-.282,.044,.974)]):
        z=.891
        g.tube((.483,y,z),(.467,y,z),r+.009,'Instruments',36)
        g.ring((.465,y,z),(1,0,0),r,.0021,'Rim',32,6)
        g.tube((.462,y,z),(.458,y,z),r-.004,'FareGlass',36)
        for i,t in enumerate(np.linspace(-.52,pi+.52,33 if j==1 else 13)):
            long=i%4==0
            g.tube((.455,y+(r-.009)*cos(t),z+(r-.009)*sin(t)),
                   (.455,y+(r-(.018 if long else .013))*cos(t),z+(r-(.018 if long else .013))*sin(t)),
                   .0012 if long else .0006,'Gauge' if t>.231 else 'Clasp',6)
        g.tube((.453,y,z),(.453,y+(r-.014)*cos(a),z+(r-.014)*sin(a)),.002,'MeterRed',8)
        g.tube((.45,y,z),(.456,y,z),.006,'Gunmetal',12)
    g.box((.45,-.411,.858),(.007,.063,.015),'Instruments')
    for yy in [-.48,-.447,-.36,-.344]:g.box((.45,yy,.824),(.008,.009,.006),'Telltale')
    g.tube((.494,-.406,.852),(.31,-.41,.947),.044,'Moulding',24)
    for s in [-1,1]:
        g.tube((.385,-.406,.922),(.351,-.406+s*.158,.936),.008,'Seal',10)
        g.tube((.351,-.406+s*.134,.936),(.339,-.406+s*.198,.938),.016,'Moulding',12)
def dash_and_meter():
    g=Mesh('Right_Hand_Drive');f=Mesh('Meter_Buttons')
    rows=[]
    for y in np.linspace(-.735,.735,23):
        h=.064*exp(-((y+.413)/.189)**4)
        rows.append([(x+.049*(y/.754)**4,y,zz+h*w) for x,zz,w in [
             (.885,.604,0),(.954,.776,0),(.973,.891,0),(.91,.924,0),(.72,.931,.4),(.593,.924,.981),(.528,.909,1.),(.504,.887,.984),(.498,.801,0),(.552,.68,0),(.615,.589,0)]])
    capped(g,rows,'LeatherGrey')
    rounded_panel(g,(.491,-.407,.871),.462,.214,.036,'Moulding',0,.048)
    instrument_cluster(g)
    rounded_panel(g,(.499,.376,.726),.522,.147,.025,'GearCloth',0,.022)
    rounded_panel(g,(.479,.374,.749),.129,.032,.013,'Moulding',0,.009)
    for y in [-.648,-.118,.137,.646]:
        rounded_panel(g,(.484,y,.845),.127,.072,.031,'Instruments',0,.011)
        for j in range(5):g.box((.463,y,.818+j*.012),(.012,.114,.0037),'WheelShade')
        g.box((.455,y,.845),(.012,.023,.009),'Silver')
    g.box((.46,.019,.659),(.124,.315,.249),'Moulding')
    rounded_panel(g,(.393,.019,.715),.281,.082,.023,'Instruments',0,.009)
    rounded_panel(g,(.378,.019,.722),.155,.046,.01,'Panel',0,.006)
    for y in [-.086,.118]:
        g.tube((.382,y,.722),(.358,y,.722),.02,'Seal',15)
        g.ring((.357,y,.722),(1,0,0),.017,.002,'Rim',16,6)
    for y in [-.072,.018,.108]:
        g.tube((.399,y,.626),(.35,y,.626),.032,'Seal',22)
        g.ring((.347,y,.626),(1,0,0),.029,.0023,'Silver',20,6)
        g.box((.346,y-.01,.642),(.003,.004,.014),'LensWhite',(0,0,0))
    g.box((.382,-.114,.845),(.028,.046,.035),'Clasp')
    # Separate meter mounted on a bracket, facing the cabin. Readout is passive by default.
    g.box((.584,.065,.932),(.136,.156,.048),'Moulding')
    rounded_panel(g,(.565,.064,1.003),.262,.123,.091,'Instruments',0,.016)
    rounded_panel(g,(.516,.065,1.012),.238,.075,.01,'FareGlass',0,.008)
    for j in range(5):f.box((.508,.15-.043*j,.961),(.02,.031,.015),'Clasp' if j==0 else 'GearCloth')
    for value,y,z,w,h,k in [('HK$',.145,1.014,.054,.019,'FareYellow'),('29.50',.033,1.014,.132,.04,'MeterRed')]:
        ob=flat_label('Meter_Readout',value,(.509,y,z),h,k,-pi*.5);align_flat(ob,w,h)
    for i in range(6):f.box((.511,.155-i*.007,.989),(.005,.003,.006),'Telltale')
    # Column shift, brake pedal, throttle and console boot are separate solids.
    for y,z,w in [(-.337,.338,.115),(-.525,.314,.058)]:
        g.tube((.651,y,.575),(.533,y,z),.015,'Graphite',9)
        g.box((.513,y,z),(.032,w,.083),'Moulding',(0,-.235,0))
        for i in range(4):g.box((.494,y,z-.024+i*.016),(.004,w*.85,.006),'WheelShade')
    g.box((.084,.001,.383),(.275,.176,.044),'Instruments')
    g.cyl(.074,.011,.442,.059,.109,'Seal',21,.024)
    g.tube((.074,.011,.465),(.047,.011,.556),.013,'Chrome',14)
    g.ell((.035,.011,.569),(.047,.036,.039),'Moulding',17,8)
    g.tube((-.244,.03,.399),(-.011,.044,.448),.017,'Seal',12)
    g.finish(.0021);f.finish(.0008)


def doorways():
    o=Mesh('Apertures_and_rebates')
    for s in (-1,1):
        for x in [centre_seam,front_seam]:
            o.box((x,s*.756,.567),(.067,.109,.717),'Oxblood')
            o.box((x,s*.762,.567),(.059,.116,.681),'Rocker')
            for d in (-1,1):o.tube((x+d*.031,s*.735,.259),(x+d*.031,s*.735,.886),.006,'Wiper',9)
        xs=[(rear_fold(back_seam,z),z) for z in np.linspace(.446,.937,16)]
        o.path([(x,s*.751,z) for x,z in xs],.031,'Rocker',10)
        o.path([(x-.021,s*.759,z) for x,z in xs],.008,'Wiper',9)
        for x0,x1 in [(-.912,centre_seam-.037),(centre_seam+.037,front_seam-.031)]:
            o.box(((x0+x1)*.5,s*.751,.229),(x1-x0,.104,.056),'Rocker')
            o.box(((x0+x1)*.5,s*.74,.26),(x1-x0-.057,.081,.017),'Moulding')
            o.box(((x0+x1)*.5,s*.743,.271),(x1-x0-.138,.052,.008),'Sill')
            for y in [.726,.744,.761]:
                o.box(((x0+x1)*.5,s*y,.276),(x1-x0-.153,.003,.004),'Gunmetal')
            for z in (.329,.761):
                o.tube((x1+.012,s*.774,z),(x1+.029,s*.796,z),.013,'Steel',11)
    o.finish(.002)

def build(reset=True):
    if reset:clean()
    _taxi_materials()
    body=Mesh('Coachwork');edge=Mesh('Body_Mouldings');pillars=Mesh('Silver_Roof_Pillars');trim=Mesh('Window_Seals')
    glass=Mesh('Cabin_Glazing');f=Mesh('Front_Grille');l=Mesh('Dual_Lamps')
    c=Mesh('Taxi_Sign');base=Mesh('Undertray');bump=Mesh('Wrap_Bumpers')
    body.box((0,0,.176),(3.93,1.237,.061),'Graphite')
    base.box((-.04,0,.182),(1.92,1.51,.055),'Seal')
    base.tube((-2.317,-.535,.174),(-1.44,-.535,.174),.031,'Steel',16)
    base.tube((-2.32,-.535,.174),(-2.31,-.535,.174),.027,'Black',16)
    for s in (-1,1):
        for a,b in [(-2.304,back_seam-.003),(front_seam+.003,2.305)]:skin(body,s,a,b,road,bottom)
    _roof_and_glass(body,pillars,trim,glass,edge)
    _sills_and_liners(edge,base)
    _curved_ends(body,edge,bump,f,l)
    doors,children=_doors(edge)
    _roof_lamp(c)
    for m,w in [(bump,0),(body,0),(edge,0),(pillars,0),(trim,0),(glass,0),(f,.00056),(l,0),(c,0),(base,.0018)]:
        m.finish(w)
    doorways();seats_and_cabin();dash_and_meter()
    steering=_steering()
    wheels={}
    for x,ax in [(ax1,'F'),(ax2,'R')]:
        for sign,side in [(-1,'R'),(1,'L')]:
            label='Wheel_'+ax+side
            wheels[label]=tire(x,sign*.733,sign,label)
    bpy.context.view_layer.update()
    for ob,parent in children:
        world=ob.matrix_world.copy();ob.parent=parent;ob.matrix_world=world
    root=empty('HK_Taxi');root.empty_display_type='PLAIN_AXES';root.empty_display_size=.312
    for ob in list(bpy.context.scene.objects):
        if ob.type=='MESH' and ob.parent is None:ob.parent=root
    bpy.context.view_layer.update()
    for key,door in doors.items():
        door['axis_blender']='Z';door['max_open_deg']=(-1 if key[-1]=='L' else 1)*(66 if key[-2]=='F' else 61)
        door['role']='Passenger exit, left kerb' if key=='Door_RL' else 'Saloon hinged door'
    for key,wheel in wheels.items():
        wheel['rolling_radius_m']=R;wheel['rolling_axis']='Y';wheel['steering']=key[-2]=='F'
    root['nominal_hull_LWH_m']=[4.695,1.695,1.515]
    root['wheelbase_m']=ax1-ax2;root['RHD']=True
    return root,wheels,doors,steering

