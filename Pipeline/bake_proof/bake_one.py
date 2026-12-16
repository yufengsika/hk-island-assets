import bpy,sys,time,os
bpy.context.preferences.filepaths.use_scripts_auto_execute=False
src,outdir,name=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sc.cycles.use_denoising=False
o=bpy.data.objects[name]
for c in bpy.data.collections: pass
o.hide_set(False); o.hide_viewport=False; o.hide_render=False
for x in bpy.context.view_layer.objects: x.select_set(False)
bpy.context.view_layer.objects.active=o; o.select_set(True)
print("object",o.name,"polys",len(o.data.polygons),"dims",[round(d,1) for d in o.dimensions],"mats",[s.material.name for s in o.material_slots])
t0=time.time()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
print("uv layers",len(o.data.uv_layers),"unwrap",round(time.time()-t0,2),"s")
SZ=1024; res={}
for kind,bt,pf in (("color",'DIFFUSE',{'COLOR'}),("rough",'ROUGHNESS',set()),("normal",'NORMAL',set())):
    img=bpy.data.images.new(f"bake_{kind}",SZ,SZ,float_buffer=False)
    if kind!="color": img.colorspace_settings.name='Non-Color'
    for s in o.material_slots:
        nt=s.material.node_tree; n=nt.nodes.new('ShaderNodeTexImage'); n.image=img; nt.nodes.active=n
    t=time.time()
    kw=dict(type=bt,margin=8,use_clear=True)
    if pf: kw['pass_filter']=pf
    bpy.ops.object.bake(**kw)
    res[kind]=round(time.time()-t,2)
    img.filepath_raw=os.path.join(outdir,f"{kind}.png"); img.file_format='PNG'; img.save()
    print("baked",kind,res[kind],"s")
print("total bake",round(time.time()-t0,1),"s")
