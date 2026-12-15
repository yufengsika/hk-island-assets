from studio import *
import worker,os
def produce():
    clean()
    rig=worker.build_worker()
    sc=bpy.context.scene
    sc.frame_end=72
    cams=worker.test_cameras(rig)
    sc.frame_set(14)
    poses=[]
    for name,cam in cams.items():
        p=cam.matrix_world.translation.copy()
        focus=p+cam.matrix_world.to_quaternion()@V((0.,0.,-1.))
        poses.append((name,tuple(p),tuple(focus),cam.data.lens))
    for name,p,focus,lens in poses:
        render('Worker_'+name,p,focus,lens,1024,16/9,env='motor' if name!='Lateral' else 'cool',samples=7)
