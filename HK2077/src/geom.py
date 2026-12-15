"""HK2077 / metric authoring library. Right handed, +X east, +Y north, +Z up."""
import math as m, json, struct
from array import array
from collections import OrderedDict, defaultdict
import numpy as np

def _sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def _cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def _unit(a):
    d=m.hypot(*a)
    return (a[0]/d,a[1]/d,a[2]/d) if d>1e-10 else (0.,0.,1.)
def _basis(a,b):
    k=_unit(_sub(b,a))
    i=_unit((-k[1],k[0],0)) if abs(k[2])<.999999 else _unit((k[2],0,-k[0]))
    return i,_cross(k,i)
def _offset(c,u,v,a,b):return tuple(c[j]+u[j]*a+v[j]*b for j in range(3))
def _area(p):return sum(q[0]*r[1]-q[1]*r[0] for q,r in zip(p,p[1:]+p[:1]))*.5
def _loft_index(n,k,cap):
    t=[]
    for z in range(k-1):
        for i in range(n):
            a=z*n+i;b=z*n+(i+1)%n
            t.extend((a,b,b+n,a,b+n,a+n))
    if cap:
        off=(k-1)*n
        for i in range(1,n-1):t.extend((0,i+1,i,off,off+i,off+i+1))
    return t
_lofts={}
class Batch:
    def __init__(self):
        self.v=array('f')
        self.i=array('I')
    def push(self,v,i):
        off=len(self.v)//3
        self.v.extend(c for p in v for c in p)
        self.i.extend(off+j for j in i)
    def arr(self):
        return np.frombuffer(self.v,dtype='<f4').reshape(-1,3),np.frombuffer(self.i,dtype='<u4').reshape(-1,3)
class Scene:
    def __init__(self):
        self.groups=OrderedDict();self.mats=OrderedDict();self.cameras=[]
        # name -> [(unique label, base xyz, yaw around Z, uniform scale)]
        self.instances=defaultdict(list)
        self.group('Context.Origin')
        for k,hexcol,me,r in [
            ('steel','48565f',.72,.39),('dark','22343c',.62,.38),('concrete','a8a399',.05,.79),
            ('glass','406475',.43,.21),('silver','a6b2b4',.79,.31),('red','ae2829',.4,.38),
            ('brass','b68853',.73,.38),('white','e2e2da',.17,.51),('black','161d22',.28,.53),
            ('green','174a3f',.31,.47),('wood','9f6238',0,.61),('rubber','212327',0,.87)]:
            self.mat(k,hexcol,me,r)
        self.mat('clear','#95bdce',.13,.16,alpha=.31)
        self.mat('amber','#ffac52',emit=1.35);self.mat('cyan','#58e7f3',emit=1.4);self.mat('light','#ffebbe',emit=1.12)
    def mat(self,name,color,metal=0.,rough=.55,alpha=1.,emit=0.):
        if isinstance(color,str):
            c=color.lstrip('#')
            if len(c)==3:c=''.join(i*2 for i in c)
            rgb=[int(c[i:i+2],16)/255 for i in (0,2,4)]
        else:rgb=list(color[:3])
        self.mats[name]=(rgb,metal,rough,alpha,emit)
        return name
    def group(self,name):
        self.current=str(name)
        self._grp=self.groups.setdefault(self.current,{})
        return self
    def mesh(self,vertices,indices,mat):
        if mat not in self._grp:self._grp[mat]=Batch()
        self._grp[mat].push(vertices,indices)
    def face(self,pts,mat):
        if len(pts)>=3:self.mesh(pts,[j for i in range(1,len(pts)-1) for j in (0,i,i+1)],mat)
    def loft(self,rings,mat,cap=True):
        if not rings or len(rings)<2:return
        n=len(rings[0])
        if any(len(q)!=n for q in rings):raise ValueError('mismatched loft at '+self.current)
        if n<3:return
        v0=rings[0];v1=rings[-1]
        # Newell normal, signed against the mean sweep.
        d=tuple(sum(p[k]-q[k] for p,q in zip(v1,v0)) for k in range(3))
        norm=[0.,0.,0.]
        for j,a in enumerate(v0):
            b=v0[(j+1)%n]
            for k,c in enumerate(_cross(a,b)):norm[k]+=c
        reverse=sum(a*b for a,b in zip(d,norm))<0
        key=(n,len(rings),bool(cap))
        if key not in _lofts:_lofts[key]=_loft_index(*key)
        self.mesh([p for w in rings for p in (reversed(w) if reverse else w)],_lofts[key],mat)
    def slab(self,poly,z0,z1,mat):
        p=list(poly)
        if len(p)<3:return
        if tuple(p[0])==tuple(p[-1]):p.pop()
        if _area(p)<0:p.reverse()
        if z0>z1:z0,z1=z1,z0
        n=len(p)
        if n<3:return
        key=(n,2,True)
        if key not in _lofts:_lofts[key]=_loft_index(*key)
        self.mesh([(a[0],a[1],z) for z in (z0,z1) for a in p],_lofts[key],mat)
    def box(self,c,size,mat,yaw=0):
        x,y,z=c;a,b,h=[abs(t)*.5 for t in size]
        co=m.cos(yaw);si=m.sin(yaw)
        self.mesh([(x+u*co-v*si,y+u*si+v*co,zz) for zz in (z-h,z+h)
                   for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))],(0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7,0,2,1,0,3,2,4,5,6,4,6,7),mat)
    def rod(self,a,b,r,mat,n=10):
        if m.dist(a,b)<1e-6 or abs(r)<1e-6:return
        n=max(3,int(n));u,v=_basis(a,b);key=(n,2,True)
        if key not in _lofts:_lofts[key]=_loft_index(*key)
        offsets=[(r*m.cos(m.tau*i/n),r*m.sin(m.tau*i/n)) for i in range(n)]
        self.mesh([_offset(c,u,v,x,y) for c in (a,b) for x,y in offsets],_lofts[key],mat)
    def beam(self,a,b,w,h,mat):
        if m.dist(a,b)<1e-6:return
        u,v=_basis(a,b);w=abs(w)/2;h=abs(h)/2
        if (4,2,True) not in _lofts:_lofts[(4,2,True)]=_loft_index(4,2,True)
        self.mesh([_offset(c,u,v,x,y) for c in (a,b) for x,y in ((-w,-h),(w,-h),(w,h),(-w,h))],_lofts[(4,2,True)],mat)
    def ball(self,c,size,mat,n=12):
        x,y,z=c;rx,ry,rz=size if hasattr(size,'__iter__') else (size,)*3
        n=max(4,int(n));k=max(3,n//2)
        rings=[]
        for j in range(1,k):
            t=m.pi*(j/k-.5)
            rings.append([(x+rx*m.cos(t)*m.cos(m.tau*i/n),y+ry*m.cos(t)*m.sin(m.tau*i/n),z+rz*m.sin(t)) for i in range(n)])
        verts=[p for r in rings for p in r]+[(x,y,z-rz),(x,y,z+rz)]
        t=_loft_index(n,len(rings),False);end=len(verts)-2
        for i in range(n):
            j=(i+1)%n;t.extend((end,j,i,end+1,end-n+i,end-n+j))
        self.mesh(verts,t,mat)
    def camera(self,name,eye,target,lens=35):
        self.cameras.append((str(name),tuple(eye),tuple(target),float(lens)))
    def summary(self):
        print('Groups',len(self.groups),'materials',len(self.mats),'cameras',len(self.cameras),'faces',sum(len(o.i)//3 for g in self.groups.values() for o in g.values()),'undefined',set(k for g in self.groups.values() for k in g)-self.mats.keys())

