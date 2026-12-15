"""Cloud build entry point for CPython 3.13 with bpy 5.2.1. No renderer or display."""
from pathlib import Path
import sys,time,tempfile,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vendor_core import bpy,bmesh,clean,math,np,V,bound
from vendor_points import ITEMS,OUT_PREFIX,write_points,check_table,TRAY_Z,PUSH_Y,STORE_Y,REST_Z,PRESS_M
from cabinet import assemble
from pack_glb import pack
from verify_vending import verify

def set_property(obj,name,value):
    obj[name]=float(value);obj.update_tag()
    bpy.context.view_layer.update()

def check_scene(state,table):
    """Sample the native transform drivers and leave the asset at rest."""
    root=state['root']
    assert root.name=='Vending' and root.parent is None
    objects=list(state['main'].all_objects)
    assert len(objects)==1+len(root.children_recursive)
    assert all(o==root or o.parent is not None for o in objects)
    def pos(o):
        return np.array(o.matrix_world.translation[:],dtype=float)
    for d in table['products']:
        x=ITEMS[d['id']]['x']
        drink=state['drinks'][d['id']]
        button=bpy.data.objects[d['button']['node']]
        np.testing.assert_allclose(pos(button),d['button']['center'],atol=1e-5)
        p=pos(button)
        set_property(button,'press',1.)
        np.testing.assert_allclose(pos(button),p+[0.,PRESS_M,0.],atol=1e-5)
        set_property(button,'press',0.)
        assert sum(o.data==drink.data for o in objects if o.type=='MESH')==10
        for t,q in [(0.,[x,STORE_Y,REST_Z]),(.68,[x,STORE_Y,TRAY_Z]),(1.,[x,PUSH_Y,TRAY_Z])]:
            set_property(drink,'dispense',t)
            np.testing.assert_allclose(pos(drink),q,atol=1e-5)
        set_property(drink,'dispense',0.)
    for key,idx in [('flap',0),('service_door',2)]:
        o=bpy.data.objects[table[key]['node']]
        set_property(o,'opening',1.)
        assert abs(o.rotation_euler[idx]-math.radians(table[key]['open_deg']))<1e-5
        set_property(o,'opening',0.)
    low,high=bound(objects)
    assert low[2]>-.0005 and 1.94<high[2]<1.96 and len(state['drinks'])==3
    assert low[0]>-.665 and high[0]<.665 and low[1]>-.47 and high[1]<.47
    assert not [ob for ob in objects if ob.type not in ['MESH','EMPTY']]
    return dict(nodes=len(objects),lower_m=[round(z,6) for z in low],upper_m=[round(z,6) for z in high],
            drink_shapes=len(state['drinks']),native_drivers=sum(len(ob.animation_data.drivers) for ob in objects if ob.animation_data))

def export_selection(objects,active,raw,target):
    sc=bpy.context.scene
    for o in sc.objects:o.select_set(False)
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=active;bpy.context.view_layer.update()
    result=bpy.ops.export_scene.gltf(filepath=str(raw),export_format='GLB',use_selection=True,
        export_extras=True,export_yup=True,export_animations=False,export_skins=False,export_morph=False,
        export_current_frame=True,export_apply=False,export_texcoords=False,export_normals=True,
        export_tangents=False,export_materials='EXPORT',export_cameras=False,export_lights=False,
        export_image_format='AUTO',export_copyright='HKI Central. Original generic vending unit and packaging. Noto CJK outlines, SIL OFL 1.1.')
    if 'FINISHED' not in result:raise RuntimeError('GLB export failed '+str(target))
    pack(raw,target,web=True)

def finalize_geometry(state):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for ob in list(state['main'].all_objects):
        if ob.type!='MESH' or not ob.modifiers:continue
        mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg,preserve_all_data_layers=True)
        ob.modifiers.clear();ob.data=mesh
    bpy.context.view_layer.update()
    seen=set()
    for ob in list(state['main'].all_objects):
        if ob.type!='MESH' or ob.data.as_pointer() in seen:continue
        mesh=ob.data;seen.add(mesh.as_pointer())
        if not any(len(p.vertices)>4 for p in mesh.polygons):continue
        tmp=bmesh.new();tmp.from_mesh(mesh)
        bmesh.ops.triangulate(tmp,faces=[p for p in tmp.faces if len(p.verts)>4],ngon_method='EAR_CLIP')
        tmp.to_mesh(mesh);tmp.free();mesh.update()

def main():
    start=time.perf_counter()
    clean()
    sc=bpy.context.scene;sc.name='HKI Central | Drink kiosk'
    sc.frame_start=1;sc.frame_end=96;sc.render.fps=24
    bpy.context.preferences.filepaths.save_version=0
    table=write_points(HERE)
    report={'version':bpy.app.version_string,'contract':check_table(table)}
    state=assemble()
    sc.frame_set(1);bpy.context.view_layer.update()
    report['native']=check_scene(state,table)
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    bpy.ops.file.pack_all()
    target=HERE/'Vending.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    report['native']['bytes']=target.stat().st_size
    # Work on export geometry only after preserving native bevels and properties.
    finalize_geometry(state)
    with tempfile.TemporaryDirectory(prefix='vending_',dir=HERE) as folder:
        raw=Path(folder)/'raw.glb'
        export_selection(list(state['main'].all_objects),state['root'],raw,HERE/table['asset'])
        for d in table['products']:
            original=state['drinks'][d['id']]
            prev_name=original.name
            original.name='Vend_StockBase_'+d['id']
            solo=bpy.data.objects.new(prev_name,original.data)
            sc.collection.objects.link(solo)
            for k in ('sku','zh','en','price','ml'):solo[k]=original[k]
            solo['use']='inventory'
            export_selection([solo],solo,raw,HERE/d['standalone'])
            bpy.data.objects.remove(solo,do_unlink=True);original.name=prev_name
    report['web']=verify(HERE)
    report['seconds']=round(time.perf_counter()-start,3)
    (HERE/'Vending.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':main()

