"""Eastern return, covered circulation and the bus interchange, in metres.
Game interpretation of Site 3. The 14.5 mPD public deck and ~51.5 mPD roof
are guided by the 2022 published concept, not an as-built land survey. Original
cladding, shopfronts and gardens. No temporary hoarding or branded material.
"""
from meshkit import *
from quays import uv,uvrect,trans,Q,qg,east,garden,arc,birail
from shapely.geometry import box,Point,LineString,Polygon
from shapely.affinity import rotate
from math import ceil
table([
('ChalkSoffit','e3d8bf',.6,.045,0,1,'stone'),('Recessed','202d34',.35,.19),
('SeaPanel','264953',.19,.44,0,1,'mirror'),('PalmPanel','31595d',.23,.392,0,1,'mirror'),
('ShadePanel','29414a',.21,.35,0,1,'mirror'),('GalleryGlaze','496961',.122,.202,0,.255,'glass'),
('OfficeGlaze','577884',.133,.21,0,.412,'glass'),('SohoChamfer','c0b8a4',.339,.421),
('SoffitStrip','ffc77d',.29,.1,1.093),('Library','987e60',.582,.08,0,1,'wood'),
('ClayLouvre','8b7762',.365,.47),('BeamBronze','795e42',.289,.681),
('ForestGlaze','3f7671',.163,.21,0,.297,'glass'),('SunFleck','fee1ac',.274,.059,.82),
('LobbyCore','6a655f',.497,.097,0,1,'stone'),('Ledge','bcaa8d',.384,.204),
('ShadeLawn','556839',.81,.032,0,1,'leaf'),('MetalParapet','909796',.274,.55),
('Guide','24484b',.35,.31),('SlateRail','56544f',.32,.43),('WinBack','39505a',.36,.199)])
rand=random.Random(906120)
def along(world,label,group=east,**attrs):return world.mesh(label,group,mxy(0,0),angle,**attrs)
def arcset(pts,r):
    return S.orient_polygons(Polygon(pts).buffer(-r,quad_segs=6).buffer(r,quad_segs=6).simplify(.061))
def outline(m,g,z,w,h,tag):
    for poly in parts(g):
        c=list(poly.exterior.coords)
        for a,b in zip(c,c[1:]):
            if math.dist(a,b)>.055:m.bar((*a,z),(*b,z),w,h,tag)
def panels(g,step):
    # Exterior is counterclockwise. Local Y points into the shop.
    piers=list(S.orient_polygons(g).exterior.coords)
    for pa,pb in zip(piers,piers[1:]):
        length=math.dist(pa,pb)
        if length<.13:continue
        r=atan2(pb[1]-pa[1],pb[0]-pa[0]);n=max(1,round(length/step));width=length/n
        for j in range(n):
            yield trans(pa,r,width*j,0),r,width
def planter(m,x,y,dx,dy,z,r=0):
    m.box((x,y,z+.21),(dx,dy,.422),'Ledge',r)
    m.box((x,y,z+.425),(dx+.095,dy+.095,.109),'ChalkSoffit',r)
    m.box((x,y,z+.481),(dx-.184,dy-.198,.035),'Silt',r)
    n=max(1,round(dx/.73))
    for j in range(n):
        a,b=trans((x,y),r,(j+.5)*dx/n-dx*.5,0)
        h=rand.uniform(.278,.536)
        m.pipe((a,b,z+.437),(a,b,z+.448+h),min(.524,dy*.473),'LowShrub' if j%3 else 'Canopy',8,.317)
def laneway(world,marks,polygon,floor,ht,section,label,portal=False):
    m=along(world,label+' • recessed storefronts')
    # Split the rear volume for a public lane between the shops. The two shops
    # alternate in setback, giving a second glass plane and full-depth side reveals.
    inner=polygon.buffer(-3.42,quad_segs=4)
    lane=box(145,62.42,267,71.58)
    opaque=inner.difference(lane) if portal else inner
    for shell in parts(opaque):
        m.extrude(shell,floor,floor+ht-.54,'LobbyCore','Roof')
    if floor<5:
        for sh in parts(polygon.difference(lane) if portal else polygon):
            marks['newWalls'].append([[round(u,3),round(v,3)] for u,v in (uv(*a)for a in list(sh.exterior.coords)[:-1])])
    m.extrude(polygon.buffer(1.457,quad_segs=5),floor+ht-.577,floor+ht-.022,'ChalkSoffit','Paver')
    outline(m,polygon.buffer(1.497,quad_segs=5),floor+ht-.205,.132,.237,'SohoChamfer')
    outline(m,polygon.buffer(1.51,quad_segs=5),floor+ht-.437,.139,.052,'Recessed')
    for j,(a,r,w) in enumerate(panels(polygon,1.717)):
        if j%36==0 and j:
            m.done();m=along(world,label+' • bays %d'%j)
        def p(x,y,z):return (*trans(a,r,x,y),floor+z)
        z=ht-.641;g=rand.random()
        # arcade column spacing and a projecting laminated canopy
        if j%4==0:
            m.pipe(p(0,-.858,.005),p(0,-.858,z-.462),.234,'Limestone',12,.267)
            m.pipe(p(0,-.858,.0),p(0,-.858,.162),.283,'Basalt',12)
            m.pipe(p(0,-.858,z-.465),p(0,-.858,z+.1),.266,'ChalkSoffit',12,.527)
            if floor<5:marks['obstacles'].append([*uv(*p(0,-.858,0)[:2]),.252,.252,0,'circle'])
        if j%2==0:
            m.pipe(p(w*.57,-.736,z),p(w*.57,-.736,z+.059),.126,'SoffitStrip',12)
        if portal and lane.covers(Point(trans(a,r,w*.5,0))):continue
        m.quad(p(0,0,.158),p(w,0,.158),p(w,0,z),p(0,0,z),'GalleryGlaze' if j%7 else 'ForestGlaze')
        for x,d,k in [(0,.148,'Alu'),(.077,.054,'Recessed')]:
            m.box(p(x,.034,z*.5),(.056,d,z),k,r)
        for h,d,k in [(.12,.224,'Basalt'),(z-.177,.105,'SohoChamfer'),(z*.71,.058,'Alu')]:
            m.box(p(w*.5,.011,h),(w,.118,d),k,r)
        if j%4==0:
            m.box(p(0,1.62,z*.5),(.169,3.34,z),'Library' if j%3 else 'ChalkSoffit',r)
        if j%6 in (0,1,2,4) and w>.86:
            m.box(p(w*.5,2.162,.489),(w*.88,.694,.931),'Oak' if j%3 else 'Sand',r)
            m.box(p(w*.5,2.143,.969),(w*.93,.773,.083),'Quartz',r)
            for x in (.286,.628):
                h=.347+.45*rand.random()
                m.box(p(w*x,2.082,.998+h*.5),(w*.233,.364,h),rand.choice(['Glint','Teal','Sand','Peacock','Library','Cobalt']),r)
            m.box(p(w*.5,2.671,z-.228),(w*.876,.17,.089),'SunFleck',r)
        elif w>.94:
            m.box(p(w*.5,2.635,1.885),(w*.69,.17,3.13),'Transom',r)
            for i in range(5):
                m.box(p(w*.5,2.455,.57+i*.593),(w*.72,.381,.071),'Oak',r)
                if (i+j)%2==0:m.box(p(w*.5,2.233,.59+i*.593),(w*.51,.051,.029),'SoffitStrip',r)
        if section==0 and j%3!=0:
            for h in (1.4,1.697):
                m.box(p(.266,-.138,h),(.036,.241,.033),'AmberTrim',r)
            m.box(p(.266,-.254,1.546),(.037,.042,.657),'AmberTrim',r)
    m.done()
def office_band(world,foot,z,h,num,top=False):
    # Independent slab edges, reveal, spandrel, glazing, office cavity, blinds and daylight strip.
    label='Civic terraces • floor %02d'%(num+1)
    m=along(world,label)
    inn=foot.buffer(-4.683,quad_segs=4)
    m.extrude(inn,z,z+h-.21,'WinBack','Roof')
    m.extrude(foot.buffer(.336,quad_segs=4),z+h-.245,z+h,'SohoChamfer','ShadeLawn' if top else 'Grit')
    outline(m,foot.buffer(.302,quad_segs=5),z+h-.246,.074,.153,'BeamBronze')
    outline(m,foot.buffer(.388,quad_segs=4),z+h-.086,.14,.137,'Nacre')
    for i,(a,r,w) in enumerate(panels(foot,1.603)):
        def p(x,y,v):return (*trans(a,r,x,y),z+v)
        if i and i%61==0:
            m.done();m=along(world,label+' • bay %03d'%i)
        block=i//5;plan=(block*13+num*5)%12
        m.quad(p(.0,0,.157),p(w,0,.157),p(w,0,h-1.03),p(0,0,h-1.03),'OfficeGlaze')
        m.box(p(w*.5,.034,h-.65),(w,.128,.874),['SeaPanel','PalmPanel','ShadePanel'][block%3],r)
        m.box(p(w*.5,.041,.124),(w,.133,.251),'Recessed',r)
        m.box(p(0,-.018,h*.5),(.046,.154,h-.154),'Alu',r)
        if i%3==0:
            m.box(p(.036,-.169,h*.5),(.083,.42,h-.082),'SohoChamfer',r)
            m.box(p(0,-.411,h*.5),(.136,.081,h-.082),'Alu',r)
        m.box(p(w*.5,-.069,h-1.055),(w,.114,.082),'ClayLouvre',r)
        if plan in (0,1,4,6,9):
            t=1.064+.58*(plan%4)
            m.quad(p(.038,.27,h-1.03-t),p(w-.043,.27,h-1.03-t),p(w-.043,.27,h-1.03),p(.038,.27,h-1.03),'Grit' if plan%2 else 'Limestone')
        if i%5==0:m.box(p(.21,2.791,h*.461),(.457,4.17,h*.913),'ChalkSoffit',r)
        if i%5==3:
            m.box(p(.153,2.42,h-1.001),(.105,3.988,.056),'SoffitStrip' if plan%3 else 'LightCool',r)
            m.box(p(.2,2.526,.815),(3.74,.781,.113),'Ledge',r)
        if top and i%3==0:
            m.box(p(.12,.335,h+.477),(.06,.07,1.028),'Steel',r)
    m.done()
def terraces(world,marks):
    south=arcset([(153.46,29.6),(164.4,20.4),(199.1,19.5),(224.48,23.1),(242.92,34.62),
                  (249.6,78.6),(239.94,106.35),(178.76,109.35),(153.42,99.56)],6.28)
    north=arcset([(150.32,145.1),(180.49,140.33),(184.62,153.4),(198.36,154.5),(201.49,142.4),(249.32,142.03),
                  (249.34,187.31),(235.7,202.85),(196.0,205.2),(181.4,191.3),(144.6,195.3)],5.13)
    for g,name in [(south,'Arcade'),(north,'Garden galleries')]:
        m=along(world,name+' • lower plinth')
        m.extrude(g.buffer(2.28),3.844,4.121,'Limestone','Paver')
        m.done()
        for i,(z,h) in enumerate([(4.121,5.312),(9.433,5.067)]):
            laneway(world,marks,g,z,h,i,name+' • %d'%(i+1),g==south)
    # The road underneath stays fully open. Bridge plates meet both neighbouring roof gardens.
    m=along(world,'Yiu Sing Street • garden deck with cylindrical bearings')
    crown=arcset([(164.,94.1),(176.,90.2),(219.,96.),(227.33,103.2),(229.1,168.),(161.,168.)],6.23)
    m.extrude(crown,13.164,14.476,'ChalkSoffit','Paver')
    outline(m,crown,14.176,.317,.545,'SohoChamfer')
    for a in (162.,174.,186.,198.,210.,222.):
        for b in (111.,136.8):
            m.pipe((a,b,3.921),(a,b,11.792),.649,'Limestone',16,.695)
            m.pipe((a,b,11.761),(a,b,12.761),.687,'PaleKerb',16,1.56)
            m.box((a,b,12.858),(3.52,2.355,.761),'ChalkSoffit')
        m.box((a,123.7,12.837),(1.551,27.41,.747),'ChalkSoffit')
        m.box((a-1.5,123.7,12.848),(.129,27.13,.151),'SunFleck')
    m.done()
    tower=arcset([(155.61,34.),(166.052,26.97),(210.4,27.05),(230.7,38.41),(236.4,84.481),
                  (223.1,95.796),(186.62,100.583),(161.45,91.8),(155.69,75.9)],9.18)
    for j in range(8):
        # Setbacks at the double-height garden levels follow the original corner radii.
        lower=(0.,.585,1.176,1.633,3.04,3.707,4.24,5.13)[j]
        g=rotate(tower.buffer(-lower,quad_segs=5),-.214*j,origin=(194.2,61.58))
        office_band(world,g,14.50+4.625*j,4.625,j,j==7)
    m=along(world,'Public roof garden • plant rooms and shaded stair heads')
    outline(m,g.buffer(-.325),52.52,.064,.081,'Alu')
    outline(m,g.buffer(-.325),51.96,.047,.881,'ForestGlaze')
    for x in [181.,203.]:
        m.box((x,62.,53.477),(11.8,24.35,3.952),'Recessed')
        m.box((x,62.,55.483),(12.11,24.71,.219),'SohoChamfer')
        for y in (49.678,74.33):
            for k in range(21):m.box((x,y,51.805+.172*k),(11.664,.266,.084),'Alu',roll=.246)
        for j in range(7):
            m.box((x-5.66+j*1.897,62.,55.971),(.114,27.16,.184),'Nacre')
    for g,z in [(g,51.5),(north,14.5)]:
        for i,(p,r,w) in enumerate(panels(g.buffer(-2.69),6.68)):
            if w<2.27:continue
            a,b=trans(p,r,w*.5,.0)
            if z<30 and (163<a<227 and b<152):continue
            planter(m,a,b,w*.94,1.493,z,r)
            if i%2==0 and z<51.6 and i%3:
                marks['canopy'].append([*uv(a,b),z+.485,4.286+(i%3)*.311,1.72,'palm' if i%4 else 'broad'])
    m.done()
def covered(world,marks,label,pts,w,roof=True,columns=(),style='metal'):
    # Explicit support stations keep footings off the carriageway. No cut on camera movement.
    m=world.mesh(label,east)
    for st,ed in zip(pts,pts[1:]):
        l=math.dist(ed[:2],st[:2]);r=atan2(ed[1]-st[1],ed[0]-st[0])
        if l<.28:continue
        d=(ed[2]-st[2])/l
        def p(x,y,z):return (*trans(st,r,x,y),st[2]+d*x+z)
        def beam(v,z,b,h,k):m.bar(p(-.085,v,z),p(l+.085,v,z),b,h,k)
        half=.5*w
        beam(0,-.191,w,.384,'Silica');beam(0,-.626,w-.314,.499,'ChalkSoffit')
        for s in (-1,1):
            v=s*half
            beam(v,-.166,.182,.581,'SohoChamfer');beam(v,-.636,.16,.174,'Alu')
            beam(v,.171,.114,.322,'Quartz');beam(v,1.231,.092,.084,'Alu')
            beam(v-s*.147,1.068,.061,.045,'Steel')
            beam(v-s*.731,-.855,.174,.534,'Limestone')
            beam(v-s*.731,-1.124,.298,.123,'SohoChamfer')
            if roof:
                beam(v,3.142,.367,.166,'BeamBronze')
                beam(v+s*.401,3.18,.135,.197,'Nacre')
                beam(v-s*.761,3.029,.077,.067,'SunFleck')
        count=max(1,round(l/1.51));pitch=l/count
        for i in range(count):
            x=i*pitch
            for s in (-1,1):
                v=half*s
                m.quad(p(x,v,.285),p(x+pitch,v,.285),p(x+pitch,v,1.189),p(x,v,1.189),'Frosted')
                m.box(p(x,v,.697),(.083,.071,1.137),'Steel',r)
                if roof:
                    if i%3==0:
                        m.pipe(p(x,v-s*.134,.196),p(x,v-s*.134,3.1),.078,'Steel',10)
                        m.bar(p(x,v-s*.134,2.572),p(x,v-s*.979,3.18),.106,.065,'Alu')
                    m.quad(p(x,.0,3.529),p(x+pitch,0,3.529),p(x+pitch,v+s*.477,3.251),p(x,v+s*.477,3.251),'ForestGlaze' if i%4!=1 else 'Nacre')
                    m.bar(p(x,0,3.483),p(x,v+s*.477,3.181),.089,.114,'Alu')
            if i%5==0:
                m.box(p(x,0,-.752),(.261,w-.141,.515),'ChalkSoffit',r)
                m.box(p(x,0,-1.074),(.154,w*.438,.096),'SoffitStrip',r)
    for x,y,z,r in columns:
        for dx in (-1,1):
            p1=(*trans((x,y),r,0,dx*.418),z-2.688)
            p2=(*trans((x,y),r,0,dx*w*.352),z-1.462)
            m.bar(p1,p2,.676,.581,'PaleKerb')
        m.pipe((x,y,3.876),(x,y,z-2.382),.653,'Limestone',18,.677)
        m.pipe((x,y,4.08),(x,y,4.466),.761,'Basalt',18,.717)
        m.box((x,y,z-1.416),(1.557,w-.33,.564),'Limestone',r)
        for dy in (-.5*w+.712,.5*w-.712):
            m.box((*trans((x,y),r,0,dy),z-1.174),(1.28,.818,.254),'Iron',r)
        marks['obstacles'].append([x,y,.718,.718,0,'circle'])
    m.done()
    marks['skywalks'].append({'name':label,'width':w,'line':pts})
def link_to_pier(world,marks):
    marks['skywalks']=[]
    # An inclined landing across the commercial road and a second span to the north transfer building.
    def local(u,v,z):return (*uv(u,v),z)
    def support(u,v,z,r):return (*uv(u,v),z,angle+r)
    covered(world,marks,'IFC east • cross street glazed walk',
       [local(107.48,38.3,11.012),local(117.,38.3,11.012),local(146.18,38.3,10.819),local(154.5,38.3,10.819)],5.61,True,
       [support(115.94,38.3,11.012,0),support(147.,38.3,10.819,0)])
    covered(world,marks,'Harbour deck • lower landing over Man Kwong',
       [local(171.92,217.42,10.597),local(168.99,240.16,10.151),local(164.907,270.53,8.177)],4.164,True,
       [support(171.61,220.0,10.55,1.697),support(169.8,234.3,10.356,1.697),support(165.47,265.81,8.474,1.697)])
    # A pair of parallel flights connect the roof garden to the outward bridge.
    m=along(world,'Pair of stepped conveyors and curved landing shoes')
    for i in range(28):
        t=i/28;x=174.82-2.90*t;y=204.47+12.978*t
        v=14.5-3.901*t
        m.box((x,y,v-.12),(5.124,.544,.246),'Steel',.211)
        for u in (-1.23,1.23):
            a,b=trans((x,y),.211,u,.179)
            m.box((a,b,v+.012),(2.07,.041,.039),'Ochre',.211)
    for dx in [-2.48,0,2.48]:
        for z,k,d,h in [(.525,'ForestGlaze',.128,1.11),(.096,'Alu',.204,.211),(1.07,'Recessed',.182,.094)]:
            a=trans((174.82,204.47),.211,dx,0);b=trans((171.92,217.46),.211,dx,0)
            m.bar((*a,14.5+z),(*b,10.598+z),d,h,k)
    m.bar((174.82,204.47,13.92),(171.92,217.46,10.017),5.21,.818,'Limestone')
    m.box((174.82,198.81,14.273),(5.77,11.99,.455),'Paver')
    m.pipe((174.8,200.6,3.899),(174.8,200.6,14.07),.541,'Limestone',16)
    m.done()
def bus_terminus(world,marks,plots):
    # Bays are centred between the survey bus lanes, not on the carriageway axes.
    def shelter(i,x,y,r,length,width):
        m=world.mesh('Bus bay %02d • bench, frame, drain'%i,garden,(x,y,0),r)
        m.box((0,0,Q+.036),(length+.38,width+.034,.069),'WalkGrey')
        count=max(2,round(length/3.24))
        for j in range(count+1):
            t=length*(j/count-.5)
            if j%2==0:
                m.pipe((t,-.168,Q),(t,-.168,7.195),.081,'Steel',9)
                m.pipe((t,-.168,Q),(t,-.168,Q+.247),.137,'Basalt',10)
                m.bar((t,-.168,6.447),(t,width*.37,7.127),.087,.116,'Steel')
                if j<count:
                    m.box((t,-.273,5.718),(.632,.114,1.226),'Iron')
                    m.box((t,-.338,5.722),(.578,.052,1.127),'Paper')
                    for k in range(7):m.box((t,-.366,5.986-.116*k),(.488,.009,.037),'Limestone')
                    m.box((t,-.368,6.117),(.569,.017,.202),'CityBlue' if i%2 else 'Marine')
            if j==count:continue
            d=length/count
            m.box((t+d*.5,0,7.251),(d-.016,width+.541,.072),'Frosted' if j%3 else 'Nacre')
            m.box((t,0,7.142),(.106,width+.579,.178),'Alu')
        for s in [-1,1]:
            m.box((0,s*(.267+width*.5),7.228),(length+.224,.148,.262),'Armour')
            m.box((0,s*.548,7.137),(length-.275,.071,.073),'SoffitStrip')
        for j in range(3):
            x0=.225+length*(j-1)/3.6
            for k in range(6):
                m.box((x0,.275+.085*k,4.685),(2.842,.078,.078),'Oak')
                if k<4:m.box((x0,.241-k*.033,4.884+.09*k),(2.842,.071,.072),'Oak')
            for dx in (-1.198,1.19):
                m.bar((x0+dx,.547,Q),(x0+dx,.547,4.666),.099,.125,'Iron')
                m.bar((x0+dx,.56,4.646),(x0+dx,.126,5.163),.085,.081,'Iron')
        m.done()
        marks['obstacles'].append([x,y,length*.495,.768,r])
    sites=[(76,111.18,-.573,26.),(84.45,113.51,-.566,22.),(72.53,99.19,-.572,23.9),
        (120.66,151.29,-.379,13.26),(94.,152.,-.38,15.56),(67.,159.,-.38,9.75)]
    n=0
    for x,y,r,lg in sites:
        for d in (0.,1.,-1.,2.,-2.,3.,-3.,4.,-4.,5.,-5.):
            u,v=trans((x,y),r,0.,d)
            if not plots.buffer(.06).contains(LineString([trans((u,v),r,dx,0.) for dx in (-lg*.5,lg*.5)]).buffer(1.027,cap_style=2)):continue
            if any(abs((X-u)*cos(r)+(Y-v)*sin(r))<lg*.539 and abs((Y-v)*cos(r)-(X-u)*sin(r))<2.77 for X,Y,*other in marks['canopy']):continue
            shelter(n,u,v,r,lg,1.968);n+=1;break
    marks['civil']['shelters']=n
def enrich(world,marks,plots,spine):
    marks['newWalls']=[]
    terraces(world,marks)
    link_to_pier(world,marks)
    bus_terminus(world,marks,plots)
    marks['civil']['commercialFronts']=len(marks['newWalls'])
    print('TERRACES',marks['civil'],len(marks['skywalks']),'links',len(marks['canopy']),'trees')
