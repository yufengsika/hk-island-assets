"""HK.06 / Statue Square, surface public realm.

All geometry sits on the existing outer rim of the station. The cut, the
lift banks, the two east bridges and every underground deck stay in square.
Central coordinates are in metres, Z is Hong Kong Principal Datum.
"""
from math import atan2, ceil, cos, hypot, pi, sin
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
from island import Site, cut
from square import sign
from wayfinding import _Type


NORTH=-365.
SOUTH=-493.631
EAST=71.172
SPURS=(-458.905,-421.815)
WINGS=(
    ('North',-15.981,-371.775,65.301,-360.021,1.286,.835),
    ('South',-15.981,-498.979,65.301,-487.328,1.286,.835),
    ('East',65.301,-498.979,81.981,-360.021,1.261,.883),
    ('West',-15.981,-487.328,-14.242,-371.775,.874,1.065),
)


def _palette(s):
    for k,v,m,r in (
        ('mortar','575d5a',.035,.664), ('joint','303b39',.124,.601),
        ('granite','b9b2a6',.053,.494), ('flame','afa99c',.063,.482),
        ('grey','a29f96',.038,.552), ('salt','b7b3a9',.069,.441),
        ('clay','9a8a76',.047,.504), ('plinth','858579',.052,.573),
        ('pale','d4c9b9',.065,.408), ('quartz','cabcaa',.103,.38),
        ('jet','283835',.19,.275), ('slate','4f5b5a',.102,.363),
        ('edge','697473',.41,.382), ('dark','213535',.339,.337),
        ('restrained','334848',.322,.338), ('nickel','a4ada7',.771,.271),
        ('satin','c1b6a0',.732,.301), ('bronze','956b42',.769,.282),
        ('gold','c59b5f',.733,.307), ('patina','396558',.415,.326),
        ('honey','b97d4a',.094,.433), ('teak','986441',.051,.483),
        ('darkwood','815433',.063,.48), ('pine','244d41',.041,.67),
        ('sage','476a47',.063,.635), ('lime','72903d',.031,.61),
        ('fern','508249',.021,.714), ('moss','3e6042',.039,.847),
        ('earth','44372e',.027,.88), ('flower','bc5849',.039,.53),
        ('white','e5ded0',.096,.403), ('accessible','d7a754',.43,.368),
        ('rubber','15221f',.101,.533), ('teal','17685c',.454,.283),
        ('ceramic','186063',.186,.192), ('pool','225057',.204,.174),
        ('pooltile','1d3d3e',.133,.277), ('glint','527572',.507,.171),
    ):
        s.mat('sg_'+k,'#'+v,metal=m,rough=r)
    for k,v,a in (('glass','9dbdb4',.227),('water','539697',.335),('smoke','558b8a',.354)):
        s.mat('sg_'+k,'#'+v,metal=.186,rough=.129,alpha=a)
    for k,v,e in (('lamp','ffe4b6',2.341),('led','f4e5c3',1.332),
                  ('arrow','d2f1dd',1.661),('text','f6efdb',.496)):
        s.mat('sg_'+k,'#'+v,rough=.356,emit=e)


def _finish(x):
    # Thirty millimetres over the last 1.2 m match the higher east paving.
    return 4.126+.030*min(1.,max(0.,(x-64.091)/1.21))


def _approach(x,y):
    """Feather the stone finish onto the original sill at each bridge mouth."""
    inset=min(x+16.,82.-x,y+499.,-360.-y)
    if y>-372. and (-.74<x<5.51 or 52.77<x<59.15):
        inset=min(inset,y+371.775)
    if x>=65.301 and min(abs(y-v) for v in SPURS)<3.84:
        inset=min(inset,x-65.301)
    return _finish(x)-.019*max(0.,1-min(1.,max(0.,inset)/.824))


def _geo(s,poly,z,mat):
    if poly.is_empty:
        return
    if poly.geom_type=='Polygon':
        if poly.area<.0001:
            return
        for t in constrained_delaunay_triangles(poly).geoms:
            pts=[(x,y,_finish(x)+z) for x,y in list(t.exterior.coords)[:3]]
            a,b,c=pts
            if (b[0]-a[0])*(c[1]-a[1])<(b[1]-a[1])*(c[0]-a[0]):
                pts.reverse()
            s.face(pts,mat)
    elif hasattr(poly,'geoms'):
        for child in poly.geoms:
            _geo(s,child,z,mat)


class Garden:
    def __init__(self,s,g,font):
        self.s=s
        self.font=font
        s.square_trees=[]
        s.square_lights=[]
        self.wings=unary_union([box(l,b,r,t) for _,l,b,r,t,_,_ in WINGS])
        # The manually reconstructed court is absent from the survey list.
        keep=[box(87.81,-506.91,143.8,-428.86),box(-7.185,-570.431,71.46,-501.69)]
        for key,kind,uid,name,b,t,x,y,parts,grade in g.get('sites',()):
            if t<=grade+.094 or b>grade+18:
                continue
            for rings,_ in parts:
                if not rings or len(rings[0])<3:
                    continue
                r=rings[0]
                if (min(p[0] for p in r)>86 or max(p[0] for p in r)<-20
                        or min(p[1] for p in r)>-356 or max(p[1] for p in r)<-503):
                    continue
                poly=Polygon(r,rings[1:])
                keep.append(poly if poly.is_valid else poly.buffer(0))
        self.existing=unary_union(keep)
        self.paved=self.wings.difference(self.existing)
        self.clear=unary_union([
            box(-16.,-366.594,82.,-363.406),box(-16.,-495.341,82.,-491.921),
            box(69.348,-499.,72.996,-360.),box(-1.365,-372.,6.019,-360.),
            box(51.118,-372.,60.882,-360.),box(-1.372,-499.,6.09,-487.),
            box(26.631,-499.,36.281,-487.),box(65.,-463.455,82.,-454.316),
            box(65.,-426.322,82.,-417.304)])
        self.booked=[]

    def make(self,label,x,y,a,width,depth):
        n=Site(self.s,x,y,_finish(x),a)
        p=Polygon([n.p(w*width*.5,h*depth*.5,0)[:2] for w,h in
                   ((-1,-1),(1,-1),(1,1),(-1,1))])
        if (not self.paved.covers(p) or self.clear.intersects(p)
                or any(q.intersects(p) for q in self.booked)):
            return None
        self.booked.append(p)
        self.group(label)
        return n

    def group(self,label):
        self.s.group('HK.06.SquareGarden.'+label)

    def caption(self,n,text,x,y,z,width,height,mat='sg_text',relief=.014):
        sign(self.s,self.font,text,n.p(x,y,z),(n.c,n.t),width,height,mat,relief)

    def light(self,n,key,xyz,w,d,power,colour=(1.,.848,.657)):
        self.s.square_lights.append(('06.Garden.'+key,n.p(*xyz),(w,d),power,colour,n.a))

    def tree(self,n,x,y,z,scale,yaw):
        pos=n.p(x,y,z)
        crown=Point(pos[:2]).buffer(2.51*scale,quad_segs=5)
        if crown.intersects(self.existing):
            return
        if any(hypot(u-pos[0],v-pos[1])<2.14*(size+scale)
               for u,v,_,size,_ in self.s.square_trees):
            return
        self.s.square_trees.append((*pos,scale,n.a+yaw))


def _flat(n,x,y,w,d,z,m):
    n.pane([(x-w*.5,y-d*.5,z),(x+w*.5,y-d*.5,z),
            (x+w*.5,y+d*.5,z),(x-w*.5,y+d*.5,z)],m)


def _flags(c):
    """Granite flags with exposed 16 mm vertical arrises and real shadow gaps."""
    for title,l,b,r,t,pitch,depth in WINGS:
        c.group('Paving.'+title)
        area=box(l,b,r,t)
        surf=c.paved.intersection(area)
        if surf.is_empty:
            continue
        # Split the expansion joint before the east apron; every field lies
        # on a plane, so its joints and raised flags retain a constant depth.
        if l<64.091<r:
            for p in (box(l,b,64.091,t),box(64.091,b,r,t)):
                _geo(c.s,surf.intersection(p),-.022,'sg_mortar')
        else:
            _geo(c.s,surf,-.022,'sg_mortar')
        cols,rows=round((r-l)/pitch),round((t-b)/depth)
        dx,dy=(r-l)/cols,(t-b)/rows
        for j in range(rows):
            y=b+dy*j+.009
            v=b+dy*(j+1)-.009
            shift=.5 if j%2 and title!='West' else 0.
            for i in range(-1 if shift else 0,cols):
                x=max(l,l+dx*(i+shift))+.009
                u=min(r,l+dx*(i+1+shift))-.009
                if u-x<.059:
                    continue
                tile=box(x,y,u,v)
                m=('sg_granite','sg_flame','sg_salt','sg_granite','sg_granite',
                   'sg_salt','sg_grey','sg_flame','sg_salt','sg_granite')[
                       (j*19+i*23+i*j*3)%10]
                if title=='West' or (title=='East' and i in (0,cols-1)):
                    m='sg_grey' if j%3 else 'sg_plinth'
                if not surf.covers(tile):
                    _geo(c.s,tile.intersection(surf),0.,m)
                    continue
                pts=[(px,py,_approach(px,py)) for px,py in ((x,y),(u,y),(u,v),(x,v))]
                c.s.face(pts,m)
                for k in (0,1):
                    p,q=pts[k],pts[k+1]
                    c.s.face([(p[0],p[1],p[2]-.023),(q[0],q[1],q[2]-.023),q,p],'sg_plinth')
    c.group('Paving.Dilation')
    for x in (7.728,18.091,29.718,42.641,49.103,62.026):
        for lo,hi in ((-498.89,-487.469),(-371.631,-360.098)):
            _band(c,(x,lo),(x,hi),.094,.004,'sg_edge')
            _band(c,(x,lo),(x,hi),.029,.006,'sg_rubber')
    for y in (-482.37,-468.04,-449.69,-437.25,-429.31,-414.71,-396.21,-383.45):
        _band(c,(65.44,y),(81.79,y),.108,.004,'sg_nickel')
        _band(c,(65.44,y),(81.79,y),.043,.007,'sg_joint')


def _band(c,p,q,width,z,m):
    x,y=p
    u,v=q
    d=hypot(u-x,v-y)
    if d<.012:
        return
    # Divide only at a change of crossfall, not at arbitrary sample points.
    if x<64.091<u or x<65.301<u:
        step=64.091 if x<64.091 else 65.301
        _band(c,p,(step,y+(v-y)*(step-x)/(u-x)),width,z,m)
        _band(c,(step,y+(v-y)*(step-x)/(u-x)),q,width,z,m)
        return
    a,b=-(v-y)*width/(2*d),(u-x)*width/(2*d)
    poly=Polygon([(x-a,y-b),(u-a,v-b),(u+a,v+b),(x+a,y+b)])
    if c.paved.covers(poly):
        c.s.face([(px,py,_approach(px,py)+z) for px,py in list(poly.exterior.coords)[:4]],m)
    else:
        _geo(c.s,poly.intersection(c.paved),z,m)


def _trace(c,p,q):
    x,y=p
    u,v=q
    d=hypot(u-x,v-y)
    dx,dy=(u-x)/d,(v-y)/d
    count=max(1,round(d/1.223))
    for j in range(count):
        t=j*d/count+.034
        end=(j+1)*d/count-.034
        for k in (-1,0,1):
            l=.083*k
            x0,y0=x+dx*t-dy*l,y+dy*t+dx*l
            x1,y1=x+dx*end-dy*l,y+dy*end+dx*l
            _band(c,(x0,y0),(x1,y1),.034,.016,'sg_accessible')
            # The tactile rib projects 16 mm beyond the adjacent stone.
            e,f=.016*dy,-.016*dx
            if c.paved.covers(Point(x0,y0)) and c.paved.covers(Point(x1,y1)):
                c.s.face([(x0+e,y0+f,_approach(x0,y0)),(x1+e,y1+f,_approach(x1,y1)),
                          (x1+e,y1+f,_approach(x1,y1)+.016),(x0+e,y0+f,_approach(x0,y0)+.016)],
                         'sg_bronze')


def _stud(c,x,y):
    for j in (-2,-1,0,1,2):
        for k in (-2,-1,0,1,2):
            a,b=x+j*.101,y+k*.101
            c.s.rod((a,b,_finish(a)+.003),(a,b,_finish(a)+.021),.026,'sg_accessible',n=6)


def _tactile(c):
    c.group('Paving.Guidance')
    for y,xs in ((NORTH,(-15.84,2.35,56.,EAST,81.837)),
                 (SOUTH,(-15.84,2.35,31.46,EAST,81.837))):
        for x,u in zip(xs,xs[1:]):
            _trace(c,(x+.246,y),(u-.246,y))
        for x in xs[1:-1]:
            _stud(c,x,y)
    ys=(-498.93,SOUTH,*SPURS,NORTH,-360.051)
    for y,v in zip(ys,ys[1:]):
        _trace(c,(EAST,y+.254),(EAST,v-.254))
    for y in SPURS:
        _trace(c,(65.35,y),(EAST-.245,y))
        _trace(c,(EAST+.245,y),(81.931,y))
        _stud(c,EAST,y)
    for x in (2.35,56.):
        _trace(c,(x,NORTH+.254),(x,-360.071))
    _trace(c,(2.35,-371.661),(2.35,NORTH-.254))
    _trace(c,(56.,-368.122),(56.,NORTH-.254))
    _trace(c,(55.,-368.403),(57.,-368.403))
    for x in (55.,57.):
        _trace(c,(x,-371.661),(x,-368.403))
    for x in (2.35,31.46):
        _trace(c,(x,-498.881),(x,SOUTH-.254))
        _trace(c,(x,SOUTH+.254),(x,-487.563))
    for v in (-371.573,-360.263):
        _band(c,(53.588,v),(58.412,v),.113,.009,'sg_bronze')


def _channel(c,p,q):
    """A satin grate with slotted side castings. Keep the drainage channel
    entirely within one level wing, clear of bridge noses and lift thresholds.
    """
    x,y=p
    u,v=q
    a=atan2(v-y,u-x)
    length=hypot(u-x,v-y)
    n=Site(c.s,x,y,_finish(x),a)
    n.box(length*.5,0,-.006,length,.213,.027,'sg_joint')
    for k in (-1,1):
        n.box(length*.5,k*.114,.004,length,.027,.018,'sg_nickel')
    count=ceil(length/1.88)
    step=length/count
    for j in range(count):
        n.box(j*step+.016,0,.005,.027,.219,.018,'sg_edge')
        for i in range(13):
            t=(j+(i+.5)/13)*step
            _flat(n,t,0,step*.039,.204,.012,'sg_edge')


def _drainage(c):
    c.group('Paving.Grates')
    for x,y,t in ((-15.721,-487.266,-371.822),(-14.534,-486.481,-373.305),
                  (81.593,-498.75,-463.551),(81.593,-454.229,-426.494),
                  (81.593,-416.983,-360.284),(65.604,-486.531,-463.228),
                  (65.604,-454.683,-425.974),(65.604,-417.538,-372.008)):
        _channel(c,(x,y),(x,t))
    for y in (-360.423,-498.544):
        for x,u in ((-15.641,-.335),(5.382,25.256),(37.761,50.886)):
            _channel(c,(x,y),(u,y))


def _seat(n,width,back=True):
    """Replaceable slats, sloped back and flat bent stainless arms."""
    for i in range(5):
        n.box(0,-.249+.119*i,.456,width,.103,.046,
              ('sg_teak','sg_honey','sg_teak','sg_darkwood','sg_teak')[i])
    count=max(2,ceil(width/1.797)+1)
    for j in range(count):
        x=(width-.396)*(j/(count-1)-.5)
        n.box(x,0,.046,.257,.548,.098,'sg_slate')
        n.box(x,0,.229,.112,.314,.346,'sg_edge')
        n.box(x,-.013,.406,.144,.596,.076,'sg_satin')
        n.beam((x,0,.199),(x,-.214,.409),.048,.094,'sg_nickel')
        if back:
            n.beam((x,.178,.266),(x,.38,.893),.061,.071,'sg_edge')
        if j==0 or j==count-1:
            n.beam((x,-.218,.408),(x,-.157,.697),.043,.052,'sg_nickel')
            n.box(x,.02,.695,.072,.389,.044,'sg_satin')
            n.beam((x,.194,.697),(x,.171,.405),.043,.052,'sg_nickel')
    if back:
        for j in range(3):
            n.box(0,.241+.04*j,.581+.121*j,width,.059,.108,'sg_honey' if j==1 else 'sg_teak')


def _station(c):
    """Freestanding canopy on the occupied part of the north ledge.

    The front faces north onto the accessible spine. Its frame does not
    straddle the void and it has no wall across either entry.
    """
    p=c.make('North.StationName',30.891,-369.112,pi,20.661,4.957)
    if p is None:
        return False
    # Honed dark stone plinth with a sloped bronze reveal above it.
    p.slab(cut(10.987,1.614,.253,0,.857),-.026,.238,'sg_slate')
    p.slab(cut(10.776,1.469,.238,0,.857),.224,.308,'sg_nickel')
    p.loft([(.293,cut(10.643,1.293,.198,0,.879)),
            (.531,cut(10.313,.926,.167,0,.879)),
            (3.168,cut(10.313,.926,.167,0,.879)),
            (3.329,cut(10.554,1.032,.181,0,.879))],'sg_jet')
    p.slab(cut(10.649,1.131,.156,0,.879),3.301,3.393,'sg_bronze')
    p.box(0,.394,1.936,9.763,.071,2.313,'sg_teal')
    for z in (.791,3.061):
        p.box(0,.343,z,9.791,.057,.041,'sg_gold')
    p.box(0,.327,1.809,7.112,.036,.017,'sg_satin')
    c.caption(p,'皇后像廣場',0,.316,2.363,6.144,.918,'sg_text',.039)
    c.caption(p,'STATUE SQUARE',0,.314,1.383,5.571,.451,'sg_text',.031)
    for signum in (-1,1):
        p.box(signum*4.879,.352,1.931,.051,.058,2.263,'sg_gold')
        p.box(signum*4.141,.338,1.94,.106,.074,1.774,'sg_patina')
        p.box(signum*4.141,.3,1.949,.029,.042,1.674,'sg_led')
        p.box(signum*4.954,.974,3.58,.224,.493,.49,'sg_dark')
        for v in (.433,1.316):
            p.box(signum*5.044,v,1.924,.102,.077,2.774,'sg_bronze')
        # Slatted wind screens turn away from the sign and expose two bays
        # for seating, with the interior of the atrium visible between fins.
        p.box(signum*7.713,1.319,.143,4.671,.56,.307,'sg_slate')
        p.box(signum*7.713,1.322,3.466,4.751,.274,.236,'sg_edge')
        for j in range(19):
            u=signum*(5.554+j*.237)
            ang=signum*(.39+.311*cos(j*.218))
            p.box(u,1.313,1.882,.077,.302,3.218,'sg_bronze' if j%4 else 'sg_gold',ang)
            if j in (0,9,18):
                p.box(u,1.389,1.931,.166,.183,3.826,'sg_dark')
        _seat(p.sub(signum*7.664,.479),3.728)
        p.box(signum*7.644,.513,.194,3.261,.134,.086,'sg_edge')
        p.box(signum*7.644,.436,.187,3.171,.024,.051,'sg_led')
    c.group('North.StationCanopy')
    # Shallow longitudinal bow, folded edge and glazed roof lights.
    def height(x,y):
        return 3.836+.313*cos(x*.151)-.125*y+.041*(y+.23)**2
    def front(x):
        return -1.983-.33*cos(x*.153)
    def v(x,f):
        return front(x)+(1.986-front(x))*f
    def edge(x,f,delta=0):
        y=v(x,f)
        return x,y,height(x,y)+delta
    pitch=20.292/20
    for j in range(21):
        x=-10.146+pitch*j
        for k in range(4):
            f=k/4
            t=f+.25
            p.beam(edge(x,f,-.055),edge(x,t,-.055),.064,.162,'sg_satin')
            if j==20:
                continue
            material='sg_smoke' if k in (0,2) else ('sg_patina' if k==3 else 'sg_slate')
            points=(edge(x+.013,f+.002),edge(x+pitch-.013,f+.002),
                    edge(x+pitch-.013,t-.002),edge(x+.013,t-.002))
            p.s.loft([[p.p(u,y,z+d) for u,y,z in points] for d in (-.047,.041)],material)
            p.beam(edge(x,f,.008),edge(x+pitch,f,.008),.054,.093,'sg_edge')
        if j<20:
            for f in (0,1):
                p.beam(edge(x,f,-.089),edge(x+pitch,f,-.089),.123,.273,'sg_bronze')
            p.beam(edge(x,0,-.228),edge(x+pitch,0,-.228),.068,.051,'sg_led')
            p.beam(edge(x,.536,-.16),edge(x+pitch,.536,-.16),.128,.114,'sg_dark')
            p.beam(edge(x+.093,.536,-.224),edge(x+pitch-.093,.536,-.224),
                   .062,.048,'sg_lamp')
            for f in (.276,.329,.382,.435):
                p.beam(edge(x,f,-.107),edge(x+pitch,f,-.107),.084,.091,'sg_honey')
        if j%5==0:
            if j not in (0,20):
                p.box(x,1.009,3.412,.193,.203,.61,'sg_dark')
            else:
                p.slab(cut(.333,.484,.069,x,1.141),-.01,.368,'sg_slate')
                p.box(x,1.141,1.968,.173,.262,3.43,'sg_edge')
            root=(x,1.141,3.367)
            p.beam(root,edge(x,.101,-.084),.132,.207,'sg_nickel')
            p.beam(root,edge(x,.981,-.052),.143,.206,'sg_nickel')
            p.rod((x,1.178,3.348),(x,1.092,3.587),.126,'sg_bronze')
    for j in (-1,0,1):
        c.light(p,'Sign.'+str(j),(j*6.52,-.56,3.533),5.934,1.637,168.)
    return True


def _arrows(n,x,y,z,w,m,signum):
    n.box(x,y,z,w*.902,.032,w*.093,m)
    for k in (-1,1):
        n.beam((x+signum*w*.454,y,z),(x+signum*w*.131,y,z+k*w*.32),
               w*.078,w*.077,m)


def _shaft_icon(n,x,y,z):
    for k in (-1,1):
        n.box(x+k*.254,y,z,.029,.035,.567,'sg_arrow')
        n.box(x,y,z+k*.267,.506,.035,.032,'sg_arrow')
        n.rod((x+k*.103,y-.024,z+.129),(x+k*.103,y+.016,z+.129),.056,'sg_led',10)
        n.box(x+k*.103,y,z-.062,.099,.054,.229,'sg_led')
        n.box(x+k*.103,y,z+.469,.037,.051,.219,'sg_led')
        for t in (-1,1):
            n.beam((x+k*.103,y,z+.469+k*.116),(x+k*.103+t*.072,y,z+.472),
                   .032,.037,'sg_led')


def _marker(c,x,y,yaw,number,side):
    n=c.make('Access.Blades',x,y,yaw,1.37,.881)
    if n is None:
        return
    n.slab(cut(1.204,.647,.116),-.027,.171,'sg_slate')
    n.slab(cut(1.086,.521,.095),.161,.234,'sg_nickel')
    n.slab(cut(1.031,.402,.083),.224,3.266,'sg_jet')
    n.slab(cut(1.029,.374,.066),3.264,3.316,'sg_gold')
    for k in (-1,1):
        a=n.sub(0,0,0,pi if k<0 else 0)
        a.box(.462,-.129,1.761,.073,.134,2.986,'sg_bronze')
        a.box(.471,-.208,1.763,.023,.047,2.853,'sg_led')
        a.box(0,-.206,2.871,.804,.057,.564,'sg_teal')
        if k==1:
            c.caption(a,'B5',0,-.246,2.867,.548,.348,'sg_text',.012)
        else:
            _arrows(a,0,-.249,2.883,.473,'sg_arrow',side*k)
        if number in (1,2):
            _shaft_icon(a,0,-.221,1.997)
        else:
            a.beam((-.291,-.231,1.931),(.291,-.231,2.371),.042,.061,'sg_led')
            for j in (-1,1):
                a.box(j*.269,-.23,2.149+j*.221,.198,.053,.061,'sg_led')
                a.rod((j*.136,-.247,2.246+j*.102),(j*.136,-.209,2.246+j*.102),
                      .051,'sg_arrow',10)
        _arrows(a,0,-.229,1.461,.586,'sg_led',side*k)
        a.box(0,-.218,1.172,.671,.043,.029,'sg_gold')
        for j in range(4):
            a.box(-.075,-.217,.756+.084*j,.321+.069*j,.033,.039,'sg_patina')


def _seat_wall(n,w,bench):
    """Two inset bands follow the real chamfer at each return."""
    n.slab(cut(w-.164,1.388,.247),-.024,.162,'sg_slate')
    n.slab(cut(w,1.532,.292),.148,.37,'sg_plinth')
    n.slab(cut(w+.017,1.549,.295),.369,.398,'sg_nickel')
    n.slab(cut(w+.036,1.571,.301),.397,.484,'sg_quartz')
    n.slab(cut(w-.32,1.236,.198),.483,.509,'sg_earth')
    for k in (-1,1):
        n.box(0,k*.694,.486,w-.635,.123,.039,'sg_slate')
        n.box(0,k*.702,.125,w-.649,.025,.041,'sg_led')
        if bench:
            n.box(0,k*.844,.389,w-.791,.309,.088,'sg_edge')
            for j in range(3):
                n.box(0,k*(.814+.106*j),.439,w-.714,.091,.063,
                      'sg_teak' if j==1 else 'sg_honey')
            for i in range(4):
                x=(w-.939)*(i/3-.5)
                n.beam((x,k*.693,.189),(x,k*.997,.394),.062,.083,'sg_edge')


def _bed(c,x,y,w,yaw,seed,trees=1,seated=False):
    n=c.make('Planting.Planters',x,y,yaw,w+.075,2.179 if seated else 1.611)
    if n is None:
        return
    _seat_wall(n,w,seated)
    for i in range(trees):
        off=(i/(trees-1)-.5)*(w-3.3) if trees>1 else 0.
        scale=.768+.059*((seed+2*i)%4)
        c.tree(n,off,0,.508,scale,2.316*seed+.859*i)
    # Clusters of broad blades standing at different heights. The deciduous
    # shade trees themselves use the same assets as the surrounding streets.
    count=max(4,int(w/.352))
    for j in range(count):
        x=(w-.92)*(j/(count-1)-.5)
        phase=seed*.657+j*2.43
        y=.228*cos(phase)
        height=.276+.093*sin(j*1.986+seed)
        for i in range(8):
            ang=phase+i*2.3996
            p=n.sub(x,y,.505,ang)
            h=height*(1+.27*cos(ang*1.432))
            span=.207+.084*sin(ang)
            width=.041+.028*abs(cos(ang*.83))
            mid=(span*.465,0,h*.737)
            tip=(span,0,h*(.812+.217*sin(ang)))
            m=('sg_pine','sg_fern','sg_lime','sg_sage')[(seed+j+i)%4]
            for k in (-1,1):
                a=(span*.472,k*width,h*.563)
                p.pane([(0.,0.,0.),mid,a][::k],m)
                p.pane([mid,tip,a][::k],m)
            if i==5 and (j+seed)%3==1:
                p.pane([mid,(tip[0]-.069,-.023,h+.044),(tip[0]+.024,.051,h+.075),tip],
                       'sg_flower')


def _ledge(c,n,width,depth,z,step,col):
    n.slab(cut(width,depth,min(.432,depth*.161)),z-.017,z+step-.034,col)
    n.slab(cut(width+.042,depth+.042,min(.44,depth*.161+.008)),
           z+step-.036,z+step,'sg_quartz')


def _pool(c,y,width,head):
    """The old plaza's reflecting basins reinterpreted as raised water
    tables on the east slab. The continuous public route runs west of them.
    """
    n=c.make('East.ReflectingCourt',76.748,y,pi/2,width+.128,4.703)
    if n is None:
        return
    _ledge(c,n,width,4.438,0,.171,'sg_plinth')
    _ledge(c,n.sub(0,.241),width-.589,3.758,.171,.143,'sg_slate')
    u=width-.973
    table=n.sub(0,-.166)
    table.slab(cut(u,2.4,.27),.311,.423,'sg_pooltile')
    table.slab(cut(u-.152,2.238,.202),.421,.443,'sg_pool')
    for k in (-1,1):
        table.box(0,k*1.171,.526,u-.484,.119,.236,'sg_jet')
        table.box(0,k*1.177,.652,u-.51,.142,.042,'sg_nickel')
        table.box(0,k*1.084,.591,u-.516,.038,.031,'sg_led')
        table.box((u/2-.052)*k,0,.523,.128,1.923,.241,'sg_jet')
        table.box((u/2-.052)*k,0,.652,.139,1.897,.042,'sg_nickel')
        for t in (-1,1):
            p=(k*(u/2-.06),t*.931,.528)
            q=(k*(u/2-.267),t*1.17,.528)
            table.beam(p,q,.124,.234,'sg_jet')
            table.beam((*p[:2],.652),(*q[:2],.652),.145,.042,'sg_nickel')
    # Shallow ceramic joints show through the translucent sheet. Small
    # perturbations are confined to the overflow end, not the entire court.
    m=max(8,int((u-.56)/.377))
    for i in range(m):
        table.box((i/(m-1)-.5)*(u-.581),0,.446,.012,2.199,.009,'sg_ceramic')
    for j in range(5):
        table.box(0,(j-2)*.399,.445,u-.301,.015,.009,'sg_ceramic')
    table.slab(cut(u-.209,2.214,.249),.468,.614,'sg_water')
    for i in range(6):
        x=-(u*.5-.933)+i*.324
        y0=.142*cos(i*3.442)
        for j in range(3):
            t=y0+(j-1)*.497
            table.pane([(x-.173,t,.616),(x+.061,t-.049,.618),
                        (x+.243,t-.027,.617),(x+.068,t+.043,.621)],'sg_glint')
    # Dark engraved end head, with a recessed bronze spill lip.
    if head:
        r=table.sub(-u*.5+.673,0)
        r.slab(cut(.932,1.854,.184),.426,.859,'sg_slate')
        r.slab(cut(.843,1.732,.162),.847,.938,'sg_bronze')
        for i in range(9):
            r.box(-.291+(i%3)*.274,(i//3-1)*.527,.962,.214,.474,.068,'sg_gold')
        r.box(.453,0,.797,.171,1.28,.048,'sg_gold')
        r.pane([(.524,-.599,.794),(.594,-.594,.611),
                (.594,.594,.611),(.524,.599,.794)],'sg_water')
    for k in (-1,1):
        a=n.sub(k*(width*.224),1.444,.318,pi)
        seatw=min(4.063,width*.396)
        a.box(0,0,.087,seatw-.118,.721,.189,'sg_plinth')
        for j in range(6):
            a.box(0,(j-2.5)*.124,.211,seatw,.109,.064,'sg_teak' if j%3 else 'sg_honey')
        for i in (-1,1):
            for j in range(4):
                a.box(i*(seatw*.5-.066),(j-1.5)*.141,.244,.028,.021,.008,'sg_nickel')
    for k in (-1,1):
        n.box(0,2.22*k,.089,width-.971,.028,.034,'sg_led')
    # Flush narrow metal toe cut into shorter construction segments.
    for i in range(9):
        n.box((i-4)*(width-.281)/9,-1.983,.174,.032,.351,.008,'sg_bronze')


def _pergola(c):
    """Thin paired ribs and laminated skylights, facing the atrium.
    All posts are on the east edge of the shaded seating bay.
    """
    a=c.make('East.ShadeGallery',76.935,-395.8,-pi/2,16.361,5.483)
    if a is None:
        return
    w=15.732
    y1=-2.616
    y2=2.537
    def profile(u,y):
        return 3.962-.151*y+.096*cos(u*.407)+.039*y*y
    for j in range(5):
        x=(j-2)*w*.25
        a.slab(cut(.561,.642,.112,x,1.789),-.021,.248,'sg_slate')
        a.slab(cut(.533,.611,.107,x,1.789),.224,.289,'sg_satin')
        a.box(x,1.786,1.361,.244,.321,2.397,'sg_bronze')
        a.box(x,1.716,.813,.297,.272,.973,'sg_dark')
        a.box(x,1.56,.776,.077,.048,.671,'sg_led')
        for k in (-1,1):
            a.beam((x+k*.074,1.766,1.914),(x+k*.174,-.839,profile(x,-.839)-.111),
                   .094,.146,'sg_edge')
            a.beam((x+k*.111,1.752,2.371),(x+k*.177,2.402,profile(x,2.402)-.111),
                   .093,.124,'sg_edge')
            for l in range(5):
                y=y1+(y2-y1)*l/5.
                t=y1+(y2-y1)*(l+1)/5.
                a.beam((x+k*.174,y,profile(x,y)-.089),
                       (x+k*.174,t,profile(x,t)-.089),.084,.21,'sg_nickel')
        a.rod((x-.222,1.777,2.337),(x+.222,1.777,2.337),.129,'sg_satin',10)
        a.rod((x,1.992,.059),(x,1.992,3.577),.068,'sg_patina')
        a.rod((x,1.992,3.511),(x,2.506,3.805),.072,'sg_patina')
        if j==4:
            continue
        mid=x+w/8
        a.box(mid,1.913,1.565,w/4-.451,.057,2.714,'sg_glass')
        for z in (.225,1.063,2.935):
            a.box(mid,1.903,z,w/4-.164,.094,.071,'sg_edge')
        for k in (-1,1):
            a.box(mid+k*1.741,1.913,1.573,.062,.115,2.776,'sg_bronze')
        _seat(a.sub(mid,.971),3.084)
        # Deliberate apertures between the solid cassettes. Underside
        # slats carry the fixtures while the roof sections drain to the spine.
        for i in range(5):
            y=y1+(y2-y1)*i/5.
            t=y1+(y2-y1)*(i+1)/5.
            x1=x+.029
            x2=x+w/4-.029
            poly=[(x1,y),(x2,y),(x2,t),(x1,t)]
            a.s.loft([[a.p(u,v,profile(u,v)+dz) for u,v in poly] for dz in (-.04,.052)],
                     'sg_glass' if i in (0,2,4) else 'sg_patina')
            a.beam((x,y,profile(x,y)),(x+w/4,y,profile(x+w/4,y)),.103,.123,'sg_satin')
            if i in (1,3):
                for b in range(6):
                    v=y+(t-y)*(b+.5)/6
                    a.beam((x+.14,v,profile(x,v)-.246),
                           (x+w/4-.14,v,profile(x+w/4,v)-.246),.087,.126,'sg_honey')
        a.beam((x,y1,profile(x,y1)-.073),(x+w/4,y1,profile(x+w/4,y1)-.073),
               .117,.199,'sg_bronze')
        a.beam((x,y2,profile(x,y2)-.061),(x+w/4,y2,profile(x+w/4,y2)-.061),
               .235,.184,'sg_edge')
        a.box(mid,-.722,3.707,3.367,.173,.142,'sg_dark')
        a.box(mid,-.722,3.622,3.219,.12,.041,'sg_lamp')
        for k in (-1,1):
            a.box(mid+k*1.364,-.722,3.889,.049,.072,.341,'sg_bronze')
        if j%2==0:
            c.light(a,'Gallery.'+str(j),(mid,-.311,3.331),3.643,2.833,118.)


def _lantern(n):
    """Narrow pedestrian lantern with replaceable leaf-shaped lower lens."""
    n.slab(cut(.293,.354,.063),-.024,.176,'sg_slate')
    n.slab(cut(.244,.295,.064),.173,.247,'sg_nickel')
    n.loft([(.219,cut(.176,.232,.044)),
            (3.873,cut(.113,.153,.03))],'sg_edge')
    n.box(0,-.117,.968,.093,.047,.423,'sg_patina')
    n.box(0,-.143,1.046,.046,.029,.128,'sg_gold')
    n.beam((0,-.014,3.191),(0,-.387,3.941),.113,.087,'sg_bronze')
    n.beam((0,-.001,3.822),(0,-.543,3.954),.113,.086,'sg_edge')
    n.loft([(3.897,cut(.295,.771,.101,0,-.616)),
            (3.981,cut(.352,.889,.129,0,-.611)),
            (4.057,cut(.234,.627,.099,0,-.541))],'sg_bronze')
    n.slab(cut(.242,.678,.077,0,-.646),3.862,3.91,'sg_lamp')
    for j in range(4):
        n.box(0,-.303-.118*j,4.059,.188,.036,.031,'sg_satin')


def _edge_furniture(c):
    for i,(x,y,yaw) in enumerate((
            (6.779,-362.158,0.),(19.548,-362.112,0.),(42.166,-362.112,0.),
            (50.035,-362.158,0.),(63.124,-362.158,0.),
            (7.488,-497.587,pi),(23.85,-497.679,pi),(38.343,-497.679,pi),
            (58.48,-497.689,pi),(66.674,-497.711,pi),
            (80.512,-488.404,-pi/2),(80.512,-466.074,-pi/2),
            (80.512,-452.617,-pi/2),(80.512,-428.238,-pi/2),
            (80.512,-415.575,-pi/2),(80.512,-386.814,-pi/2),
            (80.512,-368.608,-pi/2))):
        n=c.make('Lighting.Lanterns',x,y,yaw,.439,2.366)
        if n:
            _lantern(n)
    c.group('Lighting.BridgeEdges')
    for a,b in (((5.641,-371.448),(52.461,-371.448)),
                ((5.474,-487.644),(64.761,-487.644)),
                ((65.944,-486.756),(65.944,-462.898)),
                ((65.944,-454.949),(65.944,-425.734)),
                ((65.944,-417.798),(65.944,-372.669))):
        x,y=a
        u,v=b
        d=hypot(u-x,v-y)
        n=Site(c.s,x,y,_finish(x),atan2(v-y,u-x))
        n.box(d*.5,0,.021,d,.158,.079,'sg_edge')
        n.box(d*.5,0,.066,d,.126,.014,'sg_satin')
        count=ceil(d/2.264)
        for j in range(count):
            t=(j+.5)*d/count
            n.box(t,0,.076,d/count-.148,.073,.014,'sg_patina')
            if j%2==0:
                n.box(t,0,.082,d/count-.286,.036,.012,'sg_led')


def _plant(c):
    # Long sightline from the north to the main freestanding sign.
    # The foreground is kept free of crowns across the central lettering.
    for x,y,w,trees,seed in (
        (-8.892,-369.286,8.712,2,2),(13.985,-369.119,8.906,2,4),
        (45.441,-369.411,5.439,1,3),(62.552,-369.22,2.629,1,5),
        (13.566,-362.098,8.367,2,1),(46.358,-362.011,5.899,1,8),
        (-9.438,-362.14,6.692,1,15),
        (-9.116,-489.913,8.141,2,12),(12.153,-489.774,8.395,2,9),
        (21.538,-489.707,7.602,1,6),(41.388,-489.761,8.163,2,14),
        (52.176,-489.638,9.169,2,13),(60.935,-489.722,4.122,1,8),
        (16.884,-497.27,9.978,2,9),(47.024,-497.271,10.217,2,17)):
        _bed(c,x,y,w,0.,seed,trees,True)
    # East planting is set back from the two cross-bridges. No trees,
    # seats or posts are added to the narrow strip behind the lift bank.
    for x,y,w,trees,seed in (
        (67.648,-478.329,9.794,2,1),(67.573,-469.206,5.361,1,8),
        (67.479,-447.192,9.361,2,4),(67.642,-433.337,8.114,2,2),
        (67.521,-410.821,8.612,2,5),(67.692,-394.589,9.379,2,7),
        (67.523,-379.669,7.592,1,3),(76.821,-409.684,7.223,1,9),
        (76.779,-378.236,8.742,2,8),(76.816,-369.443,3.642,1,6)):
        _bed(c,x,y,w,pi/2,seed,trees,True)


def _cameras(c):
    c.s.camera('06.Garden.NorthEntry',(25.308,-360.794,5.737),
               (30.711,-369.472,6.052),lens=24)
    c.s.camera('06.Garden.EastBridge',(80.271,-459.719,5.785),
               (61.39,-454.321,2.694),lens=26)
    c.s.camera('06.Garden.Overlook',(78.152,-376.841,47.662),
               (47.545,-441.972,-3.541),lens=31)


def build(s,g):
    _palette(s)
    font=_Type()
    try:
        c=Garden(s,g,font)
        _flags(c)
        _drainage(c)
        _tactile(c)
        primary=_station(c)
        _marker(c,7.851,-369.249,pi,1,1)
        _marker(c,49.857,-369.147,pi,3,-1)
        _marker(c,67.344,-465.362,pi/2,2,1)
        _marker(c,67.424,-427.854,pi/2,4,1)
        _pool(c,-475.193,13.67,False)
        _pool(c,-441.021,17.43,True)
        _pergola(c)
        _plant(c)
        _edge_furniture(c)
        _cameras(c)
        print('06 SQUARE GARDEN',round(c.paved.area,2),'m2 rim',
              'station marker',primary,len(s.square_trees),'trees',
              len(s.square_lights),'lights',len(c.booked),'placements',flush=True)
    finally:
        font.close()
