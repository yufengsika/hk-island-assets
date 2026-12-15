"""Write the metric source scene. Preview photographs use the same meshes as the editable file."""
from pathlib import Path
import numpy as np, bpy, math, json
from mathutils import Vector
import assembly
ROOT=Path(__file__).resolve().parents[1]
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(key,recipe):
    rgb,metal,rough,alpha,emit=recipe
    color=[lin(q) for q in rgb]+[1]
    a=bpy.data.materials.new(key);a.use_nodes=True
    a.diffuse_color=(*color[:3],alpha)
    a.metallic=metal;a.roughness=rough
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=color;p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if alpha<.995:
        p.inputs['Alpha'].default_value=alpha
        p.inputs['IOR'].default_value=1.48
    if emit:
        p.inputs['Emission Color'].default_value=color;p.inputs['Emission Strength'].default_value=3*emit
    return a
def mesh(name,parts,materials,collection):
    coords=[];triangles=[];m_ids=[];mats=[];n=0
    for k,part in parts.items():
        v,f=part.arr()
        if len(f)<1:continue
        xyz=v[f]
        f=f[np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)>1.e-7]
        if not len(f):continue
        coords.append(v);triangles.append(f+n);n+=len(v)
        m_ids.append(np.full(len(f),len(mats),dtype=np.int32));mats.append(materials[k])
    if not coords:return
    coords=np.vstack(coords)
    pivot=(coords.min(0)+coords.max(0))*.5
    coords-=pivot
    t=np.vstack(triangles).astype('i4');n=len(t)
    me=bpy.data.meshes.new(name)
    for mat in mats:me.materials.append(mat)
    me.vertices.add(len(coords));me.vertices.foreach_set('co',coords.ravel())
    me.loops.add(n*3);me.loops.foreach_set('vertex_index',t.ravel())
    me.polygons.add(n)
    me.polygons.foreach_set('loop_start',np.arange(0,3*n,3,dtype=np.int32))
    me.polygons.foreach_set('material_index',np.concatenate(m_ids))
    me.update(calc_edges=True)
    obj=bpy.data.objects.new(name,me)
    obj.location=pivot;obj['part_id']=name;collection.objects.link(obj)
    return obj
def environment(sc,lighting):
    sky=bpy.data.worlds.new('Victoria Harbour · summer sky');sc.world=sky;sky.use_nodes=True
    nodes=sky.node_tree.nodes
    links=sky.node_tree.links
    bg=nodes.get('Background')
    tex=nodes.new('ShaderNodeTexCoord');vec=nodes.new('ShaderNodeSeparateXYZ')
    links.new(tex.outputs['Normal'],vec.inputs['Vector'])
    invert=nodes.new('ShaderNodeMath');invert.operation='MULTIPLY';invert.inputs[1].default_value=-1
    links.new(vec.outputs['Z'],invert.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB')
    e=ramp.color_ramp.elements;e[0].color=(.97,1.14,1.26,1);e[1].color=(.13,.32,.63,1)
    e.new(.24).color=(.37,.68,1.15,1)
    links.new(invert.outputs[0],ramp.inputs[0]);links.new(ramp.outputs[0],bg.inputs['Color'])
    bg.inputs['Strength'].default_value=.69
    d=bpy.data.lights.new('15h42 · soft sun','SUN');d.energy=4.15;d.angle=math.radians(2.05);d.color=(1.,.86,.69)
    sun=bpy.data.objects.new('15h42 · soft sun',d);lighting.objects.link(sun)
    sun.location=(-720,-450,900)
    sun.rotation_euler=Vector((.59,.51,-.86)).to_track_quat('-Z','Y').to_euler()
def native(s):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name='2077 · Victoria Harbour v2.0';sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    sc['grid']='EPSG:2326 · HK1980';sc['origin_easting_m']=834450.;sc['origin_northing_m']=816250.;sc['up']='Z / mPD · designed water = 0.0 m'
    cols={};cams={}
    def col(c):
        if c not in cols:
            obj=bpy.data.collections.new(c);sc.collection.children.link(obj);cols[c]=obj
        return cols[c]
    mtl={key:material(key,value) for key,value in s.mats.items()}
    for name,parts in s.groups.items():
        prefix='.'.join(name.split('.')[:2])
        if parts:mesh(name,parts,mtl,col(prefix))
    for name,eye,target,lens in s.cameras:
        c=bpy.data.cameras.new(name);c.lens=lens;c.sensor_width=36;c.clip_start=.08;c.clip_end=18000
        o=bpy.data.objects.new(name,c);o.location=eye
        o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        o['target_m']=list(target);c.display_size=1.2;col('Cameras · 2077').objects.link(o);cams[name]=o
    sc.camera=cams['01.WK09_South']
    environment(sc,col('Sky & sun'))
    sc.render.resolution_percentage=100;sc.render.resolution_x=1536;sc.render.resolution_y=864
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=4;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=8
    sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.46
    try:sc.view_settings.look='AgX - Medium High Contrast'
    except TypeError:pass
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
    print('BLENDER SCENE',bpy.app.version_string, len(bpy.data.objects),'objects',len(s.cameras),'cameras',flush=True)
    return sc,cams
def proof(sc,cams,name,basename,path):
    path.mkdir(exist_ok=True,parents=True)
    sc.camera=cams[name];sc.render.filepath=str(path/(basename+'_v2.0.jpg'))
    print('PROOF',name,sc.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    s=assembly.create()
    sc,cams=native(s)
    for key,basename in [('01.WK09_South','HK2077_01_Massing'),('03.Harbour_Airport','HK2077_03_Airport'),('05.Shelley.06','HK2077_05_Gondola'),('01.WK09_Exchange','HK2077_01_Exchange')]:
        proof(sc,cams,key,basename,ROOT/'Studies'/'Pass01')
