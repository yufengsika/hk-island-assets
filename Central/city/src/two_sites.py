"""Central / Theatre Lane and Club Street. Furnish ONLY three full records.

Call furnish_sites(world,details,b,g,cx,cy,meta) before atlas.match. The caller
still registers the 3419015923P20110429 survey, disabling the generic finish
on it. It is physically the HIGH tower; 3418315918T... is the little east wing.
3468115836 is two different objects with the same first ten digits. These four
original GLTF0 components, including the roof equipment, are not stretched
or extruded from the (earlier) 2D roof levels.

© Government of the Hong Kong Special Administrative Region and the relevant
organisations. Lands Department. Original rights retained in all copies.
https://portal.csdi.gov.hk/csdi-webpage/doc/TNC
https://download.map.gov.hk/api/3d-zip/GLTF0/11-SW-9C.zip
https://download.map.gov.hk/api/3d-zip/GLTF0/11-SW-8D.zip
Dimensions in metres, Z mPD. The two opening trims split the original glass
at the existing wall plane. Outer folds, overhangs and all roofs are unchanged.
Panel subdivisions, daylight colour, plant louvers, fixtures, escalators, doors
and the illustrative first bay are interpreted from architectural publications.
No photographic or branded textures are included.
https://www.archdaily.com/192262/lht-tower-rocco-design-architects
https://lhttower.com/
https://www.tourism.gov.hk/symphony/tc_chi/participating/participating_hk_16.html
https://inhabitgroup.com/wp-content/uploads/2024/05/IN-PSW-MU00302-ProfileSelectedWorks-HKMacau.pdf#page=8
https://commons.wikimedia.org/wiki/File:LHT_Tower.jpg
https://commons.wikimedia.org/wiki/File:LHT_Building_Night_View_201112.jpg
https://commons.wikimedia.org/wiki/File:CCB_Tower_view_201402.jpg
https://commons.wikimedia.org/wiki/File:CCB_Tower.JPG
"""
from math import atan2, cos, sin, ceil, floor, pi
from functools import lru_cache
from zipfile import ZipFile
import json
import numpy as np
import shapely as S
from meshkit import ROOT,table,triang,parts

LHT = '3418315918T20110429'
LHT_MAIN = '3419015923P20110429'
BASE = '3468115836P20130111'
TOWER = '3468115836T20130111'
IDS = frozenset((LHT,BASE,TOWER))
WING = 'B341831591801063C0'
FOLD = 'B341901592302063C0'
UPPER = 'B346811583601063C0'
LOWER = 'B346811583602063C0'
LAYER = '30 戲院里與會所街 / Curtain walls'
CCB_O = (224.578,-388.425,0.)
CCB_R = atan2(-6.879,24.434)
LHT_O = (-290.051,-336.684,0.)
LHT_R = atan2(24.578,40.041)
WING_O = (37.352,-15.131)
WING_R = atan2(1.856,26.512)
UP = np.array((0.,0.,1.))

# Exact 11-SW-9C/BUILDING/B346811583602063C0 millimetre excerpt. The existing
# archive keys on the first ten digits and therefore cannot carry both pieces.
BASE_MM = (
    (212559,-431733,21919),(212559,-431733,44852),(212729,-431125,4333),
    (212729,-431125,12439),(212729,-431125,17765),(212729,-431125,21919),
    (212778,-431399,45742),(212778,-431399,46417),(212779,-431398,44852),
    (213845,-427108,44852),(213959,-427141,44852),(213959,-427141,45742),
    (215621,-433595,8476),(215621,-433595,8744),(216053,-432056,8476),
    (216053,-432056,8744),(219607,-406362,4333),(219607,-406362,11320),
    (219607,-406362,12439),(219607,-406362,44852),(224311,-389471,4333),
    (224311,-389471,11320),(224609,-388397,11320),(224609,-388397,44852),
    (226121,-388823,4333),(226121,-388823,11320),(231428,-438021,8476),
    (231428,-438021,8744),(231858,-436483,8476),(231858,-436483,8744),
    (236182,-438109,46417),(236183,-438110,44852),(236183,-438110,45742),
    (236214,-438353,21919),(236214,-438353,44852),(236395,-437748,4333),
    (236395,-437748,17765),(236395,-437748,21919),(237412,-434000,44852),
    (237412,-434000,45742),(237507,-434029,44852),(239217,-428312,4333),
    (239217,-428312,44852),(240023,-428552,4333),(240023,-428552,44852),
    (241836,-408769,4331),(241836,-408769,8623),(244794,-409601,44852),
    (244861,-409620,8623),(244869,-409622,4332),(245375,-396207,8625),
    (245375,-396206,4333),(245508,-409813,4333),(245508,-409813,44852),
    (245667,-396289,8625),(245668,-396288,4333),(246180,-394473,4333),
    (246180,-394473,8626),(249066,-395287,8626),(249066,-395287,11320),
    (249066,-395287,44852))
BASE_F = (
    (27,13,12),(12,26,27),(26,12,14),(14,28,26),(13,27,29),(29,15,13),
    (12,13,15),(15,14,12),(27,26,28),(28,29,27),(34,1,0),(0,33,34),
    (0,5,37),(37,33,0),(24,20,21),(21,25,24),(21,22,25),(34,33,37),
    (36,35,41),(37,36,41),(34,37,41),(34,41,42),(41,43,44),(44,42,41),
    (43,52,53),(53,44,43),(52,49,47),(47,53,52),(8,6,11),(11,10,8),
    (38,39,32),(32,31,38),(8,31,32),(32,30,7),(8,32,7),(8,7,6),
    (1,34,40),(40,9,1),(42,44,53),(42,53,47),(47,60,23),(42,47,23),
    (23,9,40),(42,23,40),(25,22,23),(25,23,60),(25,60,59),(20,16,17),
    (17,21,20),(21,17,18),(18,19,23),(21,18,23),(21,23,22),(19,18,3),
    (19,3,4),(19,4,5),(5,0,1),(19,5,1),(2,3,18),(2,18,17),
    (2,17,16),(49,45,46),(46,48,49),(47,48,58),(47,58,59),(47,59,60),
    (46,45,51),(51,50,46),(56,57,54),(54,55,56),(51,55,54),(54,50,51),
    (25,59,58),(25,58,57),(25,57,56),(25,56,24),(48,46,50),(48,50,54),
    (48,54,57),(48,57,58),(35,36,4),(35,4,3),(35,3,2),(37,5,4),
    (4,36,37))

table([
    ('TS_Aqua','426d7e',.147,.44,0,1,'mirror',.62),
    ('TS_Jade','456771',.144,.45,0,1,'mirror',.58),
    ('TS_Bay','3a5f74',.159,.43,0,1,'mirror',.61),
    ('TS_Sky','567c90',.174,.42,0,1,'mirror',.6),
    ('TS_Twilight','304957',.198,.458,0,1,'mirror',.61),
    ('TS_Opal','526565',.166,.42,0,1,'mirror',.55),
    ('TS_Recess','1d303c',.276,.33),
    ('TS_Frit','273e49',.229,.43,0,1,'mirror',.47),
    ('TS_Gasket','19282e',.54,.13),
    ('TS_Clear','98bec3',.122,.14,0,.213,'glass',.67),
    ('TS_Pewter','a8b4b7',.31,.55),
    ('TS_Foil','dbe1df',.26,.48),
    ('TS_Mullion','687e86',.299,.55),
    ('TS_Chamfer','e2e4dc',.299,.357),
    ('TS_Grit','a7a296',.589,.053,0,1,'stone'),
    ('TS_Flint','656968',.51,.142,0,1,'stone'),
    ('TS_Paving','a09b90',.421,.113,0,1,'tiles',.27),
    ('TS_Gold','a67d49',.279,.57),
    ('TS_Ash','69492f',.404,.16,0,1,'wood',.15),
    ('TS_Beige','cbc5b2',.464,.073,0,1,'stone'),
    ('TS_Leaf','31533b',.699,.032),
    ('TS_Fern','506b41',.68,.022),
    ('TS_Leather','745240',.446,.061),
    ('TS_Warm','ffe2aa',.381,.08,.821),
    ('TS_Light','b2d5da',.254,.12,.32),
])


@lru_cache(None)
def atlas(source):
    if source==LOWER:
        return np.asarray(BASE_MM,dtype=float)*.001,np.asarray(BASE_F,dtype=np.int32)
    key = source[1:11]
    for fp in sorted((ROOT.parent/'atlas').glob('central_geometry_*_v1.0.json')):
        row = json.loads(fp.read_text(encoding='utf-8'))['models'].get(key)
        if not row or row['source']!=source:
            continue
        with ZipFile(fp.with_suffix('.zip')) as z:
            raw = np.frombuffer(z.read(key+'.mm'),dtype='<i4')
        nv,nf = map(int,raw[:2])
        assert (nv,nf)==(row['nv'],row['nf']) and len(raw)==2+3*nv+3*nf
        v = raw[2:2+3*nv].reshape(-1,3)*.001
        f = raw[2+3*nv:].reshape(-1,3)
        assert np.max(np.abs(v.min(0)-row['min']))<.0011
        assert np.max(np.abs(v.max(0)-row['max']))<.0011
        return v,f
    raise ValueError('Central survey not indexed: '+source)


def local(v,origin,yaw):
    c,s = cos(yaw),sin(yaw)
    q = np.asarray(v,dtype=float)-origin
    q[:,:2] = q[:,:2] @ np.array(((c,-s),(s,c)))
    return q


def global_pt(o,r,x,y,z):
    return (o[0]+x*cos(r)-y*sin(r),o[1]+x*sin(r)+y*cos(r),z)


MID = 11.84
DOOR = -2.54
STREET = 3.44
THRESHOLD = .08
FIRST = 'CCB Lobby First Bay'
DOORS = (('CCB_L',-1),('CCB_R',1))
PLANTERS = ((7.01,-4.75),(16.52,-10.91))
DESK = (8.18,-10.28,12.75,-8.931)
BENCH = (15.83,-8.39,16.98,-5.048)


def point(x,y,z):
    return [round(t,5) for t in global_pt(CCB_O,CCB_R,x,y,z)]


@lru_cache(1)
def levels():
    # The 4.331 mPD wall foot lies BELOW the 5 m DTM. Keep the survey, put a
    # raised finish above the highest terrain sample, lead into the footpath.
    from landscape import grd
    inner = [point(x,y,0)[:2] for x in np.linspace(5.92,17.76,7)
             for y in np.linspace(-12.37,.12,9)]
    entry = [point(x,STREET,0)[:2] for x in np.linspace(8.8,14.88,11)]
    z0 = round(float(max(grd(entry)))+.032,4)
    z1 = round(max(4.331,z0+.045,float(max(grd(inner)))+.1),4)
    return z0,z1


def sites_navigation():
    land,z = levels()
    def poly(a,b,c,d):
        return [[point(x,y,0)[:2] for x,y in ((a,b),(c,b),(c,d),(a,d))]]
    blocks = [poly(*DESK),poly(*BENCH),
              poly(6.,-2.82,10.46,-2.44),poly(13.22,-2.82,17.68,-2.44),
              poly(5.93,-12.28,6.21,.08),poly(17.47,-12.28,17.75,.08),
              poly(6.,-12.37,17.68,-12.04)]
    blocks.extend(poly(x-.397,y-.397,x+.397,y+.397) for x,y in PLANTERS)
    origin = point(MID,STREET,land)
    end = point(MID,THRESHOLD,z)
    at = point(MID,DOOR,z)
    panels = [dict(rig=k,delta=[s*1.433*cos(CCB_R),s*1.433*sin(CCB_R),0.]) for k,s in DOORS]
    return dict(
        floors=[dict(id='CCBG',label='建行大廈',level='G',z=z,
                     areas=[poly(5.955,-12.24,17.725,.14)],blocks=blocks)],
        slopes=[{'id':'CCB_RAMP','label':'干諾道入口','level':'G',
                 'from':origin,'to':end,'width':2.8}],
        doors=[dict(id='CCB',at=at,panels=panels)],lifts=[],
        entries=[origin],
        paths=[[origin,end,point(MID,-1.45,z),at,point(MID,-4.24,z),
                point(MID,-7.92,z),point(14.1,-7.92,z),point(14.1,-10.74,z)]])


def ccb_portal():
    nav = sites_navigation()
    return dict(csuid=BASE,street='Connaught Road Central',
                threshold=nav['doors'][0]['at'],yaw=CCB_R,
                facing_out=[-sin(CCB_R),cos(CCB_R),0.],
                width=2.76,height=3.18,doors=nav['doors'],removable=FIRST)


class Site:
    def __init__(self,world,details,key,meta):
        self.world,self.details,self.key = world,details,key
        self.o,self.r = (LHT_O,LHT_R) if key==LHT else (CCB_O,CCB_R)
        self.meta = {k:v for k,v in (meta or {}).items() if k not in
                     ('name','group','origin','angle','pivot','layer','csuid')}
    def attach(self,source):
        self.source = source
        v,f = atlas(source)
        self.p = local(v,self.o,self.r)
        self.f = f
        self.meta.update(csuid=LHT_MAIN if source==FOLD else self.key,survey=source,
                         sheet='11-SW-8D' if self.key==LHT else '11-SW-9C',
                         model_bottom=float(v[:,2].min()),model_top=float(v[:,2].max()))
    def mesh(self,label,base=False,wing=False):
        owner = self.world if base else self.details
        o,r = self.o,self.r
        if wing:
            o = global_pt(o,r,*WING_O,0.)
            r += WING_R
        group = '04 測繪 / '+self.meta['sheet'] if base else LAYER
        return owner.mesh(label,group,o,r,**self.meta)


def axis(p,q,r):
    n = np.cross(q-p,r-p)
    return n/max(1.e-12,float(np.linalg.norm(n)))


class Chart:
    """Orthographically unwrap one triangle, return clipped work to its plane.
    This preserves the growing and shrinking depth of the Theatre Lane folds.
    """
    def __init__(self,tri,n):
        self.n = np.zeros(3)
        j = int(np.argmax(np.abs(n[:2])))
        self.n[j] = 1. if n[j]>0. else -1.
        self.axis = 'EW'[int(self.n[0]<0)] if j==0 else 'NS'[int(self.n[1]<0)]
        self.t = np.cross(UP,self.n)
        self.direction = n
        self.poly = S.Polygon(np.column_stack((tri@self.t,tri[:,2])))
        d = float(n@self.n)
        self.origin = self.n*((n@tri[0])/d)
        self.du = self.t - self.n*((n@self.t)/d)
        self.dz = UP - self.n*(n[2]/d)
    def point(self,u,z,out=0.):
        return self.origin+u*self.du+z*self.dz+self.n*out
    def faces(self,m,g,out,key):
        for patch in parts(g):
            if patch.area < .00001:
                continue
            uv,f = triang(patch)
            if uv is None or not len(f):
                continue
            xyz = self.origin+uv[:,:1]*self.du+uv[:,1:]*self.dz+out*self.n
            m.add(xyz,f,key)
    def course(self,m,p,q,w,d,key,back=.012):
        # Asymmetric folded rail with a bright nose and dark side reveals.
        p,q = np.asarray(p),np.asarray(q)
        sweep = q-p
        ll = np.linalg.norm(sweep)
        if ll<.055:
            return
        across = (sweep[0]*self.dz-sweep[1]*self.du)*(.5*w/ll)
        a = self.point(*p,back)
        b = self.point(*q,back)
        deep = self.n*(d-back)
        m.quad(a-across,b-across,b+deep-across,a+deep-across,'TS_Mullion')
        m.quad(a+deep-across,b+deep-across,b+deep+across,a+deep+across,key)
        m.quad(a+deep+across,b+deep+across,b+across,a+across,'TS_Pewter' if d>.12 else 'TS_Recess')
        if d>.119:
            m.quad(a-across,a+deep-across,a+deep+across,a+across,'TS_Mullion')
            m.quad(b+across,b+deep+across,b+deep-across,b-across,'TS_Pewter')
    def lines(self,m,lines,w,d,key):
        if not lines:
            return
        for cut in S.intersection(np.asarray(lines,dtype=object),self.poly):
            for s in S.get_parts(cut):
                if s.geom_type!='LineString' or s.length<.065:
                    continue
                runs = list(s.coords)
                for p,q in zip(runs,runs[1:]):
                    self.course(m,p,q,w,d,key)


def openings(source,face,tri):
    """Subtract glass triangles only, never the structure of the canopy or floors."""
    if (source==LOWER and face.axis=='N' and tri[:,1].min()>.012 and
            tri[:,1].max()<.09 and tri[:,2].min()<11.31):
        return S.box(-17.72,4.28,-5.96,10.98)
    if (source==WING and face.axis=='S' and tri[:,1].max()<-13.16 and
            tri[:,2].min()<20.23 and face.direction[1]<-.995):
        # The wing has its own skew on plan. The opening terminates on its
        # surveyed plane. Axes of the interior trim are rotated along the sill.
        c = cos(WING_R)
        return S.box(WING_O[0]+3.27*c,4.635,WING_O[0]+20.85*c,20.164)
    return None


def gridpoints(source):
    if source==LOWER:
        return [4.331,8.626,11.32,16.924,21.919,26.572,31.09,35.662,40.262,44.852]
    if source==UPPER:
        return [44.852,49.721,*np.linspace(54.746,143.869,21)]
    return [4.325,10.598,16.601,22.625,24.943,*np.linspace(28.94,131.288,25),137.706]


def glazing(m,face,source,tri,levels):
    """Vision modules, opaque floor edges, three-dimensional glazing bars."""
    lo,base,hi,cap = face.poly.bounds
    side = face.axis
    ave = tri.mean(0)
    tower = source in (LOWER,UPPER)
    street = source==FOLD and side=='S' and ave[1]<-14.31 and cap>10.60
    if tower:
        if side=='S':
            pitch = 1.452
        elif side=='W':
            pitch = 1.398
        else:
            pitch = 1.488
        palette = ('TS_Aqua','TS_Bay','TS_Sky')
        if side=='E' and ave[0]>25.5:
            palette = ('TS_Opal','TS_Twilight','TS_Jade')
    else:
        pitch = 1.318 if side=='S' else 1.397
        palette = ('TS_Jade','TS_Aqua','TS_Bay')
        if side=='N' and source==FOLD:
            if cap<85.:
                return
            face.poly = face.poly.intersection(S.box(lo-1,85.,hi+1,cap+.01))
            if face.poly.is_empty:
                return
            palette = ('TS_Frit','TS_Recess','TS_Twilight')
    if (source==WING and side=='N') or (source==FOLD and side=='E' and cap<20.68):
        return
    i0 = floor(lo/pitch)
    i1 = ceil(hi/pitch)
    rects,keys,ledges,sills = [],[],[],[]
    for row,(z,h) in enumerate(zip(levels,levels[1:])):
        if h<=base or z>=cap:
            continue
        band = min(.72 if tower else .61,(h-z)*.182)
        if row==0:
            band = .158
        rects.append((lo-.031,z+.003,hi+.031,z+band))
        keys.append('TS_Frit' if row else 'TS_Flint')
        for i in range(i0,i1):
            x = pitch*i
            rects.append((x+.03,z+band+.018,x+pitch-.03,h-.038))
            tint = palette[1 if (i//4)%4==1 else 0]
            if row%8 in (0,1) and (i//3)%3==2:
                tint = palette[2]
            if source==FOLD and side=='W' and 24.<z<28.97:
                tint = 'TS_Gasket'
            if source==UPPER and side=='N' and h>139.:
                tint = 'TS_Recess'
            keys.append(tint)
        if base+.004<h<cap-.004:
            ledges.append(S.LineString(((lo-.02,h),(hi+.02,h))))
        if base+.004<z+band<cap-.004:
            sills.append(S.LineString(((lo-.02,z+band),(hi+.02,z+band))))
    if rects:
        panes = S.intersection(S.box(*np.asarray(rects).T),face.poly)
        for pane,k in zip(panes,keys):
            if not pane.is_empty:
                face.faces(m,pane,.024 if k=='TS_Frit' else .046,k)
    face.lines(m,ledges,.092,.118 if tower else .104,'TS_Pewter')
    face.lines(m,sills,.054,.084,'TS_Mullion')
    verticals = [S.LineString(((pitch*i,base),(pitch*i,cap))) for i in range(i0+1,i1)]
    face.lines(m,verticals,.059,.107,'TS_Mullion')
    if tower and side=='W':
        # West solar blades start above the clear retail hall. The lower edge
        # rakes towards Chater Road; every segment follows its measured plane.
        blades = []
        for i in range(32):
            x = 4.685+i*1.132
            z = 23.6+(x-4.685)*.319
            if lo-.002<x<hi+.002 and z<cap:
                blades.append(S.LineString(((x,z),(x,143.81))))
        face.lines(m,blades,.173,.499,'TS_Foil')
        for z in (35.675,44.76,54.65,90.32,125.91,142.996):
            if base<z<cap:
                face.lines(m,[S.LineString(((4.525,z),(40.15,z)))],.111,.216,'TS_Pewter')
    elif tower and side=='N':
        # Inhabit documents the LED screen; only the physical carriers and strips
        # are included. Running graphics and commercial signs are not assets.
        bands = []
        for j,(z,h) in enumerate(zip(levels,levels[1:])):
            if z<11.3 or z>138.:
                continue
            y = z+.443
            x = -3.63-(j%3)*.641
            bands.append(S.LineString(((-24.944,y),(x,y))))
        face.lines(m,bands,.168,.164,'TS_Gasket')
        face.lines(m,bands,.068,.179,'TS_Light')
    elif tower and side=='E' and ave[0]>25.55:
        blades = [S.LineString(((t,4.52),(t,149.004))) for t in np.linspace(-34.18,-15.2,27)]
        face.lines(m,blades,.174,.307,'TS_Chamfer')
    elif street:
        # The driving curves are taken from the outer vertices of the west
        # split and east return. They run continuously across the folded faces.
        pleats = []
        for i in range(38):
            r = (i+.32)/38.
            line = [(a+(b-a)*r,z) for a,b,z in (
                (3.597,37.35,10.598),(9.387,42.286,24.867),
                (3.965,38.928,60.665),(4.202,38.928,137.706))]
            pleats.append(S.LineString(line))
        face.lines(m,pleats,.122,.338,'TS_Foil')
    elif source==FOLD and side=='W':
        # Machinery louvre below the first office plate, facing Queen's Road.
        vents = [S.LineString(((lo-.01,z),(hi+.01,z))) for z in np.arange(25.,28.9,.137)]
        face.lines(m,vents,.066,.156,'TS_Pewter')
    elif source==WING and side=='S' and cap>20.6:
        ends = [S.LineString(((x,20.712),(x,29.27))) for x in np.arange(41.36,62.9,.467)]
        face.lines(m,ends,.098,.171,'TS_Foil')


def shell(site,source,title):
    """Return one measured shell and a separately editable finish mesh."""
    site.attach(source)
    base = None if source==FOLD else site.mesh(title+' / measured',base=True)
    m = site.mesh(title+' / glass and section bars')
    fields = gridpoints(source)
    count = 0
    for tri in site.p[site.f]:
        n = axis(*tri)
        cen = tri.mean(0)
        lo,hi = tri[:,2].min(),tri[:,2].max()
        area = np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))*.5
        k = 'TS_Frit'
        if n[2]>.44:
            k = 'TS_Grit' if cen[2]>25 else 'TS_Flint'
        elif n[2]<-.44:
            k = 'TS_Recess'
        elif cen[2]>143.83 and source==UPPER:
            k = 'TS_Pewter' if area<5 or hi>152 else 'TS_Mullion'
        elif source==WING and lo>20.45:
            k = 'TS_Mullion'
        elif hi<10.84:
            k = 'TS_Twilight'
        chart = None
        hole = None
        if abs(n[2])<.36 and area>.05 and hi-lo>.075:
            chart = Chart(tri,n)
            hole = openings(source,chart,tri)
        if hole is not None and chart.poly.intersects(hole):
            chart.poly = chart.poly.difference(hole)
            if base is not None:
                chart.faces(base,chart.poly,0.,k)
            count += 1
        elif base is not None:
            # Shared, opposing faces occur exactly at the registered tower and
            # low wing joint. Only the inboard return of the low wing is culled.
            hidden = source==WING and (
                (n[1]>.96 and -12.<cen[1]<-9. and hi<20.69) or
                (n[0]<-.98 and abs(cen[0]-47.09)<.085 and hi<20.69))
            if not hidden:
                base.tri(*tri,k)
        if chart is None or area<1.64 or hi-lo<1.55 or chart.poly.is_empty:
            continue
        if source==UPPER and lo>143.45:
            continue
        if source==FOLD and lo>132.:
            continue
        if source==LOWER and abs(n[0])>.85 and cen[0]<23.7 and cen[0]>2. and hi<9.:
            continue
        glazing(m,chart,source,tri,fields)
    if source in (LOWER,WING) and count==0:
        raise ValueError('Recheck measured opening '+source)
    if base is not None:
        base.done()
    m.done()


def doors(site,z):
    for key,s in DOORS:
        x = MID+.7*s
        m = site.world.mesh(key,'31 入口 / Sliding leaves',CCB_O,CCB_R,
                            rig=key,pivot=point(x,DOOR,z),**site.meta)
        m.box((x,DOOR,z+1.61),(1.337,.027,3.066),'TS_Clear')
        for dx in (-.674,.674):
            m.box((x+dx,DOOR,z+1.597),(.047,.094,3.184),'TS_Pewter')
            m.box((x+dx,DOOR+.05,z+1.596),(.018,.009,3.15),'TS_Foil')
        for h,dh in ((.071,.131),(3.14,.092)):
            m.box((x,DOOR,z+h),(1.343,.096,dh),'TS_Mullion')
        for h in (1.05,1.116):
            m.box((x,DOOR+.017,z+h),(1.287,.008,.024),'TS_Sky' if h<1.1 else 'TS_Pewter')
        m.done()


def vestibule(site):
    land,z = levels()
    # The approach overlaps the existing pavement by 650 mm. All local
    # walking levels, including the ramp, agree with sites_navigation().
    m = site.mesh('CCB / Connaught Road entrance',base=True)
    m.box((MID,-6.08,z-.092),(11.756,12.32,.184),'TS_Paving')
    w = 2.93
    m.box((MID,STREET+.325,land-.071),(2*w,.65,.142),'TS_Paving')
    for i in range(8):
        left = MID-w+2*w*i/8
        right = MID-w+2*w*(i+1)/8
        m.quad((left,THRESHOLD,z),(right,THRESHOLD,z),(right,STREET,land),
               (left,STREET,land),'TS_Paving' if i in (0,7) else 'TS_Grit')
        if i>0:
            m.bar((left,THRESHOLD,z+.001),(left,STREET,land+.001),.012,.005,'TS_Flint')
    for s in (-1,1):
        x = MID+s*w
        wall = ((x,THRESHOLD,z-.239),(x,STREET,land-.178),
                (x,STREET,land),(x,THRESHOLD,z))
        a,b,c,d = wall if s>0 else wall[::-1]
        m.quad(a,b,c,d,'TS_Flint')
        m.bar((x-s*.08,THRESHOLD,z+.012),(x-s*.08,STREET,land+.012),.051,.021,'TS_Pewter')
        # Flanking terrace cheeks with contrasting inserts.
        mid = MID+s*(w+1.474)
        m.box((mid,.272,z-.083),(2.97,.415,.166),'TS_Beige')
        m.box((mid,.462,z-.038),(2.914,.043,.045),'TS_Mullion')
    for x in (6.047,17.633):
        m.box((x,-6.057,(z+10.944)*.5),(.182,12.18,10.944-z),'TS_Beige')
        inside = x+(.097 if x<MID else -.097)
        for h in np.arange(z+.779,10.88,.779):
            m.box((inside,-6.057,h),(.015,12.165,.017),'TS_Gold')
    m.box((MID,-6.036,10.922),(11.751,12.142,.101),'TS_Ash')
    for x in np.arange(6.39,17.65,.544):
        m.box((x,-6.04,10.848),(.027,12.075,.064),'TS_Gold')
    for x in (6.62,8.937,14.74,17.06):
        for yy in (-1.,-4.56,-8.16,-10.9):
            m.pipe((x,yy,10.806),(x,yy,10.877),.083,'TS_Gasket',12)
            m.pipe((x,yy,10.798),(x,yy,10.808),.051,'TS_Warm',12)
    for side in (-1,1):
        x = MID+side*3.53
        m.box((x,-1.233,10.809),(3.804,.047,.085),'TS_Warm')
    # Double-height glazing fins face the street. Fixed lights are separated
    # from the two moving leaves and their side pockets.
    for side in (-1,1):
        mid = MID+side*3.508
        m.box((mid,DOOR-.193,(10.765+z)*.5),(4.219,.029,10.765-z),'TS_Clear')
        for dx in (-2.114,-.114,2.114):
            m.box((mid+dx,DOOR-.188,(z+10.813)*.5),(.071,.142,10.813-z),'TS_Mullion')
            m.box((mid+dx,DOOR-.338,(z+10.813)*.5),(.029,.19,10.813-z),'TS_Clear')
    m.box((MID,DOOR-.166,(z+3.285+10.782)*.5),(2.744,.044,10.782-z-3.285),'TS_Clear')
    m.box((MID,DOOR,z+3.249),(6.04,.238,.117),'TS_Mullion')
    m.box((MID,DOOR+.124,z+3.264),(6.027,.018,.042),'TS_Foil')
    m.box((MID,DOOR,z+.006),(6.01,.232,.015),'TS_Mullion')
    for x in (6.043,17.636):
        m.box((x,.093,(z+10.97)*.5),(.268,.27,10.97-z),'TS_Chamfer')
    m.box((MID,.024,10.987),(11.97,.346,.192),'TS_Pewter')
    for x in np.linspace(6.29,17.39,7):
        m.bar((x,-.147,10.732),(x,1.682,10.448),.056,.103,'TS_Pewter')
        m.pipe((x,.054,11.255),(x,1.567,10.455),.018,'TS_Mullion',8)
    for x in np.linspace(6.29,15.54,6):
        m.quad((x+.027,.011,10.755),(x+1.823,.011,10.755),
               (x+1.823,1.694,10.496),(x+.027,1.694,10.496),'TS_Clear')
    m.box((MID,1.696,10.467),(11.257,.078,.109),'TS_Foil')
    m.done()
    doors(site,z)
    lobby(site,z)


def plant(m,x,y,z):
    m.pipe((x,y,z),(x,y,z+.574),.289,'TS_Flint',16,.369)
    m.pipe((x,y,z+.559),(x,y,z+.61),.375,'TS_Gold',16)
    m.pipe((x,y,z+.604),(x,y,z+.617),.344,'TS_Ash',16)
    for i in range(15):
        a = i*2.401
        axis = np.array((cos(a),sin(a),0.))
        side = np.array((-sin(a),cos(a),0.))
        tip = .403+.221*sin(4.41*i)
        base = np.array((x,y,z+.607))
        joint = base+axis*.106+UP*(.407+.061*(i%7))
        m.pipe(base,joint,.013,'TS_Leaf',5)
        prev = (joint,joint,joint)
        for j in range(1,6):
            u = j*.2
            p = joint+axis*(tip*u)+UP*(.644*u+.231*sin(u*2.98)-.216*(i%3)*u)
            w = .089*sin(u*pi)
            now = (p-w*side-UP*w*.536,p,p+w*side-UP*w*.536)
            for b,k in enumerate(('TS_Leaf','TS_Fern')):
                if j==1:
                    m.tri(joint,now[b],now[b+1],k)
                elif j==5:
                    m.tri(prev[b],p,prev[b+1],k)
                else:
                    m.quad(prev[b],now[b],now[b+1],prev[b+1],k)
            prev = now


def lobby(site,z):
    m = site.mesh(FIRST,base=True)
    m.box((MID,-12.152,(z+10.87)*.5),(11.752,.197,10.87-z),'TS_Flint')
    for j in range(18):
        x = 6.458+j*.626
        m.box((x,-12.02,z+2.833),(.604,.129,5.619),'TS_Beige' if 10<=j<=15 else 'TS_Ash')
        if j not in range(10,16):
            for dx in (-.187,0.,.187):
                m.box((x+dx,-11.922,z+2.815),(.046,.089,5.503),'TS_Gold')
    for i in range(4):
        m.box((14.332,-11.918,z+2.555+i*.293),(2.902-.379*i,.086,.051),'TS_Gold')
    for x in (8.58,11.87,15.15):
        m.box((x,-7.12,10.608),(.064,8.13,.079),'TS_Warm')
        for y in (-3.26,-10.91):
            m.pipe((x,y,10.624),(x,y,10.859),.014,'TS_Mullion',6)
    a,b,c,d = DESK
    for lo,high,k,inset in ((0.,.114,'TS_Gasket',.069),(.114,.96,'TS_Grit',.026),
                           (.96,1.01,'TS_Gold',.012),(1.01,1.084,'TS_Beige',0.)):
        g = S.box(a+.26,b+.26,c-.26,d-.26).buffer(.26-inset,quad_segs=5)
        m.extrude(g,z+lo,z+high,k,bottom=False)
    for x in np.arange(a+.316,c-.231,.163):
        m.box((x,d-.023,z+.523),(.026,.038,.761),'TS_Gold')
    for i in range(3):
        y = -5.616-i*1.111
        m.box((16.416,y,z+.235),(.963,1.057,.318),'TS_Ash')
        m.box((16.319,y,z+.43),(.842,1.049,.136),'TS_Leather')
        m.box((16.746,y,z+.679),(.177,1.049,.492),'TS_Leather',pitch=-.096)
    for x,y in PLANTERS:
        plant(m,x,y,z)
    m.done()


def escalator(m,x0,x1,y,z0,z1):
    run = x1-x0
    rise = z1-z0
    sign = 1 if run>0 else -1
    count = max(1,round(rise/.173))
    for i in range(count):
        x = x0+run*(i+.5)/count
        z = z0+(i+1)*rise/count
        m.box((x,y,z-.105),(abs(run)/count-.003,1.034,.213),'TS_Mullion')
        m.box((x-sign*(abs(run)/count-.029)*.5,y,z+.006),(.028,1.012,.015),'TS_Gold')
    for s in (-1,1):
        d = y+.559*s
        m.bar((x0,d,z0-.077),(x1,d,z1-.077),.121,.511,'TS_Pewter')
        m.bar((x0,d,z0+.197),(x1,d,z1+.197),.092,.051,'TS_Warm')
        m.quad((x0,d,z0+.164),(x1,d,z1+.164),(x1,d,z1+1.021),
               (x0,d,z0+1.021),'TS_Clear')
        m.pipe((x0,d,z0+1.012),(x1,d,z1+1.012),.039,'TS_Gasket',8)
        for x,z,sense in ((x0,z0,-1),(x1,z1,1)):
            outer = x+sign*sense*.672
            m.bar((x,d,z-.064),(outer,d,z-.064),.118,.397,'TS_Mullion')
            m.pipe((x,d,z+1.012),(outer,d,z+1.012),.038,'TS_Gasket',8)
            m.pipe((outer,d,z+1.012),(outer,d,z+.65),.037,'TS_Gasket',8)
            m.pipe((outer,d,z+.655),(x,d,z+.001),.038,'TS_Gasket',8)


def theatre(site):
    """A display cut into the actual Theatre Lane wing, behind the front plane.
    The two static escalators occupy the retail void, not the public pavement.
    """
    m = site.mesh('LHT / Theatre Lane retail bay',base=True,wing=True)
    left,right = 3.27,20.85
    mid = .5*(left+right)
    span = right-left
    for x in (left+.048,right-.048):
        m.box((x,1.737,12.389),(.102,3.51,15.61),'TS_Grit')
    m.box((mid,3.402,12.398),(span,.102,15.627),'TS_Frit')
    m.box((mid,1.704,4.693),(span,3.431,.145),'TS_Flint')
    m.box((mid,1.706,20.112),(span,3.455,.131),'TS_Foil')
    for x in np.linspace(3.73,20.47,18):
        m.box((x,3.306,12.33),(.108,.147,15.389),'TS_Mullion')
    for z in (5.46,10.598,16.304,19.506):
        m.box((mid,3.27,z),(span,.172,.152),'TS_Warm')
        m.box((mid,3.326,z-.42),(span,.081,.644),'TS_Ash')
    escalator(m,5.364,15.494,1.051,5.46,10.598)
    escalator(m,18.652,7.305,2.423,10.598,16.304)
    for x0,x1,z in ((3.34,5.352,5.46),(15.528,20.78,10.598),(3.34,7.282,16.304)):
        m.box(((x0+x1)*.5,1.823,z-.122),(x1-x0,2.956,.244),'TS_Pewter')
        m.box(((x0+x1)*.5,.311,z-.16),(x1-x0,.075,.042),'TS_Warm')
    # Faceted curtain, each leaf slightly offset at the horizontal change
    # in direction. The framing follows the projection of the measured wing.
    divisions = [(4.62,-.008),(10.58,-.021),(16.304,.182),(20.161,.016)]
    for val in np.linspace(left,right,13):
        for (z,y),(hi,t) in zip(divisions,divisions[1:]):
            m.bar((val,y-.102,z),(val,t-.102,hi),.093,.161,'TS_Foil')
            m.bar((val,y+.059,z),(val,t+.059,hi),.061,.128,'TS_Mullion')
        if val<right-.01:
            x0,x1 = val+.038,val+span/12-.038
            for (z,y),(hi,t) in zip(divisions,divisions[1:]):
                m.quad((x0,y,z),(x1,y,z),(x1,t,hi),(x0,t,hi),'TS_Clear')
    for z,y in divisions:
        m.box((mid,y-.063,z),(span+.12,.254,.158),'TS_Mullion')
        m.box((mid,y-.202,z+.055),(span+.1,.035,.062),'TS_Foil')
    m.done()


def crown(site):
    """Light-catching parapet folds. Both plant decks and all survey tips stay."""
    if site.source==UPPER:
        m = site.mesh('CCB / plant gallery and parapet')
        # Drainage runs and a maintenance strip on the measured 148.897 slab.
        for i in range(16):
            y = -33.094+i*1.081
            m.box((18.174,y,148.914),(12.673,.027,.033),'TS_Flint')
            m.box((11.768,y,148.951),(.279,1.062,.109),'TS_Mullion')
        for x in (12.083,24.508):
            m.box((x,-24.77,148.949),(.061,16.83,.106),'TS_Pewter')
        for y in (-34.04,-15.288):
            m.box((18.037,y,149.24),(13.49,.27,.079),'TS_Chamfer')
        # Narrow blades on the upper east service core. Do not fabricate a
        # second pair of masts: the registered steel already reaches 178.928.
        for i in range(25):
            y = -34.133+i*.777
            x = 25.736+(y+34.481)*.01035
            m.box((x+.086,y,146.48),(.19,.119,5.208),'TS_Pewter')
        m.done()
    elif site.source==FOLD:
        m = site.mesh('LHT / folded head and roof edge')
        # A comb of ribs across the existing upper return, following its skew.
        for i in range(41):
            x = -.616+i*.515
            m.bar((x+.087,-8.162,145.695),(x-.525,-1.142,145.695),.111,.142,'TS_Foil')
        for y in (-8.093,-1.166):
            m.bar((-.697,y,145.693),(20.214,y-.062,145.693),.147,.151,'TS_Chamfer')
        for z in np.arange(131.064,135.661,.247):
            m.bar((10.745,-8.053,z),(36.834,-8.018,z),.132,.081,'TS_Pewter')
        m.done()


def furnish_sites(world,details,b,g,cx,cy,meta):
    """Call before generic registration and stock. Only the full IDs below."""
    key = b.get('id')
    if key not in IDS:
        return False
    before = world.nf+details.nf
    site = Site(world,details,key,meta)
    if key==LHT:
        # The registered 3419015923 podium row carries the physical high rise.
        # Finish it here, without submitting its shell for a second time.
        shell(site,WING,'LHT East / Theatre Lane')
        theatre(site)
        shell(site,FOLD,'LHT / Queen’s Road')
        crown(site)
    elif key==BASE:
        shell(site,LOWER,'CCB / stone and banking hall')
        vestibule(site)
    else:
        shell(site,UPPER,'CCB / upper offices')
        crown(site)
    print('TWO SITES',key,world.nf+details.nf-before,'triangles',flush=True)
    return True
