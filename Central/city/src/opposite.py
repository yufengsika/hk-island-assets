"""Central's opposite shore, a far-distance representation built on GIS rings.

For each registered record, use furnish_opposite(...) as the geometry branch
*before* stock() in buildings.py. A zero return means use the existing branch.
Never put a second wall over a low-precision depth buffer at 1-3 kilometres.
Footprints and the roof and base mPD come from the city's Lands Department
records. Decorative profiles, service tiers and colour are interpretations,
not a claim to have surveyed specific windows or the individual setbacks.

https://www.kpf.com/project/international-commerce-centre
https://www.herzogdemeuron.com/projects/415-m-plus/
https://www.harbourcity.com.hk/en/explore-hc/services-facilities/ocean-terminal-deck/
https://www.office.harbourcity.com.hk/office/
https://www.hkculturalcentre.gov.hk/en/hkcc/aboutus/asketchofthecentre.html
https://www.hkie.org.hk/hkietransactions/article_detail.php?id=573
https://www.kpf.com/project/victoria-dockside
https://www.kpf.com/project/rosewood-hong-kong
"""
from math import cos, floor, hypot, isfinite, pi
from shapely.geometry import box
from meshkit import table, parts, triang

GROUP = '03 九龍 / Opposite shore'
# Full CSUID includes block type and effective date. Do not shadow a later
# revised record, another part of the same site, or any new survey mesh.
GROUPS = {
    'icc': (
        '3455218259T20050429',),
    'mplus': (
        '3444117991T20210408',),
    'ceramics': (
        '3443918016P20210521', '3443118089T20210408', '3447518103T20210408',),
    'plain': (
        '3401818070T20220621', '3415817888T20210326', '3431317818T20050430',
        '3458318302T20090317', '3527318135T20180208', '3540818204P20050523',),
    'cullinan': (
        '3460218417T20071116', '3462918505T20071116',),
    'harbour': (
        '3465918240T20050430', '3470218231T20050430', '3474418229T20050430',),
    'arch': (
        '3480418238T20050809', '3483518241T20050809', '3486718306T20050809',
        '3486818271T20050809', '3485218254T20050809',),
    'sorrento': (
        '3468118644T20050430', '3472818625T20050430', '3479818595T20050430',
        '3483818579T20050430', '3487718563T20050430',),
    'water': (
        '3480018395T20050430', '3483318383T20050430', '3484118495T20050430',
        '3486418431T20050430', '3487018367T20050430', '3487618481T20050430',),
    'jade': (
        '3499118344T20260615', '3499118543T20260615', '3502018393T20260615',
        '3503618508T20260615', '3559417584T20240307', '3605117642T20050430',
        '3583817716T20240301', '3591617945T20050430',),
    'park': (
        '3538518123T20050430', '3540218161T20050430', '3543718182T20050430',
        '3788418252T20050430', '3789218271T20060516', '3788518305T20050430',),
    'pacific': (
        '3528917981T20050430', '3530217884T20050430',),
    'gateway': (
        '3532917839T20050430', '3533617750T20050430', '3535417663T20050430',
        '3536917845T20050430', '3537317568T20050430',),
    'cruise': (
        '3535817370T20050430', '3545017351P20060311', '3517217672T20050430',
        '3526717841P20050930',),
    'shop': (
        '3534617825P20050810', '3540017451P20060116', '3545617307P20060311',
        '3550417624P20050812', '3551217446P20050810', '3551417531P20050812',
        '3563917451P20050810', '3566317354P20060311', '3586317369P20060311',
        '3593417625P20080331', '3601317392P20240826', '3616017496P20240826',),
    'ocean': (
        '3542617312T20050430', '3543817459T20060116', '3548417647T20050810',
        '3549617599T20050810', '3551817554T20050430', '3538617744T20050430',
        '3539917696T20050430', '3541817601T20050430', '3542717553T20050430',
        '3565117476T20050430', '3582617623T20050430',),
    'hotel': (
        '3544417367T20050430', '3537917791T20050430', '3540817649T20050430',
        '3552017526T20050430', '3567617354T20050430', '3571817422T20050430',
        '3584117371T20050430', '3581017541T20050430', '3589717379T20191003',
        '3589217380P20191004',),
    'one': (
        '3553717452T20050430',),
    'peking': (
        '3574817566P20091005', '3574817596T20091005', '3575217537T20091005',
        '3582417876T20100421', '3587517889P20100422', '3582017442T20050430',
        '3570217653T20050430',),
    'heritage': (
        '3553817317P20090224', '3555317380P20090225', '3555217430T20050430',
        '3574217371T20050430', '3574117384T20050430',),
    'cultural': (
        '3560617222T20050430',),
    'tile': (
        '3560117267T20050430', '3564417260T20050430', '3566517195T20050430',
        '3567517226T20050430',),
    'art': (
        '3576917177P20060311',),
    'regent': (
        '3597617186P20120215', '3596217166T20050430',),
    'residences': (
        '3595417627T20080331', '3595717445T20251218', '3598817533T20050430',),
    'rosewood': (
        '3615217330T20180806',),
    'terrace': (
        '3605617233T20180806',),
    'musea': (
        '3605217262P20180806', '3615617334P20180806',),
    'east': (
        '3622217521T20050430', '3623817736T20050430', '3626117683T20050430',
        '3628017573P20060311', '3628517563T20050430', '3631017793P20060311',
        '3630517788T20050430', '3634217726T20050430', '3636517651P20060311',
        '3636617651T20050430', '3643117710T20050430', '3654517794T20231129',
        '3656917830T20050430', '3692718049T20050430', '3711817886T20051230',
        '3731817987T20160415', '3747518026T20161205', '3779218147T20050430',
        '3786518209T20050430',),
}
INDEX = {csuid:group for group,keys in GROUPS.items() for csuid in keys}
assert len(INDEX)==sum(len(v) for v in GROUPS.values())

table([
    ('KS deep','203849',.29,.37,0,1,'mirror'),
    ('KS slate','374f60',.26,.41,0,1,'mirror'),
    ('KS blue','456e86',.191,.436,0,1,'mirror'),
    ('KS fjord','6990a1',.23,.39,0,1,'mirror'),
    ('KS cloud','91abb4',.232,.49,0,1,'mirror'),
    ('KS indigo','385576',.25,.32,0,1,'mirror'),
    ('KS teal','317372',.224,.403,0,1,'mirror'),
    ('KS smoke','576f71',.245,.321,0,1,'mirror'),
    ('KS ochre','997958',.242,.41,0,1,'mirror'),
    ('KS cove','253e3c',.362,.282),
    ('KS ceramic','406159',.419,.175),
    ('KS linen','c7bfa8',.481,.108,0,1,'stone'),
    ('KS chalk','ddd8ca',.384,.129,0,1,'stone'),
    ('KS red tile','b38979',.598,.114,0,1,'stone'),
    ('KS tile','d8b99e',.491,.081,0,1,'stone'),
    ('KS salt','a69d91',.505,.189,0,1,'stone'),
    ('KS buff','977e64',.512,.116,0,1,'stone'),
    ('KS brass','aa7e4f',.298,.452),
    ('KS bronze','77543d',.312,.463),
    ('KS pearl','cdd2ce',.311,.42),
    ('KS sill','788891',.381,.42),
    ('KS platinum','a5b5c1',.323,.54),
    ('KS silver','cad6d9',.293,.538),
    ('KS rooftop','747974',.598,.119),
    ('KS louvers','303c41',.479,.26),
    ('KS ipe','86543a',.501,.072),
    ('KS planting','36583d',.82,.034,0,1,'leaf'),
    ('KS office','567c88',.329,.332,0,1,'office'),
    ('KS apartments','7b8f91',.474,.202,0,1,'apart'),
    ('KS horizon','d6e7ea',.222,.329,.149)
])

# Each palette lists sea glass, flank glass, structure, and spandrel.
PALETTES = {
    'icc': ('fjord','blue','silver','slate'),
    'mplus': ('cove','smoke','ceramic','louvers'),
    'ceramics': ('cove','smoke','ceramic','cove'),
    'plain': ('smoke','slate','linen','salt'),
    'cullinan': ('blue','slate','platinum','deep'),
    'harbour': ('teal','smoke','chalk','sill'),
    'arch': ('ochre','smoke','brass','bronze'),
    'sorrento': ('slate','blue','pearl','salt'),
    'water': ('smoke','teal','linen','buff'),
    'jade': ('teal','blue','sill','deep'),
    'park': ('slate','teal','pearl','sill'),
    'pacific': ('ochre','bronze','brass','bronze'),
    'gateway': ('blue','slate','silver','platinum'),
    'cruise': ('deep','blue','chalk','pearl'),
    'shop': ('smoke','deep','linen','salt'),
    'ocean': ('slate','blue','chalk','pearl'),
    'hotel': ('smoke','slate','linen','chalk'),
    'one': ('blue','fjord','silver','cloud'),
    'peking': ('indigo','slate','sill','deep'),
    'heritage': ('smoke','slate','chalk','linen'),
    'cultural': ('tile','red tile','tile','buff'),
    'tile': ('slate','smoke','tile','red tile'),
    'art': ('slate','cloud','pearl','sill'),
    'regent': ('blue','deep','salt','bronze'),
    'residences': ('slate','smoke','buff','sill'),
    'rosewood': ('slate','deep','linen','bronze'),
    'terrace': ('smoke','deep','ipe','buff'),
    'musea': ('deep','teal','brass','bronze'),
    'east': ('blue','smoke','linen','salt'),
}
PALETTES = {family:tuple('KS '+k for k in row) for family,row in PALETTES.items()}
assert set(PALETTES)==set(GROUPS)


def base(b):
    """Optional fallback colour when building the undecorated LOD."""
    k = INDEX.get(b['id'])
    return PALETTES[k][0] if k else None


def _spans(ring):
    v = list(ring.coords)
    return zip(v,v[1:])


def _cap(m,g,z,key,underside=False):
    for p in parts(g):
        v,t = triang(p)
        if v is None:
            continue
        m.add([(x,y,z) for x,y in v],t[:,::-1] if underside else t,key)


def _split(a,b,n):
    return [(a+(b-a)*i/n,a+(b-a)*(i+1)/n) for i in range(n)]


class _Run:
    """A directed edge of the CCW outer ring. Recess is positive inside."""
    def __init__(self,a,b):
        self.x,self.y = a
        u,v = b[0]-a[0],b[1]-a[1]
        self.L = hypot(u,v)
        self.c,self.s = u/max(self.L,1.e-9),v/max(self.L,1.e-9)
        dx,dy = 193.-self.x,-self.y+69.
        self.facing = (dx*self.s-dy*self.c)/max(1.,hypot(dx,dy))

    def __call__(self,x,z,d=0.):
        return self.x+x*self.c-d*self.s,self.y+x*self.s+d*self.c,z


def _plane(m,p,a,b,lo,hi,k,d=0.):
    m.quad(p(a,lo,d),p(b,lo,d),p(b,hi,d),p(a,hi,d),k)


def _bevel(m,p,a,b,lo,hi,left,right,key):
    m.quad(p(a,lo,left),p(b,lo,right),p(b,hi,right),p(a,hi,left),key)


def _lining(m,p,a,b,lo,hi,recess,finish):
    """A single recessed face chain with splayed returns, not decals."""
    s = min(recess*.69,(b-a)*.12)
    _bevel(m,p,a,a+s,lo,hi,0.,recess,finish)
    _bevel(m,p,b-s,b,lo,hi,recess,0.,finish)
    return a+s,b-s


def _interiors(m,g,lo,hi,k):
    for ring in g.interiors:
        for a,b in _spans(ring):
            m.quad((*a,lo),(*b,lo),(*b,hi),(*a,hi),k)


def _face_spans(p):
    for a,b in _spans(p.exterior):
        r = _Run(a,b)
        if r.L>.00001:
            yield r


def _body(m,p,lo,hi,group,floors):
    """True bays and sill bands. Merge courses across distance before export."""
    a,b,post,sill = PALETTES[group]
    total = hi-lo
    _interiors(m,p,lo,hi,'KS louvers')
    family = group in ('cullinan','arch','harbour','sorrento','water','park','residences')
    hotel = group in ('heritage','hotel','ocean','regent','east')
    old = group in ('heritage','hotel')
    high = group in ('gateway','rosewood','one','residences','harbour','cullinan')
    civic = group in ('ceramics','art','plain','tile','shop','musea')
    for wall in _face_spans(p):
        L = wall.L
        # Detailed on outward elevations from the west, ferry channel and
        # Central. Preserve mitres, return walls and the backs at lower LOD.
        if wall.facing<-.12 or L<3.62:
            _plane(m,wall,0,L,lo,hi,post if L<2.07 else b)
            continue
        glass = a if wall.facing>.568 else b
        if group=='rosewood':
            glass = a if abs(wall.c)<.54 else b
        if L<6.21 or wall.facing<.123:
            w = min(.899,L*.21)
            _plane(m,wall,0,w,lo,hi,post)
            _plane(m,wall,w,L,lo,hi,glass)
            continue
        # The changes of datum at the base, service transfer and crown are
        # actual surface breaks. Keep every part below the registered top.
        lobby = min(total*.193,4.76 if not civic else 5.96)
        hat = min(.119*total,3.32 if hotel or civic else 5.06)
        lower,upper = lo+lobby,hi-hat
        _plane(m,wall,0,L,lo,lower,'KS deep' if not old else 'KS buff')
        _plane(m,wall,0,L,upper,hi,sill if civic else post)
        if total>42.:
            cornice = min(.86,.031*total)
            _plane(m,wall,0,L,upper-cornice,upper,'KS louvers')
            upper -= cornice
        # Envelope scale per element is derived from the surviving length of
        # this façade. A six-metre return does not get a thirty-metre rhythm.
        span = (7.31 if group=='rosewood' else 8.7 if old else
                13.16 if family else 12.1 if hotel else 15.21)
        n = max(1,min(8 if old or group=='rosewood' else 6,round(L/span)))
        if wall.facing<.31 or group=='east':
            n = min(3,n)
        if L<9.44:
            n = 1
        # A floor count is only used when compatible with the measured
        # interval. The map includes some service-only or combined records.
        f = floors if floors>0 and 2.45<=total/floors<=5.58 else max(1,round(total/(3.32 if family else 4.03)))
        bands = max(1,f-1)
        cap = 16 if high else 10 if family else 12 if hotel else 9
        if L<9.44 or wall.facing<.26:
            cap = 4
        if civic:
            cap = 5
        if group=='east':
            cap = 6
        # Group real courses by an integer interval. Never use a checkerboard.
        every = max(1,(bands+cap-1)//cap)
        t = min(.31,max(.12,1.133*bands/max(1,upper-lower)))
        if group in ('gateway','jade','rosewood','peking','one'):
            t = .113
        if group in ('heritage','ocean','hotel'):
            t = .39
        if civic:
            t = .403 if group!='ceramics' else .67
        jamb = min(1.6,L/n*.19) if old or group=='rosewood' else min(.98,L/n*.126)
        if group=='gateway':
            jamb = min(1.872,L/n*.17)
        for i,(u,v) in enumerate(_split(0.,L,n)):
            x0,x1 = u+jamb*.5,v-jamb*.5
            _plane(m,wall,u,x0,lower,upper,post)
            _plane(m,wall,x1,v,lower,upper,post)
            d = min(.56 if old or civic else .328,(x1-x0)*.044)
            left,right = _lining(m,wall,x0,x1,lower,upper,d,post)
            # Real head and sill returns meet adjacent upper and lower ribbons.
            m.quad(wall(x0,lower),wall(x1,lower),wall(right,lower,d),wall(left,lower,d),sill)
            m.quad(wall(x0,upper),wall(left,upper,d),wall(right,upper,d),wall(x1,upper),'KS louvers')
            tone = glass
            if family and i>0 and i<n-1 and L>14.:
                tone = 'KS apartments'
            if group in ('gateway','jade','peking') and i==n//2:
                tone = 'KS office'
            if group=='musea' and i==1:
                tone = 'KS planting'
            if group=='ceramics':
                tone = 'KS cove' if i%3 else 'KS deep'
            for j in range(0,bands,every):
                k = min(bands,j+every)
                z0 = lower+(upper-lower)*j/bands
                z1 = lower+(upper-lower)*k/bands
                mid = z0+(z1-z0)*t
                key = sill
                if total>116. and j and j//every in (4,10):
                    key = 'KS louvers'
                if group=='musea' and i>0 and i<n-1 and j==0:
                    key = 'KS planting'
                _plane(m,wall,left,right,z0,mid,key,d)
                _plane(m,wall,left,right,mid,z1,tone,d)


def _icc(m,p,lo,hi,n):
    """Four long faces, sixteen original corner facets and a pinched crown."""
    from shapely.affinity import scale
    centre = p.centroid.coords[0]
    cx,cy = centre
    def radius(t):
        # Retain the measured plan at the foot. Wind notches continue all
        # the way up the tower. The slight flare is confined to its envelope.
        return 1.-.020*(1.-max(0.,1.-t/.115)**2)-.035*t**1.61
    knots = (0.,.028,.068,.115,.428,.813,.966,1.)
    def reach(t):
        # Matching corner profiles ensure a continuous surface between
        # the finely divided glazing and the coarser angular returns.
        for a,b in zip(knots,knots[1:]):
            if a<=t<=b:
                return radius(a)+(radius(b)-radius(a))*(t-a)/(b-a)
        return radius(1.)
    _cap(m,p,lo,'KS louvers',True)
    _cap(m,scale(p,reach(1.),reach(1.),origin=centre),hi,'KS platinum')
    n = n if 80<n<130 else 103
    def at(x,y,z):
        t = (z-lo)/(hi-lo)
        f = reach(max(0.,min(1.,t)))
        return cx+(x-cx)*f,cy+(y-cy)*f,z

    def shade(t):
        if t<.046:
            return 'KS slate'
        if t>.985:
            return 'KS cloud'
        if .831<t<.974:
            return 'KS blue'
        if .43<t<.49:
            return 'KS fjord'
        return 'KS fjord' if t>.324 else 'KS blue'

    for wall in _face_spans(p):
        L = wall.L
        # Notch returns are actual faces, not lines etched into a cube.
        if L<24.:
            k = ('KS deep' if L<5.95 else
                 'KS blue' if wall.facing<.3 else 'KS platinum')
            for l,r in zip(knots,knots[1:]):
                z0,z1 = lo+(hi-lo)*l,lo+(hi-lo)*r
                m.quad(at(*wall(0,z0)),at(*wall(L,z0)),at(*wall(L,z1)),
                       at(*wall(0,z1)),k if l<.966 else 'KS silver')
            continue
        # Copings, re-entrant spines and all glass ribbons share their edge
        # vertices. A single facing surface survives low-angle viewing.
        cuts = [(0.,0.),(.044,0.),(.063,.377),(.348,.377),(.36,.012),
                (.64,.012),(.652,.377),(.937,.377),(.956,0.),(1.,0.)]
        def section(t):
            z = lo+(hi-lo)*t
            return [at(*wall(x*L,z,d)) for x,d in cuts]
        levels = sorted(set(list(knots)+
                            [i/n for i in range(0,n,2)]))
        for a,b in zip(levels,levels[1:]):
            if b-a<1e-7:
                continue
            # Typical courses are grouped in pairs at this LOD. The top
            # and transfer bands have wider mullion shadows than the shaft.
            service = any(a<=z<b for z in (.102,.314,.531,.754,.818,.959))
            middle = a+(b-a)*(.453 if service else .119)
            for j,(l,r) in enumerate(((a,middle),(middle,b))):
                lower,upper = section(l),section(r)
                for k in range(len(cuts)-1):
                    key = shade((l+r)*.5)
                    if k in (0,8):
                        key = 'KS silver'
                    elif k in (1,3,5,7):
                        key = 'KS platinum' if j else 'KS deep'
                    elif j==0:
                        key = 'KS deep' if service else 'KS sill'
                    elif k==4 and l>.19 and l<.826:
                        key = 'KS cloud' if wall.facing>.46 else 'KS fjord'
                    if l>=.966 and k in (1,7):
                        key = 'KS horizon'
                    m.quad(lower[k],lower[k+1],upper[k+1],upper[k],key)


def _mplus(m,p,lo,hi):
    # South screen and its true, saw-toothed horizontal shading louvers.
    # The museum's screen is left blank; no copied media or animated texture.
    for wall in _face_spans(p):
        L = wall.L
        if L<35:
            _plane(m,wall,0.,L,lo,hi,'KS ceramic')
            continue
        a,b = lo+1.47,hi-1.54
        _plane(m,wall,0.,L,lo,a,'KS cove')
        _plane(m,wall,0.,L,b,hi,'KS ceramic')
        for u,v in _split(0,L,9):
            _plane(m,wall,u,u+.51,a,b,'KS ceramic')
            x0,x1 = u+.51,v
            for i,(z0,z1) in enumerate(_split(a,b,31 if wall.c>0 else 17)):
                d = min(.789,(v-u)*.094)
                z = z0+(z1-z0)*.676
                m.quad(wall(x0,z0),wall(x1,z0),wall(x1,z,d),wall(x0,z,d),
                       'KS cove' if wall.c>0 else 'KS smoke')
                m.quad(wall(x0,z,d),wall(x1,z,d),wall(x1,z1),wall(x0,z1),
                       'KS ceramic' if i%5 else 'KS sill')
                m.tri(wall(x0,z0),wall(x0,z,d),wall(x0,z1),'KS cove')
                m.tri(wall(x1,z1),wall(x1,z,d),wall(x1,z0),'KS cove')
    _cap(m,p,lo,'KS cove',True)
    _cap(m,p,hi,'KS ceramic')


def _deck(m,p,lo,hi,kind,n):
    """Ocean Terminal's projecting horizontal decks and the scalloped Artus."""
    artus = kind=='terrace'
    n = max(1,n if 2<=n<=19 and (hi-lo)/n>2.515 else round((hi-lo)/4.188))
    sofa = 'KS bronze' if artus else 'KS sill'
    fascia = 'KS ipe' if artus else 'KS chalk'
    _cap(m,p,lo,'KS deep',True)
    _cap(m,p,hi,'KS rooftop')
    _interiors(m,p,lo,hi,'KS louvers')
    for wall in _face_spans(p):
        L = wall.L
        if L<5.171 or wall.facing<-.16:
            _plane(m,wall,0,L,lo,hi,sofa if L<4 else 'KS smoke')
            continue
        count = max(1,min(29,round(L/(5.56 if artus else 10.42))))
        depth = min(1.83 if artus else 1.28,L*.059)
        def point(u,z,d):
            t = u/L
            rhythm = 1.
            if artus:
                rhythm = .75+.25*cos(t*pi*max(2.,round(L/12.43)))
            return wall(u,z,d*depth*rhythm)
        for j,(z0,z1) in enumerate(_split(lo,hi,n)):
            h = z1-z0
            # Inward glazing sits behind a projecting return. Every reveal
            # shares its two ends with the adjacent surface.
            row = [(z0,0.),(z0+h*.195,0.),(z0+h*.236,1.),
                   (z0+h*.921,1.),(z1,0.)]
            for i,(u,v) in enumerate(_split(0,L,count)):
                for q,((a,d),(b,e)) in enumerate(zip(row,row[1:])):
                    key = (fascia,'KS louvers',
                           'KS smoke' if artus else 'KS blue',sofa)[q]
                    if q==2 and not artus and (i//4)%3==1:
                        key = 'KS deep'
                    if q==0 and artus and j in (2,6,12):
                        key = 'KS buff'
                    m.quad(point(u,a,d),point(v,a,d),point(v,b,e),point(u,b,e),key)
            for x in (0.,L):
                # Complete the three-sided return to the measured corner.
                q0,q1,q2,q3 = [point(x,z,d) for z,d in row[1:]]
                corners = (q0,q1,q2,q3) if x==0. else (q3,q2,q1,q0)
                m.quad(*corners,sofa)


def _sculpted(m,p,lo,hi,one):
    """The Cultural Centre saddle and the curving upper sail at One Peking.

    Split the roof into narrow strips. Wall heads sample exactly the same
    height function at the same knots. Never put a sloping roof over a full
    height extrusion. There is deliberately no glazing on the main hall.
    """
    x0,y0,x1,y1 = p.bounds
    start,end = (y0,y1) if one else (x0,x1)
    reach = end-start
    cuts = 14 if one else 23
    zspan = hi-lo
    def value(q):
        if one:
            t = 1.-q
            return hi-zspan*(.136*t*t+.051*t**5)
        u = (q-.442)/(.442 if q<.442 else .558)
        return lo+zspan*(.411+(.525 if u<0. else .589)*abs(u)**1.817)
    pitch = [value(i/cuts) for i in range(cuts+1)]
    def head(x,y):
        f = min(float(cuts),max(0.,((y if one else x)-start)*cuts/reach))
        i = min(cuts-1,int(floor(f)))
        return pitch[i]+(pitch[i+1]-pitch[i])*(f-i)
    for u,v in _split(start,end,cuts):
        strip = box(x0-1.,u,x1+1.,v) if one else box(u,y0-1.,v,y1+1.)
        m.panel(p.intersection(strip),head,'KS blue' if one else 'KS salt')
    _cap(m,p,lo,'KS louvers',True)
    for wall in _face_spans(p):
        L = wall.L
        r0,r1 = (wall.y,wall.y+L*wall.s) if one else (wall.x,wall.x+L*wall.c)
        samples = [0.,L]
        if abs(r1-r0)>1.e-8:
            samples += [L*(start+reach*i/cuts-r0)/(r1-r0) for i in range(1,cuts)
                        if min(r0,r1)<start+reach*i/cuts<max(r0,r1)]
        samples.sort()
        for a,b in zip(samples,samples[1:]):
            if b-a<1.e-7:
                continue
            za,zb = head(*wall(a,0)[:2]),head(*wall(b,0)[:2])
            if one:
                crown = lo+zspan*.749
                bands = 14 if L>11.1 else 5
                for j,(u,v) in enumerate(_split(lo,crown,bands)):
                    br = u+(v-u)*.137
                    _plane(m,wall,a,b,u,br,'KS platinum')
                    _plane(m,wall,a,b,br,v,'KS blue' if L>6.1 else 'KS fjord')
                m.quad(wall(a,crown),wall(b,crown),wall(b,zb-1.227),
                       wall(a,za-1.227),'KS fjord' if abs(wall.s)>.37 else 'KS blue')
                m.quad(wall(a,za-1.227),wall(b,zb-1.227),
                       wall(b,zb),wall(a,za),'KS silver')
            else:
                # The ochre, windowless face is supported on a faceted,
                # shadowed arcade below the line of the main tiled volume.
                shoe = lo+zspan*.17
                centre = wall((a+b)*.5,shoe)
                m.tri(wall(a,lo),wall(b,lo),centre,'KS red tile')
                m.tri(wall(a,lo),centre,wall(a,shoe),'KS buff')
                m.tri(centre,wall(b,lo),wall(b,shoe),'KS tile')
                _plane(m,wall,a,b,shoe,shoe+.672,'KS red tile')
                m.quad(wall(a,shoe+.672),wall(b,shoe+.672),
                       wall(b,zb-1.521),wall(a,za-1.521),
                       'KS tile' if wall.facing>.111 else 'KS red tile')
                m.quad(wall(a,za-1.521),wall(b,zb-1.521),wall(b,zb),wall(a,za),
                       'KS linen')


def _tiered(m,p,lo,hi,group,floors):
    """Divide large blocks horizontally and leave a visible roof shoulder.
    A setback is cut into its own footprint and takes height from that same
    registered block. No additional floors are placed above roof level.
    """
    schedule = ()
    if group=='rosewood':
        schedule = ((.461,.877),(.806,1.462),(.941,1.618))
    elif group in ('cullinan','harbour','residences','arch','sorrento','park'):
        schedule = ((.948,1.11),)
    elif group in ('gateway','peking','jade') and hi-lo>69.:
        schedule = ((.948,1.572),)
    elif group=='heritage' and hi-lo>77.:
        schedule = ((.863,1.88),(.943,1.914))
    elif group=='hotel' and hi-lo>41.:
        schedule = ((.909,1.916),)
    _cap(m,p,lo,'KS louvers',True)
    stage = p
    low = lo
    for q,dist in schedule:
        nxt = stage.buffer(-dist,join_style=2)
        if nxt.is_empty or nxt.geom_type!='Polygon' or nxt.area<.351*p.area:
            break
        # GEOS returns clockwise buffered exteriors; restore the same
        # outward orientation used for the original government ring.
        nxt = next(parts(nxt))
        z = lo+q*(hi-lo)
        if z-low<3.38 or hi-z<3.37:
            break
        n = max(1,round(floors*(z-low)/(hi-lo))) if floors else 0
        _body(m,stage,low,z,group,n)
        _cap(m,stage.difference(nxt),z,'KS salt' if group=='rosewood' else 'KS rooftop')
        stage = nxt
        low = z
    n = max(1,round(floors*(hi-low)/(hi-lo))) if floors else 0
    if hi-low<9.6 and low>lo:
        # Depressed screen behind the parapet rather than yet another
        # entrance bay on the roof of a residential tower.
        _interiors(m,stage,low,hi,'KS louvers')
        for wall in _face_spans(stage):
            z = hi-min(.878,(hi-low)*.19)
            _plane(m,wall,0.,wall.L,low,z,'KS slate' if wall.L>7. else 'KS sill')
            _plane(m,wall,0.,wall.L,z,hi,'KS pearl')
    else:
        _body(m,stage,low,hi,group,n)
    _cap(m,stage,hi,'KS rooftop')


def _platform(m,p,lo,hi):
    """Long, low registered podium walls newly recovered by north_bank.
    Preserve every courtyard and avoid guessing an outline under any tower.
    """
    _cap(m,p,lo,'KS louvers',True)
    _cap(m,p,hi,'KS rooftop')
    _interiors(m,p,lo,hi,'KS sill')
    for wall in _face_spans(p):
        L = wall.L
        if L<10 or wall.facing<0.:
            _plane(m,wall,0.,L,lo,hi,'KS salt')
            continue
        for u,v in _split(0.,L,min(15,max(1,round(L/24.)))):
            post = min(1.9,(v-u)*.09)
            _plane(m,wall,u,u+post,lo,hi,'KS linen')
            for a,b in _split(lo,hi,max(1,min(5,round((hi-lo)/5.2)))):
                z = a+(b-a)*.71
                _plane(m,wall,u+post,v,a,z,'KS slate' if wall.facing>.5 else 'KS smoke')
                _plane(m,wall,u+post,v,z,b,'KS pearl')


def furnish_opposite(details,b,g,cx,cy,meta):
    """Return the replacement triangle count or 0 to delegate to stock.

    Installation in build_all after lookup() and atlas.match(), before
    stock() (keep the final survey and audit code in place):

        elif furnish_opposite(dest,b,g,cx,cy,meta):
            stats['Opposite shore'] += 1

    Passing the skyline Pack retains the coarser geographic draw bins.
    The same signature accepts a facades Pack for focused inspection.
    """
    if cy<781. or not isfinite(cx+cy) or g.is_empty:
        return 0
    lo,hi = b['b'],b['h']
    if not isfinite(lo+hi) or hi-lo<3.:
        return 0
    kind = INDEX.get(b['id'])
    if not kind:
        # Only existing, measured podium records in the MTR / Elements
        # footprint can use the low wall treatment. These are supplied by
        # the cloud register independently of the 137 pinned records.
        if (b.get('type')!='Po' or not (-60.<cx<613. and 1900.<cy<2450.)
                or not (lo<30. and hi<74.) or g.area<4260.):
            return 0
        kind = 'platform'
    floor_count = int(b.get('f') or 0)
    collection = list(parts(g))
    if not collection:
        return 0
    start = details.nf
    caption = (b.get('name') or 'Kowloon')+' · '+b['id']
    m = details.mesh(caption,GROUP,**dict(meta,opposite=kind))
    for p in collection:
        if kind=='platform':
            _platform(m,p,lo,hi)
        elif kind=='icc' and len(p.interiors)==0:
            _icc(m,p,lo,hi,floor_count)
        elif kind=='mplus' and len(p.interiors)==0:
            _mplus(m,p,lo,hi)
        elif kind in ('one','cultural') and len(p.interiors)==0:
            _sculpted(m,p,lo,hi,kind=='one')
        elif kind in ('cruise','terrace'):
            _deck(m,p,lo,hi,kind,floor_count)
        else:
            _tiered(m,p,lo,hi,kind,floor_count)
    m.done()
    count = details.nf-start
    if count:
        # Check the actual indexed bounds, not just the source metadata.
        info = details.json[-1]
        assert abs(info['min'][2]-lo)<.002 and abs(info['max'][2]-hi)<.002, (
            b['id'],lo,hi,info['min'][2],info['max'][2])
    return count
