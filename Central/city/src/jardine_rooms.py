"""Jardine House. Through gallery, occupied lift car and fitted midrise suite.

Anchors: existing registered building 3444516024T20050430 and its 38-porthole
module grid, OSM footway 665110070 and steps 665110072. The split access
portals enter off the public first-floor walkway, not the vehicle road.
References only, no embedded documents or proprietary plans:
https://www.bd.gov.hk/doc/tc/resources/codes-and-references/public-open-space/HK/HKW33-map.pdf
https://www.mplus.org.hk/en/collection/objects/medium-rise-typical-floor-plan-connaught-centre-now-jardine-house-19711973-connaught-place-central-hong-kong-ca71-6-1-1-20-1/
https://property.jll.com.hk/en/office-lease/hong-kong/central/jardine-house-hkg-p-0008bu

The M+ catalogue identifies a medium-rise drawing, not a verified tenant
plan. Lobby, gate locations, car, mechanical bays and fit-out are original.
The 24/F label is attached to the existing model's 23rd row of apertures.
No measured roof volume, tower outline or external porthole count is changed.
"""
from math import pi,tau,hypot,sin,cos
import numpy as np
from meshkit import mxy,angle,table

ORIGIN=mxy(184.,-152.32,0.)
ROT=angle-.0048
C,S=cos(ROT),sin(ROT)
L=9.88
PITCH=(179.26-14.1)/46
Z=14.10+22*PITCH+.29
CENTER=14.10+22.5*PITCH
GLAZE=CENTER-Z
PORTS=(-6.76,5.90)
HALL='37A 怡和大廈 / Lobby'
WORK='37B 怡和大廈 / Mid-rise'
CAR='37C 怡和大廈 / Lift'

def pt(x,y,z=0.):
    return (ORIGIN[0]+x*C-y*S,ORIGIN[1]+x*S+y*C,z)

def _axes(v):
    p=np.asarray(v,dtype=np.float64)-ORIGIN
    return np.column_stack((C*p[:,0]+S*p[:,1],C*p[:,1]-S*p[:,0],p[:,2]))

def _window_modules():
    # Exactly the same orientation, chamfers, row height and bay interval
    # as buildings.jardine. The inside reveal follows every actual opening.
    for side in range(4):
        sign=1 if side<2 else -1
        length,depth,n=(27.04,17.38,12) if side%2==0 else (17.38,27.04,7)
        span=(length*2-3.18)/n
        for j in range(n):
            a=-length+1.59+span*(j+.5)
            def point(x,y,z,sign=sign,side=side,a=a,depth=depth):
                return (((a+x)*sign,(y-depth)*sign,z) if side%2==0 else
                        ((depth-y)*sign,(a+x)*sign,z))
            yield side,j,span,point

def trim_jardine(pack,name,attrs,v,f,idx):
    """Called after trim_public in Pack.put. Remove only old disc fans
    at the occupied level and two controlled openings in the gallery lining."""
    if pack=='facades' and name=='J1 · Port and spandrel modules':
        p=_axes(v)
        targets=np.flatnonzero(abs(p[:,2]-CENTER)<.001)
        chosen=np.zeros(len(p),bool)
        for side,j,w,point in _window_modules():
            a,b,_=point(0,.214,CENTER)
            chosen[targets]|=((p[targets,0]-a)**2+(p[targets,1]-b)**2)<.0015**2
        f=np.asarray(f).reshape(-1,3)
        caps=chosen[f].any(1)
        if caps.sum()!=760:
            raise ValueError('Jardine aperture grid changed: expected 38 x 20 disc triangles, found '+str(caps.sum()))
        keep=~caps
        return v,f[keep],np.asarray(idx).reshape(-1)[keep]
    if pack=='footbridges' and name.startswith('Jardine House · first-floor public passage'):
        from buildings import excise
        x=_axes(v)
        f=np.asarray(f).reshape(-1,3)
        idx=np.asarray(idx).reshape(-1)
        for u in PORTS:
            x,f,idx=excise(x,f,idx,(u-2.92,-6.35,L+.014),(u+2.92,-5.617,L+2.907))
        world=np.column_stack((C*x[:,0]-S*x[:,1],C*x[:,1]+S*x[:,0],x[:,2]))+ORIGIN
        return world,f,idx
    return v,f,idx

def _palette():
    table([
        ('JH silver','bac4c3',.196,.817,0,1,'metal',.28),
        ('JH titanium','81888a',.266,.693,0,1,'metal',.22),
        ('JH milk','eeede4',.542,.022,0,1,'stone',.104),
        ('JH stone','d3cdc1',.32,.068,0,1,'stone',.29),
        ('JH ingot','bea16b',.214,.738,0,1,'metal',.24),
        ('JH green','2a443e',.287,.17,0,1,'stone',.224),
        ('JH jade','5b7768',.283,.195,0,1,'stone',.26),
        ('JH satin','9b8370',.285,.621),
        ('JH gasket','25282c',.517,.021),
        ('JH spine','433a32',.476,.07),
        ('JH vision','90b4c2',.112,.134,0,.185,'glass',.46),
        ('JH mirror','76929a',.125,.686,0,1,'metal',.53),
        ('JH opal','fff3d7',.27,.048,1.21),
        ('JH amber','f7c77d',.261,.04,.97),
        ('JH moss','3d615a',.79,.021),
        ('JH steelblue','455456',.845,.019),
        ('JH fleck','797d76',.813,.024),
        ('JH oak','916749',.406,.046,0,1,'wood'),
        ('JH walnut','53372c',.381,.045,0,1,'wood'),
        ('JH paper','f0ebdd',.67,.019),
        ('JH cobalt','2c4c64',.374,.13)])

def _piece(w,group,name,z):
    return w.mesh('JH · '+name,group,pt(0.,0.,z),ROT,csuid='3444516024T20050430')

def _door(w,fl,m,id,x,y,width,height,car=False):
    panel=[]
    half=.5*width
    for sign,suffix in ((-1,'L'),(1,'R')):
        name=id+'_'+suffix
        mid=x+sign*half*.5
        pivot=pt(mid,y,fl.z)
        a=w.mesh('JH · '+name,CAR if car else HALL,pivot,ROT,rig=name,pivot=pivot)
        if car:
            a.box((0,0,height*.5+.005),(half-.01,.043,height-.030),'JH titanium')
            a.box((0,-.024,height*.5),(half-.026,.009,height-.055),'JH silver')
            for i in range(5):
                u=sign*(.108+i*.021)
                a.box((u,-.031,height*.5),(.006,.005,height-.127),'JH satin')
            a.box((-sign*(half*.5-.012),-.002,height*.5),(.017,.057,height-.040),'JH gasket')
            for h in (.117,height-.113):
                a.box((0,.023,h),(half-.018,.012,.022),'JH ingot')
        else:
            a.box((0,0,height*.5),(half-.024,.019,height-.137),'IN_crystal')
            for u in (-half*.5+.021,half*.5-.021):
                a.box((u,0,height*.5),(.035,.063,height-.042),'JH silver')
            for h in (.083,height-.076):
                a.box((0,0,h),(half-.011,.073,.119),'JH titanium')
            for h in (1.082,1.132):
                a.box((0,0,h),(half-.013,.021,.018),'JH satin')
            # Paired etched discs echo the cladding, clear of the sightline.
            a.ring((0,-.016,1.305),(0,-1,0),.093,.009,'JH ingot',22,5)
        a.done()
        delta=sign*(half+.031)
        panel.append({'rig':name,'delta':[round(delta*C,7),round(delta*S,7),0.]})
        # Separate front and back jambs leave a continuous track through
        # the full travel of both moving leaves, including the fluted edges.
        for pocket in (-.098,.098):
            m.box((x+sign*(half+.065),y+pocket,height*.5),(.115,.061,height+.031),'JH satin')
        m.box((x+sign*(half+.019),y-.114,height*.5),(.023,.032,height-.013),'JH ingot')
    m.box((x,y,height+.071),(width+.256,.306,.143),'JH titanium')
    m.box((x,y-.161,height+.048),(width+.194,.034,.026),'JH opal')
    m.box((x,y,.006),(width+.069,.224,.011),'JH silver')
    for h in (-.066,-.019,.028,.076):
        m.box((x,y+h,.013),(width,.013,.005),'JH gasket')
    if not car:
        fl.o['doors'].append({'id':id,'at':fl.point(x,y),'panels':panel,'width':width})
    return panel

def _cab(w,fl,high):
    name=fl.id+'_CAR'
    z=fl.z
    top=2.511
    m=_piece(w,CAR,fl.id+' / through threshold, brushed car and control rail',z)
    panels=_door(w,fl,m,name,0.,2.208,1.532,2.291,True)
    # Hands and feet can pass through the opening. The car remains a
    # navigable recess all the way to the mirror wall, not an elevator decal.
    m.box((0,3.428,.012),(2.369,2.194,.024),'JH stone')
    for x in (-1.078,1.078):
        m.box((x,3.428,.027),(.023,2.159,.009),'JH ingot')
    m.box((0,3.461,top),(2.493,2.341,.131),'JH titanium')
    m.box((0,3.461,top-.076),(2.224,2.117,.026),'JH opal')
    m.ring((0,3.461,top-.095),(0,0,1),.687,.022,'JH ingot',40,5)
    for s in (-1,1):
        x=s*1.225
        m.box((x,3.451,1.228),(.119,2.326,2.456),'JH silver')
        for j in range(4):
            m.box((x-s*.062,2.683+j*.532,1.248),(.024,.517,2.332),
                  'JH satin' if j in (0,3) else 'JH titanium')
        m.box((s*.991,2.429,1.198),(.409,.128,2.396),'JH titanium')
        m.box((s*1.133,3.466,.128),(.069,2.141,.181),'JH gasket')
        m.pipe((s*1.045,2.733,.916),(s*1.045,4.173,.916),.031,'JH silver',12)
        for y in (2.818,4.089):
            m.pipe((s*1.035,y,.916),(s*1.174,y,.916),.022,'JH ingot',8)
        m.box((s*1.097,3.47,.275),(.096,2.034,.021),'JH amber')
        fl.rect(s*1.24,3.398,.319,2.361)
        fl.rect(s*.979,2.395,.437,.211)
    m.box((0,4.557,1.228),(2.454,.119,2.456),'JH silver')
    m.box((0,4.482,1.525),(2.236,.034,1.705),'JH mirror')
    m.pipe((-.981,4.345,.919),(.981,4.345,.919),.031,'JH silver',12)
    for s in (-1,1):
        m.pipe((s*.88,4.329,.919),(s*.88,4.498,.919),.024,'JH ingot',9)
    fl.rect(0.,4.49,2.49,.221)
    # Exterior call panel, interior selection buttons and facing direction.
    for side in (1,-1):
        x=.957 if side>0 else 1.303
        y=2.499 if side>0 else 2.032
        m.box((x,y,1.218),(.193,.032,.586),'JH gasket')
        for j in (0,1):
            base=(x,y+side*.017,1.108+j*.112)
            m.pipe(base,(x,y+side*.034,base[2]),.036,
                   'IN_indicator' if j==int(high) else 'JH silver',15)
        m.box((x,y+.018*side,1.418),(.12,.019,.082),'JH mirror')
    m.box((0,2.038,2.474),(.408,.073,.101),'JH gasket')
    for d in (-1,1):
        m.bar((d*.048,1.991,2.448 if not high else 2.498),
              (0.,1.991,2.5 if not high else 2.448),.012,.011,'IN_indicator')
    m.done()
    stop=fl.stop(0.,.98,0.)
    stop['facing']=[round(-S,8),round(C,8)]
    stop.update(insideAt=fl.point(0.,3.28),door=name,threshold=fl.point(0.,2.208),
                cabWidth=2.31,cabDepth=2.138,clearWidth=1.532)
    stop.update(cabin=stop['insideAt'],plane=stop['threshold'],clear=[1.532,2.291],
                panels=panels,call=fl.point(1.303,1.997,1.166),
                controls=[{'level':level,'at':fl.point(.957,2.534,1.108+i*.112)}
                          for i,level in enumerate(('1','24'))])
    fl.path((0.,.98),(0.,2.208),(0.,3.28))
    return stop

def _core(m,fl,h,upper):
    """A common central module surrounding a genuinely empty cab recess."""
    back=6.92 if upper else 6.105
    width=11.493 if upper else 8.52
    blocks=[(-width,2.16,-1.685,back),(1.685,2.16,width,back),
            (-1.686,4.609,1.686,back)]
    if upper:blocks.extend([(-11.483,-6.023,-3.115,-2.169),(3.115,-6.023,11.483,-2.169)])
    for j,(a,b,c,d) in enumerate(blocks):
        x=(a+c)*.5
        y=(b+d)*.5
        m.box((x,y,.5*h),(c-a,d-b,h),'JH stone')
        m.box((x,y,.079),(c-a+.081,d-b+.064,.151),'JH gasket')
        m.box((x,y,h-.086),(c-a+.092,d-b+.102,.16),'JH milk')
        fl.rect(x,y,c-a+.1,d-b+.1)
        # Individually jointed travertine, alternating ribbed timber returns.
        n=round((c-a)/1.273)
        for k in range(max(n,1)):
            span=(c-a)/max(n,1)
            u=a+(k+.5)*span
            for side in (-1,1):
                y0=b-.027 if side==-1 else d+.027
                if j==2 and side<0:continue
                mat='JH stone' if k%4 else 'JH milk'
                if upper and side>0:mat='JH oak' if k%4 else 'JH walnut'
                m.box((u,y0,h*.486),(span-.013,.051,h-.361),mat)
                m.box((u,y0,h-.18),(span-.017,.071,.024),'JH amber')
        if j==2:continue
        end=a-.069 if x<0 else c+.069
        for t in range(25):
            yy=b+.094+t*(d-b-.188)/24
            m.box((end,yy,h*.496),(.114,.056,h-.328),'JH walnut')
        for sign in (-1,1):
            y0=b+.076 if sign==-1 else d-.076
            m.box((end,y0,.496*h),(.132,.023,h-.385),'JH ingot')
    for s in (-1,1):
        # Lead-in nib is interrupted at the car return and contains a real
        # pocket behind the brushed front, wide enough to swallow each leaf.
        m.box((s*1.274,2.097,1.224),(.83,.082,2.448),'JH green')
        m.box((s*1.274,2.297,h*.5),(.83,.061,h),'JH satin')
        m.box((s*1.486,3.473,h*.5),(.397,2.273,h),'JH stone')
        fl.rect(s*1.263,2.162,.834,.228)
        fl.rect(s*1.48,3.46,.43,2.32)
    m.box((0,2.176,(h+2.454)/2),(3.385,.238,h-2.454),'JH green')
    m.box((0.,2.109,h-.087),(4.782,.23,.109),'JH titanium')
    for x in (-4.22,4.22):
        # Bronze-framed incised directory, intentionally unbranded.
        m.box((x,2.043,1.451),(1.077,.169,1.409),'JH ingot')
        m.box((x,1.942,1.451),(1.011,.054,1.348),'JH green')
        for i in range(8):
            span=.491+((i*17)%7)*.046
            m.box((x-.372+span/2,1.91,1.818-i*.11),(span,.016,.014),'JH milk')
            m.box((x-.395,1.91,1.818-i*.11),(.043,.016,.033),'JH ingot')
        m.box((x,1.949,2.129),(.946,.142,.023),'JH opal')

def _coffer(m,x,y,z,r):
    m.pipe((x,y,z-.067),(x,y,z-.016),r,'JH titanium',40)
    m.pipe((x,y,z-.078),(x,y,z-.066),r-.089,'JH milk',40)
    m.ring((x,y,z-.098),(0,0,1),r-.077,.039,'JH ingot',48,6)
    m.ring((x,y,z-.114),(0,0,1),r-.202,.029,'JH opal',48,6)
    for j in range(8):
        a=tau*j/8.
        dx,dy=cos(a),sin(a)
        m.bar((x+dx*.15,y+dy*.15,z-.113),
              (x+dx*(r-.255),y+dy*(r-.255),z-.113),.027,.033,'JH satin')

def _counter(m,fl,x,y,width):
    m.box((x,y,.104),(width-.317,.764,.191),'JH gasket')
    m.box((x,y,.507),(width-.103,.841,.66),'JH green')
    m.box((x,y,.863),(width,.911,.073),'JH stone')
    m.box((x,y-.39,.984),(width-.429,.126,.304),'JH jade')
    m.box((x,y-.396,1.158),(width-.286,.23,.057),'JH stone')
    for i in range(37):
        xx=x+(i-18)*(width-.255)/36
        m.box((xx,y-.447,.524),(.047,.064,.599),'JH satin' if i%11 else 'JH ingot')
    m.box((x,y-.449,.213),(width-.233,.084,.034),'JH amber')
    m.box((x+.536,y+.035,1.049),(.213,.081,.31),'JH titanium')
    m.box((x+.536,y+.044,1.253),(.581,.057,.319),'JH gasket')
    m.box((x+.536,y+.077,1.253),(.546,.017,.285),'IN_desktop')
    m.box((x+.536,y+.341,.915),(.43,.156,.028),'JH titanium')
    for k in range(4):
        m.box((x-.671+.024*k,y-.048,.908+.016*k),(.261,.374,.015),'JH paper',.067*k)
    fl.rect(x,y,width,.949)

def _lobby(w,out):
    from inside_tools import Floor,pillar,bank,pot,pane,chair
    import shapely as sg
    h=3.173
    def y0(x):
        return -5.9575+.002334*x
    shell=sg.Polygon([(-22.815,y0(-22.815)),(22.815,y0(22.815)),(22.815,12.115),
        (20.627,14.307),(-20.627,14.307),(-22.815,12.115)])
    landing=sg.union_all([shell,*[sg.box(x-1.482,-8.19,x+1.482,-5.757) for x in PORTS]])
    fl=Floor(out,'JH1','怡和大廈 · 天橋大堂','1',L,landing,pt,ROT)
    fl.data['note']='665110070 行人天橋側兩處接駁，可向東離開至 665110072 樓梯。大堂門位及裝修按現有模數推定。'
    m=_piece(w,HALL,'1F / limestone pavement, illuminated transfer bays',L)
    m.extrude(shell,-.284,-.006,'JH titanium','JH stone')
    m.extrude(shell,h,h+.091,'JH milk')
    for j in range(-13,14):
        x=j*1.697
        lo=y0(x)+.019
        hi=14.302-max(0,abs(x)-20.622)
        m.box((x,.5*(lo+hi),-.001),(.009,hi-lo,.009),'JH satin')
    for i in range(12):
        y=-4.687+i*1.661
        e=22.774-max(0.,y-12.09)
        m.box((0.,y,-.001),(2*e,.011,.009),'JH satin')
    for x in PORTS:
        for side in (-1,1):
            m.box((x+side*1.227,-3.219,.001),(.048,5.039,.014),'JH ingot')
        name='JH_WEST' if x<0 else 'JH_EAST'
        _door(w,fl,m,name,x,-5.801,2.864,2.652)
        m.box((x,-5.881,2.908),(5.804,.211,.208),'JH green')
        for sign in (-1,1):
            u=x+sign*2.211
            pane(m,fl,(u-.663,-5.904),(u+.663,-5.904),2.784,'IN_glass','JH titanium',1.48)
            m.box((x+sign*2.857,-5.945,1.489),(.115,.117,2.978),'JH ingot')
        for z,t in ((.006,.016),(2.781,.069)):
            m.box((x,-5.78,z),(5.788,.114,t),'JH satin')
        # Public 1F, not outdoor ground. Keep this in paths, rather than
        # reporting an airborne point as a new ground-floor entrance.
        fl.path((x,-7.946),(x,-5.801),(x,-3.361),(x,-.836),(0.,-.836),(0.,.98))
    ring=list(shell.exterior.coords)
    for a,b in zip(ring[1:],ring[2:]):
        pane(m,fl,a,b,h,'JH mirror','JH titanium',1.447,True)
    # Cross girders bear on paired drum piers, out of the direct entry axes.
    for x in (-18.74,-11.367,11.367,18.74):
        for y in (-3.079,8.207):
            pillar(m,fl,x,y,h,.468,'JH milk')
            m.ring((x,y,h-.226),(0,0,1),.588,.026,'JH opal',28,5)
        m.box((x,3.985,h-.127),(.507,20.06,.246),'JH stone')
        for dx in (-.166,.166):
            m.box((x+dx,3.988,h-.257),(.051,19.96,.024),'JH amber')
    for x in (-14.99,-6.76,0.,5.9,15.017):
        for y in (-2.496,10.892):
            _coffer(m,x,y,h,1.528 if x!=0 else 1.906)
    for i in range(9):
        x=(i-4)*5.104
        for y in (.726,6.771,13.293):
            if y<7 and abs(x)<9:continue
            m.box((x,y,h-.057),(3.36,.163,.093),'JH titanium')
            m.box((x,y,h-.112),(3.227,.114,.024),'JH opal')
    _core(m,fl,h,False)
    m.done()
    m=_piece(w,HALL,'1F / concierge, wraparound lounge and reading tables',L)
    for s in (-1,1):
        _counter(m,fl,s*15.01,-.628,4.359)
        for x,y in ((20.93,-3.174),(20.411,10.029),(9.568,5.726),(17.465,12.057)):
            pot(m,fl,x*s,y,.393,1.928)
        for x,y in ((14.983,4.811),(6.043,10.587)):
            bank(m,fl,s*x,y-1.265,0.,4)
            bank(m,fl,s*x,y+1.265,pi,4)
            for j in (-1,1):
                xx=s*x+j*.62
                m.pipe((xx,y,.059),(xx,y,.424),.123,'JH titanium',12)
                m.pipe((xx,y,.014),(xx,y,.066),.271,'JH gasket',16)
                m.pipe((xx,y,.422),(xx,y,.475),.532,'JH jade',24)
                fl.post(xx,y,.536)
                m.box((xx,y,.485),(.223,.309,.02),'JH paper',-.1*s)
        for j in range(3):
            chair(m,fl,s*20.857,1.943+j*1.127,s*pi*.5,False)
    m.done()
    fl.path((-.001,.972),(0.,-.893),(10.327,-.893),(10.327,4.711),(10.327,7.473),
            (0.,7.473),(-10.327,7.473),(-10.327,-.896),(-6.76,-.896),(-6.76,-7.925))
    fl.action(13.011,-2.013,'大堂接待處','info',note='一樓連接中環行人天橋，正中升降機通往二十四樓。')
    stop=_cab(w,fl,False)
    fl.finish()
    return stop

def _lining(m,h):
    """Deep continuous reveals, gasket and an independently transparent IGU
    in the same plane as the original centre fan, occupying only one storey."""
    for side,j,span,p in _window_modules():
        r=.854
        rows=[]
        for i in range(20):
            a=tau*i/20+pi*.25
            c,s=cos(a),sin(a)
            # Intersect the radial section with the fitted floor/ceiling.
            k=min(.5*span/max(abs(c),1.e-9),((h-GLAZE) if s>0 else GLAZE)/max(abs(s),1.e-9))
            rows.append((p(c*r,.214,GLAZE+s*r),p(c*.837,.237,GLAZE+s*.837),
                         p(c*.836,.349,GLAZE+s*.836),p(c*.864,.402,GLAZE+s*.864),
                         p(c*k,.402,GLAZE+s*k)))
        center=p(0.,.214,GLAZE)
        for i,a in enumerate(rows):
            b=rows[(i+1)%20]
            m.tri(center,b[0],a[0],'JH vision')
            for t,tag in enumerate(('JH gasket','JH titanium','JH silver','JH milk')):
                m.quad(a[t+1],a[t],b[t],b[t+1],tag)
        m.bar(p(-span*.5,.457,.074),p(span*.5,.457,.074),.123,.143,'JH titanium')
        m.bar(p(-span*.5,.43,h-.062),p(span*.5,.43,h-.062),.196,.123,'JH milk')
        m.bar(p(-span*.5,.41,.064),p(-span*.5,.41,h-.109),.015,.023,'JH satin')
        # A discrete accessible sill, not a full-width shelf across glazing.
        m.bar(p(-.727,.528,.571),p(.727,.528,.571),.261,.069,'JH stone')
        if j%3==0:
            m.bar(p(-.528,.478,.497),p(.528,.478,.497),.146,.047,'JH amber')
    for sx in (-1,1):
        for sy in (-1,1):
            a=(25.45*sx,16.978*sy)
            b=(26.638*sx,15.79*sy)
            m.bar((*a,h*.5),(*b,h*.5),.128,h,'JH milk')
            m.bar((*a,.067),(*b,.067),.165,.126,'JH titanium')

def _workblock(m,fl,x,y,n,yaw,counter):
    from inside_tools import chair,screen,xyz
    c,s=cos(yaw),sin(yaw)
    def p(u,v,z):
        return (x+c*u-s*v,y+s*u+c*v,z)
    def q(u,v,z=0.):
        return fl.point(*p(u,v,z))
    def box(u,v,z,a,b,h,mat):
        m.box(p(u,v,z),(a,b,h),mat,yaw)
    w=n*1.605
    box(0.,0.,.014,w+.61,3.219,.021,'JH steelblue')
    box(0.,0.,.557,w-.245,.26,.151,'JH titanium')
    box(0.,0.,.921,w-.078,.059,.503,'JH moss')
    box(0.,0.,1.187,w-.119,.064,.043,'JH oak')
    fl.rect(x,y,w,1.44,yaw)
    for i in range(n+1):
        u=(i-n/2)*1.605
        for v in (-.612,.612):
            box(u,v,.37,.049,.051,.72,'JH titanium')
            box(u,v,.044,.058,.061,.051,'JH gasket')
        box(u,0.,.655,.059,1.371,.069,'JH titanium')
    for i in range(n):
        u=(i+.5-n/2)*1.605
        for sign in (-1,1):
            counter+=1
            a=yaw+(pi if sign>0 else 0.)
            box(u,sign*.367,.739,1.593,.721,.045,'IN_table' if i%3 else 'IN_oak')
            box(u-sign*.554,sign*.396,.358,.36,.51,.659,'JH stone')
            for j in range(3):
                box(u-sign*.554,sign*.66,.165+j*.195,.339,.027,.172,'IN_cream')
                box(u-sign*.554,sign*.684,.204+j*.195,.144,.024,.017,'JH titanium')
            screen(m,*p(u,sign*.369,0.)[:2],a,True)
            chair(m,fl,*p(u,sign*1.153,0.)[:2],a,True,'IN_felt',True)
            m.pipe(p(u,sign*.203,1.091),p(u,sign*.122,.758),.009,'JH gasket',6)
            if counter%4==1:
                box(u+sign*.505,sign*.47,.777,.223,.309,.031,'JH paper')
                box(u+sign*.508,sign*.454,.802,.214,.287,.021,'JH cobalt')
            if counter%5==2:
                m.pipe(p(u+sign*.413,sign*.304,.762),p(u+sign*.413,sign*.304,.882),.045,'JH milk',12,.05)
                m.pipe(p(u+sign*.413,sign*.304,.882),p(u+sign*.413,sign*.304,.885),.041,'JH walnut',10)
            at=q(u,sign*1.983)
            fl.o['workstations'].append({'id':'JH24-PC%03d'%counter,'floor':fl.id,'at':at,
                'seat':q(u,sign*1.153,.49),'facing':xyz((-sin(a+ROT),cos(a+ROT))),
                'monitor':q(u,sign*.291,1.159),'display_m':[.618,.348],
                'keyboard':q(u+.067*sign,sign*.563,.767)})
    box(0.,0.,2.491,w-.379,.102,.078,'JH titanium')
    box(0.,0.,2.446,w-.482,.081,.014,'IN_day')
    for u in (w*.368,-w*.368):
        m.pipe(p(u,0.,2.527),p(u,0.,2.751),.009,'JH gasket',6)
    return counter

def _meeting(m,fl):
    from inside_tools import pane,chair
    for a,b in (((-8.227,8.883),(-5.17,8.883)),((-3.081,8.883),(8.227,8.883)),
                ((-8.227,8.883),(-8.227,15.068)),((8.227,8.883),(8.227,15.068))):
        pane(m,fl,a,b,2.738,'IN_crystal','JH satin',1.416)
    # The long perimeter remains unpartitioned behind the chairs to allow
    # an unobstructed walk right up to the fitted north portholes.
    m.box((0.,11.929,.748),(7.98,1.503,.079),'JH walnut')
    m.box((0.,11.929,.793),(7.88,1.42,.012),'JH oak')
    fl.rect(0.,11.929,7.98,1.503)
    for i in range(4):
        x=(i-1.5)*1.93
        m.box((x,11.929,.375),(.162,1.134,.723),'JH titanium')
        m.box((x,11.929,.817),(.479,.142,.024),'JH satin')
    for side in (-1,1):
        for i in range(6):
            x=(i-2.5)*1.176
            chair(m,fl,x,11.929+side*1.293,pi if side>0 else 0,True,'IN_suede')
            if (i+side)%3==0:
                m.box((x,11.929+side*.464,.808),(.221,.326,.018),'JH paper',side*.062)
        chair(m,fl,side*4.522,11.929,side*pi*.5,True,'IN_suede')
        y=11.929+side*.434
        m.box((0.,y,2.407),(7.494,.113,.086),'JH satin')
        m.box((0.,y,2.354),(7.419,.091,.021),'IN_day')
        for s in (-1,1):
            m.pipe((s*3.072,y,2.44),(s*3.072,y,2.742),.008,'JH gasket',6)
    # Freestanding pinboard, made of separate blade, feet and clips.
    m.box((7.287,11.973,1.273),(.078,3.594,1.653),'JH milk')
    fl.rect(7.287,11.973,.62,3.663)
    for side in (-1,1):
        y=11.973+side*1.739
        m.box((7.287,y,1.092),(.086,.083,2.101),'JH titanium')
        m.box((7.287,y,.073),(.579,.093,.077),'JH gasket')
    for j in range(5):
        m.box((7.241,10.89+j*.498,1.461-(j%2)*.41),(.014,.236,.324),
              'JH cobalt' if j==3 else 'JH paper')

def _suite(w,out):
    from inside_tools import Floor,pot,bank
    import shapely as sg
    h=2.744
    def shape(a,b,k):
        return sg.Polygon([(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),
                           (a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)])
    g=shape(26.426,16.79,1.208)
    fl=Floor(out,'JH24','怡和大廈 · 海景辦公層','24',Z,g,pt,ROT)
    fl.data['note']='第 23 排原有圓窗及樓層間距保留，24 樓為代表性層號，租戶平面非實測。'
    m=_piece(w,WORK,'24F / stepped porthole liners, gaskets and glazing',Z)
    _lining(m,h)
    m.done()
    m=_piece(w,WORK,'24F / suspended ceiling, mineral floor, raised tenant slab',Z)
    plate=shape(26.896,17.226,1.546)
    m.extrude(plate,-.368,-.188,'JH stone')
    m.extrude(plate,-.167,0.,'IN_grain','JH fleck')
    m.extrude(plate,h,h+.128,'JH milk')
    for i in range(-14,15):
        x=1.759*i
        m.box((x,0.,h-.009),(.019,33.717,.021),'JH titanium')
    for j in range(-9,10):
        y=j*1.743
        m.box((0.,y,h-.009),(53.143,.017,.021),'JH titanium')
    for i in range(-7,8):
        x=3.514*i
        for j in range(-4,5):
            y=(j+.018)*3.484
            if abs(x)<12. and -6.2<y<7.26:continue
            if abs(x)<8.1 and y>9.:continue
            m.box((x,y,h-.037),(1.402,.389,.08),'JH milk')
            m.box((x,y,h-.083),(1.289,.253,.017),'IN_day')
            if (i+j)%3==1:
                for t in range(3):
                    m.box((x,y+.419+t*.049,h-.02),(1.28,.028,.029),'JH titanium')
    m.box((0.,0.,.004),(25.468,14.518,.008),'JH stone')
    for i in range(-9,10):
        x=i*1.33
        m.box((x,0.,.011),(.009,14.519,.007),'JH satin')
    for j in range(-5,6):
        m.box((0.,j*1.33,.011),(25.469,.011,.007),'JH satin')
    for side in (-1,1):
        m.box((0.,.894*side,h-.069),(24.752,.156,.139),'JH ingot')
        m.box((0.,.894*side,h-.152),(24.667,.084,.027),'JH opal')
        m.box((0.,side*1.274,.017),(25.33,.024,.008),'JH ingot')
        m.box((side*12.632,0.,.017),(.027,14.414,.008),'JH ingot')
    _core(m,fl,h,True)
    m.done()
    stop=_cab(w,fl,True)
    counter=0
    for side in (-1,1):
        m=_piece(w,WORK,'24F / '+('west' if side<0 else 'east')+' studio, workstations and lamp tracks',Z)
        for x in (16.89,21.662):
            for y in (-7.633,6.911):
                counter=_workblock(m,fl,side*x,y,4,pi*.5,counter)
        for x,y in ((24.746,14.127),(24.237,-14.565),(22.958,.158)):
            pot(m,fl,side*x,y,.398,1.853)
        # Window banquettes flank the northern discussion room.
        bank(m,fl,side*11.583,14.416,pi,4)
        for j in (-1,1):
            x=side*11.583+j*.646
            m.pipe((x,13.449,.029),(x,13.449,.474),.133,'JH titanium',12)
            m.pipe((x,13.449,.451),(x,13.449,.512),.522,'JH jade',24)
            fl.post(x,13.449,.523)
        m.done()
    m=_piece(w,WORK,'24F / south studios, low perimeter shelves and files',Z)
    for x in (-8.551,0.,8.551):
        counter=_workblock(m,fl,x,-11.728,4,0.,counter)
    for i in range(4):
        x=(i-1.5)*6.589
        m.box((x,-15.472,.377),(4.424,.581,.727),'JH walnut')
        m.box((x,-15.472,.769),(4.473,.639,.068),'JH stone')
        fl.rect(x,-15.472,4.473,.639)
        for k in range(7):
            u=x+(k-3)*.623
            m.box((u,-15.151,.385),(.608,.059,.689),'JH oak')
            m.box((u,-15.107,.578),(.258,.031,.018),'JH ingot')
            if k%3==1:
                for j in range(6):
                    m.box((u+.032*j,-15.497,.922),(.026,.21,.23+.012*(j%3)),
                          ('JH paper','JH green','JH cobalt')[j%3])
    m.done()
    m=_piece(w,WORK,'24F / north boardroom and writing wall',Z)
    _meeting(m,fl)
    m.done()
    fl.path((0.,.98),(0.,.137),(13.746,.137),(13.746,7.947),(-4.128,7.947),
            (-4.128,8.883),(-5.822,9.73),(-5.822,14.469),(2.12083,14.469),(2.12083,15.901))
    fl.path((0.,.98),(0.,.137),(-13.847,.137),(-13.847,-8.906),
            (0.,-8.906),(0.,-9.745))
    fl.path((0.,.98),(0.,.137),(-13.847,.137),(-13.847,7.947),(13.746,7.947),
            (13.746,.137),(0.,.137))
    fl.action(2.12083,15.901,'海港圓窗','info',note='這一排舷窗直接開向港島北岸，窗外為同一套三維街區。')
    fl.finish()
    return stop

def furnish_jardine(w,out):
    for k in ('floors','doors','actions','seats','lifts','entries','slopes','paths','workstations'):
        out.setdefault(k,[])
    _palette()
    a=_lobby(w,out)
    b=_suite(w,out)
    out['lifts'].append({'id':'JH','label':'怡和大廈','stops':[a,b]})
    out['basis']={'building':'3444516024T20050430','publicPaths':[665110070,665110072],
                  'lobby_mPD':L,'office_mPD':round(Z,6),'openings':38,
                  'limits':'Port geometry follows the retained envelope. Door centres, car and tenant fit-out inferred.'}
    return out
