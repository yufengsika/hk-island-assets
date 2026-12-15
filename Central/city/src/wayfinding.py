"""Bilingual street furniture for the Central interchange, in metres / mPD.

Call signwork(world, marks) in quays.dress after arcade(), yards.enrich() and
harbourwheel.structure(). Everything enters the common indexed mesh package.
No camera-facing quads, font textures, browser text or Blender-only modifiers.

Noto Sans CJK HK, SIL Open Font License 1.1 (fonts-noto-cjk). The TTC is read
at build time. Only the outlines of specific lettering are used in the scene.
The bay assignments, display layouts, type sizes and shop identities are art
direction for this environment. They are not live departures or surveyed signs.
Destination references:
https://www.hkmaritimemuseum.org/plan-your-visit?lang=zh
https://www.starferry.com.hk/en/service
https://map.citybus.com.hk/nwp3/printout1.php?code=X&l=0
"""
from functools import lru_cache
from math import cos, sin, pi, hypot, atan2
import os
from pathlib import Path
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont, TTCollection
import shapely as S
from shapely.geometry import Polygon, Point, box
from meshkit import table, triang, mxy, ml, angle, pier0, pierR, Mesh

LAYER = '25 街牌與店號 / Signs'
SHELL = 'WF Porcelain'
FOIL = 'WF Champagne'
MILK = 'WF Milk glass'
INK = 'WF Ink'
table([
    (SHELL, 'f4f0df', .377, .112, .23),
    (FOIL, 'ddb778', .298, .592, .092),
    (MILK, 'ffeac4', .28, .11, .68),
    (INK, '101f27', .341, .08),
    ('WF Garnet', '642623', .327, .286),
    ('WF Petrol', '0c353c', .342, .283),
    ('WF Graphite', '1b272c', .291, .433),
    ('WF Ochre', 'eeb353', .31, .215, .24),
    ('WF Blue', '234a71', .363, .212),
    ('WF Oxide', 'b9432a', .389, .183),
    ('WF Paper', 'efeadd', .584, .02),
])


def _font():
    candidates = [os.environ.get('NICHAO_CJK'),
                  '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                  '/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc']
    for path in candidates:
        if not path or not Path(path).is_file():
            continue
        if not path.lower().endswith('.ttc'):
            return TTFont(path, lazy=True)
        # Lazy TTC faces share the collection file. Reopen the selected
        # face independently before drawing any outlines.
        coll = TTCollection(path, lazy=True)
        try:
            names = [(f['name'].getDebugName(6) or '').lower() for f in coll.fonts]
        finally:
            coll.close()
        for suffix in ('cjkhk', 'cjktc'):
            for idx, label in enumerate(names):
                if suffix in label:
                    return TTFont(path, fontNumber=idx, lazy=True)
    raise FileNotFoundError('Install fonts-noto-cjk or set NICHAO_CJK to the HK OTF.')


def _middle(a, b):
    return ((a[0] + b[0]) * .5, (a[1] + b[1]) * .5)


class _Contours(BasePen):
    """Flatten quadratic and cubic outlines to a fixed fraction of an em."""
    def __init__(self, glyphs, tolerance):
        super().__init__(glyphs)
        self.tol = tolerance
        self.rings = []
        self.line = []

    def _moveTo(self, p):
        self._closePath()
        self.line = [p]

    def _lineTo(self, p):
        if p != self.line[-1]:
            self.line.append(p)

    def _closePath(self):
        if len(self.line) >= 3:
            self.rings.append(self.line)
        self.line = []

    _endPath = _closePath

    def _flatten(self, points, depth=0):
        a, b = points[0], points[-1]
        dx, dy = b[0]-a[0], b[1]-a[1]
        span = hypot(dx, dy)
        if span > .001:
            deviation = max(abs((p[0]-a[0])*dy - (p[1]-a[1])*dx) / span
                            for p in points[1:-1])
        else:
            deviation = max(hypot(p[0]-a[0], p[1]-a[1]) for p in points[1:-1])
        if deviation <= self.tol or depth >= 7:
            self._lineTo(b)
            return
        left, right = [a], [b]
        while len(points) > 1:
            points = [_middle(p, q) for p, q in zip(points, points[1:])]
            left.append(points[0])
            right.append(points[-1])
        self._flatten(left, depth+1)
        self._flatten(right[::-1], depth+1)

    def _qCurveToOne(self, a, b):
        self._flatten([self.line[-1], a, b])

    def _curveToOne(self, a, b, c):
        self._flatten([self.line[-1], a, b, c])


def _polygons(g):
    if g.is_empty:
        return
    if g.geom_type == 'Polygon':
        if g.area > 1.e-7:
            yield S.orient_polygons(g)
    elif hasattr(g, 'geoms'):
        for part in g.geoms:
            yield from _polygons(part)


def _faces(poly):
    xy, triangles = triang(poly)
    if xy is None or not len(triangles):
        return (), (), ()
    # Derive the side loops from the original outer ring and the counters.
    edges = []
    i = 0
    for ring in (poly.exterior, *poly.interiors):
        count = len(ring.coords)-1
        edges.extend((i+t, i+(t+1) % count) for t in range(count))
        i += count
    return xy.tolist(), triangles.tolist(), edges


class _Type:
    def __init__(self):
        self.font = _font()
        self.name = self.font['name'].getDebugName(6)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.em = self.font['head'].unitsPerEm
        self.texts = 0
        self.letters = set()
        self.raised_cost = 0
        self.limit = 29800
        self.quality = 1.
        self.triangles = 0

    @lru_cache(maxsize=640)
    def glyph(self, char, fine):
        name = self.cmap.get(ord(char))
        if not name:
            raise ValueError('Missing '+repr(char)+' in '+str(self.name))
        self.letters.add(char)
        pen = _Contours(self.glyphs, self.em*self.quality*(.0036 if fine else .0065))
        self.glyphs[name].draw(pen)
        pen._closePath()
        # XOR nested contours before triangulation. 口, 環, 8 and R must
        # retain open counters even if the source changes its winding order.
        g = Polygon()
        for pts in pen.rings:
            piece = Polygon(pts)
            if not piece.is_valid:
                piece = S.make_valid(piece)
            for part in _polygons(piece):
                g = g.symmetric_difference(part)
        if not g.is_valid:
            g = S.make_valid(g)
        data = [_faces(p) for p in _polygons(g)]
        return self.font['hmtx'][name][0], data

    def close(self):
        self.glyph.cache_clear()
        self.font.close()


class _Face:
    """Reader's X and up. Front normal is -Y; reverse swaps both X and Y."""
    def __init__(self, mesh, font, plane, side=1):
        self.m, self.font, self.y, self.sign = mesh, font, plane, side

    def point(self, x, z, lift):
        return (x*self.sign, self.y-lift*self.sign, z)

    def plate(self, x, z, w, h, colour, lift=.003):
        a, b, c, d = x-w*.5, z-h*.5, x+w*.5, z+h*.5
        p = self.point
        self.m.quad(p(a,b,lift), p(c,b,lift), p(c,d,lift), p(a,d,lift), colour)

    def shape(self, geometry, colour, lift=.005):
        for poly in _polygons(geometry):
            points, faces, _ = _faces(poly)
            if faces:
                self.m.add([self.point(x,z,lift) for x,z in points], faces, colour)

    def line(self, text, x, z, height, width, colour=SHELL, tracking=.035,
             lift=.005, relief=0):
        if not text:
            return
        font = self.font
        vertices, front, walls = [], [], []
        cursor = 0
        for ch in text:
            advance, parts = font.glyph(ch, height >= .105)
            for pts, tris, edges in parts:
                n = len(vertices)
                vertices.extend((a + cursor, b) for a,b in pts)
                front.extend((a+n,b+n,c+n) for a,b,c in tris)
                if relief:
                    walls.extend((a+n,b+n) for a,b in edges)
            cursor += advance + font.em*tracking
        if not vertices:
            raise ValueError('No text geometry for '+text)
        xs, zs = zip(*vertices)
        cx, cz = (min(xs)+max(xs))*.5, (min(zs)+max(zs))*.5
        scale = min(height / (max(zs)-min(zs)), width / (max(xs)-min(xs)))
        xy = [(x+(a-cx)*scale, z+(b-cz)*scale) for a,b in vertices]
        extra = len(front)+2*len(walls)
        # Thin enamel and printed characters need only the cut front.
        # Reserve closed channel sections for the nearest large letters.
        if relief and font.raised_cost + extra <= font.limit:
            font.raised_cost += extra
            n = len(xy)
            v = [self.point(a,b,h) for h in (lift-relief,lift) for a,b in xy]
            faces = [(a+n,b+n,c+n) for a,b,c in front]
            faces.extend((c,b,a) for a,b,c in front)
            for a,b in walls:
                faces.extend(((a,b,b+n),(a,b+n,a+n)))
        else:
            v = [self.point(a,b,lift) for a,b in xy]
            faces = front
        self.m.add(v, faces, colour)
        font.triangles += len(faces)
        font.texts += 1


def _at(world, name, position, bearing, **metadata):
    return world.mesh(name, LAYER, position, bearing, source='Original lettering · Noto CJK HK', **metadata)


def _pier(x, y, z):
    return (pier0[0] + x*cos(pierR) - y*sin(pierR),
            pier0[1] + x*sin(pierR) + y*cos(pierR), z)


def _disc(x, z, radius, seg=7):
    return Point(x,z).buffer(radius, quad_segs=seg)


def _round(x, z, w, h, r):
    return box(x-w*.5+r,z-h*.5+r,x+w*.5-r,z+h*.5-r).buffer(r, quad_segs=4)


def _arrow(f, x, z, width):
    outline = [(0,.5),(.5,.015),(.389,-.107),(.083,.194),(.083,-.48),
               (-.083,-.48),(-.083,.194),(-.389,-.107),(-.5,.015)]
    f.shape(Polygon([(x+a*width,z+b*width) for a,b in outline]), SHELL, .006)


def _transfer(world, font):
    # Board centres / section and front arrows are built by quays.arcade.
    # The court at x=0.6 fronts pier 7. Pier 8 lies 98 m along the same axis.
    rows = [
        (.60, ('七號碼頭','Pier 7','7'), ('尖沙咀','Tsim Sha Tsui','7'), ('的士站','Taxi Stand',None)),
        (24.77, ('海濱長廊','Waterfront',''), ('海濱長廊','Promenade',''), ('香港站','Hong Kong Station',None)),
        (47.4, ('維多利亞港','Victoria Harbour',''), ('海濱長廊','Promenade',''), ('民光街','Man Kwong Street',None)),
        (94.2, ('八號碼頭','Pier 8','8'), ('海事博物館','Maritime Museum','8'), ('摩天輪','Observation Wheel',None)),
    ]
    for x, near, far, back in rows:
        for y, heading in ((-75.39,near),(-61.25,far)):
            m = _at(world, '連廊 · %s / %s · %.2f'%(heading[0],back[0],y),
                    _pier(x,y,6.674), pierR, csuid='3467216382')
            # The bottom of each 743 mm cabinet remains over 2.19 m clear.
            for sign, (zh,en,number) in ((1,heading),(-1,back)):
                f = _Face(m,font,-sign*.085,sign)
                shift = .184 if number else 0.
                f.line(zh,shift,.105,.251,2.17,SHELL,.14)
                f.line(en,shift,-.167,.133,2.12,SHELL,.037)
                if number:
                    f.shape(_disc(-1.064,.003,.209), 'WF Ochre', .005)
                    f.line(number,-1.064,.003,.259,.235,INK,.01,.009)
                if sign < 0:
                    # Existing arrows are on the street-facing side only.
                    for dx in (-2.24,2.24):
                        _arrow(f,dx,.0,.398)
                for k in (-1,1):
                    f.plate(0,k*.34,5.716,.012,'Steel',.0028)
                    f.plate(k*2.853,0,.012,.68,'Steel',.0028)
                    for h in (-.297,.297):
                        m.pipe(f.point(k*2.796,h,.0007),f.point(k*2.796,h,.0056),.009,'Alloy',7)
            m.done()


def _crest(f, x, z, size, kind, colour):
    """Original cut-metal shop marks. No copied corporate emblems."""
    def polygon(coords):
        return Polygon([(x+a*size,z+b*size) for a,b in coords])
    if kind % 4 == 0:
        # A split sail with a short curved keel.
        f.shape(polygon([(-.08,.5),(-.44,-.19),(-.08,-.166)]),colour,.014)
        f.shape(polygon([(.024,.373),(.414,-.179),(.024,-.164)]),colour,.014)
        f.shape(polygon([(-.5,-.26),(.49,-.26),(.264,-.404),(-.23,-.404)]),colour,.014)
    elif kind % 4 == 1:
        outer = _disc(x,z,size*.473)
        pupil = _disc(x,z,size*.298)
        f.shape(outer.difference(pupil),colour,.014)
        f.shape(_disc(x,z,size*.149),colour,.014)
    elif kind % 4 == 2:
        upper = _disc(x,z,size*.416).intersection(box(x-size,z,x+size,z+size))
        f.shape(upper,colour,.014)
        for i,w in enumerate((.916,.776,.572)):
            f.plate(x,z-size*(.103+i*.127),size*w,size*.069,colour,.014)
    else:
        for s in (-1,1):
            f.shape(polygon([(s*.043,-.46),(s*.477,-.272),(s*.477,.371),(s*.043,.165)]),
                    colour,.014)


def _lettershop(m, font, style, zh, en, plane, tall=False):
    f = _Face(m,font,plane)
    colour = (FOIL,MILK,SHELL,INK)[style%4] if tall else (SHELL,FOIL,MILK,SHELL)[style%4]
    if style % 3 == 0:
        # Horizontal bilingual signature. Deliberately align the two baselines
        # optically rather than stretching the English to the Chinese width.
        f.line(zh,-1.039,.006,.283 if tall else .251,1.529,colour,.116,.018,.015 if tall else 0)
        f.plate(-.111,.0,.012,.319,colour,.008)
        f.line(en,.912,.003,.144,1.803,colour,.058,.013)
    elif style % 3 == 1:
        _crest(f,-1.227,.004,.477,style,colour)
        f.line(zh,.265,.096,.268 if tall else .233,2.02,colour,.194,.016,.013 if tall else 0)
        f.line(en,.265,-.166,.105,2.25,colour,.16,.012)
    else:
        f.line(zh,.0,.076,.283 if tall else .223,2.108,colour,.234,.018,.015 if tall else 0)
        f.line(en,.0,-.183,.107,2.337,colour,.166,.012)
        for i in (-1,1):
            f.plate(i*1.375,.064,.526,.013,colour,.0065)
            f.plate(i*1.445,.008,.386,.011,colour,.0065)


def _cabinet(world, font, base, bearing, width, style, zh, en):
    m = _at(world,'商舖 · '+zh+' / '+en,base,bearing)
    # Two mullion clips, anodised tray, folded edge, return, face and screws.
    for s in (-1,1):
        m.box((s*width*.336,-.077,-.073),(.138,.058,.321),'Steel')
        m.box((s*width*.336,-.099,-.073),(.225,.026,.394),'Iron')
    h = .684 if style%3 == 0 else .722
    m.box((0,-.152,0),(width,.102,h),'WF Graphite')
    m.box((0,-.206,0),(width-.017,.013,h-.017),'AmberTrim' if style%2 else 'Alu')
    front = ('WF Graphite','WF Garnet','WF Petrol','WF Paper')[style%4]
    m.box((0,-.217,0),(width-.049,.012,h-.047),front)
    m.box((0,-.214,-h*.5+.025),(width-.088,.046,.019),'Bronze')
    if style%4 != 3:
        m.box((0,-.191,-h*.5-.006),(width-.234,.028,.014),MILK)
    for s in (-1,1):
        for t in (-1,1):
            x = (width*.5-.057)*s
            z = (h*.5-.063)*t
            m.pipe((x,-.223,z),(x,-.228,z),.008,'Steel',6)
    _lettershop(m,font,style,zh,en,-.223,True)
    m.done()


def _station(world, font, marks):
    # Same bay indexing and shop variants as avenue.shop / display. Only use
    # bays where the physical 680 mm pilaster is present on the station plan.
    col = [((a+c)*.5,(b+d)*.5) for a,b,c,d in marks.get('bounds',())
           if abs(c-a-.68)<.005 and abs(d-b-.68)<.005]
    shopfronts = [
        (1,19,1,'南汀鐘錶','SOUTH TIDE'),
        (1,21,3,'一川茶座','RIVER CAFE'),
        (1,25,4,'安澄眼鏡','CLEAR OPTICS'),
        (1,28,2,'長晝咖啡','LONG DAY'),
        (1,30,5,'帆布行','SAIL CLOTH'),
        (1,36,6,'中庭小館','COURT KITCHEN'),
        (1,39,0,'澄玉珠寶','JADE GREEN'),
        (-1,16,6,'白榕冰室','BANYAN CAFE'),
        (-1,20,5,'東岸花店','EAST FLORIST'),
        (-1,24,4,'爐邊茶餐廳','HEARTH CAFE'),
        (-1,28,7,'雙舟書店','TWO BOATS'),
        (-1,34,8,'靜港茶室','HARBOUR TEA'),
    ]
    sites = 0
    for d, i, style, zh, en in shopfronts:
        start, end, y = (-151.,110.75,21.84) if d>0 else (-119.75,110.71,-34.17)
        pitch = (end-start)/round((end-start)/6.21)
        left = start + i*pitch
        if not any(hypot(x-left,v-(y-.342*d))<.016 for x,v in col):
            continue
        pos = mxy(left+.5*pitch,y,7.489)
        _cabinet(world,font,pos,angle+(0 if d>0 else pi),4.146,style,zh,en)
        sites += 1
    return sites


def _terraces(world, font, marks):
    # Reconstruct the actual west facade between two consecutive column axes.
    # The column centre is 858 mm outside the glazing in yards.laneway.
    cols = [ml(x,y) for x,y,w,h,r,*kind in marks.get('obstacles',())
            if abs(w-.252)<.001 and abs(h-.252)<.001 and kind==['circle']]
    choices = []
    for outline in marks.get('newWalls',()):
        shell = S.orient_polygons(Polygon([ml(*p) for p in outline]))
        pts = list(shell.exterior.coords)
        for (x,y),(u,v) in zip(pts,pts[1:]):
            L = hypot(u-x,v-y)
            if L < 7.01:
                continue
            dx, dy = (u-x)/L, (v-y)/L
            # Inward normal (-dy,dx) points into the shop, to the east.
            if dy > -.91:
                continue
            ticks = sorted((a-x)*dx+(b-y)*dy for a,b in cols
                           if abs((b-y)*dx-(a-x)*dy+.858)<.041)
            for start,end in zip(ticks,ticks[1:]):
                t = .5*(start+end)
                if start < -.09 or end > L+.09 or not 5.6 < end-start < 7.9:
                    continue
                a,b = x+t*dx,y+t*dy
                if 60.0 < b < 74.0 or 34.1 < b < 42.4:
                    continue
                choices.append((a,b,atan2(dy,dx)))
    labels = [('白鷺珠寶','EGRET',0),('上層書屋','LOFT BOOKS',7),
              ('海山茶行','HOI SHAN TEA',4),('潮間食堂','TIDE TABLE',1),
              ('青石藝廊','BLUESTONE',5),('北橋洋服','NORTH TAILOR',2)]
    selected = []
    for x,y,r in sorted(choices,key=lambda a:a[1]):
        if len(selected)==len(labels):
            break
        if any(hypot(a-x,b-y)<13.1 for a,b in selected):
            continue
        zh,en,style = labels[len(selected)]
        z = 4.121 + (5.312-.641)*.71 + .108
        _cabinet(world,font,mxy(x,y,z),angle+r,4.326,style,zh,en)
        selected.append((x,y))
    return len(selected)


def _gallery(world, font):
    # Existing Peacock fascia is 302 mm deep with two outward-facing sides.
    shops = [
        (-14.15,-11.687,'海晴冰室','HOI CHING CAFE',0),
        (6.56,19.31,'汐岸餅家','SHORE BAKERY',2),
        (30.5,41.35,'舟記茶行','CHAU KEE TEA',1),
        (53.25,59.22,'碼頭報檔','PIER NEWS',3),
        (69.55,89.32,'鹽風花舍','SALT AIR FLORIST',4),
        (99.21,104.52,'藍帆書店','BLUE SAIL BOOKS',5)]
    for a,b,zh,en,style in shops:
        centre = .5*(a+b)
        for y,d in ((-73.8,1),(-64.31,-1)):
            m = _at(world,'連廊商舖 · '+zh+(' 南' if d>0 else ' 北'),
                    _pier(centre,y,7.04),pierR+(pi if d<0 else 0),csuid='3467216382')
            if b-a<3.72:
                # The west stair occupies the old eastern half of this bay.
                # Use the retained shop's narrow two-line enamel sign in situ.
                f=_Face(m,font,-.151)
                f.line(zh,0.,.104,.246,b-a-.59,SHELL,.126,.018,.009)
                f.line(en,0.,-.158,.126,b-a-.47,MILK,.078,.013)
                for side in (-1.,1.):
                    f.plate(side*((b-a)*.5-.3),.105,.139,.022,FOIL,.009)
            else:
                _lettershop(m,font,style,zh,en,-.151)
            for side in (-1,1):
                # Short stamped end returns stop well short of the wordmark.
                m.box((side*((b-a)*.5-.138),-.16,.005),(.022,.021,.538),'AmberTrim')
            m.done()
    return len(shops)*2


def _cheung(world, font, marks):
    """Correct the old generic street-name instances on Man Cheung Street."""
    names, keep = [], []
    for row in marks.get('objects',()):
        key,x,y,z,r = row
        if key == 'TR_StreetName' and x <= 111 and -34.85 <= y <= 23.50:
            names.append(row)
        else:
            keep.append(row)
    for i,(_,x,y,z,r) in enumerate(names):
        m = _at(world,'民祥街 · 街名牌 %02d'%(i+1),mxy(x,y,z),angle+(pi if y<0 else 0))
        m.pipe((0,0,.0),(0,0,2.834),.038,'Steel',14)
        for a,b,radius,mat in ((0,.094,.072,'Iron'),(.094,.183,.054,'Alloy'),
                              (2.818,2.853,.043,'Chrome')):
            m.pipe((0,0,a),(0,0,b),radius,mat,14)
        m.ring((0,0,.185),(0,0,1),.043,.008,'Steel',12,4)
        for h in (2.491,2.704):
            m.pipe((0,0,h-.021),(0,0,h+.021),.045,'Alloy',12)
            m.box((0,-.055,h),(1.235,.032,.026),'Steel')
            m.box((0,-.068,h),(.175,.019,.059),'Iron')
        # A folded return with rounded white enamel inlay.
        m.box((0,-.09,2.603),(1.48,.037,.39),INK)
        f = _Face(m,font,-.1085)
        f.shape(_round(0,2.603,1.451,.364,.026),SHELL,.0028)
        f.line('Man Cheung Street',0,2.688,.108,1.316,INK,.006,.006)
        f.line('民祥街',0,2.526,.133,.621,INK,.129,.006)
        for side in (-1,1):
            for h in (2.46,2.745):
                m.pipe((side*.694,-.1115,h),(side*.694,-.1165,h),.008,'Steel',7)
        m.done()
        marks.setdefault('obstacles',[]).append([*mxy(x,y)[:2],.072,.072,0,'circle'])
    # The traffic library already has a complete '民耀街' blade, facing -X.
    # Use it on the west kerb just beyond the corner. A valid placement must
    # stand entirely on the pavement and away from trunks and signal posts.
    corner = 0
    if names and not any(r[0]=='TR_StreetName' and r[1]>111 for r in keep):
        plots = [Polygon(g[0],g[1:]) for g in marks.get('paths',()) if g]
        for u in (118.54,117.66,116.72,115.88,114.96):
            for v in (17.61,18.82,20.02,21.33):
                p,q = mxy(u,v)[:2]
                footprint = Point(p,q).buffer(.821,quad_segs=5)
                if not any(g.contains(footprint) for g in plots):
                    continue
                if any(hypot(x-p,y-q)<hypot(w,h)+1.09
                       for x,y,w,h,*_ in marks.get('obstacles',())):
                    continue
                keep.append(['TR_StreetName',u,v,4.106,pi])
                marks['obstacles'].append([p,q,.072,.072,0,'circle'])
                corner = 1
                break
            if corner:
                break
    marks['objects'][:] = keep
    return len(names)+corner


_DESTINATIONS = [
    ('15','山頂','The Peak'),
    ('11','渣甸山',"Jardine's Lookout"),
    ('7','石排灣','Shek Pai Wan'),
    ('722','耀東邨','Yiu Tung Estate'),
    ('25','寶馬山','Braemar Hill'),
    ('12','羅便臣道','Robinson Road'),
    ('780','柴灣','Chai Wan'),
]


def _bus_mark(f, x, z, size, colour, ground):
    def part(a,b,w,h,r):
        return _round(x+a*size,z+b*size,size*w,size*h,size*r)
    body = part(0,.036,.836,.836,.129)
    for yy in (.163,-.062):
        body = body.difference(part(0,yy,.642,.163,.019))
    body = body.difference(part(0,.347,.363,.056,.017))
    for sign in (-1,1):
        body = body.difference(_disc(x+sign*size*.252,z-size*.261,size*.044,4))
        f.shape(part(sign*.247,-.405,.128,.175,.039),colour,.009)
    f.shape(body,colour,.012)
    f.plate(x,z-.264,.205*size,.036*size,ground,.014)


def _bus_bays(world, font, marks):
    # Match the actual obstacle dimensions written by yards.bus_terminus,
    # rather than the unshifted candidate coordinates considered for a shelter.
    bays = [(x,y,r,w/.495) for x,y,w,h,r,*_ in marks.get('obstacles',())
            if abs(h-.768)<.0001 and 4.72 < w < 13.07]
    cards = 0
    for i,(x,y,r,length) in enumerate(bays):
        count = max(2,round(length/3.24))
        m = _at(world,'巴士站 · 中環碼頭 %02d'%(i+1),(x,y,0),r)
        # The width is 1.968, the canopy front rail is 148 mm deep.
        head = _Face(m,font,-(.267+1.968*.5+.074))
        centre = -length*.5+1.461
        head.plate(centre,7.228,2.829,.223,'WF Petrol',.003)
        head.line('中環碼頭',centre-.628,7.228,.124,1.027,SHELL,.096,.007)
        head.line('Central Piers',centre+.458,7.228,.109,1.366,SHELL,.006,.007)
        head.plate(centre-.128,7.228,.009,.159,FOIL,.007)
        m.done()
        for j in range(0,count,2):
            t = length*(j/count-.5)
            pos = (x+t*cos(r),y+t*sin(r),0)
            m = _at(world,'站牌 %02d.%02d · 候車資料'%(i+1,j//2+1),pos,r)
            top = _Face(m,font,-.3765)
            f = _Face(m,font,-.3705)
            f.plate(0,5.587,.553,.838,'WF Paper',.002)
            route,zh,en = _DESTINATIONS[(i+j//2-1)%len(_DESTINATIONS)]
            if j == 0:
                top.line('路線',-.142,6.118,.077,.173,SHELL,.04)
                top.line('Routes',.093,6.118,.062,.244,SHELL,.024)
                for k,(num,dest,english) in enumerate(_DESTINATIONS):
                    z = 5.942-.116*k
                    f.plate(-.184,z,.141,.086,'WF Blue' if k%2 else 'WF Petrol',.005)
                    f.line(num,-.184,z,.052,.119,SHELL,.002,.008)
                    f.line(dest,.074,z+.019,.045,.297,INK,.062,.006)
                    f.line(english,.074,z-.025,.026,.323,INK,.01,.006)
                    if k<6:
                        f.plate(.0,z-.058,.501,.0029,'Alloy',.006)
            else:
                top.line(route,-.136,6.118,.106,.22,'WF Ochre',.014,.006)
                top.line(zh,.104,6.118,.067,.296,SHELL,.04,.006)
                _bus_mark(f,0,5.812,.243,'WF Petrol','WF Paper')
                f.line(en,0,5.599,.048,.483,INK,.007,.008)
                f.plate(0,5.515,.447,.007,'WF Oxide',.006)
                f.line('請排隊候車',0,5.401,.061,.445,INK,.06,.007)
                f.line('Please queue',0,5.301,.04,.423,INK,.012,.007)
            m.done()
            cards += 1
    return len(bays),cards


class _Proof:
    """Measure actual type complexity before adding it to the shared pack."""
    def __init__(self):
        self.rows, self.nf = [], 0

    def mesh(self, name, group, origin, angle, **attrs):
        return Mesh(self,name,group,origin,angle,attrs)

    def put(self, name, group, v, f, tags, idx, attrs):
        self.nf += len(f)
        self.rows.append((name,group,v,f,tags,idx,attrs))


def signwork(world, marks):
    """Emit one editable mesh per location, retaining the parent site transforms."""
    font = _Type()
    try:
        # Font contour counts and the number of shelters vary. Reduce hidden
        # channel backs, then the curve subdivision, before dropping detail.
        for limit, quality in [(29800,1.),(6400,1.26),(0,1.96),(0,3.1)]:
            font.glyph.cache_clear()
            font.quality, font.limit = quality, limit
            font.triangles = font.raised_cost = font.texts = 0
            proof = _Proof()
            plan = dict(marks,objects=list(marks['objects']),obstacles=list(marks['obstacles']))
            _transfer(proof,font)
            station = _station(proof,font,plan)
            terraces = _terraces(proof,font,plan)
            gallery = _gallery(proof,font)
            blades = _cheung(proof,font,plan)
            shelters, cards = _bus_bays(proof,font,plan)
            if proof.nf <= 198000:
                break
        for record in proof.rows:
            world.put(*record)
        marks['objects'][:] = plan['objects']
        marks['obstacles'][:] = plan['obstacles']
        stats = {
            'face':font.name,'transferFaces':16,'shopFronts':station+terraces+gallery,
            'station':station,'terraces':terraces,'arcade':gallery,
            'streetBlades':blades,'shelterFascias':shelters,'busPosters':cards,
            'distinctGlyphs':len(font.letters),'lines':font.texts,
            'typeTriangles':font.triangles,'totalTriangles':proof.nf,
        }
        marks['wayfinding'] = stats
        print('WAYFINDING',stats,flush=True)
        return stats
    finally:
        font.close()
