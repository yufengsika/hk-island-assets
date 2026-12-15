"""Central register gap fill, called only AFTER atlas.match declined a part.

The decision unit is one full CSUID. A neighbour's footprint or bounding
box alone is never evidence that a measurement covers a missing block.
The masks below are sampled from horizontal sections of actual GLTF0 faces.
Residual pieces and all inferred projections remain distinct from the raw
survey mesh. See qa/remnants_v1.0.json for the auditable decisions.
"""
import json
from collections import Counter
from math import atan2, ceil, hypot
import numpy as np
import shapely as S
from shapely.geometry import Polygon
from meshkit import QA, parts, table
from landscape import ground

CORE = {
    '3401415633T20260731', '3495015855T20050430', '3374515634T20050430',
    '3375516432T20250915', '3497215901T20050430', '3399115883P20060312',
    '3494915847P20060312', '3396415840T20050430', '3485215933T20050430',
    '3397315711P20060312', '3375616432P20250915', '3391916068T20050430',
    '3380816213P20150122', '3509715677T20110928', '3385216188P20060312',
    '3388016024T20050430', '3412615620T20050430', '3480715677P20060312',
    '3485915899T20050430', '3473816292T20251125', '3387215737T20050430',
    '3387915733T20050430', '3499215863T20080325', '3452415974T20080325',
    '3485315870T20050430', '3500415908T20050430', '3505016069T20120605',
    '3481815947T20050430', '3491215932T20050430', '3501216083T20120605',
    '3498716014T20130205', '3497616097T20120605', '3484315852T20050430',
    '3473016305T20251125', '3492016118T20120605', '3482415902T20171017',
    '3483715899T20171017', '3412615607T20050430', '3471716291T20161006',
    '3472816257T20161006', '3401215988T20050430', '3487316146T20220712',
}
CONTEXT = {
    '3350116014P20060312', '3350715509T20050430', '3350816124T20050430',
    '3351716121T20050430', '3352915498T20050430', '3353416341P20230804',
    '3355816586T20180104', '3356016192P20060312', '3357816344T20050430',
    '3359016469P20250901', '3359616473T20250901', '3359716327P20060312',
    '3361116313P20060312', '3363916210P20060312', '3365016438T20050430',
    '3366216106T20050430', '3368116120T20050430', '3370915698T20050430',
    '3371115852T20230116', '3373015824T20050430', '3373715924T20240531',
    '3383515507T20050430', '3388615386T20050430', '3397615499T20050430',
    '3407115453T20090720', '3407115499T20050430', '3433115362T20130503',
    '3433615355T20130326', '3439615402T20221003', '3444516024T20050430',
    '3447215502T20050430', '3465316464T20050430', '3467216382T20060926',
    '3479515478T20050430', '3493915456T20050430', '3503215391T20130304',
    '3514515535T20250519', '3518815508T20050430', '3519415332T20050430',
    '3522015338T20050430', '3524215307T20050430', '3526615339T20050430',
    '3526615406T20050430', '3527115372T20050430', '3544515469P20190110',
}
SCOPE = CORE | CONTEXT
EXTERNAL = set('3495015855T20050430 3497215901T20050430 3494915847P20060312 3396415840T20050430 3485215933T20050430 3509715677T20110928 3485915899T20050430 3499215863T20080325 3485315870T20050430 3500415908T20050430 3505016069T20120605 3481815947T20050430 3491215932T20050430 3484315852T20050430 3482415902T20171017 3483715899T20171017 3514515535T20250519 3518815508T20050430 3519415332T20050430 3522015338T20050430 3524215307T20050430 3526615339T20050430 3526615406T20050430 3527115372T20050430'.split())
WHEEL = set('3473816292T20251125 3473016305T20251125 3471716291T20161006 3472816257T20161006'.split())
OTHERS = {
    '3444516024T20050430': 'Jardine circular-window model',
    '3465316464T20050430': 'Pier 7 model',
    '3467216382T20060926': 'Arcade in roads',
}
# Candidate overlaps from the central geometry audit. The adjacent registered
# part may occur *later* in the loop, so evaluate its source mesh directly.
HOSTS = {
    '3374515634T20050430': ['3374515633P20060312'],
    '3375516432T20250915': ['3374516453T20050430'],
    '3399115883P20060312': ['3397815888T20050430','3399115887T20050430','3399915875T20050430'],
    '3385216188P20060312': ['3384616196T20050430'],
    '3480715677P20060312': ['3482115673T20050430'],
    '3452415974T20080325': ['3452115961T20050430'],
    '3447215502T20050430': ['3438715555T20050430'],
    '3350116014P20060312': ['3349716000T20050430'],
    '3353416341P20230804': ['3352916335T20230804'],
    '3356016192P20060312': ['3355916190T20050430'],
    '3359016469P20250901': ['3359116499T20050430'],
    '3359716327P20060312': ['3359716327T20050519'],
    '3363916210P20060312': ['3362116196T20050430','3364016216T20050430','3364616223T20050430','3366116217T20050430','3362416212T20050430','3362916222T20050430','3365516223T20050430'],
    '3365016438T20050430': ['3364616438T20050430'],
    '3366216106T20050430': ['3366416102P20060312'],
    '3370915698T20050430': ['3369015703T20050430'],
    '3373015824T20050430': ['3373015824P20060312'],
    '3407115453T20090720': ['3406715461T20090720'],
    '3493915456T20050430': ['3495815469T20050430'],
    '3503215391T20130304': ['3500815461P20050824'],
}
# Only these surveyed vertical gaps have a known upper component. Enclose
# secondary transfer posts between the actual model underside and the datum.
SUPPORT = {
    '3385216188P20060312': '3385216188T20050430',
    '3397315711P20060312': '3397315711T20050430',
    '3380816213P20150122': '3380716211T20150122',
    '3361116313P20060312': '3361116313T20050430',
    '3544515469P20190110': '3544515469T20190110',
}
# Provenance notes list what guided the composition, not surveyed dimensions.
SOURCES = {
    'building': 'https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building',
    'mesh': 'https://portal.csdi.gov.hk/csdi-webpage/doc/TNC',
    'glenealy': 'https://www.centralresidencebythepark.hk/wp-content/uploads/2026/01/GlenealySalesBrochure_20260114Web.pdf#page=74',
    'fook_kee': 'https://www.squarefoot.com.hk/estate/detail/fook-kee-court-478',
    'bauhinia': 'https://thebauhinia.com.hk/tch/the-bauhinia-apartments-central/',
    'hotelPhoto': 'https://www.chinneygroup.com/chinney50/wp-content/uploads/2025/07/Chinney_Website_Spread_20250626-compressed.pdf#page=20',
    'ovolo': 'https://www.makearchitects.com/projects/ovolo-central/',
    '168': 'https://www.valueproperties.com.hk/en-US/buildings/168-queens-road-central',
    'shw': 'https://www.rvd.gov.hk/doc/tc/urban.pdf#page=337',
    'caine_hill': 'https://ps-store.hket.com/project/918/phase/918-1150/brochure/918-1150-CAINE_HILL.pdf#page=44',
    'caine_63': 'https://hk.centanet.com/findproperty/detail/%E6%85%A7%E6%BA%90%E9%96%A3-_LAM952',
    'temple': 'https://www.amo.gov.hk/tc/heritage-trails/cw-trails/sheungwan/section-b/b18/index.html',
    'plaza': 'https://www.rp.com.hk/building/China-Merchants-Plaza-1006513',
    'hennessy': 'https://www.dln.com.hk/en/project/commercial/One-Hennessy',
}
# Different treatments for the survey lots. Code, principal street edge,
# and logical storey count. Zero requests no habitable-storey assumption.
STYLES = {
    '3401415633': ('glenealy', 12, 27), '3374515634': ('fook_kee', 8, 23),
    '3375516432': ('bauhinia', 10, 15), '3375616432': ('hotel', 7, 5),
    '3397315711': ('ovolo', 0, 4), '3385216188': ('168', 2, 3),
    '3380816213': ('office', 0, 6), '3480715677': ('office', 7, 3),
    '3371115852': ('caine_hill', 3, 23), '3373015824': ('caine_63', 13, 22),
    '3359616473': ('plaza', 5, 26), '3359016469': ('plinth', 7, 3),
    '3357816344': ('older', 0, 23), '3353416341': ('office', 0, 5),
    '3544515469': ('hennessy', 2, 3), '3373715924': ('older', 0, 6),
    '3447215502': ('civic', 0, 6), '3359716327': ('older', 0, 2),
    '3361116313': ('older', 0, 3), '3366216106': ('older', 0, 6),
    '3351716121': ('temple', 2, 0), '3350816124': ('temple', 3, 0),
}
SLIM = {'fook_kee', 'older', 'caine_63'}
CURTAIN = {'168', 'office', 'plaza', 'plinth', 'hotel', 'hennessy', 'ovolo'}
FOCUS = {'168', 'ovolo', 'fook_kee', 'bauhinia', 'hotel', 'glenealy', 'caine_hill', 'plaza'}
SKIN = '10 街廓 / Fitted building faces'
SHELL = '04 補測 / Registered outlines'
table([
    ('RM Blue','537483',.19,.39,0.,1.,'curtain',.45),
    ('RM Silver','799299',.19,.38,0.,1.,'curtain',.4),
    ('RM Smoke','2e444e',.18,.38,0.,1.,'curtain',.43),
    ('RM Lobby','495954',.19,.27,0.,1.,'glass',.58),
    ('RM Ink','242c30',.3,.61), ('RM Sash','838f8f',.34,.56),
    ('RM Stone','c7bfae',.51,.08,0.,1.,'stone'),
    ('RM Sand','dacfb9',.54,.05,0.,1.,'stone'),
    ('RM Grey','919796',.56,.08,0.,1.,'stone'),
    ('RM Gold','b8935d',.338,.58), ('RM Plum','534651',.33,.39),
    ('RM PV','25394a',.206,.3,0.,1.,'curtain',.47),
    ('RM Shield','83a0a2',.173,.17,0.,.45,'glass',.62),
    ('RM Brick','938675',.68,.01,0.,1.,'stone'), ('RM Slate','41585a',.525,.16),
    ('RM Vermilion','843b32',.53,.18), ('RM Cream','ece4cd',.54,.11),
])
_seen = {}
_cache = {}


def _source(atlas, code):
    """Read millimetre vertices without changing the atlas assignment."""
    key = code[:10]
    if key in _cache:
        return _cache[key]
    if key not in atlas.entries:
        return None
    file, e = atlas.entries[key]
    raw = np.frombuffer(atlas.zip[file].read(key+'.mm'), dtype='<i4')
    n, m = map(int, raw[:2])
    assert n == e['nv'] and m == e['nf'] and len(raw) == 2+3*(n+m)
    v = raw[2:2+n*3].reshape(-1,3)*.001
    f = raw[2+n*3:].reshape(-1,3)
    assert np.max(abs(v.min(0)-e['min'])) < .0011 and np.max(abs(v.max(0)-e['max'])) < .0011
    _cache[key] = v, f, e
    return v, f, e


def _section(src, level):
    """Intersect triangles with a horizontal plane, including holes/courts."""
    v, f, e = src
    # Sample well away from an exact quantised vertex elevation.
    z = round(float(level), 4)+.000037
    if z <= e['min'][2] or z >= e['max'][2]:
        return Polygon()
    tri = v[f]
    tri = tri[(tri[:,:,2].min(1) < z) & (tri[:,:,2].max(1) > z)]
    if not len(tri):
        return Polygon()
    after = np.roll(tri, -1, axis=1)
    crosses = (tri[:,:,2] < z) != (after[:,:,2] < z)
    a, b = tri[crosses], after[crosses]
    xy = a[:,:2]+(b[:,:2]-a[:,:2])*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    segments = xy.reshape(-1,2,2).round(4)
    lines = S.linestrings(segments[np.linalg.norm(segments[:,1]-segments[:,0],axis=1)>.00001])
    if not len(lines):
        return Polygon()
    faces = list(parts(S.polygonize(S.get_parts(S.union_all(lines)))))
    if not faces:
        return Polygon()
    keep = []
    # Exclude courtyards: the nearest upward ray must meet a top face,
    # or a closed outline without projected cap data, not an underside.
    roof = v[f]
    d1 = roof[:,1]-roof[:,0]
    d2 = roof[:,2]-roof[:,0]
    det = d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]
    ok = (abs(det) > 1.e-7) & (roof[:,:,2].max(1)>z)
    a, d1, d2, det = roof[ok,0], d1[ok], d2[ok], det[ok]
    for part in faces:
        q = part.representative_point()
        dx, dy = q.x-a[:,0], q.y-a[:,1]
        u = (dx*d2[:,1]-dy*d2[:,0])/det
        t = (dy*d1[:,0]-dx*d1[:,1])/det
        h = a[:,2]+u*d1[:,2]+t*d2[:,2]
        inside = (u>=0) & (t>=0) & (u+t<=1) & (h>z)
        if not inside.any() or det[inside][np.argmin(h[inside])] > 0:
            keep.append(part)
    return S.union_all(keep)


def _host_masks(code, atlas):
    result = []
    for other in HOSTS.get(code, []):
        src = _source(atlas, other)
        if src is None:
            continue
        owner = atlas.used.get(other[:10])
        if owner and owner[0] != other:
            continue
        result.append((other, src))
    return result


def _clear(g, hosts, lo, hi, log):
    if not hosts:
        return g
    occupied = []
    for other, src in hosts:
        start = max(lo, src[2]['min'][2])
        end = min(hi, src[2]['max'][2])
        if end-start < .03:
            continue
        hits = [_section(src, start+alpha*(end-start)).intersection(g) for alpha in (.109,.491,.906)]
        ratio = [round(q.area/g.area,4) for q in hits]
        log['sections'].append([other, round(start,3), round(end,3), ratio])
        if min(ratio) > .985:
            return Polygon()
        occupied.extend(hits)
    if not occupied:
        return g
    footprint = S.union_all(occupied)
    if footprint.area < .006:
        return g
    left = g.difference(footprint.buffer(.013, quad_segs=2))
    # Omit numerical slivers, never bridge otherwise disconnected components.
    return S.union_all([p for p in parts(left) if p.area>.13 and not p.buffer(-.049).is_empty])


class _Run:
    """Facade tangent follows the exterior counter-clockwise. Depth goes in."""
    def __init__(self, a, b, idx):
        self.a=a
        self.i=idx
        x,y=b[0]-a[0],b[1]-a[1]
        self.w=hypot(x,y)
        self.r=atan2(y,x)
        self.u=x/self.w
        self.v=y/self.w

    def p(self,x,d,z):
        return self.a[0]+self.u*x-self.v*d, self.a[1]+self.v*x+self.u*d, z

    def cut(self,a,b,d,back):
        return Polygon([self.p(x,y,0)[:2] for x,y in ((a,d),(b,d),(b,back),(a,back))])

    def strip(self,m,a,b,d,depth,z,h,mat):
        if b>a and h>z:
            m.box(self.p((a+b)/2,d,(z+h)/2),(b-a,depth,h-z),mat,self.r)

    def quad(self,m,a,b,d,z,h,mat):
        m.quad(self.p(a,d,z),self.p(b,d,z),self.p(b,d,h),self.p(a,d,h),mat)


def _edges(b, priority):
    result=[]
    for ring in b['p']:
        q=ring[0]
        direct=Polygon(q).exterior.is_ccw
        for i,(a,c) in enumerate(zip(q,q[1:]+q[:1])):
            if hypot(c[0]-a[0],c[1]-a[1])<1.67:
                continue
            result.append(_Run(a,c,i) if direct else _Run(c,a,i))
    return sorted(result,key=lambda r:(r.i==priority,r.w),reverse=True)


def _palette(style):
    if style in ('bauhinia','hotel'):
        return 'RM Plum','RM Gold','RM Smoke'
    if style == 'ovolo':
        return 'RM Ink','RM Ink','RM Lobby'
    if style in ('office','plaza','168','hennessy','plinth'):
        return 'RM Grey','RM Sash','RM Blue' if style!='168' else 'RM Smoke'
    if style in SLIM:
        return 'RM Stone','RM Sash','RM Smoke'
    if style in ('glenealy','caine_hill'):
        return 'RM Sand','RM Gold','RM Silver'
    return 'RM Stone','RM Grey','RM Blue'


def _face(m,f,a,b,d,lo,hi,style,kind):
    wall,trim,glass=_palette(style)
    length=b-a
    actual=d-.012
    if kind=='pv':
        # One opaque photovoltaic side, not a row of fictional windows.
        f.quad(m,a,b,actual,lo,hi,'RM PV')
        n=max(1,round(length/1.18))
        for j in range(1,n):
            u=a+j*length/n
            f.strip(m,u-.012,u+.012,actual-.022,.039,lo,hi,'RM Ink')
        f.strip(m,a,b,actual-.019,.036,(lo+hi)/2-.022,(lo+hi)/2+.022,'RM Ink')
        return
    if kind=='blade':
        f.quad(m,a,b,actual,lo,hi,'Well')
        count=7 if length<4 else 10
        for j in range(count):
            z=lo+(hi-lo)*(j+.5)/count
            f.strip(m,a,b,d*.39,.087,z-.045,z+.042,trim)
        return
    if kind=='entry':
        # Stepped side returns, gridded transom and a separate canopy.
        z=min(hi-.185,lo+2.385)
        f.quad(m,a,b,actual,lo,hi,'RM Lobby')
        n=max(2,round(length/1.31))
        for j in range(n+1):
            t=a+.046+(length-.092)*j/n
            f.strip(m,t-.034,t+.034,actual-.046,.102,lo,hi,trim)
        mid=(a+b)/2
        for x in (mid-.14,mid+.14):
            f.strip(m,x-.018,x+.018,actual-.185,.04,lo+.68,min(z-.08,lo+1.38),'Steel')
            for y in (.75,1.30):
                f.strip(m,x-.017,x+.017,actual-.121,.141,lo+y,lo+y+.029,'Steel')
        f.strip(m,a,b,actual-.04,.106,z-.072,z+.038,trim)
        f.strip(m,a,b,d*.5,d-.04,z+.048,z+.138,wall)
        f.strip(m,a,b,.059,.108,z+.025,z+.166,trim)
        f.strip(m,a+.142,b-.142,.242,.047,z+.035,z+.05,'RM Cream')
        return
    balcony=kind=='balcony'
    density=1.12 if balcony else 1.51 if style not in SLIM else 1.36
    count=max(2,round(length/density))
    head=hi-.16
    sill=lo+(.108 if balcony else .364 if style in SLIM else .222)
    f.quad(m,a,b,actual,lo,sill,'RM Ink' if style in CURTAIN else wall)
    f.quad(m,a,b,actual,sill,head,glass)
    f.quad(m,a,b,actual,head,hi,'RM Smoke' if style in CURTAIN else trim)
    for j in range(1,count):
        t=a+length*j/count
        w=.058 if style=='ovolo' else .036 if style in CURTAIN else .046
        f.strip(m,t-w/2,t+w/2,actual-.029,.079,sill,hi,trim)
    for h in [sill,head]:
        f.strip(m,a,b,actual-.033,.087,h-.036,h+.036,trim)
    if style in ('ovolo','168') or style in SLIM:
        h=sill+.64*(head-sill)
        f.strip(m,a,b,actual-.042,.067,h-.023,h+.023,trim)
    if balcony:
        f.strip(m,a,b,.089,.073,lo,lo+.121,'RM Ink')
        f.strip(m,a,b,.089,.059,lo+1.044,lo+1.099,trim)
        for j in range(count):
            x=a+length*j/count
            f.strip(m,x+.014,x+length/count-.014,.09,.02,lo+.116,lo+1.045,'RM Shield')
        f.strip(m,a,b,d*.5,d-.012,hi-.068,hi,wall)
    else:
        f.strip(m,a,b,.071,.135,lo+.006,lo+.074,trim)
    if style in ('bauhinia','hotel'):
        for x in (a+.034,b-.034):
            f.strip(m,x-.027,x+.027,.051,.084,lo,hi,'RM Gold')


def _floor(body,m,g,runs,style,street,num,n,lo,hi,top):
    wall,trim,_=_palette(style)
    H=hi-lo
    exposed=abs(hi-top)<.0001
    if H<1.957 or g.area<5.7:
        body.extrude(g,lo,hi,wall,'Roof' if exposed else trim)
        return 0
    low=lo+(.064 if num==0 else min(.235,H*.079))
    high=hi-(.365 if exposed else .168)
    cuts=[]
    limit=14 if style=='bauhinia' else 6 if style in FOCUS else 4 if style!='annex' else 3
    prepared=g.buffer(.002)
    S.prepare(prepared)
    for f in runs[:limit]:
        if f.w<1.9:
            continue
        solar=style=='bauhinia' and f.i in (0,2,4)
        pitch=6.28 if style in CURTAIN or solar else 3.98 if style in SLIM else 4.61
        count=max(1,round(f.w/pitch))
        if style=='annex':
            count=min(count,3)
        for j in range(count):
            l=f.w*j/count
            r=f.w*(j+1)/count
            pad=.107 if style in CURTAIN else .157
            a=l+pad
            b=r-pad
            if b-a<1.16:
                continue
            entry=(num==0 and f.i==street and j==count//2 and H>2.72
                   and style in CURTAIN and b-a>2.09)
            if solar:
                kind='pv'
            elif entry:
                kind='entry'
            elif style in ('glenealy','caine_hill') and j%2==0 and f.w>4.14:
                kind='balcony'
            elif style=='ovolo' and num==2 and f.i==street:
                kind='balcony'
            elif style=='annex' or (style in ('office','plaza','plinth') and num==n-1 and j%3==0 and f.i!=street):
                kind='blade'
            else:
                kind='window'
            d={'pv':.094,'entry':1.174,'balcony':.971,'blade':.185,'window':.168}[kind]
            if not prepared.covers(f.cut(a,b,.008,d)):
                if not prepared.covers(f.cut(a,b,.008,.112)):
                    continue
                d=.112
                kind='window'
            cut=f.cut(a,b,-.014,d)
            if any(cut.intersects(q) for q in cuts):
                continue
            cuts.append(cut)
            _face(m,f,a,b,d,low,high,style,kind)
    body.extrude(g,lo,low,trim if num else wall,wall)
    piece=g.difference(S.union_all(cuts)) if cuts else g
    # Vertical-only walls avoid duplicated coplanar fill inside the structure.
    for poly in parts(piece):
        for ring in [poly.exterior,*poly.interiors]:
            q=list(ring.coords)
            for a,b in zip(q,q[1:]):
                body.quad((*a,low),(*b,low),(*b,high),(*a,high),wall)
    if exposed:
        _roof(body,m,g,high,hi,style,wall,trim)
    else:
        body.extrude(g,high,hi,wall)
    return len(cuts)


def _roof(body,m,g,z,top,style,wall,trim):
    # The plant/kerb relief is within the measured roof envelope.
    body.extrude(g,z,z+.075,wall,'Roof')
    inside=g.buffer(-.161,join_style=2,mitre_limit=1.65)
    body.extrude(g.difference(inside),z+.075,top,wall,trim)
    if inside.is_empty or g.area<43:
        return
    inner=g.buffer(-.606,join_style=2,mitre_limit=1.7)
    if inner.is_empty:
        return
    rectangle=inner.minimum_rotated_rectangle
    corners=list(rectangle.exterior.coords)
    a,b=max(zip(corners,corners[1:]),key=lambda p:hypot(p[0][0]-p[1][0],p[0][1]-p[1][1]))
    run=_Run(a,b,0)
    center=inner.representative_point()
    dx,dy=center.x-a[0],center.y-a[1]
    u=dx*run.u+dy*run.v
    v=dy*run.u-dx*run.v
    w=min(3.65,run.w*.16)
    cap=run.cut(u-w,u+w,v-1.33,v+1.33).intersection(inner)
    m.extrude(cap,z+.076,top-.062,trim,'RM Grey')
    for q in (-.736,.736):
        block=run.cut(u-w+.18,u+w-.18,v+q-.256,v+q+.256)
        if inner.covers(block):
            m.extrude(block,top-.063,top-.036,'RM Ink')
            for j in range(6):
                x=u-w+.27+j*(2*w-.54)/5
                run.strip(m,x-.041,x+.041,v+q,.497,top-.036,top-.013,trim)


def _temple(body, m, b, g, edge):
    # AMO: Man Mo is two halls with three bays. Only this and Lit Shing
    # Kung are the unassigned quadrilaterals, not the adjoining third site.
    q=b['p'][0][0]
    if len(q)!=4:
        body.extrude(g,b['b'],b['h'],'RM Brick','RM Slate')
        return
    if Polygon(q).exterior.is_ccw:
        a,c,d,e=[q[(edge+j)%4] for j in range(4)]
    else:
        a,c,d,e=[q[(edge+j)%4] for j in (1,0,-1,-2)]
    def p(u,v,z):
        return tuple((1-v)*(a[k]*(1-u)+c[k]*u)+v*(e[k]*(1-u)+d[k]*u) for k in (0,1))+(z,)
    high=b['h']
    main=b['id'][:10]=='3351716121'
    z=high-(1.86 if main else 1.19)
    body.extrude(g,b['b'],z,'RM Brick','RM Slate')
    # The registered open courtyard occupies 32.26–56.64 percent
    # of the long axis. Stop both sets of tiles short of that void.
    halls=((0.,.317),(.573,1.)) if main else ((0.,.425),(.561,1.))
    for front,back in halls:
        mid=(front+back)/2
        peak=high-.204
        for x,y,h,k in ((front,mid,z+.034,peak),(mid,back,peak,z+.034)):
            for j in range(4):
                u,v=j/4,(j+1)/4
                t,u1=x+(y-x)*u,x+(y-x)*v
                z0=h+(k-h)*u-.114*4*u*(1-u)
                z1=h+(k-h)*v-.114*4*v*(1-v)
                m.quad(p(0,t,z0),p(1,t,z0),p(1,u1,z1),p(0,u1,z1),'RM Slate')
                for end in (0,1):
                    r=[p(end,t,z),p(end,u1,z),p(end,u1,z1),p(end,t,z0)]
                    if end==0:
                        r.reverse()
                    m.quad(*r,'RM Brick')
            n=32 if main else 14
            for j in range(1,n):
                u=j/n
                for v in (0.,.5):
                    w=v+.5
                    s0=h+(k-h)*v-.114*4*v*(1-v)
                    s1=h+(k-h)*w-.114*4*w*(1-w)
                    m.bar(p(u,x+(y-x)*v,s0+.013),p(u,x+(y-x)*w,s1+.013),.052,.037,'RM Grey')
        m.bar(p(.012,mid,high-.13),p(.988,mid,high-.13),.276,.26,'RM Slate')
        for v in (front,back):
            m.bar(p(.016,v,z+.024),p(.984,v,z+.024),.178,.203,'RM Vermilion')
    f=_Run(a,c,edge)
    count=3 if main else 1
    for j in range(count):
        l=f.w*(j+.089)/count
        r=f.w*(j+.911)/count
        f.quad(m,l,r,-.012,b['b']+.21,z-.392,'RM Vermilion')
        f.strip(m,l,r,-.088,.118,z-.393,z-.24,'RM Cream')
        for x in (l+.062,r-.062):
            m.pipe(f.p(x,-.117,b['b']),f.p(x,-.117,z-.272),.121,'RM Vermilion',9)
            m.pipe(f.p(x,-.117,b['b']),f.p(x,-.117,b['b']+.341),.151,'Stone',9)


def _overhead(m,g,top,source):
    """Seat short columns against an actual downward face. Geometry is
    explicitly separate from the original registered podium height."""
    v,f,e=source
    low=float(e['min'][2])
    if not .018<low-top<2.20:
        return 0
    triangles=v[f]
    tri=triangles[triangles[:,:,2].min(1)<low+.746]
    u=tri[:,1]-tri[:,0]
    w=tri[:,2]-tri[:,0]
    det=u[:,0]*w[:,1]-u[:,1]*w[:,0]
    sel=det < -.00002
    a=tri[sel,0]
    u,w,det=u[sel],w[sel],det[sel]
    if not len(a):
        return 0
    span=_section(source,low+.361).intersection(g)
    made=0
    for poly in parts(span.buffer(-.386,join_style=2,mitre_limit=1.75)):
        if poly.area < 1.21:
            continue
        edge=poly.exterior
        n=max(3,ceil(edge.length/6.25))
        for j in range(n):
            q=edge.interpolate((j+.21)/n,normalized=True)
            dx,dy=q.x-a[:,0],q.y-a[:,1]
            s=(dx*w[:,1]-dy*w[:,0])/det
            t=(dy*u[:,0]-dx*u[:,1])/det
            z=a[:,2]+s*u[:,2]+t*w[:,2]
            inside=(s>=0)&(t>=0)&(s+t<=1)
            if not inside.any():
                continue
            hit=float(z[inside].min())
            if not .02<hit-top<2.79:
                continue
            m.pipe((q.x,q.y,top),(q.x,q.y,hit),.159,'RM Grey',10)
            if hit-top>.318:
                m.pipe((q.x,q.y,hit-.22),(q.x,q.y,hit),.169,'RM Sash',10,.312)
            made+=1
    return made


def _ovolo_pair(dest,details,g,cx,cy,meta,atlas,log):
    # 11-SW-8C: the T stem carries the low shell, while the P stem holds
    # the upper building. Keep both *original* neighbouring survey meshes.
    from geometry_atlas import labels, facades
    upper=_source(atlas,'3356016192P20060312')
    lower=_source(atlas,'3355916190T20050430')
    if upper is None or lower is None:
        return False
    v,f,e=upper
    profile=[lower[2]['min'][2],lower[2]['max'][2],e['min'][2],e['max'][2]]
    if not np.allclose(profile,[5.115,22.586,19.641,97.208],rtol=0.,atol=.018):
        log['review']='Changed hotel shell elevations, inspect new survey.'
        return False
    if e['source']!='B335601619202063C0' or e['sheet']!='11-SW-8C':
        return False
    if '3356016192' in atlas.used:
        return False
    attrs={**meta,'survey':e['source'],'sheet':e['sheet'],'paired_with':'3355916190T20050430',
           'model_bottom':profile[2],'model_top':profile[3],'source_class':'3D Map GLTF0'}
    actual=dict(id='3355916190T20050430',name='Ovolo Hotel',b=9.4,h=97.2,f=21,core=False)
    materials,indices=labels(actual,v,f,'RM Smoke')
    dest.put('Queen’s Road Central · paired upper survey',SHELL,v,f,materials,indices,attrs)
    facades(details,actual,g,cx,cy,attrs,v,f,atlas.probes)
    log.update(status='survey pair recovered',pair='3355916190T20050430',
               pairMesh=lower[2]['source'],retainedMesh=e['source'],modelBands=profile,source='shw')
    return True



def _open_cover(body,b,g,atlas,log):
    """The GIS code Op already denotes an *open* structure, not a shop."""
    code=b['id']
    hosts=_host_masks(code,atlas)
    top,base=float(b['h']),float(b['b'])
    low=top-min(.244,(top-base)*.068)
    roof=_clear(g,hosts,low,top,log)
    if code=='3503215391T20130304' and hosts:
        # Five independent ray planes on the exported shell of this exact
        # survey revision contain the full curved arc. A small tear in an
        # open survey contour must not cause a second roof inside the mall.
        e=hosts[0][1][2]
        if (e['source']=='B350081546102063C2' and e['nf']==6226 and
                abs(e['min'][2]-5.946)<.002 and abs(e['max'][2]-33.423)<.002):
            log['preflight']='All sampled points inside host, 5 planes of the curved lot, run 49602656017.'
            roof=Polygon()
    if roof.is_empty:
        log['status']='absorbed by surveyed envelope'
        return
    body.extrude(roof,low,top,'RM Grey','Roof')
    rim=roof.difference(roof.buffer(-.107,join_style=2))
    body.extrude(rim,low-.117,low,'RM Ink')
    # Keep tall connections and the surveyed residual strips column-free.
    # No inferred posts on carriageways or through another measured shell.
    if code in ('3498716014T20130205','3487316146T20220712'):
        for polygon in parts(roof.buffer(-.298,join_style=2)):
            for x,y in list(polygon.exterior.coords)[:-1]:
                body.pipe((x,y,base),(x,y,low),.076,'Steel',8)
    body.done()
    log['status']='open eave'
    log['effectiveRoofM2']=round(roof.area,3)


_support_plan={}


def foundation_plan(b,g):
    """Optional: use only unoccupied base surface with Foundation.support."""
    return _support_plan.get(b['id'],g)


def _build(dest,details,b,g,cx,cy,meta,atlas,log):
    code=b['id']
    stem=code[:10]
    lo=float(b['b'])
    hi=float(b['h'])
    name=(b.get('name') or 'Street block')+' · '+code
    _support_plan[code]=Polygon()
    if code=='3356016192P20060312' and _ovolo_pair(dest,details,g,cx,cy,meta,atlas,log):
        return
    body=dest.mesh(name,SHELL,**meta)
    if b.get('type')=='Op':
        _open_cover(body,b,g,atlas,log)
        return
    if code in EXTERNAL or code in WHEEL or b.get('type')=='Te':
        body.extrude(g,lo,hi,'OldBlock' if code in WHEEL else 'Clad','Roof')
        body.done()
        log['status']='wheelpark base only' if code in WHEEL else 'outline only'
        if code not in WHEEL:
            _support_plan[code]=g
        return
    m=details.mesh('Outer detailing · '+code,SKIN,**meta)
    profile,edge,count=STYLES.get(stem,('annex',-1,0))
    log['family']=profile
    if profile in SOURCES:
        log['source']=profile
    if profile=='hotel':
        log['source']='bauhinia'
    if profile=='plinth':
        log['source']='plaza'
    if profile=='temple':
        _temple(body,m,b,g,edge)
        body.done()
        m.done()
        _support_plan[code]=g
        log['status']='two-hall roof' if stem=='3351716121' else 'annex pitched roof'
        return
    # Storeys in a large parent building are sometimes copied onto a
    # 2.9 m roof appendage. Do not replicate the parent floor count there.
    height=hi-lo
    if not count or height/count<2.25:
        count=1 if height<5.75 or g.area<22 else max(1,round(height/4.14))
    levels=np.linspace(lo,hi,count+1)
    log['divisions']=count
    runs=_edges(b,edge)
    hosts=_host_masks(code,atlas)
    if runs and edge>=0 and profile in CURTAIN:
        face=runs[0]
        x,y,_=face.p(face.w*.5,-.036,0.)
        log['frontage']=[round(x,3),round(y,3),round(float(ground(x,y)),3)]
    seen_z=[]
    cut=0
    projected=[]
    buried=[]
    for j in range(count):
        low=float(levels[j])
        high=float(levels[j+1])
        breaks={low,high}
        for host,src in hosts:
            for bound in ('min','max'):
                z=float(src[2][bound][2])
                if low+.046<z<high-.046:
                    breaks.add(z)
        values=sorted(breaks)
        for z0,z1 in zip(values,values[1:]):
            if z1-z0 < .004:
                continue
            clear=_clear(g,hosts,z0,z1,log)
            if clear.is_empty or clear.area<.136:
                buried.append([round(z0,3),round(z1,3)])
                continue
            if abs(z0-lo)<.001:
                _support_plan[code]=clear
            ratio=clear.area/g.area
            projected.append(round(ratio,4))
            seen_z.append((z0,z1))
            cut+=_floor(body,m,clear,runs,profile,edge,j,count,z0,z1,hi)
    body.done()
    m.done()
    log.update(exposedBands=len(seen_z),coveredBands=buried,openings=cut)
    if not seen_z:
        log['status']='absorbed by surveyed envelope'
        return
    log['visibleMPD']=[round(seen_z[0][0],3),round(seen_z[-1][1],3)]
    log['visibleFractions']=[min(projected),max(projected)]
    log['status']='partial complement' if buried or min(projected)<.997 else 'registered envelope'
    if code in SUPPORT:
        src=_source(atlas,SUPPORT[code])
        if src:
            link=details.mesh('Transfer bearings · '+stem,SKIN,inferred=True,**meta)
            log['bearingTarget']=SUPPORT[code]
            log['gapMPD']=round(float(src[2]['min'][2])-hi,3)
            log['bearings']=_overhead(link,g,hi,src)
            link.done()


def furnish_remaining(dest,details,b,g,cx,cy,meta,atlas):
    """True means handled here. Skip stock and its detail_city pass."""
    code=b['id']
    if code not in SCOPE or code in OTHERS:
        return False
    before=dest.nf+details.nf
    record=dict(name=b.get('name',''),sourceRange=[b['b'],b['h']],registeredCount=b.get('f'),
                areaM2=round(g.area,3),category='central' if code in CORE else 'context',sections=[])
    _build(dest,details,b,g,cx,cy,meta,atlas,record)
    record['triangles']=int(dest.nf+details.nf-before)
    _seen[code]=record
    return True


def report(atlas):
    """Call after the construction loop, before or after atlas.report()."""
    registered={row[0] for row in atlas.used.values()}
    matched=set()
    for code in SCOPE:
        if code in _seen:
            continue
        if code in OTHERS:
            _seen[code]=dict(status='separate bespoke asset',asset=OTHERS[code])
        elif code in registered:
            matched.add(code)
            _seen[code]=dict(status='handled by atlas')
    pending=sorted(SCOPE-set(_seen))
    counts=Counter(row['status'] for row in _seen.values())
    missing=set()
    for code,row in _seen.items():
        for host,lo,hi,pcts in row.get('sections',[]):
            if max(pcts)>.002 and host not in registered:
                missing.add(host)
    decisions=dict(sorted(_seen.items()))
    summary=dict(scoped=len(SCOPE),processed=len(decisions),unaccounted=pending,
                 states=dict(counts),unconfirmedHosts=sorted(missing),
                 triangles=sum(d.get('triangles',0) for d in decisions.values()))
    obj=dict(summary=summary,sources=SOURCES,
             coordinates='EPSG:2326 minus 834450,816250. All levels in mPD.',
             evidence='LandsD registered polygons and datums. GLTF0 triangle sections at '
                      '10.9, 49.1 and 90.6 percent of each contact interval. '
                      'Interpreted floor spacing, apertures, finishes, street assignments, '
                      'roof profiles and bearings. No interiors or photograph projection. '
                      'Coverage is measured on sampled planes, not a volumetric survey.',
             sections=['host','low','high','three planar fractions'],
             parts=decisions)
    (QA/'remnants_v1.0.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    print('REMAINING ENVELOPES',summary,flush=True)
    for code,entry in decisions.items():
        if entry.get('status') in ('absorbed by surveyed envelope','survey pair recovered') or 'gapMPD' in entry:
            print('REMAINING LINK',code,entry['status'],entry.get('pair',''),
                  entry.get('gapMPD'),entry.get('bearings'),flush=True)
    _cache.clear()
    return summary
