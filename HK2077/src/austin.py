"""Austin Road West. Street-level shop fittings, transfer hall and fixed transit furniture.
Built after the structural shell. The common frame and original cross-street stair are kept.
"""
from math import pi,cos,sin,atan2,hypot
from square import sign
from wayfinding import _Type
from lobbies import Frame
from west import RoadFrame,octo
NK='wk_rail';AL='wk_anod';DARK='wk_screen';CEDAR='sky_cedar';GL='wk_shop';MILK='au_ink'
LIGHT='au_led';CHERRY='au_cherry';JADE='au_enamel';WARM='au_cream'
def circ(n,x,y,z,h,r,c,seg=10):n.pipe((x,y,z),(x,y,z+h),r,c,seg)
def write(n,word,x,y,z,width,height,mat=MILK,back=False):
    k=-1 if back else 1
    sign(n.s,n.s.aufont,word,n.p(x,y,z),(k*n.c,k*n.t),width,height,mat,.005)
def area(n,x,y,z,w,d,p,tint=(1.,.8,.613)):
    n.s.austin_lights.append(('02.K9.%d'%len(n.s.austin_lights),n.p(x,y,z),n.p(x,y,z-1.),(w,d),p,tint))
def oct_b(n,x,y,z,w,d,h,c,mat):
    n.slab(octo(x,y,w,d,c),z,z+h,mat)
def kiosk(n,number):
    # Access drawer, backlit product locker, five shelves with individually
    # orientable facings and a recessed payment bar. Static pre-production asset.
    n.s.group('WK.02.Hall.Vending.'+str(number))
    tone=(JADE,CHERRY,DARK)[number]
    B=n.box
    oct_b(n,0,0,.032,1.376,.902,2.04,.063,tone)
    B(0,-.457,1.113,1.316,.056,1.902,'wk_graph')
    B(-.142,-.49,1.229,.943,.056,1.259,'wk_paper')
    for side in (-1,1):
        B(.65*side,-.492,1.11,.046,.09,1.949,NK)
        B(-.142+side*.467,-.559,1.243,.025,.137,1.257,LIGHT)
    for j in range(5):
        z=.613+j*.245
        B(-.141,-.571,z,.886,.164,.021,NK)
        B(-.141,-.656,z-.016,.9,.018,.036,CHERRY if j==1 else 'wk_frame')
        for i in range(7):
            x=-.505+i*.12155
            m=['au_tin','au_melon','au_lime',JADE,'wk_rubine','wk_paper','au_citrus'][(i//2+number+j*3)%7]
            if j in (0,2):
                circ(n,x,-.555,z+.012,.139,.037,m,8)
                circ(n,x,-.555,z+.149,.035,.02,NK,7)
                circ(n,x,-.555,z+.18,.017,.021,'wk_rubine',7)
            else:
                circ(n,x,-.556,z+.012,.125,.043,m,9)
                circ(n,x,-.556,z+.135,.007,.041,NK,9)
            B(x,-.597,z+.079,.043,.006,.045,'wk_paper')
            B(x,-.667,z-.015,.054,.006,.018,LIGHT if (i+j)%8 else 'wk_rubine')
    B(-.145,-.672,1.206,.918,.013,1.241,'au_glass')
    B(0,-.508,1.957,1.233,.07,.178,tone)
    write(n,['清涼飲品','港式奶茶','涼茶'][number],-.135,-.549,1.959,.811,.127,LIGHT)
    B(-.15,-.514,.34,.854,.084,.257,DARK)
    B(-.15,-.542,.321,.796,.047,.167,AL)
    B(-.15,-.578,.243,.823,.12,.025,NK)
    B(.487,-.517,1.348,.219,.076,.483,'wk_graph')
    B(.487,-.561,1.472,.184,.025,.136,'sq_aqua')
    for j in range(3):
        for i in range(3):
            B(.424+i*.059,-.562,1.217+j*.056,.049,.029,.041,NK)
    for y0 in (1.69,1.03):
        B(.491,-.516,y0,.214,.085,.102,AL)
        B(.491,-.562,y0,.161,.031,.019,DARK)
    for i in range(12):B(.408+i*.016,-.495,.455,.007,.023,.312,AL)
    for k in (-1,1):
        for j in (-1,1):circ(n,k*.569,j*.31,-.006,.063,.052,'wk_rubber',7)
def ticket(n,j):
    n.s.group('WK.02.Hall.Fare%02d'%j)
    oct_b(n,0,0,0,.318,1.722,.864,.084,AL)
    for side in (-1,1):
        n.box(side*.145,.052,.494,.046,1.307,.67,'wk_haze')
        n.box(side*.161,.052,.1,.036,1.412,.091,DARK)
    oct_b(n,0,0,.861,.338,1.779,.155,.108,NK)
    oct_b(n,0,0,.998,.297,1.74,.047,.09,DARK)
    n.box(0,-.733,1.086,.242,.237,.097,CHERRY if j>5 else JADE)
    n.box(0,-.737,1.138,.192,.166,.017,'sq_aqua' if j<=5 else 'wk_koi')
    n.box(0,-.877,.752,.205,.045,.176,DARK)
    for k in (-1,1):
        n.bar((.064*k,-.912,.741),(0,-.912,.808),.024,.019,'sq_stem')
        n.box(k*.103,.26,1.196,.023,.478,.369,GL)
    n.box(0,-.907,.752,.019,.012,.099,'sq_stem')
    n.box(0,.112,1.152,.228,.089,.216,DARK)
    n.box(0,.062,1.156,.189,.014,.158,'sq_aqua')
def hall(n):
    n.s.group('WK.02.Hall.Stone')
    B=n.box
    B(24.8,39.388,.084,39.31,39.972,.192,'sq_basalt')
    for j in range(23):
        for i in range(24):
            x=5.989+i*1.635
            y=20.266+j*1.737
            mat=['sky_pale','sky_mist','sky_greige','sky_pale'][(i*13+i*j*5+j*3)%4]
            B(x,y,.196,1.626,1.727,.036,mat)
    for side in (-1,1):
        B(36.25+side*.148,35.568,.22,.062,39.714,.012,'sq_baluster')
    for k in range(22):
        for t in (-.156,0,.156):
            B(12.14+k*1.137,25.6+t,.217,1.127,.061,.013,'sq_baluster')
    # Mezzanine. New entrance openings align with stair and public crossing.
    n.s.group('WK.02.Hall.Transfer')
    for j in range(8):ticket(n.sub(18.25+j*1.834,29.281,.214),j)
    for j in range(5):
        x=15.69+j*5.25
        B(x,34.372,5.99,.183,.214,3.889,NK)
        B(x,34.372,5.566,.121,.125,3.703,'wk_anod')
    B(25.29,34.345,4.3,22.817,.62,1.39,DARK)
    B(25.26,34.021,3.686,22.756,.042,.127,CHERRY)
    for i,(x,txt,eng) in enumerate([(19.5,'九龍站','KOWLOON'),(25.024,'空中港','AIR  TAXI'),(31.64,'西九龍','WEST  KOWLOON')]):
        write(n,txt,x,34.025,4.517,4.916,.516,LIGHT)
        write(n,eng,x,34.025,4.011,4.872,.244,LIGHT)
        if i!=2:B(x+2.89,34.014,4.368,.034,.049,.994,'wk_bronze')
    for x in (14.43,17.3,32.41,42.16):
        B(x,29.3,1.249,.126,.143,2.084,'wk_rail')
    for x,w in [(15.873,2.89),(33.399,2.03),(40.217,3.82)]:
        B(x,29.298,.823,w,.093,1.241,GL)
        B(x,29.298,1.471,w,.117,.087,NK)
    for j in range(3):kiosk(n.sub(40.62,23.61+1.679*j,.214,-pi/2),j)
    n.s.group('WK.02.Hall.East')
    for y in (23.,29.,38.,46.,55.):
        for x in (14.863,25.367,36.418):
            z=7.415 if y==38. else 15.32
            if z>10:
                for xx in (x-2.86,x+2.86):
                    circ(n,xx,y,z+.17,17.712-z,.025,'wk_anod',6)
            B(x,y,z,7.87,.616,.203,'wk_anod')
            B(x,y,z-.111,7.73,.556,.034,LIGHT)
            area(n,x,y,z-.164,7.153,.563,624. if y==38 else 1534.,(.821,.934,1.))
    # Registered signs on the engineering cross-beam over the portal.
    for k in (-1,1):B(24.6+k*11.17,17.148,22.366,.4,.14,1.715,'wk_paper')
    write(n,'柯士甸',24.61,17.195,22.791,10.213,1.456,LIGHT)
    write(n,'A U S T I N',24.61,17.195,21.546,10.117,.654,LIGHT)

def shade(n,ix,length):
    # A shallow green roof opens onto the real northern footway.
    B=n.box
    B(0,0,.53,length,1.69,.592,'sq_liner')
    B(0,0,.85,length+.144,1.77,.096,'sky_warm')
    B(0,0,.913,length-.276,1.412,.069,'sky_soil')
    for k in (-1,1):
        B(0,k*.823,.767,length-.186,.144,.077,NK)
        B(k*length*.27,-1.136,.403,.172,.587,.368,'sq_rail')
    for i in range(5):B(0,-.941-.114*i,.664,length*.81,.093,.082,CEDAR)
    for i in range(18):
        u=(i%9-4)*(length-.521)/9
        v=.447 if i>=9 else -.447
        for k in range(8):
            a=ix+.786*k+u
            d=.153+.189*((k*71+i*13)%17)/17.
            x=u+d*cos(a)
            y=v+d*sin(a)
            h=1.062+d
            # Two-sided folded leaf fans, visible against the lighter granite cap.
            f=[n.p(u,v,.929),n.p(.46*u+.54*x+.048*sin(a),.46*v+.54*y-.048*cos(a),h-.047),
               n.p(x,y,h),n.p(.46*u+.54*x-.048*sin(a),.46*v+.54*y+.048*cos(a),h-.047)]
            n.s.mesh(f,[0,1,2,0,2,3],'canopy_%02d'%((k+i*3)%11))
    n.s.austin_trees.append((*n.p(0,0,.947),.716+.095*(ix%3),ix*1.27))

def shop_sign(n,i,caption,w):
    B=n.box
    tone=(JADE,CHERRY,DARK,'wk_umber')[i%4]
    B(0,0,0,w,.242,1.087,NK)
    B(0,.129,0,w-.053,.075,.998,tone)
    for k in (-1,1):
        B(k*(w/2-.14),.171,0,.044,.029,.862,'wk_paper')
        B(0,.184,k*.403,w-.189,.03,.022,'wk_cable')
    # Read from the roadway, facing south.
    write(n,caption,0,.184,.011,w-.413,.582,LIGHT,True)
    for k in (-1,1):
        B(k*w*.36,-.687,.104,.092,1.188,.094,'wk_frame')
        n.bar((k*w*.36,-.16,.09),(k*w*.36,-1.182,.921),.055,.064,'wk_rail')
def blade(n,i,text):
    # Suspended double-sided address panel, clear of the 2.4 m footway envelope.
    B=n.box
    m=(CHERRY,JADE,DARK)[i%3]
    h=1.31*len(text)+.71
    B(0,0,h/2,.382,1.755,h,'wk_frame')
    for j in range(3):
        y=h*(.084+.411*j)
        B(0,-2.064,y,.16,2.565,.141,'wk_rail')
        n.bar((0,-.86,y),(0,-3.36,y+.832),.091,.073,'wk_frame')
        B(0,-3.351,y+.385,.432,.178,1.186,'wk_frame')
    for k in (-1,1):
        B(.2*k,0,h/2,.096,1.674,h-.144,m)
        for edge in (-1,1):
            B(.254*k,.743*edge,h/2,.039,.031,h-.309,'wk_neon' if i%2 else 'sq_aqua')
        a=n.sub(0,0,0,k*pi/2)
        for t,ch in enumerate(text):
            write(a,ch,0,-.268,h-.926-1.31*t,1.146,1.112,LIGHT)
    B(0,0,.101,.22,1.356,.063,'wk_cream')

def asphalt(n):
    B=n.box
    n.s.group('WK.02.Street.ServiceCovers')
    for j,(x,y,r) in enumerate([(-66,-4.17,.386),(-13,3.91,.52),(43,1.76,.321),(62.1,-8.58,.418),(70.43,-3.25,.452),(3.28,-5.74,.319),(-5.73,-10,.412)]):
        # A stepped ring and anti-slip pattern keep service covers below tyre height.
        for k in range(3):
            circ(n,x,y,.087+k*.0019,.0023,r-.021*k,(AL,'wk_graph','au_iron')[k],24)
        for i in range(-5,6):
            a=r*i/6.1
            edge=max(0.,(r-.054)**2-a*a)**.5
            B(x+a,y,.094,.022,max(.045,edge*1.812),.003,'wk_baffle',.0)
        for a in (-.6,.6):
            B(x,y+a*r,.095,.117,.026,.004,'wk_graph')
    # Treated seams between the two asphalt pours and fine patched strips.
    for i in range(18):
        xx=-97.35+i*11.16
        for k in (-1,1):
            if 9.<xx<40:continue
            for j in range(4):
                n.bar((xx+.067*sin(i+j),k*(.41+j*3),.089),(xx+.067*sin(i+j+1),k*(.41+(j+1)*3),.089),.024,.003,'au_joint')
            B(xx,k*(9.877 if i%3 else 1.852),.088,2.486,.047,.002,'au_joint')
    n.s.group('WK.02.Street.Footway')
    for k in (-1,1):
        for j in range(121):
            x=-99.6+j*1.659
            B(x,k*16.19,.216,.013,6.276,.005,'wk_joint')
        for j in range(7):
            B(0,k*(13.58+j*.831),.216,200.951,.013,.004,'wk_joint')
        for x0,x1 in [(-99.,-36.8),(-31.1,91.)]:
            for p in (-1,0,1):
                B((x0+x1)/2,k*(15.52+.095*p),.223,x1-x0,.048,.014,'wk_caution')
        for x in (35.06,36.33,37.6):
            B(x,k*13.63,.23,1.251,.556,.028,'sq_baluster')
            for j in range(9):
                for p in (-1,0,1):
                    B(x+(j-4)*.141,k*(13.63+.15*p),.252,.065,.067,.018,'wk_caution')
    n.s.group('WK.02.Street.Gardens')
    for i,x in enumerate((-87.74,-58.45,-40.175,-20.31,49.64,62.05,84.97)):
        shade(n.sub(x,16.923),i,4.526 if i%3 else 5.112)
    for i,x in enumerate((-87.464,-67.906,-47.54,-9.717,7.62,44.11,51.16,81.36)):
        # Narrower planters along the older arcade do not cross its tactile strip.
        B(x,-13.973,.526,2.509,1.097,.624,'sq_liner')
        B(x,-13.973,.843,2.552,1.127,.114,'sky_straw')
        B(x,-13.973,.904,2.322,.942,.023,'sky_soil')
        n.s.austin_trees.append((*n.p(x,-13.973,.911),.61+.053*(i%3),i*2.41))

def corner(n):
    n.s.group('WK.02.Street.Neon')
    rows=[(-83.13,'源記海味'),(-50.31,'昌盛電器'),(-18.71,'永安堂'),(1.434,'新興茶記'),
          (37.167,'南華眼鏡'),(45.332,'海記'),(54.137,'鮮果店'),(61.041,'冰室'),(73.671,'美都'),(81.26,'照相館')]
    for j,(x,text) in enumerate(rows):
        shop_sign(n.sub(x,-17.797,4.861),j,text,4.194 if j!=7 else 3.614)
    for j,(x,text,z) in enumerate([(-53.9,'電器',5.31),(-16.74,'藥房',4.61),(6.82,'茶餐廳',5.58),
                                (42.123,'眼鏡',5.16),(51.51,'鮮果',4.96),(76.77,'攝影',5.138)]):
        blade(n.sub(x,-15.274,z),j,text)
    # Stone street tablet on the overbridge, lit from the top edge.
    for k in (-1,1):
        a=n.sub(-4.+k*3.469,-.06,8.575,k*pi/2)
        a.box(0,0,0,6.21,.193,1.34,'wk_graph')
        a.box(0,-.113,0,6.106,.054,1.211,'au_way')
        a.box(0,-.19,.603,6.136,.221,.06,'wk_rail')
        write(a,'柯士甸道西',0,-.153,.207,5.707,.43,LIGHT)
        write(a,'AUSTIN  ROAD  WEST',0,-.153,-.304,5.524,.283,MILK)

def build(s,g):
    a=RoadFrame(s)
    n=Frame(s,720.,1960.85,5.,a.angle)
    for key,colour,metal,rough in [('ink','f2eee1',.066,.322),('enamel','123e37',.26,.267),
        ('way','184965',.2,.387),('tin','b5c1ca',.66,.37),('iron','434a51',.616,.65),
        ('cherry','aa1926',.202,.331),('melon','c27066',.112,.39),('lime','a9bf58',.091,.447),
        ('citrus','e18937',.147,.418),('joint','2f3541',.044,.91)]:s.mat('au_'+key,colour,metal=metal,rough=rough)
    s.mat('au_glass','415e66',metal=.048,rough=.115,alpha=.048)
    s.mat(LIGHT,'fff6e9',metal=.067,rough=.286,emit=.608)
    s.mat(WARM,'ffae5b',rough=.392,emit=.674)
    s.austin_trees=[]
    s.aufont=_Type()
    try:
        def shot(key,eye,target,lens):s.camera(key,n.p(*eye),n.p(*target),lens=lens)
        hall(n)
        asphalt(n)
        corner(n)
        shot('02.AustinLanding',(24.48,19.78,1.94),(26.48,37.69,3.244),22.)
        shot('02.AustinSoda',(36.968,23.064,1.686),(40.03,25.115,1.516),33.)
        shot('02.AustinPavement',(68.91,-15.072,1.869),(45.71,-17.919,2.036),26.4)
        shot('02.AustinCrossing',(46.825,-14.773,1.935),(22.927,21.319,10.752),21.)
    finally:
        s.aufont.close()
