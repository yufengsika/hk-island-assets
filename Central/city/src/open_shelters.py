"""Independent, open-sided roofs at the Central waterfront.

Call furnish_open(world, marks, geo) after the other civic components. Nothing
in this file promotes an inferred height to the measured register. The roof
outline and CSUID come from LandsD, axes from the actual ring. Floor samples
use the *built* landscape grade, which differs from the raw DTM on reclamation.
Only the posts and seats obstruct walking. No virtual walls across an entry.
"""
import json
from collections import Counter
from math import atan2, cos, dist, pi, sin
import shapely as S
from shapely.geometry import Point, LineString, Polygon, box
from shapely.affinity import rotate, translate
from landscape import ground
from meshkit import QA, read, table

LAYER = '28 雨篷 / Open shelters'
table([
    ('OS Pearl', 'd3d6cc', .39, .38),
    ('OS Slate', '30585b', .33, .53),
    ('OS Canopy', '9ab3af', .185, .24, 0., .49, 'glass', .47),
    ('OS Bronze', '453e32', .31, .61),
    ('OS Soffit', 'e9e6d8', .61, .03, 0., 1., 'stone'),
    ('OS Timber', 'a26d4b', .44, .03, 0., 1., 'wood'),
    ('OS Lens', 'fff2d2', .32, .14, .27),
])

# Explicit allow-list. Other parts in the same year do not inherit this use.
PIERS = {
    '3480216354T20080325': 'P9 main',
    '3475616339T20080325': 'P9 landward cover',
    '3482116274T20091228': 'P10 main',
    '3478416260T20091228': 'P10 landward cover',
}
WEST = '3401816573T20080228'
JARDINE = '3445716039T20080229'
CIVIC = '3470715972T20080325'
SHORE = {'3479016231T20140310', '3479216224T20140310', '3479716210T20140310'}
WALK = {
    '3495916003T20140310', '3496616028T20140310', '3497116005T20140310',
    '3497716066T20140310', '3497816033T20140310', '3498716061T20140310',
}
PICK = SHORE | WALK | {JARDINE, CIVIC}
HOLD = {
    '3425216156T20080229': 'Exchange Square transfer podium and covered service way 107039666. Level unresolved.',
    '3435015896T20080229': 'Chater Road MTR threshold. Avoid projection over carriageway 995099067.',
    '3450515891T20080318': 'Statue Square works. Current access arrangement unconfirmed.',
    '3470915980T20080325': 'City Hall north extension. Vehicle clearance over way 1280909398 unknown.',
}
SOURCES = {
    'outline': 'https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building',
    'paths': 'https://www.openstreetmap.org/copyright',
    'promenadeFacilities': 'https://www.lcsd.gov.hk/tc/parks/cwdpc/index.html',
    'promenadePhase': 'https://www.cedd.gov.hk/tc/about-us/achievements/land/central-reclamation-phase-3/index.html',
    'plazaCanopy': 'https://www.mplus.org.hk/en/collection/objects/detail-drawing-plaza-canopy-water-proofing-connaught-centre-now-jardine-house-19711973-connaught-place-central-hong-kong-ca71-6-1-1-6-10/',
    'cityHall': 'https://www.aab.gov.hk/filemanager/aab/common/196meeting/aab_18_2021-22-f-en.pdf',
    'coveredWalk': 'https://www.openstreetmap.org/way/1267787233',
    'tamarPath': 'https://www.openstreetmap.org/way/765920589',
}
FOOT = {'footway', 'steps', 'pedestrian', 'path', 'cycleway'}


def _shape(row):
    return S.union_all([S.make_valid(Polygon(p[0], p[1:])) for p in row['p'] if len(p[0]) >= 3])


def _obstacle(obstacle):
    x, y, w, d, a, *mode = obstacle
    if mode and mode[0] == 'circle':
        return Point(x, y).buffer(w, quad_segs=5)
    return translate(rotate(box(-w, -d, w, d), a, origin=(0., 0.), use_radians=True), x, y)


class _Masks:
    """2D screening, conservative wherever the level of an object is unknown."""
    def __init__(self, geo, marks, world, rows):
        self.lines = [LineString(q[4]) for q in geo]
        self.roads = geo
        self.tree = S.STRtree(self.lines)
        self.other = []
        self.tags = []

        def put(kind, key, shape):
            if not shape.is_empty:
                self.other.append(shape)
                self.tags.append((kind, key))

        # Use the original polygons, including courtyards. The collision file
        # is simplified and discards podiums starting above a street.
        region = S.total_bounds([_shape(row) for row in rows])
        data = read('build')
        extra = QA / 'additional_measured_v1.0.json'
        if extra.exists():
            data.extend(json.loads(extra.read_text()))
        for b in data:
            if not b.get('p'):
                continue
            if not any(region[0]-150 < x < region[2]+150 and region[1]-150 < y < region[3]+150
                       for p in b['p'] for x, y in p[0][:1]):
                continue
            put('building', b['id'], _shape(b))
        for name, value in PIERS.items():
            for b in rows:
                if b['id'] == name:
                    put('pier', value, _shape(b))
        for i, ring in enumerate(marks.get('newWalls', [])):
            put('wall', i, S.make_valid(Polygon(ring)))
        for i, obstacle in enumerate(marks.get('obstacles', [])):
            put('fixed', i, _obstacle(obstacle))
        for i, stem in enumerate(marks.get('canopy', [])):
            put('trunk', i, Point(*stem[:2]).buffer(.56, quad_segs=6))
        for walk in marks.get('skywalks', []):
            if isinstance(walk, dict) and walk.get('line'):
                put('skywalk', walk['name'], LineString([p[:2] for p in walk['line']]).buffer(walk['width']/2))
        # AABB hits are listed separately, not claimed as surveyed overlaps.
        for item in world.json:
            if item['name'].startswith(('Bus bay ', 'Exchange Square · Boarding island ')):
                put('stationBBox', item['name'], box(*item['min'][:2], *item['max'][:2]))
        self.built = S.STRtree(self.other)

    def inspect(self, g):
        conflicts = {}
        paths, nearby = [], {}

        def log(kind, key):
            conflicts.setdefault(kind, set()).add(key)

        for j in self.tree.query(g.buffer(14.0)):
            kind, w, h, _, _, uid = self.roads[j]
            line = self.lines[j]
            d = line.distance(g) - w/2
            if d < 12.0:
                nearby[uid] = line
            if kind in FOOT and h < 1.0 and d < 1.10:
                paths.append(line.buffer(w/2, quad_segs=5))
            if d < .035:
                log('raisedWay' if h > 1 else ('walk' if kind in FOOT else 'carriageway'), uid)
        for j in self.built.query(g, predicate='intersects'):
            kind, key = self.tags[j]
            overlap = self.other[j].intersection(g).area
            # Coplanar contact with a host facade is expected. Do not reject
            # a shared edge because two rounded rings vary by millimetres.
            threshold = .05 if kind == 'building' else .001
            if overlap > threshold:
                log(kind, key)
            elif kind == 'building':
                log('abutment', key)
        return {k: sorted(v) for k, v in conflicts.items()}, S.union_all(paths), nearby


def _point(a, b, u):
    return (a[0] + (b[0]-a[0])*u, a[1] + (b[1]-a[1])*u)


def _foot(m, x, y, lo, hi, r, colour, obstacles):
    """Drain sleeve, flange, galvanised nuts and an independently collidable post."""
    m.pipe((x, y, lo-.10), (x, y, hi), r, colour, 12)
    m.pipe((x, y, lo-.09), (x, y, lo+.053), r+.060, 'Steel', 12)
    m.pipe((x, y, lo+.044), (x, y, lo+.205), r+.014, 'Steel', 12)
    for i in range(4):
        u, v = x+(r+.039)*cos(pi/2*i), y+(r+.039)*sin(pi/2*i)
        m.pipe((u, v, lo+.053), (u, v, lo+.074), .012, 'Chrome', 6)
    obstacles.append([x, y, r+.06, r+.06, 0., 'circle'])


def _axis(a, b, c):
    w, d = dist(a, b), dist(a, c)

    def point(u, v):
        return (a[0]+(b[0]-a[0])*u/w+(c[0]-a[0])*v/d,
                a[1]+(b[1]-a[1])*u/w+(c[1]-a[1])*v/d)
    return point, w, d


def _glass_portico(m, g, ring, z, paths, barriers):
    # At Jardine the ten-vertex polygon includes very small edge offsets.
    # Keep that boundary rather than replacing it with a bounding rectangle.
    pt, w, d = _axis(ring[1], ring[0], ring[5])
    h = z + 4.52
    spine = w*.5
    pts = [d*t for t in (.271, .505, .755)]
    if not all(g.contains(Point(pt(spine, v)).buffer(.26)) and
               paths.disjoint(Point(pt(spine, v)).buffer(.39)) for v in pts):
        return 'central support clashes with pedestrian route'
    m.extrude(g, h-.023, h+.022, 'OS Canopy')
    m.extrude(g.difference(g.buffer(-.116)), h-.26, h-.023, 'OS Bronze')
    m.extrude(g.difference(g.buffer(-.036)), h+.022, h+.068, 'Steel')

    def beam(a, b, at, width, height, mat):
        for segment in S.get_parts(LineString([pt(*a), pt(*b)]).intersection(g.buffer(-.068))):
            if segment.geom_type == 'LineString' and segment.length > .13:
                m.bar((*segment.coords[0], at), (*segment.coords[-1], at), width, height, mat)
    for j in range(1, 8):
        x = w*j/8
        beam((x, -.2), (x, d+.2), h-.09, .066, .128, 'OS Bronze')
        beam((x, -.2), (x, d+.2), h+.039, .044, .036, 'Alloy')
    for j in range(1, 16):
        v = d*j/16
        beam((-.16, v), (w+.16, v), h-.066, .058, .09, 'OS Bronze')
        beam((-.16, v), (w+.16, v), h+.036, .044, .029, 'Steel')
    for x in (spine, .29, w-.29):
        beam((x, 0), (x, d), h-.202, .15, .193, 'OS Bronze')
        for j in range(4):
            beam((x, d*j/4+.51), (x, d*(j+1)/4-.51), h-.304, .075, .02, 'OS Lens')
    for v in pts:
        x, y = pt(spine, v)
        _foot(m, x, y, ground(x, y)+.024, h-.114, .167, 'OS Bronze', barriers)
        beam((0, v), (w, v), h-.24, .174, .227, 'OS Bronze')
        for side in (-1, 1):
            u = spine+side*w*.442
            m.bar((*pt(spine, v), h-1.069), (*pt(u, v), h-.31), .132, .149, 'OS Bronze')
            m.pipe((*pt(u, v), h-.382), (*pt(u, v), h-.138), .106, 'Steel', 10)
        for t in (.243, 1.041):
            m.pipe((x, y, h-t-.042), (x, y, h-t+.042), .199, 'Alloy', 12)
    return None


def _civic_portico(m, g, ring, z, paths, barriers):
    # The adjacent *separate* northern piece reaches a service road. Leave
    # that unmodelled. Only the six-point threshold nearest City Hall is used.
    pt, w, d = _axis(ring[3], ring[2], ring[5])
    h = z + 3.68
    posts = [pt(u, d-.61) for u in (.38, w-.5)]
    if any(not paths.disjoint(Point(q).buffer(.28)) or
           not g.contains(Point(q).buffer(.22)) for q in posts):
        return 'civic approach obstructed'
    m.extrude(g, h-.179, h+.036, 'OS Soffit', 'Roof')
    m.extrude(g.difference(g.buffer(-.101)), h+.036, h+.114, 'OS Pearl')
    m.extrude(g.difference(g.buffer(-.094)), h-.247, h-.179, 'OS Bronze')
    for x, y in posts:
        _foot(m, x, y, ground(x, y)+.025, h-.2, .111, 'OS Pearl', barriers)
    for v in (.26, d-.61):
        m.bar((*pt(.16, v), h-.287), (*pt(w-.16, v), h-.287), .23, .233, 'OS Soffit')
    for j in range(1, 10):
        u = j*w/10
        m.bar((*pt(u, .133), h-.185), (*pt(u, d-.133), h-.185), .021, .018, 'Iron')
    for x in (w*.236, w*.764):
        a, b = pt(x-.697, d*.44), pt(x+.697, d*.44)
        m.bar((*a, h-.208), (*b, h-.208), .161, .077, 'Steel')
        m.bar((*a, h-.254), (*b, h-.254), .122, .018, 'OS Lens')
    return None


def _promenade(m, g, code, z, paths, nearby, barriers):
    # Perspective-independent curved sheet with separate fascia, soffit,
    # tapered side brackets, rain channel and timber seat assemblies.
    q = list(S.orient_polygons(g).exterior.coords)[:-1]
    i = max(range(4), key=lambda j: dist(q[j], q[(j+1) % 4]))
    q = q[i:] + q[:i]
    centre = g.centroid
    if code in WALK:
        guide = nearby.get(765920589)
        if guide is None:
            return 'pedestrian corridor no longer at mapped location'
        target = guide.interpolate(guide.project(centre))
    else:
        target = Point(centre.x+17, centre.y+5.7)
    if target.distance(Point(_point(q[0], q[1], .5))) > target.distance(Point(_point(q[2], q[3], .5))):
        q = q[2:] + q[:2]
    a, b, c, d = q
    length = (dist(a, b)+dist(c, d))/2
    width = (dist(a, d)+dist(b, c))/2
    if not 2.2 < length < 6.45 or not 1.51 < width < 2.19:
        return 'ring dimensions changed'
    if not paths.disjoint(g):
        return 'footway inside the seating strip'

    def p(x, y, t=0.):
        # Bilinear loft preserves all four survey corners, including skew.
        lo, hi = _point(a, b, x/length), _point(d, c, x/length)
        return (*_point(lo, hi, y/width), z+t)

    def surface(v):
        return 2.584 + .228*(4*v*(1-v)) - .054*v

    def deck(x, v, dz=0.):
        return p(x, v*width, surface(v)+dz)

    support = [length*.146, length*.854]
    if length > 4.2:
        support.insert(1, length/2)
    sheet = 'OS Pearl' if code in WALK else 'Sail'
    m.extrude(g.buffer(-.041), z-.205, z+.038, 'Stone', 'Paver')
    for i in range(10):
        a0, a1 = i/10, (i+1)/10
        upper = [deck(0, a0), deck(length, a0), deck(length, a1), deck(0, a1)]
        lower = [(x, y, t-.062) for x, y, t in upper]
        m.quad(*upper, sheet)
        m.quad(*lower[::-1], 'OS Soffit')
        for j in (1, 3):
            k = (j+1) % 4
            m.quad(lower[j], lower[k], upper[k], upper[j], 'OS Slate')
        for x in support:
            m.bar(deck(x, a0, -.103), deck(x, a1, -.103), .074, .092, 'OS Slate')
        fold_count = max(2, round(length/1.19))
        for j in range(1, fold_count):
            x = j*length/fold_count
            m.bar(deck(x, a0, .008), deck(x, a1, .008), .026, .024, 'Alloy')
    for v in (0., 1.):
        left, right = (0., length) if v == 0 else (length, 0.)
        m.quad(deck(left, v, -.062), deck(right, v, -.062), deck(right, v), deck(left, v), 'OS Slate')
        e = .026 if v == 0 else .972
        m.bar(deck(.012, e, -.088), deck(length-.012, e, -.088), .092, .125, 'OS Slate')
        m.bar(deck(.018, e, -.153), deck(length-.018, e, -.153), .058, .018, 'Steel')
    for x in support:
        a0, a1, _ = p(x, width*.821)
        _foot(m, a0, a1, z+.04, z+surface(.821)-.091, .064, 'OS Slate', barriers)
        m.bar(p(x, .821*width, 2.081), deck(x, .18, -.112), .061, .072, 'OS Slate')
        m.pipe(p(x, .821*width, 2.016), p(x, .821*width, 2.121), .081, 'Steel', 9)
    x = support[-1]
    m.pipe(p(x, .903*width, .065), deck(x, .903, -.134), .033, 'Alloy', 8)
    m.pipe(deck(x, .903, -.134), deck(x, .972, -.086), .033, 'Alloy', 8)
    for t in (.17, 1.66, 2.364):
        m.bar(p(x, .811*width, t), p(x, .931*width, t), .047, .029, 'Steel')

    bays = [(.282, length-.282)] if length < 4.2 else [(.275, length*.5-.498), (length*.5+.498, length-.275)]
    for start, stop in bays:
        mid = .518*width
        # Front is v=0. Backrests tilt away from the pedestrian and seat
        # boards sit on transverse brackets rather than intersecting posts.
        for j in range(6):
            y = mid + (j-2.5)*.076
            h = .486 - .012*sin(pi*j/5)
            m.bar(p(start, y, h), p(stop, y, h), .066, .041, 'OS Timber' if j % 3 else 'Wood')
        for j in range(4):
            y, h = mid+.231+j*.019, .604+j*.094
            m.bar(p(start, y, h), p(stop, y, h), .046, .081, 'OS Timber' if j % 3 else 'Wood')
        for x in (start+.168, stop-.168):
            m.bar(p(x, mid, .034), p(x, mid, .425), .108, .084, 'OS Slate')
            m.bar(p(x, mid-.218, .429), p(x, mid+.25, .429), .066, .073, 'OS Slate')
            m.bar(p(x, mid+.242, .442), p(x, mid+.349, .917), .047, .054, 'OS Slate')
            m.bar(p(x, mid-.131, .076), p(x, mid+.131, .076), .133, .066, 'Iron')
            m.pipe(p(x, mid-.172, .512), p(x, mid-.172, .678), .019, 'Steel', 8)
            m.pipe(p(x, mid-.172, .678), p(x, mid+.221, .724), .021, 'Steel', 8)
        u, v, _ = p((start+stop)/2, mid+.044)
        s0, s1 = p(start, mid), p(stop, mid)
        barriers.append([u, v, dist(s0, s1)*.5, .317, atan2(s1[1]-s0[1], s1[0]-s0[0])])
    return None


def _consider(row, g, hit, paths, nearby, world, marks, entry):
    code = row['id']
    if row['type'] != 'Open-sided Structure':
        return 'temporary', 'Missing verified base or current status. No geometry.'
    if code in PIERS:
        return 'public_piers', PIERS[code]
    if code == WEST:
        return 'reserved', 'Government Pier, separate west-quay module.'
    if code in HOLD:
        return 'deferred', HOLD[code]
    if code not in PICK:
        return 'deferred', 'No verified use or vertical datum for this part.'
    if row['b'] is not None or row['h'] is not None:
        return 'review', 'Register now gives levels. Reconcile with survey geometry first.'
    blockers = set(hit) - {'walk', 'abutment'}
    if blockers:
        return 'review', 'Overlap check: ' + ', '.join(sorted(blockers))
    expected = 10 if code == JARDINE else 6 if code == CIVIC else 4
    if g.geom_type != 'Polygon' or len(row['p'][0][0]) != expected or len(g.interiors):
        return 'review', 'Survey topology changed.'
    ring = row['p'][0][0]
    grade = [ground(*p) for p in ring] + [ground(g.centroid.x, g.centroid.y)]
    if max(grade)-min(grade) > (.45 if code == CIVIC else .16):
        return 'review', 'Check terrain break at support locations.'
    z = max(grade)
    if code == JARDINE:
        name, basis = '怡和大廈 / Plaza canopy', ['plazaCanopy', 'paths']
        if not {1204934903, 1204934904}.issubset(nearby):
            return 'review', 'Jardine portal alignment unconfirmed.'
    elif code == CIVIC:
        name, basis = '大會堂 / North entrance', ['cityHall', 'coveredWalk']
        if 1267787233 not in hit.get('walk', []):
            return 'review', 'Covered path no longer meets portico.'
    else:
        basis = ['promenadeFacilities', 'promenadePhase']
        if code in WALK:
            basis.append('tamarPath')
        name = '十號碼頭以南 / Promenade' if code in SHORE else '添馬公園以西 / Paired rest bay'
    barriers = []
    m = world.mesh(name + ' · ' + code[:10], LAYER, csuid=code, plan='LandsD', levels='inferred')
    if code == JARDINE:
        reason = _glass_portico(m, g, ring, z, paths, barriers)
    elif code == CIVIC:
        reason = _civic_portico(m, g, ring, z, paths, barriers)
    else:
        reason = _promenade(m, g, code, z, paths, nearby, barriers)
    if reason:
        return 'review', reason
    if any(not paths.disjoint(_obstacle(ob).buffer(.10)) for ob in barriers):
        return 'review', 'Support or bench would narrow the pedestrian corridor.'
    m.done()
    marks['obstacles'].extend(barriers)
    actual = world.json[-1]
    entry.update(asset=actual['name'], sources=basis, gradeMPD=[round(min(grade), 3), round(z, 3)],
                 inferredTopMPD=actual['max'][2], triangles=actual['nf'], obstacles=len(barriers))
    return 'modelled', 'LandsD plan. Scene grade, interpreted roof, finishes and supports.'


def furnish_open(world, marks, geo):
    source = QA / 'open_structures_v1.0.json'
    if not source.exists():
        print('OPEN SHELTERS skipped: missing open_structures_v1.0.json', flush=True)
        return
    rows = json.loads(source.read_text())
    if not rows:
        return
    marks.setdefault('obstacles', [])
    marks.setdefault('civil', {})
    before = world.nf
    masks = _Masks(geo, marks, world, rows)
    entries = []
    statuses, over = Counter(), Counter()
    for row in rows:
        g = _shape(row)
        hit, paths, nearby = masks.inspect(g)
        e = dict(id=row['id'], name=row.get('name', ''), type=row['type'],
                 bounds=[round(v, 3) for v in g.bounds], areaM2=round(g.area, 2),
                 registerBase=row['b'], registerTop=row['h'], projectedContacts=hit)
        status, why = _consider(row, g, hit, paths, nearby, world, marks, e)
        e.update(status=status, note=why)
        entries.append(e)
        statuses[status] += 1
        over.update(hit.keys())
    counts = dict(records=len(rows), states=dict(statuses), triangles=world.nf-before,
                  contactsByKind=dict(over))
    marks['civil']['openShelters'] = statuses['modelled']
    report = dict(summary=counts, sources=SOURCES,
                  datum='HK1980 grid minus (834450,816250) metres. Z in mPD.',
                  method='Projected contacts are planar. A path can run under an open cover. '
                         'No inference from building-block date to current temporary use. '
                         'Design levels are scene estimates, not new survey elevations.',
                  entries=entries)
    (QA / 'open_shelters_v1.0.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print('OPEN SHELTERS', counts, flush=True)
    for entry in entries:
        if entry['status'] == 'review':
            print('OPEN HOLD', entry['id'], entry['note'], entry['projectedContacts'], flush=True)
