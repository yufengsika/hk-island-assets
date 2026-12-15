"""Harbour approaches. Same HK1980 offsets, mPD and road centre lines as city.
Kerbs follow the union of surface carriageways. Architectural treatment and street
furniture inferred, not a survey of temporary works. No camera-facing geometry.
"""
from avenue import *
from shapely.geometry import LineString as Line, Point, Polygon, box
from collections import Counter
from math import ceil
import shapely as S
qg='20 民耀街 / Streetscape'
garden='21 海濱 / Gardens'
arc='22 碼頭連接大樓 / Galleria'
east='23 海濱三號 / Terraces'
Q=4.106
Z=3.964
rng=Random(20360423)
table([('Basalt','534e49',.52,.04,0,1,'stone'),('Limestone','b1ae9e',.566,.03,0,1,'stone'),
 ('PaleKerb','c3bcb1',.54,.028,0,1,'stone'),('Joint','413e38',.72,.06),
 ('ShadowSeam','212c32',.52,.056),('Stanchion','444947',.335,.64),
 ('Frosted','8db4bb',.265,.22,0,.56,'glass'),('ShopWindow','658d86',.122,.15,0,.195,'glass'),
 ('AtriumBlue','325961',.17,.25,0,.35,'glass'),('Nacre','e1dfcf',.366,.26),
 ('Alu','a5a9a6',.27,.73),('Oak','956340',.39,.064,0,1,'wood'),('LimeWash','e9e1c8',.61,.015,0,1,'stone'),
 ('InkBlue','162b36',.42,.18),('SunShade','706354',.508,.38),('Quartz','d2d6d3',.274,.25),
 ('Ochre','edc255',.432,.051),('Grit','777169',.735,.06,0,1,'stone'),('Silica','918e87',.52,.02,0,1,'tiles'),
 ('Silt','827968',.705,.06,0,1,'earth'),('LowShrub','334922',.733,.016,0,1,'leaf'),
 ('Socket','f0e7ce',.278,.26,.23),('YellowLine','eead2d',.52,.04,0,1,'roadpaint'),
 ('Enamel','e9e8e2',.212,.12),('Peacock','14584f',.24,.185),('LampWarm','fdd697',.27,.04,.85)])
def uv(x,y):return mxy(x,y)[:2]
def uvrect(a,b,c,d):return Polygon([uv(a,b),uv(c,b),uv(c,d),uv(a,d)])
def trans(o,a,x,y):return (o[0]+x*cos(a)-y*sin(a),o[1]+x*sin(a)+y*cos(a))
def birail(m,L,z=Q):
    # Local x follows the edge, y is on the planted side.
    span=L/max(1,round(L/2.22))
    for i in range(round(L/span)+1):
        x=i*span
        m.pipe((x,0,z),(x,0,z+1.08),.032,'Stanchion',8)
        m.box((x,0,z+.069),(.11,.091,.138),'Iron')
        if i>0:
            n=max(2,round(span/.161))
            for j in range(1,n):m.box((x-span*j/n,0,z+.579),(.016,.02,.829),'Stanchion')
    for h,k,d in ((1.066,'Steel',.028),(.991,'Stanchion',.024),(.17,'Stanchion',.022)):
        m.pipe((0,0,z+h),(L,0,z+h),d,k,8)
def streetlight(m,x,y,z,rot,double=True,ht=10.7):
    # Swept neck and tapered shell, convex lens, split collar, service hatch.
    def p(l,b,t):return (*trans((x,y),rot,l,b),z+t)
    shaft=[(0,.166),(.058,.163),(.115,.143),(.63,.136),(.7,.11),(ht-.42,.075),(ht+.083,.072)]
    for (a,r),(b,s) in zip(shaft,shaft[1:]):m.pipe(p(0,0,a),p(0,0,b),r,'Iron' if b<.16 else 'Steel',12,s,False)
    for h,r in ((.125,.146),(.68,.13),(ht-.24,.089),(ht-.065,.093),(ht+.075,.082)):m.pipe(p(0,0,h),p(0,0,h+.046),r,'Alu',12)
    m.box(p(0,-.108,.392),(.106,.052,.311),'Armour',rot)
    for t in [.274,.516]:m.pipe(p(0,-.132,t),p(0,-.138,t),.009,'Clad',6)
    for v in ([-1,1] if double else [1]):
        pts=[(.007,ht-.193,.068),(.24,ht-.081,.062),(1.34,ht+.112,.049),(2.43,ht+.194,.041),(3.01,ht+.214,.043)]
        for (l,t,r),(b,h,s) in zip(pts,pts[1:]):m.pipe(p(v*l,0,t),p(v*b,0,h),r,'Steel',10,s,False)
        def oval(t,l,a,b,depth,k):
            top=p(v*l,0,t+depth*.55);bottom=p(v*l,0,t-depth*.45)
            for i in range(20):
                s=i*pi*.1
                def e(u,H,R):return p(v*l+R*a*cos(u),R*b*sin(u),H)
                j=e(s,t,1);n=e(s+pi*.1,t,1)
                r=e(s,t-.048,.94);q=e(s+pi*.1,t-.048,.94)
                m.tri(j,n,top,k);m.quad(j,r,q,n,'Armour');m.tri(q,r,bottom,'Socket')
        oval(ht+.228,3.25,.562,.242,.226,'Alu')
        oval(ht+.151,3.34,.349,.177,.099,'LampWarm')
        m.box(p(v*2.871,0,ht+.205),(.217,.151,.134),'Iron',rot)
def street_mesh(world,geo,marks):
    # The taxi's scripted curve is also checked for obstacle clearance as a swept strip.
    spine=Line([uv(110,10),uv(117.13,13.69),uv(120.27,19.39),uv(122.04,27.49),
        (42.55,-36.435),(68.68,6.),(82.073,27.402),(89.517,39.65),(104.8,72.493),(115.988,98.19),
        (122.11,113.14),(121.21,122.268),(121.678,132.083),(125.518,140.975),(135.172,145.279),(144.665,144.51),
        (154.268,137.82),(160.362,134.311),(168.286,131.344),(177.219,127.631)])
    working=Polygon([(11,-53),(28,-73),(224,-84),(299,93),(268,118),(174,167),(84,196),(32,185),(-45,94)])
    basin=working.difference(uvrect(-180,-57,110.99,23.49))
    ids=[];drives=[];sm=[]
    for kind,w,h,name,pts,i in geo:
        if h>=1 or kind in ('footway','path','steps','pedestrian','cycleway'):continue
        line=Line(pts)
        if line.distance(basin)>16:continue
        broad=line.buffer(w/2+.037,quad_segs=6)
        drives.append(broad)
        if name in ('Man Yiu Street','Man Kwong Street','Man Po Street','Finance Street','Yiu Sing Street'):ids.append(broad)
        if kind=='service':sm.append(broad)
    drives.extend([uvrect(109,-16,141.4,15.25),spine.buffer(2.34,quad_segs=5)])
    # The roundabout carriageway is continuous even at breaks in source ways.
    ring=Point(138.1,127.95)
    drives.append(ring.buffer(21.556,quad_segs=32).difference(ring.buffer(12.84,quad_segs=32)))
    lanes=S.union_all(drives).buffer(1.22,quad_segs=4).buffer(-1.22,quad_segs=4).simplify(.041)
    major=S.union_all(ids).buffer(.32,quad_segs=4)
    grounds=basin.difference(lanes)
    apron=S.union_all([Polygon(p) for n,b,t,p in json.loads((OUT/'footprints.json').read_text()) if b<=6.5 and len(p)>=3 and Polygon(p).is_valid])
    plots=grounds.difference(apron.buffer(-.15)).buffer(-.425,quad_segs=3).buffer(.423,quad_segs=3).simplify(.05)
    m=world.mesh('Continuous asphalt • expanded junctions and taxi bay',qg)
    m.panel(lanes.intersection(basin),3.946,'Road');m.done()
    m=world.mesh('Raised pedestrian realm • cut for roads and station',qg)
    m.extrude(plots,3.87,Q,'Grit','Silica',False);m.done()
    marks['paths']=[]
    for g in parts(plots):
        if g.area>.5:marks['paths'].append([np.round(np.asarray(r.coords)[:-1],3).tolist() for r in [g.exterior,*g.interiors]])
    stats=Counter()
    near=spine.buffer(40)
    # Construct continuous painted offsets from the complete kerb. Cutting
    # straight bars independently at a bend leaves gaps on every outside turn.
    m=world.mesh('Double yellow · paired continuous returns',qg)
    swath=lanes.intersection(near).intersection(major.buffer(.892,quad_segs=6))
    for width in (.501,.746):
        stripe=plots.buffer(width+.058,quad_segs=7).difference(plots.buffer(width-.058,quad_segs=7))
        linework=stripe.intersection(swath).buffer(0)
        m.panel(linework,3.979,'YellowLine')
    m.done()
    for j,g in enumerate(parts(plots)):
        if g.area<.87:continue
        lines=g.boundary.intersection(lanes.buffer(.15,quad_segs=3)).intersection(near)
        m=world.mesh('Sand blasted kerb, gutter and gullies %02d'%j,qg)
        for line in S.get_parts(lines):
            if line.geom_type!='LineString' or line.length<.18:continue
            coords=list(line.coords)
            for a,b in zip(coords,coords[1:]):
                t=math.dist(a,b)
                if t<.075:continue
                mid=mul(add(a,b),.5);rot=atan2(b[1]-a[1],b[0]-a[0])
                s=1 if g.covers(Point(trans(mid,rot,0,.06))) else -1
                def p(x,y,z):return (*trans(a,rot,x,s*y),z)
                main=major.distance(Point(mid))<.64
                # Inset drainage joints are geometry, outside of driving envelope.
                m.bar(p(0,-.194,3.955),p(t,-.194,3.955),.297,.011,'Grit')
                n=max(1,round(t/1.08))
                for i in range(n):
                    u=i*t/n;v=(i+1)*t/n
                    m.bar(p(u,.059,4.035),p(v-.009,.059,4.035),.227,.166,'PaleKerb' if i%4 else 'Limestone')
                    m.bar(p(u,-.051,4.096),p(v-.009,-.051,4.096),.027,.025,'PaleKerb')
                    if n>6 and i%13==4:
                        x=(u+v)*.5
                        m.box(p(x,-.204,3.968),(.684,.274,.019),'Iron',rot)
                        for w in range(13):m.box(p(x-.283+.047*w,-.209,3.98),(.018,.234,.009),'Steel',rot)
                        stats['grates']+=1
                    stats['kerbs']+=1
                if t>8.18 and main and 5<mid[1]<150 and spine.distance(Point(mid))<24:
                    a1=p(.46,.34,0);b1=p(t-.46,.34,0)
                    if g.buffer(.1).covers(Line([a1[:2],b1[:2]])) and abs(mid[0]-171)>13:
                        r=world.mesh('Rail • %03d'%stats['rail'],qg,a1,rot)
                        birail(r,t-.92);r.done();stats['rail']+=1
            if len(m.v)>50000:m.chunksubmit()
        m.done()
    marks['civil']={k:int(v) for k,v in stats.items()}
    return plots,spine,lanes

def add_softscape(world,plots,spine,marks,lanes):
    # Real leaf meshes generated in planting.py. Keep the trunk a safe distance from the kerb.
    trees=[];bush=[];block=[];ppl=[]
    marks.update({'canopy':trees,'shrub':bush,'obstacles':block,'walkers':ppl})
    D=plots.buffer(-.6)
    def candidate(p):return D.covers(Point(p)) and spine.distance(Point(p))>2.7
    def place(x,y,rot=angle,kind='broad',h=8.15,r=3.51,well=True):
        if not candidate((x,y)) or any(hypot(a-x,b-y)<4.37 for a,b,*_ in trees):return False
        m=world.mesh('Garden • %02d'%len(trees),garden,(x,y,0),rot)
        if well:
            m.box((0,0,4.294),(1.806,1.533,.408),'Basalt')
            m.box((0,0,4.523),(1.856,1.581,.096),'PaleKerb')
            m.box((0,0,4.58),(1.67,1.413,.031),'Earth')
            for s in [-1,1]:
                m.box((s*.674,0,4.306),(.012,1.542,.329),'Joint')
                m.box((0,s*.781,4.19),(1.801,.027,.06),'Armour')
            bush.append([x,y,1.77,1.42,4.56,.536,rot,True])
            block.append([x,y,.93,.81,rot])
            z=4.575
        else:
            m.pipe((0,0,Q-.01),(0,0,Q+.014),.635,'Earth',16)
            for t in [.252,.437,.601]:
                m.ring((0,0,Q+.018),(0,0,1),t,.016,'Iron',20,4)
            for i in range(20):
                a=i*tau/20
                m.bar((.226*cos(a),.226*sin(a),Q+.02),(.602*cos(a),.602*sin(a),Q+.02),.019,.019,'Iron')
            block.append([x,y,.23,.23,0])
            z=Q+.026
        m.done()
        trees.append([x,y,z,h,r,kind]);return True
    # IFC forecourt, central reservation and the opposite side of Man Yiu.
    for i,v in enumerate([23,30.18,46.03,60,70,80,89,99,108,145,154,164,180,189,198,206]):
        f=max(0,v-132);u=117.85-.139*f
        for sign in [0,1,-1,2,-2,3]:
            if place(*uv(u-sign*.76,v),angle+pi/2+min(.155,f*.0031),'broad',7.26+i%3*.78,2.83+.33*(i%4)):break
    # Three retained trees form a short allée south of the covered
    # crossing at v=38.30. Preserve all curb, root and plot checks below.
    for i,v in enumerate(np.arange(22.,214.,8.32)):
        if i<3:v=(19.31,25.407,31.42)[i]
        if 105<v<142:continue
        f=max(0,v-121.)
        for k in [0,1,2,3,4,5]:
            p=uv(145.92-.105*f+.86*k,v)
            if place(*p,angle+pi/2,'palm' if i%4 else 'broad',7.49+i%3*.819,2.575+.373*(i%3),False):break
    # Retain individual planting beds where the two carriageways diverge.
    m=world.mesh('Split median • edging and lamp bases',garden)
    ls=0
    for i,v in enumerate(np.arange(18.,207.,4.)):
        if 108<v<141:continue
        t=max(0,v-134)
        possible=[]
        for u in np.arange(125.-.132*t,133.-.094*t,.21):
            x,y=uv(u,v)
            if D.covers(Point(x,y)) and D.covers(Point(uv(u,v+1.72))) and D.covers(Point(uv(u,v-1.72))) and spine.distance(Point(x,y))>3.415:possible.append(u)
        if not possible:continue
        u=np.median(possible);x,y=uv(u,v);rot=angle+pi/2+min(.122,t*.0025);d=max(.466,min(1.542,max(possible)-min(possible)+.467))
        m.box((x,y,4.228),(3.987,d+.042,.248),'PaleKerb',rot)
        m.box((x,y,4.352),(3.91,d-.081,.103),'Earth',rot)
        m.box((x,y,4.525),(3.947,d*.77,.369),'LowShrub',rot)
        bush.append([x,y,3.97,min(d,.891),4.418,.634,rot,i%5>=2])
        block.append([x,y,1.97,d*.5,rot])
        if i%7==2:
            streetlight(m,x,y,4.297,rot-pi/2);ls+=1
        elif i%3==1 and d>.76:trees.append([x,y,4.373,6.483+.37*(i%5),2.32,'palm'])
    m.done()
    m=world.mesh('Twin swept arms • station and Man Yiu',qg)
    marks['objects'][:]=[q for q in marks['objects'] if q[0]!='TR_StreetLamp']
    for u in (-121,-87,-51,-17,17,49,72,105):
        streetlight(m,*uv(u,0),4.167,angle+pi/2,True,10.45);ls+=1
    for x,y,a in [(64,37,-.51),(93,58,-.41),(132,89,2.66),(106,100,-.37),(125,152,-1.71),(147,151,-2.13),(160,123,1.2),(200,110,1.2),(83,150,1.2)]:
        for v in [0,1,-1,2,-2,3,-3,4,-4,6,-6,7]:
            p=trans((x,y),a,v,0)
            if candidate(p) and lanes.distance(Point(p))<2 and not any(math.dist(p,t[:2])<2.36 for t in trees):
                streetlight(m,*p,Q,a,False,8.86)
                block.append([*p,.16,.16,0]);ls+=1;break
    m.done()
    # The planted centre, circular granite walls, sloping crown and concentric shell joints.
    c=(138.1,127.95);m=world.mesh('Man Kwong Street • central island',garden,(*c,0))
    for r,z,h,k in [(12.67,3.92,.213,'PaleKerb'),(12.28,Q,.23,'Basalt'),(12.14,4.33,.127,'PaleKerb'),(12.04,4.442,.042,'Earth'),
                     (11.92,4.481,.122,'Grass'),(8.73,4.586,.363,'Green'),(6.53,4.95,.31,'Canopy')]:
        m.pipe((0,0,z),(0,0,z+h),r,k,72,r-.22 if k in ('Green','Canopy') else r)
    for i in range(20):
        a=i*tau/20;t=a+.5*pi;p=trans(c,a,10.18,0)
        bush.append([*p,3.318,1.72,4.56,.874,t,True])
        if i%5==1:trees.append([*trans(c,a,5,0),5.20,6.15+i%3,2.36,'palm'])
        if i%2==0:
            for r in (11.595,):
                u,v=r*cos(a),r*sin(a)
                m.pipe((u,v,4.561),(u,v,5.912),.038,'Steel',8)
                m.box((u,v,5.65),(1.177,.061,.591),'Black',t)
                for off in [-.277,.261]:
                    for side in (-1,1):
                        def arr(x,z):return (*trans((u,v),t,x+off,-.036),z+5.65)
                        m.bar(arr(-.106,.251*side),arr(.106,0),.018,.112,'Stripes')
    m.done();block.append([*c,11.93,11.93,0,'circle'])
    trees.append([*c,5.257,9.66,4.12,'broad'])
    for i,(x,y) in enumerate([(40,64),(51,54),(65,46),(79,42),(78,61),(68,72),(55,82),(44,91),(84,96),(76,106),(85,125),(94,139),
        (109,137),(111,144),(140,155),(132,162),(121,165),(111,168),(98,171),(160,142),(157,158),(166,167),(174,169),(201,155),(211,152),(228,145),
        (55,144),(66,137),(84,130),(93,124),(161,83),(154,68),(145,56),(135,44),(135,22),(144,7),(158,-4),(177,-18)]):
        place(x,y,pierR,'palm' if i%5==3 else 'broad',5.972+i%5*.79,2.57+.294*(i%5),i%4==3)
    marks['civil'].update(trees=len(trees),beds=len(bush),lamps=ls)
def crosswalk(m,x,y,a,width,length):
    def p(u,v):return (*trans((x,y),a,u,v),3.983)
    for t in np.arange(-width*.5+.419,width*.5-.18,1.157):
        m.bar(p(-length*.49,t),p(length*.49,t),.495,.008,'YellowLine')
    m.bar(p(-length*.5-1.46,-width*.5),p(-length*.5-1.46,width*.5),.344,.008,'CurbMark')
def stripes(world,plots,marks):
    m=world.mesh('Man Yiu • pedestrian crossings and signal heads',qg)
    for u,v,w in [(123.24,24.7,6.49),(136.65,24.7,12.95),(122.7,110,6.68),(134.45,109.8,12.8),(120.49,143,6.68),(133.29,143,12.42)]:
        crosswalk(m,*uv(u,v),angle+pi/2+(0 if v<120 else .098),w,4.)
    for u,v,dr in [(118.97,23,0),(144.8,26,pi),(118.41,107.,0),(143.03,111.36,pi),(115.47,144.27,0),(141.21,145.14,pi)]:
        if not plots.buffer(-.16).contains(Point(uv(u,v))):continue
        marks['objects'].append(['TR_TrafficLight',u,v,Q,pi/2+dr])
        marks['obstacles'].append([*uv(u,v),.18,.18,0])
    for u,v,r in [(116.99,36,0),(143.32,74,pi),(114.61,157,0),(99,210,-.15)]:
        if plots.contains(Point(uv(u,v))):marks['objects'].append(['TR_RoadSign',u,v,Q,pi/2+r])
    m.done()

def arcade(world,marks):
    # Footprint 3467216382 spans x=-14.5…112.05 and y=-77.48…-60.47
    # in pier coordinates. Open both ends of the transfer path under the upper gallery.
    footprints=json.loads((OUT/'footprints.json').read_text())
    record=next(item for item in footprints if str(item[0])=='3467216382')
    assert abs(record[2]-18.)<.16
    R=pierR
    def make(n):return world.mesh(n,arc,(*pier0[:2],0),R,csuid=str(record[0]))
    m=make('Measured upper gallery and cut-through arcade')
    hull=Polygon([trans((0,0),-R,x-pier0[0],y-pier0[1]) for x,y in record[-1]])
    # Real openings for the two end stair cores and the east linear stair.
    # Shared geometry also removes them from the public 1F walk surface.
    from pier_links import gallery_voids
    void=gallery_voids()
    m.extrude(hull.difference(void),7.54,8.129,'Limestone','WalkGrey')
    def trimmed(a,b,z,w,h,k,pipe=False):
        # Clip the actual beam web, trays and pipes as well as the slab.
        cut=Line((a,b)).difference(void.buffer(w*.505,join_style=2))
        for e in S.get_parts(cut):
            if e.geom_type!='LineString' or e.length<.066:continue
            p,q=[(*pt,z) for pt in (e.coords[0],e.coords[-1])]
            if pipe:m.pipe(p,q,w/2,k,9)
            else:m.bar(p,q,w,h,k)
    m.extrude(hull,12.676,13.095,'Alu','Paver')
    m.extrude(hull.buffer(.31,join_style=2),17.369,17.837,'Nacre','Roof')
    m.extrude(hull.difference(hull.buffer(-.18,join_style=2)),17.837,18.,'Quartz')
    m.extrude(hull,3.887,4.11,'Grit','Paver',False)
    # Bore-through arcade, exposed column drums and flared capitals.
    for i in range(18):
        x=-13.236+i*7.283
        for y in [-76.56,-61.41]:
            if -4.5<x<5.95:continue
            for z,h,r,r2,k in [(4.09,.145,.57,.54,'Basalt'),(4.235,.318,.512,.413,'Limestone'),(4.553,2.05,.399,.399,'LimeWash'),(6.603,.76,.399,.76,'LimeWash'),(7.363,.18,.76,.77,'PaleKerb')]:
                m.pipe((x,y,z),(x,y,z+h),r,k,16,r2)
            for z in (4.582,6.527):
                m.pipe((x,y,z),(x,y,z+.044),.414,'Steel',16)
            marks['obstacles'].append([*pxy(x,y)[:2],.453,.453,R,'circle'])
        trimmed((x,-76.7985),(x,-60.5615),7.424,.621,.288,'Nacre')
        for y in (-74.981,-62.845):
            trimmed((x+.72,y-1.3365),(x+.72,y+1.3365),7.322,.135,.106,'LampWarm')
        for z in (8.13,13.095):
            m.pipe((x,-69.11,z),(x,-69.11,z+4.58),.34,'Nacre',12)
            m.box((x+1.336,-69.11,z+4.18),(.115,11.861,.11),'LampWarm' if i%3 else 'Fluor')
    # Full clear width of public route is 9.7 m. Reserve other central bays as well.
    for y in (-75.76,-61.963):
        for z in (7.172,7.289):
            trimmed((-14.12,y),(111.678,y),z,.158,.158,'Steel',True)
        for x in np.arange(-13.25,111.4,2.625):
            if not void.intersects(Point(x,y).buffer(.196)):
                m.box((x,y,7.321),(.048,.382,.435),'Iron')
    def obstacle(a,b,c,d):
        marks['obstacles'].append([*pxy((a+c)*.5,(b+d)*.5)[:2],(c-a)*.5,(d-b)*.5,R])
    # First-depth shops, built as double frontages with shelving and visible return walls.
    for x0,x1 in [(-14.15,-11.687),(6.56,19.31),(30.5,41.35),(53.25,59.22),(69.55,89.32),(99.21,104.52)]:
        center=(x0+x1)*.5;L=x1-x0
        obstacle(x0,-73.8,x1,-64.3)
        m.box((center,-69.,5.852),(L,.33,3.492),'Oak')
        for x in (x0,x1):m.box((x,-69.052,5.803),(.281,9.5,3.499),'Limestone')
        for y,d in [(-73.8,1),(-64.31,-1)]:
            m.box((center,y,7.04),(L+.031,.302,.677),'Peacock')
            m.box((center,y,6.728),(L+.025,.32,.04),'AmberTrim')
            m.quad((x0,y,4.225),(x1,y,4.225),(x1,y,6.728),(x0,y,6.728),'ShopWindow')
            for x in np.linspace(x0,x1,max(3,round(L/1.28))):
                m.box((x,y,5.517),(.067,.109,2.767),'Alu')
                m.box((x-.062,y+.123*d,6.437),(.057,.546,.037),'LampWarm')
            for j,x in enumerate(np.arange(x0+.91,x1-.6,1.772)):
                m.box((x,y+d*1.677,4.585),(1.58,.527,.943),'Oak' if j%2 else 'LimeWash')
                m.box((x,y+d*1.686,5.064),(1.662,.586,.052),'Sand')
                for u in range(4):
                    h=rng.uniform(.13,.42)
                    m.box((x-.532+u*.347,y+d*1.627,5.081+h*.5),(.243,.251,h),rng.choice(['Paper','Dress','Stripes','Bronze']))
    m.done()
    for a,b,y,d in [(-14.44,34.97,-60.508,-1),(-14.44,34.97,-77.217,1),(34.97,62.56,-60.553,-1),(34.97,62.56,-77.37,1),(62.56,112.,-60.61,-1),(62.56,112.,-77.411,1)]:
        L=b-a;w=L/round(L/1.536)
        m=make(('Pier side' if d<0 else 'Taxi side')+' • point fixed facade %.1f'%a)
        for z,h in [(8.128,4.548),(13.096,4.264)]:
            for i in range(round(L/w)):
                x=a+i*w
                if z<9. and ((d<0 and (-6.48<x+.5*w<6.48 or 91.5<x+.5*w<104.98)) or (d>0 and abs(x+.5*w-25.14)<3.2)):continue
                k='AtriumBlue' if (i//5)%3==0 else 'ShopWindow'
                m.quad((x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h),k)
                m.box((x,y-.052*d,z+h*.5),(.074,.193,h),'Alu')
                for zs in (.342,1.13,h-.776):
                    m.box((x+.5*w,y-.044*d,z+zs),(w,.109,.052),'Alu')
                if i%5==1:
                    m.box((x,y-.177*d,z+h*.5),(.148,.468,h+.264),'Nacre')
                    if i%3:m.bar((x,y,z+h-1.49),(x,y-1.802*d,z+h-.086),.089,.118,'Steel')
                # Ceiling baffles and the second glass plane inside the gallery.
                if z>12 and i%7 not in (0,4):
                    m.box((x+w*.5,y+3.952*d,z+1.871),(w,.132,3.674),'Transom' if i%5!=1 else 'Oak')
                    m.box((x+w*.5,y+2.994*d,z+3.448),(w*.88,.151,.072),'LampWarm')
        for z in (7.872,12.854,17.57):
            m.box(((a+b)*.5,y-.117*d,z),(L,.284,.363),'Enamel')
            m.box(((a+b)*.5,y-.135*d,z-.191),(L,.31,.061),'ShadowSeam')
        for j,x in enumerate(np.arange(a,b-.21,2.05)):
            L1=min(b-x,2.05)
            m.box((x+L1*.5,y-.857*d,12.786),(L1-.02,1.97,.046),'Frosted')
            m.box((x,y-.857*d,12.844),(.108,1.932,.15),'Alu')
        m.done()
    m=make('Stair cores at west end and transfer signs')
    for x in (-14.53,112.09):
        for y in np.arange(-77.23,-60.74,1.521):
            m.box((x,y+.759,12.913),(.099,1.486,9.586),'CoolGlass')
            m.box((x,y,12.913),(.349,.117,9.621),'Nacre')
        for z in (8.,9.38,11.477,12.83,14.43,15.79,17.56):
            m.box((x,-68.892,z),(.392,16.64,.122),'Alu')
    for x in (.6,24.77,47.4,94.2):
        for y in (-75.39,-61.25):
            m.box((x,y,6.674),(5.781,.17,.743),'PierGreen')
            for dx in (-2.24,2.24):
                m.box((x+dx,y,7.196),(.033,.031,.736),'Steel')
                for s in (-1,1):m.bar((x+dx+.201*s,y-.091,6.662),(x+dx,y-.091,6.862),.027,.069,'White')
                m.box((x+dx,y-.091,6.696),(.06,.02,.39),'White')
    m.done()
    # Remove collision-only upper shell. Obstacles are the new columns / shop footprints.
    marks['porous']=[str(record[0])]

def dress(world,geo):
    a=OUT/'avenue.json';marks=json.loads(a.read_text())
    plots,spine,lanes=street_mesh(world,geo,marks)
    add_softscape(world,plots,spine,marks,lanes)
    stripes(world,plots,marks)
    arcade(world,marks)
    from yards import enrich
    from harbourwheel import structure
    enrich(world,marks,plots,spine)
    structure(world,marks)
    import public_piers
    public_piers.build(world,marks)
    import western_aprons
    western_aprons.build(world,marks)
    from wayfinding import signwork
    signwork(world,marks)
    from interchange import furnish
    furnish(world,marks,geo,plots,spine,lanes)
    from exchange_floor import furnish_exchange
    furnish_exchange(world,marks,geo)
    from wheelpark import dress_park
    dress_park(world,marks,geo)
    from west_quay import furnish_west
    furnish_west(world,marks,geo)
    from open_shelters import furnish_open
    furnish_open(world,marks,geo)
    from concourse import placements
    placements(marks)
    marks['civil']['minTreeCentre']=round(min(spine.distance(Point(x,y)) for x,y,*_ in marks['canopy']),3)
    print('QUAYS',{k:v for k,v in marks['civil'].items() if not isinstance(v,dict)},len(marks['paths']),'pavements',len(marks['obstacles']),'solids',flush=True)
    a.write_text(json.dumps(marks,ensure_ascii=False,separators=(',',':')))
