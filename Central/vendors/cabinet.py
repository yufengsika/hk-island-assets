"""Metre-scale street vending unit. Exterior, switchgear, stock bins and hinges."""
from vendor_core import *
from beverages import ITEMS,make_item

from vendor_points import *
CATEGORIES={}

def finish(m,parent,group='Cabinet',pivot=(0.,0.,0.),bevel=0.):
    ob=m.finish(bevel=bevel,pivot=pivot,uv=False)
    ob.parent=parent
    ob.location=V(pivot)-V(parent.get('rest_pivot',(0.,0.,0.)))
    ob['rest_pivot']=tuple(float(a) for a in pivot)
    CATEGORIES[ob.name]=group
    return ob

def shell(root):
    m=Mesh('Vend_InsulatedShell')
    # Gasketed food-safe liner and insulated exterior. Central volume is hollow.
    for side in (-1,1):
        m.box((side*.6095,.0175,1.0095),(.061,.773,1.881),'CabinetRed')
        m.box((side*.575,.016,1.003),(.008,.729,1.793),'Oyster')
    m.box((0,.375,1.0095),(1.162,.068,1.881),'CabinetRed')
    m.box((0,.009,.097),(1.167,.749,.058),'CabinetRed')
    m.box((0,.012,1.923),(1.167,.748,.054),'CabinetRed')
    finish(m,root,bevel=.009)
    m=Mesh('Vend_Chassis')
    m.box((0,.04,.075),(1.024,.593,.038),'Mica')
    for x in (-.509,.509):
        for y in (-.289,.29):
            m.cyl(x,y,.057,.027,.058,'Graphite',12)
            m.cyl(x,y,.025,.035,.019,'Steel',6)
            m.cyl(x,y,.011,.051,.022,'Rubber',24,.045)
    m.box((0,-.366,.099),(1.199,.04,.068),'DullGarnet')
    m.box((0,-.391,.096),(1.173,.01,.035),'Aluminium')
    for x in (-.547,-.528,-.25,.25,.528,.547):screw(m,x,-.396,.096,.003)
    finish(m,root)
    m=Mesh('Vend_Condenser')
    m.box((0,.41,.46),(1.135,.005,.624),'TailRed')
    m.box((-.19,.414,.49),(.614,.004,.486),'Mica')
    for i in range(19):
        m.box((-.19,.419,.269+.024*i),(.604,.017,.004),'CastSteel',(-.33,0,0))
    for x in (-.483,-.169,.091):m.box((x,.431,.484),(.013,.004,.473),'Steel')
    m.box((.327,.416,.54),(.34,.008,.25),'Oyster')
    for j in range(7):
        m.box((.322,.42,.458+.01*j),(.247+.045*sin(j*1.25),.0008,.003),'Graphite')
    for j in range(17):
        m.box((.237+j*.011,.421,.596),(.0022+.004*(j%3)/2,.00085,.064),'Mica')
    m.tube((.414,.401,.287),(.414,.429,.287),.025,'Bakelite',24)
    m.path([(.414,.43,.287),(.414,.437,.271),(.414,.437,.174),(.412,.435,.098),(.396,.43,.045),
            (.368,.419,.018),(.339,.394,.011),(.299,.353,.009),(.275,.287,.009)],.008,'Rubber',8)
    for side in (-1,1):
        m.box((side*.6406,.093,.403),(.0019,.418,.329),'DullGarnet')
        m.box((side*.6419,.093,.403),(.0018,.393,.294),'Bakelite')
        for i in range(14):
            m.box((side*.645,.093,.269+.02*i),(.013,.386,.005),'TailRed',(0,.34*side,0))
        for y in [-.08,.092,.268]:m.box((side*.651,.093+y-.092,.401),(.002,.009,.291),'RedEnamel')
        m.box((side*.6406,.012,1.683),(.002,.746,.031),'WarmStripe')
        m.box((side*.6407,.012,1.658),(.002,.746,.009),'Vanilla')
    finish(m,root)
    m=Mesh('Vend_Compressor')
    m.cyl(.395,.063,.356,.131,.334,'Mica',28)
    m.ell((.395,.063,.52),(.129,.129,.081),'Mica',24,8)
    m.ring((.395,.063,.366),(0,0,1),.131,.005,'Graphite',32,6)
    for x in [.334,.454]:
        m.cyl(x,.063,.553,.014,.14,'Copper',12)
        m.path([(x,.063,.59),(x,.062,.638),(x-.009,.062,.662),(x-.04,.062,.679),(x-.051,.077,.696),(x-.051,.258,.696)],.007,'Copper',8)
    m.box((-.159,.247,.59),(.767,.116,.897),'CastSteel')
    for j in range(11):
        m.path([(-.494,.164,.255+j*.060),(.132,.164,.255+j*.060),(.153,.168,.263+j*.060),(.157,.168,.277+j*.060),
                (.144,.168,.285+j*.060),(-.494,.168,.285+j*.060)],.0062,'Copper',7)
    finish(m,root,group='Refrigeration')
    m=Mesh('Vend_DoorHinges')
    for z in [.266,.915,1.741]:
        for j in [-1,1]:m.cyl(-.608,-.412,z+j*.047,.012,.042,'Inox',20)
        m.cyl(-.608,-.412,z,.011,.045,'Steel',20)
        m.cyl(-.608,-.412,z+.07,.009,.005,'Chrome',16)
        m.box((-.616,-.390,z),(.029,.044,.146),'Aluminium')
        m.box((-.610,-.415,z),(.025,.009,.044),'Steel')
    finish(m,root,group='Door')
    m=Mesh('Vend_FasciaSeal')
    rim(m,0,-.366,1.009,1.244,.017,1.804,.028,.013,'Rubber',6)
    finish(m,root)

def storage(root):
    m=Mesh('Vend_StockChutes')
    # Each lane is open at the bottom. The actual sale item descends vertically
    # from behind the panel into a full-height, 246 mm clear collection aperture.
    m.box((-.157,-.096,.576),(.816,.018,.594),'Steel')
    for x in [-.5545,-.2895,-.0245,.2405]:
        m.box((x,-.234,.56),(.007,.257,.577),'Silver')
    for item in ITEMS.values():
        x=item['x']
        for side in (-1,1):
            m.box((x+side*.057,STORE_Y,.724),(.004,.128,.293),'Graphite')
            m.cyl(x+side*.044,STORE_Y-.047,.724,.003,.293,'Inox',10)
        m.box((x,-.156,.715),(.12,.022,.306),'Mica')
        m.box((x,-.129,.423),(.098,.031,.114),'Rubber')
    m.box((-.157,-.246,.299),(.796,.296,.022),'Inox')
    m.box((-.157,-.375,.299),(.799,.051,.019),'CastSteel')
    for a in [-.53,.216]:m.box((a,-.249,.438),(.007,.264,.247),'Rubber')
    for i in range(6):
        x=-.493+i*.135
        m.box((x,-.262,.309),(.012,.225,.001),'Bakelite')
    finish(m,root,group='Refrigeration',bevel=.0006)
    m=Mesh('Vend_DisplayLiner')
    m.box((-.157,-.152,1.33),(.812,.02,.867),'DisplayWhite')
    for side in [-1,1]:
        m.box((-.157+side*.411,-.259,1.33),(.012,.222,.882),'Inox')
        m.box((-.157+side*.401,-.251,1.33),(.008,.2,.866),'DisplayWhite')
        m.box((-.157+side*.393,-.341,1.33),(.009,.02,.854),'IceLED')
    m.box((-.157,-.258,1.759),(.822,.223,.025),'DisplayWhite')
    m.box((-.157,-.258,.884),(.822,.223,.027),'Mica')
    for z in ROW_Z:
        m.box((-.157,-.261,z-.012),(.798,.209,.024),'Vanilla')
        m.box((-.157,-.351,z-.008),(.802,.023,.021),'Steel')
        m.box((-.157,-.365,z-.005),(.793,.007,.005),'IceLED')
        m.box((-.157,-.277,z+.241),(.759,.053,.009),'IceLED')
        for x in [-.2895,-.0245]:
            m.box((x,-.258,z+.107),(.003,.19,.211),'Silver')
        for item in ITEMS.values():
            x=item['x']
            for side in [-1,1]:
                m.cyl(x+.118*side,-.339,z+.041,.0024,.081,'Chrome',10)
            m.tube((x-.121,-.341,z+.037),(x+.121,-.341,z+.037),.0018,'Chrome',10)
    finish(m,root,group='Display',bevel=.00091)

def load_stock(root):
    items={}
    for key,item in ITEMS.items():
        master=make_item(key);master.location=(item['x'],STORE_Y,REST_Z);master.parent=root
        CATEGORIES[master.name]='Dispense'
        items[key]=master
        for r,z in enumerate(ROW_Z):
            for j in range(3):
                x=item['x']+(j-1)*.082
                bottle=linked(master,f'Vend_{key}_R{r+1}_C{j+1}',(x,-.275,z),
                    .084*sin(j*7.15+r*2.6+(item['ml']%17)),root)
                bottle['use']='showcase';bottle['shelf']=r+1
                CATEGORIES[bottle.name]='Display'
    return items

def door_frame(root):
    m=Mesh('Vend_ServiceDoor')
    # Front skin assembled around open display and pickup portals.
    left,right=-.602,.602
    for z0,z1 in [(.119,.286),(.563,.887),(1.766,1.905)]:
        m.box((0,-.388,(z0+z1)*.5),(1.204,.039,z1-z0),'RedEnamel')
    for z0,z1,x0,x1 in [(.286,.563,-.55,.236),(.887,1.766,-.562,.248)]:
        m.box(((left+x0)*.5,-.388,(z0+z1)*.5),(x0-left,.039,z1-z0),'RedEnamel')
        m.box(((x1+right)*.5,-.388,(z0+z1)*.5),(right-x1,.039,z1-z0),'RedEnamel')
    rim(m,0,-.397,1.012,1.221,.035,1.811,.021,.012,'TailRed',7)
    rim(m,0,-.410,1.012,1.201,.007,1.794,.019,.005,'Vanilla',7)
    door=finish(m,root,group='Door',pivot=DOOR,bevel=.0018)
    action(door,'opening',0.,'maintenance')
    drive(door,'rotation_euler',2,f'{radians(DOOR_ANGLE)}*amount',door,'opening')
    door['open_deg']=DOOR_ANGLE
    m=Mesh('Vend_VitrineGasket')
    rim(m,-.157,-.405,1.3265,.852,.034,.921,.035,.025,'Vanilla',7)
    rim(m,-.157,-.414,1.3265,.815,.013,.881,.028,.012,'Inox',7)
    rim(m,-.157,-.413,1.3265,.795,.011,.868,.024,.009,'Seal',7)
    rim(m,-.157,-.415,.426,.843,.022,.326,.028,.031,'Vanilla',7)
    rim(m,-.157,-.419,.425,.79,.014,.282,.020,.013,'Seal',7)
    for x in (-.569,.255):
        for z in (.859,.317,.54,1.742):screw(m,x,-.427,z)
    finish(m,door,group='Door')
    m=Mesh('Vend_SafetyGlass')
    # Single tempered pane avoids double alpha compositing in WebGL.
    m.add([(-.552,-.403,.894),(.238,-.403,.894),(.238,-.403,1.759),(-.552,-.403,1.759)],[(0,1,2,3)],'Vitrine')
    finish(m,door,group='Door')
    return door

def marquee(door):
    m=Mesh('Vend_LightBox')
    plate(m,0,-.411,1.842,1.154,.016,.094,.026,'TailRed')
    plate(m,0,-.42,1.842,1.146,.005,.086,.022,'Vanilla')
    plate(m,-.466,-.4237,1.842,.197,.004,.075,.018,'CabinetRed')
    for i in range(3):wave(m,-.466,-.4264,1.859-i*.014,.147,.006,.005,'CitrusLED',2,40)
    caption(m,'港 島 冰 室',-.13,-.4242,1.842,.392,.056,'TailRed')
    for i,z in enumerate([1.847,1.839,1.831]):m.box((.104,-.424,z),(.042,.0012,.0026),'RedEnamel')
    caption(m,'ISLAND  COLD  DRINKS',.348,-.4241,1.842,.398,.030,'CabinetRed')
    finish(m,door,group='Signage')
    m=Mesh('Vend_PickupLegend')
    caption(m,'取 飲 品',-.396,-.4172,.641,.212,.041,'Vanilla')
    caption(m,'PICK UP',-.397,-.4172,.606,.174,.017,'Vanilla')
    for i in range(3):
        x=-.164+i*.039
        m.prism([(x-.015,.643),(x,.621),(x+.015,.643),(x+.008,.643),(x,.632),(x-.008,.643)],-.416,-.413,'WarmStripe',1)
    for i in range(3):wave(m,.105,-.413, .648-i*.014,.206,.006,.0045,'Vanilla',3.5,40)
    finish(m,door,group='Signage')
    m=Mesh('Vend_VentTrim')
    plate(m,-.157,-.41,.197,.836,.011,.104,.011,'TailRed')
    for i in range(5):
        m.box((-.157,-.42,.165+i*.016),(.807,.012,.005),'RedEnamel',(-.277,0,0))
    for x in [-.548,-.425,-.157,.108,.232]:m.box((x,-.424,.197),(.01,.004,.088),'CabinetRed')
    plate(m,.424,-.413,.391,.291,.019,.484,.015,'TailRed')
    plate(m,.424,-.424,.391,.267,.008,.458,.009,'CabinetRed')
    for i in range(17):
        z=.208+i*.0166
        plate(m,.424,-.429,z,.206,.002,.008,.003,'DullGarnet',3)
        m.box((.424,-.431,z+.004),(.201,.002,.0024),'RedEnamel')
    for i in [-1,1]:
        for j in [-1,1]:screw(m,.424+i*.119,-.429,.391+j*.211)
    plate(m,.424,-.430,.547,.213,.004,.051,.005,'Oyster')
    caption(m,'HKI   /   0727   •   230 V',.424,-.433,.547,.188,.013,'Graphite')
    finish(m,door,group='Door')


def add_press(ob):
    action(ob,'press',0,'push button')
    drive(ob,'location',1,f'{ob.location.y:.9f}+{PRESS_M}*amount',ob,'press')
    ob['press_m']=PRESS_M
    return ob

def selection(door):
    m=Mesh('Vend_SelectionStrip')
    plate(m,-.157,-.413,.785,.836,.014,.149,.019,'TailRed')
    plate(m,-.157,-.421,.785,.822,.008,.135,.015,'Vanilla')
    for key,item in ITEMS.items():
        x=item['x']
        plate(m,x,-.426,.791,.24,.007,.08,.031,'Mica')
        plate(m,x,-.430,.791,.232,.005,.072,.030,'TransitLED')
        plate(m,x,-.433,.791,.221,.004,.065,.028,'Seal')
        caption(m,item['en'],x,-.4256,.736,.183,.014,'DullGarnet')
        s=Mesh(BUTTON_PREFIX+key)
        plate(s,x,-.434,.791,.213,.014,.058,.024,'CitrusLED')
        plate(s,x-.068,-.441,.791,.066,.0028,.049,.022,item['accent'])
        caption(s,'$'+str(item['price']),x-.068,-.443,.791,.052,.023,item['ink'])
        caption(s,item['zh'],x+.032,-.4425,.791,.117,.024,'Mica')
        ob=finish(s,door,'Controls',(x,BUTTON_Y,.791))
        add_press(ob);ob['sku']=key
    finish(m,door,'Controls')

def payment(door):
    x=.424
    m=Mesh('Vend_PayBezel')
    plate(m,x,-.412,1.221,.301,.018,1.090,.023,'TailRed')
    plate(m,x,-.421,1.221,.288,.014,1.079,.018,'Vanilla')
    for side in [-1,1]:
        for z in [.697,1.742]:screw(m,x+side*.126,-.4285,z,.004,.37*side)
    caption(m,'選擇飲品',x,-.429,1.691,.188,.038,'CabinetRed')
    caption(m,'SELECT   /   TAP   /   COLLECT',x,-.429,1.646,.216,.012,'DullGarnet')
    plate(m,x,-.4276,1.536,.251,.0054,.137,.010,'Bakelite')
    plate(m,x,-.431,1.406,.253,.0075,.085,.009,'Mica')
    caption(m,'HK$',x-.097,-.4353,1.406,.040,.015,'CitrusLED')
    for ix in [-1,1]:
        for iz in [-1,1]:screw(m,x+ix*.117,-.4327,1.536+iz*.058,.0024)
    for i in range(3):
        disc(m,x-.084+i*.019,-.4329,1.483,.0035,.0018,'TransitLED' if i==0 else 'Steel',12)
    # Two blank real emissive display panes, ready for text and price overlays.
    s=Mesh('Vend_Screen')
    plate(s,SCREEN[0],SCREEN[1]+.001,SCREEN[2],.216,.002,.074,.004,'Screen')
    finish(s,door,'Controls',SCREEN)
    s=Mesh('Vend_Numeric')
    plate(s,LEDGER[0],LEDGER[1]+.001,LEDGER[2],.151,.002,.047,.004,'Screen')
    finish(s,door,'Controls',LEDGER)
    plate(m,x,-.433,1.216,.223,.011,.257,.019,'Bakelite')
    plate(m,x,-.440,1.216,.21,.007,.243,.016,'PaymentBlue')
    caption(m,'輕觸付款',x,-.445,1.314,.126,.020,'IceLED')
    caption(m,'TAP  CARD',x,-.445,1.119,.137,.015,'IceLED')
    s=Mesh('Vend_Reader')
    disc(s,x,-.444,1.215,.085,.003,'Graphite',48)
    disc(s,x,-.446,1.215,.078,.002,'PaymentBlue',48)
    s.ring((x,-.447,1.215),(0,1,0),.079,.0019,'TransitLED',48,6)
    for j in range(4):arc_path(s,x-.034,-.4476,1.215,.022+j*.012,-.81,.81,.00236,'IceLED')
    for j in range(2):
        s.path([(x-.045,-.4479,1.233+j*.006),(x-.021,-.4479,1.207+j*.006),
            (x-.043,-.4479,1.186+j*.006)],.0017,'CitrusLED',6)
    finish(s,door,'Controls',PAD)
    # Inset coin plate with a real gap between the upper and lower chromed lips.
    plate(m,x,-.433,.927,.217,.011,.274,.019,'CastSteel')
    caption(m,'投幣',x-.056,-.4396,1.036,.062,.02,'Graphite')
    caption(m,'COINS',x+.041,-.4396,1.036,.064,.013,'Graphite')
    s=Mesh('Vend_CoinSlot')
    plate(s,x,-.441,.991,.118,.007,.051,.011,'Graphite')
    for dz in [-1,1]:
        s.box((x,-.446,.991+.0085*dz),(.073,.005,.009),'Steel')
        for dx in [-1,1]:
            s.box((x+dx*.034,-.445,.991+.003*dz),(.006,.003,.007),'Inox')
    s.box((x,-.444,.991),(.062,.001,.008),'Black')
    finish(s,door,'Controls',COIN)
    caption(m,'$1    $2    $5   $10',x,-.440,.943,.171,.014,'Mica')
    caption(m,'退幣',x-.067,-.441,.878,.052,.019,'Graphite')
    plate(m,.461,-.443,.876,.134,.009,.057,.024,'Bakelite')
    s=Mesh('Vend_Refund')
    plate(s,.461,-.445,.876,.102,.012,.041,.017,'RedEnamel')
    caption(s,'RETURN',.461,-.4517,.876,.076,.012,'Vanilla')
    add_press(finish(s,door,'Controls',REFUND))
    plate(m,x,-.436,.764,.17,.013,.092,.009,'Inox')
    s=Mesh('Vend_ReturnCup')
    plate(s,x,-.438,.764,.137,.004,.071,.009,'Black')
    s.box((x,-.444,.734),(.14,.019,.009),'CastSteel')
    for side in [-1,1]:s.box((x+.067*side,-.443,.747),(.007,.018,.03),'CastSteel')
    finish(s,door,'Controls',ROLLER)
    for side in [-1,1]:
        for z in [.828,1.043]:screw(m,x+.095*side,-.440,z,.0037)
    finish(m,door,'Controls')

def outlet(door):
    m=Mesh(HINGE_NAME)
    plate(m,-.157,-.420,.428,.750,.012,.243,.014,'ClearRed')
    rim(m,-.157,-.427,.428,.741,.006,.236,.012,.006,'Inox')
    plate(m,-.157,-.430,.437,.683,.006,.157,.008,'DullGarnet')
    plate(m,-.157,-.434,.434,.672,.004,.145,.009,'Bakelite')
    # The grip is deliberately off the hatch, on two stand-offs.
    for side in (-1,1):
        m.box((-.157+side*.122,-.439,.42),(.018,.023,.024),'CastSteel')
        for dz in [-1,1]:screw(m,-.157+side*.122,-.451,.42+.006*dz,.0023)
    m.tube((-.277,-.448,.421),(-.037,-.448,.421),.008,'Silver',18)
    for sign in (-1,1):
        x=-.157+sign*.215
        m.prism([(x-.018,.422),(x,.445),(x+.018,.422),(x+.009,.422),(x,.433),(x-.009,.422)],-.437,-.4366,'Vanilla',1)
    caption(m,'LIFT',-.157,-.437,.476,.077,.019,'Vanilla')
    for x in [-.402,.088]:
        m.tube((x-.046,-.423,.556),(x+.046,-.423,.556),.006,'Steel',20)
        m.box((x,-.425,.542),(.105,.008,.016),'Inox')
        for side in [-1,1]:screw(m,x+.031*side,-.43,.542,.0033)
    hatch=finish(m,door,'Controls',FLAP)
    action(hatch,'opening',0.,'pickup')
    drive(hatch,'rotation_euler',0,f'{radians(FLAP_ANGLE)}*amount',hatch,'opening')
    hatch['open_deg']=FLAP_ANGLE
    return hatch

def wear(door):
    m=Mesh('Vend_EnamelWear')
    rng=random.Random(27719)
    # Local chipped paint and oxidation occur at the hinge edge, service latch,
    # tray rim and lower grille, never as full-frame image textures.
    for xx,yy,zz,w,h,n in [
        (-.596,-.4142,.357,.003,.145,15),(.596,-.4142,.901,.003,.302,12),
        (-.481,-.4283,.279,.069,.003,14),(.154,-.4283,.281,.08,.004,11),
        (-.554,-.4144,.138,.035,.003,10),(.527,-.4143,.136,.031,.003,7),
        (-.535,-.423,.879,.029,.002,7),(.281,-.413,.932,.001,.115,9)]:
        for i in range(n):
            x=xx+w*rng.uniform(-1,1);z=zz+h*rng.uniform(-1,1)
            dx=rng.uniform(.0005,.0047);dz=rng.uniform(.0003,.00135)
            if w<h:dx,dz=dz,dx
            k=rng.choice(['CastSteel','Oxide','Oyster','Grime'])
            points=[(x+dx*cos(j*tau/6)*rng.uniform(.71,1.3),z+dz*sin(j*tau/6)*rng.uniform(.71,1.3)) for j in range(6)]
            m.prism(points,yy-.00028,yy,k,1)
    for i in range(12):
        x=.424+rng.uniform(-.042,.047)
        z=.964+rng.uniform(-.009,.009)
        m.box((x,-.4391,z),(.00033,.0001,rng.uniform(.002,.009)),'Steel',(0,rng.uniform(.15,1.7),0))
    finish(m,door,'Door')

def configure_dispense(drinks):
    for key,ob in drinks.items():
        action(ob,'dispense',0.,'dispense')
        drive(ob,'location',2,f'{REST_Z}+({TRAY_Z-REST_Z})*min(1.,amount/.68)**2',ob,'dispense')
        drive(ob,'location',1,f'{STORE_Y}+({PUSH_Y-STORE_Y})*max(0.,(amount-.68)/.32)',ob,'dispense')
        ob['stored_bottom_m']=REST_Z;ob['tray_bottom_m']=TRAY_Z

def assemble():
    if bpy.data.objects.get('Vending'):raise ValueError('Duplicate vending root')
    CATEGORIES.clear();init_vendor()
    root=empty('Vending');root['units']='m';root['up']='+Z';root['front']='-Y'
    root['collection']='HKI Central / pier refreshment cabinet'
    root['currency']='HKD';root['model']='Original HKI 0727'
    shell(root);storage(root)
    drinks=load_stock(root);configure_dispense(drinks)
    door=door_frame(root);marquee(door);selection(door);payment(door)
    flap=outlet(door);wear(door)
    main=bpy.data.collections.new('Vending');bpy.context.scene.collection.children.link(main)
    groups={}
    for name in sorted(set(CATEGORIES.values())):
        groups[name]=bpy.data.collections.new('Vend_'+name)
        main.children.link(groups[name])
    for ob in [root]+list(root.children_recursive):
        section=main if ob==root else groups[CATEGORIES[ob.name]]
        section.objects.link(ob)
        for c in list(ob.users_collection):
            if c!=section:c.objects.unlink(ob)
    bpy.context.view_layer.update()
    return dict(root=root,door=door,hatch=flap,drinks=drinks,main=main)

