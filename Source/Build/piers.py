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
        trim.box((x,y-.092,top-.08),(.54,.49,.17),'PortGreen')
        trim.box((x,y-.092,4.08),(.54,.44,.19),'PortGreen')
    for x in [-5.22,5.22]:
        arched(ribs,x,y-.027,4.35,.79,1.88,'DarkJade',4)
        for k in (-1,1):
            trim.box((x+k*1.18,y-.068,6.23),(.23,.08,3.77),'Pearl')
            trim.box((x+k*1.18,y-.104,7.92),(.37,.11,.11),'Sandstone')
    arched(ribs,0,y-.029,4.035,2.93,.58,'DarkJade',10)
    for h,w,d,col in [(3.64,14.51,.22,'PortGreen'),(3.88,14.7,.15,'Verdigris'),(8.24,14.64,.12,'Verdigris'),(8.39,14.74,.1,'PortGreen'),(9.14,7.6,.19,'Verdigris'),(9.29,7.82,.11,'DarkJade')]:
        trim.box((0,y-.07,h),(w,.49,d),col)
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
            text3('HK_%s'%i,ch,((i-1.5)*.96,y-.07,8.764),.679,'Vermilion',font=typ,depth=.029)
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
            posts.cyl(x,y,top*.5,.205,top,'Pearl',20)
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
        posts.box((x,ymin+1.03,1.57),(.54,.53,3.03),'Calcite')
        posts.box((x,ymin+1.03,.49),(.66,.64,.87),'Granite')
        posts.box((x,ymin+1.03,3.04),(.81,.75,.34),'Verdigris')
    for y in [ymin+5.33,ymin+6.21]:
        for x in [-6,6]:lightbar.box((x,y,3.13),(1.5,.098,.084),'LED')
    for z in [1.4,1.48,2.7,2.85]:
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
    if q:landmark(f,top,0,ymin)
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
            render(id,(14.9,-68,7.3),(0,-34.62,5.91),39,1140,1.69,samples=7)
            render(id+'_Reverse',(-34,-87,33),(0,-8,3.7),45,1060,1.65,samples=5)

