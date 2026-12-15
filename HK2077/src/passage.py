"""Shopfit and service lighting on the public transfer floors.
Positions follow the original E2 terminal survey cut and the IFC and EX32 axes.
All light sources stay in place when the active camera changes.
"""
from math import sin,cos,pi,hypot,atan2
from lobbies import Frame,palm,bench,octagon,BEARING,SPAN
import square,meshkit,exchange_rooms as xr
from wayfinding import _Type
def lift_label(n,f,cn,english,x,y,z,w,h=.574):
    n.box(x,y,z,w,.098,h,'lob_black')
    n.box(x,y-.051,z-h/2+.021,w-.026,.021,.031,'lob_gilt')
    axis=(n.c,n.t)
    square.sign(n.s,f,cn,n.p(x,y-.054,z+.078),axis,w-.269,h*.405,'lob_white',.004)
    square.sign(n.s,f,english,n.p(x,y-.054,z-.136),axis,w-.189,h*.181,'lob_go',.003)
def pool(n,x,y,z,w,d,pow,white=False):
    n.s.rooms.append(('04.service.%03d'%len(n.s.rooms),n.p(x,y,z),(w,d),pow,
        (.818,.929,1.) if white else (1.,.834,.64),n.a))
def side_site(n,trade,narrow=False):
    # 63.30 m interchange. A deep reveal, banquette and planters terminate
    # the passenger view without boxing off the change of direction.
    wide=3.83 if trade else 6.36
    face='lob_redstone' if trade else 'lob_wood'
    slat='lob_bronze' if trade else 'lob_nickel'
    deck='lob_sand' if trade else 'lob_floor'
    trim='lob_gilt' if trade else 'lob_inox'
    ceil=3.61 if trade else 4.136
    for k in (-1,1):
        L=wide-1.837;v=(wide+1.837)*.5
        b=n.sub(k*v,-.057 if trade else -1.251)
        b.box(0,0,ceil/2,L,.24,ceil,'lob_onyx')
        for j in range(13):
            x=((j+.5)/13.-.5)*L
            b.box(x,-.149,(ceil+.116)*.5,L/13.-.022,.163,ceil-.236,face if j%5 else 'lob_oak')
            if j%3==0:b.box(x+.5*L/13.,-.204,ceil*.5,.014,.079,ceil-.23,trim)
        b.box(0,-.156,.174,L,.154,.256,slat)
        b.box(0,-.26,ceil-.319,L,.338,.178,'lob_onyx')
        b.box(0,-.301,ceil-.424,L-.076,.165,.06,'lob_warm')
        pool(b,0,-.693,ceil-.47,L,.91,L*58)
        if not trade:
            bench(b.sub(k*.22,-.803),trade)
            palm(b.sub(k*1.827,-.822),trade)
            b.box(-k*1.558,-.25,1.816,.792,.064,1.862,'lob_blue')
            for j in range(6):
                b.box(-k*1.558,-.29,2.211-j*.208,.583-.021*j,.032,.022,'lob_white' if j%3==0 else 'lob_inox')
        else:
            palm(b.sub(k*.465,-.833),trade)
    length=6.936 if trade else 9.274
    y0=-length/2-1.04
    n.box(0,y0,ceil-.082,wide*2,length,.164,'lob_onyxEdge')
    for j in range(18):
        x=((j+.5)/18.-.5)*2*wide
        n.box(x,y0,ceil-.212,2*wide/18.-.068,length-.023,.216,deck)
        if j%5==1:n.box(x+.5*wide/9,y0,ceil-.258,.055,length-.091,.106,'lob_white')
    for x in (-wide*.711,wide*.711):
        pool(n,x,y0,ceil-.372,1.417,length-.55,318.,not trade)
    n.box(0,y0,.004,wide*2,length,.007,deck)
    for i in range(1,10):
        n.box(0,-1.04-length*i/10,.009,wide*2,.011,.007,'lob_grit')
    for x in (-.952,.952):
        n.box(x,y0,.012,.037,length,.009,trim)
    if not trade:
        for y in (-1.685,-4.135,-6.585,-9.035):
            for k in (-1,1):
                n.box(k*wide,y,1.949,.138,.24,3.877,'lob_nickel')
                n.box(k*(wide-.071),y,1.913,.035,.069,3.671,'lob_inox')
def terminal(n,font):
    # Roof of the existing E2 sub-podium passage is at 7.779 mPD. The
    # stair leaves a narrow passage to its north. No extra wall to the south.
    n.group('EX.Concourse.Tiles')
    for i in range(29):
        x=45.091+i*.555
        n.box(x,27.143,5.854,.551,.067,3.467,'lob_onyxEdge')
        for j in range(10):
            n.box(x,27.101,4.365+.294*j,.547,.037,.287,
                 ('lob_sand' if (i+j*7)%17==0 else 'lob_pearl') if j not in (0,1,7) else 'lob_blue')
        if not i%4:n.box(x-.267,27.075,5.83,.032,.07,3.18,'lob_inox')
        n.box(x,26.328,4.12,.551,1.511,.012,'lob_floor')
    n.box(52.83,27.046,4.242,16.006,.124,.193,'lob_onyxEdge')
    for j in [0,1]:
        n.pipe((45.04,26.94-.025*j,5.01+.164*j),(60.61,26.94-.025*j,5.01+.164*j),.035,'lob_inox',10)
    for i in range(16):
        n.box(45.245+i,26.997,5.053,.049,.172,.267,'lob_nickel')
    n.group('EX.Concourse.Pipes')
    for y,r,m in [(25.747,.051,'lob_coral'),(26.015,.063,'lob_inox'),(26.839,.052,'lob_onyxEdge')]:
        n.pipe((44.916,y,7.295),(61.646,y,7.295),r,m,10)
        for j in range(8):
            x=45.365+2.167*j
            n.pipe((x-.056,y,7.295),(x+.056,y,7.295),r+.018,'lob_nickel',12)
            n.pipe((x,y,7.354),(x,y,7.787),.015,'lob_inox')
    for i in range(6):
        x=46.3+i*2.748
        n.box(x,26.423,7.546,2.194,.245,.434,'lob_onyxEdge')
        n.box(x,26.423,7.313,2.107,.176,.041,'lob_white')
        pool(n,x,26.436,7.248,2.037,.571,83.4,True)
    # Longitudinal wayfinding and maintenance recesses. Keep the door path and
    # 39-riser flight clear of the fittings.
    n.group('EX.Concourse.LiftSign')
    lift_label(n.sub(56.392,26.286,0.,-pi/2),font,'升降機','LIFT   /   E2',0,0,6.634,1.416,.512)
    for v in (-.462,.462):
        n.pipe((56.392,26.286+v,6.871),(56.392,26.286+v,7.79),.013,'lob_inox')
    lift_label(n,font,'交易廣場','EXCHANGE  SQUARE',49.972,27.017,5.826,2.42,.78)
    n.box(53.303,27.03,5.672,1.434,.078,1.001,'lob_nickel')
    n.box(53.303,26.984,5.672,1.38,.018,.963,'lob_blue')
    for k in range(8):
        n.box(53.416,26.965,6.024-.1*k,.763+.08*(k%4),.018,.017,'lob_pearl')
        n.box(52.797,26.966,6.024-.1*k,.101,.015,.043,'lob_go' if k==3 else 'lob_gilt')
    for x,y,z,p in [(60.09,24.818,7.286,151.),(55.724,24.298,9.674,197.),(49.65,24.094,13.754,239.)]:
        n.box(x,y,z+.076,1.316,.316,.138,'lob_black')
        n.box(x,y,z+.002,1.234,.258,.046,'lob_warm')
        pool(n,x,y,z-.048,1.213,.611,p)
    n.cam('Exchange.Stair',(59.703,24.176,5.784),(48.081,24.117,11.856),24.5)
def connector(s,f):
    # E2 / 112 m. Wood-lined public hall and picture-window seams on
    # the sides of the upper bridge. Unit centreline x=-1.750.
    for h,x,y in [(112,-1.75,-5.18),(98.,-5.16,-7.469),(63.30,-11.611,-7.476)]:
        low=h<67
        n=Frame(s,-102.,-113.,h,BEARING).sub(x,y)
        n.group('E2.'+str(h)+'.Gallery')
        length={112:9.41,98.:4.08,63.30:5.036}[h]
        top=3.333 if low else 3.863
        w=1.946
        # Terrazzo panels cover the exterior steel landing up to the brass door
        # sill. Their 16 mm build-up stops below the 22 mm tactile strips.
        run=length+(5.894 if h==112 else 0.)
        tiles=max(4,round(run/.904))
        dy=run/tiles
        for j in range(tiles):
            yy=-length/2+(j+.5)*dy
            half=1.937 if yy<=length/2 else 2.483
            for i in range(5):
                x=(i-2)*half*.4
                finish=('sky_warm','sky_straw','sky_sand','sky_ash')[(j*7+i*3+(j*i%5))%4]
                n.box(x,yy,.009,half*.4-.006,dy-.007,.014,finish)
            for k in (-1,1):
                n.box(k*(half-.211),yy,.017,.021,dy-.003,.003,'lob_bronze')
        n.box(0,0,top+.116,w*2+.042,length,.232,'lob_onyx')
        for i in range(21):
            u=(i-10)*.181
            n.box(u,0,top-.007,.119,length-.043,.148,'lob_wood' if i%3 else 'lob_oak')
        for i in (-1,1):
            n.box(i*1.322,0,top-.094,.068,length,.063,'lob_warm')
            n.box(i*w,0,.097,.106,length,.192,'lob_bronze')
            n.box(i*w,0,.208,.05,length,.032,'lob_warm')
            for j in range(5):
                z=.416+j*.594
                n.box(i*(w+.06),0,z,.045,length-.063,.588,'lob_glass')
            for j in range(5):
                yy=(.25*j-.5)*length
                n.box(i*w,yy,top/2,.122,.091,top,'lob_bronze')
                n.box(i*(w-.068),yy,top/2,.023,.072,top-.147,'lob_inox')
        for k in (-1,1):pool(n,0,.287*length*k,top-.163,1.831,length*.4,143.)
        if h==112:
            # The approach from the deck turns around the exposed column.
            a=n.sub(0,5.228,0,pi)
            lift_label(a,f,'交易廣場二座','TWO  EXCHANGE  SQUARE',0,-.221,2.79,2.649,.579)
            pool(n,0,5.22,3.465,2.536,1.511,152.)
            n.cam('Exchange.UpperGate',(-1.81,8.174,1.635),(.0,4.71,1.59),22.)
            n.cam('Exchange.Gallery',(.08,6.652,1.546),(.072,-3.826,1.595),25.)
        a=Frame(s,-102.,-113.,h,BEARING)
        for u in (-7.17,-11.841,-16.134):
            if h==63.30 and u>-10.88:continue
            a.box(u,-10.78,top-.067,3.846,.277,.163,'lob_bronze')
            a.box(u,-10.78,top-.152,3.788,.155,.051,'lob_white')
            pool(a,u,-10.78,top-.206,3.771,1.528,238.)
        if low:pool(a,-11.225,-2.937,3.31,3.415,1.542,193.)
def build(s):
    f=_Type()
    try:
        a=Frame(s,*xr._pt(0,0),0,xr.ROT)
        terminal(a,f)
        for site,trade in [('E2',True),('F2',False)]:
            if trade:
                n=Frame(s,*xr._pt(53.8,14.29),63.3,xr.ROT)
            else:
                n=Frame(s,*meshkit.mxy(61.7,84.75)[:2],63.3,meshkit.angle)
            n.group(site+'.Direct.Hall')
            side_site(n,trade)
            if trade:lift_label(n,f,'轉乘空中連廊','SKY  LINK',0,-.356,3.008,2.359,.473)
            else:lift_label(n,f,'國際金融中心二期','TWO  IFC',0,-1.431,2.883,2.357,.41)
        connector(s,f)
    finally:f.close()
