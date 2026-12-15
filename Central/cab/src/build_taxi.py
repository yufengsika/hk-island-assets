"""Offline taxi authoring. Run with Python 3.13 and bpy 5.2.1, in a build worker.
Outputs a native editable source scene, an independent Three.js GLB and rig anchors.
"""
from pathlib import Path
import sys,json,math,hashlib,time
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'src'))
import bpy
import numpy as np
from mathutils import Vector
from taxi import build
from taxi_points import mk_points,check
from web_mesh import Writer
OUT=ROOT/'build'

def roots(ob,parts):
    while ob and ob.name not in parts:ob=ob.parent
    return 'Taxi_Body' if ob is None else ob.name
def partitions(scene,parts):
    sets={k:[] for k in ['Taxi_Body',*parts]}
    for ob in scene.objects:
        if ob.type=='MESH':sets[roots(ob,parts)].append(ob)
    return sets
def validation(scene,info,parts,sets):
    scene.view_layers[0].update()
    lower=np.full(3,np.inf);upper=np.full(3,-np.inf)
    members=[];base_triangles=0
    for key,obs in sets.items():
        assert obs,key
        if key in parts:
            got=parts[key].matrix_world.translation
            expected=(info['steering'] if key=='Steering_Wheel' else
                      info['doors'][key] if key in info['doors'] else info['wheels'][key])['blender_pivot']
            assert (got-Vector(expected)).length<1e-5,(key,list(got),expected)
        if key.startswith('Door_'):
            names=[x.name for x in obs]
            assert any('Glass' in n for n in names),names
            assert any('Trim' in n for n in names),names
            if key[5]=='R':assert any('TaxiHK' in n for n in names),names
        for ob in obs:
            mesh=ob.data
            v=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get('co',v)
            if not len(v) or not np.all(np.isfinite(v)):raise ValueError('Invalid surface '+ob.name)
            m=np.array(ob.matrix_world)
            points=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
            lower=np.minimum(lower,points.min(0));upper=np.maximum(upper,points.max(0))
            base_triangles+=len(mesh.loop_triangles);members.append(ob.name)
    assert abs(lower[2])<.0006,lower
    assert upper[0]-lower[0]<4.715 and upper[0]-lower[0]>4.68, (lower,upper)
    roof=bpy.data.objects['Silver_Roof_Pillars'].data
    assert abs(max(v.co.z for v in roof.vertices)-1.515)<.0015
    info['as_built']={'geometry_bounds_blender_m':[lower.round(6).tolist(),upper.round(6).tolist()],
         'including_mirrors_roof_sign_LWH_m':(upper-lower).round(6).tolist(),
         'mesh_count':len(members),'base_triangles':base_triangles,'source_materials':len([m for m in bpy.data.materials if m.users]),
         'source_objects_per_part':{name:[o.name for o in group] for name,group in sets.items()}}
def export_web(info,sets,parts):
    path=OUT/'Taxi_web.glb'
    # The playable copy uses direct rigid root children, no animation clip,
    # and no baked pose in the source. The native .blend keeps all modifiers.
    for packed in [False,True]:
        w=Writer(packed=packed);root=w.node('HK_Taxi')
        triangles={}
        for name,group in sets.items():
            centre=tuple(parts[name].matrix_world.translation) if name in parts else (0.,0.,0.)
            node=w.node(name,root,centre)
            if name.startswith('Door_'):w.doc['nodes'][node]['extras']=info['doors'][name]
            if name.startswith('Wheel_'):w.doc['nodes'][node]['extras']=info['wheels'][name]
            body=w.node(name+'_Surface',node)
            triangles[name]=w.attach(group,name+'_Mesh',body,centre)
        w.finish(path)
        if path.stat().st_size<=12_000_000:break
    info['web']={'size_bytes':path.stat().st_size,'position_bits':16 if packed else 32,'triangles':triangles,
                 'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
def main():
    check();t=time.monotonic()
    OUT.mkdir(parents=True,exist_ok=True)
    root,wheels,doors,steering=build()
    scene=bpy.context.scene;scene.name='NICHAO · HK urban saloon'
    # Use a neutral working view. No external textures, no environment baked
    # into the materials and no linked local fonts in the finished mesh file.
    bpy.context.preferences.filepaths.save_version=0
    for c in list(bpy.data.curves):
        if not c.users:bpy.data.curves.remove(c)
    for f in list(bpy.data.fonts):
        if not f.users and f.filepath and not f.filepath.startswith('<'):bpy.data.fonts.remove(f)
    parts={**doors,**wheels,'Steering_Wheel':steering}
    info=mk_points()
    badge=bpy.data.objects['Crown_Grille_Emblem']
    info['crown']={'node':badge.name,'center_three':[2.329,.594,0.0],'bounding_mm':[round(v*1000,3) for v in badge.dimensions],'uprights_per_side':3}
    assert .108<badge.dimensions.y<.123 and .102<badge.dimensions.z<.114,info['crown']
    print('Measured Crown trim',info['crown'])
    groups=partitions(scene,parts)
    validation(scene,info,parts,groups)
    root.select_set(True);bpy.context.view_layer.objects.active=root
    result=bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Taxi.blend'),compress=True)
    if 'FINISHED' not in result:raise IOError('Taxi.blend could not be saved')
    export_web(info,groups,parts)
    (OUT/'taxi_points.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Validated source',info['as_built']['mesh_count'],'mesh objects,',info['as_built']['base_triangles'],'base triangles. Elapsed',round(time.monotonic()-t,2),'seconds.')
if __name__=='__main__':main()

