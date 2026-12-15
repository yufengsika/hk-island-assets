"""Double-ended Hong Kong harbour launch and moving water. Units are metres, Z up.
Place beside marine_core.py. Import is inert. No images, add-ons or network are required.
The origin is the vessel centre at mean water level, local bow +Y, starboard +X.
"""
import math, os
from math import sin, cos, pi, tau, sqrt, exp, radians, atan2, ceil
import numpy as np
from marine_core import (bpy, V, Mat, Mesh, material, pal, empty, text3, cjk, OUT,
                    clean, rgb)

# Dimensions informed by Table 37, Hong Kong Port Works Design Manual, Part 1.
# An original vessel, not a survey, working plan or replica.
L, B, T = 36.30, 8.60, 2.14
D0, D1, ROOF = .89, 3.42, 5.94
SOURCE = 'Original geometry and surfaces. Vessel class dimensions informed by Hong Kong CEDD Port Works Design Manual Part 1, Table 37, p.137.'
_ID = 'SM_Tideway_HarbourFerry'

def _colours():
    pal.update({
        'HullVerdigris':('134637',.38,.20), 'BootRed':('723d34',.53,.12),
        'HullBoot':('0a2b24',.31,.18), 'Belting':('302e28',.56,.03),
        'SeaGreen':('146147',.32,.24), 'FlakeGreen':('245443',.47,.22),
        'CabinCream':('f3efe1',.36,.13), 'RibIvory':('dbd4be',.41,.22),
        'BridgeGrey':('aeb6aa',.57,.24), 'Vent':('182023',.66,.11),
        'Fender':('1f2423',.71,.00), 'Varnish':('9d5629',.29,.02),
        'OiledWood':('a56e42',.46,.00), 'SaltOak':('92603a',.50,.00),
        'DeckPine':('b58b58',.46,.01), 'Gunmetal':('455050',.34,.72),
        'TwoTone':('212826',.34,.40), 'Jute':('b29868',.70,.00),
        'Bleach':('ece4d2',.55,.00), 'Poppy':('c73c1b',.34,.06),
        'BuoyWhite':('ede9df',.43,.05), 'MarineOrange':('d94e1e',.35,.04),
        'StackSoot':('141819',.68,.21), 'Nameplate':('f1d096',.34,.46),
        'Leaded':('6b8a8a',.092,.26), 'Scupper':('101e19',.45,.01),
        'DeckLight':('f6f1ca',.30,.14), 'Wake':('194454',.18,.15),
        'PortLens':('c93324',.22,.10),'StarboardLens':('48b880',.22,.12)})
    p=material('Leaded').node_tree.nodes.get('Principled BSDF')
    p.inputs['Alpha'].default_value=.275
    p.inputs['IOR'].default_value=1.49
    material('Leaded').surface_render_method='BLENDED'
    for k in ('Varnish','SeaGreen','CabinCream','MarineOrange','HullVerdigris'):
        bs=material(k).node_tree.nodes.get('Principled BSDF')
        bs.inputs['Coat Weight'].default_value=.32
        bs.inputs['Coat Roughness'].default_value=.21
    for k,v in [('DeckLight',1.4),('PortLens',1.1),('StarboardLens',1.1)]:
        bs=material(k).node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(*rgb(pal[k][0]),1.)
        bs.inputs['Emission Strength'].default_value=v

def _sheer(y):
    u=y/18.15
    return .22*u*u+.18*u**4

def _lower(y):
    # Straight parallel midbody, elliptical ends meeting a gently raked stem.
    return 4.045*sqrt(max(0,1-(max(0,abs(y)-9.15)/8.79)**2))

def _upper(y):
    a=abs(y)
    if a<10.:return 4.015
    if a<15.65:return 4.015-.496*((a-10)/5.65)**2
    t=min(1.,(a-15.65)/1.63)
    return (3.519-.286*t)*sqrt(max(0,1.-t*t))

def _path_y(ys,width,sgn,z,dx=0):
    return [(sgn*(width(y)+dx),y,z+_sheer(y)) for y in ys]

def _loop(width,z,upper):
    c,e=(15.65,17.28) if upper else (9.15,17.94)
    edge=list(np.linspace(0,c,22))+[c+(e-c)*sin(j*pi/56) for j in range(1,29)]
    ray=[(width(y),float(y),z+_sheer(y)) for y in edge]
    return ray+[(-x,y,h) for x,y,h in reversed(ray[1:-1])]+[(-x,-y,h) for x,y,h in ray]+[(x,-y,h) for x,y,h in reversed(ray[1:-1])]

def _skin(m,levels,colours,smooth=True,cap=True):
    n=len(levels[0]); pts=[p for level in levels for p in level]
    f=[]; k=[]; sm=[]
    for j in range(len(levels)-1):
        for i in range(n):
            a=j*n+i; b=j*n+(i+1)%n
            f.append((a,b,b+n,a+n));k.append(colours[j]);sm.append(smooth)
    if cap:
        # Centreline fan with nonplanar caps kept under decking.
        for rev,ring,start in [(True,levels[0],0),(False,levels[-1],len(pts)-n)]:
            # A convex sheer projects above a planar centre fan. Recess the
            # invisible upper closure beneath the true curved deck.
            idx=len(pts);pts.append((0,0,ring[0][2]-(0. if rev else 1.02)))
            for j in range(n):
                a=start+j;b=start+(j+1)%n
                f.append((idx,b,a) if rev else (idx,a,b))
                k.append(colours[0 if rev else -1]);sm.append(False)
    m.add(pts,f,k,sm)

def _seam(m,pts,w,h,col):
    # Closed, narrow metal edging around the sheer line.
    n=len(pts);vv=[]
    for j,(x,y,z) in enumerate(pts):
        u=pts[(j+1)%n][1]-pts[j-1][1];v=pts[j-1][0]-pts[(j+1)%n][0]
        r=w*.5/math.hypot(u,v)
        vv.extend([(x+u*r*a,y+v*r*a,z+b*h*.5) for a,b in [(1,-1),(1,1),(-1,1),(-1,-1)]])
    ff=[]
    for j in range(n):
        for t in range(4):
            i=j*4+t;nxt=j*4+(t+1)%4
            ff.append((i,(i+4)%len(vv),(nxt+4)%len(vv),nxt))
    m.add(vv,ff,col,True)

def _strip(m,path,base,top,depth,col,sign=1):
    # Sweep a watertight plate between variable, potentially curved edges.
    if len(path)<2:return
    pts=[];ff=[]
    for j,p in enumerate(path):
        x,y,z=p
        bot=base[j] if isinstance(base,(tuple,list,np.ndarray)) else base
        hi=top[j] if isinstance(top,(tuple,list,np.ndarray)) else top
        pts.extend([(x,y,z+bot),(x,y,z+hi),(x-depth*sign,y,z+hi),(x-depth*sign,y,z+bot)])
        if j>0:
            for i in range(4):
                a=4*(j-1)+i;b=4*(j-1)+(i+1)%4
                ff.append((a,b,b+4,a+4))
    ff.extend([(0,1,2,3),tuple(range(len(pts)-1,len(pts)-5,-1))])
    m.add(pts,ff,col,True)

def _hoop(m,pos,r,a,k,n=28,v=7,bands=None,flatten=1.0):
    # Torus lies in local YZ. An exact periodic frame avoids twist at the seam.
    pts=[];ff=[];tags=[]
    for i in range(n):
        t=tau*i/n
        for j in range(v):
            p=tau*j/v; w=r+a*cos(p)
            pts.append((pos[0]+flatten*a*sin(p),pos[1]+w*cos(t),pos[2]+w*sin(t)))
            u=i*v+j;b=i*v+(j+1)%v
            ff.append((u,(u+v)%(n*v),(b+v)%(n*v),b))
            tags.append(bands if bands and (i+n//8)%max(n//4,1)<max(1,n//16) else k)
    m.add(pts,ff,tags,True)

def _part(m,parent,bevel=0):
    return m.finish(bevel,parent=parent)

def _repeat(master,placements,parent):
    """Link repeated fittings as shared meshes, not expanded arrays."""
    obs=[]
    for i,(x,y,z,ang) in enumerate(placements):
        o=master if i==0 else master.copy()
        if i:
            bpy.context.scene.collection.objects.link(o)
            o.name=master.name+'_'+str(i).zfill(3)
        o.parent=parent;o.location=(x,y,z);o.rotation_euler=(0,0,ang);obs.append(o)
    return obs

def _shell(root):
    hull=Mesh('FW_01_Raked_Double_End_Hull')
    steel=Mesh('FW_02_Rubbing_Strakes')
    boards=Mesh('FW_03_Deck_Substrates')
    levels=[]
    # Prismatic sections are drawn in actual 3D down to the keel. Each level
    # changes beam, underbody length, and the rise of the waterline at the ends.
    p=[(-T,.19,.59,.46),(-2.09,.48,.71,.43),(-1.92,.67,.79,.37),
       (-1.63,.784,.843,.32),(-1.33,.854,.884,.295),(-.92,.899,.926,.26),
       (-.58,.929,.953,.23),(-.285,.948,.971,.18),(-.113,.956,.978,.155),
       (.08,.961,.982,.14),(.36,.974,.989,.13),(.643,.988,.996,.12),
       (.794,.998,.999,.06),(.88,1.,1.,0)]
    for z,w,u,lift in p:
        out=[]
        for x,y,_ in _loop(_lower,0,False):
            t=abs(y)/17.94
            out.append((x*w*(1-(1-w)*t*t*.87),y*u,z+_sheer(y)+lift*t**4))
        levels.append(out)
    _skin(hull,levels,['BootRed']*7+['HullBoot']*2+['HullVerdigris']*4)
    for level,dx,dz,k in [(7,.023,.024,'BootRed'),(9,.028,.019,'HullVerdigris'),
                          (11,.105,.044,'FlakeGreen'),(12,.39,.15,'Belting'),
                          (13,.155,.058,'SeaGreen')]:
        _seam(steel,levels[level],dx,dz,k)
    for z0,z1,isUp,col in [(D0-.05,D0,False,'FlakeGreen'),(D1-.233,D1-.045,True,'SeaGreen'),
                            (ROOF-.112,ROOF+.015,True,'CabinCream')]:
        # Deck is tessellated across the beam. The shear of the bow is carried
        # through the floor, rather than spanning a single non-planar n-gon.
        edges=_loop(_upper if isUp else _lower,0,isUp)
        n=len(edges)//4; v=[];f=[]
        # Avoid collapsed centreline quads at the extreme tips.
        pts=sorted((p for p in edges if p[0]>.0001), key=lambda p:p[1])
        for j,(x,y,z) in enumerate(pts):
            v.extend([(-x,y,z0+z),(x,y,z0+z),(x,y,z1+z),(-x,y,z1+z)])
            if j>0:
                for i in range(4):
                    a=4*j-4+i;b=4*j-4+(i+1)%4
                    f.append((a,b,b+4,a+4))
        f.extend([(0,1,2,3),tuple(range(len(v)-1,len(v)-5,-1))])
        boards.add(v,f,col)
    for z,r,h,k in [(D1-.149,.084,.293,'SeaGreen'),(D1+.005,.067,.036,'FlakeGreen'),
                     (ROOF+.015,.137,.116,'CabinCream'),(ROOF+.082,.097,.024,'BridgeGrey')]:
        _seam(steel,_loop(_upper,z,True),r,h,k)
    _part(hull,root);_part(steel,root);_part(boards,root)

def _floor_planks(root):
    plank=Mesh('FW_04_Caulked_Teak')
    rng=np.random.default_rng(2706)
    for ix in range(54):
        x=-3.975+ix*.15
        # Binary search for the sheer boundary so no plank extends past the hull.
        lo=0.;hi=17.27
        for _ in range(18):
            mid=(lo+hi)*.5
            if _upper(mid)>abs(x)+.094:lo=mid
            else:hi=mid
        edge=lo-.04
        if edge<.2:continue
        y=-edge; cuts=[-edge]
        y+=1.34+float(rng.random())*2.3
        while y<edge-.4:
            cuts.append(y)
            y+=3.11+float(rng.random())*1.5
        cuts.append(edge)
        for y1,y2 in zip(cuts,cuts[1:]):
            ya=y1+.002;yb=y2-.002
            yy=np.linspace(ya,yb,ceil((yb-ya)/.92)+1)
            pts=[(x+.0732,y,D1+_sheer(y)) for y in yy]
            _strip(plank,pts,-.049,0,.1464,str(rng.choice(['OiledWood','SaltOak','DeckPine'],p=(.57,.28,.15))))
    _part(plank,root)

def _ribs(root):
    ribs=Mesh('FW_05_Roof_Frames')
    rail=Mesh('FW_06_Handholds')
    electrics=Mesh('FW_07_Conduit')
    for deck,ceiling,col,width in [(D0,D1-.236,'SeaGreen',_lower),(D1,ROOF-.114,'RibIvory',_upper)]:
        h=ceiling-deck
        for i in range(-10,11):
            y=i*1.51;z=deck+_sheer(y);w=width(y)-.125
            ribs.box((0,y,z+h-.06),(2*w,.065,.12),col)
            ribs.box((0,y,z+h-.123),(2*w,.127,.019),col)
            for side in [-1,1]:
                if i==0:continue
                x=side*w
                ribs.box((x,y,z+h/2),(.078,.081,h),col)
                ribs.box((x-side*.047,y,z+h/2),(.022,.144,h),col)
                ribs.box((x,y,z+.074),(.161,.172,.146),col)
                ribs.prism([(x,z+h-.537),(x,z+h-.067),(x-side*.499,z+h-.067),
                            (x-side*.237,z+h-.154),(x-side*.145,z+h-.238)],y-.025,y+.025,col,axis=1)
                for d in (.024,.297):
                    ribs.tube((x-side*d,y-.034,z+h-.112),(x-side*d,y+.039,z+h-.112),.023,'Gunmetal',8)
                if i%2==0:
                    xx=side*1.925
                    electrics.box((xx,y+.347,z+h-.065),(.171,1.159,.109),'BridgeGrey')
                    for off in (-.042,.042):
                        electrics.tube((xx+off,y-.183,z+h-.135),(xx+off,y+.88,z+h-.135),.019,'DeckLight',8)
                    electrics.path([(xx+.106*side,y+.347,z+h-.04),(xx+.39*side,y+.347,z+h-.04),
                                    (xx+.39*side,y+.55,z+h-.04)],.011,col,6)
        for side in (-1,1):
            for x in (.66,2.315):
                electrics.path([(x*side,y,ceiling-.14+_sheer(y)) for y in np.linspace(-15.28,15.28,33)],.019,col,8)
            for x in (.66,3.036):
                for a,b in [(-13.59,-1.25),(1.25,13.59)]:
                    rail.path([(x*side,y,deck+1.969+_sheer(y)) for y in np.linspace(a,b,17)],.019,'Gunmetal',8)
                for i in range(-9,10,2):
                    y=i*1.51
                    rail.cyl(x*side,y,(ceiling+deck+1.969)/2+_sheer(y),.017,ceiling-deck-1.969,col,7)
                    rail.cyl(x*side,y,deck+1.975+_sheer(y),.032,.064,col,8)
    _part(ribs,root);_part(rail,root);_part(electrics,root)

def _sideangles(s,y,w):
    # Rotation about Z from local +X outboard normal.
    return atan2(-s*(w(y+.002)-w(y-.002))/.004,1) + (pi if s==-1 else 0)

def _upper_cabin(root):
    coaming=Mesh('FW_08_Flared_Upper_Saloon')
    seal=Mesh('FW_09_Window_Gaskets')
    glass=Mesh('FW_10_Glass')
    trims=Mesh('FW_11_Sill_Caps')
    bolts=Mesh('FW_12_Coaming_Hardware')
    rings=[]
    for s in (-1,1):
        for d in (-1,1):
            def along(y1,y2,n=7,dx=0):
                return _path_y([d*j for j in np.linspace(y1,y2,n+1)],_upper,s,D1,dx)
            # Open promenades either side of the boarding gates.
            _strip(coaming,along(1.16,7.77),-.04,.554,.052,'CabinCream',s)
            _strip(coaming,along(1.16,7.77),2.221,2.429,.052,'CabinCream',s)
            for i in range(5):
                y=d*(1.2+i*1.43);x=s*(_upper(y)-.047);z=D1+_sheer(y)
                trims.cyl(x,y,z+1.38,.032,1.676,'CabinCream',10)
                trims.cyl(x,y,z+.569,.064,.063,'RibIvory',10)
            for z,t in [(.565,.029),(.85,.022),(1.06,.03)]:
                trims.path([(x-.049*s,y,h+z) for x,y,h in along(1.135,7.76)],t,'CabinCream',10)
            # Real crescent-shaped return framing the open promenade.
            ys=np.linspace(6.31,7.772,24)
            top=[.544+1.47*(1-sqrt(max(0,1-((u-6.31)/1.469)**2))) for u in ys]
            path=along(6.31,7.772,len(ys)-1,.002)
            _strip(coaming,path,.53,top,.058,'CabinCream',s)
            lip=[(x-.016*s,y,z+t) for (x,y,z),t in zip(path,top)]
            trims.path(lip,.019,'CabinCream',9)
            _strip(coaming,along(7.741,7.971),.535,2.248,.058,'CabinCream',s)
            # Side lights sit in individual rebates. True glass at each opening.
            bounds=[7.905,8.823,9.839,10.867,11.886,12.914,13.939,14.91,15.79,16.51]
            q=along(bounds[0],bounds[-1],36)
            _strip(coaming,q,-.037,1.085,.071,'CabinCream',s)
            _strip(coaming,q,2.109,2.429,.071,'CabinCream',s)
            trims.path([(x-.043*s,y,z+1.065) for x,y,z in q],.022,'Varnish',8)
            for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
                u=a+.073;v=b-.076
                if i==0:u+=.049
                _strip(coaming,along(a,u,2),1.077,2.12,.074,'CabinCream',s)
                _strip(coaming,along(v,b,2),1.077,2.12,.074,'CabinCream',s)
                q=along(u,v,5,-.037)
                _strip(glass,q,1.088,2.109,.009,'Leaded',s)
                for z in (1.093,2.095):
                    _strip(seal,along(u-.012,v+.012,6,-.014),z-.014,z+.014,.06,'TwoTone',s)
                for yy in (u,v):
                    _strip(seal,along(yy-.014,yy+.014,2,-.014),1.103,2.094,.06,'TwoTone',s)
                if i in (3,5,6):
                    _strip(seal,along((u+v)/2-.018,(u+v)/2+.018,2,-.024),1.104,2.093,.03,'Gunmetal',s)
            for index,a in enumerate([1.73,2.674,3.618,4.562,5.506,6.45,8.16,9.112,10.064,11.016,11.968,12.92,13.872,14.82,15.695,16.40]):
                y=a*d;z=D1+.553+_sheer(y)
                rings.append((s*(_upper(y)+.123),y,z,_sideangles(s,y,_upper)))
            # Rounded return with forward panes and curved cap on both ends.
            end=np.linspace(math.asin((16.51-15.65)/1.63),pi*.5,27)
            ys=[d*(15.65+1.63*sin(t)) for t in end]
            path=_path_y(ys,_upper,s,D1)
            for i,(a,b) in enumerate(((0,8),(8,16),(16,26))):
                pa=path[a:b+1]
                _strip(coaming,pa,-.04,1.085,.06,'CabinCream',s)
                _strip(coaming,pa,2.11,2.429,.06,'CabinCream',s)
                _strip(coaming,pa[:2],1.082,2.112,.067,'CabinCream',s)
                _strip(glass,[(x-.023*s,y-.027*d,z) for x,y,z in pa[1:]],1.082,2.112,.011,'Leaded',s)
                for z in (1.096,2.095):
                    trims.path([(x-.047*s,y-.021*d,h+z) for x,y,h in pa],.018,'TwoTone',7)
            y=d*17.251
            trims.box((0,y,D1+_sheer(y)+1.59),(.075,.09,1.058),'CabinCream')
            # Small insulated stand-offs and clusters of vertical hull fasteners.
            for i in range(23):
                y=d*(1.34+i*.641);x=s*_upper(y)
                for z in (.055,.168):
                    bolts.tube((x-.002*s,y,D1+_sheer(y)+z),(x+.01*s,y,D1+_sheer(y)+z),.013,'RibIvory',7)
    _part(coaming,root);_part(trims,root);_part(seal,root);_part(glass,root);_part(bolts,root)
    m=Mesh('FW_Cream_Ring')
    _hoop(m,(0,0,0),.354,.073,'BuoyWhite',32,7,'Bleach',.91)
    # Hanging perimeter line, keeper brackets and little ties.
    p=[]
    for i in range(40):
        t=tau*i/40.;r=.445+.034*sin(2*t+pi*.5)**2
        p.append((.011,r*cos(t),r*sin(t)-.033))
    m.path(p,.0088,'Jute',5,True)
    for i in range(4):
        t=(i+.5)*pi*.5
        m.tube((.015,.414*cos(t),.414*sin(t)),(.015,.453*cos(t),.453*sin(t)-.026),.013,'Bleach',6)
    for d in [-1,1]:
        m.box((-.084,d*.243,-.216),(.033,.035,.343),'BridgeGrey')
        m.box((-.043,d*.243,-.346),(.181,.035,.024),'BridgeGrey')
    _repeat(m.finish(),rings,root)


def _lower_saloon(root):
    glass=Mesh('FW_13_Lower_Glazing')
    gun=Mesh('FW_14_Gunwales')
    details=Mesh('FW_15_Fenders_and_Fairleads')
    rope=Mesh('FW_16_Festoon_and_Slings')
    for s in (-1,1):
        for d in (-1,1):
            def along(a,b,n=9,dx=0):
                return _path_y([d*j for j in np.linspace(a,b,n+1)],_lower,s,D0,dx)
            for a,b,h in [(1.15,5.296,1.002),(5.296,7.471,.646),(7.471,12.592,1.002),(12.592,16.75,.646)]:
                pts=along(a,b,12)
                _strip(gun,pts,-.032,h,.072,'SeaGreen',s)
                gun.path([(x-.023*s,y,z+h) for x,y,z in pts],.038,'SeaGreen',8)
                for x,y,z in pts[1::4]:
                    gun.box((x-.108*s,y,z+h/2),(.113,.053,h),'FlakeGreen')
                    for h1 in (.079,.429):
                        details.tube((x-.007*s,y,z+h1),(x+.019*s,y,z+h1),.017,'SeaGreen',7)
                if h>.85:
                    nn=4 if a<2 else 5
                    for j in range(nn):
                        pa=along(a+(b-a)*j/nn,a+(b-a)*(j+1)/nn,5,-.102)
                        _strip(glass,pa,h+.028,2.162,.009,'Leaded',s)
                        x,y,z=pa[0];gun.cyl(x,y,z+1.644,.044,1.222,'SeaGreen',8)
                    gun.path([(x-.094*s,y,z+2.146) for x,y,z in pts],.048,'SeaGreen',8)
            # Forward fairlead throat and brass edge.
            y=d*12.879;x=s*_lower(y);z=D0+_sheer(y)+.323
            ang=_sideangles(s,y,_lower)
            norm=V((cos(ang),sin(ang),0));p=V((x,y,z))
            details.tube(p-norm*.045,p+norm*.021,.131,'Scupper',20)
            details.ring(p+norm*.021,norm,.137,.022,'Gunmetal',22,7)
            for j in range(10):
                t=tau*j/10
                q=p+V((-norm[1]*.157*cos(t),norm[0]*.157*cos(t),.157*sin(t)))
                details.tube(q-norm*.01,q+norm*.017,.011,'Gunmetal',6)
            for a,b in [(5.296,7.471),(12.592,16.725)]:
                for z0 in [.835,1.039]:
                    rope.path([(x-.068*s,y,z+z0-.112*sin(pi*j/18))
                               for j,(x,y,z) in enumerate(along(a,b,18))],.015,'Jute',7)
                for x,y,z in along(a,b)[0::9]:
                    gun.cyl(x-.065*s,y,z+1.078,.043,2.168,'SeaGreen',9)
            # Upper deck propped from the sides, with working-boat diagonal knees.
            for y0 in (13.59,15.10,16.49):
                y=d*y0;z=D0+_sheer(y);x=s*(_lower(y)-.048)
                x2=s*(_upper(y)-.083)
                gun.tube((x,y,z+.646),(x2,y,z+2.321),.06,'SeaGreen',9)
                gun.tube((x,y,z+.887),(x2-.714*s,y,z+2.331),.041,'SeaGreen',9)
            # Tyre fenders on independent hanging bridles.
            for j,a in enumerate((2.224,4.605)):
                y=d*a;z=D0+_sheer(y)+.275
                x=s*4.165
                _hoop(details,(x,y,z),.345,.109,'Fender',32,10,None,.97)
                for h in [x+.097*s,x-.097*s]:
                    _hoop(details,(h,y,z),.352,.013,'TwoTone',32,5)
                for delta in (-1,1):
                    rope.path([(x+.042*s,y+delta*.18,z+.271),(x+.019*s,y+delta*.238,z+.391),
                               (x-.067*s,y+delta*.289,z+.473),(x-.125*s,y+delta*.453,z+.754),
                               (x-.21*s,y+delta*.463,z+.757),(x-.34*s,y+delta*.46,z+.579)],.023,'Jute',7)
    for d in (-1,1):
        ys=[d*(9.15+8.79*sin(t)) for t in np.linspace(math.asin((16.75-9.15)/8.79),pi/2,21)]
        arc=_path_y(ys,_lower,1,D0)+_path_y(ys[-2::-1],_lower,-1,D0)
        # Extrude transverse end sections along Y to keep the stem thick.
        rotated=[(y,x,z) for x,y,z in arc]
        m=Mesh('temp');_strip(m,rotated,-.034,.646,.071,'SeaGreen',d)
        gun.add([(y,x,z) for x,y,z in m.verts],m.faces,m.tags,m.smooth)
        gun.path([(x,y-.014*d,z+.646) for x,y,z in arc],.038,'SeaGreen',9)
        for i in range(6):
            z=.043+i*.187
            # Small painted draft bars, sunk into the rake of the stem.
            y=17.581+min(z,.847)*.419
            details.box((0,d*y,z+.466),(.153,.044,.032),'CabinCream')
    _part(gun,root);_part(glass,root);_part(details,root);_part(rope,root)

def _machinery(root):
    iron=Mesh('FW_17_Capstans')
    cord=Mesh('FW_18_Eye_Splices')
    casing=Mesh('FW_19_Engine_Room')
    for d in (-1,1):
        deck=D0+_sheer(d*16.342)
        for s in (-1,1):
            x=s*1.036;y=d*16.285
            iron.box((x,y,deck+.052),(.891,.716,.088),'Gunmetal')
            for u in (-1,1):
                for v in (-1,1):
                    iron.cyl(x+.364*u,y+.294*v,deck+.107,.032,.04,'Steel',6)
            # Waisted warping drum with steel cap.
            for h,r,r2,l,k in [(.114,.279,.269,.064,'TwoTone'),(.167,.243,.187,.169,'Gunmetal'),
                                (.336,.187,.184,.197,'Gunmetal'),(.533,.184,.236,.156,'Gunmetal'),
                                (.689,.251,.257,.037,'TwoTone'),(.726,.131,.09,.039,'Steel')]:
                iron.cyl(x,y,deck+h+l/2,r,l,k,24,r2)
            cord.path([(x+(.205+.012*cos(a))*cos(a),y+(.205+.012*cos(a))*sin(a),deck+.297+.008*a) for a in np.linspace(0,pi*7.15,78)],.027,'Jute',7)
            for i in range(2):
                x2=s*(1.658+i*.417);y2=d*15.48
                for z,r,l in [(.132,.172,.184),(.319,.103,.339),(.518,.127,.068)]:
                    iron.cyl(x2,y2,deck+z,r,l,'TwoTone',14)
            x2=s*1.872
            iron.box((x2,d*15.48,deck+.027),(.936,.464,.076),'TwoTone')
            p=[(x2+(.461-.017*t/tau)*cos(t),d*14.785+.243*sin(t),deck+.011+.0021*t) for t in np.linspace(0,tau*4.7,98)]
            cord.path(p,.032,'Jute',7)
            cord.path([p[-1],(s*2.188,d*14.222,deck+.066),(s*2.782,d*13.49,deck+.14),
                       (s*3.42,d*12.87,deck+.281),(s*3.648,d*12.86,deck+.228)],.032,'Jute',7)
        # Centre guide roller, cleat and open rails.
        iron.box((0,d*16.974,deck+.248),(.694,.51,.48),'SeaGreen')
        for s in (-1,1):
            iron.cyl(s*.223,d*16.974,deck+.664,.077,.357,'Gunmetal',13)
            iron.cyl(s*.223,d*16.974,deck+.84,.092,.066,'TwoTone',13)
        iron.tube((-.214,d*16.974,deck+.545),(.214,d*16.974,deck+.545),.074,'Gunmetal',13)
    for z,h,w,length in [(D0+1.116,2.213,1.968,4.096),(D1+1.204,2.351,1.29,2.303)]:
        casing.box((0,0,z),(w,length,h),'RibIvory')
        for s in (-1,1):
            casing.box((s*(w*.5+.015),0,z+.191),(.03,length*.724,.654),'Vent')
            for j in range(10):
                casing.box((s*(w*.5+.041),0,z-.108+j*.066),(.052,length*.741,.032),'BridgeGrey',(0,s*.191,0))
            casing.cyl(s*(w*.5+.051),length*.426,z,.029,h,'Gunmetal',9)
            for j in range(7):
                casing.cyl(s*(w*.5+.051),length*.426,z-h*.41+j*.277,.042,.036,'RibIvory',9)
    _part(iron,root);_part(cord,root);_part(casing,root)


def _seat_sets(root,details=True):
    # Reversible railway-style benches. Slatted hardwood floats above two cast
    # side frames. The back hinge has two plausible stops for the two directions.
    seat=Mesh('FW_Reversible_Bench')
    for i in range(6):
        y=-.224+i*.089;z=.423+1.07*y*y*.34
        angle=atan2(.72*y,1)
        seat.box((0,y,z),(1.813,.081,.038),'Varnish',(angle,0,0))
    for j in range(4):
        seat.box((0,-.202-.019*j,.568+j*.109),(1.814,.038,.098),'Varnish',(.176,0,0))
    for s in (-1,1):
        x=s*.794
        for d in (-1,1):
            seat.box((x,d*.179,.026),(.17,.176,.039),'SeaGreen')
            seat.tube((x,d*.179,.026),(x,d*.058,.301),.036,'SeaGreen',9)
            seat.tube((x,d*.201,.384),(x,d*.058,.306),.036,'SeaGreen',9)
        seat.tube((x,-.253,.391),(x,.254,.391),.033,'SeaGreen',9)
        seat.tube((x,.033,.269),(x,.033,.48),.039,'SeaGreen',9)
        seat.tube((x,.032,.366),(x,-.234,.48),.027,'SeaGreen',9)
        seat.tube((x,-.235,.434),(x,-.306,.929),.028,'SeaGreen',9)
        seat.tube((x-.054,.03,.392),(x+.054,.03,.392),.041,'Brass',10)
        if details:
            for j in range(4):
                h=.568+j*.109;y=-.202-.019*j
                seat.tube((x,y+.015,h),(x,y+.027,h),.011,'Silver',7)
            for i in range(6):
                y=-.224+i*.089;z=.425+.364*y*y
                seat.cyl(x,y,z+.019,.011,.005,'Silver',7)
    seat.tube((-.791,.063,.278),(.791,.063,.278),.021,'SeaGreen',8)
    seat.tube((-.818,-.314,.91),(.818,-.314,.91),.014,'Brass',8)
    places=[]
    for d in (-1,1):
        for s in (-1,1):
            for deck,ys in [(D1,(1.91,2.82,3.73,4.64,5.55,6.46,7.37,8.28,9.19,10.10,11.01,11.92,12.83,13.74)),
                            (D0,(2.48,3.39,4.3,7.91,8.82,9.73,10.64,11.55))]:
                for j,a in enumerate(ys):
                    if j==0:continue
                    y=d*a;x=s*(2.398 if deck==D1 else 2.243)
                    places.append((x,y,deck+_sheer(y),0 if d==1 else pi))
    so=seat.finish(.004 if details else 0)
    # Keep the bevel editable for film, removable for the interactive export.
    for n,seated in enumerate(_repeat(so,places,root)):
        seated['use']='bench';seated['bench_id']=n+1
        seated['seat_xyz_local_m']=[-.46,0.,.434,.46,0.,.434]
        seated['view_direction_local']='+Y'

def _emergency(root):
    ring=Mesh('FW_Poppy_Ring')
    _hoop(ring,(0,0,0),.339,.077,'MarineOrange',48,12,'BuoyWhite')
    loop=[]
    for j in range(64):
        t=tau*j/64.;r=.412+.062*cos(2*t)**2
        loop.append((.01,r*cos(t),r*sin(t)-.007))
    ring.path(loop,.0113,'Jute',7,True)
    for i in range(4):
        t=(i+.5)*pi*.5
        ring.tube((.011,.405*cos(t),.405*sin(t)),(.011,.45*cos(t),.45*sin(t)),.016,'Jute',8)
    for s in (-1,1):
        ring.box((-.098,.216*s,-.16),(.033,.039,.429),'Silver')
        ring.path([(-.088,.216*s,-.33),(-.046,.216*s,-.36),(.073,.216*s,-.36),(.097,.216*s,-.349),
                   (.099,.216*s,-.313)],.016,'Silver',8)
    places=[]
    for d in (-1,1):
        for s in (-1,1):
            for deck,a in [(D1,6.393),(D1,1.617),(D0,7.843)]:
                y=a*d;w=_upper(y) if deck==D1 else _lower(y)
                places.append((s*(w-.248),y,deck+_sheer(y)+.666, pi if s>0 else 0.))
    for obj in _repeat(ring.finish(),places,root):obj['use']='lifebuoy'

def _pilothouses(root):
    body=Mesh('FW_20_Wheelhouses')
    glass=Mesh('FW_21_Pilot_Windows')
    brass=Mesh('FW_22_Telegraph_Wheel')
    for d in (-1,1):
        y=d*15.18;z=D1+_sheer(y);c=d*16.653
        for s in (-1,1):
            body.box((s*1.798,y,z+1.126),(.089,1.865,2.242),'RibIvory')
            for j in range(3):
                body.box((s*1.845,y-.536+j*.491,z+1.415),(.037,.433,.622),'TwoTone')
                body.box((s*1.87,y-.536+j*.491,z+1.415),(.019,.375,.559),'Leaded')
            body.box((s*1.062,d*14.284,z+1.113),(1.36,.096,2.225),'RibIvory')
            body.box((s*1.002,d*14.229,z+1.504),(1.053,.078,.648),'Gunmetal')
            body.box((s*1.002,d*14.18,z+1.504),(.958,.027,.564),'Vent')
        body.box((0,d*14.272,z+1.119),(.766,.097,2.236),'SeaGreen')
        body.box((0,d*14.219,z+1.589),(.514,.066,.586),'Leaded')
        brass.tube((.251,d*14.178,z+.989),(.251,d*14.178,z+1.21),.022,'Brass',9)
        body.box((0,d*16.018,z+.481),(3.531,.659,.986),'Varnish')
        body.box((0,d*16.015,z+.978),(3.59,.729,.083),'RibIvory')
        for i in (-1,0,1):
            brass.cyl(i*.566,d*15.939,z+1.072,.156,.118,'Gunmetal',16)
            brass.cyl(i*.566,d*15.939,z+1.137,.137,.019,'Leaded',16)
        brass.tube((0,d*15.51,z+.897),(0,d*15.845,z+.897),.08,'Brass',18)
        brass.ring((0,d*15.548,z+.897),(0,1,0),.347,.028,'Varnish',32,8)
        for i in range(8):
            t=i*pi/4.
            brass.tube((0,d*15.548,z+.897),(.431*sin(t),d*15.548,z+.897+.431*cos(t)),.017,'Brass',8)
        body.cyl(.849,d*15.158,z+.387,.069,.802,'Gunmetal',9)
        body.cyl(.849,d*15.158,z+.821,.214,.066,'TwoTone',16)
    _part(body,root);_part(brass,root)

def _rooftop(root):
    m=Mesh('FW_23_Breathing_Stack')
    rig=Mesh('FW_24_Signals_and_Stays')
    casing=Mesh('FW_25_Boat_Deck')
    for z,h,r,k in [(0,.378,1.023,'RibIvory'),(.343,.067,1.048,'Gunmetal'),(.408,.759,1.008,'CabinCream'),
                     (1.138,.055,1.044,'Gunmetal'),(1.188,.317,1.025,'StackSoot'),(1.48,.054,1.052,'StackSoot')]:
        m.cyl(0,0,ROOF+z+.5*h,r,h,k,48)
    for s in (-1,1):
        # The original two-tone compass lozenge is an identity for Tideway.
        x=s*1.008
        for o,w,h,name in [(0,.274,.271,'SeaGreen'),(.015,.175,.169,'Nameplate'),(.033,.12,.112,'SeaGreen')]:
            m.prism([(-w,ROOF+.776),(0,ROOF+.776+h),(w,ROOF+.776),(0,ROOF+.776-h)],x+o*s,x+(o+.015)*s,name,axis=0)
        m.cyl(s*.37,0,ROOF+1.56,.213,.116,'Gunmetal',19)
        m.cyl(s*.37,0,ROOF+1.621,.177,.008,'StackSoot',19)
    for d in (-1,1):
        y=d*13.07;z=ROOF+_sheer(y)
        rig.cyl(0,y,z+2.903,.097,5.826,'CabinCream',14,.036)
        for h,r in [(.129,.191),(.489,.118),(2.764,.076),(4.308,.076),(5.853,.048)]:
            rig.cyl(0,y,z+h,r,.112,'Gunmetal',11)
        rig.tube((-.97,y,z+4.343),(.97,y,z+4.343),.036,'CabinCream',9)
        rig.cyl(0,y,z+5.951,.047,.124,'DeckLight',10)
        for s in (-1,1):
            rig.tube((s*.974,y,z+4.343),(0,y,z+3.743),.021,'CabinCream',8)
            rig.tube((s*1.255,d*12.113,z+.027),(0,y,z+4.398),.033,'CabinCream',8)
            rig.tube((s*.973,y,z+4.33),(s*2.517,d*15.543,z+.291),.009,'Gunmetal',5)
            k='PortLens' if s<0 else 'StarboardLens'
            rig.cyl(s*.947,y,z+4.417,.064,.133,k,10)
            rig.cyl(s*.947,y,z+4.493,.074,.027,'TwoTone',10)
            # Roof vents and drainage hatch.
            yc=d*11.96
            casing.box((s*2.302,yc,ROOF+_sheer(yc)+.256),(.626,.574,.48),'StackSoot')
            casing.box((s*2.302,yc,ROOF+_sheer(yc)+.53),(.702,.632,.091),'Gunmetal')
            for j in range(5):
                casing.box((s*2.617,yc,ROOF+_sheer(yc)+.104+j*.063),(.039,.521,.026),'BridgeGrey')
        casing.box((0,d*6.264,ROOF+.153),(1.343,.879,.217),'RibIvory')
        casing.box((0,d*6.264,ROOF+.279),(1.417,.941,.073),'BridgeGrey')
        for j in range(6):
            casing.box((0,d*6.264-.351+j*.139,ROOF+.326),(1.123,.039,.027),'RibIvory')
    def stay(y):return ROOF+2.038+2.497*(y/13.07)**2
    rig.path([(0,y,stay(y)) for y in np.linspace(-13.07,13.07,59)],.009,'TwoTone',6)
    for y in np.linspace(-12.68,12.68,43):
        rig.cyl(0,y,stay(y)-.041,.019,.078,'TwoTone',7)
        rig.ell((0,y,stay(y)-.096),(.025,.025,.039),'Bleach',7,5)
    _part(m,root);_part(rig,root);_part(casing,root)
    can=Mesh('FW_Raft_Cassettes')
    for x in (-.24,.24):
        for y in (-1.12,1.12):
            can.box((x,y,.193),(.086,.164,.344),'BridgeGrey')
    for y in (-1.124,0,1.124):
        can.box((0,y,.189),(.826,.079,.086),'Gunmetal')
    for j in range(5):
        x=(j-2)*.143
        can.tube((x,-1.372,.309),(x,1.372,.309),.071,'BuoyWhite',9)
        can.tube((x,-1.372,.455),(x,1.372,.455),.071,'CabinCream',9)
        can.tube((x,-.298,.309),(x,.298,.309),.075,'Poppy',9)
        can.tube((x,-.298,.455),(x,.298,.455),.075,'Poppy',9)
    for y in (-1.087,.983):
        can.path([(-.368,y,.182),(-.368,y,.504),(-.302,y,.542),(.302,y,.542),(.368,y,.504),(.368,y,.182)],.019,'Jute',6)
    _repeat(can.finish(),[(s*2.626,d*y,ROOF+_sheer(y)+.048,0.) for s in (-1,1) for d in (-1,1) for y in (2.25,6.766,10.032)],root)


def _markings(root):
    # Individually oriented raised letters follow the compound curvature.
    face=cjk()
    for s in (-1,1):
        for d in (-1,1):
            centre=14.978*d
            word='潮 TIDEWAY 聲' if face else 'TIDEWAY'
            for j,ch in enumerate(word):
                if ch==' ':continue
                y=centre+(j-(len(word)-1)*.5)*.259*s
                a=_sideangles(s,y,_lower)
                ob=text3('FW_Hull_Name',ch,(s*(_lower(y)+.018),y,D0+_sheer(y)+.336),
                         .329 if ch.isascii() else .379,'Nameplate',(pi/2,0,a+pi/2),
                         None if ch.isascii() else face,.006)
                ob.parent=root
    for d in (-1,1):
        o=text3('FW_Port','HONG KONG',(0,d*17.969,D0+_sheer(17.94)+.321),.208,'Nameplate',(pi/2,0,pi if d>0 else 0),depth=.007)
        o.parent=root

def _surfaces(size=512):
    """Self-authored, periodic, directional surface maps. No photo projection."""
    try:
        from PIL import Image
    except ImportError:
        print('Ferry material swatches only. Pillow is optional.');return
    rng=np.random.default_rng(270621)
    folder=OUT/'textures'
    folder.mkdir(parents=True,exist_ok=True)
    # Deterministic smooth tileable fields, interpolated on a periodic lattice.
    def tiles(nx,ny):
        data=rng.standard_normal((ny,nx)).astype(np.float32)
        def c(n):
            q=np.arange(size,dtype=np.float32)*n/size
            x=q.astype(np.int32);t=q-x;t=t*t*(3.-2.*t)
            return x,(x+1)%n,t
        a,b,t=c(nx);x,y,w=c(ny)
        row=data[:,a]*(1-t)+data[:,b]*t
        return row[x,:]*(1-w[:,None])+row[y,:]*w[:,None]
    def put(name,t,rough):
        m=material(name);tree=m.node_tree
        if tree.nodes.get('Tideway grain'):return
        path=folder/('TW_'+name+'_BC.png')
        base=np.array(list(bytes.fromhex(pal[name][0])),dtype=np.float32)
        pixels=np.clip(t[:,:,None]*base,0,255).astype(np.uint8)
        Image.fromarray(pixels).save(str(path),optimize=False)
        tex=tree.nodes.new('ShaderNodeTexImage');tex.name='Tideway grain'
        tex.image=bpy.data.images.load(str(path.resolve()),check_existing=True)
        tex.location=(-485.,295.)
        p=tree.nodes.get('Principled BSDF')
        tree.links.new(tex.outputs['Color'],p.inputs['Base Color'])
        p.inputs['Roughness'].default_value=rough
    grain=tiles(30,2)*.054+tiles(108,4)*.064+tiles(244,9)*.058+tiles(479,58)*.022
    pores=tiles(510,480)*.012
    for key,r in [('OiledWood',.47),('SaltOak',.54),('DeckPine',.46)]:
        put(key,1+grain+pores+tiles(12,3)*.023,r)
    put('Varnish',1.+grain.T*1.226+pores,.287)
    orange_peel=1.+tiles(465,437)*.015+tiles(81,83)*.01+tiles(8,5)*.013
    for key,r in [('SeaGreen',.33),('CabinCream',.368),('HullVerdigris',.35),('FlakeGreen',.45)]:
        put(key,orange_peel+tiles(194,9)*.008,r)

def build_ferry(location=(0.,0.,0.), heading=0., details=True, textures=True, labels=True):
    """Build only the reusable, editable ferry. Positive heading is CCW in radians.
    This never resets the scene. All parts are direct children of the returned Empty.
    Texture swatches are optional. Source procedural grain files go in Dist/Textures/.
    """
    _colours()
    root=empty('Tideway_Ferry')
    root['forward']='+Y';root['vertical']='Z';root['metres_at_waterline']=0.
    root['nominal_length_m']=L;root['nominal_beam_m']=B
    root['design']='Original Tideway double-ended harbour shuttle'
    _shell(root);_floor_planks(root);_ribs(root);_upper_cabin(root);boarding_doors(root)
    _lower_saloon(root);_machinery(root);_seat_sets(root,details);_emergency(root)
    _pilothouses(root);_rooftop(root)
    if labels:_markings(root)
    if textures:_surfaces()
    root.location=location;root.rotation_euler.z=heading
    bpy.context.view_layer.update()
    return root

def _clock(owner,attr,expr,index=None):
    fc=owner.driver_add(attr) if index is None else owner.driver_add(attr,index)
    fc.driver.type='SCRIPTED'
    fc.driver.expression=expr
    return fc

def _grid_axis(near,far,density):
    # Dense wave geometry around the waterline, tapering progressively to the
    # horizon. Both sides of the vessel use identical positions.
    near_samples=np.linspace(0,near,int(density)+1)
    mid_samples=near+np.geomspace(near/density,132.-near,54)
    horizon=np.geomspace(135.,far,40)
    q=np.r_[near_samples,mid_samples,horizon]
    return np.r_[-q[:0:-1],q].astype(np.float32)

def _wavefield(x,y,speed):
    """Continuous bow pressure ridge, trailing shoulders and churn.
    The Kelvin angle of the visual far wake is approximately 19.47 degrees.
    """
    ay=np.abs(y);ax=np.abs(x)
    shore=3.881*np.sqrt(np.maximum(0.,1.-(np.maximum(0.,ay-8.84)/8.86)**2))
    q=ax-shore
    flow=min(1.24,max(0.,speed/5.7))
    # Signed distance near the bow uses the rounded stem and stays continuous
    # beyond the hull, so the whitecap does not continue ahead as a vertical seam.
    nose=np.sqrt((x/3.86)**2+((y-8.84)/8.86)**2)
    dist=np.where(y>=8.84,(nose-1.)*4.022,q)
    bow=np.exp(-((dist-.36)/.78)**2-((y-15.12)/4.82)**2)
    trail=np.maximum(0.,-y-17.3)
    edge=(ax-1.58-trail*.354)
    after=np.clip((-y-14.93)/3.2,0.,1.)*np.exp(-trail/43.)
    shoulder=np.exp(-(edge/(1.03+trail*.04))**2)*after
    prop=np.exp(-(x/(1.34+trail*.203))**2)*after
    contact=np.exp(-((dist-.13)/.67)**2)*np.exp(-((y-3.)/14.8)**6)
    # Diverging wave packet from the shoulders of the leading end.
    outer=ax-3.57-.353*(11.32-y)
    fan=np.exp(-(outer/3.85)**2)*np.clip((11.35-y)/6.,0.,1.)*np.exp(-np.abs(y-9.)/28.)
    pressure=(.241*bow+.059*contact+.121*shoulder+.064*prop
              +.087*fan*np.cos(outer*2.97)+.081*after*np.cos(edge*3.5)*np.exp(-(edge/3.2)**2))*flow**1.7
    foam=np.clip(.983*bow+.602*contact+.856*shoulder+prop*.991+np.maximum(0,np.cos(outer*3.04))*.394*fan,0,1)*flow
    return pressure.astype(np.float32),foam.astype(np.float32)


def _marine_shader(seconds,speed,animate):
    mat=bpy.data.materials.new('M_TidewayHarbour')
    mat.use_nodes=True
    mat.diffuse_color=(*rgb('245b66'),1.)
    tree=mat.node_tree;nodes=tree.nodes
    bs=nodes.get('Principled BSDF');bs.location=(920,240)
    nodes.get('Material Output').location=(1230,240)
    bs.inputs['IOR'].default_value=1.337
    bs.inputs['Metallic'].default_value=.118
    def new(kind,label,x,y):
        n=nodes.new('ShaderNode'+kind);n.label=label;n.location=(x,y);return n
    def bind(v,slot):
        if hasattr(v,'is_output'):tree.links.new(v,slot)
        else:slot.default_value=v
    def op(kind,a,b,label,x,y):
        n=new('Math',label,x,y);n.operation=kind
        bind(a,n.inputs[0]);bind(b,n.inputs[1]);return n.outputs[0]
    def blend(a,b,f,label,x,y):
        n=new('MixRGB',label,x,y)
        bind(f,n.inputs[0]);bind(a,n.inputs[1]);bind(b,n.inputs[2]);return n.outputs[0]
    def ramp(v,lo,hi,c0,c1,label,x,y):
        n=new('ValToRGB',label,x,y);bind(v,n.inputs['Fac'])
        r=n.color_ramp;r.interpolation='EASE'
        r.elements[0].position=lo;r.elements[0].color=c0
        r.elements[1].position=hi;r.elements[1].color=c1
        return n.outputs['Color']
    uv=new('TexCoord','Water coordinates',-2060,320)
    move=new('VectorMath','Advection in vessel space',-1810,310);move.operation='ADD'
    bind(uv.outputs['Object'],move.inputs[0])
    if animate:
        _clock(move.inputs[1],'default_value',f'({seconds})*0.113',0)
        _clock(move.inputs[1],'default_value',f'({seconds})*{speed+.111:.7f}',1)
    def direction(angle,stretch,x,y,label):
        n=new('Mapping',label,x,y)
        n.vector_type='POINT'
        n.inputs['Scale'].default_value=(*stretch,1.)
        n.inputs['Rotation'].default_value=(0.,0.,angle)
        # Rotate before anisotropic scaling to resolve crossing directions.
        q=new('VectorRotate',label+' direction',x-217,y-110)
        q.rotation_type='Z_AXIS'
        q.inputs['Angle'].default_value=angle
        bind(move.outputs['Vector'],q.inputs['Vector'])
        bind(q.outputs['Vector'],n.inputs['Vector'])
        return n.outputs['Vector']
    broad=direction(.33,(.37,1.49),-1416,15,'Channel wind')
    capillary=direction(-1.11,(.49,1.71),-1364,-502,'Reflected ripples')
    def noise(scale,depth,w,x,y,name,vector=None):
        n=new('TexNoise',name,x,y);n.noise_dimensions='4D'
        bind(move.outputs['Vector'] if vector is None else vector,n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=depth
        n.inputs['Roughness'].default_value=.589
        if animate:_clock(n.inputs['W'],'default_value',f'({seconds})*{w:.7f}')
        return n.outputs['Fac']
    sw=noise(.139,2.,.064,-1530,550,'Surface currents')
    wind=noise(1.74,2.45,.19,-1139,-126,'Wind stipple',broad)
    froth=noise(8.57,1.46,.45,-1095,-570,'Breaking bubbles',capillary)
    attr=new('Attribute','Hydrodynamic field',-1520,840);attr.attribute_name='FW_Foam'
    foamFlow=op('MULTIPLY',attr.outputs['Fac'],1.08,'Wake density',-1150,920)
    micro=op('MULTIPLY',froth,.44,'Break up edges',-1140,28)
    cell=op('ADD',micro,wind,'Foam cells',-920,92)
    breakup=op('SUBTRACT',cell,.757,'Threshold',-720,256)
    coalesced=op('ADD',foamFlow,breakup,'Foam coverage',-510,682)
    foam=ramp(coalesced,.286,.95,(0.,0.,0.,1.),(1.,1.,1.,1.),'Aeration',-272,770)
    deep=ramp(sw,.189,.776,(*rgb('134252'),1.),(*rgb('2d6d74'),1.),'Harbour water',-632,8)
    top=ramp(froth,.118,.746,(*rgb('83bcc0'),1.),(*rgb('e6f3ee'),1.),'Whitecap colour',-276,310)
    shallows=new('Attribute','Reflected light at piles',-866,-246)
    shallows.attribute_name='FW_Shallow'
    shoal=blend(deep,(*rgb('346c63'),1.),shallows.outputs['Fac'],'Shallow water',-338,26)
    fresnel=new('Fresnel','Water grazing angle',-508,-604)
    fresnel.inputs['IOR'].default_value=1.337
    grazing=op('MULTIPLY',fresnel.outputs['Fac'],.23,'Grazing tint',-220,-644)
    body=blend(shoal,(*rgb('77a0ac'),1.),grazing,'Sky return',62,221)
    tint=blend(body,top,foam,'Waterline',136,517)
    rough=blend((.138,.138,.138,1.),(.432,.432,.432,1.),foam,'Froth roughness',198,201)
    edge=new('Attribute','Boundary fade',-281,1024);edge.attribute_name='FW_Envelope'
    sea=blend((*rgb('245b66'),1.),tint,edge.outputs['Fac'],'Meet distant water',532,561)
    r0=blend((.17,.17,.17,1.),rough,edge.outputs['Fac'],'Meet distant gloss',541,392)
    bind(sea,bs.inputs['Base Color']);bind(r0,bs.inputs['Roughness'])
    wm=op('MULTIPLY',wind,.86,'Wind height',-260,-89)
    fm=op('MULTIPLY',froth,.144,'Fine stipple',-260,-390)
    swell=new('Bump','Broad wind streaks',36,-370)
    swell.inputs['Distance'].default_value=.105
    bind(op('MULTIPLY',edge.outputs['Fac'],.37,'Broad wave fade',-190,-402),swell.inputs['Strength'])
    bind(wm,swell.inputs['Height'])
    ripple=new('Bump','Short fetch waves',393,-106)
    bind(swell.outputs['Normal'],ripple.inputs['Normal'])
    bind(op('MULTIPLY',edge.outputs['Fac'],.415,'Short wave fade',100,-522),ripple.inputs['Strength'])
    ripple.inputs['Distance'].default_value=.068
    bind(fm,ripple.inputs['Height']);bind(ripple.outputs['Normal'],bs.inputs['Normal'])
    return mat


from marine_core import (drive,action,socket,plate_text,SWAY,HEAVE,PITCH,ROLL,MOOR_X,MOOR_Y,WATER_Z)

def boarding_doors(root):
    """Four independent six-leaf concertina doors with jamb-space hinges."""
    for level,deck,colour,width in [(1,D0,'SeaGreen',_lower),(2,D1,'CabinCream',_upper)]:
        for side in (-1,1):
            mark='PORT' if side<0 else 'STBD'
            title='FW_D%d_%s'%(level,mark)
            frame=Mesh(title+'_Threshold')
            x=side*width(0)
            pivot_x=x-.137*side
            door=empty(title+'_Boarding',(pivot_x,0,deck));door.parent=root
            action(door,'opening',1. if side<0 else 0.,'boarding_door')
            door['opening_m']=1.851
            door['leaf_count']=6
            for sign in (-1,1):
                frame.box((x-.053*side,sign*1.148,deck+1.079),(.145,.086,2.185),colour)
                frame.cyl(x+.035*side,sign*1.116,deck+1.037,.025,.377,'Gunmetal',9)
                for h in (.901,1.171):
                    frame.tube((x-.085*side,sign*1.116,deck+h),(x+.035*side,sign*1.116,deck+h),.024,'Steel',9)
                parent=door
                for i in range(3):
                    label=title+('_Bow_' if sign>0 else '_Aft_')+str(i+1)
                    leaf=Mesh(label)
                    off=-sign*.182
                    for z,h in [(.44,.77),(1.946,.315)]:
                        leaf.box((0,off,z),(.049,.353,h),colour)
                    for y in (-sign*.018,-sign*.346):
                        leaf.box((0,y,1.08),(.055,.033,2.053),colour)
                        leaf.box((.027*side,y,1.28),(.011,.015,1.003),'Gunmetal')
                    leaf.box((0,off,1.322),(.013,.298,.913),'Leaded')
                    for z in [.837,1.781]:leaf.box((0,off,z),(.061,.337,.043),'RibIvory')
                    for z in [.216,1.002,1.923]:
                        leaf.cyl(0,0,z,.022,.136,'Steel',10)
                        leaf.cyl(0,0,z+.078,.014,.022,'Brass',10)
                    if i==2:
                        for ss in (-1,1):
                            for h in (.917,1.17):
                                leaf.tube((0,-sign*.306,h),(.093*ss,-sign*.306,h),.013,'Steel',9)
                            leaf.cyl(.093*ss,-sign*.306,1.04,.0145,.268,'Steel',10)
                    section=leaf.finish(.0025,parent=parent)
                    section.location=(0,sign*1.101 if i==0 else -sign*.364,0)
                    q=-side*sign*radians(81.)*[1.,-2.,2.][i]
                    section['axis']='local Z';section['swing_deg']=math.degrees(q)
                    drive(section,'rotation_euler',2,f'{q:.9f}*amount',door,'opening')
                    parent=section
            for h in (2.135,2.197):
                frame.box((x-.074*side,0,deck+h),(.18,2.422,.046),'Gunmetal')
            frame.box((x-.035*side,0,deck+2.244),(.212,2.377,.083),colour)
            frame.box((x-.103*side,0,deck+.022),(.401,2.231,.041),'Gunmetal')
            for j in range(8):
                frame.box((x-.25*side+j*.039,0,deck+.046),(.011,2.161,.007),'StepBand' if j in (0,7) else 'Silver')
            _part(frame,root,.003)
            socket(title+'_Step',(-side*.711,0,.011),door,'board')

def ferry_detail(root):
    """Passenger fittings whose scale is legible inside the saloons."""
    hand=Mesh('FW_24_Promenade_Rails')
    equipment=Mesh('FW_25_Route_And_Ceiling')
    stair=Mesh('FW_26_Cabin_Panels')
    for deck,level in [(D0,1),(D1,2)]:
        for a in (-1,1):
            for y in ((-4.68,-8.07,4.68,8.07) if level==1 else (-3.64,-8.05,3.64,8.05)):
                x=a*1.222
                z=deck+_sheer(y)
                hand.cyl(x,y,z+1.098,.022,2.17,'Gunmetal',12)
                for j in (.03,.972,2.124):hand.cyl(x,y,z+j,.046,.045,'RibIvory',12)
            h=1.11 if level==2 else 1.08
            x=a*(.693 if level==2 else 1.035)
            y=.31 if level==2 else .766
            stair.box((x,y,deck+h),(.067,.428,.539),'JadeSteel')
            stair.box((x+a*.035,y,deck+h),(.019,.374,.481),'Enamel')
            for j in range(5):
                stair.box((x+a*.049,y,deck+h-.127+j*.048),(.007,.301 if j%2 else .267,.01),'Shadow')
            # Printed legend sits on a physical narrow backing rather than a
            # large card projected into the windows.
            y1=a*(1.171 if level==2 else 2.077)
            equipment.box((0,y1,deck+1.69),(1.217,.049,.329),'PortGreen')
            rot=(pi/2,0,pi if a>0 else 0.)
            plate_text('FW_Route_HK','中環　—　尖沙咀',(0,y1+.027*a,deck+1.755),1.068,.118,
                       'Enamel',rot,root,.001)
            plate_text('FW_Route_EN','CENTRAL     TSIM SHA TSUI',(0,y1+.027*a,deck+1.622),1.101,.07,
                       'Enamel',rot,root,.001)
            equipment.box((a*.512,y1+a*.038,deck+1.808),(.06,.045,.01),'DeckLight')
            for side in (-1,1):
                x=side*1.495
                for j in range(4):
                    yy=a*(2.694+j*3.019);zz=deck+_sheer(yy)
                    equipment.tube((x,yy,zz+2.049),(x,yy,zz+2.141),.069,'RibIvory',14)
                    equipment.cyl(x,yy,zz+2.036,.047,.025,'DeckLight',14)
        # Clear central promenade and four walkable transfer points.
        for x in (-2.751,2.751):
            socket('FW_D%d_Cross'%level,(x,0,deck+.02),root,'walk')
        for s in (-1,1):
            y=s*(2.684 if level==1 else 2.07)
            socket('FW_D%d_Aisle'%level,(0,y,deck+_sheer(y)),root,'walk')
            socket('FW_D%d_End'%level,(0,12.91*s,deck+_sheer(12.91)),root,'walk')
    hand.finish(parent=root);equipment.finish(.002,parent=root);stair.finish(.002,parent=root)

def alongside():
    launch=build_ferry()
    ferry_detail(launch)
    launch.location=(MOOR_X,MOOR_Y,WATER_Z)
    launch['berth']='P7 east, port doors'
    launch['movement']='Rest at dock, shared analytic tide with the two articulated brows'
    drive(launch,'location',0,f'{MOOR_X}+{SWAY}')
    drive(launch,'location',2,f'{WATER_Z}+{HEAVE}')
    drive(launch,'rotation_euler',0,PITCH)
    drive(launch,'rotation_euler',1,ROLL)
    return launch

