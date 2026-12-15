from studio import *
import time
clean()
sc=bpy.context.scene
print('Blender version',bpy.app.version_string,'Python',sys.version,flush=True)
print('EEVEE flags:',[s.identifier for s in sc.eevee.bl_rna.properties if not s.identifier.startswith('rna')],flush=True)
sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_percentage=100
sc.render.resolution_x=384
sc.render.resolution_y=216
sc.render.image_settings.file_format='PNG'
if hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=2
def create():
    empty('Keep')
    camdata=bpy.data.cameras.new('Proof')
    cam=bpy.data.objects.new('Proof',camdata)
    sc.collection.objects.link(cam)
    cam.location=(3,-5,2)
    cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.camera=cam
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.82,location=(0,0,.05))
    bpy.context.object.data.materials.append(material('Red'))
    bpy.ops.mesh.primitive_plane_add(size=25,location=(0,0,-.78))
    bpy.context.object.data.materials.append(material('PortGreen'))
    light('Helio','SUN',(-2,-2,4),4,(1,.87,.71))
create()
folder=OUT/'Probe';folder.mkdir(exist_ok=True,parents=True)
for n in range(2):
    sc.render.filepath=str((folder/('EEVEE%02d.png'%n)).resolve())
    start=time.time()
    bpy.ops.render.render(write_still=True)
    print('EEVEE succeeded',n,time.time()-start,flush=True)
(folder/'success.txt').write_text(bpy.app.version_string+'\n')

