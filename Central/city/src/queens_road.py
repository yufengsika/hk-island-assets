"""Queen's Road Central | exposed structure of the HSBC Main Building.

Call furnish_hsbc(details,b,v,f,meta) with the *unrotated* survey mesh,
X=HK1980 easting-834450, Y=northing-816250, Z=mPD. The separate optional
shell_materials(v,f) supplies a palette and one index per original triangle,
without modifying topology. No photograph, logo texture, replacement building
volume, or cadastral stretching is used.

Survey: Lands Department, HKSAR, building footprint and untextured GLTF0,
11-SW-8D / B344751569101063C0.gltf. Keep the original terms and attribution.
https://portal.csdi.gov.hk/csdi-webpage/dataset/landsd_rcd_1742809441342_98380
https://portal.csdi.gov.hk/csdi-webpage/doc/TNC
Design references, not textures:
https://one-space.com/projects/a-refresh-of-a-hong-kong-landmark/
https://www.illuminationphysics.com/projects/interior/hsbc-atrium/
https://history.hsbc.com/exhibitions/queens-road-a-unique-proposition
https://history.hsbc.com/collections/snapshots/housing-the-bank/taking-shape-1986-hong-kong-head-office
https://www.steelconstruction.info/images/a/a4/1986_-_New_Headquarters_for_HSBC_Hong_Kong.pdf
https://www.urbain-trop-urbain.fr/wp-content/uploads/2010/08/Fiche-hong-kong-bank-de-Foster.pdf
Steel case study: eight four-chord masts, 3.90 m links, main clear span
33.60 m, 10.80 m side projections and five double-height truss zones.
Reconstructed cladding, joints, architectural lighting, office bands, escalator
hardware and surface colour are visual interpretations, not fabrication data.
"""
from math import sin, cos, hypot, pi, atan2, ceil
import numpy as np
from meshkit import table, parts, triang

IDS=frozenset(('3447515691',))
GROUP='30 皇后大道中 / Suspended bank'
table([
 ('QR enamel','e3e3da',.294,.327),
 ('QR pearl','d1d7d3',.322,.455),
 ('QR alu','b2bcbc',.295,.611),
 ('QR weather','869193',.38,.423),
 ('QR steel','677478',.347,.54),
 ('QR shade','354852',.419,.33),
 ('QR gasket','18282d',.558,.115),
 ('QR smoke','334e5c',.216,.368,0,1,'curtain',.42),
 ('QR vision','426273',.178,.407,0,1,'curtain',.42),
 ('QR sky','526e7d',.191,.393,0,1,'curtain',.469),
 ('QR shadeglass','293e48',.237,.288,0,1,'curtain',.31),
 ('QR under','43555d',.356,.235),
 ('QR mirror','82999d',.171,.645,0,1,'mirror',.434),
 ('QR suntube','b4c3ba',.21,.512,.071,1,'mirror',.446),
 ('QR veil','91afb4',.127,.254,0,.287,'glass',.495),
 ('QR base','958f83',.537,.081,0,1,'stone'),
 ('QR copper','846548',.275,.612),
 ('QR black','1b252a',.443,.14),
 ('QR indicator','ffe5b9',.316,.094,.974),
 ('QR lamps','e1e9dc',.321,.156,.386),
 ('QR tread','4c5657',.476,.319),
 ('QR safety','d9aa49',.49,.161)
])

X,Y=32.081942286843855,-536.2167863759585
ANGLE=-.2710890128514292
C,D=cos(ANGLE),sin(ANGLE)
def _at(x,y,z):
    return (X+x*C-y*D,Y+x*D+y*C,z)

def _relative(v):
    q=np.array(v,dtype=np.float64,copy=True)
    assert q.ndim==2 and q.shape[1]==3
    q[:,:2]=(q[:,:2]-(X,Y))@np.array(((C,-D),(D,C)))
    return q

def _interval(a,b,r):
    n=max(1,ceil((b-a)/r))
    for j in range(n):
        yield a+(b-a)*j/n,a+(b-a)*(j+1)/n



def plaza_grade(pp,heights):
    """Ease the 5 m DEM down to the original plinths and the inclined plaza.

    pp is Nx2 in the project coordinate system. The flat lion foundations
    and the foot of the two escalators are surveyed. Grades between them
    and the terrain are modelled, with zero weight outside the forecourt.
    """
    p=np.asarray(pp,dtype=np.float64).reshape(-1,2)
    g=np.asarray(heights,dtype=np.float64)
    if not len(p):return g.copy()
    if g.size!=len(p):raise ValueError('one ground sample per plan point required')
    out=g.reshape(-1).copy()
    dx=p[:,0]-X;dy=p[:,1]-Y
    # Reject distant samples before the local rotation for city-wide passes.
    m=(np.abs(dx)<43)&(np.abs(dy)<43)
    if not np.any(m):return out.reshape(g.shape)
    x=dx[m]*C+dy[m]*D;y=dy[m]*C-dx[m]*D
    def ease(a):
        u=np.clip(a,0.,1.)
        return u*u*(3.-2.*u)
    # Leave Bank Street, Queen's Road and Des Voeux Road intact.
    taper=31.29-12.63*ease((y-24.)/4.)
    k=ease((taper-np.abs(x))/4.64)*ease((30.6-y)/2.292)*ease((y+30.1)/4.06)
    # The northern apron descends into the footpath at a lower grade than the
    # coarse DTM; the rear threshold rises towards Queen's Road Central.
    level=np.interp(y,[-30.1,-26.,-22.,-16.,-10.,-4.,4.5,8.,16.8,23.9,26.1,28.32,30.6],
                      [7.27,6.825,6.34,5.89,5.34,4.887,4.405,4.405,4.405,4.174,4.044,4.044,4.234])
    # The west lobby and the longitudinal side walls sit on the inclined
    # plate, not on the lower escalator landing. At y=0 the surveyed door
    # threshold is 5.37 mPD, with 4.86 and 6.03 at the outer reveals.
    ramp=np.interp(y,[-30.1,-26.112,-18.244,-12.015,-4.423,1.085,6.893,11.754,18.656,20.88,26.35],
                   [7.24,6.810,6.372,6.035,5.611,5.310,4.984,4.726,4.357,4.234,4.234])
    # Two level, approach-width aprons descend toward the escalator combs.
    # Leave the default DTM outside the original land parcel untouched.
    factor=ease((np.abs(x)-10.44)/4.72)*ease((24.-y)/4.2)
    level+=(ramp+.012-level)*factor
    out[m]+=k*(level-out[m])
    return out.reshape(g.shape)

SHELL=('QR alu','QR pearl','QR enamel','QR weather','QR steel','QR shade',
       'QR gasket','QR smoke','QR vision','QR sky','QR shadeglass','QR under',
       'QR mirror','QR suntube','QR veil','QR base','QR copper','QR black',
       'QR indicator','QR lamps','QR tread','QR safety')

# Axis, outward sign, nominal major wall plane, projected interval,
# vertical interval. Apparent storey height is 3.90, the survey resolves the
# slight difference between the east/west extremities of nominal planes.
# There is no through-glazing over a suspended terrace or a stepped roof.
FACES=(
    (1, 1,25.774,-24.06,23.933,14.97,141.78),
    (1,-1,-25.35,-23.995,24.009,14.90,114.89),
    (1, 1,9.611,-24.055,23.939,147.82,164.96),
    (1,-1,-9.098,-24.047,23.944,120.72,164.96),
)
TERRACE=(46.855,81.963,113.178,140.364,163.852)

def _face_data(p,f):
    tri=p[f]
    a=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    lengths=np.linalg.norm(a,axis=1)
    unit=a/np.maximum(lengths[:,None],1.e-10)
    return tri,tri.mean(axis=1),unit,tri.min(axis=1),tri.max(axis=1),lengths*.5

def _connected(p,f):
    """Spatial island bounds distinguish the actual sculpted lions, inclines,
    and mast frames from the single connected tower shell. No face-order IDs.
    """
    # Survey exports may repeat vertices at a material boundary. Identify
    # positional islands at sub-millimetre tolerance for shading only.
    unique,rev=np.unique(np.rint(p*10000.).astype(np.int32),axis=0,return_inverse=True)
    rev=rev.reshape(-1)
    fac=rev[f]
    a=np.concatenate([fac[:,0],fac[:,1]])
    b=np.concatenate([fac[:,1],fac[:,2]])
    lab=np.arange(len(unique))
    while True:
        x=lab[a];y=lab[b]
        if not np.any(x!=y):break
        np.minimum.at(lab,np.maximum(x,y),np.minimum(x,y))
        while True:
            nxt=lab[lab]
            if np.array_equal(lab,nxt):break
            lab=nxt
    _,groups=np.unique(lab,return_inverse=True)
    labels=groups.reshape(-1)[rev]
    n=int(groups.max())+1
    lo=np.full((n,3),np.inf);hi=-lo
    np.minimum.at(lo,labels,p)
    np.maximum.at(hi,labels,p)
    dims=hi-lo;mid=(hi+lo)*.5
    # A tag is selected at component level, then adjusted for its face normal.
    masts=(dims[:,0]>52)&(dims[:,1]<20.8)&(dims[:,2]>59)
    lions=(np.abs(np.abs(mid[:,0])-13.83)<1.9)&(lo[:,1]>25.94)&(hi[:,1]<28.29)&(hi[:,2]<6.72)
    stairs=(lo[:,0]>-11.)&(hi[:,0]<12.34)&(lo[:,2]<4.61)&(hi[:,2]>13.19)&(hi[:,2]<14.3)
    hubs=(np.abs(np.abs(mid[:,0])-19.18)<2.2)&(dims[:,0]<8.4)&(hi[:,2]<13.2)
    return tuple(mask[labels[f[:,0]]] for mask in (masts,lions,stairs,hubs))

def _wallmask(mid,n,lo,hi,row):
    ax,side,t,l,r,z0,z1=row
    b=1-ax
    return ((np.abs(mid[:,ax]-t)<.143)&(n[:,ax]*side>.993)&
            (hi[:,ax]-lo[:,ax]<.255)&(lo[:,b]>l-.145)&(hi[:,b]<r+.145)&
            (hi[:,2]>z0+.023)&(lo[:,2]<z1-.025))

def shell_materials(v,f):
    """Return (list[str], numpy uint16 array) for Pack.put on the source mesh."""
    f=np.asarray(f,dtype=np.int64).reshape(-1,3)
    p=_relative(v)
    tri,mid,n,lo,hi,area=_face_data(p,f)
    east,north,z=mid.T
    u=np.abs(east);w=np.abs(north);nx,ny,nz=n.T
    i=np.full(len(f),1,dtype=np.uint16)
    i[nz>.644]=3
    i[nz<-.644]=11
    i[(u>23.86)&(np.abs(nz)<.69)]=0
    i[(u>30.8)&(np.abs(nx)>.962)&(z>9.92)]=4
    i[(u>33.15)&(np.abs(nx)>.965)&(z>14.)]=7
    i[(east<-35.94)&(np.abs(nx)>.977)&(z>14.)]=10
    i[(w>25.9)&(u>24.06)&(np.abs(ny)>.951)]=0
    i[(z>13)&(u<23.96)&(np.abs(ny)>.982)&(area>3.9)]=7
    for row in FACES:
        ix=_wallmask(mid,n,lo,hi,row)
        i[ix]=8 if row[1]>0 else 7
    i[(u<23.9)&(np.abs(ny)>.986)&(w<22)&(area>2.48)&(z>14.)]=10
    i[(u<23.95)&(np.abs(nz)>.992)&(z>13.35)&(area>10)]=3
    # Elevators and receding service risers read through the side slots.
    i[(np.abs(east)<32.)&(np.abs(east)>23.78)&(np.abs(nx)>.973)&(area>3)&(z>11.)]=5
    i[(z<8.85)&(u>23.89)]=15
    i[(z<14.92)&(nz<-.92)&(w<20.13)&(u<15.22)]=13
    i[(np.abs(z-12.947)<.03)&(nz<-.997)&(u>=15.22)]=11
    masts,lions,stairs,hubs=_connected(p,f)
    i[masts|hubs]=2
    i[(masts|hubs)&(nz<-.41)]=1
    i[(masts|hubs)&(nz>.69)]=0
    i[(masts|hubs)&(z<4.76)&(nz>.2)]=3
    i[stairs]=0
    i[stairs&(nz>.674)]=20
    i[stairs&(nz<-.65)]=12
    i[stairs&(np.abs(nz)<.15)&(area>1.2)&(area<8.93)]=14
    i[stairs&(hi[:,2]-lo[:,2]>5.)&(np.abs(nz)<.105)&(area>=8.93)]=12
    lobby=(np.abs(east+15.386)<.057)&(north>-12.02)&(north<11.77)&(nx>.986)&(hi[:,2]<10.517)
    i[lobby]=8
    i[lobby&(lo[:,2]>8.256)]=10
    i[lobby&(hi[:,2]<7.7)&(np.abs(north)<1.307)]=12
    i[lions]=16
    i[lions&(z<4.356)&(np.abs(nz)>.956)]=15
    return list(SHELL),i

# The outside service cassettes are staggered. Keep the empty air between
# them. The measured west lift track is forward of its surrounding wall.
SERVICES=(
    (1, 1,26.353,-33.82,-24.041,4.234,151.91),
    (1, 1,26.478,23.915,33.594,14.221,144.14),
    (1,-1,-26.109,-33.72,-23.912,6.810,124.63),
    (1,-1,-26.003,23.923,33.629,14.221,129.02),
    (0,-1,-33.71,-26.15,26.38,4.231,178.85),
    (0, 1,33.596,-26.04,-22.12,14.221,116.84),
    (0,-1,-36.045,-18.58,19.019,14.221,174.83),
    (0, 1,31.490,-20.65,11.759,4.847,161.84),
    (0, 1,33.533,-20.64,-13.294,6.238,11.42),
    (0, 1,33.52,-9.768,-5.938,5.951,167.55),
    (0, 1,33.498,6.421,10.255,5.100,167.53),
    (0, 1,33.58,11.745,21.073,14.212,46.711),
    (0, 1,33.577,22.631,26.483,14.221,144.151),
    (0, 1,33.70,11.743,19.679,4.387,11.287),
)
class _Site:
    def __init__(self,pack,meta):
        self.pack=pack
        self.attr={k:v for k,v in (meta or {}).items()
                   if k not in ('o','nv','nf','min','max','off','tags','pivot','name','layer','group','angle','origin')}
    def mesh(self,title):
        return self.pack.mesh('HSBC · '+title,GROUP,(X,Y,0.),ANGLE,**self.attr)

def _runs(g,axis,cut):
    """Intervals in precise facade polygons, including the stepped faces."""
    import shapely as S
    # axis=0 runs along the local horizontal, 1 along the vertical.
    line=S.LineString([(-90,cut),(90,cut)] if axis==0 else [(cut,-66),(cut,205)])
    for part in S.get_parts(g.intersection(line)):
        if part.geom_type=='LineString' and part.length>.128:
            a,b=part.bounds[axis],part.bounds[axis+2]
            if b-a>.128:yield a,b

def _fitted(tri,ids,axis):
    # t(u,z) is fitted to the measured faces, avoiding coplanar Z-fighting.
    vec=tri[ids].reshape(-1,3)
    A=np.column_stack((vec[:,1-axis],vec[:,2],np.ones(len(vec))))
    a,b,c=np.linalg.lstsq(A,vec[:,axis],rcond=None)[0]
    return float(a),float(b),float(c)

def _zone(tri,ids,i,j):
    import shapely as S
    if not np.any(ids):return S.Polygon()
    tris=tri[ids][:,:,[i,j]]
    r=S.polygons(tris)
    r=r[S.area(r)>.00002]
    if not len(r):return S.Polygon()
    return S.union_all(r,grid_size=.001).buffer(.009,join_style=2).buffer(-.044,join_style=2)

def _skin(site,data,row,N):
    import shapely as S
    tri,mid,n,lo,hi,area=data
    axis,side,t,left,right,z0,z1=row
    service=N>=len(FACES)
    # Ignore hardware and coplanar bolt faces for plane fitting.
    ids=_wallmask(mid,n,lo,hi,row)&(area>.092)
    if not np.any(ids):return 0
    g=_zone(tri,ids,1-axis,2).intersection(S.box(left,z0,right,z1))
    if g.is_empty or g.area<1.:return 0
    a,b,c=_fitted(tri,ids,axis)
    def pt(u,z,offset):
        d=u*a+z*b+c+offset*side
        return (u,d,z) if axis==1 else (d,u,z)
    def ribbon(region,offset,tag):
        # Earcut produces CCW in the facade plane. XZ faces look towards -Y.
        for p in parts(region):
            uv,faces=triang(p)
            if uv is not None and len(faces):
                if (1 if axis==0 else -1)!=side:faces=faces[:,::-1]
                m.add([pt(u,z,offset) for u,z in uv],faces,tag)
    def strip(u,v,z,d,w,h,tag):
        m.bar(pt(u,z,d),pt(v,z,d),w,h,tag)
    def upright(u,z1,z2,d,w,depth,tag):
        m.box(pt(u,(z1+z2)/2,d),(w,depth,z2-z1) if axis==1 else (depth,w,z2-z1),tag)
    m=site.mesh(('Service pods ' if service else 'Curtain wall ')+str(N+1).zfill(2))
    # 15.43 / 19.33 / ... / 46.63 correspond to the actual surveyed
    # floor datum. The polygons exclude each open mechanical terrace.
    for j in range(-2,43):
        z=15.432+j*3.90
        if z<z0-.68 or z>z1+.5:continue
        if not service:
            ribbon(g.intersection(S.box(left,z-.81,right,z+.112)),.022,'QR shadeglass')
            ribbon(g.intersection(S.box(left,z+.128,right,z+.262)),.028,'QR sky')
            for u,v in _runs(g,0,z+1.774):
                strip(u,v,z+1.774,.061,.082,.053,'QR steel')
        for u,v in _runs(g,0,z):
            if service:
                strip(u,v,z,.089,.165,.066,'QR steel')
                strip(u,v,z+.074,.146,.052,.091,'QR pearl')
                if N in (4,5,6,7):
                    # Narrow reveals and ventilation slots in cladding.
                    for zt in (z-.58,z-.45,z-.32):
                        for x,y in _runs(g,0,zt):
                            strip(x,y,zt,.059,.12,.06,'QR weather')
            else:
                strip(u,v,z,.073,.105,.113,'QR alu')
                strip(u,v,z-.098,.033,.045,.076,'QR gasket')
                strip(u,v,z-.736,.055,.088,.089,'QR steel')
                # A returned cover cap catches the grazing light.
                strip(u,v,z+.089,.139,.040,.074,'QR pearl')
        if not service and z>=z0:
            # Selective lowered blinds with a continuous, non-random rhythm.
            # Calculated on each office bay. They never cover an open terrace.
            for x0,x1 in _interval(left,right,4.81):
                u=(x0+x1)*.5
                q=.53*sin(.27*u+.89*j)+.36*sin(.14*u-.27*j)+.16*cos(.41*j)
                if q<.404:continue
                clip=S.box(x0+.029,z+3.02-min(1.53,q*1.52),x1-.029,z+3.02)
                ribbon(g.intersection(clip),.025,'QR sky' if q<.66 else 'QR vision')
    pitch=1.2 if not service else (1.61 if axis==1 else 1.27)
    centre=0 if not service else (left+right)/2
    for j in range(-24,25):
        u=centre+j*pitch
        if not left<u<right:continue
        for bot,top in _runs(g,1,u):
            if service:
                upright(u,bot,top,.084,.071,.169,'QR weather')
                upright(u,bot,top,.175,.045,.027,'QR pearl')
            else:
                upright(u,bot,top,.049,.066,.087,'QR gasket')
                upright(u,bot,top,.116,.048,.074,'QR alu' if j%4 else 'QR pearl')
    m.done()
    return round(float(g.area),2)

# Measured chords of the two outer mast pairs. Each is tapered, with
# variation in radius and in the lateral set-out of the whole building.
CHORDS=(
  (-21.600,-26.609),(-21.605,-21.527),(-21.626,21.888),(-21.628,26.967),
  (-16.845,-26.607),(-16.849,-21.525),(-16.873,21.890),(-16.875,26.973),
  (16.797,-26.564),(16.793,-21.485),(16.732,21.947),(16.726,27.030),
  (21.549,-26.562),(21.545,-21.478),(21.485,21.951),(21.477,27.032)
)

def _collars(site):
    m=site.mesh('Mast sleeves and lower connection plates')
    for x,y in CHORDS:
        # Only at measured, above-grade cross sections, no surrogate columns.
        for z,r in ((6.40,.819),(33.27,.748),(60.22,.698)):
            if z<7.0 and y<-20:continue
            if z>50 and abs(y)<24:continue
            m.pipe((x,y,z-.11),(x,y,z+.11),r+.025,'QR pearl',26)
            m.pipe((x,y,z-.021),(x,y,z+.013),r+.031,'QR weather',26)
            if z>7.:continue
            for j in range(12):
                a=(j+.5)*pi/6
                px=lambda offset:(x+(r+offset)*cos(a),y+(r+offset)*sin(a),z+.061)
                m.pipe(px(.006),px(.043),.023,'QR alu',6)
            # Collar seams and drip edge at the illuminated low neck.
            m.ring((x,y,z-.119),(0,0,1),r+.013,.012,'QR steel',28,5)
    m.done()

def _suspension(site,data):
    import shapely as S
    tri,mid,n,lo,hi,area=data
    # Contour trim on actual steel, never a second row of guessed diagonals.
    # The facade recedes in successive stages on the two elevations.
    for side,t,count,skip in ((1,27.406,4,0),(-1,-26.925,3,0),(1,11.18,5,4),(-1,-10.75,5,3)):
        m=site.mesh('Suspension flanges '+str(t))
        mask=(np.abs(mid[:,1]-t)<.114)&(side*n[:,1]>.996)&(hi[:,1]-lo[:,1]<.17)&(area>.005)
        for z in TERRACE[skip:count]:
            ids=mask&(hi[:,2]>z-1.89)&(lo[:,2]<z+7.94)
            if not np.any(ids):continue
            a,b,c=_fitted(tri,ids,1)
            region=_zone(tri,ids,0,2).intersection(S.box(-33.31,z-1.98,33.33,z+7.89))
            if region.is_empty:continue
            def front(x,h,d):
                return (x,x*a+h*b+c+side*d,h)
            # Sheet-edge highlights and a slim recessed seal, continuous
            # around true flanges, following both edges of every diagonal.
            for start,end,d,tag in ((0.,.079,.056,'QR pearl'),(.084,.106,.048,'QR weather')):
                ring=region.buffer(-start,join_style=2).difference(region.buffer(-end,join_style=2))
                for p in parts(ring):
                    if p.area<.002:continue
                    uv,faces=triang(p)
                    if uv is not None and len(faces):
                        m.add([front(u,v,d) for u,v in uv],faces[:,::-1] if side==1 else faces,tag)
            # Two-piece pin caps where the exposed chord and hangers meet.
            # Derive the actual pin heights from the local face section.
            for u in (-28.,-14.,-9.5,0.,9.5,14.,28.):
                for j,(h1,h2) in enumerate(_runs(region,1,u)):
                    if h2-h1<.557 or h2-h1>2.38:continue
                    v=.5*(h1+h2)
                    r=min(.24,(h2-h1)*.251)
                    if not region.covers(S.Point(u,v).buffer(r)):continue
                    m.pipe(front(u,v,-.071),front(u,v,.092),r,'QR alu',14)
                    m.pipe(front(u,v,.086),front(u,v,.131),r*.737,'QR enamel',14)
                    if abs(u)>10:continue
                    for k in range(6):
                        theta=k*pi/3
                        U=u+.536*r*cos(theta);V=v+.536*r*sin(theta)
                        m.pipe(front(U,V,.126),front(U,V,.154),.027,'QR steel',6)
        m.done()

# Surveyed centre lines between the ends of the two sloped surfaces. The
# northeast stair runs at a different plan angle from the southwestern one.
ESCALATORS=(
 ((-8.508,6.4445,4.416),(5.2075,1.0215,12.947)),
 ((-3.6255,15.575,4.416),(8.972,7.0265,12.947))
)
def _escalators(site):
    for no,(A,B) in enumerate(ESCALATORS):
        m=site.mesh('Escalator '+str(no+1)+' / cheeks, handrails and combs')
        run=hypot(B[1]-A[1],B[0]-A[0]);rise=B[2]-A[2]
        yaw=atan2(B[1]-A[1],B[0]-A[0])
        cs,sn=cos(yaw),sin(yaw)
        def at(t,w,dz=0.):
            return (A[0]+t*cs-w*sn,A[1]+t*sn+w*cs,A[2]+rise*min(1.,max(0.,t/run))+dz)
        nsteps=43
        step=run/nsteps;h=rise/nsteps
        for j in range(nsteps):
            u,v=step*j,step*(j+1)
            # Upper surface always above the analytic ramp. Keep the
            # surveyed lower body, upper glass cheeks and landing voids.
            m.box(at(v-step*.5,0,.5*h-.009),(step-.004,1.075,.044),'QR tread',yaw)
            m.box(at(u+.009,0,.51*h),(.018,1.075,h+.004),'QR weather',yaw)
            m.box(at(u+.031,0,h+.015),(.025,1.075,.011),'QR safety',yaw)
            for s in (-1.,1.):
                m.box(at(v-step*.5,s*.523,.5*h+.019),(step-.005,.023,.009),'QR safety',yaw)
            # Machine-cut channels in the treads closest to plaza level.
            if j<17:
                for l in range(-21,22):
                    m.box(at(v-step*.43,l*.023,.43*h+.016),(step*.79,.006,.007),'QR steel',yaw)
        for s in (-1.,1.):
            w=s*.716
            # Opaque stainless side plate behind the transparent return.
            m.bar(at(0.,s*.598,.205),at(run,s*.598,.205),.118,.275,'QR steel')
            m.bar(at(0.,s*.593,.327),at(run,s*.593,.327),.094,.028,'QR lamps')
            for j in range(1,10):
                t=j*run/10.
                m.bar(at(t,w,.204),at(t,w,.861),.033,.026,'QR pearl')
            # At either end the handrail rolls below the low plinth.
            for low,t in ((True,0.),(False,run)):
                st=-1. if low else 1.
                v=t+st*1.218
                m.bar(at(t,w,.878),at(v,w,.878),.09,.067,'QR black')
                m.bar(at(t,w,.825),at(v,w,.825),.083,.040,'QR alu')
                if not low:continue
                last=at(v,w,.878)
                for j in range(1,14):
                    q=j*pi/13.
                    tip=at(v+st*.313*sin(q),w,.565+.313*cos(q))
                    m.bar(last,tip,.09,.071,'QR black')
                    last=tip
                m.box(at(-.731,s*.684,.124),(1.46,.27,.229),'QR alu',yaw)
                m.box(at(-1.454,s*.684,.163),(.032,.183,.084),'QR gasket',yaw)
                m.box(at(-1.472,s*.684,.163),(.012,.111,.021),'QR indicator',yaw)
            m.bar(at(0.,w,.878),at(run,w,.878),.09,.067,'QR black')
            m.bar(at(0.,w,.825),at(run,w,.825),.083,.04,'QR alu')
            m.bar(at(0.,s*.841,-.058),at(run,s*.841,-.058),.043,.106,'QR pearl')
        for t in (-.73,run+.73):
            m.box(at(t,0,.016),(1.46,1.088,.023),'QR alu',yaw)
            for j in range(-13,14):
                m.box(at(t,j*.038,.031),(1.392,.009,.011),'QR steel',yaw)
        m.box(at(-.04,0,.037),(.079,1.089,.026),'QR safety',yaw)
        m.done()

def _undercroft(site,data):
    import shapely as S
    tri,mid,n,lo,hi,area=data
    m=site.mesh('Public plaza / glass underbelly, glazing shoes and soffits')
    hood=(np.abs(mid[:,2]-12.947)<.012)&(n[:,2]<-.995)&(area>.02)
    outline=_zone(tri,hood,0,1)
    # The two measured upper landings are genuinely cut from this floor.
    # Keep clearance over each handrail before it enters the hole.
    for A,B in ESCALATORS:
        v=np.asarray(B[:2])-np.asarray(A[:2])
        outline=outline.difference(S.LineString((np.asarray(B[:2])-.238*v,np.asarray(B[:2])+.13*v)).buffer(1.036,cap_style=2))
    apron=outline.intersection(S.box(-14.917,-16.32,14.917,16.32))
    # The survey preserves a level soffit. Slightly bowed glazing below it
    # describes the shallow glazed underbelly, without moving the source mesh.
    def f(x,y):
        return 12.887-.685*max(0.,1.-(x/14.917)**2)*max(0.,1.-(y/16.32)**2)
    for j in range(-10,10):
        for l in range(-10,10):
            x1=j*1.4917;x2=x1+1.4917;y1=l*1.632;y2=y1+1.632
            r=apron.intersection(S.box(x1+.015,y1+.015,x2-.015,y2-.015))
            for p in parts(r):
                uv,faces=triang(p)
                if uv is None or not len(faces):continue
                m.add([(x,y,f(x,y)) for x,y in uv],faces[:,::-1],'QR veil')
    for axis in (0,1):
        for i in range(-10,11):
            u=i*(1.632 if not axis else 1.4917)
            for a,b in _runs(apron,axis,u):
                def pt(t,dz):
                    x,y=(u,t) if axis else (t,u)
                    return x,y,f(x,y)+dz
                for x1,x2 in _interval(a,b,1.42):
                    m.bar(pt(x1,.007),pt(x2,.007),.056,.064,'QR alu')
                    m.bar(pt(x1,-.034),pt(x2,-.034),.036,.022,'QR weather')
                if axis:continue
                for j in range(-9,10,3):
                    x=1.4917*j
                    if not a+.133<x<b-.133:continue
                    m.pipe(pt(x,.023),(x,u,12.952),.016,'QR steel',6)
                    m.pipe(pt(x,-.035),pt(x,-.086),.071,'QR pearl',9)
                    if not i%3:
                        m.pipe(pt(x,-.079),pt(x,-.091),.044,'QR lamps',9)
    # Reveals of the deep exposed edges and recesses of the boxed soffits.
    for z,y0,y1 in ((12.947,-20.07,20.24),(14.97,20.79,25.79),(14.903,-25.4,-20.6)):
        ids=(np.abs(mid[:,2]-z)<.018)&(n[:,2]<-.991)&(area>.13)
        zone=_zone(tri,ids,0,1).intersection(S.box(-23.87,y0,23.87,y1))
        if z<13:zone=zone.difference(S.box(-15.02,-16.42,15.02,16.42))
        for i in range(-39,40):
            x=i*.6
            for a,b in _runs(zone,1,x):
                m.bar((x,a,z-.063),(x,b,z-.063),.057,.124,'QR weather')
                if i%6==0 and b-a>1.8:
                    mm=(a+b)/2
                    m.bar((x,mm-.688,z-.131),(x,mm+.688,z-.131),.098,.041,'QR lamps')
    m.done()

def _west_lobby(site):
    # West plaza reveal, the door at y=-1.031..1.085 is already present
    # in the survey. Keep the clear width and the sloping public approach.
    m=site.mesh('West entrance / recessed lobby and inclined apron')
    def x(y):return -15.386-.00137*y
    def z(y):return 5.371-.0548*y
    ys=(-12.015,-9.148,-6.821,-4.423,-1.377,-1.031,1.085,1.327,4.445,6.893,9.324,11.754)
    for i,y in enumerate(ys):
        u=x(y);top=8.274;low=z(y)
        m.box((u+.042,y,(low+top)*.5),(.084,.061,top-low),'QR alu')
        m.box((u+.093,y,(low+top)*.5),(.022,.024,top-low),'QR steel')
        m.box((u+.038,y,9.359),(.076,.053,2.14),'QR steel')
        if i==0:continue
        a=ys[i-1];v=x(a)
        m.bar((v+.061,a,8.269),(u+.061,y,8.269),.134,.109,'QR pearl')
        m.bar((v+.064,a,10.432),(u+.064,y,10.432),.139,.086,'QR alu')
        if i==6:continue
        m.bar((v+.042,a,z(a)+.10),(u+.042,y,z(y)+.10),.079,.236,'QR weather')
        m.bar((v+.024,a,7.639),(u+.024,y,7.639),.049,.072,'QR gasket')
        if y-a>1.79:
            md=(a+y)*.5
            m.box((x(md)+.023,md,(z(md)+8.24)/2),(.05,.029,8.24-z(md)),'QR steel')
    m.box((-15.286,.027,7.689),(.222,2.267,.153),'QR pearl')
    m.box((-15.24,.027,7.567),(.14,2.145,.064),'QR lamps')
    for sign in (-1,1):
        y=.027+sign*.128
        for high in (6.03,6.83):
            m.pipe((x(y),y,high),(x(y)+.146,y,high),.021,'QR alu',10)
        m.pipe((x(y)+.129,y,5.983),(x(y)+.129,y,6.876),.025,'QR pearl',10)
    m.done()

# Lens is given as 36 mm horizontal full-frame equivalent. World metres
# already include the local frame rotation. Camera altitude is absolute mPD.
CAMERAS={
    'Statue Square':(_at(.4,180.,15.),_at(0.,20.,81.),24),
    'North masts':(_at(-38.,115.,45.),_at(0.,23.,87.),28),
    'Public plaza':(_at(-5.,30.65,6.15),_at(3.,1.8,10.2),25),
    'Bronze':(_at(10.,30.1,5.68),_at(13.8,26.6,5.30),42),
    'Daylight':(_at(3.,-8.4,6.92),_at(-.86,6.89,11.18),24),
}
def furnish_hsbc(details,b,v,f,meta):
    """Add clipped details only after the original LandsD mesh has been put.

    Returns build QA metadata or None outside the intended unrotated mesh.
    To preserve the open ground level, use plaza_grade on the DEM *before*
    constructing any ground patches or applying street and pavement marks.
    """
    if str(b.get('id',''))[:10] not in IDS:return None
    p=_relative(v)
    if not len(p):return None
    # Never attach hero fittings to a footprint extrusion, differently
    # oriented building, proxy, or a partial subset of this survey feature.
    if (len(p)<3500 or p[:,2].max()<174. or p[:,2].min()>5.90 or
        not (31.<p[:,0].max()<38.4 and -41.<p[:,0].min()<-32.0) or
        not (26.8<p[:,1].max()<30.1 and -36.5<p[:,1].min()<-26.35)):return None
    data=_face_data(p,np.asarray(f,dtype=np.int64).reshape(-1,3))
    tri,mid,n,lo,hi,area=data
    north=_wallmask(mid,n,lo,hi,FACES[0])
    if float(area[north].sum())<2100.:return None
    count=details.nf
    site=_Site(details,meta)
    surfaces=[_skin(site,data,row,i) for i,row in enumerate(FACES+SERVICES)]
    _suspension(site,data)
    _collars(site)
    _undercroft(site,data)
    _escalators(site)
    _west_lobby(site)
    return dict(id=str(b['id']),original_triangles=len(tri),extra_triangles=details.nf-count,
                glass_areas_m2=surfaces[:4],pod_areas_m2=surfaces[4:],suspension_z=list(TERRACE),
                escalator_centrelines=[[_at(*point) for point in pair] for pair in ESCALATORS],
                cameras=CAMERAS)
