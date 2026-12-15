from studio import *
from piers import cjk
# X forward. Right hand drive. All lengths in metres.
R=.311; ax1=1.339;ax2=-1.34
profile=[(-2.306,.693,.765),(-2.288,.737,.831),(-2.195,.801,.883),(-1.67,.844,.904),(-1.36,.848,.922),(-1.18,.847,.947),(-.64,.842,.94),(.18,.84,.926),(.955,.838,.903),(1.32,.845,.87),(1.74,.838,.826),(2.185,.798,.771),(2.29,.742,.72)]
def interp(x,segment=profile):
    if x<=segment[0][0]:return segment[0][1:]
    for a,b in zip(segment,segment[1:]):
        if x<=b[0]:
            t=(x-a[0])/(b[0]-a[0]);return [u*(1-t)+t*v for u,v in zip(a[1:],b[1:])]
    return segment[-1][1:]
def road(x):return interp(x)[1]
def width(x,z):
    b,h=interp(x)
    return b + interp(z,[(0,-.105),(.164,-.072),(.215,-.034),(.286,-.013),(.441,-.003),(.64,.002),(h-.058,-.003),(h-.019,-.018),(h,-.047)])[0]
def bottom(x):
    u=min(abs(x-ax1),abs(x-ax2))
    if u<=.35:return .332+sqrt(max(.35**2-u*u,0))
    if u<.376:return .332-(u-.35)*4.8
    return .191+max(0,abs(x)-1.79)*.128
def patch(m,rows,k,wrap=False,smooth=True):
    w=len(rows[0]);faces=[]
    for j in range(len(rows)-1):
        for i in range(w if wrap else w-1):
            a=j*w+i;b=j*w+(i+1)%w;faces.append((a,b,b+w,a+w))
    m.add([v for a in rows for v in a],faces,k,smooth)
def skin(m,sign,x1,x2,top,bot,fill='Red'):
    cuts=[x1,x2]+[p[0] for p in profile if x1<p[0]<x2]
    for base in [ax1,ax2]:
        cuts+=[base+.35*cos(t*pi/34) for t in range(35) if x1<base+.35*cos(t*pi/34)<x2]
        cuts+=[base+j for j in [-.376,.376] if x1<base+j<x2]
    xs=sorted(set(round(x,6) for x in cuts+[x1+(x2-x1)*i/18 for i in range(19)]))
    def points(x):
        l=bot(x);h=top(x)
        pts=[l,l+.015,l+(h-l)*.31,l+(h-l)*.61,h-.061,h-.025,h]
        a=[(x,sign*width(x,z),z) for z in pts]
        return a+[(x,sign*(width(x,h)-.043),h-.01),(x,sign*(width(x,l)-.043),l+.008)]
    rows=[points(x) for x in xs];patch(m,rows,fill,True)
    for j in [0,-1]:m.add(rows[j],[range(len(rows[j]))],fill)
def tire(x,y,sign,label,r=R,half=.095):
    m=Mesh(label);Y=y;z=r
    def surf(rad,p,k):
        m.tube((x,y+sign*p,z),(x,y+sign*(p+.008),z),r*rad,k,44)
    def ring(rad,p,th,k):
        m.ring((x,y+sign*p,z),(0,1,0),r*rad,th,k,56,8)
    rows=[]
    for a in range(65):
        t=tau*a/64
        prof=[(-1,.587),(-1.01,.788),(-.98,.863),(-.87,.948),(-.74,.989),(-.58,1),(.58,1),(.74,.989),(.87,.948),(.98,.863),(1.02,.78),(.945,.56),(-.83,.54)]
        rows.append([(x+d*r*cos(t),y+sign*b*half,z+d*r*sin(t)) for b,d in prof])
    patch(m,rows,'Rubber',True)
    for f in [-.5,-.18,.18,.5]:ring(.993,f*half,.0031,'Black')
    for a in range(48):
        t=tau*a/48
        for s in [-1,1]:
            m.box((x+r*.985*cos(t),y+half*.615*s,z+r*.985*sin(t)),(.008,.7*half,.008),'Tread',(0,-t,.11*s))
    m.tube((x,y-.071,z),(x,y+.071,z),r*.572,'Graphite',40)
    surf(.5,half*.78,'Seal');surf(.364,half*.818,'Steel')
    ring(.598,half*.947,.009,'Chrome');ring(.63,half*.956,.007,'Seal');ring(.82,half*1.006,.002,'Tread')
    for i in range(6):
        t=tau*i/6+.05;q=r*.393
        m.box((x+q*cos(t),y+sign*(half*.938),z+q*sin(t)),(r*.379,.023,.088),'Silver',(0,-t,0))
        a=t+pi/6;b=r*.185
        m.tube((x+b*cos(a),y+sign*half,z+b*sin(a)),(x+b*cos(a),y+sign*(half+.012),z+b*sin(a)),.0115,'Chrome',6)
    surf(.236,half*.944,'Rim');surf(.114,half*1.027,'Chrome')
    ring(.514,half*.924,.014,'Silver');ring(.566,half*.925,.009,'Rim')
    return m.finish(.0014,pivot=(x,y,r))
def label3(name,word,pos,height,k,yaw=0,typ=None,thick=.001):
    return text3(name,word,pos,height,k,(pi*.5,0,yaw),typ,thick)
def build():
    clean()
    body=Mesh('Coachwork');edge=Mesh('Body_Mouldings');pillars=Mesh('Silver_Roof_Pillars');trim=Mesh('Window_Seals')
    glass=Mesh('Cabin_Glazing');dash=Mesh('Right_Hand_Drive');cush=Mesh('Seat_Leather')
    f=Mesh('Front_Grille');l=Mesh('Dual_Lamps');c=Mesh('Taxi_Sign');base=Mesh('Undertray')
    body.box((0,0,.191),(3.93,1.38,.093),'Graphite')
    base.box((-.04,0,.283),(2.32,1.51,.104),'Seal')
    for x in [ax1,ax2]:
        base.tube((x,-.696,.304),(x,.696,.304),.052,'Black')
    base.tube((-2.29,-.535,.193),(-1.44,-.535,.193),.033,'Steel');base.tube((-2.292,-.535,.193),(-2.27,-.535,.193),.026,'Black')
    for sign in (-1,1):
        for a,b in [(-2.306,-1.034),(.916,2.29)]:skin(body,sign,a,b,road,bottom)
        for x in (ax1,ax2):
            lip=[(x+.352*cos(i*pi/36),sign*(width(x,.512)+.002),.332+.352*sin(i*pi/36)) for i in range(37)]
            edge.path(lip,.009,'RedDark',8)
            patch(base,[[(xx,y,z),(xx,y-sign*.26,z-.004)] for xx,y,z in lip],'Black')
        for cx in [-1.91,1.907]:
            edge.box((cx,sign*.815,.437),(.394,.014,.024),'RedDark')
        edge.box((-.006,sign*.793,.189),(1.94,.07,.047),'Red')
        for xx in [-1.704,1.007]:base.box((xx,sign*.715,.192),(.017,.21,.196),'Rubber',(0,-.06,0))
        for x in [-.099]:
            pillars.box((x,sign*.754,1.177),(.104,.066,.558),'PaintedSilver',(sign*.172,-.041,0))
        # A and C pillars are closed swept sections
        for a,b,r in [((.958,sign*.782,.892),(.39,sign*.672,1.448),.048),((-1.4,sign*.773,.92),(-.946,sign*.674,1.461),.073)]:
            pillars.tube(a,b,r,'PaintedSilver',16,r*.86)
        panel=[(-1.432,sign*.779,.923),(-1.054,sign*.779,.938),(-.755,sign*.676,1.451),(-.987,sign*.676,1.448)]
        pillars.add(panel,[(0,1,2,3)],'PaintedSilver')
        pillars.path([(-1.43,sign*.776,.931),(-1.058,sign*.78,.948),(-.099,sign*.795,.928),(.981,sign*.774,.898)],.014,'Chrome',10)
        trim.path([(-1.23,sign*.719,1.223),(-1.052,sign*.674,1.424),(-.935,sign*.669,1.47),(-.38,sign*.663,1.497),(.327,sign*.675,1.472),(.443,sign*.691,1.411)],.023,'PaintedSilver',10)
    # Bonnet, boot and domed silver roof
    for x1,x2 in [(-2.306,-1.38),(.946,2.29)]:
        rows=[]
        for j in range(30):
            x=x1+j*(x2-x1)/29;h=road(x);w=width(x,h)
            rows.append([(x,t*w,h+.025*(1-t*t)+.007*exp(-((abs(t)-.78)*27)**2)) for t in [(i-12)/12 for i in range(25)]])
        patch(body,rows,'Red')
        for i in (2,22):edge.path([row[i] for row in rows],.0033,'RedDark',6)
    rows=[]
    for j in range(21):
        t=j/20;x=-1.013+1.458*t;w=.671-.016*(2*t-1)**4
        rows.append([(x,q*w,1.473-.033*(2*t-1)**4+.041*(1-q*q)) for q in [i/12 for i in range(-12,13)]])
    patch(pillars,rows,'PaintedSilver')
    for i in (0,20):trim.path(rows[i],.018,'PaintedSilver')
    for i in (0,24):trim.path([r[i] for r in rows],.019,'PaintedSilver')
    for x0,x1,z0,z1,sign in [(.988,.406,.91,1.443,1),(-1.419,-.974,.95,1.447,-1)]:
        rows=[]
        for j in range(13):
            t=j/12;x=x0+(x1-x0)*t;w=(.759-.097*t)
            rows.append([(x+sign*.061*(1-q*q),w*q,z0+(z1-z0)*t+.026*(1-q*q)) for q in [i/13 for i in range(-13,14)]])
        patch(glass,rows,'Clear')
        for i in [0,12]:trim.path(rows[i],.017,'Seal')
        for i in (0,26):trim.path([r[i] for r in rows],.014,'Seal')
        if sign<0:
            for j in range(2,11):trim.path(rows[j],.0012,'Copper',6)
        else:
            for a in [-.692,-.021]:
                trim.tube((1.028,a,.946),(.987,a+.367,.997),.007,'Graphite',8)
                trim.tube((.996,a+.108,.98),(.99,a+.61,1.012),.0082,'Black',8)
