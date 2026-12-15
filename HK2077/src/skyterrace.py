"""04 / Exchange Square–IFC. Finishes on the existing 112 m public deck.

Use the same local frame, bearings, edge beams and service opening as island.
Nothing in this file replaces an existing structural slab, handrail or camera.
"""
from math import atan2, ceil, cos, hypot, pi, sin
from island import Site, cut
from lobbies import letters


def _palette(s):
    for key, colour, metal, rough in (
        ('basalt','#26363c',.23,.52), ('seal','#162029',.09,.69),
        ('nickel','#a0b1b7',.83,.26), ('gun','#495861',.72,.32),
        ('silver','#d2d4cb',.68,.26), ('drain','#66787c',.72,.37),
        ('teal','#185864',.44,.175), ('sea','#174651',.38,.21),
        ('ivory','#e4dbbe',.12,.48), ('red','#b44633',.39,.31),
        ('mint','#499588',.41,.36), ('strip','#dba54e',.47,.37),
        ('pale','#aaa99f',.09,.4), ('greige','#999890',.11,.45),
        ('mist','#949ca0',.07,.42), ('smoke','#7c878b',.1,.41),
        ('straw','#c7b59a',.05,.42), ('warm','#beaa8d',.11,.46),
        ('sand','#b29f86',.085,.48), ('ash','#b4a490',.04,.51),
        ('cedar','#a6714b',.04,.42), ('honey','#cd945f',.02,.37),
        ('walnut','#633b2d',.06,.4), ('leather','#684438',.05,.55),
        ('soil','#342d25',.01,.87), ('moss','#597836',.02,.68),
        ('fern','#326749',.03,.65), ('leaf','#789f45',.035,.61),
        ('shade','#254b3b',.04,.69), ('jade','#136056',.22,.28),
        ('porcelain','#ece7ce',.035,.21), ('coffee','#542e1f',.03,.19),
        ('toast','#d78c43',.01,.51), ('butter','#efd58a',.02,.48),
        ('berry','#c5403b',.03,.41), ('ocean','#577985',.12,.43),
        ('label','#f0c88b',.02,.49),
    ):
        s.mat('sky_'+key,colour,metal=metal,rough=rough)
    s.mat('sky_laminate','#73b0b4',metal=.24,rough=.142,alpha=.31)
    s.mat('sky_case','#a9c7c6',metal=.083,rough=.101,alpha=.172)
    for key,colour,e in (('arrow','#bcf1eb',1.47),('tungsten','#ffcf8b',2.33),
                         ('milk','#fff1d6',1.73),('display','#78a5ae',.64)):
        s.mat('sky_'+key,colour,rough=.41,emit=e)


def _top(n,x,y,l,d,z,m):
    n.pane([(x-l*.5,y-d*.5,z),(x+l*.5,y-d*.5,z),
            (x+l*.5,y+d*.5,z),(x-l*.5,y+d*.5,z)],m)


def _drain(n,w,count):
    """Narrow transverse grille blades over a dark recessed channel."""
    n.box(0,0,.008,w-.019,.211,.014,'sky_seal')
    for j in (-1,1):
        n.box(0,.101*j,.016,w-.021,.021,.029,'sky_nickel')
        n.box(.5*(w-.037)*j,0,.019,.023,.183,.02,'sky_gun')
    for j in range(count):
        x=((j+.5)/count-.5)*(w-.068)
        l=(w-.071)*.426/count
        _top(n,x,0,l,.185,.028,'sky_drain')
        # Exposed leading edges in the grooves closest to the approach.
        if count>31:
            n.pane([(x+l*.5,-.091,.016),(x+l*.5,.091,.016),
                    (x+l*.5,.091,.028),(x+l*.5,-.091,.028)],'sky_gun')


def _deck(a,d):
    a.group('04.Exchange.DECK32.Expansions')
    # Re-use the original transom rhythm. The joints in island.ledge peak
    # at 12.5 mm. Individual pavers rise another 14.5 mm above the joint.
    left=4.32
    length=d+2.-left
    count=ceil(length/4.21)
    w=length/count
    for j in range(count):
        u=left+(j+.5)*w
        n=a.sub(u,6.46)
        n.box(0,0,.005,w-.048,4.946,.012,'sky_basalt')
        n.box(0,0,.017,w-.041,.275,.017,'sky_smoke')
        for sign in (-1,1):
            n.box(0,.149*sign,.021,w-.043,.029,.015,'sky_nickel')
            n.box(0,1.398*sign,.019,w-.036,.046,.021,'sky_nickel')
            n.box(0,1.48*sign,.017,w-.036,.112,.019,
                  'sky_mint' if sign>0 else 'sky_red')
            n.box(0,2.131*sign,.018,w-.036,.036,.023,'sky_silver')
            for b in (-1,1):
                n.box((w*.5-.049)*b,1.209*sign,.019,.026,2.086,.022,'sky_gun')
            for i in range(3):
                x=(i-1)*(w-.118)/3
                width=(w-.118)/3-.018
                stone=('sky_pale','sky_greige','sky_mist','sky_pale','sky_smoke')[
                    (7*j+3*i+sign)%5]
                n.box(x,.768*sign,.018,width,1.192,.018,stone)
            # Opaque steel soffit remains. The glass pavers are laminated
            # over dark enamel trays; the cap clamps sit above the laminate.
            for k in (-1,1):
                x=k*(w-.125)*.25
                span=(w-.125)*.5-.047
                y=1.822*sign
                n.box(x,y,.016,span,.541,.014,'sky_teal' if (j+k)%3 else 'sky_sea')
                n.box(x,y,.026,span-.016,.527,.008,'sky_laminate')
                for b in (-1,1):
                    n.box(x+b*(span*.5-.052),y,.031,.069,.118,.009,'sky_nickel')
                    if 44<u<78:
                        _top(n,x+b*(span*.5-.052),y,.023,.046,.036,'sky_gun')
                if 36<u<80:
                    for i in range(6):
                        xx=x+(i-2.5)*.248
                        for edge in (-1,1):
                            _top(n,xx,y+edge*.168,.093,.019,.0315,'sky_mist')
            n.box(0,1.823*sign,.019,.048,.567,.025,'sky_nickel')
            _drain(n.sub(0,2.279*sign),w,37 if 40<u<81 else 23)
            n.box(0,2.419*sign,.022,w-.052,.068,.041,'sky_gun')
            # Embedded markers alternate with the stainless clamp bars.
            if j%2:
                n.box(0,2.423*sign,.045,w*.381,.041,.014,'sky_arrow')
        if j%2==0 and 8<u<d-5 and abs(u-58.46)>2.86:
            for sign in (-1,1):
                n2=n.sub(0,sign*.707,0,pi/2 if sign>0 else -pi/2)
                _footmark(n2)
    # The two tower thresholds already include 3 ribs. Match their end
    # points and cover the gap only, without an extra layer over the lobbies.
    end=d-6.2
    for j in (-1,0,1):
        a.box((end+6.674)*.5,6.46+j*.076,.031,end-6.674,.036,.018,'sky_strip')
    a.box(-.216,6.46,.0118,9.041,.264,.024,'sky_smoke')
    for sign in (-1,1):
        for j in range(5):
            u=-3.784+1.795*j
            v=6.46+sign*1.22
            if sign>0 and j==0:
                a.slab([(-4.672,6.485),(-2.896,6.485),(-2.896,8.741),
                        (-4.672,6.957)],-.001,.026,'sky_pale')
                continue
            if sign>0 and j==1:
                a.slab([(-2.877,6.485),(-1.101,6.485),(-1.101,8.875),
                        (-2.725,8.875),(-2.877,8.723)],-.001,.026,'sky_mist')
                continue
            a.box(u,v,.013,1.776,2.39,.026,'sky_mist' if j%2 else 'sky_pale')
    for j in (-1,0,1):
        a.box(58.46+j*.076,8.854,.034,.035,4.536,.018,'sky_strip')


def _footmark(n):
    # Direction tick and two soles in the surface, pointing toward local +Y.
    for k in (-1,1):
        n.pane([(0,.427,.029),(-k*.151,.256,.029),(-k*.09,.256,.029),
                (0,.354,.029)][::k],'sky_ivory')
        a=n.sub(k*.068,k*.103,0,-k*.14)
        _top(a,0,-.178,.071,.052,.029,'sky_ivory')
        _top(a,0,-.067,.083,.135,.029,'sky_ivory')


def _wayfinding(a,x,v,reverse):
    """Double-sided wayfinding blade, E2 to the west, IFC2 to the east."""
    p=a.sub(x,v,0,pi/2 if v<6.46 else -pi/2)
    p.box(0,0,.135,.651,.473,.221,'sky_gun')
    p.box(0,0,1.121,.284,.214,2.105,'sky_nickel')
    p.box(0,0,2.516,.921,.183,1.391,'sky_seal')
    p.box(0,0,3.222,.968,.245,.061,'sky_nickel')
    for k in (-1,1):
        p.box(.439*k,0,2.509,.044,.216,1.384,'sky_gun')
    for j in (0,1):
        b=p.sub(0,0,0,pi*j)
        towards_ifc=(v<6.46)==bool(j)
        b.box(0,-.103,2.165,.804,.029,.452,'sky_teal' if towards_ifc else 'sky_red')
        letters(b,0,-.126,2.17,'IFC2' if towards_ifc else 'E2',
                .211 if towards_ifc else .263,'sky_milk')
        # Walk and lift pictograms sit above the destination, with the
        # onward transfer level below each two-headed lift symbol.
        b.box(0,-.102,2.999,.723,.029,.051,'sky_arrow')
        b.box(-.206,-.113,2.714,.049,.022,.369,'sky_arrow')
        for k in (-1,1):
            b.beam((-.206,-.112,2.881),(-.206+k*.132,-.112,2.74),.036,.042,'sky_arrow')
        b.box(.161,-.104,2.809,.322,.026,.161,'sky_gun')
        for k in (-1,1):
            b.box(.161+k*.071,-.127,2.808,.124,.032,.121,'sky_ivory')
        letters(b,.157,-.126,2.582,'140' if towards_ifc else '98',.149,'sky_ivory')
        if reverse:
            b.box(0,-.118,1.868,.717,.042,.049,'sky_tungsten')


def _planter(a,x,y,w,yaw,seed):
    """Folded zinc planter, wood cap and individual bent broadleaf rosettes."""
    q=a.sub(x,y,0,yaw)
    q.box(0,0,.118,w-.181,.48,.186,'sky_gun')
    q.box(0,0,.378,w,.601,.464,'sky_ocean' if seed%3 else 'sky_jade')
    q.box(0,0,.615,w-.053,.536,.044,'sky_soil')
    for j in (-1,1):
        q.box(0,j*.302,.641,w+.026,.064,.064,'sky_cedar')
        q.box(0,j*.306,.205,w-.17,.031,.044,'sky_nickel')
        q.box(0,j*.308,.168,w-.31,.021,.022,'sky_tungsten')
        q.box(j*(w-.021)*.5,0,.641,.049,.603,.067,'sky_cedar')
    n=max(3,int(w/.268))
    for i in range(n):
        t=seed*2.058+i*2.4
        u=(w-.391)*(i/(n-1)-.5)
        v=.122*sin(t)
        h=.361+.151*cos(t)+.112*sin(3.91*t)
        for j in range(11):
            ang=t+j*2.39996
            span=.193+.091*sin(j*2.86+t)+.022*(j%3)
            z=h*(.882+.295*sin(ang*1.82))
            width=.031+.028*(.5+.5*cos(i*2.18+j*1.63+seed))
            b=q.sub(u,v,.631,ang)
            root=(.02,0,0)
            ridge=(span*.461,0,z*.703)
            tip=(span,0,z*(.791+.23*cos(t+j)))
            mat=('sky_fern','sky_moss','sky_leaf','sky_shade','sky_fern')[(j+i+seed)%5]
            for k in (-1,1):
                m=(span*.419,k*width,z*.594)
                b.pane([root,ridge,m][::k],mat)
                b.pane([ridge,tip,m][::k],mat)


def _rail_furniture(a):
    a.group('04.Exchange.DECK32.Fixtures')
    for i,(x,v) in enumerate(((16.62,4.507),(36.47,8.421),(54.284,4.49),
                              (61.961,8.418),(93.18,4.477),(124.99,8.427))):
        _wayfinding(a,x,v,i in (2,3))
    # The deck remains clear 1.5 m either side of the centre guide. Planting
    # is interrupted at expansion piers and at the 5.7 m cafe opening.
    for i,(x,y,w) in enumerate(((11.18,8.46,2.38),(20.45,4.44,2.093),
                               (33.1,8.466,2.473),(43.656,4.438,2.754),
                               (48.336,8.451,2.066),(53.572,8.433,2.331),
                               (60.292,4.447,2.776),(68.403,8.443,2.377),
                               (68.906,4.453,2.073),(83.27,4.43,2.481),
                               (95.841,8.436,2.451),(112.27,4.446,2.623),
                               (122.11,8.47,2.544),(131.648,4.456,2.031))):
        _planter(a,x,y,w,0,i+1)
    for j,u in enumerate((24.24,46.74,70.954,99.03,132.64)):
        # Small recessed handrail lamps and ballast housings.
        for k in (-1,1):
            q=a.sub(u,6.46+k*2.443)
            q.box(0,0,.206,.291,.122,.277,'sky_gun')
            q.box(0,-k*.071,.205,.192,.038,.114,'sky_milk')
            q.box(0,0,1.354,3.361,.067,.071,'sky_nickel')
            q.box(0,-k*.015,1.315,3.27,.032,.018,'sky_milk')


def _terrace_floor(a):
    a.group('04.Exchange.DECK32.TeaCourt')
    # Match the two 45 degree corners of the existing terrace. 14 mm open
    # joints separate the larger walkway flags from the warm seating court.
    x0,x1=45.876,68.164
    p=(x1-x0)/17
    for i in range(12):
        y=9.116+.914*i
        hi=y+.899
        for j in range(17):
            x=x0+p*j+.009
            r=x+p-.018
            m=('sky_pale','sky_mist','sky_pale','sky_greige')[(j+3*i)%4] if i<3 else (
                'sky_straw','sky_sand','sky_warm','sky_ash','sky_warm')[(j*11+i*3)%5]
            if i<10 or 1<j<15:
                a.box((x+r)*.5,(y+hi)*.5,.012,r-x,hi-y,.025,m)
                continue
            # Clip each corner flag with a half-plane. There are no pieces
            # hanging outside the podium and no full-width proxy floor.
            poly=[(x,y),(r,y),(r,hi),(x,hi)]
            for side in (-1,1):
                def dist(point):
                    return point[1]-18.616+side*(point[0]-(x1 if side>0 else x0))
                pp=[]
                for t,q in enumerate(poly):
                    b=poly[t-1]
                    db,dq=dist(b),dist(q)
                    if (db>0)!=(dq>0):
                        f=db/(db-dq)
                        pp.append((b[0]+f*(q[0]-b[0]),b[1]+f*(q[1]-b[1])))
                    if dq<=0:
                        pp.append(q)
                poly=pp
            if len(poly)>2:
                a.slab(poly,-.001,.0245,m)
    for i in range(6):
        _drain(a.sub(47.742+i*3.711,11.838),3.71,32)
    for x,y,w,ang,seed in ((46.369,16.102,3.148,pi*.5,17),
                            (53.451,19.608,4.115,0.,18),
                            (59.303,19.62,3.089,0.,19),
                            (64.368,19.638,3.341,0.,20),
                            (67.669,15.293,3.437,pi*.5,21),
                            (48.216,9.689,2.381,0.,22),
                            (63.426,9.677,1.766,0.,23)):
        _planter(a,x,y,w,ang,seed)


def _drink(n,mat='sky_porcelain',hot=True):
    """Small footed stoneware cup at a supplied tabletop datum."""
    n.rod((0,0,.001),(0,0,.014),.081,mat,12)
    n.rod((0,0,.014),(0,0,.03),.042,mat,10)
    n.rod((0,0,.027),(0,0,.102),.053,mat,12)
    n.rod((0,0,.101),(0,0,.104),.047,'sky_coffee' if hot else 'sky_warm',12)
    if hot:
        n.rod((-.006,0,.104),(-.006,0,.105),.025,'sky_butter',9)
    for z in (.039,.088):
        n.rod((.045,0,z),(.081,0,z),.007,mat,6)
    n.rod((.081,0,.036),(.081,0,.089),.007,mat,6)


def _tarts(n,kind):
    n.rod((0,0,.002),(0,0,.026),.076,'sky_toast',10)
    n.rod((0,0,.025),(0,0,.033),.064,'sky_butter' if not kind else 'sky_coffee',10)
    if kind:
        n.rod((.016,-.009,.033),(.016,-.009,.056),.018,'sky_berry',7)


def _cafe_tables(a):
    a.group('04.Exchange.DECK32.Tableware')
    for j,(x,y) in enumerate(((58.23,16.99),(61.72,17.78),(65.42,16.31),(63.54,12.43))):
        n=a.sub(x,y)
        n.rod((0,0,.713),(0,0,.751),.598,'sky_walnut',16)
        n.rod((0,0,.746),(0,0,.761),.611,'sky_nickel',16)
        for i in range(3):
            q=n.sub(0,0,0,2*pi*i/3+.324)
            q.box(0,1.033,.525,.459,.439,.046,'sky_ocean' if j%2 else 'sky_leather')
            q.box(0,1.214,.827,.438,.037,.21,'sky_warm')
            q.box(0,.863,.246,.396,.024,.03,'sky_gun')
            for t in (-1,1):
                q.box(t*.192,1.042,.308,.032,.423,.038,'sky_gun')
                q.beam((t*.192,.842,.154),(t*.192,1.235,.366),
                       .018,.021,'sky_nickel')
            if (j==3 and i in (0,2)) or (j==1 and i==0):
                q.box(.04,.353,.827,.391,.283,.006,'sky_ivory')
                _drink(q.sub(.087,.377,.83),'sky_porcelain' if i==0 else 'sky_jade')
                q.box(-.087,.325,.837,.076,.163,.013,'sky_warm',-.17)
                q.rod((-.069,.276,.847),(-.097,.392,.849),.006,'sky_nickel',6)
        if j in (1,3):
            n.rod((0,0,.824),(0,0,.844),.143,'sky_porcelain',14)
            _tarts(n.sub(-.043,-.027,.844),j==1)
        else:
            n.rod((0,0,.824),(0,0,.898),.066,'sky_jade',10)
            for k in range(3):
                q=n.sub(0,0,.891,k*2.094)
                q.beam((0,0,0),(.036,0,.127),.006,.006,'sky_fern')
                q.pane([(.022,0,.06),(.071,-.031,.109),(.104,0,.141),
                        (.071,.031,.109)],'sky_leaf')
        # Freestanding menu tents at two tables, set back from the edge.
        if j in (0,3):
            q=n.sub(-.264,.082,.824,.43*j)
            q.box(0,0,.01,.157,.111,.02,'sky_walnut')
            q.box(0,0,.108,.139,.028,.184,'sky_ivory')
            for k in (-1,1):
                q.box(0,k*.016,.169,.116,.008,.022,'sky_jade')
                for i in range(3):
                    q.box(-.011,k*.016,.079+.023*i,.085,.009,.009,'sky_ocean')
    for j in range(6):
        n=a.sub(48.933+j*1.174,12.419)
        n.rod((0,0,.017),(0,0,.082),.179,'sky_gun',10)
        n.rod((0,0,.796),(0,0,.847),.24,'sky_leather',12)
        n.box(0,.03,.264,.371,.041,.038,'sky_nickel')
        for t in (-1,1):
            n.box(.169*t,.128,.268,.032,.235,.026,'sky_nickel')
        n.box(0,.23,.268,.372,.032,.026,'sky_nickel')


def _checkout(n):
    """Back of the staff screen faces the public, next to a card reader."""
    n.box(0,0,.049,.649,.442,.098,'sky_gun')
    n.box(0,.049,.203,.092,.108,.237,'sky_nickel')
    n.box(0,.075,.398,.529,.073,.317,'sky_seal')
    n.box(0,.115,.401,.479,.014,.261,'sky_display')
    for j in range(3):
        n.box(-.054,.129,.327+.059*j,.279-.043*j,.011,.019,'sky_ivory')
    n.box(.135,.128,.385,.098,.021,.148,'sky_jade')
    n.box(0,.025,.391,.223,.027,.047,'sky_milk')
    n.box(.374,-.152,.081,.219,.254,.164,'sky_jade')
    n.box(.374,-.293,.142,.177,.059,.184,'sky_gun')
    n.box(.374,-.326,.154,.142,.013,.111,'sky_display')
    for i in range(3):
        n.box(.316+i*.06,-.329,.086,.047,.012,.014,'sky_arrow')
    n.box(-.476,.071,.098,.212,.301,.196,'sky_gun')
    n.box(-.476,.108,.207,.151,.031,.046,'sky_seal')
    n.box(-.476,.108,.249,.118,.008,.088,'sky_porcelain')


def _espresso(n):
    # Stainless tray, brewing head, insulated grips and steam wand.
    n.box(0,0,.064,.958,.635,.128,'sky_gun')
    n.box(0,.202,.262,.921,.193,.374,'sky_jade')
    n.box(0,0,.486,.98,.652,.217,'sky_jade')
    n.box(0,0,.607,.993,.654,.042,'sky_nickel')
    n.box(0,-.331,.478,.877,.036,.109,'sky_seal')
    for j in range(9):
        n.box(-.357+j*.089,-.099,.132,.047,.324,.017,'sky_nickel')
    for k in (-1,1):
        n.box(k*.457,0,.274,.061,.596,.442,'sky_nickel')
        n.rod((k*.176,-.147,.299),(k*.176,-.147,.391),.096,'sky_gun',12)
        n.rod((k*.176,-.147,.329),(k*.254,-.343,.329),.02,'sky_nickel')
        n.rod((k*.254,-.343,.329),(k*.287,-.442,.329),.024,'sky_seal')
        n.rod((k*.177,-.146,.269),(k*.177,-.146,.301),.02,'sky_nickel')
        for t in (-1,0,1):
            x=.183*k+t*.061
            n.rod((x,-.351,.481),(x,-.365,.481),.017,'sky_arrow',8)
        for t in range(3):
            x=k*.168+t*.012
            n.rod((x,.033,.622+t*.045),(x,.033,.693+t*.045),.064,'sky_porcelain',10)
    n.rod((-.366,-.184,.383),(-.415,-.249,.236),.014,'sky_nickel')
    n.rod((-.415,-.249,.236),(-.397,-.271,.164),.013,'sky_nickel')
    _drink(n.sub(.179,-.149,.139),'sky_porcelain')
    q=n.sub(.649,.065)
    q.box(0,0,.216,.231,.291,.432,'sky_gun')
    q.rod((0,0,.42),(0,0,.47),.095,'sky_nickel',12)
    q.rod((0,0,.459),(0,0,.678),.132,'sky_coffee',12)
    q.rod((0,0,.674),(0,0,.707),.143,'sky_seal',12)
    q.box(0,-.157,.24,.151,.031,.092,'sky_display')


def _pastries(n):
    n.box(0,0,.069,1.737,.771,.138,'sky_gun')
    for side in (-1,1):
        n.box(side*.826,0,.391,.034,.696,.565,'sky_case')
        for k in (-1,1):
            n.box(side*.843,k*.327,.397,.042,.043,.598,'sky_nickel')
    n.box(0,-.341,.404,1.673,.027,.566,'sky_case')
    n.box(0,0,.706,1.762,.762,.061,'sky_jade')
    for j in range(2):
        h=.183+j*.264
        n.box(0,0,h,1.644,.646,.034,'sky_ivory')
        n.box(0,-.304,h+.228,1.616,.042,.026,'sky_tungsten')
        for i in range(3):
            x=(i-1)*.533
            n.box(x,0,h+.026,.478,.485,.027,'sky_cedar')
            if i==1:
                for k in (-1,1):
                    _tarts(n.sub(x+.114*k,-.079,h+.038),j)
                    _tarts(n.sub(x+.092*k,.116,h+.038),j)
            else:
                for k in (-1,1):
                    q=n.sub(x+.105*k,-.029,h+.038,.22*k)
                    q.slab(cut(.172,.262,.036),0,.099,'sky_toast' if j else 'sky_coffee')
                    q.slab(cut(.178,.261,.035),.079,.103,'sky_butter')
            n.box(x,-.257,h+.081,.161,.031,.086,'sky_jade')
            letters(n,x,-.279,h+.078,str((18,22,24)[(i+j)%3]),.053,'sky_milk')


def _sign(q):
    """Projecting two-sided enamel cup sign, lit under the existing eave."""
    q.box(0,0,0,.704,.133,.754,'sky_jade')
    q.box(0,0,.412,.764,.181,.071,'sky_nickel')
    q.box(0,0,-.412,.764,.181,.071,'sky_nickel')
    for k in (-1,1):
        q.box(k*.348,0,0,.056,.169,.774,'sky_nickel')
        q.box(k*.206,0,.608,.039,.071,.382,'sky_gun')
        n=q.sub(0,0,0,pi if k<0 else 0)
        n.box(-.033,-.086,-.098,.271,.047,.214,'sky_milk')
        n.box(0,-.087,-.246,.461,.051,.044,'sky_milk')
        for h in (-.136,-.028):
            n.box(.164,-.086,h,.132,.049,.036,'sky_milk')
        n.box(.221,-.087,-.082,.037,.047,.142,'sky_milk')
        for off in (-.111,.033):
            n.beam((off,-.088,.061),(off+.047,-.088,.173),.033,.035,'sky_tungsten')
            n.beam((off+.047,-.088,.173),(off+.014,-.088,.276),.033,.035,'sky_tungsten')


def _tea(a):
    a.group('04.Exchange.DECK32.TeaService')
    c=a.sub(51.86,15.8)
    # Existing worktop 1.081 + .133/2. Each 2.03 m bay is bounded by
    # upright window stiles; leave the opening in front of the tea trays.
    _pastries(c.sub(-3.009,-1.816,1.1475))
    _espresso(c.sub(-1.158,-1.76,1.1475))
    _checkout(c.sub(2.927,-1.663,1.1475))
    t=c.sub(.973,-1.785,1.1475)
    t.box(0,.062,.044,1.469,.637,.087,'sky_walnut')
    for i in range(6):
        t.box((i-2.5)*.211,.068,.094,.154,.534,.028,'sky_cedar')
    for i in range(3):
        _drink(t.sub((i-1)*.331,-.08,.108),'sky_jade' if i==1 else 'sky_porcelain',False)
    for j in (-1,1):
        h=t.sub(j*.484,.189,.108)
        h.rod((0,0,0),(0,0,.267),.101,'sky_nickel',12)
        h.rod((0,0,.267),(0,0,.304),.109,'sky_jade',12)
        h.rod((0,0,.302),(0,0,.348),.047,'sky_gun',8)
    for k in (-1,1):
        # Three shelf levels exist at +.701, +1.325 and +1.949.
        c.box(1.926*k,1.146,2.577,3.479,.562,.095,'sky_walnut')
        for i in range(3):
            y=.994
            z=.749+i*.624
            c.box(1.926*k,y-.095,z+.516,3.376,.041,.039,'sky_tungsten')
            for j in range(5):
                q=c.sub(k*(.548+j*.686),y,z)
                if (i+j)%3:
                    tint=('sky_ivory','sky_jade','sky_red','sky_teal')[(j+i)%4]
                    q.box(0,.056,.182,.449,.245,.361,tint)
                    q.box(0,-.073,.207,.354,.021,.092,'sky_walnut' if j%2 else 'sky_label')
                    q.box(0,-.077,.334,.408,.027,.033,'sky_nickel')
                else:
                    q.rod((0,.041,0),(0,.041,.23),.143,'sky_porcelain',10)
                    q.rod((0,.041,.227),(0,.041,.273),.151,'sky_cedar',10)
        c.box(1.961*k,-2.225,2.734,3.528,.073,.807,'sky_jade')
        c.box(1.961*k,-2.303,2.371,3.489,.092,.041,'sky_tungsten')
        c.box(1.961*k,-2.295,3.121,3.489,.049,.034,'sky_nickel')
        for j in (-1,1):
            q=c.sub(1.961*k+j*.857,-2.279,2.768)
            q.box(0,-.015,.196,1.429,.052,.063,'sky_cedar')
            for i in range(2):
                q.box(-.195,-.011,.004-i*.173,.884-i*.171,.029,.034,'sky_ivory')
                letters(q,.497,-.049,.007-i*.173,str(24+4*(i+(k>0)+2*(j>0))),.121,'sky_milk')
        # The underside of the eave remains above all original paths.
        c.box(1.961*k,-2.542,3.222,3.637,.141,.167,'sky_nickel')
        c.box(1.961*k,-2.542,3.126,3.493,.12,.051,'sky_milk')
    for i in range(17):
        c.box((i-8)*.438,-2.251,.56,.398,.024,.915,'sky_jade' if i%4 else 'sky_teal')
    c.box(0,-2.258,.964,7.517,.045,.063,'sky_nickel')
    c.box(0,-2.282,.886,7.428,.058,.041,'sky_tungsten')
    c.box(0,-2.26,.152,7.535,.044,.074,'sky_gun')
    # Slim mullions on the shop return and a projecting sign visible
    # from both the terrace and the bridge approach.
    for y in (-1.493,-.715,.839,1.611):
        c.box(4.312,y,1.683,.067,.036,3.282,'sky_nickel')
    c.box(4.316,.038,.967,.079,4.343,.066,'sky_jade')
    c.box(4.319,.038,.195,.082,4.343,.136,'sky_gun')
    _sign(c.sub(4.141,-2.475,2.541,pi*.5))
    if not hasattr(a.s,'station_lights'):
        a.s.station_lights=[]
    for k in (-1,1):
        a.s.station_lights.append(('04.Tea.'+str(k),c.p(1.92*k,-1.024,3.063),
                                   (3.577,2.164),151.,(1.,.818,.622)))


def build(s,g):
    _palette(s)
    a=Site(s,-102.,-113.,112.,atan2(111.,89.))
    _deck(a,hypot(89.,111.))
    _rail_furniture(a)
    _terrace_floor(a)
    _cafe_tables(a)
    _tea(a)
    a.cam('04.Exchange.Canopy',(56.337,16.024,1.569),(60.28,6.535,.959),24)
