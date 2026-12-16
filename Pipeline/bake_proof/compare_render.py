import bpy,sys,time,os,math
from mathutils import Vector
bpy.context.preferences.filepaths.use_scripts_auto_execute=False
src,outdir,name=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_denoising=False
sc.render.resolution_x=640; sc.render.resolution_y=960; sc.render.resolution_percentage=100
o=bpy.data.objects[name]
o.hide_set(False); o.hide_viewport=False
# 只渲染目标
for x in sc.objects: x.hide_render=(x is not o)
bb=[o.matrix_world@Vector(c) for c in o.bound_box]
lo=Vector((min(v.x for v in bb),min(v.y for v in bb),min(v.z for v in bb))); hi=Vector((max(v.x for v in bb),max(v.y for v in bb),max(v.z for v in bb)))
ctr=(lo+hi)/2; H=hi.z-lo.z
# 地面
bpy.ops.mesh.primitive_plane_add(size=900,location=(ctr.x,ctr.y,lo.z-0.05)); g=bpy.context.object
gm=bpy.data.materials.new("gnd"); gm.use_nodes=True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.18,0.19,0.2,1); g.data.materials.append(gm)
# 太阳
sun=bpy.data.lights.new("sun",'SUN'); sun.energy=4.0; so=bpy.data.objects.new("sun",sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(50),0,math.radians(35))
# 天空
w=bpy.data.worlds.new("w"); w.use_nodes=True; bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.55,0.68,0.85,1); bg.inputs[1].default_value=0.9; sc.world=w
# 相机
cam=bpy.data.cameras.new("c"); cam.lens=50; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
d=H*1.75; co.location=ctr+Vector((d*0.75,-d*0.75,H*0.05))
look=Vector((ctr.x,ctr.y,lo.z+H*0.5))-co.location; co.rotation_euler=look.to_track_quat('-Z','Y').to_euler()
def render(tag):
    sc.render.filepath=os.path.join(outdir,f"cmp_{tag}.png"); t=time.time(); bpy.ops.render.render(write_still=True); print("render",tag,round(time.time()-t,1),"s")
# 1) 原版（程序材质）
render("original")
# 2) 当前游戏里的样子：每种材质只保留基础色（导出 GLB 时会剩下的）
orig=[s.material for s in o.material_slots]
flat=[]
for m in orig:
    p=[n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'][0]
    col=tuple(p.inputs['Base Color'].default_value); rough=p.inputs['Roughness'].default_value
    fm=bpy.data.materials.new("flat_"+m.name); fm.use_nodes=True; fp=fm.node_tree.nodes["Principled BSDF"]
    fp.inputs['Base Color'].default_value=col; fp.inputs['Roughness'].default_value=rough; flat.append(fm)
for i,s in enumerate(o.material_slots): s.material=flat[i]
render("flat")
for i,s in enumerate(o.material_slots): s.material=orig[i]
# 3) 烘焙 → 贴图材质
bpy.context.view_layer.objects.active=o
for x in sc.objects: x.select_set(False)
o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0.02); bpy.ops.object.mode_set(mode='OBJECT')
SZ=1024; imgs={}
sc.cycles.samples=8
for kind,bt,pf in (("color",'DIFFUSE',{'COLOR'}),("rough",'ROUGHNESS',set()),("normal",'NORMAL',set())):
    img=bpy.data.images.new("b_"+kind,SZ,SZ)
    if kind!="color": img.colorspace_settings.name='Non-Color'
    for m in orig:
        n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=img; m.node_tree.nodes.active=n
    kw=dict(type=bt,margin=8,use_clear=True)
    if pf: kw['pass_filter']=pf
    bpy.ops.object.bake(**kw); imgs[kind]=img
bm=bpy.data.materials.new("baked"); bm.use_nodes=True; nt=bm.node_tree; p=nt.nodes["Principled BSDF"]
def tex(img): n=nt.nodes.new('ShaderNodeTexImage'); n.image=img; return n
c=tex(imgs['color']); r=tex(imgs['rough']); nn=tex(imgs['normal']); nm=nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(c.outputs['Color'],p.inputs['Base Color']); nt.links.new(r.outputs['Color'],p.inputs['Roughness'])
nt.links.new(nn.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],p.inputs['Normal'])
for s in o.material_slots: s.material=bm
sc.cycles.samples=24
render("baked")
