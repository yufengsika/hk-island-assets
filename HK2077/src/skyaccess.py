"""WK.01 | South Keel express bank, street to the Line 09 south promenade.

The common datum is metres PD. Three through-car shafts stand OUTSIDE the
original structural plates. A bridge clears the top of the original rail
instead of running an elevator through the deck's solid service core.

Static dispatch poses: car A at street, C at sky lobby; B is an unobstructed
test well with its landing doors shut. Cars, counterweights and ropes each
have separate edit groups. No animation or runtime teleport is assumed.
"""
from math import sin


PREFIX = 'WK.01.SouthExpress.'
XS = (500.1, 504.8, 509.5)
Y = 2135.
G = 5.14
T = 330.30
Z = 328.50
W = 4.70
XL, XR = XS[0]-W/2, XS[-1]+W/2
YF, YB = Y-3., Y+3.
START = 2154.10
RUN = .34
RISE = (T-Z)/12


def _palette(s):
    for key, col, metal, rough in [
        ('steel','3c4c56',.63,.34),('tube','77888c',.61,.38),
        ('bright','bac3c1',.70,.27),('coat','e4e1d3',.27,.44),
        ('teal','215a63',.23,.38),('smoke','263945',.37,.4),
        ('brass','9a7654',.64,.31),('copper','ac5e48',.45,.33),
        ('granite','979b98',.12,.68),('paver','b4afa1',.07,.63),
        ('amber','e7aa44',.08,.44),('groove','4b5153',.29,.57),
        ('porcelain','dbd4c7',.07,.52),('gasket','20292c',.06,.64),
        ('car','943b3d',.35,.26),('seat','997253',.13,.54),
        ('plant','3f6447',.04,.78),('resin','436574',.52,.21),
    ]:
        s.mat('sx_'+key,'#'+col,metal,rough)
    s.mat('sx_glass','#82bbc4',.25,.21,alpha=.23)
    s.mat('sx_skin','#477781',.42,.24,alpha=.35)
    s.mat('sx_led','#ffe2b0',.06,.33,emit=1.07)
    s.mat('sx_mint','#94eee0',.05,.29,emit=1.06)
    s.mat('sx_signal','#ed7556',.06,.31,emit=.68)


def _panel(s, x, y, z0, z1, w, d, m):
    s.box((x,y,(z0+z1)/2),(w,d,z1-z0),m)


def _bar(s,x,y,z,w,d,h,m):
    s.box((x,y,z),(w,d,h),m)


def _rail(s,a,b,glass=True):
    x,y,z = a
    u,v,w = b
    s.beam((x,y,z+1.12),(u,v,w+1.12),.082,.085,'sx_bright')
    s.beam((x,y,z+.079),(u,v,w+.079),.15,.15,'sx_steel')
    if glass:
        s.face([(x,y,z+.13),(u,v,w+.13),(u,v,w+1.09),(x,y,z+1.09)],'sx_glass')
    else:
        s.beam((x,y,z+.62),(u,v,w+.62),.055,.054,'sx_tube')
    n = max(1,round(((u-x)**2+(v-y)**2)**.5/2.73))
    for j in range(n+1):
        xx,yy,zz = x+(u-x)*j/n,y+(v-y)*j/n,z+(w-z)*j/n
        _panel(s,xx,yy,zz,zz+1.12,.074,.075,'sx_tube')


def _nine(s,x,y,z,r,side):
    # Two paired seven-segment numerals read from outside each entrance.
    for k in (-1,1):
        u = x-k*side*.55*r
        for j in (-1,0,1):
            if not j and k<0:
                continue
            _bar(s,u,y,z+j*.70*r,.689*r,.067*r,.099*r,'sx_led')
        for j in (-1,1):
            for l in (-1,1):
                if k==1 and l==-1 and j==-1:
                    continue
                _bar(s,u-side*.35*r*l,y,z+j*.35*r,.104*r,.067*r,.568*r,'sx_led')


def _structure(s):
    # Four independent box stanchions front and rear. Tie shoes terminate on
    # the SouthKeel facade at y=2148 and the plate fascia at y=2149.5.
    s.group(PREFIX+'Foundation')
    for i in range(4):
        x = XL+i*W
        for y in (YF,YB):
            _panel(s,x,y,4.05,5.23,1.24,1.11,'sx_granite')
            _panel(s,x,y,5.22,5.58,.79,.84,'sx_steel')
            _panel(s,x,y,5.58,5.69,.87,.93,'sx_bright')
            for j in (-1,1):
                for k in (-1,1):
                    s.rod((x+.32*j,y+.34*k,5.67),(x+.32*j,y+.34*k,5.79),.047,'sx_tube',6)
    for u in XS:
        # Pit buffers never intrude above the car sill.
        for k in (-1,1):
            s.rod((u+1.04*k,Y,3.11),(u+1.04*k,Y,4.61),.18,'sx_steel',8)
            s.rod((u+1.04*k,Y,4.59),(u+1.04*k,Y,4.76),.242,'sx_gasket',8)
    s.group(PREFIX+'Shaft.Chords')
    for i in range(4):
        x = XL+i*W
        for j in (-1,1):
            y = Y+j*3
            _panel(s,x,y,G,338.84,.55,.63,'sx_steel')
            _panel(s,x,y+j*.351,5.78,338.65,.357,.121,'sx_tube')
            _panel(s,x,y+j*.423,8.86,336.98,.081,.04,'sx_bright')
    # The primary stiffening rings span *between* cars. None crosses the bore.
    for j in range(27):
        z = 10.18+j*12.18
        for y in (YF,YB):
            _bar(s,XS[1],y,z,14.54,.54,.54,'sx_steel')
        for i in range(4):
            x = XL+i*W
            _bar(s,x,Y,z,.36,5.94,.48,'sx_tube')
    for j in range(13):
        z = 10.18+j*24.36
        for i in range(4):
            x = XL+i*W
            for k in (-1,1):
                s.beam((x,Y+k*2.81,z),(x,Y-k*2.81,z+24.36),.284,.31,'sx_tube')
        for y in (YF-.27,YB+.27):
            for k in (-1,1):
                s.beam((XS[1],y,z),(XS[1]+k*6.98,y,z+12.18),.215,.28,'sx_tube')
                s.beam((XS[1]+k*6.98,y,z+12.18),(XS[1],y,z+24.36),.215,.28,'sx_tube')
            _bar(s,XS[1],y,z,14.94,.311,.61,'sx_bright')
    s.group(PREFIX+'Shaft.LaminatedSkin')
    # Shorter end panes complete the module between terminal frames. All
    # returns are beyond the car and its longitudinal guide rails.
    for a,b in ((G+4.68,10.18),(10.18+78*4.06,T-.1)):
        for k in (-1,1):
            for u in XS:
                _panel(s,u,Y+3.*k,a,b,4.29,.097,'sx_skin')
            _panel(s,XS[1]+7.06*k,Y,a,b,.116,5.63,'sx_skin')
    for j in range(78):
        z = 10.18+j*4.06
        for k in (-1,1):
            y = Y+k*3.
            x = XS[1]+k*7.06
            for i,u in enumerate(XS):
                # Face normals point away from the shafts, solid transoms stay outside.
                p = [(u-2.13,y,z+.047),(u+2.13,y,z+.047),
                     (u+2.13,y,z+4.012),(u-2.13,y,z+4.012)]
                s.face(p if k<0 else p[::-1],'sx_glass' if i!=1 else 'sx_skin')
                _bar(s,u,y,z,4.41,.123,.138,'sx_tube')
                _panel(s,u,y+k*.07,z,z+4.06,.083,.117,'sx_tube')
            p = [(x,Y-2.83,z+.042),(x,Y+2.83,z+.042),
                 (x,Y+2.83,z+4.017),(x,Y-2.83,z+4.017)]
            s.face(p if k>0 else p[::-1],'sx_skin')
            _bar(s,x,Y,z,.152,5.91,.139,'sx_tube')
            if j%3==0:
                _bar(s,x+k*.295,Y,z+.27,.14,5.62,.127,'sx_led')
    s.group(PREFIX+'Shaft.ReactionFrames')
    for i,z in enumerate((24.,51.,78.,105.,132.,159.,186.,213.,240.,267.,293.,305.,321.)):
        # SouthKeel upper envelope retreats north. Vary link length accordingly.
        end = 2149.83 if z < 113. or z>296. else (2152.2 if z<204 else 2155.53)
        thick = .57 if i<10 else .74
        _bar(s,XS[1],YB+.63,z,15.84,1.42,1.49,'sx_steel')
        _bar(s,XS[1]+1.,end,z,18.46,1.79,1.85,'sx_tube')
        for k in (-1,1):
            x = XS[1]+k*6.83
            u = x+1.13+k*1.1
            s.beam((x,YB,z),(u,end,z),thick+.13,1.03,'sx_steel')
            s.beam((x,YB,z-5.22),(u,end,z),thick,.64,'sx_tube')
            s.beam((x,YB+.18,z),(XS[1]+1.,end,z),.39,.45,'sx_tube')
            _bar(s,x,YB+.15,z-5.4,1.23,1.15,1.26,'sx_bright')
            _bar(s,x+.43*k,YB+.18,z-5.46,.63,1.25,.51,'sx_copper')
            s.rod((x-.69,YB+.33,z-5.41),(x+.69,YB+.33,z-5.41),.34,'sx_steel',n=8)
        if i%2 == 0:
            _bar(s,XS[1],YF-.42,z,14.96,.44,1.03,'sx_teal')
            _bar(s,XS[1],YF-.659,z-.36,12.46,.07,.088,'sx_mint')


def _gear(s):
    for k,x in enumerate(XS):
        tag = 'ABC'[k]
        s.group(PREFIX+'Rails.'+tag)
        for side in (-1,1):
            # Bilateral T rails run uninterrupted past both landings.
            for dy in (-.84,.84):
                _panel(s,x+1.99*side,Y+dy,4.35,335.92,.109,.166,'sx_steel')
                _panel(s,x+1.91*side,Y+dy,4.35,335.92,.087,.082,'sx_bright')
            for i in range(27):
                z = 10.18+i*12.18
                _bar(s,x+side*2.086,Y,z,.255,2.27,.265,'sx_tube')
            _panel(s,x+side*.92,Y+2.55,4.32,335.65,.072,.089,'sx_tube')
        # Independent chase behind the car. It stops short of each sill.
        s.group(PREFIX+'Machine.'+tag)
        for j in (-1,1):
            _bar(s,x+j*1.54,Y,335.54,.434,5.64,.452,'sx_tube')
            _bar(s,x+j*.68,Y,336.095,.291,2.87,.887,'sx_steel')
        for j in (-1,1):
            s.rod((x+j*.47,Y-.6,336.52),(x+j*.47,Y+.6,336.52),.51,'sx_tube',14)
            for m in range(4):
                v = Y-.48+m*.279
                s.rod((x+j*.47,v,336.52),(x+j*.47,v+.109,336.52),.558,'sx_gasket',14)
        _bar(s,x,Y+1.89,336.29,2.11,.95,1.09,'sx_teal')
        for i in range(6):
            _bar(s,x,Y+2.388,336.03+.103*i,1.67,.045,.055,'sx_tube')
        _bar(s,x,Y,338.19,4.77,6.56,.36,'sx_bright')
        _bar(s,x,Y,338.44,4.66,6.38,.181,'sx_smoke')
        _bar(s,x,Y,338.63,4.37,6.1,.243,'sx_tube')
        if k==1:
            continue
        s.group(PREFIX+'Ropes.'+tag)
        low = (G if k==0 else T)+3.84
        weight = T-2.77 if k==0 else G+2.13
        for j in (-1,1):
            for m in range(4):
                y = Y-.43+m*.279
                s.rod((x+j*1.029,y,low),(x+j*1.029,y,336.53),.024,'sx_gasket',5)
                s.beam((x+j*.47,y,337.06),(x+j*.75,Y+2.57,336.34),.053,.046,'sx_gasket')
            s.rod((x+j*.75,Y+2.57,weight+1.21),(x+j*.75,Y+2.57,336.38),.069,'sx_steel',6)
        s.group(PREFIX+'Counterweight.'+tag)
        _bar(s,x,Y+2.564,weight,1.81,.199,2.76,'sx_steel')
        for j in range(11):
            _bar(s,x,Y+2.56,weight-1.11+j*.225,1.55,.253,.182,'sx_groove')


def _doors(s,x,y,z,k,opened,car=False):
    """Sliding leaves retract into side pockets at the two occupied levels."""
    half = 1.007
    tint = 'sx_bright' if car else 'sx_tube'
    for j in (-1,1):
        xx = x+j*(1.398 if opened else .5)
        _panel(s,xx,y,z+.041,z+2.655, .752 if opened else .994,.074,tint)
        _panel(s,xx,y+k*.045,z+.49,z+2.396,.583,.043,'sx_resin')
        _panel(s,x+j*1.024,y+k*.084,z,z+2.75,.077,.119,'sx_bright')
        _bar(s,x+j*half,y+k*.071,z+1.39,.036,.073,2.657,'sx_gasket')
        _bar(s,xx,y+k*.078,z+1.21,.578,.042,.071,'sx_brass')
    _bar(s,x,y,z+2.776,2.138,.22,.19,'sx_tube')
    _bar(s,x,y+k*.126,z+2.81,1.88,.042,.055,'sx_mint' if opened else 'sx_led')


def _car(s,x,z,code,side):
    s.group(PREFIX+'Car.'+code)
    _bar(s,x,Y,z-.18,3.49,4.34,.32,'sx_steel')
    _bar(s,x,Y,z-.017,3.33,4.27,.034,'sx_paver')
    _bar(s,x,Y,z+3.29,3.49,4.36,.327,'sx_tube')
    _bar(s,x,Y,z+3.13,3.17,4.11,.051,'sx_porcelain')
    _bar(s,x,Y,z+3.583,2.82,2.61,.295,'sx_teal')
    for k in (-1,1):
        _bar(s,x+k*1.027,Y,z+3.77,.18,1.52,.169,'sx_steel')
        _bar(s,x+k*1.09,Y,z+3.078,.101,3.42,.067,'sx_led')
        _panel(s,x+k*1.684,Y,z+.21,z+3.09,.111,4.02,'sx_glass')
        for dz in (.19,2.98):
            _bar(s,x+k*1.683,Y,z+dz,.166,4.26,.37,'sx_car')
        s.rod((x+k*1.50,Y-1.744,z+1.03),(x+k*1.50,Y+1.744,z+1.03),
              .033,'sx_bright',8)
        for u in (-1,1):
            _bar(s,x+k*1.58,Y+u*1.64,z+1.03,.217,.077,.08,'sx_tube')
            _panel(s,x+k*1.636,Y+u*2.,z,z+3.24,.192,.17,'sx_tube')
            for dz in (.32,2.94):
                _bar(s,x+k*1.788,Y+u*.842,z+dz,.216,.27,.31,'sx_smoke')
        y = Y+k*2.06
        _bar(s,x,y,z+2.99,3.47,.17,.32,'sx_car')
        for j in (-1,1):
            _panel(s,x+j*1.351,y,z+.02,z+3.04,.615,.127,'sx_tube')
            _panel(s,x+j*1.31,y-k*.088,z+.85,z+1.91,.233,.059,'sx_smoke')
            for t in range(4):
                s.rod((x+j*1.31,y-k*.12,z+1.1+t*.148),
                      (x+j*1.31,y-k*.145,z+1.1+t*.148),.044,
                      'sx_mint' if t==3 else 'sx_bright',8)
        _doors(s,x,y,z,k,k==side,True)


def _terminal(s,z,side,tag,occupied):
    s.group(PREFIX+'Landing.'+tag)
    yo = Y+side*3.0
    for i,x in enumerate(XS):
        # 35 mm sill gap from car floor edge. Neither landing extends into
        # the moving-car envelope or into the adjoining express well.
        _bar(s,x,Y+side*2.602,z-.107,4.45,.796,.214,'sx_tube')
        if side < 0:
            _bar(s,x,YF-.045,z-.107,4.45,.09,.214,'sx_tube')
        for j in range(5):
            _bar(s,x,Y+side*(2.273+j*.065),z+.002,2.018,.032,.004,'sx_groove')
        for j in (-1,1):
            _panel(s,x+j*1.656,yo,z,z+3.732,1.176,.372,'sx_teal')
            _panel(s,x+j*1.133,yo+side*.207,z,z+2.77,.108,.107,'sx_bright')
            _panel(s,x+j*1.37,yo+side*.205,z+.91,z+1.61,.184,.086,'sx_smoke')
            for a in range(2):
                _bar(s,x+j*1.37,yo+side*.254,z+1.14+a*.16,.092,.036,.068,
                     'sx_mint' if a==0 else 'sx_led')
        _bar(s,x,yo,z+3.287,2.225,.379,.853,'sx_teal')
        _bar(s,x,yo+side*.201,z+3.353,1.09,.133,.484,'sx_smoke')
        for j in (-1,1):
            s.beam((x+.153*j,yo+side*.285,z+3.35+side*.087),
                   (x,yo+side*.285,z+3.35-side*.087),.055,.066,'sx_mint' if i==occupied else 'sx_led')
        _doors(s,x,yo,z,side,i==occupied)
        _panel(s,x,Y-side*3.,z-.1,z+4.76,4.41,.136,'sx_skin')
        _panel(s,x,yo,z+3.692,z+4.68,4.35,.13,'sx_skin')
        for p in (-1,1):
            _bar(s,x+p*.358,yo+side*1.33,z+.012,.532,.71,.024,'sx_amber')
    for x in (XL,XR):
        _panel(s,x,Y,z-.074,z+4.95,.13,5.68,'sx_glass')


def _street(s):
    s.group(PREFIX+'Street.Forecourt')
    # Forecourt in the gap west of the UBS parcel. The southern cut-back
    # leaves the roadside planting and the busy Lin Cheung slips untouched.
    p = [(493.12,2113.6),(505.72,2113.6),(506.8,2123.2),(511.81,2126.1),
         (512.71,2131.91),(493.12,2131.91)]
    # Split the inward corner into a convex wedge and the main paving run.
    s.slab([p[0],p[1],p[2],(506.8,2131.91),p[-1]],4.95,G,'sx_granite')
    s.slab([p[2],p[3],p[4],(506.8,2131.91)],4.95,G,'sx_paver')
    s.loft([[(493.12,2111.2,5.),(505.72,2111.2,5.),(505.72,2113.6,G),(493.12,2113.6,G)],
            [(493.12,2111.2,4.89),(505.72,2111.2,4.89),(505.72,2113.6,4.89),(493.12,2113.6,4.89)]][::-1],
           'sx_granite')
    for j in range(10):
        y = 2114.67+j*1.78
        _bar(s,499.77,y,G+.002,13.17,.025,.004,'sx_groove')
    for j in range(8):
        _bar(s,493.58+1.79*j,2122.8,G+.003,.022,18.16,.006,'sx_groove')
    for k in (-1,1):
        _bar(s,500.1+.114*k,2122.12,G+.008,.068,16.96,.016,'sx_amber')
    _bar(s,504.8,2129.79,G+.012,9.51,.25,.024,'sx_amber')
    for x,y in [(494.,2115.24),(494.,2124.89),(505.52,2115.24)]:
        _panel(s,x,y,G,G+.51,1.12,2.94,'sx_tube')
        _panel(s,x,y,G+.51,G+.61,1.23,3.04,'sx_porcelain')
        _panel(s,x,y,G+.61,G+.86,.91,2.87,'sx_plant')
        for j in range(4):
            s.ball((x,y+.67*(j-1.5),G+.874),(.51,.54,.34+.17*sin(1.7*j)), 'sx_plant',n=7)
    for x in (495.37,504.64):
        for j in range(4):
            _bar(s,x+.133*j,2119.58,G+.463,.114,2.37,.087,'sx_seat')
        for k in (-1,1):
            _panel(s,x+.2,2119.58+k*.91,G,G+.43,.53,.128,'sx_tube')

    s.group(PREFIX+'Street.Marquise')
    _bar(s,504.68,2131.64,G+7.68,15.81,.64,.29,'sx_steel')
    for i in range(5):
        x = 496.97+3.85*i
        # Rain canopy cantilevers back to the primary columns at the east end.
        if i in (0,2):
            _panel(s,x,2124.31,G,G+3.71,.29,.31,'sx_tube')
            for k in (-1,1):
                s.beam((x,2124.31,G+3.29),(x,2124.81+k*2.31,G+5.06),.218,.26,'sx_tube')
        s.beam((x,2122.44,G+5.12),(x,2131.72,G+4.67),.203,.29,'sx_bright')
        s.beam((x,2131.64,G+7.68),(x,2123.05,G+5.16),.11,.12,'sx_steel')
        if i==4:
            continue
        for j in range(4):
            u = x+.9625*j
            s.face([(u,2122.52,G+5.18),(u+.958,2122.52,G+5.18),
                    (u+.958,2131.66,G+4.733),(u,2131.66,G+4.733)],
                   'sx_glass' if i < 3 else 'sx_skin')
            s.beam((u,2122.55,G+5.19),(u,2131.68,G+4.74),.045,.069,'sx_tube')
        _bar(s,x+1.925,2122.49,G+5.19,3.85,.27,.419,'sx_teal')
        _bar(s,x+1.925,2122.68,G+5.001,3.64,.135,.094,'sx_led')
    for y in (2123.,2128.,2131.53):
        _bar(s,504.67,y,G+5.12-(y-2122.44)*.0485,15.73,.156,.153,'sx_bright')
    _bar(s,500.1,2123.35,G+4.244,4.72,.31,1.315,'sx_smoke')
    _nine(s,500.1,2123.146,G+4.233,.688,-1)
    for j in (-1,1):
        _panel(s,500.1+1.85*j,2123.35,G+4.82,G+5.11,.064,.092,'sx_tube')
        _bar(s,500.1+1.49*j,2123.176,G+4.197,1.14,.073,.066,'sx_mint')
    for x in (497.22,512.4):
        _panel(s,x,2128.73,G,G+1.28,.42,.601,'sx_steel')
        _panel(s,x,2128.71,G+1.28,G+2.05,.43,.672,'sx_bright')
        _panel(s,x,2128.334,G+1.337,G+1.97,.368,.084,'sx_smoke')
        _bar(s,x,2128.286,G+1.864,.26,.042,.061,'sx_mint')


def _bridge(s):
    s.group(PREFIX+'Bridge.Deck')
    lo,hi = 497.16,513.77
    width = hi-lo
    mid = (hi+lo)*.5
    # 330.30 surface - 0.36 girder = 329.94 soffit, clear of WK's 329.73 rail.
    _bar(s,mid,(YB+START)/2,T-.126,width,START-YB,.252,'sx_paver')
    for j in range(10):
        y = YB+.89+j*1.59
        _bar(s,mid,y,T-.305,width,.212,.106,'sx_tube')
        _bar(s,mid,y,T+.0015,width,.028,.003,'sx_groove')
    for i in range(9):
        _bar(s,lo+.59+1.91*i,2146.05,T+.002,.029,16.03,.004,'sx_groove')
    # Underslung V frames stop before the existing guard line.
    s.group(PREFIX+'Bridge.Outriggers')
    for x in (497.68,502.45,507.15,513.23):
        _bar(s,x,2143.42,T-.76,.51,10.79,1.01,'sx_steel')
        s.beam((x,2138.22,323.42),(x,2148.59,T-1.12),.56,.64,'sx_tube')
        _bar(s,x,2148.03,T-1.56,.82,1.47,1.52,'sx_tube')
        _bar(s,x,2148.03,T-2.33,.94,1.61,.15,'sx_gasket')
        _bar(s,x,2148.86,T-2.66,1.04,2.82,.59,'sx_tube')
        _bar(s,x,2148.17,T-2.83,1.31,.52,.35,'sx_copper')
    _bar(s,mid,2148.77,T-2.998,width,.95,.38,'sx_steel')
    for x in (lo+.136,hi-.136):
        _rail(s,(x,YB+.03,T),(x,2150.37 if x<500 else START,T))
    _rail(s,(lo+.136,START-.072,T),(502.76,START-.072,T))
    _rail(s,(513.13,START-.072,T),(hi-.136,START-.072,T))
    _bar(s,509.5,2145.94,T+.012,.252,13.56,.024,'sx_amber')
    _bar(s,503.42,2152.23,T+.012,12.32,.252,.024,'sx_amber')
    _bar(s,508.,2153.42,T+.014,9.96,.68,.028,'sx_amber')
    for k in range(16):
        for j in range(4):
            _bar(s,503.49+k*.594,2153.16+.166*j,T+.037,.23,.058,.014,'sx_porcelain')
    s.group(PREFIX+'Bridge.Canopy')
    for j in range(5):
        y = 2138.75+j*3.37
        for k in (-1,1):
            x = mid+k*7.74
            if not (k<0 and j==4):
                _panel(s,x,y,T,T+5.03,.23,.29,'sx_steel')
                s.beam((x,y,T+3.34),(x-k*2.71,y,T+5.35),.192,.216,'sx_bright')
            s.beam((mid+k*8.13,y,T+5.07),(mid,y,T+5.93),.3,.26,'sx_tube')
            if j==4:
                continue
            for t in range(5):
                a = mid+8.13*k*t/5
                b = a+8.13*k/5
                za = T+6.-.86*t/5
                zb = za-.86/5
                p = [(a,y,za),(b,y,zb),(b,y+3.37,zb),(a,y+3.37,za)]
                s.face(p[::k],'sx_glass' if t in (1,2,3) else 'sx_bright')
                _bar(s,b,y+1.685,zb,.094,3.37,.14,'sx_tube')
            _bar(s,x,y+1.685,T+4.934,.16,3.34,.08,'sx_led')
    _bar(s,mid,2152.19,T+4.75,8.41,.411,1.65,'sx_smoke')
    _nine(s,mid,2152.456,T+4.73,.86,1)
    for k in (-1,1):
        _bar(s,mid+k*2.66,2152.416,T+4.39,2.33,.08,.126,'sx_mint')
        _bar(s,mid+k*2.66,2152.416,T+4.95,2.33,.08,.126,'sx_led')


def _stairs(s):
    s.group(PREFIX+'Bridge.Stairs')
    for i in range(12):
        y = START+RUN*i
        z = T-(i+1)*RISE
        # Last tread is on the original deck. No zero-height solids.
        if i<11:
            _panel(s,508.,y+RUN*.5,Z,z,10.16,RUN,'sx_granite')
        _bar(s,508.,y+RUN-.048,z+.003,10.06,.061,.006,'sx_bright')
        _bar(s,508.,y+.027,z+.001,10.04,.037,.002,'sx_groove')
        if i<11:
            _bar(s,508.,y+RUN+.004,z-.04,9.974,.01,.02,'sx_led')
    end = START+RUN*12
    for x in (503.,508.,513.):
        for j in range(4):
            _panel(s,x,START+1.36*j,T-j*.6-.16,T-j*.6+1.018,.066,.069,'sx_tube')
        for h in (.735,1.028):
            s.rod((x,START-.04,T+h),(x,end,Z+h),.037,'sx_bright',n=8)
            s.rod((x,end,Z+h),(x,end+.42,Z+h),.037,'sx_bright',n=8)
        if x!=508:
            s.face([(x,START,T-.153),(x,end,Z-.153),(x,end,Z+.98),(x,START,T+.98)],
                   'sx_glass')
    _bar(s,508.,end+.97,Z+.008,9.77,.53,.016,'sx_amber')

    # Two 12 m ramp runs separated by a level rest. The landing is entirely
    # north of the old guard line and south of the tree planters at y=2161.
    s.group(PREFIX+'Bridge.Ramp')
    centre = 2152.23
    half = 1.764
    xz = [(497.16,T),(485.16,T-.90),(483.16,T-.90),(471.16,Z)]
    for (x0,z0),(x1,z1) in zip(xz,xz[1:]):
        a,b = centre-half,centre+half
        s.face([(x1,a,z1),(x0,a,z0),(x0,b,z0),(x1,b,z1)],'sx_paver')
        if z1 > Z+.01:
            s.face([(x1,a,Z),(x0,a,Z),(x0,a,z0),(x1,a,z1)],'sx_tube')
            s.face([(x0,b,Z),(x1,b,Z),(x1,b,z1),(x0,b,z0)],'sx_tube')
        else:
            s.face([(x1,a,Z),(x0,a,Z),(x0,a,z0)],'sx_tube')
            s.face([(x0,b,Z),(x1,b,Z),(x0,b,z0)],'sx_tube')
        for v in (a+.069,b-.069):
            _rail(s,(x1,v,z1),(x0,v,z0))
        for v in (centre-.095,centre+.095):
            s.beam((x1,v,z1+.009),(x0,v,z0+.009),.079,.018,'sx_amber')
        n = max(2,round((x0-x1)*2))
        for j in range(1,n):
            x,z = x0+(x1-x0)*j/n,z0+(z1-z0)*j/n
            _bar(s,x,centre,z+.001,.025,2*half-.33,.003,'sx_groove')


    # Carry tactile guides around the low guard end, leaving 1.60 m on the level.
    for off in (-.095,.095):
        route=[(471.16,2152.23+off),(469.56+off,2152.23+off),(469.56+off,2156.1-off),(471.16+off,2157.72-off),(471.16+off,2163.66)]
        for (x,y),(u,v) in zip(route,route[1:]):
            s.beam((x,y,Z+.017),(u,v,Z+.017),.079,.018,'sx_amber')

def _crown(s):
    s.group(PREFIX+'Crown')
    for k in (-1,1):
        y = Y+k*3.13
        _bar(s,XS[1],y,336.387,14.93,.52,3.72,'sx_steel')
        for j in range(8):
            _bar(s,XS[1],y+k*.31,335.14+j*.38,14.52,.214,.121,'sx_tube')
        _bar(s,XS[1],y,338.709,15.15,.74,.48,'sx_bright')
        _bar(s,XS[1],y+k*.41,338.51,14.64,.116,.12,'sx_led')
        _bar(s,XS[1]+k*7.1,Y,336.47,.391,5.84,3.72,'sx_tube')
        _bar(s,XS[1]+k*7.12,Y,338.68,.681,6.02,.463,'sx_bright')
    # Large geometric identifiers on the street and harbour approaches.
    for z,r in ((22.,3.42),(312.,4.41)):
        _bar(s,XS[1],YF-.73,z,2.39*r,.63,1.96*r,'sx_smoke')
        _nine(s,XS[1],YF-1.242,z,r,-1)
        for k in (-1,1):
            _bar(s,XS[1]+k*1.19*r,YF-1.12,z,.13,.44,1.99*r,'sx_copper')
            _bar(s,XS[1],YF-1.12,z+k*.98*r,2.42*r,.38,.181,'sx_tube')


def build(s,g):
    _palette(s)
    _structure(s)
    _gear(s)
    _car(s,XS[0],G,'A',-1)
    _car(s,XS[2],T,'C',1)
    _terminal(s,G,-1,'Street',0)
    _terminal(s,T,1,'Sky',2)
    _street(s)
    _bridge(s)
    _stairs(s)
    _crown(s)
    s.camera('01.WK09_ExpressStreet',(498.16,2111.92,6.86),(503.95,2132.7,10.24),lens=21.5)
    s.camera('01.WK09_ExpressSky',(509.64,2140.21,332.09),(486.78,2207.27,341.45),lens=20.)
