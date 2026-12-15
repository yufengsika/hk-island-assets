"""Small offline glTF 2.0 mesh exporter for Blender rigid parts.
Merges by PBR group but preserves mechanical pivots and named emitters.
No Draco, textures, decoder, service, render, or dependency on an external URL.
"""
from pathlib import Path
import struct,json
import numpy as np
import bpy
from collections import defaultdict
from mathutils import Matrix

def web(x):
    a=np.asarray(x);return a[..., [0,2,1]]*np.array([1,1,-1],dtype=np.float32)
def get(set_,attr,n,dtype):
    a=np.empty(len(set_)*n,dtype=dtype);set_.foreach_get(attr,a)
    return a if n==1 else a.reshape(-1,n)
class Writer:
    def __init__(self,packed=False):
        self.packed=packed
        self.doc={'asset':{'version':'2.0','generator':'NICHAO / hk rigid modules'},
           'extensionsUsed':['KHR_mesh_quantization','KHR_materials_emissive_strength'],
           'extensionsRequired':['KHR_mesh_quantization'],
           'scene':0,'scenes':[{'name':'NICHAO','nodes':[]}],'meshes':[],'nodes':[],'accessors':[],'bufferViews':[],'materials':[],'buffers':[]}
        self.data=bytearray();self.mats={};self.P={}
    def acc(self,data,n,code,typ,target=34962,normalized=False,bounds=False):
        b=self.data
        if len(b)%4:b.extend(b'\0'*(4-len(b)%4))
        doc=self.doc
        q={'buffer':0,'byteOffset':len(b),'byteLength':data.nbytes,'target':target}
        if code==5120:q['byteStride']=4
        if code==5122:q['byteStride']=8
        b.extend(data.tobytes())
        desc={'bufferView':len(doc['bufferViews']),'componentType':code,'count':n,'type':typ}
        if normalized:desc['normalized']=True
        if bounds:desc.update({'min':data.min(0).tolist(),'max':data.max(0).tolist()})
        doc['bufferViews'].append(q);doc['accessors'].append(desc)
        return len(doc['accessors'])-1
    def node(self,name,parent=None,pivot=(0,0,0)):
        ob={'name':name};idx=len(self.doc['nodes'])
        if np.linalg.norm(pivot)>1e-7:ob['translation']=web(pivot).tolist()
        self.doc['nodes'].append(ob)
        if parent is None:self.doc['scenes'][0]['nodes'].append(idx)
        else:self.doc['nodes'][parent].setdefault('children',[]).append(idx)
        return idx
    def material(self,source):
        if source.name in self.P:return self.P[source.name]
        name=source.name[2:] if source.name.startswith('M_') else source.name
        bs=source.node_tree.nodes.get('Principled BSDF').inputs
        rgb=list(source.diffuse_color[:3]);alpha=float(source.diffuse_color[3])
        em=list(bs['Emission Color'].default_value[:3]);intensity=bs['Emission Strength'].default_value
        signal=False
        if name in ('Red','Cherry','PaintedSilver','WindowChrome','WarmMirror','Taillight','TailAmber','Clear','LampCover','Headlamp','Panel','MeterRed','BrakeLit','Beam'):
            group='Cab_'+name;metal=float(source.metallic);rough=float(source.roughness)
        elif intensity>.01:
            group='Cab_Luminous_'+name;metal=.16;rough=.26
        elif alpha<.992:
            group='Cab_Window_'+name;metal=.27;rough=.103
        elif source.metallic>.5:
            if source.roughness<.21:group='Cab_Brightwork';metal=.92;rough=.14
            else:group='Cab_Steel';metal=.635;rough=.377
        elif source.roughness>.453:
            group='Cab_Matte';metal=.03;rough=.617
        elif source.roughness>.301:
            group='Cab_Moulding';metal=.15;rough=.39
        else:group='Cab_Enamel';metal=.165;rough=.245
        if group not in self.mats:
            spec={'name':group,'doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':[1.,1.,1.,alpha],'metallicFactor':metal,'roughnessFactor':rough}}
            if alpha<.992:spec['alphaMode']='BLEND'
            if intensity>0 or signal or name in ('BrakeLit','Beam','MeterRed'):
                spec['emissiveFactor']=em
                spec['extensions']={'KHR_materials_emissive_strength':{'emissiveStrength':intensity}}
                if signal:spec['extras']={'onColor':em,'startIntensity':intensity}
            self.mats[group]=len(self.doc['materials']);self.doc['materials'].append(spec)
        if name in ('Red','Cherry','PaintedSilver','WindowChrome','WarmMirror','Taillight','TailAmber','Clear','LampCover','Headlamp','Panel','MeterRed','BrakeLit','Beam'):
            self.doc['materials'][self.mats[group]]['pbrMetallicRoughness']['baseColorFactor']=[*rgb,alpha]
            rgb=[1.,1.,1.]
        result=(self.mats[group],tuple(max(0,min(255,round(c*255))) for c in rgb)+(255,))
        self.P[source.name]=result
        return result
    def mesh(self,objects,name,origin=(0,0,0)):
        sets=defaultdict(list)
        for ob in objects:
            me=ob.data
            if not len(me.polygons):continue
            me.calc_loop_triangles()
            tris=me.loop_triangles;v=get(me.vertices,'co',3,'f');vi=get(me.loops,'vertex_index',1,'i')
            cn=get(me.corner_normals,'vector',3,'f')
            mat=get(tris,'material_index',1,'i');tri=get(tris,'loops',3,'i')
            mw=np.array(ob.matrix_world,dtype='f')
            pos=web(v@mw[:3,:3].T+mw[:3,3]-np.asarray(origin,dtype='f'))
            vec=web(cn@np.linalg.inv(mw[:3,:3]))
            vec/=np.maximum(1e-9,np.linalg.norm(vec,axis=1,keepdims=True))
            vec=np.rint(vec*127).astype('i1')
            mat_rgba=[self.material(m) for m in me.materials]
            group=np.asarray([a[0] for a in mat_rgba],dtype='i')
            rgba=np.asarray([a[1] for a in mat_rgba],dtype='u1')
            for material_key in np.unique(group):
                sel=group[mat]==material_key
                corners=tri[sel]
                if not len(corners):continue
                ip=vi[corners]
                xyz=pos[ip]
                area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
                ok=area>1.e-11
                if not np.any(ok):continue
                sets[int(material_key)].append((xyz[ok].reshape(-1,3),vec[corners[ok].ravel()],np.repeat(rgba[mat[sel][ok]],3,axis=0)))
        prim=[];count=0
        for k,sections in sets.items():
            pos,ns,col=[np.concatenate(K) for K in zip(*sections)]
            z=np.empty(len(pos),dtype=[('p','<f4',3),('n','i1',4),('c','u1',4)])
            z['p']=pos;z['n'][:,:3]=ns;z['n'][:,3]=0;z['c']=col
            arr,idx=np.unique(z.view('V20').ravel(),return_inverse=True);arr=arr.view(z.dtype)
            n=len(arr);idx=idx.ravel()
            i16=n<=65535
            ix=self.acc(idx.astype('<u2' if i16 else '<u4'),len(idx),5123 if i16 else 5125,'SCALAR',34963)
            if self.packed:
                p16=np.zeros((n,4),dtype='<i2')
                assert np.max(np.abs(arr['p']))<2.51
                p16[:,:3]=np.rint(arr['p']*(32767./2.51)).astype('<i2')
                poi=self.acc(p16,n,5122,'VEC3',normalized=True,bounds=True)
                for limit in ['min','max']:self.doc['accessors'][poi][limit]=self.doc['accessors'][poi][limit][:3]
            else:poi=self.acc(arr['p'].copy(),n,5126,'VEC3',bounds=True)
            at={'POSITION':poi,
                'NORMAL':self.acc(arr['n'].copy(),n,5120,'VEC3',normalized=True),
                'COLOR_0':self.acc(arr['c'].copy(),n,5121,'VEC4',normalized=True)}
            prim.append({'attributes':at,'indices':ix,'material':k})
            count+=len(idx)//3
        assert prim,name
        self.doc['meshes'].append({'name':name,'primitives':prim})
        return len(self.doc['meshes'])-1,count
    def attach(self,objects,name,node,origin=(0,0,0)):
        idx,count=self.mesh(objects,name,origin);self.doc['nodes'][node]['mesh']=idx
        if self.packed:self.doc['nodes'][node]['scale']=[2.51]*3
        return count
    def finish(self,path):
        b=self.data
        if len(b)%4:b.extend(b'\0'*(4-len(b)%4))
        self.doc['buffers'].append({'byteLength':len(b)})
        body=json.dumps(self.doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
        if len(body)%4:body+=b' '*(4-len(body)%4)
        with Path(path).open('wb') as f:
            f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(b)+len(body),len(body),b'JSON'))
            f.write(body);f.write(struct.pack('<I4s',len(b),b'BIN\0'));f.write(b)
        print('web',Path(path).name,Path(path).stat().st_size,'bytes',flush=True)
