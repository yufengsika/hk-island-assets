"""Central, living street plantings. Metres, Z up, original survey transforms.
Every crown is a branched mesh. Palm pinnae follow the curved rachis and all
individual hedge sprays start at soil level. No camera-facing geometry.
"""
from avenue import *
from random import Random

G='13 行道樹 / Planting'
GOLD=2.399963229728653
TAU=2*pi
TARGET=2_120_000
# Distinct, stable keys: native.py shares its material registry with the entire city.
def paint(suffix,colour,rough=.61,category='leaf'):
    key='HKF_'+suffix
    table([(key,colour,rough,.006,0.,1.,category)])
    return key

leaf=tuple(paint('Leaf%02d'%i,v,.71-.019*i) for i,v in enumerate([
    '193c29','234c29','315a2c','406c31','4f7935','628b38',
    '73973d','88a645','a4b94d','bdc960']))
fern=tuple(paint('Fern%02d'%i,v,.67-.017*i) for i,v in enumerate([
    '18392d','1c4b34','255e3a','337340','448443','559148',
    '6ca04d','87ae52','a4bf5d','bdcd6f']))
bark=tuple(paint('Bark%02d'%i,v,.88,'bark') for i,v in enumerate([
    '493c2e','594837','655340','75644d','817058','95816a']))
tissue=tuple(paint('Sheath%02d'%i,v,.71,'bark') for i,v in enumerate([
    '665536','787041','848648','829847','a9aa5b']))
coral=tuple(paint('Flower%02d'%i,v,.57) for i,v in enumerate([
    'b52f26','d83e2b','ea5737','f97e48','ffb057','f4c45c','f7df9c','f1e6b8']))

def pol(a,w,h=0.):
    return (cos(a)*w,sin(a)*w,h)
def lift(q,z):
    return q[0],q[1],q[2]+z
def blend(a,b,t):
    return (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2]))
def onpath(p,t):
    k=max(0.,min(1.,t))*(len(p)-1)
    j=min(int(k),len(p)-2)
    return blend(p[j],p[j+1],k-j)
def plus(a,b,s):
    return a[0]+b[0]*s,a[1]+b[1]*s,a[2]+b[2]*s
def tone(t):
    return max(0,min(9,int(t)))
def triangle_count(m):
    return len(m.f)+sum(len(c[1]) for c in m.chunks)
def flush(m):
    if len(m.v)>9300:m.chunksubmit()

def sweep(m,p,r,n,colour,phase=0.,groove=0.,ends=False):
    """Parallel-transported rings. Weld each bend and taper to a smaller tip."""
    pts=[];faces=[];col=[]
    axis=None
    for j,q in enumerate(p):
        tangent=unit(p[max(j-1,0)],p[min(j+1,len(p)-1)])
        if axis is None:
            axis=norm(cross((0.,0.,1.) if abs(tangent[2])<.91 else (0.,1.,0.),tangent))
        side=norm(cross(tangent,axis))
        axis=cross(side,tangent)
        for i in range(n):
            a=phase+TAU*i/n
            rr=r[j]*(1.+groove*(.47*sin(5*a+.25*j)+.3*sin(3*a-.185*j)+.23*cos(7*a)))
            pts.append(plus(plus(q,axis,rr*cos(a)),side,rr*sin(a)))
            if not j:continue
            b=(j-1)*n+i;c=(j-1)*n+(i+1)%n
            faces.extend(((b,c,b+n),(c,c+n,b+n)))
            k=colour if isinstance(colour,str) else colour[j-1]
            col.extend((k,k))
    if ends:
        b=len(pts)-n
        for i in range(1,n-1):
            faces.append((b,b+i,b+i+1))
            col.append(colour if isinstance(colour,str) else colour[-1])
    m.add(pts,faces,col)

def shoot(m,p,q,r,k):
    """One small tapered, three-sided woody shoot, no cylinder cap disks."""
    d=unit(p,q)
    u=norm(cross((0.,1.,0.) if abs(d[2])>.94 else (0.,0.,1.),d))
    v=cross(d,u)
    m.add([plus(p,u,r),plus(plus(p,u,-.5*r),v,.866*r),
           plus(plus(p,u,-.5*r),v,-.866*r),q],
          [(0,1,3),(1,2,3),(2,0,3)],k)

def blade(m,p,a,L,width,rise,curl,tilt,k,quality,turn=0.):
    """Creased lamina. Alternate simple leaves inside and fully folded outer fans."""
    f=(cos(a),sin(a),0.)
    b=(-f[1],f[0],tilt)
    end=plus(plus(lift(p,rise),f,L),b,turn*width)
    mid=plus(plus(lift(p,.48*rise+curl),f,.46*L),b,turn*width*.19)
    side=plus(mid,b,-width)
    other=plus(plus(mid,b,.91*width),f,L*.065)
    if quality==2:
        m.quad(p,side,end,other,k)
    elif quality==3:
        # Rounded shoulder and a long, slightly displaced tip.
        back=plus(blend(p,mid,.54),b,-.73*width)
        m.add((p,back,plus(side,f,.155*L),end,other),
              ((0,1,4),(1,2,4),(2,3,4)),k)
    elif quality==4:
        rib=lift(mid,width*.295)
        m.add((p,side,rib,other,end),((0,1,2),(0,2,3),(1,4,2),(2,4,3)),k)
    else:
        rib=lift(mid,width*.276)
        shoulder=lift(blend(mid,end,.524),curl*.115)
        m.add((p,side,rib,other,plus(shoulder,b,-.645*width),
               plus(shoulder,b,.625*width),end),
              ((0,1,2),(0,2,3),(1,4,2),(2,5,3),(2,4,6),(2,6,5)),k)

def roots(m,o,stem,r,a,rng,small=False):
    u=rng.uniform
    N=5 if small else 8
    for i in range(N):
        b=a+TAU*i/N+u(-.19,.19)
        sz=r*u(1.22,1.54) if small else r*u(2.24,3.57)
        p=add(stem,pol(b,r*.43,u(.14,.26)))
        q=add(o,pol(b,r*1.1,u(.06,.156)))
        end=add(o,pol(b+u(-.26,.27),sz,-.036))
        sweep(m,[p,q,end],[.41*r,.34*r,.112*r],5,bark[1],a,.09)

def shade_tree(m,x,y,z,h,r,near,budget=21800,rng=None):
    rng=rng or Random(20377)
    u=rng.uniform;a=u(-pi,pi);o=(x,y,z);start_faces=triangle_count(m)
    dbh=min(.177,max(.109,h*.0142+r*.0067))
    lean=u(.14,.49);wind=u(.15,.38);crown=rng.choice((leaf,leaf,fern))
    small=not near and z<.001
    # Buttress flares, shallow S-bend and the narrowing leader are one surface.
    heights=[-.068,.065,.23,.46,h*.169,h*.287,h*.376,h*.478,
             h*.59,h*.687,h*.776,h*.87,h*.942]
    def core(t):
        drift=pol(a,lean*t+.112*sin(2.42*pi*t),h*t)
        return add(add(o,drift),pol(a+1.43,.104*sin(3.8*pi*t)+wind*t*t))
    leader=[core(q/h) for q in heights]
    ratios=(1.41,1.28,1.109,1.054,1.,.93,.79,.676,.537,.429,.31,.207,.064)
    trunk=rng.choice([2,2,3])
    sweep(m,leader,[dbh*k for k in ratios],16 if near else 13,
          [bark[trunk-1] if j<2 else bark[trunk] for j in range(12)],a,.112,True)
    roots(m,o,leader[2],dbh,a,rng,small)
    # No detached leaf clouds: woody laterals support fans of terminal shoots.
    sprays=[]
    total=11 if budget>=19100 else 9
    for j in range(total):
        t=(j+.36)/total
        b=a+j*GOLD+u(-.225,.225)
        anchor=onpath(leader,(4.87+5.27*t)/12)
        height=h*(.469+.401*t+u(-.031,.031))
        length=r*(.633+.102*sin(pi*t)-.31*t*t)*u(.918,1.064)
        kink=u(-1,1)
        tip=add(core(height/h),pol(b,length))
        elbow=add(blend(anchor,tip,.356),pol(b+pi*.5,.37*kink,.095+h*.022))
        shoulder=add(blend(anchor,tip,.687),pol(b+pi*.5,.16*kink,-.059+h*.009))
        path=[anchor,elbow,shoulder,tip]
        rb=dbh*(.673-.384*t)*u(.891,1.07)
        sweep(m,path,[rb,rb*.84,rb*.58,rb*.25],8 if near else 7,bark[trunk],b,.074,True)
        for s in range(6):
            sign=1 if s%2 else -1
            stage=s//2
            so=onpath(path,(.342,.64,.991)[stage])
            d=b+sign*((1.26,.937,.444)[stage]+u(-.286,.232))
            step=r*(.273-.049*stage)*u(.84,1.225)
            rise=(-.036+.026*stage+.024*sign)*h+u(.036,.577)
            if stage==0:rise+=.036*h
            bud=add(so,pol(d,step,rise))
            kink2=add(blend(so,bud,.58),pol(d+sign*1.2,u(.063,.161),u(.049,.209)))
            sr=rb*(.429-.062*stage)
            sweep(m,[so,kink2,bud],[sr,sr*.62,.009],5,bark[trunk-1],d,.036,True)
            sprays.append((bud,kink2,d,t,stage))
        flush(m)
    # The upright leader has a small tuft of new growth above the main crown.
    for j in range(5):
        b=a+GOLD*j;node=onpath(leader,.835+j*.039)
        q=add(node,pol(b,r*u(.107,.236),u(.043,.264)))
        shoot(m,node,q,.020,bark[trunk])
        sprays.append((q,node,b,.96,2))
    leaves=[]
    for bud,node,d,t,stage in sprays:
        n=6 if budget>18200 else 5
        hue=u(-.78,.94)
        for j in range(n):
            f=d+j*GOLD+u(-.42,.32)
            pt=bud if j>1 else blend(node,bud,.39+.37*j)
            length=r*u(.10,.191)
            yr=u(-.555,.591)
            if j==n-1:yr=u(.67,1.14)
            if j==2:yr=u(-1.02,-.555)
            outward=.922 if cos(f-d)>-.20 else .791
            end=add(pt,pol(f,length*outward,length*yr))
            shoot(m,pt,end,.0074 if near else .0096,bark[2])
            rad=hypot(end[0]-x,end[1]-y)/r
            light=-1.29+4.16*(end[2]-z)/h+2.91*rad+hue
            leaves.append((pt,end,f,light,rad,yr))
        flush(m)
    # We apportion triangles per twig so a change to one street never creates
    # one giant unindexed mesh. Richer folds are concentrated on visible tips.
    N=len(leaves);rest=budget-(triangle_count(m)-start_faces)
    L=max(.185,min(.26,.151+r*.029))
    for index,(p,q,b,light,rad,slope) in enumerate(leaves):
        cost=max(0,round(rest/(N-index)))
        cap=cost;phase=u(0,TAU)
        outer=rad>.758 or light>5.34
        hue=fern if rng.random()<.107 else crown
        bud_glow=(1.18 if outer else .716)+u(-.23,1.15)
        step=0
        while cost>1:
            t=1.-(cost-2)/max(cap,1)
            t=min(.999,.036+.988*t+u(-.025,.039))
            side=1 if step%2 else -1
            direction=b+side*(1.212-.86*t+u(-.42,.494))+.348*sin(phase+step*1.234)
            if step%5==2:direction+=side*1.43
            pt=blend(p,q,t)
            size=L*u(.749,1.294)*(1.148-.33*t*t)
            quality=2
            v=rng.random()
            if near and outer and v<.171 and cost>=6:quality=6
            elif v<(.44 if outer else .21) and cost>=4:quality=4
            elif v<(.641 if near else .47) and cost>=3:quality=3
            if quality==cost-1:quality=cost if cost in (3,4,6) else cost-3
            rise=size*(u(-.77,.48)+.27*slope+.23*t)
            key=hue[tone(light+bud_glow*t+.558*rise/size+u(-1.06,1.37))]
            blade(m,pt,direction,size,size*u(.225,.372),rise,size*u(.034,.186),
                  u(-.69,.719),key,quality,u(-.46,.46))
            step+=1;cost-=quality
        rest-=cap-cost
        if index%32==0:flush(m)

palm_senescent=paint('GoldenFrond','a29b54',.688)
def pinna(m,p,theta,L,dz,bow,width,roll,wind,shade,detail):
    """Individually curled leaflet with a curved centreline and pointed end."""
    # Keep the petiole attached. Wind bends the tip more than the shoulder.
    def vein(t):
        return add(p,pol(theta+t*wind,L*t,dz*t+bow*4*t*(1.-t)))
    def wings(t,size):
        v=pol(theta+.5*pi+t*wind,width*size,roll*width*size)
        return sub(vein(t),v),add(vein(t),v)
    a,b=wings(.28,1.);c,d=wings(.688,.684);end=vein(1.)
    if detail:
        rib=lift(vein(.43),width*.32)
        m.add((p,a,b,c,d,end,rib),((0,1,6),(0,6,2),(1,3,6),(2,6,4),
            (3,5,6),(6,5,4)),shade)
    else:
        m.add((p,a,b,c,d,end),((0,1,2),(1,3,2),(2,3,4),(3,5,4)),shade)

def palm(m,x,y,z,h,r,near,budget=5860,rng=None):
    rng=rng or Random(40791)
    u=rng.uniform;phase=u(0,TAU);v=(x,y,z);start_faces=triangle_count(m)
    girth=u(.129,.163)
    length=u(.13,.42);sway=u(.096,.247)
    reach=.683*h
    def stem(t):
        return add(add(v,pol(phase,length*t+sway*sin(t*pi),reach*t)),
                   pol(phase+1.6,.072*sin(1.56*pi*t)))
    # Asymmetric lean, root swelling, annular leaf scars and the green crownshaft.
    ts=[-.012,.014,.042,.086,.157,.235,.351,.463,.552,.649,.779,.857,.92,.968,1.]
    rr=[girth*(.952+.567*math.exp(-18.*abs(t))+.166*t**4+.031*cos(11.*t)) for t in ts]
    trunk=[stem(t) for t in ts];n=12 if near else 10
    sweep(m,trunk,rr,n,bark[4],phase,.043)
    for j in range(12 if near else 9):
        t=.065+j*(.908/(12 if near else 9))+u(-.011,.009)
        g=max(i for i,b in enumerate(ts) if b<t)
        f=(t-ts[g])/(ts[g+1]-ts[g]);p=blend(trunk[g],trunk[g+1],f)
        w=(rr[g]+(rr[g+1]-rr[g])*f)
        # Short open sleeve encircling the connected stem instead of torus rings.
        sweep(m,[lift(p,-.014),lift(p,.017)],[w+.008,w+.004],n,bark[3],phase)
    cap=trunk[-1];neck=.097*h
    crown=lift(cap,neck)
    sweep(m,[cap,lift(cap,neck*.26),lift(cap,neck*.67),crown],
          [rr[-1],girth*1.36,girth*1.17,girth*.68],n,[tissue[1],tissue[2],tissue[3]],phase,.03,True)
    for j in range(10):
        a=phase+GOLD*j
        foot=add(cap,pol(a,.41*girth,neck*.14))
        stub=add(cap,pol(a,1.44*girth,u(-.07,.08)))
        end=add(cap,pol(a,u(1.39,1.87)*girth,-u(.15,.275)))
        sweep(m,[foot,stub,end],[.075,.064,.034],4,tissue[j%2],phase,.03,True)
    # Frond age controls height, spread, pigmentation and droop.
    count=min(25,max(16,int(7.+budget/454.)))
    fronds=[]
    for i in range(count):
        a=phase+GOLD*i+u(-.14,.14);age=(i+.42)/count
        start=lift(cap,neck*(.079+.893*age))
        curl=u(-.315,.247)
        reachr=r*u(.932,1.041)*(1.-.712*age**3)
        tip=h*(-.165+.40*age)+u(-.095,.088)
        arch=r*(.412-.279*age+u(-.029,.051))
        cuts=8 if near else 7
        def frond(t):
            return add(start,pol(a+curl*t,reachr*(1.34*t-.34*t*t),
                                  tip*t+4.*arch*t*(1.-t)))
        path=[frond(j/cuts) for j in range(cuts+1)]
        radii=[.004+.035*(1.-j/cuts)**1.37 for j in range(cuts+1)]
        sweep(m,path,radii,4,tissue[1 if i<3 else 2 if age<.65 else 3],a)
        fronds.append((a,age,curl,path,reachr))
        flush(m)
    remaining=budget-(triangle_count(m)-start_faces)
    for i,(a,age,curl,path,reachr) in enumerate(fronds):
        if remaining<24:break
        captris=round(remaining/(count-i))
        pairs=max(3,int(captris/(10.06 if near else 9.14)))
        captris=min(captris,pairs*12)
        left=max(0,captris-8*pairs)
        turn=u(-.145,.127)
        level=u(-.77,.88)+1.72+age*4.37
        fresh=fern if rng.random()>.24 else leaf
        for j in range(pairs):
            for side in [-1,1]:
                t=.077+.895*(j+(.378 if side==1 else .047)+u(-.1,.096))/pairs
                p=onpath(path,t)
                lat=a+curl*1.5*t+side*(1.312-.652*t+u(-.087,.081))
                width=(reachr/pairs)*u(.278,.407)*(.892+.181*sin(t*pi))
                length=min(.648,.206*r+.076)*(.519+.57*math.sin(t*pi)**.533)
                length*=u(.868,1.103)*(1.-.725*t**4)*(.981-.28*age**4)
                dz=length*(-.804+.899*age-.222*t+u(-.157,.159))
                fold=length*(.134+.087*sin(t*pi)+u(-.033,.051))
                shade=fresh[tone(level+.849*t+u(-.62,1.02))]
                if i==0 and j>pairs*.65:shade=palm_senescent
                detail=left>=2 and (left>=2*(2*(pairs-j)-(1 if side==1 else 0)) or rng.random()<.57)
                pinna(m,p,lat,length,dz,fold,width,u(-.414,.413),turn+u(-.115,.172),shade,detail)
                remaining-=6 if detail else 4
                if detail:left-=2
        flush(m)

def ixora(m,origin,a,rng,colour):
    """Tiny domed clusters of four-petalled florets with visible throats."""
    u=rng.uniform
    neck=add(origin,pol(a,.039,u(.043,.084)))
    shoot(m,origin,neck,.0042,tissue[3])
    for j in range(5):
        b=a+j*GOLD
        centre=add(neck,pol(b,.035 if j else .0,.015 if j else .039))
        shoot(m,neck,centre,.0023,tissue[4])
        for l in range(4):
            c=b+l*pi*.5
            q=add(centre,pol(c,u(.021,.032),u(.0075,.019)))
            mid=lift(blend(centre,q,.59),.004)
            off=pol(c+pi*.5,.011,u(-.004,.004))
            m.quad(centre,sub(mid,off),q,add(mid,off),coral[colour+rng.randrange(2)])
        shoot(m,centre,lift(centre,.012),.0054,coral[6])

def hedge(m,x,y,w,d,z,h,near,flowers=False,budget=2780,rng=None):
    rng=rng or Random(30241)
    u=rng.uniform;start_faces=triangle_count(m)
    # Staggered *area* spacing fills wide beds as well as their two outer edges.
    cells=max(6,int(budget/(79 if near else 73)))
    rows=max(2,int(sqrt(cells*d/w)+.61))
    cols=max(3,round(cells/rows));dx=w/cols;dy=d/rows
    colour=rng.choice((0,1,1,2,5));tint=rng.choice((leaf,fern,leaf))
    clumps=[];buds=[]
    for j in range(rows):
        for i in range(cols):
            cx=(i+.5+u(-.143,.143)+(.091 if j%2 else -.091))/cols
            cy=(j+.5+u(-.156,.156))/rows
            g=(x+(cx-.5)*w,y+(cy-.5)*d,z)
            e=(i==0 or i==cols-1 or j==0 or j==rows-1)
            phase=u(-pi,pi)
            # The first branch starts below the soil, even in the deepest planters.
            root=lift(g,-.084)
            knee=add(g,pol(phase,.061,h*u(.28,.482)))
            shoot(m,root,knee,.018,bark[1])
            ht=h*(.815+.111*sin(cx*6.17+cy*3.68)+u(-.089,.082))
            if e:ht-=h*.066
            for k in range(3):
                a=phase+k*2.094+u(-.265,.22)
                run=min(dx,dy)*(.424 if k else .226)
                foot=blend(root,knee,1.-k*.228)
                reach=ht*(1. if k==0 else .91 if k==1 else .717)
                top=add(g,pol(a,run,reach))
                shoot(m,foot,top,.0076,bark[2] if k==2 else tissue[1])
                clumps.append((foot,top,a,cx,cy,k,e))
                if k==0 and flowers:buds.append((top,a))
        flush(m)
    if buds:
        rng.shuffle(buds)
        for q,a in buds[:min(len(buds),max(1,int(budget*.126/73.)))]:
            ixora(m,q,a,rng,colour)
    rest=budget-(triangle_count(m)-start_faces)
    full=min(.249,max(.143,.57*max(dx,dy)))
    for j,(foot,top,a,cx,cy,k,edge) in enumerate(clumps):
        cost=max(0,round(rest/(len(clumps)-j)))
        cap=cost;step=0
        v=u(-.681,.842)-.72*k
        while cost>1:
            t=1.-(cost-2)/max(cap,1)
            t=min(1.,.079+t*.974+u(-.044,.033))
            start=blend(foot,top,t)
            theta=a+step*GOLD+u(-.23,.255)
            length=full*u(.753,1.303)*(1.-.278*t*t)
            if k==2 and edge:
                # Low arching skirt spilling over the rim, never an elevated blob.
                outward=atan2((cy-.5)/d,(cx-.5)/w)
                theta=outward+u(-1.03,1.24)
                rise=length*u(-.84,-.004)
                length*=1.121
            else:rise=length*u(-.415,.681)
            rise=max(z+.012-start[2],rise)
            width=length*u(.241,.398)
            level=1.05+v+3.67*t+1.36*(start[2]-z)/h+u(-.926,1.146)
            q=4 if (near or k==0) and cost>=4 and rng.random()<.294 else 2
            if cost in (3,5):q=3
            if cost>=6 and t>.52 and near and edge and rng.random()<.208:q=6
            if q==cost-1:q=4 if cost==7 else 3
            key=tint[tone(level+(1.46 if k==0 and t>.822 else .0))]
            blade(m,start,theta,length,width,rise,length*u(.058,.192),
                  u(-.813,.70),key,q,u(-.45,.421))
            cost-=q;step+=1
        rest-=cap-cost
        if j%46==0:flush(m)

def run():
    pts=json.loads((OUT/'avenue.json').read_text())
    w=Pack('flora')
    # Allocate from the actual GIS manifest. This leaves the planting schedule,
    # object names, raised planters and the two local coordinate frames intact.
    jobs=[]
    def tree_job(frame,name,x,y,z,h,r,kind,near):
        cost=(5300+923*near+295*(r-2.3)) if kind=='palm' else (17230+4040*near+2665*(r-2.5))
        jobs.append((frame,name,palm if kind=='palm' else shade_tree,(x,y,z,h,r,near),cost))
    def bed_job(frame,name,x,y,dx,dy,z,h,near,flowers):
        cost=(982+919*sqrt(dx*dy)+244*near+213*flowers)
        jobs.append((frame,name,hedge,(x,y,dx,dy,z,h,near,flowers),cost))
    for i,(x,y,h,r,k,z) in enumerate(pts['trees']):
        tree_job(None,k+' %02d'%(i+1),x,y,z,h,r,k,abs(x+12.)<67.)
    for i,b in enumerate(pts['bushes']):
        bed_job(None,'Hedge %03d'%(i+1),*b,abs(b[0]+18)<72.,b[1]<0 and i%5<2)
    garden_rng=Random(20261120)
    for i,x in enumerate([-18.49,18.5]):
        for j,y in enumerate([-51.,-42.65]):
            frame=(pxy(0.,0.),pierR)
            name='Quay garden %d'%(i*2+j+1)
            tree_job(frame,name,x,y,.692,garden_rng.uniform(5.15,6.12),2.253,'shade',True)
            bed_job(frame,name,x,y,3.9,1.64,.685,.481,True,True)
    for i,(x,y,z,h,r,kind) in enumerate(pts.get('canopy',[])):
        tree_job(((x,y,z),0.),'Harbour • '+kind+' %03d'%i,0.,0.,0.,h,r,kind,kind=='palm')
    for i,(x,y,dx,dy,z,h,rot,flowers) in enumerate(pts.get('shrub',[])):
        bed_job(((x,y,z),rot),'Roadside shrub %03d'%i,0.,0.,dx,dy,0.,h,False,flowers)
    scale=min(1.25,TARGET/max(1,sum(job[-1] for job in jobs)))
    totals={'shade_tree':0,'palm':0,'hedge':0}
    current=None;name0=None
    for frame,name,fn,args,weight in jobs:
        if name!=name0:
            if current is not None:current.done()
            current=along(w,name,G) if frame is None else w.mesh(name,G,*frame)
            name0=name
        budget=min(26600,round(scale*weight))
        # An independent seed per planted item prevents a changed planter from
        # reshaping all later trees. Preserve the paired mesh in each quay bed.
        rng=Random('HKI-0727/'+name+'/'+fn.__name__)
        before=triangle_count(current)
        fn(current,*args,budget=budget,rng=rng)
        actual=triangle_count(current)-before
        totals[fn.__name__]+=actual
        if current.i+len(current.v)>=65536:
            raise ValueError('Plant exceeds the 16-bit web index budget: '+name)
    if current is not None:current.done()
    print('Flora triangles by type',totals,flush=True)
    w.write()

if __name__=='__main__':
    run()
