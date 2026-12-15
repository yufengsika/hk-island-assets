"""WK / 2077 ground plane, metres in the shared chart.

Existing rights of way, building edges and their orientation come from chart.
At-grade links, shopping arcades and the station approach are proposed works.
They do not assert that the excluded road tunnels have become surface streets.
"""
from math import sin, cos, pi, hypot, atan2, ceil, floor
from collections import defaultdict
from random import Random


PREFIX = 'WK.01.Ground.'


def _finish(s):
    for name, rgb, metal, rough in [
        ('pale', 'c9beac', .03, .64), ('stone', 'b2ad9e', .06, .67),
        ('brick', 'a4806c', .01, .79), ('rill', '575f5f', .27, .55),
        ('joint', '818379', .05, .72), ('walk', 'a3a197', .04, .75),
        ('edge', 'd0cab9', .09, .54), ('tactile', 'e2b541', .06, .57),
        ('paint', 'eee4cf', .03, .63), ('road', '424a4e', .06, .82),
        ('road2', '495254', .04, .79), ('bay', '665452', .03, .74),
        ('soil', '4e5041', 0., .96), ('bark', '615548', 0., .85),
        ('turf', '799054', 0., .94), ('grass', '648051', .0, .94),
        ('hedge', '3b6040', 0., .95), ('fern', '668342', 0., .91),
        ('leaf0', '375d41', 0., .93), ('leaf1', '467045', 0., .92),
        ('leaf2', '547947', 0., .88), ('leaf3', '749448', 0., .89),
        ('leaf4', '718f5e', 0., .94), ('leaf5', '416750', 0., .91),
        ('tile', '3a6363', .12, .43), ('tube', '667579', .53, .39),
        ('slate', '303f47', .38, .42), ('bronze', '8b7056', .63, .34),
        ('inox', 'aeb6b2', .65, .34), ('enamel', 'e7e1ce', .3, .36),
        ('timber', '9e6349', .05, .62), ('roof', '7b908c', .46, .44),
        ('water', '3b767a', .32, .21), ('shade', '436054', .25, .54),
        ('amber', 'b8854b', .22, .32), ('marine', '20647a', .19, .35),
        ('rail', '9e3642', .24, .38), ('window', '214556', .6, .2),
        ('grey', '606c6c', .21, .48), ('bond', '977960', .24, .47),
    ]:
        s.mat('kw_'+name, '#'+rgb, metal, rough)
    s.mat('kw_glaze', '#51868b', .26, .2, alpha=.51)
    s.mat('kw_lit', '#ffe0a7', .13, .35, emit=.93)
    s.mat('kw_led', '#d5f7ed', .06, .29, emit=.88)


def _edge(p):
    return zip(p, p[1:]+p[:1])


def _xy(p, q, t):
    return p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t


def _dist(a, b):
    return hypot(a[0]-b[0], a[1]-b[1])


def _axis(a, b):
    l = max(.00001, _dist(a, b))
    return (b[0]-a[0])/l, (b[1]-a[1])/l


def _across(p, tangent, d, u=0.):
    a, b = tangent
    return p[0]-b*d+a*u, p[1]+a*d+b*u


def _at(poly, z):
    return [(x, y, z) for x, y in poly]


def _surf(s, poly, z, m):
    s.face(_at(poly, z), m)


def _round(path, radius=13., count=5):
    """Straight tangents with quadratic bends. Preserve entrance alignments."""
    out = [path[0]]
    for a, b, c in zip(path, path[1:], path[2:]):
        r = min(radius, .44*_dist(a, b), .44*_dist(b, c))
        p = _xy(b, a, r/_dist(a, b))
        q = _xy(b, c, r/_dist(b, c))
        for i in range(count+1):
            t = i/count
            out.append(_xy(_xy(p, b, t), _xy(b, q, t), t))
    out.append(path[-1])
    return out


def _section(path):
    ds = [_axis(a, b) for a, b in zip(path, path[1:])]
    m = [ds[0]]
    for (u, v), (a, b) in zip(ds, ds[1:]):
        norm = max(.8, 1+u*a+v*b)
        m.append(((u+a)/norm, (v+b)/norm))
    return m+[ds[-1]]


def _offset2(path, vec, lo, hi):
    return [(_across(p, v, lo), _across(p, v, hi)) for p, v in zip(path, vec)]


def _band(s, path, lo, hi, z, mat, h=0.):
    cols = _offset2(path, _section(path), lo, hi)
    for (a, d), (b, c) in zip(cols, cols[1:]):
        _surf(s, [a, b, c, d], z, mat)
        if h:
            s.face(_at([a, b], z-h)+_at([b, a], z), mat)
            s.face(_at([c, d], z-h)+_at([d, c], z), mat)
    if h:
        for a, b in (cols[-1], cols[0][::-1]):
            s.face(_at([a, b], z-h)+_at([b, a], z), mat)


def _samples(path, step, start, end=0.):
    lengths = [_dist(a, b) for a, b in zip(path, path[1:])]
    stop, t = sum(lengths)-end, start
    at = 0.
    for a, b, l in zip(path, path[1:], lengths):
        while t < at+l and t < stop:
            yield _xy(a, b, (t-at)/l), _axis(a, b), t
            t += step
        at += l


def _mark(s, p, tangent, w, d, z, m):
    _surf(s, [_across(p, tangent, v*d/2, u*w/2)
              for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]], z, m)


class _Frame:
    """Local coordinates +x along a kerb or shop, +y into its parcel."""
    def __init__(self, s, x, y, angle=0., base=5.):
        self.s = s
        self.o = (x, y)
        self.angle = angle
        self.t = cos(angle), sin(angle)
        self.z = base

    def pt(self, p):
        return (*_across(self.o, self.t, p[1], p[0]), self.z+p[2])

    def group(self, name):
        self.s.group(PREFIX+'Fleet.'+name.split('.')[-1])

    def box(self, p, v, m, yaw=0.):
        self.s.box(self.pt(p), v, m, yaw=self.angle+yaw)

    def beam(self, a, b, w, h, mat):
        self.s.beam(self.pt(a), self.pt(b), w, h, mat)

    def rod(self, a, b, r, mat, n=8):
        self.s.rod(self.pt(a), self.pt(b), r, mat, n=n)

    def face(self, p, mat):
        self.s.face([self.pt(q) for q in p], mat)

    def loft(self, rings, mat, cap=True):
        self.s.loft([[self.pt(p) for p in ring] for ring in rings], mat, cap)

    def slab(self, poly, z0, z1, mat):
        self.s.slab([_across(self.o, self.t, y, x) for x, y in poly],
                    self.z+z0, self.z+z1, mat)


def _bounds(p):
    x, y = zip(*p)
    return min(x), min(y), max(x), max(y)


def _cells(x, y, u, v, size=24):
    for i in range(floor(x/size), floor(u/size)+1):
        for j in range(floor(y/size), floor(v/size)+1):
            yield i, j


def _hits(x, y, edges):
    n = 0
    for (a, b), (c, d) in edges:
        if (b > y) != (d > y) and x < a+(y-b)*(c-a)/(d-b):
            n ^= 1
    return n


def _near(x, y, p, q, limit):
    u, v = q[0]-p[0], q[1]-p[1]
    a, b = x-p[0], y-p[1]
    t = min(1., max(0., (a*u+b*v)/max(.0001, u*u+v*v)))
    return (a-u*t)**2+(b-v*t)**2 < limit**2


# These footprints have authored entrances above the chart's foundation plates.
_OLD = [(35, 1956, 176, 2118), (595, 1869, 850, 2106),
        (361, 2554, 519, 2705), (865, 2340, 995, 2478),
        (487, 2140, 576, 2237), (414, 2354, 492, 2431)]


def _outside(x, y, pad=0.):
    return (x < 90+pad or x > 985-pad or y < 1797+pad or y > 2735-pad
            or any(a-pad < x < c+pad and b-pad < y < d+pad for a, b, c, d in _OLD))


class _Parcels:
    """Original ring edges, including inner courts. No external GIS dependency."""
    def __init__(self, g):
        self.buildings = defaultdict(list)
        self.fronts = []
        self.road_bins = defaultdict(list)
        self.edges = []
        self.links = defaultdict(list)
        self.objects = defaultdict(list)
        self.trees, self.lamps = [], []
        for key, typ, uid, name, bottom, top, x, y, parts, grade in g['sites']:
            if x < -260 or x > 1320 or y < 1410 or y > 3050:
                continue
            for rings, _ in parts:
                p = [(v[0], v[1]) for v in rings[0]]
                a, b, c, d = _bounds(p)
                if c < 81 or d < 1790 or b > 2770 or a > 1000:
                    continue
                part = [(u[:2], v[:2]) for r in rings for u, v in _edge(r)]
                for cell in _cells(a-5, b-5, c+5, d+5):
                    self.buildings[cell].append((a, b, c, d, part))
                if top > grade+18:
                    self.fronts.extend((u, v) for u, v in _edge(p) if _dist(u, v) >= 7)
        # Unioned asphalt. Scan to +X, keeping even the remote boundary crossings.
        for rings, _ in g['roadmesh']:
            for ring in rings:
                for u, v in _edge(ring):
                    a, b = u[:2]
                    c, d = v[:2]
                    if max(a,c) < 65 or max(b,d) < 1778 or min(b,d) > 2760:
                        continue
                    p, q = (a,b), (c,d)
                    for j in range(floor(min(b,d)/24), floor(max(b,d)/24)+1):
                        self.road_bins[j].append((p,q))
                    if min(a,c) < 1020 and _dist(p,q) > 1.6:
                        self.edges.append((p,q))

    def asphalt(self, x, y):
        return _hits(x, y, self.road_bins.get(floor(y/24), ()))

    def parcel(self, x, y, pad=0.):
        if _outside(x, y, pad):
            return True
        cell = floor(x/24), floor(y/24)
        for a, b, c, d, part in self.buildings.get(cell, ()):
            if a-pad <= x <= c+pad and b-pad <= y <= d+pad:
                if _hits(x,y,part) or (pad and any(_near(x,y,u,v,pad) for u,v in part)):
                    return True
        return False

    def set_link(self, index, path, w):
        for p, q in zip(path, path[1:]):
            a,b,c,d = _bounds([p,q])
            r = w+8
            for cell in _cells(a-r,b-r,c+r,d+r):
                self.links[cell].append((p,q,w,index))

    def link(self, x, y, pad=0., skip=None):
        cell = floor(x/24), floor(y/24)
        return any(i != skip and _near(x, y, p, q, w+pad)
                   for p, q, w, i in self.links.get(cell, ()))

    def cover(self, a, b, c, d):
        for key in _cells(a-6,b-6,c+6,d+6):
            self.objects[key].append((a,b,c,d))

    def reserve(self, x, y, r):
        if self.parcel(x, y, min(4.,r)) or self.link(x, y, .81) or self.asphalt(x, y):
            return False
        if any(a-r < x < c+r and b-r < y < d+r
               for a,b,c,d in self.objects.get((floor(x/24),floor(y/24)), ())):
            return False
        self.cover(x-r,y-r,x+r,y+r)
        return True


def _connections():
    # Endpoints meet the two surveyed slips and WK.02 at the shared stationing.
    # Width is measured to the kerb, including the shoulder, not the footway.
    links = [
        ('Austin',12.94, [(392,1934.22),(447,1935.6),(480,1936.84),
                           (520,1940.17),(582,1948.33),(620.45,1951.84)]),
        ('LinCheung',9.61, [(477,1936),(476,1965),(476,2004),(478,2045),(479.3,2073)]),
        ('Arts',5.52, [(125,1922),(131,1886),(164,1867.6),(231,1868),(323,1868),
                       (414,1872),(478,1879),(514,1887),(528,1941)]),
        ('Museum',4.68, [(323,1868),(325,1901),(327,1933),(328,1993),(328,2054)]),
        ('Elements',4.45, [(183,1934),(182,1976),(182,2019),(217,2054),(328,2054),
                            (366,2057),(386,2086),(449,2087),(466,2087)]),
        ('Cullinan',5.14, [(245,2054),(248,2114),(256,2153),(278,2197),(282,2271),
                            (271,2319),(226,2328),(158,2330)]),
        ('Deck',4.23, [(112,2198),(224,2189),(288,2196),(332,2210),(375,2207),
                         (411,2210),(438,2209),(468,2205)]),
        ('JordanBypass',7.85, [(350,2417),(392,2405),(401,2365),(413,2345),
                                (456,2341),(496,2347),(539,2352)]),
        ('Hsr',4.65, [(561,1946),(562,1975),(562,2025),(553,2044),(523,2047),
                       (506,2042),(476,2030)]),
        ('HoiWang',6.45, [(611,2340),(595,2388),(581,2469)]),
        ('PierApron',4.71, [(363,2425),(362,2468),(378,2501),(424,2524),
                            (484,2528),(536,2516),(582,2493)]),
        ('WuiMan',4.18, [(684,2190),(643,2170),(635,2141),(665,2122),(715,2131)]),
        ('Terminal',4.6, [(476,1993),(505,1994),(535,1994),(562,1994)]),
        ('SouthJunction',5.1, [(482,1934),(485,1905),(478,1879)]),
        ('ICCTransfer',5.04, [(207,1945),(230,1947),(259,1949),(322,1950),(364,1951),
                               (414,1954),(455,1965),(476,1974)]),
    ]
    return [(name, w, _round(path, 18 if w > 7 else 13, 4)) for name, w, path in links]


def _way(s, db, name, w, line, i):
    s.group(PREFIX+'Street.'+name)
    top = 5.067 + i*.0012
    _band(s, line, -w, w, top, 'kw_road2' if i in (2,4,6,10) else 'kw_road')
    # Small longitudinal repairs give the long arcs an unbroken silhouette.
    if w >= 7:
        _band(s, line, -.42, .42, top+.003, 'kw_road2')
    for p, t, chainage in _samples(line, 6.18, 2.1, 2.1):
        if db.link(*p, 1.3, i) or db.parcel(*p):
            continue
        if w > 7:
            for k in (-1,1):
                _mark(s, _across(p,t,.178*k), t, 6.08,.111,5.098,'kw_paint')
                for j in range(1,round(w/4)):
                    _mark(s,_across(p,t,w*j*k/round(w/4)),t,2.59,.121,5.102,'kw_paint')
        else:
            _mark(s,p,t,2.36,.125,5.101,'kw_paint')
        if w > 6 and int(chainage/6.18)%7 == 3:
            for k in (-1,1):
                q = _across(p,t,.57*w*k)
                _mark(s,q,t,2.81,.24,5.108,'kw_paint')
                for j in (-1,1):
                    a,b = _across(q,t,.63*j,.61*k), _across(q,t,0,1.48*k)
                    _band(s,[a,b],-.115,.115,5.109,'kw_paint')
    for side in (-1,1):
        wide = 3.87 if w > 7 else 2.73
        coords = _offset2(line,_section(line),side*w,side*(w+wide))
        for (p,outer),(q,far) in zip(coords,coords[1:]):
            l = _dist(p,q)
            if l < .06:
                continue
            n = max(1,ceil(l/3.61))
            t = _axis(p,q)
            for j in range(n):
                a,b = _xy(p,q,j/n),_xy(p,q,(j+1)/n)
                c,d = _xy(outer,far,(j+1)/n),_xy(outer,far,j/n)
                m = _xy(a,b,.5)
                pt = _xy(m,_xy(c,d,.5),.42)
                if db.parcel(*pt,.11) or db.link(*pt,1.25,i) or db.asphalt(*pt):
                    continue
                _surf(s, [a,b,c,d][::side],5.177+i*.001,'kw_walk' if j%4 else 'kw_stone')
                _band(s,[a,b],min(0,.22*side),max(0,.22*side),5.203,'kw_edge',.18)
                for inset in (.31,.56):
                    _mark(s,_across(m,t,-side*inset),t,l/n+.007,.118,5.095,'kw_tactile')
                if n > 6 and j%6 == 3:
                    _mark(s,_across(m,t,-side*.72),t,.82,.45,5.101,'kw_rill')
                    for k in range(7):
                        _mark(s,_across(m,t,-side*.72,(k-3)*.108),t,.046,.405,5.103,'kw_tube')
        for j,(p,t,dist) in enumerate(_samples(line, 10.1, 5.5+side*2.4, 5.1)):
            if db.link(*p,4.1,i):
                continue
            if j%3 == (side+1)//2:
                xy = _across(p,t,side*(w+.91))
                if db.reserve(*xy,.9):
                    db.lamps.append((*xy,atan2(t[1],t[0]) - side*pi/2, w>6.))
            else:
                xy = _across(p,t,side*(w+wide+1.32))
                if db.reserve(*xy,2.6):
                    db.trees.append((*xy,1.0,True))


def _perimeters(s, db):
    # Walks follow the surveyed union boundary. On CCW exterior rings and CW
    # voids, the unpaved side is always the right hand side of the tangent.
    s.group(PREFIX+'Curb.Chart')
    for a,b in db.edges:
        t = _axis(a,b)
        l = _dist(a,b)
        if l < 3.2:
            continue
        n = ceil(l/7.14)
        for i in range(n):
            m = _xy(a,b,(i+.5)/n)
            check = _across(m,t,-1.65)
            if db.parcel(*check) or db.link(*check,1.4) or db.asphalt(*check):
                continue
            if not db.asphalt(*_across(m,t,.53)):
                continue
            wide = 2.64 if l < 16 else 3.65
            p,q = _xy(a,b,i/n), _xy(a,b,(i+1)/n)
            _band(s,[p,q],-wide,-.14,5.142,'kw_stone' if i%5 else 'kw_walk')
            _band(s,[p,q],-.193,.012,5.165,'kw_edge',.15)
            _band(s,[p,q],.29,.394,5.072,'kw_tactile')
            if l > 23:
                _band(s,[p,q],-wide,-wide+.286,5.155,'kw_rill')
            if l > 15 and (i+1)%5==2:
                xy = _across(m,t,-.91)
                if db.reserve(*xy,.98):
                    db.lamps.append((*xy,atan2(t[1],t[0])+pi/2, True))
            elif l > 11 and i%2==0:
                xy = _across(m,t,-wide-.57)
                if db.reserve(*xy,2.68):
                    db.trees.append((*xy,.92,True))
    # Engage the actual uneven frontages. Stagger service strips at the
    # building turns so that pedestrian apron widths vary with the parcel.
    s.group(PREFIX+'Curb.Frontages')
    for i,(a,b) in enumerate(db.fronts):
        t = _axis(a,b)
        l = _dist(a,b)
        m = _across(_xy(a,b,.5),t,-2.74)
        if db.parcel(*m,.24) or db.link(*m,1.9) or db.asphalt(*m):
            continue
        _band(s,[a,b],-3.87,-.06,5.118+(i%5)*.002,'kw_pale' if i%3 else 'kw_walk')
        _band(s,[a,b],-3.92,-3.68,5.132,'kw_joint')
        _band(s,[a,b],-1.55,-1.39,5.133,'kw_bond')
        for p,v,_ in _samples([a,b],3.7,1.85,.3):
            _mark(s,_across(p,v,-1.93),v,.073,3.65,5.134,'kw_joint')
        if l >= 17:
            for p,v,_ in _samples([a,b],11.,4.8,4.):
                xy = _across(p,v,-5.25)
                if db.reserve(*xy,2.49):
                    db.trees.append((*xy,.84,True))


def _junction(s, x, y, angle, a, b):
    f = _Frame(s,x,y,angle)
    # Yellow boxed junction, two-stage crossing, bollards and signal stems.
    for k in (-1,1):
        for j in range(-5,6):
            y0 = j*4.43
            left, right = max(-a,-b-y0), min(a,b-y0)
            if right-left > .18:
                _band(s,[f.pt((left,(left+y0)*k,0))[:2],f.pt((right,(right+y0)*k,0))[:2]],
                      -.076,.076,5.123,'kw_tactile')
        f.box((a*k,0,.12),(.146,2*b,.009),'kw_tactile')
        f.box((0,b*k,.12),(2*a,.146,.009),'kw_tactile')
        for j in range(int(b/.61)*2):
            f.box((k*(a+5.58),-b+.33+j*.61,.119),(3.15,.29,.01),'kw_tactile')
        f.box((k*(a+8.34),k*b*.51,.119),(.31,b-.47,.009),'kw_paint')
        for j in (-1,1):
            sx,sy = k*(a+2.56),j*(b+1.42)
            f.rod((sx,sy,.02),(sx,sy,4.82),.083,'kw_tube')
            f.rod((sx,sy,.04),(sx,sy,.62),.158,'kw_slate')
            f.box((sx,sy,3.68),(.36,.39,1.16),'kw_slate')
            for v in range(3):
                z = 3.35+.33*v
                f.rod((sx+.16*k,sy,z),(sx+.235*k,sy,z),.134,
                      ('kw_led' if k != j else 'kw_rail') if v == (0 if k!=j else 2) else 'black')
                f.box((sx+.258*k,sy,z+.131),(.184,.295,.029),'kw_slate')
            f.box((sx,sy,4.56),(.52,.42,.3),'kw_marine')
            f.box((sx+.104*k,sy,1.14),(.16,.15,.23),'kw_tactile')


def _plazas(s, db):
    # The edge of Art Park (south), the ICC forecourt, station square, the four
    # transfer core thresholds. Paving lies below the existing chart asphalt.
    s.group(PREFIX+'Precinct.Paving')
    for k,(path,width) in enumerate([
        ([(94,1848),(279,1842),(411,1844),(521,1857),(592,1860)],43),
        ([(97,1899),(217,1896),(415,1901),(562,1912),(589,1918)],33),
        ([(181,1952),(379,1960),(535,1969),(591,1971)],16),
        ([(181,2046),(374,2053),(595,2056)],39),
        ([(112,2142),(376,2143),(482,2145)],24),
        ([(212,2278),(259,2230),(406,2217),(475,2225)],26),
        ([(199,2309),(315,2313),(408,2300),(498,2306)],19),
        ([(320,2456),(391,2431),(467,2438),(588,2405)],34),
        ([(357,2545),(440,2540),(533,2544)],12),
        ([(575,2126),(654,2131),(748,2156)],19),
        ([(594,2207),(640,2215),(755,2253)],18),
        ([(804,2311),(902,2313),(984,2312)],23),
        ([(526,1826),(636,1822),(726,1820),(790,1821)],23),
    ]):
        route = _round(path,24,4)
        _band(s,route,-width,width,5.009+k*.0013,'kw_walk' if k%2 else 'kw_stone')
        for side in (-1,1):
            _band(s,route,side*(width*.79)-.93,side*(width*.79)+.93,5.029,'kw_joint')
            _band(s,route,side*(width*.77)-.12,side*(width*.77)+.12,5.031,'kw_pale')
        for p,t,_ in _samples(route,7.8,2.6,2.6):
            _mark(s,p,t,.106,width*1.94,5.032,'kw_joint')

    s.group(PREFIX+'Precinct.Promenades')
    # Split-level blocks open at pedestrian axes; keep these clear for QA.
    for j,(route,w,material) in enumerate([
        ([(94,1805),(191,1803),(248,1808),(322,1815),(431,1813),(546,1816),(663,1812)],4.6,'kw_pale'),
        ([(226,1802),(227,1833),(233,1850),(246,1879),(252,1908),(256,1922)],3.6,'kw_brick'),
        ([(116,1851),(182,1842),(260,1846),(302,1854),(353,1859),(430,1860),(508,1868)],3.2,'kw_pale'),
        ([(461,1802),(465,1846),(456,1898),(459,1920)],5.2,'kw_brick'),
        ([(181,2026),(282,2026),(344,2027),(390,2030)],4.2,'kw_pale'),
        ([(196,2090),(336,2090),(397,2087),(452,2072)],4.5,'kw_brick'),
        ([(211,2054),(203,2159),(223,2195),(237,2260),(239,2310)],4.2,'kw_pale'),
        ([(287,2059),(291,2117),(312,2163),(312,2259),(333,2318)],3.9,'kw_pale'),
        ([(249,2281),(329,2284),(409,2281),(466,2262)],3.3,'kw_brick'),
        ([(495,2007),(523,2007),(564,2004),(590,2004)],3.15,'kw_pale'),
        ([(602,2115),(611,2178),(634,2215),(639,2256)],4.9,'kw_pale'),
        ([(393,2496),(513,2489),(582,2474)],5.3,'kw_brick'),
        ([(760,2355),(814,2343),(862,2341),(976,2330)],3.62,'kw_pale'),
    ]):
        line = _round(route,18,5)
        _band(s,line,-w,w,5.034+.00045*j,material)
        for side in (-1,1):
            _band(s,line,side*(w-.22)-.11,side*(w-.22)+.11,5.041,'kw_joint')
        _band(s,line,.43,.69,5.042,'kw_tactile')
        for p,t,_ in _samples(line,4.3,1.21,1.):
            _mark(s,p,t,.051,2*w,5.043,'kw_joint')
        for p,t,_ in _samples(line,3.,1.,1.):
            db.cover(p[0]-2.32,p[1]-2.32,p[0]+2.32,p[1]+2.32)


def _planting(s, db):
    # Taper planted islands towards approach paths. Walks are inset around
    # a common stone seat edge with level, unobstructed entries at each end.
    s.group(PREFIX+'Precinct.RainGardens')
    rng = Random(7315)
    for i,(route,w) in enumerate([
        ([(108,1820),(133,1817),(174,1814),(205,1823)],7.13),
        ([(147,1835),(175,1830),(211,1836)],3.14),
        ([(247,1824),(273,1825),(289,1831),(305,1842)],8.52),
        ([(269,1801),(299,1803),(333,1804),(351,1802)],3.14),
        ([(348,1828),(359,1844),(368,1850)],4.91),
        ([(468,1827),(498,1824),(536,1829),(567,1842)],9.42),
        ([(528,1856),(564,1868),(589,1857)],4.2),
        ([(155,1891),(188,1888),(220,1896)],6.61),
        ([(267,1887),(295,1894),(305,1904)],6.32),
        ([(344,1891),(370,1893),(396,1890),(433,1892)],7.92),
        ([(375,1909),(401,1911),(432,1909),(451,1903)],3.62),
        ([(539,1911),(558,1906),(595,1908)],4.1),
        ([(612,1804),(660,1808),(689,1803),(722,1801)],4.02),
        ([(640,1848),(680,1841),(711,1845),(750,1861)],7.03),
        ([(193,2035),(222,2035),(248,2043)],3.2),
        ([(269,2044),(291,2041),(315,2044)],2.6),
        ([(196,2072),(212,2070),(232,2077)],5.8),
        ([(193,2106),(223,2112),(231,2138)],6.87),
        ([(266,2070),(296,2070),(317,2075),(348,2073)],4.61),
        ([(267,2102),(282,2117),(281,2146),(274,2159)],6.03),
        ([(316,2107),(317,2136),(325,2169),(354,2182)],6.78),
        ([(125,2144),(148,2156),(173,2156),(189,2174)],8.16),
        ([(227,2154),(236,2165),(246,2177)],4.1),
        ([(222,2210),(249,2223),(259,2256),(246,2286)],5.26),
        ([(330,2225),(343,2248),(361,2263)],5.57),
        ([(294,2298),(314,2306),(330,2304),(359,2292)],6.15),
        ([(491,2010),(516,2012),(537,2023)],3.09),
        ([(613,2120),(621,2146),(626,2184)],5.18),
        ([(700,2158),(721,2165),(744,2167),(767,2165)],3.77),
        ([(474,2438),(521,2427),(565,2423)],8.04),
        ([(284,2486),(315,2485),(339,2500),(346,2526)],11.45),
        ([(313,2552),(357,2542),(401,2549)],6.09),
        ([(395,2463),(427,2466),(465,2464),(501,2453)],8.0),
        ([(593,2402),(662,2381),(721,2368)],7.02),
        ([(830,2323),(871,2326),(923,2320)],3.64),
    ]):
        path = _round(route,17,4)
        # Sample a smooth spindle and reject slices over the surveyed asphalt,
        # foundations and curb radii. Every raised patch gets an edge return.
        length = sum(_dist(a,b) for a,b in zip(path,path[1:]))
        prev = None
        for j,(p,t,d) in enumerate(_samples(path,length/18,0.,0.)):
            r = max(.34,w*max(.001,sin(pi*(d/length+.024)))**.57)
            left = _across(p,t,r)
            right = _across(p,t,-r)
            if any(db.parcel(*v,.16) or db.link(*v,2.98) or db.asphalt(*v) for v in (p,left,right)):
                prev = None
                continue
            if prev:
                a,b = prev
                _surf(s,[a,right,left,b],5.0316,'kw_grass' if i%3==0 else 'kw_turf')
                for u,v in [(a,right),(left,b)]:
                    _band(s,[u,v],-.101,.095,5.111,'kw_edge',.107)
                if j%4==0:
                    v = _xy(a,right,.5)
                    if db.reserve(*v,1.):
                        s.beam((*a,5.188),(*right,5.188),.447,.32,'kw_joint')
                        s.beam((*a,5.374),(*right,5.374),.462,.078,'kw_timber')
            prev = right,left
            if j%2 == 0:
                q = _across(p,t,rng.uniform(-.58,.58)*r)
                if db.reserve(*q,2.79):
                    db.trees.append((*q,rng.uniform(.88,1.29),False))


def _arcade(s, name, x, y, angle, bays, pitch, h, depth, span):
    """Street-facing shop rooms with rear walls, open entrances and a folded
    aluminium roof. The glazed slot above each bay shades a continuous arcade.
    Local Y=0 faces the footway; bays increase towards local +X.
    """
    s.group(PREFIX+'Arcade.'+name)
    f = _Frame(s,x,y,angle)
    B = f.box
    length = bays*pitch
    rear = depth*.5
    B((0,rear,.064),(length+.7,depth+.76,.127),'kw_stone')
    B((0,depth-.16,h/2),(length,.32,h),'kw_tile')
    B((0,rear,h),(length+.82,depth+1.04,.28),'kw_slate')
    B((0,depth-.03,h+.29),(length+.95,.26,.44),'kw_tube')
    B((0,-.46,h-.21),(length+.95,.22,.35),'kw_bronze')
    for i in range(bays+1):
        u = i*pitch-length*.5
        B((u,rear,h/2),(.36,depth,h-.04),'kw_joint')
        B((u,-.13,h*.5),(.46,.44,h),'kw_tube')
        B((u,-.366,h*.5),(.112,.051,h-.2),'kw_inox')
        f.beam((u,-span+.68,.13),(u,-span+.34,h+.83),.22,.25,'kw_tube')
        f.beam((u,-span+.52,h*.62),(u,-span*.57,h+.39),.14,.18,'kw_inox')
        f.beam((u,-span,h+.77),(u,.04,h-.03),.21,.44,'kw_tube')
        B((u,-span+.68,.31),(.48,.51,.4),'kw_joint')
    for i in range(bays):
        u = (i+.5)*pitch-length/2
        tint = ('kw_marine','kw_shade','kw_amber','kw_rail','kw_tile')[i%5]
        # Storefront depth: opaque wares and a daylight gap at the door.
        B((u,depth-.52,h*.53),(pitch*.83,.52,h*.61),tint)
        B((u+pitch*.18,depth*.39,.66),(pitch*.38,1.04,1.08),'kw_bond')
        for j in range(4):
            B((u+pitch*.18,depth*.39,1.31+j*.46),(pitch*.372,.89,.072),'kw_enamel')
        B((u,.08,h-.56),(pitch-.38,.47,.91),tint)
        B((u,-.18,h-.764),(pitch*.63,.057,.066),'kw_lit')
        B((u,2.64,h-.22),(pitch*.81,.176,.13),'kw_lit')
        # Open central 1.9-m doorway, two glazed returns.
        for k in (-1,1):
            width = (pitch-2.41)*.5
            B((u+k*(.97+width*.5),.02,(h-.9)*.5),(width,.08,h-1.27),'kw_glaze')
            B((u+k*.98,-.03,(h-.95)*.5),(.107,.16,h-1.02),'kw_inox')
            B((u+k*(.97+width*.5),-.03,.24),(width,.14,.18),'kw_tube')
            B((u+k*(.97+width*.5),-.03,3.15),(width,.14,.079),'kw_bronze')
        for j in range(4):
            a = u+pitch*(j*.25-.5)
            b = a+.25*pitch
            f.face([(a,-span,h+.87),(b,-span,h+.87),(b,.11,h+.096),(a,.11,h+.096)],
                   'kw_glaze' if j==2 else 'kw_enamel')
            f.beam((a,-span,h+.872),(a,.11,h+.1),.079,.1,'kw_inox')
        B((u,-span,h+.79),(pitch,.22,.43),'kw_roof')
        B((u,-span+.22,h+.63),(pitch*.87,.184,.048),'kw_led')
        if i%3==0:
            B((u,depth*.62,h+.66),(2.87,1.91,1.14),'kw_grey')
            for j in range(5):
                B((u,depth*.62-.93,h+.35+j*.165),(2.81,.13,.062),'kw_inox')
            B((u,depth*.62,h+1.23),(3.04,2.12,.12),'kw_enamel')
        else:
            for j in range(2):
                B((u,depth*(.29+.42*j),h+.21),(pitch*.85,depth*.33,.12),'kw_window')
            B((u,depth*.5,h+.28),(.092,depth*.77,.09),'kw_inox')


def _pavilion(s, name, x, y, rot, length, width, rise):
    """Splayed entrance canopy. A ruled lantern runs above the open concourse.
    The side gutters have a different set-out from the diagonal roof ribs."""
    s.group(PREFIX+'Interchange.'+name)
    f = _Frame(s,x,y,rot)
    B = f.box
    n = 14 if length < 80 else 18
    halves = 10
    def skin(i,j,dz=0):
        u,v = i/n,(j/halves-.5)*2.
        xx = length*(u-.5) + width*.17*(1-v*v)
        yy = width*.47*v*(.83+.16*sin(u*pi))
        h = 6.84+rise*(.43+.53*sin(u*pi))*(1-v*v)+3.15*u + 1.26*v*cos(u*pi)
        return xx,yy,h+dz
    B((0,0,.064),(length-1,width-.29,.129),'kw_stone')
    for i in range(n+1):
        for j in range(halves):
            a,b = skin(i,j),skin(i,j+1)
            if i%2 == 0:
                f.beam(a,b,.29,.53,'kw_enamel')
            if i == n:
                continue
            c,d = skin(i+1,j+1),skin(i+1,j)
            f.beam(a,d,.13,.17,'kw_inox')
            mat = ('kw_glaze' if (j in (2,3,5,6,7) or (i+j)%7==0)
                   else 'kw_roof' if j in (0,9) else 'kw_enamel')
            f.face([a,d,c,b],mat)
            if 1 <= j <= 8 and (i+j)%2==0:
                f.beam(a,c,.127,.164,'kw_tube')
        if i%2:
            continue
        for k in (-1,1):
            j = 0 if k<0 else halves
            a = skin(i,j)
            u = a[0]-1.03
            v = a[1]*.81
            if i == 0:
                u += 3.54
            f.rod((u,v,.06),(u,v,.94),.46,'kw_tube',8)
            f.rod((u,v,.79),(u,v,a[2]*.61),.273,'kw_enamel',8)
            f.beam((u,v,a[2]*.58),a,.36,.52,'kw_enamel')
            f.beam((u,v,a[2]*.58),skin(i,j-2*k),.28,.43,'kw_enamel')
            f.beam((u,v,a[2]*.61),skin(min(i+2,n),j),.205,.26,'kw_tube')
            if i < n:
                f.beam(a,skin(i+2,j),.45,.38,'kw_inox')
                f.beam(skin(i,j,-.24),skin(i+2,j,-.24),.13,.115,'kw_lit')
        if i not in (0,n):
            u = (i/n-.5)*length
            for k in (-1,1):
                B((u,width*.206*k,.41),(length/n,1.08,.637),'kw_joint')
                B((u,width*.206*k,.746),(length/n+.126,1.17,.092),'kw_timber')
                B((u,width*.206*k,.942),(length/n-.22,.49,.477),'kw_hedge')
                B((u+.87,width*.206*k,1.148),(length/n*.42,.58,.278),'kw_fern')
    # Rain screens at the back. A strip of open floor leads into both halls.
    for i in range(1,n-1):
        if i in (n//2,n//2-1):
            continue
        a,b = skin(i,halves), skin(i+1,halves)
        p,q = (a[0],a[1],.123),(b[0],b[1],.123)
        f.face([q,p,a,b],'kw_glaze')
        f.beam(a,p,.159,.16,'kw_inox')
        f.beam((p[0],p[1],1.13),(q[0],q[1],1.13),.093,.1,'kw_tube')
        f.beam((p[0],p[1],4.36),(q[0],q[1],4.36),.15,.29,'kw_bronze')
    for i in (-1,1):
        B((i*length*.325,0,.141),(length*.28,.419,.022),'kw_tactile')
    for i in (-1,1):
        u = length*.382*i
        B((u,width*.251,1.4),(.55,1.43,2.59),'kw_marine')
        B((u-.31,width*.251,1.53),(.127,1.22,1.65),'kw_window')
        B((u-.36,width*.251,2.495),(.104,1.33,.13),'kw_led')


def _bus_stop(s,code,x,y,rot,n):
    s.group(PREFIX+'Shelters.'+code)
    f = _Frame(s,x,y,rot)
    B = f.box
    length = n*3.9
    B((0,0,.097),(length+1.2,3.51,.197),'kw_stone')
    B((0,-1.61,.205),(length+1.14,.27,.034),'kw_tactile')
    for i in range(n+1):
        u = 3.9*i-length*.5
        B((u,.89,1.84),(.136,.182,3.41),'kw_tube')
        B((u,.89,.28),(.354,.35,.193),'kw_inox')
        f.beam((u,1.53,3.29),(u,-1.52,3.6),.134,.18,'kw_tube')
        f.beam((u,.88,2.45),(u,-.52,3.47),.081,.084,'kw_tube')
        if i==n:
            break
        v = u+1.95
        B((v,.9,1.68),(3.73,.043,2.57),'kw_glaze')
        f.beam((u,-1.27,3.495),(u+3.9,-1.27,3.495),.115,.07,'kw_lit')
        f.face([(u,-1.5,3.65),(u+3.9,-1.5,3.65),(u+3.9,1.53,3.343),(u,1.53,3.343)],
               'kw_enamel' if i%3 else 'kw_glaze')
        B((v,-1.55,3.58),(3.88,.166,.29),'kw_rail' if i%3==0 else 'kw_marine')
        for k in (-1,1):
            B((v+k, .36,.393),(.105,.41,.393),'kw_tube')
        for j in range(4):
            B((v,.145+j*.123,.617),(3.12,.109,.071),'kw_timber')
    B((-length/2-.35,-.99,1.77),(.19,.21,3.09),'kw_enamel')
    B((-length/2-.35,-.99,3.06),(.25,1.24,.77),'kw_rail')
    B((-length/2-.35,-.99,1.68),(.226,.876,1.27),'kw_marine')
    for k in range(4):
        B((-length/2-.48,-.99,1.41+.14*k),(.032,.593,.049),'kw_paint')


def _anchor_court(s,name,x,y,span):
    """Paired service galleries dress the ends of each load-bearing pier."""
    s.group(PREFIX+'Pier.'+name)
    f = _Frame(s,x,y)
    B = f.box
    for k in (-1,1):
        u = span*k
        B((u,-1.18,.344),(5.46,4.26,.711),'kw_joint')
        B((u,-1.25,.782),(5.72,4.23,.214),'kw_edge')
        B((u,-.88,3.22),(3.26,2.52,4.82),'kw_slate')
        for j in range(9):
            B((u,-2.2,1.37+j*.414),(3.16,.168,.127),'kw_tube')
        B((u,-.96,5.74),(4.37,3.51,.35),'kw_inox')
        for j in (-1,1):
            f.beam((u+j*1.73,-2.31,.83),(u+j*1.73,.82,7.91),.38,.49,'kw_tube')
            f.rod((u+j*1.15,-1.5,5.82),(u+j*1.15,-1.5,8.1),.18,'kw_inox')
            f.rod((u+j*1.15,-1.5,8.09),(u+j*1.15,.4,8.09),.18,'kw_inox')
        B((u,-2.719,5.66),(3.74,.15,.152),'kw_led')
        for j in (-1,1):
            B((u+j*2.28,-3.79,1.04),(.41,.43,2.03),'kw_slate')
            B((u+j*2.28,-3.79,1.71),(.432,.451,.153),'kw_tactile')


def _traffic(s):
    # Same wheel bases, liveries, bodywork and glazing as the Austin vehicles.
    import west
    for i,(x,y,turn) in enumerate([
            (264,1871.87,pi), (271,1871.87,pi), (280,1871.87,pi),
            (304,2052.05,0.), (513,1996.38,pi), (559.1,2022,-pi/2),
            (475.16,1989,-pi/2), (425,1926.18,.034),
            (335,1949.3,.017), (186.82,2327.29,pi-.03)]):
        f = _Frame(s,x,y,turn,4.981)
        west.road_taxi(f,0.,0.,'Stand%02d'%i)
    for i,(x,y,turn) in enumerate([
            (378.5,1866.94,.044), (564.81,2016,pi/2),
            (278,2056.55,pi), (482,2013,pi/2)]):
        f = _Frame(s,x,y,turn,4.994)
        west.bus(f,0.,0.)


def _fixed(s, db):
    places = [
        (364,1817,451,1854), (569,1967,594.8,2047),
        (201,2014,313,2044), (266,2079,343,2100),
        (145,1847,201,1860), (362,1898,441,1910),
        (490,1974,546,1988), (603,2165,633,2222),
        (380,2432,452,2457), (481,2353,509,2431),
        (251,1873,293,1880), (361,1859,394,1866),
        (567,2005,571,2027), (263,2059,293,2064),
        (482,2002,491,2031), (462,1920,494,1955),
        (316,1912,339,1953), (310,1858,336,1881),
        (222,1865,308,1870), (346,1856,438,1862),
        (235,2087,332,2093), (542,1999,593,2003),
    ]
    for area in places:
        db.cover(*area)
    _pavilion(s,'Cultural',406,1835,0,78.,31.,9.2)
    _pavilion(s,'Station',582.4,2002,-pi/2,69.,22.7,13.86)
    _arcade(s,'Elements',264,2037.2,pi,12,6.37,5.94,8.23,4.3)
    _arcade(s,'Gallery',303,2081,pi,9,6.41,5.1,7.29,4.08)
    _arcade(s,'Quay',172,1853.5,pi,5,8.18,5.36,6.85,4.53)
    _arcade(s,'Austin',396,1902.6,0,9,7.13,6.63,7.09,4.24)
    _arcade(s,'TaxiCourt',517,1983,pi,6,6.78,5.12,8.14,4.03)
    _arcade(s,'Rail',610,2198,-pi/2,6,6.07,5.15,8.11,4.12)
    _arcade(s,'Ops',419,2444,0,7,8.29,5.61,9.31,5.4)
    for args in [('North',440,2562,53.),('East',930,2348.5,42.),
                 ('Blade',453,2362,24.)]:
        _anchor_court(s,*args)
    _bus_stop(s,'Arts',378.5,1863.01,pi+.044,5)
    _bus_stop(s,'Taxi',274,1875.6,0,4)
    _bus_stop(s,'Rail',568.55,2017,-pi/2,6)
    _bus_stop(s,'Shopping',278,2060.59,0,6)
    _bus_stop(s,'Express',487.8,2012,-pi/2,5)
    s.group(PREFIX+'Street.Crossings')
    _junction(s,477,1936.68,.065,9.51,12.77)
    _junction(s,327,1933,.018,5.52,12.97)
    _junction(s,323,1868,.016,5.12,5.55)
    _traffic(s)


def _light(s,x,y,angle,big):
    f = _Frame(s,x,y,angle)
    h = 9.15 if big else 6.64
    d = 2.94 if big else 1.89
    f.box((0,0,.163),(.52,.51,.293),'kw_joint')
    f.rod((0,0,.28),(0,0,.972),.157,'kw_tube',6)
    f.rod((0,0,.96),(0,0,h-.38),.091,'kw_inox',6)
    f.beam((0,0,h-1.08),(.578,0,h-.26),.125,.152,'kw_tube')
    f.beam((.555,0,h-.283),(d,0,h),.124,.148,'kw_tube')
    f.box((d,0,h-.048),(1.08,.419,.153),'kw_tube')
    f.box((d,0,h-.143),(.926,.349,.079),'kw_led')
    if big:
        f.beam((0,0,h-2.45),(-1.34,0,h-2.03),.112,.14,'kw_tube')
        f.box((-1.368,0,h-2.073),(.813,.339,.13),'kw_tube')
        f.box((-1.368,0,h-2.15),(.74,.275,.068),'kw_lit')


def _crown(s,x,y,z,r,h,mat,rng):
    # Irregular lobes, broad bottom, offset crest; no camera-facing planes.
    n = 6
    theta = rng.random()*2*pi
    pts = [(cos(theta+i*pi/3)*rng.uniform(.83,1.16),
            sin(theta+i*pi/3)*rng.uniform(.82,1.17)) for i in range(n)]
    rings = []
    for dz,dx,dy,a in [(-.73,0.,0.,.42),(-.13,.042,.01,1.),(.67,.174,-.108,.55)]:
        rings.append([(x+r*(dx+u*a),y+r*(dy+v*a),z+h*(dz+rng.uniform(-.11,.11)))
                      for u,v in pts])
    s.loft(rings,mat)


def _tree(s,x,y,scale,planter,rng,near):
    height = rng.uniform(5.06,7.6)*scale
    z = 5.0+height*.58
    width = rng.uniform(.42,.6)*height
    angle = rng.uniform(0,2*pi)
    if planter:
        s.box((x,y,5.19),(1.36,1.36,.364),'kw_joint')
        s.box((x,y,5.376),(1.169,1.169,.024),'kw_soil')
    p = (x+.17*cos(angle),y+.16*sin(angle),z-.63)
    s.rod((x,y,5.013),p,height*.025,'kw_bark',n=5)
    shade = rng.choice([0,0,1,1,2,5])
    _crown(s,x,y,z+.92,.773*width,.316*height,'kw_leaf'+str(shade),rng)
    for j in range(3 if near else 2):
        a = angle+2*pi*j/(3 if near else 2)+rng.uniform(-.22,.22)
        q = x+cos(a)*.49*width,y+sin(a)*.49*width,z+height*rng.uniform(.09,.24)
        if near:
            s.rod((x,y,z-1.24),q,.082*scale,'kw_bark',n=4)
        _crown(s,*q,width*rng.uniform(.52,.76),height*rng.uniform(.21,.32),
               'kw_leaf'+str(rng.choice([1,2,3,4,5])),rng)
    if near:
        _crown(s,x+.25,y-.28,z+height*.297,.49*width,.184*height,
               'kw_leaf'+str(rng.choice([2,3,4])),rng)


class _Meter:
    """Conservative running face count without reading the exporter's batches."""
    def __init__(self,s):
        self.s = s
        self.tri = 0
        self.group = s.group
    def face(self,p,m):
        self.tri += len(p)-2
        self.s.face(p,m)
    def box(self,p,v,m,yaw=0.):
        self.tri += 12
        self.s.box(p,v,m,yaw=yaw)
    def beam(self,p,q,w,h,m):
        self.tri += 12
        self.s.beam(p,q,w,h,m)
    def rod(self,p,q,r,m,n=10):
        self.tri += 4*n
        self.s.rod(p,q,r,m,n=n)
    def slab(self,p,z0,z1,m):
        self.tri += 4*len(p)
        self.s.slab(p,z0,z1,m)
    def loft(self,rings,m,cap=True):
        self.tri += 2*len(rings[0])*len(rings)
        self.s.loft(rings,m,cap)


def build(s,g):
    """Install after west.build(s), which declares shared rolling-stock finishes."""
    _finish(s)
    s.camera('01.WK09_ArtsStreet',(305.,1867.94,6.83),(229.,1877.,15.9),lens=22.)
    s.camera('01.WK09_RailCourt',(516.85,1994.,6.84),(581.6,2004.3,12.5),lens=21.)
    db = _Parcels(g)
    links = _connections()
    for i,(_,w,line) in enumerate(links):
        db.set_link(i,line,w)
    s = _Meter(s)
    _fixed(s,db)
    _plazas(s,db)
    for i,(name,w,line) in enumerate(links):
        _way(s,db,name,w,line,i)
    _planting(s,db)
    _perimeters(s,db)
    # Spread the canopy budget across all approaches, with denser modelling
    # nearest the new public rooms. Stop before starting an incomplete object.
    rng = Random(2077053)
    rng.shuffle(db.lamps)
    rng.shuffle(db.trees)
    s.group(PREFIX+'Furniture.Lighting')
    nl = 0
    for lamp in db.lamps:
        if s.tri > 213000:
            break
        _light(s,*lamp)
        nl += 1
    nt = 0
    for item in db.trees:
        if s.tri > 261500:
            break
        x,y = item[:2]
        area = 'Harbour' if y<1932 else 'Rail' if x>485 else 'Court' if y<2235 else 'North'
        s.group(PREFIX+'Trees.'+area)
        near = y < 2130 and x < 615
        _tree(s,*item,rng,near)
        nt += 1
    print('WK ground | surface links',len(links),'street lamps',nl,'trees',nt,
          'estimated upper bound triangles',s.tri,flush=True)
