"""Central traveller. Procedural original character in metres, Z up and +Y forward.

Use a separate process with Blender 5.2.1 bpy and NumPy. The script writes
Hero.blend and Hero.glb to its own directory by default. No network, scene
images, external textures, renderer or original likeness photographs required.
"""
from pathlib import Path
from collections import defaultdict
from math import sin,cos,acos,sqrt,atan2,pi,tau,exp,radians as rad
import os,sys,time,json,struct,hashlib,tempfile
for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS',
          'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','TBB_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np

FPS = 24
PERIOD = 30
STRIDE = 1.40
H = .960
A = .095
L = -.081
P = .128
SIDES = ((-1, '.L'), (1, '.R'))

def v(x, y, z): return np.array([x,y,z], dtype=float)
def arr(a): return np.asarray(a, dtype=float)
def norm(x):
    return float(np.linalg.norm(x))
def unit(x):
    return x/max(1.e-12, norm(x))
def fx(q): return np.array([[1.,0,0],[0,cos(q),-sin(q)],[0,sin(q),cos(q)]])
def fy(q): return np.array([[cos(q),0,sin(q)],[0,1.,0],[-sin(q),0,cos(q)]])
def fz(q): return np.array([[cos(q),-sin(q),0],[sin(q),cos(q),0],[0,0,1.]])
def affine(R, a, b):
    M = np.eye(4)
    M[:3,:3] = R
    M[:3,3] = arr(b) - R @ arr(a)
    return M
def shift(p): return affine(np.eye(3), (0,0,0), p)
def apply(M,p):
    return M[:3,:3] @ p + M[:3,3]
def fromto(a, b):
    u, w = unit(a), unit(b)
    x,y,z = np.cross(u,w)
    K = np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])
    return np.eye(3) + K + (K @ K)/max(1.e-9, 1+u@w)
def smooth(x):
    t=min(max(0.,x),1.)
    return t*t*(3-2*t)
def segment(t,a,b): return smooth((t-a)/(b-a))
def hermite(t,a,b,va,vb,d0=0.,d1=0.):
    x=min(max(0.,(t-a)/(b-a)),1.)
    return va+(vb-va)*(x*x*(3-2*x))+(b-a)*x*(1-x)*((1-x)*d0-x*d1)

def skeleton():
    B = {}
    def put(n,par,h,t): B[n] = (par,arr(h),arr(t))
    put('Root',None,(0,0,0),(0,.2,0))
    put('Pelvis','Root',(0,0,H),(0,0,1.080))
    put('Lumbar','Pelvis',(0,0,1.080),(0,.007,1.263))
    put('Chest','Lumbar',(0,.007,1.263),(0,.020,1.497))
    put('Neck','Chest',(0,.020,1.497),(0,.035,1.576))
    put('Head','Neck',(0,.035,1.576),(0,.035,1.765))
    for s,end in SIDES:
        put('Clavicle'+end,'Chest',(0,.020,1.448),(s*.197,.003,1.455))
        put('UpperArm'+end,'Clavicle'+end,(s*.197,.003,1.455),(s*.267,-.032,1.140))
        put('Forearm'+end,'UpperArm'+end,(s*.267,-.032,1.140),(s*.290,.046,.863))
        put('Hand'+end,'Forearm'+end,(s*.290,.046,.863),(s*.297,.078,.711))
        put('Thigh'+end,'Pelvis',(s*.093,0,H),(s*.089,.022,.52))
        put('Shin'+end,'Thigh'+end,(s*.089,.022,.52),(s*.084,0,A))
        put('Foot'+end,'Shin'+end,(s*.084,0,A),(s*.084,P,.032))
        put('Ball'+end,'Foot'+end,(s*.084,P,.032),(s*.084,.199,.031))
    return B
BONES=skeleton()


# The larger joints keep the production bind transforms. Distal joints are
# independent, with named left/right chains to support retargeting.
FINGERS=('Thumb','Index','Middle','Ring','Little')
def digit_profile(sign,j):
    if j==0:
        a=arr([[282,86,824],[261,111,800],[253,123,773],[247,118,749]])
    else:
        q=j-1
        y=(104.0,82.5,61,41.7)[q]
        z=(770,766,770,776)[q]
        reach=(77,82,77,63)[q]
        drift=(5,3,1,-2)[q]
        # Rest curl is relaxed, with the little finger slightly more cupped.
        a=arr([[290,y,z],[288,y+drift*.49,z-reach*.453],
               [282-q*1.35,y+drift*.83,z-reach*.794],
               [269-q*1.95,y+drift,z-reach]])
    a[:,0]*=sign
    return a*.001

def bone_label(j,k,suffix):
    return FINGERS[j]+'.%02d'%(k+1)+suffix

def complete_skeleton(body):
    out=dict(body)
    for side,suffix in SIDES:
        for j in range(5):
            a=digit_profile(side,j)
            for k in range(3):
                par=('Hand'+suffix) if k==0 else bone_label(j,k-1,suffix)
                out[bone_label(j,k,suffix)]=(par,a[k],a[k+1])
    out['Satchel']=('Pelvis',v(.126,-.131,1.008),v(.126,-.131,.872))
    return out

BONES=complete_skeleton(BONES)

def sole(s,elapsed):
    """Roll about heel contact then ball contact, followed by a C1 swing."""
    t=elapsed/PERIOD + (0.5 if s>0 else 0)
    p=t%1.
    foot=STRIDE*(elapsed/PERIOD-p) + .3158
    yaw=-s*.061
    heading=fz(yaw)
    origin=v(s*.079,foot,0)
    ankle0=v(s*.084,0,A)
    ca=v(0,0,A)
    b=.571
    u=.701
    def roll(pivot, q):
        pin = v(0,pivot,0)
        return pin+fx(q)@(ca-pin)
    def pitch(t):return -rad(68)*segment(t,.40,.662)
    if p<b:
        heel=p<.075
        alpha=rad(10.5)*(1-segment(p,0,.075)) if heel else pitch(p)
        off=roll(L if heel else P,alpha)
        beta=alpha if heel else 0.
    else:
        q=pitch(b)
        back=roll(P,q)
        front=roll(L,rad(10.5))+heading.T@v(0,STRIDE,0)
        qv=(pitch(b+.00001)-q)/.00001
        dy=(roll(P,pitch(b+.00001))-back)/.00001
        if p<u:
            y=hermite(p,b,u,back[1],.627,dy[1],3.494)
            z=hermite(p,b,u,back[2],.19055,dy[2],.49)
        else:
            y=hermite(p,u,1.,.627,front[1],3.494,0)
            z=hermite(p,u,1.,.19055,front[2],.49,0)
        if p<.735:alpha=hermite(p,b,.735,q,rad(-25),qv,4.5)
        else:alpha=hermite(p,.735,1.,rad(-25),rad(10.5),4.5,0)
        beta=alpha*segment(p,.642,.812)
        off=v(s*.022*sin(pi*(p-b)/(1-b))**2+front[0]*segment(p,b,1.),y,z)
    end=origin+heading@off
    M=affine(heading@fx(alpha),ankle0,end)
    toe=v(s*.084,P,0.)
    T=affine(heading@fx(beta),toe,apply(M,toe))
    return M,T,p

def pose_at(elapsed):
    """Analytic rigid transforms from rest to pose for linear-blend skinning."""
    t=elapsed/PERIOD
    a=t*tau
    S,C=sin(a),cos(a)
    dY=STRIDE*t
    D={'Root':shift(v(0,dY,0))}
    hip=v(-.028*sin(a-.12), dY+.005*sin(2*a-.3), .9321-.01755*cos(2*a)+.00086*sin(2*a)+.00203*cos(4*a)+.00087*sin(4*a))
    D['Pelvis']=affine(fz(-.132*C) @ fy(.049*S) @ fx(-.032),v(0,0,H),hip)
    def carry(name,R):
        parent,h,tail=BONES[name]
        D[name]=affine(R,h,apply(D[parent],h))
    carry('Lumbar',fz(-.036*C)@fy(.017*S)@fx(-.087+.014*sin(2*a-.41)))
    carry('Chest',fz(.110*cos(a-.27))@fy(-.032*S)@fx(-.068+.014*sin(2*a-.87)))
    carry('Neck',fz(.039*C)@fy(-.015*S)@fx(-.04+.011*sin(2*a-1.08)))
    look=segment(elapsed,18,32)*(1-segment(elapsed,46,63))
    carry('Head',fz(.023*C+.212*look)@fy(.019*look)@fx(-.034+.012*sin(2*a-1.36)+.029*look))
    for s,suf in SIDES:
        swing=s*cos(a-.15)
        carry('Clavicle'+suf,D['Chest'][:3,:3] @ fy(-s*.023*sin(2*a)))
        carry('UpperArm'+suf,fz(.062*C)@fy(-s*.028)@fx(.308*swing-.025))
        carry('Forearm'+suf,fz(.057*C)@fy(-s*.030)@fx(.365*s*cos(a-.33)+.052+.041*sin(2*a)))
        carry('Hand'+suf,fz(-s*.04)@fy(s*.025)@fx(.306*s*cos(a-.45)+.061))
        anchor,tip,p=sole(s,elapsed)
        _,hip0,k0=BONES['Thigh'+suf]
        _,_,a0=BONES['Shin'+suf]
        b=apply(D['Pelvis'],hip0)
        c=apply(anchor,a0)
        h=norm(k0-hip0)
        f=norm(a0-k0)
        length=norm(c-b)
        if not abs(h-f)<length<h+f:
            raise ValueError(f'Unreachable ankle at frame offset {elapsed}, {s}: {length:.6f} / {h+f:.6f}')
        e=unit(c-b)
        pole=v(.069*s,1.,0.)
        lateral=unit(pole-(pole@e)*e)
        along=(h*h-f*f+length*length)/(2*length)
        bent=sqrt(max(0.,h*h-along*along))
        k=b+e*along+lateral*bent
        D['Thigh'+suf]=affine(fromto(k0-hip0,k-b),hip0,b)
        D['Shin'+suf]=affine(fromto(a0-k0,c-k),k0,k)
        D['Foot'+suf]=anchor
        D['Ball'+suf]=tip
    return D

# Mesh sources. Each mesh owns named material groups and at most four weights per vertex.
MATERIALS={
'Indigo':('113d43',.53,.0,.10),'Drill':('1a494d',.56,.0,.05),'Raw':('30343a',.77,.0,.0),
'Seam':('285157',.64,.0,.02),'Thread':('377275',.65,.0,.0),'PantsSeam':('414347',.76,.0,.0),
'Inlay':('172327',.65,.0,.0),'Stripe':('1b3638',.63,.0,.0),'Binding':('777e7b',.52,.12,.0),
'Leather':('363531',.55,.0,.05),'Strap':('292e31',.68,.0,.0),'Wax':('554c41',.53,.0,.06),
'Vinyl':('1d2429',.42,.02,.09),'Rubber':('292c2f',.73,.0,.0),
'EPS':('deddd3',.38,.0,.05),'Shell':('f7f5e9',.33,.0,.1),
'Steel':('879496',.43,.62,.03),'Nickel':('c2cccd',.18,.8,.07),'Brass':('ba9b62',.35,.60,.08),
'Amber':('e7a13e',.49,.04,.05),'Warning':('cb7b28',.43,.08,.0),'Lens':('304458',.13,.52,.37),
'Tread':('c9c7ba',.77,.02,.0),'Foam':('e6e5dc',.66,.0,.0),'Trainer':('f3f1e9',.65,.0,.0),
'Cut':('d3d4d0',.61,.0,.0),'Lace':('f3f2ed',.80,.0,.0),
'Portrait':('cf9477',.49,.0,.018),'Skin':('cf9477',.49,.0,.018),'Ear':('b27358',.56,.0,.0),'Nose':('cc8e6f',.59,.0,.0),
'Lips':('ae695a',.52,.0,.06),'Crease':('714235',.7,.0,.0),'Cuticle':('db9d83',.45,.0,.04),
'Hair':('191615',.55,.0,.012),'Under':('100f0f',.63,.0,.0),'Tuft':('241f1c',.55,.0,.012),
'Glint':('352b25',.55,.0,.018),'Brow':('302520',.64,.0,.0),'Iris':('34251f',.23,.0,.21),
'Pupil':('151516',.19,.0,.19),'Lid':('a76951',.61,.0,.0),'Sclera':('c7b6a5',.34,.0,.15),
'RimInk':('39302a',.23,.73,.11),'RimGold':('c8ac7e',.245,.72,.10),'Tee':('191b1d',.75,.0,.01),
'Clear':('aec9cf',.085,.04,.28),'Silver':('dce3e3',.19,.78,.15)}
MATERIALS.update({
'Pore':('b2775e',.59,.0,.0),'NailTip':('ebc7af',.39,.0,.08),
'Pearl':('e6e2d6',.48,.0,.035),'Ivory':('f7f5ea',.50,.0,.03),
'Webbing':('2e3032',.67,.0,.03),'Oxide':('63594c',.41,.69,.09),
'CoatedNylon':('212a2b',.54,.0,.04),'Rib':('21454a',.76,.0,.01),
'LensEdge':('abbac2',.149,.0,.17)})
def blend(a,b,t): 
    if t<1e-5:return a
    if t>1-1e-5:return b
    return ((a,1.-t),(b,t))
def weights(w,p):
    x=(w(*p) if callable(w) else w)
    if isinstance(x,str):return ((x,1.),)
    return x
def cap(x,a): return (abs(x)**a if x>=0 else -abs(x)**a)
def axis(n):
    d=unit(arr(n))
    u=unit(np.cross(v(0,0,1) if abs(d[2])<.90 else v(0,1,0), d))
    return u,np.cross(d,u),d
def arc(n):return [tau*i/n for i in range(n)]
def span(start,stop,step):
    return np.linspace(start,stop,int(np.ceil(abs(stop-start)/step))+1)
def remap(z,table):return float(np.interp(z,*zip(*table)))

class Cloth:
    """Ring profile with slope-limited Hermite interpolation of local sections."""
    def __init__(self,rows,warp=None,exponent=1.,tilt=None):
        self.rows=arr(rows)
        self.z=self.rows[:,0]
        self.P=self.rows[:,1:]
        self.warp=warp
        self.exp=exponent
        self.tilt=tilt
        M=np.diff(self.P,axis=0)/np.diff(self.z)[:,None]
        common=np.minimum(np.abs(M[:-1]),np.abs(M[1:]))*2
        av=(M[:-1]+M[1:])*.5
        self.T=np.r_[M[:1],np.where(M[:-1]*M[1:]<=0,0.,np.clip(av,-common,common)),M[-1:]]
        self.cache={}
    def section(self,z):
        if z not in self.cache:
            i=max(0,min(len(self.z)-2,int(np.searchsorted(self.z,z)-1)))
            A,B=self.z[i:i+2]; a,b=self.P[i:i+2]; da,db=self.T[i:i+2]
            t=max(0,min(1,(z-A)/(B-A)))
            self.cache[z]=a+(b-a)*(t*t*(3-2*t))+(B-A)*t*(1-t)*((1-t)*da-t*db)
        return self.cache[z]
    def __call__(self,q,z,extra=0.):
        x0,y0,w,depth=self.section(z)
        u=cap(cos(q),self.exp);w2=cap(sin(q),self.exp)
        m=extra+(self.warp(q,z) if self.warp else 0.)
        p=v(x0+u*(w+m),y0+w2*(depth+m),z)
        return self.tilt(q,z,p) if self.tilt else p

class Parts:
    def __init__(self,name):
        self.name=name
        self.v=[]; self.f=[]; self.tags=[]; self.w=[]; self.smooth=[]
    def add(self,coords,faces,m,w,shaded=True):
        n=len(self.v)
        self.v.extend(coords)
        self.w.extend(weights(w,p) for p in coords)
        self.f.extend(tuple(i+n for i in f) for f in faces)
        self.tags.extend([m]*len(faces) if isinstance(m,str) else m)
        self.smooth.extend([shaded]*len(faces) if isinstance(shaded,bool) else shaded)
    def grid(self,rows,m,w,loop=True,caps=True,flip=False,shaded=True):
        N=len(rows[0]);K=len(rows)
        faces=[]
        for j in range(K-1):
            a=N*j
            for i in range(N if loop else N-1):
                b=a+i;c=a+(i+1)%N
                faces.append((b,c,c+N,b+N))
        if caps and loop:
            faces+=[tuple(reversed(range(N))),tuple(range(N*(K-1),N*K))]
        if flip:faces=[f[::-1] for f in faces]
        self.add([p for row in rows for p in row],faces,m,w,shaded)
    def form(self,F,zz,m,w,N=40,d=0.,caps=True):
        self.grid([[F(q,z,d) for q in arc(N)] for z in zz],m,w,caps=caps)
    def band(self,F,qs,zz,m,w,d=.001,edge=0.,flip=False):
        rows=[[F(q,z,d) for q in qs] for z in zz]
        self.grid(rows,m,w,False,False,flip)
        if edge>0:
            rim=rows[0]+[r[-1] for r in rows[1:-1]]+rows[-1][::-1]+[r[0] for r in rows[-2:0:-1]]
            self.path(rim,edge,'Seam',w,5,True)
    def ell(self,c,r,m,w,N=16,K=10,R=None):
        base=arr(c)
        rr=arr(r)
        M=R if R is not None else np.eye(3)
        self.grid([[base+M@(rr*v(cos(a)*cos(q),cos(a)*sin(q),sin(a))) for q in arc(N)] for a in np.linspace(-1.501,1.501,K)],m,w)
    def box(self,c,d,m,w,R=None,b=.0):
        a,y,h=arr(d)*.5
        M=R if R is not None else np.eye(3)
        ctr=arr(c)
        r=min(b,a*.76,y*.76,h*.76)
        if not r:
            self.grid([[ctr+M@v(s*a,t*y,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in (-h,h)],m,w,shaded=False)
            return
        def ring(z,k):
            pts=[]
            for i,(s,t) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for j in range(4):
                    theta=(i+j/3)*pi/2
                    pts.append(ctr+M@v(s*(a-r)+k*cos(theta),t*(y-r)+k*sin(theta),z))
            return pts
        self.grid([ring(z,k) for z,k in ((-h,r*.15),(-h+r*.32,r*.74),(-h+r,r),(h-r,r),(h-r*.32,r*.74),(h,r*.15))],m,w)
    def path(self,pts,r,m,w,N=8,loop=False):
        path=[arr(p) for p in pts]
        size=len(path)
        rings=[]
        for i,c in enumerate(path):
            delta=path[(i+1)%size if loop else min(size-1,i+1)]-path[i-1 if loop else max(i-1,0)]
            T=unit(delta)
            if i==0: u,y,T=axis(T)
            else:y=unit(np.cross(T,u));u=np.cross(y,T)
            radius=r if np.isscalar(r) else r[i]
            rings.append([c+radius*(u*cos(q)+y*sin(q)) for q in arc(N)])
        if loop:rings.append(rings[0])
        self.grid(rings,m,w,caps=not loop)
    def disk(self,c,n,r,h,m,w,N=16):
        d=unit(arr(n))*h*.5
        u,y,T=axis(n)
        self.grid([[arr(c)+s*d+r*(u*cos(q)+y*sin(q)) for q in arc(N)] for s in (-1,1)],m,w,shaded=False)

def folds(seams,base=.00046):
    """Compression folds run along stress lines. Each is a ridge and a shallow trough."""
    def wr(q,z):
        out=base*(sin(q*5+z*17)+.5*cos(q*9-z*7)+.32*sin(q*15+z*36))
        for center,az,slope,width,amp,fall in seams:
            if abs(z-center)>abs(slope)+width*4:continue
            t=q-az
            facing=(.5+.5*cos(t))**fall
            f=(z-center-slope*sin(t)-.16*slope*sin(2*t+.55))/width
            out+=amp*facing*(exp(-f*f)-.89*exp(-1.21*(f-.95)**2))
        return out
    return wr
def patch(q,z,width,height,count=16,k=8,rounded=.089):
    def edges(i):
        t=i/(k-1)
        y=z+(t-.5)*height
        u=.5-min(1.,max(0.,(abs(t-.5)-.30)*5))**2*rounded
        return [(q+width*u*x,y) for x in np.linspace(-1.,1.,count)]
    return [edges(i) for i in range(k)]
def applique(mesh,F,q,z,width,height,m,w,d=.004,flap=False):
    """Padded fabric panel with a folded perimeter and top stitch."""
    rows=patch(q,z,width,height)
    def probe(row,j):
        a,t=rows[row][j]
        off=d+.0028*sin(pi*j/(len(rows[0])-1))*sin(pi*row/(len(rows)-1))
        if flap:off+=.002*(1-row/(len(rows)-1))
        return F(a,t,off)
    top=[[probe(r,j) for j in range(len(rows[r]))] for r in range(len(rows))]
    mesh.grid(top,m,w,False,False)
    rim=top[0]+[r[-1] for r in top[1:-1]]+top[-1][::-1]+[r[0] for r in top[-2:0:-1]]
    mesh.path(rim,.00116,'Seam',w,6,True)
    inside=patch(q,z,width*.925,height*.89)
    edge=inside[0]+[r[-1] for r in inside[1:-1]]+inside[-1][::-1]+[r[0] for r in inside[-2:0:-1]]
    mesh.path([F(a,t,d+.0014) for a,t in edge],.00044,'Thread',w,5,True)
    inner=[F(a,t,.00015) for a,t in rows[0]+[r[-1] for r in rows[1:-1]]+rows[-1][::-1]+[r[0] for r in rows[-2:0:-1]]]
    mesh.grid([inner,rim],m,w,caps=False)


def trunk_weight(x,y,z):
    if z<1.167:return blend('Pelvis','Lumbar',segment(z,1.012,1.159))
    if z<1.355:return blend('Lumbar','Chest',segment(z,1.172,1.344))
    return blend('Chest','Clavicle.R' if x>0 else 'Clavicle.L',segment(abs(x),.095,.218)*segment(z,1.36,1.49)*.73)


def _curve(p,t):
    # Chord-based interpolant, clamped endpoints.
    if t>=1.:return arr(p[-1]).copy()
    a=max(0.,t*(len(p)-1));i=int(a);u=a-i
    A,B,C,D=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
    return B+.5*u*((C-A)+u*((2*A-5*B+4*C-D)+u*(-A+3*B-3*C+D)))

def _weld(m,scale=1.e7):
    seen={};vv=[];ww=[];idx=[]
    for p,w in zip(m.v,m.w):
        key=tuple(round(float(x)*scale) for x in p)
        i=seen.get(key)
        if i is None:
            i=len(vv);seen[key]=i;vv.append(p);ww.append(w)
        idx.append(i)
    m.v=vv;m.w=ww;m.f=[tuple(idx[i] for i in face) for face in m.f]

def _combine(a,b,u):
    aa=weights(a,v(0,0,0));bb=weights(b,v(0,0,0))
    result=defaultdict(float)
    for k,s in aa:result[k]+=s*(1-u)
    for k,s in bb:result[k]+=s*u
    return tuple((k,t) for k,t in result.items() if t>1e-7)

def raglan(B,details,body):
    """One continuous shell with openings for the collar, cuffs and waistband."""
    N=68;top=1.489;bottom=1.264;mid=(top+bottom)*.5;half=(top-bottom)*.5
    # Closed torso arcs below/above armholes. The open sectors attach directly
    # to the sleeve cap. The welded shell has no buried intersecting shoulders.
    grid=[(z,0.) for z in span(.997,bottom,.004)[:-1]]
    grid.extend((mid-half*cos(a),.817*sin(a)) for a in np.linspace(0.,pi,N//2+1))
    grid.extend((z,0.) for z in span(top,1.514,.0026)[1:])
    for back in (0,pi):
        rows=[[body(q+back,z) for q in np.linspace(t,pi-t,51)] for z,t in grid]
        B.grid(rows,'Indigo',trunk_weight,False,False)
    for s,suffix in SIDES:
        upper='UpperArm'+suffix;fore='Forearm'+suffix;hand='Hand'+suffix
        def skin(x,y,z):
            if z<1.:return blend(hand,fore,segment(z,.825,.905))
            return blend(fore,upper,segment(z,1.055,1.211))
        q=pi if s<0 else 0.
        wrinkle=folds([
            (.928,q,.012,.006,.0023,4),(.943,q+.9,-.026,.010,.0053,3),
            (.954,q-.24,.026,.011,.0063,2),(.973,q-1.31,.052,.008,.0039,3),
            (.983,q+.63,-.022,.008,.0046,2),(1.006,q+1.22,-.036,.011,.0041,3),
            (1.037,q+.71,.026,.010,.0048,3),(1.071,q-1.50,.023,.014,.006,4),
            (1.093,q+1.40,-.026,.010,.0055,3),(1.108,1.3,-.033,.008,.0041,4),
            (1.133,1.55,.016,.011,.0064,3),(1.151,1.36,.022,.010,.0065,3),
            (1.174,1.68,-.030,.016,.0061,3),(1.19,q,.014,.010,.0031,1)
        ],.00073)
        sleeve=Cloth([(.859,s*.289,.045,.035,.043),(.879,s*.288,.040,.036,.044),
            (.907,s*.285,.034,.040,.047),(.916,s*.284,.032,.046,.053),
            (.938,s*.279,.027,.057,.061),(.993,s*.274,.012,.059,.063),
            (1.051,s*.268,-.014,.063,.066),(1.104,s*.263,-.025,.066,.070),
            (1.146,s*.259,-.030,.064,.071),(1.207,s*.249,-.024,.068,.073)],wrinkle,.956)
        def angle(a):return a if s>0 else pi-a
        T=arc(N)
        cap_paths=[];ends=[]
        for a in T:
            k=cos(a);h=sin(a)
            ax=.817*h if s>0 else pi-.817*h
            origin=body(ax,mid+half*k)
            ends.append(weights(trunk_weight,origin))
            def midpt(outside,inside,r,cy,high,low,amt):
                t=.5+.5*k
                wr=.0028*sin(3*a+amt)*sin(a+.82)+.0018*sin(5*a+amt*.56)
                return v(s*(outside*t+inside*(1-t)+wr*k),cy+h*(r+wr),high*t+low*(1-t)+wr*.23)
            cap_paths.append([origin,
                midpt(.172,.189,.090,.004,1.487,1.252,.5),
                midpt(.225,.189,.087,.003,1.474,1.242,2.3),
                midpt(.263,.187,.083,.001,1.438,1.232,4.4),
                midpt(.284,.185,.079,-.005,1.369,1.222,4.9),
                midpt(.297,.183,.076,-.013,1.283,1.215,5.8),
                sleeve(angle(a),1.207)])
        rows=[];ww=[]
        for t in np.linspace(0.,1.,41):
            row=[]
            for j,a in enumerate(T):
                p=_curve(cap_paths[j],t)
                k=segment(t,0.,.92)
                folds_at_arm=.0035*sin(5*a+12*t)+.0019*sin(9*a-13*t)
                p+=v(s*cos(a),sin(a),.25)*(folds_at_arm*sin(pi*t)**2)
                row.append(p)
                ww.append(_combine(ends[j],upper,k))
            rows.append(row)
        for z in span(1.207,.859,.0036)[1:]:
            row=[sleeve(angle(a),z) for a in T]
            ww.extend(weights(skin,p) for p in row)
            rows.append(row)
        first=len(B.v); B.grid(rows,'Indigo',upper,caps=False,flip=s>0)
        B.w[first:]=ww
        # The topstitch follows the same ring and interpolated joint weights.
        rim=[p+unit(v(s*(p[2]-mid),p[1]-.005,p[2]-mid))*.0012 for p in rows[1]]
        details.path(rim,.0010,'Seam',trunk_weight,6,True)
        details.form(sleeve,span(.859,.913,.0037),'Stripe',skin,64,.0016,False)
        for z in (.859,.862,.909,.912):
            details.path([sleeve(a,z,.00168) for a in arc(60)],.00112,'Inlay',skin,7,True)
        for a in arc(69):
            details.path([sleeve(a+.012*cos(29*z),z,.00193) for z in np.linspace(.861,.911,9)],
                         .00059,'Rib',skin,5)
        # Sleeve seam and twin-needle detail.
        for a,r,material in ((q+.66,.0011,'Seam'),(q+.723,.00054,'Thread')):
            details.path([sleeve(a,z,.00125) for z in span(.916,1.202,.004)],r,material,skin,6)
    _weld(B)


def courier_bag(shoulder):
    """Cloth sling follows front, rear and shoulder. A separate pivot supports the bag."""
    bag=Parts('03_Crossbody')
    R=fz(.56)@fy(-.118)
    center=v(.124,-.138,.936)
    root='Satchel'
    def at(x,y,z):return center+R@v(x,y,z)
    def strap(t,h,side,offset=0.):
        z=1.003+t*.463
        # Correct the horizontal component for the webbing's angle.
        x=.134-.268*t+h
        _,_,r,b=shoulder.section(z)
        a=side*acos(cap(max(-.99,min(.99,x/r)),1/.94))
        return shoulder(a,z,.0047+offset)+v(0.,side*.0034,0.)
    width=.0225
    # Sewn border and reinforcing thread, with individually detailed adjuster.
    for side in (-1,1):
        T=np.linspace(.0,1.,96)
        rows=[[strap(t,h,side) for h in np.linspace(-width,width,9)] for t in T]
        bag.grid(rows,'Webbing',trunk_weight,False,False,side>0)
        for h in (-width,width):
            bag.path([strap(t,h,side) for t in T],.00147,'Vinyl',trunk_weight,7)
            bag.path([strap(t,h*.84,side,.00052) for t in T],.00046,'Wax',trunk_weight,5)
        # The strap wraps around the side of the hip before reaching its swivel.
        def attach(t,h):
            start=strap(0.,h,side)
            if side>0:
                p=[start,v(.183+.45*h,.066,.994-.45*h),v(.195+.19*h,.001,.991-.73*h),
                   v(.201+.12*h,-.042,.994-.66*h),at(.085+.16*h,0.,.075-.64*h)]
            else:
                p=[start,v(.119+.96*h,-.137,1.003+.28*h),v(.079+.86*h,-.168,1.008+.42*h),
                   v(.053+.67*h,-.18,1.005+.55*h),at(-.085+.25*h,0.,.075+.64*h)]
            return _curve(p,t)
        first=len(bag.v)
        rows=[[attach(t,h) for h in np.linspace(-width,width,8)] for t in np.linspace(.0,1.,27)]
        bag.grid(rows,'Webbing',root,False,False,side<0)
        bag.w[first:]=[weights(blend('Pelvis',root,segment(t,.13,.97)),None) for t in np.linspace(.0,1.,27) for h in range(8)]
        for h in (-width,width):
            start=len(bag.v)
            bag.path([attach(t,h) for t in np.linspace(0.,1.,24)],.00134,'Vinyl',root,6)
            bag.w[start:]=[weights(blend('Pelvis',root,segment(t,.13,.97)),None) for t in np.linspace(0.,1.,24) for j in range(6)]
    def over(t,h):
        a=strap(1,h,-1);b=strap(1,h,1)
        return a+(b-a)*t+v(-.003,0.,.0285+.182*h)*sin(pi*t)**.76
    bag.grid([[over(t,h) for h in np.linspace(-width,width,9)] for t in np.linspace(0.,1.,31)],'Webbing',trunk_weight,False,False)
    for h in (-width,width):
        bag.path([over(t,h) for t in np.linspace(0.,1.,36)],.00139,'Vinyl',trunk_weight)
    pos=strap(.714,.0,1,.004)
    M=fy(-.50)
    def buckle(x,y,z):return pos+M@v(x,y,z)
    loop=[buckle(.025*cap(cos(a),.24),0.,.021*cap(sin(a),.24)) for a in arc(48)]
    bag.path(loop,.0031,'Oxide',trunk_weight,10,True)
    for h in (-.018,.018):
        bag.path([buckle(x,0.,h) for x in (-.023,.023)],.00233,'Oxide',trunk_weight,8)
    bag.box(buckle(.0,.001,0.),(.051,.0057,.0082),'Oxide',trunk_weight,M,.0011)
    bag.box(buckle(.0,.0045,0.),(.036,.0018,.0033),'Steel',trunk_weight,M,.00038)
    # Gusseted, slightly uneven textile body. Local -Y faces away from the wearer.
    def case(q,t,extra=0.,small=False):
        x,z=cap(cos(q),.275),cap(sin(q),.279)
        a,b=(.083,.068) if small else (.092,.094)
        bulge=(1.-x*x)*(1.-z*z)
        y=(-.043+.013*t if small else .034*t)
        d=.0018*sin(4*q+.8*t)+.00086*cos(q*7-.48*t)
        return at((a+extra+d)*x,y+.0016*cos(q*3+.32*t),(b+extra+d)*z-(.009 if small else 0.))
    for small,tex in ((False,'CoatedNylon'),(True,'Webbing')):
        ring=arc(80)
        sides=[[case(q,t,(1-t*t)*.0021,small) for q in ring] for t in np.linspace(-1,1,11)]
        bag.grid(sides,'Leather' if not small else 'CoatedNylon',root,caps=False,flip=True)
        for sign in (-1,1):
            border=sides[0 if sign<0 else -1]
            bag.path(border,.00186,'Vinyl',root,7,True)
            mid=at(0,(-.043+.013*sign if small else .034*sign),-.009 if small else 0.)
            rows=[]
            for t in np.linspace(1.,.0045,12):
                row=[]
                for j,edge in enumerate(border):
                    q=ring[j]
                    bump=(.0044+.0016*sin(4*q+t)+.00043*sin(17*q+2*t))*(1.-t*t)
                    row.append(mid+t*(edge-mid)+R@v(0,sign*bump,0))
                rows.append(row)
            bag.grid(rows,tex,root,caps=False,flip=sign>0)
            bag.add(rows[-1],[tuple(range(len(ring))) if sign<0 else tuple(reversed(range(len(ring))))],tex,root)
            if sign<0:
                bag.path([mid+(p-mid)*.946+R@v(0,-.0013,0) for p in border],.00047,'Wax',root,5,True)
    # Upper zip sweeps over both corners. Rivets are separate from the sliders.
    zipper=[case(a,-.24,.0043) for a in np.linspace(-.101,pi+.101,99)]
    bag.path(zipper,.0021,'Vinyl',root,9)
    for q in np.linspace(-.09,pi+.09,63):
        p=case(q,-.24,.0055)
        bag.ell(p,(.0015,.0023,.0015),'Oxide',root,7,4,R)
    for y,z,x in ((-.060,.016,-.026),(-.038,.066,.038)):
        row=[at(i,y+.0018*(i/.076)**2,z+.003*cos(i*21)) for i in np.linspace(-.071,.071,51)]
        bag.path(row,.00239,'Vinyl',root,8)
        for t in np.linspace(-.066,.066,41):
            bag.box(at(t,y-.00168,z+.003*cos(t*21)),(.00169,.00121,.0021),'Oxide',root,R)
        bag.box(at(x,y-.0021,z),(.009,.006,.012),'Steel',root,R,.0016)
        loop=[at(x+.004*cap(cos(a),.34),y-.0076,z-.008+.011*cap(sin(a),.34)) for a in arc(23)]
        bag.path(loop,.00131,'Nickel',root,7,True)
        bag.box(at(x,y-.007,z-.018),(.009,.0034,.018),'Leather',root,R,.001)
    for side in (-1,1):
        loop=[at(side*.09+.008*cos(a),.006*sin(a),.073+.017*sin(a)) for a in arc(26)]
        bag.path(loop,.0024,'Oxide',root,8,True)
        bag.box(at(.093*side,0.,.051),(.009,.025,.033),'Leather',root,R,.002)
        bag.disk(at(.097*side,0.,.045),R@v(side,0,0),.0039,.002,'Steel',root,13)
    bag.box(at(-.044,-.061,-.042),(.048,.0025,.015),'Leather',root,R,.0009)
    for a in (-.061,-.027):
        bag.disk(at(a,-.0627,-.042),R@v(0,-1,0),.0016,.00085,'Oxide',root,10)
    return bag


def hands():
    G=Parts('04_Hands')
    for s,end in SIDES:
        h='Hand'+end
        fore='Forearm'+end
        def _skin(x,y,z):return blend(h,fore,segment(z,.816,.89))
        def pose_palm(q,z,p):
            x,y,k=p
            ridge=exp(-((z-.772)/.023)**2)*max(0.,s*cos(q))**2
            thenar=exp(-((z-.805)/.021)**2-((y-.102)/.027)**2)
            return p+v(s*(.0019*cos(285*(y-.021))*ridge-.0067*thenar),.0039*thenar,0)
        palm=Cloth([
           (.753,s*.284,.082,.010,.023),(.761,s*.287,.078,.014,.034),
           (.772,s*.290,.075,.018,.044),(.787,s*.289,.071,.019,.046),
           (.803,s*.289,.067,.021,.043),(.819,s*.289,.059,.020,.039),
           (.845,s*.288,.050,.023,.034),(.863,s*.289,.045,.025,.034),
           (.887,s*.286,.041,.029,.038)],None,.86,pose_palm)
        G.form(palm,span(.753,.887,.0029),'Skin',_skin,46)
        # Extensor tendons lie below the skin. The ridges fade into the cuff.
        for j in range(4):
            path=[]
            for t in np.linspace(0.,1.,19):
                ang=(.83-.505*j)*(.42+.58*t)
                z=.851-(.075-.003*j)*t
                path.append(palm(ang if s>0 else pi-ang,z,.00007))
            G.path(path,[.00017+.00077*sin(t*pi)**.75 for t in np.linspace(0.,1.,19)],'Skin',_skin,7)
        for j in range(5):
            path=digit_profile(s,j)
            knots=[bone_label(j,i,end) for i in range(3)]
            width=(.0138,.0103,.0105,.0098,.0089)[j]
            def finger_weight(t):
                if t<.32:return blend(h,knots[0],segment(t,.016,.32))
                if t<1.5:return blend(knots[0],knots[1],segment(t,.745,1.237))
                return blend(knots[1],knots[2],segment(t,1.76,2.224))
            def sample(t):
                if t<0.:return path[0]+t*(path[1]-path[0])
                return _curve(path,t/3.)
            def section(t):
                p=sample(t);along=unit(sample(min(3.,t+.017))-sample(t-.017))
                normal=unit(v(float(s),.0,-.11)) if j else unit(v(.19*s,1.0,-.17))
                side=unit(np.cross(along,normal));out=unit(np.cross(side,along))
                sz=width*(1.0-.200*t/3.+.106*exp(-((t-.925)/.21)**2)+
                    .067*exp(-((t-1.95)/.21)**2)+.105*exp(-((t-.16)/.43)**2))
                if t>2.569:sz*=sqrt(max(.007,1.-((t-2.569)/.431)**2))
                return p,np.stack((out,side,along),axis=1),sz
            data=[];weights0=[]
            for t in np.r_[np.linspace(-.16,2.46,28),np.linspace(2.52,3.,15)]:
                p,M,r=section(t)
                data.append([p+M@v(r*(1.+.055*(1.-cos(a)))*cos(a),r*.938*sin(a),0) for a in arc(19)])
                weights0.extend([weights(finger_weight(t),p)]*19)
            a0=len(G.v);G.grid(data,'Skin',h);G.w[a0:]=weights0
            # Nail plate, cuticle and narrow pale free edge.
            rows=[]
            for t in np.linspace(2.235,2.874,13):
                p,M,r=section(t)
                unit_t=(t-2.235)/.639
                spread=.72*(.67+.33*max(0.,sin(pi*unit_t))**.38)
                rows.append([p+M@v(r*cos(a)+.00031,r*.939*sin(a),.00018*cos(a)) for a in np.linspace(-spread,spread,13)])
            G.grid(rows,'Cuticle',knots[2],False,False)
            G.path(rows[-1],.00034,'NailTip',knots[2],6)
            G.path(rows[0],.00024,'Skin',knots[2],6)
            for t in (.942,1.065,1.961):
                p,M,r=section(t)
                G.path([p+M@v(r*(1.+.055*(1.-cos(a)))*cos(a),r*.939*sin(a),.00036*cos(3*a))
                    for a in np.linspace(-.716,.716,11)],.00018,'Pore',finger_weight(t),5)
    return G

def torso():
    B=Parts('02_JacketTrim')
    shell=Parts('01_SeaGlassJacket')
    w=trunk_weight
    wr=folds([
      (1.052,4.8,.032,.020,.012,2),(1.088,3.95,-.045,.016,.015,3),
      (1.113,.2,-.046,.016,.013,3),(1.162,4.8,.057,.017,.010,3),
      (1.128,1.38,.031,.013,.009,6),(1.216,2.0,-.034,.018,.009,5),
      (1.252,3.55,.061,.017,.009,5),(1.302,2.7,-.056,.016,.011,6),
      (1.322,.35,.050,.022,.009,8),(1.357,4.95,.035,.021,.006,5),
      (1.433,4.9,-.035,.013,.006,4),(1.46,1.77,.015,.012,.004,6)])
    shoulder=Cloth([
      (.998,0.,.0,.170,.128),(1.024,0.,.0,.171,.132),(1.065,.0,-.006,.176,.136),
      (1.099,.0,-.003,.177,.139),(1.17,.0,-.004,.170,.135),
      (1.255,.0,-.003,.178,.132),(1.322,.0,.001,.198,.142),(1.38,.0,.006,.196,.133),
      (1.437,.0,.008,.198,.118),(1.461,.0,.009,.185,.114),(1.486,.0,.014,.149,.098),
      (1.507,.0,.014,.092,.086),(1.514,.0,.013,.070,.069)],wr,.94)
    raglan(shell,B,shoulder)
    # Front centre placket, welt pockets and elasticated ribbed hems.
    B.form(shoulder,span(.997,1.044,.006),'Stripe',w,64,.002,False)
    def open_width(z):
        return .011+.300*segment(z,1.205,1.489)+.17*segment(z,1.409,1.500)
    # The open collar exposes the ribbed undershirt and separate zip tapes.
    B.grid([[shoulder(pi/2+t*open_width(z),z,.0027+.00055*cos(8.*t))
        for t in np.linspace(-1.,1.,23)] for z in span(1.213,1.507,.003)],'Tee',w,False,False)
    for side in (-1,1):
        def seam(z,d=0.,raise_=0.):
            return shoulder(pi/2+side*(open_width(z)+d),z,.0063+raise_)
        B.path([seam(z,.028,-.0018) for z in span(1.017,1.492,.003)],.0051,'Inlay',w,10)
        B.path([seam(z,.0) for z in span(1.017,1.492,.003)],.0011,'Vinyl',w,7)
        B.path([seam(z,.062,-.002) for z in span(1.041,1.484,.004)],.00068,'Seam',w,6)
        for i,z in enumerate(np.arange(1.041,1.484,.0038)):
            B.box(seam(z+.00074*side,.003,.00025),(.00393,.00185,.00134),'Steel',w,fy(-.181*side*segment(z,1.211,1.423)),.0)
        B.path([shoulder(pi/2+side*(1.048-.448*t),1.049+.147*t,.0026) for t in np.linspace(0,1,30)],.0062,'Inlay',w,8)
        B.path([shoulder(pi/2+side*(1.101-.448*t),1.049+.147*t,.0027) for t in np.linspace(0,1,30)],.001,'Seam',w,6)
        B.path([shoulder(pi*1.5+side*(.756+.11*t),1.047+.384*t,.0022) for t in np.linspace(0,1,50)],.0012,'Seam',w,6)
    B.box(shoulder(pi/2,1.233,.010),(.010,.005,.014),'Steel',w,b=.0013)
    B.box(shoulder(pi/2,1.222,.012),(.007,.003,.019),'Nickel',w,b=.001)
    neck=Cloth([(1.439,0,.025,.117,.104),(1.474,0,.026,.101,.092),(1.497,0,.023,.075,.073),(1.516,0,.020,.065,.069)])
    B.form(neck,span(1.439,1.516,.004),'Tee',w,58)
    for z in (1.509,1.512,1.515):
        B.path([neck(q,z,.0014) for q in arc(62)],.00154,'Inlay',w,8,True)
    collar=Cloth([(1.448,0,.018,.127,.107),(1.471,0,.014,.101,.096),
       (1.501,0,.015,.087,.084),(1.525,0,.017,.079,.077)],None,.97,
       lambda q,z,p:p-v(0.,0.,.068*max(0.,sin(q))**5))
    Q=span(2.156,pi*2+.986,.034)
    B.band(collar,Q,span(1.452,1.525,.004),'Stripe',w,.0016,.0012)
    for i in range(20):
        z=1.453+.00367*i
        B.path([collar(q,z,.00165) for q in Q[::2]],.00065,'Seam',w,5)
    B.path([collar(q,1.525,.00156) for q in Q],.003,'Inlay',w,7)
    for q in (Q[0],Q[-1]):
        B.path([collar(q,z,.0018) for z in span(1.454,1.525,.005)],.0035,'Stripe',w,8)
    return shell,B,courier_bag(shoulder)

def trousers():
    B=Parts('05_Trousers')
    for s,end in SIDES:
        q=pi if s<0 else 0.
        lower='Shin'+end;upper='Thigh'+end
        def w(x,y,z):
            if z<.70:return blend(lower,upper,segment(z,.447,.607))
            p=segment(z,.834,1.025)
            return blend(upper,'Pelvis',min(1.,p+.37*segment(z,.82,.92)*(1-segment(abs(x),.02,.09))))
        wr=folds([(.194,q,.031,.011,.009,2),(.228,q+1.77,-.025,.013,.012,3),
          (.264,q-.4,.020,.014,.010,3),(.316,q+2.63,.044,.022,.009,4),
          (.384,q-.92,.038,.016,.008,4),(.446,4.64,-.017,.016,.009,4),
          (.486,4.56,.029,.014,.011,4),(.513,4.72,-.028,.013,.012,3),
          (.552,4.93,.039,.015,.008,4),(.570,q,.04,.021,.007,5),
          (.611,1.41,-.031,.016,.010,4),(.678,q-.8,-.060,.021,.009,3),
          (.819,1.85,.038,.017,.012,3),(.848,1.19,-.037,.015,.011,6),
          (.870,4.88,-.033,.013,.008,4),(.903,1.65,.037,.018,.009,3)])
        def Inner(q,z,p):
            if .178<=z<.88:
                x,y,h=p
                return v(s*max(.002,abs(x) if abs(x)>.010 else .002+.008*segment(s*x,0,.01)),y,z)
            return p
        F=Cloth([(.096,s*.084,-.009,.058,.067),(.190,s*.084,-.007,.063,.071),
          (.222,s*.083,-.006,.066,.069),(.269,s*.085,-.011,.070,.079),
          (.36,s*.086,-.008,.068,.080),(.423,s*.087,.0,.073,.085),
          (.492,s*.089,.018,.072,.085),(.539,s*.089,.023,.073,.085),(.595,s*.089,.018,.078,.089),
          (.70,s*.09,.012,.087,.099),(.765,s*.090,.010,.087,.109),
          (.832,s*.090,.007,.092,.114),(.907,s*.083,-.005,.101,.127),
          (.95,s*.080,-.007,.096,.122),(1.002,s*.085,-.007,.083,.095)],wr,.92)
        B.form(F,span(.096,1.002,.0051),'Raw',w,44)
        B.path([F(q,z,.0015) for z in span(.100,.995,.005)],.0015,'PantsSeam',w,6)
        B.path([F(q+s*.046,z,.0014) for z in span(.100,.995,.005)],.0006,'PantsSeam',w,6)
        B.form(F,[.097,.109,.115],'PantsSeam',w,44,.0012,False)
    def pelvis_skin(x,y,z):
        f=segment(abs(x),.012,.075)*(1-segment(z,.818,.991))
        return blend('Pelvis','Thigh.L' if x<0 else 'Thigh.R',f)
    P=Cloth([(.826,0,-.013,.127,.093),(.855,0,-.014,.161,.117),
       (.912,0,-.015,.183,.131),(.973,0,-.008,.175,.131),(1.018,0,-.005,.166,.125)],
       folds([(.872,4.91,-.040,.018,.006,4),(.917,1.8,.024,.014,.003,5)]),.882)
    B.form(P,span(.826,1.018,.006),'Raw',pelvis_skin,56)
    for s,_ in SIDES:
        a=1.5*pi+s*.575
        applique(B,P,a,.908,.610,.090,'Raw',pelvis_skin,.005)
        B.path([P(t,.944,.007) for t in span(a-.29,a+.29,.039)],.001,'Seam',pelvis_skin,6)
    return B

def boots():
    M=Parts('06_Sneakers')
    for s,end in SIDES:
        foot='Foot'+end; toe='Ball'+end
        x=s*.084
        def w(a,y,z):
            return blend(foot,toe,segment(y,.114,P+.014*segment(z,0.,.036)))
        # The outside boot edge is asymmetric, the tread is wider at the toe.
        def outline(q,z,d):
            t=sin(q)
            y=.064+(.144+d)*cap(t,.755)
            hw=.055+.013*segment(y,.019,.118)-.009*segment(y,.149,.209)
            return v(x+cap(cos(q),.67)*(hw+d)-s*.005*segment(y,.10,.195),y,z)
        M.grid([[outline(q,z,d) for q in arc(52)] for z,d in ((.007,-.002),(.011,.0),(.031,.0),(.038,-.001),(.043,-.004))],'Tread',w)
        M.grid([[outline(q,z,d) for q in arc(52)] for z,d in ((.031,.0005),(.036,.0006),(.039,.0004))],'Foam',w,caps=False)
        for y in (-.066,-.041,-.016,.042,.065,.088,.108,.144,.164,.183):
            for side in (-1,1):
                radius=.028 if y<.014 else .032
                M.box((x+side*radius-s*.004,y,.005),(.047 if y<.17 else .038,.013,.010),'Tread',w,fz(side*.14),.0018)
        for y in (-.07368,-.033,.050,.099,.146,.176):
            M.box((x,y,.005),(.022,.018,.01),'Foam',w,b=.002)
        # Full-grain leather upper with a moulded cap and rolled ankle collar.
        upper=Cloth([(.036,x,.062,.057,.141),(.048,x,.061,.060,.140),
          (.064,x,.056,.060,.137),(.078,x,.043,.059,.122),
          (.086,x,.022,.057,.097),(.11,x,.004,.056,.067),
          (.124,x,-.003,.056,.061),(.132,x,-.004,.055,.059)],None,.77)
        M.form(upper,span(.036,.129,.005),'Trainer',w,50)
        M.band(upper,span(.645,2.495,.065),span(.037,.067,.005),'Cut',w,.0019,.0007)
        M.path([upper(q,.041,.002) for q in arc(56)],.0012,'Lace',w,6,True)
        M.band(upper,span(3.71,5.72,.056),span(.042,.118,.008),'Cut',w,.0017)
        for j in (-1,1):
            for i in range(6):
                z=.073+i*.0092
                q=pi/2+j*.464
                M.ell(upper(q,z,.005),(.0038,.0035,.004),'Foam',w,9,5)
                if i<5:
                    M.path([upper(pi/2+j*.466*(1.-2*t),z+.0092*t,.007) for t in np.linspace(0,1,9)],.00198,'Lace',w,8)
            M.path([upper((0. if j>0 else pi)+j*(-.61+.87*t),.103-.044*t,.0032) for t in np.linspace(0,1,13)],.0025,'Cut',w)
        M.form(upper,[.109,.114,.121,.127],'Foam',w,32,.002,False)
        M.path([upper(q,.127,.002) for q in arc(42)],.002,'Lace',w,8,True)

        # Leather quarter, perforated toe panel and reinforced heel strip.
        for j in (-1,1):
            side=0. if j>0 else pi
            Q=span(side-.52,side+.53,.045)
            patch=[[upper(u,.047+.043*t+.012*sin(3.*u)*t,.00138) for u in Q] for t in np.linspace(0,1,11)]
            M.grid(patch,'Pearl',w,False,False)
            for ed in (patch[-2],patch[-1],patch[0]):
                M.path(ed,.00057,'Ivory',w,6)
            for i in range(6):
                z=.073+i*.0092
                a=pi/2+j*.464
                anchor=upper(a,z,.0047)
                normal=unit(v(cos(a),sin(a),.74))
                U,V,W=axis(normal)
                circle=[anchor+.00375*(U*cos(t)+V*sin(t)) for t in arc(19)]
                M.path(circle,.00072,'Steel',w,7,True)
                M.disk(anchor-normal*.00014,normal,.00325,.00059,'Cut',w,15)
            a0=upper(pi/2+j*.414,.114,.009)
            lace=[a0,a0+v(-j*.008,.007,.006),a0+v(-j*.017,.006,.008),
                  a0+v(-j*.028,.002,.012),a0+v(-j*.024,.001,.006),a0+v(-j*.013,.007,.004)]
            M.path([_curve(lace,t) for t in np.linspace(0.,1.,24)],.00182,'Lace',w,8)
            free=[a0,a0+v(-j*.006,.008,.005),a0+v(j*.018,.017,.002),a0+v(j*.014,.030,-.009)]
            M.path([_curve(free,t) for t in np.linspace(.0,1.,18)],.00163,'Lace',w,8)
            M.path([_curve(free,t) for t in np.linspace(.829,1.,5)],.00172,'Ivory',w,8)
        for j in range(3):
            for i in range(-3,4):
                a=pi/2+.169*i+.031*(j%2)
                z=.0653+.0030*j+.0012*abs(i)
                p=upper(a,z,.00214)
                n=unit(v(cos(a),sin(a),1.35))
                M.disk(p,n,.00105,.00055,'Cut',w,9)
        M.band(upper,span(4.53,4.90,.033),span(.039,.126,.005),'Pearl',w,.0033,.00061)
        M.path([upper(1.5*pi,z,.006+.0042*sin((z-.099)*pi/.025)) for z in np.linspace(.099,.124,11)],.00378,'Ivory',w,8)
        for z,d,r,k in ((.017,.0005,.0013,'Ivory'),(.027,.0008,.00078,'Cut'),(.032,.0012,.00052,'Ivory')):
            M.path([outline(q,z,d) for q in arc(78)],r,k,w,6,True)
    return M

def cranium():
    N=Parts('07_Portrait')
    N.blink={}
    A=Parts('08_OpticalFrame')
    w='Head'
    def neck_weights(x,y,z):
        return blend('Chest','Neck',segment(z,1.460,1.530)) if z<1.535 else blend('Neck','Head',segment(z,1.535,1.599))
    neck=Cloth([(1.45,0,.018,.072,.080),(1.48,0,.019,.063,.069),
       (1.509,0,.019,.054,.067),(1.547,0,.022,.049,.061),(1.58,0,.019,.052,.063),(1.618,0,.018,.062,.067)])
    N.form(neck,span(1.450,1.618,.006),'Skin',neck_weights,52)
    # Rest surface in anatomical planes. Cheeks, temples, philtrum and bridge are
    # continuous with the face, including through the nasolabial transition.
    skull=Cloth([(1.543,0,.100,.010,.014),(1.546,0,.098,.020,.021),
       (1.552,0,.085,.031,.038),(1.563,0,.068,.047,.056),
       (1.579,0,.052,.056,.0735),(1.594,0,.045,.061,.082),
       (1.611,0,.039,.065,.088),(1.635,0,.034,.071,.0935),
       (1.654,0,.033,.072,.094),(1.670,0,.032,.0719,.095),
       (1.698,0,.032,.074,.097),(1.726,0,.029,.072,.091),
       (1.750,0,.022,.064,.075),(1.766,0,.022,.039,.050),(1.77,0,.022,.015,.023)],None,.98)
    def relief(x,z):
        a=abs(x)
        def blob(i,j,rx,rz):
            return exp(-((a-i)/rx)**2-((z-j)/rz)**2)
        return (.0049*blob(.038,1.633,.020,.016)
            +.0037*blob(.048,1.644,.018,.015)
            +.0041*blob(.032,1.674,.021,.012)
            -.0062*blob(.031,1.657,.019,.009)
            -.0018*blob(.032,1.646,.020,.0048)
            -.0028*blob(.061,1.668,.009,.021)
            +.0126*blob(0,1.638,.0104,.025)
            +.0206*blob(0,1.616,.0101,.0101)
            +.0122*blob(.0113,1.611,.0061,.0074)
            -.0023*blob(.017,1.606,.0031,.009)
            +.0022*blob(.0039,1.598,.0026,.008)
            +.0032*blob(0,1.588,.022,.009)
            -.0027*blob(.024,1.589,.0056,.0038)
            +.0030*blob(0,1.560,.020,.008))
    def contour(q,z,d):
        a=skull(q,z,d)
        if sin(q)>0:
            brightness=segment(z,1.55,1.63)*(1.-segment(z,1.68,1.74))
            a[1]+=(.059+.019*brightness)*(sin(q)**.70-sin(q))*segment(sin(q),.08,.49)
            a[1]+=relief(a[0],z)*segment(sin(q),.11,.60)
        return a
    def front(x,z,off=0.):
        _,_,a,d=skull.section(z)
        q=acos(cap(max(-.999,min(.999,x/a)),1/.98))
        p=contour(q,z,0.)
        return v(x,p[1]+off,z)
    zz=sorted(set(list(span(1.543,1.552,.0015))+list(span(1.552,1.68,.00115))+list(span(1.68,1.77,.003))))
    Q=np.r_[np.linspace(0,pi,128,endpoint=False),np.linspace(pi,tau,48,endpoint=False)]
    if WEB_ASSET:
        Q=np.r_[np.linspace(0,pi,58,endpoint=False),np.linspace(pi,tau,22,endpoint=False)]
        zz=sorted(set(list(span(1.543,1.552,.0029))+list(span(1.552,1.68,.0027))+list(span(1.68,1.77,.006))))
    N.grid([[contour(q,z,0.) for q in Q] for z in zz],'Skin',w)
    for s in (-1,1):
        # Ear lobe, helix, antihelix and concha.
        N.ell((.074*s,.023,1.631),(.0128,.0149,.0265),'Skin',w,24,14,fx(-.078))
        N.ell((.081*s,.033,1.629),(.0064,.0062,.0162),'Ear',w,16,10)
        N.ell((.077*s,.037,1.628),(.003,.0024,.0065),'Crease',w,16,10)
        N.ell((.073*s,.030,1.609),(.0086,.0094,.0077),'Skin',w,16,10)
        N.path([(s*x,y,z) for x,y,z in ((.072,.033,1.646),(.079,.034,1.655),(.086,.032,1.655),
            (.090,.028,1.648),(.089,.027,1.635),(.086,.028,1.621),(.080,.031,1.609),(.075,.033,1.606))],
            [.0021,.0029,.0028,.0027,.0024,.0025,.0028,.0026],'Skin',w,10)
        N.path([(s*.080,.038,1.619),(s*.084,.039,1.629),(s*.082,.038,1.640),(s*.079,.037,1.643)],.00155,'Skin',w,7)
        N.ell(front(s*.0091,1.6084,.00053),(.00325,.0016,.00109),'Crease',w,18,8,fy(s*.22))

        # Rolled helix, inner antihelix fork, tragus and a soft alar crease.
        for path,width in (
            ([(.071,.016,1.647),(.074,.019,1.654),(.082,.021,1.656),(.089,.022,1.648),
              (.091,.022,1.633),(.086,.022,1.619),(.080,.024,1.609),(.075,.031,1.605)],.0020),
            ([(.078,.037,1.618),(.083,.038,1.622),(.084,.039,1.637),(.082,.038,1.646)],.0018),
            ([(.084,.038,1.635),(.079,.039,1.641),(.077,.040,1.647)],.00135)):
            cp=[v(s*x,y,z) for x,y,z in path]
            N.path([_curve(cp,t) for t in np.linspace(.0,1.,26)],
                   [width*(.45+.55*sin(pi*t)**.49) for t in np.linspace(0.,1.,26)],'Skin',w,9)
        N.ell((s*.074,.040,1.628),(.0041,.0038,.0055),'Skin',w,18,10,fy(s*.12))
        N.ell((s*.079,.0374,1.634),(.0032,.0016,.0056),'Ear',w,18,10,fy(-s*.21))
        nose=[front(s*(.0084+.0059*cos(t)),1.6091+.00242*sin(t),.00053) for t in np.linspace(-.4,2.85,21)]
        N.path(nose,[.00026+.00043*sin(pi*t) for t in np.linspace(0.,1.,21)],'Skin',w,8)
        N.path([front(s*(.0167+.0017*sin(pi*t)),1.605+.0092*t,.00015) for t in np.linspace(0.,1.,18)],
            [.000065+.00022*sin(pi*t) for t in np.linspace(0.,1.,18)],'Lid',w,6)

        # Narrow almond-shaped eyes. The iris is clipped by both eyelids.
        def center(t):return 1.65625+.00128*t+.00024*s
        def bounds(t):
            r=max(.00001,1.-t*t)**.76
            return (center(t)-.00390*r,center(t)+.00496*r)
        def eye(t,z,d=0.):
            x=s*(.0322+.0164*t)
            return front(x,z,d+.00045+.00275*max(.0,1-t*t)-.00030*((z-center(t))/.0048)**2)
        def edge(t,top,off=.0):
            z=bounds(t)[int(top)]
            return eye(t,z,off)
        def closure(ids,layer):
            for idx in ids:
                x,y,z=N.v[idx]
                t0=min(.999,max(-.999,(s*x-.0322)/.0164))
                lo,hi=bounds(t0)
                line=lo+.215*(hi-lo)
                if layer=='eye':
                    shifted=line+.009*(z-line)
                    depth=-.00133+.035*(y-front(x,z)[1])
                else:
                    upper=layer=='upper'
                    edge_z=hi if upper else lo
                    decay=(z-edge_z)/(.00615 if upper else -.0053)
                    k=max(.0,1.-max(0.,decay))
                    shifted=z+(line-edge_z)*k
                    depth=y-front(x,z)[1]+.00034*k
                N.blink[idx]=front(x,shifted,depth)
        first=len(N.v)
        N.grid([[eye(t,lerp0(*bounds(t),u)) for t in np.linspace(-.998,.998,22 if WEB_ASSET else 42)] for u in np.linspace(.0,1.,10)],'Sclera',w,False,False,s>0)
        for radius,ink,off in ((.00565,'Iris',.00019),(.00335,'Pupil',.00041)):
            def iris(k,u):
                t=k*radius/.0164-.042*s
                lo,hi=bounds(t)
                wide=radius*sqrt(max(.00001,1-k*k))
                z=lerp0(max(lo,1.657-wide),min(hi,1.657+wide),u)
                return eye(t,z,off)
            N.grid([[iris(k,u) for k in np.linspace(-.999,.999,15 if WEB_ASSET else 29)] for u in np.linspace(0,1,10)],ink,w,False,False,s>0)
        N.ell(eye(-.15*s,1.6588,.00078),(.00075,.00045,.00055),'EPS',w,10,6)

        # The limbus and reflected catchlight move on the same convex eye surface.
        if not hasattr(N,'gaze'):N.gaze={-1:{},1:{}}
        for direction,_ in SIDES:
            for i in range(first,len(N.v)):
                x,y,z=N.v[i]
                dx=.00287*direction
                t0=(s*x-.0322)/.0164
                t1=t0+s*dx/.0164
                z0,z1=bounds(t0)
                a,b=bounds(t1)
                z2=a+(b-a)*(z-z0)/max(1.e-7,z1-z0)
                N.gaze[direction][i]=v(x+dx,y+eye(t1,z2)[1]-eye(t0,z)[1],z2)

        closure(range(first,len(N.v)),'eye')
        for top in (0,1):
            first=len(N.v)
            ar=np.linspace(-.997,.997,22 if WEB_ASSET else 39)
            def eyelid(t,u):
                a=edge(t,top,.00008)
                b=front(s*(.0322+.0164*t),a[2]+(.00615 if top else -.0053),.00015)
                return a+(b-a)*u+v(0,.0009*sin(pi*u),0)
            N.grid([[eyelid(t,u) for t in ar] for u in np.linspace(.0,1.,7)],'Skin',w,False,False,(s>0)==bool(top))
            N.path([edge(t,top,.00037) for t in ar],[(.00057 if top else .00019)*max(.32,(1-t*t)**.31) for t in ar],'Brow' if top else 'Lid',w,6)
            closure(range(first,len(N.v)),'upper' if top else 'lower')
        first=len(N.v)
        N.path([eyelid(t,.46)+v(0,.00021,0) for t in np.linspace(-.78,.86,30)],.00024,'Lid',w,5)
        closure(range(first,len(N.v)),'upper')
        # Arched brows with individually tapered outer strokes.
        def brow(t):return front(s*(.012+.043*t),1.6720+.0039*sin(t*pi)-.00185*t,.0006)
        ts=np.linspace(.0,1.,39)
        N.path([brow(t) for t in ts],[.00048+.00235*(sin(t*pi)**.55)*(1.-.36*t) for t in ts],'Brow',w,9)
        for t in np.linspace(0.,.967,7 if WEB_ASSET else 26):
            N.path([brow(t)+v(0,.0014,-.0022*(1-t)),brow(t+.02)+v(0,.00186,.00155),brow(t+.033)+v(0,.00108,.00246*(1-t))],[.00019,.00023,.00007],'Under',w,5)
    X=np.linspace(-.996,.996,72)
    def mouth(t,j,b):
        fall=max(.0001,(1.-t*t))**.85
        base=1.5880+.0011*t*t-.00046*cos(3*pi*t)
        h=(.0054+.0011*sin(3*pi*abs(t))) if j else -.007
        return front(.0259*t,base+b*h*fall,.00045+.00221*fall*(.31+.69*sin(pi*b)))
    for upper in (0,1):
        N.grid([[mouth(t,upper,b) for t in X] for b in np.linspace(0.,1.,8)],'Lips',w,False,False,bool(upper))
    N.path([mouth(t,1,0)+v(0,.00030,0) for t in X],.00042,'Crease',w,6)

    # The brow bridge is warm satin metal. The thin black front is lacquered.
    for s in (-1,1):
        def lens(t,k=1.,thickness=0.):
            xp=.0348+.02555*cap(cos(t),.922)*k
            z=1.64776+.02227*cap(sin(t),.932)*k+.00081*cos(t)*k+.0005*(1.-cos(2*t))*k
            y=.1418-.0084*segment(xp,.008,.068)+.00153*(1.-k*k)+thickness
            return v(s*xp,y,z)
        T=arc(48 if WEB_ASSET else 89)
        A.path([lens(t) for t in T],.00084,'RimInk',w,12,True)
        A.path([lens(t,.986,-.00045) for t in T],.00039,'RimGold',w,8,True)
        rings=(.003,.165,.340,.540,.72,.878,.977)
        for direction in (-1,1):
            loops=[[lens(t,k,direction*.000596) for t in T] for k in rings]
            A.grid(loops,'Clear',w,caps=False,flip=s*direction<0)
            circle=list(range(len(T)))
            # Fill the optical centre with a fan linked to the innermost ring.
            n0=len(A.v)-len(T)*len(rings)
            n1=len(A.v)
            A.v.append(lens(0.,0.,direction*.000596));A.w.append(((w,1.),))
            for i in circle:
                f=(n1,n0+(i+1)%len(T),n0+i)
                A.f.append(f if s*direction>0 else f[::-1])
                A.tags.append('Clear');A.smooth.append(True)
        A.grid([[lens(t,.977,d) for t in T] for d in (-.000596,.000596)],'LensEdge',w,True,False,flip=s>0)
        # Hinge, temple core, ear covers, arm to the bridge and independent pads.
        p=lens(.30);h=v(s*.067,.131,1.6563)
        A.path([p,p+v(s*.0031,-.00032,.0002),h],.0014,'RimGold',w,11)
        hinge=[h,v(s*.070,.118,1.657),v(s*.074,.091,1.6581),
               v(s*.077,.057,1.6584),v(s*.079,.028,1.6567),v(s*.081,.012,1.6489)]
        A.path([_curve(hinge,t) for t in np.linspace(0.,1.,46)],
            [.00129-.00035*sin(pi*t) for t in np.linspace(0.,1.,46)],'RimGold',w,10)
        A.box((s*.0631,.1331,1.6554),(.008,.0027,.0036),'RimGold',w,b=.00082)
        A.box((s*.0634,.13453,1.6554),(.0043,.00044,.00137),'RimInk',w,b=.00018)
        A.disk((s*.0658,.132,1.6562),(0,0,1),.0012,.0037,'RimGold',w,15)
        A.disk((s*.0658,.132,1.65816),(0,0,1),.00067,.00022,'Silver',w,12)
        for x in (.0615,.0646):
            A.disk((s*x,.13488,1.6554),(0,1,0),.00063,.00039,'Silver',w,11)
        sleeve=[v(s*.077,.051,1.6584),v(s*.079,.026,1.6565),
                v(s*.081,.009,1.648),v(s*.080,.004,1.640)]
        A.path([_curve(sleeve,t) for t in np.linspace(.0,1.,37)],
            [.00118+.00066*t for t in np.linspace(.0,1.,37)],'Under',w,11)
        A.path([lens(pi-.04,.993),v(.009*s,.1394,1.647),v(.011*s,.1384,1.6456),
            v(.0108*s,.137,1.6435)],.00045,'RimGold',w,8)
        A.ell((s*.0104,.1366,1.64335),(.00152,.00247,.00451),'LensEdge',w,20,12,fy(-s*.42))
        A.disk((s*.0108,.13907,1.6433),(0,1,0),.00071,.00051,'RimGold',w,10)
    A.path([(.0106*t,.1422+.00141*(1-t*t),1.655+.00296*(1.-t*t)) for t in np.linspace(-1,1,28)],.00096,'RimGold',w,12)
    N.tags=['Portrait' if tag=='Skin' else tag for tag in N.tags]
    return N,A

def lerp0(a,b,t):return a+(b-a)*t


def hair():
    """A side-swept centre part. Lift the crown then follow the temple and nape."""
    out=Parts('09_WavedHair')
    rng=np.random.default_rng(633)
    w='Head'
    core=v(.001,.022,1.675)
    def cap_at(q,t):
        front=max(0.,sin(q));back=max(0.,-sin(q))
        z0=1.568+.077*cos(q)**2+.076*front+.068*front**14+.004*sin(q*3)
        h=acos(min(.999,max(-.999,(z0-1.674)/.113)))*(1.-t)+.002
        x=.090*cos(q)*sin(h)
        y=.019+.114*sin(q)*sin(h)
        z=1.674+.111*cos(h)-.0091*exp(-((x-.002)/.011)**2)*segment(t,.43,.81)
        return v(x,y,z)
    out.grid([[cap_at(q,t) for q in arc(60 if WEB_ASSET else 86)] for t in np.linspace(0.,1.,24)],'Under',w)
    def lock(curve,width,thickness,ink='Hair',lines=3,steps=23):
        cp=arr(curve);seed=rng.uniform(.0,tau)
        T=np.linspace(.0,1.,11 if WEB_ASSET else steps)
        K=9 if WEB_ASSET else 12
        contours=[];frames=[];last=None
        for t in T:
            p=_curve(cp,t)
            d=unit(_curve(cp,min(1.,t+.009))-_curve(cp,max(0.,t-.009)))
            n=unit(p-core)
            x=unit(np.cross(n,d))
            if last is not None and x@last<0.:x=-x
            y=unit(np.cross(d,x))
            if y@n<0.:x=-x;y=-y
            last=x
            pinch=(.22+.78*segment(t,.0,.19))*(1.-.984*segment(t,.48,1.)**1.47)
            u=width*pinch*(1.+.093*cos(7*t+seed))
            z=thickness*pinch
            p+=y*.00087*sin(14*t+seed)*sin(pi*t)
            contours.append([p+x*(u*cos(a))+y*(z*sin(a)*(.835+.165*sin(a))) for a in arc(K)])
            frames.append((p,x,y,u,z))
        out.grid(contours,ink,w)
        if WEB_ASSET and len(out.v)>49500:return
        for j in range(lines):
            spread=-.99+1.99*(j+.5)/lines
            wave=rng.uniform(-.14,.14)
            rise=.0030 if j==1 and rng.random()<.25 else .00018
            stroke=[]
            for t,(p,x,y,u,r) in zip(T,frames):
                a=spread+wave*sin(t*9.7+seed)+.026*sin(t*23.+j)
                s0=cos(a)
                stroke.append(p+x*(u*sin(a))+y*(r*s0*(.835+.165*s0)+.00010+rise*sin(t*pi)**2))
            out.path(stroke,[.000052+(.000106+.000046*(j%3))*sin(pi*t)**.72 for t in T],
                         ('Tuft','Glint','Hair','Under','Tuft')[j%5],w,4)
    # Alternating roots prevent the part from forming a perfectly straight seam.
    for s in (-1,1):
        for j in range(12):
            t=(j+.45)/12.
            y=.107-.176*t
            lift=.016*sin(pi*t)
            swirl=.0041*sin(13*t+1.4*s)
            z=1.682+.103*sqrt(max(.08,1.-((y-.022)/.114)**2))
            lock([(.004*s+.003*sin(6*t),y,z-.011),
                  (.019*s,y+.003,1.769+lift+.007*cos(7*t+s)),
                  (.042*s,y+.010,1.787+.005*sin(9*t+s)+.002*cos(12*t)),
                  (.072*s,y+.002,1.762+swirl+.002*s),
                  ((.083+.007*sin(9*t))*s,y-.019,1.742+lift*.8),
                  ((.093+.006*sin(7*t))*s,y-.040,1.724+swirl),
                  ((.098+.008*sin(6*t))*s,y-.056,1.726+swirl+.006*sin(j))],
                  .0134,.0067,'Tuft' if j%4==1 else 'Hair',5)
        # Forehead curtains leave the circular rims and pupils clear.
        for j in range(11):
            t=j/10.;di=rng.normal(0.,.0023)
            lock([(.003*s,.094+.026*t,1.748-.010*t),
                ((.018+.008*t)*s,.115+.020*t,1.775-.042*t+.002*s),
                ((.041-.002*t)*s,.123+.022*t,1.766-.068*t+di),
                ((.060-.007*t)*s,.119+.026*t,1.741-.064*t+di),
                ((.078-.015*t)*s,.104+.029*t,1.726-.057*t),
                ((.093-.021*t)*s,.087+.025*t,1.722-.055*t+.004*sin(14*t)),
                ((.103-.024*t)*s,.069+.026*t,1.728-.064*t+.005*cos(18*t))],
                 .0121-.005*t,.0057,'Tuft' if j%4==2 else 'Hair',5,25)
        for j in range(9 if not WEB_ASSET else 7):
            t=j/9.;a=rng.uniform(-.005,.005)
            lock([(.003*s,.124,1.738+.010*t),
               ((.008+.016*t)*s,.140,1.720+.011*t),
               ((.013+.013*t)*s,.144,1.694+.009*t),
               ((.017+.020*t)*s,.141,1.684+a),
               ((.020+.024*t)*s,.135,1.672+a+.009*t)],
               .0021+.0013*t,.0011,'Hair',2,15)
        # Swept side waves. Loose tips end in different directions and lengths.
        for j in range(15):
            t=j/14.
            y=.109-.119*t
            z=1.727-.068*t
            lock([(.063*s,y+.002,z+.032),(.084*s,y+.005,z+.019),
                ((.091+.003*sin(j))*s,y-.009,z+.005),
                ((.093+.004*cos(12*t))*s,y-.024,z-.004),
                ((.099+.004*sin(j))*s,y-.043,z+.003),
                ((.096+.006*cos(17*t))*s,y-.061,z+.007+sin(j*2)*.007)],
                 .0103,.0052,'Tuft' if j%4==1 else 'Hair',4,18)
        for j in range(5):
            t=j/4.
            lock([(.067*s,.063+.018*t,1.703),
                 (.085*s,.060+.019*t,1.674),
                 (.079*s,.045+.024*t,1.652),
                 (.075*s,.049+.011*t,1.626+.014*t+.005*sin(j*3))],
                 .0049,.0028,'Hair',2,12)
    # Overlapping arcs flow across the occiput. Different slopes, endpoints
    # and lift break vertical repetition and keep a soft boundary above the neck.
    for layer in range(3):
        count=(19,24,20)[layer]
        for j in range(count):
            a=(j+.5)/count
            q=pi+.085+a*(pi-.170)
            skew=rng.uniform(-.20,.20)+.29*cos(q*4.+.57*layer)
            t0=.80+.11*layer
            t1=.03+.16*layer+rng.uniform(-.06,.072)
            cp=[]
            for u in np.linspace(0.,1.,9):
                s0=q+.23*sin(q*3.+5.6*u+1.15*layer)+skew*(2.*u-1.)
                p=cap_at(s0,t0+(t1-t0)*u)
                bulge=(.004+.0047*layer+.0036*cos(7*u+2*q))*sin(pi*u)**.56
                p+=unit(p-core)*bulge
                p[2]+=.0044*sin(tau*u+q*6)+.0035*cos(j+2.5*u)
                if layer==0 and u>.75:p[2]+=(u-.75)*.034
                cp.append(p)
            lock(cp,.0098+.0028*layer,.0042+.0017*layer,'Hair' if j%4 else 'Tuft',4,20)
    return out

def tape(torso_mesh,arm_mesh):
    """Follow both garment meshes and transfer the underlying skin weights."""
    tables=[]
    for m in (torso_mesh,):
        faces=[(f[0],f[i],f[i+1]) for f,k in zip(m.f,m.tags)
                   if k=='Indigo' and m.v[f[0]][2]>1.213 for i in range(1,len(f)-1)]
        F=np.array(faces)
        tables.append((m,F,arr(m.v)[F]))
    for side in (-1,1):
        for y0 in (-.008,.024):
            rows=[];bindings=[]
            for y in np.linspace(y0-.0076,y0+.0076,7):
                pieces=[]
                for m,F,U in tables:
                    eligible=(np.min(side*U[:,:,0],axis=1)>.008)&(U[:,:,1].min(axis=1)<y)&(U[:,:,1].max(axis=1)>=y)
                    for tri,ids in zip(U[eligible],F[eligible]):
                        pair=[]
                        for i,j in ((0,1),(1,2),(2,0)):
                            p,r=tri[i],tri[j]
                            if (p[1]<y)==(r[1]<y):continue
                            h=(y-p[1])/(r[1]-p[1])
                            a=p+(r-p)*h
                            pair.append((side*a[0]-.131,a[2]-1.346,m.w[ids[i]],m.w[ids[j]],h))
                        if len(pair)==2:pieces.append(pair)
                grid=[]
                for theta in np.linspace(-.292,2.16,93):
                    dx,dz=sin(theta),cos(theta)
                    best=0;pick=None
                    for a,b in pieces:
                        x,z=a[0],a[1];u,v0=b[0]-x,b[1]-z
                        den=dx*v0-dz*u
                        if abs(den)<1.e-12:continue
                        radius=(x*v0-z*u)/den
                        k=(x*dz-z*dx)/den
                        if -.00001<=k<=1.00001 and radius>best:
                            best=radius;pick=(a,b,max(0,min(1,k)))
                    if pick is None:raise ValueError(('tape',side,y,theta))
                    a,b,h=pick
                    weights0=defaultdict(float)
                    for c,w0 in ((a,1-h),(b,h)):
                        for row,w1 in ((c[2],1-c[4]),(c[3],c[4])):
                            for bone,value in row:weights0[bone]+=w0*w1*value
                    total=sum(weights0.values())
                    bindings.append(tuple((n,x/total) for n,x in weights0.items() if x>1.e-9))
                    radius=best+.00192
                    grid.append(v(side*(.131+radius*dx),y,1.346+radius*dz))
                rows.append(grid)
            start=len(arm_mesh.v)
            arm_mesh.grid(rows,'Amber','Chest',False,False,side<0)
            arm_mesh.w[start:]=bindings


def geometry():
    coat,trim,bag=torso()
    tape(coat,trim)
    return [coat,trim,bag,hands(),trousers(),boots(),*cranium(),hair()]
def _skin_field(size=512):
    """Albedo in metric face coordinates. No lighting, photograph or portrait file."""
    rng=np.random.default_rng(571)
    j,i=np.mgrid[:size,:size].astype(np.float32)
    x=(i/size-.5)*.218
    z=1.437+j/size*.350
    a=np.abs(x)
    def at(x0,z0,w,h):
        return np.exp(-((a-x0)/w)**2-((z-z0)/h)**2)
    def noise(res):
        t=rng.normal(0.,1.,(res+1,res+1)).astype(np.float32)
        u=i*res/size;v0=j*res/size
        r=u.astype(np.int32);s=v0.astype(np.int32);u-=r;v0-=s
        u=u*u*(3.-2.*u);v0=v0*v0*(3.-2.*v0)
        return ((1.-v0)*((1.-u)*t[s,r]+u*t[s,r+1])+v0*((1.-u)*t[s+1,r]+u*t[s+1,r+1]))
    fine=rng.normal(0.,1.,x.shape).astype(np.float32)
    pores=.72*fine+.55*noise(204)
    grain=noise(75)
    tint=noise(23)
    # Soft pigmentation around the eye sockets, malar cheeks, bridge and jaw.
    base=np.zeros((*x.shape,3),np.float32)+np.array([207.,148.,119.],np.float32)
    def glaze(red,green,blue,mask):
        base[:]+=np.array([red,green,blue],np.float32)*mask[:,:,None]
    glaze(3.2,3.4,3.2,at(.006,1.668,.040,.051))
    glaze(4.8,-6.8,-4.6,at(.047,1.626,.022,.019))
    glaze(-13.,-14.,-11.,at(.032,1.657,.020,.0098))
    glaze(-7.,-9.,-5.,at(.029,1.648,.018,.0038))
    glaze(-4.,-10.,-7.,at(.0125,1.609,.0058,.004))
    glaze(6.,-3.,-2.,at(.003,1.617,.012,.010))
    glaze(-6.,-5.,-2.,at(.011,1.597,.013,.005))
    glaze(-12.,-10.,-5.,at(.023,1.588,.004,.0035))
    glaze(-3.8,-2.6,.4,at(.035,1.574,.030,.016)+at(.014,1.562,.025,.012))
    glaze(1.1,1.3,1.6,pores)
    glaze(1.1,1.4,1.1,grain)
    glaze(.82,1.21,.75,tint)
    rough=.49+.034*pores+.025*grain+.013*tint-.051*at(.002,1.618,.016,.018)-.029*at(.043,1.631,.021,.016)
    raw=np.stack((np.ones_like(x),rough,np.zeros_like(x)),axis=-1)
    h=.032*pores+.018*grain
    dx=np.roll(h,-1,1)-np.roll(h,1,1)
    dy=np.roll(h,-1,0)-np.roll(h,1,0)
    normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1)
    normal*=.5/np.sqrt((normal*normal).sum(axis=-1,keepdims=True))
    return (np.clip(base/255.,0.,1.),raw,.5+normal)

_TEXTURE_CLASSES={'Indigo':'twill','Raw':'twill','Drill':'twill','Leather':'hide','Trainer':'twill','Tread':'rubber','Strap':'twill','Webbing':'twill','CoatedNylon':'hide','Pearl':'hide','Tee':'twill','Stripe':'twill'}
_TILE_SIZE_M={'twill':.36,'hide':.29,'rubber':.195,'polymer':.33,'shield':.295,'bead':.28}
_TILE_DATA={}
def _microstructure(kind,N=512):
    """Tileable twill, hide, vulcanised rubber and polished hard surface maps."""
    seed={'twill':305,'hide':130,'rubber':424,'polymer':77,'shield':271,'bead':910}[kind]
    rng=np.random.default_rng(seed)
    v,u=np.mgrid[:N,:N].astype(np.float32)/N
    def grain(c):
        G=rng.normal(0.,1.,(c,c)).astype(np.float32)
        x=u*c;y=v*c
        i,j=x.astype(int),y.astype(int)
        i1,j1=(i+1)%c,(j+1)%c
        x=x-i;y=y-j
        x=x*x*(3.-2.*x);y=y*y*(3.-2.*y)
        return ((1.-y)*((1.-x)*G[j,i]+x*G[j,i1])+y*((1.-x)*G[j1,i]+x*G[j1,i1])).astype(np.float32)
    soft=grain(5);medium=grain(14);fine=grain(61)
    grit=rng.normal(0.,1.,(N,N)).astype(np.float32)
    dust=np.clip(.40*soft+.39*medium+.21*fine+.24*grit-.36,0.,1.)
    scar=np.zeros_like(grit)
    # Short marks across the grain with tapered, rounded ends and a readable length.
    if kind in ('shield','polymer','hide','rubber'):
        for i in range(245 if kind in ('polymer','hide') else 110):
            x,y=rng.integers(0,N,size=2)
            phi=rng.uniform(-pi,pi)
            n=5+int((rng.random()**3)*(.15*N))
            z=np.linspace(-1.,1.,n)
            a=np.rint(x+cos(phi)*.5*n*z).astype(int)%N
            b=np.rint(y+sin(phi)*.5*n*z+n*.037*z*z).astype(int)%N
            scar[b,a]=np.maximum(scar[b,a],(1.-z*z)*rng.uniform(.15,.96))
    if kind=='twill':
        warp=u+.00067*medium+.0003*fine
        weft=v+.00053*medium+.00031*fine
        weave=np.cos(tau*149*warp)*np.cos(tau*149*weft)
        twill=np.cos(tau*(65*warp-65*weft))
        lift=np.maximum(0.,np.cos(tau*130*(warp+weft)))**3
        height=.10*twill+.067*weave+.053*lift+.063*grit+.070*fine+.032*medium
        diffuse=.021*soft+.029*medium+.026*fine+.047*grit+.052*twill+.037*weave+.023*lift
        rough=.035*medium+.048*twill+.051*grit
        dust*=.041
    elif kind=='hide':
        cracks=np.maximum(0.,1.-6.*np.abs(grain(42)+.20*fine))**2
        height=.135*fine+.106*grit-.102*cracks-.22*scar
        diffuse=.11*soft+.083*medium+.046*fine+.061*grit-.08*cracks+.16*scar
        rough=.054*soft-.077*medium+.063*grit+.18*scar
        dust=.17*dust+.11*scar
    elif kind=='rubber':
        height=.17*grit+.05*fine-.18*scar
        diffuse=.031*medium+.04*fine+.069*grit+.11*scar
        rough=.051*grit+.068*medium+.05*scar
        dust=.074*dust
    elif kind=='bead':
        height=.064*grit+.017*fine
        diffuse=.031*medium+.085*grit
        rough=.040*grit+.026*medium
        dust*=.034
    elif kind=='shield':
        wipe=np.sqrt((u-.35)**2+(v+.10)**2)
        band=np.sin(tau*wipe*67)
        smear=band*np.maximum(0.,np.sin(pi*u)*np.sin(pi*v))**2
        edge=np.maximum(0.,fine+.19*grit-1.35)
        height=.003*grit+.0018*fine-.025*scar
        diffuse=.004*soft+.006*medium+.017*edge+.042*scar
        rough=.010*medium+.015*smear+.055*edge+.15*scar
        dust=.010*dust+.022*scar
    else:
        height=.013*grit+.003*medium-.11*scar
        diffuse=.008*soft+.011*medium+.006*grit-.124*scar
        rough=.021*grit+.032*medium+.069*dust+.27*scar
        dust=.068*dust
    dx=np.roll(height,-1,1)-np.roll(height,1,1)
    dy=np.roll(height,-1,0)-np.roll(height,1,0)
    normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1)
    normal*=.5/np.sqrt((normal*normal).sum(axis=-1,keepdims=True))
    return (diffuse.astype(np.float32),dust.astype(np.float32),rough.astype(np.float32),
            (.5+normal).astype(np.float32))

def _map_image(id,arr,raw):
    import bpy
    name='AC_'+id
    image=bpy.data.images.get(name)
    if image:return image
    import tempfile,pathlib
    data=np.clip(np.rint(arr[::-1]*255),0,255).astype(np.uint8)
    h,w=data.shape[:2]
    with tempfile.TemporaryDirectory(prefix='central-') as tmp:
        path=pathlib.Path(tmp)/(name+'.png')
        try:
            from PIL import Image
        except ImportError:
            # Portable fallback for a Blender binary without Pillow.
            import struct,zlib
            def chunk(t,p):
                return struct.pack('>I',len(p))+t+p+struct.pack('>I',zlib.crc32(t+p)&0xFFFFFFFF)
            header=struct.pack('>IIBBBBB',w,h,8,2,0,0,0)
            raw_rows=b''.join(b'\x00'+r.tobytes() for r in data)
            path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw_rows,5))+chunk(b'IEND',b''))
        else:Image.fromarray(data).save(str(path),compress_level=4)
        image=bpy.data.images.load(str(path),check_existing=False)
        image.name=name
        image.colorspace_settings.name='Non-Color' if raw else 'sRGB'
        image.pack()
        image.filepath_raw='//Textures/'+name+'.png'
    return image

def _material_maps(m,k,base,roughness,metalness):
    kind=_TEXTURE_CLASSES.get(k,'skin')
    if k=='Portrait':color,packed,normal=_skin_field(1024)
    else:
        if kind not in _TILE_DATA:_TILE_DATA[kind]=_microstructure(kind,512)
        diff,dust,rough,normal=_TILE_DATA[kind]
        # The authored base swatches are sRGB, normal and roughness textures remain linear.
        srgb=np.array(list(bytes.fromhex(base)),dtype=np.float32)/255.
        grime=np.array([.595,.531,.43],np.float32)
        color=np.clip(srgb[None,None,:]*(1+diff[:,:,None])*(1-dust[:,:,None])+grime[None,None,:]*dust[:,:,None],0.,1.)
        packed=np.ones_like(normal)
        packed[:,:,1]=np.clip(roughness+rough,.055,.95)
        packed[:,:,2]=metalness
    nodes=m.node_tree.nodes;links=m.node_tree.links
    p=nodes.get('Principled BSDF')
    def tex(id,data,y,raw):
        n=nodes.new('ShaderNodeTexImage');n.location=(-885,y)
        n.image=_map_image(id,data,raw)
        n.interpolation='Linear'
        return n
    c=tex(k+'_albedo',color,390,False)
    rm=tex(k+'_roughMetal',packed,30,True)
    n=tex(kind+'_normal',normal,-300,True)
    sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-480,40);sep.mode='RGB'
    links.new(rm.outputs['Color'],sep.inputs['Color'])
    links.new(sep.outputs[1],p.inputs['Roughness'])
    links.new(sep.outputs[2],p.inputs['Metallic'])
    links.new(c.outputs['Color'],p.inputs['Base Color'])
    nn=nodes.new('ShaderNodeNormalMap');nn.location=(-445,-275)
    nn.inputs['Strength'].default_value=.90
    links.new(n.outputs['Color'],nn.inputs['Color'])
    links.new(nn.outputs['Normal'],p.inputs['Normal'])

def _material(k,detail=True):
    import bpy
    n='AC_'+k+('_Lite' if not detail else '')
    m=bpy.data.materials.get(n)
    if m is not None:return m
    color,rough,metal,coat=MATERIALS[k]
    rgb=tuple((x/255/12.92 if x<10.32 else ((x/255+.055)/1.055)**2.4) for x in bytes.fromhex(color))
    m=bpy.data.materials.new(n);m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    m.metallic=metal;m.roughness=rough
    nodes=m.node_tree.nodes; links=m.node_tree.links
    p=nodes.get('Principled BSDF')
    def val(key,x):
        if key in p.inputs:p.inputs[key].default_value=x
    val('Base Color',(*rgb,1));val('Roughness',rough)
    val('Metallic',metal);val('Coat Weight',coat);val('Coat Roughness',.11)
    val('IOR',1.58 if k in ('Clear','LensEdge') else 1.47)
    fabric=k in ('Indigo','Raw','Drill','Seam','Inlay','Rib','Tee')
    if fabric:val('Sheen Weight',.105);val('Sheen Roughness',.58)
    if k in ('Skin','Ear','Nose','Lips','Portrait'):
        val('Subsurface Weight',.15);val('Subsurface Scale',.006)
    if k in ('Hair','Under','Tuft','Glint'):
        val('Anisotropic IOR Level',.30)
        val('Specular IOR Level',.24)
        val('Sheen Weight',.064)
        val('Sheen Roughness',.34)
    if k in ('Clear','LensEdge'):
        alpha=.059 if k=='Clear' else .175
        val('Alpha',alpha)
        if hasattr(m,'surface_render_method'):m.surface_render_method='BLENDED'
        m.diffuse_color=(*rgb,alpha)
    if detail and (k in _TEXTURE_CLASSES or k=='Portrait'):
        _material_maps(m,k,color,rough,metal)
    elif detail and fabric:
        tex=nodes.new('ShaderNodeTexCoord');tex.location=(-920,50)
        noise=nodes.new('ShaderNodeTexNoise');noise.location=(-690,50)
        links.new(tex.outputs['UV'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=925. if fabric else 400.
        noise.inputs['Detail'].default_value=2.
        bump=nodes.new('ShaderNodeBump');bump.location=(-410,50)
        bump.inputs['Strength'].default_value=.22 if fabric else .095
        bump.inputs['Distance'].default_value=.00027 if fabric else .000065
        links.new(noise.outputs['Fac'],bump.inputs['Height'])
        links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m

def _attach(part,rig,collection,prefix,detail):
    import bpy
    label=prefix+'_'+part.name
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata([tuple(p) for p in part.v],[],part.f)
    tags={k:i for i,k in enumerate(dict.fromkeys(part.tags))}
    for k in tags:mesh.materials.append(_material(k,detail))
    mesh.polygons.foreach_set('material_index',[tags[t] for t in part.tags])
    mesh.polygons.foreach_set('use_smooth',part.smooth)
    mesh.update()
    # Metric UV coordinates for tiled microtexture. No external assets required.
    uv=mesh.uv_layers.new(name='UV_Metre')
    n=len(mesh.polygons);m=len(mesh.loops)
    normals=np.empty(n*3,dtype=np.float32);mesh.polygons.foreach_get('normal',normals)
    axes=np.argmax(np.abs(normals.reshape((-1,3))),axis=1)
    widths=np.array([len(f) for f in part.f])
    lookup=np.repeat(axes,widths)
    indices=np.empty(m,dtype=np.int32)
    mesh.loops.foreach_get('vertex_index',indices)
    pos=arr(part.v)[indices]
    coords=np.stack((np.where(lookup==0,pos[:,1],pos[:,0]),np.where(lookup==2,pos[:,1],pos[:,2])),axis=1)
    repeats=np.array([1./_TILE_SIZE_M.get(_TEXTURE_CLASSES.get(tag,''),1.) for tag in part.tags])
    coords*=np.repeat(repeats,widths)[:,None]
    if part.name=='07_Portrait':
        # Frontal facial tissue receives a metric albedo and pore field. The
        # occipital surface samples a neutral strip away from the eye sockets.
        coords[:,0]=np.where(pos[:,1]<.046,.973,.5+pos[:,0]/.218)
        coords[:,1]=(pos[:,2]-1.437)/.350
    if hasattr(uv,'uv'):
        uv.uv.foreach_set('vector',coords.astype(np.float32).ravel())
    else:
        uv.data.foreach_set('uv',coords.astype(np.float32).ravel())
    obj=bpy.data.objects.new(label,mesh);collection.objects.link(obj)
    obj.parent=rig
    by_weight=defaultdict(list)
    for i,groups in enumerate(part.w):
        for bone,value in groups:
            bw=int(round(4096*value))
            if bw>0:by_weight[bone,bw].append(i)
    groups={}
    for (bone,value),ids in sorted(by_weight.items()):
        if bone not in groups:groups[bone]=obj.vertex_groups.new(name=bone)
        groups[bone].add(ids,value/4096.,'REPLACE')
    mod=obj.modifiers.new('Harbour rig','ARMATURE');mod.object=rig
    mod.use_deform_preserve_volume=False
    obj['asset_role']=part.name[3:]
    return obj


WEB_ASSET=False
WEB_TRIANGLES={1:8800,2:3400,3:3300,4:4200,5:3950,6:4100,8:2400,9:10400}

def _cap_tris(part):
    """Keep editable quads. Only split n-gons that block tangent export."""
    faces=[];tags=[];smooth=[]
    for f,k,sm in zip(part.f,part.tags,part.smooth):
        if len(f)<5:
            faces.append(f);tags.append(k);smooth.append(sm)
        else:
            # Centre the fan rather than generating long slivers at the perimeter.
            c=len(part.v)
            part.v.append(np.mean([part.v[i] for i in f],axis=0))
            weights0=defaultdict(float)
            for i in f:
                for n,a in part.w[i]:weights0[n]+=a
            row=sorted(weights0.items(),key=lambda p:-p[1])[:4]
            total=sum(a for _,a in row)
            part.w.append(tuple((n,a/total) for n,a in row))
            if hasattr(part,'blink'):
                if all(i in part.blink for i in f):
                    part.blink[c]=np.mean([part.blink[i] for i in f],axis=0)
                for direction,_ in SIDES:
                    if all(i in part.gaze[direction] for i in f):
                        part.gaze[direction][c]=np.mean([part.gaze[direction][i] for i in f],axis=0)
            for i,a in enumerate(f):
                faces.append((a,f[(i+1)%len(f)],c));tags.append(k);smooth.append(sm)
    part.f=faces;part.tags=tags;part.smooth=smooth

def _trim_web(part):
    i=int(part.name[:2])
    hidden={2:{'Wax','Seam','Thread','Rib','Steel'},3:{'Wax'},4:{'Pore'},
            5:{'Thread','Seam'},6:{'Steel','Thread','Seam'},9:{'Glint'}}.get(i,set())
    if not hidden:return
    keep=[a for a,t in enumerate(part.tags) if t not in hidden]
    part.f=[part.f[a] for a in keep];part.tags=[part.tags[a] for a in keep]
    part.smooth=[part.smooth[a] for a in keep]
    used=sorted({vtx for f in part.f for vtx in f})
    ids={vid:j for j,vid in enumerate(used)}
    part.v=[part.v[vid] for vid in used];part.w=[part.w[vid] for vid in used]
    part.f=[tuple(ids[x] for x in f) for f in part.f]

def _web_palette(materials,ident='AC'):
    import bpy
    keys=sorted(materials)
    side=8 if len(keys)<=64 else 16
    pixels=side*16
    base=np.zeros((pixels,pixels,3),dtype=np.float32)
    mr=np.zeros_like(base);uvs={}
    for i,key in enumerate(keys):
        color,rough,metal,_=materials[key]
        col=np.array(list(bytes.fromhex(color)),np.float32)/255.
        a=i%side;b=i//side
        base[b*16:b*16+16,a*16:a*16+16]=col
        mr[b*16:b*16+16,a*16:a*16+16]=(1.,rough,metal)
        uvs[key]=((a+.5)/side,(b+.5)/side)
    mat=bpy.data.materials.new(ident+'_ColourAtlas')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    shader=nodes.get('Principled BSDF')
    base_node=nodes.new('ShaderNodeTexImage')
    base_node.image=_map_image(ident+'_Swatches',base,False)
    base_node.interpolation='Closest';base_node.location=(-680,400)
    links.new(base_node.outputs['Color'],shader.inputs['Base Color'])
    rm=nodes.new('ShaderNodeTexImage');rm.image=_map_image(ident+'_ORM',mr,True)
    rm.interpolation='Closest';rm.location=(-680,-60)
    sep=nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';sep.location=(-290,-60)
    links.new(rm.outputs['Color'],sep.inputs['Color'])
    links.new(sep.outputs[1],shader.inputs['Roughness'])
    links.new(sep.outputs[2],shader.inputs['Metallic'])
    return mat,uvs

def _finish_web(obj,keys,palette,budget=None):
    import bpy
    active=bpy.context.view_layer.objects
    if budget:
        prior=active.active
        active.active=obj
        obj.select_set(True)
        tri=sum(len(f.vertices)-2 for f in obj.data.polygons)
        if tri>budget:
            mod=obj.modifiers.new('Topology budget','DECIMATE')
            mod.ratio=budget/tri;mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        active.active=prior
        obj.select_set(False)
    mesh=obj.data
    if budget:mesh.validate(verbose=False,clean_customdata=False)
    if 'Sneakers' in obj.name:
        # Preserve the authored contact plane and heel roll even after edge collapse.
        xyz=np.empty(len(mesh.vertices)*3,dtype=np.float32)
        mesh.vertices.foreach_get('co',xyz)
        q=xyz.reshape((-1,3));bottom=q[:,2]<.0031
        q[bottom,2]=0.
        q[bottom,1]=np.maximum(-.081,q[bottom,1])
        mesh.vertices.foreach_set('co',xyz)
    if palette is None:return
    mat,uvs=palette
    uv=mesh.uv_layers.active
    n=len(mesh.polygons)
    face_keys=np.empty(n,dtype=np.int32);mesh.polygons.foreach_get('material_index',face_keys)
    widths=np.empty(n,dtype=np.int32);mesh.polygons.foreach_get('loop_total',widths)
    rgb=np.array([uvs[k] for k in keys],dtype=np.float32)
    coords=np.repeat(rgb[face_keys],widths,axis=0)
    uv.uv.foreach_set('vector',coords.ravel())
    transparent=np.array([1 if k in ('Clear','LensEdge') else 0 for k in keys],np.int32)[face_keys]
    mesh.materials.clear();mesh.materials.append(mat)
    if transparent.any():mesh.materials.append(_material('Clear',False))
    mesh.polygons.foreach_set('material_index',transparent)
    mesh.update()

def prepare_hero_part(part,rig,coll,palette):
    _cap_tris(part)
    obj=_attach(part,rig,coll,'AC',True)
    if WEB_ASSET:
        # Preserve material slots, original metric UVs and textured skin.
        # Simplify only interiors of selected dense panels, never the face.
        idx=int(part.name[:2])
        budget={1:24300,2:18400,3:21500,4:19350,5:20160,6:19800,8:8400,9:35400}.get(idx)
        if budget:_finish_web(obj,[],None,budget)
    return obj


def _plant(D,s,suffix,ankle,yaw):
    leg='Thigh'+suffix;lower='Shin'+suffix;foot='Foot'+suffix;toe='Ball'+suffix
    _,hip,knee=BONES[leg];ankle0=BONES[foot][1]
    a=apply(D['Pelvis'],hip);r=unit(ankle-a)
    l1,l2=norm(knee-hip),norm(ankle0-knee)
    d=norm(ankle-a)
    assert abs(l1-l2)<d<l1+l2
    pole=v(.115*s,1.,0.)
    t=(l1*l1-l2*l2+d*d)/(2*d)
    j=a+t*r+sqrt(max(0,l1*l1-t*t))*unit(pole-r*(pole@r))
    D[leg]=affine(fromto(knee-hip,j-a),hip,a)
    D[lower]=affine(fromto(ankle0-knee,ankle-j),knee,j)
    D[foot]=affine(fz(yaw),ankle0,ankle)
    D[toe]=D[foot]

# The game controller supplies planar travel and the ballistic height; the armature
# owns all counter-motion, including shoe plants, compression and toe roll.
RUN_SECONDS=.625
RUN_STEP=2.94
def athletic(name,k):
    jump=name=='07_Jump'
    t=k/(CLIPS[name]-1.)
    a=tau*t
    T=sin(a);C=cos(a)
    D={'Root':np.eye(4)}
    def carried(b,R):
        parent,h,_=BONES[b]
        D[b]=affine(R,h,apply(D[parent],h))
    if jump:
        # k = 0 ready, 3 push, 4 toe off, 12 apex, 20 contact, 22 yield, 28 recover.
        load=segment(k,0.,2.)*(1.-segment(k,2.,4.2))
        recoil=segment(k,19.8,22.)*(1.-segment(k,22.,28.))
        air=segment(k,4.,10.)*(1.-segment(k,13.,20.))
        whip=segment(k,1.8,7.)*(1.-segment(k,14.,20.))
        plant=load+recoil
        dip=.941-.152*plant-.057*air-.028*whip
        lean=.042+.31*plant+.201*air
        D['Pelvis']=affine(fz(-.09*air)@fx(-.102*plant),v(0,0,H),v(.004,-.051*plant,dip))
        carried('Lumbar',fz(.02*air)@fx(-lean*.84))
        carried('Chest',fz(.122*air)@fx(-lean))
        carried('Neck',fx(-.10*lean))
        carried('Head',fz(.03*whip)@fx(-.027+.18*lean-.09*recoil))
    else:
        impact=cos(2.*(a-.75))
        hip=v(-.013*sin(a+.33),.0032*sin(2*a),.879-.039*impact)
        D['Pelvis']=affine(fz(-.168*cos(a-.12))@fy(.048*T)@fx(-.075),v(0,0,H),hip)
        carried('Lumbar',fz(-.032*C)@fy(.023*T)@fx(-.20-.026*impact))
        carried('Chest',fz(.172*cos(a-.32))@fy(-.048*T)@fx(-.247-.027*impact))
        carried('Neck',fz(.081*C)@fy(-.014*T)@fx(-.102))
        carried('Head',fz(.024*C)@fy(-.012*T)@fx(-.036+.02*sin(2*a-.25)))
    for s,suf in SIDES:
        if jump:
            swing=1.05*whip-.64*load+.16*recoil+s*.23*air
            fore=.17+.61*whip+.19*plant
            ankle=v(s*(.102+.025*air),s*.024+(.287 if s<0 else -.186)*air,
                A+(.236 if s<0 else .322)*air+.035*whip)
            pitch=-.56*air
            tip=pitch
            spread=.046+.17*recoil+.095*air
        else:
            p=(t+(.5 if s>0 else 0.))%1.
            swing=.699*s*cos(a+.29)-.166
            fore=1.155+.116*s*cos(a-.25)
            spread=.069+.041*sin(a-.17)*s
            # In the support phase shoe movement exactly cancels world travel.
            # The last part rotates about the metatarsal joint before toe-off.
            if p<=.265:
                pitch=rad(8)*(1-segment(p,0.,.059))-rad(53)*segment(p,.121,.285)
                tip=max(pitch,0.)
                contact=L if pitch>0. else P
                offset=v(0.,contact,0.)+fx(pitch)@v(0.,-contact,A)
                ankle=v(s*.091,.329-RUN_STEP*p,0)+offset
            else:
                # Hermite ankle arcs. The rear heel folds under the hamstring,
                # then the shin swings through and extends ahead of the hip.
                pivot=v(0.,P,0.)+fx(-rad(53)*segment(.265,.121,.285))@v(0.,-P,A)
                strike=v(0.,L,0.)+fx(rad(8))@v(0.,-L,A)
                start=.329-.265*RUN_STEP+pivot[1]
                if p<.487:
                    y=hermite(p,.265,.487,start,-.463,-1.91,1.84)
                    z=hermite(p,.265,.487,pivot[2],.518,1.67,.46)
                    pitch=hermite(p,.265,.487,-rad(53)*segment(.265,.121,.285),-1.17,-2.34,1.01)
                elif p<.758:
                    y=hermite(p,.487,.758,-.463,.138,1.84,2.76)
                    z=hermite(p,.487,.758,.518,.319,.46,-1.06)
                    pitch=hermite(p,.487,.758,-1.17,-.472,1.01,3.68)
                else:
                    y=hermite(p,.758,1.,.138,.329+strike[1],2.76,-RUN_STEP)
                    z=hermite(p,.758,1.,.319,strike[2],-1.06,-.43)
                    pitch=hermite(p,.758,1.,-.472,rad(8),3.68,0.)
                tip=pitch*segment(p,.265,.442)
                ankle=v(s*(.091+.023*sin(pi*(p-.265)/.735)**2),y,z)
        carried('Clavicle'+suf,D['Chest'][:3,:3]@fy(-s*spread*.46))
        carried('UpperArm'+suf,fz(-s*.115)@fy(-s*spread)@fx(swing))
        carried('Forearm'+suf,fz(s*.14)@fy(-s*.044)@fx(swing+fore))
        carried('Hand'+suf,fz(s*.169)@fy(-s*.075)@fx(swing+fore+.055))
        # Project the hip-to-ankle segment into the leg's reach envelope.
        h=apply(D['Pelvis'],BONES['Thigh'+suf][1])
        if norm(ankle-h)>.861:
            span=sqrt(max(0.,.861**2-(ankle[2]-h[2])**2-(ankle[0]-h[0])**2))
            ankle[1]=h[1]+np.copysign(span,ankle[1]-h[1])
        _plant(D,s,suf,ankle,-s*.04)
        R=fz(-s*.04)
        D['Foot'+suf]=affine(R@fx(pitch),BONES['Foot'+suf][1],ankle)
        base=v(s*.084,P,0.)
        D['Ball'+suf]=affine(R@fx(tip),base,apply(D['Foot'+suf],base))
    return D

def standing(k):
    a=tau*k/96.;inhale=sin(a-.04);shift0=sin(a+.36)
    D={'Root':np.eye(4)}
    D['Pelvis']=affine(fz(.013*shift0)@fy(.013*shift0)@fx(-.016),
                v(0,0,.960),v(.0062*shift0,-.009,.941+.0016*inhale))
    def carry(name,R):
        par,h,_=BONES[name]
        D[name]=affine(R,h,apply(D[par],h))
    carry('Lumbar',fz(.024*shift0)@fy(-.010*shift0)@fx(-.033+.008*inhale))
    carry('Chest',fz(-.012*shift0)@fy(-.011*shift0)@fx(-.025+.016*inhale))
    carry('Neck',fz(-.017*shift0)@fx(-.061-.008*inhale))
    carry('Head',fz(-.051*shift0+.012*sin(2*a-.8))@fy(.009*inhale)@fx(-.043+.017*cos(a+.42)))
    for s,suffix in SIDES:
        carry('Clavicle'+suffix,D['Chest'][:3,:3]@fy(-s*.014*sin(a+.2)))
        carry('UpperArm'+suffix,fy(-s*.011)@fx(.013+.016*sin(a+.28*s)))
        carry('Forearm'+suffix,fy(s*.006)@fx(.048+.019*cos(a+.42*s)))
        carry('Hand'+suffix,fz(-s*.133)@fy(-s*.025)@fx(.072+.028*sin(a+.68*s)))
        _plant(D,s,suffix,v(s*.102,s*.024,.095),-s*.087)
    return D

CLIPS={'01_Idle':97,'02_Walk':31,'03_WalkInPlace':31,'04_PierWalk':72,'05_RightHand':97,'06_RunInPlace':16,'07_Jump':29}
def profile_pose(name,k):
    steady=name in ('01_Idle','05_RightHand')
    a=tau*k/(96. if steady else PERIOD)
    sports=name in ('06_RunInPlace','07_Jump')
    if sports:a=tau*k/(CLIPS[name]-1.)
    D=athletic(name,k) if sports else standing(k) if steady else pose_at(k)
    if name in ('02_Walk','03_WalkInPlace'):
        h=BONES['Head'][1]
        D['Head']=affine(fz(.023*cos(a))@fx(-.034+.012*sin(2*a-1.36)),h,apply(D['Neck'],h))
    if name=='03_WalkInPlace':
        M=shift(v(0.,-D['Root'][1,3],0.))
        D={n:M@p for n,p in D.items()}
    if name=='05_RightHand':
        lift=segment(k,2.,30.)*(1.-segment(k,68.,95.))
        for name0,R in (
          ('UpperArm.R',fy(-.018-.25*lift)@fx(.01+.36*lift)),
          ('Forearm.R',fy(.009+.16*lift)@fx(.052+1.51*lift)),
          ('Hand.R',fz(-.12+.20*lift)@fy(.028+.18*lift)@fx(.075+1.36*lift))):
            p,h,_=BONES[name0]
            D[name0]=affine(R,h,apply(D[p],h))
    for s,end in SIDES:
        for j in range(5):
            flex=.023*sin(a+.15*j+.33*s)
            if not steady:flex=.038+.045*sin(a+.3*j+.61*s)
            if sports:flex=.402+.036*sin(a+.17*j)+(.053*j if j else 0.)
            if name=='05_RightHand' and s>0:
                grip=segment(k,22.+j,45.+j)*(1.-segment(k,56.+j,73.+j))
                flex+=grip*(.77+.054*j)
            for i in range(3):
                n=bone_label(j,i,end);par,h,_=BONES[n]
                theta=flex*(.82,1.,.67)[i]
                R=fy(s*theta) if j else fx(-theta*.62)@fy(.35*s*theta)
                D[n]=affine(D[par][:3,:3]@R,h,apply(D[par],h))
    h=BONES['Satchel'][1]
    sway=(.006 if steady else .118 if sports else .069)*sin(a-.81)
    D['Satchel']=affine(D['Pelvis'][:3,:3]@fx(sway)@fy(-sway*.46),h,apply(D['Pelvis'],h))
    return D

def animate_fingers_and_body(rig,clip):
    import bpy
    from mathutils import Matrix
    refs={b.name:b.matrix_local.copy() for b in rig.data.bones}
    inv={name:mat.inverted() for name,mat in refs.items()}
    action=bpy.data.actions.new(clip)
    action.use_fake_user=True
    rig.animation_data_create().action=action
    prev={}
    for k in range(CLIPS[clip]):
        D={n:Matrix(m.tolist()) for n,m in profile_pose(clip,k).items()}
        invpose={n:m.inverted() for n,m in D.items()}
        for n,(parent,_,_) in BONES.items():
            pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION'
            m=inv[n]@(invpose[parent]@D[n] if parent else D[n])@refs[n]
            loc,q,_=m.decompose()
            if n in prev:q.make_compatible(prev[n])
            prev[n]=q.copy()
            pb.rotation_quaternion=q
            pb.keyframe_insert(data_path='rotation_quaternion',frame=k+1,group=n)
            if n in ('Root','Pelvis','Ball.L','Ball.R'):
                pb.location=loc
                pb.keyframe_insert(data_path='location',frame=k+1,group=n)
            else:pb.location=(0.,0.,0.)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in getattr(strip,'channelbags',()):
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    action['fps']=FPS
    action['travel_m']=float(profile_pose(clip,CLIPS[clip]-1)['Root'][1,3])
    return action

def face_controls(obj,part):
    basis=obj.shape_key_add(name='Basis',from_mix=False)
    rest=arr(part.v).astype(np.float32)
    X,Y,Z=rest.T;a=np.abs(X)
    def key(name,xyz):
        k=obj.shape_key_add(name=name,from_mix=False)
        k.data.foreach_set('co',np.ascontiguousarray(xyz,dtype=np.float32).ravel())
        k.value=0.
    for s,end in SIDES:
        p=rest.copy()
        for i,closed in part.blink.items():
            if s*X[i]>0:p[i]=closed
        key('Blink'+end,p)
        p=rest.copy()
        mask=np.clip((Y-.056)/.035,0,1)*np.exp(-((s*X-.031)/.023)**4-((Z-1.675)/.0098)**2)
        p[:,2]+=.0041*mask
        key('BrowLift'+end,p)
    p=rest.copy()
    mask=np.exp(-((a-.025)/.015)**2-((Z-1.588)/.016)**2)*np.clip((Y-.068)/.034,0,1)
    p[:,2]+=.0035*mask;p[:,0]+=.0016*mask*np.sign(X)
    key('QuietSmile',p)
    p=rest.copy()
    chin=np.exp(-(a/.044)**4)*np.clip((Y-.068)/.035,0,1)*np.exp(-((Z-1.577)/.016)**2)
    p[:,2]-=.0031*chin;p[:,1]+=.0009*chin
    key('LowerLip',p)
    ocular=set(i for face,tag in zip(part.f,part.tags) if tag in ('Iris','Pupil','EPS') for i in face)
    for sign,suf in SIDES:
        p=rest.copy()
        for i in ocular:
            p[i]+=part.gaze[sign][i]-rest[i]
        key('Look'+suf,p)

def animate_face(obj,clip):
    import bpy
    ks=obj.data.shape_keys
    a=bpy.data.actions.new('Face_'+clip);a.use_fake_user=True
    ks.animation_data_create().action=a
    count=CLIPS[clip]
    dates={'01_Idle':48,'02_Walk':12,'03_WalkInPlace':12,'04_PierWalk':35,'05_RightHand':61,'06_RunInPlace':40,'07_Jump':22}
    onset=dates[clip]
    for k in range(count):
        theta=tau*k/(count-1.)
        blink=segment(k,onset-2,onset)*(1.-segment(k,onset+1,onset+5))
        for s,end in SIDES:
            v0=ks.key_blocks['Blink'+end]
            v0.value=min(1.,blink*(1.+s*.011))
            v0.keyframe_insert(data_path='value',frame=k+1)
            eye=ks.key_blocks['Look'+end]
            eye.value=.27*max(0.,s*sin(theta+.3))*(1.-blink)
            eye.keyframe_insert(data_path='value',frame=k+1)
            brow=ks.key_blocks['BrowLift'+end]
            brow.value=.017+.091*max(0,sin(theta+.3+s*.21))
            brow.keyframe_insert(data_path='value',frame=k+1)
    return a


def _rest_at_first_key(path):
    """Set default presentation pose while retaining the original inverse binds.

    A newly loaded static driver sits at the wheel before the mixer starts.
    The animation data and skeleton remain unmodified.
    """
    with path.open('rb') as f:
        magic,version,n=struct.unpack('<4sII',f.read(12))
        z,kind=struct.unpack('<I4s',f.read(8))
        doc=json.loads(f.read(z));chunk=f.read()
    assert kind==b'JSON' and chunk[4:8]==b'BIN\0'
    widths={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    # Blender may emit zero Mikk tangents on a minute zipper or a straight
    # cuff strip after reduction. Orthonormalise the base frame only, never
    # the relative morph normal deltas. Recover collapsed axes in the tangent plane.
    chunk=bytearray(chunk)
    def vectors(index):
        acc=doc['accessors'][index]
        assert acc['componentType']==5126
        view=doc['bufferViews'][acc['bufferView']]
        n=widths[acc['type']]
        return np.ndarray((acc['count'],n),dtype='<f4',buffer=chunk,
            offset=8+view.get('byteOffset',0)+acc.get('byteOffset',0),strides=(view.get('byteStride',n*4),4))
    for mesh in doc.get('meshes',[]):
        for primitive in mesh['primitives']:
            attrs=primitive['attributes']
            if 'NORMAL' not in attrs:continue
            N=vectors(attrs['NORMAL'])
            bad=np.linalg.norm(N,axis=1)<1.e-5
            if np.any(bad):
                X=vectors(attrs['POSITION'])
                ix=doc['accessors'][primitive['indices']]
                bv=doc['bufferViews'][ix['bufferView']]
                idx=np.frombuffer(chunk,dtype={5121:'u1',5123:'<u2',5125:'<u4'}[ix['componentType']],count=ix['count'],
                     offset=8+bv.get('byteOffset',0)+ix.get('byteOffset',0)).reshape(-1,3)
                normal=np.zeros_like(N);tri=np.cross(X[idx[:,1]]-X[idx[:,0]],X[idx[:,2]]-X[idx[:,0]])
                for i in range(3):np.add.at(normal,idx[:,i],tri)
                N[bad]=normal[bad]
                N[np.linalg.norm(N,axis=1)<1.e-13]=(0.,1.,0.)
            N/=np.linalg.norm(N,axis=1,keepdims=True)
            if 'TANGENT' not in attrs:continue
            T=vectors(attrs['TANGENT'])
            xyz=T[:,:3];xyz-=N*(N*xyz).sum(1,keepdims=True)
            bad=np.linalg.norm(xyz,axis=1)<1.e-6
            Q=N[bad]
            if len(Q):xyz[bad]=np.cross(Q,np.eye(3)[np.argmin(abs(Q),axis=1)])
            xyz/=np.linalg.norm(xyz,axis=1,keepdims=True)
            T[:,3]=np.where(T[:,3]<0.,-1.,1.)
    seen=set()
    for clip in doc.get('animations',[]):
        for ch in clip['channels']:
            idx=ch['target'].get('node');param=ch['target']['path']
            if idx is None or param not in ('translation','rotation','scale') or (idx,param) in seen:continue
            seen.add((idx,param))
            s=clip['samplers'][ch['sampler']]
            a=doc['accessors'][s['output']]
            if a['componentType']!=5126 or 'bufferView' not in a or 'sparse' in a:continue
            view=doc['bufferViews'][a['bufferView']]
            offset=8+view.get('byteOffset',0)+a.get('byteOffset',0)
            vals=struct.unpack_from('<'+'f'*widths[a['type']],chunk,offset)
            node=doc['nodes'][idx]
            if 'matrix' not in node:node[param]=list(vals)
    new=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf8');new+=b' '*((-len(new))%4)
    with path.open('wb') as f:
        f.write(struct.pack('<4sIII4s',magic,version,20+len(new)+len(chunk),len(new),b'JSON'))
        f.write(new);f.write(chunk)


def _assign_track(owner,action,clip):
    block=owner.animation_data_create()
    idx=block.nla_tracks.new()
    idx.name=clip
    strip=idx.strips.new(clip,1,action)
    strip.name=clip
    strip.extrapolation='NOTHING'
    idx.mute=True

def hero_armature(coll):
    import bpy
    data=bpy.data.armatures.new('AC_Skeleton')
    rig=bpy.data.objects.new('Hero',data);coll.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,h,t) in BONES.items():
        b=data.edit_bones.new(n);b.head=tuple(h);b.tail=tuple(t)
        if parent:b.parent=data.edit_bones[parent]
        b.use_connect=False;b.use_deform=True
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type='STICK';data.pose_position='POSE'
    groups={k:data.collections.new(k) for k in ('Spine','Arms','Legs','Fingers','Accessory')}
    for n,b in data.bones.items():
        k=n.split('.')[0]
        name=('Fingers' if k in FINGERS else 'Legs' if k in ('Foot','Shin','Thigh','Ball') else
              'Arms' if k in ('Clavicle','Hand','UpperArm','Forearm') else
              'Accessory' if k=='Satchel' else 'Spine')
        groups[name].assign(b)
    rig['unit_m']=1.;rig['forward_axis']='+Y';rig['up_axis']='+Z'
    rig['scale_origin']='Between feet at z=0. Transform this armature to place the entire asset.'
    rig['authoring']='Procedural mesh, authored skin weights and animation, packed procedural maps'
    return rig

def make_hero():
    """Build a single rig in the active scene. No deletion or rendering."""
    import bpy
    scene=bpy.context.scene
    coll=bpy.data.collections.new('Hero | Central')
    scene.collection.children.link(coll)
    rig=hero_armature(coll)
    parts=geometry()
    portrait=None
    palette=None
    for part in parts:
        ob=prepare_hero_part(part,rig,coll,palette)
        if hasattr(part,'blink'):
            face_controls(ob,part)
            portrait=ob
    assert portrait is not None
    animations=[]
    for name in CLIPS:
        arm=animate_fingers_and_body(rig,name)
        face=animate_face(portrait,name)
        _assign_track(rig,arm,name)
        _assign_track(portrait.data.shape_keys,face,name)
        animations.append((arm,face))
    rig.animation_data.action=animations[0][0]
    portrait.data.shape_keys.animation_data.action=animations[0][1]
    rig['clips']=' | '.join(CLIPS)
    scene.frame_start=1;scene.frame_end=CLIPS['01_Idle']
    scene.frame_set(1);bpy.context.view_layer.update()
    return rig,portrait,animations

def _manifest(glb):
    with glb.open('rb') as f:
        magic,ver,length=struct.unpack('<4sII',f.read(12))
        n,tag=struct.unpack('<I4s',f.read(8))
        assert magic==b'glTF' and ver==2 and length==glb.stat().st_size and tag==b'JSON'
        g=json.loads(f.read(n))
    a=g['accessors'];animations=g.get('animations',[])
    entries=[dict(name=clip.get('name'),channels=len(clip['channels']),
            duration_s=max(a[s['input']]['max'][0] for s in clip['samplers']),
            paths=sorted({c['target']['path'] for c in clip['channels']})) for clip in animations]
    assert len(g.get('skins',[])) and len(animations)
    assert all('uri' not in tex for tex in g.get('images',[]))
    assert all('uri' not in b for b in g.get('buffers',[]))
    return dict(skins=len(g['skins']),bones=len(g['skins'][0]['joints']),nodes=len(g['nodes']),
      meshes=len(g['meshes']),triangles=sum(a[p['indices']]['count']//3 for mesh in g['meshes'] for p in mesh['primitives']),
      materials=len(g['materials']),images=len(g.get('images',[])),clips=entries,
      facial_targets=[k for mesh in g['meshes'] for k in mesh.get('extras',{}).get('targetNames',[])],
      extensions=g.get('extensionsUsed',[]))

def _verify_rig(s,rig,face,clips):
    import bpy
    deps=bpy.context.evaluated_depsgraph_get()
    foot=next(o for o in rig.children if 'Sneakers' in o.name)
    records=[]
    for arm_action,face_action in clips:
        rig.animation_data.action=arm_action
        face.data.shape_keys.animation_data.action=face_action
        clip=arm_action.name
        worst=0.;max_floor=0.;low=100.;high=-100.
        sports=clip in ('06_RunInPlace','07_Jump')
        samples=list(range(1,CLIPS[clip]+1,1 if sports else 6))
        if CLIPS[clip] not in samples:samples.append(CLIPS[clip])
        for f in samples:
            s.frame_set(f)
            d=profile_pose(clip,f-1)
            arm=rig.evaluated_get(deps)
            for name,(par,h,t) in BONES.items():
                b=arm.pose.bones[name]
                M=arr(b.matrix@b.bone.matrix_local.inverted())
                worst=max(worst,norm(apply(M,h)-apply(d[name],h)),norm(apply(M,t)-apply(d[name],t)))
            mesh=foot.evaluated_get(deps).data
            data=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get('co',data)
            bottom=float(data[2::3].min())
            low=min(low,bottom);high=max(high,bottom)
            max_floor=max(max_floor,abs(bottom))
        records.append(dict(clip=clip,frames=CLIPS[clip],samples=len(samples),joint_error_m=worst,
                            max_abs_floor_z_m=max_floor,travel_m=arm_action['travel_m']))
        records[-1].update(lowest_sole=low,highest_sole=high)
        assert worst<.00005,records[-1]
        if sports:
            print('SHOE CONTACT',clip,round(low,6),round(high,6),flush=True)
            assert low>-.016 and low<.004 and .035<high<.47,records[-1]
        else:assert max_floor<.00015,records[-1]
    rig.animation_data.action=clips[0][0]
    face.data.shape_keys.animation_data.action=clips[0][1]
    s.frame_set(1);bpy.context.view_layer.update()
    return records

def _build(out):
    start=time.monotonic()
    out.mkdir(exist_ok=True,parents=True)
    temp=out/'.runtime';temp.mkdir(exist_ok=True)
    tempfile.tempdir=str(temp)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
    s.render.fps=24;s.render.fps_base=1.
    s.render.threads_mode='FIXED';s.render.threads=2
    s.name='Central | Hero'
    rig,face,clips=make_hero()
    report=dict(engine=bpy.app.version_string,axis='X right / Y forward / Z up',fps=24,
                bones=len(rig.data.bones),materials=len(bpy.data.materials),
                packed_maps=len([x for x in bpy.data.images if x.packed_file]),
                facial_targets=[k.name for k in face.data.shape_keys.key_blocks][1:],meshes=[])
    coords=[]
    for o in rig.children:
        if o.type!='MESH':continue
        mesh=o.data;mesh.calc_loop_triangles()
        count=len(mesh.vertices);tri=len(mesh.loop_triangles)
        V=np.empty(count*3,dtype=np.float32);mesh.vertices.foreach_get('co',V)
        V=V.reshape(-1,3);coords.append(V)
        assert np.isfinite(V).all()
        report['meshes'].append(dict(name=o.name,vertices=count,triangles=tri,
                    materials=len(mesh.materials),groups=len(o.vertex_groups),uv=len(mesh.uv_layers)))
    report['meshes'].sort(key=lambda x:x['name'])
    report['total_vertices']=sum(m['vertices'] for m in report['meshes'])
    report['total_triangles']=sum(m['triangles'] for m in report['meshes'])
    report['rest_bounds_m']=[np.vstack(coords).min(0).tolist(),np.vstack(coords).max(0).tolist()]
    print('MODEL CHECK',report['total_triangles'],round(time.monotonic()-start,2),'s',flush=True)
    report['playback_checks']=_verify_rig(s,rig,face,clips)
    for ob in s.objects:ob.select_set(False)
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    # Opening the file in solid material colour shows the actual material swatches.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                from mathutils import Vector
                sp=area.spaces.active
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
                sp.overlay.show_overlays=False
                sp.region_3d.view_location=Vector((0.,0.,.970))
                sp.region_3d.view_distance=3.14
                sp.region_3d.view_rotation=Vector((-.68,-1.25,-.103)).to_track_quat('-Z','Y')
    stem='Hero_web' if WEB_ASSET else 'Hero'
    blend=out/(stem+'.blend');glb=out/(stem+'.glb')
    if not WEB_ASSET:bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,check_existing=False)
    print('BLEND SAVED',round(time.monotonic()-start,2),'s',flush=True)
    bpy.ops.export_scene.gltf(filepath=str(glb),check_existing=False,
        export_format='GLB',export_image_format='AUTO',export_materials='EXPORT',
        export_animations=True,export_animation_mode='ACTIONS',
        export_anim_single_armature=False,export_merge_animation='NLA_TRACK',
        export_force_sampling=True,export_frame_range=False,
        export_frame_step=1,export_anim_slide_to_zero=True,export_optimize_animation_size=True,
        export_optimize_animation_keep_anim_armature=True,
        export_optimize_disable_viewport=True,export_skins=True,export_def_bones=False,
        export_morph=True,export_try_sparse_sk=True,export_morph_normal=True,export_morph_animation=True,
        export_texcoords=True,export_normals=True,export_tangents=True,export_yup=True,
        export_apply=False,export_extras=True)
    _rest_at_first_key(glb)
    report['glb']=_manifest(glb)
    report['seconds']=round(time.monotonic()-start,2)
    report['files']={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in ((glb,) if WEB_ASSET else (blend,glb))}
    (out/(stem+'_qa.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('PACKED',json.dumps(report['glb']),flush=True)

if __name__=='__main__':
    argv=sys.argv[1:]
    output=Path(__file__).resolve().parent
    if '--out' in argv:output=Path(argv[argv.index('--out')+1]).resolve()
    WEB_ASSET='--web' in argv
    _build(output)

