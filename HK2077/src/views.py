"""Render views by ID from a reopened master. Never modify geometry for a camera."""
from pathlib import Path
import bpy, os, sys, math, subprocess, time
from mathutils import Vector
from collections import defaultdict
base=Path(__file__).resolve().parents[1]
scratch=base/'Checks'
def load():
    master=scratch/'HK2077_City_v2.0.blend'
    if not master.exists():master=base/'Models'/master.name
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    cameras={o.name:o for o in sc.objects if o.type=='CAMERA'}
    assert {k[:2] for k in cameras} >= {'%02d'%i for i in range(1,11)}
    print('LOADED',master.name,len(cameras),'cameras',flush=True)
    return sc,cameras
def render(sc,cameras,which,path,w,spp):
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.render.use_persistent_data=True
    sc.render.resolution_x=w;sc.render.resolution_y=w*9//16;sc.render.resolution_percentage=100
    sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=(spp>=16)
    sc.cycles.max_bounces=3 if spp<=4 else 5
    sc.cycles.diffuse_bounces=1 if spp<=4 else 2
    sc.cycles.glossy_bounces=2 if spp<=4 else 3
    sc.cycles.transparent_max_bounces=12
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96
    path.parent.mkdir(parents=True,exist_ok=True)
    sc.camera=cameras[which];sc.render.filepath=str(path)
    start=time.monotonic()
    print('FRAME',which,path.name,w,w*9//16,spp,flush=True)
    bpy.ops.render.render(write_still=True)
    print('SAVED',which,path.stat().st_size,'bytes',round(time.monotonic()-start,2),'s',flush=True)
def sheet(sc,cameras,edition,job,jobs):
    # Registered cameras sorted by site, arranged in four columns without cropping.
    keys=sorted(cameras);names=keys[len(keys)*job//jobs:len(keys)*(job+1)//jobs]
    root=base/'Studies'/edition;root.mkdir(exist_ok=True,parents=True)
    frames=[]
    for key in names:
        path=scratch/'Proofs'/(key+'.jpg')
        render(sc,cameras,key,path,480,4)
        frames.extend(['-label',key,str(path)])
    target=root/('HK2077_Views_'+chr(65+job)+'_v2.0.jpg')
    subprocess.run(['montage','-font','DejaVu-Sans','-pointsize','15','-fill','#99c0c7',
                    '-background','#071216',*frames,'-geometry','+5+8','-tile','4x','-quality','93',str(target)],check=True)
    print('PROOF',target.name,len(names),target.stat().st_size,flush=True)
if __name__=='__main__':
    sc,cams=load()
    if sys.argv[1]=='sheet':
        sheet(sc,cams,sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    else:
        render(sc,cams,sys.argv[1],Path(sys.argv[2]).resolve(),int(sys.argv[3]),int(sys.argv[4]))
