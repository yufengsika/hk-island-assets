from studio import *
import shapely as sh
from shapely.geometry import shape
from shapely.affinity import translate,rotate
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import subprocess
source='Building data © HKSAR Government and relevant organisations, Lands Department, CSDI Portal. Model interpretation by HK Island Assets.'
db=json.loads((SRC/'HK1980/Central_14_v1.0.geojson').read_text())
data={a['properties']['id']:a for a in db['features']}
def layout(k):
    f=data[k];d=f['properties'];geom=shape(f['geometry']);poly=max(geom.geoms,key=lambda g:g.area)
    poly=translate(poly,-d['e'],-d['n']);pairs=list(poly.exterior.coords)
    a,b=max(zip(pairs,pairs[1:]),key=lambda z:math.dist(*z));ang=atan2(b[0]-a[0],b[1]-a[1])
    if ang>pi/2:ang-=pi
    if ang<-pi/2:ang+=pi
    simp=rotate(poly,ang,origin=(0,0),use_radians=True)
    return d,simp,ang
def railing(m,a,b,z,h=.99,style='PortGreen',gap=1.55):
    va=V((*a,z));vb=V((*b,z));nn=ceil((va-vb).length/gap)
    m.tube(va+V((0,0,h)),vb+V((0,0,h)),.037,style,10)
    for k in (.14,.8):
        d=V((0,0,h*k));m.rail(va+d,vb+d,.029,.038,style)
    for i in range(nn+1):
        p=va.lerp(vb,i/nn);m.box(p+V((0,0,h/2)),(.049,.049,h),style)
        if i<nn:
            for j in range(1,8):
                q=va.lerp(vb,(i+j*.125)/nn)
                m.box(q+V((0,0,h*.465)),(.019,.019,h*.66),style)
def arched(m,x,y,b,r,h,name='PortGreen',grids=8):
    z=b+h
    arc=[(x+r*cos(i*pi/36),z+r*sin(i*pi/36)) for i in range(37)]
    m.prism([(x-r,b),(x+r,b)]+arc,y-.018,y+.024,'DeepGlass',1)
    for rad,th,off,color in [(r,.063,-.08,name),(r+.102,.077,-.034,'Verdigris'),(r+.182,.034,-.02,'Sandstone')]:
        path=[(x+rad,y+off,b)]+[(x+rad*cos(i*pi/46),y+off,z+rad*sin(i*pi/46)) for i in range(47)]+[(x-rad,y+off,b)]
        m.path(path,th,color,8)
    m.box((x,y-.042,b),(r*2+.35,.26,.12),'Verdigris')
    for i in range(1,grids):
        u=(2*i/grids-1)*r
        top=z+sqrt(max(0,r*r-u*u))
        m.box((x+u,y-.043,(b+top)/2),(.058 if i%2 else .09,.085,top-b),name)
    for i in range(1,ceil((r+h)/.68)):
        dz=i*.68-h;half=r if dz<0 else sqrt(max(0,r*r-dz*dz))
        m.box((x,y-.046,z+dz),(half*2,.075,.047),name)
def clock(m,x,y,z,rad):
    for d,r,k in [(0,rad*1.11,'Verdigris'),(.055,rad,'DarkJade'),(.08,rad*.94,'Pearl')]:
        m.tube((x,y-d+.02,z),(x,y-d-.044,z),r,k,64)
    for r,k in [(.96,'Brass'),(.91,'Graphite'),(.71,'Graphite')]:
        m.ring((x,y-.13,z),(0,1,0),rad*r,.012,k,72,6)
    for i in range(60):
        a=i*tau/60
        m.box((x+rad*.816*sin(a),y-.143,z+rad*.816*cos(a)),(.035 if i%5==0 else .01,.018,.158*rad if i%5==0 else .035*rad),'Shadow',(0,a,0))
    for l,w,a in [(.69,.036,1.15),(.43,.057,4.98)]:
        m.box((x+rad*l*.38*sin(a),y-.166,z+rad*l*.38*cos(a)),(w,.036,l*rad),'Black',(0,a,0))
    m.tube((x,y-.146,z),(x,y-.2,z),.048,'Brass')
def landmark(f,b,xf,yf):
    wall=Mesh('P7_Arcade_Stucco');ribs=Mesh('P7_Semicircle_Mullions');trim=Mesh('P7_Cornices');p=Mesh('P7_ClockTower')
    y=yf+.04
    wall.box((0,y+1.99,6.03),(14.22,3.87,4.82),'Calcite')
    wall.box((0,y+2.32,8.71),(7.45,4.38,.99),'Calcite')
    for x in [-6.85,-3.63,3.63,6.85]:
        top=9.48 if abs(x)<4 else 8.8
        trim.box((x,y-.092,(top+3.54)*.5),(.33,.31,top-3.54),'Verdigris')
        trim.box((x,y-.092,top-.08),(.54,.49,.16),'PortGreen')
        trim.box((x,y-.092,4.08),(.54,.44,.19),'PortGreen')
    for x in [-5.22,5.22]:
        arched(ribs,x,y-.027,4.35,.79,1.88,'DarkJade',4)
        for k in (-1,1):
            trim.box((x+k*1.18,y-.068,6.23),(.23,.08,3.77),'Pearl')
            trim.box((x+k*1.18,y-.104,7.92),(.37,.11,.11),'Sandstone')
    arched(ribs,0,y-.029,4.035,2.93,.58,'DarkJade',10)
    for h,w,d,col in [(3.64,14.51,.22,'PortGreen'),(3.88,14.7,.15,'Verdigris'),(8.24,14.64,.12,'Verdigris'),(8.39,14.74,.1,'PortGreen'),(9.14,7.6,.19,'Verdigris'),(9.29,7.82,.11,'DarkJade')]:
        if h in (8.24,8.39):
            for side in (-1,1):trim.box((side*5.395,y-.07,h),((w-7.05)*.5,.49,d),col)
        else:trim.box((0,y-.07,h),(w,.49,d),col)
    for x in (-5.27,5.27):railing(trim,(x-1.37,y+.24),(x+1.37,y+.24),8.44,.39,'PortGreen',1)
    # Independent tower envelope and four dial faces
    yy=y+2.19
    for z,w,t,c in [(9.14,3.1,.32,'Canopy'),(10.52,2.54,2.58,'Verdigris'),(11.68,2.85,.15,'Calcite'),(11.85,3.08,.2,'PortGreen'),(12.03,2.77,.14,'Verdigris')]:
        p.box((0,yy,z),(w,w,t),c)
    for j in range(4):
        p.mx=Mat.Translation((0,yy,0))@Mat.Rotation(j*pi/2,4,'Z')
        clock(p,0,-1.294,10.49,.901)
        for sig in [-1,1]:
            p.box((1.15*sig,-1.26,10.51),(.21,.23,2.29),'Canopy')
            p.box((1.15*sig,-1.26,11.49),(.36,.36,.17),'PortGreen')
    p.mx=Mat.Identity(4)
    p.ell((0,yy,12.02),(1.26,1.26,.68),'Pearl',40,18)
    p.cyl(0,yy,12.825,.04,.35,'Steel',12)
    p.finish(.009);wall.finish(.022);ribs.finish(.004);trim.finish(.009)
    label='CENTRAL PIER'
    for i,ch in enumerate(label):
        if ch==' ':continue
        a=(i-(len(label)-1)/2)*.176
        text3('Letter_%02d'%i,ch,(3.472*sin(a),y-.09,4.622+3.472*cos(a)),.41,'Vermilion',(pi/2,a,0),depth=.038)
    typ=cjk()
    if typ:
        for i,ch in enumerate('中環碼頭'):
            text3('HK_%s'%i,ch,((i-1.5)*.96,y-.07,8.764),.795,'Vermilion',font=typ,depth=.029)
    # Enclosed sunshade with slender painted struts
    a=Mesh('P7_Canopy_Fascia');g=Mesh('P7_Awning_Ribs')
    a.box((0,y-.606,3.732),(14.5,1.832,.082),'Canopy',(radians(19),0,0))
    for j in range(19):
        x=-7.2+.8*j
        g.rail((x,y-1.494,3.415),(x,y+.241,4.02),.034,.077,'Verdigris')
        if j%3==0:g.tube((x,y-.01,2.96),(x,y-1.38,3.406),.032,'DarkJade',10)
    a.box((0,y-1.48,3.396),(14.6,.21,.18),'DarkJade');a.finish(.012);g.finish(.004)

def build_pier(k):
    clean();d,g,ang=layout(k);xmin,ymin,xmax,ymax=g.bounds;h=d['dz'];w=min(abs(xmin),abs(xmax));q=k=='P7';i=int(k[1:])
    deck=Mesh(k+'_Landing_Slabs');posts=Mesh(k+'_Columns');s=Mesh(k+'_Soffit');ra=Mesh(k+'_Rails');hood=Mesh(k+'_Roof');desk=Mesh(k+'_Hall');lightbar=Mesh(k+'_Utilities')
    f=3.55 if q else min(4.18,h*.44);top=7.34 if q else h-.68
    poly=list(g.exterior.coords)[:-1]
    deck.prism(poly,0,.088,'Terrazzo')
    if not q:deck.prism(poly,f-.3,f,'Concrete')
    else:
        opening=g.difference(sh.box(-2.42,ymin+1.2,2.42,ymin+11.75))
        # Keep an open stair void with two slab cheeks
        for part in [sh.box(-30,ymin-1,-2.42,ymin+11.75),sh.box(2.42,ymin-1,30,ymin+11.75),sh.box(-30,ymin+11.75,30,ymax+1),sh.box(-2.42,ymin-1,2.42,ymin+1.2)]:
            cut=g.intersection(part)
            if cut.area>.01:deck.prism(list(cut.exterior.coords),f-.27,f,'Concrete')
    for j in range(12):
        y=ymin+8.1+(ymax-ymin-8.9)*j/11
        for x in [-w+.7,-5.38,5.38,w-.7]:
            posts.cyl(x,y,top*.5+.026,.205,top-.052,'Pearl',20)
            for z in [0,f]:
                posts.cyl(x,y,z+.23,.25,.46,'Granite',20)
                posts.cyl(x,y,z+.46,.248,.054,'Verdigris',20)
                posts.cyl(x,y,z+f-.49,.221,.23,'Calcite',20,.306)
        for z in [f-.23,top-.19]:
            s.box((0,y,z),(w*2-.46,.31,.3),'Calcite')
            for u in [-8,0,8]:lightbar.box((u,y,z-.167),(1.81,.13,.055),'LED')
    for side in [-1,1]:
        for z in (.093,f):
            for j in [0,1,2]:
                y1=ymin+8.44+j*23.33
                railing(ra,(side*(w-.39),y1),(side*(w-.39),min(y1+20,ymax-.63)),z,1.04,'PortGreen',2.18)
        for zz in [f-.042,top-.105]:
            hood.box((side*(w-.06),3,zz),(.2,ymax*2-5.7,.35),'DarkJade' if q else 'Steel')
        for x in [-3.81,3.81]:
            if side==1:posts.box((x,ymin+.62,f*.49),(.36,.42,f),'Calcite')
    for x in [-6.68,-3.17,3.17,6.68]:
        posts.box((x,ymin+1.03,1.59),(.54,.53,3.03),'Calcite')
        posts.box((x,ymin+1.03,.49),(.66,.64,.87),'Granite')
        posts.box((x,ymin+1.03,3.04),(.81,.75,.34),'Verdigris')
    for y in [ymin+5.33,ymin+6.21]:
        for x in [-6,6]:lightbar.box((x,y,3.13),(1.5,.098,.084),'LED')
    for z in [.08,.19,2.96,3.07]:
        lightbar.tube((w-.93,-30,z),(w-.93,36,z),.032,'Steel',8)
    # roof is clipped to the authentic terminal polygon
    hood.prism(poly,top-.1,top+.1,'Canopy' if q else 'Silver')
    for x in range(-int(w),int(w)+1):
        y1=ymin+(max(0,abs(x)-6)*1.13 if q or i==8 else 2.35)
        hood.box((x,(ymax+y1)/2,top+.135),(.052,ymax-y1,.082),'Verdigris' if q else 'Pearl')
    for side in [-1,1]:
        hood.box((side*5.6,1,top+.256),(1.4,52,.31),'Verdigris' if q else 'Steel')
        hood.box((side*5.6,1,top+.443),(1.64,52.3,.095),'Pearl')
        for j in range(44):s.box((side*5.6,-24+j*1.16,top+.268),(1.47,.117,.334),'Aluminium')
    if q:
        landmark(f,top,0,ymin)
        p7detail(ymin,ymax,w,top,f)
    else:
        desk.box((0,ymin+5,top-.66),(w*1.69,5.8,1.38),'Pearl')
        desk.box((0,ymin+2,top-.75),(w*1.68,.35,.95),'PortGreen' if i<6 else 'Navy')
        text3('Pier_Number','PIER     '+num_pier(k),(0,ymin+1.804,top-.75),.68,'Enamel')
        for x in (-w*.64,w*.64):
            for z in (1.55,f+1.44):desk.box((x,ymin+3.5,z),(3.34,.19,2.62),'Glass')
        for x in (-w*.68,0,w*.68):hood.box((x,2,top+.39),(.72,7.8,.58),'Aluminium')
    stairs=Mesh(k+'_Central_Stairs')
    if q:
        for j in range(22):
            stairh=(f-.088)*(j+1)/22
            stairs.box((0,ymin+3.1+.39*j,.088+stairh/2),(4.73,.397,stairh),'Granite')
            stairs.box((0,ymin+2.936+.39*j,.09+stairh),(4.73,.057,.014),'Sandstone')
        for x in [-2.27,0,2.27]:
            for j in range(0,22,3):stairs.cyl(x,ymin+3.11+j*.39,.667+(f-.088)*j/22,.031,.94,'Steel',12)
            stairs.tube((x,ymin+2.89,1.13),(x,ymin+11.72,4.62),.055,'Steel',16)
        for x in [-2.46,2.46]:railing(ra,(x,ymin+1.16),(x,ymin+11.62),f)
        stairs.finish(.011)
    for j in range(8):
        x=-3.8+j*1.06;desk.box((x,-14,.602),(.25,1.53,1.08),'Steel')
        desk.box((x,-14,1.18),(.27,1.53,.079),'Graphite')
        desk.box((x,-14.789,.96),(.152,.022,.18),'Signal')
        if j!=7:desk.box((x+.532,-13.94,.67),(.808,.041,.68),'Clear')
    for side in [-1,1]:
        desk.box((side*8.19,-21,1.45),(3.7,6.2,2.71),'PortGreen')
        desk.box((side*8.19,-24.14,1.67),(3.53,.126,1.14),'Glass')
        desk.box((side*8.19,-24.28,1.05),(3.81,.46,.11),'Steel')
        for j in range(12):desk.box((side*(6.51+j*.301),-24.171,.56),(.294,.088,.853),'TileLight' if j%4==1 else 'Tile')
    deck.finish(.012);posts.finish(.012);s.finish(.009);ra.finish();hood.finish(.006);desk.finish(.008);lightbar.finish()
    return d,g,ang
def num_pier(k):return k[1:]
def info(k,d,ang):
    return {'pin':k,'base_mPD':d['base'],'roof_mPD':d['top'],'pivot_HK1980':[d['e'],d['n']],'rotation_z_deg':round(-math.degrees(ang),6),'measured_height_m':d['dz']}
def produce(keys=('P7',)):
    try:
        subprocess.run(['curl','--retry','1','-fLsS','--max-time','28','-o','/tmp/HKFont.otf','https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/OTF/TraditionalChineseHK/NotoSansCJKhk-Medium.otf'],check=True)
    except:print('CJK font unavailable')
    for k in keys:
        d,g,ang=build_pier(k)
        id='SM_CentralPier_'+k
        export('Piers',id,d['cn'],'Footprint, centroid and vertical envelope from government data. Decks, gates and upper structures are authored interpretations.',source=source,extras=info(k,d,ang))
        if k=='P7':
            render(id,(14.9,-68,7.3),(0,-34.62,5.91),39,1140,1.69,env='day',samples=8)
            render(id+'_Reverse',(-50,-82,37),(0,-6,3.7),38,1060,1.65,env='day',samples=6)
            render(id+'_Arcade',(10,-35.1,1.51),(8.22,-21,1.48),26,1100,1.7,env='arcade',back=False,samples=10)

def p7detail(ymin,ymax,w,top,f):
    # Wrap the cut street corners and build the covered upper galleries
    irons=Mesh('P7_Eaves_Brackets');wall=Mesh('P7_Returns');roof=Mesh('P7_Vents_And_Gutters');gear=Mesh('P7_HVAC');seat=Mesh('P7_Benches');shop=Mesh('P7_Concession');signs=Mesh('P7_Promenade_7')
    for sign in [-1,1]:
        a=(sign*7.23,ymin+.17);b=(sign*(w-.055),ymin+7.74)
        for level in [f,top]:
            wall.rail((*a,level),(*b,level),.31,.27,'Verdigris')
        for level in [3.315,top-.26]:
            wall.rail((*a,level),(*b,level),.38,.123,'PortGreen')
        for v in range(1,6):
            x,y=(a[0]+(b[0]-a[0])*v/5,a[1]+(b[1]-a[1])*v/5)
            wall.cyl(x,y,top*.5+.025,.143,top-.15,'Pearl',16)
            for z in [.18,3.03,4.04,top-.35]:
                wall.cyl(x,y,z,.17,.26,'Canopy',16)
            xx,yy=x+(a[0]-b[0])/5,y+(a[1]-b[1])/5
            wall.rail((x,y,f+.414),(xx,yy,f+.414),.17,.89,'Calcite')
            wall.rail((x,y,f+.904),(xx,yy,f+.904),.24,.13,'PortGreen')
            wall.rail((x,y,top-.61),(xx,yy,top-.61),.13,.61,'Canopy')
            for n in range(1,6):
                px=x+(xx-x)*n/6;py=y+(yy-y)*n/6;irons.cyl(px,py,top-.601,.018,.55,'Verdigris',6)
            irons.tube((x,y,2.42),(x+sign*.54,y-.49,3.295),.042,'DarkJade',8)
        wall.rail((a[0]+sign*.31,a[1]-.34,3.365),(b[0]+sign*.31,b[1]-.34,3.365),1.03,.107,'Canopy')
        for y in [-31,-21,-11,-1,9,19,29,37]:
            roof.tube((sign*(w-.57),y,.4),(sign*(w-.57),y,top+.18),.064,'Steel',12)
            for z in [.64,3.15,f+.94,top-.52]:
                roof.cyl(sign*(w-.57),y,z,.083,.095,'PortGreen',10)
        for j in range(5):
            x=sign*9.18;y=-23+j*12
            gear.box((x,y,top+.488),(1.84,2.69,.68),'Concrete')
            for n in range(8):
                gear.box((x,y-1.27+n*.36,top+.68),(2.14,.22,.28),'Steel',(radians(27),0,0))
            for n in (-.56,.56):
                gear.cyl(x,y+n,top+1.03,.458,.26,'Aluminium',20)
                gear.cyl(x,y+n,top+1.166,.376,.028,'Graphite',24)
                for r in (.09,.19,.32,.39):gear.ring((x,y+n,top+1.187),(0,0,1),r,.012,'Steel',20,6)
                for angle in (0,pi*.5):gear.box((x,y+n,top+1.19),(.8,.021,.011),'Silver',(0,0,angle))
        for y in (-27,-22,-17,-12,-7,-2,3,8,13,18,23,28,33):
            x=sign*(w-1.78)
            for zz in (.097,f):
                for j in range(6):
                    seat.box((x+sign*j*.084,y,zz+.429),(.078,2.75,.035),'Oak' if j%3 else 'Teak')
                for j in range(5):
                    seat.box((x+sign*(.467+j*.016),y,zz+.518+j*.1),(.043,2.75,.088),'Teak')
                for t in (-1.15,1.15):
                    seat.box((x+sign*.22,y+t,zz+.212),(.34,.071,.42),'DarkJade')
                    seat.box((x+sign*.451,y+t,zz+.675),(.05,.06,.62),'PortGreen')
        for z in (0,f):
            y=-27 if z==0 else -26.75
            if z:
                shop.box((sign*6.73,y,z+1.43),(4,4.67,2.84),'Tile')
                shop.box((sign*6.73,y-2.37,z+1.63),(3.64,.139,1.14),'Glass')
            else:
                shop.box((sign*6.73,y+1.95,1.61),(4,.22,3.05),'Calcite')
                shop.box((sign*6.73,y,.49),(4,4.7,.96),'PortGreen')
                for dx in [-1,1]:shop.box((sign*6.73+1.95*dx,y,1.612),(.114,4.66,3.09),'Canopy')
            shop.box((sign*6.73,y-2.57,z+1.01),(3.93,.64,.11),'Silver')
            for n in range(16):
                shop.box((sign*(4.91+n*.245),y-2.377,z+.49),(.231,.065,.934),'TileLight' if n%4==2 else 'Tile')
        for t in [.2,.6,.94]:
            roof.tube((sign*3.3,ymin+4.3,top+t),(sign*3.3,ymin+7.24,top+t),.043,'Aluminium',8)
        railing(roof,(sign*3.5,ymin+4.5),(sign*3.5,ymin+9.85),top+.105,.84,'PortGreen')
    # awning ribs, joined signs and warm downlights
    for i in range(23):
        x=-6.98+i*.635
        irons.rail((x,ymin-1.446,3.51),(x,ymin+.032,4.01),.035,.076,'DarkJade')
    for x in [-6.2,-4.47,-1.87,0,1.87,4.47,6.2]:
        irons.tube((x,ymin-.36,3.385),(x,ymin-.36,3.548),.155,'PortGreen',12)
        irons.cyl(x,ymin-.36,3.371,.119,.021,'LED',16)
    for x in (-5.11,5.11):
        signs.box((x,ymin+.849,2.799),(2.537,.18,.513),'DarkJade')
        for dx in (-.95,.95):signs.box((x+dx,ymin+.849,3.17),(.041,.039,.3),'Steel')
        text3('Direction','PIER    7' if x<0 else 'FERRY    7',(x,ymin+.738,2.797),.328,'Pearl')
    # narrow fluted bands on street returns and facade drip edges
    for x in (-6.59,-3.94,3.94,6.59):
        for j in range(5):wall.box((x+.031*j,ymin-.103,6.121),(.017,.032,3.69),'Sandstone')
    for x in (-6.64,-3.25,3.25,6.64):
        for j in range(8):
            wall.box((x,ymin+.749,.114+j*.096),(.654,.027,.087),'Granite' if j%3 else 'Aluminium')
    complete_booth(ymin,irons,shop)
    irons.finish(.003);wall.finish(.007);roof.finish();gear.finish();seat.finish();shop.finish(.006);signs.finish(.012)
    physical_texture('Calcite','plastered_wall_02',2.68)
    physical_texture('Terrazzo','concrete_floor_01',3.26)
def complete_booth(ymin,s,m):
    typ=cjk()
    for side in (1,-1):
        x=side*6.73;y=-29.45
        m.box((x,y+.125,2.746),(4.03,.414,.951),'Tile')
        m.box((x,y-.112,2.688),(4.079,.097,.47),'DarkJade')
        for z in [2.459,2.927]:s.box((x,y-.169,z),(4.065,.037,.042),'Brass')
        text3('FerryTickets','TICKETS' if side>0 else 'INFORMATION',(x+.324,y-.169,2.694),.27,'Pearl')
        if typ:text3('Sales','售票處' if side>0 else '詢問處',(x-.992,y-.169,2.699),.312,'Pearl',font=typ)
        for j in range(13):
            for n in range(6):
                m.box((x-1.803+j*.30,y-.002,.163+n*.147),(.294,.048,.142),['TileLight','DarkJade','Tile','Tile','Tile','Tile'][(j*19+n*j*3+n)%6])
        for t in [-1.95,-1.82,-.67,.67,1.82,1.95]:
            s.box((x+t,y,1.712),(.064,.11,1.394),'Steel')
        for z in [1.08,2.105,2.282]:s.box((x,y, z),(4.006,.11,.054),'Steel')
        for dx in [-1.26,0,1.26]:
            m.box((x+dx,y+.016,1.658),(1.121,.027,.877),'Clear')
            m.box((x+dx,y+.116,2.177),(1.121,.022,.11),'Panel')
            s.box((x+dx,y-.045,1.22),(1.181,.05,.053),'Silver')
            s.box((x+dx,y-.113,1.076),(.48,.335,.013),'Chrome')
            s.box((x+dx,y+.786,1.281),(.44,.076,.325),'Graphite')
            s.box((x+dx,y+.68,1.101),(.06,.063,.211),'Steel')
            s.box((x+dx,y+.548,1.057),(.286,.242,.042),'Seal')
            s.box((x+dx-.369,y-.053,1.183),(.13,.103,.182),'Panel')
            s.box((x+dx-.369,y-.109,1.196),(.101,.008,.07),'Signal')
            s.box((x+dx+.341,y+1.52,.778),(.427,.089,.571),'Fabric')
            s.box((x+dx+.341,y+1.36,.637),(.427,.514,.09),'Fabric')
            s.cyl(x+dx+.341,y+1.36,.36,.048,.55,'Chrome')
            s.tube((x+dx,y-.044,1.55),(x+dx,y+.03,1.55),.098,'Steel',20)
            for j in range(4):s.box((x+dx,y-.051,1.507+j*.028),(.121,.014,.01),'Graphite')
        for n in range(4):
            s.box((x-1.56+n*1.059,y-.166,2.351),(.944,.081,.037),'LED')
        clock(m,x,y+4.259,2.033,.38)
        for xx in [-1.276,1.276]:
            s.box((x+xx,y+4.217,1.691),(1.114,.062,1.207),'Navy')
            for i in range(3):
                s.box((x+xx-.314+i*.312,y+4.174,1.72),(.286,.027,.87),'Paper')
        for n in range(12):s.box((x+2.03*side,y+.37+n*.35,1.623),(.031,.027,2.963),'PortGreen')
        railing(s,(side*5.44,-32.47),(side*5.44,-30.25),.1,.93,'Steel',1.13)
        railing(s,(side*7.37,-32.47),(side*7.37,-30.25),.1,.93,'Steel',1.13)
        # suspended lamps and electrical conduit
        for x1 in (9.117,11.511):
            xx=x1*side
            for z in [2.991,3.071]:s.tube((xx,-32.37,z),(xx,36,z),.027,'Silver',10)
            for j in range(14):
                yy=-31+j*4.8
                for a in (-.63,.63):s.cyl(xx,yy+a,2.999,.021,.393,'Steel',8)
                s.box((xx,yy,2.867),(.288,1.761,.089),'Calcite')
                for a in [-.081,.081]:s.tube((xx+a,yy-.81,2.801),(xx+a,yy+.81,2.801),.032,'LED',10)
