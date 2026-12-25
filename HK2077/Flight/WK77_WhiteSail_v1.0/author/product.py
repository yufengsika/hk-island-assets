"""Pack the editable Blender export as a glTF 2.0 static product.
No geometry is approximated. Axes +Y up, +Z towards viewer; base origin at
the centre of the primary lift in plan. Each logical assembly is removable.
"""
import json,struct,sys,copy,re,os,argparse
from pathlib import Path
import numpy as np
from layout import ROOT
A=ROOT/'assets'
P=ROOT/'showroom'
TYPES={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
DIM={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-15)
def quat(q):
    x,y,z,w=normalize(np.asarray(q,dtype=np.float64))
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Input:
    def __init__(self,path):
        dat=path.read_bytes()
        assert dat[:4]==b'glTF'
        n=struct.unpack_from('<I',dat,12)[0]
        self.d=json.loads(dat[20:20+n]);self.b=memoryview(dat)[28+n:]
    def view(self,i):
        v=self.d['bufferViews'][i];off=v.get('byteOffset',0)
        assert not v.get('byteStride')
        return self.b[off:off+v['byteLength']]
    def get(self,id):
        a=self.d['accessors'][id]
        return np.frombuffer(self.view(a['bufferView']),dtype=TYPES[a['componentType']],offset=a.get('byteOffset',0),count=DIM[a['type']]*a['count']).reshape(-1,DIM[a['type']])
    def parts(self):
        for node in self.d['nodes']:
            if 'mesh' not in node:continue
            source=self.d['meshes'][node['mesh']]
            assert 'children' not in node and 'matrix' not in node and 'scale' not in node
            R=quat(node.get('rotation',[0.,0.,0.,1.]))
            offset=np.array(node.get('translation',[0.,0.,0.]))
            for p in source['primitives']:
                m=self.d['materials'][p['material']];at=p['attributes'];e=node['extras']
                X=self.get(at['POSITION'])@R.T+offset
                N=normalize(self.get(at['NORMAL'])@R.T)
                tris=self.get(p['indices']).reshape(-1,3)
                pts=X[tris]
                f=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
                ok=np.linalg.norm(f,axis=1)>1.e-10
                if not np.all(ok):tris=tris[ok];f=f[ok]
                if not len(tris):continue
                bad=np.linalg.norm(N,axis=1)<.9
                if np.any(bad):
                    tmp=np.zeros_like(N);tmp[tris.ravel()]=np.repeat(normalize(f),3,axis=0)
                    N[bad]=tmp[bad]
                geom={'POSITION':X.astype('<f4'),'NORMAL':N.astype('<f4')}
                if 'baseColorTexture' in m['pbrMetallicRoughness']:
                    geom['TEXCOORD_0']=self.get(at['TEXCOORD_0']).astype('<f4')
                if 'normalTexture' in m:
                    t=self.get(at['TANGENT']).copy()
                    b=t[:,:3]@R.T
                    b-=N*np.sum(N*b,axis=1,keepdims=True)
                    invalid=np.linalg.norm(b,axis=1)<1.e-7
                    if np.any(invalid):
                        nn=N[invalid]
                        least=np.eye(3)[np.argmin(np.abs(nn),axis=1)]
                        b[invalid]=np.cross(nn,least)
                    t[:,:3]=normalize(b);t[:,3]=np.where(t[:,3]<0,-1,1)
                    geom['TANGENT']=t
                yield node['name'],e,p['material'],geom,tris
class Output:
    def __init__(self,raw):
        self.b=bytearray()
        self.d={k:copy.deepcopy(v) for k,v in raw.d.items() if k in ['asset','materials','textures','images','extensionsUsed','samplers','extensionsRequired']}
        self.d.update(buffers=[{}],bufferViews=[],accessors=[],nodes=[],meshes=[],scenes=[dict(name='West Kowloon · White Sail 77',nodes=[])],scene=0)
        self.d['asset']['generator']='HK2077 · White Sail / '+self.d['asset']['generator']
        for i in self.d.get('images',[]):
            i['bufferView']=self.addView(raw.view(i['bufferView']));i['name']=i.get('name','texture').replace('_v1.0','')
        self.cache={}
    def addView(self,data,target=0):
        obj={'buffer':0,'byteOffset':len(self.b),'byteLength':len(data)}
        if target:obj['target']=target
        self.b.extend(data);self.b.extend(b'\0'*(-len(self.b)%4))
        self.d['bufferViews'].append(obj);return len(self.d['bufferViews'])-1
    def attr(self,name,x):
        dim={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[x.shape[1]]
        data=x.tobytes();ctype={v:k for k,v in TYPES.items()}[x.dtype.str.replace('|','')]
        key=(name,dim,ctype,data)
        if key in self.cache:return self.cache[key]
        a=dict(bufferView=self.addView(data,34963 if name=='indices' else 34962),componentType=ctype,type=dim,count=len(x))
        if name=='POSITION':a.update(min=x.min(axis=0).tolist(),max=x.max(axis=0).tolist())
        if name=='COLOR_0':a['normalized']=True
        self.d['accessors'].append(a)
        self.cache[key]=len(self.d['accessors'])-1
        return self.cache[key]
    def node(self,name,parent=None,**extra):
        j=len(self.d['nodes']);self.d['nodes'].append(dict(name=name,**extra))
        if parent is None:self.d['scenes'][0]['nodes'].append(j)
        else:self.d['nodes'][parent].setdefault('children',[]).append(j)
        return j
    def save(self,path):
        self.d['buffers'][0]['byteLength']=len(self.b)
        raw=json.dumps(self.d,ensure_ascii=False,separators=(',',':')).encode()
        raw+=b' '*(-len(raw)%4)
        path.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(raw)+len(self.b),len(raw),0x4e4f534a)+raw+struct.pack('<II',len(self.b),0x004e4942)+self.b)
def category(key):
    if key.startswith('Craft'):
        return '08   Air taxis & crew' if 'marking' not in key.lower() else '05   Airside'
    if key.startswith('Plant'):return '07   Maintenance'
    if key.startswith('Plaza'):return '06   Arrival gardens'
    if key.startswith('Gate'):return '05   Airside'
    n=int(key[:2]) if key[:2].isdigit() else 99
    if n<=4:return '01   Sail'
    if n<=9:return '02   Lift banks'
    if n<=19:return '03   Flight canopy'
    if n<=29:return '04   Structure'
    if n<=39:return '05   Airside'
    return '06   Arrival gardens'
def make(path,outfile,shadow=None):
    raw=Input(path);out=Output(raw)
    groups={};families={};seen={};n=0;tri=0
    root=out.node('WK.03   WHITE SAIL   77',extras=dict(unit='m',up='+Y',front='+Z',bridge=False,kind='Standalone architectural study',version='1.0'))
    for name,e,mat,geom,indices in raw.parts():
        feature=e['feature'];fam=category(feature);kind=e['part']
        if fam not in families:families[fam]=out.node(fam,root)
        if feature not in groups:groups[feature]=out.node(feature,families[fam])
        if shadow is not None:
            shade=shadow[n:n+len(geom['POSITION'])]
            if np.any(shade!=255):geom['COLOR_0']=shade
        n+=len(geom['POSITION']);tri+=len(indices)
        # Preserve hard-normal and UV boundaries. Only merge byte-identical corners.
        arr=np.column_stack([v.astype('<f4') for v in geom.values()])
        z=arr.view('V'+str(arr.strides[0])).ravel()
        used,ii=np.unique(indices.ravel(),return_inverse=True)
        _,uniq,redirect=np.unique(z[used],return_index=True,return_inverse=True)
        order=used[uniq];new=redirect[ii.ravel()]
        dtype='<u2' if len(order)<65535 else '<u4'
        attrs={k:out.attr(k,v[order]) for k,v in geom.items()}
        primitive=dict(attributes=attrs,indices=out.attr('indices',new.astype(dtype).reshape(-1,1)),material=mat)
        ix=len(out.d['meshes']);out.d['meshes'].append(dict(name=feature+' / '+kind,primitives=[primitive]))
        inst=(feature,kind);j=seen[inst]=seen.get(inst,0)+1
        out.node(kind+' · '+str(j).zfill(2),groups[feature],extras=dict(e),mesh=ix)
    if shadow is not None:assert len(shadow)==n
    out.d['nodes'][root]['children'].sort(key=lambda i:out.d['nodes'][i]['name'])
    out.save(outfile)
    print('Payload',n,'vertices in,',tri,'tris,',len(groups),'features,',len(families),'assemblies,',outfile.stat().st_size,'bytes')
if __name__=='__main__':
    par=argparse.ArgumentParser()
    par.add_argument('--infile',type=Path,default=A/'HK2077_WK77_WhiteSail_v1.0.glb')
    par.add_argument('--outfile',type=Path,default=P/'WhiteSail.glb')
    par.add_argument('--shade',type=Path)
    a=par.parse_args();make(a.infile,a.outfile,np.fromfile(a.shade,dtype=np.uint8).reshape(-1,4) if a.shade else None)
