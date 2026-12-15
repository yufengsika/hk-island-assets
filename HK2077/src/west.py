"""HK2077 v2.0 | West Kowloon, suspended district, Austin and harbour air terminal.

Static assets, in metres. X points east, Y north. Indices 01-03 correspond to
the art direction atlas, spatial layout is an original speculative proposal.
"""
from math import sin, cos, pi, radians, atan2, hypot, sqrt

TAU = 2*pi
WK = {
    'anod':   ('#566671', .71, .38),
    'baffle': ('#252f37', .58, .41),
    'frame':  ('#394148', .7, .36),
    'rivet':  ('#869099', .58, .46),
    'pearl':  ('#d6d3c8', .63, .33),
    'cable':  ('#ad9a77', .62, .42),
    'glassA': ('#28465b', .49, .21),
    'glassB': ('#436575', .53, .25),
    'glassC': ('#1d343f', .6, .19),
    'glassD': ('#35565c', .52, .24),
    'spand':  ('#141e28', .54, .41),
    # Neutral daylight values, using transmission colour rather than backlighting entire windows.
    'warm':   ('#685844', .26, .4, .013),
    'warm2':  ('#a78961', .24, .34, .037),
    'warm3':  ('#858378', .31, .32, .015),
    'hotel':  ('#655444', .22, .34, .009),
    'bay':    ('#263e49', .42, .35),
    'lagoon': ('#305c69', .34, .33),
    'titan':  ('#788693', .55, .36),
    'pale':   ('#839696', .47, .34),
    'sky':    ('#49667e', .51, .33),
    'haze':   ('#366376', .41, .3),
    'coal':   ('#30434d', .4, .34),
    'slate':  ('#404e5a', .44, .34),
    'blindA': ('#53616a', .33, .36),
    'blindB': ('#515856', .37, .41),
    'blindC': ('#474d51', .25, .38),
    'blindD': ('#655b51', .23, .4),
    'baylit': ('#a6865d', .28, .31, .019),
    'bronze': ('#906142', .58, .37),
    'moss':   ('#3c583c', .04, .79),
    'grass':  ('#738543', .05, .77),
    'pine':   ('#223e31', .02, .81),
    'brick':  ('#886552', .09, .63),
    'sand':   ('#ad9d83', .11, .62),
    'joint':  ('#485154', .12, .71),
    'clay':   ('#c36639', .11, .64),
    'umber':  ('#715440', .22, .58),
    'plum':   ('#753243', .25, .41),
    'jade2':  ('#42615a', .21, .41),
    'low':    ('#dfb77a', .09, .36, .14),
    'apron':  ('#5c6266', .09, .74),
    'tiles':  ('#86796d', .17, .52),
    'graph':  ('#1c272d', .22, .46),
    'coral':  ('#d23a2a', .44, .36),
    'tanger': ('#dc551b', .31, .41),
    'caution':('#e8a22c', .24, .51),
    'ox':     ('#356665', .52, .42),
    'jade':   ('#235351', .38, .58),
    'reefs':  ('#191f24', .37, .29),
    'koi':    ('#ff5032', .23, .37, 1.15),
    'tail':   ('#e81526', .32, .33, 1.23),
    'neon':   ('#ff9245', .22, .36, 1.43),
    'cream':  ('#ffe5b9', .17, .36, 1.07),
    'paper':  ('#ded7bd', .18, .49),
    'rubine': ('#b41431', .36, .28),
    'rail':   ('#b3b9c1', .79, .24),
    'screen': ('#12222a', .29, .23),
    'rubber': ('#1e2226', .14, .62),
    'asphalt':('#353c44', .13, .79),
    'leaves': ('#445629', .05, .81),
}
def octo(x,y,w,d,c):
    l,r,b,t = x-w/2,x+w/2,y-d/2,y+d/2
    return [(l+c,b),(r-c,b),(r,b+c),(r,t-c),(r-c,t),(l+c,t),(l,t-c),(l,b+c)]

def ellipse(x,y,rx,ry,n):
    return [(x+rx*cos(i*TAU/n),y+ry*sin(i*TAU/n)) for i in range(n)]

def level(p,z):
    return [(x,y,z) for x,y in p]

def interp(a,b,t):
    return tuple(x*(1-t)+y*t for x,y in zip(a,b))

def letter(s,origin,u,v,paths,width,mat):
    def vertex(i,j):
        return tuple(a+b*i+c*j for a,b,c in zip(origin,u,v))
    for pts in paths:
        for a,b in zip(pts,pts[1:]):
            s.beam(vertex(*a),vertex(*b),width,width,mat)

def build(s):
    for name,(col,met,rough,*emit) in WK.items():
        s.mat('wk_'+name,col,metal=met,rough=rough,emit=(emit or [0.])[0])
    s.mat('wk_shop','#b5cdcd',metal=.075,rough=.24,alpha=.245)
    s.mat('wk_lite','#538294',metal=.21,rough=.21,alpha=.42)
    pillars(s)
    suspended(s)
    skyline_rail(s)
    harbour(s)
    austin(s)
    station_parts(s)
    apron_parts(s)
    arcade(s)
    air_lounge(s)
    s.camera('01.WK09_Exchange',(732,2251,352),(465,2340,370),lens=20.8)
    s.camera('01.Harbour_West',(-268.,788.,100.7),(407,2336,418),28.)
    s.camera('01.Harbour_Promenade',(457.,1020.,9.2),(321,2321,394),23.6)
    s.camera('01.WK09_Terrace',(419.,2160.76,330.16),(311,2153.9,345.23),22.3)
    s.camera('01.WK09_Diagonal',(-301.,1821.,528.),(487.,2327.,399.6),22.)
    s.camera('01.WK09_South',(1360,1340,550),(370,2340,469),lens=21)
    s.camera('01.WK09_Freight',(444,2038,256),(348,2218,337),lens=27)
    s.camera('01.WK09_Platform',(567,2325,332.82),(508,2331,334.55),lens=28)
    s.camera('02.Austin_Canyon',(803.12,1953.34,6.82),(705.2,1979.66,25.86),lens=18.6)
    s.camera('02.Austin_K9',(797.2,1952.8,7.3),(751.3,1987.9,22.6),lens=23)
    s.camera('03.Harbour_Airport',(-107,2103,284.2),(-129,2078,280.9),lens=23)
    s.camera('03.AirTaxi',(-135,2098,284),(-122.5,2089.5,281.4),lens=35)
    s.camera('03.Airport_Exterior',(-210,2159,291),(-85,2092,272),lens=24)

def tower(s,name,x,y,w,d,z0,z1,typ,finish='A',bulk=False):
    """Stepped blade with ventilating belt floors, corner exoskeleton and roof fins."""
    B=s.box
    h=z1-z0
    key=name.rsplit('.',1)[-1]
    # Individual envelopes retain their measured plinth centres and footprints.
    profile={
        'NorthSpine':   ('wk_titan','wk_glassA',[0,.24,.51,.735,.874],.062,.052),
        'AirGateway':   ('wk_rivet','wk_lagoon',[0,.18,.48,.65,.86,.94],.037,.041),
        'EastVault':    ('wk_bronze','wk_sky',[0,.31,.53,.695,.875],.054,.061),
        'StationBlade': ('wk_titan','wk_glassC',[0,.3,.56,.74,.916],.078,.065),
        'SouthKeel':    ('wk_anod','wk_coal',[0,.35,.68,.91],.051,.058),
        'Bauhinia':     ('wk_frame','wk_glassC',[0,.46,.79,.91],.065,.03),
        'Annex':        ('wk_bronze','wk_bay',[0,.66,.90],.068,.041),
        'Exchange':     ('wk_pale','wk_haze',[0,.48,.84],.144,.091),
        'Hotel':        ('wk_titan','wk_lagoon',[0,.7,.94],.09,.08),
        'Court':        ('wk_sand','wk_glassD',[0,.33,.59,.88],.091,.063),
        'Civic':        ('wk_titan','wk_glassA',[0,.47,.83],.04,.06),
        'Bell':         ('wk_slate','wk_sky',[0,.63,.89],.17,.06),
        'Harbour':      ('wk_titan','wk_glassC',[0,.48,.86],.175,.094),
        'Gallery':      ('wk_anod','wk_lagoon',[0,.45,.76,.86],.108,.076),
        'Seven':        ('wk_cable','wk_sky',[0,.68,.9],.064,.115),
        'Finance':      ('wk_frame','wk_coal',[0,.29,.655,.82],.064,.086),
    }
    edge,glass,cuts,sxstep,systep=profile[key]
    s.group(name+'.Core')
    def belt(xp,yp,wp,dp,z,zp,c,mat):
        s.slab(octo(xp,yp,wp,dp,c),z,zp,mat)
    bottom = z0 + (17.5 if bulk else 6.5)
    belt(x,y,w,d,z0,bottom,min(w,d)*.13,'wk_graph')
    belt(x,y,w*.96,d*.96,z0+.25,bottom+2,min(w,d)*.12,'wk_frame')
    belt(x,y,w+1,d+1,bottom-2,bottom,min(w,d)*.13,edge)
    for i in range(10 if bulk else 6):
        sx=x+(i/(9 if bulk else 5)-.5)*.7*w
        B((sx,y-d/2-.2,(bottom+z0)/2),(w*.032,1,bottom-z0),edge)
    # Storey heights vary between the core and office wings.
    faceheight=4.35 if bulk else 4.05
    # Curtain-wall lite strips are independent vertical faces, ordered CCW.
    for j,(f,g) in enumerate(zip(cuts,cuts[1:])):
        a=bottom if j==0 else z0+h*f
        b=z0+h*g
        wp=w*(1-j*sxstep); dp=d*(1-j*systep)
        xp=x+j*w*(.021 if typ in (0,3) else -.021)
        yp=y+j*d*(.017 if typ%2 else -.018)
        c=min(wp,dp)*[.11,.18,.07,.15][typ%4]
        pts=octo(xp,yp,wp,dp,c)
        n=max(2,round((b-a)/faceheight))
        dz=(b-a)/n
        s.group(name+'.Core')
        s.slab(pts,a,b,glass)
        for kk in (0,1):
            belt(xp,yp,wp+1.6,dp+1.6,a+kk*dz*.7,a+kk*dz*.7+.86,c,edge)
        belt(xp,yp,wp+.75,dp+.75,a+.86,a+dz*.7,c,'wk_spand')
        belt(xp,yp,wp+.85,dp+.85,b-.72,b,c,edge)
        s.group(name+'.Curtain')
        for k in range(0,8,2):
            A,E=pts[k],pts[k+1]
            nx,ny=[(0,-1),(1,0),(0,1),(-1,0)][k//2]
            L=hypot(E[0]-A[0],E[1]-A[1])
            def P(t,z,offset):
                return (A[0]+(E[0]-A[0])*t+nx*offset,A[1]+(E[1]-A[1])*t+ny*offset,z)
            def panel(t1,t2,z,zt,offset,col):
                s.face([P(t1,z,offset),P(t2,z,offset),P(t2,zt,offset),P(t1,zt,offset)],col)
            bars=max(5,round(L/(3.28 if bulk else 2.71)))
            deep=key in ('Gallery','Bauhinia','Finance','Annex','Bell')
            for i in range(1,n):
                z=a+i*dz
                panel(0.,1.,z-.29,z+.49,.115,'wk_spand' if i%8 else 'wk_coal')
                # Tenant groups repeat across two or three floors. A narrow warm
                # ceiling is visible through a tinted lite, never a glowing rectangle.
                run=(i//3+int(x*.17)+2*j+k)%19
                if run not in (2,6,13,15):
                    code=(i//2+int(x)+3*j+9*k)%17
                    start=(run*7+i//4)%max(2,bars-3)
                    end=min(bars,start+1+code%max(2,bars//3))
                    left=(start+.055)/bars
                    right=(end-.055)/bars
                    tone=['wk_blindA','wk_blindC','wk_blindB','wk_slate','wk_blindA','wk_blindD','wk_blindB'][code%7]
                    panel(left,right,z+.53,z+dz-.35,.053,tone)
                    if run%4==0 or (i%9==4 and run%2):
                        panel(left,right,z+dz-.74,z+dz-.49,.081,'wk_baylit')
                    if deep and i%3:
                        panel(left,right,z+.54,z+1.08,.075,'wk_bay')
                if deep:
                    # True overhanging spandrels with exposed underside and recessed shadow face.
                    s.face([P(0,z+.46,.14),P(1,z+.46,.14),P(1,z+.46,.59),P(0,z+.46,.59)],'wk_frame')
                    panel(0,1,z+.46,z+.57,.59,edge)
                if i%11==0 and key in ('EastVault','AirGateway','Gallery','Harbour'):
                    s.beam(P(0,z+.53,.52),P(1,z+.53,.52),1.42,.51,edge)
            for i in range(1,bars):
                w0=.064 if i%3 else .112
                panel(i/bars-w0/L,i/bars+w0/L,a+.1,b-.1,.18,edge)
                if (i%5==0 or (deep and i%3==1)) and key!='Annex':
                    s.beam(P(i/bars,a,.47),P(i/bars,b,.47),.51 if bulk else .29,1.27 if bulk else 1.09,edge)
                if key=='EastVault' and i%5==1:
                    s.beam(P(i/bars,a,1.09),P(i/bars,b,1.09),1.2,2.31,'wk_titan')
                if key in ('Civic','StationBlade') and i in (2,bars-2):
                    s.beam(P(i/bars,a,1.21),P(i/bars,b,1.21),1.33,2.57,'wk_anod')
            for i in (0.,1.):
                s.beam(P(i,a,.29),P(i,b,.29),1.24,1.38,edge)
        s.group(name+'.Fins')
        for k in range(1,8,2):
            A,E=pts[k],pts[(k+1)%8]
            xx=1 if A[0]>xp else -1
            yy=1 if A[1]>yp else -1
            if bulk:
                u=(A[0]+xx,E[1]+yy)
                v=(E[0]+xx,A[1]+yy)
                mid=interp(A,E,.5)
                # Short corner diagonals terminate at girders, independent of window mesh.
                for i in range(0,n,8):
                    z=a+dz*i
                    lo=(A if i%16 else E); hi=(E if i%16 else A)
                    s.beam((lo[0]+xx*.65,lo[1]+yy*.65,z),(hi[0]+xx*.65,hi[1]+yy*.65,min(b,z+8*dz)),.85,1.33,'wk_frame')
                B((mid[0]+xx*.41,mid[1]+yy*.41,(a+b)/2),(.72,.72,b-a),'wk_cable')
            if k==1 or k==5:
                B((A[0],A[1]+yy*1.13,(a+b)/2),(.34,.31,b-a),'wk_neon' if j==len(cuts)-2 else 'wk_rivet')
        if bulk:
            for side in (-1,1):
                L=xp+side*(wp/2-.8)
                B((L,yp+side*.16*dp,(a+b)/2),(3.65,.105*dp,b-a),'wk_frame')
                for k in (-1,1):
                    B((L+2*side,yp+side*.16*dp+k*.038*dp,(a+b)/2),(.68,.86,b-a),edge)
        if bulk or key in ('Gallery','Bauhinia','Civic','Finance','Bell'):
            plant_band(s,name,j,xp,yp,wp,dp,c,a,dz,edge)
    # Finish above the last occupied band, never changing the surveyed overall height.
    roof_form(s,name,key,xp,yp,wp,dp,c,b,z1,edge,glass)
def plant_band(s,name,j,x,y,w,d,c,z,dz,edge):
    """Inlet blades and an inspection shelf over each building-specific mechanical return."""
    s.group(name+'.Plant')
    B=s.box
    for side in (-1,1):
        sy=y+side*d/2
        L=w-2*c
        for k in range(4):
            B((x,sy+side*.72,z+dz*(.24+.112*k)),(L,.58,.146),'wk_anod' if k<3 else edge)
        if j:
            B((x,sy+side*.91,z+.62),(L+1.12,2.36,.42),'wk_frame')
            B((x,sy+side*2,z+1.71),(L,.09,.11),'wk_cable')
            for r in range(5):
                B((x+L*(r/4-.5),sy+side*2,z+1.12),(.112,.112,1.15),'wk_cable')
        if j or 'CBD' in name:
            sx=x+side*w/2
            for k in (0,1,2):
                B((sx+side*.79,y,z+dz*(.27+.153*k)),(.73,d-2*c,.19),edge)

def roof_form(s,name,key,x,y,w,d,c,low,top,edge,glass):
    """Different programmes define each silhouette. All sit on the last occupied plate."""
    s.group(name+'.Crown')
    B=s.box
    h=top-low
    def plate(a,b,u,v,width,depth,m,f=.115):
        s.slab(octo(x+w*u,y+d*v,w*width,d*depth,min(w*width,d*depth)*f),low+h*a,low+h*b,m)
    def marker(a,b,p):
        z=low+h*p
        s.rod((x+w*a,y+d*b,z-1.14),(x+w*a,y+d*b,z-.31),.12,'wk_anod',n=6)
        s.ball((x+w*a,y+d*b,z-.19),(.19,.19,.19),'wk_tail',n=6)
    if key in ('NorthSpine','StationBlade','Finance'):
        # Swept crown. A faceted steel diagrid meets a sharply raked glazed return.
        t=1 if key=='NorthSpine' else -1
        a=octo(x,y,w*.997,d*.997,c*.98)
        b=octo(x+w*t*.113,y+d*.025,w*.724,d*.81,c*.7)
        bottom=level(a,low)
        def head(q):
            return (q[0],q[1],low+h*(.71+.28*t*(q[0]-(x+w*t*.113))/(w*.362)))
        roof=[head(q) for q in b]
        s.loft([bottom,roof],glass)
        for i in range(8):
            k=(i+1)%8
            p,q=bottom[i],bottom[k]
            r,v=roof[i],roof[k]
            n=10 if i%2==0 else 3
            s.beam(r,v,1.76,1.31,edge)
            for m in range(n):
                a=interp(p,q,m/n); b=interp(r,v,m/n)
                s.beam(a,b,.73 if m%4 else 1.79,.89 if m%4 else 1.89,edge)
            for j in range(1,10):
                s.beam(interp(p,r,j/10),interp(q,v,j/10),.42,.45,'wk_spand')
            if i%2==0:
                s.beam(p,v,2.47,2.38,'wk_frame')
                s.beam(q,r,2.23,2.12,'wk_frame')
        # One high external service blade carries the roof access mast.
        width=w*.081
        B((x+t*w*.438,y,low+.461*h),(width,d*.201,h*.922),'wk_anod')
        B((x+t*w*.475,y-d*.096,low+.465*h),(width*.15,d*.037,h*.93),'wk_cable')
        marker(.444*t,0,.924)
    elif key=='EastVault':
        # Split upper core and a sky lobby spanning the air gap. The lower 
        # bar sits off-centre and is visible from both sides of the harbour.
        plate(0,.175,0,0,.968,.975,'wk_bay')
        for k in (-1,1):
            topfrac=.96 if k==1 else .747
            plate(.17,topfrac,.276*k,.021,.364,.852,'wk_sky')
            plate(topfrac-.024,topfrac,.276*k,.021,.38,.87,'wk_anod')
            for j in range(1,10):
                a=.178+(topfrac-.18)*j/10
                plate(a,a+.009,.276*k,.021,.378,.861,'wk_coal' if j%4 else 'wk_rivet')
            for j in (-1,1):
                xx=x+.276*w*k
                for i in (-1,1):
                    B((xx+w*.135*i,y+d*.422*j,low+h*(.17+topfrac)/2),(2.58,2.12,(topfrac-.17)*h),'wk_frame')
            plate(topfrac,topfrac+.033,.265*k,.026,.273,.64,'wk_titan')
            marker(.263*k,.026,topfrac+.039)
        plate(.603,.692,0,.154,.914,.39,'wk_frame')
        plate(.616,.678,0,.154,.921,.4,'wk_haze')
        for k in (-1,1):
            s.beam((x-w*.095*k,y-d*.035,low+.167*h),(x+w*.095*k,y-d*.035,low+.604*h),1.39,1.5,'wk_bronze')
    elif key in ('AirGateway','Gallery','Court','Seven'):
        # Glazed cantilevers, independent support webs and a detached oval lookout.
        plate(0,.56,-.075,.061,.68,.64,'wk_frame')
        plate(.18,.23,0,0,1.08,1.04,edge,.185)
        plate(.24,.58,0,.015,.966,.911,'wk_haze',.195)
        plate(.58,.625,0,.015,1.109,1.028,'wk_pale',.195)
        for k in (-1,1):
            for j in range(7):
                px=x+w*(j-3)*.088
                B((px,y+d*(.015+.456*k),low+.41*h),(.36,.57,.35*h),'wk_anod')
                s.beam((px,y+d*.284*k,low),(px,y+d*.438*k,low+h*.201),.78,.81,'wk_frame')
        s.slab(ellipse(x-.14*w,y,.219*w,.28*d,20),low+h*.624,low+h*.845,'wk_sky')
        s.slab(ellipse(x-.14*w,y,.265*w,.311*d,20),low+h*.845,low+h*.881,'wk_anod')
        plate(.625,.991,.255,.124,.165,.444,'wk_frame')
        marker(.251,.118,1.)
    elif key in ('Bauhinia','Civic','Harbour'):
        # An open roof garden, with maintenance cores offset from one another.
        for i in range(3):
            p=.302*i
            plate(p,p+.28,.071*i,.065*i,1.-i*.221,.976-i*.238,glass)
            plate(p+.272,p+.302,.071*i,.065*i,1.063-i*.221,1.05-i*.238,edge)
            for u in range(3):
                B((x+w*(i*.071-.174+u*.17),y+d*(.065*i-.467+.119*i),low+h*(p+.307)),(.14*w,1.89,.77),'wk_moss')
        plate(.904,.998,.158,.163,.392,.31,'wk_frame')
    else:
        plate(0,.77,0,0,.917,.941,'wk_coal')
        for i in range(7):
            plate(i*.104,i*.104+.023,0,0,.951,.967,'wk_anod')
        plate(.769,.84,0,0,1.067,1.063,edge)
        plate(.84,.99,-.14,.14,.5,.557,'wk_frame')
    if key in ('Gallery','Exchange','Civic','Bell'):
        s.group(name+'.RoofPlant')
        for i in range(3):
            xx=x+w*(.172+.098*i); yy=y-.236*d
            base=.625 if key=='Gallery' else .604 if key=='Civic' else .84
            B((xx,yy,low+h*(base+.027)),(w*.095,d*.19,h*.055),'wk_anod')
            s.rod((xx,yy,low+h*(base+.053)),(xx,yy,low+h*(base+.09)),min(w*.038,d*.053),'wk_frame',n=10)

def pillars(s):
    for name,x,y,w,d,h,t,f in [
        ('WK.01.A.NorthSpine',440,2630,144,136,1004,2,'A'),
        ('WK.03.B.AirGateway',-32,2114,100,112,639,1,'C'),
        ('WK.01.C.EastVault',930,2410,119,123,817,3,'D'),
        ('WK.01.D.SouthKeel',531,2190,82,84,310,1,'B'),
        ('WK.01.E.StationBlade',453,2394,68,64,718,0,'C')]:
        tower(s,name,x,y,w,d,5,h,t,f,True)
    # Diamond braces at structural legs and large masked access portals.
    for tag,x,y,w,d,h in [('A',440,2630,144,136,262),('C',930,2410,119,123,255),('D',531,2190,82,84,282)]:
        s.group('WK.01.'+tag+'.Rakers')
        for e in (-1,1):
            for sy in (-1,1):
                p=(x+e*.31*w,y+sy*.49*d,4.7)
                q=(x+e*.385*w,y+sy*.48*d,h*.58)
                r=(x+e*.22*w,y+sy*.50*d,h)
                s.beam(p,q,8.1,9.8,'wk_frame'); s.beam(q,r,7.2,8.9,'wk_frame')
                s.beam((p[0],p[1]+sy*5,p[2]),(q[0],q[1]+sy*5,q[2]),1.25,1.12,'wk_rivet')
        for i in range(4):
            s.box((x+(i-1.5)*.115*w,y-d/2-.25,9.6),(.097*w,.85,8.8),'wk_glassC')
        s.box((x,y-d/2-2.5,14.5),(.575*w,5.8,.64),'wk_anod')
        s.box((x,y-d/2-5.3,14.3),(.575*w,.23,.32),'wk_cream')

def girder(s,a,b,h0,h1,num,thick=1.3,tint='wk_frame'):
    for z in (h0,h1):
        s.beam((*a,z),(*b,z),thick*1.6,thick*1.4,tint)
    for i in range(num):
        p,q=interp(a,b,i/num),interp(a,b,(i+1)/num)
        s.beam((*p,h0 if i%2 else h1),(*q,h1 if i%2 else h0),thick,thick,'wk_rivet')
        if not i%2:
            s.beam((*p,h0),(*p,h1),thick*1.1,thick*.91,tint)

def anchor(s,foot,head,scale):
    """External fork, clevis pin, tapered socket collars and individual stay."""
    B=s.box
    L=sqrt(sum((a-b)**2 for a,b in zip(foot,head)))
    V=tuple((q-p)/L for p,q in zip(foot,head))
    H=hypot(*V[:2]); ax=(-V[1]/H,V[0]/H,0)
    def slide(t,side=0): return tuple(p+scale*(v*t+w*side) for p,v,w in zip(foot,V,ax))
    yaw=atan2(V[1],V[0])
    B(slide(-.1),(9*scale,7*scale,1.5*scale),'wk_anod',yaw=yaw)
    for k in (-1,1):
        s.beam(slide(-1,k*1.8),slide(4,k*1.8),1.2*scale,3.4*scale,'wk_frame')
    s.rod(slide(3,-3.),slide(3,3.),1.2*scale,'wk_cable',n=12)
    s.rod(slide(3,-3.3),slide(3,3.3),.68*scale,'wk_rivet',n=10)
    s.rod(slide(2),slide(10),1.32*scale,'wk_anod',n=10)
    s.rod(slide(9),slide(15),.87*scale,'wk_cable',n=10)
    for k in [7,9,13]:
        s.rod(slide(k),slide(k+.75),(1.5 if k<10 else 1.05)*scale,'wk_pearl',n=10)
    s.rod(slide(14),head,.52*scale,'wk_cable',n=8)
    s.rod(head,interp(head,foot,9*scale/L),1.31*scale,'wk_anod',n=10)
    s.rod(head,interp(head,foot,3*scale/L),1.72*scale,'wk_rivet',n=10)

def shops(s,tag,x0,x1,y,z0,count,nstories=2,depth=22):
    s.group(tag+'.Atrium')
    B=s.box
    w=x1-x0; mx=(x1+x0)/2; bay=w/count
    for levelno in range(nstories):
        z=z0+levelno*6.25
        B((mx,y+depth/2,z+.28),(w+3,depth+3,.56),'wk_anod')
        B((mx,y+depth-1,z+3.3),(w,2,6.05),'wk_graph')
        for i in range(count+1):
            X=x0+i*bay
            B((X,y,z+3.1),(.62,.89,6.22),'wk_rivet')
            if i==count: continue
            mat=['wk_warm','wk_hotel','wk_warm3','wk_warm2','wk_warm'][i%5]
            B((X+bay/2,y+min(depth-1.56,5.94),z+3.1),(bay-.69,.24,5.3),mat)
            if levelno:
                B((X+bay/2,y+.32,z+3.24),(bay-.64,.083,5.21),'wk_shop')
            else:
                # Keep real clear openings between the two mullions on the public level.
                # The leaves slide into the side bays. Only the transom spans the door.
                mid=X+bay*.5
                jamb=.113*bay
                outer=.5*bay-.32
                for side in (-1,1):
                    B((mid+side*(outer+jamb)/2,y+.32,z+3.24),(outer-jamb,.083,5.21),'wk_shop')
                    B((mid+side*(jamb+.156),y+.09,z+1.91),(.053,.097,.74),'wk_cable')
                B((mid,y+.32,z+4.975),(2*jamb,.083,1.74),'wk_shop')
                B((mid,y+.201,z+4.085),(2*jamb+.11,.164,.112),'wk_frame')
                # Lower entrance stairs terminate flush with the 0.56 m plinth.
                # Their front edge is 2.70 m from the glazing datum.
                stair_w=2*jamb+1.14
                for step in range(4):
                    rise=(step+1)*.14
                    front=y-2.7+step*.30
                    B((mid,front+.15,z+rise/2),(stair_w,.3,rise),'wk_tiles')
                    B((mid,front+.04,z+rise+.002),(stair_w-.1,.047,.004),'wk_paper')
                for side in (-1,1):
                    xx=mid+side*(stair_w/2-.087)
                    s.beam((xx,y-2.70,z+.91),(xx,y-1.50,z+1.47),.062,.067,'wk_rail')
                    for e in (0,1):
                        B((xx,y-2.69+e*1.18,z+.51+e*.50),(.068,.068,.921),'wk_anod')
            B((X+.21,y+2.83,z+3.1),(.36,5.57,5.32),'wk_umber')
            B((X+bay/2,y+2.66,z+4.73),(.78*bay,.176,.087),'wk_low')
            B((X+bay/2,y+2.71,z+1.12),(bay*.66,.91,1.14),'wk_blindC')
            B((X+bay/2,y+2.71,z+1.74),(bay*.69,1.07,.096),'wk_sand')
            for m in range(3):
                B((X+bay*(.244+.229*m),y+2.81,z+2.04),(.17*bay,.58,.51),['wk_titan','wk_bronze','wk_ox'][(i+m)%3])
            for k in (0,1):
                B((X+bay*(.387+.226*k),y+.201,z+2.32),(.098,.164,3.54),'wk_frame')
            B((X+bay/2,y-.08,z+5.44),(bay-.43,1.3,1.23),['wk_ox','wk_rubine','wk_spand'][i%3])
            for letter_i in range(3+i%3):
                B((X+bay*.5+(letter_i-(2+i%3)/2)*.72,y-.8,z+5.45),(.44,.13,.326),'wk_low' if levelno else 'wk_warm2')
            for j in (1,2):
                B((X+bay*j/3.,y+.17,z+2.69),(.14,.21,4.29),'wk_frame')
        for xi in (x0,x1):
            B((xi,y+depth/2,z+3.13),(.12,depth,5.89),'wk_lite')
            B((xi,y+depth*.41,z+5.61),(.81,depth*.852,1.11),'wk_bronze')
            B((xi,y+depth*.57,z+.91),(.48,depth*.854,.68),'wk_slate')
            for k in range(1,5):
                B((xi,y+depth*k/5,z+3.13),(.48,.173,5.86),'wk_titan')
        B((mx,y+depth/2-1.5,z+6.115),(w+3,depth+5,.27),'wk_anod')
        B((mx,y-4.01,z+6.05),(w+3,.15,.14),'wk_low')
        if levelno==nstories-1:
            for i in range(count):
                X=x0+bay*i
                s.beam((X,y+1,z+4.78),(X,y-3.95,z+6.09),.25,.25,'wk_pearl')

def suspended(s):
    B=s.box
    # Open web girders, lower logistics layer and passenger terrace. Platforms
    # are discrete spans with their own side bracing, no single solid shelf.
    for tag,x,y,w,d,c,l,m in [
        ('Plaza',337,2323,532,347,53,298,328),
        ('Eastern',747,2361,304,204,23,302,327),
        ('Saddle',428,2534,136,106,15,304,328),
        ('EastStation',945,2306,122,110,15,299,327)]:
        s.group('WK.01.Deck.'+tag)
        p=octo(x,y,w,d,c)
        s.slab(p,l,l+3.2,'wk_frame'); s.slab(p,m-4.9,m,'wk_anod')
        s.slab(octo(x,y,w-1.1,d-1.1,c),m,m+.5,'wk_tiles')
        # A central equipment core leaves the entire outer bracing visible.
        s.slab(octo(x,y,w-46,d-46,min(c,12)),l+3.15,m-4.75,'wk_graph')
        for a,b in zip(p,p[1:]+p[:1]):
            n=max(2,round(hypot(a[0]-b[0],a[1]-b[1])/21))
            girder(s,a,b,l+3.07,m-4.98,n,1.74)
            s.beam((*a,m-.93),(*b,m-.93),.86,.64,'wk_cable')
            s.beam((*a,m-3.76),(*b,m-3.76),.7,.31,'wk_neon')
            for i in range(0,n,2):
                P=interp(a,b,i/n)
                Q=interp(a,b,min((i+1)/n,1.))
                s.beam((*P,l+1.5),(*Q,l+1.5),.96,.57,'wk_caution')
        for i in range(1,int(w//20)):
            px=x-w/2+i*20
            dy=d/2-max(0,abs(px-x)-w/2+c)
            s.beam((px,y-dy,l-.51),(px,y+dy,l-.51),3.3,2.5,'wk_anod')
    s.group('WK.01.Deck.WestApproach')
    # Deliberate chamfer at ICC. Western connector lands behind, not through ICC.
    p=[(-64,2160),(36,2138),(69,2150),(158,2195),(136,2302),(48,2287),(-64,2190)]
    s.slab(p,319,328.5,'wk_anod')
    for a,b in zip(p,p[1:]+p[:1]):
        girder(s,a,b,304,319,6,1.32)
    for x in (34,75):
        for k in (-1,1):
            s.beam((-11,2156,219),(x+42,2222+k*43,318),8.5,9.9,'wk_frame')
    s.group('WK.01.Deck.Knees')
    for a,b in [((531,2190,192),(359,2177,298)),((510,2190,219),(482,2249,298)),((465,2394,186),(316,2426,298)),((449,2395,159),(577,2275,298)),((930,2410,174),(809,2307,302)),((930,2410,229),(988,2279,299)),((440,2630,188),(405,2514,304))]:
        s.beam(a,b,11.5,13.5,'wk_frame')
        s.beam((a[0],a[1]-5,a[2]),(b[0],b[1]-5,b[2]),3.7,3.5,'wk_cable')
    # Paired fans reach independent load paths. Keep tracks clear in plan.
    s.group('WK.01.Stays.Pier09')
    for i in range(13):
        anchor(s,(128+i*28,2153.5,329),(431.5+i*2.75,2362.7,650-7.6*i),1.21)
        B((431.5+i*2.75,2366,650-7.6*i),(5.3,12.4,6.8),'wk_frame')
    s.group('WK.01.Stays.East')
    for i in range(10):
        anchor(s,(632+i*26,2459.3,328.1),(511.5,2596+6.5*i,786-i*12.2),1.26)
        B((499,2596+6.5*i,786-i*12.2),(27.8,6.7,8.2),'wk_frame')
    s.group('WK.01.Stays.Terminal')
    for i in range(7):
        anchor(s,(629+i*35,2263,328.1),(884,2387+7.5*i,637-i*22),1.02)
        B((885,2387+7.5*i,637-i*22),(13,7.1,9.1),'wk_frame')
    # Separate floorplates above the two structural decks; keep running way empty.
    for n,x,y,w,d,z,h,t,f in [
        ('Exchange',190,2390,81,68,328.5,556,3,'B'),
        ('Court',134,2358,32,38,328.5,466,0,'D'),
        ('Harbour',252,2426,38,60,328.5,483,1,'A'),
        ('Civic',318,2429,57,62,328.5,577,2,'D'),
        ('Bell',541,2421,53,66,328.5,528,1,'B'),
        ('Bauhinia',534,2244,58,74,328.5,588,0,'C'),
        ('Annex',579,2255,25,54,328.5,473,2,'D'),
        ('Gallery',679,2392,64,76,327.5,482,1,'A'),
        ('Seven',760,2381,49,59,327.5,421,0,'B'),
        ('Finance',824,2374,42,83,327.5,564,2,'C')]:
        tower(s,'WK.01.CBD.'+n,x,y,w,d,z,h,t,f)
    # The original east wall was hidden by the Annex. The display now faces
    # the railway from the shared storefront, on brackets behind its own fascia.
    s.group('WK.01.CBD.Bauhinia_LED')
    B((592.64,2254,393),(1.29,46.1,62.9),'wk_anod')
    for z in (364,384,404,423):
        for y in (2235,2273):
            B((590,y,z),(5.69,1.7,1.36),'wk_frame')
    B((593.35,2254,393),(.21,44.8,61.28),'wk_screen')
    for i in range(5):
        angle=TAU*i/5+.24
        def vertex(q,side):
            u=1.31+q*18.44
            v=5.3*q*q+side*sin(q*pi)*5.18
            return (593.61,2254+cos(angle)*u-sin(angle)*v,394+1.17*(sin(angle)*u+cos(angle)*v))
        for k in range(14):
            a,b=(k+.067)/14,(k+.94)/14
            for f,g,col in [(-1,-.03,'wk_rubine'),(.04,1,'wk_coral' if k<10 else 'wk_koi')]:
                s.face([vertex(a,f),vertex(b,f),vertex(b,g),vertex(a,g)],col)
        s.beam((593.72,2254,394),(593.72,2254+cos(angle)*7.3,394+sin(angle)*8.5),.19,.19,'wk_koi')
    for y in (2231.7,2276.3):
        B((593.53,y,393),(.21,.28,60.73),'wk_coral')
    for i in range(5):
        B((593.64,2240.4+i*6.8,369),(.23,4.58,.47),'wk_low')
    shops(s,'WK.01.Plaza.Shops',143,478,2169,328.5,23,2,21)
    shops(s,'WK.01.Eastern.Shops',629,787,2277,327.5,13,2,10)
    shops(s,'WK.01.SouthEnd',498,584,2195,328.5,8,2,9)
    shops(s,'WK.01.Promenade',145,382,2210,328.5,19,2,11)
    s.group('WK.01.CBD.Roofwalk')
    for a,b,z in [((219,2405),(248,2415),405),((270,2426),(292,2426),389),((345,2426),(429,2400),420),((485,2397),(516,2406),394),((562,2421),(652,2401),445),((706,2395),(741,2384),366),((782,2381),(805,2376),397),((840,2377),(890,2393),406)]:
        s.beam((*a,z),(*b,z),10,1.1,'wk_frame')
        s.beam((*a,z+2.8),(*b,z+2.8),9.38,4.6,'wk_glassB')
        s.beam((*a,z+5.35),(*b,z+5.35),10,.98,'wk_pearl')
        s.beam((*a,z+.49),(*b,z+.49),10.2,.23,'wk_neon')
    s.group('WK.01.Freight.Underslung')
    for y in (2168,2220):
        for k in (-1,1):
            B((344,y+k*3.4,290.8),(434,.87,1.73),'wk_anod')
            for i in range(13):
                B((132+i*35,y+k*3.4,295.2),(1,1.4,8.2),'wk_frame')
        for j in range(8):
            x=148+j*47+(17 if y==2220 else 0)
            tint=['wk_caution','wk_coral','wk_ox','wk_caution'][j%4]
            B((x,y,289.3),(13.4,8.5,1.44),'wk_graph')
            for i in (-1,1):
                B((x+i*5.8,y,286.25),(.63,6.6,5.7),'wk_anod')
            B((x,y,285.6),(11.3,6.2,5.74),tint)
            for k in range(7):
                B((x-4.6+k*1.5,y-3.15,285.6),(.22,.29,5.21),'wk_frame')
            B((x+5.8,y,284),(.44,5.6,.41),'wk_cream')

def train(s,x,y,z,yaw,l,tag,cab=False):
    """One metro vehicle. Origin at rail level. Cab faces +X."""
    s.group(tag)
    co,si=cos(yaw),sin(yaw)
    def P(u,v,h):
        return (x+u*co-v*si,y+v*co+u*si,z+h)
    def box(u,v,h,a,b,c,t):
        s.box(P(u,v,h),(a,b,c),t,yaw=yaw)
    def ring(u,r,at,top):
        return [P(u,a,b) for a,b in [(-r+.25,at),(r-.25,at),(r,at+.28),(r,top-.34),(r-.3,top),(-r+.3,top),(-r,top-.34),(-r,at+.28)]]
    front=l*.5; back=-l*.5
    cut=front-(2.4 if cab else .3)
    rings=[ring(back,1.43,.74,3.72),ring(back+.28,1.55,.69,3.88),ring(cut,1.55,.69,3.88)]
    if cab:rings.extend([ring(front-.51,1.39,.91,2.62),ring(front,1.17,1.06,1.86)])
    else:rings.append(ring(front,1.43,.74,3.72))
    s.loft(rings,'wk_pearl')
    box(0,0,.59,l-.86,2.57,.57,'wk_frame')
    box(-.42,0,3.96,l*.57,2.27,.24,'wk_anod')
    box(back,0,2.26,.58,2.78,2.76,'wk_rubber')
    for j in (-1,1):
        box(j*l*.29,0,.37,2.7,2.49,.61,'wk_graph')
        for k in (-1,1):
            px=j*l*.29+k*.85
            s.rod(P(px,-1.34,.35),P(px,1.34,.35),.35,'wk_frame',n=8)
    for j in (-1,1):
        center=(cut+back)/2
        box(center,j*1.57,2.44,cut-back-.36,.087,1.54,'wk_screen')
        box(center,j*1.57,1.44,cut-back-.33,.088,.44,'wk_coral')
        box(center,j*1.57,3.36,cut-back-.33,.089,.188,'wk_tail')
        for i in range(9):
            u=back+.57+(cut-back-1.12)*(i+.5)/9
            du=(cut-back-1.12)/9
            if i%3==0:
                box(u,j*1.628,2.14,du-.04,.065,2.51,'wk_rivet')
                for k in (-1,1):
                    box(u+k*du*.233,j*1.667,2.42,.36*du,.055,1.22,'wk_glassC')
                box(u,j*1.67,2.11,.061,.062,2.46,'wk_graph')
            else:
                box(u,j*1.624,2.42,du-.18,.044,1.19,'wk_warm' if i%3==1 else 'wk_warm2')
                box(u,j*1.652,2.98,du-.18,.042,.099,'wk_cream')
        if cab:
            s.beam(P(cut,j*1.53,1.49),P(front-.11,j*1.18,1.43),.11,.35,'wk_coral')
            box(front-.05,j*.8,1.41,.22,.57,.22,'wk_cream')
    if cab:
        s.loft([ring(cut+.09,1.56,2.49,3.91),ring(front-.4,1.42,2.14,2.73)],'wk_glassC')
        s.beam(P(cut+.22,0,3.92),P(front-.39,0,2.71),.11,.09,'wk_rivet')
        box(front-.1,0,1.71,.24,1.04,.24,'wk_graph')

def sign09(s,x,y,z,k):
    yy=y-2.6*k
    zero=[[(0,0),(3.4,0),(3.4,6),(0,6),(0,0)]]
    nine=[[(0,0),(3.4,0),(3.4,6),(0,6),(0,3),(3.4,3)]]
    for i,ch in enumerate((zero,nine)):
        letter(s,(x,yy+i*5.2*k-1.7*k,z-3*k),(0,k,0),(0,0,k),ch,k*.79,'wk_cream')

def skyline_rail(s):
    B=s.box
    def route(x):
        return 2335-.000805*max(396-x,0)**2-.00023*max(x-548,0)**2
    def P(x,dy,z):
        slope=.00161*max(396-x,0)-.00046*max(x-548,0)
        return (x-dy*slope/hypot(1,slope),route(x)+dy/hypot(1,slope),z)
    s.group('WK.01.Line09.Slab')
    for i in range(149):
        x=-29+i*6.82; end=x+6.82
        def span(dy,z,w,h,t):
            s.beam(P(x,dy,z),P(end,dy,z),w,h,t)
        span(0,328.86,13,.71,'wk_anod')
        span(0,327.06,9.8,3.21,'wk_frame')
        for j in (-1,1):
            span(j*6.26,329.55,.34,1,'wk_rivet')
            span(j*6.3,329.97,.39,.16,'wk_neon')
            span(j*3.08,329.38,3.02,.47,'wk_baffle')
            for k in (-1,1):
                span(j*3.08+k*1.07,329.8,.22,.37,'wk_rail')
        if not i%2 and x<88:
            s.beam(P(x,-5,320),P(x,-5,328.3),1.6,1.6,'wk_frame')
            s.beam(P(x,5,320),P(x,5,328.3),1.6,1.6,'wk_frame')
    for tag,x,y,z,w in [('West',-24,2177,325,46),('East',953,2296,326,67)]:
        s.group('WK.01.Line09.'+tag)
        B((x,y,z-2),(w,45,4),'wk_frame')
        B((x,y,345),(w,45,3.4),'wk_anod')
        for i in range(5):
            for j in (-1,1):
                B((x+w*(i-2)/4.35,y+20*j,(z+345)/2),(2.6,2,345-z),'wk_rivet')
        B((x,y-22,342),(w,1.1,2.1),'wk_coral')
        B((x,y-22.1,341.2),(w,1.3,.48),'wk_neon')
    for i in range(7):
        x=676-i*18
        train(s,x,route(x)-3.08,330,atan2(route(x+1)-route(x-1),2),17.72,'WK.01.Line09.Eastbound.%02d'%(i+1),i==0)
    for i in range(5):
        x=146+i*18
        train(s,x,route(x)+3.08,330,pi+atan2(route(x+1)-route(x-1),2),17.66,'WK.01.Line09.Inbound.%02d'%(i+1),i==0)
    s.group('WK.01.P09.Concourse')
    for j in (-1,1):
        y=2335+j*15.3
        B((483,y,329.78),(185,17,2.47),'wk_tiles')
        B((483,2335+j*7.95,331.08),(185,.46,.11),'wk_caution')
        B((483,2335+j*8.38,331.08),(185,.12,.11),'wk_cream')
        for i in range(16):
            x=393+12*i
            B((x,2335+j*19.4,341),(1.78,2.2,20.5),'wk_anod')
            s.beam((x,2335+j*19.4,344),(x,2335+j*10.4,350),.88,1.1,'wk_rivet')
            B((x,2335+j*24,340.6),(.81,.85,19.1),'wk_rivet')
            if i<15:
                if i not in (3,11) or j==1:
                    B((x+6,2335+j*24,340.6),(11.2,.28,19.1),'clear')
                else:
                    B((x+6,2335+j*24,343.2),(11.2,.28,13.9),'clear')
                B((x+6,2335+j*24,340.6),(11.7,.55,.55),'wk_anod')
                B((x+6,2335+j*11.6,348.85),(9,.24,.24),'wk_cream')
                if i%3==1:
                    B((x+6,2335+j*12,335.91),(6.2,.54,1.62),'wk_screen')
                    B((x+6,2335+j*12-j*.3,336),(4.1,.14,.28),'wk_caution')
                    for k in (-1,1):
                        B((x+6+k*2.68,2335+j*12,342.8),(.11,.11,13.3),'wk_frame')
            if i%3==2:
                B((x,2335+j*14,331.5),(5.71,1.46,.49),'wood')
                B((x,2335+j*14.6,332.13),(5.71,.32,.95),'wk_rivet')
                B((x,2335+j*14,331.23),(4.62,.86,.4),'wk_anod')
    s.group('WK.01.P09.Roof')
    B((483,2335,350.5),(194,56,1.64),'wk_frame')
    for j in (-1,1):
        B((483,2335+j*26,354.98),(195,1.56,7.36),'wk_glassA')
        B((483,2335+j*26.8,352.06),(195,1.68,.67),'wk_neon')
        B((483,2335+j*26.8,357.93),(195,1.74,1.05),'wk_coral')
    for i in range(25):
        x=388+i*7.9
        s.beam((x,2307,358),(x,2331,363),.92,.95,'wk_pearl')
        s.beam((x,2331,363),(x,2363,358),.92,.95,'wk_pearl')
        s.beam((x,2308,358),(x,2308,345.6),.98,1.17,'wk_coral')
        if i<24:
            for a,b,z1,z2 in [(2307,2331,358,363),(2331,2363,363,358)]:
                s.face([(x,a,z1),(x+7.9,a,z1),(x+7.9,b,z2),(x,b,z2)],'wk_glassB' if i%5 else 'wk_anod')
    # Solid return walls end alongside the tracks. Inner opening 26 m x 18 m.
    s.group('WK.01.P09.Gantry')
    for x in (388,578):
        for j in (-1,1):
            B((x,2335+j*22,344.5),(5.25,14.4,30.5),'wk_frame')
            B((x,2335+j*27.55,344.5),(5.65,3.45,31),'wk_coral')
            B((x,2335+j*14.5,339.38),(5.56,2.41,20.35),'wk_tanger')
            B((x,2335+j*13.15,338.34),(5.18,.34,18.11),'wk_neon')
            for q in range(4):
                B((x,2335+j*20.8,330.8+q*1.55),(5.92,10.3,.65),'wk_anod')
        B((x,2335,354.1),(6.56,57,9.91),'wk_coral')
        B((x,2335,348.51),(6.68,33,1.58),'wk_tanger')
        B((x,2335,347.78),(6.86,28,.46),'wk_cream')
    B((581.38,2356,348),(1.3,14,18.6),'wk_rubine')
    sign09(s,582.26,2356,348,1.31)
    for i in range(7):
        B((581.48,2328+i*3.6,355),(.72,1.76,5.8),'wk_frame')
    for j in (-1,1):
        B((482,2335+j*27.15,345),(181,.94,2.1),'wk_coral')
        B((482,2335+j*27.65,344.31),(181,.23,.34),'wk_cream')

def ring(s,x,y,z,r,w,h,t,n=28):
    def R(radius,zz):
        return level(ellipse(x,y,radius,radius,n),zz)
    # Four closed strips, leaving the inside of every duct open.
    s.loft([R(r,z),R(r,z+h)],t,False)
    s.loft([R(r-w,z+h),R(r-w,z)],t,False)
    s.loft([R(r,z+h),R(r-w,z+h)],t,False)
    s.loft([R(r-w,z),R(r,z)],t,False)

def taxi(s,name,x,y,z,colour='wk_rubine',cargo=False):
    """Four electrically driven ducts and level-mounted passenger or cargo fuselage."""
    s.group(name+'.Shell')
    B=s.box
    hero=name.endswith('Taxi.A')
    # Docked A faces the apron camera, retaining the surveyed centre and boarding side.
    def P(a,b,c): return (x-a if hero else x+a,y+b,z+c)
    def section(u,r,lo,hi):
        return [P(u,v,h) for v,h in [(-r*.68,lo),(r*.68,lo),(r,lo+(hi-lo)*.29),(r,hi-(hi-lo)*.31),(r*.64,hi),(-r*.64,hi),(-r,hi-(hi-lo)*.31),(-r,lo+(hi-lo)*.29)]]
    if cargo:
        B(P(0,0,1.08),(4.2,2.32,1.95),colour)
        for j in (-1,1):
            for i in range(10):
                B(P(-1.9+.42*i,1.17*j,1.09),(.074,.07,1.79),'wk_frame')
            B(P(0,j*1.16,1.96),(4.3,.125,.18),'wk_cream')
        B(P(0,0,2.15),(4.57,2.59,.24),'wk_baffle')
    else:
        fore=[section(*v) for v in [(-4.54,.38,1.07,1.39),(-4.27,.78,.89,1.56),(-3.94,1.08,.661,1.93),(-2.34,1.39,.51,2.63),(-1.33,1.43,.46,2.72),(-.81,1.43,.46,2.72)]]
        aft=[section(*v) for v in [(.81,1.43,.46,2.72),(1.87,1.36,.51,2.58),(2.73,1.11,.74,2.38),(3.47,.69,1.11,2.14),(4.29,.29,1.39,1.87)]]
        if hero:
            # Higher middle ring over the open boarding bay. The door and
            # headliner now meet the roof shell rather than crossing the aisle.
            fore[-1]=section(-.81,1.43,.46,3.10)
            aft[0]=section(.81,1.43,.46,3.10)
            s.loft(fore,colour)
            s.loft(aft,colour)
            # These two rings share an actual opening in the main fuselage.
            for k in (0,4,5,6,7):
                s.face([fore[-1][k],aft[0][k],aft[0][(k+1)%8],fore[-1][(k+1)%8]],colour)
            s.group(name+'.Cabin')
            # A is parked at 280.028, the floor and boarding bridge finish at 280.720.
            B(P(0,0,.597),(1.62,2.88,.19),'wk_slate')
            B(P(0,-1.25,1.46),(1.61,.19,1.79),'wk_graph')
            B(P(0,-1.13,1.86),(1.31,.14,.76),'wk_sky')
            B(P(0,-.67,.83),(1.48,.94,.38),'wk_frame')
            for side in (-1,1):
                B(P(side*.381,-.66,1.08),(.67,.682,.186),'wk_sand')
                B(P(side*.381,-.974,1.47),(.68,.172,.67),'wk_umber')
                B(P(side*.381,-.961,1.94),(.47,.17,.29),'wk_umber')
                B(P(side*.773,.08,1.804),(.089,2.31,2.224),'wk_baffle')
                B(P(side*.778,1.357,1.804),(.079,.16,2.224),'wk_rail')
                s.rod(P(side*.648,1.222,.693),P(side*.648,1.222,2.893),.031,'wk_cable',n=7)
                B(P(side*.617,1.29,1.57),(.051,.08,.28),'wk_caution')
            B(P(0,.11,2.946),(1.61,2.55,.126),'wk_frame')
            B(P(0,.37,2.864),(.94,.17,.046),'wk_cream')
            s.group(name+'.Shell')
        else:
            s.loft(fore+aft,colour)
        # Contrasting belly and separate cockpit shell with raked windshield.
        s.loft([section(*v) for v in [(-4.42,.53,1.02,1.23),(-3.19,1.141,.55,.94),(-1.66,1.22,.378,.648),(1.72,1.22,.38,.648),(3.1,.902,.82,1.18),(3.89,.521,1.29,1.58)]],'wk_pearl')
        s.loft([section(*v) for v in [(-4.17,.815,1.47,1.83),(-3.13,1.28,1.51,2.36),(-2.05,1.45,1.45,2.76),(-1.77,1.43,1.44,2.79)]],'wk_glassC')
        roof=[(-2.31,1.04,2.46,2.72),(-1.49,1.28,2.37,2.88)]
        if hero:
            roof.extend([(-.89,1.41,2.972,3.21),(.89,1.41,2.972,3.21)])
        roof.extend([(1.91,1.12,2.36,2.78),(3.2,.75,2.03,2.35)])
        s.loft([section(*v) for v in roof],'wk_pearl')
        for i in (-1,1):
            for j in range(3):
                if hero and i==1 and j==1:continue
                q=-1.19+j*1.22
                w=.802 if hero and i==1 else 1.103
                B(P(q,i*1.417,1.71),(w,.093,1.21),'wk_anod')
                B(P(q,i*1.468,1.78),(w-.076,.067,.93),'wk_glassC')
                B(P(q,i*1.508,2.17),(w-.089,.047,.046),'wk_haze')
                B(P(q+.31,i*1.51,1.10),(.19,.081,.049),'wk_pearl')
            if not hero or i<0:
                B(P(0,i*1.393,1.18),(3.87,.14,.095),'wk_low')
            else:
                for q in (-1.28,1.28):
                    B(P(q,i*1.394,1.18),(.991,.14,.095),'wk_low')
                B(P(0,1.366,2.926),(1.83,.18,.139),'wk_anod')
                B(P(0,1.451,2.842),(1.64,.107,.044),'wk_low')
            s.beam(P(-4.04,.93*i,1.01),P(-2.02,1.45*i,.9),.077,.091,'wk_rail')
            s.beam(P(-4.17,.72*i,1.39),P(-3.76,1.09*i,1.49),.106,.14,'wk_cream')
            s.beam(P(-3.96,.73*i,1.85),P(-2.04,1.09*i,2.67),.093,.082,'wk_pearl')
            s.beam(P(-2.87,1.344*i,1.53),P(-2.06,1.415*i,2.51),.058,.064,'wk_rivet')
            s.beam(P(-4.24,.63*i,1.45),P(-2.01,1.44*i,1.46),.048,.069,'wk_rail')
            s.beam(P(-3.75,1.063*i,1.93),P(-3.01,1.27*i,2.23),.048,.046,'wk_sky')
            s.beam(P(-4.34,.652*i,1.088),P(-3.81,1.021*i,.932),.112,.121,'wk_baffle')
            for k in range(4):
                u=-3.77+.246*k
                s.beam(P(u,i*(1.14+k*.05),1.11),P(u+.14,i*(1.16+k*.05),1.19),.04,.042,'wk_graph')
            s.beam(P(1.99,i*1.26,1.42),P(4.55,i*.86,2.67),.21,.45,'wk_anod')
            s.beam(P(4.55,i*.86,2.67),P(4.89,i*.88,3.78),.15,.43,colour)
            s.loft([[P(u,i*.87+v,2.16) for u,v in [(3.14,-.117),(4.47,-.117),(4.47,.117),(3.14,.117)]],[P(u,i*.87+v,3.79) for u,v in [(4.48,-.069),(5.06,-.069),(5.06,.069),(4.48,.069)]]],colour)
            B(P(4.88,i*.88,3.81),(.36,.21,.13),'wk_tail')
            for k in range(6):
                B(P(1.74+k*.156,.826*i,2.61-.067*k),(.082,.27,.13),'wk_graph')
        beacon=3.299 if hero else 2.94
        B(P(0,0,beacon),(.43,1.16,.19),'wk_cream')
        B(P(-.014,.586,beacon),(.31,.037,.127),'wk_coral')
        s.beam(P(-4.18,0,1.78),P(-1.95,0,2.78),.077,.061,'wk_rivet')
        B(P(0,1.695,.634),(1.64,.51,.116),'wk_rail')
        B(P(-4.477,0,1.236),(.161,.649,.113),'wk_anod')
        B(P(-4.534,0,1.234),(.065,.316,.076),'wk_cream')
        s.group(name+'.LandingGear')
        for a,b in [(-2.71,.0),(1.82,1.17),(1.82,-1.17)]:
            yy=0 if b==0 else .79*b
            s.rod(P(a*.89,yy,.818),P(a,b,.31),.083,'wk_anod',n=8)
            s.rod(P(a*.71,yy,.669),P(a,b,.31),.049,'wk_rivet',n=7)
            s.rod(P(a,b-.16,.301),P(a,b+.16,.301),.297,'wk_rubber',n=14)
            s.rod(P(a,b-.167,.301),P(a,b+.167,.301),.163,'wk_rail',n=10)
            s.rod(P(a,b-.181,.301),P(a,b+.181,.301),.073,'wk_frame',n=8)
            if hero:
                for j in (-1,1):
                    B(P(a+.297*j,b,.054),(.136,.41,.107),'wk_caution')
    s.group(name+'.Ducts')
    for i in (-1,1):
        for j in (-1,1):
            A=2.67*i; C=3.32*j; H=2.04 if cargo else 1.77
            xx,yy,zz=P(A,C,H)
            s.beam(P(A*.5,.55*j,H+.21),P(A,C,H),.68,.32,'wk_anod')
            s.beam(P(A*.5,.55*j,H+.41),P(A,C,H+.19),.26,.08,colour)
            ring(s,xx,yy,zz,1.35,.215,.43,'wk_pearl',24)
            ring(s,xx,yy,zz+.07,1.37,.035,.128,colour,24)
            ring(s,xx,yy,zz+.06,1.14,.065,.37,'wk_rubber',24)
            s.rod((xx,yy,zz-.12),(xx,yy,zz+.49),.235,'wk_frame',n=10)
            s.rod((xx,yy,zz+.47),(xx,yy,zz+.54),.163,'wk_caution',n=10)
            for k in range(8):
                theta=(k+.12*i)*TAU/8
                s.beam((xx+.1*cos(theta),yy+.1*sin(theta),zz+.27),(xx+1.06*cos(theta+.25),yy+1.06*sin(theta+.25),zz+.18),.138,.055,'wk_frame')
            for k in range(3):
                theta=k*TAU/3.
                s.beam((xx,yy,zz+.43),(xx+1.21*cos(theta),yy+1.21*sin(theta),zz+.43),.087,.061,'wk_rivet')
            s.ball((xx,yy+1.32*j,zz+.37),(.14,.087,.071),'wk_tail' if j<0 else 'cyan',n=6)

def harbour(s):
    B=s.box
    s.group('WK.03.Apron.Gallery')
    B((-83,2111,278.5),(40,106,3),'wk_anod')
    B((-87,2111,286.3),(23,102,.6),'wk_rivet')
    for i in range(18):
        y=2060+6*i
        B((-96,y,283.1),(.32,.44,6.2),'wk_pearl')
        B((-81,y,283.1),(.32,.44,6.2),'wk_anod')
        if i<17:
            B((-95.8,y+3,283.29),(.24,5.4,5.84),'clear')
            B((-88.5,y+3,285.89),(14.5,.16,.16),'wk_cream')
            B((-82,y+3,283.19),(.61,5.78,5.95),'wk_warm' if i%2 else 'wk_screen')
    for i,(x,y,z) in enumerate([(-121,2125,280),(-123,2090,280),(-112,2054,280),(-118,2108,242)]):
        s.group('WK.03.Pad.'+str(i+1))
        p=octo(x,y,31,30,7)
        s.slab(p,z-2.36,z-.38,'wk_frame')
        s.slab(octo(x,y,30.91,29.87,6.94),z-.38,z,'wk_apron')
        B(((x-76)/2,y,z-1.15),(-76-x,14,2.28),'wk_anod')
        if z<250:
            B((-79,y,z+3.55),(16,24,7.1),'wk_baffle')
        for side in (-1,1):
            a=(-66,y+side*6,z-34)
            b=(x-9,y+side*7,z-2.41)
            s.beam(a,b,2.22,2.46,'wk_frame')
            s.beam((-66,y+side*6,z-19),(x+4,y+side*7,z-2.4),1.7,1.64,'wk_rivet')
            s.beam((x-9,y+side*7,z-2.47),(-69,y+side*7,z-2.47),2.5,1.82,'wk_frame')
            s.rod((x-8,y+side*8,z-2.45),(x-8,y+side*6,z-2.45),1.48,'wk_rivet',n=12)
            s.rod((x-8,y+side*8.18,z-2.45),(x-8,y+side*5.8,z-2.45),.54,'wk_caution',n=12)
        for a,b in zip(p,p[1:]+p[:1]):
            s.beam((*a,z-.47),(*b,z-.47),.25,.3,'wk_caution')
            for j in range(3):
                X,Y=interp(a,b,j/3.)
                B((X,Y,z-.037),(.31,.31,.26),'wk_cream')
        ring(s,x,y,z+.015,9.1,.24,.028,'wk_paper',40)
        for k in range(16):
            a=TAU*k/16.
            B((x+10.5*cos(a),y+10.5*sin(a),z+.031),(1.27,.27,.036),'wk_caution',yaw=a)
        for j in (-1,1):
            B((x+1.64*j,y,z+.044),(.61,5.41,.039),'wk_paper')
        B((x,y,z+.04),(2.79,.62,.043),'wk_paper')
        # Thermal boarding tunnels, lit soffits and edge rails.
        for j in (-1,1):
            B((x+19,y+j*2.7,z+1.51),(14,.14,2.89),'clear')
            B((x+19,y+j*2.7,z+.21),(14,.39,.36),'wk_frame')
            B((x+19,y+j*2.7,z+2.91),(14,.27,.18),'wk_neon')
            for k in range(6):
                B((x+12+k*2.8,y+j*2.7,z+1.55),(.18,.26,3.1),'wk_rivet')
        B((x+19,y,z+3.21),(14.3,5.8,.42),'wk_anod')
        for j in (-1,1):
            B((x+15,y+j*7,z+.74),(3.16,.51,1.48),'wk_caution')
            B((x+15,y+j*7,z+1.58),(3.16,.58,.16),'wk_graph')
    taxi(s,'WK.03.Taxi.A',-123,2090,280.028)
    taxi(s,'WK.03.Taxi.B',-121,2125,280.028,'wk_ox')
    taxi(s,'WK.03.Taxi.C',-142,2059,287.3,'wk_caution')
    taxi(s,'WK.03.Cargo.A',-118,2108,242.16,'wk_caution',True)
    taxi(s,'WK.03.Cargo.B',-164,2098,261,'wk_caution',True)
    s.group('WK.03.Apron.Beam')
    for y in (2105.8,2139.6):
        s.rod((-99,y,280),(-99,y,295),.18,'wk_anod',n=8)
        for i in range(5):
            x=-99-i*.9
            s.rod((x,y,294.7-i*.12),(x-.9,y,294.58-i*.12),.65-i*.095,'wk_pearl' if i%2 else 'wk_tanger',n=10)
    for i in range(4):
        B((-84.3,2078+i*18,268.6),(7.5,7.3,16.8),'wk_frame')
        for j in range(7):
            B((-88.2,2078+i*18,262.6+j*1.8),(.42,6.7,.64),'wk_rivet')

# Austin's surveyed axis is about 5.15 degrees north of the X axis.
class RoadFrame:
    def __init__(self,s):
        self.s=s
        self.angle=.0903
        self.a=cos(self.angle); self.b=sin(self.angle)
    def xy(self,x,y):
        return (720+self.a*x-self.b*y,1960.85+self.b*x+self.a*y)
    def pt(self,p):
        return (*self.xy(p[0],p[1]),5+p[2])
    def group(self,name): self.s.group(name)
    def box(self,p,v,m,yaw=0): self.s.box(self.pt(p),v,m,yaw+self.angle)
    def rod(self,a,b,r,m,n=10): self.s.rod(self.pt(a),self.pt(b),r,m,n)
    def beam(self,a,b,w,h,m): self.s.beam(self.pt(a),self.pt(b),w,h,m)
    def ball(self,p,v,m,n=12): self.s.ball(self.pt(p),v,m,n)
    def loft(self,rings,m,cap=True): self.s.loft([[self.pt(p) for p in ring] for ring in rings],m,cap)
    def slab(self,poly,z0,z1,m): self.s.slab([self.xy(*p) for p in poly],5+z0,5+z1,m)
    def face(self,p,m): self.s.face([self.pt(q) for q in p],m)

def kiosk_lift(s,x,y,h,t):
    """Guide rails, split housings and two independently parked express cars."""
    B=s.box
    B((x,y+.72,h/2),(4.48,1.92,h),'wk_screen')
    for j in (-1,1):
        B((x+j*2.19,y-1.72,h/2),(.3,3.23,h),'wk_frame')
        for k in range(3):
            B((x+j*(1.73+.25*k),y-3.27,h/2),(.117,.29,h),'wk_rivet' if k%2 else 'wk_anod')
        s.rod((x+j*1.87,y-1.81,.3),(x+j*1.87,y-1.81,h),.138,'wk_rail',n=8)
        for k in range(round(h/4)):
            B((x+2.19*j,y-1.54,1+4*k),(.36,3.66,.23),'wk_rivet')
    for z in (t,t+37):
        if z+5>h:continue
        B((x,y-1.55,z),(3.9,3.48,4.1),'wk_glassB')
        B((x,y-3.34,z),(3.43,.1,3.53),'wk_warm2')
        for j in (-1,1):
            B((x,y-1.75,z+j*2.05),(4.35,3.81,.52),'wk_rail')
            B((x,y-3.67,z+j*1.79),(3.89,.11,.14),'wk_cream')
            B((x+j*1.67,y-3.4,z),(.19,.24,3.67),'wk_anod')
        B((x,y-3.48,z),(.102,.14,3.71),'wk_frame')
        B((x,y-3.42,z-.64),(3.53,.14,.12),'wk_rail')

def koi_sign(s):
    """Red koi sculpted as a flush relief on a corner display, no image textures."""
    s.group('WK.02.K9.Koi')
    B=s.box
    B((60,18.43,27.95),(41.4,1.72,15.3),'wk_frame')
    B((60,17.47,27.95),(40.61,.32,14.73),'wk_screen')
    B((80.58,26.1,27.95),(1.2,15.12,15.24),'wk_frame')
    B((81.28,26,27.95),(.3,14.56,14.59),'wk_screen')
    # Graphic drawing uses thin independent triangles, exposed as editable faces.
    def fish(x,z,k,dx):
        def P(t,w,off=0.):
            return (x+k*t*dx,17.27-off,z+.4*k*sin(t*.5)+.27*t*k+k*w)
        def F(p,m):
            if dx<0:p=p[::-1]
            s.face(p,m)
        widths=(.52,1.72,2.44,2.63,2.46,2.1,1.6,1.13,.73,.47)
        for i,(u,v) in enumerate(zip(widths,widths[1:])):
            a=i*1.66; b=a+1.66
            F([P(a,-u),P(b,-v),P(b,v),P(a,u)],'wk_koi' if i in (0,1,4,5) else 'wk_tail')
            F([P(a,-u,.018),P(b,-v,.018),P(b,-v*.88,.018),P(a,-u*.88,.018)],'wk_pearl')
            if i>1:
                for j in range(-1,2):
                    t=a+.6
                    F([P(t-.32,.43*j*u,.027),P(t+.08,.43*j*u-.22,.027),P(t+.33,.43*j*u,.027),P(t+.08,.43*j*u+.24,.027)],'wk_koi')
        for vertices in [((14.7,-.46),(19.72,-3.28),(17,.0),(14.7,.46)),((14.7,-.46),(17,.0),(20.77,1.52),(14.7,.46)),((4.4,-2.),(6.2,-3.86),(9.8,-3.87),(7.31,-1.85)),((5.1,2.07),(8.83,2.77),(7.99,3.79),(6.8,3.65))]:
            P1=[P(a,b,.01) for a,b in vertices]
            F(P1,'wk_coral')
        for r,q,c in [(.45,.05,'wk_cream'),(.28,.093,'wk_graph')]:
            F([P(1.7+r*cos(TAU*i/12),.19+r*sin(TAU*i/12),q) for i in range(12)],c)
    fish(52,25.51,1.04,1)
    fish(51,30.95,.47,-1)
    for i in range(34):
        x=40.61+i*1.17
        z=22.55+1.09*sin(i*.43)+.68*cos(i*.51)
        s.beam((x,17.22,z),(x+.79,17.22,z+.31*sin(i*.53)),.1,.098,'wk_glassB' if i%4 else 'cyan')
    for i in range(8):
        B((81.49,20.06+1.71*i,27.7),(.17,.51,4.07+3*sin(i*1.3)),'wk_koi' if i%3 else 'wk_cream')
    s.group('WK.02.K9.GatewaySigns')
    letter(s,(54,18.12,11.21),(.97,0,0),(0,0,.97),[
        [(0,0),(0,6)],[(3.78,6),(0,3),(3.78,0)],[(5.61,0),(9.04,0),(9.04,6),(5.61,6),(5.61,3),(9.04,3)]],.86,'wk_paper')

def canyon(s):
    """Layered interchange on Austin Road West; street, lobby, transit and upper service levels."""
    B=s.box
    s.group('WK.02.K9.Ground')
    # Front portal 38m wide and 19m high, clear view through to the back mezzanine.
    B((-72,67,28.03),(40,96,56.06),'wk_graph')
    B((-3.5,68,20.2),(17,97,40.4),'wk_frame')
    B((63.5,65,26.1),(37,92,52.2),'wk_jade')
    B((16.5,83,8.97),(62,46,17.94),'wk_anod')
    B((26.5,66,32.8),(47,93,24.6),'wk_frame')
    # Railway runs in the separate channel -52 to -12, with a continuous overbuild.
    B((-32,67,8.04),(40,94,16.08),'wk_ox')
    B((-32,69,43.51),(40,96,24.06),'wk_frame')
    B((-32,111,22.53),(40,8,17.6),'wk_baffle')
    for x in (-65,-45,-16,-6,51,77):
        B((x,21,9.5),(4.11,5.2,19),'wk_anod')
        B((x,20.6,1.3),(4.36,6.08,2.6),'wk_frame')
    for i in range(7):
        x=7+i*6
        for k in range(5):
            B((x,22+8*k,19.1),(1.61,8.07,2.94),'wk_anod')
            B((x,22+8*k,17.58),(.28,6.2,.11),'wk_cream')
        B((x,59.61,7.79),(4.73,.98,14.44),'wk_warm' if i%2 else 'wk_jade')
    B((25,39,8.27),(40.8,9.2,1.41),'wk_frame')
    B((25,34.45,8.59),(40.8,.57,.16),'wk_neon')
    for i in range(21):
        B((5.44+i*1.97,34.6,9.54),(.11,.16,1.21),'wk_rail')
    B((25,34.6,10.13),(40.8,.12,.14),'wk_rail')
    for i in range(46):
        B((10,21+i*.31,.14+i*.19),(6,.32,.19),'wk_tiles')
    for j in (-1,1):
        s.beam((10+j*3,20.72,1.11),(10+j*3,35,9.87),.12,.13,'wk_rail')
    s.group('WK.02.K9.Portals')
    for x,t in ((6,1),(45,-1)):
        s.beam((x,18.94,.39),(x+t*5,18.94,21.58),3.16,4.21,'wk_coral')
        s.beam((x-2.55*t,18.94,.3),(x+2.45*t,18.94,21.58),2.79,1.17,'wk_tanger')
        B((x,18.94,1.09),(6.11,3.7,2.18),'wk_anod')
    B((24.6,18.85,22),(33,3.2,4.23),'wk_coral')
    B((24.6,17.17,20.91),(23,.19,.31),'wk_neon')
    for z in (18.28,35.47,48.61,63.85,80.13):
        B((-.61,18.59,z),(160,4.99,.82),'wk_frame')
        B((-.61,16.41,z+.59),(160,.12,1.18),'clear')
        B((-.61,16.26,z+1.24),(160,.16,.13),'wk_rail')
        for i in range(36):
            B((-78+i*4.41,16.3,z+.69),(.12,.14,1.12),'wk_anod')
    s.group('WK.02.K9.Armour')
    for x0,x1,lo,hi in [(-92,-52,1,46),(-52,-11,2,15),(-52,-11,32,46),(-11,5,4,46),(6,42,24,46),(47,81,1,46)]:
        divisions=max(3,round((x1-x0)/3.15)); w=(x1-x0)/divisions
        for i in range(divisions):
            x=x0+(i+.5)*w
            for j in range(round((hi-lo)/3.9)):
                z=lo+2.04+j*3.9
                if (i%4 and j%3==2) or (x>38 and 20<z<36):continue
                tone='wk_ox' if (i+j*3)%6 else 'wk_jade'
                B((x,18.81,z),(w-.046,.54,3.84),tone)
                if (j+i)%6==0:
                    B((x,18.49,z+.86),(w*.78,.13,.11),'wk_rivet')
        for j in range(1,round((hi-lo)/3.9),3):
            B(((x1+x0)/2,19.05,lo+6.11+j*3.9),(x1-x0,.19,1.93),'wk_warm')
    # Stepped cantilevers and exposed ribs, service bridges and asymmetric tall shoulders.
    for i,(x,w,lo,hi,front) in enumerate([(-5,178,46,59,14),(-11,164,59,74,11),(-18,129,74,91,17),(16,108,91,114,23),(-38,69,114,161,28)]):
        p=octo(x,(front+113)*.5,w,113-front,min(8,w*.15))
        s.slab(p,lo,hi,'wk_jade' if i%2 else 'wk_anod')
        for z in range(lo+3,hi,4):
            B((x,front-.21,z),(w-16,.76,1.66),'wk_screen')
            for q in range(int((w-18)/9)):
                xx=x-w/2+12+q*9
                B((xx,front-.71,z),(7.92,.3,1.19),['wk_glassC','wk_warm','wk_spand','wk_glassB'][(q+(z//3)*3)%4])
        B((x,front-.7,lo+.54),(w-16,2.9,1.08),'wk_coral' if i==2 else 'wk_rivet')
        for k in range(round((w-16)/7)):
            xx=x-w*.5+10+7*k
            B((xx,front+5,lo-.26),(1.61,10.94,.63),'wk_frame')
            B((xx,front-.27,lo-.33),(.37,2.7,.73),'wk_neon' if k%4==0 else 'wk_rivet')
    s.group('WK.02.K9.ExpressLifts')
    kiosk_lift(s,-7,18.63,89,15.45); kiosk_lift(s,-1.99,18.63,89,27)
    for i in range(6):
        x=-12-i*.62
        s.rod((x,17.71,.18),(x,17.71,86),.265 if i%2 else .21,'wk_frame' if i%3 else 'wk_cable',n=8)
        for j in range(9):
            s.rod((x,17.71,5+j*9),(x,17.71,5.37+j*9),.33,'wk_rivet',n=8)
    koi_sign(s)
    s.group('WK.02.K9.Skytrain')
    for x in (-37.3,-30.6):
        B((x,-2,21.85),(6.37,135,2.33),'wk_frame')
        B((x,-2,23.02),(6.77,136,.55),'wk_anod')
        for j in (-1,1):
            B((x+j*1.07,-2,23.41),(.19,132,.19),'wk_rail')
            B((x+j*3.01,-2,23.64),(.42,135,.81),'wk_rivet')
    for y in (-48,-17.9,17.9,55.6):
        B((-33.96,y,20.46),(15.31,3.39,1.83),'wk_anod')
        B((-33.96,y,9.9),(3.27,3.55,19.8),'concrete')
        for j in (-1,1):
            s.beam((-33.96,y,15.03),(-33.96+j*5.81,y,19.75),1.89,1.8,'wk_anod')
    for i in range(6):
        train(s,-30.61,47-i*17.91,23.53,pi/2,17.63,'WK.02.K9.Skytrain.Car%d'%i,i==0)
    s.group('WK.02.K9.Footbridge')
    B((-4,0,8.57),(6.84,43.7,1.43),'wk_anod')
    B((-4,0,13.42),(7.49,43.63,.78),'wk_frame')
    for j in (-1,1):
        B((-4+j*3.17,0,11.15),(.16,40,3.66),'clear')
        B((-4+j*3.17,0,10.48),(.21,42,.23),'wk_rivet')
    for i in range(11):
        y=-19+i*3.8
        for j in (-1,1):
            B((-4+3.19*j,y,11.09),(.24,.23,3.91),'wk_frame')
            if i<10:
                s.beam((-4+3.16*j,y,9.46),(-4+3.16*j,y+3.8,12.96),.13,.12,'wk_rivet')
        B((-4,y,12.96),(5.49,.21,.12),'wk_cream')

def austin_shops(s):
    B=s.box
    s.group('WK.02.Terrace')
    # Frontage interrupted by the train shed, plus a clear crossing above the footbridge.
    for n,(x0,x1,h,finish) in enumerate([
            (-91,-59,46,'wk_tiles'),(-59,-44,38,'wk_jade'),(-23,-8,31,'wk_tiles'),
            (-8,13,41,'wk_rivet'),(13,35,29,'wk_tiles'),(35,48,26,'wk_anod'),
            (48,69,33,'wk_tiles'),(69,88,46,'wk_frame')]):
        s.group('WK.02.Block%02d'%n)
        w=x1-x0; x=(x1+x0)/2
        trim=12. if x0>=48 else 0.
        B((x,-38+trim/2,h/2+2.8),(w-.18,38-trim,h-5.6),finish)
        B((x,-42+trim/2,2.84),(w-.25,28-trim,5.68),'wk_graph')
        B((x,-38.7+trim/2,h),(w+.43,40-trim,.51),'wk_anod')
        B((x-1.87,-41+trim/2,h+1.95),(w*.49,11,3.54),'wk_jade')
        s.rod((x+3.1,-28.71,h),(x+3.1,-28.71,h+3),2.27,'wk_rivet',n=12)
        B((x,-19,h+.51),(w,.72,1.43),'wk_frame')
        grid=round(w/4)
        for i in range(grid):
            xx=x0+(i+.5)*w/grid
            for j in range(int((h-5.63)/3.22)):
                zz=7.11+j*3.22
                tint=['wk_glassC','wk_warm','wk_screen','wk_glassD','wk_hotel','wk_glassA','wk_warm3'][(7*n+5*i+j*11)%7]
                B((xx,-18.83,zz),(w/grid*.73,.49,2.23),'wk_frame')
                B((xx,-18.541,zz+.05),(w/grid*.68,.136,1.91),tint)
                B((xx,-18.44,zz+.05),(.097,.14,2.11),'wk_rivet')
                B((xx,-18.6,zz-1.01),(w/grid*.79,.93,.21),'wk_rivet')
                if (i+2*j+n)%3 and j<6:
                    ox=xx+(w/grid)*.22
                    B((ox,-18.19,zz-.66),(1.03,.51,.72),'wk_paper')
                    s.rod((ox+.08,-17.95,zz-.64),(ox+.08,-17.89,zz-.64),.298,'wk_frame',n=8)
                    B((ox,-18.19,zz-1.02),(1.21,.81,.12),'wk_anod')
        for j in range(2):
            xx=x0+.36+j*.31
            s.rod((xx,-18.61,.28),(xx,-18.61,h+.32),.124,'wk_rivet' if j else 'wk_frame',n=7)
        bays=max(2,round(w/5))
        bay=w/bays
        for i in range(bays):
            xx=x0+(i+.5)*bay
            B((xx+bay/2,-22.02,2.9),(.53,7.03,5.54),'wk_anod')
            B((xx,-19.43,4.53),(bay-.16,.61,1.52),['wk_jade','wk_paper','wk_rubine','wk_coral'][(i+n)%4])
            B((xx,-19,4.63),(bay*.71,.36,.32),'wk_warm' if i%2 else 'wk_cream')
            if (i+n)%5==0:
                B((xx,-19.3,2.02),(bay-.21,.42,3.69),'wk_anod')
                for k in range(16):
                    B((xx,-19.05,.43+k*.21),(bay-.31,.11,.044),'wk_frame')
            else:
                B((xx,-21,.85),(bay-.22,.53,1.43),'wk_ox')
                B((xx,-21,2.43),(bay-.25,.23,1.86),'clear')
                B((xx,-24,2.65),(bay-.18,.25,3.62),'wk_warm' if i%2 else 'wk_warm2')
                for k in (-1,1):
                    B((xx+k*bay*.28,-20.85,2.57),(.13,.17,2.11),'wk_rivet')
                B((xx,-20.92,1.47),(bay-.16,.76,.13),'wk_pearl')
            tint=['wk_rubine','wk_jade','wk_coral'][(3*i+n)%3]
            if 48<=xx<=75:tint='wk_rubine'
            s.beam((xx,-19.28,4.07),(xx,-16.69,3.31),bay-.061,.145,tint)
            B((xx,-16.69,3.2),(bay-.074,.095,.33),tint)
            B((xx,-17.13,3.26),(bay-.38,.136,.13),'wk_cream')
            for j in (-1,1):
                s.beam((xx+j*(bay/2-.11),-19.13,2.73),(xx+j*(bay/2-.11),-16.87,3.21),.065,.071,'wk_rivet')
    # A worn scaffold wrapping the train-shed return.
    s.group('WK.02.Tea.Scaffold')
    for i in range(7):
        x=15+i*1.57
        s.rod((x,-17.8,.3),(x,-17.8,23.74),.061,'wk_cable',n=6)
        s.rod((x,-18.44,.3),(x,-18.44,23.74),.061,'wk_cable',n=6)
    for j in range(12):
        z=1.1+j*1.92
        s.rod((14.71,-17.8,z),(24.69,-17.8,z),.061,'wk_cable',n=6)
        if not j%3:
            for k in range(2):
                s.rod((15+4.69*k,-17.7,z),(19.73+4.69*k,-17.7,z+5.65),.064,'wk_cable',n=6)
    s.group('WK.02.Tea.Lightbox')
    # Hanging sign reads 冰室 from the approaching street camera.
    B((62.1,-16.83,2.13),(.21,1.1,1.81),'wk_rubine')
    B((62.23,-16.83,2.13),(.089,1.04,1.74),'wk_cream')
    B((62.1,-17.61,3.07),(.16,2.45,.124),'wk_anod')
    ice=[[(.4,5.9),(1.64,4.7)],[(.51,.72),(1.69,3.2)],[(2.12,4.17),(3.74,4.17),(3.3,2.55),(2.19,1.37)],[(4.44,6.7),(4.44,.68),(3.3,.91)],[(4.41,4.13),(5.18,2.76),(6.92,1.12)],[(5.14,3.54),(6.72,5.3)]]
    room=[[(3.42,6.7),(3.89,6.04)],[(.73,5.21),(.87,5.97),(6.37,5.97),(6.38,5.12)],[(1.53,4.84),(5.88,4.84)],[(3.12,4.77),(1.72,3.33),(5.21,3.78)],[(4.68,4.22),(5.99,3.16)],[(3.63,3.19),(3.63,.74)],[(1.67,2.29),(5.88,2.29)],[(.76,.75),(6.55,.75)]]
    for z,path in [(2.16,ice),(1.36,room)]:
        letter(s,(62.29,-17.25,z),(0,.109,0),(0,0,.111),path,.058,'wk_rubine')
    s.group('WK.02.Tea.Shop')
    B((61,-17.78,1.06),(3.5,1.13,.106),'wk_rail')
    B((61,-17.88,.61),(3.32,.97,.87),'wk_anod')
    for k in range(3):
        xx=60.18+k*.66
        for h,z,r,t in [(.67,1.116,.257,'wk_paper' if k==0 else 'wk_rubine'),(.042,1.786,.271,'wk_rail'),(.044,1.831,.09,'wk_graph')]:
            s.rod((xx,-17.68,z),(xx,-17.68,z+h),r,t,n=12)
        s.rod((xx,-17.44,1.26),(xx,-17.32,1.26),.034,'wk_rivet',n=7)
    for k in range(3):
        x=55+.86*k
        for h in (.21,.51,.81):
            B((x,-17.53,h+.15),(.73,.53,.29),'wk_rubine' if k%2 else 'wk_jade')
            for i in range(5):
                B((x-.29+i*.14,-17.254,h+.14),(.087,.064,.166),'wk_screen')
    for x in (64.1,65.8,67.5):
        s.rod((x,-17.69,.2),(x,-17.69,.59),.036,'wk_anod',n=8)
        s.rod((x,-17.69,.59),(x,-17.69,.66),.21,'wk_coral',n=12)
    # Capped running shed behind the older terrace, train physically enters the opening.
    s.group('WK.02.Tea.RailGate')
    B((-33.5,-39,10.06),(21.1,40,20.12),'wk_anod')
    B((-33.5,-39,34.13),(21.1,40,11.28),'wk_frame')
    for x in (-42.66,-24.73):
        B((x,-39,23.94),(2.17,40,8.27),'wk_ox')
    for z in (19.89,28.73):
        B((-33.5,-18.88,z),(21.1,1.12,.47),'wk_caution')
    for i in range(7):
        B((-33.5,-18.92,30.15+i*1.16),(20.6,.71,.53),'wk_rivet')

def road_taxi(s,x,y,tag,heading=0.):
    """Short rear overhang, separate bumpers, two rear lamp segments and a metered cab roof."""
    s.group('WK.02.Traffic.'+tag)
    c,t=cos(heading),sin(heading)
    def p(a,b,z): return (x+a*c-b*t,y+b*c+a*t,.09+z)
    def B(a,b,z,l,w,h,m):s.box(p(a,b,z),(l,w,h),m,yaw=heading)
    def R(xx,width,z0,z1):
        return [p(xx,v,z) for v,z in [(-width+.12,z0),(width-.12,z0),(width,z0+.12),(width,z1-.13),(width-.11,z1),(-width+.11,z1),(-width,z1-.13),(-width,z0+.12)]]
    s.loft([R(-2.34,.77,.32,.82),R(-2.11,.849,.23,.91),R(-1.19,.861,.23,1.04),R(1.46,.867,.24,1.025),R(2.27,.781,.34,.92)],'wk_rubine')
    def roof(z,l,r,w):
        return [p(a,b,z) for a,b in octo((l+r)/2,0,r-l,2*w,.144)]
    s.loft([roof(.941,-1.45,1.72,.82),roof(1.508,-.68,1.114,.714)],'wk_glassC')
    s.loft([roof(1.489,-.724,1.128,.726),roof(1.579,-.603,1.01,.669)],'wk_rail')
    B(.22,0,1.65,.216,.73,.155,'wk_cream')
    for k in (-1,1):
        for i in (-1,1):
            xx=i*1.351
            s.rod(p(xx,.738*k,.329),p(xx,.883*k,.329),.322,'wk_rubber',n=14)
            s.rod(p(xx,.881*k,.329),p(xx,.897*k,.329),.205,'wk_rivet',n=12)
            s.rod(p(xx,.897*k,.329),p(xx,.91*k,.329),.092,'wk_frame',n=8)
        B(.011,.851*k,.589,4.1,.071,.078,'wk_frame')
        B(.11,.831*k,.96,2.88,.057,.048,'wk_pearl')
        B(-1.075,.914*k,1.092,.177,.185,.112,'wk_rubine')
        for a,b in [(-1.31,-.637),(.146,.167),(1.52,1.041)]:
            s.beam(p(a,.809*k,.965),p(b,.716*k,1.519),.072,.055,'wk_rivet')
        for xx in (-.064,1.204):
            B(xx,k*.864,.846,.172,.035,.036,'wk_rail')
        B(2.302,.623*k,.77,.118,.27,.15,'wk_tail')
        B(2.302,.623*k,.641,.118,.27,.083,'wk_caution')
        B(-2.336,.519*k,.681,.112,.424,.12,'wk_cream')
    B(2.283,0,.438,.139,1.642,.164,'wk_rubber')
    B(-2.331,0,.405,.119,1.541,.128,'wk_rubber')
    B(2.311,0,.722,.047,.457,.225,'wk_caution')
    B(2.287,0,.868,.057,.96,.043,'wk_rail')
    for k in range(5):
        B(2.347,-.144+.069*k,.712,.021,.032,.098,'wk_graph')

def bus(s,x,y):
    s.group('WK.02.Traffic.Bus')
    B=s.box
    p=octo(x,y,11.96,2.51,.26)
    s.slab(p,.43,4.42,'wk_caution')
    for z in (1.45,3.44):
        s.slab(octo(x,y,12.1,2.572,.29),z-.591,z+.59,'wk_screen')
        for j in (-1,1):
            for i in range(8):
                B((x-4.932+i*1.414,y+j*1.298,z),(1.26,.06,.924),'wk_glassB' if i%3 else 'wk_warm')
            B((x+6.047*j,y,z),(.072,2.05,.87),'wk_glassC')
            B((x+6.078*j,y,z+.347),(.081,1.85,.1),'wk_cream')
    for j in (-1,1):
        B((x,y+j*1.263,2.43),(11.47,.11,.4),'wk_rubine')
        B((x+5.482,y+j*1.137,.583),(.78,.23,.31),'wk_tail')
        for xx in (-3.78,2.7,4.08):
            s.rod((x+xx,y+j*1.03,.545),(x+xx,y+j*1.344,.545),.467,'wk_rubber',n=14)
            s.rod((x+xx,y+j*1.347,.545),(x+xx,y+j*1.359,.545),.274,'wk_rivet',n=12)
    B((x+5.818,y,.702),(.54,2.31,.242),'wk_frame')
    B((x+6.11,y,.756),(.071,.44,.177),'wk_caution')
    B((x+3.42,y,4.533),(3.27,1.93,.296),'wk_pearl')

def street_edges(s):
    B=s.box
    s.group('WK.02.Austin.Road')
    # Street overlay sits above the surveyed terrain, merging at both ends.
    B((0,0,.041),(202,26,.092),'wk_asphalt')
    for j in (-1,1):
        B((0,j*16.19,.117),(201,6.43,.194),'wk_tiles')
        B((0,j*.176,.096),(201,.106,.013),'wk_paper')
        for k in (12.46,12.73):
            B((0,j*k,.097),(201,.127,.014),'wk_caution')
        for i in range(32):
            x=-97+i*6.22
            if not 10<x<34:
                for k in (4.12,8.32):
                    B((x,j*k,.096),(2.64,.132,.013),'wk_paper')
        for i in range(100):
            B((-99+i*2,j*13.043,.135),(1.989,.24,.203),'wk_rivet')
        for i in range(13):
            x=-93+i*15.7
            B((x,j*12.73,.1),(1.03,.45,.019),'wk_graph')
            for k in range(8):
                B((x-.448+.127*k,j*12.73,.11),(.051,.434,.01),'wk_rivet')
        for x in (-76,-6,49,81):
            u=-1 if j==-1 else 1
            v=6.21*j
            B((x,v,.1),(3.22,.27,.017),'wk_paper')
            for k in (-1,1):
                s.beam((x+.68*u,v+.65*k,.104),(x+1.87*u,v,.104),.246,.014,'wk_paper')
    for j in (-1,1):
        for k in range(-3,4):
            a=max(-10.,4*k-10)
            b=min(10.,4*k+10)
            s.beam((22+a,(a-4*k)*j,.106),(22+b,(b-4*k)*j,.106),.143,.016,'wk_caution')
        B((22,j*10,.108),(20,.14,.014),'wk_caution')
        B((22+j*10,0,.109),(.14,20,.014),'wk_caution')
    for i in range(22):
        y=-11.55+1.1*i
        B((36.33,y,.107),(3.41,.529,.019),'wk_caution')
    for i in range(6):
        x=-71+i*29.87
        s.rod((x,-1.34,.092),(x,-1.34,.104),.411,'wk_graph',n=16)
        for k in range(5):
            B((x,-1.57+.118*k,.111),(.455,.039,.009),'wk_frame')
    s.group('WK.02.Austin.Railings')
    for j in (-1,1):
        yy=j*13.37
        for k in range(55):
            x=-94+3.43*k
            if 10.6<x<40:continue
            B((x,yy,.764),(.11,.125,1.132),'wk_rivet')
            for z in (.445,1.267):
                B((x+1.69,yy,z),(3.52,.108,.098),'wk_anod')
            for u in range(1,11):
                B((x+.31*u,yy,.855),(.051,.055,.787),'wk_rivet')
        for x in (-77,-16,31,68):
            s.rod((x,yy,.2),(x,yy,8.88),.104,'wk_anod',n=10)
            s.rod((x,yy,.2),(x,yy,1.28),.186,'wk_frame',n=10)
            s.rod((x,yy,8.47),(x,yy-1.32*j,9.03),.093,'wk_rivet',n=8)
            s.rod((x,yy-1.32*j,9.03),(x,yy-3.14*j,9.03),.082,'wk_rivet',n=8)
            B((x,yy-3.1*j,9.01),(.45,1.59,.19),'wk_frame')
            B((x,yy-3.1*j,8.913),(.377,1.28,.053),'wk_cream')
        for x in (9.6,39.2):
            s.rod((x,yy,.2),(x,yy,4.54),.083,'wk_anod',n=8)
            B((x,yy,3.98),(.39,.49,1.39),'wk_graph')
            for i,mat in enumerate(['green','wk_cable','wk_tail']):
                h=3.56+i*.411
                s.rod((x+.17,yy,h),(x+.22,yy,h),.152,mat,n=10)
                B((x+.321,yy,h+.16),(.26,.378,.044),'wk_baffle')
            B((x,yy,1.72),(.28,.29,.42),'wk_caution')
        for x in (-62,3,47,73):
            yy2=yy+1.15*j
            s.rod((x,yy2,.19),(x,yy2,1.14),.301,'wk_tanger',n=10)
            s.rod((x,yy2,1.14),(x,yy2,1.32),.272,'wk_frame',n=10)
            s.rod((x,yy2,1.32),(x,yy2,1.417),.281,'wk_tanger',n=10)
    road_taxi(s,58,-9.83,'TaxiA')
    road_taxi(s,1,-5.92,'TaxiB')
    road_taxi(s,-16,6.08,'TaxiC',pi)
    bus(s,-26,-10.27)

def austin(scene):
    s=RoadFrame(scene)
    canyon(s)
    austin_shops(s)
    street_edges(s)

def station_parts(s):
    """Passenger-level entrance openings and stairways down to the public terrace."""
    B=s.box
    s.group('WK.01.P09.Stairs')
    for x in (435,531):
        # 15 equal risers from the terrace at 328.500 to the platform at 331.015.
        # The sloping run ends at y=2310.90. The slab starts at y=2311.20.
        start=2306.10
        run=.32
        finish=start+15*run
        platform=2335.-15.3-17./2
        for i in range(15):
            z=328.5+(i+1)*2.515/15
            tread=start+i*run
            B((x,tread+run*.5,(328.5+z)/2),(9.47,run,z-328.5),'wk_tiles')
            B((x,tread+.038,z+.002),(9.46,.043,.004),'wk_paper')
        B((x,(finish+platform)/2,329.7575),(9.47,platform-finish,2.515),'wk_tiles')
        for j in (-1,0,1):
            xx=x+j*4.61
            s.beam((xx,start,329.61),(xx,finish,332.125),.093,.09,'wk_rail')
            s.beam((xx,finish,332.125),(xx,platform+.23,332.125),.093,.09,'wk_rail')
            for k in range(4):
                B((xx,start+.03+k*1.59,329.065+k*2.515/3),(.085,.085,1.14),'wk_rail')
        B((x,2309,336.41),(13.2,6.9,.53),'wk_frame')
        B((x,2305.54,336.32),(13.25,.15,.21),'wk_neon')
        B((x,2310.39,335.62),(9.47,.38,1.19),'wk_jade')
        B((x,2310.18,335.69),(6.71,.14,.26),'wk_cream')
        for k in (-1,1):
            B((x+5.86*k,2306.16,332.48),(.36,.41,7.86),'wk_rivet')
    s.group('WK.01.P09.VentFins')
    for i in range(17):
        x=418+i*9.5
        s.beam((x-2.61,2306.32,345.1),(x+2.61,2306.32,358.71),1.81,1.33,'wk_coral')
        s.beam((x-2.79,2305.34,345.2),(x+2.48,2305.34,358.6),.31,.33,'wk_tanger')
    for i in range(5):
        y=2322+i*6.87
        s.beam((582.17,y,349.32),(582.17,y+3.05,358.71),1.64,1.08,'wk_rubine')
        s.beam((583.07,y,349.32),(583.07,y+3.05,358.71),.25,.14,'wk_neon')
    s.group('WK.01.P09.Lift')
    for x in (382,587):
        B((x,2314,341),(5.66,5.44,25.2),'wk_screen')
        for j in (-1,1):
            B((x+2.81*j,2314,341),(.37,5.67,25.2),'wk_rivet')
            B((x+2.45*j,2311.1,341),(.23,.27,25.2),'wk_rail')
        for z in (331.5,342,350.3):
            B((x,2310.64,z),(4.16,1.18,4.32),'wk_warm')
            for j in (-1,1):
                B((x,2310.6,z+j*2.14),(4.44,1.46,.31),'wk_rivet')
                B((x+1.95*j,2310,z),(.12,.16,4.2),'wk_baffle')
            B((x,2309.91,z+1.81),(4.02,.091,.152),'wk_cream')
    s.group('WK.01.P09.Canopy')
    # A hollow outward-facing public atrium with a continuous glazed corner.
    p=octo(320,2254,111,42,6)
    for z in (328.5,334.84,341.18,347.52,353.86):
        s.slab(p,z,z+.59,'wk_rivet')
        if z<353:
            for i in range(15):
                x=272+i*6.9
                for j in (-1,1):
                    B((x,2254+j*20.94,z+3.47),(.27,.39,5.77),'wk_frame')
                    if i<14:
                        B((x+3.45,2254+j*20.97,z+3.47),(6.59,.19,5.7),'clear')
                        B((x+3.45,2254+j*17.61,z+5.94),(6.19,.23,.21),'wk_cream')
                        B((x+3.45,2254+j*11.93,z+3.47),(6.61,.59,5.78),['wk_hotel','wk_warm','wk_glassD'][i%3])
            for j in (-1,1):
                B((320+55.46*j,2254,z+3.47),(.26,30,5.78),'clear')
                for k in range(6):
                    B((320+55.46*j,2239+k*6,z+3.47),(.44,.39,5.77),'wk_frame')
                for k in (-1,1):
                    s.beam((320+j*55.5,2254+k*15,z+3.47),(320+j*49.5,2254+k*21,z+3.47),.26,5.8,'wk_glassB')
    s.slab(octo(320,2254,118,48,6),354.45,355.07,'wk_anod')
    B((320,2230.09,354.85),(105,.31,.23),'wk_neon')
    # Open-ended promenades and thin planted terraces give close shots scale.
    s.group('WK.01.P09.Terrace')
    for y,x0,x1 in [(2150,124,551),(2259,632,871)]:
        z=328.5 if y==2150 else 327.5
        B(((x0+x1)/2,y,z+1.16),(x1-x0,.135,.14),'wk_rail')
        B(((x0+x1)/2,y,z+.57),(x1-x0,.067,1.1),'clear')
        for i in range(round((x1-x0)/3.41)):
            B((x0+3.41*i,y,z+.57),(.088,.14,1.13),'wk_rivet')
    for i in range(18):
        x=155+i*18.87
        for y in (2161.13,2201.34):
            B((x,y,328.98),(6.07,1.99,.96),'wk_frame')
            B((x,y,329.46),(5.63,1.66,.14),'wk_tiles')
            s.rod((x,y,329.52),(x,y,332.49),.119,'wood',n=7)
            for k in range(4):
                a=k*2.4+i*.76
                s.ball((x+cos(a)*.82,y+sin(a)*.75,332.26+.59*k),(.99,.9,1.12),'wk_leaves' if k%2 else 'green',n=6)

def apron_parts(s):
    B=s.box
    s.group('WK.03.Apron.SafetyEdges')
    for x,y,z in [(-121,2125,280),(-123,2090,280),(-112,2054,280),(-118,2108,242)]:
        pts=octo(x,y,31,30,7)
        for i,(p,q) in enumerate(zip(pts,pts[1:]+pts[:1])):
            if i==2:continue
            n=round(hypot(p[0]-q[0],p[1]-q[1])/2.45)
            for k in range(n):
                a,b=interp(p,q,k/n),interp(p,q,(k+1)/n)
                B((*a,z+.56),(.083,.083,1.13),'wk_caution' if not k%3 else 'wk_rail')
                s.beam((*a,z+1.11),(*b,z+1.11),.079,.079,'wk_rail')
                s.beam((*a,z+.31),(*b,z+.31),.108,.14,'wk_coral')
                s.beam((*a,z+.64),(*b,z+.64),.061,.061,'wk_frame')
            if i%2:
                B((*q,z+.83),(.147,.147,1.69),'wk_caution')
                B((*q,z+1.77),(.194,.194,.27),'wk_neon')
        for j in (-1,1):
            for k in range(4):
                a=x+11.65+k*2.11
                B((a,y+3.53*j,z+.47),(.143,.143,.94),'wk_caution')
                B((a,y+3.53*j,z+.66),(.161,.161,.12),'wk_frame')
        for k in range(5):
            xx=x+8.54+k*.68
            B((xx,y+10.1,z+.68),(.58,.82,1.32),'wk_anod')
            B((xx,y+9.67,z+.61),(.41,.06,.69),'wk_baffle')
            B((xx,y+9.63,z+1.17),(.17,.078,.081),'wk_neon')
        for j in (-1,1):
            for k in range(8):
                B((x+12.56+.16*k,y+j*2.77,z+1.59),(.068,.18,2.97),'wk_frame')
    # Hero boarding stairs are deliberately placed between the rotor discs.
    s.group('WK.03.Apron.Boarding')
    for x,y in [(-123,2090),(-121,2125)]:
        # Four 180 mm rises above the apron. The 300 mm goings terminate at
        # +1.95 m, exactly where the fixed 510 mm threshold plate begins.
        for k in range(4):
            front=y+3.15-k*.30
            tread=280.+.18*(k+1)
            B((x,front-.15,tread-.039),(1.32,.30,.078),'wk_rivet')
            B((x,front-.015,tread-.129),(1.32,.03,.102),'wk_anod')
            B((x,front-.03,tread+.002),(1.28,.032,.004),'wk_caution')
        for j in (-1,1):
            xx=x+.651*j
            s.beam((xx,y+3.15,280.045),(xx,y+1.95,280.664),.078,.116,'wk_anod')
            B((xx,y+3.145,280.039),(.14,.16,.078),'wk_rubber')
            B((xx,y+1.954,280.602),(.123,.185,.128),'wk_frame')
            s.beam((xx,y+3.15,280.98),(xx,y+1.95,281.70),.052,.052,'wk_rail')
            s.beam((xx,y+1.95,281.70),(xx,y+1.36,281.70),.052,.052,'wk_rail')
            for k in (0,1):
                B((xx,y+3.15-k*1.2,280.49+k*.72),(.048,.049,.98),'wk_rail')
        # A ground power trolley and two tow loops beside the boarding bridge.
        B((x+8,y-5.71,280.61),(2.55,1.36,.78),'wk_caution')
        B((x+8,y-5.71,281),(2.42,1.39,.13),'wk_frame')
        for j in (-1,1):
            for k in (-1,1):
                s.rod((x+8+.77*j,y-5.71+.46*k,280.246),(x+8+.77*j,y-5.71+.711*k,280.246),.23,'wk_rubber',n=10)
            s.beam((x+6.76,y-5.71+.52*j,280.42),(x+5.46,y-5.71,280.29),.067,.067,'wk_rail')
    s.group('WK.03.Apron.ServiceSpine')
    # Protected sloping cladding, service ducts and cargo doors in the inter-deck void.
    for y in (2067,2099,2133):
        for i in range(3):
            yy=y+i*.76
            m=['wk_caution','wk_anod','wk_coral'][i]
            for a,b in [((-84,yy,239),(-89,yy,263)),((-89,yy,263),(-91,yy,278)),((-91,yy,278),(-86,yy,291)),((-86,yy,291),(-80,yy,312))]:
                s.rod(a,b,.23,m,n=8)
                s.rod(a,interp(a,b,.038),.313,'wk_rivet',n=8)
    for i in range(9):
        y=2068.5+i*10.1
        B((-82.9,y,250.71),(6.89,9.64,15.24),'wk_frame')
        B((-86.54,y,251.2),(.47,7.91,10.62),'wk_caution')
        for j in range(7):
            B((-86.82,y,246.58+j*1.52),(.12,7.71,.085),'wk_baffle')
        B((-86.86,y,257.61),(.15,6.14,.26),'wk_cream')
    B((-86.4,2109,243.26),(12.71,94.4,1.47),'wk_anod')
    for j in (-1,1):
        B((-89.3+1.15*j,2109,244.09),(.17,94.4,.27),'wk_rail')

def grove(s,x,y,z,k):
    """Planter, hardwood seat, a multi-stem tree and understory below the crown."""
    B=s.box
    s.slab(octo(x,y,5.36,2.13,.37),z,z+.72,'wk_slate')
    s.slab(octo(x,y,5.12,1.91,.36),z+.72,z+.8,'wk_umber')
    for i in range(3):
        B((x,y-1.1-.18*i,z+.49),(3.57,.15,.11),'wood')
    for i in (-1,1):
        B((x+1.42*i,y-1.26,z+.24),(.13,.52,.48),'wk_frame')
    h=2.65+.21*(k%5)
    p=(x+.13*sin(k),y,z+h)
    s.rod((x,y,z+.72),p,.12,'wood',n=6)
    for i in range(4):
        a=k*1.4+i*2.39
        xx=x+cos(a)*(.84-.14*i)
        yy=y+sin(a)*(.96-.16*i)
        zz=z+h+.24+i*.41
        s.rod(interp((x,y,z+.72),p,.6),(xx,yy,zz),.065,'wood',n=5)
        rad=1.19-.09*i
        s.ball((xx,yy,zz),(rad,rad*.9,rad*.82),['wk_pine','wk_moss','wk_leaves','wk_grass'][i],n=7)
    for m in (-1,1):
        s.ball((x+1.63*m,y,z+1.05),(.86,.73,.56),'wk_moss' if k%2 else 'wk_grass',n=6)

def bistro(s,x,y,z,k):
    B=s.box
    s.rod((x,y,z),(x,y,z+.72),.073,'wk_anod',n=7)
    s.rod((x,y,z+.72),(x,y,z+.793),.544,'wk_sand',n=10)
    for i in (-1,1):
        xx=x+.874*i
        B((xx,y,z+.461),(.481,.48,.093),'wood')
        B((xx+.209*i,y,z+.683),(.064,.46,.36),'wk_umber')
        for d in (-1,1):
            B((xx,y+.173*d,z+.215),(.32,.062,.43),'wk_slate')
    if k%2:
        s.rod((x,y,z+.79),(x,y,z+2.62),.039,'wk_bronze',n=6)
        s.loft([level(ellipse(x,y,1.61,1.61,8),z+2.25),level(ellipse(x,y,.148,.148,8),z+2.73)],'wk_paper' if k%3 else 'wk_clay')
        s.rod((x,y,z+2.73),(x,y,z+2.84),.064,'wk_anod',n=6)

def cafe(s,x,y,z,n,m):
    """A small counter, glazed return and prep area behind an open-air dining terrace."""
    B=s.box
    p=octo(x,y,13.56,5.67,.73)
    s.slab(p,z,z+.145,'wk_tiles')
    s.slab(octo(x+.33,y,15.97,7.23,.79),z+3.85,z+4.09,m)
    B((x,y+2.39,z+1.92),(12.76,.71,3.78),'wk_umber')
    for j in (-1,1):
        xx=x+6.49*j
        B((xx,y,z+1.96),(.086,5.44,3.74),'wk_shop')
        B((xx,y,z+3.55),(.21,5.6,.55),'wk_sand')
        for i in range(3):
            B((xx,y-2.72+2.63*i,z+2.03),(.13,.16,3.97),'wk_anod')
    for k in range(5):
        xx=x-5.98+k*2.99
        B((xx,y-2.71,z+1.94),(.139,.144,3.86),'wk_anod')
        if k<4:
            B((xx+1.49,y-2.69,z+3.56),(2.88,.24,.46),m)
            if k not in (n%4,(n+2)%4):
                B((xx+1.49,y-2.69,z+1.85),(2.88,.062,3.36),'wk_shop')
    B((x,y-.88,z+.68),(9.21,.92,1.12),'wk_bronze')
    B((x,y-.88,z+1.26),(9.61,1.13,.121),'wk_sand')
    for k in range(8):
        xx=x-4.02+k*1.14
        B((xx,y+1.97,z+1.21),(.96,.57,2.28),'wk_jade2' if k%2 else 'wk_plum')
        B((xx,y+1.61,z+1.61),(.85,.24,.09),'wk_low')
    B((x,y-.16,z+3.68),(10.31,.22,.098),'wk_low')
    for i in range(3):
        B((x-3.36+i*1.82,y-.85,z+1.54),(1.19,.64,.46),'wk_frame')
        B((x-3.36+i*1.82,y-1.19,z+1.57),(1.11,.04,.37),'wk_lite')
    B((x+2.91,y+1.43,z+4.39),(4.38,1.49,.57),'wk_anod')
    for k in range(7):
        B((x+1.12+k*.58,y+1.41,z+4.69),(.27,1.18,.087),'wk_baffle')

def arcade(s):
    """Station forecourt, trackside retail gallery and three stepped public roof gardens."""
    B=s.box
    strips=[
        ('East',630,786,2273.36,2287.57,340.),
        ('Harbour',144,476,2165.31,2190.41,341.),
        ('West',146,380,2206.32,2221.51,341.),
        ('South',499,583,2191.31,2204.47,341.)]
    for k,(name,x0,x1,ya,yb,z) in enumerate(strips):
        mid=(x0+x1)*.5; w=x1-x0; y=(ya+yb)/2
        s.group('WK.01.Arcade.'+name+'.Paving')
        B((mid,y,z+.078),(w,yb-ya,.156),'wk_tiles' if k%2 else 'wk_sand')
        z+=.156
        for i in range(1,round(w/3.23)):
            xx=x0+i*3.23
            B((xx,y,z+.009),(.031,yb-ya,.016),'wk_joint')
        for yy in (ya,yb):
            B((mid,yy,z+1.115),(w,.079,.09),'wk_rail')
            B((mid,yy,z+.576),(w,.037,1.05),'wk_lite')
            B((mid,yy,z+.082),(w,.149,.161),'wk_anod')
            n=round(w/3.4)
            for i in range(n+1):
                B((x0+w*i/n,yy,z+.59),(.073,.103,1.14),'wk_frame')
        for xx in (x0,x1):
            B((xx,y,z+1.115),(.086,yb-ya,.083),'wk_rail')
            B((xx,y,z+.576),(.036,yb-ya,1.05),'wk_lite')
        s.group('WK.01.Arcade.'+name+'.Cafes')
        centres=[[641,668.2,689,749,777],[168,243,294,408],[162,252,347],[521,567]][k]
        for i,xx in enumerate(centres):
            cafe(s,xx,y+2.92,z,i,['wk_jade2','wk_clay','wk_sand','wk_bronze'][i%4])
            for a in (-1,1):
                bistro(s,xx+2.5*a,y-2.56,z,i+(a+1)//2)
        s.group('WK.01.Arcade.'+name+'.Garden')
        trees=[[636.5,649,659,679,684,697,723,737,756,773],[151,177,212,232,267,299,337,366,391,419,437,466],[158,179,203,239,279,313,327,362],[507,534,556,577]][k]
        for n,xx in enumerate(trees):
            grove(s,xx,ya+2.02,z,n)
        for i in range(1,round(w/9)):
            xx=x0+w*i/round(w/9)
            B((xx,yb-.72,z+.524),(6.36,1.18,1.01),'wk_baffle')
            B((xx,yb-.72,z+1.134),(6.09,1.03,.28),'wk_moss')
        # Enclosed lift head and maintenance panel at the east end of every bar.
        xx=x1-3.48
        B((xx,y-1,z+1.72),(4.77,5.16,3.45),'wk_slate')
        B((xx,y-1,z+3.62),(5.31,5.74,.38),'wk_titan')
        for j in (-1,1):
            B((xx+.61*j,y-3.59,z+1.26),(1.16,.096,2.49),'wk_titan')
        B((xx,y-3.66,z+2.72),(2.59,.17,.139),'wk_low')
    # A cantilevered podium around the former blank wall of the eastern annex.
    s.group('WK.01.Arcade.Annex.Shop')
    for a in (328.5,333.47,338.44,343.41):
        s.slab(octo(596.26,2254,14.31,47.16,2.21),a,a+.391,'wk_anod')
        if a>343:continue
        for i in range(9):
            y=2233.8+i*5.04
            B((601.7,y,a+2.51),(.49,.32,4.92),'wk_titan')
            if i<8:
                B((599.58,y+2.51,a+2.34),(.066,4.82,4.01),'wk_shop')
                B((599.54,y+2.51,a+4.4),(.72,4.99,.66),['wk_ox','wk_bronze','wk_plum','wk_jade2'][i%4])
                B((598.18,y+2.51,a+.97),(1.37,3.87,1.17),'wk_umber')
                B((594.64,y+2.51,a+2.32),(.67,4.89,3.74),'wk_warm' if i%3 else 'wk_slate')
                B((597.34,y+2.51,a+4.31),(.148,3.71,.146),'wk_low')
        for y in (2230.91,2277.13):
            B((595.97,y,a+2.38),(9.61,.21,4.51),'wk_lite')
            for m in range(4):
                B((591.61+m*2.89,y,a+2.39),(.142,.37,4.51),'wk_rivet')
        if a>329:
            B((603.26,2254,a+1.5),(.108,42,.093),'wk_rail')
            B((603.26,2254,a+.93),(.048,42,1.05),'wk_lite')
    s.group('WK.01.Arcade.Annex.Terrace')
    for i in range(6):
        yy=2235.1+7.53*i
        grove(s,597.19,yy,343.812,i)
        bistro(s,600.1,yy+2.01,343.812,i)
    # A lower gallery, facing the station. Slender splayed columns carry real glazing bars.
    for q,(x0,run,y,z) in enumerate([(396,15,2289,328.5),(612,11,2301,327.5),(150,23,2197,328.5)]):
        s.group('WK.01.Arcade.Gallery.%02d'%(q+1))
        for i in range(run+1):
            x=x0+8.11*i
            s.rod((x,y,z),(x,y,z+3.16),.171,'wk_anod',n=7)
            for j in (-1,1):
                s.beam((x,y,z+2.74),(x,y+j*2.26,z+4.44),.151,.209,'wk_rivet')
            s.beam((x,y-3.12,z+4.45),(x,y+3.12,z+4.45),.186,.26,'wk_frame')
            if i==run:continue
            B((x+4.055,y,z+4.61),(8.09,6.1,.096),'wk_lite')
            for dy in (-3.04,0,3.04):
                B((x+4.055,y+dy,z+4.64),(8.14,.161,.25),'wk_rivet')
            B((x+4.055,y,z+4.43),(6.62,.112,.093),'wk_low')
            if i%3==1:
                grove(s,x+3.96,y+4.61,z,i)
            elif i%3==2:
                B((x+4.03,y+1.14,z+.45),(3.15,.58,.139),'wood')
                for side in (-1,1):
                    B((x+4.03+1.23*side,y+1.17,z+.24),(.16,.43,.48),'wk_rail')
    s.group('WK.01.Arcade.Trackside')
    for i,(x,y,z) in enumerate([(625,2352,327.5),(731,2345,327.5),(793,2339,327.5),(870,2326,327.5),(953,2268,327.5)]):
        cafe(s,x,y,z,i,['wk_coral','wk_ox','wk_plum'][i%3])
        grove(s,x-11,y,z,i)
        bistro(s,x,y-4.91,z,i)

def air_lounge(s):
    """Harbour-side boarding galleries, landing pad surface details and ground equipment."""
    B=s.box
    for index,(x,y,z) in enumerate([(-121,2125,280),(-123,2090,280),(-112,2054,280),(-118,2108,242)]):
        s.group('WK.03.Pad.%d.Platework'%(index+1))
        # Expansion joints are clipped at the chamfers. Painted rings remain above them.
        for i in range(-6,7):
            v=i*2.31+.22
            a=15-max(0,abs(v)-8.5)
            b=15.5-max(0,abs(v)-8)
            B((x+v,y,z+.006),(.023,a*2-.28,.009),'wk_joint')
            B((x,y+v,z+.006),(b*2-.28,.023,.009),'wk_joint')
        for i in range(12):
            a=TAU*(i+.5)/12
            xx=x+7.08*cos(a); yy=y+7.08*sin(a)
            s.rod((xx,yy,z+.014),(xx,yy,z+.024),.176,'wk_graph',n=8)
            s.rod((xx,yy,z+.023),(xx,yy,z+.041),.144,'wk_rivet',n=8)
            B((xx,yy,z+.044),(.21,.049,.015),'wk_graph',yaw=a)
        for j in (-1,1):
            B((x+11.44,y+2.13*j,z+.046),(7.62,.124,.036),'wk_paper')
            B((x,y+13.43*j,z+.023),(16.13,.303,.033),'wk_frame')
            for k in range(13):
                xx=x+(k-6)*1.1
                B((xx,y+13.43*j,z+.047),(.148,.253,.032),'wk_caution',yaw=.42)
            xx=x+11.52
            yy=y+j*4.91
            s.rod((xx,yy,z+.047),(xx,yy,z+1.68),.067,'wk_cable',n=8)
            B((xx,yy,z+1.61),(.21,.29,.14),'wk_frame')
            B((xx,yy,z+1.73),(.17,.182,.137),'wk_neon')
        for i in range(3):
            xx=x+8.82+i*.724
            B((xx,y+9.61,z+.807),(.27,.02,.202),'wk_caution')
            B((xx,y+9.58,z+.8),(.11,.02,.143),'wk_graph')
            B((xx,y+9.57,z+.54),(.17,.034,.064),'wk_rail')
        # Apron edge service lanes and safety beacons.
        for a in (2.27,4.02,5.46):
            xx=x+13.6*cos(a)
            yy=y+13.6*sin(a)
            s.rod((xx,yy,z+.011),(xx,yy,z+1.67),.047,'wk_anod',n=6)
            s.rod((xx,yy,z+1.67),(xx,yy,z+1.798),.123,'wk_rivet',n=8)
            s.rod((xx,yy,z+1.79),(xx,yy,z+2.06),.093,'wk_neon',n=8)
        s.group('WK.03.Pad.%d.Jetway'%(index+1))
        for j in (-1,1):
            B((x+19,y+j*2.79,z+1.03),(13.95,.092,.089),'wk_rail')
            B((x+19,y+j*2.79,z+.57),(13.91,.19,.32),'wk_anod')
            for k in range(5):
                xx=x+12+2.8*k
                s.beam((xx,y+2.81*j,z+.72),(xx+2.8,y+2.81*j,z+2.81),.061,.086,'wk_rivet')
                B((xx+1.4,y+2.778*j,z+2.64),(2.58,.086,.081),'wk_rail')
            for k in range(4):
                xx=x+13.09+.824*k
                s.rod((xx,y+3.06*j,z+.08),(xx,y+3.06*j,z+.81),.178,'wk_rubine',n=8)
                s.rod((xx,y+3.06*j,z+.81),(xx,y+3.06*j,z+.92),.087,'wk_cable',n=7)
                B((xx,y+3.06*j,z+.956),(.16,.291,.067),'wk_baffle')
                B((xx,y+3.233*j,z+.47),(.228,.032,.181),'wk_paper')
        for k in range(6):
            B((x+12.4+2.33*k,y,z+3.446),(.123,5.71,.049),'wk_rivet')
        B((x+14.26,y,z+3.515),(3.02,3.59,.171),'wk_frame')
        for k in range(11):
            B((x+13.01+.253*k,y,z+3.65),(.096,3.38,.14),'wk_rivet')
        B((x+11.79,y,z+2.77),(.36,5.69,.69),'wk_graph')
        B((x+11.55,y,z+2.775),(.125,3.32,.176),'wk_low')
        for k in (-1,1):
            B((x+11.76,y+2.39*k,z+1.24),(.41,.45,2.48),'wk_baffle')
            B((x+11.47,y+2.39*k,z+1.55),(.176,.27,.43),'wk_rail')
            B((x+11.344,y+2.39*k,z+1.59),(.084,.18,.244),'wk_glassA')
            B((x+11.39,y+2.39*k,z+1.32),(.072,.23,.064),'wk_low')
        for j in (-1,1):
            B((x+19,y+1.86*j,z+.43),(5.64,.69,.14),'wk_titan')
            B((x+19,y+2.162*j,z+.83),(5.64,.139,.63),'wk_anod')
            for k in range(5):
                B((x+17+k,y+1.86*j,z+.54),(.719,.571,.128),'wk_jade2')
                B((x+17+k,y+2.041*j,z+.84),(.719,.13,.52),'wk_jade2')
            for k in (-1,1):
                B((x+19+1.69*k,y+1.86*j,z+.179),(.171,.59,.36),'wk_frame')
    s.group('WK.03.Apron.Radio')
    # Cabin-side towbar, baggage trolley, hoses, fittings and a protected windsock.
    for x,y in [(-123,2090),(-121,2125)]:
        for j in range(3):
            B((x+7.17+.8*j,y-5.014,280.74),(.584,.054,.227),'wk_anod')
            B((x+7.17+.8*j,y-4.978,280.75),(.112,.05,.174),'wk_rail')
        for j in (0,1):
            cable=[(x+7.14+j*.19,y-5.02,280.67),(x+6.91+j*.22,y-4.39,280.11),
                   (x+5.49+j*.37,y-3.71,280.064),(x+5.21+j*.33,y-1.18,280.07),
                   (x+3.39+j*.19,y-.81,280.069),(x+2.91+j*.11,y-.79,280.7)]
            for p,q in zip(cable,cable[1:]):
                s.rod(p,q,.039,'wk_tanger' if j==0 else 'wk_rubber',n=6)
        B((x-6.19,y+5.71,280.419),(2.31,1.42,.162),'wk_anod')
        for i in (-1,1):
            for j in (-1,1):
                s.rod((x-6.19+i*.811,y+5.71+.49*j,280.19),(x-6.19+i*.811,y+5.71+.631*j,280.19),.166,'wk_rubber',n=8)
                B((x-6.19+i*.994,y+5.71+.64*j,280.839),(.081,.079,.72),'wk_titan')
            B((x-6.19,y+5.71+.64*i,281.19),(2.07,.068,.092),'wk_caution')
        for i in range(3):
            xx=x-6.86+i*.661
            B((xx,y+5.71,280.88),(.602,1.1,.784),['wk_umber','wk_moss','wk_clay'][i])
            B((xx,y+5.71,281.18),(.619,1.12,.076),'wk_rail')
            B((xx,y+5.71,281.341),(.13,1.11,.142),'wk_frame')
        xx=x-8.31; yy=y-10.82
        s.rod((xx,yy,280.05),(xx,yy,284.71),.055,'wk_titan',n=7)
        s.rod((xx,yy,284.69),(xx,yy,284.94),.089,'wk_neon',n=7)
        for i in range(6):
            s.rod((xx-.394*i,yy,284.47-i*.058),(xx-.394*(i+1),yy,284.47-(i+1)*.058),.21-.023*i,'wk_paper' if i%2 else 'wk_coral',n=9)
    s.group('WK.03.Apron.GateHall')
    for i in range(17):
        yy=2063+6*i
        B((-96.01,yy,284.83),(.14,5.99,.132),'wk_titan')
        B((-96.01,yy,281.41),(.14,5.99,.122),'wk_rail')
        if i%3!=1:
            s.beam((-96,yy-2.96,280.12),(-96,yy+2.96,286.13),.18,.145,'wk_anod')
        if i%4==0:
            B((-89,yy,280.66),(1.24,4.51,1.26),'wk_bronze')
            B((-89,yy,281.33),(1.41,4.76,.09),'wk_paper')
            B((-89.3,yy,281.64),(.17,.32,.57),'wk_anod')
            B((-89.5,yy,281.98),(.19,.89,.64),'wk_glassC')
    for i in range(3):
        y=2075.3+35*i
        B((-92.5,y,289.08),(10.92,6.9,5.02),'wk_frame')
        for j in range(10):
            B((-98.03,y-2.88+.64*j,289.06),(.25,.283,4.57),'wk_rivet')
