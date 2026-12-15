"""Build and validate from the data on the remote worker. No UI, no asset substitution."""
from pathlib import Path
import native, json, sys, hashlib, gc, bpy
import assembly,probe,glb,inventory,time
ROOT=native.ROOT
path=ROOT/'Checks';path.mkdir(exist_ok=True)
def run():
    start=time.monotonic()
    s=assembly.create()
    sc,cams=native.native(s)
    report=probe.inspect(sc,cams)
    (path/'HK2077_Trace_v2.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
    master=path/'HK2077_City_v2.0.blend'
    native.save(sc,master)
    # Complementary geometry sets use identical world origins. Only the new sites
    # file carries the camera rig. Every object belongs to exactly one set.
    is_site=lambda name:name.startswith(('HK.','WK.','VH.'))
    glbs={'Setting':glb.build(s,path/'HK2077_Setting_v2.0.glb',lambda name:not is_site(name),False),
          'Districts':glb.build(s,path/'HK2077_Districts_v2.0.glb',is_site)}
    counts={key:sum(x[key] for x in glbs.values()) for key in ('groups','triangles','cameras','vertices')}
    counts['files']=glbs
    (path/'HK2077_Parts_v2.0.json').write_text(json.dumps(counts,indent=2))
    geo=inventory.survey(s)
    del s
    gc.collect()
    verify(master,counts)
    inventory.write(bpy.context.scene,counts,report,geo,time.monotonic()-start)
def verify(master,counts):
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    objects=[o for o in sc.objects if o.type=='MESH']
    views=[o for o in sc.objects if o.type=='CAMERA']
    faces=sum(len(o.data.loops)-2*len(o.data.polygons) for o in objects)
    print('REOPEN',bpy.app.version_string,'loaded',len(objects),'parts',faces,'triangles',len(views),'cameras',flush=True)
    assert not bpy.data.libraries and not bpy.data.images.get('missing')
    assert len(objects)==counts['groups']
    assert len(views)==counts['cameras']
    assert faces==counts['triangles'],[faces,counts['triangles']]
    assert set('%02d'%i for i in range(1,11))<=set(o.name[:2] for o in views)
    print('VERIFY native and GLB counts agree',flush=True)
if __name__=='__main__':run()
