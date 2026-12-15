"""Exchange Square bus concourse below the measured podium, Central.

The station is generated in a frame aligned with the concrete bearings, in
metres and mPD. 3432516118P20060312 remains a single unmodified survey mesh.
Cuts from features_v1.0.zip provide actual openings, shafts and sill lines.
The four main pier axes are fitted from those cuts. External tower footprints
stay in force. Edge finishes, ventilation, mechanical equipment, islands and
sign positions are interpreted details. No timetable or routing claims.

Context (no copied photography, logos or artwork):
https://commons.wikimedia.org/wiki/File:Central_(Exchange_Square)_Bus_Terminus_20250709.jpg
https://commons.wikimedia.org/wiki/File:Central_(Exchange_Square)_Bus_Terminus_11-03-2026.jpg
https://mobile.citybus.com.hk/pdf/E202601171a03.pdf
https://www.citybus.com.hk/tc/uploadedPressRelease/11440_09012019_x962_chi.pdf

Call furnish_exchange(world,marks,geo) in quays.dress AFTER interchange.
Use the existing survey instead of spawning OSM bridge piers in its interior.
In roads.line_mesh, after aa,bb=ml(x,y) add:
    if covered and -47.9<aa<47.3 and -97.8<bb<-86.4:floor=max(floor,10.817)
"""
from collections import Counter
from math import pi, cos, sin, hypot, atan2
import numpy as np
import shapely as S
from shapely.geometry import LineString, Point, Polygon, box, MultiPoint
from meshkit import table, angle, mxy, parts, triang
from survey3d import read3d, toaxis
from wayfinding import _Type, _Face, _bus_mark

PID = '3432516118'
LAYER = '27 交易廣場 / Exchange Square'
PSI = -.01557
ROT = angle + PSI
BASE = mxy(0.,-120.)
STREET = 3.963
KERB = 4.117
SOFFIT = 8.952
# s, lower t, upper t, island half-width. End positions preserve the
# exposed edges under the tapered podium. Widths leave a pair of 3.5+ m
# lanes and one slim boarding island in each of the four main gaps.
BAYS = (
    (-47.32, -4.51,22.34,2.246),
    (-36.64, -5.55,15.93,2.372),
    (-27.206,-15.64,17.98,3.044),
    (-19.515,-13.02,16.69,.987),
    (-11.824,-23.73,17.68,3.044),
    (-3.77,-19.46,16.48,1.077),
    (4.281,-24.15,17.57,3.044),
    (11.827,-21.22,16.72,.966),
    (19.38,-24.74,17.46,3.044),
    (27.53,-23.61,16.57,1.073),
    (35.894,-35.13,23.06,3.272),
)
# Clear slots taken between the actual end caps. The diagonal OSM path
# 1092047764 is a network link and locally intersects solid cores. Each
# crossing follows its nearest open passage, with a turn on the island.
PASS = (3.36,-4.46,-10.51,-10.51,-10.37,-13.69,-18.08,-18.08,-18.08,-21.3,-27.795)
table([
    ('ES_Beam','999689',.68,.054,0,1,'stone'),
    ('ES_Cove','73736f',.72,.054,0,1,'stone'),
    ('ES_Calcite','c1bfb0',.66,.073,0,1,'stone'),
    ('ES_Datum','494d4c',.49,.39),
    ('ES_Greige','878379',.594,.037,0,1,'tiles'),
    ('ES_Granite','b6b19e',.521,.057,0,1,'stone'),
    ('ES_Ash','6e6c65',.65,.042,0,1,'stone'),
    ('ES_Slab','656566',.61,.037,0,1,'asphalt'),
    ('ES_SlabB','5d5f61',.646,.034,0,1,'asphalt'),
    ('ES_Track','494c4e',.63,.02,0,1,'asphalt'),
    ('ES_Paint','dfdbbf',.541,.031,0,1,'roadpaint'),
    ('ES_Step','ddb033',.531,.133,0,1,'roadpaint'),
    ('ES_Brass','938254',.396,.423),
    ('ES_Nickel','a8b2b3',.295,.593),
    ('ES_Gunmetal','495155',.377,.507),
    ('ES_Vent','242d2b',.734,.167),
    ('ES_Fern','235449',.357,.415),
    ('ES_Honey','d69c22',.399,.286),
    ('ES_Saffron','ebb83a',.368,.288),
    ('ES_Navy','1e3751',.383,.334),
    ('ES_Ceramic','e7e5d7',.451,.17),
    ('ES_Exit','ab372e',.425,.264),
    ('ES_Aisle','c8dfd9',.243,.043,1.06),
    ('ES_Fluorescent','f0edd6',.24,.064,2.87),
    ('ES_Lens','efc495',.25,.082,1.52)
])


def xy(s,t):
    return (BASE[0]+s*cos(ROT)-t*sin(ROT),BASE[1]+s*sin(ROT)+t*cos(ROT))


def points(seq):
    return [[round(float(x),3),round(float(y),3)] for a,b in seq for x,y in [xy(a,b)]]


def _grid():
    raw=read3d(PID)
    if raw is None:
        raise ValueError('Missing detailed Exchange Square survey')
    v,f,_=raw
    v=toaxis(v)
    v[:,1]+=120.
    v[:,:2]=v[:,:2]@np.array(((cos(PSI),-sin(PSI)),(sin(PSI),cos(PSI))))
    return v[f]


def slice_edges(tri,z):
    # Intersect actual 3D edges. The open end of each z interval avoids
    # double counting shared horizontal edges on measured capitals.
    cut=tri[(tri[:,:,2].min(1)<z)&(tri[:,:,2].max(1)>=z)]
    a=cut
    b=np.roll(a,-1,axis=1)
    ids=(a[:,:,2]<z)!=(b[:,:,2]<z)
    p=a[ids]
    q=b[ids]
    hit=p[:,:2]+(q[:,:2]-p[:,:2])*((z-p[:,2])/(q[:,2]-p[:,2]))[:,None]
    lines=hit.reshape((-1,2,2))
    return lines[np.linalg.norm(lines[:,0]-lines[:,1],axis=1)>.0001]


def _section(edges):
    # Bodies and open wall returns are handled separately. Preserve open
    # runs as thin strips rather than drawing artificial chords across doors.
    merged=S.union_all(S.linestrings(edges),grid_size=.002)
    rings=S.polygonize(S.get_parts(merged))
    fill=[p for p in parts(rings) if p.area>.003]
    return S.union_all([*fill,merged.buffer(.034,quad_segs=2)])


def _bearing(edges,x,y,dx,dy):
    """Use only samples within the nominated support. No rectangular substitute."""
    q=edges.reshape((-1,2))
    near=q[(np.abs(q[:,0]-x)<dx)&(np.abs(q[:,1]-y)<dy)]
    if len(near)<3:
        return None
    g=MultiPoint(near).convex_hull
    if g.geom_type!='Polygon' or g.area<1.5:
        return None
    return g.simplify(.002,preserve_topology=True)


def _groups(cuts):
    # Approximate windows identify measured members, not member dimensions.
    found=[]
    for i in (0,1,2,4,6,8,10):
        x=BAYS[i][0]
        if i==0:
            slots=[(-1.,2.63),(7.96,2.87),(17.83,3.48)]
        elif i==1:
            slots=[(2.57,6.18)]
        elif i==10:
            slots=[(-32.31,2.48),(-22.28,2.85),(-12.68,3.6),
                   (-2.43,3.62),(7.76,3.57),(18.28,4.08)]
        else:
            slots=([(-21.63,1.81),(-13.87,2.44)] if i>2 else [(-13.58,1.78)])
            slots+=[(-6.26,2.99),(2.646,2.93),(11.35,2.76)]
        for j,(y,dy) in enumerate(slots):
            sections=[_bearing(cuts[z],x,y,2.73,dy) for z in (4.17,5.536,7.65,8.37)]
            if any(g is None for g in sections):
                continue
            if max(g.bounds[2]-g.bounds[0] for g in sections)>5.2:
                continue
            found.append((i,j,sections))
    # The front geometry is entirely selected by slice. If the data source
    # changes, refuse to hallucinate a line of supports.
    if len(found)<25:
        raise ValueError('Exchange Square bearing extraction changed: '+str(len(found)))
    return found


class Site:
    def __init__(self,world,marks):
        self.world=world
        self.marks=marks
        self.stats=Counter()
        self.start=world.nf
        tri=_grid()
        cuts={z:slice_edges(tri,z) for z in (4.17,5.536,6.31,7.65,8.37)}
        self.stats['segmentsAtChest']=len(cuts[5.536])
        self.edgecut=cuts[5.536]
        self.groups=_groups(cuts)
        self.stats['surveySupports']=len(self.groups)
        self.fixed=S.union_all([_section(cuts[z]) for z in (4.17,5.536,6.31)]).simplify(.019)
        # Keep the actual surveyed underside as the ceiling. Find its limits
        # for girders and light housings instead of stamping a second slab.
        under=tri[np.all(np.abs(tri[:,:,2]-SOFFIT)<.008,axis=1)]
        self.soffit=S.union_all(S.polygons(under[:,:,:2]),grid_size=.005).buffer(0)
        if self.soffit.area<4400.:
            raise ValueError('Unexpected Exchange Square soffit elevation')
        self.deck=[]
        self.bus=[]
        self.no_fittings=[]
        self.placed=[]
        self.controls=[]
        for i,((x,lo,hi,r),t) in enumerate(zip(BAYS,PASS)):
            rad=min(.835,r*.80)
            bed=box(x-r+rad,lo+rad,x+r-rad,hi-rad).buffer(rad,quad_segs=5)
            self.deck.append(bed)
            self.no_fittings.append(box(x-r-.08,t-1.062,x+r+.08,t+1.062))
            if i==len(BAYS)-1:
                continue
            right,low,high,wr=BAYS[i+1]
            a=x+r
            b=right-wr
            h=min(hi,high)-.72
            l=max(lo,low)+.72
            corridor=box(a+.137,l,b-.137,h)
            if b-a<3.41 or self.fixed.intersection(corridor).area>.014:
                raise ValueError('Bus clearance conflicts with measured bearing at lane '+str(i))
            self.bus.append((a,b,l,h))
            self.controls.append([i,round(b-a,3),points([((a+b)/2,h),((a+b)/2,l)])])
        self.crossings=S.union_all(self.no_fittings)
        self.road=S.union_all([box(a,l,b,h) for a,b,l,h in self.bus])
        self.font=None

    def mesh(self,name,x=0.,y=0.,rot=0.,**meta):
        return self.world.mesh('Exchange Square · '+name,LAYER,(*xy(x,y),0.),ROT+rot,csuid=PID,**meta)

    def collision(self):
        # nav.network understands polygon solids, individual oriented obstacles
        # and raised paths. Replace only this podium's 2D catch-all footprint.
        masks=self.marks.setdefault('newWalls',[])
        old=len(masks)
        envelope=self.fixed.buffer(.157,quad_segs=2,join_style=2,mitre_limit=1.75).simplify(.023)
        for g in parts(envelope):
            if not g.interiors:
                masks.append(points(list(g.exterior.coords)[:-1]))
                continue
            # newWalls has no hole protocol. Triangulate polygons with holes.
            v,f=triang(g)
            if v is not None:
                for face in f:
                    masks.append(points(v[face]))
        self.stats['collisionRings']=len(masks)-old
        assert self.stats['collisionRings']>35
        por=self.marks.setdefault('porous',[])
        if PID not in por:
            por.append(PID)
        for g in self.deck:
            self.marks['paths'].append([points(list(g.exterior.coords)[:-1])])
        self.stats['raisedIslands']=len(self.deck)

    def reserve(self,i,x,y,w,d):
        # Ground attachments have a real footprint. Keep at least one
        # uninterrupted shoulder on every island and all surveyed cross slots.
        b=box(x-w/2,y-d/2,x+w/2,y+d/2)
        if not self.deck[i].covers(b.buffer(.051,quad_segs=2)):
            return False
        if (b.intersects(self.crossings) or b.intersects(self.road) or
            self.fixed.distance(b)<.14 or any(b.distance(p)<.213 for p in self.placed)):
            return False
        self.placed.append(b)
        self.marks['obstacles'].append([*xy(x,y),w/2,d/2,ROT])
        self.stats['fittings']=len(self.placed)
        return True


def _collar_mesh(mesh,cuts,cap):
    """Follow the actual chamfers and curved noses. Interpolate section
    half-planes along a common radial fan so the last row's taper survives."""
    p0=cuts[1].centroid
    origin=np.array([p0.x,p0.y])
    profile=[]
    sections=[]
    samples=[2*pi*i/18. for i in range(18)]
    for g in cuts:
        a=np.asarray(S.orient_polygons(g).exterior.coords)[:-1]-origin
        e=np.roll(a,-1,axis=0)-a
        n=np.column_stack((e[:,1],-e[:,0]))
        n=n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1.e-8)
        h=np.sum(n*a,axis=1)
        if h.min()<=.001:
            return
        sections.append((n,h))
        samples.extend((np.arctan2(a[:,1],a[:,0])%(2*pi)).tolist())
    angles=[]
    for a in sorted(samples):
        if not angles or a-angles[-1]>.0018:
            angles.append(a)
    if angles[-1]-angles[0]>2*pi-.0018:
        angles.pop()
    ray=np.column_stack([np.cos(angles),np.sin(angles)])
    zcut=[4.17,5.536,7.65,8.37]
    def ring(z,b):
        dist=[]
        for n,h in sections:
            dist.append(np.min((h+b)[None,:]/np.maximum(ray@n.T,1.e-7),axis=1))
        i=0 if z<zcut[1] else (1 if z<zcut[2] else 2)
        t=max(0.,min(1.,(z-zcut[i])/(zcut[i+1]-zcut[i])))
        d=(1.-t)*dist[i]+t*dist[i+1]
        return np.column_stack([origin+ray*d[:,None],np.full(len(ray),z)])
    # Total outward projection at pedestrian height remains below 95 mm.
    profile=[
        (4.083,.086,'ES_Cove'),(4.532,.086,'ES_Ash'),
        (4.562,.062,'ES_Ash'),(4.591,.062,'ES_Datum'),
        (4.607,.033,'ES_Datum'),(4.633,.033,'ES_Cove'),
        (4.648,.056,'ES_Calcite'),(5.536,.056,'ES_Calcite'),
        (6.673,.056,'ES_Calcite'),(6.681,.031,'ES_Datum'),
        (6.716,.031,'ES_Datum'),(6.732,.051,'ES_Beam'),
        (7.491,.051,'ES_Beam'),(7.627,.134,'ES_Cove'),
        (7.696,.137,'ES_Cove'),(7.713,.099,'ES_Datum'),
        (7.752,.099,'ES_Cove'),(8.234,cap*.71,'ES_Beam'),
        (8.422,cap,'ES_Beam'),(8.504,cap,'ES_Cove'),
        (8.517,cap-.081,'ES_Datum'),(8.579,cap-.081,'ES_Cove'),
        (8.671,cap+.026,'ES_Beam'),(8.937,cap+.026,'ES_Beam')]
    n=len(ray)
    v=[]
    f=[]
    tags=[]
    for j,(z,b,mat) in enumerate(profile):
        v.extend(ring(z,b))
        if not j:
            continue
        for i in range(n):
            a=(j-1)*n+i
            d=(j-1)*n+(i+1)%n
            f.extend(((a,d,a+n),(a+n,d,d+n)))
            tags.extend([mat,mat])
    mesh.add(v,f,tags)


def _pedestals(site):
    for i,j,sects in site.groups:
        m=site.mesh('Structural finish %02d.%02d'%(i,j),surveySection=True)
        _collar_mesh(m,sects,.292 if i==10 else .481)
        a,b,c,d=sects[1].bounds
        y=(b+d)/2
        if i in (2,4,6,8) and d-b>3.7:
            # Steel corner protectors end before each nosed return.
            for side in (-1,1):
                x=(c if side>0 else a)+side*.079
                t=y-.416 if d>11 else y
                for u in (-.86,.86):
                    m.box((x,t+u,4.896),(.032,.184,1.376),'ES_Gunmetal')
                    for k in range(3):
                        m.box((x+.019*side,t+u,4.464+.351*k),(.012,.181,.122),'ES_Step')
                if side!=(1 if j%2 else -1):
                    continue
                # Recessed louvred panel with an independent surround.
                m.box((x,t,5.485),(.042,1.212,1.312),'ES_Gunmetal')
                m.box((x+.026*side,t,5.485),(.017,1.137,1.225),'ES_Vent')
                for h in range(17):
                    m.box((x+.043*side,t,4.927+h*.07),(.042,1.106,.032),'ES_Nickel',pitch=.284*side)
                for u in (-.483,.483):
                    for z in (4.872,6.077):
                        m.pipe((x+.023*side,t+u,z),(x+.041*side,t+u,z),.018,'Steel',6)
        m.done()
    # The measured cylindrical edge piers at the carriageway have a smaller
    # footprint and a different rhythm from the interior blade supports.
    cut=site.edgecut
    for j,(x,y) in enumerate([(-47.72,-16.23),(-39.23,-19.25),(-31.49,-22.03),
                               (-22.39,-25.41),(-13.61,-28.75),(-5.74,-31.67),
                               (2.61,-34.89),(11.15,-37.09),(21.9,-39.76)]):
        shell=cut.reshape((-1,2))
        q=shell[(np.abs(shell[:,0]-x)<.51)&(np.abs(shell[:,1]-y)<.51)]
        if len(q)<12:
            continue
        hull=MultiPoint(q).convex_hull
        if not .48<hull.area<.66:
            continue
        x,y=hull.centroid.coords[0]
        m=site.mesh('Exit apron sleeves %02d'%j)
        for z,h,r,w,k in [(3.92,.58,.506,.506,'ES_Ash'),
                          (4.491,.19,.508,.45,'ES_Gunmetal'),
                          (4.68,.038,.459,.456,'ES_Step'),
                          (7.665,.153,.452,.487,'ES_Cove'),
                          (7.816,.566,.486,.695,'ES_Calcite'),
                          (8.381,.128,.696,.696,'ES_Datum'),
                          (8.509,.414,.699,.809,'ES_Beam')]:
            m.pipe((x,y,z),(x,y,z+h),r,k,18,w,cap=False)
        m.done()
        site.stats['edgeSleeves']+=1


def _island(site,i):
    g=site.deck[i]
    x,lo,hi,r=BAYS[i]
    m=site.mesh('Boarding island %02d'%i)
    inner=g.buffer(-.187,quad_segs=4)
    m.extrude(g,3.884,4.076,'ES_Ash','ES_Datum',False)
    m.extrude(g.difference(inner),4.073,KERB,'ES_Cove','ES_Granite',False)
    m.panel(inner,KERB,'ES_Greige')
    # Vertical kerb returns, bed joints and warning course remain separate.
    rim=g.exterior
    count=max(1,round(rim.length/1.152))
    for j in range(count):
        s=rim.length*(j+.5)/count
        p=rim.interpolate(s)
        q=inner.exterior.interpolate(inner.exterior.project(p))
        m.bar((p.x,p.y,4.122),(q.x,q.y,4.122),.017,.009,'ES_Ash')
    for y in np.arange(lo+.994,hi-.91,1.273):
        m.box((x,y,KERB+.003),(2*r-.398,.011,.006),'ES_Ash')
    for side in (-1,1):
        q=x+side*(r-.232)
        # Edge clearance at queue breaks.
        for a,b in ((lo+.886,PASS[i]-1.093),(PASS[i]+1.093,hi-.885)):
            if b-a<.262:
                continue
            m.box((q,(a+b)*.5,KERB+.006),(.081,b-a,.011),'ES_Step')
            if r<1.2:
                continue
            for v in (0,.063,.126):
                m.box((q-side*(.111+v),(a+b)*.5,KERB+.008),(.025,b-a-.006,.014),'ES_Brass')
        for h in np.arange(lo+1.38,hi-1.09,3.395):
            if abs(h-PASS[i])<1.3:
                continue
            z=STREET+.014
            xg=x+side*(r+.129)
            m.box((xg,h,z),(.185,.539,.021),'ES_Gunmetal')
            for slot in range(8):
                m.box((xg,h-.219+.062*slot,z+.014),(.139,.034,.012),'ES_Vent')
    # Tactile tiles lead all the way through the openings.
    mid=PASS[i]
    for dx in np.arange(-r+.355,r-.226,.292):
        if not inner.contains(Point(x+dx,mid)):
            continue
        m.box((x+dx,mid,KERB+.012),(.278,.278,.018),'ES_Step')
        for v in (-.081,0,.081):
            m.box((x+dx,mid+v,KERB+.027),(.225,.022,.016),'ES_Brass')
    m.done()


def _pavement(site):
    # A thin continuous concrete wearing course masks the OSM graphic
    # centrelines but never modifies the original routing data.
    area=Polygon([(-50.27,-11.21),(-50.27,25.62),(-39.1,28.49),(39.78,29.82),
                  (43.38,24.32),(43.38,-36.87),(21.186,-34.562),(-2.02,-27.97),
                  (-13.81,-25.62),(-28.47,-19.69)])
    bare=area.difference(S.union_all(site.deck))
    m=site.mesh('Cast pavement and slab joints')
    m.panel(bare,STREET,'ES_SlabB')
    for n in range(12):
        t=-32.737+5.403*n
        for g in S.get_parts(LineString([(-50.3,t),(43.5,t)]).intersection(bare)):
            if g.geom_type=='LineString' and g.length>.201:
                m.bar((*g.coords[0],STREET+.003),(*g.coords[-1],STREET+.003),.026,.005,'ES_Track')
    m.done()
    for i in range(len(site.deck)):
        _island(site,i)
    for i,(a,b,l,h) in enumerate(site.bus):
        m=site.mesh('Bay paving and turn %02d'%i)
        x=(a+b)*.5
        for side in (-1,1):
            p=x+.867*side
            m.box((p,(h+l)*.5,STREET+.002),(.282,h-l,.003),'ES_Track')
            m.box((p+.219*side,(h+l)*.5,STREET+.002),(.11,h-l,.003),'ES_Slab')
            for t in np.arange(l+.93,h,.951):
                m.box((x+side*(.5*(b-a)-.291),t-.32,STREET+.007),(.064,.536,.009),'ES_Paint')
        # A real path through the measured wall gaps. Stripe alignment changes
        # on each successive island rather than running through a pier.
        y0,y1=PASS[i:i+2]
        k=max(3,round((b-a)/.574))
        for j in range(k):
            u=(j+.5)/k
            t=(1.-u)*y0+u*y1
            xx=a+u*(b-a)
            m.box((xx,t,STREET+.012),(.58*(b-a)/k,1.82,.011),'ES_Paint')
        site.stats['crossings']+=1
        if h-l>12:
            t=h-3.74
            for q in (-1,1):
                m.bar((x,t,STREET+.012),(x+.51*q,t+.812,STREET+.012),.185,.009,'ES_Paint')
            m.box((x,t+1.279,STREET+.009),(.169,1.374,.008),'ES_Paint')
        m.done()


def _trunk(m,site,x,lo,hi,side,seed):
    """Rolled steel sections with rolled collars, suspension, opposed slot
    diffusers and a two-piece inspection hatch. All pipework is over islands."""
    lead=hi-lo
    bays=max(1,round(lead/3.289))
    radius=.308 if side>0 else .241
    z=7.982 if side>0 else 8.074
    if not site.soffit.buffer(.022).covers(LineString([(x,lo),(x,hi)])):
        return
    for j in range(bays):
        a=lo+lead*j/bays
        b=lo+lead*(j+1)/bays
        y=.5*(a+b)
        m.pipe((x,a,z),(x,b,z),radius,'ES_Honey' if (j+seed)%4 else 'ES_Saffron',14,cap=False)
        m.pipe((x,a-.024,z),(x,a+.024,z),radius+.026,'ES_Brass',14)
        m.pipe((x,y-.036,z),(x,y+.036,z),radius+.015,'ES_Gunmetal',14,cap=False)
        for u in (-1,1):
            a0=x+u*(radius+.043)
            m.bar((a0,y,z-.086),(a0,y,SOFFIT-.043),.029,.033,'ES_Gunmetal')
            m.box((a0,y,SOFFIT-.063),(.111,.219,.099),'ES_Nickel')
        m.box((x,y,z-.058),(2*radius+.146,.091,.065),'ES_Brass')
        if j%2==(seed%2):
            # The rectangular throat intersects the round pipe, with the
            # diffuser vanes projecting clear of both surfaces.
            face=x+side*(radius+.049)
            m.box((x+side*(radius-.052),y-.657,z),(.212,.977,.316),'ES_Honey')
            m.box((face,y-.657,z),(.038,.903,.274),'ES_Vent')
            for k in range(5):
                m.box((face+side*.027,y-.657,z-.104+.051*k),(.051,.871,.024),
                      'ES_Brass' if k<4 else 'ES_Saffron',pitch=.392*side)
        else:
            m.box((x,y+.722,z-radius-.025),(.24,.508,.106),'ES_Honey')
            m.box((x,y+.722,z-radius-.082),(.19,.465,.017),'ES_Brass')
    for k,y in enumerate((lo,hi)):
        d=-1 if k==0 else 1
        # Rectangular silencer box, with a short riser into the slab.
        m.box((x,y+d*.134,z),(.691,.292,.691),'ES_Honey')
        m.box((x,y+d*.133,(z+SOFFIT)/2),(.536,.263,SOFFIT-z-.037),'ES_Saffron')
        m.box((x,y+d*.121,SOFFIT-.066),(.646,.403,.101),'ES_Gunmetal')
        m.box((x,y+d*.289,z),(.535,.031,.491),'ES_Vent')
        for t in range(6):
            m.box((x,y+d*.316,z-.189+t*.077),(.502,.068,.038),'ES_Brass',roll=-.477)
    site.stats['ductSections']+=bays
    site.stats['ductLengthCm']+=round(lead*100)


def _light(m,x,y,z,yaw=False,warm=False):
    # Fixings, dark recessed channel and twin linear tubes, not a glowing box.
    a=pi/2 if yaw else 0.
    def place(dx,dy,z):
        return (x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),z)
    m.box((x,y,z+.095),(.357,1.575,.112),'ES_Nickel',a)
    m.box((x,y,z+.026),(.301,1.471,.055),'ES_Vent',a)
    for side in (-1,1):
        x0=side*.071
        m.pipe(place(x0,-.68,z-.014),place(x0,.68,z-.014),.034,
               'ES_Fluorescent' if warm else 'ES_Aisle',6)
        m.box(place(0,side*.713,z-.018),(.319,.067,.064),'ES_Ceramic',a)
        m.box(place(side*.16,0,z-.003),(.036,1.47,.09),'ES_Gunmetal',a)


def _overhead(site):
    for j,i in enumerate((2,4,6,8)):
        x,lo,hi,r=BAYS[i]
        m=site.mesh('Supply and return %02d'%j)
        for side in (-1,1):
            _trunk(m,site,x+side*2.468,lo+.86,hi-.793,side,i//2)
        for y in np.arange(lo+1.33,hi-.72,4.73):
            for side in (-1,1):
                u=x+side*2.008
                m.box((u,y,8.699),(.195,.136,.422),'ES_Gunmetal')
                m.box((u,y,8.515),(.231,.637,.074),'ES_Nickel')
        m.done()
    # A clear centre for high vehicles. Box ribs span the slab from capital
    # to capital. The lowest part over a lane remains at 8.57 mPD or higher.
    for i,(a,b,l,h) in enumerate(site.bus):
        m=site.mesh('Concrete ribs and lamp trays %02d'%i)
        mid=(a+b)*.5
        u=mid-.241
        for t in np.arange(-21.635,18.05,8.674):
            if t<l-.55 or t>h:
                continue
            x0=a-BAYS[i][3]+.07
            x1=b+BAYS[i+1][3]-.07
            # Stop the real crossheads at a longitudinal girder; no duplicate
            # overlapping beams between adjacent lanes.
            bridge=LineString([(x0,t),(x1,t)]).intersection(site.soffit)
            for seg in S.get_parts(bridge):
                if seg.geom_type!='LineString' or seg.length<.39:
                    continue
                p,q=seg.coords[0][0],seg.coords[-1][0]
                width=abs(q-p)
                m.box(((p+q)/2,t,8.799),(width,.553,.302),'ES_Beam')
                m.box(((p+q)/2,t,8.64),(width-.029,.487,.035),'ES_Cove')
                for off in (-.244,.244):
                    m.box(((p+q)/2,t+off,8.636),(width-.048,.023,.027),'ES_Ash')
        # Parallel cable ways and shadow lines.
        for t in (-.57,.38):
            m.box((u+t,(l+h)/2,8.893),(.103,h-l,.101),'ES_Cove')
        for j,t in enumerate(np.arange(-19.58,16.,4.337)):
            if t<l+1. or t>h-1.:
                continue
            x=mid+(.54 if i%2 else -.54)
            if site.soffit.covers(box(x-.17,t-.819,x+.17,t+.819)):
                m.box((x,t,8.867),(.257,1.48,.118),'ES_Cove')
                _light(m,x,t,8.709,False,(i+j)%4==0)
                site.stats['overheadLamps']+=1
        m.done()
    # The front aisle sits west of Exchange Square's core. Use actual ceilings
    # as a mask and retain the irregular notches where they step upwards.
    for j,y in enumerate((20.03,24.77,27.83)):
        m=site.mesh('Concourse soffit %02d'%j)
        for s in S.get_parts(site.soffit.intersection(LineString([(-44.8,y),(42.3,y)]))):
            if s.geom_type!='LineString' or s.length<1.1:
                continue
            lo,hi=sorted([s.coords[0][0],s.coords[-1][0]])
            m.box(((hi+lo)/2,y,8.811),(hi-lo,.49,.253),'ES_Beam')
            m.box(((hi+lo)/2,y,8.666),(hi-lo,.457,.052),'ES_Cove')
            for t in np.arange(lo+1.59,hi-1.,4.839):
                if not site.soffit.contains(Point(t,y-.812)):
                    continue
                _light(m,t,y-.812,8.766,True,(j+1)%2==0)
                site.stats['overheadLamps']+=1
        m.done()


def _rail(site,m,i,x,a,b):
    if b-a<.77 or not site.reserve(i,x,.5*(a+b),.184,b-a+.119):
        return
    n=max(1,round((b-a)/1.426))
    for j in range(n+1):
        y=a+(b-a)*j/n
        m.pipe((x,y,KERB),(x,y,KERB+1.045),.034,'ES_Nickel',8)
        m.pipe((x,y,KERB+.008),(x,y,KERB+.057),.081,'ES_Gunmetal',8)
        if j in (0,n):
            m.pipe((x,y,KERB+.819),(x,y,KERB+.891),.037,'ES_Step',8)
    for z,r in ((.298,.022),(.689,.023),(1.052,.039)):
        m.pipe((x,a-.021,KERB+z),(x,b+.021,KERB+z),r,'ES_Nickel',8)
    site.stats['queueRails']+=1


def _bench(site,m,i,x,y):
    if not site.reserve(i,x,y,.483,1.836):
        return
    for z in (-.624,.624):
        m.box((x,y+z,KERB+.224),(.172,.106,.448),'ES_Gunmetal')
        m.box((x,y+z,KERB+.062),(.397,.152,.122),'ES_Nickel')
        m.box((x,y+z,KERB+.404),(.431,.104,.073),'ES_Gunmetal')
    for j in range(6):
        m.box((x-.195+.078*j,y,KERB+.468),(.061,1.784,.055),'ES_Nickel')
    for j in (-1,1):
        m.pipe((x-.173,y+.31*j,KERB+.489),(x-.173,y+.31*j,KERB+.669),.021,'ES_Gunmetal',7)
        m.pipe((x-.173,y+.31*j,KERB+.669),(x+.165,y+.31*j,KERB+.669),.021,'ES_Gunmetal',7)
        m.pipe((x+.165,y+.31*j,KERB+.489),(x+.165,y+.31*j,KERB+.669),.021,'ES_Gunmetal',7)
    site.stats['waitingSeats']+=3


def _flag(site,i):
    x,l,h,r=BAYS[i]
    # These are art-directed bay identifiers. No route number is attached to
    # a guessed bay in a timetable that can change independently of the fabric.
    letter='ABCDEFGHIJK'[i]
    colour=('ES_Navy','ES_Fern','ES_Navy','ES_Navy','ES_Exit')[i%5]
    t=h-(.24 if i==10 else 1.08)
    head=8.551 if i==0 else SOFFIT
    x+=-.27 if i==10 else 0.
    w=1.691 if r<1.3 else 2.036
    m=site.mesh('Boarding blade '+letter,x,t)
    for side in (-1,1):
        a=w*side*.307
        m.pipe((a,0,7.386),(a,0,head-.022),.037,'ES_Nickel',8)
        m.box((a,0,head-.05),(.197,.27,.116),'ES_Cove')
        m.box((a,0,7.469),(.177,.21,.071),'ES_Gunmetal')
    m.box((0.,0.,7.066),(w,.196,.744),'ES_Gunmetal')
    m.box((0.,0.,6.691),(w-.109,.123,.027),'ES_Aisle')
    for direction in (1,-1):
        sign=_Face(m,site.font,-direction*.099,direction)
        sign.plate(0,7.066,w-.041,.707,colour)
        a=-.5*w+.369
        sign.plate(a,7.062,.591,.602,'ES_Ceramic',.006)
        sign.line(letter,a,7.071,.424,.406,colour,.023,.011)
        tx=.319
        if direction<0:
            sign.line('候車處',tx,7.195,.185,w-.889,'ES_Ceramic',.1,.009)
            sign.line('BOARDING',tx,6.959,.097,w-.878,'ES_Ceramic',.024,.009)
        else:
            sign.line('中環',tx,7.196,.199,w-.911,'ES_Ceramic',.091,.009)
            sign.line('CENTRAL',tx,6.957,.115,w-.896,'ES_Ceramic',.03,.009)
    m.done()
    site.stats['baySigns']+=1


def _kiosk(site,i):
    x,lo,hi,r=BAYS[i]
    y=hi-1.705
    # A slim printed service card under the overhead blade. Leave the two
    # passage edges available to pedestrians.
    if r<1.8 or not site.reserve(i,x,y,.852,.196):
        return
    m=site.mesh('Passenger information %02d'%i,x,y)
    for a in (-.332,.332):
        m.box((a,0,5.268),(.074,.098,2.312),'ES_Gunmetal')
        m.box((a,0,4.168),(.132,.167,.099),'ES_Nickel')
    m.box((0,0,5.687),(.794,.117,1.329),'ES_Fern')
    m.box((0,0,5.589),(.724,.145,1.081),'ES_Gunmetal')
    f=_Face(m,site.font,.0735,-1)
    f.plate(0,5.586,.684,1.031,'ES_Ceramic')
    f.plate(0,6.014,.649,.149,'ES_Navy',.005)
    f.line('乘車資訊',0,6.015,.074,.54,'ES_Ceramic',.081,.011)
    f.line('INFORMATION',0,5.882,.044,.554,'ES_Fern',.02,.009)
    # Graphic hierarchy at distance. Distinct route colours and line symbols.
    for j in range(6):
        z=5.77-j*.121
        colour=('ES_Fern','ES_Navy','ES_Exit')[(i+j//2)%3]
        f.plate(-.221,z,.136,.071,colour,.007)
        f.plate(.048,z+.017,.326,.019,'ES_Datum',.006)
        f.plate(.018,z-.013,.268,.009,'ES_Datum',.006)
        f.plate(.272,z,.033,.034,'ES_Gunmetal',.006)
    for s in (-1,1):
        m.box((s*.366,.076,5.503),(.022,.027,.088),'ES_Nickel')
    m.done()
    site.stats['serviceCards']+=1


def _fittings(site):
    for i,(x,lo,hi,r) in enumerate(BAYS):
        _flag(site,i)
        _kiosk(site,i)
        m=site.mesh('Queue furniture %02d'%i)
        if r<1.4:
            # Slim islands have only one barrier and a continuous bypass.
            x0=x+(.66 if i in (5,9) else -.61)
            for a,b in ((lo+.95,PASS[i]-1.317),(PASS[i]+1.253,1.26),
                        (3.78,9.47),(11.23,hi-1.22)):
                if a<b:
                    _rail(site,m,i,x0,a,b)
        else:
            if i in (2,4,6,8):
                _bench(site,m,i,x,7.11)
                _bench(site,m,i,x,-1.742)
                if i>2:
                    _bench(site,m,i,x,-10.29)
            # No continuous guard across an approaching bus door.
            for side in (-1,1):
                x0=x+side*(r-.311)
                for a,b in ((lo+.879,PASS[i]-1.39),(PASS[i]+1.35,-1.948),(1.881,5.694),(10.293,hi-2.834)):
                    if b-a>.877:
                        _rail(site,m,i,x0,a,b)
        m.done()


def _street(site):
    # The broad opening between the front service chambers leads to Harbour
    # View Street. The guard returns stop well before its clear approach.
    apron=box(-10.315,29.341,.707,35.864).buffer(.236,quad_segs=3)
    apron=apron.difference(site.fixed.buffer(.148,quad_segs=2))
    m=site.mesh('Harbour View St · pedestrian apron')
    m.extrude(apron,3.889,KERB,'ES_Ash','ES_Greige',False)
    for g in parts(apron):
        site.marks['paths'].append([points(list(r.coords)[:-1]) for r in [g.exterior,*g.interiors]])
    for k in range(6):
        x=-4.993+.098*k
        m.box((x,32.608,4.129),(.043,6.83,.017),'ES_Step')
    for j in range(14):
        m.box((-4.738,19.068+j*.724,3.981),(1.957,.416,.013),'ES_Paint')
    for x in (-8.73,-6.367,-3.12,-.745):
        post=Point(x,35.281).buffer(.36)
        if not apron.covers(post):
            continue
        m.pipe((x,35.281,4.075),(x,35.281,5.069),.096,'ES_Nickel',10)
        m.pipe((x,35.281,4.803),(x,35.281,4.896),.103,'ES_Step',10)
        m.pipe((x,35.281,5.064),(x,35.281,5.118),.103,'ES_Gunmetal',10,.066)
        site.marks['obstacles'].append([*xy(x,35.281),.109,.109,ROT,'circle'])
        site.stats['streetBollards']+=1
    m.done()
    m=site.mesh('Harbour View St · entrance blade',-4.743,33.877)
    # The entrance returns to the higher measured soffit (10.261 mPD).
    for x in (-2.364,2.364):
        m.box((x,0,8.863),(.097,.161,2.751),'ES_Gunmetal')
        m.box((x,0,10.207),(.334,.328,.132),'ES_Nickel')
    m.box((0,0,7.097),(5.957,.291,.927),'ES_Gunmetal')
    for side in (-1,1):
        f=_Face(m,site.font,-.146*side,side)
        f.plate(0,7.1,5.879,.853,'ES_Navy' if side<0 else 'ES_Fern')
        _bus_mark(f,-2.391,7.099,.598,'ES_Ceramic','ES_Navy' if side<0 else 'ES_Fern')
        f.plate(-1.889,7.101,.021,.708,'ES_Nickel',.008)
        cn,en=('中環（交易廣場）巴士總站','Central (Exchange Square) Bus Terminus') if side<0 else ('港景街出口','Harbour View Street')
        f.line(cn,.47,7.244,.292,4.24,'ES_Ceramic',.107,.009)
        f.line(en,.47,6.921,.161,4.241,'ES_Ceramic',.018,.008)
    m.done()


def _review(site,geo):
    conflicts=[]
    for kind,width,lift,_,pts,way in geo:
        if kind!='service' or lift>.9 or len(pts)<2:
            continue
        path=np.asarray(pts,dtype=float)[:,:2]-np.asarray(BASE[:2])
        path=path@np.array(((cos(ROT),-sin(ROT)),(sin(ROT),cos(ROT))))
        if (path[:,0].min()>44. or path[:,0].max()<-50. or
            path[:,1].max()<-36. or path[:,1].min()>30.):
            continue
        s=LineString(path).intersection(box(-50.27,-36.,44.,30.))
        if not s.is_empty and site.fixed.intersection(s).length>.22:
            conflicts.append(int(way))
    site.stats['surveyRouteConflicts']=len(set(conflicts))
    site.stats['clearLanes']=len(site.bus)
    site.stats['minWidthMM']=round(min(b-a for a,b,l,h in site.bus)*1000)
    site.stats['triangles']=site.world.nf-site.start
    # Existing domain and traffic are deliberately untouched. Consumers may
    # use these surveyed-gap axes for future station-only vehicle movement.
    site.marks['exchange']={
        'csuid':PID, 'cutZ':[4.17,5.536,6.31], 'slab':SOFFIT,
        'measured':'Wall and pier sections; slab underside',
        'inferred':'Boarding islands, internal axes, section finishes, signs and MEP',
        'axisFormat':['index','kerbWidthM','xyGroundCentreline'],
        'axes':site.controls,
        'crossings':points([(x,y) for (x,_,_,_),y in zip(BAYS,PASS)]),
        'sourceServiceConflicts':sorted(set(conflicts)),
        'stats':dict(site.stats)}
    print('EXCHANGE',dict(site.stats),flush=True)


def furnish_exchange(world,marks,geo):
    """One quays.dress call, after the public piers and current interchange."""
    site=Site(world,marks)
    site.collision()
    _pavement(site)
    _pedestals(site)
    _overhead(site)
    site.font=_Type()
    try:
        _fittings(site)
        _street(site)
    finally:
        site.font.close()
    _review(site,geo)
    return dict(site.stats)
