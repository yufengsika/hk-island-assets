"""HK.07 / Admiralty street-level interchange, in the district's map frame.

The Lippo and east entrances, guide rail alignments, slabs and lifts already
belong to island. This pass is confined to their exterior arrival court.
"""
from math import atan2, ceil, cos, floor, hypot, pi, sin
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
from island import Site, cut, LIPPO_1, LIPPO_2


def _materials(s):
    for k,c,m,r in (
        ('paver','aeaca1',.043,.59), ('mist','a4abab',.045,.55),
        ('buff','baae9c',.034,.56), ('dust','959995',.062,.58),
        ('silver','acb8b7',.822,.27), ('aluminium','c2c8bc',.75,.295),
        ('bronze','967554',.693,.33), ('dark','24343b',.54,.386),
        ('shadow','1f3033',.22,.81), ('kerb','908f86',.052,.645),
        ('joint','545d60',.093,.67), ('lava','434d4d',.138,.647),
        ('asphalt','394347',.053,.74), ('macadam','44494a',.058,.673),
        ('bus','903c33',.074,.647), ('bay','475454',.061,.622),
        ('lines','e9dec3',.017,.461), ('amber','efb63c',.04,.447),
        ('rust','9e463b',.452,.367), ('red','c44736',.387,.339),
        ('blue','254b58',.42,.322), ('rail','53616a',.716,.415),
        ('pewter','88908c',.71,.461), ('aqua','177772',.391,.386),
        ('jade','195854',.42,.321), ('white','e5e2d6',.158,.41),
        ('rubber','18212a',.085,.635), ('solar','284651',.31,.223),
        ('oak','9b6343',.047,.439), ('teak','b9804e',.039,.46),
        ('soil','453b30',.023,.83), ('lawn','55784b',.025,.78),
        ('leaf','417444',.025,.699), ('new','809840',.02,.684),
        ('myrtle','2e5944',.022,.743), ('salvia','ab4432',.09,.513),
        ('clay','ad724e',.05,.62), ('paint','53676e',.102,.65),
    ):
        s.mat('ad_'+k,'#'+c,metal=m,rough=r)
    for k,c,v in (('glass','93bdc0',.185),('frost','b8cec9',.318),('tint','5a8993',.391)):
        s.mat('ad_'+k,'#'+c,metal=.114,rough=.135,alpha=v)
    for k,c,p in (('lit','dffcf1',1.44),('bulb','ffe4b3',2.35),('warm','f5c684',1.03),
                  ('led','9adacf',1.18),('stop','f25537',1.365),('valance','dbd0bb',.228)):
        s.mat('ad_'+k,'#'+c,rough=.42,emit=p)


def _parts(shape):
    if shape.is_empty:
        return
    if shape.geom_type=='Polygon':
        if shape.area>.0012:
            yield shape
    elif hasattr(shape,'geoms'):
        for child in shape.geoms:
            yield from _parts(child)


def _region(parts):
    return unary_union([p if p.is_valid else p.buffer(0) for p in parts if not p.is_empty])


def _rings(rings):
    return Polygon([[x,y] for x,y,*_ in rings[0]],
                   [[[x,y] for x,y,*_ in path] for path in rings[1:] if len(path)>=3])


def _faces(s,shape,z,m):
    """Triangulation respects concave block corners, slots and internal holes."""
    for p in _parts(shape):
        for face in constrained_delaunay_triangles(p).geoms:
            pts=[(x,y,z(x,y) if callable(z) else z) for x,y in list(face.exterior.coords)[:3]]
            if len(pts)!=3:
                continue
            a,b,c=pts
            if (b[0]-a[0])*(c[1]-a[1])<(b[1]-a[1])*(c[0]-a[0]):
                pts.reverse()
            s.face(pts,m)


def _skirt(s,shape,z,depth,m):
    for p in _parts(shape):
        for edge in [p.exterior]+list(p.interiors):
            q=list(edge.coords)
            for (x,y),(u,v) in zip(q,q[1:]):
                if hypot(x-u,y-v)<.005:
                    continue
                a,b=(z(x,y),z(u,v)) if callable(z) else (z,z)
                s.face([(x,y,a-depth),(u,v,b-depth),(u,v,b),(x,y,a)],m)


def _top(n,x,y,w,d,z,m):
    n.pane([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),
            (x+w/2,y+d/2,z),(x-w/2,y+d/2,z)],m)


def _line(n,p,q,w,z,m):
    x,y=p
    u,v=q
    length=hypot(u-x,v-y)
    if length<.012:
        return
    _top(n.sub((x+u)*.5,(y+v)*.5,0,atan2(v-y,u-x)),0,0,length,w,z,m)


# Centreline engraving, 6 by 8 units. Signs are meshwork, no OS font dependency.
_FONT={
    '0':'100107185867615010', '1':'173830 1050', '2':'07185867650060',
    '3':'085867655434 345463615000', '4':'5058 580364',
    '5':'6808045463615001', '6':'675818070110506163541404',
    '7':'086820', '8':'100103145463615010 1405071858676554',
    '9':'0110506167581807051454',
    'A':'003860 1353', 'B':'00084857564404 445463614000',
    'C':'671807011061', 'D':'00084867614000', 'E':'68080060 0454',
    'F':'000868 0454', 'G':'67581807011050616333', 'H':'0008 6068 0464',
    'I':'1858 3830 1050', 'J':'18686150100102', 'K':'0008 680360',
    'L':'080060', 'M':'0008346860', 'N':'00086068', 'O':'100107185867615010',
    'P':'00085867655404', 'Q':'100107185867615010 3260', 'R':'00085867655404 3460',
    'S':'675818070514546361501001', 'T':'0868 3830', 'U':'080110506168',
    'V':'083068', 'W':'0810345068', 'X':'0860 0068', 'Y':'083468 3430',
    'Z':'08680060', '-':'1454', '/':'0068',
    '巴':'07676303 3733 0301506061', '士':'0565 3830 1050',
    '出':'17145357 3830 03006063', '口':'0700606707',
    '入':'285360 3600', '力':'0565635130 38340200', '東':'0767 3830 1613535616 1454 3300 3360',
}


def _label(n,x,y,z,text,h,mat,paint=False):
    """Fronts face local -Y. Pavement text reads in the +Y direction."""
    unit=h/8.
    for i,ch in enumerate(text):
        dx=x+(i-(len(text)-1)*.5)*unit*8.27
        for path in _FONT.get(ch,'').split():
            pts=[(dx+(int(u)-3)*unit,(y if paint else z)+(int(v)-4)*unit)
                 for u,v in zip(path[::2],path[1::2])]
            for (u,v),(r,t) in zip(pts,pts[1:]):
                l=hypot(r-u,t-v)
                if l<.001:
                    continue
                m=.46*unit/l
                a,b=(r-u)*m,(t-v)*m
                q=[(u-.61*a+b,v-.61*b-a),(r+.61*a+b,t+.61*b-a),
                   (r+.61*a-b,t+.61*b+a),(u-.61*a-b,v-.61*b+a)]
                n.pane([(xx,yy,z) if paint else (xx,y,yy) for xx,yy in q],mat)


def _stop_arrow(a,x,y,z,direction,colour='ad_lit'):
    p=a.sub(x,y,z)
    p.box(0,0,0,.387,.028,.047,colour)
    for k in (-1,1):
        p.beam((direction*.195,0,0),(direction*.037,0,k*.147),.033,.043,colour)


def _seat(n,qty=4):
    w=qty*.557
    for j in (-1,1):
        x=j*(w/2-.217)
        n.box(x,0,.047,.156,.527,.094,'ad_rail')
        n.beam((x,-.179,.063),(x,.11,.403),.089,.115,'ad_silver')
        n.beam((x,.162,.067),(x,-.117,.408),.079,.107,'ad_pewter')
        n.box(x,0,.397,.083,.542,.082,'ad_dark')
        n.beam((x,.144,.398),(x,.294,.898),.058,.047,'ad_dark')
    for i in range(5):
        n.box(0,-.224+i*.109,.452,w,.094,.049,'ad_teak' if i%3 else 'ad_oak')
    for i in range(3):
        n.box(0,.169+.026*i,.629+.106*i,w,.057,.096,'ad_oak' if i<2 else 'ad_teak')
    for j in (-1,0,1):
        x=j*(w*.5-.052)
        n.rod((x,-.168,.428),(x,-.168,.676),.024,'ad_silver')
        n.rod((x,-.168,.676),(x,.203,.676),.025,'ad_silver')


def _bin(n):
    # Split steel plinth, two bins and a perforated rain cap.
    n.slab(cut(.876,.546,.091),.003,.107,'ad_dark')
    n.slab(cut(.839,.509,.078),.098,.86,'ad_rail')
    n.slab(cut(.926,.574,.092),1.009,1.103,'ad_silver')
    for i in (-1,0,1):
        n.box(i*.351,0,.942,.05,.47,.182,'ad_pewter')
    for i,c in ((-1,'ad_jade'),(1,'ad_rust')):
        n.box(i*.18,0,.871,.294,.397,.041,'ad_rubber')
        for j in (-1,1):
            n.box(i*.186,.257*j,.586,.302,.028,.439,c)
            n.box(i*.186,.274*j,.692,.182,.017,.04,'ad_lines')
            n.box(i*.186,.274*j,.615,.104,.017,.028,'ad_lines')


def _picket(n,count,pitch=1.836):
    """Short welded pedestrian panels. Leave openings between independent runs."""
    for i in range(count+1):
        x=i*pitch
        n.box(x,0,.511,.072,.074,1.061,'ad_rail')
        n.box(x,0,.067,.164,.167,.128,'ad_pewter')
        n.box(x,0,1.043,.084,.084,.052,'ad_silver')
        if i==count:
            continue
        for z in (.193,.923):
            n.box(x+pitch*.5,0,z,pitch-.041,.051,.057,'ad_pewter')
        num=max(5,int(pitch/.168))
        for j in range(1,num):
            n.box(x+pitch*j/num,0,.558,.026,.031,.702,'ad_rail')
        if i%3==1:
            n.box(x+pitch*.5,0,.941,.223,.069,.071,'ad_amber')


def _lamp(n,twin=False):
    """Two gently cranked outreach arms, service panel and full-cutoff lens."""
    n.rod((0,0,-.102),(0,0,.117),.238,'ad_dark',10)
    n.rod((0,0,.094),(0,0,1.177),.159,'ad_rail',10)
    n.rod((0,0,1.068),(0,0,6.67),.094,'ad_pewter',10)
    n.box(0,-.153,.548,.156,.031,.475,'ad_dark')
    n.box(0,-.171,.548,.117,.016,.354,'ad_silver')
    for z in (.141,1.152,6.376):
        n.rod((0,0,z),(0,0,z+.087),.184 if z<2 else .122,'ad_silver',10)
    for k in (1,-1) if twin else (1,):
        p=n.sub(0,0,0,0 if k>0 else pi)
        p.rod((0,0,6.367),(.601,0,6.915),.076,'ad_pewter')
        p.rod((.572,0,6.891),(1.878,0,7.102),.067,'ad_pewter')
        p.rod((1.841,0,7.096),(2.265,0,7.097),.066,'ad_rail')
        p.loft([(6.97,cut(.917,.414,.104,2.496)),
                (7.097,cut(1.046,.447,.153,2.496)),
                (7.167,cut(.701,.316,.091,2.461))],'ad_rail')
        p.slab(cut(.757,.319,.114,2.541),6.938,6.979,'ad_bulb')
        for i in range(4):
            p.box(2.273+.103*i,0,7.171,.033,.274,.044,'ad_silver')


class _Axis:
    """u follows left-hand traffic. Left kerb and boarding side are +v."""
    def __init__(self,p,q,name):
        self.x,self.y=p
        self.angle=atan2(q[1]-p[1],q[0]-p[0])
        self.c,self.s=cos(self.angle),sin(self.angle)
        self.d=hypot(q[0]-p[0],q[1]-p[1])
        self.name=name

    def p(self,u,v):
        return self.x+self.c*u-self.s*v,self.y+self.s*u+self.c*v

    def patch(self,coords):
        return Polygon([self.p(x,y) for x,y in coords])

    def rect(self,l,b,r,t):
        return self.patch([(l,b),(r,b),(r,t),(l,t)])

    def site(self,s,u,v,z,yaw=0):
        return Site(s,*self.p(u,v),z,self.angle+yaw)


TAMAR=_Axis((492.719,-668.186),(518.229,-634.259),'Tamar')
DRAKE=_Axis((535.028,-635.822),(572.519,-661.172),'Drake')
QUEENSWAY=_Axis((438.158,-687.206),(474.371,-709.765),'Queensway')
RETURN=_Axis((524.731,-651.678),(518.229,-634.259),'Return')
LIMITS=(432.,-715.,630.,-590.)
LIPPO=(471.495,-655.,4.207)
EAST=(585.663,-629.523,4.215)


def _near(x0,y0,x1,y1,border=0):
    l,b,r,t=LIMITS
    return x1>=l-border and y1>=b-border and x0<=r+border and y0<=t+border


class _Datum:
    """The existing triangulated terrain, sampled in local map metres."""
    def __init__(self,data):
        self.slopes=[]
        self.flat=[]
        for zone,(rings,faces) in data.get('plates',()):
            if not rings:
                continue
            pts=[q for ring in rings for q in ring]
            if not _near(min(q[0] for q in pts),min(q[1] for q in pts),
                         max(q[0] for q in pts),max(q[1] for q in pts)):
                continue
            for i in range(0,len(faces),3):
                x,y,z=pts[faces[i]]
                u,v,w=pts[faces[i+1]]
                a,b,c=pts[faces[i+2]]
                lo,bt,hi,tp=min(x,u,a),min(y,v,b),max(x,u,a),max(y,v,b)
                if not _near(lo,bt,hi,tp,3.):
                    continue
                dx,dy=u-x,v-y
                ex,ey=a-x,b-y
                den=dx*ey-ex*dy
                if abs(den)<1.e-8:
                    continue
                self.slopes.append((lo,bt,hi,tp,x,y,z,dx,dy,w-z,ex,ey,c-z,den))
                self.flat.extend((z,w,c))
        if self.flat and max(self.flat)-min(self.flat)<.001:
            self.slopes=[]
        self.altitude=self.flat[0] if self.flat and not self.slopes else 4.1

    def __call__(self,x,y):
        for lo,bt,hi,tp,u,v,z,dx,dy,h,ex,ey,t,det in self.slopes:
            if not (lo-.001<=x<=hi+.001 and bt-.001<=y<=tp+.001):
                continue
            f=((x-u)*ey-(y-v)*ex)/det
            g=(dx*(y-v)-dy*(x-u))/det
            if min(f,g,1-f-g)>=-.00001:
                return z+f*h+g*t
        return self.altitude


class _Court:
    def __init__(self,s,data):
        self.s=s
        self.plane=box(*LIMITS)
        self.ground=_Datum(data)
        s.admiralty_fleet=[]
        s.admiralty_trees=[]
        s.admiralty_lights=[]
        # Respect clipped survey footprints, including split podiums. The
        # hand-set towers and both external lift wells are also exclusions.
        keep=[Polygon(LIPPO_1),Polygon(LIPPO_2),
              Polygon(cut(50.2,51.4,7.6,600,-655)),
              box(570.54,-642.553,575.18,-638.085),
              box(570.54,-676.26,575.18,-671.67),
              box(479.69,-657.28,480.621,-652.72),
              box(583.066,-629.716,588.269,-626.757)]
        for key,typ,uid,name,b,t,x,y,parts,grade in data['sites']:
            if t<=grade+.075 or b>grade+13.5:
                continue
            for rings,indices in parts:
                if not rings or len(rings[0])<3:
                    continue
                pts=rings[0]
                if not _near(min(j[0] for j in pts),min(j[1] for j in pts),
                             max(j[0] for j in pts),max(j[1] for j in pts),2):
                    continue
                keep.append(_rings(rings))
        self.buildings=_region(keep).intersection(self.plane.buffer(1.))
        self.land=self.plane.difference(self.buildings)
        old=[]
        for rings,indices in data['roadmesh']:
            if not rings or len(rings[0])<3:
                continue
            pts=rings[0]
            if not _near(min(q[0] for q in pts),min(q[1] for q in pts),
                         max(q[0] for q in pts),max(q[1] for q in pts),4):
                continue
            near=[q[2] for q in pts if _near(q[0],q[1],q[0],q[1],12)]
            if near and min(near)>8.5:
                continue
            old.append(_rings(rings))
        self.roads=_region(old).intersection(self.land)
        self.base_roads=self.roads
        # No fixed equipment across either existing checked street approach.
        self.doors=_region([box(470.,-657.26,507.1,-652.74),
                            box(583.323,-629.8,588.003,-594.)])
        self.occupied=[]
        self.bays=[]
        self.crossings=[]
        self.pavement=self.land.difference(self.roads)
        self.treepoints=[]

    def group(self,name):
        self.s.group('HK.07.Admiralty.'+name)

    def road_z(self,x,y):
        return self.ground(x,y)+.057

    def walk_z(self,x,y):
        z=self.ground(x,y)+.172
        # Existing tower ramps finish at +.069 and +.068 over terrain.
        lip=max(0.,x-480.621,abs(y+655.)-2.279)
        east=max(0.,y+626.757,abs(x-585.663)-2.601)
        if x>=479.2:
            z=min(z,4.169+.043*lip)
        if y>=-629.5:
            z=min(z,4.168+.043*east)
        for axis,u,halfwidth,v1,v2 in self.crossings:
            du=(x-axis.x)*axis.c+(y-axis.y)*axis.s-u
            dv=(y-axis.y)*axis.c-(x-axis.x)*axis.s
            if abs(du)<=halfwidth+1.42 and v1-2.7<=dv<=v2+2.7:
                z=min(z,self.ground(x,y)+.061+.065*max(0.,abs(du)-halfwidth,dv-v2,v1-dv))
        return z

    def available(self,p,pad=0):
        if pad:
            p=p.buffer(pad,quad_segs=2)
        return (self.pavement.covers(p) and not self.doors.intersects(p)
                and not any(q.intersects(p) for q in self.occupied))

    def book(self,p,pad=0):
        if not self.available(p,pad):
            return False
        self.occupied.append(p)
        return True

    def site(self,axis,u,v,yaw=0):
        return axis.site(self.s,u,v,self.walk_z(*axis.p(u,v)),yaw)

    def lamp(self,name,n,xyz,size,power,tint):
        self.s.admiralty_lights.append((name,n.p(*xyz),size,power,tint,n.a))


def _halfwidth(c,a,u,side=1):
    """Trace from the surveyed centre line to the edge, avoiding junctions."""
    if not c.base_roads.covers(Point(a.p(u,0))):
        return None
    end=11.8 if a.name=='Queensway' else 7.8
    line=LineString([a.p(u,0),a.p(u,side*end)])
    outside=line.difference(c.base_roads)
    if outside.is_empty:
        return None
    return outside.distance(Point(a.p(u,0)))


def _berth(c,kind):
    """Extend an existing kerb into available land with real entry tapers."""
    bus=kind=='bus'
    length=14.72 if bus else 7.61
    depth=3.318 if bus else 2.832
    taper=5.93 if bus else 4.861
    half=.5*length
    axes=(DRAKE,TAMAR,QUEENSWAY) if bus else (TAMAR,DRAKE,QUEENSWAY)
    choices=[]
    for rank,a in enumerate(axes):
        for f in (.482,.546,.404,.612,.35,.697,.289):
            x=a.d*f
            if x-half-taper<.23 or x+half+taper>a.d-.23:
                continue
            samples=[_halfwidth(c,a,x+r*half) for r in (-.87,0,.87)]
            samples=[w for w in samples if w is not None and w>1.11]
            if len(samples)<2:
                continue
            v=sorted(samples)[len(samples)//2]
            back=v+depth
            face=a.patch([(x-half-taper,max(0,v-1.18)),(x+half+taper,max(0,v-1.18)),
                          (x+half+taper,v),(x+half,back),(x-half,back),(x-half-taper,v)])
            if not c.land.covers(face) or c.doors.intersects(face):
                continue
            if any(face.intersects(r[4]) for r in c.bays):
                continue
            # A straight kerb, a passenger waiting edge and clear walking
            # space are necessary. Prefer room for a full canopy as well.
            strip=a.rect(x-half,back+.015,x+half,back+1.68)
            if not c.available(strip):
                continue
            bonus=c.available(a.rect(x-half,back+.016,x+half,back+4.91))
            score=7.*rank+abs(f-.48)*3.-(2.6 if bonus else 0.)+max(samples)-min(samples)
            choices.append((score,(a,x,v,back,face,kind,length)))
    if not choices:
        print('ADMIRALTY no clear inset for',kind,flush=True)
        return
    a,x,v,back,face,kind,length=min(choices,key=lambda choice:choice[0])[1]
    c.bays.append((a,x,v,back,face,kind,length))
    c.roads=c.roads.union(face)
    c.pavement=c.land.difference(c.roads)
    px,py=a.p(x,v+.5*depth)
    c.s.admiralty_fleet.append((kind,px,py,c.road_z(px,py)+.007,a.angle))
    print('ADMIRALTY berth',kind,a.name,x,v,back,(px,py),flush=True)


def _crossing(c,a,values):
    """Keep curb returns outside the two actual embarkation lanes."""
    for u in values:
        widths=[_halfwidth(c,a,u,k) for k in (-1,1)]
        if any(q is None or q<1.71 for q in widths):
            continue
        l,r=-widths[0],widths[1]
        path=a.rect(u-2.375,l-2.4,u+2.375,r+2.4)
        if not c.land.covers(path) or any(path.intersects(b[4]) for b in c.bays):
            continue
        if not all(c.pavement.covers(Point(a.p(u,v))) for v in (l-1.96,r+1.96)):
            continue
        c.crossings.append((a,u,1.92,l,r))
        c.occupied.append(path)
        break


def _ground_finish(c):
    """Set pavers in running bond and cut them at occupied and paved edges."""
    s=c.s
    c.group('Ground.Roadways')
    # Existing district paint is at +65 mm, above this +57 mm wear layer.
    _faces(s,c.roads,c.road_z,'ad_asphalt')
    _skirt(s,c.roads,c.road_z,.092,'ad_lava')
    c.group('Ground.Paving')
    _faces(s,c.pavement,lambda x,y:c.walk_z(x,y)-.016,'ad_joint')
    _skirt(s,c.pavement,c.walk_z,.189,'ad_kerb')
    l,b,r,t=LIMITS
    # Larger flags outside the two high-detail arrivals. Smaller units around
    # the passenger lifts also pick up the two existing sloping thresholds.
    cols,rows=78,70
    dx=(r-l)/cols
    dy=(t-b)/rows
    for row in range(rows):
        y=b+dy*row
        for col in range(-1,cols):
            x=l+dx*(col+(.5 if row%2 else 0.))
            if x+dx<l:
                continue
            cell=box(x+.011,y+.011,x+dx-.011,y+dy-.011)
            if not c.pavement.intersects(cell):
                continue
            fine=(478<=x<=497 and -667<=y<=-645 or
                  571<=x<=601 and -633<=y<=-615)
            count=2 if fine else 1
            for i in range(count):
                for j in range(count):
                    u=x+dx*i/count
                    v=y+dy*j/count
                    q=box(u+.011,v+.011,u+dx/count-.011,v+dy/count-.011) if fine else cell
                    key=(row*29+col*41+i*17+j*13+row*col)%13
                    m=('ad_paver','ad_mist','ad_paver','ad_buff','ad_mist','ad_dust',
                       'ad_paver','ad_paver','ad_mist','ad_buff','ad_paver','ad_paver','ad_mist')[key]
                    if c.pavement.covers(q):
                        s.face([(u,v,c.walk_z(u,v)) for u,v in list(q.exterior.coords)[:4]],m)
                    else:
                        _faces(s,c.pavement.intersection(q),c.walk_z,m)
    c.group('Ground.Kerbs')
    # Distinct pour at the kerb and the narrow drainage channels. No raised
    # threshold is drawn over the original tower approach ramps.
    kerb=c.roads.buffer(.29,quad_segs=2).difference(c.roads).intersection(c.pavement)
    _faces(s,kerb,lambda x,y:c.walk_z(x,y)+.004,'ad_kerb')
    gap=c.roads.buffer(.368,quad_segs=2).difference(
        c.roads.buffer(.299,quad_segs=2)).intersection(c.pavement)
    _faces(s,gap,lambda x,y:c.walk_z(x,y)+.003,'ad_lava')
    no_paint=_region([r[4].buffer(.447,quad_segs=1) for r in c.bays]+
                     [a.rect(u-h-.25,v1-1,u+h+.25,v2+1) for a,u,h,v1,v2 in c.crossings])
    for off in (.218,.425):
        paint=c.roads.buffer(-off,quad_segs=1).difference(
            c.roads.buffer(-off-.106,quad_segs=1)).difference(no_paint)
        paint=paint.intersection(c.plane.buffer(-1.14))
        _faces(s,paint,lambda x,y:c.road_z(x,y)+.014,'ad_amber')
    c.group('Ground.Crossings')
    for a,u,w,v1,v2 in c.crossings:
        n=a.site(s,u,0,c.road_z(*a.p(u,0)))
        for j in range(7):
            y=v1+(v2-v1)*(j+.5)/7
            _top(n,0,y,3.538,(v2-v1)/14,.018,'ad_amber')
        for k,v in ((-1,v1),(1,v2)):
            _top(n,-2.571*k,v*.496,.276,abs(v)*.916,.023,'ad_lines')
            # Tactile warning field follows the ramp at the street crossing.
            for row in range(3):
                t=v+k*(.29+.117*row)
                z=c.walk_z(*a.p(u,t))-n.z
                for j in range(19):
                    _top(n,(j-9)*.174,t,.078,.073,z+.009,'ad_amber')
    for a in (TAMAR,DRAKE,RETURN,QUEENSWAY):
        for i in range(ceil(a.d/6.)):
            x=2.736+i*6.
            if x>a.d-2 or any(ax is a and abs(u-x)<3.636 for ax,u,*_ in c.crossings):
                continue
            if a.name!='Queensway' and a.name!='Return' and c.base_roads.covers(
                    a.rect(x-1.267,-.077,x+1.267,.077)):
                n=a.site(s,x,0,c.road_z(*a.p(x,0)))
                _top(n,0,0,2.53,.143,.015,'ad_lines')


def _flat_guide(c,coords):
    for (x,y),(u,v) in zip(coords,coords[1:]):
        length=hypot(u-x,v-y)
        if length<.1:
            continue
        dx,dy=(u-x)/length,(v-y)/length
        for j in range(ceil(length/.575)):
            x0,y0=x+dx*.575*j,y+dy*.575*j
            dz=c.walk_z(x0,y0)
            l=min(length-.575*j,.575)
            if l<.06:
                break
            p=Point(x0+dx*l*.5,y0+dy*l*.5)
            if not c.pavement.covers(p):
                continue
            for k in (-1,0,1):
                spots=[]
                for offset,t in ((-.023,.018),(-.023,l-.018),(.023,l-.018),(.023,.018)):
                    r=k*.091+offset
                    q,w=x0+dx*t-dy*r,y0+dy*t+dx*r
                    spots.append((q,w,c.walk_z(q,w)+.017))
                c.s.face(spots,'ad_amber')
                for i in (0,2):
                    o,b=spots[i],spots[i+1]
                    c.s.face([(o[0],o[1],o[2]-.021),(b[0],b[1],b[2]-.021),
                              b,o],'ad_clay')


def _bollard(n):
    n.rod((0,0,-.033),(0,0,.088),.147,'ad_dark',10)
    n.rod((0,0,.063),(0,0,.921),.103,'ad_silver',12)
    for h in (.131,.779,.871):
        n.rod((0,0,h),(0,0,h+.036),.109,'ad_dark',10)
    n.rod((0,0,.816),(0,0,.876),.108,'ad_lit',12)
    n.rod((0,0,.916),(0,0,.946),.091,'ad_aluminium',12)


def _door(c,east):
    value=EAST if east else LIPPO
    key='East' if east else 'Lippo'
    c.group(key+'.Arrival')
    n=Site(c.s,*value,pi if east else pi/2)
    projection=2.575 if east else 2.923
    half=3.41 if east else 3.953
    fascia=4.187 if east else 4.259
    col='ad_jade' if east else 'ad_rust'
    # An extension of the existing hood, never a panel across the opening.
    q=n.sub(0,-projection,fascia)
    q.box(0,-.077,.295,half*1.97,.196,.615,'ad_dark')
    q.box(0,-.172,.592,half*1.995,.114,.039,'ad_silver')
    q.box(0,-.191,.011,half*1.958,.068,.039,'ad_aluminium')
    q.box(-half+.876,-.192,.291,1.425,.054,.493,col)
    _label(q,-half+.876,-.223,.293,'40F',.294,'ad_lit')
    _label(q,.07,-.183,.298,'EAST' if east else 'LIPPO',.345,'ad_lit')
    _label(q,half-.859,-.183,.298,'入口',.337,'ad_warm')
    for j in range(19):
        x=(j-9)*(half-.291)/9
        n.box(x,-projection*.502,fascia-.246,.122,projection-.232,.051,'ad_rail')
    for k in (-1,1):
        n.box(k*(half-.135),-projection*.483,fascia-.199,.092,
              projection-.185,.193,'ad_aluminium')
        n.box(k*1.456,-projection*.514,fascia-.291,.079,projection-.45,.072,'ad_bulb')
        n.box(k*1.804,-.224,1.469,.18,.189,2.715,'ad_dark')
        n.box(k*1.805,-.324,1.42,.095,.041,2.589,'ad_led')
        n.box(k*1.817,-.292,2.966,.27,.119,.223,col)
        # Identify each fixed side light, well outside the 3.12 m sliding gap.
        u=2.445*k if east else 3.382*k
        n.box(u,-.158,1.551,.811,.066,.716,'ad_paint')
        _label(n,u,-.198,1.71,'40',.228,'ad_lit')
        _label(n,u,-.198,1.416,'LIFT',.117,'ad_lit')
        for j in range(3):
            n.box(u,-.201,.973+j*.084,.616,.025,.036,'ad_white')
    c.lamp('07.'+key+'.Door',n,(0,-projection*.53,fascia-.353),
           (2*half-1.2,projection-.53),178.,(1.,.89,.761))
    if not east:
        # Fixed curtainwall returns, clear of the original door and columns.
        for k in (-1,1):
            for j in range(3):
                u=k*(4.534+j*1.579)
                n.box(u,-.143,3.411,.077,.17,6.817,'ad_pewter')
                n.box(u,-.248,3.411,.033,.053,6.792,'ad_aluminium')
            for z in (.315,.912,3.34,5.45):
                n.box(k*6.226,-.133,z,5.289,.131,.084,'ad_rail')
            n.box(k*6.647,-.237,2.046,1.57,.093,1.94,'ad_jade')
            _label(n,k*6.647,-.291,2.688,'LIPPO',.192,'ad_lit')
            _label(n,k*6.647,-.291,2.212,'40F',.237,'ad_warm')
            for j in range(4):
                n.box(k*6.647,-.298,1.525+.104*j,.917+j*.091,.023,.035,'ad_white')
        for off in (-3.644,3.644):
            _bollard(n.sub(off,-6.626))
    c.group(key+'.AccessibleRoute')
    if east:
        _flat_guide(c,[(585.663,-626.757),(585.663,-618.128)])
    else:
        _flat_guide(c,[(480.621,-655.),(499.95,-655.)])


def _pillar(a,name,code,colour):
    """Slender two-sided wayfinding panel on a folded steel plinth."""
    a.slab(cut(1.117,.521,.112),-.024,.174,'ad_rail')
    a.slab(cut(1.029,.401,.066),.158,2.944,'ad_dark')
    a.slab(cut(1.041,.413,.086),2.905,3.022,'ad_silver')
    for k in (-1,1):
        n=a.sub(0,0,0,pi if k>0 else 0)
        n.box(0,-.207,2.466,.879,.041,.724,colour)
        _label(n,0,-.232,2.45,code,.257,'ad_lit')
        _label(n,0,-.213,1.899,name,.127,'ad_lit')
        n.box(0,-.202,1.126,.767,.051,1.081,'ad_white')
        _stop_arrow(n,.004,-.242,.424,k)
        for i in range(4):
            x=-.281+.179*i
            n.box(x,-.237,1.124,.027,.023,.824,'ad_jade' if i%2 else 'ad_rust')
            for t in range(3):
                n.box(x,-.258,.834+.271*t,.071,.019,.064,'ad_dark')
        n.box(0,-.217,2.871,.794,.031,.031,'ad_led')


def _roof_z(v):
    # Single shallow cambered section, falling to the rear rainwater pipe.
    return 3.583-.117*(v+.34)**2


def _shelter(c,n,length,kind):
    """Three-dimensional umbrella section on a back-leaning row of posts.

    The curb and boarding doors are on local -Y. The glass stops at the
    benches, leaving both short ends and the entire front clear.
    """
    bus=kind=='bus'
    half=length*.5
    sections=max(2,round(length/2.841))
    pitch=length/sections
    trim='ad_jade' if bus else 'ad_red'
    # Upper collector strips have their own underside, caps and glazing bars.
    strips=(-1.439,-.935,-.44,.06,.562,1.065,1.371)
    for i in range(sections):
        left=-half+i*pitch
        right=left+pitch
        for j,(v,t) in enumerate(zip(strips,strips[1:])):
            mat='ad_tint' if j in (0,4) else 'ad_solar'
            n.s.loft([[n.p(u,y,_roof_z(y)+dz) for u,y in
                      ((left+.013,v+.011),(right-.013,v+.011),
                       (right-.013,t-.011),(left+.013,t-.011))]
                      for dz in (-.047,.027)],mat)
            if j in (1,2,3):
                for k in range(1,5):
                    u=left+pitch*k/5.
                    n.beam((u,v+.033,_roof_z(v)+.032),
                           (u,t-.033,_roof_z(t)+.032),.016,.017,'ad_rail')
        mid=left+pitch/2
        n.box(mid,-.986,3.348,pitch*.847,.193,.114,'ad_dark')
        n.box(mid,-.986,3.288,pitch*.811,.124,.044,'ad_lit')
        n.box(mid,.869,3.148,pitch*.901,.11,.085,'ad_bulb')
        if i==sections-1:
            n.box(mid,.877,1.692,pitch-.132,.083,1.788,'ad_dark')
            n.box(mid,.825,1.692,pitch-.196,.038,1.692,trim)
            _label(n,mid,.799,2.229,'BUS' if bus else 'TAXI',.327,'ad_lit')
            n.box(mid,.794,1.908,pitch-.411,.031,.045,'ad_amber')
            for row in range(3):
                z=1.179+row*.246
                _label(n,mid-.427,.791,z,('6X','12A','37')[row] if bus else
                       ('01','02','03')[row],.149,'ad_lit')
                n.box(mid+.301,.77,z,.506-.064*row,.044,.032,'ad_white')
        else:
            n.box(mid,.881,1.599,pitch-.127,.049,2.581,'ad_glass')
            for z in (.324,2.873):
                n.box(mid,.876,z,pitch-.053,.087,.076,'ad_rail')
            for z in (1.117,1.258):
                for t in range(4):
                    n.box(left+(t+.5)*pitch*.25,.847,z,pitch*.196,.027,.051,'ad_frost')
            _seat(n.sub(mid,.45),max(2,int((pitch-.248)/.557)))
    for y in strips:
        n.box(0,y,_roof_z(y)-.042,length+.13,.047,.134,'ad_aluminium')
    for i in range(sections+1):
        u=-half+i*pitch
        n.box(u,.879,.143,.313,.436,.284,'ad_rail')
        n.beam((u,.879,.178),(u,.966,3.269),.127,.159,'ad_silver')
        n.beam((u,.927,2.317),(u,-.789,3.407),.092,.102,'ad_rail')
        n.beam((u,.937,2.583),(u,1.267,3.115),.096,.11,'ad_rail')
        for v,t in zip(strips,strips[1:]):
            n.beam((u,v,_roof_z(v)-.088),(u,t,_roof_z(t)-.088),.108,.137,'ad_pewter')
        if i in (0,sections):
            n.rod((u,1.169,.052),(u,1.169,3.213),.062,'ad_dark')
            for z in (.28,1.733,2.892):
                n.rod((u,1.169,z),(u,.948,z),.037,'ad_pewter')
    n.box(0,1.384,3.154,length+.207,.22,.212,'ad_rail')
    n.box(0,-1.439,3.324,length+.171,.146,.246,trim)
    n.box(0,-1.481,3.187,length+.097,.135,.061,'ad_silver')
    n.box(0,-1.42,3.145,length-.122,.073,.033,'ad_lit')
    width=min(3.447,length-.198)
    n.box(0,-1.534,3.137,width,.136,.596,'ad_dark')
    _label(n,-.534,-1.609,3.134,'BUS' if bus else 'TAXI',.313,'ad_lit')
    _label(n,.636,-1.609,3.134,'01' if bus else '02',.296,'ad_warm')
    _stop_arrow(n,1.244,-1.615,3.148,1)
    c.lamp('07.'+kind+'.Shelter',n,(0,-.211,3.038),(length*.895,1.763),
           136. if bus else 93.,(1.,.918,.805))


def _stop_post(n,kind):
    bus=kind=='bus'
    n.rod((0,0,-.07),(0,0,.225),.14,'ad_rail',10)
    n.rod((0,0,.14),(0,0,3.23),.059,'ad_aluminium',10)
    n.rod((0,-.095,2.877),(0,.095,2.877),.417,'ad_red' if bus else 'ad_jade',20)
    for side in (-1,1):
        a=n.sub(0,0,0,pi if side==1 else 0)
        a.rod((0,-.118,2.877),(0,-.078,2.877),.347,'ad_white',20)
        _label(a,0,-.124,2.884,'BUS' if bus else 'TAXI',.133,'ad_dark')
        a.box(0,-.086,1.634,.492,.088,1.071,'ad_dark')
        a.box(0,-.137,1.633,.439,.028,.981,'ad_white')
        a.box(0,-.151,2.022,.426,.037,.188,'ad_jade')
        for j in range(4):
            y=1.321+j*.146
            a.box(-.044,-.155,y,.251,.029,.037,'ad_rail')
            a.box(.138,-.155,y,.072,.029,.068,'ad_rust')


def _serve(c,row):
    a,x,v,back,face,kind,length=row
    half=length/2
    bus=kind=='bus'
    c.group('Stops.'+a.name+'.Kerb')
    _faces(c.s,face,lambda u,t:c.road_z(u,t)+.007,'ad_bus' if bus else 'ad_bay')
    n=a.site(c.s,x,v,c.road_z(*a.p(x,v))+.007)
    w=back-v
    for sign in (-1,1):
        _line(n,(sign*half,w-.101),(sign*(half+(5.81 if bus else 4.72)),0),
              .131,.024,'ad_amber')
        for j in range(4):
            _top(n,sign*half,(j+.5)*w/4,.117,.513,.015,'ad_lines')
        # Two channels under each tapered entry, flush with the bituminous finish.
        for i in range(2):
            t=sign*(half-.69-i*1.866)
            _top(n,t,w-.349,.758,.251,.012,'ad_rubber')
            for j in range(8):
                _top(n,t-.306+j*.087,w-.349,.033,.219,.017,'ad_pewter')
    for j in range(ceil(length/1.72)):
        _top(n,-half+.586+1.72*j,.057,1.159,.141,.017,'ad_lines')
    _top(n,0,w-.126,length,.127,.018,'ad_amber')
    _label(n,-half-1.16,1.03,.024,'BUS' if bus else 'TAXI',.556,'ad_lines',True)
    # A level waiting strip with one break at each actual boarding door.
    e=c.site(a,x,back)
    _top(e,0,.513,length,.091,.021,'ad_amber')
    for u in ((-4.43,1.779,5.15) if bus else (-1.287,1.448)):
        for i in range(8):
            for j in range(3):
                _top(e,u-.521+i*.147,.668+.116*j,.082,.071,.025,'ad_amber')
    c.group('Stops.'+a.name+'.Shelter')
    mounted=False
    for span in ((11.729,8.41,5.467) if bus else (6.108,5.277)):
        for shift in (0.,-1.55,1.55):
            if span/2+abs(shift)>half+.01:
                continue
            reserve=a.rect(x+shift-span*.5-.19,back+1.138,x+shift+span*.5+.19,back+4.536)
            if not c.book(reserve):
                continue
            _shelter(c,c.site(a,x+shift,back+2.829),span,kind)
            mounted=True
            break
        if mounted:
            break
    if not mounted:
        # A short stop backed by an existing facade gets bench seating.
        for t in (-1.33,1.33):
            if c.book(a.rect(x+t-1.,back+1.02,x+t+1.,back+2.04)):
                _seat(c.site(a,x+t,back+1.617),3)
    for u in (x+half-.128,x-half+.173,x+half+.48):
        if c.book(a.rect(u-.47,back+.618,u+.47,back+1.126)):
            _stop_post(c.site(a,u,back+.891),kind)
            break
    for u in (x+half+.454,x-half-.44):
        if c.book(a.rect(u-.538,back+1.77,u+.538,back+2.554)):
            _bin(c.site(a,u,back+2.13))
            break
    c.occupied.append(a.rect(x-half,back+.08,x+half,back+1.211))
    c.occupied.append(a.rect(x-half,back+4.524,x+half,back+6.037))
    n.cam('07.Admiralty.'+('Bus' if bus else 'Taxi')+'Bay',
          (-half-3.31,1.472,1.496),(.631,w+2.141,1.685),25)


def _fallback(c,kind):
    """Use a marked existing curb if all inset bays hit a clipped podium."""
    bus=kind=='bus'
    h=7.16 if bus else 3.61
    w=3.084 if bus else 2.497
    for a in (QUEENSWAY,DRAKE,TAMAR):
        for f in (.5,.71,.29,.607,.394):
            u=a.d*f
            widths=[_halfwidth(c,a,u+t) for t in (-h,0,h)]
            if any(v is None for v in widths):
                continue
            v=min(widths)
            if v<w+.543 or max(widths)-v>.52:
                continue
            path=a.rect(u-h,v-w,u+h,v-.131)
            if c.doors.intersects(path) or not c.roads.covers(path):
                continue
            if any(r[4].intersects(path) for r in c.bays):
                continue
            x,y=a.p(u,v-w*.5-.119)
            c.s.admiralty_fleet.append((kind,x,y,c.road_z(x,y)+.004,a.angle))
            c.group('Stops.'+a.name+'.Inline')
            _faces(c.s,path,lambda x,y:c.road_z(x,y)+.004,'ad_bus' if bus else 'ad_bay')
            n=a.site(c.s,u,v,c.road_z(*a.p(u,v)))
            _top(n,0,-w+.071,h*2,.124,.017,'ad_lines')
            _top(n,0,-.178,h*2,.113,.017,'ad_amber')
            if c.book(a.rect(u-h-.07,v+.626,u+h+.07,v+4.343)):
                _shelter(c,c.site(a,u,v+2.647),2*h-.64,kind)
            elif c.book(a.rect(u-.541,v+.672,u+.541,v+1.215)):
                _stop_post(c.site(a,u,v+.937),kind)
            c.occupied.append(path)
            print('ADMIRALTY kerb stand',kind,a.name,x,y,flush=True)
            return


def _tree(c,a,u,v,scale,angle):
    """Seat wall, porous pit and shared tree registration, never a proxy crown."""
    p=a.rect(u-1.64,v-.975,u+1.64,v+.975)
    x,y=a.p(u,v)
    circle=Point(x,y).buffer(2.49*scale,quad_segs=4)
    if circle.intersects(c.buildings) or any(circle.intersects(q) for q in c.occupied):
        return False
    if not c.book(p,.139):
        return False
    n=c.site(a,u,v)
    n.slab(cut(3.194,1.832,.331),-.057,.176,'ad_lava')
    n.slab(cut(3.19,1.825,.331),.161,.248,'ad_kerb')
    n.slab(cut(2.751,1.411,.251),.243,.257,'ad_soil')
    for k in (-1,1):
        n.box(1.29*k,0,.369,.47,1.219,.271,'ad_kerb')
        for j in (-1,0,1):
            n.box(1.29*k+j*.154,0,.518,.139,1.229,.072,'ad_teak')
        n.box(0,k*.803,.253,1.994,.066,.032,'ad_pewter')
        for j in range(7):
            n.box(k*(.39+.096*j),0,.269,.048,1.112,.021,'ad_rail')
        n.box(0,.564*k,.267,1.983,.057,.032,'ad_pewter')
        n.box(0,.448*k,.264,.718,.119,.024,'ad_rail')
    c.s.admiralty_trees.append((x,y,n.z+.251,scale,angle))
    c.treepoints.append((x,y))
    return True


def _shrub(n,width,seed):
    # Low planting is intentionally separate from the shared full-height
    # street tree instances. Each crown consists of folded individual leaves.
    n.slab(cut(width,.921,.155),-.052,.163,'ad_lava')
    n.slab(cut(width-.048,.879,.136),.131,.497,'ad_paint')
    n.slab(cut(width-.189,.702,.121),.489,.505,'ad_soil')
    for k in (-1,1):
        n.box(0,.404*k,.505,width-.241,.091,.055,'ad_aluminium')
        n.box(0,.441*k,.217,width-.391,.034,.025,'ad_rail')
    count=max(5,int(width/.21))
    for i in range(count):
        x=(i/(count-1)-.5)*(width-.463)
        phase=2.419*i+.369*seed
        y=.148*cos(phase)
        for j in range(11):
            a=phase+2.3996*j
            h=.319+.111*cos(phase)+.097*sin(a)
            w=.053+.018*sin(a*2.16)
            d=.199+.085*sin(a*1.86)
            q=n.sub(x,y,.492,a)
            tip=(d,0,h*(.879+.172*cos(phase+j)))
            mid=(d*.473,0,h*.761)
            mat=('ad_leaf','ad_new','ad_myrtle','ad_leaf')[(i+j+seed)%4]
            for side in (-1,1):
                rim=(d*.484,w*side,h*.582)
                q.pane([(0,0,0),mid,rim][::side],mat)
                q.pane([mid,tip,rim][::side],mat)
            if j==4 and (seed+i)%3==1:
                q.pane([mid,(tip[0]-.048,-.031,tip[2]+.092),
                        (tip[0]+.032,.04,tip[2]+.136),tip],'ad_salvia')


def _han(n,x,y,z,label,h,mat):
    """Hand-set 15-unit sign strokes for the entrance name and curb flags."""
    glyphs={
        '金':('197efa','39c9','7971','26d6','11e1','3553','b594'),
        '鐘':('184d69','2868','4541','1565','2311','1452','0511','6534',
             '1472','aecc','7cfc','8b99','dbb9','79f9','887ee7','8876e6e888',
             '87e7','b9b1','84e4','71f1'),
        '巴':('2ddb d77c'.replace(' ',''), '2dddc727','7d77','2c2312c2e4e6'),
        '士':('18e8','7e72','22d2'),
        '的':('4e3c','1b6b6262121b','1767','7a9e','8bebe331','9976'),
    }
    unit=h/15.
    for i,ch in enumerate(label):
        cx=x+(i-(len(label)-1)*.5)*h*1.09
        for path in glyphs[ch]:
            p=[(cx+(int(u,16)-7.5)*unit,z+(int(v,16)-7.5)*unit)
               for u,v in zip(path[::2],path[1::2])]
            for (u,v),(q,t) in zip(p,p[1:]):
                l=hypot(q-u,t-v)
                if l<.0001:
                    continue
                k=unit*.454/l
                a,b=(q-u)*k,(t-v)*k
                n.pane([(u-.61*a+b,y,v-.61*b-a),(q+.61*a+b,y,t+.61*b-a),
                        (q+.61*a-b,y,t+.61*b+a),(u-.61*a-b,y,v-.61*b+a)],mat)


def _shade(c):
    """Northwest glazed chamfer. A waiting gallery occupies the corner, not
    the street door or the return to the elevator on the western facade."""
    c.group('East.WaitingGallery')
    anchor=(578.596,-632.996)
    n=Site(c.s,*anchor,c.walk_z(*anchor),-3*pi/4)
    # Along the 10.75 m facade. Outside edge is yawed along the survey too.
    outside=Polygon([n.p(x,y,0)[:2] for x,y in
                    ((-4.967,-.015),(-4.967,-2.532),(4.967,-2.532),(4.967,-.015))])
    c.occupied.append(outside)
    n.box(0,-.105,3.981,9.844,.196,.394,'ad_dark')
    n.box(0,-2.415,3.603,9.977,.163,.301,'ad_rail')
    n.box(0,-2.523,3.509,9.719,.075,.063,'ad_led')
    for i in range(7):
        x=-4.85+i*9.7/6
        n.beam((x,-.081,4.111),(x,-2.491,3.718),.09,.126,'ad_silver')
        if i in (0,3,6):
            n.box(x,-.202,1.931,.201,.222,4.136,'ad_rail')
            n.box(x,-.201,.189,.326,.354,.534,'ad_silver')
            n.beam((x,-.223,2.451),(x,-1.956,3.763),.115,.142,'ad_rail')
        if i<6:
            p=[(x+.031,-2.469,3.759),(x+1.586,-2.469,3.759),
               (x+1.586,-.103,4.145),(x+.031,-.103,4.145)]
            n.s.loft([[n.p(u,v,t+h) for u,v,t in p] for h in (-.049,.012)],'ad_tint')
            n.box(x+.806,-1.957,3.613,1.413,.127,.102,'ad_dark')
            n.box(x+.806,-1.957,3.552,1.266,.075,.044,'ad_lit')
    for j in (-1,1):
        _seat(n.sub(2.123*j,-.762),5)
        _shrub(n.sub(4.168*j,-.811),1.136,7+j)
        n.box(j*2.153,-.214,2.083,3.407,.102,.844,'ad_dark')
        n.box(j*2.153,-.273,2.076,3.293,.063,.711,'ad_jade')
        if j<0:
            _han(n,j*2.153-.968,-.311,2.076,'金鐘',.46,'ad_lit')
            _label(n,j*2.153+.501,-.313,2.083,'ADMIRALTY',.184,'ad_lit')
        else:
            _label(n,j*2.153,-.313,2.111,'LIFT 40F',.257,'ad_lit')
            _stop_arrow(n,j*2.153-1.264,-.329,2.111,-1)
    c.lamp('07.East.Gallery',n,(0,-1.409,3.433),(8.631,1.851),189.,(.951,.941,.861))
    # Along the chamfer to the pedestrian side, through its clear front aisle.
    n.cam('07.Admiralty.EastGallery',(3.281,-3.434,1.581),(-3.796,-.726,1.697),26)


def _lippo_apron(c):
    c.group('Lippo.Undercroft')
    n=Site(c.s,*LIPPO,pi/2)
    # The existing door opens onto a 4.207 mPD surveyed podium. Recessed
    # joints, access strip, two short seats and the undersides of the sails.
    for i in range(11):
        for j in range(5):
            x=(i-5)*1.069
            y=-.837-j*1.299
            if abs(x)<.362:
                continue
            n.box(x,y,.006,1.049,1.278,.017,
                  ('ad_mist','ad_paver','ad_dust','ad_mist')[(i+3*j)%4])
    for k in (-1,1):
        n.box(.413*k,-3.381,.007,.203,6.287,.018,'ad_paver')
        _shrub(n.sub(k*4.987,-6.448),1.849,11+k)
        _seat(n.sub(k*5.71,-2.169),3)
        for j in range(2):
            x=k*(4.982+1.372*j)
            n.box(x,-2.469,7.516,.27,3.874,.229,'ad_rail')
            n.box(x,-2.469,7.379,.139,3.557,.08,'ad_bulb')
        n.box(k*4.923,-2.308,6.296,2.852,.227,.858,'ad_blue')
        for u in (-1.09,1.09):
            n.rod((k*4.923+u,-2.308,6.668),(k*4.923+u,-2.308,7.666),.036,'ad_silver')
        if k<0:
            _han(n,k*4.923,-2.432,6.295,'金鐘',.51,'ad_lit')
        else:
            _label(n,k*4.923,-2.432,6.295,'ADMIRALTY',.212,'ad_lit')
    # Complete the accessible route across the existing 57-mm transition.
    for k in (-1,0,1):
        x=k*.091
        n.pane([(x-.023,-9.126,-.023),(x+.023,-9.126,-.023),
                (x+.023,-7.487,.037),(x-.023,-7.487,.037)],'ad_amber')
    n.cam('07.Admiralty.LippoEntrance',(-1.831,-8.304,1.57),(.576,1.116,2.523),25)


def _signal(n):
    """Split pedestrian signal and stainless tactile call box."""
    n.rod((0,0,-.091),(0,0,.217),.171,'ad_dark',10)
    n.rod((0,0,.156),(0,0,3.635),.084,'ad_rail',10)
    n.rod((0,0,3.583),(0,0,3.689),.106,'ad_silver',10)
    n.box(0,-.122,1.126,.234,.181,.337,'ad_amber')
    n.box(0,-.216,1.126,.146,.038,.231,'ad_dark')
    n.rod((0,-.223,1.12),(0,-.268,1.12),.048,'ad_silver')
    n.box(0,-.175,2.757,.464,.231,.987,'ad_rubber')
    n.box(0,-.294,2.756,.511,.057,1.027,'ad_white')
    n.box(0,-.327,2.753,.434,.051,.953,'ad_dark')
    for z in (2.524,2.982):
        n.rod((0,-.331,z),(0,-.373,z),.194,'ad_rubber',16)
        # Visor covering the upper half of each lens.
        for i in range(7):
            p,t=i*pi/7,(i+1)*pi/7
            n.pane([(.19*cos(u),y,z+.19*sin(u))
                    for u,y in ((p,-.357),(t,-.357),(t,-.566),(p,-.566))],'ad_dark')
    n.rod((.013,-.364,2.634),(.013,-.381,2.634),.038,'ad_led')
    for f,g in [((.016,.069),(-.017,-.014)),((-.017,-.014),(-.086,-.12)),
                ((-.017,-.014),(.081,-.113)),((-.003,.037),(-.088,.011)),
                ((-.003,.037),(.098,.004))]:
        n.beam((f[0],-.39,2.524+f[1]),(g[0],-.39,2.524+g[1]),.024,.023,'ad_led')


def _street_sign(n,street):
    n.rod((0,0,-.05),(0,0,3.417),.058,'ad_pewter',8)
    n.rod((0,0,.051),(0,0,.303),.091,'ad_dark',8)
    n.box(0,0,3.111,2.858,.113,.456,'ad_dark')
    for j in (-1,1):
        p=n.sub(0,0,0,pi if j>0 else 0)
        p.box(0,-.059,3.113,2.783,.037,.389,'ad_white')
        _label(p,0,-.083,3.113,street,.178,'ad_dark')
    n.box(0,0,2.763,1.723,.087,.246,'ad_jade')
    _label(n,0,-.052,2.766,'ADMIRALTY',.12,'ad_white')


def _bicycle(n):
    # The spokes are polygon strips. Rim, saddle, rack, cranks and frame
    # remain individually modelled even from the platform-side camera.
    for x in (-.52,.52):
        n.rod((x,-.063,.361),(x,.063,.361),.031,'ad_silver',6)
        for j in range(20):
            a=j*pi/10
            b=a+pi/10
            p=(x+.339*cos(a),0,.361+.339*sin(a))
            q=(x+.339*cos(b),0,.361+.339*sin(b))
            n.beam(p,q,.046,.046,'ad_rubber')
            n.pane([(x,.014,.36),(p[0],.006,p[2]),
                    (p[0]+.007,.006,p[2]+.007)],'ad_pewter')
    for p,q in (((-.52,.361),(-.163,.806)),((-.52,.361),(-.081,.316)),
                ((-.163,.806),(-.081,.316)),((-.081,.316),(.322,.726)),
                ((-.151,.689),(.302,.809)),((.327,.713),(.52,.361)),
                ((.347,.676),(.246,1.019)),((-.178,.939),(-.157,.794))):
        n.rod((p[0],0,p[1]),(q[0],0,q[1]),.024,'ad_aqua',6)
    n.rod((.245,-.243,1.013),(.245,.243,1.013),.014,'ad_silver',6)
    for j in (-1,1):
        n.rod((.245,.138*j,1.013),(.245,.276*j,1.013),.024,'ad_rubber',6)
        n.box(-.597,j*.089,.763,.418,.024,.028,'ad_dark')
        n.rod((-.686,j*.089,.752),(-.52,j*.041,.362),.012,'ad_dark',6)
    n.slab(cut(.271,.148,.053,-.189,0),.923,.982,'ad_rubber')
    n.rod((-.081,-.04,.316),(-.081,.04,.316),.091,'ad_dark',10)
    n.rod((-.173,-.073,.206),(.044,-.073,.414),.016,'ad_silver',6)
    n.box(-.166,-.095,.211,.071,.113,.025,'ad_rubber')
    n.box(.046,-.095,.416,.071,.113,.025,'ad_rubber')


def _racks(n):
    for i in range(5):
        p=n.sub((i-2)*.876,0,0,pi/2)
        for j in (-1,1):
            p.rod((j*.29,0,-.031),(j*.29,0,.738),.029,'ad_silver')
            p.rod((j*.29,0,.006),(j*.29,0,.054),.086,'ad_rail')
        p.rod((-.303,0,.724),(.303,0,.724),.031,'ad_silver')
        if i in (0,1,3):
            _bicycle(p.sub(-.063,.146,0,(i-1)*.068))


def _entry_signs(c):
    c.group('Arrival.Signs')
    for key,x,y,z,yaw in (('LIPPO',*LIPPO,pi/2),('EAST',*EAST,pi)):
        a=_Axis((x,y),(x+cos(yaw),y+sin(yaw)),key)
        for side in (-1,1):
            for v in ((-4.65,-6.36,-8.64,-11.38) if key=='EAST' else (-10.48,-12.46,-14.61)):
                u=side*3.367
                if c.book(a.rect(u-.747,v-.67,u+.747,v+.67),.113):
                    _pillar(c.site(a,u,v),key,'40F','ad_jade' if key=='EAST' else 'ad_rust')
                    break
    # One bicycle bay, on surveyed free ground. No rack or lock projects
    # across a curb cut even if one of the station-side locations is occupied.
    for a in (DRAKE,TAMAR,QUEENSWAY):
        for k in (-1,1):
            for x in (a.d*.36,a.d*.611,a.d*.743):
                v=_halfwidth(c,a,x,k)
                if not v:
                    continue
                y=k*(v+4.815)
                area=a.rect(x-2.347,y-1.37,x+2.347,y+1.37)
                if c.book(area,.24):
                    c.group('Arrival.CycleStands')
                    _racks(c.site(a,x,y))
                    return


def _street_furniture(c):
    c.group('Street.Signals')
    for a,u,width,v1,v2 in c.crossings:
        for k,v in ((-1,v1),(1,v2)):
            x,y=u+2.237*k,v+k*.669
            reserve=Point(a.p(x,y)).buffer(.317,quad_segs=4)
            if c.pavement.covers(reserve) and not c.doors.intersects(reserve):
                _signal(c.site(a,x,y,pi if k<0 else 0))
            x,y=u-3.23*k,v+1.241*k
            if c.book(a.rect(x-1.45,y-.424,x+1.45,y+.424)):
                _street_sign(c.site(a,x,y,pi if k<0 else 0),{
                    'Drake':'DRAKE ST','Tamar':'TAMAR ST',
                    'Return':'DRAKE ST','Queensway':'QUEENSWAY'}[a.name])
    # All repeats run along a real mapped street, not a citywide XY grid.
    c.group('Street.Lighting')
    lamps=[]
    for a in (DRAKE,TAMAR,QUEENSWAY,RETURN):
        for side in (-1,1):
            for i in range(3):
                x=3.755+(4.85 if side<0 else 0.)+15.456*i
                if x>a.d-1.035:
                    continue
                v=_halfwidth(c,a,x,side)
                if not v:
                    continue
                y=(v+.694)*side
                p,q=a.p(x,y)
                if any(hypot(p-u,q-t)<9.436 for u,t in lamps):
                    continue
                if c.book(Point(p,q).buffer(.385,quad_segs=4),.084):
                    _lamp(c.site(a,x,y,-side*pi/2),a is QUEENSWAY)
                    lamps.append((p,q))
    c.group('Street.TreeSeats')
    for j,a in enumerate((TAMAR,DRAKE,QUEENSWAY,RETURN)):
        for side in (-1,1):
            for i in range(6):
                x=2.866+7.67*i+(2.173 if side>0 else 0)
                if x>a.d-1.64 or len(c.treepoints)>=18:
                    continue
                v=_halfwidth(c,a,x,side)
                if not v:
                    continue
                for step in (3.381,5.65,7.863):
                    y=(v+step)*side
                    p,q=a.p(x,y)
                    if any(hypot(p-u,q-t)<5.765 for u,t in c.treepoints):
                        continue
                    if _tree(c,a,x,y,.826+.051*((j+2*i)%5),i*2.39+side*.911+j):
                        break
    c.group('Street.Guardrails')
    count=0
    for a in (TAMAR,DRAKE,QUEENSWAY,RETURN):
        for side in (-1,1):
            for i in range(7):
                x=3.384+i*5.559
                if x>a.d-2.15 or count>=25:
                    continue
                vv=[_halfwidth(c,a,x+t,side) for t in (-2.415,0.,2.415)]
                if any(t is None for t in vv) or max(vv)-min(vv)>.471:
                    continue
                y=side*(max(vv)+.439)
                if c.book(a.rect(x-2.75,y-.116,x+2.75,y+.116),.046):
                    _picket(c.site(a,x-2.711,y),3,1.806)
                    count+=1
    c.group('Street.PocketGardens')
    pieces=0
    for a in (DRAKE,TAMAR,QUEENSWAY,RETURN):
        for side in (-1,1):
            for i in range(5):
                x=4.549+8.192*i
                if x>a.d-1.681 or pieces>=13:
                    continue
                v=_halfwidth(c,a,x,side)
                if not v:
                    continue
                for step in (1.397,3.004,6.912):
                    y=(v+step)*side
                    if c.book(a.rect(x-1.629,y-.531,x+1.629,y+.531),.274):
                        _shrub(c.site(a,x,y),3.186,pieces)
                        pieces+=1
                        break


def _overview(c):
    # Look north along the open gap between the west and east podiums.
    for eye in ((496.95,-663.07,28.35),(498.241,-660.75,29.27),(502.78,-655.03,24.85),(514.042,-686.174,49.126)):
        p=Point(eye[0],eye[1])
        if not c.buildings.intersects(p):
            c.s.camera('07.Admiralty.TransferCourt',eye,(509.68,-646.29,5.13),lens=26)
            break
    print('ADMIRALTY street',len(c.s.admiralty_trees),'trees',c.s.admiralty_fleet,
          'vehicles',len(c.crossings),'crossings',len(c.s.admiralty_lights),'lights',flush=True)


def build(s,g):
    _materials(s)
    c=_Court(s,g)
    _berth(c,'bus')
    _berth(c,'taxi')
    _crossing(c,TAMAR,(16.24,11.45,5.735,35.571,27.03))
    _crossing(c,DRAKE,(8.146,36.803,4.246,40.665,22.237))
    _crossing(c,QUEENSWAY,(13.66,21.31,7.73,32.663))
    _ground_finish(c)
    _door(c,False)
    _door(c,True)
    _lippo_apron(c)
    _shade(c)
    for row in c.bays:
        _serve(c,row)
    for kind in ('bus','taxi'):
        if not any(row[5]==kind for row in c.bays):
            _fallback(c,kind)
    _entry_signs(c)
    _street_furniture(c)
    _overview(c)
