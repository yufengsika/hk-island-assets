"""HK07 | Central civilian. Original metric, articulated character asset.

Import from Blender with NumPy. Do not reset the current scene or initiate renders.
Local coordinates: X right, Y forward, Z up in metres. The armature stays put,
root bone advances, and feet use fixed plant positions plus sole pivots.
The numerical motion and mesh builders can also run outside Blender for QA.
"""
from math import sin, cos, acos, sqrt, atan2, pi, tau, exp, radians as rad
from collections import defaultdict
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
'Indigo':('075159',.57,.0,.06),'Drill':('0d5c61',.56,.0,.05),'Raw':('30343a',.77,.0,.0),
'Seam':('185e61',.64,.0,.02),'Thread':('377275',.65,.0,.0),'PantsSeam':('414347',.76,.0,.0),
'Inlay':('172327',.65,.0,.0),'Stripe':('1b3638',.63,.0,.0),'Binding':('777e7b',.52,.12,.0),
'Leather':('363531',.55,.0,.05),'Strap':('292e31',.68,.0,.0),'Wax':('554c41',.53,.0,.06),
'Vinyl':('1d2429',.42,.02,.09),'Rubber':('292c2f',.73,.0,.0),
'EPS':('deddd3',.38,.0,.05),'Shell':('f7f5e9',.33,.0,.1),
'Steel':('879496',.43,.62,.03),'Nickel':('c2cccd',.18,.8,.07),'Brass':('ba9b62',.35,.60,.08),
'Amber':('e2a134',.49,.07,.05),'Warning':('cb7b28',.43,.08,.0),'Lens':('304458',.13,.52,.37),
'Tread':('c9c7ba',.77,.02,.0),'Foam':('e6e5dc',.66,.0,.0),'Trainer':('f3f1e9',.65,.0,.0),
'Cut':('d3d4d0',.61,.0,.0),'Lace':('f3f2ed',.80,.0,.0),
'Skin':('cb8d6d',.49,.0,.018),'Ear':('b27358',.56,.0,.0),'Nose':('c88867',.59,.0,.0),
'Lips':('ac6656',.52,.0,.06),'Crease':('714235',.7,.0,.0),'Cuticle':('db9d83',.45,.0,.04),
'Hair':('191615',.43,.0,.05),'Under':('100f0f',.55,.0,.0),'Tuft':('241f1c',.46,.0,.03),
'Glint':('352b25',.44,.0,.04),'Brow':('302520',.64,.0,.0),'Iris':('34251f',.23,.0,.21),
'Pupil':('151516',.19,.0,.19),'Lid':('a76951',.61,.0,.0),'Sclera':('c7b6a5',.34,.0,.15),
'Clear':('aec9cf',.085,.04,.28),'Silver':('dce3e3',.19,.78,.15)}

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

def torso():
    B=Parts('01_SeaGlassJacket')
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
      (1.437,.0,.008,.207,.121),(1.461,.0,.009,.209,.116),(1.486,.0,.014,.145,.098),
      (1.507,.0,.014,.092,.086),(1.514,.0,.013,.070,.069)],wr,.94)
    B.form(shoulder,span(.998,1.514,.0052),'Indigo',w,64)
    # Front centre placket, welt pockets and elasticated ribbed hems.
    B.form(shoulder,span(.997,1.044,.006),'Stripe',w,64,.002,False)
    for side in (-1,1):
        B.path([shoulder(pi/2+.035*side,z,.0032) for z in span(1.017,1.465,.004)],.0043,'Inlay',w,8)
        B.path([shoulder(pi/2+.020*side,z,.005) for z in span(1.017,1.465,.004)],.0011,'Nickel',w,6)
        B.path([shoulder(pi/2+side*(1.048-.448*t),1.049+.147*t,.0026) for t in np.linspace(0,1,30)],.0062,'Inlay',w,8)
        B.path([shoulder(pi/2+side*(1.101-.448*t),1.049+.147*t,.0027) for t in np.linspace(0,1,30)],.001,'Seam',w,6)
        B.path([shoulder(pi*1.5+side*(.756+.11*t),1.047+.384*t,.0022) for t in np.linspace(0,1,50)],.0012,'Seam',w,6)
    B.box(shoulder(pi/2,1.427,.006),(.011,.006,.022),'Nickel',w,b=.002)
    neck=Cloth([(1.439,0,.025,.117,.104),(1.474,0,.026,.101,.092),(1.497,0,.023,.075,.073),(1.516,0,.020,.065,.069)])
    B.form(neck,span(1.439,1.516,.004),'Inlay',w,58)
    collar=Cloth([(1.448,0,.018,.127,.107),(1.471,0,.014,.101,.096),
       (1.501,0,.015,.087,.084),(1.525,0,.017,.079,.077)],None,.97,
       lambda q,z,p:p-v(0.,0.,.068*max(0.,sin(q))**5))
    Q=span(1.721,pi*2+1.418,.034)
    B.band(collar,Q,span(1.452,1.525,.004),'Stripe',w,.0016,.0012)
    for i in range(20):
        z=1.453+.00367*i
        B.path([collar(q,z,.00165) for q in Q[::2]],.00065,'Seam',w,5)
    B.path([collar(q,1.525,.00156) for q in Q],.003,'Inlay',w,7)
    # Diagonal cross-body webbing. The woven strips wrap over the right shoulder.
    C=Parts('02_Crossbody')
    def strap(t,h,side):
        z=1.003+t*.464
        x=-.133+.268*t+h
        _,_,r,b=shoulder.section(z)
        q=side*acos(max(-.99,min(.99,x/r)))
        return shoulder(q,z,.0085)+v(0,side*.006,0)
    for side in (-1,1):
        T=np.linspace(0.,1.,97)
        rows=[[strap(t,h,side) for h in np.linspace(-.022,.022,9)] for t in T]
        C.grid(rows,'Strap',w,False,False,side>0)
        for h in (-.022,.022):
            C.path([strap(t,h,side) for t in T],.0016,'Vinyl',w,7)
            C.path([strap(t,h*.86,side)+v(0.,side*.0008,0.) for t in T],.00061,'Wax',w,6)
    def over(t,h):
        a=strap(1,h,-1);b=strap(1,h,1)
        return a+(b-a)*t+v(.008,0.,.041)*sin(pi*t)**.72
    C.grid([[over(t,h) for h in np.linspace(-.022,.022,7)] for t in np.linspace(0.,1.,25)],'Strap',w,False,False)
    for h in (-.022,.022):
        C.path([over(t,h) for t in np.linspace(0.,1.,28)],.0015,'Vinyl',w)
    a=strap(.678,.0,1)
    C.box(a,(.055,.011,.045),'Vinyl',w,fy(.51),.003)
    C.box(a+v(0,.007,.0),(.051,.004,.013),'Steel',w,fy(.51),.0012)
    R=fz(-.45)@fy(.130);center=v(-.128,-.140,.932)
    def at(x,y,z):return center+R@v(x,y,z)
    for d,size,m,r in ((0.,(.186,.066,.194),'Leather',.022),(-.036,(.172,.030,.15),'Strap',.013)):
        C.box(at(0,d,0),size,m,'Pelvis',R,r)
    for z in (.034,.078):
        path=[at(t,-.052 if z<.05 else -.036,z) for t in np.linspace(-.07,.07,13)]
        C.path(path,.0030,'Vinyl','Pelvis')
        C.box(path[3],(.011,.009,.023),'Steel','Pelvis',R,.002)
    for side in (-1,1):
        C.path([at(side*.094,0.,.064),at(side*.084,.0,.092),strap(.018,.0,side)],.011,'Strap','Pelvis',10)
    return B,C

def arms():
    M=Parts('03_Sleeves')
    G=Parts('04_Hands')
    for s,end in SIDES:
        u='UpperArm'+end;f='Forearm'+end;h='Hand'+end
        def w(x,y,z):
            if z<1.:return blend(h,f,segment(z,.825,.908))
            if z<1.31:return blend(f,u,segment(z,1.06,1.22))
            k=segment(z,1.377,1.521)*(.19+.81*(1-segment(abs(x),.133,.26)))
            return blend(u,'Clavicle'+end,k)
        q=pi if s<0 else 0.
        wr=folds([(.960,q,.025,.011,.009,2),(1.005,q+1.22,-.032,.012,.006,3),
          (1.073,q-1.5,.022,.012,.008,3),(1.112,q+1.4,-.022,.012,.009,3),
          (1.149,1.55,.017,.010,.010,2),(1.178,1.66,-.031,.014,.011,2),
          (1.244,q-1.5,.057,.016,.010,4),(1.333,q+1.38,-.020,.011,.006,4),
          (1.412,q+.77,.016,.011,.006,2)])
        F=Cloth([(.864,s*.290,.045,.041,.049),(.915,s*.286,.032,.047,.055),
          (.942,s*.284,.026,.062,.065),(1.017,s*.279,.002,.065,.068),
          (1.094,s*.269,-.022,.069,.072),(1.145,s*.267,-.030,.065,.070),
          (1.211,s*.253,-.022,.068,.074),(1.279,s*.245,-.015,.079,.082),
          (1.369,s*.226,-.002,.076,.079),(1.424,s*.211,.003,.077,.081),
          (1.458,s*.204,.005,.071,.078),(1.482,s*.191,.005,.047,.054),
          (1.49,s*.187,.006,.021,.027)],wr,.95)
        M.form(F,span(.864,1.49,.0051),'Indigo',w,42)
        M.form(F,span(.865,.913,.0045),'Stripe',w,42,.001,False)
        for h0 in np.linspace(.872,.909,8):
            M.path([F(t,h0,.0014) for t in arc(38)],.00066,'Seam',w,5,True)
        M.path([F(q+.62,z,.0015) for z in span(.916,1.37,.007)],.00116,'Seam',w,6)
        palm=Cloth([(.747,s*.295,.069,.015,.033),(.774,s*.298,.070,.021,.049),
          (.809,s*.297,.064,.020,.045),(.839,s*.291,.052,.024,.036),
          (.861,s*.290,.046,.025,.035),(.887,s*.288,.041,.028,.038)],None,.89)
        G.form(palm,span(.747,.887,.0045),'Skin',h,30)
        for j in range(4):
            y=.106-j*.0223
            t=[.695,.691,.700,.713][j]
            centers=[v(s*x,y+off,z) for x,off,z in (
                (.296,0,.777),(.296,.002,.755),(.294,.003,.742),(.289,.004,(t+.755)*.50),
                (.282,.007,t+.010),(.276,.008,t+.004),(.265,.009,t),(.260,.009,t+.002))]
            G.path(centers,[.0115,.0114,.0109,.0105,.0095,.0092,.0086,.0052],'Skin',h,14)
            G.ell((s*.269,y+.009,t-.0078),(.0072,.0058,.00128),'Cuticle',h,14,7,fy(-s*.12))
            G.ell((s*.310,y,.769),(.006,.008,.010),'Skin',h,10,6)
        G.path([(s*.285,.089,.824),(s*.271,.114,.795),(s*.259,.123,.769),(s*.258,.116,.751),(s*.261,.11,.748)],[.014,.015,.013,.011,.006],'Skin',h,12)
    for layer in (M,G):
        for index,p0 in enumerate(layer.v):
            sign=1 if p0[0]>0 else -1
            cut=.009+.009*segment(p0[2],.88,1.14)+.007*segment(p0[2],1.30,1.48)
            layer.v[index]=arr(p0)-v(sign*cut,0.,0.)
    return M,G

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
    return M


def cranium():
    N=Parts('07_Portrait')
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
        if sin(q)>0:a[1]+=relief(a[0],z)*segment(sin(q),.11,.60)
        return a
    def front(x,z,off=0.):
        _,_,a,d=skull.section(z)
        q=acos(cap(max(-.999,min(.999,x/a)),1/.98))
        p=contour(q,z,0.)
        return v(x,p[1]+off,z)
    zz=sorted(set(list(span(1.543,1.552,.0015))+list(span(1.552,1.68,.00115))+list(span(1.68,1.77,.003))))
    Q=np.r_[np.linspace(0,pi,128,endpoint=False),np.linspace(pi,tau,48,endpoint=False)]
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
        # Narrow almond-shaped eyes. The iris is clipped by both eyelids.
        def center(t):return 1.65625+.0012*t+.00024*s
        def bounds(t):
            r=max(.00001,1.-t*t)**.76
            return (center(t)-.00358*r,center(t)+.00477*r)
        def eye(t,z,d=0.):
            x=s*(.0322+.0164*t)
            return front(x,z,d+.00045+.00275*max(.0,1-t*t)-.00030*((z-center(t))/.0048)**2)
        def edge(t,top,off=.0):
            z=bounds(t)[int(top)]
            return eye(t,z,off)
        N.grid([[eye(t,lerp0(*bounds(t),u)) for t in np.linspace(-.998,.998,42)] for u in np.linspace(.0,1.,10)],'Sclera',w,False,False,s>0)
        for radius,ink,off in ((.00565,'Iris',.00019),(.00335,'Pupil',.00041)):
            def iris(k,u):
                t=k*radius/.0164-.042*s
                lo,hi=bounds(t)
                wide=radius*sqrt(max(.00001,1-k*k))
                z=lerp0(max(lo,1.657-wide),min(hi,1.657+wide),u)
                return eye(t,z,off)
            N.grid([[iris(k,u) for k in np.linspace(-.999,.999,29)] for u in np.linspace(0,1,10)],ink,w,False,False,s>0)
        N.ell(eye(-.15*s,1.6588,.00078),(.00075,.00045,.00055),'EPS',w,10,6)
        for top in (0,1):
            ar=np.linspace(-.997,.997,39)
            def eyelid(t,u):
                a=edge(t,top,.00008)
                b=front(s*(.0322+.0164*t),a[2]+(.00615 if top else -.0053),.00015)
                return a+(b-a)*u+v(0,.0009*sin(pi*u),0)
            N.grid([[eyelid(t,u) for t in ar] for u in np.linspace(.0,1.,7)],'Skin',w,False,False,(s>0)==bool(top))
            N.path([edge(t,top,.00037) for t in ar],[(.00057 if top else .00019)*max(.32,(1-t*t)**.31) for t in ar],'Brow' if top else 'Lid',w,6)
        N.path([eyelid(t,.46)+v(0,.00021,0) for t in np.linspace(-.78,.86,30)],.00024,'Lid',w,5)
        # Arched brows with individually tapered outer strokes.
        def brow(t):return front(s*(.012+.043*t),1.6720+.0039*sin(t*pi)-.00185*t,.0006)
        ts=np.linspace(.0,1.,39)
        N.path([brow(t) for t in ts],[.00048+.00235*(sin(t*pi)**.55)*(1.-.36*t) for t in ts],'Brow',w,9)
        for t in np.linspace(0.,.967,26):
            N.path([brow(t)+v(0,.0014,-.0022*(1-t)),brow(t+.02)+v(0,.00186,.00155),brow(t+.033)+v(0,.00108,.00246*(1-t))],[.00019,.00023,.00007],'Under',w,5)
    X=np.linspace(-.996,.996,54)
    def mouth(t,j,b):
        fall=max(.0001,(1.-t*t))**.85
        base=1.5880+.0011*t*t-.00046*cos(3*pi*t)
        h=(.0054+.0011*sin(3*pi*abs(t))) if j else -.007
        return front(.0259*t,base+b*h*fall,.00045+.00221*fall*(.31+.69*sin(pi*b)))
    for upper in (0,1):
        N.grid([[mouth(t,upper,b) for t in X] for b in np.linspace(0.,1.,8)],'Lips',w,False,False,bool(upper))
    N.path([mouth(t,1,0)+v(0,.00030,0) for t in X],.00042,'Crease',w,6)
    # Fine circular metal rims and curved temples. Open centre bridge.
    for s in (-1,1):
        def lens(t,k=1.):
            xp=.0345+.0257*cap(cos(t),.91)*k
            z=1.6479+.0222*cap(sin(t),.92)*k+.00084*cos(t)*k
            return v(s*xp,.142-.0087*segment(xp,.008,.068)+.0011*(1-k*k),z)
        ring=arc(68)
        A.path([lens(t) for t in ring],.00077,'Silver',w,9,True)
        A.grid([[lens(t,k) for t in ring] for k in (.012,.27,.54,.79,.988)],'Clear',w,caps=False,flip=s<0)
        hinge=lens(.30)
        A.path([hinge,(s*.067,.131,1.656),(s*.073,.10,1.658),(s*.077,.060,1.659),(s*.079,.027,1.656),(s*.081,.008,1.647)],.00109,'Nickel',w,9)
        A.box((s*.063,.133,1.655),(.008,.003,.0034),'Brass',w,b=.0009)
        A.disk((s*.063,.1349,1.655),(0,1,0),.00085,.0005,'Silver',w,10)
        A.path([(s*.077,.052,1.659),(s*.079,.026,1.656),(s*.081,.008,1.647),(s*.080,.005,1.642)],.00145,'Under',w)
        A.ell((s*.010,.139,1.643),(.00136,.00249,.00445),'Clear',w,14,8,fy(-s*.42))
    A.path([(.0105*t,.142+.00125*(1-t*t),1.655+.0030*(1.-t*t)) for t in np.linspace(-1,1,26)],.00096,'Brass',w,9)
    return N,A

def lerp0(a,b,t):return a+(b-a)*t


def hair():
    """Swept centre part, layered temple waves, feathered crown and nape."""
    H=Parts('09_WavedHair')
    rng=np.random.default_rng(29)
    head='Head'
    core=v(0,.022,1.678)
    def sample(points,u):
        x=min(len(points)-1.000001,u*(len(points)-1));i=int(x);t=x-i
        a,b,c,d=points[max(0,i-1)],points[i],points[i+1],points[min(i+2,len(points)-1)]
        return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d)))
    def lock(path,r,h,m,lines=3,res=18):
        points=[arr(p) for p in path]
        T=np.linspace(.0,1.,res)
        rows=[];frames=[];last=None
        for t in T:
            p=sample(points,t)
            axis0=unit(sample(points,min(t+.007,1.))-sample(points,max(t-.007,0.)))
            normal=unit(p-core)
            x=unit(np.cross(normal,axis0))
            if last is not None and x@last<0.:x=-x
            last=x
            y=unit(np.cross(axis0,x))
            w=(.23+.77*segment(t,.0,.24))*(1.-.984*segment(t,.59,1.))
            r1=r*w*(1+.12*sin(t*10))
            r2=h*w
            rows.append([p+x*r1*cos(a)+y*r2*sin(a) for a in arc(10)])
            frames.append((p,x,y,r1,r2))
        H.grid(rows,m,head)
        for j in range(lines):
            shift0=rng.uniform(-1.,1.)
            spread=-.90+1.8*(j+.48)/lines
            stroke=[]
            for i,(p,x,y,r1,r2) in enumerate(frames):
                t=T[i];a=spread+.099*sin(t*6.3+shift0)
                stroke.append(p+x*r1*sin(a)+y*(r2*cos(a)+.00039))
            H.path(stroke,[.000075+.000245*(sin(pi*t)**.55) for t in T],
              'Glint' if j%4==1 else ('Tuft' if j%3==0 else 'Under'),head,4)
    def base(q,u):
        front=max(0.,sin(q))
        k=1.570+.053*cos(q)**2+.075*front+.059*front**12
        phi=acos(max(-.998,min(.998,(k-1.673)/.115)))
        a=(1.-u)*phi+.0009
        x=.094*cos(q)*sin(a)
        y=.023+.113*sin(q)*sin(a)
        z=1.673+.111*cos(a)-.007*exp(-(x/.014)**2)*segment(u,.54,.94)
        return v(x,y,z)
    H.grid([[base(q,t) for q in arc(72)] for t in np.linspace(0.,1.,26)],'Under',head)
    # Overlapping, independently tapered locks. The centre line alternates direction.
    for s in (-1,1):
        for j in range(10):
            t=j/9.
            jitter=rng.normal(0,.0025)
            a=.104-.162*t
            lock([(s*.004,a,1.741+.034*sin(pi*t)),
                  (s*.023,a+.006,1.773+.019*sin(pi*t)),
                  (s*.052,a+.006,1.776+.002*s+.007*sin(pi*t)),
                  (s*(.072+.007*sin(t*8)),a-.002,1.750+jitter),
                  (s*(.088+.010*sin(pi*t)),a-.006,1.727+.011*cos(t*11)),
                  (s*(.099+.007*sin(t*11)),a-.013,1.714+.009*sin(t*18)),
                  (s*(.099+.009*sin(t*14)),a-.026,1.690+.008*cos(t*16))],
                  .0156,.0098,'Hair' if j%3 else 'Tuft',4,19)
        # Front curtain strands curve away from the part and turn back at the temple.
        for j in range(11):
            t=j/10.;size=.013-.005*t
            xx=lambda a:s*a
            path=[(xx(.004+.010*t),.089+.033*t,1.738+.013*(1-t)),
                  (xx(.024+.009*t),.097+.034*t,1.777-.044*t+.005*s),
                  (xx(.047+.001*t),.105+.039*t,1.770-.068*t),
                  (xx(.067-.015*t),.098+.045*t,1.748-.065*t),
                  (xx(.081-.014*t),.089+.039*t,1.728-.056*t),
                  (xx(.102-.024*t),.079+.027*t,1.716-.051*t+.004*sin(14*t)),
                  (xx(.099-.025*t),.066+.025*t,1.710-.049*t+.007*cos(20*t))]
            lock(path,size,.0075,'Hair' if j%4 else 'Tuft',4,20)
        for j in range(6):
            t=j/5
            lock([(s*(.002+.011*t),.126,1.739+.017*t),
                (s*(.011+.023*t),.138,1.719+.014*t),
                (s*(.020+.028*t),.142,1.685+.012*t),
                (s*(.030+.033*t),.136,1.670+.006*sin(10*t)),
                (s*(.043+.030*t),.128,1.663+.007*t)],
                .003+.002*t,.0033,'Hair',2,14)
        for j in range(13):
            t=j/12
            y=-.062+.144*t
            # Hair above and behind the ear, leaving the front temple free.
            lock([(s*.067,y+.019,1.729+.012*cos(t*5)),
                 (s*.086,y+.006,1.718),
                 (s*.093,y+.002,1.692+.011*cos(t*8)),
                 (s*.099,y-.011,1.674+.008*sin(t*14)),
                 (s*.102,y-.027,1.672+.005*sin(t*15)),
                 (s*.093,y-.043,1.654+.015*t)],
                 .013,.008,'Hair' if j%2 else 'Under',3,16)
        for j in range(6):
            t=j/5
            lock([(s*.073,.047+.029*t,1.695),
                 (s*.085,.044+.029*t,1.666),
                 (s*.078,.044+.014*t,1.649),
                 (s*.072,.047+.012*t,1.626+.011*t)],
                 .006,.004,'Hair',2,13)
    # Back view is the primary playable angle; vary lengths, wave and nape direction.
    for layer in range(3):
        for j in range(25):
            q=pi+.109+.121*j+.052*(layer%2)
            dx=.009*(rng.random()-.5)
            finish=1.561+.039*cos(q)**2+.034*layer+.006*sin(q*11)+dx
            path=[]
            for i in range(7):
                t=i/6
                a=q+.118*sin(5*t+q*4+layer)
                top=1.726+.024*layer+.017*sin(q*2.1)
                z=lerp0(top,finish,t)
                rx=.093-.032*segment(t,.55,1.)+.001*layer+.005*sin(8.0*t+q)
                ry=.111-.041*segment(t,.72,1.)+.004*layer+.0045*sin(8*t+q)
                if t<.34:rx*=.71+.29*t/.34;ry*=.77+.23*t/.34
                x=rx*cos(a)
                y=.017+ry*sin(a)
                path.append((x,y,z))
            lock(path,.0105 if layer else .008,.0058+.00065*layer,'Hair' if j%5 else 'Tuft',3,16)
    return H


def tape(torso_mesh,arm_mesh):
    """Follow both garment meshes and transfer the underlying skin weights."""
    tables=[]
    for m in (torso_mesh,arm_mesh):
        faces=[(f[0],f[i],f[i+1]) for f,k in zip(m.f,m.tags)
                   if k=='Indigo' and m.v[f[0]][2]>1.213 for i in range(1,len(f)-1)]
        F=np.array(faces)
        tables.append((m,F,arr(m.v)[F]))
    for side in (-1,1):
        for y0 in (.020,.044):
            rows=[];bindings=[]
            for y in np.linspace(y0-.006,y0+.006,5):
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
                    radius=best+.00165
                    grid.append(v(side*(.131+radius*dx),y,1.346+radius*dz))
                rows.append(grid)
            start=len(arm_mesh.v)
            arm_mesh.grid(rows,'Amber','Chest',False,False,side<0)
            arm_mesh.w[start:]=bindings

def geometry():
    coat,bag=torso()
    sleeves,hands=arms()
    tape(coat,sleeves)
    return [coat,bag,sleeves,hands,trousers(),boots(),*cranium(),hair()]

_TEXTURE_CLASSES={'Indigo':'twill','Raw':'twill','Drill':'twill','Leather':'hide','Trainer':'twill','Tread':'rubber','Strap':'twill'}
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
    name='HK07_'+id
    image=bpy.data.images.get(name)
    if image:return image
    import tempfile,pathlib
    data=np.clip(np.rint(arr[::-1]*255),0,255).astype(np.uint8)
    h,w=data.shape[:2]
    with tempfile.TemporaryDirectory(prefix='hk07-') as tmp:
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
    kind=_TEXTURE_CLASSES[k]
    if kind not in _TILE_DATA:_TILE_DATA[kind]=_microstructure(kind)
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
    n='M_HKC_'+k+('_Lite' if not detail else '')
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
    val('IOR',1.58 if k in ('Lens','Visor') else 1.47)
    fabric=k in ('Indigo','Raw','Drill','Seam','Knee','Canvas','Glove','Inlay','Filter')
    if fabric:val('Sheen Weight',.105);val('Sheen Roughness',.58)
    if k in ('Skin','Ear','Nose','Lips'):
        val('Subsurface Weight',.15);val('Subsurface Scale',.006)
    if k in ('Hair','Under','Tuft','Glint'):
        val('Anisotropic IOR Level',.40)
        val('Sheen Weight',.095)
        val('Sheen Roughness',.34)
    if k=='Clear':
        val('Alpha',.087)
        if hasattr(m,'surface_render_method'):m.surface_render_method='BLENDED'
        m.diffuse_color=(*rgb,.087)
    if detail and k in _TEXTURE_CLASSES:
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

def animate_worker(rig,start=1,frames=72,action_name='HK07_PierWalk'):
    """Bake the solved pose to local quaternion keys, no handlers or live constraints."""
    import bpy
    from mathutils import Matrix
    refs={b.name:b.matrix_local.copy() for b in rig.data.bones}
    inv={name:mat.inverted() for name,mat in refs.items()}
    action=bpy.data.actions.new(action_name)
    rig.animation_data_create().action=action
    prev={}
    for e in range(frames):
        D={name:Matrix(mat.tolist()) for name,mat in pose_at(e).items()}
        invPose={name:mat.inverted() for name,mat in D.items()}
        for name in BONES:
            pb=rig.pose.bones[name]
            par=BONES[name][0]
            relative=invPose[par]@D[name] if par else D[name]
            basis=inv[name]@relative@refs[name]
            loc,q,scale=basis.decompose()
            pb.rotation_mode='QUATERNION'
            if name in prev:q.make_compatible(prev[name])
            prev[name]=q.copy()
            pb.rotation_quaternion=q
            if name!='Root':
                pb.keyframe_insert(data_path='rotation_quaternion',frame=start+e,group=name)
            if name in ('Root','Pelvis','Ball.L','Ball.R'):
                pb.location=loc
                pb.keyframe_insert(data_path='location',frame=start+e,group=name)
            else:pb.location=(0,0,0)
    # Every integer frame is keyed. Linear interpolation preserves travel at subframes.
    if hasattr(action,'layers') and len(action.layers):
        curves=[fc for layer in action.layers for strip in layer.strips
                for bag in getattr(strip,'channelbags',()) for fc in bag.fcurves]
    else:curves=[]
    if not curves:curves=list(getattr(action,'fcurves',()))
    for fc in curves:
        for key in fc.keyframe_points:key.interpolation='LINEAR'
    action['FPS']=FPS;action['stride_m']=STRIDE;action['cycle_frames']=PERIOD
    return action

def build_worker(origin=(0.,0.,0.),heading=0.,start=1,frames=72,animate=True,
                 prefix='HKC',detail=True,collection=None):
    """Return a skinned armature, without changing lens, lights, frame range or world.

    Set the scene to 24 fps. Positive heading is radians about +Z, so -pi/2
    sends the worker toward +X. The rest pose faces local +Y.
    Set detail=False for geometry-only exports of base PBR without procedural bump.
    """
    import bpy
    if frames<1:raise ValueError('frames must be positive')
    scene=bpy.context.scene
    if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    if collection is None:
        collection=bpy.data.collections.new(prefix+'_Traveller')
        scene.collection.children.link(collection)
    data=bpy.data.armatures.new(prefix+'_Skeleton')
    rig=bpy.data.objects.new(prefix+'_Rig',data)
    collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    edit={}
    for name,(parent,head,tail) in BONES.items():
        bone=data.edit_bones.new(name)
        bone.head=tuple(head);bone.tail=tuple(tail)
        if parent:bone.parent=edit[parent]
        bone.use_connect=False;bone.use_deform=True
        edit[name]=bone
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type='STICK'
    rig.location=origin;rig.rotation_euler=(0.,0.,heading)
    for part in geometry():_attach(part,rig,collection,prefix,detail)
    rig['axis_forward']='+Y';rig['units']='m';rig['stride_m']=STRIDE
    rig['gait_period_frames']=PERIOD;rig['frame_rate']=FPS
    rig['advance_m']=float((frames-1)*STRIDE/PERIOD) if animate else 0.
    if animate:
        animate_worker(rig,start=start,frames=frames,action_name=prefix+'_PierWalk')
        scene.frame_set(scene.frame_current)
    bpy.context.view_layer.update()
    return rig

PROOF_CAMERAS=(
    ('Rear',(.89,-4.54,1.27),(0.,0.,.902),43),
    ('Lateral',(5.68,.17,1.01),(0.,0.,.910),51),
    ('Visor',(-.73,1.33,1.767),(0.,.074,1.640),72))

def test_cameras(rig,start=1,frames=72,prefix='HKC',follow=True):
    """Three reproducible review angles. Only creates cameras, never renders or activates."""
    import bpy
    from mathutils import Vector
    cameras={}
    # 16:9 proof. Side view fixes the floor horizon, close-up tests reflections.
    for name,eye,target,lens in PROOF_CAMERAS:
        data=bpy.data.cameras.new(prefix+'_'+name)
        data.lens=lens;data.sensor_width=36.;data.clip_start=.018
        ob=bpy.data.objects.new(prefix+'_'+name,data)
        bpy.context.scene.collection.objects.link(ob);ob.parent=rig
        ob.location=eye
        ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        if follow:
            for i in range(frames):
                ob.location=(eye[0],eye[1]+i*STRIDE/PERIOD,eye[2])
                ob.keyframe_insert(data_path='location',frame=start+i)
        cameras[name]=ob
    return cameras

def produce():
    """Optional hook for the HK Island Assets studio export pipeline. No local render."""
    import bpy
    import studio
    studio.clean()
    sc=bpy.context.scene
    sc.frame_start=1;sc.frame_end=72;sc.render.fps=FPS;sc.render.fps_base=1.
    rig=build_worker(detail=True)
    sc.frame_set(1)
    out=studio.OUT/'Textures/Characters';out.mkdir(parents=True,exist_ok=True)
    for image in bpy.data.images:
        if image.name.startswith('HK07_') and image.packed_file:
            dest=out/(image.name+'.png')
            dest.write_bytes(image.packed_file.data)
            image.filepath_raw=str(dest.resolve())
    id='SK_CentralTraveller'
    studio.export('Characters',id,'Civilian / Central',
        'Original skinned civilian. 72 frames at 24 fps. Root-motion gait on +Y.',
        fbx=False,rig=True,animated=True,
        extras={'bones':len(BONES),'clip_frames':72,'fps':24,'advance_m':rig['advance_m']})
    folder=studio.OUT/'FBX/Characters';folder.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str((folder/(id+'.fbx')).resolve()),
        use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,add_leaf_bones=False,
        armature_nodetype='NULL',primary_bone_axis='X',secondary_bone_axis='Z',
        object_types={'MESH','ARMATURE'},path_mode='COPY',embed_textures=True,bake_anim=True,bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,bake_anim_simplify_factor=0.,bake_anim_step=1.)
    studio.LOG[-1]['fbx']=True
    out=studio.OUT/'Blender/Characters';out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str((out/(id+'.blend')).resolve()))

def verify_rig(rig,start=1,frames=72,sample_every=1,tolerance=.0001):
    """Compare evaluated Blender transforms with analytic skin targets in metres.
    This is a depsgraph inspection only. No images are rendered. Raises on mismatch.
    """
    import bpy
    sc=bpy.context.scene
    original=sc.frame_current
    hi=0.;slip=0.;offending=None
    shoe=next(o for o in rig.children if o.get('asset_role')=='Sneakers')
    worst_floor=0.;low=1.
    try:
        deps=bpy.context.evaluated_depsgraph_get()
        samples=sorted(set(range(0,frames,sample_every))|{0,frames-1})
        for e in samples:
            sc.frame_set(start+e)
            arm=rig.evaluated_get(deps)
            ref=pose_at(e)
            for name,(parent,head,tail) in BONES.items():
                b=arm.pose.bones[name]
                M=arr(b.matrix @ b.bone.matrix_local.inverted())
                for h in (head,tail):
                    gap=norm(apply(M,h)-apply(ref[name],h))
                    if gap>hi:hi=gap;offending=(start+e,name)
                    if name=='Root':slip=max(slip,gap)
            mesh=shoe.evaluated_get(deps).data
            pos=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get('co',pos)
            z=float(pos[2::3].min());low=min(low,z);worst_floor=max(worst_floor,abs(z))
    finally:sc.frame_set(original)
    report=dict(blender=bpy.app.version_string,samples=len(samples),
                max_joint_error_m=float(hi),max_root_error_m=float(slip),
                worst_joint=offending,lowest_shoe_m=low,max_abs_contact_gap_m=worst_floor)
    if max(hi,slip,worst_floor)>tolerance:
        raise RuntimeError('Pose QA exceeded tolerance: '+str(report))
    return report
