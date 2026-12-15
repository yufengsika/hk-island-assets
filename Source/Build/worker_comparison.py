"""Build an editable, single-camera character turn/step reference for the cloud studio.

Call after worker.build_worker. The function reads the original action, makes linked
mesh and skeleton copies with six distinct poses, and places a camera. It does not
render, touch the world or change the source action. Isolate it from scene subjects.
"""
from math import pi
import worker

STEPS=(1,5,10,15,19,23)

def make_comparison(rig,frames=STEPS,origin=(0.,-12.,0.),spacing=1.06,prefix='HK07_Contact'):
    import bpy
    from mathutils import Matrix,Vector
    scene=bpy.context.scene
    old=scene.frame_current
    coll=bpy.data.collections.new(prefix+'_Poses')
    scene.collection.children.link(coll)
    poses=[]
    children=[o for o in rig.children if o.type=='MESH']
    for i,f in enumerate(frames):
        scene.frame_set(int(f))
        x=spacing*(i-.5*(len(frames)-1))
        copy=rig.copy()
        copy.animation_data_clear()
        copy.name=prefix+f'_{int(f):02d}'
        copy.parent=None
        copy['frame_reference']=int(f)
        coll.objects.link(copy)
        # Turn +Y to +X and cancel the forward component of the source root.
        root=rig.pose.bones['Root'].matrix.translation.copy()
        copy.matrix_world=(Matrix.Translation(Vector(origin)+Vector((x,0,0)))@
                           Matrix.Rotation(-.5*pi,4,'Z')@Matrix.Translation(-root))
        for bone in copy.pose.bones:
            bone.matrix_basis=rig.pose.bones[bone.name].matrix_basis.copy()
        for part in children:
            ob=part.copy();ob.name=copy.name+'_'+part.get('asset_role',part.name)
            ob.parent=copy;ob.animation_data_clear()
            for mod in ob.modifiers:
                if mod.type=='ARMATURE':mod.object=copy
            coll.objects.link(ob)
        poses.append(copy)
    scene.frame_set(old)
    data=bpy.data.cameras.new(prefix+'_Camera')
    data.type='ORTHO'
    data.ortho_scale=max(3.85,spacing*len(frames)+.23)
    data.clip_end=10.
    camera=bpy.data.objects.new(data.name,data)
    coll.objects.link(camera)
    eye=Vector(origin)+Vector((0.,-8.0,1.055))
    focus=Vector(origin)+Vector((0.,0.,.913))
    camera.location=eye
    camera.rotation_euler=(focus-eye).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    return camera,poses

