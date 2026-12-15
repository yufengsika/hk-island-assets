"""Measured context relief for HK2077.

Call plan(g) before extruding district shells. For each reserved (uid, part)
the base shell ends at that absolute mPD. The top of the new plant or
penthouse then meets the original measured top, never a storey higher.
The floor subdivision, facade families and plant types are inferred.
"""
from math import atan2, ceil, cos, floor, hypot, pi, sin, sqrt

WATER = frozenset(('3401818070T20220621','3415817888T20210326',
                   '3423517931T20170627','3444117991T20210408','3443918016P20210521'))
LIMIT = 935000
ROOF_LIMIT = 130000


def _finishes(s):
    for name,c,me,r in (
        ('deep','#1f343e',.39,.25), ('bay','#324e5d',.38,.23),
        ('tide','#426371',.55,.25), ('slate','#405361',.42,.31),
        ('dusk','#38575f',.57,.27), ('cloud','#91a5a8',.57,.29),
        ('ice','#66899a',.56,.26), ('marine','#375362',.58,.22),
        ('cedar','#887364',.34,.38), ('oxide','#ab8267',.29,.51),
        ('linen','#cfc8b9',.16,.63), ('stone','#b1afa4',.19,.57),
        ('white','#e2ded1',.16,.46), ('aged','#999d93',.08,.69),
        ('clay','#b79f8d',.17,.63), ('jade','#56807d',.31,.35),
        ('ceramic','#9cb5af',.24,.5), ('louvre','#35444c',.49,.4),
        ('silver','#aec0c0',.72,.35), ('alum','#81939b',.75,.38),
        ('pipe','#687578',.68,.47), ('copper','#886249',.64,.46),
        ('plant','#767b76',.24,.61), ('deck','#5b6667',.26,.57),
        ('terra','#876756',.19,.62), ('slab','#c6c5b9',.19,.54),
    ):
        s.mat('fab_'+name,c,metal=me,rough=r)
    s.mat('fab_warm','#d1ac7f',metal=.18,rough=.36,emit=.35)
    s.mat('fab_lamp','#ffda9f',metal=.08,rough=.35,emit=.73)
    s.mat('fab_blind','#a6a393',metal=.28,rough=.48,emit=.14)


class _Kit:
    """Atomic costed batches. No partially generated roof or facade is emitted."""
    def __init__(self):
        self.ops=[]
        self.cost=0

    def box(self,p,size,m,a=0.):
        self.ops.append(('box',(p,size,'fab_'+m,a)))
        self.cost+=12

    def rod(self,p,q,r,m,n=8):
        self.ops.append(('rod',(p,q,r,'fab_'+m,n)))
        self.cost+=4*n-4

    def beam(self,p,q,w,d,m):
        self.ops.append(('beam',(p,q,w,d,'fab_'+m)))
        self.cost+=12

    def quad(self,p,q,r,t,m):
        self.ops.append(('face',([p,q,r,t],'fab_'+m)))
        self.cost+=2

    def write(self,s,group):
        s.group(group)
        for f,args in self.ops:
            getattr(s,f)(*args)


def _edges(r):
    for i,a in enumerate(r):
        yield a,r[(i+1)%len(r)]


def _area(r):
    return abs(sum(x*v-y*u for (x,y),(u,v) in _edges(r)))*.5


def _bounds(p):
    xs,ys=zip(*p)
    return min(xs),min(ys),max(xs),max(ys)


def _inside(x,y,r):
    hit=False
    for (a,b),(u,v) in _edges(r):
        if (b>y)!=(v>y) and x<a+(u-a)*(y-b)/(v-b):
            hit=not hit
    return hit


def _free(x,y,rings):
    return _inside(x,y,rings[0]) and not any(_inside(x,y,r) for r in rings[1:])


def _dist2(x,y,a,b):
    u,v=b[0]-a[0],b[1]-a[1]
    s=max(.0,min(1.,((x-a[0])*u+(y-a[1])*v)/max(.00001,u*u+v*v)))
    return (x-a[0]-s*u)**2+(y-a[1]-s*v)**2


def _priority(x,y,z,height,area):
    """Photo and rail corridors receive more detail; height never sets coordinates."""
    # Eye xy, viewing azimuth vector, useful reach, relative priority.
    cameras=((-277.,-329.,5.64,13.64,465.,1.46),
             (-107.,2103.,-22.,-25.,995.,1.38),
             (-135.,2098.,12.5,-8.5,785.,1.16),
             (732.,2251.,-267.,89.,1170.,1.21),
             (1360.,1340.,-990.,1000.,1590.,1.17),
             (803.,1953.,-98.,26.,583.,1.08),
             (562.,-638.,-16.,-10.,392.,.93),
             (-45.,-52.,-64.,-70.,398.,.83))
    perceived=(min(13.,sqrt(height))*.6+min(45.,sqrt(area))*.12)
    best=.02
    for ex,ey,dx,dy,reach,weight in cameras:
        u,v=x-ex,y-ey
        d=hypot(u,v)
        align=(u*dx+v*dy)/max(1.,d*hypot(dx,dy))
        visible=.108+max(0.,min(1.,(align-.355)/.453))
        best=max(best,weight*visible/(1.+(d/reach)**1.7))
    if y<1300:
        route=sqrt(_dist2(x,y,(-225,-255),(-730,-755)))
        best=max(best,.88/(1.+(route/152.)**1.7))
        if -1250<=x<=-510 and -188<y:
            best=max(best,.54)
    else:
        route=sqrt(_dist2(x,y,(-107,2103),(735,2291)))
        best=max(best,.92/(1.+(route/281.)**1.7))
    return perceived*(.181+best)*(1.+.0015*min(z,220))


def _family(name,typ,x,y,h,area,seed):
    if typ=='Po':
        return 'base'
    if any(k in name for k in ('苑','閣','城','邨','豪庭','公寓','住宅','御','邸','花園','居','軒','臺')):
        return 'housing'
    if any(k in name for k in ('酒店','旅館','賓館','公館')):
        return 'hotel'
    if any(k in name for k in ('大廈','銀行','中心','廣場','辦公')):
        return 'office' if h>78 or area>900 else 'town'
    if y>1400 and h>64:
        return 'office' if h>103 and area>1450 else 'housing'
    if y<0 and (y< -720 or x< -483 and y< -312):
        return 'housing' if h>42 else 'town'
    if h>76 and area>381:
        return 'office' if seed%7 else 'hotel'
    if h>46 and area>203:
        return 'housing'
    return 'town'


def _group(x,y):
    prefix='WestKowloon' if y>1200 and x<670 else 'Kowloon' if y>1200 else (
        'SheungWan' if x<-450 else 'Central' if x<360 else 'Admiralty')
    return 'MAP.03.'+prefix+'.%02d_%02d'%(int((x+2400)//240),int((y+1360)//240))


def _parts(g):
    measured=set(g.get('measured',()))
    result=[]
    for key,typ,uid,name,base,top,x,y,parts,grade in g['sites']:
        if key or uid in WATER or uid[:10] in measured:
            continue
        if not ((-1270<=x<=1440 and 1400<=y<=3120) or (-1440<=x<=1340 and -1170<=y<=190)):
            continue
        lo=max(base,grade)
        if top-lo<7.1:
            continue
        for i,(rings,tris) in enumerate(parts):
            if not rings or len(rings[0])<3:
                continue
            area=_area(rings[0])-sum(_area(r) for r in rings[1:])
            if area<39:
                continue
            seed=sum((j+7)*ord(c) for j,c in enumerate(uid))+19*i
            score=_priority(x,y,top,top-lo,area)
            family=_family(name or '',typ,x,y,top-lo,area,seed)
            if family=='base':
                score*=.65
            result.append(dict(key=(uid,i),family=family,score=score,seed=seed,area=area,
                               rings=rings,tris=tris,lo=lo,top=top,x=x,y=y,group=_group(x,y)))
    result.sort(key=lambda b:(-b['score'],b['key']))
    return result


def _candidates(b):
    """Largest clear circular patches from the existing roof triangulation."""
    rings=b['rings']
    vertices=[v for r in rings for v in r]
    indices=b['tris']
    u,v,p,q=_bounds(rings[0])
    candidates=[((u+p)/2,(v+q)/2),
                (sum(x for x,y in rings[0])/len(rings[0]),sum(y for x,y in rings[0])/len(rings[0]))]
    if len(rings[0])>6:
        for x in (.25,.5,.75):
            for y in (.25,.5,.75):
                candidates.append((u+(p-u)*x,v+(q-v)*y))
    centers=[]
    for j in range(0,len(indices)-2,3):
        a,c,d=(vertices[i] for i in indices[j:j+3])
        area=abs((a[0]-d[0])*(c[1]-d[1])-(a[1]-d[1])*(c[0]-d[0]))
        centers.append((area,((a[0]+c[0]+d[0])/3,(a[1]+c[1]+d[1])/3)))
    candidates.extend(c for area,c in sorted(centers,reverse=True)[:10])
    result=[]
    for x,y in candidates:
        if not _free(x,y,rings):
            continue
        r=sqrt(min(_dist2(x,y,a,c) for ring in rings for a,c in _edges(ring)))
        if r>3.27:
            result.append((r,x,y))
    return sorted(result,reverse=True)


def _intruders(b,index):
    u,v,p,q=_bounds(b['rings'][0])
    checked=set()
    for i in range(floor(u/95.),floor(p/95.)+1):
        for j in range(floor(v/95.),floor(q/95.)+1):
            for key,base,top,rings,bb in index.get((i,j),()):
                if key in checked or key==b['key'] or top<b['top']+.21:
                    continue
                checked.add(key)
                if bb[2]<u or bb[0]>p or bb[3]<v or bb[1]>q:
                    continue
                yield rings


def _setback(b,index):
    if b['family']=='base' or b['area']<97 or b['top']-b['lo']<15:
        return None
    # Restrict the plant to a ball that clears both the measured perimeter
    # and every lightwell. No convex-hull extrusion across a re-entrant lot.
    neighbors=list(_intruders(b,index))
    for r,x,y in _candidates(b):
        if any(_free(x,y,rings) for rings in neighbors):
            continue
        for rings in neighbors:
            r=min(r,sqrt(min(_dist2(x,y,a,c) for ring in rings for a,c in _edges(ring))))
        if r<3.27:
            continue
        a,c=max(_edges(b['rings'][0]),key=lambda pair:hypot(pair[1][0]-pair[0][0],pair[1][1]-pair[0][1]))
        ang=atan2(c[1]-a[1],c[0]-a[0])
        k=min(18.,r-.36)
        reserve=min(5.92 if b['family']=='office' else 4.39,
                    1.864+k*.201,(b['top']-b['lo'])*.146)
        return (x,y,ang,k,round(b['top']-reserve,3))
    return None


class _Frame:
    def __init__(self,m,x,y,z,angle):
        self.m,self.x,self.y,self.z,self.a=m,x,y,z,angle
        self.c,self.t=cos(angle),sin(angle)

    def p(self,u,v,h):
        return (self.x+self.c*u-self.t*v,self.y+self.t*u+self.c*v,self.z+h)

    def box(self,u,v,h,w,d,t,mat):
        self.m.box(self.p(u,v,h),(w,d,t),mat,self.a)

    def drum(self,u,v,b,t,r,mat,n=8):
        self.m.rod(self.p(u,v,b),self.p(u,v,t),r,mat,n)


def _plant(b,slot,rich):
    m=_Kit()
    x,y,a,k,z=slot
    f=_Frame(m,x,y,z,a)
    h=b['top']-z
    seed=b['seed']
    office=b['family'] in ('office','hotel')
    # All components (including their far corners) stay within radius k.
    f.box(0,0,.086,1.49*k,.983*k,.24,'deck')
    if office:
        h1=.714*h
        f.box(-.178*k,.087*k,.5*h1+.05,.986*k,.723*k,h1,'pipe')
        f.box(-.178*k,.087*k,h1+.049,1.032*k,.762*k,.179,'alum')
        f.box(-.303*k,.115*k,.837*h,.547*k,.583*k,.31*h,'louvre')
        f.box(-.303*k,.115*k,h-.065,.591*k,.612*k,.13,'silver')
        f.box(.552*k,.047*k,.269*h+.06,.342*k,.802*k,.538*h,'plant')
        if rich:
            for v in (-.146,.241):
                f.drum(.552*k,v*k,.538*h+.119,.538*h+.264,.136*k,'louvre',10)
            for i in range(4):
                f.box(-.175*k,-.282*k,h1*(.32+.173*i),.912*k,.149,.123,'louvre')
            f.box(-.18*k,-.375*k,h*.16,.892*k,.132*k,.126*h,'deck')
    else:
        brick=('linen','stone','clay','ceramic')[seed%4]
        f.box(-.314*k,.028*k,.46*h,.697*k,.829*k,.931*h,brick)
        f.box(-.314*k,.028*k,h-.053*h,.749*k,.876*k,.106*h,'slab')
        f.box(-.312*k,-.397*k,.323*h,.254*k,.119,.548*h,'louvre')
        f.box(.39*k,.113*k,.18*h+.085,.581*k,.64*k,.356*h,'stone')
        f.drum(.381*k,.123*k,.348*h+.062,.754*h,.237*k,'alum',8)
        f.drum(.381*k,.123*k,.745*h,.795*h,.249*k,'pipe',8)
        if rich:
            f.box(.286*k,-.331*k,.219*h,.741*k,.191*k,.337*h,'plant')
            f.box(.286*k,-.331*k,.381*h,.671*k,.128*k,.046*h,'louvre')
            for u in (-.61,-.12):
                f.box(u*k,.13*k,h-.087*h,.073*k,.664*k,.097*h,'aged')
            f.drum(.381*k,.123*k,.787*h,.823*h,.139*k,'silver',8)
    # A roof edge following the original coordinates, located just inside.
    # Keep the highest roof edge below the lift head.
    ring=b['rings'][0]
    for p,q in _edges(ring):
        dx,dy=q[0]-p[0],q[1]-p[1]
        w=hypot(dx,dy)
        if w<1.12:
            continue
        v=atan2(dy,dx)
        px=(p[0]+q[0])*.5-.148*dy/w
        py=(p[1]+q[1])*.5+.148*dx/w
        if rich and len(ring)<=19:
            m.box((px,py,z+.322),(w-.105,.242,.694),'slab',v)
        else:
            # Dark interior upstand and bright outward return in two faces.
            l=(p[0]+.071*dx/w-.027*dy/w,p[1]+.071*dy/w+.027*dx/w)
            r=(q[0]-.071*dx/w-.027*dy/w,q[1]-.071*dy/w+.027*dx/w)
            m.quad((*l,z-.019),(*r,z-.019),(*r,z+.575),(*l,z+.575),'stone')
            aa=(l[0]-.247*dy/w,l[1]+.247*dx/w)
            bb=(r[0]-.247*dy/w,r[1]+.247*dx/w)
            m.quad((*l,z+.575),(*r,z+.575),(*bb,z+.575),(*aa,z+.575),'slab')
    return m


def plan(g):
    """Map (source building ID, part number) to absolute roof deck height."""
    if '_fabric_plan' in g:
        return g['_fabric_plan']
    rows=_parts(g)
    index={}
    for key,typ,uid,name,base,top,x,y,parts,grade in g['sites']:
        if x < -1480 or x>1460 or y < -1210 or y>3150:
            continue
        for j,(rings,tris) in enumerate(parts):
            if not rings or len(rings[0])<3:
                continue
            u,v,p,q=bb=_bounds(rings[0])
            entry=((uid,j),base,top,rings,bb)
            for a in range(floor(u/95.),floor(p/95.)+1):
                for c in range(floor(v/95.),floor(q/95.)+1):
                    index.setdefault((a,c),[]).append(entry)
    reserved={}
    roofs=[]
    cost=0
    zones=[0,0]
    for b in rows:
        if cost+98>ROOF_LIMIT:
            break
        district=int(b['y']>1200)
        if len(rows)>360 and zones[district]>ROOF_LIMIT*.684 and zones[1-district]<ROOF_LIMIT*.25:
            continue
        slot=_setback(b,index)
        if slot is None:
            continue
        m=_plant(b,slot,len(roofs)<88 or b['score']>11.25)
        if cost+m.cost>ROOF_LIMIT:
            continue
        reserved[b['key']]=slot[-1]
        roofs.append((b['group'],m))
        cost+=m.cost
        zones[district]+=m.cost
    g['_fabric_plan']=reserved
    g['_fabric_work']=(rows,roofs,cost,index)
    return reserved


class _Front:
    """CCW polygons have exterior on the right of each edge."""
    def __init__(self,p,q):
        self.x,self.y=p
        dx,dy=q[0]-self.x,q[1]-self.y
        self.w=hypot(dx,dy)
        self.u,self.v=dx/self.w,dy/self.w
        self.a=atan2(dy,dx)

    def pos(self,x,out,z):
        return self.x+x*self.u+out*self.v,self.y+x*self.v-out*self.u,z

    def face(self,m,x0,x1,z0,z1,d,mat):
        if x1-x0<.049 or z1-z0<.049:
            return
        m.quad(self.pos(x0,d,z0),self.pos(x1,d,z0),self.pos(x1,d,z1),self.pos(x0,d,z1),mat)

    def fin(self,m,l,r,z0,z1,d,d2,mat,side):
        # Three real return faces give projecting blades a legible depth.
        self.face(m,l,r,z0,z1,d2,mat)
        m.quad(self.pos(l,d,z0),self.pos(l,d2,z0),self.pos(l,d2,z1),self.pos(l,d,z1),side)
        m.quad(self.pos(r,d2,z0),self.pos(r,d,z0),self.pos(r,d,z1),self.pos(r,d2,z1),side)

    def hood(self,m,l,r,z,d,mat):
        self.face(m,l,r,z-.212,z,d,mat)
        m.quad(self.pos(l,d,z),self.pos(r,d,z),self.pos(r,.028,z),self.pos(l,.028,z),'slab')
        m.quad(self.pos(l,.028,z-.212),self.pos(r,.028,z-.212),
               self.pos(r,d,z-.212),self.pos(l,d,z-.212),'deck')

    def box(self,m,x,out,z,w,d,h,mat):
        m.box(self.pos(x,out,z),(w,d,h),mat,self.a)


def _sight(f,b):
    x,y,_=f.pos(.5*f.w,0,0)
    eyes=((-107,2103),(732,2251),(1360,1340),(797,1952)) if y>1200 else (
        (-277,-329),(-107,2103),(-876,-181),(562,-638),(-45,-52))
    score=.0
    for u,v in eyes:
        dx,dy=u-x,v-y
        dist=max(1.,hypot(dx,dy))
        facing=(dx*f.v-dy*f.u)/dist
        score=max(score,max(0.,facing)/(1.+dist/1158.))
    return (.47+score)*min(1.27,.357+.175*sqrt(f.w))


def _height(f,b,index):
    """Remove solid party-wall areas. Test all three bearings before omitting a floor."""
    covered=[]
    for ratio in (.16,.5,.84):
        x,y,_=f.pos(f.w*ratio,.32,0)
        lower=b['lo']
        for key,base,top,rings,bb in index.get((floor(x/95.),floor(y/95.)),()):
            if key==b['key'] or top<=lower or not (bb[0]<x<bb[2] and bb[1]<y<bb[3]):
                continue
            if _free(x,y,rings):
                lower=top
        covered.append(lower)
    return min(covered)


def _block_data(rows,roof,index):
    pitches={'office':3.985,'base':4.662,'hotel':3.312,'housing':3.086,'town':3.247}
    spacing={'office':3.156,'base':5.437,'hotel':3.548,'housing':3.781,'town':3.212}
    jobs=[]
    for b in rows:
        lo=b['lo']+.16
        top=roof.get(b['key'],b['top'])-.62
        cat=b['family']
        n=max(2,round((top-lo)/pitches[cat]))
        h=(top-lo)/n
        ring=b['rings'][0]
        if len(ring)>146 and cat=='base':
            continue
        for i,(p,q) in enumerate(_edges(ring)):
            if hypot(q[0]-p[0],q[1]-p[1])<2.14:
                continue
            f=_Front(p,q)
            base=_height(f,b,index)
            start=max(0,ceil((base-lo-.35*h)/h))
            if start>=n:
                continue
            bays=max(1,min(42,round((f.w-.26)/spacing[cat])))
            score=b['score']*_sight(f,b)
            if start>n*.65:
                score*=.83
            jobs.append((score,f,b,i,lo,top,h,n,start,bays))
    jobs.sort(key=lambda job:-job[0])
    return jobs


def _ribbons(job):
    score,f,b,i,lo,top,h,n,start,bays=job
    m=_Kit()
    cat=b['family']
    seed=b['seed']
    office=cat in ('office','base')
    # Glazing is continuous within an office tenancy. Allow only a few
    # multi-bay blind groups, always subordinate to the edge-facing tint.
    upright=('silver','alum','cloud','linen')[seed%4] if office else (
        'linen','stone','clay','ceramic','white','aged')[seed%6]
    glass=('tide','dusk','marine','bay','ice') if office else ('bay','slate','deep','dusk')
    facing=int(f.u*1.9-f.v*1.14+3.1)
    tint=glass[(seed+facing)%len(glass)]
    gl='cloud' if office and f.v<-.62 else glass[(seed+facing+1)%len(glass)]
    curb=.147 if office else .174 if cat=='hotel' else .274
    reveal=.058 if office else .087 if cat=='hotel' else .142
    l=min(.11 if office else .291,f.w*.146)
    w=f.w-2*l
    pitch=w/bays
    for j in range(start,n):
        t=lo+j*h
        a=t+h*curb
        z=t+h*(1.-reveal)
        mat=tint if j<n*.66 else gl
        if j==0 and cat!='housing':
            a,z=t+.071*h,t+.842*h
            mat='deep' if cat!='base' else 'marine'
        if office and n>=14 and j>1 and (j+seed%3)%14==0:
            mat='louvre'
            a,z=t+.17*h,t+.78*h
        f.face(m,l,f.w-l,a,z,.186,mat)
    # The structural piers span floor bands, so glazed areas read as
    # individual apertures without counting a new box for every office.
    left=lo+start*h+.115
    for k in range(1,bays):
        x=l+pitch*k
        width=(.153 if k%3 else .294) if office else (
            .393 if cat=='hotel' else (.475 if k%3 else .872))
        f.face(m,x-width*.5,x+width*.5,left,top-.052,.247,upright)
    return m


def _bay_detail(job):
    score,f,b,i,lo,top,h,n,start,bays=job
    m=_Kit()
    cat=b['family']
    seed=b['seed']
    office=cat in ('office','base')
    l=min(.11 if office else .291,f.w*.146)
    w=f.w-2*l
    pitch=w/bays
    bottom=lo+start*h
    # Local blind/occupancy groupings, never a randomly lit checkerboard.
    if bays>=2:
        step=4 if office else 3
        count=min(bays-1,2 if office else 1)
        for j in range(start+(i+seed)%step,n,step):
            left=(seed+3*i+(j//step)*3)%(bays-count+1)
            x=l+left*pitch
            t=lo+j*h
            tint=('warm','blind','cloud','deep','blind')[(j//step+seed)%5]
            f.face(m,x+.155,x+count*pitch-.155,t+.31*h,t+.786*h,.213,tint)
    if office:
        for k in range(2,bays,3):
            x=l+pitch*k
            f.fin(m,x-.161,x+.161,bottom+.316,top-.071,.061,.563,'silver','pipe')
        if n-start>11:
            for j in range(start+6,n,10):
                f.hood(m,l,f.w-l,lo+j*h-.02,.821,'alum')
        f.face(m,l,f.w-l,top-.071,top+.323,.351,'silver')
        if start==0 and f.w>8.71:
            f.hood(m,.33,f.w-.33,lo+h*.884,1.58,'pipe')
            f.face(m,.437,f.w-.437,lo+.741*h,lo+.79*h,.323,'lamp')
    else:
        tile=('stone','linen','clay','ceramic')[seed%4]
        # Protruding bay windows and outer corner returns in the foreground.
        if f.w>5.1:
            f.fin(m,.067,.371,bottom+.147,top,.065,.464,tile,'aged')
            f.fin(m,f.w-.371,f.w-.067,bottom+.147,top,.065,.464,tile,'aged')
        for k in range(2,bays,3):
            x=l+pitch*k
            f.fin(m,x-.17,x+.17,bottom+.271,top-.084,.051,.631,tile,'aged')
        if n-start>=3 and f.w>6.13:
            x=l+(seed%bays+.51)*pitch
            span=min(pitch*.81,3.21)
            for j in range(start+1,n,2):
                z=lo+j*h+.231*h
                f.hood(m,x-span*.5,x+span*.5,z,.931,'stone')
                f.face(m,x-span*.41,x+span*.41,z+.081,z+.676,.823,'jade')
    return m


def _close(job):
    score,f,b,i,lo,top,h,n,start,bays=job
    m=_Kit()
    seed=b['seed']
    cat=b['family']
    bottom=lo+start*h
    if f.w<6.4 or n-start<3:
        return m
    if cat in ('office','base'):
        # Alternating outward-tipped exofins, returned tapered corners
        # and sky-lobby beams use the real panel axes on non-rectangular sites.
        l=.312
        w=f.w-2*l
        span=w/max(bays,1)
        for k in range(1,bays,2):
            x=l+k*span
            for j in range(start,n,9):
                u=lo+h*j+.25
                v=min(lo+(j+9)*h-.24,top-.137)
                if v-u<1:
                    continue
                a=.349 if (j//9+k+seed)%2 else 1.138
                edge='copper' if seed%5==1 else 'alum'
                m.beam(f.pos(x,a,u),f.pos(x,1.48-a,v),.284,.322,edge)
                f.box(m,x,.529,u,.312,1.06,.362,'silver')
        if cat=='office' and f.w>15 and n-start>=9:
            j=max(start+2,n-6)
            z=lo+h*j
            for i in (-1,1):
                a=f.w*.5+i*f.w*.31
                m.beam(f.pos(a,.774,z),f.pos(f.w*.5,1.19,z+3.72*h),.473,.558,'silver')
            f.box(m,f.w*.5,.672,z+.23,w,.982,.44,'louvre')
            f.box(m,f.w*.5,.732,z+3.72*h,w,1.158,.419,'alum')
            f.box(m,f.w*.5,1.292,z+3.74*h,w,.156,.137,'warm')
    else:
        # Service zone with condenser boxes and a common vertical stack.
        run=(f.w-.582)/bays
        k=(seed+i)%max(bays,1)
        x=.291+run*(k+.516)
        side=1 if k<bays//2 else -1
        x2=x+side*min(1.023,run*.36)
        f.box(m,x2,.341,(bottom+top)*.5,.196,.255,top-bottom-.095,'pipe')
        for j in range(start+(i%2),n,2):
            z=lo+h*j+.308*h
            f.box(m,x,.475,z,1.174,.664,.752,'linen')
            f.face(m,x-.462,x+.462,z-.241,z+.247,.817,'louvre')
            f.box(m,x,.446,z-.446,1.414,.916,.147,'alum')
            if j%4==0:
                f.box(m,x,.831,z,.141,.071,.459,'aged')
        if n>=6 and f.w>11.5:
            # Recessed visual plane behind balcony returns.
            x=f.w*.71 if k<bays//2 else f.w*.29
            for j in range(start+(seed%2),n,3):
                z=lo+h*j+.068
                f.box(m,x,.702,z,4.14,1.513,.227,'slab')
                f.box(m,x,1.341,z+.586,4.136,.122,.957,'ceramic')
                f.box(m,x,1.348,z+1.114,4.21,.17,.137,'silver')
                for k in (-1,1):
                    f.box(m,x+k*1.973,.779,z+.553,.128,1.137,.967,'stone')
    return m


def build(s,g):
    """Write additive shell relief. The caller shortens *only* planned bodies."""
    reserved=plan(g)
    rows,roofs,spent,index=g['_fabric_work']
    _finishes(s)
    for group,kit in roofs:
        kit.write(s,group+'.Roofline')
    fronts=_block_data(rows,reserved,index)
    covered=set()
    active=[]
    detail=[]
    # Floors first, then secondary returns and foreground apparatus. All
    # passes respect an exact triangle budget, even on a different map cut.
    for job in fronts:
        _,f,b,i,lo,top,h,n,start,bays=job
        if spent+2*(n-start+bays-1)>550000:
            continue
        m=_ribbons(job)
        if m.cost and spent+m.cost<=550000:
            m.write(s,b['group']+'.Bands')
            spent+=m.cost
            active.append(job)
            covered.add(b['key'])
    for job in active:
        if spent>=746000:
            break
        m=_bay_detail(job)
        if m.cost and spent+m.cost<=746000:
            m.write(s,job[2]['group']+'.Returns')
            spent+=m.cost
            detail.append(job)
    count=0
    for job in detail:
        if spent+11>=LIMIT:
            break
        m=_close(job)
        if m.cost and spent+m.cost<=LIMIT:
            m.write(s,job[2]['group']+'.Fixtures')
            spent+=m.cost
            count+=1
    s.fabric_stats=dict(identifiers=len({k[0] for k in covered}),parts=len(covered),reserved_roofs=len(reserved),
                       facades=len(active),articulated=len(detail),close=count,triangles=spent)
    print('FABRIC',len({k[0] for k in covered}),'buildings',len(covered),'parts',
          len(reserved),'reserved roofs',len(active),'facades',len(detail),
          'articulated',count,'close',spent,'triangles',flush=True)
