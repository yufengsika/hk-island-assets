"""West end of Central, Man Fai Street / 中區政府碼頭. Exterior only.

Add furnish_west(world, marks, geo) at the end of quays.dress, before writing
the marks file. In landscape.terrain extend the existing rail-skip condition
with "or west_quay.replaces_rail(mx,my)". Do not skip the granite coping.
The GLTF0 building must remain in the atlas. Its actual deck is at 4.218 mPD.
It already contains the masonry, the walls, the building and seven stair wells.
Nothing here modifies a building registration, terrain, water, or navigation.

Survey: Lands Department B340801662601063C0, sheet 11-SW-8B.
https://download.map.gov.hk/api/3d-zip/GLTF0/11-SW-8B.zip
https://portal.csdi.gov.hk/csdi-webpage/doc/TNC
© Government of the Hong Kong Special Administrative Region and the relevant
organisations. Original rights retained in all copies.
Coordinates below are measured edges of exposed features. EPSG:2326 less
(834450,816250) in metres. Z is mPD. The outer water steps are NOT at the
2D register's building base of 4.50. No replacement rectangular slab.
Shore polygons: © OpenStreetMap contributors, ODbL, www.openstreetmap.org/copyright
https://www.openstreetmap.org/way/1117603245
https://www.openstreetmap.org/way/1117603247
https://www.openstreetmap.org/way/1240365457
Photographic references, no image redistribution:
https://fpf.ccidahk.gov.hk/en/location/detail.php?id=353
https://fpf.ccidahk.gov.hk/en/location/detail.php?id=1508
The landward truss has a measured open-structure outline (3401816573T20080228);
its heights are null. The white arched promenade canopy, wharf hardware,
fender spacing, finish depths, paving, rails, individual risers and all
overhead clearances are artistic interpretation, not construction drawings.
"""
from math import sin, cos, hypot, pi, atan2, ceil
import numpy as np
import shapely as S
from shapely.geometry import Polygon, LineString
from meshkit import table, read

LAYER = '29 民輝街 / Waterside'
CSUID = '3408016626T20050430'
CANOPY_ID = '3401816573T20080228'
LAND = 3.925
PAVE = 4.028
DECK = 4.218
TOP = DECK+.024
WEST = (-407.158,362.807)
EAST = (-327.831,341.978)
SHORE = hypot(EAST[0]-WEST[0], EAST[1]-WEST[1])
DX = (EAST[0]-WEST[0])/SHORE
DY = (EAST[1]-WEST[1])/SHORE
COVER = ((-419.445,340.142),(-415.107,336.099),(-446.584,302.706),(-451.231,307.347))

# The actual upper edge has seven returns. Derive the trim and step spans
# from this section, leaving the underlying survey geometry untouched.
RIM = (
    (-346.572,399.404), (-348.525,399.916), (-346.117,409.087),
    (-344.164,408.574), (-341.67,418.072), (-343.463,418.526),
    (-344.013,416.346), (-351.024,418.117), (-350.474,420.297),
    (-351.408,420.532), (-364.192,407.337), (-362.754,405.943),
    (-368.645,399.862), (-370.082,401.253), (-382.826,388.096),
    (-381.385,386.701), (-387.624,380.258), (-389.064,381.653),
    (-397.566,372.876), (-396.137,371.492), (-402.186,365.246),
    (-403.615,366.63), (-405.346,364.844), (-402.441,361.686),
    (-359.463,350.307), (-358.006,355.875), (-359.826,356.354),
    (-357.318,365.902), (-355.497,365.423), (-352.253,377.776),
    (-354.135,378.27), (-353.438,380.921), (-351.695,387.552),
    (-349.814,387.059))
WALL = (
    (-402.247,361.833), (-354.211,413.059), (-352.165,415.802),
    (-347.347,412.607), (-346.759,409.186), (-361.378,353.147),
    (-366.352,354.443), (-366.827,352.607), (-370.556,353.525),
    (-369.834,356.371), (-377.473,358.314), (-378.186,355.512))

# Start, end on RIM, then intermediate and lower surveyed landings.
# Run lengths follow the measured outer arris, not the atlas bounding box.
FLIGHTS = (
    (0,3, ((0.,DECK),(2.675,2.692),(4.375,2.692),(6.861,1.520),(9.481,1.520))),
    (5,8, ((0.,DECK),(2.655,2.899),(3.798,2.899),(5.930,1.559),(7.231,1.559))),
    (10,13,((0.,1.559),(2.608,1.559),(4.305,2.667),(5.606,2.667),(8.468,DECK))),
    (14,17,((0.,DECK),(3.126,2.636),(4.870,2.636),(7.176,1.645),(8.968,1.645))),
    (18,21,((0.,DECK),(2.892,2.621),(4.518,2.621),(6.931,1.494),(8.695,1.494))),
    (25,28,((0.,DECK),(3.334,2.687),(4.809,2.687),(7.189,1.384),(9.872,1.384))),
    (29,33,((0.,DECK),(2.741,2.676),(4.392,2.676),(6.873,1.384),(9.598,1.384))),
)
RUNS = ((3,4),(4,5),(8,9),(9,10),(13,14),(17,18),(21,22),(24,25),(28,29),(33,0))
table([
    ('MW_Concrete','999991',.76,.035,0,1,'stone'),
    ('MW_Limestone','b0ada3',.56,.052,0,1,'stone'),
    ('MW_Exposed','80827b',.62,.04,0,1,'stone'),
    ('MW_Salt','928c7a',.54,.075,0,1,'stone'),
    ('MW_Tide','48514a',.398,.085,0,1,'stone',.18),
    ('MW_Wet','35413b',.335,.09,0,1,'stone',.24),
    ('MW_Clay','ae7566',.66,.04,0,1,'tiles'),
    ('MW_Red','966251',.683,.045,0,1,'tiles'),
    ('MW_Pave','a6a39b',.621,.044,0,1,'tiles'),
    ('MW_Apron','9b9a93',.692,.035,0,1,'stone'),
    ('MW_Buff','c1bbaa',.602,.054,0,1,'stone'),
    ('MW_Char','2a3335',.444,.381),
    ('MW_Tyre','242728',.719,.009),
    ('MW_Rub','383b3b',.63,.046),
    ('MW_Iron','455457',.407,.53),
    ('MW_Galv','969d99',.355,.527),
    ('MW_Pearl','d7d5c8',.365,.22),
    ('MW_Sill','bebfba',.405,.268),
    ('MW_Paint','bea251',.569,.07),
    ('MW_Smoke','adc1b8',.293,.19,0,.43,'glass',.49),
    ('MW_Dome','fff0c6',.381,.04,.53),
    ('MW_Copper','876b55',.518,.247),
])


def replaces_rail(mx,my):
    """Only the two subdivided spans over the actual landing. No other coast."""
    x,y = mx-WEST[0],my-WEST[1]
    return abs(y*DX-x*DY)<.065 and 0. < x*DX+y*DY < 49.34


def dist(a,b):
    return hypot(b[0]-a[0],b[1]-a[1])


def heading(a,b):
    return atan2(b[1]-a[1],b[0]-a[0])


def local(a,b,x,y):
    d = dist(a,b)
    c,s = (b[0]-a[0])/d,(b[1]-a[1])/d
    return (a[0]+x*c-y*s,a[1]+x*s+y*c)


def planar(a,b,x0,y0,x1,y1):
    return Polygon([local(a,b,x,y) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])


def piece(world,label,a=(0.,0.),b=None,source=CSUID):
    rot = 0. if b is None else heading(a,b)
    return world.mesh('Man Fai · '+label,LAYER,(*a,0.),rot,csuid=source)


def rail(m,a,b,y,z,pitch=1.78,light=False):
    if b-a<.44:
        return
    n = max(1,ceil((b-a)/pitch))
    metal = 'MW_Galv' if light else 'MW_Iron'
    for i in range(n+1):
        x = a+(b-a)*i/n
        m.box((x,y,z+.037),(.125,.157,.074),'MW_Char')
        m.pipe((x,y,z+.025),(x,y,z+1.019),.031,metal,8)
    for h,r in ((.372,.018),(.687,.019),(1.025,.035)):
        m.pipe((a-.024,y,z+h),(b+.024,y,z+h),r,metal,8)


def bollard(m,x,y,z):
    m.box((x,y,z+.054),(.398,.376,.108),'MW_Char')
    m.pipe((x,y,z+.084),(x,y,z+.452),.126,'MW_Iron',12,.143)
    m.pipe((x,y,z+.436),(x,y,z+.5),.183,'MW_Char',12,.168)
    for dx in (-.144,.144):
        for dy in (-.138,.138):
            m.pipe((x+dx,y+dy,z+.104),(x+dx,y+dy,z+.137),.024,'MW_Galv',6)


def tyre(m,x,y,z):
    """Lathed sidewalls, interrupted shoulders, hollow central bore."""
    profile = ((.238,-.101),(.287,-.144),(.379,-.143),(.426,-.112),
               (.449,-.087),(.452,.082),(.435,.119),(.376,.144),
               (.285,.146),(.234,.091),(.231,-.038))
    def at(j,r,u):
        a = 2*pi*j/20.
        return (x+r*cos(a),y+u,z+r*sin(a))
    for j in range(20):
        for i,((r,u),(s,v)) in enumerate(zip(profile,profile[1:]+profile[:1])):
            k = 'MW_Rub' if i in (2,4,7) and j%4 else 'MW_Tyre'
            m.quad(at(j,r,u),at(j,s,v),at(j+1,s,v),at(j+1,r,u),k)
    for side in (-1,1):
        a = (x+side*.192,y-.038,z+.206)
        b = (x+side*.302,y+.121,3.634)
        m.pipe(a,b,.017,'MW_Galv',6)
        m.pipe(b,(b[0],-.658,b[2]),.028,'MW_Galv',7)
        m.ring(b,(0,1,0),.052,.013,'MW_Iron',9,5)


def outer_run(world,start,end):
    a,b = RIM[start],RIM[end]
    L = dist(a,b)
    m = piece(world,'Edge %02d / fender bent'%start,a,b)
    # Retain the measured solid back, including the existing wall to water.
    # Corbels and a projecting headstock form an externally supported ledge.
    m.box((L*.5,-.147,3.951),(L-.05,.331,.44),'MW_Concrete')
    m.box((L*.5,-.339,3.537),(L-.082,.725,.412),'MW_Exposed')
    m.box((L*.5,-.376,3.764),(L-.088,.639,.058),'MW_Salt')
    m.box((L*.5,-.394,3.307),(L-.131,.465,.055),'MW_Tide')
    # Cover the thin underside where a low landing ends above tide level.
    # Face sits behind the survey arris, not on the vertical wall.
    m.box((L*.5,.072,1.327),(L-.092,.1,.934),'MW_Wet')
    n = max(1,ceil(L/1.638))
    for j in range(n):
        x = (j+.5)*L/n
        m.box((x,-.031,4.187),(L/n-.014,.704,.124),
              'MW_Limestone' if (j+start)%5 else 'MW_Salt')
        m.box((x,-.393,4.145),(L/n-.026,.026,.043),'MW_Buff')
    count = max(1,ceil(L/4.2))
    xs = np.linspace(.78,L-.78,count+1) if L>3.35 else [L*.5]
    for j,x in enumerate(xs):
        # Piles extend well under the 1.4 m water line. A two-tone tide band
        # remains readable at the glancing view from the neighbouring P2 roof.
        yc = -.312
        m.pipe((x,yc,-.18),(x,yc,1.561),.355,'MW_Wet',10)
        m.pipe((x,yc,1.561),(x,yc,1.892),.355,'MW_Tide',10,.346)
        m.pipe((x,yc,1.892),(x,yc,2.017),.346,'MW_Salt',10,.344)
        m.pipe((x,yc,2.017),(x,yc,3.197),.344,'MW_Concrete',10)
        m.pipe((x,yc,3.197),(x,yc,3.394),.344,'MW_Exposed',10,.447)
        m.box((x,yc,3.324),(.84,.787,.146),'MW_Exposed')
        m.box((x,-.678,2.793),(.351,.162,1.558),'MW_Char')
        if L>2.7:
            tyre(m,x,-.898,2.736 if j%2 else 2.582)
        if L>3. and (j==0 or j==len(xs)-1):
            bollard(m,x,-.035,4.249)
    if L>2.1:
        rail(m,.116,L-.116,.354,TOP)
    m.done()
    return len(xs)


def stairs(world,start,end,line):
    # The already sloped faces under these treads supply the backing. Exposed
    # step noses are clipped to the narrower end of each measured stair well.
    a,b = RIM[start],RIM[end]
    m = piece(world,'Recess %02d / granite step irons'%start,a,b)
    width = min(dist(a,RIM[start+1]),dist(b,RIM[end-1]))-.044
    count = 0
    for i,((u,z),(v,h)) in enumerate(zip(line,line[1:])):
        rise = abs(h-z)
        n = max(1,round(rise/.164))
        pitch = (v-u)/n
        for j in range(n):
            x = u+(j+.5)*pitch
            top = z+(h-z)*((j+int(h>z))/n)+.023
            # On the northwestern return the raw survey ends with a 468 mm
            # riser. Split that drop between the last set of treads instead.
            depth = rise/n+.044+(.479 if start==10 and i==3 else .0)
            k = 'MW_Tide' if top<1.89 else ('MW_Exposed' if top<3.15 else 'MW_Concrete')
            m.box((x,.022+width*.5,top-depth*.5),(pitch-.003,width,depth),k)
            if rise>.01:
                lip = x+(.5*pitch-.024)*(1 if z>h else -1)
                m.box((lip,.022+width*.5,top+.004),(.041,width-.019,.01),
                      'MW_Paint' if j in (0,n-1) else 'MW_Salt')
                count += 1
        y = width-.152
        for reach,r in ((.543,.019),(.968,.032)):
            m.pipe((u,y,z+reach),(v,y,h+reach),r,'MW_Galv',8)
        qty = max(1,ceil((v-u)/1.76))
        for j in range(qty):
            t = j/qty
            x = u+t*(v-u)
            bottom = z+t*(h-z)
            m.pipe((x,y,bottom-.031),(x,y,bottom+.981),.029,'MW_Iron',8)
    u,z = line[-1]
    m.pipe((u,width-.152,z-.017),(u,width-.152,z+.981),.029,'MW_Iron',8)
    # Fine dark fascia continues below the lowest source landing, in water.
    for (u,z),(v,h) in zip(line,line[1:]):
        if z==h and h<2:
            m.box(((u+v)*.5,.135,.977),(v-u-.014,.219,2*(z-.922)),'MW_Wet')
    # The well's landward edge is distinct from the descending handhold.
    rail(m,.021,u-.021,width+.245,TOP,pitch=1.58,light=True)
    m.done()
    return count


def apron(world):
    outer = Polygon(RIM)
    wall = Polygon(WALL).buffer(.026,join_style='mitre')
    floor = outer.difference(wall)
    # Two surveyed posts at the projecting end remain uncovered.
    for x,y in ((-345.218,409.56),(-345.397,415.85)):
        floor = floor.difference(S.Point(x,y).buffer(.509,quad_segs=4))
    m = piece(world,'Deck / measured apron')
    m.extrude(floor,DECK-.004,TOP,'MW_Exposed','MW_Apron',bottom=False)
    for a,b in zip(WALL,WALL[1:]+WALL[:1]):
        if dist(a,b)<4.:
            continue
        # Expansion strips and drain inlets, clipped to exposed deck only.
        n = max(1,round(dist(a,b)/2.62))
        for i in range(n):
            d = (i+.5)*dist(a,b)/n
            part = planar(a,b,d-.009,.04,d+.009,3.12).intersection(floor)
            if part.area>.0009:
                m.panel(part,TOP+.004,'MW_Exposed')
            if i%3==0:
                drain = planar(a,b,d-.33,.22,d+.33,.414)
                if floor.covers(drain):
                    m.panel(drain,TOP+.007,'MW_Char')
                    for j in range(-6,7):
                        p = local(a,b,d+.048*j,.234)
                        q = local(a,b,d+.048*j,.407)
                        m.bar((*p,TOP+.014),(*q,TOP+.014),.018,.016,'MW_Galv')
    m.done()
    return floor.area


def transition(world):
    # The stone coping between the land and deck is at 4.10. Bridge the
    # measured 4.218 slab and the landward 4.028 paving without spanning
    # any uncovered harbour water outside the actual approach.
    a,b = RIM[23],RIM[24]
    m = piece(world,'Joint / shore to pier',a,b)
    L = dist(a,b)
    for j in range(18):
        x,y = j*L/18,(j+1)*L/18
        x += .008
        y -= .008
        front,back = TOP-.002,PAVE+.004
        m.quad((x,-3.096,back),(y,-3.096,back),(y,.019,front),(x,.019,front),
               'MW_Apron' if j%5 else 'MW_Concrete')
    for x in (.028,L-.028):
        m.bar((x,-3.096,PAVE+.016),(x,.014,TOP+.016),.054,.04,'MW_Salt')
    m.box((L*.5,-.254,4.089),(L-.085,.47,.201),'MW_Exposed')
    m.done()
    # Two of three rail segments are suppressed by landscape at its current
    # 31 m segmentization. Return their exposed tails, respecting future cuts.
    n = ceil(SHORE/31.)
    removed = []
    for i in range(n):
        if replaces_rail(*local(WEST,EAST,(i+.5)*SHORE/n,0.)):
            removed.append((i*SHORE/n,(i+1)*SHORE/n))
    m = piece(world,'Joint / short return balustrades',WEST,EAST)
    for x,y in removed:
        for a0,b0 in ((x,min(4.65,y)),(max(49.55,x),y)):
            rail(m,a0,b0,0.,4.101)
    m.done()


def precinct(world,ways,geo):
    # Quays are areas, not road centre lines. Interpolate the forecourt
    # between the two quays in the land strip up to the existing footway.
    west = Polygon(ways[1117603245]).buffer(0)
    east = Polygon(ways[1117603247]).buffer(0)
    x0 = 4.64
    shore = planar(WEST,EAST,x0,-9.94,49.42,-.067)
    ground = S.union_all([west,east,shore])
    holes = []
    for kind,width,lift,name,points,osm in geo:
        if lift>1. or len(points)<2:
            continue
        if int(osm) not in (25156799,1308814747,1308814748):
            continue
        holes.append(LineString(points).buffer(width*.5+.052,quad_segs=3))
    for row in read('build'):
        if row['id']==CSUID or not row.get('p'):
            continue
        for path in row['p']:
            if not path or len(path[0])<3:
                continue
            x,y = path[0][0][:2]
            if -497<x<-289 and 279<y<396:
                p = Polygon(path[0],path[1:]).buffer(0)
                if p.intersects(ground):
                    holes.append(p.buffer(.048))
    if holes:
        ground = ground.difference(S.union_all(holes))
    m = piece(world,'Stone / Man Fai paving')
    m.extrude(ground,LAND-.017,PAVE,'MW_Exposed','MW_Pave',bottom=False)
    # Warm brick fields sit inside the cool, larger-format paving. No changes
    # to traffic lanes or sidewalk records; all details stop short of the curb.
    a = ways[1117603245][0]
    b = WEST
    interior = ground.buffer(-.072,join_style='mitre')
    for p,q,x0,x1,y0,y1 in (
        (a,b,7.9,76.75,-13.1,-11.65),
        (a,b,9.1,76.75,-10.47,-6.29),
        (a,b,11.41,78.3,-3.72,-1.75),
        (WEST,EAST,10.,74.3,-8.45,-5.87),
        (WEST,EAST,51.21,77.22,-4.86,-2.42)
    ):
        n = ceil((x1-x0)/2.08)
        for j in range(n):
            s,t = x0+j*(x1-x0)/n,x0+(j+1)*(x1-x0)/n
            band = planar(p,q,s+.013,y0,t-.013,y1)
            m.panel(band.intersection(interior),PAVE+.008,
                    'MW_Clay' if j%5!=2 else 'MW_Red')
        line = planar(p,q,x0,y0-.167,x1,y0-.036)
        m.panel(line.intersection(interior),PAVE+.009,'MW_Buff')
    for p,q,x0,x1,y in ((a,b,13.39,76.6,-5.88),(WEST,EAST,49.8,76.,-1.203)):
        for x in np.arange(x0,x1,.942):
            band = planar(p,q,x,y-.066,x+.923,y+.066)
            if interior.covers(band):
                m.panel(band,PAVE+.012,'MW_Iron')
                for j in range(10):
                    s = x+.046+.092*j
                    m.bar((*local(p,q,s,y-.064),PAVE+.018),(*local(p,q,s,y+.064),PAVE+.018),.019,.013,'MW_Galv')
    m.done()
    m = piece(world,'Coping / exposed Man Fai edge',a,b)
    for x in (12.68,24.97,37.4,49.89,62.11,73.34):
        bollard(m,x,-.611,PAVE)
    m.done()
    return float(ground.area)


def post(m,x,y,z,h,k='MW_Pearl',size=.146):
    m.box((x,y,.5*(z+h)),(size,size,h-z),k)
    m.box((x,y,z+.061),(size+.155,size+.155,.125),'MW_Iron')
    m.box((x,y,z+.144),(size+.068,size+.068,.047),'MW_Galv')
    m.box((x,y,h-.051),(size+.072,size+.108,.122),'MW_Sill')


def arcade(world,a):
    """Barrel vault on white posts, distinct from the dry-side steel shed."""
    m = piece(world,'Waterside / ribbed translucent canopy',a,WEST,source='1117603245')
    x0,x1 = 12.99,75.9
    mid = -3.574
    support = 2.079
    half = 2.29
    spring = PAVE+3.147
    def arch(x,i):
        angle = i*pi/12.
        return (x,mid-half*cos(angle),spring+1.052*sin(angle))
    for s in (-1,1):
        y = mid+s*support
        m.box(((x0+x1)*.5,y,spring-.125),(x1-x0,.157,.243),'MW_Pearl')
        m.box(((x0+x1)*.5,mid+s*half,spring-.065),(x1-x0,.116,.134),'MW_Galv')
        m.box(((x0+x1)*.5,mid+s*half,spring-.002),(x1-x0,.091,.011),'MW_Iron')
    frames = np.linspace(x0,x1,37)
    for j,x in enumerate(frames):
        for k in range(12):
            p,q = arch(x,k),arch(x,k+1)
            m.bar(p,q,.064,.079,'MW_Sill' if j%3 else 'MW_Pearl')
            if j:
                # Transparent curved sheets send highlights across individual ribs.
                a0,b0 = arch(frames[j-1],k),arch(frames[j-1],k+1)
                m.quad(a0,p,q,b0,'MW_Smoke')
        if j%3:
            continue
        for s in (-1,1):
            y = mid+s*support
            post(m,x,y,PAVE,spring-.18)
            m.bar((x,y,spring-.58),(x,y-s*.405,spring-.19),.075,.09,'MW_Pearl')
        m.box((x,mid,spring-.082),(.118,4.42,.16),'MW_Pearl')
        if j%12==0:
            y = mid+support+.147
            m.pipe((x,y,PAVE+.042),(x,y,spring-.072),.049,'MW_Sill',9)
            for z in (PAVE+.195,PAVE+1.61,spring-.314):
                m.box((x,y-.053,z),(.114,.203,.041),'MW_Galv')
        for y in (mid-.91,mid+.91):
            m.pipe((x,y,spring-.177),(x,y,spring-.263),.091,'MW_Galv',10)
            m.pipe((x,y,spring-.259),(x,y,spring-.348),.093,'MW_Dome',10,.058)
    m.done()


def shed(world):
    """Follow the actual four-sided survey rather than a rectangular shell.
    Slight differences in skew and width at the ends are retained.
    """
    m = piece(world,'Dry side / steel lattice canopy',source=CANOPY_ID)
    a,b,c,d = COVER
    def p(t,u,h):
        x = a[0]*t+d[0]*(1-t)
        y = a[1]*t+d[1]*(1-t)
        v = b[0]*t+c[0]*(1-t)
        w = b[1]*t+c[1]*(1-t)
        return (v+u*(x-v),w+u*(y-w),h)
    low,high = PAVE+3.524,PAVE+4.317
    # At these stations u increases towards the harbour. UV construction
    # gives an upward-facing top, and the separate liner is visible from below.
    for i in range(18):
        t0,t1 = i/18.,(i+1)/18.
        for j in range(4):
            u0,u1 = j*.25,(j+1)*.25
            m.quad(p(t0,u0,high),p(t1,u0,high),p(t1,u1,high),p(t0,u1,high),
                   'MW_Sill' if j%2 else 'MW_Pearl')
            m.quad(p(t0,u0,high-.106),p(t0,u1,high-.106),p(t1,u1,high-.106),
                   p(t1,u0,high-.106),'MW_Galv')
        m.bar(p(t0,.006,high+.013),p(t0,.994,high+.013),.042,.037,'MW_Galv')
    for t in (0.,1.):
        m.bar(p(t,0.,high-.076),p(t,1.,high-.076),.126,.186,'MW_Pearl')
    for u in (0.,1.):
        m.bar(p(.0,u,high-.096),p(1.,u,high-.096),.167,.204,'MW_Pearl')
    for u in (.131,.861):
        for z in (low,high-.153):
            m.bar(p(0.,u,z),p(1.,u,z),.142,.156,'MW_Pearl')
        for i in range(54):
            t0,t1 = i/54.,(i+1)/54.
            z0,z1 = (low,high-.156) if i%2 else (high-.156,low)
            m.bar(p(t0,u,z0),p(t1,u,z1),.074,.073,'MW_Sill')
    for i,t in enumerate(np.linspace(.049,.952,9)):
        m.bar(p(t,.012,high-.239),p(t,.987,high-.239),.154,.182,'MW_Pearl')
        m.bar(p(t,.131,low),p(t,.861,low),.112,.172,'MW_Sill')
        for u,s in ((.131,1),(.861,-1)):
            a0 = p(t,u,PAVE)
            m.pipe(a0,p(t,u,low+.068),.137,'MW_Pearl',12)
            m.pipe(a0,p(t,u,PAVE+.214),.191,'MW_Iron',12,.155)
            m.pipe(p(t,u,low-.256),p(t,u,low),.137,'MW_Sill',12,.243)
            m.bar(p(t,u,low),p(t,u+s*.129,high-.18),.081,.078,'MW_Pearl')
        if i<8:
            m.bar(p(t+.018,.467,high-.231),p(t+.074,.467,high-.231),.128,.061,'MW_Galv')
            m.bar(p(t+.021,.467,high-.269),p(t+.071,.467,high-.269),.092,.019,'MW_Dome')
    m.done()


def furnish_west(world,marks,geo):
    """Populate decorative geometry, leaving navigation and shell metadata alone."""
    keep = {1117603245,1117603247,1240365457}
    ways = {int(r['id']):r['p'] for r in read('routes') if int(r['id']) in keep}
    if set(ways)!=keep:
        print('MAN FAI: check three mapped waterside ways before rebuilding',flush=True)
        return 0
    if (dist(ways[1117603245][-2],WEST)>.2 or dist(ways[1117603247][-2],EAST)>.2 or
            Polygon(ways[1240365457]).intersection(Polygon(RIM)).area<1750.):
        print('MAN FAI: updated quay boundary requires a new survey check',flush=True)
        return 0
    before = world.nf
    area = apron(world)
    piles = sum(outer_run(world,i,j) for i,j in RUNS)
    ticks = sum(stairs(world,*row) for row in FLIGHTS)
    transition(world)
    paving = precinct(world,ways,geo)
    arcade(world,ways[1117603245][0])
    shed(world)
    added = world.nf-before
    print('MAN FAI',round(area,2),'exposed deck,',round(paving,2),'quay paving,',
          piles,'exterior piles,',ticks,'treads,',added,'triangles',flush=True)
    return added
