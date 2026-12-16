"""Lossless glTF 2.0 counterpart of the metre scene. No rasterized facades or surrogate LODs."""
import numpy as np, math, struct, json, hashlib
from pathlib import Path
def linear(v):
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def tup(v):
    return [float(v[0]),float(v[2]),float(-v[1])]
def limits(a):
    return dict(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
def normalize(v):
    return v/max(1e-12,np.linalg.norm(v))
def camera_matrix(pos,target):
    eye=np.array(tup(pos))
    back=normalize(eye-np.array(tup(target)))
    up=(0.,1.,0.) if abs(back[1])<.99999 else (0.,0.,1.)
    right=normalize(np.cross(up,back));up=np.cross(back,right)
    return [*right,0.,*up,0.,*back,0.,*eye,1.]
def material(k,value):
    rgb,metal,rough,alpha,emit=value
    rgb=[round(linear(v),7) for v in rgb[:3]]
    m=dict(name=k,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=rgb+[alpha],metallicFactor=metal,roughnessFactor=rough))
    if alpha<.999:m['alphaMode']='BLEND'
    if emit>0:
        e=max(1.,3*emit)
        m.update(emissiveFactor=[x*emit*3./e for x in rgb])
        if e>1:m['extensions']={'KHR_materials_emissive_strength':dict(emissiveStrength=e)}
    return m
def clean(batch):
    v,t=batch.arr()
    if not len(t):return v,t
    q=v[t]
    keep=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-7
    return v,t[keep]
class Writer:
    def __init__(self,s):
        self.buf=bytearray()
        self.s=s;self.names={};self.blocks={};self.tally=dict(groups=0,vertices=0,triangles=0,primitives=0,cameras=0,unique_triangles=0,unique_meshes=0,instances=0)
        self.doc=dict(
          asset=dict(version='2.0',generator='HK2077 · v2.0 metric assembly',copyright='Original work · HK2077, survey by the Hong Kong SAR Government and relevant organisations. Roads and shoreline © OpenStreetMap contributors. See accompanying credits.'),
          scene=0,scenes=[dict(name='Victoria Harbour • 2077',nodes=[],extras=dict(crs='EPSG:2326',origin_m=[834450,816250,0],axes='east=+X, north=-Z, vertical=+Y (mPD)',static=True))],
          nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],buffers=[],cameras=[])
    def push(self,k,d):
        a=self.doc[k];a.append(d);return len(a)-1
    def accessor(self,arr,pos):
        t=34962 if pos else 34963
        while len(self.buf)%4:self.buf.append(0)
        view=self.push('bufferViews',dict(buffer=0,byteOffset=len(self.buf),byteLength=arr.nbytes,target=t))
        self.buf.extend(arr.tobytes())
        acc=dict(bufferView=view,componentType=5126 if pos else 5123 if arr.dtype.itemsize==2 else 5125,count=len(arr),type='VEC3' if pos else 'SCALAR')
        if pos:acc.update(limits(arr))
        return self.push('accessors',acc)
    def node(self,section,obj):
        refs=getattr(self.s,'parcel_refs',{})
        if 'mesh' in obj:
            extra=dict(part_id=obj['name'])
            if obj['name'] in refs:extra['source_csuid']=refs[obj['name']]
            obj['extras']=extra
        if section not in self.blocks:
            parent=self.push('nodes',dict(name=section,children=[]))
            self.blocks[section]=parent
            self.doc['scenes'][0]['nodes'].append(parent)
        self.doc['nodes'][self.blocks[section]]['children'].append(self.push('nodes',obj))
    def mat(self,k):
        if k not in self.names:
            self.names[k]=self.push('materials',material(k,self.s.mats[k]))
        return self.names[k]
    def group(self,name,parts):
        # Use one local-space accessor for all materials in a part, sharing seams exactly.
        slots=[];xyz=[];offset=0
        for k,b in parts.items():
            v,t=clean(b)
            if not len(t):continue
            slots.append((k,t+offset));offset+=len(v);xyz.append(v)
        if not slots:return
        points=np.concatenate(xyz,axis=0)
        pivot=(points.min(0)+points.max(0))*.5
        points-=pivot
        points[:,1:3]=np.column_stack((points[:,2],-points[:,1]))
        points[np.abs(points)<1.e-9]=0.
        uniq,inv=np.unique(points,axis=0,return_inverse=True)
        inv=inv.ravel()
        # uint16 reserves the restart index. Never index that slot.
        inds='<u2' if len(uniq)<65536 else '<u4'
        base=self.accessor(uniq.astype('<f4'),True)
        draws=[]
        for k,t in slots:
            elem=inv[t].ravel().astype(inds)
            draws.append(dict(attributes=dict(POSITION=base),indices=self.accessor(elem,False),material=self.mat(k)))
            self.tally['unique_triangles']+=int(len(t))
        mesh=self.push('meshes',dict(name=name,primitives=draws))
        section='.'.join(name.split('.')[:2])
        count=sum(len(t) for _,t in slots)
        if name in self.s.instances:
            for label,basepos,yaw,scale in self.s.instances[name]:
                vx,vy,vz=pivot
                co,si=math.cos(yaw),math.sin(yaw)
                at=np.array(basepos)+scale*np.array((vx*co-vy*si,vx*si+vy*co,vz))
                self.node('.'.join(label.split('.')[:2]),dict(name=label,mesh=mesh,translation=tup(at),rotation=[0,math.sin(yaw/2),0,math.cos(yaw/2)],scale=[scale]*3))
            n=len(self.s.instances[name]);self.tally['instances']+=n
        else:
            self.node(section,dict(name=name,mesh=mesh,translation=tup(pivot)))
            n=1
        self.tally['triangles']+=n*count
        self.tally['unique_meshes']+=1
        self.tally['groups']+=n;self.tally['primitives']+=len(draws);self.tally['vertices']+=len(uniq)
    def cameras(self):
        for name,eye,aim,focal in self.s.cameras:
            cam=self.push('cameras',dict(type='perspective',name=name,
                perspective=dict(yfov=2*math.atan(10.125/focal),aspectRatio=16./9.,znear=.08,zfar=39500.)))
            self.node('Cameras • 2077',dict(name=name,camera=cam,matrix=camera_matrix(eye,aim)))
            self.tally['cameras']+=1
    def write(self,path):
        if not self.doc['cameras']:self.doc.pop('cameras')
        while len(self.buf)%4:self.buf.append(0)
        self.doc['buffers']=[dict(byteLength=len(self.buf))]
        if any('extensions' in m for m in self.doc['materials']):self.doc['extensionsUsed']=['KHR_materials_emissive_strength']
        header=json.dumps(self.doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
        header+=b' '*((-len(header))%4)
        size=28+len(header)+len(self.buf)
        with path.open('wb') as f:
            f.write(struct.pack('<4sIII4s',b'glTF',2,size,len(header),b'JSON'))
            f.write(header);f.write(struct.pack('<I4s',len(self.buf),b'BIN\x00'));f.write(self.buf)
        assert size==path.stat().st_size
        self.tally.update(materials=len(self.names),bytes=size)
        print('GLB',path.name,self.tally,flush=True)
        return self.tally
def build(s,target,include=None,cameras=True):
    w=Writer(s)
    for name,parts in s.groups.items():
        if parts and (include is None or include(name)):w.group(name,parts)
    if cameras:w.cameras()
    return w.write(target)
