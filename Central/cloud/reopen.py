"""Reopen the portable scene in an independent Blender process and verify the actual camera tracks."""
from pathlib import Path
import bpy, json, time
home=Path("master")
src=next(home.glob("Central_Master_*.blend"))
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=False)
sc=bpy.context.scene
assert sc.unit_settings.scale_length==1.0 and sc.render.fps==24 and sc.frame_end==720
tracks=sorted((m.frame,m.camera) for m in sc.timeline_markers if m.camera)
assert len(tracks)==10,len(tracks)
measure=[]
for i,(a,cam) in enumerate(tracks):
    b=tracks[i+1][0]-1 if i+1<len(tracks) else 720
    sc.frame_set(a);p=cam.matrix_world.translation.copy()
    sc.frame_set(b);q=cam.matrix_world.translation.copy()
    d=round((q-p).length,3)
    assert d>.2,cam.name
    measure.append([cam.name,a,b,d])
    print('TRAVEL',measure[-1])
pack=[i for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file]
print('REOPEN',len(sc.objects),len(bpy.data.meshes),len(bpy.data.images),'external',[i.name for i in pack][:14], 'libraries',len(bpy.data.libraries))
assert len(sc.objects)>100 and len(bpy.data.armatures)>0 and len(bpy.data.libraries)==0
assert not [i for i in pack if i.filepath and not i.packed_file and i.size[0]>0]
(home/src.name.replace('Central_Master','Travel').replace('.blend','.json')).write_text(json.dumps(measure,indent=2,ensure_ascii=False))
