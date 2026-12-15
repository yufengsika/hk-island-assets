"""Central harbourfront • observation wheel and the head of Anchor Plaza.

Run after harbourwheel.structure and public_piers.build. The existing rim,
stairs, cabins and the surveyed buildings are retained in their own layers.
Axes and clearances from harbourwheel; local +Y faces the city. Absolute z
is mPD. The ticket booth, tensile fabric and planting are art direction,
not a claim to have measured a temporary commercial layout.

Wheel, ticket office, park   https://www.hkow.hk/legal/weather-arrangements
Queue                        https://www.legco.gov.hk/yr2025/english/bc/bc109/minutes/bc10920250624.pdf
Pavilion                     https://www.hkmaritimemuseum.org/anchor-plaza
Anchor, 7 m, 36 t            https://www.hkmaritimemuseum.org/anchor-plaza-venue-hire
Building lines               HKSAR Lands Department CSUID via project register
Walks                        https://www.openstreetmap.org/copyright
HK glyph outlines            Noto Sans CJK HK, SIL OFL 1.1 via wayfinding
No images, business logos or sound files embedded.
"""
from collections import Counter
from math import atan2, ceil, cos, hypot, pi, sin, tau
import json

import shapely as S
from shapely.affinity import affine_transform, rotate, translate
from shapely.geometry import Point, LineString, Polygon, box

from meshkit import QA, read, table, parts
from survey3d import lookup
from wayfinding import _Type, _Face
from public_piers import _world as pier_world, SPAN

Z, BASE = 4.126, 4.137
GROUP = '27 摩天輪前地 / Observation Wheel Park'
BOOTH_IDS = {'3471716291T20161006', '3472816257T20161006'}
HALL_ID = '3473816292T20251125'
table([
    ('WP vermilion','ab3532',.368,.206,0,1,'',.24),
    ('WP cord','843431',.57,.041), ('WP brass','bb935d',.31,.57),
    ('WP porcelain','ebe8de',.343,.286), ('WP cream','ece3cf',.69,.076),
    ('WP ink','1d3642',.38,.413), ('WP slats','a16442',.453,.07,0,1,'wood'),
    ('WP steel','8e999b',.26,.69), ('WP zinc','b8c2bf',.314,.573),
    ('WP breeze','77a2a5',.146,.198,0,.272,'glass',.41),
    ('WP grey','859497',.455,.088,0,1,'stone'),
    ('WP seams','656b67',.65,.041,0,1,'stone'),
    ('WP paver','b5ad9f',.512,.047,0,1,'tiles',.12),
    ('WP ash','d0c6b4',.61,.042,0,1,'stone'),
    ('WP edge','706c64',.59,.053,0,1,'stone'),
    ('WP sail','e7ddc7',.779,.021), ('WP flax','bda98b',.675,.13),
    ('WP light','f9e4bc',.311,.104,.768),
    ('WP forge','3d4444',.5,.61), ('WP scale','555956',.497,.44),
    ('WP bronze','83593d',.37,.536), ('WP lawn','5d753e',.928,.016,0,1,'earth')
])


def _rect(x,y,w,d,r=0.):
    return translate(rotate(box(-w/2,-d/2,w/2,d/2),r,origin=(0,0),
                            use_radians=True),x,y)


def _buffer(g,d):
    return g.buffer(d,quad_segs=4)


class _Site:
    def __init__(self,world,marks,geo,font):
        self.world,self.marks,self.font = world,marks,font
        wheel = marks['civil']['wheel']
        self.e,self.n,self.r = wheel['e'],wheel['n'],wheel['axis']
        c,s = cos(self.r),sin(self.r)
        self.c,self.s = c,s
        self.inv = [c,s,-s,c,-self.e*c-self.n*s,self.e*s-self.n*c]
        self.stats,self.survey = Counter(),[]
        self.skins,self.busy = [],[]
        self.walks = {}
        # Exclude the entire existing Pier 9/10 boardwalk, not just the
        # registered pier buildings. Preserve the original 35 x 26 m pad.
        apron = Polygon([pier_world(u,v)[:2] for u,v in
                         ((0,-16.42),(SPAN,-16.42),(SPAN,73),(0,73))])
        self.slab = box(-17.5,-13.,17.5,13.)
        hard = [self.to_local(apron)]
        region = box(-72,-77,76,46)
        for kind,w,h,name,path,key in geo:
            if len(path)<2:
                continue
            line = self.to_local(LineString(path))
            if not line.intersects(region):
                continue
            if kind in ('footway','pedestrian','steps','path','cycleway') and h<1:
                # The closed pedestrian area is a perimeter, not a solid.
                self.walks.setdefault(int(key),[]).append(line)
                self.busy.append(_buffer(line,w*.5+.53))
            else:
                hard.append(_buffer(line,w*.5+.69))
        for x,y,u,v,r,*rest in marks['obstacles']:
            if hypot(x-self.e,y-self.n)<124:
                hard.append(self.to_local(_rect(x,y,u*2+.36,v*2+.36,r)))
        for x,y,z,h,r,kind in marks['canopy']:
            if hypot(x-self.e,y-self.n)<119:
                hard.append(_buffer(self.to_local(Point(x,y)),r*.69+.56))
        hard.extend(self.to_local(Polygon(path).buffer(.17)) for path in
                    marks.get('newWalls',[]) if len(path)>2)
        rows = read('build')
        added = QA/'additional_measured_v1.0.json'
        if added.is_file():
            rows.extend(json.loads(added.read_text()))
        detail = lookup()
        for b in rows:
            if not b['p'] or not b['p'][0][0]:
                continue
            u,v = b['p'][0][0][0][:2]
            if abs(u-self.e)>260 or abs(v-self.n)>260:
                continue
            for ring in b['p']:
                if len(ring[0])<3:
                    continue
                for raw in parts(S.make_valid(Polygon(ring[0],ring[1:]))):
                    g = self.to_local(raw)
                    if not region.intersects(g):
                        continue
                    key = b['id']
                    measured = key[:10] in detail
                    hard.append(_buffer(g,.36))
                    if g.distance(Point(0,0))<52:
                        self.survey.append(dict(id=key,b=b['b'],h=b['h'],
                            bounds=[round(t,2) for t in raw.bounds],
                            area=round(g.area,1),hub=bool(g.covers(Point(0,0))),
                            slab=round(self.slab.intersection(g).area,2),
                            surveyMesh=measured))
                    # Keep the stock GIS wall. The liners are only fastened
                    # over the four known generic extrusions, never a 3D scan.
                    if not measured and key in BOOTH_IDS | {HALL_ID,'3473016305T20251125'}:
                        self.skins.append((b,S.orient_polygons(g)))
        # Unmeasured arcade/roof records never become new buildings here.
        # Distinguish them explicitly from the exported meshes in the QA log.
        self.unmeasured = []
        source = QA/'open_structures_v1.0.json'
        if source.is_file():
            for b in json.loads(source.read_text()):
                for ring in b['p']:
                    if len(ring[0])<3:
                        continue
                    g = self.to_local(Polygon(ring[0],ring[1:]).buffer(0))
                    if not g.is_empty and g.distance(Point(0,0))<35:
                        self.unmeasured.append(dict(id=b['id'],area=round(g.area,1),
                            slab=round(g.intersection(self.slab).area,2)))
        r = next(q for i,q in read('coast') if i==2)
        land = self.to_local(Polygon(r[0],r[1:]).buffer(0)).intersection(region)
        self.land = _buffer(land,-1.36).difference(S.union_all(hard))
        self.open = self.land.difference(self.slab)
        self.used = []
        self.dead = S.union_all(self.busy)
        self.apron = None

    def to_local(self,g):
        return affine_transform(g,self.inv)

    def point(self,x,y):
        return self.e+x*self.c-y*self.s,self.n+x*self.s+y*self.c

    def mesh(self,name,x=0,y=0,z=Z,yaw=0,**extras):
        return self.world.mesh(name,GROUP,(*self.point(x,y),z),self.r+yaw,**extras)

    def reserve(self,g):
        if (not self.open.covers(g) or g.intersects(self.dead) or
                any(g.intersects(h) for h in self.used)):
            return False
        self.used.append(g)
        return True

    def block(self,x,y,w,d,r=0.):
        self.marks['obstacles'].append([*self.point(x,y),w/2,d/2,self.r+r])
        self.stats['blockers']+=1

    def path(self,g):
        for p in parts(g.simplify(.04,preserve_topology=True)):
            if p.area>.18:
                self.marks['paths'].append([[[round(t,3) for t in self.point(x,y)]
                    for x,y in list(r.coords)[:-1]] for r in [p.exterior,*p.interiors]])


def _paving(s):
    # OSM's curved approach is the outside edge of the fairground. Leave the
    # rest of the event lawn open; its two long diagonal walking routes survive.
    main = box(-19.76,-16.04,19.76,16.04).buffer(4.94,quad_segs=7)
    room = Polygon([(-22,14),(-17,21),(-10,25),(1,27),(10,24),(19,19),
                    (24,15),(28,15),(31,12),(31,-3),(13,-16),(-15,-16)])
    apron = S.union_all([main,room]).buffer(-1.08).buffer(1.08)
    east = Polygon([(13,-36),(26,-46),(51,-22),(59,-9),(58,3),(45,12),
                    (21,12),(14,-4),(9,-20)])
    deck = S.union_all([apron,east.buffer(1.78),box(-12,-25,6,-17)])
    strips = [_buffer(line,1.253) for k,lines in s.walks.items()
              if k in (323202871,323202870,389896952,447244200,960155308)
              for line in lines]
    paving = S.union_all([deck,*strips]).intersection(s.open)
    paving = _buffer(_buffer(paving,-.19),.184).simplify(.034)
    s.apron = paving
    m = s.mesh('前地 • limestone, fairground threshold and route inlay',z=0.)
    m.extrude(paving,3.91,Z,'WP grey','WP paver',False)
    m.panel(paving.difference(_buffer(paving,-.222)),Z+.003,'WP grey')
    m.panel(_buffer(paving,-.403).difference(_buffer(paving,-.467)),Z+.003,'WP ash')
    bands = []
    for i in range(-7,14):
        a = i*4.58
        bands.append(box(a-.012,-47.5,a+.012,28.8))
    for j in range(-10,7):
        a = j*4.58
        bands.append(box(-25,a-.012,60,a+.012))
    m.panel(S.union_all(bands).intersection(_buffer(paving,-.51)),Z+.002,'WP seams')
    # Curve of stainless channels traversing the wheel forecourt.
    for r in (22.56,24.54,25.12):
        disk = Point(-.11,-.26)
        band = disk.buffer(r,quad_segs=40).difference(disk.buffer(r-.048,quad_segs=40))
        m.panel(band.intersection(paving),Z+.006,'WP brass')
    m.done()
    s.path(paving)
    s.stats['pavingM2'] = round(paving.area)


def _glass_rail(s,m,a,b,z):
    x,y = a
    u,v = b
    length = hypot(u-x,v-y)
    n = max(1,ceil(length/1.55))
    def p(t,h):
        return x+(u-x)*t,y+(v-y)*t,z+h
    for i in range(n+1):
        t = i/n
        m.pipe(p(t,0),p(t,1.075),.03,'WP steel',8)
        m.pipe(p(t,.005),p(t,.079),.057,'WP zinc',8)
        if i:
            j,k = t-1/n+.046/length,t-.046/length
            m.bar(p(j,.56),p(k,.56),.012,.817,'WP breeze')
            for h in (.228,.859):
                for v0 in (j,k):
                    m.box(p(v0,h),(.078,.073,.042),'WP steel')
    m.pipe(p(0,1.073),p(1,1.073),.038,'WP zinc',8)
    m.bar(p(0,.119),p(1,.119),.042,.055,'WP steel')
    s.stats['railPanels'] += n


def _boarding(s):
    # Keep the rotor, lowest cabin, full 6.24 m stair opening and existing
    # canopy. All rails, soffits and end screens meet the original risers.
    for k in (-1,1):
        m = s.mesh('上落客台 • '+('入場' if k>0 else '出口'),z=BASE)
        for side in (-1,1):
            _glass_rail(s,m,(side*3.24,k*9.584),(side*8.864,k*9.584),1.654)
            _glass_rail(s,m,(side*8.825,k*9.499),(side*8.825,k*2.701),1.654)
            _glass_rail(s,m,(side*8.687,k*2.687),(side*1.92,k*2.687),1.654)
            # Vented landing edge, rounded kick strip, recessed service hatch.
            for i in range(12):
                x = side*(3.393+.474*i)
                m.box((x,k*9.701,.873),(.46,.048,1.364),'WP grey')
                if i%6 in (1,2):
                    m.box((x,k*9.73,.883),(.385,.021,.769),'WP ink')
                    for j in range(8):
                        m.box((x,k*9.751,.578+j*.085),(.358,.046,.031),
                              'WP zinc',roll=k*.246)
            for h,d,b in ((1.59,.105,'WP porcelain'),(.241,.122,'WP ink')):
                m.box((side*6.023,k*9.759,h),(5.793,.154,d),b)
            # Side wind screens on the upper landing.
            for j in range(4):
                v = 4.961+j*1.273
                m.box((side*9.014,k*v,3.009),(.018,1.238,2.65),'WP breeze')
                m.box((side*9.014,k*(v-.626),3.008),(.061,.063,2.742),'WP zinc')
        for j in range(10):
            y,z = 9.794+j*.305,1.6415-j*.149
            m.box((0,k*(y+.115),z+.006),(6.208,.062,.012),'WP brass')
            for side in (-1,1):
                x = side*3.067
                m.box((x,k*y,z+.013),(.083,.306,.029),'WP steel')
                if j in (0,3,6,9):
                    m.box((side*2.814,k*(y+.165),z-.073),(.181,.015,.039),'WP light')
        for x in (-3.042,0.,3.042):
            for j in (0,3,6,9):
                y,z = 9.794+j*.305,1.6415-j*.149
                m.pipe((x,k*y,z),(x,k*y,z+.949),.034,'WP steel',9)
                m.box((x,k*y,z+.029),(.154,.139,.056),'WP zinc')
            for h in (.68,.942):
                m.pipe((x,k*9.794,1.6415+h),(x,k*12.539,.3005+h),.034,'WP zinc',9)
                m.pipe((x,k*12.539,.3005+h),(x,k*12.895,.3005+h),.034,'WP zinc',9)
            m.pipe((x,k*12.895,.98),(x,k*12.895,1.245),.034,'WP zinc',8)
        # The canopy has a true fall of 0.119 rad in harbourwheel.py.
        for i in range(-6,7):
            x = 1.379*i
            m.box((x,k*7.188,4.395),(.049,6.108,.067),'WP zinc',roll=k*.119)
            if i%2:
                m.box((x,k*7.288,4.207),(.161,4.372,.078),'WP ink',roll=k*.119)
                m.box((x,k*7.288,4.158),(.106,4.196,.04),'WP light',roll=k*.119)
        m.box((0,k*10.241,4.562),(18.662,.145,.242),'WP porcelain')
        m.box((0,k*10.327,4.617),(18.584,.043,.061),'WP vermilion')
        for side in (-1,1):
            x = side*3.46
            m.bar((x,k*9.512,4.525),(x,k*10.156,4.312),.067,.068,'WP steel')
            m.box((x,k*10.135,4.156),(.056,.053,.557),'WP zinc')
        m.box((0,k*10.149,4.059),(7.24,.164,.686),'WP ink')
        m.box((0,k*10.24,3.751),(7.22,.034,.035),'WP brass')
        face = _Face(m,s.font,k*10.232,-k)
        face.line('登乘處' if k>0 else '出口',-1.374,4.064,.352,2.89,'WP light',.173)
        face.line('BOARDING' if k>0 else 'EXIT',1.18,4.057,.242,3.34,'WP porcelain',.115)
        m.done()
        s.block(0,k*6.13,17.84,7.1)
        s.block(0,k*11.212,6.24,3.07)
        for side in (-1,1):
            s.block(side*10.59,k*7.44,4.49,3.932)
        s.stats['landings'] += 1
        # Keep the uncontrolled public space separate from the gondola pit.
        m = s.mesh('設備護欄 • return '+str(k),z=BASE)
        for y in (-1,1):
            _glass_rail(s,m,(k*14.08,y*10.736),(k*3.274,y*10.736),.14)
            s.block(k*8.677,y*10.736,10.806,.105)
        _glass_rail(s,m,(k*14.08,-10.736),(k*14.08,10.736),.14)
        s.block(k*14.08,0.,.106,21.48)
        m.done()
    s.block(0.,0.,18.04,4.961)
    # Match the existing 4.277 mPD slab. Keep a short level threshold.
    m = s.mesh('台邊 • threshold flares',z=0.)
    for k in (-1,1):
        y0,y1 = k*13,k*14.865
        for x in (-1.704,1.704):
            m.bar((x,y0,4.228),(x,y1,4.08),3.401,.106,'WP ash')
        for x in (-3.39,3.39):
            m.bar((x,y0,4.281),(x,y1,4.136),.04,.017,'WP brass')
    m.done()


def _ticket(s):
    # Fit 3 glazed bays and a staff door between the 323202871 walking arc
    # and the entry stair. Keep the whole overhang inside the free envelope.
    center = None
    for x,y in ((9.61,17.874),(8.58,17.732),(7.671,17.57),(10.01,17.15)):
        if s.reserve(_rect(x,y,9.44,6.187)):
            center = (x,y)
            break
    if center is None:
        return
    a,b = center
    m = s.mesh('摩天輪售票處 • three glazed bays',a,b)
    m.box((0,0,.085),(8.37,3.788,.17),'WP edge')
    m.box((0,0,.189),(8.253,3.669,.084),'WP ash')
    m.box((0,-1.76,1.511),(8.24,.187,2.627),'WP cream')
    m.box((0,1.718,.558),(8.245,.212,.765),'WP vermilion')
    m.box((0,1.839,.812),(8.241,.051,.062),'WP brass')
    for k in (-1,1):
        x = k*4.046
        m.box((x,0,1.568),(.146,3.493,2.734),'WP vermilion')
        for i in range(18):
            m.box((k*4.143,i*.191-1.615,1.578),(.067,.069,2.547),'WP cord')
        m.box((k*3.87,1.729,1.568),(.395,.214,2.765),'WP vermilion')
    m.box((0,-1.869,.582),(8.241,.049,.821),'WP cord')
    m.box((-2.824,-1.89,1.253),(1.128,.067,2.251),'WP ink')
    m.box((-2.824,-1.938,1.257),(1.024,.044,2.173),'WP grey')
    m.box((-2.824,-1.973,1.751),(.754,.04,.735),'Transom')
    m.pipe((-2.475,-2,1.016),(-2.475,-2,1.391),.024,'WP zinc')
    for i in range(4):
        x = -3.594+2.396*i
        m.box((x,1.753,1.79),(.111,.185,1.74),'WP ink')
        m.box((x,1.858,1.787),(.034,.034,1.739),'WP zinc')
    for i in range(3):
        x = (i-1)*2.396
        m.box((x,1.753,1.812),(2.283,.018,1.429),'WP breeze')
        m.box((x,1.847,.949),(2.322,.651,.079),'WP ash')
        m.box((x,1.881,.998),(.505,.432,.019),'WP steel')
        m.box((x,1.908,1.006),(.394,.321,.017),'WP ink')
        for d in (-1,1):
            m.box((x+d*.751,1.749,1.762),(.066,.093,1.582),'WP zinc')
        m.box((x,1.772,1.089),(1.484,.048,.045),'WP zinc')
        m.ring((x,1.781,1.572),(0,1,0),.11,.012,'WP steel',20,6)
        m.pipe((x,1.755,1.572),(x,1.788,1.572),.103,'WP grey',18)
        for j in (-2,-1,0,1,2):
            m.box((x,1.796,1.572+.028*j),(.14-.019*abs(j),.009,.011),'WP ink')
        m.box((x,1.77,2.421),(2.29,.102,.239),'WP ink')
        _Face(m,s.font,1.823,-1).line('%02d'%(i+1),-x,2.424,.142,.508,'WP light',.107)
        m.box((x,.948,.581),(2.295,.602,.705),'WoodDark')
        m.box((x,1.027,.932),(2.39,.84,.057),'WP slats')
        m.pipe((x+.391,1.09,.948),(x+.391,1.09,1.244),.037,'Iron',8)
        m.box((x+.391,1.162,1.299),(.549,.091,.368),'Black',roll=-.168)
        m.box((x-.656,1.139,1.045),(.347,.303,.17),'Iron')
        m.box((x-.656,1.263,1.126),(.261,.041,.019),'WP porcelain')
        m.box((x,-1.65,1.662),(1.885,.089,1.158),'WP ink')
        for j in range(6):
            m.box((x,-1.598,1.294+j*.14),(1.36+.165*(j%3),.028,.046),
                  'WP brass' if not j%3 else 'WP grey')
        for j in range(7):
            m.box((x,-1.881,1.56+.092*j),(1.51,.101,.056),'WP steel',roll=-.37)
    # Continuous, projecting curved-corner eave. Luminaire housings are
    # separate from the diffusers and the internal suspended lights.
    border = box(-3.97,-1.747,3.97,2.376).buffer(.506,quad_segs=6)
    m.extrude(border,2.729,2.884,'WP porcelain')
    m.extrude(_buffer(border,-.066),2.885,3.414,'WP vermilion')
    m.extrude(border,3.415,3.483,'WP porcelain','WP grey')
    m.box((0,1.687,2.627),(8.188,.198,.194),'WP vermilion')
    for x in (-3.634,-1.216,1.216,3.634):
        m.bar((x,1.785,2.153),(x,2.674,2.737),.052,.044,'WP zinc')
    for x in (-2.396,0.,2.396):
        for y in (.252,2.409):
            m.box((x,y,2.705),(1.712,.144,.073),'WP steel')
            m.box((x,y,2.655),(1.641,.114,.031),'WP light')
    face = _Face(m,s.font,2.816,-1)
    face.line('摩天輪售票處',-1.49,3.151,.339,3.649,'WP porcelain',.093,.019,.012)
    face.line('TICKETS',1.652,3.159,.288,2.812,'WP cream',.138,.019,.012)
    _Face(m,s.font,-2.187).line('香港摩天輪',0.,3.151,.312,4.53,'WP porcelain',.112)
    m.done()
    s.block(a,b,8.364,4.351)
    s.stats['ticketBays']+=3
    s.marks['wheelTicket'] = [*s.point(a,b+2.998),Z,s.r+pi]


def _queue(s):
    x0,x1,y0,dy = -14.17,-4.47,14.42,1.845
    y1 = y0+4*dy
    if not s.reserve(box(x0-.661,y0-.55,x1+.61,y1+.86)):
        return
    m = s.mesh('候乘區 • turnbacks and belted stanchions')
    for i in range(5):
        # Every second rail is shorter on the opposite side. The 1.76 m
        # returns, entrance and exit are left open, including in colliders.
        y = y0+i*dy
        a = x0+(1.76 if i in (1,3) else 0.)
        b = x1-(1.76 if i==2 else 0.)
        n = ceil((b-a)/1.994)
        for j in range(n+1):
            x = a+(b-a)*j/n
            m.pipe((x,y,.008),(x,y,.046),.166,'Rubber',12,r2=.158)
            m.pipe((x,y,.045),(x,y,.094),.154,'WP steel',12,r2=.059,cap=False)
            m.pipe((x,y,.088),(x,y,.905),.034,'WP zinc',8)
            m.pipe((x,y,.869),(x,y,.971),.061,'WP ink',10)
            m.pipe((x,y,.967),(x,y,.991),.065,'WP brass',10,r2=.049)
            s.stats['stanchions']+=1
            if j:
                u = x-(b-a)/n
                q = (x+u)*.5
                m.bar((u,y,.915),(q,y,.842),.017,.072,'WP cord')
                m.bar((q,y,.842),(x,y,.915),.017,.072,'WP cord')
                m.bar((u,y,.32),(q,y,.262),.012,.042,'WP cord')
                m.bar((q,y,.262),(x,y,.32),.012,.042,'WP cord')
        s.block((a+b)/2,y,b-a+.116,.129)
    # Continuous side rails with openings at the city- and stair-side ends.
    for x,first,last in ((x0,0,4),(x1,1,3)):
        for j in range(first+1,last):
            y = y0+dy*j
            if (x==x0 and j in (1,3)) or (x==x1 and j==2):
                m.pipe((x,y,.01),(x,y,.063),.161,'Rubber',12,r2=.143)
                m.pipe((x,y,.058),(x,y,.904),.036,'WP zinc',8)
                m.pipe((x,y,.866),(x,y,.965),.062,'WP ink',10)
                s.stats['stanchions']+=1
        y,v = y0+dy*first,y0+dy*last
        for h in (.914,.317):
            m.bar((x,y,h),(x,v,h),.014,.063,'WP cord')
        s.block(x,(y+v)*.5,.098,v-y)
    m.done()
    m = s.mesh('張拉篷 • paired sails, edge cables and pin heads')
    for i in range(3):
        x = x0-.307+(x1-x0+.614)*i*.5
        for j,y in enumerate((y0-.278,y1+.273)):
            h = 3.331+1.046*((i+j)%2)
            m.pipe((x,y,.016),(x,y,.292),.19,'WP ink',12,r2=.164)
            m.pipe((x,y,.198),(x,y,h+.105),.091,'WP porcelain',12,r2=.062)
            m.pipe((x,y,h-.166),(x,y,h-.037),.083,'WP steel',10)
            m.pipe((x,y,h+.082),(x,y,h+.18),.077,'WP brass',10,r2=.057)
            for u in (-1,1):
                m.box((x+u*.079,y,h-.084),(.027,.177,.106),'WP zinc')
            s.block(x,y,.281,.281)
    for b in range(2):
        x = x0-.307+(x1-x0+.614)*b*.5
        def knot(i,j):
            l,q = i/9,j/13
            u = x+l*(x1-x0+.614)*.5
            v = y0-.278+q*(y1-y0+.551)
            u += (1-2*l)*(.11+.281*sin(q*pi))
            v += (1-2*q)*(.119+.237*sin(l*pi))
            h = l+q-2*l*q
            z = 3.229+1.046*(1-h if b else h)-.087*sin(pi*l)*sin(pi*q)
            return u,v,z
        for i in range(9):
            for j in range(13):
                a,c,d,e = knot(i,j),knot(i+1,j),knot(i+1,j+1),knot(i,j+1)
                mat = 'WP flax' if i in (0,8) else 'WP sail'
                m.quad(a,c,d,e,mat)
                m.quad(*[(x1,y1,z1-.015) for x1,y1,z1 in (e,d,c,a)],mat)
                if i in (0,8):
                    m.pipe(a if i==0 else c,e if i==0 else d,.022,'WP steel',6,cap=False)
                if j in (0,12):
                    m.pipe(a if j==0 else e,c if j==0 else d,.022,'WP steel',6,cap=False)
        for i in (0,9):
            for j in (0,13):
                u,v,z1 = knot(i,j)
                m.pipe((u,v,z1),(u+(.11 if i else -.11),v+(.119 if j else -.119),z1),
                       .023,'WP steel',7)
        s.stats['sails']+=1
    m.done()


def _skin(s):
    # The measured 2016 cabinets begin at 5.5 / 5.6 mPD. Supply supports
    # to grade rather than treating a surveyed bottom height as a ground level.
    for b,g in s.skins:
        gid,bottom,top = b['id'],b['b'],b['h']
        hall = gid==HALL_ID
        m = s.mesh(('海事廣場 • gallery ribs ' if hall else '服務間 • sill and louvres ')+gid,
                   z=0.,relatedCSUID=gid)
        if gid in BOOTH_IDS:
            m.extrude(g,3.932,bottom-.003,'WP grey',bottom=False)
        # A projecting sill and a feathered crown follow each original arc.
        for u,z,k in ((.122,top-.23,'WP porcelain'),(.17,bottom+.049,'WP zinc'),
                      (.137,Z+.097,'WP edge')):
            outline = _buffer(g,u).difference(g)
            m.extrude(outline,z-.093,z+.106,k)
        q = list(g.exterior.coords)
        for i,(a,p) in enumerate(zip(q,q[1:])):
            x,y = a
            r,t = p
            d = hypot(r-x,t-y)
            if d<.243:
                continue
            ca,sa = (r-x)/d,(t-y)/d
            def mark(l,v,z):
                return (x+ca*l+sa*v,y+sa*l-ca*v,z)
            def strip(l,v,z,w,dep,h,key):
                m.box(mark(l,v,z),(w,dep,h),key,yaw=atan2(sa,ca))
            if hall:
                n = max(1,round(d/1.23))
                for j in range(n):
                    a0,a1 = j*d/n,(j+1)*d/n
                    h = top-bottom-.418
                    c = (top+bottom)*.5-.091
                    strip((a0+a1)*.5,.042,c,d/n-.016,.056,h,'BlueGlass' if i%9>4 else 'SkyGlass')
                    strip(a0,.095,c,.087,.114,h+.082,'WP zinc')
                    # Prow-shaped folded aluminium blades angle toward the
                    # glazing above and keep a deep shadow line at mid-height.
                    m.bar(mark(a0,.155,bottom+.166),mark(a0,.411,c+.447),.069,.068,'WP porcelain')
                    m.bar(mark(a0,.411,c+.447),mark(a0,.157,top-.255),.069,.068,'WP porcelain')
                    s.stats['galleryRibs']+=1
                for z in (bottom+.83,bottom+2.862,top-1.213):
                    strip(d*.5,.102,z,d,.082,.069,'WP steel')
                if i%4==0:
                    strip(d*.5,.149,top-.407,d-.112,.073,.077,'WP light')
                # Continue the outer screen down the short GIS plinth.
                strip(d*.5,.039,(Z+bottom)*.5,d-.009,.063,bottom-Z-.051,'WP ash')
            else:
                h = top-bottom-.392
                strip(d*.5,.038,(top+bottom)*.5-.059,d-.06,.062,h,'WP ink')
                n = max(1,round(d/.268))
                for j in range(n):
                    a0 = (j+.5)*d/n
                    m.box(mark(a0,.108,(top+bottom)*.5-.059),(.096,.113,h+.023),
                          'WP porcelain' if j%6 else 'WP steel',yaw=atan2(sa,ca)+.44)
                if gid in BOOTH_IDS:
                    strip(d*.5,.043,(bottom+Z)*.5,d-.015,.067,bottom-Z-.169,'WP grey')
                    for j in range(max(1,round(d/1.113))):
                        strip(.051+j*d/max(1,round(d/1.113)),.079,(bottom+Z)*.5,
                              .036,.026,bottom-Z-.117,'WP seams')
        m.done()
        s.stats['registeredSkins']+=1


def _anchor(s):
    """Cast stockless anchor. Exhibit scale follows HKMM, hardware inferred."""
    yaw = .683
    for x,y in ((35.11,-27.83),(37.67,-25.62),(32.74,-29.11)):
        if s.reserve(_rect(x,y,7.84,5.836,yaw)):
            break
    else:
        return
    m = s.mesh('海上巨人號 • cast anchor and retaining shoes',x,y,yaw=yaw)
    def iron(poly,thick,key,offset=0.,bevel=.038):
        # Closed web in XZ, eased cast edge and two raised cheek plates.
        shape = Polygon(poly)
        if not shape.is_valid:
            shape = shape.buffer(0)
        a = len(m.v)
        m.extrude(shape,-thick/2,thick/2,key)
        inner = _buffer(shape,-bevel)
        for k in (-1,1):
            lo,hi = sorted((k*thick/2,k*(thick/2+bevel)))
            m.extrude(inner,lo,hi,'WP scale',bottom=k<0)
        m.v[a:] = [(u,offset-v,z) for u,z,v in m.v[a:]]
    slab = box(-2.85,-.754,2.85,.754).buffer(.539,quad_segs=6)
    m.extrude(slab,.003,.165,'WP edge','WP grey')
    m.extrude(_buffer(slab,-.114),.166,.283,'WP ash')
    # Height above the exhibit base 7.0 m. Width 4.45 m.
    iron([(-1.647,.499),(-1.816,.825),(-1.636,1.149),(-.757,1.491),
          (0,1.659),(.757,1.491),(1.636,1.149),(1.816,.825),
          (1.647,.499),(.644,.315),(-.644,.315)],1.054,'WP forge')
    for k in (-1,1):
        iron([(k*u,z) for u,z in ((.593,.665),(.849,1.861),(1.042,2.547),
              (1.59,3.197),(1.922,3.39),(2.225,3.251),(2.117,2.185),
              (1.935,1.316),(1.787,.656),(1.533,.411))],.716,'WP forge')
        for t in (-1,1):
            iron([(k*u,z) for u,z in ((1.112,.727),(1.23,1.639),(1.767,2.966),
                  (1.724,2.057),(1.567,1.257),(1.497,.658))],.134,
                 'WP scale',t*.422,.018)
            m.box((1.48*k,.516*t,.385),(.342,.197,.231),'WP bronze')
            for d in (-1,1):
                m.pipe((1.48*k+.114*d,.534*t,.447),(1.48*k+.114*d,.544*t,.54),
                       .034,'WP steel',6)
    iron([(-.431,.948),(-.357,1.665),(-.269,5.497),(-.351,5.923),
          (-.349,6.268),(-.238,6.409),(.238,6.409),(.349,6.268),(.351,5.923),
          (.269,5.497),(.357,1.665),(.431,.948)],.538,'WP forge')
    for k in (-1,1):
        m.pipe((0,.266*k,1.037),(0,.621*k,1.037),.299,'WP scale',20,r2=.222)
        m.pipe((0,.613*k,1.037),(0,.653*k,1.037),.152,'WP forge',10)
        m.pipe((0,.261*k,6.142),(0,.381*k,6.142),.148,'WP scale',14)
        m.pipe((.374*k,0,6.167),(.374*k,0,6.776),.115,'WP forge',12)
        m.bar((k*.245,.284,1.429),(k*.174,.284,5.592),.047,.071,'WP scale')
    m.pipe((-.541,0,6.13),(.541,0,6.13),.148,'WP scale',16)
    for i in range(15):
        def a(j):
            t = pi*j/15
            return .374*cos(t),0,6.776+.392*sin(t)
        m.pipe(a(i),a(i+1),.115,'WP forge',12,cap=False)
    m.box((0,-1.286,.489),(2.887,.123,.674),'WP ink')
    m.box((0,-1.362,.188),(2.923,.043,.068),'WP brass')
    face = _Face(m,s.font,-1.348)
    face.line('海上巨人號船錨',0,.587,.169,2.474,'WP cream',.124)
    face.line('SEAWISE GIANT   /   36 t',0,.349,.09,2.46,'WP brass',.108)
    m.done()
    s.block(x,y,6.768,2.813,yaw)
    s.stats['anchor']+=1
    s.marks['anchorPlaza'] = [*s.point(x,y),Z,yaw+s.r]


def _bed(s,x,y,r,i,w=5.67):
    # Small clusters interrupt the perimeter, never the two pedestrian
    # diagonals or the public pier boardwalk. Cut the outer sill on a radius.
    if not s.reserve(_rect(x,y,w+.76,3.23,r)):
        return
    for u,v,*_ in s.marks['canopy']:
        a,b = s.point(x,y)
        if hypot(a-u,b-v)<5.82:
            s.used.pop()
            return
    inside = s.apron.covers(_rect(x,y,w,2.41,r))
    f = Z if inside else 4.112
    m = s.mesh('海旁樹池 • %02d'%i,x,y,z=f,yaw=r)
    border = box(-w/2+.715,-.403,w/2-.715,.403).buffer(.715,quad_segs=6)
    m.extrude(_buffer(border,-.115),-.208,.099,'WP edge',bottom=False)
    m.extrude(border,.09,.389,'WP grey',bottom=False)
    m.extrude(_buffer(border,.032),.386,.469,'WP ash',bottom=False)
    m.extrude(_buffer(border,-.162),.471,.483,'Earth',bottom=False)
    for k in (-1,1):
        for u in (-.32,0,.32):
            m.box((w*u,1.117*k,.237),(.023,.011,.292),'WP seams')
        m.box((k*(w/2-.872),-1.152,.296),(.297,.029,.095),'WP edge')
        m.box((k*(w/2-.872),-1.173,.297),(.217,.014,.059),'WP light')
    n = 2 if w>=5.39 else 1
    for k in ((-1,1) if n==2 else (0,)):
        c = (w/2-1.114)*k
        for j in range(4):
            m.box((c,-.889-.089*j,.517),(1.482,.079,.081),'WP slats')
        for u in (-.578,.578):
            m.box((c+u,-1.152,.356),(.079,.092,.286),'WP steel')
            m.box((c+u,-1.104,.439),(.081,.344,.057),'WP steel')
            m.pipe((c+u,-1.153,.55),(c+u,-1.153,.752),.023,'WP steel')
            m.pipe((c+u,-1.153,.752),(c+u,-.813,.752),.023,'WP steel')
            m.pipe((c+u,-.813,.752),(c+u,-.813,.542),.023,'WP steel')
    m.done()
    s.block(x,y,w+.061,2.443,r)
    tx,ty = s.point(x,y)
    kind = 'palm' if i%5 in (1,2,4) else 'broad'
    s.marks['canopy'].append([tx,ty,f+.481,6.72+.439*(i%5),2.568+.273*(i%3),kind])
    s.marks['shrub'].append([tx-.192*sin(r+s.r),ty+.192*cos(r+s.r),
                            w-.581,1.333,f+.483,.541,r+s.r,i%4 in (0,1)])
    s.stats['trees']+=1
    s.stats['seatRuns']+=n


def _gardens(s):
    # The western arc is sampled along the actual OSM way. Local normals
    # point away from the wheel. Do not turn the event lawn into a forest.
    sites = []
    for line in s.walks.get(323202871,[]):
        for i in range(8):
            a = line.length*(.113+i*.107)
            p,q = line.interpolate(a),line.interpolate(a+.275)
            r = atan2(q.y-p.y,q.x-p.x)
            if p.x*sin(r)-p.y*cos(r)<0:
                r += pi
            sites.append((p.x+3.97*sin(r),p.y-3.97*cos(r),r+pi))
    sites.extend([(-23.68,-6.98,1.314),(-24.36,1.521,1.664),(-20.87,12.44,2.12),
        (-22.7,-15.16,.701),(-14.43,-18.79,.161),(.22,-22.8,.426),
        (10.774,-19.411,.116),(7.34,-29.891,.696),(-4.59,-37.71,.663),
        (-14.27,-46.16,.713),(-25.93,-36.89,-.817),(-31.41,-29.136,-.835),
        (18.797,-36.16,-.76),(25.187,-41.248,.661),(31.911,-35.722,.677),
        (42.801,-25.801,.697),(50.063,-19.457,.686),(56.61,-13.79,.661),
        (45.841,-11.016,1.051),(51.776,-2.651,1.203),(56.271,5.378,.026),
        (46.819,6.248,.063),(36.856,6.082,.165),(28.12,10.369,.039),
        (22.817,12.198,-.368),(24.249,28.863,-.559),(17.69,35.296,-.431)])
    for i,(x,y,r) in enumerate(sites):
        _bed(s,x,y,r,i,4.328 if i%3==1 else 5.74)
    # The large public greens remain clear for events. Keep the paving and
    # vegetation on opposite sides of a narrow raised stone mowing edge.
    fields = S.union_all([Polygon([(-45,-19),(-26,-31),(-13,-42),(5,-25),
                  (-6,-16),(-33,-1)]),Polygon([(15,-26),(26,-41),(56,-12),
                  (52,7),(40,7),(27,-9)]),box(-53,-5,-23,23),
                  Polygon([(-26,18),(-15,35),(21,38),(30,18)])])
    greens = s.open.intersection(fields).difference(S.union_all(
        [s.apron,s.dead,*s.used])).buffer(-1.712).buffer(1.692).simplify(.071)
    m = s.mesh('草地 • public greens and mowing kerbs',z=0.)
    for p in parts(greens):
        if p.area<27:
            continue
        m.extrude(p,3.912,4.119,'WP grey','WP ash',False)
        m.panel(_buffer(p,-.156),4.123,'WP lawn')
        s.stats['greens']+=1
    m.done()


def dress_park(world,marks,geo):
    start,faces = len(world.json),world.nf
    font = _Type()
    try:
        s = _Site(world,marks,geo,font)
        _paving(s)
        _boarding(s)
        _ticket(s)
        _queue(s)
        _skin(s)
        _anchor(s)
        _gardens(s)
        s.stats.update(dict(meshes=len(world.json)-start,triangles=world.nf-faces))
        marks['wheelPark'] = dict(s.stats,surveyNearby=s.survey,unbuiltNearby=s.unmeasured)
        print('WHEEL PARK',dict(s.stats),flush=True)
        print('WHEEL SITE',json.dumps(s.survey,ensure_ascii=False),flush=True)
        print('WHEEL UNBUILT',s.unmeasured,flush=True)
        return marks['wheelPark']
    finally:
        font.close()
