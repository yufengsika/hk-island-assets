"""Continuous public walk. HK1980 minus (834450,816250), metres mPD.

Source lines © OpenStreetMap contributors, ODbL. Footprints and relative
position of the P7 entrance / 3467216382 from LandsD, HKSAR.
Henderson Land announcement 15 Feb 2026 (temporary IFC–Central Pier link)
and HK Film Services HF148/HF149 for architectural references. This is a
game interpretation. The temporary line inside Site 3 was moved around the
modelled massing. Neither the route nor the inferences are for wayfinding.
Run once after quays.arcade and yards.terraces. No graph imports here.
"""
from math import hypot, atan2, cos, sin, ceil, pi
import shapely as S
from shapely.geometry import Polygon, LineString, Point
from meshkit import read, table, parts, mxy, ml, pxy, pierR, angle

# 1356576713 is shared: generic bridge ends at [6.426,-131.420].
EXCLUDED = {
    101959378,148554978,174870814,311799415,447244198,447244199,
    455007102,455007103,728778430,1092045524,1092045525,1229261630,
    1356808098,1356808099,1374946178,1481059256,1481059257,1481059258,
    1481059259,1481059261,1481059262,1481059263,1481059264,1481059270,
    1481059273,1481059274,1481059275,1481059276,1481059281,1481059282,
    1481059283,1481059287,1481059288,1481059289,1481059290,1481059291,
    1481059292,1481059293,1481059294,1481059295,1481059296,1481059298,
    1481059299,1481059300,1481059301,1481059302,1481059303,1481059304,
    1481059305,1481059312,1481059314,1482884646,1482884647,
}
SHARED_END = {1356576713:(6.426,-131.420)}
GROUP = '24 中環行人通道 / Pier links'
LOW=9.880
ROOF=14.50
GALLERY=8.129
PORT=7.650
SITE='中環新海濱'
IFC='香港站 • 民耀街'
BAY='中環碼頭'
table([
    ('LP eaves','cad0ca',.338,.43),('LP root','716453',.303,.661),
    ('LP amber','c99849',.313,.574),('LP jade','1a544d',.381,.34),
    ('LP dark','293e42',.334,.44),('LP roof','607b77',.387,.498),
    ('LP liner','e1dbca',.497,.11),('LP tile','bbb3a2',.456,.07,0,1,'tiles',.094),
    ('LP concrete','b8b4a7',.684,.04,0,1,'stone'),('LP kerb','85857b',.552,.11,0,1,'stone'),
    ('LP strip','f0c362',.451,.373),('LP lamp','ffe2b1',.272,.15,1.08),
    ('LP opal','c9e4e0',.253,.113,.87),('LP shade','8daea9',.161,.24,0,.49,'glass'),
    ('LP glass','719d99',.125,.17,0,.224,'glass'),('LP rail','aab1b0',.274,.713),
    ('LP canopy','dddacb',.427,.17),('LP seam','484f49',.53,.15),
    ('LP walnut','a3774d',.452,.057,0,1,'wood')
])

def Y(x,y):return mxy(x,y)[:2]
def P(x,y):return pxy(x,y)[:2]
def v3(p,z):return (*p[:2],z)
def at(c,r,x=0.,y=0.):return (c[0]+x*cos(r)-y*sin(r),c[1]+x*sin(r)+y*cos(r))
def rect(p,r,a,b,c,d):
    return Polygon([at(p,r,x,y) for x,y in ((a,b),(c,b),(c,d),(a,d))])
def zone(fn,a,b,c,d):
    return Polygon([fn(x,y) for x,y in ((a,b),(c,b),(c,d),(a,d))])
def span(a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    return hypot(dx,dy),atan2(dy,dx)
def between(a,b,t):return tuple(x+t*(y-x) for x,y in zip(a,b))
def point(a):return [round(float(x),4) for x in a]
def loops(g):
    return [[list(map(point,list(k.coords)[:-1])) for k in (p.exterior,*p.interiors)]
            for p in parts(g) if p.area>.00005]
def union(gg):
    if not gg:return Polygon()
    return S.union_all(gg,grid_size=.0005).simplify(.002,preserve_topology=True)
def mesh(w,name):return w.mesh(name,GROUP)
def route(out,*a):out['paths'].append(list(map(point,a)))
def gate(p,r,w,d=.26):
    return rect(p,r,-d,-w*.5,d,w*.5)
def flat(out,key,label,z,g,blocks=None,lvl='1F'):
    a=loops(g)
    if a:out['floors'].append(dict(id=key,label=label,level=lvl,z=round(z,4),areas=a,
                                  blocks=loops(union(blocks or []))))
def incline(out,key,label,a,b,width,lvl='1F'):
    out['slopes'].append({'id':key,'label':label,'level':lvl,
                          'from':point(a),'to':point(b),'width':round(width,3)})
def _facade(m,a,b,z,h,inside=False):
    # Wall panels run only along the exposed perimeter of a union. A junction
    # is never wrapped in rails, even on the turn into an inclined flight.
    d,r=span(a,b)
    if d<.041:return
    def p(x,y,h):return v3(at(a,r,x,y),z+h)
    def strip(o,h,k,y=0):m.bar(p(.0,y,o),p(d,y,o),.082,h,k)
    strip(.115,.23,'LP kerb')
    strip(.27,.051,'LP rail')
    strip(1.154,.081,'LP rail')
    strip(-.223,.241,'LP eaves')
    strip(-.39,.039,'LP dark')
    if inside:
        strip(h-.31,.63,'LP liner')
        strip(h-.62,.061,'LP root')
        strip(h-.68,.069,'LP lamp')
    count=max(1,ceil(d/1.656))
    for j in range(count):
        x=d*j/count;u=d*(j+1)/count
        column=bool(h and (inside or j%3==0))
        w=.126 if column else .061
        if not column or inside:
            v=h-.627 if column else 1.13
            m.box(p(x,0,.5*v),(w,.109,v),'LP root' if inside else 'LP rail',r)
        if column and not inside:
            m.pipe(p(x,0,.01),p(x,0,h),.071,'LP jade',9)
            m.pipe(p(x,0,.01),p(x,0,.26),.112,'LP rail',9)
            m.pipe(p(x,0,h-.32),p(x,0,h),.082,'LP rail',9,.164)
        if u-x>.081:
            top=h-.641 if inside else 1.139
            k='LP shade' if inside and j%6 else 'LP glass'
            m.quad(p(x+.016,0,.287),p(u-.016,0,.287),p(u-.016,0,top),p(x+.016,0,top),k)
            if inside and j%6==0:
                m.box(p((x+u)/2,.062,1.443),((u-x)*.742,.071,1.694),'LP walnut',r)
                for n in range(4):
                    m.box(p(x+(u-x)*(.26+n*.16),-.014,1.443),(.048,.075,1.616),'LP amber',r)

class Deck:
    def __init__(s,key,name,z,height=3.364,inside=False):
        s.key=key;s.name=name;s.z=z;s.h=height;s.inside=inside
        s.a=[];s.notches=[];s.b=[];s.ext=[]
    def lane(s,pts,width,cap=2):
        s.a.append(LineString(pts).buffer(width*.5,cap_style=cap,join_style=2,mitre_limit=1.6))
    def open(s,p,r,w,d=.26):
        s.notches.append(gate(p,r,w,d))
    def build(s,w,out,level='1F'):
        g=union(s.a)
        if not g.is_valid:raise ValueError(s.key+' invalid apron')
        flat(out,s.key,s.name,s.z,g,s.b,level)
        m=mesh(w,s.key+' / '+s.name+' • concrete, gutters, underside')
        skin=g.difference(union(s.ext)) if s.ext else g
        m.extrude(skin,s.z-.477,s.z,'LP concrete','LP tile')
        if s.h:
            roof=g.buffer(.043 if s.inside else .226,join_style=2,mitre_limit=1.38)
            m.extrude(roof,s.z+s.h,s.z+s.h+.176,'LP liner','LP roof')
        m.done()
        cut=union(s.notches)
        rim=g.boundary.difference(cut)
        count=0
        m=mesh(w,s.key+' / exposed edges')
        for e in S.get_parts(rim):
            if e.geom_type not in ('LineString','LinearRing'):continue
            line=list(e.coords)
            for a,b in zip(line,line[1:]):
                if len(m.v)>31500:
                    m.done();count+=1;m=mesh(w,s.key+' / exposed edges %d'%count)
                _facade(m,a,b,s.z,s.h,s.inside)
        m.done()
        return g

def lightline(m,a,b,z,width,inside=False):
    # Curved portals have a centre gap for maintenance. Keep these strips
    # away from the outer fascia at both ends of a turn.
    d,r=span(a,b)
    if d<.45:return
    def p(x,y,t):return v3(at(a,r,x,y),z+t)
    h=width*.5
    for s in (-1.,1.):
        y=s*(h-.492)
        m.bar(p(.12,y,-.127),p(d-.12,y,-.127),.105,.084,'LP eaves')
        m.bar(p(.12,y,-.174),p(d-.12,y,-.174),.069,.016,'LP lamp')
    n=max(1,round(d/2.437))
    for i in range(n):
        a0=d*(i+.5)/n
        m.bar(p(a0,-h+.108,-.049),p(a0,h-.108,-.049),.091,.095,'LP liner' if inside else 'LP jade')
        if i%2==0:
            m.box(p(a0,0,-.119),(.379,.647,.057),'LP seam',r)
            for k in range(3):m.box(p(a0+(k-1)*.109,0,-.153),(.062,.596,.026),'LP rail',r)

def spine(w,label,pts,z,width,h,inside=False):
    m=mesh(w,label+' • soffit and seams')
    for a,b in zip(pts,pts[1:]):
        d,r=span(a,b)
        if d<.183:continue
        if h:lightline(m,a,b,z+h,width,inside)
        if not inside:
            for side in (-1.,1.):
                y=side*width*.327
                for t,W,H,k in ((-.677,.213,.402,'LP concrete'),(-.846,.299,.109,'LP eaves')):
                    m.bar(v3(at(a,r,0,y),z+t),v3(at(a,r,d,y),z+t),W,H,k)
        for j in range(1,ceil(d/3.25)):
            x=j*3.25
            m.bar(v3(at(a,r,x,-width*.437),z+.002),v3(at(a,r,x,width*.437),z+.002),.018,.004,'LP seam')
        if len(m.v)>31000:m.done();m=mesh(w,label+' • soffit returns')
    m.done()

def supports(w,out,label,rows):
    m=mesh(w,label+' • mushroom piers and bearing plates')
    for p,z,r,breadth in rows:
        if z<6.8:continue
        def c(h):return v3(p,h)
        m.pipe(c(3.861),c(z-2.13),.486,'LP concrete',14,.493)
        m.pipe(c(4.045),c(4.436),.569,'LP kerb',14,.528)
        m.pipe(c(z-2.166),c(z-1.336),.498,'LP concrete',14,.97)
        m.box(c(z-1.258),(1.49,breadth*.856,.429),'LP concrete',r)
        for side in (-1,1):
            u=at(p,r,0,side*breadth*.327)
            m.box(v3(u,z-1.015),(1.102,.712,.104),'LP dark',r)
            m.box(v3(u,z-.952),(.957,.621,.096),'LP rail',r)
        out['linkColumns'].append([*point(p),.59])
    m.done()

def flight(w,out,key,label,a,b,width,n=0,roof=0,style='LP jade',level='1F',build=True,register=True):
    # A collision strip follows the true riser envelope. Visible risers,
    # centre rails and overhead construction are individual 3D pieces.
    L,r=span(a,b);assert L>.14
    half=width/2
    rise=b[2]-a[2];pitch=rise/L
    if register:incline(out,key,label,a,b,width-.238,level)
    def p(x,y=0.,h=0.):return v3(at(a,r,x,y),a[2]+x*pitch+h)
    if not build:return
    m=mesh(w,key+' / '+label+' • '+('stair' if n else 'ramp'))
    trim='LP rail'
    if n:
        if rise<0:
            a,b=b,a;r+=pi;rise=-rise;pitch=-pitch
        h=rise/n;dx=L/n
        m.bar(p(0,0,-.183),p(L,0,-.183),width,.316,'LP concrete')
        for i in range(n):
            x=(i+.5)*dx;z=h*.5
            m.box(p(x,0,z-.5*(h+.137)),(dx+.003,width,h+.137),'LP kerb',r)
            m.box(p(x,0,z-.019),(dx-.004,width-.011,.038),'LP tile',r)
            m.box(p(x-dx*.5+.041,0,h-.041*pitch+.002),(.063,width-.111,.009),'LP strip',r)
            m.box(p(x-dx*.5+.095,0,h-.095*pitch+.003),(.01,width-.111,.006),'LP seam',r)
        for x in (.073,L-.073):m.box(p(x,0,-.32),(.217,width-.08,.29),'LP concrete',r)
    else:
        # End clips are vertical to avoid lips against the horizontal decks.
        a1,b1,c1,d1=[p(x,y) for x,y in ((0,-half),(L,-half),(L,half),(0,half))]
        top=[a1,b1,c1,d1];low=[(x,y,z-.417) for x,y,z in top]
        m.quad(*top,'LP tile');m.quad(*low[::-1],'LP concrete')
        for idx in range(4):m.quad(low[idx-1],low[idx],top[idx],top[idx-1],'LP concrete')
        for j in range(1,ceil(L/3.218)):
            x=j*3.218;m.bar(p(x,-half+.131,.002),p(x,half-.131,.002),.017,.005,'LP seam')
    # Retain the slab and its roof across the Exchange Square transition,
    # but release the last 850 mm of each guard for the transverse walk.
    railend=L-.85 if key=='LP-EX' else L
    for s in (-1.,1.):
        y=s*(half-.055)
        for z,W,H,k in ((-.223,.138,.492,'LP eaves'),(.102,.146,.216,'LP kerb'),
                         (.235,.079,.063,trim),(1.139,.072,.053,trim),
                         (-.586,.33,.299,'LP concrete')):
            yy=y if z>-.5 else y*.69
            m.bar(p(0,yy,z),p(L if z<0 else railend,yy,z),W,H,k)
        m.pipe(p(0,y-s*.098,.969),p(railend,y-s*.098,.969),.036,trim,8)
        count=max(1,ceil(railend/1.412))
        for j in range(count+1):
            x=j*railend/count
            m.box(p(x,y,.573),(.063,.071,1.144),trim,r)
            m.bar(p(x,y,.89),p(x,y-s*.102,.949),.036,.041,trim)
            if j<count:
                u=x+railend/count-.026
                m.quad(p(x+.026,y,.25),p(u,y,.25),p(u,y,1.136),p(x+.026,y,1.136),'LP glass')
            if roof and j%3==0:
                m.pipe(p(x,y,.11),p(x,y,roof),.072,style,9)
                m.bar(p(x,y,roof-.762),p(x,y*.62,roof-.161),.119,.093,style)
        if roof:
            for q,z,W,H,k in [(1.,roof-.169,.191,.249,style),(1.,roof+.045,.267,.153,'LP eaves'),
                                (.686,roof-.207,.106,.082,'LP lamp')]:
                m.bar(p(0,y*q,z),p(L,y*q,z),W,H,k)
    if roof:
        # Thin bowed roof with five translucent bands and secondary steel ribs.
        def hood(x,y):return p(x,y,roof+.036-.159*(y/half)**2)
        bands=6;num=max(1,ceil(L/2.18))
        for j in range(bands):
            y=(j/bands-.5)*(width+.28);v=((j+1)/bands-.5)*(width+.28)
            m.quad(hood(0,y),hood(L,y),hood(L,v),hood(0,v),'LP shade' if j in (1,4) else 'LP canopy')
            m.bar(hood(.0,y),hood(L,y),.051,.062,trim)
            for k in range(num+1):
                x=k*L/num;m.bar(hood(x,y),hood(x,v),.091,.111,style)
    m.done()

def intermediate(w,out,key,name,a,b,width,n,roof=3.281,level='1F'):
    # A real landing is cut into each long bare flight.
    d,r=span(a,b);mid=(a[2]+b[2])*.5;c=at(a,r,d*.5);half=.79
    p=v3(at(c,r,-half),mid);q=v3(at(c,r,half),mid)
    m=Deck(key+'L',name,mid,roof)
    m.a.append(rect(c,r,-half,-width*.5,half,width*.5))
    m.open(p,r,width+.013,.018);m.open(q,r,width+.013,.018)
    m.build(w,out,level)
    flight(w,out,key+'A',name,a,p,width,n//2,roof,level=level)
    flight(w,out,key+'B',name,q,b,width,n-n//2,roof,level=level)
    return [a,p,q,b]

def badge(m,p,r,h,k,seq,side=1):
    # Folded wayfinding blades, drawn as independent enamel and inlay.
    glyph={'7':'abg','8':'abcdefg','1':'bg','2':'abdec','E':'acdef',
           'F':'acdf','3':'abcge'}
    lines=dict(a=((-.5,1),(.5,1)),b=((.5,1),(.5,0)),c=((- .5,0),(.5,0)),
               d=((- .5,0),(-.5,-1)),e=((- .5,-1),(.5,-1)),f=((- .5,1),(-.5,0)),g=((.5,0),(.5,-1)))
    def u(x,y,z):return v3(at(p,r,x,y),h+z)
    m.box(u(0,0,0),(2.57,.124,.562),k,r)
    m.box(u(0,0,-.258),(2.604,.135,.051),'LP amber',r)
    for x in (-.793,.793):m.bar(u(x,0,.268),u(x,0,.674),.026,.027,'LP rail')
    for direction in (-1,1):
        y=.073*direction
        for i,ch in enumerate(seq):
            x=-(i-(len(seq)-1)/2)*.344*direction
            for letter in glyph[ch]:
                (a,b),(c,d)=lines[letter]
                m.bar(u(x+a*.198,y,b*.179),u(x+c*.198,y,d*.179),.041,.044,'LP opal')
        for z in (-1.,1.):
            m.bar(u(-.921*side,y,.111*z),u(-1.047*side,y,0),.041,.044,'LP opal')
        m.bar(u(-1.059*side,y,0),u(-.679*side,y,0),.041,.045,'LP opal')

def gallery_voids():
    # In P7 metres BEFORE pierR. Called by quays.arcade to cut the actual
    # 1F concrete, crossing tray and primary beams over the stair treads.
    def B(x,y,u,v):return Polygon([(x,y),(u,y),(u,v),(x,v)])
    return union([B(-11.096,-76.135,-5.70,-73.915),B(-11.096,-74.135,-8.804,-68.17),
                  B(98.96,-75.817,111.39,-73.682),B(107.43,-72.37,109.655,-62.154),
                  B(104.86,-64.372,108.887,-62.154)])

def shopping(w,out,line):
    q=Deck('LP-IF','香港站東大堂',LOW,3.13,True)
    centre=Y(-103.,-65.26);y0=Y(-94.,-65.26)
    west=[centre,y0,*line[728778430][5::-1]]
    q.lane(west,4.4)
    q.open(centre,angle,4.44,.265)
    for j in (-76.75,-42.30,-5.55,28.):
        q.open(Y(j,-72.48),angle+pi/2,3.884,2.393)
    hall=line[1374946178][:-1];q.a.append(Polygon(hall))
    q.a.append(zone(Y,82.57,-67.414,87.286,-63.028))
    q.lane([west[-1],Y(88.,-61.)],4.4)
    q.open((-31.691,-102.924),angle+pi/2,6.65,11.)
    q.open(Y(91.,-46.5),angle+pi/2,7.8,3.28)
    east=[Y(98.1,-54.17),line[101959378][0]]
    q.lane(east,4.898);q.open(east[-1],angle,4.96,.4)
    market=line[148554978][0]
    q.lane([line[1229261630][0],market],3.731)
    q.open(market,angle+pi/2,3.873,1.4)
    q.build(w,out)
    spine(w,'Hong Kong Station',west,LOW,4.4,q.h,True)
    m=mesh(w,'Glass lobby • roof coffer, P7 sign')
    for x in (86.,89.7,93.4,97.1,100.8):
        m.bar(v3(Y(x,-64.92),12.934),v3(Y(x,-47.32),12.934),.193,.146,'LP root')
        m.bar(v3(Y(x,-64.92),12.855),v3(Y(x,-47.32),12.855),.105,.019,'LP lamp')
    badge(m,Y(98.45,-54.31),angle+pi/2,LOW+2.497,'LP jade','78')
    m.done()
    route(out,*[v3(a,LOW) for a in west],v3(Y(93.,-54.17),LOW),v3(east[-1],LOW))
    # S=64.34, T=28.68 at the true north edge of EXP. Stop rails exactly
    # here; the court and threshold south of it belong to Exchange Square.
    ex0=at(Y(0.,-120.),angle-.01557,64.276,28.69)
    exEnd=v3(at(Y(0.,-120.),angle-.01557,64.276,27.692),10.858)
    flight(w,out,'LP-EX',IFC,v3(market,LOW),v3(ex0,10.858),3.696,0,3.126)
    route(out,v3(line[1229261630][0],LOW),v3(market,LOW),v3(ex0,10.858),exEnd)
    out['linkJoints']['Exchange']=point(exEnd)
    return east[-1]

def district(w,out,line):
    west=shopping(w,out,line)
    q=Deck('LP-MY',IFC,LOW,3.307)
    q.lane(line[101959378],4.895)
    q.open(west,angle,4.97,.362)
    # North elbow of the bridge across Harbour View. Generic bridge builder
    # keeps the original line south of SHARED_END. No re-built parallel slab.
    end=SHARED_END[1356576713];turn=line[1356576713][-2]
    shaft=[end,turn,*line[311799415][2:0:-1],*line[1481059298][:4]]
    q.lane(shaft[:-1],4.942)
    q.open(end,angle+pi/2,5.469,2.69)
    q.lane(line[311799415][:2],2.756)
    start=v3(line[1356808098][0],4.106)
    run=[]
    for index,(tag,st) in enumerate(((1482884646,1356808098),(1482884647,174870814))):
        head=line[tag][-1];ground=line[st][0 if not index else -1]
        q.lane(line[tag],2.228)
        d,r=span(head,ground);q.open(head,r,2.31,.116)
        path=intermediate(w,out,'LP-ST'+str(st),IFC,v3(ground,4.106),v3(head,LOW),2.14,34)
        out['entries'].append(point(path[0]))
        toe=at(ground,r,.71)
        flat(out,'LP-G'+str(st),IFC,4.106,rect(ground,r,-.07,-1.081,.97,1.081),lvl='G')
        route(out,v3(toe,4.106),*path,v3(line[tag][0],LOW))
        if index==0:run=[*path,v3(line[tag][0],LOW)]
    # The four adjacent stair / escalator axes are surveyed separately.
    # A shared apron avoids the OSM centre lines becoming parallel solid walls.
    origin=(34.95,-141.756);r=.341
    def stair(x,y):return at(origin,r,x,y)
    base=stair(.375,-.996);crown=stair(9.286,-.996)
    q.a.append(Polygon([stair(.375,-5.677),stair(.375,3.685),stair(-4.997,3.685),
                          stair(-6.675,1.49),stair(-5.085,-2.763)]))
    q.open(base,r,9.396,.073)
    q.build(w,out)
    flight(w,out,'LP-GPO',SITE,v3(base,LOW),v3(crown,ROOF),9.362,27,3.326,level='2F')
    m=mesh(w,'General Post Office • stainless divider rails')
    for y in (-3.936,-1.056,.693,2.146):
        def c(x,h):return v3(stair(x,y),LOW+(x-.375)*(ROOF-LOW)/8.911+h)
        for z,t,k in ((.097,.198,'LP eaves'),(1.047,.081,'LP dark')):
            m.bar(c(.375,z),c(9.286,z),.107,t,k)
        for i in range(7):
            x=.375+8.911*i/7;u=.375+8.911*(i+1)/7
            m.quad(c(x,.162),c(u,.162),c(u,1.038),c(x,1.038),'LP glass')
            m.box(c(x,.56),(.071,.065,1.021),'LP rail',r)
    m.done()
    # Split the single structural strip into five interaction lanes so a
    # character cannot pass through a glass divider.
    out['slopes'].pop()
    bounds=(-5.677,-3.936,-1.056,.693,2.146,3.685)
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        y=(a+b)*.5
        incline(out,'LP-GPO'+str(i),SITE,v3(stair(.375,y),LOW),v3(stair(9.286,y),ROOF),b-a-.202,'2F')
    start=stair(.375,-2.496);finish=stair(9.286,-2.496)
    spine(w,'Harbour View',line[101959378],LOW,4.895,q.h)
    spine(w,'Man Yiu crossing',shaft,LOW,4.942,q.h)
    supports(w,out,'Harbour View',[(Y(115.48,-54.44),LOW,angle,4.812),
                                  (Y(138.886,-55.25),LOW,angle,4.812),
                                  (Y(158.7,-51.73),LOW,angle,4.879)])
    out['linkJoints']['HarbourView']=point(v3(end,LOW))
    route(out,v3(west,LOW),*[v3(x,LOW) for x in shaft[:4]])
    return run+[v3(p,LOW) for p in shaft[2:-1]]+[v3(stair(-2.518,-1.128),LOW),
                v3(start,LOW),v3(finish,ROOF)],r,crown

def terraces(w,out,line,lead,r,crown):
    # Non-surveyed section around Central Yards: east and west routes sit
    # outside the laminated tower. The roof is a public terrace at +14.50.
    hl=Deck('LP-CY',SITE,ROOF,3.449)
    start=line[1481059294][0]
    es=[*line[1481059294],line[1356808099][1],
        *[Y(a,b) for a,b in ((240.,23.),(244.8,35.),(249.5,77.),(242.,100.),
                               (219.,117.),(196.,137.),(173.8,157.),
                               (174.82,198.81),(174.82,204.47))]]
    padding=at(crown,r,4.387)
    hl.a.append(rect(crown,r,0.,-4.681,4.389,4.681))
    hl.lane([padding,start,es[1]],5.386)
    hl.lane(es,5.386)
    hl.open(crown,r,9.408,.132)
    lowHead=Y(149.4,52.8);mid=Y(168.,143.);sg=Y(147.35,149.078)
    west=[lowHead,Y(149.4,99.),Y(168.,115.),mid,es[-3]]
    hl.lane(west,4.157)
    hl.lane([sg,line[447244198][0],mid],3.608)
    hl.open(lowHead,angle+pi/2,4.231,.235)
    hl.open(sg,angle,2.321,.29)
    branch=line[1356808099][-1];turn=es[-1]
    rd=span(turn,branch)[1]
    hl.open(turn,rd,5.308,.851)
    hl.build(w,out,'2F')
    spine(w,'Central Yards east gallery',es,ROOF,5.386,hl.h)
    spine(w,'Sky garden west return',west,ROOF,4.157,hl.h)
    spans=[(183.,-36.5,.976,5.28),(195.,-19.1,.976,5.28),
           (228.6,18.39,.341,5.28),(241.37,26.41,1.19,5.28),
           (149.4,54.,pi/2,4.),(149.4,76.8,pi/2,4.),(149.4,98.66,pi/2,4.),
           (174.82,201.2,pi/2,5.2)]
    supports(w,out,'Garden deck',[(Y(a,b),ROOF,angle+t,width) for a,b,t,width in spans])
    # Covered IFC crossing remains in yards.link_to_pier. Its three spans
    # already carry deck, glazing, columns and luminaires. Add walk data only.
    ifca=Y(107.48,38.3);ifcb=Y(117.,38.3);ifcc=Y(146.18,38.3);ifcd=Y(147.24,38.3)
    flat(out,'LP-FM',IFC,11.012,zone(Y,107.48,35.652,117.,40.948))
    incline(out,'LP-FMX',IFC,v3(ifcb,11.012),v3(ifcc,10.819),5.31)
    pad=Deck('LP-FM2',SITE,10.819,3.266)
    pad.a.append(zone(Y,146.18,35.495,151.702,41.105))
    pad.ext.append(zone(Y,146.,35.48,147.24,41.122))
    pad.notches.append(zone(Y,145.93,35.27,147.266,41.216))
    pad.open(Y(149.4,41.105),angle+pi/2,3.764,.148)
    pad.build(w,out)
    foot=Y(149.4,41.105)
    toRoof=intermediate(w,out,'LP-FMS',SITE,v3(foot,10.819),v3(lowHead,ROOF),3.618,22,3.236,'2F')
    route(out,v3(ifca,11.012),v3(ifcb,11.012),v3(ifcc,10.819),v3(Y(149.4,38.3),10.819),
          *toRoof,*[v3(p,ROOF) for p in west[1:]])
    out['linkJoints']['IFC east']=[point(v3(ifca,11.012)),point(v3(ifcd,10.819))]
    # OSM 447244199 winds at the plinth. The 14.50 garden sits higher than
    # that temporary structure. A second flight clears the shopfronts.
    sa=Y(147.35,151.828);sb=Y(138.677,151.828);sc=Y(138.677,149.078)
    core=Deck('LP-447L',SITE,9.31,3.109)
    core.a.append(zone(Y,136.053,147.959,138.677,152.947))
    for p in (sb,sc):core.open(p,angle,2.268,.054)
    core.build(w,out)
    flight(w,out,'LP-447A',SITE,v3(sa,4.115),v3(sb,9.31),2.201,30,3.108)
    flight(w,out,'LP-447B',SITE,v3(sc,9.31),v3(sg,ROOF),2.201,30,3.135,level='2F')
    flat(out,'LP-447G',SITE,4.115,zone(Y,147.28,150.61,148.32,153.27),lvl='G')
    out['entries'].append(point(v3(sa,4.115)))
    route(out,v3(Y(148.01,151.828),4.115),v3(sa,4.115),v3(sb,9.31),v3(Y(137.563,151.828),9.31),
          v3(Y(137.563,149.078),9.31),v3(sc,9.31),v3(sg,ROOF),v3(line[447244198][0],ROOF),v3(mid,ROOF))
    supports(w,out,'West stair',[(Y(137.674,150.369),9.31,angle,4.8)])
    # Return to the measured seaward crossing, not a second approximate one.
    back=intermediate(w,out,'LP-YR',SITE,v3(turn,ROOF),v3(branch,10.597),5.134,24,3.352,'2F')
    mars=line[1481059299][-1]
    flight(w,out,'LP-MK',BAY,v3(branch,10.597),v3(mars,GALLERY),5.122,0,3.334)
    supports(w,out,'Man Kwong',[(Y(a,b),z,angle+1.699,5.122) for a,b,z in
                      ((171.61,220.0,10.55),(169.8,234.3,9.855),(165.47,265.81,8.348))])
    m=mesh(w,'Terrace directional signs')
    for p,t in [(es[1],angle+2.1),(Y(247.28,56.68),angle),(Y(174.82,201.38),angle)]:
        badge(m,p,t,ROOF+2.794,'LP jade','78')
    m.done()
    out['linkJoints']['Man Kwong']=point(v3(mars,GALLERY))
    out['yardsAlignment']=[point(v3(p,ROOF)) for p in es]
    return lead+[v3(p,ROOF) for p in es[:-1]]+back+[v3(mars,GALLERY)]

def transfer(w,out):
    from shapely.affinity import affine_transform
    # Transform precisely the void used by quays, including the three headers.
    t=cos(pierR);s=sin(pierR);x,y=P(0,0)
    void=affine_transform(gallery_voids(),[t,-s,s,t,x,y])
    bound=zone(P,-14.25,-77.64,111.79,-60.29).difference(void)
    shafts=[Point(P(-13.236+i*7.283,-69.11)).buffer(.375,quad_segs=5) for i in range(18)]
    # Keep out of the inter-storey glazing on the pier side and the street
    # side. Portal widths match the facade bay exclusions in quays.arcade.
    for x0,x1,y0,y1 in ((-14.25,-6.39,-60.893,-60.28),(6.39,91.86,-60.893,-60.28),
                        (104.51,111.79,-60.893,-60.28),(-14.25,22.485,-77.7,-76.92),
                        (27.81,111.79,-77.7,-76.92)):
        shafts.append(zone(P,x0,y0,x1,y1))
    flat(out,'LP-GA',BAY,GALLERY,bound,shafts)
    gaps=union([gate(P(x,y),pierR,2.293,.089)
                for x,y in ((-5.7,-75.025),(98.96,-74.749),(104.86,-63.263))])
    m=mesh(w,'Galleria • cut slab trimming and handrails')
    for e in S.get_parts(void.boundary.difference(gaps)):
        if e.geom_type!='LineString':continue
        q=list(e.coords)
        for a,b in zip(q,q[1:]):_facade(m,a,b,GALLERY,0)
    # Expansion plate across the small mismatch between the OSM landing and
    # the surveyed building line. Neither centre line is shifted.
    m.box(v3(P(25.128,-77.466),GALLERY-.023),(5.201,1.057,.063),'LP rail',pierR)
    for x,dir in ((5.2,1),(25.124,-1),(98.,1)):
        badge(m,P(x,-63.98 if dir>0 else -74.134),pierR,10.896,'LP jade',
              ('8' if x>60 else '7') if dir==1 else '1F',dir)
        for dx in (-.793,.793):
            k=P(x+dx,-63.98 if dir>0 else -74.134)
            m.bar(v3(k,11.562),v3(k,12.685),.028,.028,'LP rail')
    m.done()
    # Both compact stairs are housed inside the transfer building. Keep
    # the 4.11 mPD landing clear of the physical shop walls and their returns.
    def A(x,y,z):return v3(P(x,y),z)
    def S1(k,z,box,head,turn,exit1,foot,n1,n2,entry,via):
        mid=Deck(k+'L',BAY,z,0.)
        mid.a.append(zone(P,*box))
        mid.open(turn,pierR,2.226,.063);mid.open(exit1,pierR+pi/2,2.229,.063)
        mid.build(w,out)
        flight(w,out,k+'A',BAY,head,turn,2.071,n1)
        flight(w,out,k+'B',BAY,exit1,foot,2.071,n2)
        route(out,entry,foot,exit1,via,turn,head)
        out['entries'].append(point(entry))
    S1('LP-W7',6.565,(-11.051,-76.103,-8.837,-73.918),
        A(-5.70,-75.025,GALLERY),A(-8.837,-75.025,6.565),
        A(-9.95,-73.918,6.565),A(-9.95,-68.17,4.11),9,15,A(-9.95,-67.39,4.11),A(-9.95,-75.025,6.565))
    S1('LP-E8',6.749,(107.441,-64.363,109.625,-62.163),
        A(104.86,-63.263,GALLERY),A(107.441,-63.263,6.749),
        A(108.535,-64.363,6.749),A(108.535,-72.37,4.11),8,16,A(108.535,-72.969,4.11),A(108.535,-63.263,6.749))
    straight=intermediate(w,out,'LP-X8',BAY,A(98.96,-74.749,GALLERY),A(111.39,-74.749,4.11),1.991,24,0.)
    route(out,*straight,A(112.2,-74.749,4.11))
    out['entries'].append(point(A(112.2,-74.749,4.11)))
    flat(out,'LP-AG',BAY,4.11,union([zone(P,-11.02,-68.25,-8.83,-66.973),
               zone(P,107.44,-73.29,109.64,-72.26),zone(P,111.29,-75.81,112.39,-73.68)]),lvl='G')
    # Column-free diagonal circulation along the two public alleys. The
    # four short necks meet the outer end of the stair rail rather than
    # placing a transverse rail across the stair.
    route(out,A(-5.57,-75.025,GALLERY),A(-4.,-75.025,GALLERY),A(25.128,-75.025,GALLERY))
    route(out,A(25.128,-75.025,GALLERY),A(96.67,-74.749,GALLERY),A(98.79,-74.749,GALLERY))
    route(out,A(104.822,-63.263,GALLERY),A(98.,-63.263,GALLERY),A(5.2,-63.263,GALLERY))

def piers(w,out,line,lead):
    def A(x,y,z=GALLERY):return v3(P(x,y),z)
    # Three parallel OSM centre lines share one spanning deck with no
    # fence at the throat. The clock chamber is retained in the centre.
    # The last metre divides at the clock chamber. The single approach
    # slab remains structurally intact, with its full-width lower beam and
    # guard. Only the two actual side doors continue beyond the split.
    y0=-60.485;fork=-40.911;end=-39.749
    def deck(x,y):return A(x,y,GALLERY+(PORT-GALLERY)*(y-y0)/(end-y0))
    flight(w,out,'LP-7',BAY,deck(0.,y0),deck(0.,end),12.653,0,3.193,register=False)
    incline(out,'LP-7',BAY,deck(0.,y0),deck(0.,fork),12.415)
    for side,key in ((-1,'LP-7WD'),(1,'LP-7ED')):
        incline(out,key,BAY,deck(5.2*side,fork-.31),deck(5.2*side,end),1.979)
    badgeMesh=mesh(w,'Pier 7 • weather seals, clock chamber guard and lighting')
    for y in (-58.3,-55.7,-53.1,-50.5,-47.9,-45.3,-42.7):
        z=GALLERY+(PORT-GALLERY)*(y+60.485)/20.736
        badgeMesh.box(A(0,y,z+2.961),(12.587,.147,.158),'LP jade',pierR)
        for x in (-4.837,0.,4.837):
            badgeMesh.box(A(x,y,z+2.851),(1.826,.127,.087),'LP opal',pierR)
    _facade(badgeMesh,P(-3.982,-39.991),P(3.982,-39.991),PORT,0)
    badgeMesh.done()
    tap=[]
    for side in (-1,1):
        s=5.2*side
        a=A(s,-60.485);b=A(s,-39.749,PORT);c=A(s,-35.693,PORT)
        # The existing pier has a central stair void and ticket barriers.
        # Hand over before the first lobby column. There is no new navigation
        # surface in the paid area or on either side of either gate bank.
        throat=zone(P,s-1.046,-40.079,s+1.046,-34.009)
        flat(out,'LP-7W' if side<0 else 'LP-7E',BAY,PORT,throat)
        tap.append(point(c))
        first=[A(25.128,-74.741),A(s,-74.741),A(s,-62.954)]
        if side>0:
            route(out,*lead,*first,a,b,c,A(s,-34.433,PORT))
        else:route(out,*first,a,b,c,A(s,-34.433,PORT))
    out['linkJoints']['P7']=tap
    # Pier 8 is an enclosed museum. Stop at its public portico beneath the
    # real projecting canopy. Do not treat the museum glazing as an opening.
    flight(w,out,'LP-8','香港海事博物館',A(98.159,-60.484),A(98.159,-44.879,7.812),
           11.686,0,3.234)
    vestibule=Deck('LP-8T','八號碼頭 • 海事博物館',7.812,0)
    vestibule.a.append(zone(P,92.316,-44.879,104.002,-42.199))
    vestibule.open(P(98.159,-44.879),pierR+pi/2,11.72,.07)
    vestibule.build(w,out)
    route(out,A(25.128,-74.741),A(25.128,-63.152),A(98.159,-63.152),
          A(98.159,-60.484),A(98.159,-44.879,7.812),A(98.159,-43.531,7.812))
    out['linkJoints']['P8']=point(A(98.159,-43.531,7.812))
    # Short transfer spans are supported at the porticoes, leaving the
    # promenades at grade free of columns in the pedestrian centre lines.
    m=mesh(w,'Ferry terminal • end diaphragms and bearings')
    for x,r,top in [(0.,6.327,PORT),(98.159,5.843,7.812)]:
        y=-42.417 if x==0 else -44.048
        m.box(A(x,y,top-.784),(r*2,.726,.597),'LP concrete',pierR)
        for k in (-1,1):
            j=x+k*(r-.76)
            m.pipe(A(j,y,3.983),A(j,y,top-1.021),.296,'LP liner',14,.312)
            m.pipe(A(j,y,top-1.638),A(j,y,top-1.02),.319,'LP concrete',14,.596)
            out['linkColumns'].append([*point(P(j,y)),.361])
    m.done()

def audit_links(pack,out,paths=None):
    """Test swept centre and shoulders against real indexed triangles.

    The same check can be repeated on quays, survey and interior Packs
    before serialisation. Floor probes are separate so crossing a wall
    cannot pass simply because a walkable polygon exists on both sides.
    """
    import numpy as np
    rows=out['paths'] if paths is None else paths
    check=[];ray=[];origin=[];ids=[]
    for i,path in enumerate(rows):
        for j,(a,b) in enumerate(zip(path,path[1:])):
            d,r=span(a,b)
            if d<.012:continue
            for h,side in ((.358,0.),(1.054,-.188),(1.054,.188),(1.918,0.)):
                start=v3(at(a,r,0,side),a[2]+h)
                origin.append(start);ray.append([q-p for p,q in zip(a,b)])
                ids.append((i,j,h,side))
    if not ids:return {'segments':0,'hits':[]}
    o=np.array(origin);v=np.array(ray);lo=np.minimum(o,o+v);hi=np.maximum(o,o+v)
    for obj in pack.json:
        test=np.flatnonzero(((lo<obj['max'])&(hi>obj['min'])).all(axis=1))
        if not len(test):continue
        n=obj['nv'];m=obj['nf'];offset=obj['off']
        pts=np.frombuffer(pack.dat,'<f4',n*3,offset).reshape(-1,3).astype(np.float64)+obj['o']
        f=np.frombuffer(pack.dat,'<u2' if n<65536 else '<u4',m*3,offset+n*12).reshape(-1,3)
        tri=pts[f];mn=tri.min(axis=1);mx=tri.max(axis=1)
        for k in test:
            sel=((mn<=hi[k])&(mx>=lo[k])).all(axis=1)
            if not sel.any():continue
            a,b,c=tri[sel].transpose((1,0,2));e=b-a;g=c-a
            p=np.cross(v[k],g);s=o[k]-a;q=np.cross(s,e)
            det=(e*p).sum(axis=1);valid=np.abs(det)>1.e-10
            scale=np.divide(1.,det,out=np.zeros_like(det),where=valid)
            u=(s*p).sum(axis=1)*scale;t=(v[k]*q).sum(axis=1)*scale;d=(g*q).sum(axis=1)*scale
            keep=valid&(u>=0)&(t>=0)&(u+t<=1)&(d>=0)&(d<=1)
            if keep.any():
                i,j,h,side=ids[k]
                check.append(dict(path=i,leg=j,node=obj['name'],h=h,side=side,
                                  at=point(o[k]+v[k]*d[keep].min())))
                if len(check)>=96:break
        if len(check)>=96:break
    return {'rays':len(ids),'hits':check}

def furnish_links(w,out):
    for k in ('floors','slopes','lifts','entries','paths','linkColumns'):out.setdefault(k,[])
    out.setdefault('linkJoints',{})
    start=len(out['paths']);before=w.nf
    selection=EXCLUDED|set(SHARED_END)
    line={int(q['id']):[tuple(qp) for qp in q['p']] for q in read('routes') if int(q['id']) in selection}
    missing=selection-set(line)
    if missing:raise KeyError('Missing pier routes '+str(sorted(missing)))
    lead,r,crown=district(w,out,line)
    path=terraces(w,out,line,lead,r,crown)
    transfer(w,out)
    piers(w,out,line,path)
    # Regression legs at all shared shoulders, including the egress from
    # older occupied spaces, without replacing those surfaces in this pack.
    for x,y in ((-76.75,-69.217),(-42.30,-70.372),(-5.55,-70.54),(28.,-70.704)):
        route(out,v3(Y(x,y-2.061),LOW),v3(Y(x,y),LOW),v3(Y(x+1.733,y),LOW))
    route(out,v3(Y(94.016,-46.98),LOW),v3((-31.691,-102.924),LOW),v3(Y(94.037,-54.17),LOW))
    route(out,v3(line[311799415][-1],LOW),v3(line[311799415][1],LOW))
    out['linkSources']=sorted(EXCLUDED)
    out['linkQA']=audit_links(w,out,out['paths'][start:])
    out['linkQA']['firstPath']=start
    print('PIER LINKS',w.nf-before,'triangles,',len(out['linkQA']['hits']),'potential crossings',
          out['linkQA']['hits'][:3],flush=True)
    return w.nf-before
