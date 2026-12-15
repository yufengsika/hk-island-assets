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
fmt=R.image_settings;fmt.media_type='IMAGE';fmt.file_format='PNG';fmt.color_depth='16';fmt.compression=22;fmt.quality=97;fmt.color_mode='RGB'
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

cf=-math.atan2(.52385,.8518);pf=math.radians(-22.578291)
def street(u,v,z):return (-85+math.cos(cf)*u-math.sin(cf)*v,-10+math.sin(cf)*u+math.cos(cf)*v,z)
def pier(u,v,z):return (203.67+math.cos(pf)*u-math.sin(pf)*v,215.22+math.sin(pf)*u+math.cos(pf)*v,4.10+z)
positions={
 'harbour':((265,889,169),(-32,-149,161),31,49),
 'north':((306,443,165),(-126,-115,56),28.5,23),
 'ridge':((491,1140,92),(-76,-255,149),45,45),
 'bank':((326,-97,86),(-52,-366,91),37.5,41),
 'district':((277,-37,147),(-99,-131,63),24,31),
 'approach':(street(-39.135,10.472,5.917),street(27.433,10.175,7.521),23.3,303),
 'driver':(street(-31.405,11.692,5.897),street(1.506,11.69,5.55),23.4,391),
 'cross':(street(121.96,43.3,6.233),street(123.,118.02,13.1),23.8,347),
 'east':(street(112.,55.29,6.11),street(155.526,84.771,17.741),24.5,335),
 'return':(street(140.7,169.1,8.17),street(103.,62.11,17.01),23.2,304),
 'marina':(pier(-7.127,-98.165,1.897),pier(4.41,-68.58,5.77),24.,532),
 'hall':(pier(-2.52,-34.615,1.729),pier(1.756,-8.204,2.038),20.,587),
 'deck':(pier(34.11,62.24,5.17),pier(1.,4.33,3.34),27.3,663),
 'board':((490,158,32),(294,35,13),34,654)
}
measures=[]
for ix in sys.argv[1:]:
    t=time.time()
    pos,aim,lens,frame=positions[ix]
    sc.frame_set(frame)
    data=bpy.data.cameras.new(ix)
    cam=bpy.data.objects.new(ix,data);sc.collection.objects.link(cam)
    data.lens=lens;data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.clip_end=8400;data.clip_start=.07
    cam.location=Vector(pos)
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.camera=cam
    name='bk'+ix
    print("TAKE",ix,sc.camera.name,tuple(round(v,3) for v in sc.camera.location),flush=True)
    R.filepath=str((P/(name+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
    elapsed=time.time()-t
    fmt.file_format='JPEG';fmt.quality=97;fmt.color_mode='RGB'
    bpy.data.images['Render Result'].save_render(str((P/(name+'.jpg')).resolve()),scene=sc)
    fmt.file_format='PNG';fmt.color_depth='16';fmt.compression=22
    measures.append(dict(master=src.name,id=ix,engine='Cycles',hardware='CPU',origin=[834450,816250],location=pos,aim=aim,lens_mm=lens,samples=sc.cycles.samples,frame=frame,resolution=[R.resolution_x,R.resolution_y],elapsed_seconds=elapsed,exposure=sc.view_settings.exposure,view=sc.view_settings.view_transform))
    (P/('measures-'+sys.argv[1]+'.json')).write_text(json.dumps(measures,indent=2))
    print("EXPOSED",name,round(elapsed,1),Path(R.filepath).stat().st_size,flush=True)
