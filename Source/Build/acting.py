"""HK07 performances, 72 keys each. All coordinates are actor-local metres, Z up."""
from math import sin,cos,acos,pi,radians as rad,sqrt,exp
import numpy as np
try:
    import worker
except ImportError:
    import worker_refined as worker
from_types=(worker.BONES,worker.v,worker.fx,worker.fy,worker.fz,worker.apply,worker.affine,worker.shift,worker.norm,worker.unit,worker.fromto,worker.segment)
B,V,RX,RY,RZ,pt,link,move,length,unit,turn,ease=from_types
native=worker.pose_at
I=np.eye(3)
EAR=getattr(worker,'CIV_EAR',V(.104,.016,1.565))
PHONE_GRIP=getattr(worker,'CIV_GRIP',V(.2305,.068,.722))
PINCH=V(.248446,.093312,.686616)
FINGER=V(.272,.106,.694)
RAIL=V(.23193008,.072,.74608242)
SCREEN=V(.250,.577,1.292)
DISPENSER=V(.275,.590,.994)
READER=V(.275,.565,1.016)
TURN_UP=getattr(worker,'CIV_TURN',rad(213.))
PHONE_TILT=getattr(worker,'CIV_TILT',.124)
PHONE_YAW=getattr(worker,'CIV_YAW',-.241)
CARD_R=RX(-.31)@RY(-pi/2)@RX(pi/2)
# The rectangle extends 7 mm behind the grip and 79 mm ahead.
TICKET_EXTENT=.036
HELD=READER+V(0.,-TICKET_EXTENT,.00135)
PICK=DISPENSER+V(0.,-.079,.00065)
CAMS={
    1: [((1.06,-3.75,1.30),(0.,0.,1.11),38),((1.01,-1.38,1.65),(.08,.02,1.485),53)],
    5: [((1.65,-1.30,1.47),(.08,.31,1.20),45),((.91,.05,1.14),(.26,.512,1.048),59)],
    6: [((1.38,-2.19,1.32),(.05,.27,1.10),33),((.88,-.215,1.27),(.273,.539,1.030),64)],
    7: [((-1.08,-3.11,1.21),(0.,.08,1.015),32),((1.23,-.74,1.24),(.390,.123,1.044),60)],
    8: [((-1.67,-1.42,1.41),(.0,.0,1.37),52),((1.20,-.645,1.63),(.077,.05,1.556),67)]}
def lerp(a,b,t):return a+(b-a)*t
def mixrot(a,b,t):
    if t<=0:return a
    if t>=1:return b
    r=a.T@b
    theta=acos(float(np.clip((np.trace(r)-1.)*.5,-1.,1.)))
    if theta<1.e-8:return a
    if theta>pi-.0005:
        eigenvalues,eigenvectors=np.linalg.eigh((r+r.T)*.5)
        x,y,z=eigenvectors[:,-1]
        K=np.array(((0,-z,y),(z,0,-x),(-y,x,0)))
    else:K=(r-r.T)/max(1.e-10,2.*sin(theta))
    return a@(I+sin(theta*t)*K+(1-cos(theta*t))*(K@K))
def point(D,bone,v=None):return pt(D[bone],B[bone][1] if v is None else v)
def orient(D,n,R):
    par,h,_=B[n];D[n]=link(R,h,pt(D[par],h))
def aim(D,bone,goal,pole,low,eff):
    par,h,j=B[bone]
    _,_,tip=B[low]
    start=pt(D[par],h)
    a,b=length(j-h),length(tip-j)
    d=unit(goal-start)
    r=max(abs(a-b)+.00035,min(a+b-.00035,length(goal-start)))
    tangent=unit(pole-d*(pole@d))
    along=(a*a-b*b+r*r)/(2*r)
    joint=start+d*along+tangent*sqrt(max(0.,a*a-along*along))
    end=start+r*d
    D[bone]=link(turn(j-h,joint-start),h,start)
    D[low]=link(turn(tip-j,end-joint),j,joint)
    return end
def arm(D,target,grip,R,pole=None,weight=1.):
    if pole is None:pole=V(.67,-.23,-1.0)
    saved={n:D[n] for n in ('UpperArm.R','Forearm.R','Hand.R')}
    wrist=B['Hand.R'][1]
    desired=target-R@(grip-wrist)
    pos=aim(D,'UpperArm.R',desired,pole,'Forearm.R','Hand.R')
    D['Hand.R']=link(R,wrist,pos)
    if weight<1.:
        for n in saved:orient(D,n,mixrot(saved[n][:3,:3],D[n][:3,:3],weight))
    return length(pos-desired)
def still(f,lean=0.,gaze=0.,body=0.):
    t=f/24.
    D={'Root':move(V(0,0,0))}
    breath=sin(t*1.67)
    D['Pelvis']=link(RZ(body*.28)@RY(.018*breath)@RX(-.028),V(0,0,.960),V(.011*sin(t*1.29),-.017,.942+.002*breath))
    orient(D,'Lumbar',RZ(body*.6)@RX(-.042-lean*.8))
    orient(D,'Chest',RZ(body)@RX(-.034-lean+.007*breath))
    orient(D,'Neck',RZ(gaze*.57)@RX(-.037-lean*.4))
    orient(D,'Head',RZ(gaze)@RX(-.024-lean*.21+.011*breath))
    for s,tag in worker.SIDES:
        orient(D,'Clavicle'+tag,D['Chest'][:3,:3])
        orient(D,'UpperArm'+tag,RY(-s*.002)@RX(.014+.027*sin(t*1.49+s)))
        orient(D,'Forearm'+tag,RY(s*.019)@RX(.028-.024*sin(t*1.25+s)))
        orient(D,'Hand'+tag,RZ(-s*.06)@RX(-.035))
        ankle=V(s*.114,s*.060,.095)
        end=aim(D,'Thigh'+tag,ankle,V(.085*s,1.,0.),'Shin'+tag,'Foot'+tag)
        D['Foot'+tag]=link(RZ(-s*.115),B['Foot'+tag][1],end)
        D['Ball'+tag]=D['Foot'+tag]
    return D

def promenade(distance):
    return native(distance*worker.PERIOD/worker.STRIDE)

def begin_walk(f,begin,finish,distance,settle=False):
    # Mid-stance start keeps the left foot fixed while the other steps from rest.
    run=finish-begin
    elapsed=max(0.,min(run,f-begin))
    # Reparameterise the *entire* lower-body solve for starts and stops.
    # Thus the ground contact patch stays fixed even as speed ramps up.
    depart=elapsed*exp(-elapsed/3.32)*(1.-ease(elapsed,16.,23.))
    arrival=(run-elapsed)*exp(-(run-elapsed)/3.18)*ease(elapsed,run-23.,run-16.) if settle else 0.
    u=(elapsed-depart+arrival)/run
    lift=4.5
    y=distance*u
    offset=worker.STRIDE*lift/worker.PERIOD
    W=move(V(0.,-offset,0.))
    D={n:W@m for n,m in native(lift+y*worker.PERIOD/worker.STRIDE).items()}
    a=ease(y,0.,.43)
    if a<1.:
        ankle0=V(.093,-.149,.095)
        desired=point(D,'Foot.R')
        ankle=lerp(ankle0,desired,a)
        ankle[2]+=.025*sin(pi*a)
        foot=D['Foot.R'][:3,:3];ball=D['Ball.R'][:3,:3]
        pos=aim(D,'Thigh.R',ankle,V(.068,1,0),'Shin.R','Foot.R')
        D['Foot.R']=link(mixrot(RZ(-.061),foot,a),B['Foot.R'][1],pos)
        pivot=V(.084,worker.P,0.)
        D['Ball.R']=link(mixrot(RZ(-.061),ball,a),pivot,pt(D['Foot.R'],pivot))
        # Let the near shoulder rest before the first step.
        for n in ('Lumbar','Chest','Neck','Head','Clavicle.L','Clavicle.R','UpperArm.L','Forearm.L','Hand.L','UpperArm.R','Forearm.R','Hand.R'):
            rest=I
            if n in ('Chest','Lumbar'):rest=RX(-.055+.009*sin(f*.131))
            if n in ('Neck','Head'):rest=RX(-.148)
            orient(D,n,mixrot(rest,D[n][:3,:3],a))
    return D

def phone(D,t):
    if hasattr(worker,'CIV_GRIP') and t>.001:
        # Let the collarbone settle back as he leans his ear towards the phone.
        contact=ease(t,.33,.98)
        orient(D,'Clavicle.R',D['Clavicle.R'][:3,:3]@RZ(-.264*contact))
        orient(D,'Neck',D['Neck'][:3,:3]@RX(-.220*contact))
        orient(D,'Head',D['Head'][:3,:3]@RY(.083*contact)@RX(-.071*contact))
    start=point(D,'Hand.R',PHONE_GRIP)
    goal=point(D,'Head',EAR)
    p=lerp(start,goal,t)+V(.103,.265,.042)*sin(pi*t)
    R=mixrot(D['Hand.R'][:3,:3],D['Head'][:3,:3]@RZ(PHONE_YAW),t)@RX(TURN_UP*t)
    if t<=.0001:return
    arm(D,p,PHONE_GRIP,R,V(.268,lerp(-.95,.48,ease(t,.41,.91)),-.82),ease(t,0,.27))

def reader(f):
    D=begin_walk(f,20,72,2.20)
    pivot=point(D,'Lumbar')
    W=link(RX(-.145*(1.-ease(f,11,22))),pivot,pivot)
    for n in ('Lumbar','Chest','Neck','Head','Clavicle.L','Clavicle.R','UpperArm.L','Forearm.L','Hand.L','UpperArm.R','Forearm.R','Hand.R'):D[n]=W@D[n]
    if f<22:
        back=1.-ease(f,1,6)
        away=ease(f,10,21)
        touch=HELD+V(.016,-.149,.122)*back+V(.035,-.244,.150)*away+V(0.,point(D,'Root')[1],0.)
        R=RX(.19*back+.23*away)@CARD_R
    else:
        a=ease(f,39,56)
        R=mixrot(RX(.23)@CARD_R,D['Hand.R'][:3,:3],a)
        carried=HELD+V(.035,-.244,.150)+V(.0,point(D,'Root')[1],.012*sin((f-21)*.27))
        touch=lerp(carried,point(D,'Hand.R',PINCH),a)+V(.036,.012,.013)*sin(a*pi)
    if f<56:arm(D,touch,PINCH,R,V(.75,-.56,-.77),weight=1.-ease(f,39,56))
    return D


def pose(shot,f):
    if shot==1:
        D=promenade(3.*(f-1.)/71.)
        phone(D,ease(f,42,72))
    elif shot==6:D=reader(f)
    elif shot==5:D=vend(f)
    elif shot==7:D=board(f)
    elif shot==8:
        look=ease(f,14,44)
        D=still(f,lean=.015,gaze=.74*look,body=.31*look)
        phone(D,1.-ease(f,32,67))
    else:raise ValueError('Actor shots are 1, 5, 6, 7, 8')
    return D

def _prop(D,shot):
    if shot in (1,8):
        return D['Hand.R']@link(RX(-TURN_UP+PHONE_TILT),V(0,0,0),PHONE_GRIP)
    return D['Hand.R']@link(CARD_R.T,V(0,-TICKET_EXTENT,.00065),PINCH)

def _mesh(shot,rig):
    import bpy
    p=worker.Parts('10_Phone' if shot in (1,8) else '10_PaperTicket')
    h='Hand.R'
    if shot in (1,8):
        worker.MATERIALS.update({
            'PhoneEdge':('d2e6ef',.18,.45,.32),
            'PhoneCase':('263f58',.23,.33,.43),
            'PhoneSide':('40668a',.20,.24,.29),
            'PhoneLens':('10212b',.078,.67,.49)})
        p.box((0.,0.,0.),(.0128,.080,.157),'PhoneEdge',h,b=.004)
        p.box((.0057,.0,.0),(.0028,.075,.152),'PhoneCase',h,b=.0010)
        p.box((-.00628,0.,0.),(.00135,.073,.151),'PhoneLens',h,b=.00039)
        for sign in (-1.,1.):
            p.box((.00015,sign*.0400,.0),(.0068,.0014,.146),'PhoneSide',h,b=.00055)
            p.box((.00020,0.,sign*.0783),(.0062,.069,.0014),'PhoneSide',h,b=.00046)
            for z in (-.056,.057):
                p.box((.0001,sign*.0403,z),(.0112,.0018,.0020),'PhoneEdge',h,b=.00041)
        p.box((.0078,-.024,.048),(.0038,.026,.050),'PhoneSide',h,b=.00135)
        for y,z in ((-.024,.059),(-.024,.036)):
            p.disk((.0106,y,z),(1.,0.,0.),.0103,.0028,'Steel',h,28)
            p.disk((.0122,y,z),(1.,0.,0.),.0086,.0026,'PhoneLens',h,28)
            p.disk((.0138,y,z),(1.,0.,0.),.0045,.0009,'Lens',h,24)
        p.disk((.0076,-.004,.051),(1,0,0),.0045,.0017,'Shell',h,18)
        p.disk((.0076,-.004,.040),(1,0,0),.0022,.0017,'Rubber',h,16)
        p.box((.001,-.0413,.020),(.004,.0018,.022),'Nickel',h,b=.00062)
        p.box((.000,-.0413,-.012),(.004,.0018,.015),'PhoneEdge',h,b=.00062)
    else:
        p.box((0,0,0),(.054,.086,.0013),'EPS',h,b=.00036)
        p.box((0,.031,.00072),(.053,.009,.00012),'Stripe',h)
        p.box((-.019,0.,-.00071),(.009,.085,.0001),'Inlay',h)
        p.box((0,.023,.00072),(.053,.0016,.00010),'Warning',h)
        for i in range(21):
            p.box((-.018+.0018*i,-.006,.00071),(.00049*(1+i%3),.014,.00010),'Raw',h)
        for i in range(3):
            p.box((-.004,.017-.004*i,.00071),(.031-.004*i,.00096,.0001),'Inlay',h)
    name=rig.name+'_'+p.name
    data=bpy.data.meshes.new(name)
    data.from_pydata([tuple(a) for a in p.v],[],p.f)
    mats=list(dict.fromkeys(p.tags))
    for name0 in mats:data.materials.append(worker._material(name0,False))
    data.polygons.foreach_set('material_index',[mats.index(t) for t in p.tags])
    data.polygons.foreach_set('use_smooth',p.smooth);data.update()
    obj=bpy.data.objects.new(name,data)
    rig.users_collection[0].objects.link(obj)
    return obj

def perform(shot,origin=(0.,0.,0.),heading=0.,detail=True):
    import bpy
    from mathutils import Matrix
    shot=int(shot)
    if shot not in (1,5,6,7,8):raise ValueError('Use 1, 5, 6, 7 or 8')
    sc=bpy.context.scene
    sc.render.fps=24;sc.render.fps_base=1.
    sc.frame_start=1;sc.frame_end=72
    poses=[pose(shot,f) for f in range(1,73)]
    custom={'phone':True} if shot in (1,8) and hasattr(worker,'CIV_GRIP') else {}
    rig=worker.build_worker(origin=origin,heading=heading,animate=False,prefix='HK07_A%02d'%shot,detail=detail,**custom)
    previous=worker.pose_at
    try:
        worker.pose_at=lambda e:poses[int(e)]
        worker.animate_worker(rig,start=1,frames=72,action_name='HK07_Take%02d'%shot)
    finally:worker.pose_at=previous
    rig['advance_m']=float(poses[-1]['Root'][1,3]-poses[0]['Root'][1,3])
    rig['shot']=shot
    if shot in (1,5,6,8):
        prop=_mesh(shot,rig)
        prop.parent=rig
        prop.rotation_mode='QUATERNION'
        if shot!=5:
            # Use exactly the same bind convention and deformation matrix as the fingers.
            # Uniform one-bone skinning is rigid; no parent-tail or Euler correction.
            bind=Matrix(_prop({'Hand.R':np.eye(4)},shot).tolist())
            prop.data.transform(bind)
            prop.data.update()
            group=prop.vertex_groups.new(name='Hand.R')
            group.add(list(range(len(prop.data.vertices))),1.0,'REPLACE')
            mod=prop.modifiers.new('Rigid right-hand grip','ARMATURE')
            mod.object=rig
            mod.use_deform_preserve_volume=False
            prop['rig_attachment']='Hand.R'
            prop['bind_center_m']=list(bind.translation)
        else:
            # Transfer from slot to hand. The two transforms coincide on frame 47.
            prev=None
            for f,D in enumerate(poses,1):
                local=move(DISPENSER+V(0,.043-.086*ease(f,32,43),0)) if f<47 else _prop(D,shot)
                pos,quat,_=Matrix(local.tolist()).decompose()
                if prev is not None:quat.make_compatible(prev)
                prev=quat.copy()
                prop.location=pos;prop.rotation_quaternion=quat
                prop.keyframe_insert(data_path='location',frame=f)
                prop.keyframe_insert(data_path='rotation_quaternion',frame=f)
    sc.frame_set(1);bpy.context.view_layer.update()
    return rig

def vend(f):
    """Confirm, wait for feed, collect paper ticket, bring it into view."""
    select=ease(f,1,16)
    down=ease(f,23,42)
    pick=ease(f,39,47)
    collect=ease(f,47,64)
    weight=select
    lean=.041+.068*select+.120*down-.176*collect
    D=still(f,lean=lean,gaze=-.145-.068*down+.092*collect,body=-.054)
    pivot=point(D,'Head')
    D['Head']=link(RX(-.122-.273*down+.069*collect),pivot,pivot)@D['Head']
    if f<=22:
        R=RX(rad(78))
        target=SCREEN-V(0.,.020*(1.-ease(f,10,16)),.0)
        arm(D,target,FINGER,R,V(.64,-.43,-1.),weight)
    elif f<=47:
        R=mixrot(RX(rad(78)),CARD_R,down)
        p0=SCREEN-RX(rad(78))@(FINGER-B['Hand.R'][1])
        p1=PICK-CARD_R@(PINCH-B['Hand.R'][1])
        wrist=lerp(p0,p1,down)+V(.060,-.122,.004)*sin(down*pi)
        wrist+=V(.012,-.066,.024)*down*(1.-pick)
        arm(D,wrist,B['Hand.R'][1],R,V(.64,-.43,-1.))
    else:
        pull=ease(f,47,58)
        R=RX(.479*collect)@RY(.154*collect)@RZ(.095*collect)@CARD_R
        target=PICK+V(-.074*collect,-.253*pull-.051*collect,.185*collect)
        arm(D,target,PINCH,R,V(.69,-.42,-1.))
    return D

def board(f):
    """Two full strides on a level brow. Last foot takes a short balancing step."""
    D=begin_walk(f,11,53,1.40,True)
    if f>=53:
        u=ease(f,53,65)
        goal=V(.089,1.4-.11,.095)
        ankle=point(D,'Foot.R')
        pos=lerp(ankle,goal,u)
        pos[2]+=.025*sin(pi*u)
        end=aim(D,'Thigh.R',pos,V(.068,1,0),'Shin.R','Foot.R')
        foot=D['Foot.R'][:3,:3]
        ball=D['Ball.R'][:3,:3]
        D['Foot.R']=link(mixrot(foot,RZ(-.061),u),B['Foot.R'][1],end)
        pivot=V(.084,worker.P,0.)
        D['Ball.R']=link(mixrot(ball,RZ(-.061),u),pivot,pt(D['Foot.R'],pivot))
        for n in ('Lumbar','Chest','Neck','Head','Clavicle.L','Clavicle.R','UpperArm.L','Forearm.L','Hand.L','UpperArm.R','Forearm.R','Hand.R'):
            rest=I
            if n in ('Chest','Lumbar'):rest=RX(-.046+.011*sin(f*.15))
            if n in ('Neck','Head'):rest=RZ(.259*ease(f,53,72))
            orient(D,n,mixrot(D[n][:3,:3],rest,u))
    y=point(D,'Root')[1]
    contact=max(0.,min(1.,(f+1.)/13.,(72.-f)/14.))
    if contact:
        hand=point(D,'Hand.R')
        wrist=B['Hand.R'][1]
        lift=ease(contact,.01,1.)
        touch=V(.438,y+.210+.021*sin(f*.125),1.028)
        locked=RX(.03)@RY(-pi/2)@RX(pi/2)
        target=lerp(hand,touch-locked@(RAIL-wrist),lift)
        target+=V(-.054,.008,.149)*sin(pi*lift)
        R=mixrot(D['Hand.R'][:3,:3],locked,lift)
        arm(D,target,wrist,R,V(.49,-.96,-.18),ease(contact,.0,.19))
    return D

def camera(shot,f=1,detail=False):
    """Actor-local dolly eye, target and focal length for one frame."""
    eye,target,lens=CAMS[shot][int(detail)]
    y=point(pose(shot,f),'Root')[1]
    travel=V(0.,y,0.)
    return tuple(V(*eye)+travel),tuple(V(*target)+travel),lens
