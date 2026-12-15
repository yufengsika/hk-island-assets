"""Read the subset of individual LandsD 3D map objects. No image or UV data."""
from meshkit import *
from functools import lru_cache
from zipfile import ZipFile
@lru_cache(1)
def lookup():return json.loads((GEO/'features_v1.0.json').read_text())
def tri_normals(v,f):return np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
@lru_cache(24)
def read3d(pid):
    k=pid[:10]
    if k not in lookup():return None
    with ZipFile(GEO/'features_v1.0.zip') as z:
        data=np.frombuffer(gzip.decompress(z.read(k+'.mm.gz')),dtype='<i4')
    n,m=map(int,data[:2])
    assert len(data)==2+3*n+4*m and lookup()[k]['vertices']==n
    v=data[2:2+3*n].reshape(-1,3)*.001
    f=data[2+3*n:2+3*n+3*m].reshape(-1,3)
    mi=data[-m:]
    ok=np.linalg.norm(tri_normals(v,f),axis=1)>1.e-8
    return v,f[ok],mi[ok]
def toaxis(v):
    out=v.copy()
    out[:,:2]=(v[:,:2]+[85.,10.])@np.array([[cos(angle),-sin(angle)],[sin(angle),cos(angle)]])
    return out
def togrid(v):
    out=v.copy()
    out[:,:2]=v[:,:2]@np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])-[85.,10.]
    return out
if __name__=='__main__':
    for k,src in lookup().items():
        v,f,t=read3d(k);assert (abs(togrid(toaxis(v))-v)<1.e-6).all()
        print(k,src['key'],len(f),v.min(0).round(3),v.max(0).round(3))