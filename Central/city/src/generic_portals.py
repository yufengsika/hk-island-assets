"""Central elevated arcades, registered to the public bridge network.

Source of geometry: Lands Department CSDI 3D map GLTF0, 11-SW-8D/9C/14A,
© Government of the Hong Kong SAR and relevant organisations. Archive
49595085066, each CSUID processed individually. Wall hits checked against
the scene's triangle report 49615571463. Planar walkways are in the
OSM / Geofabrik extract, © OpenStreetMap contributors, ODbL 1.0.

https://portal.csdi.gov.hk/csdi-webpage/dataset/landsd_rcd_1742809441342_98380
https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=1407
https://www.hkex.com.hk/-/media/hkex-market/services/circulars-and-notices/participant-and-members-circulars/sehk/2017/ct07817c
https://www.mtr.com.hk/ch/customer/images/promotion/green-walk-map-and-route.pdf
https://commons.wikimedia.org/wiki/Category:Footbridges_in_Chater_Road
https://commons.wikimedia.org/wiki/Category:Alexandra_House
https://commons.wikimedia.org/wiki/Category:Chater_House
https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=754

XY junctions are from the extract. Finish levels, cavity depths, ceiling
profiles, displays and light fixtures are inferred. A station-side
connection here is not a claim to model the paid railway concourse.
Grade controls are in mPD, coordinates in the unrotated project frame.
"""
from math import cos,sin,ceil,atan2,hypot,pi
from functools import lru_cache
import numpy as np
from meshkit import table,read,ml

# The walkable decks and stair treads are supplied once by footbridges.
# The three covered landings of Chater's return stair do not have a level
# tag. They are bounded by successive mapped flights, not ground canopies.
LANDINGS=frozenset((1183878099,1183878102,1183878103))
CH='3436515923'
AL='3438015847'
PR='3442015820'
YO='3430315807'
WW='3430115966'
BE='3436415795'
CW='3423115818'
CM='3419815805'
GP='3446816065'
GT='3435115710'
MO='3445915874'
C1=10.69
A1=10.856
A2=14.796
P1=10.955
P2=15.012
Y2=14.91
# Grouped by occupied podium and individual horizontal section. Each group
# shares a ceiling, rather than a row of exposed overpass roofs and rails.
ARCADES=(
    (CH,'Chater · Pedder gallery',C1,(728778436,728778435,1442100538,1183878106,1183878103,1183878104)),
    (AL,'Alexandra · north arcade',A1,(1255706469,1255706456)),
    (AL,'Alexandra · east arcade',A1,(1255706454,1442100540)),
    (AL,'Alexandra · upper landing',A2,(995099143,1442100541)),
    (PR,'Princes · upper arcade',P2,(1191450593,728778442,1442100542,1442100545)),
    (YO,'Landmark · York east',Y2,(1270638651,1270638678,1270638679,1270638680,1270638681)),
)
GLAZED=(42293818,42293819,42293796,42293798)
INDOOR=frozenset([i for _,_,_,ids in ARCADES for i in ids]+list(GLAZED))
# Each mapped lobby is assigned a finish level independently of adjoining
# streets. A common 2D node with a ground retail way does not make the last
# six metres of the upper gallery an eight-metre drop.
def anchors_for_public(rows):
    pins={}
    def setway(i,z):
        if i not in rows:return
        line=rows[i]['p']
        if isinstance(z,(int,float)):
            for p in line:pins[tuple(p)]=z
        else:
            assert len(line)==len(z),(i,'OSM node change',len(line))
            for p,h in zip(line,z):pins[tuple(p)]=h
    for _,_,z,ids in ARCADES:
        for i in ids:setway(i,z)
    # The T-junction pass inserts these intermediate escalator nodes in
    # the two original ways. Hold both ends to the actual landing level.
    for k,t,b in ((1255706462,A2,A1),(1255706463,A1,A2),
                  (1270638675,10.955,Y2)):
        if k in rows:
            pins[tuple(rows[k]['p'][0])]=t
            pins[tuple(rows[k]['p'][-1])]=b
    setway(1183878099,6.703)
    setway(1183878102,8.696)
    setway(107302748,(9.88,10.256))
    setway(42293818,(C1,A1))
    setway(42293821,(C1,C1,10.631,10.631))
    setway(295407411,10.084)
    setway(42293819,(A1+.099,P1))
    setway(728778440,(A2,A2,A1+.189))
    setway(728778441,A1+.189)
    setway(1442100539,A2)
    setway(42293796,(Y2,A2))
    setway(42293798,(Y2,A2))
    setway(1270638673,10.955)
    setway(1270638677,(15.341,15.126,Y2,Y2,Y2))
    setway(1270638685,(14.983,15.126))
    setway(1270638648,(Y2,14.57))
    setway(1270638645,14.57)
    setway(1270638684,(Y2,12.361,12.633,14.983))
    return pins

# Along-path framing. The imported Run takes street-axis XYZ and does the
# inverse mapping to project metres. No surveyed vertex is rounded for cuts.
def _run(a,b):
    from public_portals import Run
    return Run((*ml(*a[:2]),a[2]),(*ml(*b[:2]),b[2]))

def _pairs(p):
    return zip(p,p[1:])

@lru_cache(1)
def _lines():
    rows={w['id']:w for w in read('routes')}
    pins=anchors_for_public(rows)
    def way(i,default=None):
        q=rows[i]['p']
        return tuple((*p,pins.get(tuple(p),
                      default[j] if isinstance(default,tuple) else default))
                     for j,p in enumerate(q))
    paths={i:way(i) for i in INDOOR|LANDINGS}
    for i in (107302748,1183878105,42293821,295407411,1255706453,1255706457,
              1255706470,1255706471,728778440,728778441,1442100539,
              1270638677,1270638673,1270638674,1270638675,1270638684,
              1270638651,1270638645,1270638648,1270638685,
              1255706461,1255706462,1255706463,728778443):
        paths[i]=way(i)
    # Map intermediate stairway connections that terminate on a straight
    # segment in the extract. The graph builder inserts the very same nodes.
    for i,z in ((1255706461,A1),(1255706462,A1),(1255706463,A1),
                (1270638674,Y2),(1270638675,Y2),(728778443,10.887)):
        paths[i]=way(i,z)
    for i,z in (
        (1183878098,4.6656),(1183878100,6.703),(1183878101,8.696),
        (1183878107,5.013),(1183878108,5.013),(1183878109,5.013),
        (295407446,(10.9568,10.7721,10.8870)),
        (244910935,9.88),(244910937,(9.88,6.2663,6.2284,3.938)),
        (1270638682,(13.7692,16.6096)),
        (929729630,(15.22,16.529)),(995099138,(15.22,16.329)),
        (1188411124,(10.9568,10.5958,10.4076)),
        (1267701028,(15.8724,15.6763)),
        (746368296,5.005),(1204800842,5.013),
        (1267787214,(10.097,10.197)),(1267787216,(4.301,4.319)),
        (480868184,(13.74,13.751,13.744)),
        (728783126,(16.044,15.832)),(1304800763,(19.68,17.673,17.225)),
        (728783128,(11.684,13.266,13.698,13.74)),
        (253336419,(14.047,14.92,17.108,20.282)),
        (95473825,(19.683,20.241,20.282)),
        (94093938,(21.711,22.735,22.735,20.282)),
        (1442100546,(6.12,8.63,9.638,12.228)),
        (242113690,(13.313,10.845,7.339))):
        if i in rows:paths[i]=way(i,z)
    return paths

# (shell, way, segment, station of architectural reveal, frame half span,
# return towards the approach, return into the building). The signed values
# are verified distances to the surveyed wall in the above local frames.
THRESHOLDS=(
    (WW,295407411,0,2.68,2.032,1.64,2.69),
    (CH,42293821,0,3.89,2.047,2.74,2.06),
    (CH,1183878105,0,.733,1.537,1.19,1.61),
    (AL,1255706453,0,2.45,1.73,1.41,2.33),
    (PR,295407446,1,21.43,2.038,1.67,1.51),
    (PR,1191450593,0,41.40,2.061,1.49,2.78),
    (YO,1270638648,0,1.65,2.061,1.97,2.046),
    (CW,1270638645,0,1.932,2.046,1.812,1.092),
    (CW,929729630,0,17.49,2.04,1.51,1.547),
    (CM,995099138,0,1.562,2.047,1.682,2.431),
    (YO,1270638682,0,.902,1.474,1.203,1.357),
    (GP,244910935,0,4.552,2.05,1.971,2.421),
    (GP,244910937,2,.357,1.516,1.305,4.961),
    (GT,1188411124,1,1.208,2.045,1.522,1.488),
    (GT,1267701028,0,1.823,2.024,1.37,1.829),
)
# Selected upper approaches only. Protect the two banks' main superstructures.
# Two small land-side thresholds near Murray Road are concrete bridge towers.
EDGE=(
    ('3475815973',1267787214,0,54.58,2.016,1.851,1.376),
    ('3469115940',1267787216,0,4.724,1.661,1.344,.958),
    ('3484015758',480868184,1,1.084,2.02,1.233,1.027),
    ('3482115673',728783126,0,1.539,2.021,1.605,1.156),
    ('3482115673',1304800763,1,2.325,2.022,1.737,1.715),
    ('3479415795',728783128,0,1.764,2.052,1.917,1.749),
    ('3479415795',728783128,0,54.756,2.053,2.552,2.362),
)
STEMS=frozenset([s[0] for s in THRESHOLDS+EDGE]+[BE,MO,'3466915789','3471515752','3453715595'])
@lru_cache(1)
def _sections():
    data=_lines()
    cuts={}
    def cut(gid,r,l,h,half,depth=.182,top=3.103):
        if h-l<.006:return
        lo=(l,-half,-depth)
        hi=(h,half,top)
        vv=np.array([r(i,j,k) for i in (l,h) for j in (-half,half) for k in (-depth,top)])
        cuts.setdefault(gid,[]).append((r,lo,hi,vv.min(0),vv.max(0)))
    def passage(gid,i,half=2.135,extra=.136,depth=.183,head=3.114):
        for a,b in _pairs(data[i]):
            r=_run(a,b)
            cut(gid,r,-extra,r.d+extra,half,depth,head)
    for gid,i,j,t,w,l,h in THRESHOLDS+EDGE:
        if i in data:
            a,b=data[i][j:j+2]
            r=_run(a,b)
            cut(gid,r,t-l,t+h,w+.139,.385 if abs(r.grade)>.15 else .173,3.119)
    # Restrict fascia and reveal cuts to the actual arcade under each podium.
    # True step risers and deck soffits remain in the public network Pack.
    for gid,_,_,ids in ARCADES:
        for i in ids:passage(gid,i,2.235,.191,.13,3.148)
    for gid,i in ((CH,42293818),(AL,42293818),(AL,42293819),(PR,42293819),
                  (AL,42293796),(AL,42293798),(YO,42293796),(YO,42293798)):
        passage(gid,i,2.142,.33,.166,3.13)
    for i in (1183878098,1183878099,1183878100,1183878102,1183878101):
        passage(CH,i,1.446 if i not in LANDINGS else 1.974,.189,.347,3.084)
    for i in (1183878107,1183878108,1183878109):
        passage(CH,i,.941 if i!=1183878109 else 1.336,.451,.325,3.195)
    for i in (728778440,728778441,1442100539):
        passage(AL,i,2.089,.291,.206,3.056)
    for i in (1255706470,1255706457,1255706461,1255706462,1255706463):
        passage(AL,i,1.334,.182,.287,3.079)
    for i in (1255706471,728778443):
        passage(PR,i,1.37,.196,.312,3.188)
    passage(YO,1270638684,2.09,.416,.137,3.117)
    passage(BE,1270638684,2.074,.368,.146,3.091)
    for i in (746368296,1204800842):
        if i in data:passage(MO,i,1.417,.588,.161,2.867)
    # Short U-shaped turns are opened in the auxiliary concrete riser
    # structures only. No cuts through the BOC tower or its columns.
    passage('3466915789',1442100546,1.377,.381,.424,3.157)
    passage('3471515752',242113690,1.386,.396,.423,3.118)
    # Garden Road has an outdoor podium staircase, not a path through
    # an office tower. True top faces are 20.242 and 22.695 mPD with
    # a 23.987 mPD return curb over the southwest landing.
    for i,run in ((253336419,6.323),(95473825,4.719)):
        r=_run(*data[i][-2:])
        cut('3453715595',r,r.d-run,r.d+.561,2.068,.153,3.063)
    apron=data[94093938]
    r=_run(*apron[:2])
    cut('3453715595',r,8.668,r.d+.136,1.339,.322,2.792)
    r=_run(*apron[-2:])
    cut('3453715595',r,-.131,r.d+.217,1.347,.316,3.085)
    return cuts

def trim_generic(pack,name,attrs,v,f,idx):
    if pack not in ('central','facades','skyline') or attrs.get('rig'):
        return v,f,idx
    gid=str(attrs.get('csuid') or name.split(' · ')[-1])[:10]
    if gid not in STEMS:return v,f,idx
    from buildings import excise
    v=np.asarray(v,dtype=np.float64)
    f=np.asarray(f,dtype=np.int64).reshape((-1,3))
    idx=np.asarray(idx).reshape(-1)
    if not len(f):return v,f,idx
    x0,x1=v.min(0),v.max(0)
    changed=False
    for r,lo,hi,mn,mx in _sections().get(gid,()):
        if not len(f):break
        if np.any(mn>x1) or np.any(mx<x0):continue
        use=np.ones(len(f),dtype=bool)
        for axis in range(3):
            u=v[:,axis]
            use&=~((u>mx[axis])[f].all(1)|(u<mn[axis])[f].all(1))
            if not use.any():break
        if not use.any():continue
        ids,local=np.unique(f[use].ravel(),return_inverse=True)
        pv,pf,pi0=excise(r.local(v[ids]),local.reshape((-1,3)),idx[use],lo,hi)
        changed=True
        if len(pf):
            f=np.vstack((f[~use],pf+len(v)))
            v=np.vstack((v,r.world(pv)))
            idx=np.r_[idx[~use],pi0]
        else:
            f,idx=f[~use],idx[~use]
    if changed and len(f):
        use,back=np.unique(f.ravel(),return_inverse=True)
        v,f=v[use],back.reshape((-1,3))
    return v,f,idx

LAYER='37 中環 / Shopping galleries and link bridges'

def _palette():
    table([
        ('GA limestone','c2b9aa',.45,.112,0,1,'stone'),
        ('GA honed','aaada5',.377,.063,0,1,'stone'),
        ('GA slate','2d3939',.254,.277,0,1,'stone'),
        ('GA soffit','d6d5c9',.65,.086),
        ('GA joint','3a3a35',.39,.324),
        ('GA oxide','82614e',.331,.692),
        ('GA brass','b49262',.232,.789),
        ('GA bead','b9bcb8',.24,.792),
        ('GA carbon','273236',.228,.557),
        ('GA screen','89b9bc',.117,.196,0,.277,'glass',.514),
        ('GA blue','315357',.217,.296,0,1,'mirror',.35),
        ('GA bronze','69523f',.244,.562),
        ('GA bottle','204d47',.24,.295,0,.737,'glass'),
        ('GA felt','836958',.729,.033),
        ('GA ink','192926',.434,.136),
        ('GA leather','995e37',.427,.101),
        ('GA opal','fff8e2',.368,.142,1.371),
        ('GA lamp','ffe6ba',.242,.114,2.199),
        ('GA slot','1c2426',.353,.366),
        ('GA ochre','ba8256',.38,.229,0,1,'wood'),
        ('GA walnut','663b25',.493,.158,0,1,'wood')])

def _strip(m,r,a,b,y,z,w,d,key):
    if b-a>.006:m.bar(r(a,y,z),r(b,y,z),w,d,key)

def _pier(m,r,t,y,a,b,w,d,k):
    if b-a>.006:m.box(r(t,y,(a+b)*.5),(w,d,b-a),k,atan2(r.s,r.c))

def _case(m,r,u,v,s,mode,idx,polish,tone):
    """Depth is modelled on the display side of the clear walk envelope."""
    y=1.977*s
    h=v-u
    pick=(idx+mode*3)%5
    mat=('GA limestone','GA felt','GA blue','GA walnut','GA honed')[pick]
    mid=.5*(u+v)
    # Each fitting is individually jointed. Side reveals bridge to a
    # recessed rear board and the glazing is 0.6 m in front of it.
    _strip(m,r,u+.003,v-.003,s*2.562,1.408,.06,2.913,mat)
    _strip(m,r,u,v,y,.117,.098,.247,polish)
    _strip(m,r,u,v,y-s*.058,.221,.023,.023,tone)
    _strip(m,r,u,v,y,2.653,.136,.289,polish)
    _strip(m,r,u,v,y-s*.072,2.536,.024,.022,'GA lamp')
    for p in (u+.028,v-.028):
        _pier(m,r,p,s*2.262,.02,2.803,.049,.595,polish)
        _pier(m,r,p,y-s*.048,.072,2.71,.034,.063,tone)
    if h<1.14 or pick==0:
        n=max(1,round(h/.166))
        for j in range(n):
            p=u+(j+.5)*h/n
            _pier(m,r,p,s*2.042,.253,2.521,h/n-.009,.087,
                  'GA limestone' if j%4 else 'GA honed')
        if h>1.32:
            _strip(m,r,mid-.351,mid+.351,1.979*s,1.323,.041,.167,'GA blue')
            _strip(m,r,mid-.157,mid+.105,1.949*s,1.327,.018,.016,tone)
        return
    # Four collections of ceramics and leather goods behind plain glazing.
    # No advertising, branded decals or photographs are used.
    for j in range(3 if h>2.08 else 2):
        t=mid+(j-1 if h>2.08 else j-.5)*.497
        b=.467+.148*((j+idx)%4)
        r0=.153+.013*(j%2)
        _pier(m,r,t,2.276*s,.123,b,.397,.378,'GA limestone' if pick!=2 else 'GA slate')
        _pier(m,r,t,2.276*s,b,b+.023,.41,.394,tone)
        if (j+idx)%3:
            base=r(t,2.293*s,b+.023)
            q=r(t,2.293*s,b+.248)
            m.pipe(base,q,.096,'GA bottle' if pick==1 else 'GA ochre',8,r0)
            m.pipe(q,r(t,2.293*s,b+.345),r0,'GA felt' if pick==3 else 'GA bottle',8,.061)
            m.pipe(r(t,2.293*s,b+.345),r(t,2.293*s,b+.397),.059,tone,8)
        else:
            _pier(m,r,t,s*2.28,b+.031,b+.264,.319,.157,'GA leather')
            _pier(m,r,t,s*2.209,b+.114,b+.142,.346,.046,'GA brass')
            for side in (-1,1):
                m.bar(r(t+side*.122,s*2.28,b+.262),r(t+side*.061,s*2.28,b+.375),.018,.024,'GA ink')
            _strip(m,r,t-.062,t+.062,s*2.28,b+.376,.023,.018,'GA ink')
        m.pipe(r(t,2.279*s,2.498),r(t,2.279*s,2.458),.07,'GA lamp',10)
    for z,d,k in ((.201,.036,polish),(2.49,.037,'GA soffit'),(2.517,.027,'GA lamp')):
        _strip(m,r,u+.011,v-.011,s*2.264,z,.562,d,k)
    m.quad(r(u+.024,y,.226),r(v-.024,y,.226),r(v-.024,y,2.497),r(u+.024,y,2.497),'GA screen')
    _strip(m,r,u+.03,v-.03,y-s*.009,1.267,.017,.026,tone)
    _strip(m,r,u+.03,v-.03,y-s*.009,1.317,.017,.011,'GA bead')

def _upper(m,tubes,r,start,end,style,salt=0):
    # A dashed reflected ceiling, with paired light slots, louvres and
    # independently modelled drip edges. Keep a void over crossing stairs.
    holes=[]
    for y in (-1.81,-.88,0.,.88,1.81):
        holes.extend(tubes.gaps(r,start,end,y,2.594,3.173,.784))
    for a,b in tubes.free(start,end,holes):
        n=max(1,round((b-a)/2.6))
        _strip(m,r,a,b,0.,2.997,4.188,.177,'GA joint')
        for s in (-1,1):
            _strip(m,r,a,b,s*1.893,2.824,.342,.231,'GA limestone' if style!=1 else 'GA carbon')
            _strip(m,r,a,b,s*1.711,2.734,.037,.039,'GA brass')
            _strip(m,r,a,b,s*1.618,2.836,.098,.021,'GA lamp')
        for j in range(n):
            lo=a+j*(b-a)/n
            hi=lo+(b-a)/n
            t=.5*(lo+hi)
            _strip(m,r,lo+.008,hi-.008,0.,2.874,3.099,.089,'GA soffit')
            for sign in (-1,1):
                y=sign*.972
                m.pipe(r(t,y,2.837),r(t,y,2.798),.107,'GA oxide',12)
                m.pipe(r(t,y,2.796),r(t,y,2.789),.088,'GA opal',12)
            if (j+salt)%3==0:
                _strip(m,r,t-.218,t+.218,0,2.823,.461,.017,'GA slot')
                for d in range(6):
                    _strip(m,r,t-.194,t+.194,(d-2.5)*.069,2.804,.026,.027,'GA bead')
            elif style==2:
                for d in (-1,1):
                    _strip(m,r,lo+.009,hi-.009,d*.312,2.806,.033,.049,'GA brass')

def _interior(m,tubes,r,style,idx):
    trim=('GA carbon','GA bronze','GA slate','GA oxide')[style]
    tone=('GA bead','GA brass','GA brass','GA bead')[style]
    _upper(m,tubes,r,.014,r.d-.014,style,idx)
    for s in (-1,1):
        # Finish the gap between the 3.88 m structural plate and the cases.
        apron=tubes.gaps(r,.027,r.d-.027,s*2.188,-.274,.016,1.316)
        for q,p in tubes.free(.027,r.d-.027,apron):
            _strip(m,r,q,p,s*2.188,-.12,.603,.226,'GA honed')
        gaps=tubes.gaps(r,.012,r.d-.012,s*2.213,.049,2.814,1.936)
        for lo,hi in tubes.free(.012,r.d-.012,gaps):
            if hi-lo<.262:continue
            n=max(1,round((hi-lo)/3.219))
            for j in range(n):
                u=lo+j*(hi-lo)/n
                v=lo+(j+1)*(hi-lo)/n
                _case(m,r,u,v,s,style,idx+j+s,trim,tone)
            # Brushed bronze strip at the floor, set into an independent bed.
            _strip(m,r,lo,hi,s*1.847,.007,.047,.012,trim)
            _strip(m,r,lo,hi,s*1.695,.006,.014,.01,tone)
            _strip(m,r,lo,hi,s*1.619,.006,.018,.011,tone)

def _gate(m,tubes,r,t,half,kind):
    """A two-sided reveal, with a recess for the transfer beam at the crown."""
    metal,stone=(('GA brass','GA limestone'),('GA bead','GA carbon'),
                 ('GA oxide','GA honed'))[kind]
    for s in (-1,1):
        y=s*half
        low=-.212
        if tubes.gaps(r,t-.322,t+.322,y,.035,2.839,.758):continue
        _pier(m,r,t,y,low,2.874,.544,.187,stone)
        _pier(m,r,t,y-s*.095,.192,2.723,.103,.057,metal)
        _pier(m,r,t,y-s*.132,.331,2.421,.029,.026,'GA opal')
        for u in (t-.247,t+.247):
            _pier(m,r,u,y-s*.096,.063,2.745,.041,.036,metal)
        for z,w,d in ((.042,.624,.158),(.236,.552,.048),(2.72,.681,.173)):
            _strip(m,r,t-w*.5,t+w*.5,y,z,.239,d,metal)
        for i in (-1,1):
            m.bar(r(t+i*.123,y,2.475),r(t+i*.123,y-s*.397,2.84),.071,.085,metal)
    if any(tubes.gaps(r,t-.472,t+.472,q,2.582,3.146,.741)
           for q in (-half,-.7,0.,.7,half)):return
    for off,h,w,d,k in ((0.,2.918,.62,.322,stone),(-.31,2.86,.04,.213,metal),
                    (.31,2.86,.04,.213,metal),(0.,2.746,.536,.031,metal),
                    (.111,2.714,.069,.033,'GA lamp'),(-.111,2.714,.069,.033,'GA lamp')):
        m.bar(r(t+off,-half-.093,h),r(t+off,half+.093,h),w,d,k)

def _bridge(m,tubes,r,idx):
    """Clad, conditioned links across Chater, Des Voeux and Pedder."""
    n=max(1,round(r.d/1.471))
    D=r.d/n
    trim='GA bronze' if idx%2 else 'GA carbon'
    edge='GA brass' if idx%2 else 'GA bead'
    _upper(m,tubes,r,.061,r.d-.067,idx%3)
    # Edge girders below the independently authored OSM plate.
    for s in (-1,1):
        y=1.939*s
        _strip(m,r,.026,r.d-.026,y,-.351,.206,.713,trim)
        _strip(m,r,.044,r.d-.044,y+s*.106,-.517,.037,.084,edge)
        _strip(m,r,.059,r.d-.059,1.427*s,-.565,.267,.211,'GA slate')
        gaps=tubes.gaps(r,.015,r.d-.015,y,.02,2.877,.937)
        for lo,hi in tubes.free(.015,r.d-.015,gaps):
            for z,w,h,material in ((.197,.187,.405,trim),(.401,.151,.043,edge),
                    (.983,.044,.059,edge),(2.739,.181,.429,trim),
                    (2.533,.19,.041,edge)):
                _strip(m,r,lo,hi,y,z,w,h,material)
            for j in range(n):
                a=max(lo,D*j)
                b=min(hi,D*(j+1))
                if b-a<.094:continue
                # Laminated lights and paired V-columns. Fine line of clear
                # glass above the lower frit throws the harbour sky through.
                for h,H,k in ((.425,.975,'GA bottle'),(1.012,2.512,'GA screen')):
                    m.quad(r(a,y,h),r(b,y,h),r(b,y,H),r(a,y,H),k)
                _pier(m,r,a,y,.277,2.656,.082,.119,trim)
                _pier(m,r,a,y+s*.063,.317,2.695,.021,.037,edge)
                if b-a>1.12 and j%3==0:
                    m.bar(r(a+.036,y+s*.073,.43),r(b-.036,y+s*.073,2.533),.044,.057,trim)
                for h in (.751,.796,1.325):
                    _strip(m,r,a+.018,b-.018,y-s*.014,h,.026,.023,edge)
                _strip(m,r,a,b,y-s*.162,1.066,.066,.057,trim)
                m.bar(r(a,y,.981),r(a,y-s*.161,1.053),.038,.042,edge)
    for j in range(1,n):
        if j%4==0:
            m.bar(r(j*D,-1.951,-.546),r(j*D,1.951,-.546),.189,.137,edge)
    _strip(m,r,.067,r.d-.067,0.,-.532,2.919,.042,'GA honed')

def _vestibule(m,tubes,r,t,half,key,back=1.829):
    # A surveyed stub enters a recessed glazed arrival. Keep the turnaround
    # inside the end clearance, with no fictional through-route.
    stop=t+back
    start=t+.234
    w=half-.129
    _strip(m,r,start,stop,0.,-.169,2*w,.289,'GA honed')
    _strip(m,r,start,stop,0.,2.872,2*w,.139,'GA soffit')
    for sign in (-1,1):
        if not tubes.gaps(r,start,stop,sign*w,.056,2.798,.825):
            _strip(m,r,start,stop,sign*w,1.423,.109,2.837,key)
            _strip(m,r,start,stop,sign*(w-.057),.213,.019,.066,'GA brass')
    if any(tubes.gaps(r,stop-.061,stop+.061,y,.02,2.82,.783)
           for y in (-w,-w*.5,0.,w*.5,w)):return
    m.bar(r(stop,-w,1.373),r(stop,w,1.373),.081,2.813,'GA blue')
    m.bar(r(stop-.083,-w,2.61),r(stop-.083,w,2.61),.154,.127,key)
    for s in (-1,1):
        for y in (s*.031,s*w*.619,s*(w-.039)):
            _pier(m,r,stop-.049,y,.021,2.636,.091,.044,'GA brass')
        m.pipe(r(stop-.116,s*.152,.846),r(stop-.116,s*.152,1.374),.019,'GA bead',10)
    m.bar(r(stop-.105,-w+.212,2.534),r(stop-.105,w-.212,2.534),.049,.033,'GA opal')

def _outdoor(m,tubes,lines):
    # Survey tops of Cheung Kong Center's garden are retained. A low stone
    # coping and handrail follow the short drop to the 20.242 mPD terrace.
    for way,index,a,b,width in ((94093938,0,8.733,18.728,1.231),
                                (94093938,2,.163,3.263,1.224),
                                (253336419,2,13.283,17.248,1.906),
                                (95473825,1,3.251,5.723,1.887)):
        r=_run(*lines[way][index:index+2])
        for sign in (-1,1):
            y=sign*width
            gaps=tubes.gaps(r,a,b,y,.064,1.203,.88)
            for lo,hi in tubes.free(a,b,gaps):
                _strip(m,r,lo,hi,y,.144,.154,.368,'GA honed')
                _strip(m,r,lo,hi,y,.32,.17,.043,'GA limestone')
                m.pipe(r(lo,y,1.046),r(hi,y,1.046),.028,'GA bead',10)
                count=max(1,ceil((hi-lo)/1.468))
                for j in range(count+1):
                    _pier(m,r,lo+(hi-lo)*j/count,y,.285,1.044,.043,.063,'GA carbon')
    # The Garden Road bridge structures are adjacent to Bank of China,
    # never part of the BOC tower mesh. Finish their small stair lips.
    for way,j,t in ((1442100546,1,1.564),(242113690,0,1.784)):
        r=_run(*lines[way][j:j+2])
        _gate(m,tubes,r,t,1.323,2)
        for s in (-1,1):
            y=1.267*s
            gaps=tubes.gaps(r,.023,r.d-.021,y,.073,1.149,.869)
            for lo,hi in tubes.free(.023,r.d-.021,gaps):
                _strip(m,r,lo,hi,y,-.176,.122,.416,'GA slate')
                _strip(m,r,lo,hi,y,.106,.137,.178,'GA honed')

def fit_generic(w,out=None):
    """Build fitted pieces after footbridges has populated its actual paths."""
    from footbridges import _Passages
    _palette()
    old=w.nf
    lines=_lines()
    real=(out or {}).get('paths',[])
    # Include legs of the public network outside the fitted precinct so an
    # adjoining public stair can never be walled off by a display case.
    tubes=_Passages(list(lines.values())+list(real))
    for index,(gid,label,z,ways) in enumerate(ARCADES):
        m=w.mesh(label+' / '+gid,LAYER)
        for i in ways:
            for j,(a,b) in enumerate(_pairs(lines[i])):
                _interior(m,tubes,_run(a,b),index%4,3*j+index)
        m.done()
    for i,(way,thresholds) in enumerate(((42293818,(.951,)),(42293819,(12.669,)),
                                     (42293796,(1.093,23.322)),(42293798,(1.283,21.591)))):
        r=_run(*lines[way])
        m=w.mesh('Enclosed bridge / '+str(way),LAYER)
        _bridge(m,tubes,r,i)
        for t in thresholds:_gate(m,tubes,r,t,1.981,i%2)
        m.done()
    for gid,i,j,t,half,lead,tail in THRESHOLDS+EDGE:
        if i not in lines:continue
        r=_run(*lines[i][j:j+2])
        m=w.mesh('Podium reveal / '+gid+' / '+str(i),LAYER)
        _gate(m,tubes,r,t,half,1 if gid in (WW,CH,PR,GP) else 0)
        if i in (295407411,244910935):
            _vestibule(m,tubes,r,t,half,'GA slate' if i==295407411 else 'GA limestone',2.09)
        m.done()
    m=w.mesh('Garden Road / garden terrace and stair lips',LAYER)
    _outdoor(m,tubes,lines)
    m.done()
    return int(w.nf-old)
