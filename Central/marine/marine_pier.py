from marine_core import *
source='Building data © HKSAR Government and relevant organisations, Lands Department, CSDI Portal. Model interpretation by HK Island Assets.'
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
    dial_hands(m,x,y,z,rad)
    m.tube((x,y-.146,z),(x,y-.2,z),.048,'Brass')
def landmark(f,b,xf,yf):
    wall=Mesh('P7_Arcade_Stucco');ribs=Mesh('P7_Semicircle_Mullions');trim=Mesh('P7_Cornices');p=Mesh('P7_ClockTower')
    y=yf+.04
    # Two traversable portals align with the surveyed landings, before the paid area.
    # Nothing bridges a clear opening at x=+/-5.20 between upper-deck z=3.55
    # and z=6.37. Preserve the clock chamber, central window and its cornice.
    for a,c in [(-7.11,-6.40),(-4.,4.),(6.40,7.11)]:
        wall.box(((a+c)*.5,y+1.99,(8.44+f)*.5),(c-a,3.87,8.44-f),'Calcite')
    for side in (-1.,1.):
        cx=5.2*side
        wall.box((cx,y+1.99,7.405),(2.4,3.87,2.07),'Calcite')
        for jamb in (-1.,1.):
            u=cx+jamb*1.188
            wall.box((u,y+1.99,f+.537),(.047,3.85,1.074),'Tile')
            wall.box((u,y+1.99,f+1.093),(.064,3.85,.056),'Verdigris')
            trim.tube((u-jamb*.078,y+.09,f+.934),(u-jamb*.078,y+3.85,f+.934),.029,'Steel',10)
            for dy in (.19,1.81,3.78):
                trim.tube((u,y+dy,f+.903),(u-jamb*.079,y+dy,f+.903),.021,'Steel',8)
            for dy in (.022,3.935):
                trim.box((u,y+dy,f+1.391),(.097,.118,2.782),'Verdigris')
                trim.box((u,y+dy,f+.114),(.137,.165,.228),'Granite')
        for dy in (.49,1.99,3.49):
            trim.box((cx,y+dy,6.325),(2.365,.116,.091),'Pearl')
            trim.box((cx,y+dy,6.27),(1.137,.064,.026),'LED')
        for dy in (-.009,3.935):
            trim.box((cx,y+dy,6.3),(2.508,.176,.18),'DarkJade')
            for n in range(-5,6):
                trim.box((cx+n*.203,y+dy,f+.011),(.11,.276,.022),'StepBand')
        socket('P7_Bridge_'+('East' if side>0 else 'West'),(cx,y+.24,f),role='walk')
    wall.box((0,y+2.32,8.71),(7.45,4.38,.99),'Calcite')
    for x in [-6.85,-3.63,3.63,6.85]:
        top=9.48 if abs(x)<4 else 8.8
        trim.box((x,y-.092,(top+3.54)*.5),(.33,.31,top-3.54),'Verdigris')
        trim.box((x,y-.092,top-.08),(.54,.49,.16),'PortGreen')
        trim.box((x,y-.092,4.08),(.54,.44,.19),'PortGreen')
    for x in [-5.2,5.2]:
        arched(ribs,x,y-.027,6.416,1.01,.087,'DarkJade',6)
        for k in (-1,1):
            trim.box((x+k*1.258,y-.068,6.23),(.178,.08,3.77),'Pearl')
            trim.box((x+k*1.258,y-.104,7.92),(.37,.11,.11),'Sandstone')
    arched(ribs,0,y-.029,4.035,2.93,.58,'DarkJade',10)
    for h,w,d,col in [(3.64,14.51,.22,'PortGreen'),(3.88,14.7,.15,'Verdigris'),(8.24,14.64,.12,'Verdigris'),(8.39,14.74,.1,'PortGreen'),(9.14,7.6,.19,'Verdigris'),(9.29,7.82,.11,'DarkJade')]:
        if h in (8.24,8.39):
            for side in (-1,1):trim.box((side*5.395,y-.07,h),((w-7.05)*.5,.49,d),col)
        else:trim.box((0,y-.07,h),(min(7.87,w) if h<4 else w,.49,d),col)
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
    a.box((0,y-.606,3.732),(7.77,1.832,.082),'Canopy',(radians(19),0,0))
    for j in range(11):
        x=-3.8+.76*j
        g.rail((x,y-1.494,3.415),(x,y+.241,4.02),.034,.077,'Verdigris')
        if j%3==0:g.tube((x,y-.01,2.96),(x,y-1.38,3.406),.032,'DarkJade',10)
    a.box((0,y-1.48,3.396),(7.835,.21,.18),'DarkJade');a.finish(.012);g.finish(.004)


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
            if sign>0 and y==13:continue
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
    for i in range(13):
        x=-3.78+i*.63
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
        text3('FerryTickets','TICKETS' if side>0 else 'INFORMATION',(x+.443,y-.169,2.694),.258,'Pearl')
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
            for z in [2.991,3.071]:
                for a,b in ([(-32.37,12.42),(15.64,36)] if side>0 else [(-32.37,36)]):s.tube((xx,a,z),(xx,b,z),.027,'Silver',10)
            for j in range(14):
                yy=-31+j*4.8
                if side>0 and 11.7<yy<16.1:continue
                for a in (-.63,.63):s.cyl(xx,yy+a,2.999,.021,.393,'Steel',8)
                s.box((xx,yy,2.867),(.288,1.761,.089),'Calcite')
                for a in [-.081,.081]:s.tube((xx+a,yy-.81,2.801),(xx+a,yy+.81,2.801),.032,'LED',10)

def footprint():
    feature=json.loads((SRC/'ref/P7.geojson').read_text())['features'][0]
    prop=feature['properties'];poly=feature['geometry']['coordinates'][0][0]
    a,b=max(zip(poly,poly[1:]),key=lambda pair:math.dist(*pair))
    az=(atan2(b[0]-a[0],b[1]-a[1])+pi/2)%pi-pi/2
    local=[]
    for e,n in poly[:-1]:
        x,y=e-prop['e'],n-prop['n']
        local.append((x*cos(az)-y*sin(az),x*sin(az)+y*cos(az)))
    return prop,local[::-1],az

def rect(poly,x0,y0,x1,y1):
    """Clip the single surveyed outer contour against a slab bay."""
    ring=list(poly)
    for dim,c,sgn in [(0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)]:
        filtered=[]
        if not ring:break
        for a,b in zip(ring[-1:]+ring[:-1],ring):
            inside_a=sgn*(a[dim]-c)>=0;inside_b=sgn*(b[dim]-c)>=0
            if inside_a!=inside_b:
                t=(c-a[dim])/(b[dim]-a[dim])
                filtered.append(tuple(a[q]+(b[q]-a[q])*t for q in range(2)))
            if inside_b:filtered.append(b)
        ring=filtered
    return ring

def dial_hands(m,x,y,z,rad):
    # The hands share the station's clock and expose local winding pivots.
    for kind,length,width,angle,period in [('Minute',.69,.036,1.15,3600.),('Hour',.43,.057,4.98,43200.)]:
        pivot=m.mx@V((x,y-.166,z))
        obj=Mesh('P7_Clock_'+kind)
        obj.box((0,0,rad*length*.38),(width*(.68 if rad<.4 else 1.),.018,length*rad),'Black')
        arm=obj.finish(.002)
        arm.location=pivot;arm.rotation_euler.z=m.mx.to_euler().z
        arm['axis']='local Y';arm['period_seconds']=period
        drive(arm,'rotation_euler',1,f'{angle:.6f}+{T}*{tau/period:.10f}')

def landing(poly,ymin,ymax,w):
    deck=Mesh('P7_Landing_Slabs');posts=Mesh('P7_Columns');s=Mesh('P7_Soffit')
    ra=Mesh('P7_Galleries');hood=Mesh('P7_Roof');lightbar=Mesh('P7_Utilities')
    f=P7_UPPER;top=P7_ROOF
    for low,hi,surf,upper in [(-.37,P7_LOWER,'Terrazzo',False),(f-.27,f,'Concrete',True)]:
        stair0=ymin+1.2;stair1=ymin+11.75
        ramp0=MOOR_Y-SLOT;ramp1=MOOR_Y+SLOT
        bays=[(-30.,-50.,30.,stair0),(-30.,stair0,-2.42,stair1),
              (2.42,stair0,30.,stair1),(-30.,stair1,30.,ramp0)] if upper else [(-30.,-50.,30.,ramp0)]
        bays += [(-30.,ramp0,LAND_X,ramp1),(-30.,ramp1,30.,50.)]
        for bay in bays:deck.prism(rect(poly,*bay),low,hi,surf)
    for j in range(12):
        y=ymin+8.1+(ymax-ymin-8.9)*j/11
        for x in [-w+.7,-5.38,5.38,w-.7]:
            posts.cyl(x,y,top*.5+.026,.205,top-.052,'Pearl',24)
            for z in [0,f]:
                posts.cyl(x,y,z+.23,.25,.46,'Granite',24)
                posts.cyl(x,y,z+.46,.248,.054,'Verdigris',24)
                posts.cyl(x,y,z+f-.49,.221,.23,'Calcite',24,.306)
            for h in [1.1,2.45,4.52,5.91]:
                posts.cyl(x,y,h,.209,.029,'PaintedSilver',24)
        for z in [f-.23,top-.19]:
            if j==0 and z<f:
                for side in [-1.,1.]:
                    s.box((side*(w+2.19)/2,y,z),(w-2.65,.31,.3),'Calcite')
            else:s.box((0,y,z),(w*2-.46,.31,.3),'Calcite')
            for u in [-8,0,8]:
                if j==0 and u==0 and z<f:continue
                lightbar.box((u,y,z-.167),(1.81,.13,.055),'LED')
    for side in [-1,1]:
        for z in (P7_LOWER,f):
            spans=[(ymin+8.44,MOOR_Y-SLOT),(MOOR_Y+SLOT,ymax-.51)] if side>0 else [(ymin+8.44,ymax-.51)]
            for a,b in spans:
                railing(ra,(side*(w-.39),a),(side*(w-.39),b),z,1.04,'PortGreen',2.18)
            if side>0:
                for yy in (MOOR_Y-SLOT,MOOR_Y+SLOT):
                    railing(ra,(LAND_X,yy),(w-.39,yy),z,1.04,'PortGreen',1.7)
                    ra.rail((LAND_X,yy,z+.086),(w-.39,yy,z+.086),.121,.158,'DockGrey')
            railing(ra,(0,ymax-.53),(side*(w-.39),ymax-.53),z,1.04,'PortGreen',2.)
        for zz in [f-.042,top-.105]:
            span=[(ymin+7.67,MOOR_Y-SLOT),(MOOR_Y+SLOT,ymax-.1)] if side>0 and zz<f else [(ymin+7.67,ymax-.1)]
            for a,b in span:hood.box((side*(w-.06),(a+b)/2,zz),(.2,b-a,.35),'DarkJade')
        if side==1:
            for x in [-3.81,3.81]:posts.box((x,ymin+.62,f*.49),(.36,.42,f),'Calcite')
    for x in [-6.68,-3.17,3.17,6.68]:
        posts.box((x,ymin+1.03,1.59),(.54,.53,3.03),'Calcite')
        posts.box((x,ymin+1.03,.49),(.66,.64,.87),'Granite')
        posts.box((x,ymin+1.03,3.04),(.81,.75,.34),'Verdigris')
    for y in [ymin+5.33,ymin+6.21]:
        for x in [-6,6]:lightbar.box((x,y,3.13),(1.5,.098,.084),'LED')
    for z in [.08,.19,2.96,3.07]:
        for a,b in [(-30.,MOOR_Y-SLOT),(MOOR_Y+SLOT,36.)]:
            lightbar.tube((w-.93,a,z),(w-.93,b,z),.032,'Steel',8)
    hood.prism(poly,top-.1,top+.1,'Canopy')
    for x in range(-int(w),int(w)+1):
        y1=ymin+max(0,abs(x)-6)*1.13
        hood.box((x,(ymax+y1)/2,top+.135),(.052,ymax-y1,.082),'Verdigris')
    for side in [-1,1]:
        hood.box((side*5.6,1,top+.256),(1.4,52,.31),'Verdigris')
        hood.box((side*5.6,1,top+.443),(1.64,52.3,.095),'Pearl')
        for j in range(44):s.box((side*5.6,-24+j*1.16,top+.268),(1.47,.117,.334),'Aluminium')
    deck.finish(.009);posts.finish(.008);s.finish(.006);ra.finish();hood.finish(.006);lightbar.finish()

def stairs(ymin):
    m=Mesh('P7_Central_Stairs')
    rail=Mesh('P7_Stair_Rails')
    f=P7_UPPER
    x0=ymin+2.91;x1=ymin+11.75
    run=(x1-x0)/22.
    rise=(f-P7_LOWER)/22
    for i in range(22):
        y=x0+run*(i+.5);h=rise*(i+1)
        m.box((0,y,P7_LOWER+h/2),(4.73,run,h),'Granite')
        m.box((0,y-run/2+.035,P7_LOWER+h+.002),(4.73,.058,.005),'StepBand')
        for gap in (.081,.102):m.box((0,y-run/2+gap,P7_LOWER+h+.0018),(4.705,.008,.004),'Ribbed')
    for x in [-2.27,0,2.27]:
        for i in range(0,22,3):
            rail.cyl(x,x0+run*(i+.5),P7_LOWER+rise*(i+1)+.454,.031,.913,'Steel',12)
        rail.tube((x,x0,1.084),(x,x1,f+.996),.055,'Steel',16)
        rail.tube((x,x0,.68),(x,x1,f+.592),.027,'Steel',12)
    for x in [-2.46,2.46]:railing(rail,(x,ymin+1.16),(x,ymin+11.62),f)
    m.finish(.009);rail.finish(.003)
    socket('P7_Steps_Start',(-1.12,x0-.54,P7_LOWER),role='walk')
    socket('P7_Steps_End',(-1.12,x1+.54,f),role='walk')

def base():
    d,poly,az=footprint()
    xx,yy=zip(*poly)
    ymin,ymax=min(yy),max(yy);w=min(-min(xx),max(xx))
    landing(poly,ymin,ymax,w)
    landmark(P7_UPPER,P7_ROOF,0,ymin)
    p7detail(ymin,ymax,w,P7_ROOF,P7_UPPER)
    stairs(ymin)
    return d,poly,az


def _kiosk_master():
    body=Mesh('TVM_Enclosure');steel=Mesh('TVM_Inox');panel=Mesh('TVM_Monitor');labels=[]
    body.box((0,0,.045),(.784,.674,.089),'Rubber')
    body.box((0,.006,.825),(.769,.626,1.524),'PaintedSilver')
    for s in (-1,1):
        body.box((s*.387,.009,.856),(.026,.618,1.589),'Silver')
        body.box((s*.403,.116,.882),(.011,.093,1.532),'GateBlue')
        for z in [.16,.57,1.52]:
            steel.cyl(s*.327,.289,z,.015,.107,'Gunmetal',8)
        for j in range(15):
            steel.box((s*.400,.149,.275+.016*j),(.003,.194,.008),'Ribbed')
    body.box((0,-.009,1.548),(.783,.628,.172),'GateBlue')
    body.box((0,-.324,.404),(.729,.058,.659),'TicketBlue')
    body.box((0,-.358,.405),(.677,.013,.544),'GateBlue')
    body.box((0,-.315,1.107),(.733,.04,.726),'Graphite')
    # Recessed touch glass with a narrow anti-glare brow. The screen contents
    # and each bezel edge occupy different physical depths.
    panel.box((-.082,-.343,1.214),(.532,.048,.432),'Black')
    panel.box((-.082,-.372,1.214),(.481,.011,.368),'LCD')
    body.box((-.082,-.368,1.446),(.581,.129,.023),'Aluminium')
    for x in [-.356,.194]:
        body.box((x,-.364,1.352),(.014,.112,.191),'Steel')
    for dz,colour in ((.113,'GateBlue'),(.022,'JadeSteel'),(-.067,'SoftGlass')):
        panel.box((-.082,-.381,1.212+dz),(.437,.006,.076),colour)
    for dx in (-.285,.12):
        for z in [.779,1.014,1.475]:
            steel.tube((dx,-.324,z),(dx,-.341,z),.0075,'Rim',8)
    body.box((.285,-.369,1.245),(.135,.092,.327),'Enclosure')
    steel.tube((.285,-.392,1.312),(.285,-.421,1.312),.045,'Black',24)
    steel.tube((.285,-.421,1.312),(.285,-.427,1.312),.038,'Steel',20)
    steel.box((.285,-.43,1.312),(.008,.009,.053),'Black')
    steel.box((.285,-.429,1.218),(.091,.03,.019),'Black')
    for i in range(3):
        for j in range(4):
            panel.box((-.293+j*.041,-.355,.815+i*.044),(.033,.029,.037),'Steel')
            panel.box((-.293+j*.041,-.372,.829+i*.044),(.011,.003,.005),'Graphite')
    body.box((.096,-.44,.913),(.231,.214,.107),'Graphite',(-.34,0,0))
    panel.box((.096,-.457,.971),(.202,.17,.017),'CardYellow',(-.34,0,0))
    steel.box((.281,-.359,.895),(.147,.054,.188),'Black')
    steel.box((.281,-.39,.9),(.12,.015,.119),'Panel')
    for y in (-.362,-.409):steel.box((-.035,y,.693),(.458,.053,.058),'Seal')
    for x in (-.252,.182):steel.box((x,-.383,.62),(.026,.091,.145),'Steel')
    body.box((-.035,-.397,.564),(.452,.109,.03),'Steel')
    body.box((-.035,-.369,.614),(.4,.014,.083),'Graphite')
    panel.box((-.035,-.442,.688),(.381,.007,.007),'Pass')
    panel.tube((.269,-.345,.536),(.269,-.392,.536),.079,'Rim',28)
    panel.tube((.269,-.393,.536),(.269,-.402,.536),.066,'Seal',28)
    for dz,key in ((.105,'Pass'),(.134,'BlueLight')):
        panel.box((.285,-.418,1.017+dz),(.069,.008,.008),key)
    for x in (-.36,.36):steel.tube((x,-.35,.755),(x,-.364,.755),.015,'Chrome',10)
    for text,x,y,z,w,h,k in [
        ('自助售票機',-.166,-.328,1.55,.311,.08,'Enamel'),
        ('TICKETS',.168,-.328,1.55,.273,.072,'Enamel'),
        ('尖沙咀   Tsim Sha Tsui',-.082,-.386,1.329,.399,.044,'Enamel'),
        ('成人    ADULT',-.082,-.386,1.234,.347,.04,'Enamel'),
        ('小童    CHILD',-.082,-.386,1.146,.347,.04,'Enamel'),
        ('請選擇票種',-.082,-.38,1.064,.221,.026,'Meter'),
        ('取票   COLLECT',-.035,-.373,.492,.32,.045,'Enamel'),
        ('COINS',.285,-.421,1.38,.089,.021,'Enamel')]:
        labels.append(plate_text('TVM_Legend',text,(x,y,z),w,h,k,depth=.00067))
    parts=[body.finish(.007),steel.finish(.0013),panel.finish(.0016),*labels]
    parts[2]['use']='choose_ticket'
    return parts

def kiosks():
    machines=_kiosk_master()
    paper=Mesh('TVM_Issued_Ticket')
    paper.box((0,0,0),(.086,.052,.0015),'Paper')
    paper.box((0,0,.0011),(.082,.007,.0004),'TicketBlue')
    for i in range(9):
        paper.box((-.024+i*.005,.011,.0012),(.002+(i%3)*.0007,.013,.0003),'Graphite')
    ticket=paper.finish()
    for i,(x,y,z) in enumerate([(3.208,-21.86,P7_LOWER),(4.154,-21.86,P7_LOWER),
                                 (3.208,-21.86,P7_UPPER),(4.154,-21.86,P7_UPPER)]):
        name='P7_TVM_%02d'%(i+1)
        cab=empty(name,(x,y,z));action(cab,'issue',0.,'buy_ticket')
        cab['mode']='Stationary cabinet, retractable paper stock'
        for n,part in enumerate(machines):
            o=part if i==0 else part.copy()
            if i:bpy.context.scene.collection.objects.link(o)
            o.parent=cab
        card=ticket if not i else ticket.copy()
        if i:
            card.animation_data_clear()
            bpy.context.scene.collection.objects.link(card)
        card.parent=cab;card.name=name+'_Paper_slide';card.location=(-.035,-.329,.651)
        drive(card,'location',1,'-.329-.106*amount',cab,'issue')
        card['axis']='local -Y, 0.106 m'
        socket(name+'_User',(0,-1.01,0),cab,'ticket_user')
        socket(name+'_Tap',(.098,-.449,.989),cab,'card_reader')
        socket(name+'_Touch',(-.086,-.394,1.217),cab,'touch_screen')
        socket(name+'_Collect',(-.035,-.476,.642),cab,'collect_ticket')
    for side in [-1,1]:
        for i,x in enumerate([-1.26,0,1.26]):
            socket('P7_Human_Counter_'+('Tickets' if side>0 else 'Inquiry')+'_%02d'%i,
                   (side*6.73+x,-30.14,P7_LOWER),role='counter_window')

def _validator():
    m=Mesh('P7_Turnstile_Shell');trim=Mesh('P7_Turnstile_Fittings')
    m.box((0,0,.046),(.303,1.475,.091),'Seal')
    m.box((0,0,.535),(.245,1.498,.982),'Steel')
    m.box((0,0,1.027),(.261,1.524,.055),'Enclosure')
    m.box((0,.02,1.062),(.247,1.418,.031),'Ribbed')
    for s in (-1,1):
        m.box((s*.124,-.401,.624),(.007,.528,.664),'Silver')
        trim.box((s*.129,.023,.62),(.009,.115,.783),'Seal')
        for h in (.235,.861):
            trim.tube((s*.12,-.107,h),(s*.139,-.107,h),.02,'Graphite',10)
        for h in (.22,.41,.63):
            trim.tube((s*.12,-.454,h),(s*.135,-.454,h),.027,'Black',12)
            trim.tube((s*.135,-.454,h),(s*.139,-.454,h),.012,'Reject',9)
    for face in (-1,1):
        m.box((0,face*.759,.87),(.183,.032,.211),'Black')
        trim.box((0,face*.78,.87),(.153,.018,.175),'LCD')
        for s in (-1,1):
            trim.box((s*.031,face*.79,.866),(.022,.008,.092),'Pass' if face<0 else 'Reject',(0,s*.69,0))
    m.box((0,-.521,1.093),(.21,.346,.076),'Graphite',(.167,0,0))
    m.box((0,-.589,1.125),(.173,.184,.024),'CardYellow',(.167,0,0))
    m.box((0,-.429,1.159),(.164,.096,.01),'Panel',(.167,0,0))
    for s in (-1,1):
        trim.box((s*.059,-.442,1.166),(.018,.044,.007),'Pass',(.167,0,0))
    m.box((0,.3,1.078),(.139,.009,.008),'Black')
    return m.finish(.013),trim.finish(.0022)

def _flap(side):
    m=Mesh('P7_Glass_Swing_'+('L' if side<0 else 'R'))
    m.box((side*.186,0,.003),(.365,.023,.658),'P7Glass')
    m.box((side*.365,0,.006),(.015,.033,.671),'JadeRail')
    m.box((side*.176,0,.321),(.342,.03,.021),'Silver')
    m.box((side*.179,0,.138),(.357,.027,.047),'WhiteTape')
    m.cyl(0,0,0,.019,.704,'Chrome',16)
    for z in [-.239,.239]:m.cyl(0,0,z,.031,.096,'Steel',14)
    return m.finish(.0034)

def gates():
    spans=Mesh('P7_Fare_Barriers')
    fascia=Mesh('P7_Gate_Frame')
    bodies=_validator();flaps={s:_flap(s) for s in (-1,1)}
    for deck,z in enumerate((P7_LOWER,P7_UPPER)):
        for n in range(8):
            x=(n-3.5)*1.09
            for master in bodies:
                o=master if deck==n==0 else master.copy()
                if o!=master:bpy.context.scene.collection.objects.link(o)
                o.location=(x,-14,z)
            if n==7:break
            cx=x+.545
            gate=empty('P7_D%d_Lane_%02d'%(deck+1,n+1),(cx,-14,z))
            action(gate,'opening',1. if n in (2,3,4) else 0.,'gate')
            gate['opening_m']=.79
            gate['direction']='+Y'
            for sign,master in flaps.items():
                o=master if deck==n==0 else master.copy()
                if o!=master:
                    o.animation_data_clear()
                    bpy.context.scene.collection.objects.link(o)
                o.parent=gate;o.location=(-sign*.392,.023,.592)
                o['axis']='local Z';o['swing_deg']=sign*87.
                drive(o,'rotation_euler',2,f'{sign*radians(87.):.8f}*amount',gate,'opening')
            socket('P7_Tap_%d_%d'%(deck,n),(.545,-.6,1.126),gate,'tap_ticket')
            socket('P7_Cross_%d_%d'%(deck,n),(0,-.89,0),gate,'approach')
        for s in (-1.,1.):
            railing(spans,(s*3.947,-14.),(s*13.628,-14.),z,.985,'Steel',1.83)
            spans.rail((s*3.947,-14.,z+.071),(s*13.628,-14.,z+.071),.159,.124,'Graphite')
        for x in [-3.667,3.667]:
            fascia.cyl(x,-14.641,z+2.962,.022,.583,'Steel',9)
        fascia.box((0,-14.641,z+2.489),(7.86,.173,.557),'JadeSteel')
        fascia.box((0,-14.739,z+2.752),(7.75,.022,.013),'Silver')
        fascia.box((0,-14.739,z+2.236),(7.75,.022,.012),'Silver')
        plate_text('Gate_Inbound_HK','入閘　往尖沙咀',(-.965,-14.747,z+2.504),2.0,.277)
        plate_text('Gate_Inbound_EN','WAY IN    TSIM SHA TSUI',(1.276,-14.747,z+2.491),2.29,.172)
        for side in (-1,1):
            px=side*3.274
            for sig in (-1,1):
                fascia.rail((px,-14.752,z+2.647),(px+.131*sig,-14.752,z+2.517),.021,.033,'Enamel')
            fascia.box((px,-14.752,z+2.478),(.035,.021,.237),'Enamel')
    spans.finish();fascia.finish(.0032)

