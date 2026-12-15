"""Ingest geographic survey meshes in Hong Kong grid, from CSDI LandsD individual models.
Positions only. No imagery is used on facades. The output retains links to original sheet IDs.
"""
from meshkit import *
from functools import lru_cache
@lru_cache(1)
def files():return {p.stem:p for p in sorted((ROOT/'ref').glob('??/BUILDING/*/*.gltf')) if p.with_suffix('.bin').is_file()}
def unpack(file):
    j=json.loads(file.read_text());bin=file.with_suffix('.bin').read_bytes()
    assert len(bin)==j['buffers'][0]['byteLength']
    def arr(k):
        a=j['accessors'][k];b=j['bufferViews'][a['bufferView']]
        d={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
        n={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']]
        return np.ndarray((a['count'],n),dtype=d,buffer=bin,offset=a.get('byteOffset',0)+b.get('byteOffset',0),strides=(b.get('byteStride',n*np.dtype(d).itemsize),np.dtype(d).itemsize))
    def walk(i,m):
        n=j['nodes'][i];extra=np.array(n.get('matrix',np.eye(4).flatten())).reshape(4,4).T
        if 'translation' in n:extra[:3,3]+=n['translation']
        a=m@extra
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                if p.get('mode',4)!=4:continue
                v=arr(p['attributes']['POSITION']);f=arr(p['indices']).reshape(-1,3) if 'indices' in p else np.arange(len(v)).reshape(-1,3)
                xyz=v.astype(float)@a[:3,:3].T+a[:3,3]
                yield xyz,f,p.get('material',-1)
        for k in n.get('children',[]):yield from walk(k,a)
    tr=np.array([[1,0,0,-834450],[0,0,-1,-816250],[0,1,0,0],[0,0,0,1]])
    for root in j['scenes'][j.get('scene',0)]['nodes']:yield from walk(root,tr)
def get(f):
    vv=[];ff=[];mat=[];N=0
    for v,fa,mm in unpack(f):
        vv.append(v);ff.append(fa.astype(np.uint32)+N);mat.extend([mm]*len(fa));N+=len(v)
    v=np.concatenate(vv);fa=np.concatenate(ff);ids=np.array(mat)
    q=tri_normals(v,fa);valid=np.linalg.norm(q,axis=1)>1.e-7
    v,lookup=np.unique(np.round(v,5),axis=0,return_inverse=True)
    tri=lookup.reshape(-1)[fa[valid]]
    return v,tri,ids[valid]
def tri_normals(v,f):
    return np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
def find(id):
    return next((v for k,v in files().items() if k[1:11]==id[:10]),None)
if __name__=='__main__':
    for k in sys.argv[1:]:
        f=find(k)
        if not f:continue
        v,t,idx=get(f);print(k,len(t),v.min(0).round(2),v.max(0).round(2))
        for mid in np.unique(idx):
            a=v[t[idx==mid]].reshape(-1,3)
            print(mid,len(a)//3,*[b.round(1) for b in (a.min(0),a.max(0))])
