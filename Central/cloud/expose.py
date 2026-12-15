"""Portable scene diagnostic. New cameras never move the model."""
import time, math, json, sys, os
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
home=Path("master")
src=next(home.glob("Central_Master_*.blend"))
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=False)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
R=sc.render;R.use_motion_blur=False;R.use_persistent_data=True
R.resolution_x=int(os.environ.get("WIDTH","960"));R.resolution_y=R.resolution_x*9//16; R.resolution_percentage=100
fmt=R.image_settings;fmt.media_type='IMAGE';fmt.file_format='JPEG';fmt.quality=96;fmt.color_mode='RGB'
for k in dir(sc.view_layers[0]):
    if k.startswith('use_pass_') and k!='use_pass_combined':
        try:setattr(sc.view_layers[0],k,False)
        except:pass
sc.cycles.samples=int(os.environ.get("SPP","5"));sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=4;sc.cycles.glossy_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.sample_clamp_indirect=6.0
sc.cycles.use_animated_seed=False
shots=sorted([(m.frame,m.camera) for m in sc.timeline_markers if m.camera],key=lambda a:a[0])
sc.timeline_markers.clear()
P=Path('site/previews');P.mkdir(exist_ok=True,parents=True)
D=bpy.data.objects
hero=D['Ching / walk']
print('RIG',[o.name for o in hero.children_recursive],flush=True)
print('PANELS',[o.name for o in sc.objects if 'Glass_Swing' in o.name or 'Door_RL' in o.name][:20])
print('WATER',[o.name for o in sc.objects if 'Water' in o.name][:14])
for ix in sys.argv[1:]:
    t=time.time()
    frame=int(ix) if ix.isdigit() else 311
    sc.frame_set(frame)
    sc.camera=[cam for n,cam in shots if n<=frame][-1]
    if not ix.isdigit():
        sc.view_settings.exposure=.79
        data=bpy.data.cameras.new(ix);cam=bpy.data.objects.new(ix,data);sc.collection.objects.link(cam)
        data.lens=53;data.clip_end=6800;data.clip_start=.04
        emit=hero.matrix_world.copy()
        pos=(.87,3.53,1.22);look=(0.,0.,1.001)
        if ix=='face':pos=(.59,1.616,1.603);look=(.0,.0,1.522);data.lens=57
        if ix=='side':pos=(-3.731,1.657,1.139);look=(0,.015,.983);data.lens=41
        if ix=='coat':pos=(.391,-1.41,1.454);look=(.0,-.06,1.208);data.lens=42
        if ix=='body':data.lens=33
        cam.location=emit@Vector(pos)
        cam.rotation_euler=((emit@Vector(look))-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.camera=cam
    name='bk'+ix
    print("TAKE",ix,sc.camera.name,tuple(round(v,3) for v in sc.camera.location),flush=True)
    R.filepath=str((P/(name+'.jpg')).resolve())
    bpy.ops.render.render(write_still=True)
    print("EXPOSED",name,round(time.time()-t,1),Path(R.filepath).stat().st_size,flush=True)
