"""Build the self-contained Central Pier 7, double-deck launch and berth water.

Run using the supplied Python environment with bpy 5.2.1, NumPy and Pillow, or
from Blender's scripting workspace. It writes assets only. There is no render.
The command line entry point constructs an isolated empty scene in memory.
"""
import os,sys,time,json,math,struct,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from marine_core import *
import marine_pier as pier
import marine_ferry as ferry
import marine_water as berth

def log(*parts):
    print('MARINE',*parts,flush=True)

def _attach(ob,collection):
    if collection not in ob.users_collection[:]:collection.objects.link(ob)
    for old in ob.users_collection[:]:
        if old!=collection:old.objects.unlink(ob)

def assemble():
    """Build three sibling groups without moving the root or resetting the scene."""
    sc=bpy.context.scene;init_palette()
    if bpy.data.objects.get('Marine'):raise ValueError('A Marine root exists in this file')
    main=bpy.data.collections.new('Marine')
    sc.collection.children.link(main)
    root=empty('Marine');root.empty_display_size=1.
    root['units']='m';root['up']='+Z';root['seaward']='+Y'
    root['hk1980_easting']=834653.67;root['hk1980_northing']=816465.22
    root['hq_base_mPD']=4.10;root['still_water_mPD']=1.40
    root['geo_placement_rotation_z_deg']=-22.578291
    root['attribution']=pier.source
    root['status']='Local assembly model. Apply the placement transform to this root once.'
    _attach(root,main)
    state={'root':root,'main':main}
    for key in ['Pier','Ferry','Water']:
        name='Marine_'+key;collection=bpy.data.collections.new(name)
        main.children.link(collection)
        group=empty(name);group.parent=root;group.empty_display_size=.5
        group['group_role']=key;_attach(group,collection)
        state[key]=group;state[key+'Collection']=collection
    def gather(before,key):
        fresh=[ob for ob in sc.objects if ob.as_pointer() not in before]
        for ob in fresh:
            if ob.parent is None:ob.parent=state[key]
            _attach(ob,state[key+'Collection'])
        bpy.context.view_layer.update()
        log(key,len(fresh),'new objects')
    def snapshot():return {ob.as_pointer() for ob in sc.objects}
    before=snapshot()
    prop,poly,angle=pier.base()
    pier.kiosks();pier.gates();berth.substructure()
    state['Pier']['building_csuid']=prop['csuid']
    state['Pier']['base_mPD']=prop['base'];state['Pier']['roof_mPD']=prop['top']
    state['Pier']['outline_local_m']=[round(v,6) for pt in poly for v in pt]
    gather(before,'Pier')
    before=snapshot()
    launch=ferry.alongside();state['launch']=launch
    gather(before,'Ferry')
    before=snapshot()
    state['bridges']=[berth.brow(launch,level) for level in [1,2]]
    berth.moorings(launch)
    gather(before,'Pier')
    before=snapshot()
    state['sea']=berth.water()
    gather(before,'Water')
    # Remove Blender's dotted auto-suffix, which Three.js sanitizes on load.
    import re
    for obj in sorted(state['main'].all_objects,key=lambda x:x.name):
        name=re.sub(r'[^a-zA-Z0-9_-]','_',obj.name)
        if name!=obj.name:
            while bpy.data.objects.get(name):name='M_'+name
            obj.name=name
    sc.frame_set(1);bpy.context.view_layer.update()
    return state

def _mesh_triangles(m):
    return len(m.loops)-len(m.polygons)*2

def _mesh_summary(obs):
    meshes=[o for o in obs if o.type=='MESH']
    unique={o.data.as_pointer():o.data for o in meshes}
    mats={m.name for o in meshes for m in o.data.materials if m}
    return dict(objects=len(obs),mesh_nodes=len(meshes),unique_meshes=len(unique),
                linked_reuses=len(meshes)-len(unique),source_triangles_instances=sum(_mesh_triangles(o.data) for o in meshes),
                source_triangles_unique=sum(_mesh_triangles(m) for m in unique.values()),
                materials=len(mats),control_objects=sum(bool(o.get('use')) for o in obs))

def _glb_summary(file):
    with file.open('rb') as fp:
        magic,version,length,n,kind=struct.unpack('<4sIIII',fp.read(20))
        assert magic==b'glTF' and version==2 and length==file.stat().st_size
        gl=json.loads(fp.read(n))
    nodes=gl['nodes'];meshes=gl['meshes'];acc=gl['accessors']
    triangles=[sum(acc[p['indices']]['count']//3 for p in mesh['primitives'] if p.get('mode',4)==4) for mesh in meshes]
    assert not any('uri' in img for img in gl.get('images',[]))
    return {'size_bytes':length,'nodes':len(nodes),'mesh_nodes':sum('mesh' in o for o in nodes),
        'unique_meshes':len(meshes),'images':len(gl.get('images',[])),'materials':len(gl.get('materials',[])),
        'triangles_unique':sum(triangles),'triangles_instances':sum(triangles[o['mesh']] for o in nodes if 'mesh' in o),
        'root_nodes':[nodes[i]['name'] for i in gl['scenes'][0]['nodes']]}

def _validation(state):
    scene=bpy.context.scene;root=state['root'];sea=state['sea']
    obs=list(state['main'].all_objects)
    roots=[o.name for o in obs if o.parent is None]
    assert roots==['Marine'],roots
    used=set()
    for ob in obs:
        assert len(ob.users_collection)==1,ob.name
        if ob.type=='MESH':
            assert len(ob.data.polygons)>0,ob.name
            if ob.data.as_pointer() not in used:
                co=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',co)
                if not np.isfinite(co).all():raise ValueError('Non-finite coordinates '+ob.name)
                used.add(ob.data.as_pointer())
        if ob!=root and ob.users_collection[0]==state['main']:raise ValueError('Unexpected object '+ob.name)
    manifest={'blender':bpy.app.version_string,'units':'m','frame_rate':scene.render.fps,
        'groups':{key:_mesh_summary(list(state[key+'Collection'].all_objects)) for key in ['Pier','Ferry','Water']},
        'editable':_mesh_summary(obs),'root':root.name,'placement_epsg2326_m':[834653.67,816465.22,4.1],
        'placement_z_deg':-22.578291,'seaward_local':'+Y','bed_rectangle_xy_m':list(berth.BOUNDS),
        'water_z_m':WATER_Z,'shore_fade_m':berth.PERIMETER,'mooring_local_xyz_m':[MOOR_X,MOOR_Y,WATER_Z],
        'water_shapes_animated':len(sea.data.shape_keys.key_blocks)-1,
        'profiles':'The plan and principal elevations are measured. Rooms, gangways, openings, tide and handrails are authored. No engineering or navigation use.'}
    controls={}
    for ob in obs:
        kind=ob.get('use')
        if kind:controls.setdefault(kind,[]).append(ob.name)
    manifest['controls']={k:len(v) for k,v in sorted(controls.items())}
    assert len(controls['buy_ticket'])==4 and len(controls['gate'])==14 and len(controls['boarding_door'])==4
    # Check evaluated, rather than nominal, edges at several non-periodic frames.
    edge_drift=0.;heel_error=0.;samples=[]
    for f in [1,27,114,297,546,720]:
        scene.frame_set(f);bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get();o=sea.evaluated_get(dg)
        v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
        v=v.reshape((-1,3))
        assert np.all(np.isfinite(v))
        edge=((v[:,0]==-41)|(v[:,0]==41)|(v[:,1]==-39)|(v[:,1]==135))
        drift=float(np.abs(v[edge,2]).max());edge_drift=max(edge_drift,drift)
        samples.append([f,round(float(v[:,2].min()),5),round(float(v[:,2].max()),5)])
        hull=state['launch'].evaluated_get(dg)
        for i,bridge in enumerate(state['bridges']):
            bro=bridge.evaluated_get(dg)
            pt=bro.matrix_world@V((bridge['neutral_length_m'],0.,0.))
            target=hull.matrix_world@V((-.0-(4.045 if i==0 else 4.015)+.057,0.,(.89 if i==0 else 3.42)+.062))
            heel_error=max(heel_error,math.hypot(pt.x-target.x,pt.z-target.z))
    assert edge_drift<.0001,edge_drift
    assert heel_error<.001,heel_error
    assert not np.allclose(np.array(samples)[:,1],0.)
    manifest['water_samples_frame_min_max_delta_m']=samples
    manifest['edge_drift_mm']=round(1000.*edge_drift,4)
    manifest['max_bridge_horizontal_vertical_error_mm']=round(heel_error*1000,4)
    manifest['sampled_liquids']='Kinematic wave field, not a hydrodynamics simulation.'
    manifest['readout']='Source counts precede Blender modifiers. GLB counts use the exported primitive index buffers.'
    scene.frame_set(1);bpy.context.view_layer.update()
    return manifest

def triangulate(mesh):
    if not any(len(p.vertices)>4 for p in mesh.polygons):return
    tmp=bmesh.new();tmp.from_mesh(mesh)
    bmesh.ops.triangulate(tmp,faces=[p for p in tmp.faces if len(p.verts)>4],ngon_method='EAR_CLIP')
    tmp.to_mesh(mesh);tmp.free();mesh.update()

def export_glb(state,path):
    """Make a separate static mesh export after saving the editable native scene."""
    sc=bpy.context.scene
    sc.frame_set(1);bpy.context.view_layer.update()
    sea=state['sea'];tiny=berth.water(static=True)
    tiny.parent=state['Water'];_attach(tiny,state['WaterCollection'])
    for ob in sc.objects:ob.select_set(False)
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    baked={};triangulated=set()
    for obj in list(state['main'].all_objects):
        if obj==sea:continue
        if obj.type=='MESH' and obj.modifiers:
            token=obj.data.as_pointer()
            if token not in baked:
                baked[token]=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),
                    depsgraph=dg,preserve_all_data_layers=True)
            obj.modifiers.clear();obj.data=baked[token]
        if obj.type=='MESH' and obj.data.as_pointer() not in triangulated:
            triangulated.add(obj.data.as_pointer())
            triangulate(obj.data)
        obj.select_set(True)
    bpy.context.view_layer.objects.active=state['root']
    bpy.context.view_layer.update()
    flags=dict(filepath=str(path),export_format='GLB',use_selection=True,export_yup=True,
        export_extras=True,export_animations=False,export_skins=False,export_morph=False,
        export_current_frame=True,export_apply=False,export_texcoords=True,export_normals=True,
        export_tangents=True,export_materials='EXPORT',export_cameras=False,export_lights=False,
        export_image_format='AUTO',export_copyright=pier.source+' '+ferry.SOURCE)
    result=bpy.ops.export_scene.gltf(**flags)
    assert 'FINISHED' in result
    return _glb_summary(path)

def export_web(path):
    """Reopen the native assembly, remove water, retain all gameplay pivots."""
    import marine_points as points
    bpy.ops.wm.open_mainfile(filepath=str(HERE/'Marine.blend'),load_ui=False)
    scene=bpy.context.scene
    names=bpy.data.objects
    state={'main':bpy.data.collections['Marine'],'root':names['Marine'],'Pier':names['Marine_Pier'],
           'launch':names['Tideway_Ferry'],'bridges':[names['P7_D1_Brow_Hinge'],names['P7_D2_Brow_Hinge']]}
    launch=state['launch'];launch.animation_data_clear()
    launch.location=(MOOR_X,MOOR_Y,WATER_Z);launch.rotation_euler=(0.,0.,0.)
    for b in state['bridges']:
        b.animation_data_clear();b.scale=(1.,1.,1.);b.rotation_euler=(0.,radians(b['neutral_slope_deg']),0.)
    for ob in scene.objects:
        if ob.get('use')=='gate':
            ob['opening']=0.
            for c in ob.children:
                if 'swing_deg' in c.keys():
                    c.animation_data_clear();c.rotation_euler.z=0.
        ob.select_set(False)
    scene.frame_set(1);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    points.collect(state)
    done=set()
    for obj in list(state['main'].all_objects):
        if obj.users_collection[0].name=='Marine_Water':continue
        if obj.type=='MESH':
            if any(mod.type=='HOOK' for mod in obj.modifiers):
                mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg,preserve_all_data_layers=True)
                obj.modifiers.clear();obj.data=mesh
            else:obj.modifiers.clear()
            if obj.data.as_pointer() not in done:
                triangulate(obj.data);done.add(obj.data.as_pointer())
        obj.select_set(True)
    bpy.context.view_layer.objects.active=state['root']
    bpy.context.view_layer.update()
    result=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
        export_extras=True,export_yup=True,export_animations=False,export_skins=False,export_morph=False,
        export_current_frame=True,export_apply=False,export_texcoords=True,export_normals=True,
        export_tangents=True,export_materials='EXPORT',export_cameras=False,export_lights=False,
        export_image_format='AUTO',export_copyright=pier.source+' '+ferry.SOURCE)
    assert 'FINISHED' in result
    return _glb_summary(path)



def main():
    start=time.perf_counter()
    clean();sc=bpy.context.scene
    sc.name='Central | Pier 7';sc.frame_start=1;sc.frame_end=720;sc.render.fps=24
    sc.render.fps_base=1.
    bpy.context.preferences.filepaths.save_version=0
    log('Creating objects in Blender',bpy.app.version_string)
    state=assemble()
    log('Sampling native motion and graph')
    report=_validation(state)
    for m in bpy.data.images:
        if m.source=='FILE' and not m.packed_file:m.pack()
    for font in bpy.data.fonts:
        if font.filepath and font.filepath!='<builtin>' and not font.packed_file:
            try:font.pack()
            except RuntimeError:pass
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    bpy.ops.file.pack_all()
    report['packed_images']=sorted(m.name for m in bpy.data.images if m.packed_file)
    report['external_images']=[m.name for m in bpy.data.images if m.source=='FILE' and not m.packed_file]
    assert not report['external_images']
    base=HERE/'Marine.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(base),compress=True)
    report['blend_bytes']=base.stat().st_size
    log('Saved editable file',report['blend_bytes'])
    import pack_glb
    import tempfile
    with tempfile.TemporaryDirectory(dir=HERE,prefix='native_') as folder:
        raw=Path(folder)/'source.glb'
        export_glb(state,raw)
        pack_glb.pack(raw,HERE/'Marine.glb',web=False)
    report['glb']=_glb_summary(HERE/'Marine.glb')
    assert report['glb']['root_nodes']==['Marine'],report['glb']['root_nodes']
    report['web_uncompressed']=export_web(HERE/'Marine_web_raw.glb')
    pack_glb.pack(HERE/'Marine_web_raw.glb',HERE/'Marine_web.glb',web=True)
    report['web']=_glb_summary(HERE/'Marine_web.glb')
    report['seconds']=round(time.perf_counter()-start,3)
    (HERE/'Marine.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    log('Finished',report['seconds'],'seconds',report['glb'])
if __name__=='__main__':main()

