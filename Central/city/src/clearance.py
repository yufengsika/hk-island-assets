"""Walk the actual packed triangles. No renderer, GPU, physics engine or GEOS required.

Run from Central with python -u city/src/clearance.py
The default writes a diagnostic report without failing builds on geometry findings.
--strict returns 2 if confirmed obstructions, missing rigs or incomplete data remain.

Coordinates are local HK1980 easting/northing offsets and mPD. Room data is already
in that frame. Only the legacy foyer in interior.json uses the avenue transform.
Test a continuous moving upright human per leg, with rounded ends. The z datum
tracks the leg's grade. Closed moving geometry is reported separately and each
specified door is tested again at full travel. Lifts test their actual boarding
positions, not an imaginary vertical walking path through upper slabs.
"""
from pathlib import Path
from math import atan2,cos,sin,pi,hypot,ceil,isfinite
from collections import Counter,defaultdict
import argparse,gzip,json,time,struct,sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
A=-atan2(.52385,.8518)
C,S=cos(A),sin(A)
EPS=.00025
RANK={'blocked':0,'review':1,'graze':2,'door_closed':3}
ADVICE={
    'wall':'检查门洞是否贯穿后墙、玻璃和原测绘壳。按报告给出的剖面局部退让。',
    'post':'核对柱心和栏杆位置。优先平移路线或为实柱增加绕行，不移承重柱。',
    'head':'测量实际净高。优先检查梁底、连廊板和悬吊灯具。',
    'sill':'核查踏步或门槛与路径标高。缺少坡道时补齐连接。',
    'fixture':'核对家具、围栏和花池占地。修正通行路线或补充碰撞边界。',
    'edge':'检查并行侧墙或边缘的净距。沿面擦碰单独保留，不作横墙处理。',
    'moving':'检查门扇全开行程、停靠位置和打开时的净宽。',
    'door':'闭合时有交点。单独核对全开后的检测结果。',
    'dynamic':'运动件未给出可用位移。需要运行时复测。'}
CAP_NORMALS=tuple((cos(j*pi/8),sin(j*pi/8)) for j in (1,2,3,5,6,7,9,10,11,13,14,15))
def vec(a):
    try:
        p=tuple(map(float,a))
        if len(p)==3 and all(map(isfinite,p)):return p
    except (ValueError,TypeError):pass
    return None
def rnd(a,n=4):return [round(float(x),n) for x in a]
def street(x,y,z):
    return (-85+x*C-y*S,-10+x*S+y*C,z)
def axis(p):
    x,y,z=p
    return rnd(((x+85)*C+(y+10)*S,-(x+85)*S+(y+10)*C,z))
def plane_shift(direction,a):
    return (direction[0]*a,direction[1]*a,0.)
def unit(a):
    if not isinstance(a,(list,tuple)) or len(a)<2:return None
    n=hypot(a[0],a[1])
    return (a[0]/n,a[1]/n) if n>1.e-6 else None
def offset(p,d,t):
    return (p[0]+t*d[0],p[1]+t*d[1],p[2])
def bbox_mask(lo,hi,a,b):
    return ((lo[:,0]<=b[0])&(hi[:,0]>=a[0])&(lo[:,1]<=b[1])&
            (hi[:,1]>=a[1])&(lo[:,2]<=b[2])&(hi[:,2]>=a[2]))
def bad(q,msg):
    if msg not in q.invalid:q.invalid.append(msg)

class Leg:
    def __init__(self,q,route,index,a,b,chain):
        self.route=route
        self.index=index
        self.chain=chain
        self.a=a
        dx,dy=b[0]-a[0],b[1]-a[1]
        self.span=D=hypot(dx,dy)
        self.c,self.s=(dx/D,dy/D) if D>1.e-7 else (1.,0.)
        self.grade=(b[2]-a[2])/D if D>1.e-7 else 0.
        # Suppress stair noses in the sloping foot zone, retaining waist-high clashes.
        self.foot=q.step+min(.094,abs(self.grade)*q.radius)
        r=q.radius+.005
        self.lo=[min(a[0],b[0])-r,min(a[1],b[1])-r,min(a[2],b[2])+q.step-.115]
        self.hi=[max(a[0],b[0])+r,max(a[1],b[1])+r,max(a[2],b[2])+q.head+.115]
    def xyz(self,s,d,h):
        x,y,z=self.a
        return (x+self.c*s-self.s*d,y+self.s*s+self.c*d,z+self.grade*s+h)

class Audit:
    def __init__(self,args):
        self.height=args.height
        self.step=args.step
        self.radius=args.radius
        self.head=max(args.height,args.headroom)
        self.routes=[]
        self.legs=[]
        self.panels={}
        self.rigs_seen=set()
        self.expected=set()
        self.packs={}
        self.stats=Counter()
        self.hits=[]
        self.invalid=[]
        self.ignored=[]
        self.home_lift=None
    def route(self,group,kind,ident,points,label='',origin='declared'):
        key=group+'/'+kind+'/'+str(ident)
        try:pts=[vec(p) for p in points]
        except TypeError:pts=[]
        if not pts or any(p is None for p in pts):
            bad(self,'invalid route coordinates '+key)
            return
        n=len(self.routes)
        rec={'key':key,'group':group,'type':kind,'index':ident,'origin':origin,
             'points':[rnd(p) for p in pts],'walk_m':0.,'checks':0}
        if label:rec['label']=str(label)
        self.routes.append(rec)
        if len(pts)==1:pts*=2
        start=len(self.legs)
        chain=0.
        for j,(a,b) in enumerate(zip(pts,pts[1:])):
            D=hypot(b[0]-a[0],b[1]-a[1])
            dz=abs(b[2]-a[2])
            if dz>.25 and dz>1.23*D:
                self.ignored.append({'key':key,'leg':j,'reason':'vertical transfer','dz':round(dz,4)})
                for p in (a,b):self.legs.append(Leg(self,n,j,p,p,chain))
                continue
            if D<1.e-6 and len(pts)>2:continue
            count=max(1,ceil(D/9.))
            p=a
            for i in range(count):
                t=(i+1)/count
                r=tuple(x+(y-x)*t for x,y in zip(a,b))
                self.legs.append(Leg(self,n,j,p,r,chain+i*D/count))
                p=r
            chain+=D
        if start==len(self.legs):self.legs.append(Leg(self,n,0,pts[0],pts[0],0.))
        rec.update(walk_m=round(chain,4),checks=len(self.legs)-start)
    def register(self,rig,delta,owner):
        if not rig or vec(delta) is None:
            bad(self,'invalid moving panel '+owner)
            return
        r=str(rig)
        if r in self.panels and self.panels[r][0]!=vec(delta):
            bad(self,'inconsistent panel travel '+r)
        self.panels[r]=(vec(delta),owner)
    def room(self,name,room):
        if room.get('pack'):self.expected.add(str(room['pack']))
        for i,p in enumerate(room.get('paths',[])):
            if isinstance(p,dict):p=p.get('points',p.get('path'))
            self.route(name,'path',i,p)
        for i,s in enumerate(room.get('slopes',[])):
            self.route(name,'slope',i,[s.get('from'),s.get('to')],s.get('id',''))
        for i,p in enumerate(room.get('entries',[])):
            self.route(name,'entry',i,[p.get('at') if isinstance(p,dict) else p])
        for i,lift in enumerate(room.get('lifts',[])):
            for j,stop in enumerate(lift.get('stops',[])):
                p=vec(stop.get('at'))
                label=str(lift.get('id',i))+' @ '+str(stop.get('id',j))
                # Inspect the actual navigation anchor. No test reaches through a
                # decorative closed lift facade into an unmodelled cabin.
                self.route(name,'lift',str(i)+'.'+str(j),[p],label)
                for panel in stop.get('panels',[]):
                    self.register(panel.get('rig'),panel.get('delta'),name+'/'+label)
                if stop.get('insideAt'):
                    passage=[p]
                    if stop.get('threshold'):passage.append(stop['threshold'])
                    passage.append(stop['insideAt'])
                    self.route(name,'car',str(i)+'.'+str(j),passage,label)
        for i,work in enumerate(room.get('workstations',[])):
            if work.get('at') is not None:
                self.route(name,'workstation',i,[work['at']],work.get('id',''))
        for i,door in enumerate(room.get('doors',[])):
            owner=name+'/'+str(door.get('id',i))
            p=vec(door.get('at'))
            tangent=None
            for panel in door.get('panels',[]):
                self.register(panel.get('rig'),panel.get('delta'),owner)
                if tangent is None:tangent=unit(vec(panel.get('delta')))
            if p is None:
                bad(self,'missing door anchor '+owner)
                continue
            if tangent:
                d=(-tangent[1],tangent[0])
                self.route(name,'door',i,[offset(p,d,-.48),offset(p,d,.48)],owner,'threshold-normal')
            else:self.route(name,'door',i,[p],owner)
    def legacy(self,home):
        """The original ground lobby predates rooms. Use equipment.js motion."""
        lift=home.get('lift')
        ent=home.get('entrance')
        if not isinstance(lift,dict) or not ent or 'axis' not in lift:return
        x,y=lift['axis']
        low,high=lift['ground'],lift['top']
        gy,uy=lift['door_y']
        self.home_lift=(low,high)
        self.expected.add('interior')
        for t,r in [('L',-1.),('R',1.)]:
            for prefix,w in [('lobbyGlass',1.381),('ground',.714),('upper',.714),('carG',.714),('carU',.714)]:
                self.register(prefix+t,plane_shift((C,S),w*r),'legacy_two/'+prefix)
        ex,ey,ez=ent[:3]
        self.route('legacy_two','foyer',0,[street(ex,ey-1.02,ez),street(ex,ey+.58,ez),
                  street(x,gy-1.08,low),street(x,y,low)],'Two IFC · ground car','legacy-axis')
        self.route('legacy_two','landing',0,[street(x,y,high),street(x,uy+1.09,high)],
                   'Two IFC · upper car','legacy-axis')
    def prepare(self,home):
        for k,d in home.get('rooms',{}).items():
            if isinstance(d,dict):self.room(k,d)
        self.legacy(home)
        if not self.legs:raise ValueError('No valid interior routes')
        self.lo=np.array([r.lo for r in self.legs])
        self.hi=np.array([r.hi for r in self.legs])
        self.mn,self.mx=self.lo.min(0),self.hi.max(0)
    def states(self,pack,obj):
        zero=(0.,0.,0.)
        tag=str(obj.get('rig',''))
        if not tag:
            yield 'static',zero
            return
        self.rigs_seen.add(tag)
        if pack=='interior' and self.home_lift and tag in ('cab','carGL','carGR','carUL','carUR'):
            dz=self.home_lift[1]-self.home_lift[0]
            if tag=='cab':
                yield 'car_at_stop',zero
                yield 'car_at_stop',(0.,0.,dz)
            else:
                high=tag.startswith('carU')
                delta=self.panels[tag][0]
                for top in (False,True):
                    h=dz if top else 0.
                    if top==high:
                        yield 'closed',(0.,0.,h)
                        yield 'open',(delta[0],delta[1],h)
                    else:yield 'opposite_leaf',(0.,0.,h)
            return
        if tag in self.panels:
            yield 'closed',zero
            yield 'open',self.panels[tag][0]
        else:yield 'unresolved_motion',zero

def clip(poly,x,y,z,limit):
    """Convex clipped section. Every new vertex remains on the original triangle."""
    a=poly[-1]
    da=limit-x*a[0]-y*a[1]-z*a[2]
    out=[]
    for b in poly:
        db=limit-x*b[0]-y*b[1]-z*b[2]
        if (da<0)!=(db<0):
            u=da/(da-db)
            out.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u))
        if db>=0:out.append(b)
        a,da=b,db
    return out

def nearest_to_axis(poly,length):
    # Closest point of a convex projection to the finite leg. At a corner,
    # taking the x and y gaps separately can incorrectly flag a diagonal trim.
    dist2=1.e100
    start=1.e50
    end=-1.e50
    a=poly[-1]
    for b in poly:
        x,y=b[:2]
        dist2=min(dist2,max(0.,-x,x-length)**2+y*y)
        dx,dy=a[0]-x,a[1]-y
        if y==0.:
            start=min(start,x)
            end=max(end,x)
        if y*a[1]<0.:
            cross=x-dx*y/dy
            start=min(start,cross)
            end=max(end,cross)
        aa=dx*dx+dy*dy
        if aa>1.e-22:
            for e in (0.,length):
                t=((e-x)*dx-y*dy)/aa
                if 0.<t<1.:
                    dist2=min(dist2,(x+t*dx-e)**2+(y+t*dy)**2)
        a=b
    if start<=length and end>=0.:return 0.
    return dist2**.5

def projected_contact(q,leg,s,d,h,face,tag,state):
    r=q.radius
    length=leg.span
    # Sutherland-Hodgman against extruded 16-sided end caps. At .185 m
    # radius the largest radial excess is 3.63 mm, below the grazing margin.
    poly=list(zip(s,d,h))
    for u,v,w,b in ((0,0,-1,-leg.foot),(0,0,1,q.head),(0,1,0,r),
                    (0,-1,0,r),(-1,0,0,r),(1,0,0,length+r)):
        poly=clip(poly,u,v,w,b)
        if not poly:return
    if min(s)<0 or max(s)>length:
        for u,v in CAP_NORMALS:
            if (u>0 and max(s)<=length) or (u<0 and min(s)>=0):continue
            poly=clip(poly,u,v,0,r+max(0,u*length))
            if not poly:return
    sx,dx,hx=zip(*poly)
    x0,x1=min(sx),max(sx)
    d0,d1=min(dx),max(dx)
    h0,h1=min(hx),max(hx)
    if h1<=leg.foot+EPS or h0>=q.head-EPS:return
    n=len(poly)
    # Projecting a triangle onto the section may collapse it into a line
    # or point. Test its closest lateral point before downgrading a graze.
    closest=max(0.,d0,-d1)
    mind=closest if x0>=0. and x1<=length else nearest_to_axis(poly,length)
    if mind>=r+EPS:return
    p=(sum(sx)/n,sum(dx)/n,sum(hx)/n)
    s1,s2=s[1]-s[0],s[2]-s[0]
    d_1,d_2=d[1]-d[0],d[2]-d[0]
    h_1,h_2=h[1]-h[0]+s1*leg.grade,h[2]-h[0]+s2*leg.grade
    nx=d_1*h_2-h_1*d_2
    ny=h_1*s2-s1*h_2
    nz=s1*d_2-d_1*s2
    norm=(nx*nx+ny*ny+nz*nz)**.5
    if norm<1.e-9:return
    nx,ny,nz=nx/norm,ny/norm,nz/norm
    vertical=abs(nz)<.42
    sliding=vertical and abs(nx)<.109 and closest>.037 and length>.01
    head_only=h0>q.height-.215
    effective=min(r,.138) if head_only else r
    sole_touch=h1<leg.foot+.011
    if state=='closed':severity='door_closed'
    elif state=='unresolved_motion':severity='review'
    elif (sliding or mind>=effective-.009 or sole_touch):severity='graze'
    elif h0>=q.height-.006 or mind>=effective-.029:severity='review'
    else:severity='blocked'
    # Dot of face normal with route axis, material and primitive index
    # disambiguate a giant merged shop object spanning hundreds of metres.
    side=max(-r,min(r,p[1]))
    return (leg.chain+max(0.,min(length,x0)),leg.chain+max(0.,min(length,x1)),
            h0,h1,d0,d1,mind,vertical,max(d)-min(d),min(d),max(d),severity,
            int(face),int(tag),leg.index,leg.xyz(*p),nx,ny,nz,side)

def intersect(q,leg,T,ids,materials,state,found):
    a=leg.a
    x,y,z=T[:,:,0]-a[0],T[:,:,1]-a[1],T[:,:,2]-a[2]
    s=x*leg.c+y*leg.s
    d=y*leg.c-x*leg.s
    h=z-s*leg.grade
    r=q.radius
    use=(s.max(1)>=-r)&(s.min(1)<=leg.span+r)&(d.min(1)<=r)&(d.max(1)>=-r)
    use&=(h.max(1)>leg.foot)&(h.min(1)<q.head)
    which=np.flatnonzero(use)
    q.stats['narrow_pairs']+=len(which)
    for i in which:
        index=int(ids[i])
        hit=projected_contact(q,leg,s[i].tolist(),d[i].tolist(),h[i].tolist(),index,materials[index],state)
        if hit is not None:found[leg.route].append(hit)

def local_pairs(q,T,low,high,idx,legs,base,mat,state,found):
    """Bound work for merged district meshes. Subdivide by spatial median."""
    if not len(idx) or not len(legs):return
    if len(idx)*len(legs)>550000 and len(idx)>512 and len(legs)>8:
        centers=low[idx]+high[idx]
        axis_id=int(np.argmax(np.ptp(centers,axis=0)))
        middle=len(idx)//2
        order=idx[np.argpartition(centers[:,axis_id],middle)]
        for part in (order[:middle],order[middle:]):
            sub=legs[bbox_mask(q.lo[legs],q.hi[legs],low[part].min(0),high[part].max(0))]
            if len(sub):local_pairs(q,T,low,high,part,sub,base,mat,state,found)
        return
    lo,hi=low[idx],high[idx]
    for k in legs:
        use=idx[bbox_mask(lo,hi,q.lo[k],q.hi[k])]
        if len(use):
            q.stats['broad_pairs']+=len(use)
            intersect(q,q.legs[k],T[use],use+base,mat,state,found)

def best_key(p):
    return (RANK[p[11]],p[6],-int(p[7]),p[2],p[12])

def flush_contact(q,pk,obj,oi,state,move,ri,group):
    p=min(group,key=best_key)
    status=p[11]
    # Merge seams and adjacent frame triangles while retaining the exact
    # sample face that triggered the most severe result.
    start=min(t[0] for t in group)
    end=max(t[1] for t in group)
    hlow=min(t[2] for t in group)
    hhigh=max(t[3] for t in group)
    lo=min(t[4] for t in group)
    hi=max(t[5] for t in group)
    upright=[t for t in group if t[7]]
    width=max((t[8] for t in upright),default=0.)
    if state=='closed':category='door'
    elif state=='unresolved_motion':category='dynamic'
    elif state in ('open','opposite_leaf'):category='moving'
    elif status=='graze':category='edge'
    elif hlow>q.height-.51:category='head'
    elif hhigh<.46:category='sill'
    elif upright and hhigh>1.42 and hlow<.9:
        category='wall' if width>.70 or (end-start>1.1 and width>.37) else 'post'
    else:category='fixture'
    md=obj['tags']
    tags=Counter(md[t[13]] if 0<=t[13]<len(md) else '?'+str(t[13]) for t in group)
    rec=q.routes[ri]
    hit={'route':ri,'path':rec['key'],'group':rec['group'],'leg':p[14],
         'status':status,'kind':category,'pack':pk,'object':oi,'name':obj.get('name',''),
         'layer':obj.get('layer',''),'triangle':p[12],
         'tag':md[p[13]] if 0<=p[13]<len(md) else '?','tags':[k for k,n in tags.most_common(6)],
         'state':state,'xyz':rnd(p[15]),'avenue':axis(p[15]),
         'chain_m':rnd([start,end],3),'above_feet_m':rnd([hlow,hhigh],3),
         'across_m':rnd([lo,hi],3),'min_axis_distance_m':round(float(p[6]),3),
         'contacts':len(group),'face_normal_leg':rnd(p[16:19],3),
         'advice':ADVICE[category]}
    for k in ('rig','csuid','deck'):
        if k in obj:hit[k]=obj[k]
    if obj.get('rig') in q.panels:
        hit['door']=q.panels[obj['rig']][1]
    if any(move):hit['offset_m']=rnd(move,5)
    q.hits.append(hit)

def group_contacts(q,pk,obj,oi,state,move,found):
    for ri,contacts in found.items():
        contacts.sort(key=lambda a:a[0])
        cluster=[]
        end=-1.e9
        for patch in contacts:
            if cluster and patch[0]>end+.14:
                flush_contact(q,pk,obj,oi,state,move,ri,cluster)
                cluster=[]
            cluster.append(patch)
            end=max(end,patch[1])
        if cluster:flush_contact(q,pk,obj,oi,state,move,ri,cluster)

def examine(q,pk,meta,oi,verts,faces,mat,state,move,legs):
    found=defaultdict(list)
    mn,mx=q.lo[legs].min(0),q.hi[legs].max(0)
    origin=np.asarray(meta['o'],dtype=float)+move
    for base in range(0,len(faces),49152):
        # The header origin is in project coordinates. Vertex payloads are
        # relative to the per-object pivot, not the district pack origin.
        T=verts[faces[base:base+49152]].astype(np.float64)+origin
        lo,hi=T.min(1),T.max(1)
        idx=np.flatnonzero(bbox_mask(lo,hi,mn,mx))
        if not len(idx):continue
        sub=legs[bbox_mask(q.lo[legs],q.hi[legs],lo[idx].min(0),hi[idx].max(0))]
        local_pairs(q,T,lo,hi,idx,sub,base,mat,state,found)
    group_contacts(q,pk,meta,oi,state,move,found)

def read_exact(stream,n):
    data=stream.read(n)
    if len(data)!=n:raise EOFError('truncated packet (%d / %d)'%(len(data),n))
    return data
def pad(n):return (n+3)&~3

def scan_pack(q,path):
    t0=time.perf_counter()
    zipped=path.name.endswith('.gz')
    with (gzip.open(path,'rb') if zipped else path.open('rb')) as stream:
        size=struct.unpack('<I',read_exact(stream,4))[0]
        if not 0<size<=285000000:raise ValueError('bad Pack header '+str(size))
        head=json.loads(read_exact(stream,size).rstrip(b'\0'))
        if 'objs' not in head:raise ValueError('not a meshkit Pack header')
        pk=head.get('src',path.name.split('.bin')[0])
        initial=stream.tell()
        before=len(q.hits)
        scanned=instances=faces=0
        for oi,meta in sorted(enumerate(head['objs']),key=lambda x:x[1]['off']):
            work=[]
            for state,move in q.states(pk,meta):
                mn,mx=meta['min'],meta['max']
                if any(mn[i]+move[i]>q.mx[i]+EPS or mx[i]+move[i]<q.mn[i]-EPS for i in range(3)):
                    continue
                a=np.asarray(mn)+move-EPS
                b=np.asarray(mx)+move+EPS
                legs=np.flatnonzero(bbox_mask(q.lo,q.hi,a,b))
                if len(legs):work.append((state,move,legs))
            if not work:continue
            off=initial+meta['off']
            if stream.tell()!=off:stream.seek(off)
            nv,nf=meta['nv'],meta['nf']
            index_bytes=2 if nv<65536 else 4
            nv_bytes=nv*12
            nf_bytes=pad(nf*3*index_bytes)
            nt_bytes=pad(nf*2)
            data=read_exact(stream,nv_bytes+nf_bytes+nt_bytes)
            verts=np.frombuffer(data,dtype='<f4',count=nv*3).reshape(-1,3)
            f=np.frombuffer(data,dtype='<u2' if index_bytes==2 else '<u4',count=nf*3,
                            offset=nv_bytes).reshape(-1,3)
            mat=np.frombuffer(data,dtype='<u2',count=nf,offset=nv_bytes+nf_bytes)
            for tag,move,legs in work:examine(q,pk,meta,oi,verts,f,mat,tag,move,legs)
            scanned+=1
            instances+=len(work)
            faces+=nf
        q.packs[pk]={'file':path.name,'objects':len(head['objs']),'checked_objects':scanned,
                     'checked_states':instances,'triangles':int(head['count'][2]),'checked_triangles':faces,
                     'clusters':len(q.hits)-before,'seconds':round(time.perf_counter()-t0,3)}

def report(q,t0):
    q.hits.sort(key=lambda h:(RANK[h['status']],h['route'],h['chain_m'][0],h['pack'],h['object']))
    route_hits=defaultdict(list)
    counts=Counter()
    sub=defaultdict(Counter)
    for i,h in enumerate(q.hits):
        route_hits[h['route']].append(i)
        counts[h['status']]+=1
        sub[h['group']][h['status']]+=1
    for i,r in enumerate(q.routes):
        r['hits']=route_hits[i]
        r['worst']=q.hits[r['hits'][0]]['status'] if r['hits'] else 'clear'
        g=sub[r['group']]
        g['routes']+=1
        g['blocked_routes']+=int(r['worst']=='blocked')
    missing=sorted(q.expected-set(q.packs))
    no_rig=sorted(set(q.panels)-q.rigs_seen)
    panels={k:{'id':owner,'delta':rnd(delta,5),'found':k in q.rigs_seen,
               'closed_contacts':0,'open_blocks':0,'open_margin_checks':0}
            for k,(delta,owner) in q.panels.items()}
    for h in q.hits:
        if h.get('rig') in panels:
            r=panels[h['rig']]
            if h['state']=='closed':r['closed_contacts']+=1
            elif h['state']=='open':
                r['open_blocks' if h['status']=='blocked' else 'open_margin_checks']+=1
    full=not (q.invalid or missing or no_rig or q.ignored)
    return {
        'schema':'clearance/1.0',
        'complete':full,
        'result':'blocked' if counts['blocked'] else 'incomplete' if not full else
                 'review' if counts['review'] else 'no hard crossing',
        'basis':{'xyz':'project easting / northing offsets, mPD. Add (834450,816250,0) for HK1980.',
                 'avenue':'Man Cheung Street local X, Y and absolute mPD.',
                 'indices':'zero based object, triangle, route, path and leg',
                 'chain_m':'horizontal distance along this declared polyline',
                 'above_feet_m':'height above the interpolated walking plane, clipped to the probe',
                 'duplicate_routes':'Independent path, doorway, station and slope checks may share contacts.'},
        'limits':{'radius_m':q.radius,'height_m':q.height,'headroom_review_m':q.head,
                  'step_allowance_m':q.step,'extra_slope_allowance_max_m':.094,
                  'method':'Triangle clipping against continuous upright swept volume with 16-sided end caps. No ray spacing.',
                  'dynamic':'Declared door displacements evaluated shut and fully open. No transient mid-motion simulation.',
                  'scope':'Declared walking routes, entries, workstations, thresholds and lift anchors only. No inferred free-space routing.',
                  'exclusions':'No floor-support or navigation-mesh proof. Unknown moving objects need a runtime check. A contact can recur on different routes.'},
        'stats':{'routes':len(q.routes),'sweeps':len(q.legs),'walk_m':round(sum(x['walk_m'] for x in q.routes),3),
                 'blocked_routes':sum(r['worst']=='blocked' for r in q.routes),
                 'clusters':{k:counts[k] for k in RANK},'seconds':round(time.perf_counter()-t0,3),
                 'packs':len(q.packs),'checked_triangles':sum(v['checked_triangles'] for v in q.packs.values()),
                 **q.stats},
        'groups':dict(sub),'packs':q.packs,'moving_panels':panels,'missing_packs':missing,'missing_rigs':no_rig,
        'invalid':q.invalid,'skipped':q.ignored,'routes':q.routes,'findings':q.hits}

def summary(d,limit):
    print('CLEARANCE',d['result'],json.dumps(d['stats'],separators=(',',':')),flush=True)
    for name,s in d['groups'].items():
        print('  GROUP',name,'routes',s['routes'],'blocked',s['blocked_routes'],'review',s.get('review',0),
              'closed panels',s.get('door_closed',0),'grazes',s.get('graze',0),flush=True)
    selected=set()
    for status in ('blocked','review'):
        for h in d['findings']:
            if len(selected)>=limit:break
            key=(h['group'],h['pack'],h['name'],h['kind'])
            if h['status']!=status or key in selected:continue
            selected.add(key)
            print(' ',h['status'].upper(),h['path'],'leg',h['leg'],h['kind'],
                  h['pack']+'/'+h['name'][:74],h['tag'],'avenue',h['avenue'],
                  'h',h['above_feet_m'],'state',h['state'],flush=True)
    for k in ('invalid','skipped','missing_rigs','missing_packs'):
        if d[k]:print(' ',k,len(d[k]),d[k][:5],flush=True)

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',type=Path,default=ROOT/'build')
    parser.add_argument('--output',type=Path,default=ROOT/'qa'/'clearance_v1.0.json')
    parser.add_argument('--radius',type=float,default=.185)
    parser.add_argument('--height',type=float,default=1.80)
    parser.add_argument('--headroom',type=float,default=2.05)
    parser.add_argument('--step',type=float,default=.205)
    parser.add_argument('--samples',type=int,default=15)
    parser.add_argument('--strict',action='store_true')
    args=parser.parse_args(argv)
    if not (.04<args.radius<.85 and .6<=args.height<4 and 0<=args.step<args.height and args.headroom<5):
        parser.error('Check probe dimensions')
    t0=time.perf_counter()
    q=Audit(args)
    q.prepare(json.loads((args.build/'interior.json').read_text(encoding='utf-8')))
    files={p.name[:-4]:p for p in args.build.glob('*.bin')}
    files.update({p.name[:-7]:p for p in args.build.glob('*.bin.gz')})
    if not files:raise ValueError('No packed city geometry in '+str(args.build))
    for k,p in sorted(files.items()):
        try:scan_pack(q,p)
        except (ValueError,KeyError,EOFError,TypeError,IndexError,struct.error,OSError) as exc:
            bad(q,p.name+' '+type(exc).__name__+' '+str(exc)[:220])
    if not q.packs:bad(q,'No readable meshkit geometry')
    d=report(q,t0)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
    summary(d,args.samples)
    print('  REPORT',args.output,flush=True)
    return 2 if args.strict and (not d['complete'] or d['stats']['blocked_routes']) else 0

if __name__=='__main__':sys.exit(main())
