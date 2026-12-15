"""Waterfront IFC. Shared geometry and ground constraints in metres, Hong Kong Principal Datum.
Waypoints, not full as-built floor plans, are registered to OpenStreetMap. Public access around
the atrium, shop fit-outs, office crossing, stairs, lift and tenant names are original game design.
"""
from inside_tools import *
FAM='12A 國金商場 / Public atria'
LINK='12B 中區行人通道 / Station bridges'
Z=[4.115,9.88,14.31,18.74,23.27]
LEVELS=['G','L1','L2','L3','L4']
AX=-10.522
def room(w,i,name,group=FAM):
    return obj('IFC '+LEVELS[i]+' / '+name,w,group,z=Z[i],csuid='3428516348P20050905',deck=LEVELS[i])
def lateral(m,a,b,z,w,h,k):
    if math.dist(a,b)>.001:line(m,a,b,z,w,h,k)
def spline(m,a,b,z1,z2,width,t,key):
    dx=b[0]-a[0];dy=b[1]-a[1];d=hypot(dx,dy)
    m.box(((a[0]+b[0])/2,(a[1]+b[1])/2,(z1+z2)/2),(hypot(d,z2-z1),width,t),key,atan2(dy,dx),-atan2(z2-z1,d))
def handrail(m,a,b,z=0.,h=1.15):
    # Landside changes of direction use the same endposts as the glass infill.
    n=max(1,int(math.dist(a,b)/1.48+.32))
    for j in range(n):
        u=(a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n)
        v=(a[0]+(b[0]-a[0])*(j+1)/n,a[1]+(b[1]-a[1])*(j+1)/n)
        m.quad((*u,z+.132),(*v,z+.132),(*v,z+h-.079),(*u,z+h-.079),'IN_glass')
        m.box((*u,z+h*.491),(.049,.049,h*.987),'IN_aluminium')
    lateral(m,a,b,z+h,.086,.081,'IN_champagne')
    lateral(m,a,b,z+h-.058,.074,.037,'IN_frame')
    lateral(m,a,b,z+.065,.125,.133,'IN_mullion')
def way(o,id,a,b,width,label,level,**kw):
    d={'id':id,'from':xyz(mxy(*a)),'to':xyz(mxy(*b)),'width':width,'label':label,'level':level,**kw}
    o['slopes'].append(d)
    return d
def route(o,*points):
    o['paths'].append([xyz(mxy(*p)) for p in points])
def flight(w,f1,f2,a,b,width,code,mode='stair',level=''):
    i=Z.index(f1.z)
    m=room(w,i,'rise '+code)
    dx=b[0]-a[0];dy=b[1]-a[1];d=hypot(dx,dy);c=dx/d;s=dy/d
    yaw=atan2(dy,dx);h=f2.z-f1.z;es=mode=='escalator'
    def p(t,u,z=0.):return (a[0]+c*t-s*u,a[1]+s*t+c*u,z)
    def rail(t,z0,t2,z1,u,k,thick,depth):
        m.bar(p(t,u,z0),p(t2,u,z1),thick,depth,k)
    n=round(h/(.196 if es else .171))
    dh=h/n;run=d/n
    spline(m,a,b,-.18,h-.18,width+.11,.297,'IN_frame' if es else 'IN_sill')
    for j in range(n):
        t=(j+.5)*run
        m.box(p(t,0,(j+1)*dh-.134),(run+.004,width,.265),'IN_mullion' if es else 'IN_limestone',yaw)
        m.box(p(t-run*.5+.018,0,(j+1)*dh-.001),(.033,width,.008),'IN_brass' if es else 'IN_frame',yaw)
        if es:
            for side in (-1,1):
                m.box(p(t,side*(width*.5-.037),(j+1)*dh+.003),(run,.033,.008),'IN_brass',yaw)
            for q in [1,2,3]:m.box(p(t+run*(q*.204-.313),0,(j+1)*dh+.003),(.012,width-.115,.006),'IN_edge',yaw)
    for side in (-1,1):
        u=side*(width*.5+.04)
        rail(0,.169,d,h+.169,u,'IN_aluminium',.112,.303)
        rail(0,1.038,d,h+1.038,u,'IN_frame',.095,.066)
        rail(0,.97,d,h+.97,u,'IN_champagne',.065,.042)
        for j in range(max(1,int(d+.5))):
            t=d*j/max(1,int(d+.5));t2=d*(j+1)/max(1,int(d+.5))
            q=h*t/d;q2=h*t2/d
            m.quad(p(t,u,q+.165),p(t2,u,q2+.165),p(t2,u,q2+1.),p(t,u,q+1.),'IN_glass')
            m.bar(p(t,u,q+.122),p(t,u,q+1.),.043,.055,'IN_aluminium')
        for t,z,sgn in [(0.,0.,-1),(d,h,1)]:
            rail(t,z+1.038,t+.31*sgn,z+1.038,u,'IN_frame',.093,.063)
            m.pipe(p(t,u,z),p(t,u,z+1.025),.041,'IN_aluminium',8)
            m.box(p(t,side*(width*.5+.04),z+.265),(.31,.125,.401),'IN_frame',yaw)
            m.box(p(t+sgn*.16,side*(width*.5+.04),z+.32),(.014,.096,.099),'IN_indicator',yaw)
    if not es and width>2.61:
        rail(0,1.012,d,h+1.012,0.,'IN_frame',.062,.065)
        for j in range(n//3+1):
            t=run*3*j
            m.pipe(p(t,0,t*h/d),p(t,0,t*h/d+1.019),.026,'IN_frame',7)
    m.done()
    way(f1.o,code,(*a,f1.z),(*b,f2.z),width-.11,'國金商場'+('扶手電梯' if es else '樓梯'),level or LEVELS[i+1],kind=mode)
    route(f1.o,(*p(-.59,0)[:2],f1.z),(*a,f1.z),(*b,f2.z),(*p(d+.59,0)[:2],f2.z))

def retail(m,fl,number,x,y,w,yaw,kind):
    # Straight lease line, projected shadow gap, subdivided windows with shop returns.
    # Face glazing and worktops stay in the same frame even on the tapered bays.
    c=cos(yaw);s=sin(yaw);r=w*.5;d=6.92;v=3.43
    def p(a,b,z):return (x+a*c-b*s,y+a*s+b*c,z)
    def bx(a,b,z,width,depth,h,k,rot=0.):m.box(p(a,b,z),(width,depth,h),k,yaw+rot)
    def wall(a,b,z,width,depth,h,k):
        bx(a,b,z,width,depth,h,k);fl.rect(*p(a,b,z)[:2],width,depth,yaw)
    palette=[('IN_oak','IN_cream','IN_champagne'),('IN_brick','IN_sand','IN_frame'),
             ('IN_lacquer','IN_oak','IN_brass'),('IN_pearl','IN_seagrass','IN_mullion'),
             ('IN_bronze','IN_limestone','IN_champagne'),('IN_walnut','IN_shade','IN_brass')]
    primary,second,accent=palette[(kind+number//4)%len(palette)]
    wall(0,d-.11,1.87,w-.03,.214,3.74,primary)
    for side in [-1,1]:
        wall(side*(r-.083),d/2,1.8,.158,d,3.60,'IN_sill')
        pane(m,fl,p(side*1.264,.126,0)[:2],p(side*(r-.143),.126,0)[:2],2.895,'IN_crystal',accent,1.814,True)
        bx(side*1.228,.079,1.483,.083,.264,2.965,accent)
        bx(side*1.185,.088,1.396,.022,.042,2.479,'IN_strip')
        bx(side*(r-.187),.023,1.608,.276,.391,3.216,primary)
        bx(side*(r-.178),-.18,.12,.244,.046,.201,accent)
    bx(0,.162,3.249,w-.024,.543,.822,primary)
    bx(0,-.122,3.579,w-.103,.042,.039,accent)
    bx(0,.625,3.132,w-.127,.704,.297,second)
    bx(0,.278,2.958,w-.276,.061,.046,'IN_strip')
    bx(0,3.452,3.701,w-.244,6.922,.178,'IN_cream')
    bx(0,3.455,.01,w-.225,6.909,.019,'IN_sand' if kind in (3,4) else 'IN_limestone')
    # Inlaid insignia. Merchants use a distinct motif rather than a texture of a shop.
    for j in range(3):
        a=(j-1)*.264
        m.ring(p(a,-.156,3.23),(-s,c,0),.121+.021*((j+number)%3),.019,'IN_strip' if j!=1 else accent,12,4)
    for j in (-1,0,1):
        bx(j*w*.271,3.225,3.571,.056,5.921,.036,'IN_frame')
        for b in (1.076,3.23,5.58):
            m.pipe(p(j*w*.271,b,3.576),p(j*w*.271,b,3.412),.065,'IN_frame',8)
            m.pipe(p(j*w*.271,b,3.41),p(j*w*.271,b,3.397),.052,'IN_strip',8)
    for side in (-1,1):
        a=side*(r+1.179)*.5
        width=max(.951,r-1.918)
        wall(a,1.229,.391,width,1.034,.782,second)
        bx(a,1.229,.805,width+.039,1.069,.057,accent)
        bx(a,.692,.135,width-.108,.068,.04,'IN_strip')
        for i in (-1,0,1):
            u=a+width*.29*i
            paint=['IN_glass','IN_brick','IN_seagrass','IN_suede','IN_oak','IN_lacquer'][(kind+number+i)%6]
            if kind in [1,3]:
                bx(u,1.179,.963,.189,.142,.287,paint)
                m.pipe(p(u,1.179,1.091),p(u,1.179,1.234),.047,accent,8)
            elif kind==2:
                bx(u,1.188,.965,.328,.141,.314,paint)
                m.ring(p(u,1.181,1.13),(s,-c,0),.079,.009,accent,12,4)
            else:
                bx(u,1.198,.883,.332,.226,.115,paint,.181*i)
                bx(u,1.198,.974,.225,.165,.069,primary,-.102*i)
            bx(u,.846,.861,.176,.071,.048,'IN_paper')
        depth=5.225
        if kind in [1,3,4] and w>8.87:
            # Crafted metal rail, upright and colour-blocked hung garments.
            u=side*(r-.61)
            for a1 in (2.529,5.49):m.pipe(p(u,a1,.042),p(u,a1,1.804),.024,'IN_aluminium',7)
            m.pipe(p(u,2.52,1.792),p(u,5.514,1.792),.021,'IN_aluminium',8)
            for j in range(10):
                b=2.696+j*.279
                paint=[primary,second,'IN_felt','IN_suede'][(j//3+number)%4]
                m.pipe(p(u,b,1.743),p(u,b,1.564),.01,accent,6)
                bx(u,b,1.182,.48,.081,.836+.091*(j%2),paint)
                for sg in (-1,1):bx(u+sg*.26,b,1.357,.115,.089,.475,paint)
            fl.rect(*p(u,3.982,0)[:2],.67,3.074,yaw)
        else:
            for j in range(3):
                z=.571+.56*j
                bx(a,6.392,z,width,.73,.071,accent)
                bx(a,6.047,z-.042,width,.03,.023,'IN_strip')
                for k in range(5):
                    bx(a+(k-2)*width*.188,6.276,z+.156,.24+.061*(k%2),.338,.229,second if k%2 else 'IN_lacquer')
            fl.rect(*p(a,6.434,0)[:2],width,.779,yaw)
    wall(0,5.47,.48,2.622,1.04,.963,primary)
    bx(0,5.47,.989,2.737,1.079,.054,second)
    bx(-.546,5.36,1.166,.274,.125,.339,'IN_frame')
    bx(-.546,5.36,1.37,.483,.041,.283,'IN_desktop')
    name=['茶室','香氛','皮具','時裝','書店','光學'][kind]
    fl.action(*p(.085,4.768,0)[:2],name,'shop',sku=kind,store=f'{fl.id}-{number:02d}',merchant=name)
    fl.o['shops']=fl.o.get('shops',0)+1

def counter_lift(m,fl,lift,i,x,y):
    # One open-front car and two sliding leaves on each landing. Interior is at positive y.
    key='IFCM_'+str(i)
    w=1.64
    for s in [-1,1]:
        m.box((x+1.48*s,y+1.40,1.783),(.282,2.828,3.566),'IN_walnut')
        m.box((x+1.106*s,y-.068,1.814),(.571,.251,3.627),'IN_limestone')
        m.box((x+.854*s,y-.201,1.291),(.085,.068,2.582),'IN_bronze')
    m.box((x,y+2.77,1.82),(3.119,.156,3.64),'IN_walnut')
    m.box((x,y+2.643,1.404),(2.043,.086,1.645),'IN_glass')
    m.box((x,y+2.51,.938),(2.576,.074,.073),'IN_brass')
    m.box((x,y+1.334,2.588),(2.989,2.87,.162),'IN_cream')
    m.box((x,y+1.372,2.48),(1.785,1.618,.051),'IN_day')
    m.box((x,y,3.027),(3.13,.311,1.026),'IN_walnut')
    m.box((x,y-.197,2.816),(.729,.131,.318),'IN_shadow')
    # The numeral is geometry, deliberately readable with texture streaming disabled.
    seg='abcdef' if i==0 else ['','bc','abdeg','abcdg','bcfg'][i]
    for a,u,v,du,dv in [('a',0,.105,.112,.014),('b',.06,.053,.014,.10),('c',.06,-.053,.014,.10),
                        ('d',0,-.105,.112,.014),('e',-.06,-.053,.014,.10),('f',-.06,.053,.014,.10),('g',0,0,.115,.014)]:
        if a in seg:m.box((x+u,y-.266,2.816+v),(du,.019,dv),'IN_indicator')
    m.box((x+1.135,y-.202,1.235),(.236,.063,.652),'IN_frame')
    for z in (1.333,1.154):
        m.pipe((x+1.135,y-.225,z),(x+1.135,y-.254,z),.051,'IN_aluminium',12)
        m.ring((x+1.135,y-.258,z),(0,-1,0),.038,.005,'IN_strip',12,4)
    panel=[]
    for s in (-1,1):
        rig=key+('_L' if s<0 else '_R')
        pt=fl.point(x+s*w*.25,y-.046)
        leaf=m.scene.mesh('Mall lift · '+rig,FAM,pt,angle,pivot=pt,rig=rig)
        leaf.box((0.,0.,1.257),(.814,.081,2.498),'IN_champagne')
        leaf.box((-s*.38,-.049,1.255),(.019,.011,2.49),'IN_frame')
        for t in (-1,1):leaf.box((t*.29,-.045,1.246),(.016,.011,2.492),'IN_bronze')
        leaf.done()
        panel.append(dict(rig=rig,delta=[s*.839*cos(angle),s*.839*sin(angle),0.]))
    fl.rect(x,y+1.316,3.19,3.05)
    st=fl.stop(x,y-1.614,0);st['panels']=panel;st['cabin']=fl.point(x,y+1.297)
    lift['stops'].append(st)

def halls(w,o):
    # The skylight line is set out above the connected void, independent from the historic ground route.
    levels=[]
    lift={'id':'FM','label':'國金商場','stops':[]}
    o['lifts'].append(lift)
    void=box(-55.,44.27,-46.,58.82).buffer(2.44,quad_segs=7)
    eastvoid=box(3.,45.,16.,52.).buffer(.48,quad_segs=4)
    westvoid=box(-93.27,44.12,-83.63,51.38).buffer(.492,quad_segs=5)
    public=box(-126.,29.976,29.93,77.296)
    # Through-lobby, glass wall and foot of the public stairs. The north door continues
    # along way 364280155. The street door follows 1145065719 / 1145065720.
    stair=box(-11.794,23.11,-8.352,32.89)
    for i,z in enumerate(Z):
        grade=(i==0)
        g=public
        if i==0:
            g=S.union_all([g,box(-13.903,21.738,-1.507,30.31),box(29.79,34.663,50.738,42.469)])
        if i==1:
            g=S.union_all([g,Polygon([(-125.37,76.85),(-119.69,76.85),(-121.40,79.67),(-121.40,83.633),(-125.37,83.633)]),box(-13.698,26.83,-2.062,32.74),
                            box(-103.268,27.8,-98.47,30.03),box(29.798,30.05,50.78,42.424)])
            g=g.difference(stair)
        if i>0:g=g.difference(void).difference(westvoid).difference(eastvoid)
        if i==4:
            # The public roof garden occupies the as-recorded 23.27m parapet level.
            g=g.difference(box(-128.,23.,30.,38.715))
        floor=Floor(o,'IFCM'+str(i),'國金商場' if i!=4 else '國金平台花園',LEVELS[i],z,g)
        levels.append(floor)
        m=room(w,i,'atrial floor and recessed bronze balustrades')
        skin='IN_paving' if i!=4 else 'IN_sill'
        slab=g
        if grade:
            # Keep the floor at the base of the stairs but reserve the stair body for the slope.
            floor.block(box(-11.77,25.07,-8.775,32.797))
            floor.g=S.union_all([g,box(-12.591,20.95,-3.05,22.83),box(50.40,36.71,51.995,40.48)])
            floor.data['areas']=plan(floor.g)
        if i==1:
            floor.g=S.union_all([g,box(-126.765,44.41,-125.44,48.925)])
            floor.data['areas']=plan(floor.g)
        m.extrude(slab,-.265,0,'IN_cream',skin)
        # Cut stone joints stop at real holes. A second band marks the two main axes.
        for vertical in (True,False):
            for t in (np.arange(-125.,51.,3.15) if vertical else np.arange(23.35,79.,2.63)):
                line0=LineString([(t,18),(t,84)]) if vertical else LineString([(-127,t),(51,t)])
                for l in S.get_parts(g.intersection(line0)):
                    if l.length<.084 or l.geom_type!='LineString':continue
                    a,b=l.coords[0],l.coords[-1]
                    lateral(m,a,b,.003,.014,.005,'IN_sill')
        if i<4:
            # Each 34 mm brass strip is an inlay in real slab. Leave its
            # full half-width and a 5 mm mitre allowance clear of openings.
            finish=slab.buffer(-.022,join_style=2)
            for y in (31.762,35.42,62.924,66.61):
                for s in (-1.,1.):
                    line0=LineString([(-124.35,y+s*.049),(29.1,y+s*.049)])
                    for piece in S.get_parts(finish.intersection(line0)):
                        if piece.geom_type=='LineString' and piece.length>.06:
                            lateral(m,piece.coords[0],piece.coords[-1],.006,.034,.01,
                                    'IN_bronze' if s>0 else 'IN_frame')
        if i>0:
            for hole in [void,westvoid,eastvoid]:
                for a,b in zip(hole.exterior.coords,list(hole.exterior.coords)[1:]):
                    xx=(a[0]+b[0])*.5;y=(a[1]+b[1])*.5
                    if abs(b[0]-a[0])<.03 and abs(b[1]-a[1])>4:
                        cuts=[]
                        if abs(xx+57.44)<.053 or abs(xx+43.56)<.053:cuts=[(47.43,51.82),(54.166,57.74)]
                        if abs(xx-2.52)<.06 or abs(xx-16.48)<.06:cuts=[(46.95,50.28)]
                        if abs(xx+93.762)<.06 or abs(xx+83.138)<.06:cuts=[(46.375,49.09)]
                        if cuts:
                            # Main flights have independent inter-storey landings, the edge is
                            # interrupted where the tread nose meets the slab.
                            y0=min(a[1],b[1]);y1=max(a[1],b[1])
                            for left,right in cuts:
                                if left-y0>.051:handrail(m,(xx,y0),(xx,left))
                                y0=right
                            if y1>y0+.05:handrail(m,(xx,y0),(xx,y1))
                            continue
                    if math.dist(a,b)>.058:handrail(m,a,b)
        # Left/right projection cuts are mirrored in the walk mesh.
        h=Z[i+1]-z-.275 if i<4 else 3.82
        if i<4:
            for a,b in [((-126.,29.98),(-126.,44.075 if i==1 else 77.28)),
                        ((29.90,42.444 if i<=1 else 29.98),(29.90,77.26))]:
                pane(m,floor,a,b,h,'IN_limestone' if grade else 'IN_glass','IN_bronze',1.664,True)
            if i==1:pane(m,floor,(-126.,49.1),(-126.,77.296),h,'IN_glass','IN_bronze',1.5,True)
            if grade:
                for xa,xb in [(-126.,-13.903),(-1.507,29.93)]:pane(m,floor,(xa,30.01),(xb,30.01),h,'IN_walnut','IN_bronze',2.313,True)
            for xa,xb in ([(-126.,-125.39),(-119.91,29.9)] if i==1 else [(-126.,29.9)]):
                pane(m,floor,(xa,77.261),(xb,77.261),h,'IN_crystal','IN_mullion',1.623,True)
            if i<=1:
                a=34.668 if grade else 30.085
                b=42.43
                pane(m,floor,(29.89,a),(50.56,a),h,'IN_limestone','IN_bronze',1.702,True)
                pane(m,floor,(29.83,b),(50.56,b),h,'IN_limestone','IN_bronze',1.702,True)
            if grade:
                for x in [-13.89,-1.539]:
                    pane(m,floor,(x,21.899),(x,30.06),5.46,'IN_limestone','IN_champagne',1.381,True)
                entrance(m,floor,-10.545,21.838,0,'St_Mall',4.969)
                for a,b in [(-13.891,-13.078),(-8.013,-1.575)]:
                    pane(m,floor,(a,21.863),(b,21.863),4.289,'IN_crystal','IN_mullion',1.626)
                m.box((-7.69,21.93,3.779),(12.31,.265,.937),'IN_mullion')
                m.box((-7.69,21.81,3.38),(12.19,.053,.091),'IN_strip')
                m.box((-7.69,21.88,4.833),(12.29,.217,1.25),'IN_glass')
                floor.entry(-10.545,20.955)
                entrance(m,floor,50.717,38.502,-pi*.5,'F2_SIDE',3.908)
                floor.path((-10.545,21.001),(-10.545,23.767),(-12.493,24.12),(-12.493,33.68),(-12.493,38.48),(51.61,38.48))
            if i==1:
                pane(m,floor,(-125.34,77.17),(-125.34,82.71),3.528,'IN_crystal','IN_mullion',1.5,True)
                pane(m,floor,(-119.91,77.25),(-121.44,79.67),3.528,'IN_crystal','IN_mullion',1.5,True)
                pane(m,floor,(-121.44,79.67),(-121.44,82.71),3.528,'IN_crystal','IN_mullion',1.5,True)
                entrance(m,floor,-123.385,79.842,0,'IFC_NORTH',3.557)
                floor.path((-100.857,33.195),(-110.822,54.991),(-123.386,81.27),(-123.383,83.547))
                floor.path((-110.822,54.991),(-126.,46.589))
                floor.path((-100.857,33.195),(-15.581,34.366),(-6.15,34.4),(29.31,32.86),(50.678,32.693))
                floor.path((-9.89,32.921),(-9.89,38.16),(-18.87,38.16),(-18.87,49.065))
                floor.path((-104.1,34.02),(-99.415,37.93),(-96.45,43.638))
            for x in [-119.11,-96.22,-79.653,-69.911,-25.658,-14.96,-.034,18.87,28.51]:
                for y in (40.44,62.411):
                    if x< -100 and y>50:continue
                    pillar(m,floor,x,y,h,.387 if i<=1 else .296,'IN_limestone')
            for y in (33.665,38.792,64.808,73.922):
                for seg in S.get_parts(g.intersection(LineString([(-126.,y),(46.,y)]))):
                    if seg.geom_type!='LineString' or seg.length<.1:continue
                    if i<3:
                        lateral(m,seg.coords[0],seg.coords[-1],h-.134,.175,.138,'IN_cream')
                        lateral(m,seg.coords[0],seg.coords[-1],h-.211,.077,.024,'IN_strip')
            if i==3:
                # Roof over the south retail bays is higher than the L4 terrace.
                m.box((-48.1,34.376,h+.108),(155.73,8.785,.207),'IN_cream')
            for x in (-75.66,-56.41,-40.21,-20.31,6.07,13.78):
                bank(m,floor,x,62.18,0.,3)
                pot(m,floor,x+1.735,62.18,.37,1.786)
            for x in (-96.12,-79.,-13.,24.412):
                pot(m,floor,x,57.61,.556,2.56,True)
        else:
            for a,b in zip(public.exterior.coords,list(public.exterior.coords)[1:]):
                if min(a[1],b[1])<31 and max(a[1],b[1])<31:continue
                handrail(m,(a[0],max(38.737,a[1])),(b[0],max(38.737,b[1])))
            handrail(m,(-126.,38.746),(29.88,38.746))
            for j,x in enumerate(np.arange(-115.,19.,11.288)):
                bank(m,floor,x,72.11,pi,4)
                pot(m,floor,x+2.528,72.,1.012,3.581,True)
                m.box((x,72.,3.36),(6.541,2.841,.107),'IN_frame')
                for s in (-1,1):
                    pillar(m,floor,x+s*2.965,73.175,3.362,.087,'IN_frame')
                for k in range(8):
                    m.box((x,70.663+k*.377,3.462),(6.726,.066,.092),'IN_oak')
            floor.action(2.21,74.39,'眺望海港','info',note='沿露台望向維港。下到一樓可經行人天橋走往七號碼頭。')
        counter_lift(m,floor,lift,i,-18.87,50.68)
        m.done()
        if i<4:
            for batch in range(2):
                m=room(w,i,'harbour tenancies '+str(batch+1))
                for j in range(6):
                    number=j+batch*6
                    retail(m,floor,number,-100.41+number*10.687,68.871,10.651,0.,(number+2*i)%6)
                m.done()
    return levels

def western(w,o):
    # The survey-owned Hong Kong station passage and the mall landing share the two ends.
    a=(-104.6,-41.055);b=(-100.857,30.084)
    g=LineString((a,b)).buffer(2.299,cap_style='flat')
    fl=Floor(o,'MCW','香港站西橋','L1',9.875,g)
    m=room(w,1,'west covered bridge / structural span',LINK)
    c=(b[0]-a[0])/math.dist(a,b);s=(b[1]-a[1])/math.dist(a,b)
    yaw=atan2(s,c);length=math.dist(a,b)
    def p(u,v,z=0.):return (a[0]+c*u-s*v,a[1]+s*u+c*v,z)
    m.extrude(g,-.443,-.005,'IN_aluminium','IN_paving')
    for side in [-1,1]:
        lateral(m,p(0,side*2.05)[:2],p(length,side*2.05)[:2],-.476,.42,.508,'IN_frame')
        lateral(m,p(0,side*2.21)[:2],p(length,side*2.21)[:2],.027,.083,.083,'IN_bronze')
        # Independent metal cap, posts, glass, and louvres. One side overhangs the road.
        for strip in (1.083,1.147,2.892,3.011):
            lateral(m,p(0.,2.254*side)[:2],p(length,2.254*side)[:2],strip,.085,.058,'IN_aluminium')
        for j in range(48):
            u0=length*j/48;u1=length*(j+1)/48
            k=side*2.241
            m.quad(p(u0,k,.021),p(u1,k,.021),p(u1,k,2.98),p(u0,k,2.98),'IN_crystal')
            m.box(p(u0,k,1.51),(.073,.091,3.051),'IN_aluminium',yaw)
            if j%4==0:
                m.box(p(u0,side*2.159,1.521),(.157,.199,3.22),'IN_cream',yaw)
                m.bar(p(u0,side*2.177,2.297),p(u0,side*1.745,3.05),.081,.088,'IN_bronze')
    for j in range(24):
        u=(j+.5)*length/24
        m.box(p(u,0,3.227),(length/24-.022,4.9,.312),'IN_cream',yaw)
        m.box(p(u,0,3.393),(length/24-.027,4.899,.031),'IN_frame',yaw)
        m.box(p(u,0,3.05),(length/24-.17,.112,.033),'IN_strip',yaw)
        m.box(p(u+length/48,0,.0),(.034,4.55,.012),'IN_bronze',yaw)
    # Landside supports only on existing medians or footways.
    for y in (-31.34,-15.87,0,16.53):
        u=(y-a[1])/s
        ground=4.115 if y>14 or y<-28 else 3.965
        bottom=ground-Z[1]
        m.pipe(p(u,0,bottom),p(u,0,-1.239),.398,'IN_sill',20,.451)
        m.pipe(p(u,0,-1.239),p(u,0,-.501),.45,'IN_sill',16,.923)
        m.box(p(u,0,-.813),(.928,4.495,.554),'IN_aluminium',yaw)
        e,n,_=mxy(*p(u,0))
        o.setdefault('supports',[]).append([e,n,.477,.477,0,'circle'])
    m.done()
    fl.path(a,b,(-100.857,33.195))
    fl.finish()
def east(w,o):
    # Up over the road and back down to the station. The glazing, ceilings, window displays
    # and capitals already in avenue.py and frontage.py are used, never stacked a second time.
    m=room(w,1,'double-height lobby / centre footway',LINK)
    layer=S.union_all([box(50.55,30.775,74.41,34.361),box(73.03,29.862,96.51,42.544)])
    layer=layer.difference(box(88.25,29.75,91.75,33.548))
    m.extrude(layer,-.341,0,'IN_champagne','IN_paving')
    handrail(m,(50.73,30.781),(73.03,30.781));handrail(m,(50.73,34.311),(73.03,34.311))
    lateral(m,(50.55,30.765),(73.,30.765),-.161,.074,.07,'IN_strip')
    lateral(m,(50.55,34.37),(73.,34.37),-.161,.074,.07,'IN_strip')
    for y in (31.234,33.879):
        lateral(m,(50.73,y),(73.,y),.005,.049,.01,'IN_bronze')
    fl=Floor(o,'MCE','國金東廊','L1',9.88,layer)
    for a,b in [((73.051,29.893),(88.244,29.893)),((91.778,29.893),(96.472,29.893)),
                ((73.05,42.5),(96.431,42.5)),((96.422,29.914),(96.422,36.49)),((96.422,40.112),(96.422,42.5))]:
        pane(m,fl,a,b,3.453,'IN_crystal','IN_mullion',1.541)
    m.box((84.76,36.435,3.624),(23.576,13.127,.289),'IN_cream')
    for x in [75.11,81.33,86.97,93.52]:
        m.box((x,36.24,3.45),(.145,11.84,.067),'IN_strip')
    for x in (78.23,92.832):
        bank(m,fl,x,41.668,pi,3)
        pot(m,fl,x+1.657,41.582,.468,1.592)
    fl.path((50.72,32.675),(78.23,32.59),(85.336,34.789),(90.,34.778))
    fl.path((84.,34.599),(87.23,38.3),(96.48,38.3))
    fl.finish()
    m.done()
    # Walkable lane between the display plinths and the centre partition.
    alignment=box(87.878,-36.052,92.028,25.454)
    middle=Floor(o,'MCB','民祥街東橋','L1',10.934,alignment)
    middle.path((90.,-36.05),(90.,25.45))
    middle.finish()
    def ramp(code,a,b,width):
        xa,ya,za=a;xb,yb,zb=b
        m=obj('IFC / '+code,w,LINK)
        spline(m,(xa,ya),(xb,yb),za-.137,zb-.137,width,.266,'IN_paving')
        ang=atan2(yb-ya,xb-xa);s=sin(ang);c=cos(ang)
        for side in (-1,1):
            def pos(u,h):
                return (xa+(xb-xa)*u-s*side*width*.48,ya+(yb-ya)*u+c*side*width*.48,za+(zb-za)*u+h)
            for j in range(7):
                u=j/7;v=(j+1)/7
                m.quad(pos(u,.038),pos(v,.038),pos(v,1.052),pos(u,1.052),'IN_glass')
                m.pipe(pos(u,0.),pos(u,1.067),.031,'IN_aluminium',7)
            m.bar(pos(0.,1.075),pos(1.,1.075),.077,.077,'IN_bronze')
            m.bar(pos(0.,.11),pos(1.,.11),.107,.187,'IN_champagne')
        m.done()
        way(o,code,a,b,width-.271,'民祥街天橋','L1',kind='ramp')
        route(o,a,b)
    ramp('WESTERN_LIP',(90.,33.549,9.88),(90.,25.439,10.934),3.506)
    ramp('STATION_LIP',(90.,-36.037,10.934),(94.003,-46.742,9.88),3.366)
    ramp('YARDS_LIP',(96.32,38.30,9.88),(107.48,38.30,11.012),3.518)
    route(o,(90.,34.111,9.88),(90.,33.549,9.88),(90.,25.439,10.934),(90.,-36.037,10.934),(94.003,-46.742,9.88))

def furnish_mall(w,o):
    o['source']={'building':'3428516348P20050905','levels':'https://ifc.com.hk/en/mall/floorplan/',
    'publicWayIds':[364280155,1374946179,1145065719,1145065720,728925102],
    'credits':'© OpenStreetMap contributors · ODbL 1.0. Hong Kong Lands Department, 3D Map.',
    'design':'Original fitted spaces. Bridge approaches, atrium, shop fronts, geometry, retail and lift operations are approximations, not tenant data.'}
    levels=halls(w,o)
    street,one,two,three,four=levels
    flight(w,street,one,(-10.522,24.924),(-9.89,32.89),2.02,'MC_ESC_01','stair')
    route(o,(-10.545,21.02,4.115),(-10.522,24.924,4.115),(-9.89,32.89,9.88),(-9.89,35.52,9.88))
    for i,(lower,upper) in enumerate(zip(levels,levels[1:])):
        # The moving belts are optional. Standard walking up and down works even at rest.
        for a,b,key,t in [((-57.447,48.659),(-43.553,48.659),'A',1.592),
                          ((-43.553,50.61),(-57.447,50.61),'B',1.592),
                          ((-57.447,55.965),(-43.553,55.965),'C',2.496),
                          ((2.515,48.586),(16.485,48.586),'E',2.495),
                          ((-93.768,47.737),(-83.132,47.737),'W',2.178)]:
            flight(w,lower,upper,a,b,t,'AT_'+str(i)+key,'escalator' if key in ('A','B') else 'stair')
        if i:
            lower.path((-60.01,48.659),(-60.01,39.882),(-40.33,39.882),(-40.33,48.659))
    for fl in levels:
        fl.path((-18.87,49.066),(-18.87,41.64),(-35.21,41.64),(-38.1,43.13),(-38.1,48.68),(-42.497,48.68))
        fl.path((19.744,46.8),(19.744,65.479),(6.46,65.479),(-12.306,65.479))
        fl.finish()
    western(w,o);east(w,o)
    print('IFC MALL',o.get('shops'),len(o['floors']),len(o['slopes']),len(o['paths']),w.nf,flush=True)

def mall_to_pier(rooms):
    """Public route from HUD 'mall' to the pre-paid P7 upper turnstile.
    Run after both room packages are built. All coordinates are in zone(e,n,z).
    The ticket machine is the fourth last point. No walk surface is added here.
    """
    m=rooms['ifc_mall']['paths'];p=rooms['pier_links']['paths']
    def A(u,v,h=9.88):return xyz(mxy(u,v,h))
    def B(u,v,z=7.65):return xyz(pxy(u,v,z-4.10))
    def near(a,b):return math.dist(a,b)<.004
    assert near(m[7][0],A(-10.545,21.02,4.115)) and near(m[7][2],A(-9.89,32.89))
    assert near(m[3][2],A(-6.15,34.4)) and near(m[42][0],A(50.72,32.675))
    assert near(m[43][1],A(87.23,38.3)) and near(m[47][0],A(96.32,38.3))
    assert near(m[47][-1],p[5][0]) and near(p[14][-1],B(5.2,-34.433))
    join=next(j for j,t in enumerate(p[14]) if near(t,p[5][-1]))
    tail=p[14][join+1:]
    assert near(tail[-4],B(5.2,-60.485,8.129)) and near(tail[-3],B(5.2,-39.749))
    mouth=next(s for s in rooms['pier_links']['slopes'] if s['id']=='LP-7ED')
    assert near(mouth['to'],tail[-3])
    # The last stair nose has a short run-out. The east doorway overlaps
    # the wide approach for 310 mm, before the central clock-chamber guard.
    points=[A(-10.545,18.611,4.124),*m[7][:3],A(-9.89,34.398),*m[3][2:],
            *m[42][:3],m[43][1],*m[47],*p[5][1:],*tail[:-3],mouth['from'],
            B(5.2,-40.911,7.6768),*tail[-3:],B(3.36,-33.14),B(3.36,-26.2),
            B(3.208,-22.87),B(1.45,-22.87),B(.05,-18.),B(0.,-15.529)]
    # A short east seam has two almost identical points. Keep both only
    # where a grade changes or where the player must turn.
    return [v for j,v in enumerate(points) if not j or math.dist(points[j-1],v)>.065]
