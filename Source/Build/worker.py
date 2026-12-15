"""HK07 | Harbour mechanic. Original metric, articulated character asset.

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
# Linear-light conversion at build time. sRGB, roughness, metallic, clearcoat.
'Indigo':('27394a',.68,0,0),'Drill':('33485b',.65,0,0),'Raw':('1d2c3d',.73,0,0),
'Knee':('203447',.76,0,0),'Seam':('425976',.74,0,0),'Thread':('617084',.77,0,0),
'Inlay':('18212a',.71,0,0),'Band':('a9b5ac',.39,.14,.10),'Binding':('7d8c8d',.57,.19,0),
'Warning':('e57e2a',.41,.05,.12),'Amber':('e8b455',.45,.12,0),
'EPS':('dad8ca',.32,.025,.16),'Shell':('f2f3eb',.24,.035,.42),'Reflector':('cad7dc',.20,.6,.03),
'Lens':('364c50',.109,.65,.39),'Visor':('3c626e',.115,.72,.31),'Stripe':('145452',.43,.07,.09),
'Rubber':('202428',.69,0,0),'Vinyl':('171e22',.43,.02,.08),'Sole':('1a2023',.84,.01,.01),
'Leather':('45372e',.52,0,.09),'Dust':('75685b',.82,.01,0),'Stitch':('c1af88',.69,.02,.02),
'Glove':('323b3f',.71,0,0),'Canvas':('535b5e',.76,0,0),'Palm':('272d30',.58,0,0),
'Steel':('94a2a3',.35,.69,.03),'Nickel':('b4bdbc',.23,.79,.04),'Brass':('9e7945',.36,.59,.0),
'Hair':('211e1a',.69,.0,.02),'Temples':('38322b',.68,.0,0),
'Skin':('b57757',.55,.0,.02),'Ear':('a75d47',.61,.0,0),'Shadow':('673e31',.68,0,0),
'Nose':('b87c5e',.58,0,0),'Lips':('915a4b',.59,0,0),'Filter':('2f3736',.73,0,0),
}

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
    B=Parts('01_Jacket')
    w=trunk_weight
    wr=folds([
      (1.052,4.8,.032,.020,.012,2),(1.088,3.95,-.045,.016,.015,3),
      (1.113,.2,-.046,.016,.013,3),(1.162,4.8,.057,.017,.010,3),
      (1.128,1.38,.031,.013,.009,6),(1.216,2.0,-.034,.018,.009,5),
      (1.252,3.55,.061,.017,.009,5),(1.302,2.7,-.056,.016,.011,6),
      (1.322,.35,.050,.022,.009,8),(1.357,4.95,.035,.021,.006,5),
      (1.433,4.9,-.035,.013,.006,4),(1.46,1.77,.015,.012,.004,6)])
    shoulder=Cloth([
      (.998,0.,.0,.170,.128),(1.024,0.,.0,.171,.132),(1.065,.0,-.006,.186,.144),
      (1.099,.0,-.003,.190,.151),(1.17,.0,-.004,.170,.135),
      (1.255,.0,-.003,.178,.132),(1.322,.0,.001,.198,.142),(1.38,.0,.006,.209,.141),
      (1.437,.0,.008,.224,.129),(1.461,.0,.009,.209,.116),(1.486,.0,.014,.145,.098),
      (1.507,.0,.014,.092,.086),(1.514,.0,.013,.070,.069)],wr,.94)
    B.form(shoulder,span(.998,1.514,.0052),'Indigo',w,64)
    B.form(shoulder,span(1.428,1.51,.007),'Drill',w,64,.001)
    for z,width,m in ((1.39,.031,'Band'),(1.373,.003,'Binding'),(1.407,.003,'Binding'),(1.42,.004,'Warning')):
        B.form(shoulder,span(z-width*.5,z+width*.5,.005),m,w,64,.0017,False)
    # Padded shoulder yoke and gathered sleeve joins.
    for side in (-1,1):
        a=pi if side<0 else 0.
        for d in (-.83,.79):
            B.path([shoulder(a+d*t,z,.0024) for t,z in zip(np.linspace(1.,.16,22),np.linspace(1.387,1.482,22))],.0014,'Seam',w,6)
        for j in range(13):
            t=(j+.5)/13
            B.path([shoulder(a-.83*(1-.84*(t+k)),1.386+.097*(t+k),.0027) for k in (0.,.031)],.00055,'Thread',w,5)
    # Zip, placket, elastic hem.
    B.band(shoulder,span(1.478,1.658,.035),span(1.023,1.493,.005),'Raw',w,.004,.00087)
    B.path([shoulder(1.577,z,.006) for z in span(1.034,1.493,.004)],.0016,'Inlay',w,7)
    for z in span(1.04,1.478,.009):
        B.box(shoulder(1.574,z,.0068),(.005,.002,.003),'Binding',w)
    B.box(shoulder(1.566,1.473,.011),(.009,.004,.028),'Steel',w,fx(-.1),.0011)
    for side,angle in SIDES:
        q=pi/2+side*.560
        applique(B,shoulder,q,1.305,.610,.110,'Drill',w)
        applique(B,shoulder,q,1.342,.635,.036,'Indigo',w,.009,True)
        B.ell(shoulder(q,1.339,.012),(.005,.005,.005),'Vinyl',w,12,5)
        B.path([shoulder(3*pi/2+side*.683,z,.0025) for z in span(1.014,1.44,.006)],.0014,'Seam',w,6)
        B.path([shoulder(pi/2+side*1.10,z,.0025) for z in span(1.014,1.412,.006)],.0012,'Raw',w,6)
    # Tailored back yoke, embroidered harbour service mark. No brand artwork.
    for s,_ in SIDES:
        for j,m in enumerate(('Band','Warning')):
            a0=1.295-.017*j
            B.grid([[shoulder(1.5*pi+s*(.016+.215*t),a0+.024*t+h,.002) for t in np.linspace(0,1,16)] for h in (0.,.009)],m,w,False,False,s<0)
    for z in (1.397,1.438):
        B.path([shoulder(q,z,.0023) for q in span(pi,2*pi,.027)],.00085,'Seam',w,5)
    collar=Cloth([(1.466,0,.02,.128,.105),(1.505,0,.02,.101,.090),(1.536,0,.023,.095,.086)],None,.93,
        lambda q,z,p:p-v(0,0,.045*max(0,sin(q))**5))
    B.form(collar,span(1.466,1.536,.008),'Raw',w,56)
    B.path([collar(q,1.536,.001) for q in arc(64)],.003,'Seam',w,8,True)
    return B

def equipment():
    B=Parts('02_Utility')
    w='Pelvis'
    F=Cloth([(.970,0,-.011,.179,.130),(1.010,0,-.006,.178,.136),(1.032,0,-.006,.177,.138)],None,.90)
    B.form(F,[.976,.979,1.015,1.019],'Vinyl',w,60)
    for z in (.979,1.015):
        B.path([F(q,z,.001) for q in arc(60)],.001,'Glove',w,5,True)
    B.box((0,.132,.998),(.075,.012,.042),'Steel',w,b=.003)
    B.box((0,.139,.998),(.063,.004,.032),'Vinyl',w,b=.0011)
    for q in (.3,1.08,2.08,2.80,3.94,4.62,5.46,6.08):
        B.band(F,span(q-.054,q+.054,.035),[.97,.98,1.016,1.032],'Raw',w,.004,.0012)
    # Left rear portable radio, elastomer sheath, grille, casing screws, antenna, buttons.
    R=fz(-.48)@fx(.127);offset=v(-.106,-.141,.997)
    def pos(x,y,z):return offset+R@v(x,y,z)
    def box(x,y,z,d,m,b=.001):B.box(pos(x,y,z),d,m,w,R,b)
    box(0,.019,0,(.071,.017,.080),'Rubber',.006)
    box(0,0,.002,(.064,.034,.123),'Inlay',.005)
    box(0,-.017,.016,(.051,.006,.063),'Vinyl',.002)
    for i in range(8):box(0,-.021,.036-.0048*i,(.040,.0027,.00175),'Glove',.0006)
    box(.031,-.002,.030,(.005,.021,.015),'Warning',.001)
    for x in (-.024,.024):
        for z in (-.049,.054):B.disk(pos(x,-.0175,z),R@v(0,-1,0),.0024,.0018,'Steel',w,10)
    B.path([pos(-.019,0,z) for z in (.061,.070,.090,.176,.179)],[.007,.007,.004,.0036,.002],'Rubber',w,12)
    B.disk(pos(.018,0,.068),R@v(0,0,1),.009,.016,'Vinyl',w,14)
    box(0,-.021,-.030,(.069,.008,.031),'Indigo',.003)
    box(0,-.026,-.030,(.051,.002,.004),'Binding',.0005)
    B.disk(pos(.003,0,.065),R@v(0,0,1),.006,.007,'Steel',w)
    B.disk(pos(.018,.0,.076),R@v(0,0,1),.005,.001,'Binding',w)
    for i in range(9):
        theta=tau*i/9
        B.path([pos(.018+.009*cos(theta),.009*sin(theta),k) for k in (.063,.073)],.00072,'Rubber',w,5)
    # Opposite leather tool pouch. Flat, closed and clamped to the belt.
    R=fz(.636)@fx(-.108);offset=v(.120,-.114,.948)
    box(0,.017,.011,(.089,.029,.090),'Inlay',.006)
    box(0,-.005,0,(.102,.046,.119),'Leather',.012)
    box(0,-.030,.031,(.103,.015,.056),'Leather',.006)
    for x in (-.042,.042):
        B.path([pos(x,-.029,z) for z in (-.046,.042)],.00074,'Stitch',w,6)
    box(.0,-.038,.018,(.020,.004,.049),'Vinyl',.0014)
    B.disk(pos(0,-.041,.002),R@v(0,-1,0),.005,.002,'Brass',w)
    return B

def arms():
    M=Parts('03_Sleeves')
    G=Parts('04_Gloves')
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
          (1.369,s*.226,-.002,.084,.089),(1.424,s*.211,.003,.085,.091),
          (1.458,s*.204,.005,.071,.078),(1.482,s*.191,.005,.047,.054),
          (1.49,s*.187,.006,.021,.027)],wr,.95)
        M.form(F,span(.864,1.49,.0051),'Indigo',w,42)
        M.form(F,span(.867,.915,.006),'Drill',w,42,.002,False)
        M.path([F(q,z,.002) for z in span(.917,1.443,.0057)],.0014,'Seam',w,6)
        applique(M,F,1.5*pi,1.135,1.61,.150,'Knee',w)
        for k,d,m in ((.970,.025,'Band'),(.992,.004,'Warning'),(1.33,.031,'Band'),(1.352,.003,'Warning')):
            M.form(F,span(k-d/2,k+d/2,.0047),m,w,42,.0022,False)
        if s<0:
            applique(M,F,q,1.399,1.12,.065,'Stripe',w)
            # The stitched 07 denotes the pier team. No trade mark or logo.
            M.path([F(q+.114+.107*cos(a),1.400+.017*sin(a),.008) for a in arc(22)],.0020,'Band',w,7,True)
            M.path([F(q+x,1.400+z,.008) for x,z in ((-.040,.017),(-.22,.017),(-.22,.013),(-.108,-.017))],.0021,'Band',w,7)
        # Double folded shoulder seam and cuff reinforcement.
        for z in (1.244,1.249):
            M.path([F(t,z+.02*sin(t+.2),.0022) for t in arc(45)],.00088,'Seam',w,6,True)
        M.band(F,span(q-.47,q+.45,.063),span(.873,.904,.005),'Raw',w,.004,.0012)
        M.disk(F(q,.892,.003),v(s,0,0),.005,.004,'Vinyl',w,14)
        glove=Cloth([(.747,s*.295,.069,.016,.033),(.774,s*.298,.070,.022,.050),
          (.809,s*.298,.064,.023,.048),(.840,s*.291,.052,.025,.036),
          (.86,s*.290,.046,.026,.037),(.882,s*.288,.041,.027,.038)],None,.8)
        G.form(glove,span(.747,.882,.006),'Glove',h,32)
        G.band(glove,span(q-.82,q+.82,.13),span(.777,.833,.0055),'Canvas',h,.002,.001)
        for j in range(4):
            y=.106-j*.023
            t=[.695,.691,.700,.713][j]
            G.path([v(s*x,y+off,z) for x,off,z in (
                (.296,0,.785),(.296,.002,.755),(.289,.004,(t+.755)*.50),
                (.276,.008,t+.004),(.265,.009,t),(.260,.009,t+.002))],
                [.012,.013,.0118,.011,.010,.007],'Palm',h,12)
            G.ell((s*.313,y,.765),(.008,.011,.018),'Canvas',h,12,6)
        G.path([(s*.285,.089,.824),(s*.271,.114,.795),(s*.259,.123,.769),(s*.258,.116,.751),(s*.261,.11,.748)],[.015,.016,.013,.011,.006],'Glove',h,12)
        G.form(glove,[.838,.846,.856,.861],'Vinyl',h,28,.003,False)
        G.band(glove,span(q-.45,q+.45,.15),[.844,.854],'Warning',h,.0045)
    # Tailor the sleeve silhouette. A tapered arm cap sits inside the jacket yoke.
    for layer in (M,G):
        for index,p in enumerate(layer.v):
            sign=1 if p[0]>0 else -1
            cut=.009+.009*segment(p[2],.88,1.14)+.007*segment(p[2],1.30,1.48)
            layer.v[index]=arr(p)-v(sign*cut,0.,0.)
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
        F=Cloth([(.161,s*.084,-.009,.065,.076),(.190,s*.084,-.007,.070,.078),
          (.222,s*.083,-.006,.079,.086),(.269,s*.085,-.011,.070,.079),
          (.36,s*.086,-.008,.076,.090),(.423,s*.087,.0,.073,.085),
          (.492,s*.089,.018,.072,.085),(.539,s*.089,.023,.073,.085),(.595,s*.089,.018,.078,.089),
          (.70,s*.09,.012,.087,.099),(.765,s*.090,.010,.087,.109),
          (.832,s*.090,.007,.092,.114),(.907,s*.083,-.005,.101,.127),
          (.95,s*.080,-.007,.096,.122),(1.002,s*.085,-.007,.083,.095)],wr,.92)
        B.form(F,span(.161,1.002,.0051),'Raw',w,44)
        B.path([F(q,z,.0015) for z in span(.167,.995,.005)],.0015,'Seam',w,6)
        B.path([F(q+s*.046,z,.0014) for z in span(.167,.995,.005)],.0006,'Thread',w,6)
        applique(B,F,1.57,.524,1.74,.147,'Knee',w,.0018)
        for h in (.488,.557):
            B.path([F(a,h,.006) for a in span(.865,2.275,.079)],.00104,'Seam',w,6)
        applique(B,F,q,.744,1.38,.166,'Indigo',w,.010)
        applique(B,F,q,.800,1.45,.047,'Raw',w,.014,True)
        B.path([F(q,z,.015) for z in span(.675,.78,.006)],.002,'Seam',w,6)
        for t in (-.43,.43):
            B.ell(F(q+t,.789,.017),(.0045,.0045,.0045),'Vinyl',w,10,6)
        B.form(F,[.164,.175,.182],'Knee',w,44,.002,False)
        for z,d,m in ((.297,.021,'Binding'),(.313,.005,'Warning')):
            B.form(F,span(z-d/2,z+d/2,.004),m,w,44,.002,False)
    def pelvis_skin(x,y,z):
        f=segment(abs(x),.012,.075)*(1-segment(z,.818,.991))
        return blend('Pelvis','Thigh.L' if x<0 else 'Thigh.R',f)
    P=Cloth([(.826,0,-.013,.127,.093),(.855,0,-.014,.161,.117),
       (.912,0,-.015,.183,.131),(.973,0,-.008,.175,.131),(1.018,0,-.005,.166,.125)],
       folds([(.872,4.91,-.040,.018,.006,4),(.917,1.8,.024,.014,.003,5)]),.882)
    B.form(P,span(.826,1.018,.006),'Raw',pelvis_skin,56)
    for s,_ in SIDES:
        a=1.5*pi+s*.575
        applique(B,P,a,.908,.610,.090,'Knee',pelvis_skin,.005)
        B.path([P(t,.944,.007) for t in span(a-.29,a+.29,.039)],.001,'Seam',pelvis_skin,6)
    return B

def boots():
    M=Parts('06_WorkBoots')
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
        M.grid([[outline(q,z,d) for q in arc(52)] for z,d in ((.007,-.002),(.011,.0),(.031,.0),(.038,-.001),(.043,-.004))],'Sole',w)
        M.grid([[outline(q,z,d) for q in arc(52)] for z,d in ((.031,.0005),(.036,.0006),(.039,.0004))],'Dust',w,caps=False)
        for y in (-.066,-.041,-.016,.042,.065,.088,.108,.144,.164,.183):
            for side in (-1,1):
                radius=.028 if y<.014 else .032
                M.box((x+side*radius-s*.004,y,.005),(.047 if y<.17 else .038,.013,.010),'Sole',w,fz(side*.14),.0018)
        for y in (-.07368,-.033,.050,.099,.146,.176):
            M.box((x,y,.005),(.022,.018,.01),'Rubber',w,b=.002)
        # Full-grain leather upper with a moulded cap and rolled ankle collar.
        upper=Cloth([(.036,x,.062,.057,.141),(.048,x,.061,.060,.140),
          (.064,x,.056,.060,.137),(.078,x,.043,.059,.122),
          (.086,x,.022,.057,.097),(.11,x,.004,.056,.067),
          (.153,x,-.003,.056,.061),(.188,x,-.004,.055,.059)],None,.77)
        M.form(upper,span(.036,.188,.005),'Leather',w,50)
        M.band(upper,span(.70,2.44,.053),span(.037,.079,.005),'Rubber',w,.0024,.001)
        M.path([upper(q,.042,.002) for q in arc(60)],.0013,'Stitch',w,6,True)
        for i in range(38):
            q=i*tau/38.
            M.path([upper(a,.046,.0024) for a in (q,q+.071)],.00072,'Dust',w,5)
        M.band(upper,span(1.5*pi-.57,1.5*pi+.57,.077),span(.048,.108,.008),'Rubber',w,.0022,.00067)
        M.band(upper,span(1.5*pi-.11,1.5*pi+.11,.046),span(.06,.170,.008),'Leather',w,.0040,.00054)
        M.form(upper,span(.151,.179,.005),'Vinyl',w,40,.004,False)
        for side in (-1,1):
            M.path([upper(pi/2+side*.56,z,.002) for z in span(.074,.166,.004)],.002,'Leather',w,6)
            for z in (.090,.106,.123,.140,.154):
                q=pi/2+side*.44
                M.ell(upper(q,z,.005),(.0048,.0038,.0048),'Brass',w,10,6)
                if z<.15:
                    M.path([upper(pi/2+side*.44*(1.-2*t),z+.016*t,.008) for t in np.linspace(0.,1.,8)],.00165,'Vinyl',w,6)
        for side in (-1,1):
            M.path([upper(pi*1.5+side*.512,z,.002) for z in span(.046,.159,.008)],.001,'Stitch',w,6)
    return M


def cranium():
    N=Parts('07_NeckAndHead')
    H=Parts('08_HardHat')
    G=Parts('09_FaceShield')
    w='Head'
    def nape(x,y,z):
        if z<1.541:return blend('Chest','Neck',segment(z,1.467,1.533))
        return blend('Neck','Head',segment(z,1.541,1.591))
    neck=Cloth([(1.456,0,.018,.079,.084),(1.496,0,.019,.069,.074),
       (1.535,0,.020,.057,.064),(1.590,0,.018,.055,.066),(1.621,0,.012,.067,.069)])
    N.form(neck,span(1.456,1.621,.009),'Skin',nape,40)
    skull=Cloth([(1.540,0,.095,.023,.018),(1.548,0,.083,.040,.037),
       (1.558,0,.062,.052,.058),(1.580,0,.048,.067,.076),
       (1.605,0,.037,.073,.089),(1.631,0,.033,.076,.095),
       (1.661,0,.031,.078,.095),(1.682,0,.027,.079,.100),
       (1.703,0,.026,.078,.100),(1.728,0,.023,.068,.089),
       (1.744,0,.022,.050,.060),(1.757,0,.022,.022,.030)],None,.93)
    N.form(skull,span(1.54,1.757,.005),'Skin',w,48)
    # Fitted hairline, close sideburns, tapered nape and ears.
    def crown(q,t,d=.004):
        z0=1.591+.008*sin(q*2.0-.65)+.016*cos(q)**2+.050*max(0.,sin(q))
        z0-=.010*max(0.,-sin(q))**4
        z=z0+t*(1.753-z0)
        return skull(q,z,d+.001*sin(q*14+z*20)+.004*segment(t,.0,.32))
    Q=arc(72)
    N.grid([[crown(q,t) for q in Q] for t in np.linspace(0,1,22)],'Hair',w,caps=False)
    for i in range(56):
        a=pi*(1.+i/56)
        N.path([crown(a+.035*sin(t*3+a),t,.0047) for t in np.linspace(0,.58,9)],.00043,'Temples',w,4)
    for s,end in SIDES:
        N.ell((.075*s,.023,1.611),(.014,.018,.033),'Skin',w,20,16,fx(.15))
        N.ell((.087*s,.021,1.614),(.0035,.011,.021),'Ear',w,16,9,fx(.15))
        N.path([(s*.088,.022+.012*cos(q),1.614+.024*sin(q)) for q in np.linspace(-1.8,2.6,19)],.0027,'Skin',w,7)
        N.path([(s*.086,.024,1.603),(s*.090,.018,1.613),(s*.090,.021,1.624),(s*.085,.026,1.629)],.002,'Skin',w,6)
        N.ell((s*.067,.076,1.639),(.009,.011,.028),'Hair',w,12,9)
    # Compact tinted safety glasses and a pleated dark work mask.
    N.ell((0,.125,1.619),(.013,.020,.029),'Nose',w,18,12,fx(.34))
    for s,end in SIDES:
        c=v(s*.038,.119,1.642)
        R=fz(-s*.32)
        N.ell(c,(.038,.012,.024),'Vinyl',w,26,15,R)
        N.ell(c+v(0,.003,0),(.035,.012,.021),'Lens',w,28,14,R)
        N.path([(s*.068,.105,1.650),(s*.080,.081,1.65),(s*.084,.021,1.635),(s*.083,.008,1.619)],.0035,'Vinyl',w,8)
    N.box((0,.13,1.646),(.021,.008,.006),'Vinyl',w,b=.0013)
    mask=Cloth([(1.535,0,.078,.038,.040),(1.548,0,.071,.055,.065),
      (1.581,0,.054,.074,.092),(1.606,0,.049,.078,.105),(1.626,0,.048,.078,.101)],None,1.07)
    def maskface(t,z):
        pleat=(.0009*cos(355*z)-.0005*sin(180*z))*(sin(t)**2)*segment(z,1.54,1.552)*(1-segment(z,1.603,1.621))
        return mask(t,z-.008*(cos(t)**2)*segment(z,1.605,1.626),.001+pleat)
    N.grid([[maskface(a,z) for a in np.linspace(.226,pi-.226,40)] for z in span(1.535,1.626,.004)],'Filter',w,False,False)
    N.path([maskface(1.57,z) for z in span(1.535,1.626,.004)],.0014,'Inlay',w,6)
    for h in (1.562,1.580,1.598):
        ridge=[]
        for j in range(3):
            pts=[]
            for t in np.linspace(.310,pi-.310,42):
                p=maskface(t,h+.0032*j+.0028*cos(t*2))
                pts.append(p+v(cos(t),sin(t),0.)*([.0004,.003,.0007][j]))
            ridge.append(pts)
        N.grid(ridge,'Filter',w,False,False)
    for s in (-1,1):
        for i in range(13):
            a=1.57+s*.087*i
            N.path([maskface(q,1.620)+v(cos(q),sin(q),0.)*.0007 for q in (a,a+s*.039)],.00048,'Canvas',w,5)
    for h in (1.544,1.624):
        N.path([maskface(a,h) for a in np.linspace(.226,pi-.226,34)],.0013,'Inlay',w,6)
    for s,end in SIDES:
        q=.226 if s>0 else pi-.226
        N.path([maskface(q,1.552),(s*.077,.028,1.579),(s*.082,.007,1.608),(s*.082,.013,1.637),maskface(q,1.612)],.00165,'Inlay',w,6)
        N.path([(s*.084,-.001,1.665),(s*.080,.002,1.596),(s*.065,.032,1.554),(s*.042,.064,1.535),(0,.080,1.529)],.005,'Vinyl',w,9)
    # Injection-moulded hard hat. The crown, brim and stiffening ribs are separate.
    def tilt(q,z,p):return p+v(0,.012*max(0,sin(q))**2*(1-segment(z,1.662,1.707)),.009*sin(q)*(1-segment(z,1.662,1.73)))
    hat=Cloth([(1.663,0,.020,.098,.117),(1.668,0,.020,.100,.119),
       (1.688,0,.020,.099,.120),(1.725,0,.019,.094,.116),(1.749,0,.020,.087,.109),
       (1.772,0,.022,.075,.094),(1.789,0,.022,.052,.074),(1.797,0,.022,.030,.044),
       (1.799,0,.022,.009,.016)],None,.92,tilt)
    H.form(hat,span(1.663,1.799,.0034),'Shell',w,64)
    def brim(t,k):
        return hat(t,1.664)+v((.001+k*.015)*cos(t),sin(t)*(.001+k*(.016+.030*max(0.,sin(t))**5)),-.002-k*.006)
    rim=[[brim(q,k) for q in Q] for k in (0.,.5,1.)]
    H.grid(rim,'Shell',w,caps=False,flip=True)
    H.grid([[p-v(0,0,.004) for p in row] for row in rim],'EPS',w,caps=False)
    H.path([p-v(0,0,.002) for p in rim[-1]],.00255,'Shell',w,8,True)
    H.path([hat(t,1.665,.0002) for t in Q],.0023,'Vinyl',w,6,True)
    H.form(hat,[1.681,1.686,1.692],'Stripe',w,64,.00074,False)
    for i in range(-2,3):
        ang=pi*1.5+.315*i
        H.band(hat,span(ang-.109,ang+.109,.021),[1.704,1.717],'Reflector',w,.0007)
    for s,end in SIDES:
        q=pi if s<0 else 0
        for j in range(4):
            a=q+s*(j*.125-.22)
            H.band(hat,span(a-.035,a+.035,.018),[1.719,1.731],'Vinyl',w,.0009)
        H.path([hat(q-s*.40,z,.0004) for z in span(1.713,1.772,.005)],.0025,'Shell',w)
    # Crown ribs start on the rear of the shell and crest toward the front.
    for dx in (-.029,0.,.029):
        points=[]
        for z in span(1.703,1.797,.003):
            _,_,rx,_=hat.section(z)
            q=1.5*pi+np.arcsin(min(1.,max(-1.,dx/(rx+.002))))
            points.append(hat(q,z,.00025))
        for z in span(1.796,1.703,.003):
            _,_,rx,_=hat.section(z)
            q=.5*pi-np.arcsin(min(1.,max(-1.,dx/(rx+.002))))
            points.append(hat(q,z,.00025))
        H.path(points,.0048 if dx else .006,'Shell',w,10)
    # Rolled front drip lip, reflective tape and recessed safety-hat mountings.
    for q in (.42,pi-.42):
        H.band(hat,span(q-.17,q+.17,.029),span(1.696,1.713,.003),'Warning',w,.0014)
        H.path([hat(t,1.716,.0014) for t in span(q-.17,q+.17,.032)],.0009,'Vinyl',w,5)
    for i in range(12):
        a=pi*1.21+i*.167
        H.band(hat,span(a-.034,a+.034,.016),[1.673,1.677],'EPS',w,.0012)
    H.path([brim(q,.93)+v(0.,0.,.0007) for q in arc(72)],.0014,'EPS',w,7,True)
    # Adjustment wheel at nape.
    H.box((0,-.073,1.640),(.085,.014,.029),'Vinyl',w,b=.004)
    H.disk((0,-.086,1.643),(0,-1,0),.018,.015,'Inlay',w,28)
    H.disk((0,-.094,1.643),(0,-1,0),.011,.003,'Binding',w,22)
    for i in range(18):
        a=tau*i/18
        H.box((.018*cos(a),-.086,1.643+.018*sin(a)),(.003,.012,.002),'Rubber',w,fy(-a))
    for s,end in SIDES:
        H.path([(s*.083,-.014,1.661),(s*.080,-.051,1.645),(s*.043,-.072,1.639)],.006,'Inlay',w,8)
    # Raised curved polycarbonate visor. True specular response in the active world.
    def visor(t,r,d=.0):
        phi=1.23*t
        return v((.126+d)*sin(phi),.037+(.134+d)*cos(phi)-.047*r+.021*(1-r*r),
                 1.692+(.125-.030*t*t)*r+.005*cos(phi))
    R=[[visor(t,r) for t in np.linspace(-1,1,56)] for r in np.linspace(0,1,20)]
    G.grid(R,'Visor',w,False,False,True)
    G.grid([[visor(t,r,-.0018) for t in np.linspace(-1,1,56)] for r in np.linspace(0,1,20)],'Lens',w,False,False)
    for edge in (R[0],R[-1],[r[0] for r in R],[r[-1] for r in R]):
        G.path(edge,.0034,'Vinyl',w,7)
    for r in (.037,.963):
        for t in (-.944,-.58,.58,.944):
            q=1.23*t
            normal=v(sin(q),cos(q)*.94,.34*cos(q))
            G.disk(visor(t,r,.0009),normal,.00285,.0022,'Steel',w,12)
            G.disk(visor(t,r,.0023),normal,.0012,.0018,'Vinyl',w,8)
    for side in (-1,1):
        for i in range(4):
            G.path([visor(side*(.861+.021*i),r,.00053) for r in (.124,.138)],.00068,'Reflector',w,6)
    for s,end in SIDES:
        G.path([(s*.121,.020,1.680),visor(s,0.),visor(s,.29)],.008,'Vinyl',w,9)
        G.disk((s*.110,.019,1.681),(1,0,0),.020,.033,'Vinyl',w,26)
        G.disk((s*.129,.019,1.681),(1,0,0),.015,.008,'Steel',w,26)
        G.disk((s*.134,.019,1.681),(1,0,0),.009,.004,'Rubber',w,12)
        G.disk((s*.137,.019,1.681),(1,0,0),.004,.003,'Brass',w,6)
    return N,H,G

def geometry():
    return [torso(),equipment(),*arms(),trousers(),boots(),*cranium()]



# Procedural, tileable physical material studies for the metre UVs.
# Creation is deferred until Blender requests the first textured material.
# Packed images travel in both the native file and the binary glTF export.
_TEXTURE_CLASSES={'Indigo':'twill','Raw':'twill','Drill':'twill','Knee':'twill',
                  'Glove':'rubber','Canvas':'twill','Filter':'twill',
                  'Leather':'hide','Sole':'rubber','Shell':'polymer',
                  'Visor':'shield','Lens':'shield','Band':'bead'}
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
    n='M_HK07_'+k+('_Lite' if not detail else '')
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
    if k in ('Skin','Ear','Nose'):
        val('Subsurface Weight',.15);val('Subsurface Scale',.006)
    if detail and k in _TEXTURE_CLASSES:
        _material_maps(m,k,color,rough,metal)
    elif detail and (fabric or k in ('EPS','Hair')):
        tex=nodes.new('ShaderNodeTexCoord');tex.location=(-920,50)
        noise=nodes.new('ShaderNodeTexNoise');noise.location=(-690,50)
        links.new(tex.outputs['UV'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=925. if fabric else 400.
        noise.inputs['Detail'].default_value=2.
        bump=nodes.new('ShaderNodeBump');bump.location=(-410,50)
        bump.inputs['Strength'].default_value=.22 if fabric else .095
        bump.inputs['Distance'].default_value=.00027 if k!='Shell' else .000065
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
                 prefix='HK07',detail=True,collection=None):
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
        collection=bpy.data.collections.new(prefix+'_HarbourMechanic')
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

def test_cameras(rig,start=1,frames=72,prefix='HK07',follow=True):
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
    id='SK_CentralPierMechanic'
    studio.export('Characters',id,'Pier mechanic / Central',
        'Original skinned worker. 72 frames at 24 fps. Root-motion gait on +Y.',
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
    shoe=next(o for o in rig.children if o.get('asset_role')=='WorkBoots')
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
