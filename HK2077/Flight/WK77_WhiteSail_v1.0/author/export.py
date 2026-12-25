"""Blender 4.3. Run from bpy Python or blender -b -t 2 -P export.py -- west --maps.
Each product is editable in the Blender master, with a corresponding glTF 2.0.
The WEB export deliberately consumes the material IDs of that same glTF file.
"""
import sys,os,importlib,contextlib,io,time,gc,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np
from studio import *
import studio
outdir=ROOT/'assets';outdir.mkdir(parents=True,exist_ok=True)
products={'west':'HK2077_WK77_WhiteSail'}
av=sys.argv
parser=argparse.ArgumentParser()
parser.add_argument('targets',nargs='*',default=list(products))
parser.add_argument('--proof',action='store_true',help='Build geometry and report component counts only')
parser.add_argument('--maps',action='store_true',help='Embed authored PBR images from baked/')
parser.add_argument('--work',action='store_true',help='Export working GLB only')
args=parser.parse_args(av[av.index('--')+1:] if '--' in av else av[1:])
def material(name):
    if name in bpy.data.materials:return bpy.data.materials[name]
    rgb,metal,rough,lit,opacity=palette[name]
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=lin(rgb)+[opacity];m.roughness=rough;m.metallic=metal
    n=m.node_tree.nodes;link=m.node_tree.links.new
    main=n.get('Principled BSDF')
    for k,v in [('Base Color',m.diffuse_color),('Metallic',metal),('Roughness',rough),('Alpha',opacity)]:
        main.inputs[k].default_value=v
    if opacity<1:m.surface_render_method='BLENDED';m.use_transparency_overlap=False
    if lit:
        main.inputs['Emission Color'].default_value=m.diffuse_color
        main.inputs['Emission Strength'].default_value=lit
    m.use_backface_culling=False
    if args.maps:
        for i,kind in enumerate(('BaseColor','Normal','Roughness','Emissive')):
            fname=ROOT/'baked'/(name+'_'+kind+'_v1.0.png')
            if not fname.exists():continue
            it=n.new('ShaderNodeTexImage');it.image=bpy.data.images.load(str(fname),check_existing=True)
            if i in (1,2):it.image.colorspace_settings.name='Non-Color'
            if not it.image.packed_file:it.image.pack()
            it.location=(-760,300-390*i);socket=it.outputs['Color']
            if kind=='Normal':
                norm=n.new('ShaderNodeNormalMap');norm.location=(-330,-100)
                link(socket,norm.inputs['Color']);socket=norm.outputs['Normal']
            if kind=='Emissive':
                main.inputs['Emission Strength'].default_value=2.1 if name=='office' else 2.78
            link(socket,main.inputs[['Base Color','Normal','Roughness','Emission Color'][i]])
    return m
def project(mesh,name,west=False):
    """Metric UVs at 1:1 in the object frame, not normalized per object."""
    count=len(mesh.loops)
    if not count:return
    pos=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',pos)
    idx=np.empty(count,np.int32);mesh.loops.foreach_get('vertex_index',idx)
    norm=np.empty(3*len(mesh.polygons),np.float32);mesh.polygons.foreach_get('normal',norm)
    sizes=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('loop_total',sizes)
    if west:
        # Presentation axes stand square to +Z in glTF. Texture grid follows
        # the facade, not the project northing. Leave positions editable.
        for vec in (norm,pos):
            v=vec.reshape(-1,3)
            aa=v[:,0].copy();bb=v[:,1].copy()
            v[:,0]=-.642787609687*aa-.766044443119*bb
            v[:,1]= .766044443119*aa-.642787609687*bb
    axes=np.repeat(np.abs(norm.reshape(-1,3)).argmax(axis=1),sizes)
    x,y,z=pos.reshape(-1,3)[idx].T
    meters={'oak':1.35,'floor':3.8,'marble':2.7,'onyx':2.3,'travertine':2.16,
            'office':15.6,'terminal':9.3,'pearl':7.8,'leaf':.44,'leather':.65}.get(name,1.25)
    uv=np.column_stack((np.where(axes==0,y,x),np.where(axes==2,y,z)))/meters
    if west:
        if name in ('office','terminal'):
            uv=np.column_stack((np.where(axes==0,y,x)/(24*4.85),z/(12*9.25)))
        else:
            span={'pearl':57.5,'aluminium':41.,'steel':5.,'titanium':13.75,'graphite':18.6,
              'red':13.25,'bronze':6.8,'slate':22}.get(name)
            if span:uv*=meters/span
    mesh.uv_layers.new(name='Metres').data.foreach_set('uv',uv.astype(np.float32).ravel())
def export(id):
    tag=products[id]+'_v1.0'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    blocks.clear();lights.clear();studio._fonts.clear()
    random.seed(77)
    scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
    scene.render.threads_mode='FIXED';scene.render.threads=2
    start=time.perf_counter()
    module=importlib.import_module(id);module.build()
    print(tag, 'authored',len(blocks),'batches',round(time.perf_counter()-start,3),flush=True)
    if not blocks:raise ValueError('No geometry')
    meta={};sub={};total=0;ref=sections['K77' if id=='west' else 'Arrival']['origin']
    for k in list(blocks):
        sec,group_name,rig,mat,bv=k
        verts,faces,smooth=blocks.pop(k)
        if not faces:continue
        if not np.isfinite(np.asarray(verts)).all():raise ValueError('Non-finite '+str(k))
        if sec not in sub:
            c=bpy.data.collections.new(sec);sub[sec]=c;scene.collection.children.link(c)
            meta[sec]=dict(**sections[sec],lights=lights[sec],members=[],faces=0)
        spec=meta[sec];origin=spec['origin'];yaw=spec['yaw']
        data=bpy.data.meshes.new(group_name)
        data.from_pydata(verts,[],faces)
        data.polygons.foreach_set('use_smooth',np.asarray(smooth,dtype=np.bool_))
        if data.validate(verbose=False):print('Blender sanitized',k)
        data.update()
        project(data,mat,id=='west')
        data.materials.append(material(mat))
        obj=bpy.data.objects.new(sec+' / '+group_name+' / '+mat,data)
        obj['section']=sec;obj['feature']=group_name;obj['part']=mat;obj['rig']=rig or ''
        obj.location=(origin[0]-ref[0],ref[2]-origin[2],origin[1]-ref[1]);obj.rotation_euler.z=radians(130.)
        sub[sec].objects.link(obj)
        if bv>0:
            mod=obj.modifiers.new('Edge '+str(round(bv*1000,3))+' mm','BEVEL')
            mod.width=bv;mod.segments=1 if len(faces)>750 or id=='west' else 2
            mod.limit_method='ANGLE';mod.angle_limit=.6;mod.harden_normals=False;mod.use_clamp_overlap=True
        spec['faces']+=len(faces);total+=len(faces)
        spec['members'].append(dict(name=obj.name,material=mat,rig=rig,faces=len(faces)))
    scene['datum_metres']=ref
    scene['authoring']='HK2077 / West Kowloon / '+tag
    if args.proof:
        print('OK',tag,total,len(scene.objects),[(s,len(lights[s])) for s in sub]);return
    for ar in (bpy.context.screen.areas if bpy.context.screen else ()):
        if ar.type=='VIEW_3D':
            space=ar.spaces.active;space.clip_end=8000.;space.clip_start=.03
            space.region_3d.view_distance=790 if id=='west' else 19
            if id=='west':space.region_3d.view_location=(0,0,297)
            else:space.region_3d.view_location=(-5,-6,4)
            space.shading.color_type='MATERIAL';space.shading.show_cavity=True
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    if not args.work:bpy.ops.wm.save_as_mainfile(filepath=str(outdir/(tag+'.blend')),compress=True)
    # Work on evaluated copies after saving the editable master. Re-project
    # actual chamfers *after* bevels, otherwise the new strips have zero UV area
    # and glTF clients cannot agree on the basis of the tangent-space normals.
    if args.maps:
        for ob in list(scene.objects):
            if ob.type!='MESH':continue
            mod=ob.modifiers.new('Export triangulation','TRIANGULATE')
            mod.min_vertices=4;mod.quad_method='FIXED';mod.ngon_method='BEAUTY'
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        evaluated=[(o,bpy.data.meshes.new_from_object(o.evaluated_get(graph))) for o in scene.objects if o.type=='MESH']
        for o,data in evaluated:
            o.modifiers.clear();o.data=data
            for layer in list(data.uv_layers):data.uv_layers.remove(layer)
            project(data,o['part'],id=='west')
        bpy.context.view_layer.update()
    glb=outdir/(tag+'.glb')
    with contextlib.redirect_stdout(io.StringIO()):
        status=bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_apply=True,
          export_extras=True,export_texcoords=True,export_normals=True,export_tangents=args.maps,export_yup=True,
          export_materials='EXPORT',export_animations=False,export_cameras=False,export_lights=False)
    if 'FINISHED' not in status:raise RuntimeError(status)
    (outdir/(tag+'.json')).write_text(json.dumps(meta,separators=(',',':')))
    print('OK',tag,total,len(scene.objects),'GLB',glb.stat().st_size, 'lights',
       [(s,len(lights[s])) for s in sub],round(time.perf_counter()-start,1),'sec',flush=True)
    gc.collect()
for name in args.targets:export(name)
(outdir/'Palette_v1.0.json').write_text(json.dumps(palette,indent=1))
