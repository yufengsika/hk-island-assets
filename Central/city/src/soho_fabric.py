"""Six LandsD massing parts in three different sloping streets.

Each facing is referenced to the original, clockwise exterior ring, not a
minimum rectangle. Negative-space cuts make real reveals, terrace pockets,
door recesses and return walls. Neither a sign nor a parapet can increase the
recorded top. Building bases and roof levels remain in HKPD throughout.

The six source records are the only geometry replaced. See EVIDENCE and
qa/soho_fabric_v1.0.json for the division between survey and interpretation.
"""
import json
from functools import lru_cache
from math import atan2, ceil, cos, hypot, pi, sin
import shapely as S
from shapely.geometry import Polygon, Point, LineString
from meshkit import QA, parts, read, table, triang
from landscape import ground

OCP = '3384216083T20260108'
OCP_P = '3384516085P20260108'
UNIT = '3384115771T20241015'
UNIT_P = '3384115770P20241015'
LL = '3385015893T20190610'
LL_P = '3385015893P20190610'
OWNER = {OCP: OCP, OCP_P: OCP, UNIT: UNIT, UNIT_P: UNIT, LL: LL, LL_P: LL}
# Expected ring size, registered base and top, registered count.
CHECK = {
    OCP: (63, 48.6, 142., 27), OCP_P: (82, 19.4, 48.6, 5),
    UNIT: (16, 65.7, 139., 23), UNIT_P: (19, 56.8, 65.7, 2),
    LL: (10, 51.7, 124.3, 19), LL_P: (13, 38., 51.7, 4),
}
NAMES = {OCP: 'One Central Place', UNIT: 'The Unit Soho', LL: 'LL Tower'}
EVIDENCE = {
    OCP: {
        'site': '33 Gage Street / 23 and 25 Peel Street',
        'references': [
            'https://www.onecentralplace.hk/',
            'https://ptv.hk/wp-content/uploads/2023/08/ONE_CENTRAL_PLACE_%E5%94%AE%E6%A8%93%E8%AA%AA%E6%98%8E%E6%9B%B8%E5%AE%8C%E6%95%B4%E7%89%88%E6%9C%AC.pdf#page=83',
            'https://web-media.sino.com/20a53f0a-15c8-0029-b8df-e495023b403f/81de482d-9244-4ab7-bead-d882416516e5/E_SL_Annual%20Report%202026.pdf#page=24',
        ],
        'observed': 'Sales brochure, residential plans and sections A/B, certified elevations 1–4. '
                    'First residential datum 48.60, Gage 22.73–24.02, Staveley 18.78, lay-by 23.75. '
                    'Public terrace, plant, transfer plate, clubhouse and a roof refuge. '
                    'Sino Land 2026 exterior photograph shows pale stone, glazing and recessed balconies.',
        'interpretation': 'Use principal slab intervals 22 × 3.45 and 5 × 3.50. '
                          'Internal podium datums except the documented street references are design estimates. '
                          'Do not add unmeasured upper roof volumes above 142.',
    },
    UNIT: {
        'site': '28 Old Bailey Street / Chancery Lane',
        'references': [
            'https://theunit.com.hk/en/location-soho',
            'https://www.theunit.com.hk/assets/images/room/theUnit_Soho_20240730_PAGE_compressed.pdf#page=2',
            'https://www.theunit.com.hk/assets/images/room/The%20Unit%20Soho%20-%20Floorplan.pdf',
        ],
        'observed': 'Operator exterior photo and floor plans. Dark stone, blue glass, angular glass balconies. '
                    'First-floor terraces and three private rooftop areas at 27/F. '
                    'B and C change between 2–17 and 18–26.',
        'interpretation': 'Upper floor pitch 3.15 with a 4.00 top interval. '
                          'Street thresholds follow the terrain and the split podium. Bronze door furniture.',
    },
    LL: {
        'site': '2–4 Shelley Street, beside Central–Mid-Levels escalators',
        'references': [
            'https://www.csigroup.hk/en/property-details/5b51d805d5076/',
            'https://www.csigroup.com.hk/upload/Jun-2025-CSI-Presentation-Final-20250711114848.pdf#page=19',
            'https://www.savills.com.hk/find-a-property/property-selection/investments/%28retail%29-ll-tower--shelly-street-2-4--g-f--2-f--3-f.aspx',
        ],
        'observed': 'CSI exterior photograph and leasing information. Dark metal and glazing. '
                    'G, UG, 1–3 retail and restaurants, offices above. Angled facade over narrower podium.',
        'interpretation': 'Two street entrances on an incline. G and UG share a split-height bay. '
                          'Four registered base intervals and 19 registered tower intervals. '
                          'Estimated soffit and mechanical screen heights.',
    },
}
table([
    ('SH Limestone', 'c9bdaa', .54, .048, 0., 1., 'stone'),
    ('SH Travertine', 'dfd7c5', .48, .06, 0., 1., 'stone'),
    ('SH Slate', '474b50', .425, .15, 0., 1., 'stone'),
    ('SH Basalt', '2f3337', .38, .22, 0., 1., 'stone'),
    ('SH Aluminium', '969ca0', .29, .66),
    ('SH Champagne', 'b79870', .33, .64),
    ('SH Gunmetal', '29323a', .29, .64),
    ('SH Titanium', '4c5960', .27, .63),
    ('SH Atlantic', '486879', .185, .36, 0., 1., 'curtain', .58),
    ('SH Pacific', '648593', .17, .34, 0., 1., 'curtain', .6),
    ('SH Shadow', '2d4652', .17, .39, 0., 1., 'curtain', .57),
    ('SH Dark', '233038', .208, .32, 0., 1., 'curtain', .44),
    ('SH Bronze', '615548', .28, .48, 0., 1., 'curtain', .32),
    ('SH Balustrade', '92b1ba', .147, .2, 0., .47, 'glass', .56),
    ('SH Lobby', 'a2b0ad', .135, .18, 0., .22, 'glass', .58),
    ('SH Frit', '69818a', .28, .25, 0., .72, 'glass', .42),
    ('SH Oak', '9b7554', .48, .06, 0., 1., 'wood'),
    ('SH Lamp', 'ffe2b4', .28, .08, .54),
])
# Limestone, cap stone / spandrel, structural frame, contrast finish, glass
PALETTE = {
    OCP: ('SH Limestone', 'SH Travertine', 'SH Titanium', 'SH Champagne', ('SH Pacific', 'SH Atlantic')),
    UNIT: ('SH Slate', 'SH Basalt', 'SH Gunmetal', 'SH Champagne', ('SH Atlantic', 'SH Shadow')),
    LL: ('SH Basalt', 'SH Gunmetal', 'SH Titanium', 'SH Aluminium', ('SH Shadow', 'SH Dark')),
}
MASS = '08 蘇豪 / Building envelopes'
DETAIL = '09 蘇豪 / Entrance and curtain walls'
_records = {}


class Face:
    """Distances run along an actual facade and positive depth is inside."""
    def __init__(self, ring, index, a=None, b=None):
        self.i = index
        self.a = a if a is not None else ring[index]
        q = b if b is not None else ring[(index+1) % len(ring)]
        x, y = q[0]-self.a[0], q[1]-self.a[1]
        self.l = hypot(x, y)
        self.u, self.v = x/self.l, y/self.l
        self.yaw = atan2(y, x)

    def point(self, x, d, z):
        return (self.a[0]+self.u*x+self.v*d, self.a[1]+self.v*x-self.u*d, z)

    def rect(self, a, b, d0, d1):
        return Polygon([self.point(x, d, 0)[:2] for x, d in ((a, d0), (a, d1), (b, d1), (b, d0))])

    def trim(self, m, a, b, d, t, lo, hi, material):
        if b > a and hi > lo:
            m.box(self.point(.5*(a+b), d, .5*(lo+hi)), (b-a, t, hi-lo), material, self.yaw)

    def pane(self, m, a, b, d, lo, hi, material):
        if b > a and hi > lo:
            m.quad(self.point(a, d, lo), self.point(a, d, hi),
                   self.point(b, d, hi), self.point(b, d, lo), material)


def _wall(m, shape, z0, z1, material):
    """The slabs close both ends. Unseen internal cap triangles are omitted."""
    for p in parts(shape):
        for ring in [p.exterior, *p.interiors]:
            pts = list(ring.coords)
            for a, b in zip(pts, pts[1:]):
                if hypot(b[0]-a[0], b[1]-a[1]) > .0002:
                    m.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), material)


def _glaze(m, f, a, b, d, lo, hi, n, pal, dark=False, band=False):
    _, _, metal, _, lenses = pal
    n = max(1, n)
    width = (b-a)/n
    for i in range(n):
        l = a+i*width
        k = 'SH Lobby' if band else lenses[int(dark or (i == n-1 and n > 3))]
        f.pane(m, l, l+width, d, lo, hi, k)
        if i:
            f.trim(m, l-.023, l+.023, d-.031, .091, lo, hi, metal)
    for z in (lo+.033, hi-.033):
        f.trim(m, a, b, d-.029, .078, z-.031, z+.031, metal)


def _guard(m, f, a, b, d, lo, metal, apartment=True):
    n = max(1, ceil((b-a)/1.34))
    w = (b-a)/n
    f.trim(m, a, b, d, .096, lo, lo+.117, metal)
    f.trim(m, a, b, d, .056, lo+1.035, lo+1.088, 'SH Aluminium' if apartment else metal)
    for i in range(n):
        l = a+i*w
        m.box(f.point(l+w/2, d, lo+.572), (w-.019, .021, .941), 'SH Balustrade', f.yaw)
        if i and not apartment:
            f.trim(m, l-.018, l+.018, d+.013, .052, lo+.059, lo+1.06, metal)


def _louvres(m, f, a, b, d, lo, hi, material, n=7):
    f.pane(m, a, b, d+.055, lo, hi, 'Seal')
    for i in range(n):
        h = (hi-lo)/n
        m.box(f.point((a+b)/2, d, lo+(i+.5)*h), (b-a, .084, min(.081, .54*h)),
              material, f.yaw, 0., -.34)
    for x in (a+.025, b-.025):
        f.trim(m, x-.024, x+.024, d-.014, .085, lo, hi, material)


def _sockets(g, faces, specs):
    """The bay layout uses each particular lot, including its light wells.
    Layout tuples are (edge, fractions, modes, end pier width).
    g=glazing, b=open balcony, v=service, s=slot, c=curtain, r=roof terrace.
    """
    apertures, bites = [], []
    plan = g.buffer(.004)
    for edge, ratios, modes, margin in specs:
        f = faces[edge]
        span = f.l-2*margin
        pitch = span/sum(ratios)
        l = margin
        for v, mode in zip(ratios, modes, strict=True):
            r = l+pitch*v
            gap = .065 if mode == 'c' else .142
            a, b = l+gap*.5, r-gap*.5
            depth = {'b':1.035, 's':.21, 'v':.28, 'g':.205, 'c':.126, 'r':1.505}[mode]
            if b-a < .28:
                raise ValueError(('short bay', edge, b-a))
            bite = f.rect(a, b, -.028, depth)
            if not plan.covers(f.rect(a, b, .007, depth)):
                # Acute pocket at a return. Preserve its outline instead of
                # letting a recess tear a hole into a different facade.
                mode, depth = 'g', .118
                bite = f.rect(a, b, -.028, depth)
                if not plan.covers(f.rect(a, b, .007, depth)):
                    l = r
                    continue
            bites.append(bite)
            apertures.append((f, a, b, depth, mode))
            l = r
    return g.difference(S.union_all(bites)), apertures


def _plan(key, group):
    if key == OCP:
        # Gage has two living-room recesses. The kinked Kin Sau return
        # carries service slots. Above 20/F the NE bay division changes.
        return [
            (11, (24, 18, 16, 18, 24), 'gbgbg' if group < 4 else 'grgrg', .35),
            (25, (1,), 's', .28), (27, (1,), 's', .21),
            (29, (1, 2), 'sv', .24), (33, (1,), 's', .21),
            (35, (1,), 'g', .28),
            (36, (31, 38, 31) if group < 2 else (35, 31, 34), 'gbg' if group < 4 else 'grg', .38),
            (47, (33, 23, 44), 'gbg' if group < 2 else 'ggb', .31),
            (62, (1, 1), 'sg', .31),
        ]
    if key == UNIT:
        return [
            (1, (1,), 'g', .17), (2, (11, 18), 'gb' if group != 2 else 'gr', .21),
            (4, (1,), 'g', .25), (5, (1,), 's', .22),
            (8, (16, 12), 'vs', .28),
            (12, (1,), 'b' if group < 2 else 'r', .17),
            (13, (1,), 'g', .21),
            (15, (19, 15, 13) if group == 0 else (15, 17, 15),
              'bgg' if group == 0 else ('gbg' if group == 1 else 'grg'), .16),
        ]
    return [
        (2, (1, 1), 'cc', .103), (4, (21, 12), 'sv', .25),
        (6, (15, 20), 'vc', .21), (7, (1,), 'c', .072),
        (9, (1,), 'c', .085),
    ]


def _levels(key):
    if key == OCP:
        names = [*range(5, 13), *range(15, 24), *range(25, 34), 35]
        pitch = [3.45]*22+[3.50]*5
        groups = [0 if n < 18 else 1 if n < 20 else 2 if n < 30 else 3 if n < 35 else 4 for n in names]
    elif key == UNIT:
        names = [1, 2, 3, *range(5, 13), *range(15, 24), 25, 26, 27]
        pitch = [3.15]*22 + [4.]
        groups = [0 if n <= 17 else 1 if n < 27 else 2 for n in names]
    else:
        # Do not invent tenancies or office numbers. Index the intervals
        # directly from the measured 19-storey block.
        names = list(range(1, 20))
        pitch = [3.80]*18+[4.20]
        groups = [0 if n < 10 else 1 if n < 19 else 2 for n in names]
    z = CHECK[key][1]
    result = []
    for n, h, group in zip(names, pitch, groups, strict=True):
        result.append((n, z, round(z+h, 3), group))
        z = round(z+h, 3)
    assert z == CHECK[key][2] and len(result) == CHECK[key][3]
    return result


def _storey(m, key, spec, lo, hi, n):
    f, a, b, depth, mode = spec
    pal = PALETTE[key]
    stone, trim, metal, accent, lenses = pal
    span = b-a
    d = depth-.013
    if mode in ('b', 'r'):
        _glaze(m, f, a, b, d, lo+.076, hi-.16, max(2, round(span/1.11)), pal, True)
        # Continuous sliding threshold and the drainage slot behind the shoe.
        f.trim(m, a, b, d-.057, .108, lo, lo+.079, 'SH Aluminium')
        f.trim(m, a, b, .197, .042, lo+.003, lo+.014, 'Seal')
        f.trim(m, a, b, .5*d, d-.008, hi-.15, hi-.051, trim)
        _guard(m, f, a+.007, b-.007, .076, lo+.012, metal)
        if key == UNIT or mode == 'r':
            f.trim(m, a+.03, b-.03, d-.136, .083, hi-.161, hi-.15, 'SH Oak')
        if span > 4.8:
            f.trim(m, a+span*.497-.044, a+span*.497+.044, d*.5, d-.06,
                   lo+.052, hi-.096, 'SH Frit')
        return
    if mode == 'v':
        f.pane(m, a, b, d, lo+.007, hi-.015, 'Well')
        centre = .5*(a+b)
        mid = min(.71, span*.44)
        _louvres(m, f, centre-mid, centre+mid, d-.109, lo+.368, hi-.31, metal, 6)
        return
    if mode == 's':
        half = min(span*.4, .66)
        mid = (a+b)/2
        f.pane(m, a, b, d, lo+.009, hi-.018, stone)
        _glaze(m, f, mid-half, mid+half, d-.032, lo+.707, hi-.397, 2, pal, True)
        f.trim(m, mid-half-.061, mid+half+.061, .069, .154, lo+.641, lo+.708, trim)
        return
    commercial = mode == 'c'
    z0 = lo+(.377 if commercial else .274)
    z1 = hi-(.286 if commercial else .259)
    glass_count = max(2, round(span/(1.27 if commercial else 1.18)))
    f.pane(m, a, b, d-.014, lo, z0, 'SH Dark' if commercial else 'SH Shadow')
    f.pane(m, a, b, d-.014, z1, hi, 'SH Dark' if commercial else trim)
    _glaze(m, f, a, b, d, z0, z1, glass_count, pal, f.i in (4, 29))
    if commercial:
        f.trim(m, a, b, .047, .092, z1+.08, z1+.145, metal)
        for i in range(1, glass_count, 3):
            x = a+i*span/glass_count
            f.trim(m, x-.034, x+.034, .063, .121, lo, hi, metal)
        if n in (1, 10, 19):
            f.trim(m, a, b, .022, .046, lo+.016, lo+.068, accent)
    else:
        f.trim(m, a, b, .083, .16, z0-.128, z0-.054, trim)
        if key == OCP and n in (22, 25, 27, 29, 31, 33) and f.i in (11, 36):
            f.trim(m, a, b, .038, .074, z1-.09, z1+.044, accent)


def _crown(m, key, g, faces, deck, top):
    """Set back all roof details below the registered cap, never on top of it."""
    stone, cap, metal, accent, _ = PALETTE[key]
    rim = g.buffer(-.174, join_style=2, mitre_limit=1.9)
    m.extrude(g.difference(rim), deck, top-.076, cap)
    m.extrude(g.difference(g.buffer(-.184, join_style=2, mitre_limit=1.9)), top-.076, top, metal)
    f = faces[{OCP:11, UNIT:15, LL:9}[key]]
    inner = g.buffer(-.529, join_style=2, mitre_limit=1.8)
    if key == UNIT:
        # Three private roof strips, two return screens leaving a common spine.
        for r in (.344, .688):
            x = r*f.l
            screen = f.rect(x-.052, x+.052, .254, 6.41).intersection(inner)
            m.extrude(screen, deck, top-.076, 'SH Slate', 'SH Aluminium')
    # Central screen and two offset riser caps, all clipped to the actual roof.
    if key == OCP:
        regions = [(.32, .69, 6.8, 12.9), (.17, .286, 8.4, 12.66), (.695, .801, 7.51, 11.06)]
    elif key == UNIT:
        regions = [(.242, .766, 6.74, 9.37), (.1, .208, 7.6, 9.)]
    else:
        regions = [(.25, .718, 5.93, 9.61), (.18, .23, 5.6, 7.48)]
    for j, (a, b, front, back) in enumerate(regions):
        q = inner.intersection(f.rect(f.l*a, f.l*b, front, back))
        if q.is_empty or q.area < .35:
            continue
        h = top-.024-j*.104
        m.extrude(q, deck, h-.052, stone, 'Roof')
        m.extrude(q.difference(q.buffer(-.093)), h-.052, h, metal)
        if j == 0:
            lo = a*f.l+.164
            width = ((b-a)*f.l-.328)/3
            for k in range(3):
                l = lo+width*k
                s = f.rect(l+.071, l+width-.071, front+.256, back-.28)
                if not q.covers(s):
                    continue
                m.extrude(s, h-.049, h-.037, 'Well')
                for idx in range(5):
                    u = front+.364+(back-front-.737)*idx/4
                    f.trim(m, l+.084, l+width-.084, u, .092, h-.037, h-.011, 'Steel')
    # Service routes and grates across the roof are surfaces with no new storey.
    for x in (f.l*.12, f.l*.864):
        area = f.rect(x-.075, x+.075, .655, 5.21).intersection(inner)
        m.extrude(area, deck+.002, deck+.026, 'SH Titanium')


def _tower(site):
    key, faces, g = site.key, site.faces, site.g
    _, cap, metal, _, _ = PALETTE[key]
    top = site.top
    deck = top-{OCP:.713, UNIT:1.028, LL:.862}[key]
    levels = _levels(key)
    layouts = {}
    core = site.mass('實測外廓 · Floor plates and recessed walls')
    for name, base, end, group in levels:
        if group not in layouts:
            layouts[group] = _sockets(g, faces, _plan(key, group))
        wall, bays = layouts[group]
        roof = end == top
        slab_top = base+(.143 if key != LL else .212)
        high = deck-.124 if roof else end
        # A single exposed upper plane at the podium/tower joint.
        core.extrude(g, base, slab_top, cap, 'Stone' if key == OCP else 'Roof', bottom=(base != site.base))
        if base == site.base:
            _underside(core, g.difference(_companion(site.code)), base, metal)
        _wall(core, wall, slab_top, high, PALETTE[key][0])
        label = ('辦公間距 %02d' % name) if key == LL else ('住宅 %02dF' % name)
        m = site.fine(label, interval=[base, end])
        for spec in bays:
            _storey(m, key, spec, slab_top, high, name)
        if key == LL:
            for i in (7, 9):
                f = faces[i]
                f.trim(m, .105, f.l-.105, .024, .058, slab_top+.054, slab_top+.157, 'SH Gunmetal')
        if key == UNIT:
            for i in (12, 15):
                f = faces[i]
                f.trim(m, .08, f.l-.08, .029, .067, slab_top+.018, slab_top+.09, metal)
        m.done()
        site.log['bands'].append([label, base, end, len(bays)])
    core.extrude(g, deck-.124, deck, cap, 'Roof')
    core.done()
    roof = site.fine('天台 · Refuge and service screens' if key == OCP else '天台 · Roof returns and screens')
    _crown(roof, key, g, faces, deck, top)
    roof.done()


# Actual street-number numerals only. Short metal profile strokes in the
# vestibule, not a texture sheet, brand mark or invented commercial tenant.
_NUMBERS = {
    '2': [(0,.83),(.13,.99),(.55,.99),(.68,.85),(.68,.68),(0,.12),(0,.02),(.69,.02)],
    '3': [(0,.98),(.63,.98),(.63,.76),(.34,.55),(.54,.55),(.69,.39),(.69,.17),(.54,.02),(.12,.02),(0,.13)],
    '8': [(.1,.52),(0,.65),(0,.86),(.12,.99),(.54,.99),(.66,.86),(.66,.65),(.54,.52),(.1,.52),
          (0,.41),(0,.15),(.13,.02),(.53,.02),(.66,.15),(.66,.41),(.54,.52)],
}


def _number(m, f, digits, x, d, z, finish):
    for j, ch in enumerate(digits):
        line = _NUMBERS[ch]
        size = .203
        def p(v):
            return f.point(x+size*(.89*j+v[0]), d, z+v[1]*size)
        for a, b in zip(line, line[1:]):
            m.bar(p(a), p(b), .021, .019, finish)


def _threshold(m, site, f, start, stop, depth, base, high, preset, entrance):
    """Fit a short run of steps *inside* the lot. Never stretch a tower to DTM."""
    key = site.key
    _, trim, metal, accent, _ = PALETTE[key]
    mid = (start+stop)*.5
    sample = f.point(mid, -.07, 0)[:2]
    street = ground(*sample)
    # If the old city-wide planar terrain is still loaded, keep the
    # published street section intact and flag the tile for terrain repair.
    valid = abs(street-preset) <= 1.24
    outer = max(base+.016, street+.044) if valid else max(base+.016, preset-.136)
    floor = min(high-2.52, max(preset, outer+.058))
    floor = max(base+.038, floor)
    outer = min(outer, floor)
    steps = min(5, max(1, int(ceil((floor-outer)/.161))))
    run = min(1.46, steps*.297)
    face = min(depth-1.12, max(run+.385, 1.184))
    for i in range(steps):
        t = outer+(floor-outer)*(i+1)/steps
        offset = run*(i+.5)/steps
        f.trim(m, start, stop, offset, run/steps, base, t, 'Stone' if key == OCP else 'SH Slate')
        f.trim(m, start+.052, stop-.052, run*i/steps+.048, .037, t, t+.006, 'Steel')
    f.trim(m, start, stop, (run+depth)*.5, depth-run, base, floor, 'SH Travertine' if key == OCP else 'SH Slate')
    if steps >= 3:
        for side in (start+.102, stop-.102):
            m.pipe(f.point(side, .063, outer+.075), f.point(side, .063, outer+.916), .024, metal, 8)
            m.pipe(f.point(side, run+.103, floor), f.point(side, run+.103, floor+.916), .024, metal, 8)
            m.pipe(f.point(side, .063, outer+.916), f.point(side, run+.103, floor+.916), .023, 'Steel', 8)
    site.log['thresholds'].append(dict(edge=f.i, point=[round(v, 3) for v in sample],
                                        grade=round(street, 3), design=round(floor, 3), entry=entrance,
                                        steps=steps, floorDelta=round(floor-street, 3), localGradeUsed=valid))
    # Deep lit reveal. The two door leaves retain their hardware and a
    # transparent headlight, backed by a real first interior bay.
    head = min(floor+2.349, high-.184)
    width = stop-start
    half = min(.946, width*.387)
    left, right = mid-half, mid+half
    _glaze(m, f, start, stop, face+.014, floor+.037, head, 1, PALETTE[key], band=True)
    for x in (start+.041, left, mid, right, stop-.041):
        f.trim(m, x-.031, x+.031, face-.018, .094, floor, head+.058, metal)
    for x in (mid-.115, mid+.115):
        m.pipe(f.point(x, face-.165, floor+.704), f.point(x, face-.165, floor+1.396), .018, accent, 10)
        for h in (.764, 1.332):
            m.pipe(f.point(x, face-.171, floor+h), f.point(x, face-.043, floor+h), .013, accent, 8)
    f.trim(m, start, stop, face, .157, head-.026, head+.123, metal)
    if high-head > .164:
        f.pane(m, start, stop, face+.017, head+.117, high, 'SH Shadow')
    # Wrapped hood, aligned fascia, thin drip, light undercuts.
    eave = min(head+.309, high-.15)
    f.trim(m, start, stop, face*.5+.008, face-.019, eave, eave+.122, trim)
    f.trim(m, start, stop, .029, .048, eave-.049, eave+.135, metal)
    f.trim(m, start+.034, stop-.034, .048, .045, eave-.061, eave-.041, accent)
    for s in (.32, .78):
        f.trim(m, start+.226, stop-.226, face*s, .052, eave-.015, eave+.005, 'SH Lamp')
    f.trim(m, start+.084, start+.601, face-.092, .064, floor+1.41, floor+1.851, metal)
    if entrance:
        _number(m, f, {OCP:'33', UNIT:'28', LL:'2'}[key], start+.145, face-.139, floor+1.536, accent)
    for z in (.994, 1.142):
        f.trim(m, right+.049, right+.149, face-.091, .065, floor+z, floor+z+.103, 'SH Aluminium')
    f.trim(m, start+.047, stop-.047, depth-.036, .059, floor+.03, high-.082, 'SH Oak')
    f.trim(m, start+.18, stop-.18, depth-.077, .06, floor+.087, floor+.192, 'SH Basalt')
    for i in range(8):
        x = start+.152+.133*i
        f.trim(m, x, x+.044, depth-.131, .094, floor+.21, high-.193, accent)
    f.trim(m, mid-.12, stop-.136, depth-.346, .434, floor, floor+.898, 'SH Basalt')
    f.trim(m, mid-.158, stop-.104, depth-.346, .508, floor+.89, floor+.958, trim)
    f.trim(m, start+.095, stop-.095, (depth+face)/2, .091, high-.127, high-.081, 'SH Lamp')


def _display(m, site, f, a, b, depth, base, high, mode):
    _, trim, metal, accent, _ = PALETTE[site.key]
    width = b-a
    n = max(2, round(width/1.288))
    z = base+.168
    if mode == 'plant':
        _louvres(m, f, a, b, .123, z+.189, high-.255, metal, 10)
        for j in range(1, n):
            x = a+width*j/n
            f.trim(m, x-.037, x+.037, .059, .104, base, high, trim)
        return
    if mode == 'ribbon':
        _glaze(m, f, a, b, depth-.01, z+.474, high-.26, n, PALETTE[site.key])
        f.trim(m, a, b, .099, .137, z+.343, z+.488, metal)
        f.trim(m, a, b, .055, .104, high-.205, high-.104, accent)
        return
    glass = .28 if mode == 'shop' else .435
    _glaze(m, f, a, b, glass, z, high-.27, n, PALETTE[site.key], band=True)
    f.trim(m, a, b, glass-.015, .105, z, z+.118, metal)
    f.trim(m, a, b, glass-.04, .134, high-.747, high-.671, metal)
    f.trim(m, a, b, .083, .132, high-.279, high-.082, trim)
    f.trim(m, a, b, .063, .121, high-.087, high-.026, metal)
    f.trim(m, a, b, depth-.061, .101, base+.03, high-.091, 'SH Bronze' if mode == 'shop' else 'SH Oak')
    f.trim(m, a, b, depth*.5, depth-.026, base+.013, z-.006, 'Stone')
    f.trim(m, a+.135, b-.135, depth-.209, .218, z+.122, z+.872, 'SH Oak')
    f.trim(m, a+.115, b-.115, depth-.205, .281, z+.86, z+.921, 'Stone')
    for i in range(n):
        x = a+(i+.5)*width/n
        if mode == 'shop':
            m.pipe(f.point(x, .766, high-.782), f.point(x, .766, high-.041), .014, metal, 6)
            m.pipe(f.point(x, .766, high-.935), f.point(x, .766, high-.776), .124, accent, 8, .039)
            m.pipe(f.point(x, .766, high-.952), f.point(x, .766, high-.934), .107, 'SH Lamp', 8)
        else:
            f.trim(m, x-.043, x+.043, .895, .133, z+.036, high-.14, accent)
    f.trim(m, a+.157, b-.157, depth-.33, .068, high-.128, high-.093, 'SH Lamp')


def _pod_plan(key, level):
    """Edge ID, fractional extent, use, reference threshold, principal portico."""
    if key == OCP:
        if level == -1:
            return [(45, .102, .903, 'door', 19.40, False), (47, .08, .891, 'plant', 0, False)]
        if level == 0:
            return [(0, .028, .318, 'shop', 0, False), (0, .345, .665, 'door', 23.75, True),
                    (0, .691, .966, 'shop', 0, False), (32, .046, .465, 'shop', 0, False),
                    (32, .496, .921, 'ribbon', 0, False), (47, .062, .851, 'shop', 0, False),
                    (60, .055, .926, 'hall', 0, False), (72, .1, .9, 'shop', 0, False)]
        if level == 4:
            return [(0, .112, .889, 'hall', 0, False), (60, .146, .738, 'hall', 0, False)]
        return [(0, .054, .927, 'ribbon', 0, False),
                (32, .113, .463, 'plant' if level == 2 else 'ribbon', 0, False),
                (32, .527, .892, 'ribbon', 0, False),
                (47, .123, .891, 'plant' if level == 2 else 'ribbon', 0, False),
                (60, .116, .804, 'ribbon' if level != 2 else 'plant', 0, False),
                (72, .134, .865, 'ribbon', 0, False)]
    if key == UNIT:
        if level == 0:
            return [(14, .139, .87, 'door', 58.30, True), (16, .144, .819, 'hall', 0, False),
                    (17, .262, .738, 'door', 56.865, False), (17, .783, .959, 'hall', 0, False),
                    (1, .226, .811, 'plant', 0, False), (2, .07, .871, 'plant', 0, False)]
        return [(14, .109, .85, 'ribbon', 0, False), (16, .108, .927, 'ribbon', 0, False),
                (17, .134, .782, 'hall', 0, False), (6, .2, .814, 'plant', 0, False)]
    if level == 0:
        return [(4, .087, .927, 'door', 39.352, False), (5, .102, .915, 'door', 38.131, True),
                (9, .114, .524, 'plant', 0, False), (11, .13, .86, 'plant', 0, False)]
    return [(4, .058, .947, 'shop', 0, False), (5, .039, .965, 'shop', 0, False),
            (9, .143, .879, 'ribbon', 0, False), (6, .104, .445, 'ribbon', 0, False),
            (11, .211, .867, 'plant', 0, False)]


def _pod_levels(key):
    if key == OCP:
        return [(-1, 'Low street return', 19.4, 23.75), (0, 'G · Gage lobby', 23.75, 28.80),
                (1, 'UG · Lifts', 28.80, 33.05), (2, '1 · Plant and lobby', 33.05, 37.25),
                (3, '2 · Lift hall', 37.25, 41.45), (4, '3 · Club and transfer plate', 41.45, 48.6)]
    if key == UNIT:
        return [(0, 'Old Bailey / Chancery', 56.8, 61.60), (1, 'Transfer and service', 61.60, 65.7)]
    return [(0, 'G + UG · Split levels', 38., 42.10), (1, '1 · Retail', 42.10, 44.86),
            (2, '2 · Retail', 44.86, 47.60), (3, '3 · Restaurant', 47.60, 51.70)]


@lru_cache(maxsize=1)
def _paired():
    # Only keep the six matching rings. This avoids fitting a numerically
    # convenient box to the cantilever or the narrow transfer plate.
    return {row['id']:S.union_all([Polygon(a[0], a[1:]) for a in row['p']])
            for row in read('build') if row['id'] in OWNER}


def _companion(code):
    peer = next(p for p, unit in OWNER.items() if p != code and unit == OWNER[code])
    return _paired()[peer]


def _underside(m, g, z, material):
    for part in parts(g):
        xy, faces = triang(part)
        if xy is not None:
            m.add([(*v, z) for v in xy], faces[:, ::-1], material)


def _terrace(site, g, level):
    """Exposed eastern wing of the club deck, entirely inside the registered lot."""
    m = site.fine('會所 · Planted terrace and balustrade')
    usable = g.buffer(-.094, join_style=2)
    for poly in parts(g):
        coords = list(poly.exterior.coords)
        for a, b in zip(coords, coords[1:]):
            # CCW terrace outer edge, so the inward offset is on the left.
            # Leave the clubhouse connection open.
            edge = LineString([a, b])
            if edge.length < .4 or edge.distance(site.g.exterior) > .014:
                continue
            if site.g.exterior.distance(edge.interpolate(.5, normalized=True)) > .018:
                continue
            f = Face(None, -1, b, a)
            _guard(m, f, .037, f.l-.037, .123, level, 'SH Champagne', False)
    f = site.faces[47]
    for j, (l, h, d) in enumerate(((.095, .448, 1.043), (.574, .886, 1.043), (.18, .73, 4.8))):
        a, b = l*f.l, h*f.l
        planter = f.rect(a, b, d-.374, d+.374).intersection(usable)
        if planter.is_empty or planter.area < .82:
            continue
        m.extrude(planter, level+.003, level+.417, 'SH Limestone', 'SH Travertine')
        bed = planter.buffer(-.107, join_style=2)
        m.extrude(bed, level+.416, level+.458, 'Earth')
        for n in range(1, 8):
            mid = a+(b-a)*n/8
            centre = f.point(mid, d, level+.442)
            if not bed.contains(Point(*centre[:2])):
                continue
            for i in range(7):
                t = i*2*pi/7 + n*1.092
                radius = .17+.065*cos(2.164*n+i)
                top = f.point(mid+radius*cos(t), d+radius*sin(t), level+.677+.13*sin(t+1.42*n))
                u = f.point(mid+.11*cos(t+.59), d+.11*sin(t+.59), level+.594)
                v = f.point(mid+.11*cos(t-.59), d+.11*sin(t-.59), level+.612)
                m.quad(centre, v, top, u, ('Deep', 'Grass', 'Sap')[i % 3])
    for l, h in ((.16, .42), (.61, .84)):
        a, b = l*f.l, h*f.l
        if not usable.covers(f.rect(a, b, 1.484, 2.01)):
            continue
        for i in range(6):
            f.trim(m, a, b, 1.552+i*.078, .064, level+.415, level+.462, 'SH Oak')
        for x in (a+.157, b-.157):
            f.trim(m, x-.061, x+.061, 1.739, .382, level, level+.416, 'SH Titanium')
    m.done()


def _podium(site):
    key, faces, g = site.key, site.faces, site.g
    stone, trim, metal, accent, _ = PALETTE[key]
    peer = _companion(site.code)
    site.log['overhangM2'] = round(peer.difference(g).area, 3)
    site.log['exposedPlanM2'] = round(g.difference(peer).area, 3)
    core = site.mass('基座 · Retaining returns and transfer levels')
    _underside(core, g, site.base, stone)
    for level, title, z, end in _pod_levels(key):
        profile = g
        if key == OCP and level == 4:
            f = faces[47]
            garden = g.intersection(f.rect(-5, f.l+3., -4., 7.21)).difference(peer.buffer(.226))
            profile = g.difference(garden)
            _terrace(site, garden, z)
            site.log['clubDeckM2'] = round(garden.area, 3)
        if key == OCP and level == 4:
            hi = end-1.534
        elif key == UNIT and level == 1:
            hi = end-.475
        else:
            hi = end-.238
        m = site.fine('平台 · '+title, interval=[z, end])
        cuts = []
        plan = profile.buffer(.009)
        for i, l, h, usage, preset, main in _pod_plan(key, level):
            f = faces[i]
            a, b = f.l*l, f.l*h
            depth = {'door':3.06, 'shop':1.36, 'plant':.26, 'ribbon':.247, 'hall':1.41}[usage]
            pocket = f.rect(a, b, .004, depth)
            if not plan.covers(pocket):
                if usage == 'door':
                    raise ValueError(('Review entry pocket', site.code, i))
                site.log['retainedPiers'].append([level, i])
                continue
            if any(pocket.intersection(old).area > .004 for old in cuts):
                raise ValueError(('Intersecting podium openings', site.code, level, i))
            cuts.append(f.rect(a, b, -.026, depth))
            if usage == 'door':
                _threshold(m, site, f, a, b, depth, z, hi, preset, main)
            else:
                _display(m, site, f, a, b, depth, z, hi, usage)
            for x in (a+.037, b-.037):
                f.trim(m, x-.036, x+.036, .071, .126, z+.021, hi-.028, accent if level == 0 else metal)
        _wall(core, profile.difference(S.union_all(cuts)), z, hi, stone)
        # A material break and a real, stepped transfer soffit instead of a
        # painted stripe. Preserve every curved corner in the registered eave.
        if end-hi > .44:
            core.extrude(profile, hi, hi+.144, metal)
            core.extrude(profile.buffer(-.079), hi+.144, end-.146, stone)
            core.extrude(profile, end-.146, end, trim, 'Roof')
        else:
            core.extrude(profile, hi, end-.074, trim)
            core.extrude(profile, end-.074, end, metal, 'Stone')
        m.done()
        site.log['bands'].append([title, z, end, len(cuts)])
    core.done()


class _Site:
    def __init__(self, world, details, b, g, meta):
        self.world = world
        self.details = details
        self.g = g
        self.code = b['id']
        self.key = OWNER[self.code]
        self.base, self.top = b['b'], b['h']
        self.name = NAMES[self.key]+(' · T' if self.code == self.key else ' · P')
        self.info = {**meta, 'block':self.name, 'source':'LandsD plan and b/h, interpreted architectural detail'}
        ring = b['p'][0][0]
        if (len(ring), self.base, self.top, b['f']) != CHECK[self.code] or Polygon(ring).exterior.is_ccw:
            raise ValueError(('Rebase SoHo facade edge schedule against new survey', self.code))
        self.faces = [Face(ring, i) for i in range(len(ring))]
        self.log = dict(name=self.name, sourceName=b.get('name'), planAreaM2=round(g.area, 3),
                        registered=[self.base, self.top, b['f']], bands=[], thresholds=[], retainedPiers=[])
        self.offsets = len(world.json), len(details.json)

    def mass(self, title):
        return self.world.mesh(self.name+' · '+title, MASS, **self.info)

    def fine(self, title, **extra):
        return self.details.mesh(self.name+' · '+title, DETAIL, **self.info, **extra)

    def validate(self):
        records = self.world.json[self.offsets[0]:]+self.details.json[self.offsets[1]:]
        dz = min(q['min'][2] for q in records), max(q['max'][2] for q in records)
        if abs(dz[0]-self.base) > .003 or abs(dz[1]-self.top) > .003:
            raise ValueError(('Exterior level outside registered interval', self.code, dz))
        self.log.update(built=dz, meshes=len(records), triangles=sum(q['nf'] for q in records))
        _records[self.code] = self.log
        report = dict(source='https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building',
                      spatial='EPSG:2326 less (834450,816250). All Z in mPD.',
                      method='Survey x/y, outer ring, part levels and count. Grade samples taken at threshold. '
                             'Facade bays, details, material, intermediate levels and interiors are interpreted. '
                             'The extra low-street return of One Central Place is below the five podium levels.',
                      references=EVIDENCE, parts=_records, missing=sorted(set(OWNER)-set(_records)))
        (QA / 'soho_fabric_v1.0.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
        print('SOHO', self.code, self.name, 'levels', dz, 'triangles', self.log['triangles'],
              'thresholds', self.log['thresholds'], 'retained', self.log['retainedPiers'], flush=True)


def furnish_soho(world, details, b, g, cx, cy, meta):
    """Return True only for one of the six parts. Skip stock/detail_city then."""
    if b['id'] not in OWNER:
        return False
    site = _Site(world, details, b, g, meta)
    if site.key == site.code:
        _tower(site)
    else:
        _podium(site)
    site.validate()
    return True
