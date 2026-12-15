"""Survey of Two IFC. Plan cuts from the actual game buffers, including overrides.
Axes in metres along Man Cheung Street, height in mPD. Run from Central.
"""
from pathlib import Path
from math import cos,sin,atan2
import json,numpy as np,struct,gzip,sys,collections
A=-atan2(.52385,.8518);C,S=cos(A),sin(A)
def read(p):
    buf=gzip.decompress(p.read_bytes());n=struct.unpack_from('<I',buf)[0]
    for m in json.loads(buf[4:4+n].rstrip(b'\0'))['objs']:
        if m['min'][2]>49 or m['max'][2]<1.5:continue
        off=4+n+m['off'];nv=m['nv']
        v=np.frombuffer(buf,'<f4',3*nv,off).reshape(-1,3)+m['o']
        e=v[:,0]+85;north=v[:,1]+10
        v[:,0]=e*C+north*S;v[:,1]=-e*S+north*C
        if v[:,0].min()>125 or v[:,1].min()>134 or v[:,0].max()<8 or v[:,1].max()<12:continue
        t=np.frombuffer(buf,'<u2' if nv<65536 else '<u4',3*m['nf'],off+12*nv).reshape(-1,3)
        yield m,v,t
def segments(a,z):
    p=a[(a[:,:,2].min(axis=1)<z)&(a[:,:,2].max(axis=1)>=z)]
    b=np.roll(p,1,axis=1)
    mask=(p[:,:,2]<z)!=(b[:,:,2]<z)
    p=p[mask];b=b[mask]
    return (p[:,:2]+(b[:,:2]-p[:,:2])*((z-p[:,2])/(b[:,2]-p[:,2]))[:,None]).reshape(-1,2,2)
def raster(seg,mark,im):
    for a,b in seg:
        n=max(2,round(np.linalg.norm(b-a)*1.65)+2)
        p=np.floor(np.linspace(a,b,n)/1.5).astype(int)
        i=87-p[:,1];j=p[:,0]-6
        m=(i>=0)&(i<im.shape[0])&(j>=0)&(j<im.shape[1]);im[i[m],j[m]]=mark
def run(folder):
    all=[];source=[]
    for name,mark in [('central','C'),('facades','f'),('avenue','a'),('interior','i'),('ifc_mall','m'),('footbridges','b'),('podium','P')]:
        p=folder/(name+'.bin.gz')
        if not p.exists():continue
        for m,v,t in read(p):
            a=v[t];lo=a.min(axis=1);hi=a.max(axis=1)
            a=a[(lo[:,0]<124)&(hi[:,0]>8)&(lo[:,1]<134)&(hi[:,1]>15)&(lo[:,2]<49)&(hi[:,2]>1)]
            if not len(a):continue
            key=m.get('key') or m.get('csuid','')[:10];sym={'FM':'M','F2':'T'}.get(key,mark)
            if name in ['central','podium'] or m.get('baseFill'):
                print('BASE',name,key,m['name'][:50],np.round(v.min(axis=0),2).tolist(),np.round(v.max(axis=0),2).tolist())
                if sym in ['M','T']:source.append((key,a))
            all.append((sym,a))
    def crossings(axis,line,z):
        lines=[]
        for key,a in source:
            t=segments(a,z)
            t=t[(t[:,0,axis]<line)!=(t[:,1,axis]<line)]
            b=t[:,0];d=t[:,1]-b;v=b[:,1-axis]+(line-b[:,axis])*d[:,1-axis]/d[:,axis]
            lines.append((key,sorted(set(np.round(v,2).tolist()))))
        return lines
    for z in (5.71,11.27,16.33,29.9,35.93,44.5):
        im=np.full((79,79),' ',dtype='U1')
        for mark,a in all:raster(segments(a,z),mark,im)
        for j,r in enumerate(im):print('PLAN',z,'%5.1f'%((87-j)*1.5),''.join(r))
        for y in (24,31,36,43,48,55,65,70,80,85,91,96,101,107,115):print('SECTION',z,y,crossings(1,y,z))
        for x in (24,32,42,52,61.7,72,82,92,106):print('RETURN',z,x,crossings(0,x,z))
if __name__=='__main__':run(Path(sys.argv[1]))
