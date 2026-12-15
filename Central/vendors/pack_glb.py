"""Optimise our static Blender glTF exports without a decoder or render.

Preserves all node transforms, names, IDs, metre-scale UVs, geometry
positions, the graph, custom properties and source face order. Only the web
variant quantises shading normals. No commercial or network APIs are called.
"""
import json,struct,io,copy
from pathlib import Path
import numpy as np
from PIL import Image
TYPES={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
DIMS={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(file):
    with open(file,'rb') as f:
        magic,version,size,n,typ=struct.unpack('<4sIIII',f.read(20))
        assert magic==b'glTF' and version==2
        gl=json.loads(f.read(n));body_size,body_type=struct.unpack('<II',f.read(8))
        return gl,f.read(body_size)

def write(file,j,data):
    data+=b'\0'*(-len(data)%4)
    j['buffers']=[{'byteLength':len(data)}]
    jbuf=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    jbuf+=b' '*(-len(jbuf)%4)
    with open(file,'wb') as out:
        out.write(struct.pack('<4sIIII',b'glTF',2,28+len(data)+len(jbuf),len(jbuf),0x4e4f534a))
        out.write(jbuf)
        out.write(struct.pack('<II',len(data),0x004e4942))
        out.write(data)

def array(gl,data,i):
    a=gl['accessors'][i];view=gl['bufferViews'][a['bufferView']]
    d=np.dtype(TYPES[a['componentType']]);n=DIMS[a['type']]
    stride=view.get('byteStride',d.itemsize*n)
    start=view.get('byteOffset',0)+a.get('byteOffset',0)
    return np.ndarray((a['count'],n),dtype=d,buffer=data,offset=start,strides=(stride,d.itemsize))

def pack(src,dst,web):
    j,data=read(src);out=copy.deepcopy(j)
    views=out['bufferViews']=[];accessors=out['accessors']=[]
    buf=bytearray()
    def add(raw,target=0,stride=0):
        buf.extend(b'\0'*(-len(buf)%4))
        view={'buffer':0,'byteLength':len(raw),'byteOffset':len(buf)}
        if target:view['target']=target
        if stride:view['byteStride']=stride
        views.append(view);buf.extend(raw)
        return len(views)-1
    def store(arr,key,typ=5126):
        arr=np.ascontiguousarray(arr,dtype=TYPES[typ])
        n=arr.shape[-1]
        acc={'componentType':typ,'type':('SCALAR' if n==1 else 'VEC'+str(n)),'count':len(arr)}
        if key=='POSITION':
            acc.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        if typ in (5120,5122):acc['normalized']=True
        stride=0
        if arr.itemsize*n%4 and key!='INDEX':
            width=((arr.itemsize*n+3)//4)*4
            p=np.zeros((len(arr),width//arr.itemsize),arr.dtype);p[:,:n]=arr
            arr=p;stride=width
        acc['bufferView']=add(arr.tobytes(),34963 if key=='INDEX' else 34962,stride)
        accessors.append(acc)
        return len(accessors)-1
    if web:
        for name in ('extensionsRequired','extensionsUsed'):
            if 'KHR_mesh_quantization' not in out.setdefault(name,[]):out[name].append('KHR_mesh_quantization')
    for img in out.get('images',[]):
        view=j['bufferViews'][img['bufferView']]
        pos=view.get('byteOffset',0);pixels=data[pos:pos+view['byteLength']]
        if web:
            with Image.open(io.BytesIO(pixels)) as image:
                if image.mode=='RGB' or (image.mode=='RGBA' and image.getextrema()[3][0]==255):
                    dst_stream=io.BytesIO()
                    image.convert('RGB').save(dst_stream,'JPEG',quality=(87 if 'nor' in img.get('name','') else 85),subsampling=0)
                    recoded=dst_stream.getvalue()
                    if len(recoded)<len(pixels):
                        pixels=recoded;img['mimeType']='image/jpeg'
        img['bufferView']=add(pixels)
    repaired=0
    for mesh in out['meshes']:
        for p in mesh['primitives']:
            m=out['materials'][p['material']]
            attrs=p['attributes']
            geom={k:array(j,data,i).copy() for k,i in attrs.items()}
            idx=array(j,data,p['indices']).ravel()
            has_normal='normalTexture' in m
            texture=('baseColorTexture' in m.get('pbrMetallicRoughness',{}) or 'metallicRoughnessTexture' in m.get('pbrMetallicRoughness',{}) or has_normal)
            if not texture:geom.pop('TEXCOORD_0',None)
            if not has_normal:geom.pop('TANGENT',None)
            if 'NORMAL' in geom:
                n=geom['NORMAL'];length=np.linalg.norm(n,axis=1);bad=length<.00001
                if np.any(bad):
                    repaired+=int(np.sum(bad))
                    n[bad]=[0.,1.,0.]
                n[:]=n/np.maximum(1.e-7,np.linalg.norm(n,axis=1))[:,None]
            if 'TANGENT' in geom:
                t=geom['TANGENT'];r=t[:,:3]
                r-=n*(r*n).sum(1)[:,None]
                bad=np.linalg.norm(r,axis=1)<.00001
                if np.any(bad):
                    repaired+=int(np.sum(bad))
                    e=np.eye(3,dtype=np.float32)[np.argmin(np.abs(n[bad]),axis=1)]
                    r[bad]=np.cross(n[bad],e)
                r[:]=r/np.maximum(np.linalg.norm(r,axis=1),1.e-8)[:,None]
                t[:,3]=np.where(t[:,3]<0.,-1.,1.)
            # Deduplicate only complete vertex tuples. A UV island or normal
            # discontinuity remains a separate vertex wherever it is sampled.
            if web:
                arr=np.ascontiguousarray(np.column_stack(tuple(geom.values())),dtype=np.float32)
                _,u,inv=np.unique(arr.view('V'+str(arr.strides[0])).ravel(),return_index=True,return_inverse=True)
                idx=inv[idx]
                geom={k:v[u] for k,v in geom.items()}
            outattrs={}
            for k,raw in geom.items():
                if web and k=='NORMAL' and not has_normal:
                    outattrs[k]=store(np.rint(raw*127.),k,5120)
                elif web and k in ('NORMAL','TANGENT'):
                    outattrs[k]=store(np.rint(raw*32767.),k,5122)
                else:outattrs[k]=store(raw,k)
            p['attributes']=outattrs
            p['indices']=store(idx.reshape(-1,1),'INDEX',5123 if np.max(idx)<65535 else 5125)
    write(dst,out,buf)
    print(Path(dst).name,'bytes',Path(dst).stat().st_size,'repaired shading vectors',repaired,flush=True)
    return repaired
if __name__=='__main__':
    import sys
    pack(sys.argv[1],sys.argv[2],sys.argv[2].endswith('_web.glb'))

