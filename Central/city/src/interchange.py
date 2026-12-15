"""Ground-level Central Piers interchange and Man Yiu forecourt.

HK1980 / local metres, z in mPD. The station aisles, kerbs and drop-off are
derived from the project's OSM linework. Pavilion detailing, granite joints,
planting beds and furniture are interpretations, not surveyed installations.

Street references (photograph metadata only, not used as textures)
https://commons.wikimedia.org/wiki/File:Central_Ferry_Pier_CTB_H1_H2_and_H2K_bus_regulator_room_23-11-2024.jpg
https://commons.wikimedia.org/wiki/File:Central(Star_Ferry)_CTB_bus_route_guide_23-11-2024.jpg
https://commons.wikimedia.org/wiki/Category:Central_Ferry_Piers_Bus_Terminus
https://commons.wikimedia.org/wiki/Category:Views_from_footbridge_in_Man_Yiu_Street

OSM ways (c) OpenStreetMap contributors, https://www.openstreetmap.org/copyright
The shared wayfinding module reads Noto Sans CJK HK outlines under SIL OFL 1.1.
"""
from collections import Counter
from math import pi, sin, cos, atan2, hypot
import shapely as S
from shapely.geometry import Point, LineString, Polygon, box
from meshkit import table, mxy, angle, parts
from quays import Q, trans, uvrect
from wayfinding import _Type, _Face, _bus_mark, SHELL, INK

LAYER = '26 中環碼頭 / Interchange'
PAVE = 3.959
table([
    ('PTI slab A','747674',.69,.025,0,1,'asphalt'),
    ('PTI slab B','686c6d',.67,.034,0,1,'asphalt'),
    ('PTI traffic','ddd8c6',.51,.01,0,1,'roadpaint'),
    ('PTI brass','bf9967',.34,.58),
    ('PTI yellow','e2b045',.449,.097,0,1,'roadpaint'),
    ('PTI kerb','c6c2b3',.536,.016,0,1,'stone'),
    ('PTI edge','796e62',.618,.03,0,1,'stone'),
    ('PTI basalt','4c5456',.584,.062,0,1,'stone'),
    ('PTI body','16484b',.343,.315),
    ('PTI blue','243f56',.281,.493),
    ('PTI timber','925b38',.53,.055,0,1,'wood'),
    ('PTI steel','8a9291',.378,.617),
    ('PTI opaque','d5d3c7',.452,.425),
    ('PTI glass','5f878a',.147,.273,0,.35,'glass'),
    ('PTI clay','bd5832',.377,.234),
    ('PTI strip','f6e9cc',.311,.056,1.12),
])


def _rect(x,y,r,w,d):
    return Polygon([trans((x,y),r,a*w*.5,b*d*.5)
                    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])


def _segments(path):
    for a,b in zip(path,path[1:]):
        dx,dy = b[0]-a[0],b[1]-a[1]
        yield hypot(dx,dy), a, atan2(dy,dx)


class _Site:
    """Reserve hard ground before adding a single post, including at reruns
    with different placement candidates in yards.bus_terminus()."""
    def __init__(self,world,marks,geo,plots,spine,lanes,font):
        self.world,self.marks,self.font = world,marks,font
        self.plots,self.spine,self.lanes = plots,spine,lanes
        self.stats,self.roads,self.busy = Counter(),{},[]
        self.trees = marks['canopy']
        self.old_bays = []
        self.hard = []
        self.access = []
        self.count = world.nf
        self.obstacle_count = len(marks['obstacles'])
        district = box(3,-48,158,197)
        for kind,w,h,name,path,key in geo:
            line = LineString(path)
            if not line.intersects(district):
                continue
            if h > .95:
                # Exclude the alignment of elevated footbridge supports.
                if kind in ('footway','path','pedestrian','steps'):
                    self.hard.append(line.buffer(w*.5+.46,quad_segs=3))
                continue
            if kind in ('footway','path','steps','cycleway','pedestrian'):
                self.access.append(line.buffer(w*.5+.364,quad_segs=3))
            self.roads[key] = (path,w)
        for row in marks['obstacles']:
            x,y,w,h,r,*t = row
            if abs(h-.768)<1e-4 and 4.72<w<13.07:
                self.old_bays.append((x,y,r,w/.495))
                # Keep the back edge and boarding face open as well.
                self.hard.append(_rect(x,y,r,w*2.04+.24,2.835))
            elif t==['circle']:
                self.hard.append(Point(x,y).buffer(w,quad_segs=5))
            else:
                self.hard.append(_rect(x,y,r,2*w,2*h))
        for contour in marks.get('newWalls',()):
            self.hard.append(Polygon(contour))
        for x,y,z,h,r,kind in self.trees:
            self.hard.append(Point(x,y).buffer(.734,quad_segs=5))
        # The through-route to the footbridges and all zebra approaches are
        # protected, including gaps not yet joined up in the OSM network.
        self.access.extend([
            LineString([mxy(u,v)[:2] for u,v in [(112.99,50),(112.3,91),(111.15,109.39)]]).buffer(1.525),
            uvrect(105,106.69,121,113.12),uvrect(102,139.44,120,146.03),
            uvrect(116.99,55.2,120,103.5),uvrect(111.73,149,116.49,180),
            spine.buffer(2.81,quad_segs=4),
        ])
        self.solids = S.STRtree(self.hard)
        self.walk = S.STRtree(self.access)
        S.prepare(plots)

    def open(self,g,pad=.35,overhead=False):
        ext = g.buffer(pad,quad_segs=3) if pad else g
        if not self.plots.contains(ext):
            return False
        if len(self.solids.query(ext,predicate='intersects')):
            return False
        if not overhead and len(self.walk.query(ext,predicate='intersects')):
            return False
        if any(ext.intersects(b) for b in self.busy):
            return False
        return True

    def anchor(self,x,y,r,w,d,round_post=False):
        # Collisions correspond to actual hardscape, never to the roof.
        row = [x,y,w*.5,d*.5,r]
        if round_post:
            row.append('circle')
        self.marks['obstacles'].append(row)
        self.busy.append(_rect(x,y,r,w,d))

    def part(self,name,x,y,r,z=Q):
        return self.world.mesh(name,LAYER,(x,y,z),r,source='Central PTI · OSM alignment and original fittings')


class _RoadFace(_Face):
    def point(self,x,z,lift):
        # In a driver's frame the positive reading direction is local X.
        return (z*1.44,-x,PAVE+lift)


def _bus_lanes(site):
    # Longest uninterrupted section on each one-way concrete boarding lane.
    # New lane finishes stop short of the turning pockets and crosswalks.
    for key in (253371799,448169071,428478100,107039673,107039678,32511505,253363010):
        if key not in site.roads:
            continue
        path,width = site.roads[key]
        length,a,r = max(_segments(path),key=lambda t:t[0])
        L = length-4.5
        if L<10:
            continue
        W = min(width-.21,3.48)
        x,y = trans(a,r,length*.5,0.)
        g = _rect(x,y,r,L,W)
        if not site.lanes.covers(g):
            continue
        m = site.part('巴士月台 · concrete bay '+str(key),x,y,r,0)
        count = round(L/3.88)
        dx = L/count
        for j in range(count):
            u = -L*.5+(j+.5)*dx
            m.box((u,0,PAVE-.008),(dx-.021,W,.016),'PTI slab A' if (j+key)%4 else 'PTI slab B')
            if j:
                m.box((u-dx*.5,0,PAVE-.0006),(.018,W,.004),'Mastic')
            for side in (-1,1):
                # Narrow pale slab arris, black seal and drainage channel.
                m.box((u,side*(W*.5-.071),PAVE+.002),(dx-.023,.113,.005),'PTI basalt')
                if j%3==1 and side==1:
                    v = W*.5-.179
                    m.box((u,v,PAVE+.006),(.605,.277,.013),'Iron')
                    for slot in range(12):
                        m.box((u-.257+slot*.047,v,PAVE+.014),(.015,.231,.006),'PTI steel')
        f = _RoadFace(m,site.font,0)
        track = min(14.68,L-6.1)
        if track>9.2:
            for side in (-1,1):
                for j in range(7):
                    u = ((j+.5)/7-.5)*track
                    m.box((u,side*(W*.5-.339),PAVE+.006),(track/7*.56,.096,.008),'PTI yellow')
            for u in (-track*.5,track*.5):
                m.box((u,0,PAVE+.006),(.121,W-.61,.008),'PTI yellow')
            f.line('巴士站',0.,1.21,.614,2.08,'PTI yellow',.076,.011)
            f.line('BUS',0.,.026,.608,1.626,'PTI yellow',.064,.011)
            f.line('STOP',0.,-1.174,.573,1.96,'PTI yellow',.037,.011)
        if L>=18:
            q = -L*.5+1.95
            m.box((q-.44,0,PAVE+.005),(1.97,.172,.008),'PTI traffic')
            m.tri((q+.29,-.489,PAVE+.012),(q+1.43,0,PAVE+.012),(q+.29,.489,PAVE+.012),'PTI traffic')
        m.done()
        site.stats['concreteBusLanes']+=1


def _bridgewalk(site):
    # OSM 1151656642 runs beside the terminus, from east to west. Keep all
    # support drums on the landside, 2.40 m off its centre. Service-side
    # transfer remains open for the full span under a 3.16 m soffit.
    if 1151656642 not in site.roads:
        return
    path,w = site.roads[1151656642]
    L,a,r = max(_segments(path),key=lambda t:t[0])
    if cos(r)<0:
        a=trans(a,r,L,0)
        r+=pi
    n=max(1, int((L-2.)/5.62))
    pitch=(L-2.)/n
    positions=[]
    for i in range(n+1):
        point=trans(a,r,1.+pitch*i,-2.40)
        pole=Point(point).buffer(.244,quad_segs=5)
        positions.append(point if site.open(pole,.177) else None)
    used=set()
    above=[]
    for i,(u,v) in enumerate(zip(positions,positions[1:])):
        if not u or not v:
            continue
        x,y=trans(u,r,pitch*.5,1.73)
        roof=_rect(x,y,r,pitch-.012,4.09)
        if not site.open(roof,.054,True):
            continue
        if any(roof.distance(Point(a,b))<diam*.81 for a,b,_,_,diam,_ in site.trees):
            continue
        used.update((i,i+1))
        above.append(roof)
        m=site.part('集散連廊 · canopy %02d'%(i+1),*u,r)
        # A folded roof slopes back to the gutter, clear channel next to post.
        for j in range(8):
            h=(j+.5)*pitch/8.
            colour='PTI glass' if (j in (2,3) and i%3==1) else ('PTI opaque' if j%2 else 'Alu')
            m.box((h,1.73,3.77),(pitch/8-.014,4.013,.057),colour,roll=.061)
            m.bar((j*pitch/8.,-.285,3.674),(j*pitch/8.,3.745,3.921),.033,.071,'PTI steel')
        for b,h in ((-.287,3.607),(3.751,3.853)):
            m.box((pitch*.5,b,h),(pitch,.13,.284),'PTI body')
            m.box((pitch*.5,b,h-.106),(pitch-.018,.152,.026),'PTI brass')
            m.box((pitch*.5,b,h+.138),(pitch,.155,.036),'PTI steel')
        for b in (.489,1.773,3.186):
            z=3.591+.061*(b-1.73)
            m.box((pitch*.5,b,z),(pitch,.097,.141),'PTI opaque')
            if b>1.:
                m.box((pitch*.5,b,z-.087),(pitch*.621,.109,.046),'PTI strip')
        m.box((pitch*.5,-.16,3.514),(pitch,.224,.126),'PTI steel')
        m.done()
        site.stats['shelteredPathMetres']+=round(pitch,2)
    site.busy.extend(above)
    if above:
        panel=min(above,key=lambda g:g.centroid.distance(Point(trans(a,r,L*.5,1.73))))
        origin=trans((panel.centroid.x,panel.centroid.y),r,0,2.154)
        m=site.part('中環碼頭 · interchange nameplate',*origin,r)
        m.box((0,0,3.578),(4.861,.132,.572),'PTI steel')
        m.box((0,.067,3.578),(4.804,.027,.525),'PTI body')
        for side in (-1,1):
            m.box((side*2.268,-.105,3.8),(.082,.152,.087),'PTI steel')
            m.box((side*2.097,.084,3.578),(.014,.013,.459),'PTI brass')
        f=_Face(m,site.font,.081,-1)
        f.line('中環碼頭巴士總站',.124,3.669,.198,2.661,SHELL,.107)
        f.line('Central Ferry Piers Bus Terminus',.124,3.448,.119,3.108,SHELL,.015)
        _bus_mark(f,-1.778,3.572,.376,SHELL,'PTI body')
        m.done()
    for i in sorted(used):
        x,y=positions[i]
        m=site.part('集散連廊 · portal %02d'%(i+1),x,y,r)
        for a,b,rad,tag in ((.0,.112,.229,'PTI basalt'),(.112,.28,.155,'PTI steel'),
                            (.28,3.432,.116,'PTI body'),(3.427,3.53,.142,'PTI steel')):
            m.pipe((0,0,a),(0,0,b),rad,tag,14)
        for t in (.301,1.218,1.357,2.393,3.21):
            m.pipe((0,0,t),(0,0,t+.046),.124,'PTI brass' if t<2 else 'PTI steel',12)
        m.bar((0,-.286,3.427),(0,3.727,3.681),.158,.212,'PTI body')
        m.bar((0,0,2.482),(0,2.616,3.59),.128,.146,'PTI body')
        m.pipe((0,-.164,.089),(0,-.164,3.488),.043,'PTI steel',9)
        for h in (.29,1.45,2.61):
            m.box((0,-.158,h),(.102,.142,.035),'Steel')
        m.done()
        site.anchor(x,y,r,.488,.488,True)


def _bench(m,length,rise,side):
    # Five individual slats, two side returns, lower rail and steel arm loops.
    for j in range(5):
        m.box((0,side*(.0+.091*j),rise),(length,.079,.057),'PTI timber')
    for x in (-length*.401,length*.401):
        m.box((x,side*.174,rise-.054),(.076,.524,.053),'PTI steel')
        m.box((x,side*.227,rise*.445),(.111,.144,rise-.072),'PTI basalt')
        m.box((x,side*.227,.031),(.213,.286,.062),'PTI steel')
        for j in (0,.36):
            m.pipe((x,j*side,rise),(x,j*side,rise+.239),.019,'PTI steel',8)
        m.pipe((x,0,rise+.239),(x,side*.36,rise+.239),.019,'PTI steel',8)
    m.box((0,side*.186,rise-.135),(length*.846,.113,.072),'Iron')


def _garden(site,x,y,r,w,d,kind,tag,seat=True,colour=False):
    apron=.676 if seat else 0.
    centre=trans((x,y),r,0,-apron*.5)
    whole=_rect(*centre,r,w+.136,d+apron+.106)
    if not site.open(whole,.468):
        return False
    if any(hypot(x-a,y-b)<max(4.97,rad+2.15) for a,b,_,_,rad,_ in site.trees):
        return False
    m=site.part(tag+' · stone garden',x,y,r)
    # Recessed plinth, radiused masonry, separate coping, lip and soil level.
    radius=min(.701,d*.4)
    core=box(-w*.5+radius,-d*.5+radius,w*.5-radius,d*.5-radius)
    def loop(add):
        return core.buffer(radius+add,quad_segs=5)
    m.extrude(loop(-.093),.0,.113,'PTI basalt')
    m.extrude(loop(-.042),.113,.433,'PTI edge')
    m.extrude(loop(.0).difference(loop(-.201)),.432,.532,'PTI kerb')
    m.extrude(loop(-.202),.432,.469,'Earth')
    for sx in (-1,1):
        for j in range(1,int(w/1.2)):
            v=(j/int(w/1.2)-.5)*w
            if abs(v)<w*.5-radius:
                m.box((v,sx*(d*.5-.098),.531),(.011,.201,.005),'PTI basalt')
                m.box((v,sx*(d*.5-.042),.273),(.011,.007,.312),'PTI basalt')
    if seat:
        first=len(m.v)
        _bench(m,min(3.25,w-1.17),.468,-1)
        for j in range(first,len(m.v)):
            a,b,c=m.v[j]
            m.v[j]=(a,b-d*.5-.126,c)
    m.done()
    site.anchor(*centre,r,w,d+apron)
    site.stats['plantedSeats' if seat else 'treeBeds']+=1
    shade=(kind=='broad')
    site.trees.append([x,y,Q+.469,8.35 if shade else 7.26,3.11 if shade else 2.44,kind])
    site.marks['shrub'].append([x,y,w-.738,d-.619,Q+.465,.61 if colour else .479,r,colour])
    return True


def _booth(site):
    # Camera near 22°17'12.35"N, 114°09'38.18"E facing WSW. Fit a small
    # staff room by the path, snapping the approximate position to clear land.
    orientation=-.367
    options=[]
    for i in range(-9,10):
        for j in range(-6,6):
            x,y=134.82+i*.656,177.79+j*.587
            options.append((hypot(x-134.82,y-177.79),x,y))
    point=None
    for _,x,y in sorted(options):
        if site.open(_rect(x,y,orientation,4.32,2.85),.343):
            point=(x,y)
            break
    if point is None:
        return
    x,y=point
    m=site.part('調度 · staff cabin and duty counter',x,y,orientation)
    m.box((0,0,.059),(3.784,2.262,.121),'PTI basalt')
    m.box((0,0,.157),(3.631,2.113,.086),'PTI kerb')
    m.box((0,0,.198),(3.554,2.054,.021),'WalkGrey')
    # Framework. Separate panes, edge seals and rails on all four elevations.
    for section in range(4):
        r=section*pi*.5
        w,d=((3.53,2.038) if not section%2 else (2.038,3.53))
        n=4 if not section%2 else 2
        bay=w/n
        def element(u,v,z,a,b,c,k):
            m.box((*trans((0,0),r,u,-d*.5+v),z),(a,b,c),k,r)
        for j in range(n+1):
            t=-w*.5+j*bay
            element(t,.0,1.449,.063,.084,2.51,'PTI steel')
            if j==n:
                continue
            a=t+bay*.5
            door=section==1 and j==1
            shutter=section==2 or section==3 and j==0
            element(a,.0,.654,bay-.062,.044,.899,'PTI body' if not door else 'PTI blue')
            element(a,-.024,.27,bay-.063,.018,.103,'PTI steel')
            if shutter:
                element(a,.014,1.702,bay-.061,.049,1.198,'PTI opaque')
                if section==3 or j==0:
                    element(a,-.026,1.71,bay-.148,.066,.848,'Iron')
                    for k in range(14):
                        element(a,-.075,1.335+k*.058,bay-.188,.076,.028,'PTI steel')
            else:
                element(a,.0,1.715,bay-.062,.019,1.207,'PTI glass')
                element(a,-.003,1.719,.032,.032,1.204,'PTI steel')
                element(a-.031,-.005,1.715,.012,.025,1.204,'Seal')
                element(a,-.012,2.085,bay-.059,.074,.035,'PTI steel')
                for v in (-1,1):
                    element(a+v*.059,-.032,1.54,.016,.034,.136,'Chrome')
            if door:
                element(a-.29,-.079,1.133,.037,.112,.289,'Chrome')
            if section==0 and j in (1,2):
                element(a,-.109,1.066,bay-.003,.346,.057,'Alloy')
        for z,h,t in ((1.126,.056,'PTI steel'),(2.32,.073,'PTI steel'),(2.512,.322,'PTI body')):
            element(0,-.007,z,w+.039,.085,h,t)
    # Workbench, a swivelling monitor, paperwork and a recessed ceiling light.
    m.box((-.26,-.711,1.043),(2.668,.6,.057),'PTI timber')
    m.box((-.659,-.621,1.203),(.061,.075,.321),'Iron')
    m.box((-.659,-.606,1.385),(.556,.062,.352),'WF Graphite',yaw=.26)
    m.box((-.659,-.615,1.375),(.151,.106,.114),'Iron',yaw=.26)
    for i in range(3):
        m.box((.461+.011*i,-.715,1.076+i*.016),(.29,.222,.016),'WF Paper',yaw=i*.114)
    m.box((0,0,2.693),(4.188,2.696,.121),'PTI opaque')
    m.box((0,-.218,2.608),(1.25,.152,.064),'PTI strip')
    for i in range(12):
        m.box((-1.931+i*.351,0,2.773),(.031,2.68,.062),'PTI steel')
    for s in (-1,1):
        m.box((0,s*1.335,2.74),(4.218,.062,.184),'PTI steel')
        m.box((s*2.074,0,2.745),(.082,2.676,.155),'PTI body')
        m.pipe((s*1.829,.971,.06),(s*1.829,.971,2.643),.036,'PTI steel',10)
        m.box((s*1.829,.971,.127),(.109,.099,.115),'Iron')
    f=_Face(m,site.font,-1.071)
    f.line('站長室',-.587,2.514,.154,.871,SHELL,.111)
    f.line('Bus Regulator',.546,2.514,.128,1.241,SHELL,.024)
    rear=_Face(m,site.font,1.071,-1)
    rear.line('中環碼頭',0,2.516,.156,1.277,SHELL,.128)
    m.done()
    site.anchor(x,y,orientation,3.81,2.445)
    site.busy.append(_rect(x,y,orientation,4.308,2.813))
    site.marks['dispatchOffice']=[round(x,3),round(y,3),Q,orientation]
    site.stats['dispatchOffice']+=1


def _rail(m,span):
    n=max(1,round(span/1.67))
    for j in range(n+1):
        t=span*(j/n-.5)
        m.pipe((t,0,.002),(t,0,.061),.079,'PTI steel',9)
        m.pipe((t,0,.047),(t,0,1.016),.033,'PTI body',9)
        for h in (.134,.876):
            m.pipe((t,0,h),(t,0,h+.046),.037,'PTI steel',9)
    for h,k,d in ((1.01,'PTI steel',.031),(.634,'PTI body',.023),(.212,'PTI body',.022)):
        m.pipe((-span*.5,0,h),(span*.5,0,h),d,k,8)
    for u in (-1,1):
        m.pipe((u*span*.5,0,1.01),(u*(span*.5-.173),0,1.01),.032,'PTI yellow',8)


def _bin(site,x,y,r):
    p=Point(x,y).buffer(.313,quad_segs=6)
    if not site.open(p,.497):
        return False
    m=site.part('街角 · domed litter bin',x,y,r)
    # HK street-side cast shell. The front remains open under the cap.
    for a,b,ra,rb,k in ((0,.063,.241,.255,'Iron'),(.064,.684,.255,.296,'PTI clay'),
                        (.677,.689,.298,.3,'Iron'),(.689,.746,.298,.297,'PTI clay'),
                        (.746,.768,.296,.298,'PTI steel'),(.762,.947,.257,.242,'Black'),
                        (.947,.979,.302,.304,'PTI clay'),(.979,1.061,.305,.271,'PTI clay'),
                        (1.061,1.138,.271,.166,'PTI clay'),(1.138,1.158,.166,.079,'PTI clay')):
        m.pipe((0,0,a),(0,0,b),ra,k,20,rb)
    for j in (-1,1):
        m.box((j*.269,0,.856),(.051,.182,.212),'PTI clay')
        m.pipe((j*.27,0,.783),(j*.27,0,.926),.036,'PTI clay',9)
    m.box((0,-.283,.557),(.12,.017,.145),'PTI opaque')
    m.box((0,-.293,.542),(.062,.009,.061),'PTI body')
    m.box((0,-.293,.592),(.087,.009,.008),'PTI body')
    m.done()
    site.anchor(x,y,r,.619,.619,True)
    site.stats['litterBins']+=1
    return True


def _islands(site):
    # Extend the actual shelter islands with an open boarding face, short
    # queue rails and a tactile warning field. Do not narrow the boarding gap.
    for j,(x,y,r,L) in enumerate(site.old_bays):
        for u in (-.313,.239):
            for sign in (1,-1):
                centre=trans((x,y),r,u*L,sign*1.978)
                w=min(5.81,L*.281)
                if not site.open(_rect(*centre,r,w+.244,.256),.285):
                    continue
                m=site.part('排隊欄 · bay %02d'%j,*centre,r)
                _rail(m,w)
                m.done()
                site.anchor(*centre,r,w+.124,.161)
                site.stats['queueRails']+=1
                break
        for s in (-1,1):
            pt=trans((x,y),r,s*(L*.5+1.13),-.106)
            if _bin(site,*pt,r):
                break
        m=site.part('月台引路帶 · bay %02d'%j,x,y,r)
        for side in (-1,1):
            offset=side*1.38
            area=_rect(*trans((x,y),r,0,offset),r,L,.361)
            if not site.plots.contains(area):
                continue
            pieces=max(9,round(L/.322))
            for i in range(pieces):
                t=L*((i+.5)/pieces-.5)
                m.box((t,offset,.003),(L/pieces-.006,.294,.011),'PTI yellow')
                for v in (-.091,.0,.091):
                    m.box((t,offset+v,.011),(L/pieces-.047,.027,.009),'PTI kerb')
            break
        m.done()


def _guide(site):
    # Near the 2024 route-directory photo, oriented toward its recorded
    # camera azimuth. A second face serves passengers coming off the bus.
    bearing=2.541
    candidates=sorted((hypot(i,j),i,j) for i in range(-7,8) for j in range(-7,8))
    for _,i,j in candidates:
        x,y=125.76+i*.679,166.69+j*.679
        if not site.open(_rect(x,y,bearing,1.403,.387),.512):
            continue
        m=site.part('路線索引 · interchange guide',x,y,bearing)
        for s in (-1,1):
            m.pipe((s*.587,0,0),(s*.587,0,2.37),.041,'PTI steel',10)
            m.box((s*.587,0,.067),(.145,.21,.138),'PTI basalt')
        m.box((0,0,1.523),(1.154,.143,1.604),'PTI steel')
        m.box((0,0,2.487),(1.218,.151,.33),'PTI body')
        m.box((0,0,2.674),(1.341,.317,.068),'PTI opaque')
        for sign in (1,-1):
            f=_Face(m,site.font,-.0758*sign,sign)
            f.plate(0,1.52,1.11,1.558,'WF Paper',.002)
            f.line('中環碼頭',.102,2.535,.093,.847,SHELL,.084)
            f.line('Central Piers',.102,2.405,.076,.828,SHELL,.021)
            _bus_mark(f,-.431,2.467,.216,SHELL,'PTI body')
            f.line('巴士轉乘',0,2.128,.112,.784,INK,.105)
            # Schematic plan of the local vehicle network in site coordinates.
            # Crop the same underlying ways as the drivable ground model.
            window=box(23,73,123,173)
            for poly,w in site.roads.values():
                line=LineString(poly)
                if not line.intersects(window):
                    continue
                segment=line.intersection(window)
                if segment.is_empty or segment.length<1.5:
                    continue
                shape=segment.buffer(min(.82,w*.142),quad_segs=1).intersection(window)
                for part in parts(shape):
                    outline=[((a-73)*.0099,(b-123)*.0099+1.465) for a,b in part.exterior.coords]
                    f.shape(Polygon(outline),'PTI basalt',.007)
            for ox,oy,_,_ in site.old_bays:
                if window.contains(Point(ox,oy)):
                    f.shape(Point((ox-73)*.0099,(oy-123)*.0099+1.465).buffer(.023,quad_segs=4),'WF Oxide',.011)
            f.line('Bus interchange',0,.858,.084,.948,INK,.004)
        m.done()
        site.anchor(x,y,bearing,1.347,.232)
        site.stats['routeGuide']+=1
        return


def _lights(site):
    # Pedestrian-scale path lights between the existing double-arm road masts.
    picks=[(104.14,61.82),(104.02,83.6),(104.22,102.15),
           (47.13,124.92),(87.08,124.76),(67.4,157.),(98.54,152.15),
           (47.98,152.73),(19.1,177.24),(36.1,188.97),(67.89,225.25),
           (102.85,215.14),(92.8,251.25)]
    for i,(u,v) in enumerate(picks):
        for shift in (0,.87,-.87,1.73,-1.73):
            x,y=mxy(u+shift,v)[:2]
            if not site.open(Point(x,y).buffer(.236,quad_segs=5),.75):
                continue
            if any(hypot(x-a,y-b)<diam+.76 for a,b,_,_,diam,_ in site.trees):
                continue
            m=site.part('集散花園 · path light %02d'%i,x,y,angle)
            for a,b,ra,rb,k in [(0,.14,.172,.15,'PTI basalt'),(.14,.275,.114,.096,'PTI body'),
                                (.275,3.768,.083,.05,'PTI body'),(3.69,3.77,.073,.073,'PTI brass'),
                                (3.767,3.96,.111,.251,'PTI body'),(3.96,4.015,.254,.246,'PTI strip'),
                                (4.015,4.229,.241,.302,'PTI glass'),(4.229,4.261,.341,.366,'PTI steel'),
                                (4.261,4.355,.366,.095,'PTI body')]:
                m.pipe((0,0,a),(0,0,b),ra,k,14,rb)
            for k in range(4):
                t=k*pi*.5
                m.bar((cos(t)*.237,sin(t)*.237,3.98),(cos(t)*.304,sin(t)*.304,4.232),
                      .025,.021,'PTI body')
            m.done()
            site.anchor(x,y,angle,.359,.359,True)
            site.stats['gardenLamps']+=1
            break


def _paving(site):
    # Honed panels, sawn shadow joints and contrasting wayfinding bands.
    # All inlay is clipped to actual raised paving, never spread over roads.
    strips=[('落客區 · Man Yiu',101.5,54.32,116.875,104.22,True),
            ('金融街 · Finance',34.06,120.02,107.53,130.85,False),
            ('總站前地 · forecourt',30.53,142.18,106.44,167.81,False),
            ('西面月台 · west approach',12.03,169.08,55.27,200.71,False)]
    for tag,u0,v0,u1,v1,along in strips:
        area=site.plots.intersection(uvrect(u0,v0,u1,v1)).buffer(-.166,quad_segs=3)
        if area.is_empty:
            continue
        m=site.world.mesh(tag+' / paving inlay',LAYER)
        # Courses reflect the granite module in the long dimension. Use
        # centimetres of relief only at the edges of a drainage gully.
        def bed(x1,y1,x2,y2,z,k):
            g=area.intersection(uvrect(x1,y1,x2,y2))
            if not g.is_empty:
                m.panel(g,Q+z,k)
        start,finish=(v0,v1) if along else (u0,u1)
        n=max(1,round((finish-start)/1.383))
        for j in range(1,n):
            t=start+(finish-start)*j/n
            w=.194 if j%5==0 else .016
            rect=(u0,t-w*.5,u1,t+w*.5) if along else (t-w*.5,v0,t+w*.5,v1)
            bed(*rect,.004,'PTI edge' if j%5==0 else 'PTI basalt')
            if j%5==0:
                q=t-.184
                rect=(u0,q-.017,u1,q+.017) if along else (q-.017,v0,q+.017,v1)
                bed(*rect,.004,'PTI basalt')
        start,finish=(u0,u1) if along else (v0,v1)
        n=max(1,round((finish-start)/2.24))
        for j in range(1,n):
            t=start+(finish-start)*j/n
            rect=(t-.009,v0,t+.009,v1) if along else (u0,t-.009,u1,t+.009)
            bed(*rect,.006,'PTI basalt')
        border=area.difference(area.buffer(-.247,quad_segs=3))
        m.panel(border,Q+.007,'PTI kerb')
        rim=area.buffer(-.309,quad_segs=3)
        m.panel(rim.difference(rim.buffer(-.084,quad_segs=3)),Q+.009,'PTI basalt')
        m.done()
        site.stats['pavingSqM']+=round(area.area,1)


def _court(site):
    # The separate drive (148554999) bounds the western side of the island.
    # These placements are in the avenue frame; no fixtures enter the IFC
    # footprint or the continuous Man Yiu pedestrian path to the east.
    if 148554999 in site.roads:
        for i,(u,v,w,d) in enumerate(((107.85,59.93,6.44,2.938),(106.57,71.34,8.641,3.472),
                                     (107.18,82.5,7.351,3.129),(106.6,95.1,9.644,3.673))):
            for shift in (0.,-.82,.82,1.59,-1.61):
                x,y=mxy(u,v+shift)[:2]
                if _garden(site,x,y,angle+pi*.5,w,d,'broad','民耀街 %02d'%i,True,i!=2):
                    break
        # Bollards hug the internal drop-off kerb. The ends of the two
        # pedestrian connections and the swept car path remain clear.
        path,_=site.roads[148554999]
        L,st,t=max((v for v in _segments(path) if abs(sin(v[2]-angle))>.901),
                   key=lambda p:p[0],default=(0,None,0))
        if 22<L<43:
            for j in range(1,int(L/2.677)):
                if j in (4,5,10):
                    continue
                u,v=trans(st,t,j*2.677,-2.52 if sin(t-angle)>0 else 2.52)
                if not site.open(Point(u,v).buffer(.144,quad_segs=4),.319):
                    continue
                m=site.part('落客區 · steel bollard %02d'%j,u,v,t)
                for a,b,d,k in ((0,.083,.139,'PTI basalt'),(.083,.168,.102,'Iron'),
                                (.168,.822,.089,'PTI steel'),(.822,.873,.091,'PTI yellow'),
                                (.873,.947,.09,'PTI steel'),(.947,.962,.083,'Alloy')):
                    m.pipe((0,0,a),(0,0,b),d,k,12)
                m.done()
                site.anchor(u,v,t,.282,.282,True)
                site.stats['bollards']+=1
    # Man Po frontage, Finance Street and the tapered landside ends of the
    # bus islands. A single candidate may slide along its kerb, never across.
    beds=[
        # u, v, axis, length, depth, integral seat, tree form
        (38.82,125.61,.021,10.62,2.84,True,'broad'),
        (56.72,125.91,.021,9.91,2.98,True,'palm'),
        (74.59,124.77,.021,9.673,2.8,True,'broad'),
        (87.35,124.55,.016,6.94,2.32,False,'palm'),
        (45.61,148.91,-.046,11.29,3.34,True,'broad'),
        (62.71,148.44,-.044,9.88,3.531,True,'broad'),
        (77.34,147.93,-.046,8.578,3.103,True,'palm'),
        (91.99,155.41,-.027,10.83,3.185,True,'broad'),
        (103.41,154.273,pi*.5-.06,7.85,2.42,True,'palm'),
        (35.21,176.973,-.024,9.425,2.363,False,'broad'),
        (49.33,186.124,-.032,7.114,2.48,False,'palm'),
        (50.68,196.828,-.034,7.871,2.623,False,'broad'),
        (16.09,184.01,1.698,7.7,2.752,False,'palm'),
        (82.84,225.12,.166,6.635,2.477,False,'palm'),
        (54.98,240.12,.174,6.73,2.341,False,'broad'),
        (96.44,248.49,.165,5.604,2.352,False,'palm'),
    ]
    for i,(u,v,t,w,d,seating,form) in enumerate(beds):
        for slide in (0.,2.1,-2.1,4.3,-4.3):
            x,y=trans(mxy(u,v),angle+t,slide,0.)
            if _garden(site,x,y,angle+t,w,d,form,'總站 %02d'%i,seating,i%3!=0):
                break


def furnish(world,marks,geo,plots,spine,lanes):
    """Call after wayfinding.signwork in quays.dress, before writing avenue.json."""
    book=_Type()
    try:
        site=_Site(world,marks,geo,plots,spine,lanes,book)
        _bus_lanes(site)
        _paving(site)
        _booth(site)
        _guide(site)
        _bridgewalk(site)
        _islands(site)
        _court(site)
        _lights(site)
        site.stats['triangles']=world.nf-site.count
        site.stats['newSolids']=len(marks['obstacles'])-site.obstacle_count
        site.stats['shelteredPathMetres']=round(site.stats['shelteredPathMetres'],2)
        site.stats['pavingSqM']=round(site.stats['pavingSqM'],1)
        marks['interchange']=dict(site.stats)
        print('INTERCHANGE',dict(site.stats),flush=True)
        return dict(site.stats)
    finally:
        book.close()
