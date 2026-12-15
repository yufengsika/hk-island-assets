"""Central public links. Source XY is the project OSM extract (ODbL).
Only public circulation is modelled. Bank offices and tenant units are
untouched. Clipping is confined to short public cross-sections; stock
LandsD tower footprints, roof heights and the market court remain intact.

Evidence (Hong Kong):
 • URA, Central Market 2/F all-weather route to Hang Seng and the Mid-Levels
   https://www.ura.org.hk/tc/news-centre/managing-director-s-blog/mdblog_20200920
   https://theme.gov.hk/en/theme/wifi/images/coverage/DEVB-1-CentralMarket-2F.pdf
   https://www.aab.gov.hk/filemanager/aab/common/historicbuilding/en/599_Appraisal_En.pdf
 • Buildings Department public pedestrian passages, Entertainment Building,
   30 Queen's Road Central. G/F, 1/F, 2/F. 522 sq m approx.
   https://www.bd.gov.hk/en/resources/codes-and-references/public-open-space/HK/dedicated_areas_HK_CW.html
   https://www.bd.gov.hk/doc/tc/resources/codes-and-references/public-open-space/HK/HKW02-map.pdf
 • Entrance and stairs at Standard Chartered Bank Building
   https://e-cgo.org.hk/upload/page/21/photo/500d6451500ab.pdf#page=76
   https://www.mtr.com.hk/archive/en/services/maps/hok.pdf
 • Hang Seng headquarters public plaza and escalators
   https://www.hkis-bsa.com/bsa2025/booklet_ceremony.pdf#page=31

Storey names, not survey floor altitudes, are available for the interiors.
Z is fitted to terrain, successive OSM landings and bridge clearances.
Widths, ceiling treatments, stair nosings and missing short ties inferred.
"""
from math import atan2, ceil, hypot
from functools import lru_cache
from collections import defaultdict
import numpy as np
import shapely as S
from shapely.geometry import Point, LineString, Polygon

M='中環街市'
H='恒生總行'
E='娛樂行'
C='渣打銀行大廈'
I='無限極廣場'
SITES={M:('3409416156',),H:('3413416187','3413016183'),E:('3416415847',),
       C:('3442015710','3442815720'),I:('3388416410',)}
CUT={i for ids in SITES.values() for i in ids}
MARKET={148461464,905357249,948434588,948434587,988672085,988672086,
        988672088,988672476,364466005,1001937317}
BANK={1001937318,1001937320,364466384,1097239651,1097239649,
      1097239634,1097239642,1097239644,1097239641,1097239652}
SHOPS={995099139,995099140,995099141,*range(1284550047,1284550066)}
CROSSING={728778445,728778446,*range(1188411125,1188411137),
          1188411140,1188411141,1188411142,1188411146,1188411147,1188411148,1188411149,
          1184664283,1184664284,1184664285,1522680690,1522680691,85320817}
WEST={1574134433,764388859,764388860,244911180,244911181,1319093998,244911182}
OWNED=MARKET|BANK|SHOPS|CROSSING|WEST
GROUP='36 中環 / Public galleries'


def _d(a,b):
    return hypot(b[0]-a[0],b[1]-a[1])


def _mix(a,b,t):
    return tuple(x+t*(y-x) for x,y in zip(a,b))


def _p(p,z):
    return tuple(p[:2])+(round(float(z),4),)


def _line(path):
    return LineString([v[:2] for v in path])


def _station(pts,a,b):
    curve=_line(pts)
    return [_p(q,a+(b-a)*curve.project(Point(*q[:2]))/curve.length) for q in pts]


def _turns(pts,lower,upper):
    """Eight flights around an open well in the footprint recorded by OSM.
    The narrow cross-segments are level landings, not descending steps.
    The surveyed centre-lines on successive turns are just 1.34..1.42m
    apart. Reusing a 2.41m generic stair at this site intersects both flights.
    """
    assert len(pts)==16
    path=[]
    z=upper
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        if not path:path.append(_p(a,z))
        if not i%2:
            before=.624 if i else .811
            after=.624 if i<14 else .526
            d=_d(a,b)
            path.append(_p(_mix(a,b,before/d),z))
            z=upper+(lower-upper)*(1+i//2)/8.
            path.append(_p(_mix(a,b,1.-after/d),z))
        path.append(_p(b,z))
    return path


@lru_cache(1)
def _plan():
    from meshkit import read
    from landscape import grd
    rows={r['id']:[tuple(p) for p in r['p']] for r in read('routes')}
    anchors={}
    paths=[]
    entries=[]
    def ground(p):
        return round(float(grd([p[:2]])[0])+.048,4)
    def add(site,k,path,w,level,kind='walk',entry=()):
        paths.append((site,k,path,w,level,kind))
        for j in entry:entries.append(path[j])
        return path
    def floor(site,k,z,w,level='1F'):
        return add(site,k,[_p(v,z) for v in rows[k]],w,level)
    def surface(site,k,w=2.45,entry=()):
        return add(site,k,[_p(v,ground(v)) for v in rows[k]],w,'G','street',entry)
    def stair(site,k,a,b,w,level='樓梯',entry=()):
        return add(site,k,_station(rows[k],a,b),w,level,'steps',entry)
    # Match both ends of the single public route. At Queen Victoria Street
    # four double flights span G to 2/F; each return needs clear headroom.
    low=ground(rows[948434588][-1])
    market=round(low+8*1.226,4)
    for k,w in ((148461464,3.292),(905357249,4.395),(988672085,3.229),
                (988672088,3.244),(988672086,3.221),(988672476,1.86)):
        floor(M,k,market,w,'2F')
    add(M,948434588,_turns(rows[948434588],low,market),1.246,'G–2F','well',(-1,))
    surface(M,948434587,1.72,(-1,))
    surface(M,364466005,3.352,(0,-1))
    # The two internal crossings end on the longer upper aisles. The route
    # export rounded out the original joint vertices. Recover the true
    # normal projection without shifting either longitudinal wall line.
    for k,j,target in ((988672085,0,905357249),(988672086,0,148461464),(988672476,0,148461464)):
        a=rows[k][j]
        b=_line(rows[target])
        foot=tuple(b.interpolate(b.project(Point(a))).coords[0])
        if .024<_d(a,foot)<2.82:
            add(M,k,[_p(a,market),_p(foot,market)],1.869,'2F')
    # The west elevation is held by the market, the two east branches
    # return to the 1/F bank crossover. Downstream ramps lead back to IFC.
    hall=12.589
    floor(M,1001937317,market,3.793,'2F')
    anchors[rows[905357249][0]]=market
    for q in rows[1001937319]:
        x=_line(rows[1001937319])
        d=x.project(Point(*q))
        m=x.project(Point(*rows[1001937317][-1]))
        anchors[q]=round(hall+(market-hall)*min(1.,d/m,(x.length-d)/(x.length-m)),4)
    for k in (1001937318,1001937320):
        floor(H,k,hall,3.998)
        for q in rows[k]:anchors[q]=hall
    for k,j in ((148461465,-2),(148461567,1)):
        anchors[rows[k][j]]=hall
    floor(H,364466384,hall,2.811)
    # The only fully traced grade-to-hall stair is 1097239651. Do not
    # invent access to the disconnected upper returns of the neighbouring pair.
    A=rows[1097239651]
    z0=ground(A[0])
    p=[_p(A[0],z0)]
    for j,(a,b) in enumerate(zip(A,A[1:])):
        if not j%2:
            low=z0+(hall-z0)*(j//2)/3.
            high=z0+(hall-z0)*(j//2+1)/3.
            p.append(_p(_mix(a,b,.068),low))
            p.append(_p(_mix(a,b,.932),high))
        p.append(_p(b,z0+(hall-z0)*((j//2+1)/3.)))
    add(H,1097239651,p,.987,'G–1F','well',(0,))
    for k in (1097239649,1097239634,1097239642,1097239644,1097239641,1097239652):
        surface(H,k,1.967,(0,) if k==1097239649 else (-1,) if k in (1097239641,1097239652) else ())
    # Two street datums on the sloping Queen's Road and D'Aguilar frontages.
    # The rear stair crosses above the street stair. The round 2/F gallery
    # uses both curved halves around the opening, not a filled disk.
    one=13.412
    two=17.911
    for k in (995099139,995099140,1284550047,1284550050):
        surface(E,k,1.971,(-1,) if k in (995099139,995099140) else ())
    for k,w in ((1284550051,2.029),(1284550061,1.417)):
        floor(E,k,one,w)
    for k,w in ((1284550053,1.608),(1284550054,1.608),(1284550055,1.536),
                (1284550059,1.303),(1284550065,1.223),(995099141,2.872)):
        floor(E,k,two,w,'2F')
    anchors[rows[995099141][0]]=two
    stair(E,1284550048,ground(rows[1284550048][0]),one,.966,entry=(0,))
    stair(E,1284550049,one,ground(rows[1284550049][-1]),.966,entry=(-1,))
    stair(E,1284550052,one,ground(rows[1284550052][-1]),1.733,entry=(-1,))
    stair(E,1284550056,two,15.128,1.307)
    floor(E,1284550057,15.128,1.288)
    y=rows[1284550058]
    add(E,1284550058,[_p(y[0],15.128),_p(y[1],16.646),_p(y[2],16.646)],1.236,'樓梯','steps')
    stair(E,1284550060,two,16.646,1.228)
    stair(E,1284550062,one,one+.159,1.146)
    floor(E,1284550063,one+.159,1.126)
    # The last bend of the oval stair is the upper landing touching the
    # outer edge of the gallery. Stopping the risers at the fourth-last
    # node keeps the entire circular through-walk clear of the stair void.
    curve=rows[1284550064]
    arc=_station(curve[:-3],one+.159,two)+[_p(q,two) for q in curve[-3:]]
    add(E,1284550064,arc,1.037,'1F–2F','steps')
    # Standard Chartered. Four discrete parallel runs in the through-lobby
    # with an explicit half-landing, never a fifth storey. The passage climbs
    # to Queen's Road while the cross passage stays at one constant datum.
    n,z,m,s=10.311,6.919,11.574,12.134
    for k in (1188411125,1188411126,1188411128,1188411129):floor(C,k,n,1.382 if k==1188411128 else 1.527)
    anchors[rows[1188411125][0]]=n
    floor(C,1188411131,z,1.34,'M')
    stair(C,1188411130,n,z,1.296)
    stair(C,1188411132,z,n,1.296)
    stair(C,1188411133,z,ground(rows[1188411133][-1]),1.294,entry=(-1,))
    stair(C,1188411136,ground(rows[1188411136][0]),z,1.294,entry=(0,))
    for k in (1188411134,1188411135,1188411140,1188411141,1188411142):
        surface(C,k,1.924,(0,) if k==1188411140 else ())
    stair(C,1188411127,n,10.756,1.612)
    a,b,c=rows[728778445]
    add(C,728778445,[_p(a,10.756),_p(b,m),_p(c,13.327)],2.844,'1F','ramp')
    anchors[c]=13.327
    floor(C,728778446,m,2.16)
    stair(C,1188411149,11.873,m,1.932)
    floor(C,1188411148,11.873,2.142)
    stair(C,1188411147,s,11.873,1.924)
    floor(C,1188411146,s,2.136)
    floor(C,85320817,s,2.113)
    anchors[rows[85320817][-1]]=s
    floor(C,1522680690,s,1.096)
    floor(C,1522680691,s,1.096)
    # The simplified 85320817 lost one short T connection. This tie is
    # the measured offset normal to the through corridor.
    xyz=rows[1522680690][-1]
    f=_line(rows[85320817])
    tie=f.interpolate(f.project(Point(xyz))).coords[0]
    if _d(xyz,tie)>.025:
        add(C,1522680690,[_p(xyz,s),_p(tie,s)],1.076,'1F')
    stair(C,1184664283,s,ground(rows[1184664283][-1]),1.124,entry=(-1,))
    stair(C,1184664285,ground(rows[1184664285][0]),s,1.124,entry=(0,))
    surface(C,1184664284,1.842,(1,2))
    # Four measured building_passage nodes are real connections. Preserve
    # the whole upper plate through this previously truncated lobby.
    west=9.88
    for k,w in ((1574134433,2.527),(764388860,1.691),(244911180,2.847),(1319093998,2.45)):
        floor(I,k,west,w)
    anchors[rows[1574134433][0]]=west
    stair(I,244911181,ground(rows[244911181][0]),west,1.748,entry=(0,))
    surface(I,244911182,1.962,(-1,))
    u=rows[764388859]
    first=ground(u[0])
    mid=first+.658*(west-first)
    add(I,764388859,[_p(u[0],first),_p(_mix(u[0],u[1],.891),mid),
        _p(u[1],mid),_p(u[2],mid),_p(_mix(u[2],u[3],.201),mid),
        _p(u[3],west)],1.668,'G–1F','steps',(0,))
    return anchors,paths,entries

def _parts(path,w,kind):
    for a,b in zip(path,path[1:]):
        if _d(a,b)<.01:continue
        yield a,b,w,kind


def _source(pack,name,attrs):
    if pack not in ('central','facades','skyline') or attrs.get('rig'):
        return None
    for s in (str(attrs.get('csuid',''))[:10],name.split(' · ')[-1][:10]):
        if s in CUT:return s
    return None


@lru_cache(1)
def _sections():
    """Make narrow, oriented openings through the surveyed skins.
    The cut volume stops at the wall soffit. Selected upper stairs use
    the same well, so no broad new atrium is cut into a tower core.
    """
    from meshkit import ml
    from public_portals import Run
    cuts=defaultdict(list)
    def span(site,a,b,w,h,lead=.21,tail=.21):
        r=Run((*ml(*a[:2]),a[2]),(*ml(*b[:2]),b[2]))
        lo=(-lead,-w/2,-.177)
        hi=(r.d+tail,w/2,h)
        corners=np.asarray([r(s,t,z) for s in (lo[0],hi[0]) for t in (lo[1],hi[1]) for z in (lo[2],hi[2])])
        for key in SITES[site]:
            cuts[key].append((r,lo,hi,corners.min(0),corners.max(0)))
    for site,k,path,w,level,kind in _plan()[1]:
        # One full-height well per switchback. The two footbridges
        # crossing outside the old market facade keep the original roof.
        if kind=='well':
            pts=[p[:2] for p in path]
            p=LineString(pts).buffer(w*.52,cap_style=3,join_style=2).minimum_rotated_rectangle
            u,v,x,y,_=p.exterior.coords
            a=_mix(u,v,.5)
            b=_mix(x,y,.5)
            low=min(z[2] for z in path)
            span(site,_p(a,low),_p(b,low),_d(u,v)+.062,
                 max(z[2] for z in path)-low+2.685,.03,.03)
            continue
        for j,(a,b,_,_) in enumerate(_parts(path,w,kind)):
            height=3.135 if level in ('2F','1F') and kind=='walk' else 2.733
            if site==H and level=='G':height=2.696
            # The original transfer bay at the foot of the parallel
            # exterior steps is retained above the public stair.
            if k in (1184664283,1184664285):height=2.632
            over=min(w*.39,.78)
            span(site,a,b,w+.163,height,over if j else .31,over if j+2<len(path) else .31)
    from meshkit import read
    approach={r['id']:r['p'] for r in read('routes') if r['id'] in (1001937319,148461771,209792876)}
    controls=_plan()[0]
    market=[_p(q,controls[tuple(q)]) for q in approach[1001937319]]
    for site in (H,M):
        for a,b in zip(market,market[1:]):
            span(site,a,b,3.916,2.739,.21,.21)
    # The two measured roof returns are outside the lower footprint.
    # Carry the packed opening across those returns without moving a wall.
    a,b=approach[148461771][:2]
    span(C,_p(a,13.327),_p(b,17.791),3.988,2.743,.22,.22)
    a,b=approach[209792876][-2:]
    span(I,_p(_mix(a,b,.883),9.88),_p(b,9.88),3.924,2.942,.21,.45)
    return cuts


def trim_market(pack,name,attrs,v,f,idx):
    """Clip a small active subset of each object. The attribute and tag
    dictionaries and all unaffected topology are preserved by the caller."""
    key=_source(pack,name,attrs)
    if key is None:return v,f,idx
    # Existing production face splitter works for the sheared local section
    # too. Import here to keep meshkit's import order independent of GIS.
    from buildings import excise
    v=np.asarray(v,dtype=np.float64)
    f=np.asarray(f,dtype=np.int64).reshape((-1,3))
    idx=np.asarray(idx).reshape(-1)
    if not len(f):return v,f,idx
    a0,a1=v.min(0),v.max(0)
    changed=False
    for r,lo,hi,b0,b1 in _sections().get(key,()):
        if not len(f):break
        if np.any(b0>a1) or np.any(b1<a0):continue
        use=np.ones(len(f),dtype=bool)
        for axis in range(3):
            axisvals=v[:,axis]
            use&=~((axisvals>b1[axis])[f].all(1)|(axisvals<b0[axis])[f].all(1))
        if not use.any():continue
        ids,remap=np.unique(f[use].ravel(),return_inverse=True)
        points=r.local(v[ids])
        faces=remap.reshape((-1,3))
        pv,pf,pi0=excise(points,faces,idx[use],lo,hi)
        changed=True
        if len(pf):
            ff=pf+len(v)
            v=np.vstack((v,r.world(pv)))
            f=np.vstack((f[~use],ff))
            idx=np.r_[idx[~use],pi0]
        else:
            f,idx=f[~use],idx[~use]
    if changed and len(f):
        use,back=np.unique(f.ravel(),return_inverse=True)
        v,f=v[use],back.reshape((-1,3))
    return v,f,idx



def _materials():
    from meshkit import table
    table([
        ('ML chalk','dad5c6',.55,.048,0,1,'stone',.11),
        ('ML terrazzo','b5ab9e',.51,.057,0,1,'tiles',.16),
        ('ML verde','376457',.37,.36),
        ('ML oxide','954734',.45,.25),
        ('ML oak','946646',.445,.14),
        ('ML graphite','45515a',.353,.426),
        ('ML nickel','b1b6b6',.289,.671),
        ('ML rail','5f5146',.371,.517),
        ('ML lintel','776e65',.523,.138),
        ('ML sky','87a199',.21,.144,0,.349,'glass',.291),
        ('ML light','ffe4b2',.372,.111,1.2),
        ('ML mat','8d9493',.635,.221),
    ])


def _clean(g):
    if g.is_empty:return g
    if not g.is_valid:g=g.buffer(0)
    return g.simplify(.016,preserve_topology=True)


def _level_mesh(m,book,site,level,z,records,near,outline):
    """Share one continuous plate at each level, including rounded corners.
    Cut its actual staircase mouths before placing any rail or cove light.
    """
    runs=[_line(path).buffer(w*.5,cap_style=2,join_style=2,mitre_limit=1.47) for k,path,w in records]
    footprint=_clean(S.union_all(runs))
    gaps=[]
    openings=[]
    for a,b,w in near:
        ab=_line([a,b])
        x,y=sorted((a[2],b[2]))
        d=z-x
        if z>=x-.13 and z<=y+.13:
            gaps.append(ab.buffer(.52*w+.138,quad_segs=2))
        if d<.165 or z-y>2.417:continue
        t=max(.001,y-x)
        p,q=(a,b) if a[2]<=b[2] else (b,a)
        lo=max(0.,(d-2.539)/t)
        hi=min(1.,(d-.104)/t)
        if hi<=lo:continue
        openings.append(_line([_mix(p,q,lo),_mix(p,q,hi)]).buffer(w*.501,cap_style=2))
    if openings:
        footprint=_clean(footprint.difference(S.union_all(openings)))
    if footprint.is_empty:return
    book.flat(footprint,z,site,level,'Gallery')
    m.extrude(footprint,z-.171,z,'ML lintel','ML terrazzo')
    strip=footprint.boundary
    # Omit the wall at every route end, including a junction which
    # continues on a different site or under a different mesh owner.
    for k,path,w in records:
        for x in (path[0],path[-1]):
            gaps.append(Point(*x[:2]).buffer(w*.537+.126,quad_segs=4))
    if gaps:strip=strip.difference(S.union_all(gaps))
    tone={M:'ML oxide',H:'ML verde',C:'ML graphite',E:'ML oak',I:'ML rail'}[site]
    if level!='M':
        # Cut the return flight out of the transverse overhead layer too.
        ceiling=footprint
        cutters=[]
        for a,b,w in near:
            lo,hi=sorted((a[2],b[2]))
            if lo<z+3.319 and hi>z+.47:
                cutters.append(_line([a,b]).buffer(.5*w+.157,cap_style=3))
        if cutters:ceiling=_clean(ceiling.difference(S.union_all(cutters)))
        if not ceiling.is_empty:
            m.extrude(ceiling,z+2.964,z+3.063,'ML chalk')
    for piece in S.get_parts(strip):
        if piece.geom_type!='LineString':continue
        points=list(piece.coords)
        for a,b in zip(points,points[1:]):
            length=_d(a,b)
            if length<.205:continue
            midpoint=Point(*_mix(a,b,.5))
            if level=='M' or not outline.contains(midpoint):
                for h,d,t in ((.138,.224,'ML chalk'),(.712,.896,'ML sky'),(1.145,.074,tone)):
                    m.bar(_p(a,z+h),_p(b,z+h),.095,d,t)
                continue
            # Keep the central void visible through the original open
            # court. Four transparent bands use the same real glazing tag.
            court=(site==M and not outline.buffer(-2.8).contains(midpoint))
            if level=='2F' and court:
                m.bar(_p(a,z+.466),_p(b,z+.466),.111,.92,'ML chalk')
                m.bar(_p(a,z+1.854),_p(b,z+1.854),.044,1.826,'ML sky')
            else:
                m.bar(_p(a,z+1.469),_p(b,z+1.469),.085,2.985,'ML chalk')
            m.bar(_p(a,z+.102),_p(b,z+.102),.112,.199,tone)
            if length<1.07:continue
            m.bar(_p(a,z+2.844),_p(b,z+2.844),.166,.272,tone)
            m.bar(_p(a,z+2.712),_p(b,z+2.712),.179,.021,'ML light')
            if length>3.02:
                m.bar(_p(a,z+.927),_p(b,z+.927),.151,.075,'ML nickel')
            for j in range(1,max(1,round(length/4.862))):
                v=_mix(a,b,j/max(1,round(length/4.862)))
                m.bar(_p(v,z+.126),_p(v,z+2.698),.13,.176,'ML lintel')


def _frames(path):
    # Offset on a bisector, not on a per-segment normal, so that every
    # nosing has the same endpoints as its neighbour at a curved flight.
    xy=np.asarray(path,dtype=float)[:,:2]
    d=xy[1:]-xy[:-1]
    distance=np.linalg.norm(d,axis=1)
    a=d/distance[:,None]
    l=np.vstack((a[0],a))
    r=np.vstack((a,a[-1]))
    n=l+r
    n/=np.maximum(.0001,np.linalg.norm(n,axis=1)[:,None])
    n=n[:,::-1]*[-1,1]/np.maximum(.682,np.sum(n*l,axis=1)[:,None])
    return xy,n,np.r_[0.,np.cumsum(distance)]


def _fold(m,path,w,steps,finish,rail=True,clear=.731):
    """Compact welded flight surface. Continuous web under discrete treads.
    Inside and outside edge points differ on the curved Entertainment stair.
    """
    d,n,s=_frames(path)
    length=float(s[-1])
    def station(x,side,h):
        j=min(len(s)-2,max(0,int(np.searchsorted(s,x,side='right'))-1))
        t=min(1.,max(0.,(x-s[j])/(s[j+1]-s[j])))
        pos=d[j]+(d[j+1]-d[j])*t+side*(n[j]+t*(n[j+1]-n[j]))
        z=(1.-t)*path[j][2]+t*path[j+1][2]+h
        return (float(pos[0]),float(pos[1]),float(z))
    # Draw upward to keep the risers facing the lower landing.
    if path[-1][2]<path[0][2] and steps:
        return _fold(m,list(reversed(path)),w,steps,finish,rail,clear)
    rise=path[-1][2]-path[0][2]
    treads=max(1,ceil(rise/.168)) if steps else 0
    hw=w*.5
    if steps:
        for j in range(treads+1):
            x=length*max(j-.5,0)/treads
            y=length*min(j+.5,treads)/treads
            z=path[0][2]+rise*j/treads
            p,q,u,v=(_p(station(x,-hw,0),z),_p(station(y,-hw,0),z),
                     _p(station(y,hw,0),z),_p(station(x,hw,0),z))
            m.quad(p,q,u,v,'ML mat')
            if j:
                m.quad(_p(v,z-rise/treads),_p(p,z-rise/treads),p,v,'ML lintel')
                if j in (1,treads) or j%3==0:
                    nose=x+min(.031,(y-x)*.232)
                    m.quad(_p(p,z+.002),_p(station(nose,-hw,0),z+.002),
                           _p(station(nose,hw,0),z+.002),_p(v,z+.002),'ML nickel')
    for j,(a,b) in enumerate(zip(s,s[1:])):
        if not steps:
            m.quad(station(a,-hw,0),station(b,-hw,0),
                   station(b,hw,0),station(a,hw,0),'ML terrazzo')
        m.quad(station(a,hw,-.164),station(b,hw,-.164),
               station(b,-hw,-.164),station(a,-hw,-.164),'ML chalk')
        for side in (-1,1):
            y=side*hw
            c,e=(b,a) if side>0 else (a,b)
            m.quad(station(c,y,-.164),station(e,y,-.164),
                   station(e,y,.071 if steps else 0.),station(c,y,.071 if steps else 0.),'ML lintel')
            if not rail:continue
            # End the balustrade inside the flight, before a transverse
            # floor route, rather than placing glass across that route.
            u=max(a,clear)
            v=min(b,length-clear)
            if v-u<.051:continue
            m.bar(station(u,side*(hw-.042),.586),station(v,side*(hw-.042),.586),.032,.959,'ML sky')
            m.bar(station(u,side*(hw-.043),1.052),station(v,side*(hw-.043),1.052),.062,.057,finish)
            npost=max(1,round((v-u)/1.571))
            for t in range(npost+1 if v>=length-clear-.001 else npost):
                x=u+(v-u)*t/npost
                m.bar(station(x,side*(hw-.04),.042),station(x,side*(hw-.04),1.029),.046,.047,'ML nickel')


def _profile(book,m,site,k,path,w,level,kind):
    tone={M:'ML oak',H:'ML verde',E:'ML rail',I:'ML nickel',C:'ML graphite'}[site]
    for a,b in zip(path,path[1:]):
        book.grade(a,b,max(.682,w-.19),site,level,'Galleria')
    if k==1284550064:
        _fold(m,path[:-3],w,True,tone,True,.521)
        _fold(m,path[-4:],w,False,tone,False)
        return
    for a,b in zip(path,path[1:]):
        step=kind in ('steps','well') and abs(b[2]-a[2])>.087
        length=_d(a,b)
        _fold(m,[a,b],w,step,tone,step or (length>3.2 and kind=='ramp'),
              1.474 if kind=='ramp' else (.091 if kind=='well' else .784))
    # Landings receive solid outside corner returns, not a thick
    # horizontal cap across the descending tread centreline.
    for a,b,c in zip(path,path[1:],path[2:]):
        if abs(b[2]-c[2])+abs(b[2]-a[2])>.025:continue
        g=Point(*b[:2]).buffer(w*.492,quad_segs=2)
        surplus=g.difference(S.union_all([_line([x,y]).buffer(.5*w,cap_style=2)
                                          for x,y in ((a,b),(b,c))]))
        if not surplus.is_empty and surplus.area>.008:
            m.extrude(surplus,b[2]-.148,b[2]-.002,'ML lintel','ML terrazzo')
            book.flat(g.buffer(-.128),b[2],site,level,'Return')


def anchors_for_public():
    return dict(_plan()[0])


def fit_market(book):
    from meshkit import read
    _materials()
    anchors,paths,entries=_plan()
    outlines={b['id'][:10]:S.union_all([Polygon(p[0],p[1:]).buffer(0) for p in b['p']])
              for b in read('build') if b['id'][:10] in CUT}
    before=book.w.nf
    for site,keys in SITES.items():
        outline=S.union_all([outlines[i] for i in keys if i in outlines])
        subset=[p for p in paths if p[0]==site]
        flats=defaultdict(list)
        near=[]
        m=book.w.mesh(site+' · 公共梯廊',GROUP,component='public circulation',places=list(keys))
        for _,k,path,w,level,kind in subset:
            book.way=k
            book.path(path)
            book.routes[k]=dict(type='public '+kind,label=site,level=level,width=w,
                mouths=[list(path[0]),list(path[-1])])
            if kind=='walk':
                flats[level,path[0][2]].append((k,path,w))
            else:
                near.extend((a,b,w) for a,b in zip(path,path[1:]))
                _profile(book,m,site,k,path,w,level,kind)
        for (level,z),record in flats.items():
            _level_mesh(m,book,site,level,z,record,near,outline)
        m.done()
        book.log['publicInteriors'].append(dict(site=site,buildings=list(keys),
            ways=sorted(k for _,k,*r in subset),levels=[[level,z] for level,z in flats],
            survey='Original building envelopes and OSM centre lines; floor heights and fitting-out inferred'))
    for q in entries:book.entry(q)
    print('COVERED PUBLIC LINKS',len(paths),'alignments',len(entries),'street ties',
          book.w.nf-before,'triangles',flush=True)
