"""HK.04 / Original elevated lobbies for Two Exchange Square and Two IFC.

Axis shared with island.exchange. Positive u runs from Exchange towards IFC.
Halls and lifts use a common frame: +Y into the bank, +X across the doors.
The measured shell, intermediate plates and well cut-outs are by district.
These 2077 public floors and their furnishings are an original concept.
"""
from math import pi, cos, sin, hypot, atan2


SPAN = hypot(89., 111.)
BEARING = atan2(111., 89.)
E_LEVELS = (63.30, 98., 112.)
F_LEVELS = (63.30, 112., 140.)
BAYS = (-3.64, 0., 3.64)


class Frame:
    def __init__(self, scene, x, y, z=0., a=0.):
        self.s = scene
        self.x, self.y, self.z, self.a = x, y, z, a
        self.c, self.t = cos(a), sin(a)

    def p(self, x, y, z=0.):
        return (self.x + x*self.c - y*self.t, self.y + x*self.t + y*self.c, self.z + z)

    def sub(self, x, y, z=0., yaw=0.):
        return Frame(self.s, *self.p(x, y, z), self.a+yaw)

    def box(self, x, y, z, w, d, h, mat, a=0.):
        self.s.box(self.p(x, y, z), (w, d, h), mat, yaw=self.a+a)

    def bar(self, a, b, w, d, mat):
        self.s.beam(self.p(*a), self.p(*b), w, d, mat)

    def pipe(self, a, b, r, mat, n=8):
        self.s.rod(self.p(*a), self.p(*b), r, mat, n=n)

    def face(self, pts, mat):
        self.s.face([self.p(*v) for v in pts], mat)

    def slab(self, pts, lo, hi, mat):
        self.s.slab([self.p(u,v)[:2] for u,v in pts], self.z+lo, self.z+hi, mat)

    def group(self, name):
        self.s.group('HK.04.Interiors.'+name)

    def cam(self, name, eye, target, lens=26):
        self.s.camera('04.'+name, self.p(*eye), self.p(*target), lens=lens)


def materials(s):
    for name, rgb, metal, rough in (
        ('onyx','#292b30',.07,.22), ('onyxEdge','#414042',.19,.36),
        ('cocoa','#70483b',.03,.29), ('redstone','#824f42',.11,.21),
        ('mahogany','#55362f',.05,.25), ('grit','#8b8178',.09,.29),
        ('pearl','#ddd7c7',.1,.26), ('floor','#b7b1a4',.11,.27),
        ('sand','#c1b49e',.04,.35), ('wood','#956248',.06,.45),
        ('oak','#ac7955',.07,.39), ('flax','#beb398',.02,.58),
        ('fern','#306354',.02,.74), ('leaf','#527553',.01,.64),
        ('blue','#163f4a',.08,.45), ('velvet','#6b3435',.02,.61),
        ('gilt','#c89c59',.83,.245), ('bronze','#876443',.74,.25),
        ('inox','#afbcc3',.82,.245), ('nickel','#768d98',.69,.30),
        ('black','#142128',.43,.32), ('rubber','#1e2124',.06,.59),
        ('rear','#698592',.81,.13), ('coral','#b8463a',.61,.3),
        ('cab','#e5ded0',.18,.22), ('cable','#47525b',.72,.39),
        ('guide','#d39840',.43,.45), ('service','#50676e',.42,.38),
    ):
        s.mat('lob_'+name,rgb,metal=metal,rough=rough)
    s.mat('lob_glass','#84b5be',metal=.17,rough=.13,alpha=.26)
    s.mat('lob_frit','#96b9bf',metal=.19,rough=.14,alpha=.61)
    for name,c,e in (('warm','#ffe1ab',1.12),('white','#fff2d9',1.15),
                     ('go','#97f8d1',1.44),('stop','#fa543a',1.36),('blueLED','#61dce2',1.14)):
        s.mat('lob_'+name,c,rough=.28,emit=e)


def octagon(x,y,w,d,r):
    a,b=w*.5,d*.5
    return [(x+i,y+j) for i,j in ((-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),
                                 (a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r))]


def letters(n,x,y,z,txt,h,mat):
    """Stroke letters and digits, front faces looking down local -Y."""
    segs=((0,.455,.53,.084),(.234,.226,.084,.47),(.234,-.226,.084,.47),
          (0,-.455,.53,.084),(-.234,-.226,.084,.47),(-.234,.226,.084,.47),(0,0,.53,.084),
          (0,0,.082,.91))
    codes={'I':'037','F':'0456','C':'0345','E':'03456','L':'345','T':'07',
           '0':'012345','1':'7','2':'01643','3':'01623','4':'5162',
           '5':'05623','6':'056234','7':'012','8':'0123456','9':'051623'}
    for j,ch in enumerate(txt):
        cx=x+.709*h*(j-(len(txt)-1)*.5)
        if ch=='X':
            for k in (-1,1):
                n.bar((cx-.238*h,y,z+.471*h*k),(cx+.238*h,y,z-.471*h*k),.056*h,.08*h,mat)
        for i in codes.get(ch,''):
            u,v,a,b=segs[int(i)]
            n.box(cx+u*h,y,z+v*h,a*h,max(.009,.042*h),b*h,mat)


def upward(n,x,y,z,h,mat):
    n.box(x,y,z,h*.14,.024,h*.89,mat)
    for k in (-1,1):
        n.bar((x,y,z+.436*h),(x+.354*k*h,y,z+.087*h),.029,.114*h,mat)


def column(n,x,y,tall,trade):
    metal='lob_gilt' if trade else 'lob_inox'
    stone='lob_redstone' if trade else 'lob_pearl'
    a=n.sub(x,y)
    a.pipe((0,0,0),(0,0,tall),.294,'lob_onyx',18)
    for lo,hi in ((.193,1.338),(1.35,2.542),(2.554,tall-.249)):
        a.pipe((0,0,lo),(0,0,hi),.309,stone,22)
    for lo,r,h in ((.012,.37,.135),(.149,.33,.044),(1.338,.31,.011),
                   (2.542,.31,.011),(tall-.281,.338,.042),(tall-.09,.396,.09)):
        a.pipe((0,0,lo),(0,0,lo+h),r,metal,22)
    a.pipe((0,0,tall-.236),(0,0,tall-.085),.35,'lob_cocoa' if trade else 'lob_nickel',22)


def glass_portal(n,span,opening,trade,head=3.03):
    """Recessed open sliding pair. The glass and handle stay outside the clear opening."""
    edge=span/2
    gap=opening/2
    trim='lob_gilt' if trade else 'lob_inox'
    case='lob_bronze' if trade else 'lob_nickel'
    n.box(0,0,.016,span,.46,.03,'lob_inox')
    for y in (-.093,.084):
        n.box(0,y,.033,span,.017,.004,'lob_onyx')
    for k in (-1,1):
        h=head-.088
        n.box(k*(edge-.059),0,2.055,.128,.283,4.1,case)
        n.box(k*(edge-.137),-.126,2.055,.032,.095,4.1,trim)
        for y,off in ((.087,.116),(-.087,0)):
            w=max(.123,edge-gap-off-.157)
            x=k*(gap+off+w/2)
            n.box(x,y,h/2+.067,w,.021,h,'lob_glass')
            for r in (-1,1):
                n.box(x+r*w*.5,y,h/2+.065,.035,.063,h,trim)
            for z in (.115,h+.032):
                n.box(x,y,z,w,.069,.081,trim)
            for z in (1.061,1.127):
                n.box(x,y-.019,z,w,.014,.018,'lob_pearl')
        for z in (.97,1.63):
            n.pipe((k*(gap+.108),-.094,z),(k*(gap+.108),-.221,z),.019,trim)
        n.pipe((k*(gap+.108),-.221,.861),(k*(gap+.108),-.221,1.741),.026,trim)
    n.box(0,0,head+.102,span,.342,.207,case)
    n.box(0,0,head-.017,opening,.082,.035,'lob_go')
    n.box(0,0,(4.28+head+.21)/2,span,.042,4.07-head,'lob_frit')
    n.box(0,0,4.214,span,.32,.136,trim)
    n.box(0,-.153,head+.082,.167,.113,.082,'lob_black')


def shaft(bank,key,levels,trade):
    """Three distinct wells in the common 11.12 × 3.70 m opening.

    The well remains empty behind its landing doors. Stops, machine space,
    guides and the one stationary car per well are individually modelled.
    """
    bank.group(key+'.Wells')
    lo,hi=61.,max(levels)+4.3
    mid,h=(lo+hi)*.5,hi-lo
    bank.box(0,1.85,lo+.094,11.105,3.69,.188,'lob_onyxEdge')
    bank.box(0,1.85,hi-.091,11.105,3.69,.182,'lob_service')
    bank.box(0,3.618,mid,11.105,.159,h,'lob_onyxEdge')
    for x in (-5.47,-1.82,1.82,5.47):
        bank.box(x,1.85,mid,.153,3.666,h,'lob_onyxEdge')
    cut=lo
    # An additional closed landing faces each existing work floor.
    change_at=67.3257142857 if trade else 126.
    for z in sorted((*levels,change_at,hi)):
        if z>cut:
            bank.box(0,.089,(cut+z)/2,11.081,.158,z-cut,'lob_onyxEdge')
        cut=z+2.61
    for j,x in enumerate(BAYS):
        bank.group(key+'.OfficeTransfer')
        lift_front(bank.sub(x,0,change_at),j,False,trade)
        bank.group(key+'.Wells')
        a=bank.sub(x,0)
        for k in (-1,1):
            a.box(k*1.644,1.83,mid,.129,.185,h,'lob_nickel')
            a.box(k*1.571,1.83,mid,.062,.062,h,'lob_inox')
            a.box(k*1.408,3.472,mid,.078,.083,h,'lob_cable')
            a.pipe((k*.806,1.725,lo+.18),(k*.806,1.725,lo+.843),.112,'lob_cable',12)
            a.pipe((k*.806,1.725,lo+.735),(k*.806,1.725,lo+.912),.181,'lob_guide',12)
        for i in range(int(h/3.45)):
            a.box(0,3.453,lo+.894+i*3.45,3.419,.159,.154,'lob_service')
        z=levels[j]
        for k in (-1,1):
            for t in (-.061,.061):
                a.pipe((k*.78+t,1.947,z+2.831),(k*.78+t,1.947,hi-.405),.022,'lob_cable')
        a.box(0,1.95,hi-.368,2.571,1.352,.453,'lob_service')
        for k in (-1,1):
            a.pipe((k*.78-.154,1.95,hi-.476),(k*.78+.154,1.95,hi-.476),.33,'lob_onyx',14)
    for index,z in enumerate(levels):
        bank.group(key+'.Cabin.'+str(index+1))
        cabin(bank.sub(BAYS[index],0,z),index,trade)


def cabin(n,index,trade):
    trim='lob_gilt' if trade else 'lob_inox'
    timber='lob_mahogany' if trade else 'lob_wood'
    n.box(0,1.815,-.182,3.018,2.951,.356,'lob_service')
    n.box(0,1.802,.004,2.929,2.918,.022,'lob_pearl')
    n.box(0,1.838,2.712,3.005,2.965,.228,'lob_service')
    n.box(0,3.202,1.321,2.93,.119,2.619,timber)
    n.box(0,3.119,1.668,2.212,.081,1.48,trim)
    n.box(0,3.071,1.668,2.153,.022,1.421,'lob_rear')
    n.box(0,1.814,2.582,2.795,2.776,.046,'lob_cab')
    n.box(0,1.843,2.833,2.633,.497,.179,'lob_cable')
    for k in (-1,1):
        n.box(k*1.439,1.825,1.302,.117,2.976,2.607,timber)
        for i in range(5):
            y=.676+i*.537
            n.box(k*1.369,y,1.336,.041,.514,2.204,'lob_cocoa' if trade else 'lob_pearl')
            n.box(k*1.334,y-.259,1.35,.035,.023,2.241,trim)
        n.box(k*1.109,.423,1.201,.612,.098,2.428,'lob_inox')
        n.box(k*1.341,1.837,.122,.053,2.731,.195,'lob_onyx')
        n.box(k*.841,1.795,2.554,.127,2.443,.042,'lob_white')
        n.pipe((k*1.193,.86,.988),(k*1.193,2.982,.988),.034,trim,12)
        for y in (.945,2.892):
            n.pipe((k*1.193,y,.988),(k*1.371,y,.988),.022,trim)
        n.box(k*1.519,1.828,.361,.135,.435,.521,'lob_nickel')
        n.box(k*1.519,1.828,2.324,.135,.435,.521,'lob_nickel')
    n.pipe((-1.193,2.982,.988),(1.193,2.982,.988),.034,trim,12)
    n.box(1.288,.844,1.371,.091,.342,.933,'lob_black')
    for j in range(3):
        z=1.331-j*.126
        n.pipe((1.249,.844,z),(1.216,.844,z),.043,'lob_go' if j==index else 'lob_inox',12)
    n.box(1.24,.844,1.648,.026,.205,.114,'lob_blueLED')
    n.box(0,.405,2.497,2.756,.184,.185,'lob_nickel')


def lift_front(a,j,active,trade):
    trim='lob_gilt' if trade else 'lob_inox'
    frame='lob_bronze' if trade else 'lob_nickel'
    stone='lob_redstone' if trade else 'lob_pearl'
    # Floor threshold is continuous up to the sliding face, never over the well.
    a.box(0,.124,-.061,3.623,.431,.148,'lob_service')
    a.box(0,.155,.015,1.806,.349,.021,'lob_inox')
    for y in (.065,.162,.26):
        a.box(0,y,.028,1.72,.016,.009,'lob_black')
    for k in (-1,1):
        a.box(1.352*k,-.089,1.31,.907,.295,2.622,stone)
        a.box(1.352*k,-.244,.128,.91,.047,.242,'lob_onyx')
        a.box(.918*k,-.146,1.246,.134,.428,2.461,trim)
        a.box(1.005*k,-.209,1.24,.044,.287,2.44,frame)
        a.box(1.744*k,-.238,1.424,.025,.044,2.248,trim)
        a.box(1.381*k,.302,1.225,.75,.092,2.44,frame)
        # Open doors park between casing and reveal, behind the fixed jamb.
        u=k*(1.309 if active else .434)
        a.box(u,.121,1.222,.866,.071,2.38,'lob_inox')
        for dx in (-.377,-.342,.378):
            a.box(u+dx,.077,1.214,.012,.027,2.338,frame)
        for z in (.19,2.248):
            a.box(u,.077,z,.846,.031,.041,trim)
    a.box(0,-.132,2.519,1.991,.399,.17,trim)
    a.box(0,.14,2.513,3.379,.18,.205,'lob_nickel')
    a.box(0,-.135,3.185,3.623,.267,1.16,stone)
    a.box(0,-.315,2.984,1.313,.139,.48,'lob_black')
    letters(a,.148,-.392,2.991,'0'+str(j+1),.269,'lob_go' if active else 'lob_warm')
    if active:
        upward(a,-.31,-.401,2.991,.273,'lob_go')
    a.box(0,-.239,2.423,1.679,.154,.036,'lob_go' if active else 'lob_warm')
    a.box(1.317,-.281,1.306,.207,.081,.747,frame)
    for h in (1.21,1.39):
        a.pipe((1.317,-.31,h),(1.317,-.347,h),.062,'lob_black',12)
        a.pipe((1.317,-.347,h),(1.317,-.359,h),.044,'lob_go' if active else 'lob_inox',12)
    a.box(1.317,-.332,1.581,.128,.018,.062,'lob_blueLED')


def bench(n,trade):
    fabric='lob_velvet' if trade else 'lob_blue'
    trim='lob_bronze' if trade else 'lob_nickel'
    n.box(0,0,.299,2.312,.658,.136,trim)
    for x in (-.915,.915):
        n.box(x,0,.153,.109,.559,.26,'lob_onyx')
        n.box(x,0,.051,.223,.644,.073,trim)
    for i in (-1,0,1):
        x=i*.761
        n.slab(octagon(x,-.047,.732,.607,.053),.362,.505,fabric)
        n.slab(octagon(x,.274,.741,.147,.041),.46,.968,fabric)
        n.box(x,.362,.691,.68,.056,.474,'lob_wood')
    for k in (-1,1):
        n.box(k*1.173,0,.514,.068,.594,.334,trim)
        n.box(k*1.172,0,.691,.085,.607,.047,'lob_wood')


def palm(n,trade):
    # Folded, tapered blades attached to individual petioles.
    m='lob_bronze' if trade else 'lob_nickel'
    n.pipe((0,0,.02),(0,0,.092),.316,'lob_onyx',16)
    n.pipe((0,0,.091),(0,0,.486),.378,'lob_redstone' if trade else 'lob_sand',16)
    n.pipe((0,0,.471),(0,0,.53),.389,m,16)
    n.pipe((0,0,.529),(0,0,.541),.354,'lob_mahogany',16)
    for i in range(13):
        a=n.sub(0,0,0,2.39996*i)
        r=.317+.056*(i%4)
        z=.983+.105*(i%6)
        a.pipe((.081,0,.52),(.19,0,z),.017,'lob_fern',6)
        mid=(.23+r*.55,0,z+.204)
        p=(.19,0,z)
        tip=(r+.268,0,z+.094)
        for k in (-1,1):
            b=(.23+r*.53,k*.129,z+.148)
            a.face([p,b,mid] if k<0 else [mid,b,p],'lob_leaf' if i%3 else 'lob_fern')
            a.face([mid,b,tip] if k<0 else [tip,b,mid],'lob_fern' if i%2 else 'lob_leaf')


def board(n,trade,level):
    """A twin post interchange timetable. Glyphs face front at standing eye height."""
    m='lob_bronze' if trade else 'lob_nickel'
    n.box(0,0,.104,1.215,.467,.192,'lob_onyx')
    for x in (-.413,.413):
        n.box(x,0,.387,.112,.13,.604,m)
    n.box(0,0,1.462,1.183,.234,1.781,m)
    n.box(0,-.125,1.446,1.082,.058,1.68,'lob_black')
    letters(n,0,-.159,2.062,'EX2' if trade else 'IFC2',.226,'lob_warm' if trade else 'lob_blueLED')
    for j,stop in enumerate(E_LEVELS if trade else F_LEVELS):
        h=1.606-.371*j
        n.box(-.405,-.173,h,.055,.021,.191,'lob_go' if stop==level else 'lob_nickel')
        letters(n,.032,-.169,h,str(int(stop)),.183,'lob_go' if stop==level else 'lob_pearl')
        if j<2:
            n.box(0,-.166,h-.188,.871,.014,.013,'lob_nickel')


def hall(a,key,index,z,trade):
    """Door axes and stop heights match the full-height guides below."""
    a.group(key+'.Landing')
    trim='lob_gilt' if trade else 'lob_inox'
    edge='lob_bronze' if trade else 'lob_nickel'
    wall='lob_redstone' if trade else 'lob_pearl'
    # Raised floor finish begins behind each bridge extrusion.
    half=6.91 if trade else 8.06
    length=7.87 if trade else 7.91
    a.box(0,-length/2,.008,2*half,length,.015,'lob_sand' if trade else 'lob_floor')
    for j in range(7):
        y=-.691-j*1.095
        a.box(0,y,.016,half*2,.014,.004,'lob_grit')
    for i in range(-6,7):
        x=i*1.116
        a.box(x,-length/2,.016,.014,length,.004,'lob_grit')
    for y in (-1.034,-3.777,-6.68):
        a.box(0,y,.02,half*2,.026,.008,trim)
    for i,x in enumerate(BAYS):
        lift_front(a.sub(x,0),i,i==index,trade)
        for j in range(4):
            a.box(x,-1.118-.076*j,.031,1.576,.046,.029,'lob_guide')
    a.box(0,-.104,3.815,11.121,.354,.181,edge)
    a.box(0,-.132,3.938,11.068,.254,.056,'lob_warm')
    for k in (-1,1):
        a.box(k*5.567,-.116,2.097,.202,.318,4.168,edge)
        a.box(k*5.568,-.296,2.015,.083,.043,3.763,trim)
        a.box(k*5.594,1.823,2.112,.085,3.679,4.191,wall)
        column(a,5.906*k,-1.218,3.997,trade)
    # Pair of curved gold-edged sails in Exchange, straight slatted wood in IFC.
    a.group(key+'.Ceiling')
    a.box(0,-length*.5,4.17,half*2,length,.211,'lob_onyxEdge')
    if trade:
        for j in range(27):
            y=-.3-j*.286
            h=3.611+.383*sin((.5+j)*pi/27.)
            a.box(0,y,(4.14+h)*.5,2*half-.157,.249,4.14-h,'lob_bronze')
            a.box(0,y,h-.011,2*half-.155,.242,.025,'lob_gilt' if j%6==0 else 'lob_sand')
            if j in (3,11,18,25):
                a.box(0,y,h-.041,11.893,.071,.047,'lob_warm')
    else:
        for j in range(47):
            x=(j-23)*.336
            a.box(x,-length*.5,3.941,.129,length,.293,'lob_wood' if j%3 else 'lob_oak')
            if j%7==2:
                a.box(x+.162,-length*.5,3.978,.112,length-.264,.081,'lob_white')
    for k in (-1,1):
        a.box(k*(half-.358),-length*.5,3.702,.716,length,.601,wall)
        a.box(k*(half-.632),-length*.5,3.386,.061,length,.063,'lob_warm')
        for r in range(4):
            a.box(k*(half-.134-.084*r),-length*.5,3.389,.046,length-.18,.034,'lob_black')
    a.group(key+'.Furniture')
    # Leave the left and right entry lanes free on their respective levels.
    side=1 if trade or z in (63.3,112) else -1
    x=side*(half-.744)
    bench(a.sub(x,-4.272,0,-side*pi/2),trade)
    palm(a.sub(x,-6.387),trade)
    board(a.sub(x,-2.367,0,-side*pi/2),trade,z)
    a.cam(key+'.Lobby',(1.23,-7.182,1.635),(BAYS[index]*.71,-.15,1.533),23)


def guide(n,p,q):
    """Inlaid accessible route with direction ribs, no raised sill at turns."""
    x,y=p
    u,v=q
    d=hypot(u-x,v-y)
    if d<.05:
        return
    a=n.sub((x+u)*.5,(y+v)*.5,0,atan2(v-y,u-x))
    for i in (-1,0,1):
        a.box(0,i*.076,.031,d,.036,.018,'lob_guide')


def corridor(n,path):
    for p,q in zip(path,path[1:]):
        guide(n,p,q)


def rail(n,p,q,trade=True):
    x,y=p
    u,v=q
    trim='lob_bronze' if trade else 'lob_inox'
    k=max(1,int(hypot(x-u,y-v)/1.38+.99))
    for j in range(k+1):
        t=j/k
        a,b=x+t*(u-x),y+t*(v-y)
        n.box(a,b,.612,.062,.062,1.223,trim)
        n.box(a,b,.082,.154,.154,.162,'lob_black')
    n.bar((x,y,1.218),(u,v,1.218),.083,.077,trim)
    n.bar((x,y,.16),(u,v,.16),.091,.121,'lob_service')
    n.face([(x,y,.174),(u,v,.174),(u,v,1.18),(x,y,1.18)],'lob_glass')


def docked_car(n,key,trade):
    """Level car on the transfer bogie. The open south side meets the sill."""
    n.group(key+'.DockedCar')
    skin=octagon(0,0,4.36,2.68,.41)
    n.slab(skin,-.385,.015,'lob_inox')
    n.slab(octagon(0,0,4.25,2.58,.397),.015,.024,'lob_floor')
    n.slab(skin,2.61,2.864,'lob_inox')
    n.slab(octagon(0,0,4.17,2.51,.37),2.862,3.072,'lob_service')
    n.slab(octagon(0,0,3.651,2.184,.318),2.521,2.616,'lob_white')
    # Front edge omitted; the sliding leaves are parked to either side.
    for i,(x,y) in enumerate(skin):
        n.box(x,y,1.328,.083,.083,2.625,'lob_black')
        if i==0:
            continue
        a,b=skin[(i+1)%len(skin)]
        n.face([(x,y,.041),(a,b,.041),(a,b,2.599),(x,y,2.599)],'lob_glass')
        n.bar((x,y,.194),(a,b,.194),.082,.142,'lob_nickel')
        n.bar((x,y,2.412),(a,b,2.412),.113,.092,'lob_black')
    n.box(0,-1.311,2.446,3.475,.135,.341,'lob_nickel')
    n.box(0,-1.388,2.451,1.61,.047,.271,'lob_black')
    letters(n,0,-1.422,2.456,'EX2' if trade else 'IFC2',.184,'lob_go')
    n.box(0,-1.322,2.264,1.577,.119,.048,'lob_go')
    n.box(0,-1.361,.023,1.616,.185,.03,'lob_inox')
    n.box(0,1.12,1.103,3.544,.063,.064,'lob_inox')
    for k in (-1,1):
        n.box(1.271*k,-1.294,1.158,.934,.037,2.249,'lob_glass')
        n.box(1.283*k,-1.306,.201,.967,.103,.276,'lob_nickel')
        n.box(.824*k,-1.299,1.153,.061,.11,2.304,'lob_black')
        n.box(1.716*k,0,.27,.502,1.863,.491,'lob_blue')
        n.box(1.923*k,0,.817,.192,1.863,.623,'lob_blue')
        n.pipe((1.103*k,1.124,.006),(1.103*k,1.124,2.602),.031,'lob_inox')
        n.box(1.242*k,-1.351,-.151,.814,.062,.077,'lob_warm')
        n.box(.949*k,0,-.762,.296,1.272,.661,'lob_service')
        n.box(0,k*.959,-1.035,2.957,.246,.319,'lob_black')
        n.box(0,k*.959,-.862,2.45,.283,.103,'lob_nickel')
    n.pipe((0,-1.241,-.692),(0,1.241,-.692),.413,'lob_service',14)
    for k in (-1,1):
        n.pipe((0,k*1.241,-.692),(0,k*1.292,-.692),.273,'lob_inox',14)


def boarding(n,key,trade):
    """The public edge lies at v=-1.40, outside the bogie and guide envelope."""
    n.group(key+'.SidePlatform')
    left,right,x=(3.61,12.162,9.75) if trade else (-6.72,4.93,2.265)
    mid=(left+right)*.5
    length=right-left
    n.box(mid,-3.956,-.288,length,5.111,.606,'lob_service')
    n.box(mid,-3.956,.013,length,5.111,.019,'lob_grit')
    n.box(mid,-6.441,-.598,length,.334,.674,'lob_black')
    n.box(mid,-1.573,-.508,length,.302,.516,'lob_nickel')
    n.box(mid,-1.417,-.191,length,.044,.151,'lob_guide')
    for k in range(4):
        n.box(mid,-1.763-.073*k,.033,length-.104,.037,.02,'lob_guide')
    # Protected external edge with deep struts returning to tower columns.
    outside=1 if trade else -1
    edge=right if trade else left
    wall=6.447 if trade else -2.25
    rail(n,(wall,-6.404),(edge,-6.404),trade)
    rail(n,(edge,-6.404),(edge,-1.499),trade)
    if trade:
        rail(n,(6.23,-1.512),(x-.912,-1.512),trade)
        rail(n,(x+.912,-1.512),(edge,-1.512),trade)
    else:
        rail(n,(edge,-1.512),(-3.097,-1.512),trade)
        rail(n,(-1.921,-1.512),(x-.912,-1.512),trade)
        rail(n,(x+.912,-1.512),(4.72,-1.512),trade)
    for y in (-6.08,-3.89,-1.984):
        n.bar((wall-outside*1.76,y,-4.03),(edge-outside*.374,y,-.624),.401,.414,'lob_service')
        n.box(mid,y,-.688,length,.34,.247,'lob_nickel')
    for i in (-1,1):
        n.box(x+i*.931,-1.484,.677,.118,.132,1.317,'lob_nickel')
        n.box(x+i*.931,-1.484,1.372,.161,.162,.108,'lob_go')
    if not trade:
        # Shallow guide trough in the arrival slab brings the grated rail
        # into a horizontal transfer bed at the end of the sloping guide.
        n.box(.95,0,-3.239,7.605,2.799,.119,'lob_onyxEdge')
        n.box(2.37,0,-2.411,4.74,2.414,1.537,'lob_service')
        n.box(2.37,0,-1.497,4.74,2.553,.283,'lob_nickel')
        for k in (-1,1):
            n.box(2.371,k*.963,-1.266,4.736,.192,.199,'lob_inox')
            n.box(2.37,k*1.251,-1.802,4.74,.178,.777,'lob_coral')
            n.box(.95,k*1.373,-1.598,7.604,.059,3.186,'lob_onyx')
        n.box(4.662,0,-.593,.147,2.624,1.185,'lob_black')
        rail(n,(-2.404,1.466),(4.911,1.466),False)
        rail(n,(4.898,1.465),(4.898,-1.438),False)
    # Canopy with aluminium fins and a supported weather-return.
    n.box(mid,-4.116,3.724,length,4.626,.235,'lob_nickel')
    for j in range(9):
        n.box(mid,-2.154-.49*j,3.561,length-.043,.142,.135,
              'lob_warm' if j in (1,6) else 'lob_onyxEdge')
    for u in (edge-outside*.337,wall-outside*.51):
        n.box(u,-6.228,1.824,.264,.241,3.674,'lob_inox')
        n.bar((u,-6.228,2.338),(u,-4.421,3.53),.194,.21,'lob_nickel')
    docked_car(n.sub(x,0),key,trade)
    n.cam(key+'.Boarding',(x-2.93,-5.587,1.543),(x,-.314,1.497),25)


def bridge_landing(n,key,trade,z):
    """Open bridge arrivals and the side transfer from the two rail cars."""
    n.group(key+'.Access')
    if trade and z==63.30:
        # Lower bridge has its own rails and glazing to u=-9. Make the
        # turn only after their actual end, clear of the rounded drum.
        glass_portal(n.sub(-9.31,-2.80,0,pi/2),4.924,2.492,True)
        corridor(n,[(9.31,-2.8),(7.851,-4.11),(-6.773,-4.11),(-8.674,-2.8),(-11.611,-2.8),
                    (-11.611,-10.844),(-19.86,-10.844),(-19.86,-13.916)])
        n.cam(key+'.Link',(-5.313,-2.804,1.559),(-11.417,-3.214,1.617),24)
    elif trade and z==112.:
        # A ninety-degree turn across the deck avoids the end of E2's
        # measured north arc. Clear centre line of the gate is u=-1.75.
        glass_portal(n.sub(-1.75,.59,0,pi),4.895,2.674,True)
        corridor(n,[(6.674,6.46),(-3.614,6.46),(-3.614,2.612),
                    (-1.75,1.365),(-1.75,-10.491),
                    (-27.14,-10.491),(-27.14,-13.916)])
        n.cam(key+'.Link',(-3.73,5.082,1.562),(-1.75,.59,1.56),24)
    elif not trade and z==63.30:
        glass_portal(n.sub(4.29,-2.8,0,-pi/2),4.924,2.492,False)
        corridor(n,[(-9.31,-2.8),(-7.45,-4.11),(1.614,-4.11),(3.37,-2.8),(7.135,-2.8),
                    (7.135,3.64),(12.635,3.64)])
        n.cam(key+'.Link',(-.83,-2.792,1.572),(8.842,-2.614,1.513),25)
    elif not trade and z==112.:
        glass_portal(n.sub(2.373,6.46,0,-pi/2),5.17,2.632,False)
        corridor(n,[(-6.2,6.46),(7.2,6.46),(7.2,0),(12.635,0)])
        n.cam(key+'.Link',(-5.334,6.46,1.613),(8.665,5.831,1.64),26)
    else:
        if trade:
            glass_portal(n.sub(4.18,-4.678,0,pi/2),3.588,2.086,True)
            corridor(n,[(9.75,-2.041),(9.75,-4.678),(-5.16,-4.678),
                        (-5.16,-10.604),(-23.50,-10.604),(-23.50,-13.916)])
        else:
            glass_portal(n.sub(-1.1,-4.678,0,-pi/2),3.588,2.086,False)
            glass_portal(n.sub(5.247,-4.678,0,-pi/2),3.588,2.086,False)
            corridor(n,[(2.265,-2.041),(2.265,-4.678),(7.691,-4.678),
                        (7.691,-3.64),(12.635,-3.64)])
        boarding(n,key,trade)


def build(s):
    materials(s)
    base=Frame(s,-102.,-113.,0.,BEARING)
    base.group('LowerConcourse.Guides')
    corridor(base.sub(0.,0.,63.3),[(9.31,-2.8),(SPAN-9.31,-2.8)])
    for trade,site,bank,stops,tower in (
            (True,base,base.sub(-23.50,-15.31,0,pi),E_LEVELS,'E2'),
            (False,base.sub(SPAN,0),base.sub(SPAN+14.01,0,0,-pi/2),F_LEVELS,'F2')):
        shaft(bank,tower,stops,trade)
        for j,z in enumerate(stops):
            key=tower+'.'+('63m30' if z==63.3 else str(int(z))+'m')
            hall(bank.sub(0,0,z),key,j,z,trade)
            bridge_landing(site.sub(0,0,z),key,trade,z)
