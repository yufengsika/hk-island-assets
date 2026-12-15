"""Hong Kong Station public concourse and underground shopping passage, metres above PD.

Layout hierarchy: MTR Hong Kong Station layout (Hong Kong Station, G/L1)
https://www.mtr.com.hk/archive/en/services/layouts/hok.pdf
Street relation: https://www.mtr.com.hk/archive/en/services/maps/hok.pdf
IFC public interchange: https://ifc.com.hk/tc/mall/location/
Four upper landings follow the mall's published L1 station icons.
Internal column rhythm, check-in modules, access floor height, shops and exact
interchange geometry are original fitted designs, not as-built station drawings.
The lower retail floor is HOK-B1; it must never share an ID with IFCM1 above.
"""
from inside_tools import *

G=4.115
B=-1.185
WEST,EAST,SOUTH,NORTH=-100.58,109.79,-72.55,-49.41
X=(-96.72,-43.81,29.64,90.)
RISERS=((-20.,-1.),(40.3,1.))
LANES=(-60.7,-62.78)
RUN=10.36
HALL=box(WEST,SOUTH,EAST,NORTH)
BELOW=box(-70.6,-71.94,80.77,-50.03)
H='香港站 / HKG'
table([('HS_baffle','b7b7ae',.422,.416),('HS_slate','434b4f',.277,.316,0,1,'stone'),
       ('HS_inlay','957347',.235,.64),('HS_white','e1e3de',.312,.19,0,1,'tiles'),
       ('HS_blue','043040',.226,.344),('HS_ember','a05432',.384,.208),
       ('HS_haze','95c0be',.12,.217,0,.191,'glass'),('HS_wood','866144',.396,.04,0,1,'wood'),
       ('HS_teal','11686d',.289,.187),('HS_dark','303431',.41,.252),('HS_red','992f37',.313,.2),
       ('HS_grip','22282c',.705,.084),('HS_sign','28383d',.26,.253),('HS_text','f6f8f0',.288,.13,.64)])
def opening(x,s):
    end=x+s*RUN
    return box(min(x,end),LANES[1]-1.005,max(x,end),LANES[0]+1.005)
def trim_station(k,name,attrs,v,f,idx):
    # Open only the two real voids in the DEM and the subgrade harbour plane
    # under the station. Reuse the exported perimeter vertices at each cut.
    if not len(f) or k not in ('island','roads','avenue','facades','interior'):return v,f,idx
    kind=attrs.get('class','')
    if k=='island' and kind not in ('terrain','sea'):return v,f,idx
    q=np.asarray(v,dtype=np.float64).reshape(-1,3)
    a=q.min(0);b=q.max(0)
    if b[0]<-220 or b[1]<-145 or a[0]>1 or a[1]>7 or a[2]>9.86 or b[2]<.83:return v,f,idx
    c=cos(angle);t=sin(angle)
    m=np.array([[c,-t,0.],[t,c,0.],[0.,0.,1.]])
    off=np.asarray([-85.,-10.,0.])
    points=(q-off)@m
    lo,hi=points.min(0),points.max(0)
    if lo[0]>110.24 or hi[0]<-100.69 or lo[1]>-40.69 or hi[1]<-73.34:return v,f,idx
    from buildings import excise
    ff=np.asarray(f,dtype=np.int64).reshape((-1,3));ii=np.asarray(idx).reshape(-1)
    cuts=[]
    if k=='island' and kind=='sea':cuts.append(((-71.3,-72.26,.53),(81.33,-49.83,2.14)))
    elif k in ('island','roads'):
        for x,s in RISERS:
            l,d,r,u=opening(x,s).bounds
            cuts.append(((l-.03,d-.028,1.66),(r+.03,u+.028,4.08)))
    else:
        cuts.append(((WEST-.01,SOUTH-.05,4.085),(EAST+.03,NORTH+.03,9.851)))
        for x in X:cuts.append(((x-2.812,-49.533,4.085),(x+2.812,-41.008,9.851)))
    changed=False
    for l,h in cuts:
        if not len(ff) or np.any(lo>h) or np.any(hi<l):continue
        changed=True;points,ff,ii=excise(points,ff,ii,l,h)
    if not changed:return v,f,idx
    return points@m.T+off,ff,ii
def cut_station(k,v,f,mi,excise):
    if k not in ('3432516207','3421916245','3432516118','FM'):return v,f,mi
    for l,h in [((WEST-.07,SOUTH-.22,4.06),(EAST+.574,NORTH+.002,9.851)),
                ((62.9,SOUTH-.67,4.023),(80.66,-70.,8.16)),
                ((103.,-56.5,4.026),(111.66,-51.81,8.77)),
                ((-59.,SOUTH-.7,4.06),(-52.1,-70.,8.07))]+[
                ((x-2.83,-50.72,4.095),(x+2.83,-41.001,9.852)) for x in X]:
        if len(f):v,f,mi=excise(v,f,mi,l,h)
    return v,f,mi
def shell(w,fl,name):
    return obj('HKG '+fl.data['level']+' · '+name,w,H,z=fl.z)
def sign(m,fl,x,y,z,w,cn,en,az=0.,arrow=1,tint='jade'):
    a,b=cos(az),sin(az)
    m.box((x,y,z),(w,.146,.726),'HS_blue' if tint=='jade' else 'HS_sign',az)
    m.box((x,y,z-.336),(w+.007,.157,.031),'IN_aluminium',az)
    for i in [-1,1]:
        h=5.037 if fl.z>0 else 4.714
        xx,yy=x+a*w*.35*i,y+b*w*.35*i
        if z+.362<h:m.pipe((xx,yy,z+.35),(xx,yy,h),.02,'IN_mullion',8)
    fl.o.setdefault('signage',[]).append(dict(at=fl.point(x,y,z),w=w,yaw=fl.rot+az,cn=cn,en=en,arrow=arrow,tint=tint))
def dash(m,fl,a,b,width=.27):
    x,y=a;dx=b[0]-x;dy=b[1]-y;d=hypot(dx,dy);t=atan2(dy,dx)
    for i in (-1,0,1):
        s=i*width/3
        m.box((x+dx*.5-s*sin(t),y+dy*.5+s*cos(t),.009),(d,.031,.012),'HS_inlay',t)
def edge(m,fl,a,b,h=1.066):
    aa=np.asarray(a);bb=np.asarray(b)
    for z,k,d in [(.082,'IN_frame',.107),(.167,'IN_aluminium',.046),(h,'IN_frame',.072)]:
        m.bar((*a,z),(*b,z),.073,d,k)
    n=max(1,math.ceil(math.dist(a,b)/1.55))
    for j in range(n+1):
        p=aa+(bb-aa)*j/n
        m.bar((*p,0),(*p,h),.046,.062,'IN_aluminium')
        if j<n:
            q=aa+(bb-aa)*(j+1)/n
            m.quad((*p,.151),(*q,.151),(*q,h-.043),(*p,h-.043),'HS_haze')
    fl.block(LineString((a,b)).buffer(.056,cap_style='flat'))
def slab(w,fl):
    top=fl.z==G
    x0,y0,x1,y1=fl.g.bounds
    high=5.225 if top else 4.88
    openingMask=S.union_all([opening(x,s) for x,s in RISERS])
    deck=fl.g
    lid=deck if top else deck.difference(openingMask.buffer(.03,join_style=2))
    m=shell(w,fl,'Stone field and reveal')
    m.extrude(deck,-.26,0.,'HS_slate','IN_paving')
    m.extrude(lid,high-.082,high+.045,'HS_baffle','IN_frame')
    for i in range(math.ceil(x0/.96),math.ceil(x1/.96)):
        x=i*.96
        p=LineString(((x,y0),(x,y1))).intersection(deck)
        for r in S.get_parts(p):
            if not isinstance(r,LineString) or r.length<.02:continue
            y=r.centroid.y
            m.box((x,y,.001),(.009,r.length,.003),'IN_sill')
    for i in range(math.ceil(y0/.96),math.ceil(y1/.96)):
        y=i*.96
        for r in S.get_parts(LineString(((x0,y),(x1,y))).intersection(deck)):
            if isinstance(r,LineString) and r.length>.02:m.box((r.centroid.x,y,.001),(r.length,.009,.003),'IN_sill')
    for x in np.arange(x0+.3,x1-.12,1.067):
        for r in S.get_parts(LineString(((x,y0),(x,y1))).intersection(lid)):
            if isinstance(r,LineString) and r.length>.03:
                m.box((x,r.centroid.y,high-.118),(.037,r.length,.126),'HS_baffle')
    for y in [-54.35,-57.89,-65.39,-68.96]:
        for x in np.arange(x0+2.,x1-1.41,3.74):
            m.box((x,y,high-.169),(3.531,.179,.151),'IN_aluminium')
            m.box((x,y,high-.248),(3.478,.145,.016),'IN_day')
    for x in np.arange(-87.2,104.,12.62):
        if x<x0+1. or x>x1-1.2:continue
        for y in [-55.266,-67.474]:
            if top and (abs(x-75)<3 or abs(x+55.3)<3.):continue
            pillar(m,fl,x,y,high,.394,'IN_aluminium')
    m.done()
def wall(m,fl,a,b,h,glass=False):
    if math.dist(a,b)<.011:return
    d=math.dist(a,b);n=math.ceil(d/(1.498 if glass else 2.067))
    for j in range(n):
        x=tuple(np.asarray(a)+(np.asarray(b)-a)*j/n)
        y=tuple(np.asarray(a)+(np.asarray(b)-a)*(j+1)/n)
        if glass:
            m.quad((*x,.14),(*y,.14),(*y,h),(*x,h),'HS_haze')
            m.bar((*x,1.086),(*y,1.086),.026,.054,'IN_aluminium')
            m.bar((*x,3.34),(*y,3.34),.08,.069,'IN_aluminium')
        else:
            m.bar((*x,h*.5),(*y,h*.5),.161,h,'IN_cream')
            m.bar((*x,1.083),(*y,1.083),.185,.046,'HS_teal')
        m.bar((*x,0),(*x,h),.084,.192,'IN_frame' if glass else 'HS_baffle')
    m.bar((*a,.081),(*b,.081),.189,.15,'HS_slate')
    fl.block(LineString((a,b)).buffer(.099,cap_style='flat'))
def stairs(w,fl,base):
    for i,(x,s) in enumerate(RISERS):
        y0,y1=LANES
        end=x+s*RUN;h=G-B
        m=shell(w,base,'Travel bank '+str(i+1))
        ang=0 if s==-1 else pi
        for j,y in enumerate(LANES):
            def p(t,d,z):return(end-t*s,y+d,z)
            n=28;length=RUN/n;rise=h/n
            m.bar(p(0,0,-.124),p(RUN,0,h-.124),1.938,.276,'IN_frame')
            for r in range(n):
                t=(r+.5)*length; z=(r+1)*rise
                m.box(p(t,0,z-.127),(length+.004,1.835,.249),'IN_aluminium')
                m.box(p(t-length*.454,0,z+.001),(.035,1.828,.012),'IN_brass')
                for l in [-.892,.892]:m.box(p(t,l,z+.001),(length,.027,.009),'HS_inlay')
                for q in [1,2,3]:
                    m.box(p(t+length*(q*.242-.447),0,z),(.009,1.691,.01),'IN_frame')
            for l in [-.952,.952]:
                for z,d,k in [(.104,.254,'IN_frame'),(.914,.07,'IN_aluminium'),(1.016,.065,'HS_grip')]:
                    m.bar(p(0,l,z),p(RUN,l,z+h),.094,d,k)
                for r in range(9):
                    t=RUN*r/9;t2=RUN*(r+1)/9; z=h*r/9;z2=h*(r+1)/9
                    m.quad(p(t,l,.147+z),p(t2,l,.147+z2),p(t2,l,.967+z2),p(t,l,.967+z),'HS_haze')
                    m.bar(p(t,l,z+.107),p(t,l,z+.949),.04,.04,'IN_aluminium')
                for t,z,u in [(0,0,-1),(RUN,h,1)]:
                    m.bar(p(t,l,z+1.016),p(t+u*.38,l,1.016+z),.096,.067,'HS_grip')
                    m.pipe(p(t+u*.38,l,z+.14),p(t+u*.38,l,z+1.016),.039,'IN_aluminium')
                    m.box(p(t+u*.18,l,.159+z),(.502,.112,.315),'IN_frame')
                    m.box(p(t+u*.435,l,.153+z),(.024,.096,.083),'IN_indicator' if (u>0)==bool(j) else 'HS_red')
            lo=base.point(end,y);hi=fl.point(x,y)
            path=[base.point(end+s*.9,y),lo,hi,fl.point(x-s*.9,y)]
            base.o['slopes'].append(dict(id='HKG-R%d-%d'%(i,j),label='香港站 · 商店層扶梯',level='G / L1',
                kind='escalator',width=1.82,**{'from':lo if not j else hi,'to':hi if not j else lo}))
            base.o['paths'].append(path)
        m.done()
        m=shell(w,fl,'Parapet '+str(i+1))
        for y in [y1-1.04,y0+1.04]:
            edge(m,fl,(x,y),(end,y))
        edge(m,fl,(end,y1-1.04),(end,y0+1.04))
        sign(m,fl,x-s*1.36,(y0+y1)/2,3.547,4.48,'商店層  ·  往東涌綫','SHOPS   /   TUNG CHUNG LINE',-s*pi/2,-1)
        m.done()
        m=shell(w,base,'Concourse marker '+str(i+1))
        sign(m,base,end+s*1.71,y0-1.02,3.373,4.31,'市區預辦登機  ·  國金商場','CHECK-IN   /   IFC MALL',s*pi/2,1)
        m.done()
        r=opening(x,s);cover=box(*r.bounds).buffer(.014,join_style=2)
        # No actor can pass under the first 5 m where the soffit is too low.
        # Keep the enclosure under the truss. The .148 m avatar radius
        # stops on its true first riser, not in the run-up to the comb.
        a=x-s*.062;mouth=end-s*.177
        shade=box(min(a,mouth),y1-1.019,max(a,mouth),y0+1.019)
        base.block(shade)
        m=shell(w,base,'Equipment enclosure '+str(i+1))
        for y in [y0+1.002,y1-1.002]:
            m.tri((end,y,.04),(x,y,.04),(x,y,4.705),'HS_baffle')
        m.box((x,y0-1.04,2.354),(.086,4.073,4.703),'IN_aluminium')
        m.done()
def information(m,fl,x,y,num):
    # Check-in station: belt, queue shelf, work ledge, monitor, scale display.
    fl.rect(x,y,4.535,3.12)
    m.box((x,y,1.288),(4.52,2.934,2.572),'HS_blue')
    m.box((x+.62,y-1.478,1.049),(2.726,.554,1.079),'HS_white')
    m.box((x+.62,y-1.666,1.563),(2.773,.432,.078),'IN_frame')
    m.box((x+.503,y-1.797,1.962),(.744,.116,.435),'IN_frame')
    m.box((x+.503,y-1.858,1.962),(.681,.009,.374),'IN_desktop')
    m.box((x-1.5,y-1.456,.386),(1.139,.987,.751),'HS_dark')
    for j in range(10):m.pipe((x-2.013,y-1.86+j*.086,.784),(x-.988,y-1.86+j*.086,.784),.034,'IN_aluminium')
    m.box((x-1.5,y-1.51,1.74),(1.21,.114,1.864),'IN_shadow')
    m.box((x,y-1.498,2.624),(4.5,.211,.39),'HS_teal')
    m.box((x,y-1.611,2.457),(4.45,.031,.036),'IN_day')
    fl.o.setdefault('signage',[]).append(dict(at=fl.point(x+.43,y-1.559,2.621),w=3.22,h=.302,
          yaw=angle,cn='市區預辦登機',en='CHECK-IN   /   %02d'%num,arrow=0,tint='jade'))
    fl.rect(x,y-1.693,4.394,.524)
def locker(m,fl,x,y,index):
    m.box((x,y,1.155),(4.365,1.121,2.31),'IN_frame')
    fl.rect(x,y,4.372,1.143)
    for i in range(8):
        for j in range(3):
            u=x+(i-3.5)*.538;h=.43+j*.732
            k='HS_white' if (j+i)%4 else 'IN_aluminium'
            m.box((u,y-.569,h),(.516,.036,.714),k)
            m.box((u+.146,y-.601,h+.121),(.145,.04,.223),'HS_grip')
            m.box((u+.146,y-.626,h+.177),(.083,.022,.017),'IN_indicator')
    sign(m,fl,x,y-.34,2.95,3.51,'行李寄存','LEFT LUGGAGE',0,0,'white')
    fl.action(x,y-1.439,'寄存或取回行李','locker',locker=index)
def bench(m,fl,x,y,n=4):
    for u in [-1.,1.]:
        m.box((x+u*n*.247,y,.202),(.106,.565,.412),'IN_mullion')
        m.box((x+u*n*.247,y,.053),(.255,.601,.103),'IN_frame')
    m.box((x,y,.352),(n*.66,.144,.103),'IN_frame')
    for j in range(n):
        u=x+(j-(n-1)*.5)*.66
        m.box((u,y,.42),(.62,.554,.082),'IN_aluminium')
        m.box((u,y+.251,.685),(.613,.068,.475),'HS_baffle')
        for k in range(5):m.box((u,y+.208,.584+.062*k),(.526,.018,.018),'IN_frame')
        m.box((u-.315,y-.04,.671),(.041,.511,.058),'IN_frame')
        fl.seat(u,y,pi,.464)
    fl.rect(x,y,n*.66,.603)
def build_top(w,o):
    g=HALL.difference(S.union_all([opening(x,s) for x,s in RISERS]))
    fl=Floor(o,'HOK-G','香港站 · 市區預辦登機','G',G,g);slab(w,fl)
    m=shell(w,fl,'Public hall and street-facing curtain wall')
    def section(pts,glass=True):
        for a,b in pts:wall(m,fl,a,b,5.188,glass)
    section([((WEST,SOUTH),(WEST,-54.65)),((WEST,-51.33),(WEST,NORTH))],False)
    section([((EAST,SOUTH),(EAST,-55.727)),((EAST,-52.427),(EAST,NORTH))])
    section([((WEST,SOUTH),(-57.014,SOUTH)),((-53.714,SOUTH),(73.334,SOUTH)),((76.634,SOUTH),(EAST,SOUTH))])
    a=WEST
    for i,x in enumerate(X):
        wall(m,fl,(a,NORTH),(x-2.762,NORTH),5.16)
        a=x+2.762
        sign(m,fl,x,-50.037,3.19,5.08,'國金商場  ·  行人天橋','IFC MALL   /   FOOTBRIDGE',0,1)
        dash(m,fl,(x+1.303,-57.04),(x+1.303,-49.772))
        fl.entry(x+1.303,-50.25)
        fl.path((x+1.303,-57.04),(x+1.303,-50.25),(x+1.303,-49.50))
    wall(m,fl,(a,NORTH),(EAST,NORTH),5.16)
    for x,name in [(-55.364,'D'),(74.984,'B')]:
        entrance(m,fl,x,SOUTH+.191,0,'HOK_PUBLIC_'+name,3.3)
        sign(m,fl,x,SOUTH+.551,3.62,3.54,'出口  ·  '+name,'EXIT     /     '+name,pi,0,'white')
        fl.entry(x,SOUTH+.971)
        fl.path((x,SOUTH+.39),(x,-57.04))
        dash(m,fl,(x,SOUTH+.31),(x,-57.04))
    entrance(m,fl,EAST-.196,-54.077,pi*.5,'HOK_PUBLIC_A',3.3)
    sign(m,fl,EAST-.49,-54.077,3.616,3.61,'民耀街','MAN YIU STREET',pi*.5,1,'white')
    fl.entry(EAST-.81,-54.077)
    fl.entry(WEST+.87,-52.99)
    fl.path((WEST,-52.99),(-95.417,-52.99),(-95.417,-57.04),(91.303,-57.04),(91.303,-54.077),(EAST,-54.077))
    fl.path((-92.,-65.376),(94.,-65.376))
    dash(m,fl,(WEST+.021,-52.99),(-95.419,-52.99))
    dash(m,fl,(-95.417,-57.04),(101.66,-57.04))
    dash(m,fl,(101.66,-57.04),(101.66,-54.077))
    dash(m,fl,(101.66,-54.077),(EAST-.436,-54.077))
    for i,x in enumerate([-31.52,-26.96,-22.4,-17.84,-13.28,-8.72,-4.16,.4,4.96,9.52,14.08,18.64]):
        information(m,fl,x,-51.09,i+1)
    for i,x in enumerate([-71.6,61.4]):locker(m,fl,x,-50.246,i+1)
    for x in [-84.,-58.,-37.4,24.,56.,84.]:bench(m,fl,x,-69.33)
    for x in [-66.,16.2,65.3]:
        sign(m,fl,x,-57.12,3.812,4.974,'香港站  ·  機場快綫','HONG KONG   /   AIRPORT EXPRESS',pi/2,2)
    fl.action(35.245,-56.977,'香港站樓層圖','directory')
    m.box((35.25,-55.918,1.208),(1.839,.169,2.42),'IN_frame')
    m.box((35.25,-56.015,1.305),(1.634,.028,1.94),'IN_day')
    fl.rect(35.25,-55.918,1.84,.189)
    for i,z in enumerate([1.972,1.321,.657]):
        m.box((35.209,-56.038,z),(1.276,.021,.413),['HS_teal','HS_slate','HS_ember'][i])
    m.done()
    return fl
def kiosks(w,fl):
    for side in (-1,1):
        a=pi if side<0 else 0
        for j in range(11):
            x=-60.75+j*13.38
            y=-52.091 if side>0 else -69.304
            if j in (4,5) and side<0:continue
            m=shell(w,fl,'Retail frontage %02d-%s'%(j,'A' if side>0 else 'B'))
            k=('HS_wood','IN_aluminium','HS_ember','IN_lacquer','IN_oak','HS_teal')[(j+(2 if side>0 else 4))%6]
            # Deep display with separately bevel-like bright lips, setback
            # shelving, folded cabinets, case glass and a recessed open bay.
            def p(u,v,h):return(x+u*side,y+v*side,h)
            def bx(u,v,h,ww,dd,hh,mat):m.box(p(u,v,h),(ww,dd,hh),mat)
            bx(0,1.53,2.038,12.74,.16,4.076,'IN_cream')
            bx(0,-1.214,3.762,12.68,.99,.625,k)
            bx(0,-1.723,3.466,12.64,.067,.041,'IN_day')
            bx(0,0,3.908,12.633,3.23,.148,'HS_baffle')
            bx(0,-1.409,.458,12.5,.532,.91,k)
            bx(0,-1.42,.943,12.551,.634,.089,'IN_table')
            for i in [-1.,1.]:
                bx(i*6.215,.184,1.825,.235,3.461,3.65,k)
                bx(i*4.123,-1.491,2.221,3.968,.052,2.451,'HS_haze')
                for t in [2.142,4.168,6.114]:bx(i*t,-1.507,2.194,.058,.11,2.506,'IN_frame')
            for n in range(3):
                z=.69+n*.752
                bx(0,1.245,z,12.066,.527,.051,'IN_frame')
                bx(0,.977,z-.009,11.922,.028,.023,'IN_strip')
                for t in range(14):
                    h=.224+.045*((n+t*j+3*j)%5)
                    bx(-5.562+t*.852,1.122,z+.045+h/2,.544,.244,h,['IN_paper','HS_ember','HS_slate','IN_bronze','HS_wood'][(j+t+n)%5])
            bx(.9,-1.39,1.164,.388,.199,.357,'IN_lacquer')
            bx(.9,-1.503,1.164,.312,.027,.276,'IN_desktop')
            fl.rect(x,y+.215,12.707,3.914)
            name,en=[('茶室','TEA HOUSE'),('香氛','SCENTS'),('皮具','LEATHER'),('便服','GARMENTS'),('書報','PRESS'),('眼鏡','OPTICAL')][(j+int(side>0))%6]
            fl.o.setdefault('signage',[]).append(dict(at=fl.point(x,y-1.735*side,3.784),w=3.39,h=.464,
                yaw=angle+a,cn=name,en=en,arrow=0,tint='jade'))
            fl.action(x,y-2.681*side,name,'shop',store='HOK-L1-'+str(j+1+(side>0)*20),sku=(j+int(side>0))%6)
            m.done()
def build_under(w,o):
    fl=Floor(o,'HOK-B1','香港站 · 地下商店層','L1',B,BELOW)
    slab(w,fl);kiosks(w,fl)
    m=shell(w,fl,'Underground wayfinding')
    a,b,c,d=BELOW.bounds
    for u,v in [((a,b),(a,d)),((a,d),(c,d)),((c,d),(c,b)),((c,b),(a,b))]:wall(m,fl,u,v,4.876)
    for x in [-58.,-36.975,8.876,56.1,72.03]:
        dash(m,fl,(x,-65.19),(x,-57.589))
    for y in [-65.19,-57.589]:dash(m,fl,(-67.,y),(76.6,y))
    for x in [-57.,1.44,65.86]:sign(m,fl,x,-57.254,3.339,3.762,'商店層  ·  出口 F','SHOPS   /   EXIT F',pi/2,1)
    for x in [-5.,4.]:bench(m,fl,x,-69.5)
    for a,b in [((-65.,-57.589),(76.,-57.589)),((-65.,-65.19),(76.,-65.19)),((-60.,-57.589),(-60.,-65.19)),((56.,-57.589),(56.,-65.19))]:fl.path(a,b)
    fl.action(-60.,-57.245,'香港站樓層圖','directory')
    m.done()
    return fl
def furnish_station(w,o):
    ground=build_top(w,o);sub=build_under(w,o);stairs(w,ground,sub)
    ground.finish();sub.finish()
    o['survey']=dict(datum='mPD',alignment='Station footprint and IFC L1 interchange markers',
        design='Fitted G hall and subgrade L1 public shopping passage. No train service. No claim of surveyed floor heights or retail units.',
        references=['https://www.mtr.com.hk/archive/en/services/layouts/hok.pdf',
        'https://www.mtr.com.hk/archive/en/services/maps/hok.pdf','https://ifc.com.hk/tc/mall/floorplan/'])
    o['groundToUnder']=[ground.point(74.984,-71.3),ground.point(74.984,-57.04),ground.point(38.91,-57.04),
        ground.point(38.91,LANES[1]),ground.point(40.3,LANES[1]),sub.point(40.3+RUN,LANES[1]),
        sub.point(55.01,LANES[1]),sub.point(55.01,-57.589),sub.point(55.01,-54.86)]
    o['westMall']=[ground.point(-100.58,-52.99),ground.point(-95.417,-52.99),ground.point(-95.417,-49.5)]
    for k in ('groundToUnder','westMall'):o['paths'].append(o[k])
