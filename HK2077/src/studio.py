"""Direct, scale-preserving turntable plates of the standalone exports.
This is an inspection studio, separate from the fixed city cameras.
"""
import os,sys,json,hashlib,time,struct,subprocess,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]/'Assets'
OUTPUT=BASE/'Views'
META=json.loads((BASE/'HK2077_Placement_v2.0.json').read_text())['assets']
VIEWS=[
    ((1.,-.263,.164),47.),((-.76,-.91,.37),64.),((.99,-1.,.822),57.),
    ((.43,-1.,.378),58.),((.104,-1.,.415),60.),((-.324,1.,.141),51.),
    ((-1.,-.281,.303),60.),((.744,.939,.483),65.),((.228,-1.,.52),49.),
    ((-.99,-.74,.55),55.),((-1.,-.514,.207),68.),((.538,-1.,.569),62.)]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def create(job):
    import bpy,numpy as np
    from mathutils import Vector,Quaternion
    info=META[job]
    src=BASE/info['file']
    assert digest(src)==info['sha256']
    raw=src.read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:end]);buf=memoryview(raw)[end+8:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    def array(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        width=3 if a['type']=='VEC3' else 1
        return np.frombuffer(buf,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],
             count=width*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    palette=[]
    for m in g['materials']:
        p=m['pbrMetallicRoughness'];c=p['baseColorFactor']
        mt=bpy.data.materials.new(m['name']);mt.use_nodes=True
        b=mt.node_tree.nodes.get('Principled BSDF').inputs
        b['Base Color'].default_value=c
        b['Alpha'].default_value=c[3]
        b['Metallic'].default_value=p['metallicFactor'];b['Roughness'].default_value=p['roughnessFactor']
        if 'emissiveFactor' in m:
            b['Emission Color'].default_value=(*m['emissiveFactor'],1.)
            b['Emission Strength'].default_value=m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1.)
        palette.append(mt)
    envelope=[];count=0
    for n in g['nodes']:
        shape=g['meshes'][n['mesh']]
        draws=shape['primitives']
        coords={a['attributes']['POSITION'] for a in draws};assert len(coords)==1
        points=array(next(iter(coords))).astype('f8')
        x,y,z,w=n.get('rotation',(0,0,0,1))
        rotated=Quaternion((w,x,y,z)).to_matrix()
        points=(points*np.asarray(n.get('scale',(1.,1.,1.))))@np.array(rotated).T+n['translation']
        points=points[:,[0,2,1]];points[:,1]*=-1.
        envelope.append(points)
        face_list=[array(p['indices']) for p in draws]
        m=bpy.data.meshes.new(n['name'])
        tri=np.concatenate(face_list).astype('i4');size=len(tri);count+=size
        slots=[]
        for j,p in enumerate(draws):
            m.materials.append(palette[p['material']])
            slots.append(np.full(len(face_list[j]),j,dtype='i4'))
        m.vertices.add(len(points));m.vertices.foreach_set('co',points.astype('f4').ravel())
        m.loops.add(size*3);m.loops.foreach_set('vertex_index',tri.ravel())
        m.polygons.add(size);m.polygons.foreach_set('loop_start',np.arange(size,dtype='i4')*3)
        m.polygons.foreach_set('material_index',np.concatenate(slots))
        m.polygons.foreach_set('use_smooth',np.ones(size,dtype=bool))
        m.update(calc_edges=True)
        m.set_sharp_from_angle(angle=math.radians(29 if job in (1,2) else 41))
        o=bpy.data.objects.new(n['name'],m);sc.collection.objects.link(o)
    assert count==info['triangles']
    verts=np.concatenate(envelope)
    lo,hi=verts.min(0),verts.max(0)
    assert np.max(abs((hi-lo)-np.asarray(info['world_axis_extent_ENZ_m'])))<.0006
    center=(hi+lo)*.5
    xyz,lens=VIEWS[job]
    d=Vector(xyz).normalized();rot=(-d).to_track_quat('-Z','Y')
    basis=np.array(rot.to_matrix());u,v,h=((verts-center)@basis).T
    def fit(u,f):
        top=(u+f*h).max();bottom=(u-f*h).min()
        return (top-bottom)/(2*f),(top+bottom)*.5
    dx,du=fit(u,.884*18/lens);dy,dv=fit(v,.825*12/lens)
    distance=max(dx,dy,float(h.max()+.12))
    target=center+basis@np.array([du,dv,0.])
    where=target+np.asarray(d)*distance
    assert where[2]>lo[2]
    camera=bpy.data.cameras.new('Object view')
    camera.type='PERSP';camera.lens=lens;camera.sensor_width=36.;camera.clip_end=3000.;camera.clip_start=.022
    eye=bpy.data.objects.new('Object view',camera);sc.collection.objects.link(eye)
    eye.location=where;eye.rotation_euler=rot.to_euler();sc.camera=eye
    ref=max(hi-lo)
    # A continuous grey sweep extends from the sole below the object, curving up behind.
    cross=basis[:,0].copy();cross[2]=0.;cross/=np.linalg.norm(cross)
    back=np.cross(cross,np.array([0.,0.,1.]))
    if np.dot(back,np.asarray(d))>0:back=-back
    floor=center.copy();floor[2]=lo[2]-.0005
    profile=[(-8.,0.),(.91,0.)]
    for a in np.linspace(.02,math.pi/2,32):profile.append((.91+.88*math.sin(a),.88*(1.-math.cos(a))))
    profile.append((1.79,8.))
    vtx=[floor+ref*(back*s+side*cross+np.array([0.,0.,z])) for s,z in profile for side in (-8.,8.)]
    sweep=bpy.data.meshes.new('Studio')
    sweep.from_pydata([list(v) for v in vtx],[],[(i,i+1,i+3,i+2) for i in range(0,len(vtx)-2,2)])
    for q in sweep.polygons:q.use_smooth=True
    mat=bpy.data.materials.new('Neutral grey');mat.use_nodes=True
    base=mat.node_tree.nodes['Principled BSDF'].inputs
    base['Base Color'].default_value=(.186,.218,.232,1.)
    base['Roughness'].default_value=.76
    sweep.materials.append(mat);sc.collection.objects.link(bpy.data.objects.new('Studio',sweep))
    world=bpy.data.worlds.new('Overcast');world.use_nodes=True;sc.world=world
    bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.636,.697,.795,1.)
    bg.inputs[1].default_value=.557
    for j,(offset,z,forward,wide,flux,rgb) in enumerate([
        (-.78,1.11,.625,1.089,37.,(1.,.897,.782)),(.8,.413,.74,.934,14.,(.69,.82,1.)),
        (.254,1.273,-.633,.72,43.,(1.,.963,.913))]):
        spec=bpy.data.lights.new('Softbox','AREA');spec.shape='DISK';spec.size=wide*ref
        spec.energy=flux*ref*ref;spec.color=rgb
        obj=bpy.data.objects.new('Softbox',spec);sc.collection.objects.link(obj)
        obj.location=center+ref*(offset*cross+np.array([0.,0.,z])-forward*back)
        obj.rotation_euler=(Vector(center)-obj.location).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=28
    sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=16
    sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.024
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.03
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1200;sc.render.resolution_y=800
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=97
    photo=OUTPUT/(src.stem+'.jpg')
    sc.render.filepath=str(photo)
    t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    item=dict(source=src.name,source_sha256=info['sha256'],key=info['key'],triangles=count,objects=len(g['nodes']),
               jpeg=photo.name,sha256=digest(photo),seconds=round(time.monotonic()-t,2),blender=bpy.app.version_string,
               camera_m=list(where),target_m=list(target),lens_mm=lens)
    print('STUDIO',photo.name,count,item['seconds'],flush=True)
    (OUTPUT/'receipts'/(info['key']+'.json')).write_text(json.dumps(item))
def collect():
    from PIL import Image,ImageStat
    args=[];checks=[]
    for item in META:
        rec=json.loads((OUTPUT/'receipts'/(item['key']+'.json')).read_text())
        path=OUTPUT/rec['jpeg']
        assert rec['triangles']==item['triangles'] and rec['objects']==item['parts']
        assert rec['source_sha256']==item['sha256']==digest(BASE/rec['source'])
        assert rec['sha256']==digest(path)
        with Image.open(path) as im:
            assert im.size==(1200,800) and ImageStat.Stat(im.convert('L')).stddev[0]>1.
        args.extend(['-label',item['key'].replace('_','    /    ').upper()+'       '+format(item['triangles'],',')+' TRI',str(path)])
        checks.append(rec)
    target=OUTPUT/'HK2077_AssetBoard_v2.0.jpg'
    subprocess.run(['montage','-font','DejaVu-Sans','-pointsize','17','-fill','#d8e8ec','-background','#101b21',
        *args,'-geometry','640x427+7+11','-tile','3x4','-quality','96',str(target)],check=True)
    (OUTPUT/'HK2077_Studio_v2.0.json').write_text(json.dumps(dict(plates=checks,board=digest(target),
               size_px=[1200,800],sample_limit=28,engine='Cycles CPU',method='Standalone GLB, PBR base, smooth shading with creases, neutral studio. Studio is excluded from source files.'),indent=2)+'\n')
if __name__=='__main__':
    if sys.argv[1]=='verify':collect()
    else:
        (OUTPUT/'receipts').mkdir(exist_ok=True,parents=True)
        for j in range(int(sys.argv[1]),len(META),4):create(j)
