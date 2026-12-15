"""HKI boarding and arrival shots. Bake in Blender through perform(2) or perform(4).

Coordinates are relative to the vehicle's rigid root, X forward, Z up, metres.
All timings use actual frame numbers 1..72 at 24 frames per second.
The kinematic solver is intentionally independent of Blender for quick QA.
"""
from math import radians as rad, pi, cos, sin, sqrt
from functools import lru_cache
import numpy as np
import worker as w
from worker import v,unit,norm,affine,apply,fx,fy,fz,segment,BONES,SIDES

HINGE=v(.909,-.806,.748)
HANDLE=v(.04,-.858,.801)
INNER=v(.312,-.687,.712)
SEATED=v(-.144,-.401,.552)
EYE_2=((-2.4,-4.6,1.38),(0,-.99,.93),42.)
EYE_4=((-1.6,-5.05,1.39),(-.16,-.82,.91),39.)
Z=v(0,0,1)

def _mix(a,b,t):return a+(b-a)*t
def _step(t,a,b):return segment(t,a,b)

@lru_cache(maxsize=128)
def _prepare(ctrl):
    a=np.asarray(ctrl,dtype=np.float64);x=a[:,0];y=a[:,1:]
    p=np.diff(y,axis=0)/np.diff(x)[:,None]
    m=np.zeros_like(y)
    ab=p[1:]*p[:-1]
    m[1:-1]=np.where(ab>0.,2*ab/np.where(np.abs(p[1:]+p[:-1])<1e-13,1.,p[1:]+p[:-1]),0.)
    return x,y,m

def _track(t,ctrl):
    x,y,m=_prepare(ctrl)
    if t<=x[0]:return y[0].copy()
    if t>=x[-1]:return y[-1].copy()
    i=np.searchsorted(x,t,side='right')-1
    span=x[i+1]-x[i];u=(t-x[i])/span
    return _mix(y[i],y[i+1],u*u*(3-2*u))+span*u*(1-u)*((1-u)*m[i]-u*m[i+1])

def travel(shot,frame):
    """A 1.50 m final brake, with continuous deceleration to standstill."""
    if shot==2:return 0.
    u=min(1.,max(0.,(frame-1.)/15.))
    return -1.5*(1-u)**2.4

def phase(shot,frame):
    if shot==2:return frame
    if shot!=4:raise ValueError('Expected shot 2 or 4')
    return float(_track(frame,((1,72),(6,70),(12,62),(21,51),(29,44),(37,37),(48,29),(56,23),(61,22),(72,22)))[0])

def door_angle(shot,frame):
    t=phase(shot,frame)
    amount=_track(t,((1,0),(6,0),(8,3),(14,30),(20,56),(23,60.5),
                      (31,61.5),(37,58.4),(42,49.2),(48,37),(56,17),(61,3.7),(63,0),(72,0)))
    extra=0. if shot==2 else 3.4*_step(frame,51,64)-1.1*_step(frame,65,72)
    return rad(float(amount[0])+extra)

def door_point(q,angle):
    return HINGE+fz(angle)@(np.asarray(q)-HINGE)

def _angles(yaw,pitch=0.,bank=0.):
    return fz(rad(yaw))@fy(rad(bank))@fx(rad(-pitch))

# The driver steps back as the leading handle sweeps away from the body,
# lowers the shoulders, sends the left boot over the sill and settles on the
# outer seat bolster before lifting the right boot from the kerb.
_HIPS=(
(1,-.197,-1.229,.919,-13),(6,-.174,-1.235,.894,-15),
(10,-.169,-1.352,.881,-17),(15,-.132,-1.616,.879,-23),
(19,-.039,-1.705,.907,-32),(23,.034,-1.627,.9,-41),
(27,.059,-1.481,.851,-49),(31,.121,-1.282,.771,-57),
(35,.096,-1.021,.652,-67),(38,.066,-.757,.606,-77),
(41,.027,-.575,.58,-84),(45,-.034,-.474,.562,-88),
(50,-.097,-.412,.551,-90),(57,-.144,-.407,.549,-90),
(64,-.144,-.401,.552,-90),(72,-.144,-.401,.552,-90))
# Anatomical angles in degrees. Positive pitch leans forward. Negative bank
# leads into the cabin over the left hip, clearing the upper door reveal.
_TRUNK=(
(1,-14,5,2,-8,7,-6),(6,-13,15,8,-2,27,-7),
(12,-15,13,6,-4,21,-6),(19,-25,11,4,-8,21,-7),
(23,-42,12,3,-18,22,-7),(27,-55,18,-4,-37,26,-9),
(31,-67,22,-17,-54,28,-11),(35,-73,20,-26,-59,37,-18),
(38,-78,9,-27,-68,36,-17),(41,-81,4,-17,-78,24,-9),
(45,-85,4,-9,-85,19,-2),(49,-92,7,-6,-92,13,1),
(54,-95,8,-3,-101,8,1),(60,-93,4,6,-93,3,1),
(66,-90,-3,0,-88,0,0),(72,-90,-4,0,-90,-1,0))
# Each control is frame, ankle XYZ, foot yaw and pitch. Static spans hold the
# planted boot in car space. During the braking shot any planted boot is inside.
_LEFT=(
(1,-.304,-1.138,.095,-5,0),(9,-.304,-1.138,.095,-5,0),
(12,-.286,-1.246,.149,-11,-12),(15,-.219,-1.495,.118,-17,-3),
(18,-.178,-1.586,.095,-24,0),(23,-.178,-1.586,.095,-24,0),
(26,-.062,-1.429,.196,-28,-8),(30,.154,-.997,.388,-38,6),
(34,.246,-.511,.351,-54,7),(38,.326,-.295,.308,-72,4),
(44,.426,-.267,.311,-87,5),(51,.467,-.275,.314,-88,5),(72,.467,-.275,.314,-88,5))
_RIGHT=(
(1,-.038,-1.294,.095,-18,0),(6,-.038,-1.294,.095,-18,0),
(10,.012,-1.557,.162,-27,-12),(13,.037,-1.764,.095,-32,0),
(20,.037,-1.764,.095,-32,0),(23,.129,-1.643,.159,-47,-7),
(27,.245,-1.43,.095,-57,0),(37,.245,-1.43,.095,-57,0),
(41,.245,-1.328,.191,-69,-7),(45,.275,-1.099,.334,-74,6),
(49,.351,-.83,.372,-79,5),(54,.393,-.596,.331,-84,8),
(60,.453,-.514,.317,-87,7),(72,.453,-.514,.317,-87,7))

def _legs(shot,frame,t,s):
    foot=_track(t,_RIGHT if s>0 else _LEFT)
    if shot==4 and frame>58:
        if s<0:foot=_mix(foot,v5(-.376,-1.532,.095,-49,0),_step(frame,58,68))
        if s<0:foot[2]+=.075*sin(pi*_step(frame,58,68))
    return foot
def v5(*q):return np.array(q,dtype=float)

def _hands(shot,frame,t,angle,s,hip,torso):
    if s<0:
        target=_track(t,((1,-.455,-1.17,.79),(8,-.443,-1.197,.761),
                     (15,-.383,-1.52,.794),(19,-.297,-1.603,.819),
                     (24,-.144,-1.333,.894),(28,.113,-1.051,.955),
                     (31,.214,-.72,.999),(34,.125,-.427,.942),
                     (38,.139,-.146,.854),(41,.181,-.094,.841),
                     (44,.227,-.109,.873),(48,.343,-.267,1.006),
                     (62,.343,-.264,1.002),(72,.334,-.257,.989)))
        if shot==4:target=_mix(target,v(-.387,-1.423,.802),_step(frame,56,70))
        return target,0.
    # The right hand keeps a door-local grip. It slips around the trailing
    # edge rather than travelling through the door when changing sides.
    local=_track(t,((1,-.079,-1.09,.857),(5,.04,-.89,.803),(17,.04,-.89,.803),
                     (19,-.042,-.925,.812),(21,-.176,-.883,.82),
                     (23,-.202,-.774,.813),(25,-.156,-.661,.785),
                     (29,.061,-.66,.744),(33,.192,-.657,.708),
                     (39,.307,-.662,.681),(44,.312,-.663,.702),
                     (51,.312,-.665,.712),(61,.312,-.665,.712),(72,.312,-.665,.712)))
    grip=door_point(local,angle)
    wheel=v(.321,-.571,.985)
    grip=_mix(grip,wheel,_step(t,61,70))
    if shot==4:
        grip=_mix(grip,v(.09,-1.838,.797),_step(frame,58,69))
    return grip,1.-_step(t,16,24)

def _chain(anchor,target,pole,l1,l2):
    d=target-anchor
    f=unit(d);length=max(abs(l1-l2)+1e-5,min(norm(d),l1+l2-.00026))
    side=unit(pole-f*(pole@f))
    if norm(side)<1.e-6:side=unit(np.cross(f,v(.201,.713,.116)))
    along=(l1*l1-l2*l2+length*length)/(2.*length)
    rise=sqrt(max(0.,l1*l1-along*along))
    return anchor+along*f+rise*side,anchor+f*length,norm(d)-length

def _turn(rest,goal,frame):
    """Carry the existing twist into the target direction."""
    a=frame@unit(rest);b=unit(goal)
    if float(a@b)<-.999999:
        ax=unit(np.cross(a,v(.57,.31,.77)))
        return (2.*np.outer(ax,ax)-np.eye(3))@frame
    return w.fromto(a,b)@frame

def solve(shot,frame):
    t=phase(shot,frame);a=door_angle(shot,frame)
    pose=_track(t,_HIPS);body=_track(t,_TRUNK)
    if shot==4:
        u=_step(frame,57,71)
        pose=_mix(pose,np.array([-.174,-1.645,.909,-49]),u)
        body=_mix(body,np.array([-46.,5.,0.,-60.,1.,0.]),u)
    hip=pose[:3];yaw=pose[3]
    cy,lean,bank,hy,hl,hb=body
    # Small breath, restrained head checks on arrival.
    if shot==4:
        hy-=13.*_step(frame,2,8)*(1.-_step(frame,9,15))
        lean+=2.88*_step(frame,5,11)*(1.-_step(frame,12,16))
    D={'Root':w.shift(v(hip[0],hip[1],0.))}
    hipR=_angles(yaw,lean*.31,bank*.37)
    D['Pelvis']=affine(hipR,v(0,0,w.H),hip)
    def carry(name,R):
        parent,h,tail=BONES[name]
        D[name]=affine(R,h,apply(D[parent],h))
    spine=_angles(.36*yaw+.64*cy,lean*.864,bank*.741)
    chest=_angles(cy,lean,bank)
    carry('Lumbar',spine)
    carry('Chest',chest)
    carry('Neck',_angles(.575*cy+.425*hy,.637*lean+.363*hl,.61*bank+.39*hb))
    carry('Head',_angles(hy,hl,hb))
    info={'phase':t,'hip':hip,'angle':a,'x':travel(shot,frame)}
    for s,suf in SIDES:
        # Solve boot plants, then map both links to the continuous knee pole.
        z=_legs(shot,frame,t,s)
        b=apply(D['Pelvis'],BONES['Thigh'+suf][1])
        h0,k0=BONES['Thigh'+suf][1:];a0=BONES['Shin'+suf][2]
        facing=fz(rad(.41*yaw+.59*z[3]))
        pole=facing@v(.102*s,1.,0.)
        if s<0:pole[1]+=.22*_step(t,30,39)*(1.-_step(t,42,49))
        knee,ankle,slip=_chain(b,z[:3],pole,norm(k0-h0),norm(a0-k0))
        D['Thigh'+suf]=affine(_turn(k0-h0,knee-b,facing),h0,b)
        D['Shin'+suf]=affine(_turn(a0-k0,ankle-knee,facing),k0,knee)
        D['Foot'+suf]=affine(fz(rad(z[3]))@fx(rad(z[4])),a0,ankle)
        D['Ball'+suf]=D['Foot'+suf].copy()
        info['slip'+suf]=slip;info['ankle'+suf]=ankle;info['knee'+suf]=knee
        # Rotate rather than stretch the clavicle at the end of a reach.
        target,handle=_hands(shot,frame,t,a,s,hip,chest)
        clav0,arm0=BONES['Clavicle'+suf][1:]
        e0=BONES['UpperArm'+suf][2];wr0=BONES['Forearm'+suf][2]
        shoulder0=apply(D['Chest'],arm0);socket=apply(D['Chest'],clav0)
        along=unit(target-socket)
        mix=.043+.44*_step(norm(target-shoulder0),.539,.779)
        clR=_turn(arm0-clav0,_mix(unit(shoulder0-socket),along,mix),chest)
        carry('Clavicle'+suf,clR)
        shoulder=apply(D['Clavicle'+suf],arm0)
        grip0=v(.271*s,.08,.752)
        delta=grip0-wr0
        pointing=unit(target-shoulder)
        near=fz(a-pi/2.)@fy(.103)
        twist=fz(rad(cy))
        handbase=_turn(delta,pointing,twist)
        if handle>0.:
            # Orient the palm into the pull, using a smooth shortest twist.
            newrot=_turn(delta,pointing,near)
            along=unit(pointing)
            n1=unit(np.cross(along,handbase[:,0]))
            n2=unit(np.cross(along,newrot[:,0]))
            theta=math_atan(along@np.cross(n1,n2),n1@n2)*handle
            K=np.array([[0.,-along[2],along[1]],[along[2],0.,-along[0]],[-along[1],along[0],0.]])
            handbase=(np.eye(3)+sin(theta)*K+(1.-cos(theta))*K@K)@handbase
        wrist=target-handbase@delta
        epole=fz(rad(cy))@v(.511*s,-.796,-.719)
        if s<0:
            epole=_mix(epole,v(-.133,-.493,-.97),_step(t,21,31)*(1.-_step(t,32,47)))
        else:
            epole=_mix(epole,v(-.88,.15,-.91),_step(t,41,52))
        elbow,end,stretch=_chain(shoulder,wrist,epole,norm(e0-arm0),norm(wr0-e0))
        D['UpperArm'+suf]=affine(_turn(e0-arm0,elbow-shoulder,twist),arm0,shoulder)
        D['Forearm'+suf]=affine(_turn(wr0-e0,end-elbow,twist),e0,elbow)
        D['Hand'+suf]=affine(handbase,wr0,end)
        info['elongation'+suf]=stretch;info['shoulder'+suf]=shoulder
        info['grip'+suf]=apply(D['Hand'+suf],grip0)
        info['elbow'+suf]=elbow;info['target'+suf]=target
    info['visor']=apply(D['Head'],v(0,.124,1.826))
    info['head']=apply(D['Head'],v(0,.035,1.665))
    return D,info
from math import atan2 as math_atan


def _linear(ob):
    """Blender 4.x action curves and Blender 5.x channel bags."""
    if not ob.animation_data or not ob.animation_data.action:return
    action=ob.animation_data.action
    curves=[curve for layer in getattr(action,'layers',()) for strip in layer.strips
            for bag in getattr(strip,'channelbags',()) for curve in bag.fcurves]
    if not curves:curves=list(getattr(action,'fcurves',()))
    for curve in curves:
        for key in curve.keyframe_points:key.interpolation='LINEAR'

def _bag_delta(vertices,angle=-.744):
    """Slide the pouch from the small of the back to the outer hip.

    Input and displacement are rest-space coordinates in metres. Upper strap
    and shoulder webbing keep their existing skin weights and fixed positions.
    """
    v0=np.asarray(vertices,dtype=np.float64)
    w=np.clip((1.186-v0[:,2])/.147,0.,1.)[:,None]
    w=w*w*(3.-2.*w)
    side=1. if float(np.mean(v0[v0[:,2]<.99,0]))>0 else -1.
    return (v0@fz(-side*angle).T+v(side*.038,.008,.046)-v0)*w

def _bag_load(shot,frame):
    if shot==3:return 1.
    return _step(phase(shot,frame),24.,35.)

def _bag_slide(rig,shot):
    bag=next((o for o in rig.children if 'Crossbody' in o.name and o.type=='MESH'),None)
    if bag is None:return
    a=np.empty(len(bag.data.vertices)*3,dtype=np.float32)
    bag.data.vertices.foreach_get('co',a)
    a=a.reshape((-1,3))
    if bag.data.shape_keys is None:bag.shape_key_add(name='Worn_crossbody',from_mix=False)
    key=bag.shape_key_add(name='Driver_pouch_side',from_mix=False)
    key.data.foreach_set('co',np.ascontiguousarray(a+_bag_delta(a),dtype=np.float32).ravel())
    if shot==3:
        key.value=1.
        return
    for f in range(1,73):
        key.value=_bag_load(shot,f)
        key.keyframe_insert(data_path='value',frame=f)
    _linear(bag.data.shape_keys)

def _bake(rig,shot,solver=None):
    import bpy
    from mathutils import Matrix
    refs={bone.name:bone.matrix_local.copy() for bone in rig.data.bones}
    inv={name:mat.inverted() for name,mat in refs.items()}
    solver=solver or solve
    action=bpy.data.actions.new({2:'HKI_02_DriverBoards',3:'HKI_03_PullAway',4:'HKI_04_DriverExits'}[shot])
    rig.animation_data_create().action=action
    prev={}
    for frame in range(1,73):
        pose,info=solver(shot,frame)
        D={name:Matrix(mat.tolist()) for name,mat in pose.items()}
        invpose={name:mat.inverted() for name,mat in D.items()}
        for name,(parent,_,_) in BONES.items():
            bone=rig.pose.bones[name]
            relative=invpose[parent]@D[name] if parent else D[name]
            basis=inv[name]@relative@refs[name]
            loc,rotation,scale=basis.decompose()
            bone.rotation_mode='QUATERNION'
            if name in prev:rotation.make_compatible(prev[name])
            prev[name]=rotation.copy()
            bone.rotation_quaternion=rotation
            if name!='Root':bone.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
            if name in ('Root','Pelvis'):
                bone.location=loc;bone.keyframe_insert(data_path='location',frame=frame,group=name)
            else:bone.location=(0,0,0)
    _linear(rig)
    _bag_slide(rig,shot)
    action['fps']=24;action['frames']=72;action['motion']='Kinematic solution, driver side'
    return action

def _seat_yield(assets,shot):
    """About 20 mm of compliant foam travel on the driver cushion."""
    seat=next((o for o in assets if o.name.startswith('Seat_Leather')),None)
    if not seat:return
    seat.shape_key_add(name='Seat_at_rest',from_mix=False)
    key=seat.shape_key_add(name='Seat_load',from_mix=False)
    for p in key.data:
        x,y,z=p.co
        if -.368<x<.131 and -.651<y<-.141 and .432<z<.436:
            p.co.z-=.021
    if shot==3:
        key.value=1.
        return
    for frame in range(1,73):
        key.value=_step(phase(shot,frame),42,51)
        key.keyframe_insert(data_path='value',frame=frame)
    _linear(seat.data.shape_keys)

def perform(shot):
    """Populate an existing clean studio scene. Preserve existing lamps and scenery.

    Returns an unkeyed placement root and the articulated driver. Animate/move
    the returned root freely: braking occurs below it on the Carriage child, to
    which vehicle and driver are both attached. The origin is the final stop.
    """
    import bpy,studio,taxi
    if shot not in (2,4):raise ValueError('perform() accepts shot 2 or shot 4')
    scene=bpy.context.scene
    before={ob.as_pointer() for ob in scene.objects}
    wheels,doors=taxi.build(reset=False)
    assets=[ob for ob in scene.objects if ob.as_pointer() not in before]
    root=studio.empty(f'HKI_Riding_{shot:02}')
    path=studio.empty(f'HKI_{shot:02}_Carriage');path.parent=root
    for ob in assets:
        if ob.parent is None:ob.parent=path
    active=doors['Door_FR']
    _seat_yield(assets,shot)
    # Keep skin components separate. Joining the vehicle would also swallow
    # unrelated props in a composed city scene.
    rig=w.build_worker(animate=False,prefix=f'Driver_{shot:02}',detail=True)
    rig.parent=path
    _bake(rig,shot)
    for frame in range(1,73):
        active.rotation_euler.z=door_angle(shot,frame)
        active.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        if shot==4:
            x=travel(shot,frame)
            path.location.x=x
            path.keyframe_insert(data_path='location',index=0,frame=frame)
            for ob in wheels.values():
                ob.rotation_euler.y=x/taxi.R
                ob.keyframe_insert(data_path='rotation_euler',index=1,frame=frame)
    for ob in (active,path,*wheels.values()):_linear(ob)
    root['motion_fps']=24;root['duration_frames']=72;root['forward']='+X'
    root['right_front_hinge_m']=list(HINGE)
    root['outer_handle_m']=list(HANDLE)
    root['inner_pull_m']=list(INNER)
    root['arrival_travel_m']=1.5 if shot==4 else 0.
    root['entry_door_angle_deg']=61.5
    scene.frame_set(1)
    bpy.context.view_layer.update()
    return root,rig
