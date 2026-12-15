"""Shot 03. A seated right-hand-drive glance, pedal hand-off and a 3.5 m pull-away.

Depends on taxi.py (detached steering rim), worker.py and riding.py. Importing is inert.
The screen-left passenger side is +Y. The car travels along +X. Units are metres.
"""
from math import radians as rad,pi,tau,cos,sin
from functools import lru_cache
import numpy as np
import riding as r
from worker import v,apply,unit,norm,fz,fx,fy,affine,segment,SIDES,BONES

WHEEL=v(.31,-.41,.947)
AXIS=unit(v(-.82,0,.56))
CAMERA=((-0.8,.047,1.31),(.75,-.164,1.069),24.)
TRACK_NAME='HKI_03_Carriage'
RADIUS=.174
GRIPS={'.L':v(.334,-.257,.989),'.R':v(.321,-.571,.985)}

def travel(frame):
    u=max(0.,min(1.,(frame-32.)/40.))
    return 3.5*u*u*(.4+u*(1.2-.6*u))
def speed(frame):
    u=max(0.,min(1.,(frame-32.)/40.))
    return 2.1*u*(.8+u*(3.6-2.4*u))
def steering(frame):
    return rad(float(r._track(frame,((1,0),(11,-1.4),(18,.23),(26,5.2),
          (32,11.7),(41,18.2),(48,21.3),(57,16.1),(68,3.87),(72,2.37)))[0]))
def spin(q):
    x,y,z=AXIS
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
    return np.eye(3)+sin(q)*K+(1.-cos(q))*K@K

@lru_cache(maxsize=1)
def _base():
    return r.solve(2,72)

def solve(shot,frame):
    if shot!=3:raise ValueError('Driver view requires shot 3.')
    neutral,base=_base()
    D={name:mat.copy() for name,mat in neutral.items()}
    t=frame
    check=segment(t,4,19)*(1-segment(t,22,35))
    check2=segment(t,42,55)*(1-segment(t,59,71))
    settle=segment(t,31,40)*(1.-segment(t,46,65))
    # A restrained look over the left shoulder, then a check to the far side.
    turn=42.3*check-5.3*check2
    breath=.45*sin((t-1)*tau/84.)
    cy=-90.+6.2*check-1.48*check2
    chest=r._angles(cy,-4.+4.4*check-1.8*settle+breath,-1.3*check)
    spine=r._angles(-90.+2.82*check,-3.456+2.22*check-.72*settle+breath*.48,-.72*check)
    def carry(name,R):
        parent,p,_=BONES[name]
        D[name]=affine(R,p,apply(D[parent],p))
    carry('Lumbar',spine);carry('Chest',chest)
    carry('Neck',r._angles(-90.+.481*turn,-2.911+2.75*check-.67*settle,-1.8*check))
    carry('Head',r._angles(-90.+turn,-1.+3.2*check-.32*settle+1.48*check2,-3.26*check))
    q=steering(frame)
    R=spin(q)
    info={'phase':t,'x':travel(t),'hip':base['hip'],'angle':0.,'wheel':q,'speed':speed(t)}
    for s,suf in SIDES:
        target=WHEEL+R@(GRIPS[suf]-WHEEL)
        clav0,arm0=BONES['Clavicle'+suf][1:]
        e0=BONES['UpperArm'+suf][2];wr0=BONES['Forearm'+suf][2]
        shoulder0=apply(D['Chest'],arm0);socket=apply(D['Chest'],clav0)
        along=unit(target-socket)
        mix=.043+.44*segment(norm(target-shoulder0),.539,.779)
        clR=r._turn(arm0-clav0,r._mix(unit(shoulder0-socket),along,mix),chest)
        carry('Clavicle'+suf,clR)
        shoulder=apply(D['Clavicle'+suf],arm0)
        grip0=v(.271*s,.08,.752);delta=grip0-wr0
        forward=fz(rad(cy))
        hand=r._turn(delta,unit(target-shoulder),R@forward)
        wrist=target-hand@delta
        pole=forward@v(-.511,-.796,-.719) if s<0 else v(-.88,.15,-.91)
        elbow,end,stretch=r._chain(shoulder,wrist,pole,norm(e0-arm0),norm(wr0-e0))
        D['UpperArm'+suf]=affine(r._turn(e0-arm0,elbow-shoulder,forward),arm0,shoulder)
        D['Forearm'+suf]=affine(r._turn(wr0-e0,end-elbow,forward),e0,elbow)
        D['Hand'+suf]=affine(hand,wr0,end)
        info['grip'+suf]=apply(D['Hand'+suf],grip0);info['target'+suf]=target
        info['shoulder'+suf]=shoulder;info['elbow'+suf]=elbow
        info['elongation'+suf]=stretch
    # Keep the right heel planted. Ankle rolls off brake and onto accelerator.
    heel0=v(.084,-.078,0.)
    heel=apply(neutral['Foot.R'],heel0)
    pitch=rad(7.+8.*segment(frame,24,31)-11.2*segment(frame,32,41)+1.4*segment(frame,57,71))
    yaw=rad(-87.-19.1*segment(frame,28,36))
    sole=affine(fz(yaw)@fx(pitch),heel0,heel)
    h0,k0=BONES['Thigh.R'][1:];a0=BONES['Shin.R'][2]
    b=apply(D['Pelvis'],h0);ankle=apply(sole,a0)
    facing=fz(rad(-88.23)-rad(7.71)*segment(frame,28,36))
    pole=facing@v(.102,1.,0.)
    knee,end,slip=r._chain(b,ankle,pole,norm(k0-h0),norm(a0-k0))
    D['Thigh.R']=affine(r._turn(k0-h0,knee-b,facing),h0,b)
    D['Shin.R']=affine(r._turn(a0-k0,end-knee,facing),k0,knee)
    D['Foot.R']=affine(fz(yaw)@fx(pitch),a0,end)
    D['Ball.R']=D['Foot.R'].copy()
    info['slip.R']=slip;info['slip.L']=0.
    info['head']=apply(D['Head'],v(0,.035,1.665))
    return D,info

def _cockpit(path):
    from studio import Mesh,empty,material,pal,rgb,text3
    pal.update({'CabPad':('282e30',.634,.018),'CabRib':('353d3d',.512,.083),
                'CabDial':('0f1517',.473,.07),'CabDigits':('ccddd6',.38,.18),
                'CabLamp':('ed8039',.261,.142),'CabMeter':('f04421',.23,.071),
                'CabReady':('63aa93',.247,.07),'CabChrome':('8d9b9a',.221,.694),
                'CabFabric':('9e9e94',.672,.0),'CabMute':('192325',.34,.26),
                'CabView':('566b70',.144,.672)})
    for k,power in [('CabDigits',.311),('CabLamp',1.07),('CabMeter',1.717),('CabReady',.68)]:
        bs=material(k).node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(*rgb(pal[k][0]),1.)
        bs.inputs['Emission Strength'].default_value=power
    m=Mesh('HKI_03_Dashboard')
    metal=Mesh('HKI_03_Instrument_Trim')
    dots=Mesh('HKI_03_Meter_Segments')
    vent=Mesh('HKI_03_Climate')
    def plate(body,x,y,z,size,k='CabDigits'):
        ob=text3('DriverLegend',body,(x,y,z),size,k,(pi/2,0,-pi/2),depth=.00024)
        ob.parent=path
    # Padded dashboard, a thin metal insert, air registers and glove box.
    m.box((.59,.033,.835),(.221,1.32,.116),'CabPad')
    m.box((.576,.391,.68),(.19,.562,.164),'CabPad')
    m.box((.482,.391,.683),(.005,.475,.127),'CabRib')
    metal.box((.473,.392,.71),(.012,.093,.017),'CabChrome')
    metal.box((.474,.387,.778),(.011,.563,.009),'CabChrome')
    for y in (.614,.198,-.634):
        m.box((.476,y,.831),(.023,.114,.071),'CabDial')
        for j in range(6):
            vent.box((.463,y,.806+.01*j),(.012,.106,.0033),'CabRib',(0,.25,0))
        vent.box((.454,y,.829),(.011,.038,.007),'CabChrome')
    # Fitted binnacle. Individual index marks are geometry, and the speed
    # needle travels with the same derivative used by the rotating tyres.
    m.box((.57,-.397,.90),(.175,.415,.169),'CabPad')
    m.box((.483,-.397,.899),(.021,.395,.145),'CabDial')
    m.box((.462,-.397,.981),(.105,.412,.026),'CabPad')
    needles=[]
    for i,(y,z,rad,marks) in enumerate([(-.388,.897,.065,35),(-.516,.896,.045,25),(-.267,.895,.036,14)]):
        metal.ring((.47,y,z),(1,0,0),rad,.0021,'CabChrome',44,7)
        for index in range(marks):
            a=(-.75+index/(marks-1)*1.5)*pi
            b=rad*.89;c=rad*(.731 if index%5==0 else .817)
            dots.tube((.467,y+b*sin(a),z+b*cos(a)),(.467,y+c*sin(a),z+c*cos(a)),.00123,'CabDigits',6)
        arm=Mesh('HKI_03_Dial_'+str(i))
        arm.tube((.464,y,z-.009),(.464,y,z+.871*rad),.0019,'CabLamp',7,.00091)
        arm.tube((.461,y,z),(.467,y,z),.0048,'CabChrome',11)
        needles.append(arm.finish(0,pivot=(.464,y,z),parent=path))
    plate('km/h',.466,-.388,.877,.01)
    plate('F',.467,-.268,.876,.011)
    for y in (-.589,-.239):
        m.tube((.374,-.41,.904),(.371,y,.924),.0087,'Wiper',9)
        m.tube((.371,y,.924),(.37,y+(.065 if y>-.4 else -.065),.932),.013,'Moulding',11)
    # Driver display and metered-fare digits. Fictional fare for the film.
    m.box((.548,.088,.963),(.142,.249,.119),'CabPad')
    m.box((.475,.088,.965),(.011,.234,.101),'CabRib')
    m.box((.467,.097,.978),(.009,.202,.057),'CabDial')
    plate('HK$',.459,.175,.979,.019,'CabMeter')
    seg={'0':'abcedf','2':'abged','9':'abfgcd','5':'afgcd','3':'abgcd'}
    def digit(ch,y):
        z=.979;w=.009;h=.016
        profiles={'a':(y,z+h,2*w,.0029),'g':(y,z,2*w,.0029),'d':(y,z-h,2*w,.0029),
                  'f':(y+w,z+h/2,.0029,h*.85),'b':(y-w,z+h/2,.0029,h*.85),
                  'e':(y+w,z-h/2,.0029,h*.85),'c':(y-w,z-h/2,.0029,h*.85)}
        for code,(cy,cz,dy,dz) in profiles.items():
            dots.box((.46,cy,cz),(.00062,dy,dz),'CabMeter' if code in seg[ch] else 'CabMute')
    for ch,y in zip('2950',(.133,.102,.063,.032)):digit(ch,y)
    dots.box((.46,.082,.964),(.00064,.0031,.0031),'CabMeter')
    for i in range(6):
        y=.183-i*.034
        m.box((.464,y,.932),(.011,.027,.014),'CabReady' if i==0 else ('CabMeter' if i==5 else 'CabMute'))
    # Radio, backlit LCD, knurled rotary knobs and handset.
    m.box((.328,.022,.751),(.05,.301,.151),'CabRib')
    m.box((.298,.018,.773),(.013,.17,.052),'CabDial')
    plate('FM   90.30',.286,.019,.773,.023,'CabReady')
    for y in (-.093,.137):
        metal.tube((.301,y,.773),(.288,y,.773),.027,'CabChrome',20)
        metal.tube((.288,y,.773),(.277,y,.773),.024,'Moulding',20)
        dots.box((.275,y,.792),(.0027,.0027,.007),'CabDigits')
    for i in range(9):
        y=.14-.03*i
        vent.box((.292,y,.709),(.019,.023,.02),'CabDial')
        vent.box((.283,y,.711),(.001,.011,.003),'CabDigits')
    m.box((.361,.211,.751),(.047,.064,.104),'CabPad',(0,.08,-.083))
    for i in range(6):vent.box((.337,.21,.75+i*.006),(.005,.036,.003),'CabDial')
    metal.path([(.362,.209,.719)]+[(.346+.007*cos(t),.21+.007*sin(t),.718-.00153*t) for t in np.linspace(.03,18*pi,92)]
               +[(.355,.159,.553),(.409,.141,.616)],.0042,'Wiper',7)
    # Mirror, rain strip, front roof lining and twin visors.
    m.box((.488,.017,1.33),(.026,.242,.065),'CabPad',(0,.019,.072))
    metal.box((.474,.016,1.331),(.004,.22,.052),'CabView',(0,.019,.072))
    metal.tube((.51,.017,1.328),(.47,.017,1.433),.009,'CabRib',10)
    for y in (-.381,.381):
        m.box((.268,y,1.432),(.208,.391,.024),'CabFabric',(0,.038,0))
        metal.box((.365,y,1.413),(.02,.321,.009),'CabRib')
    # Separate foot pedals. Pivot at the arm, away from the foot pad.
    pedals=[]
    for i,y in enumerate((-.499,-.59)):
        arm=Mesh('HKI_03_Brake' if i==0 else 'HKI_03_Throttle')
        arm.tube((.551,y,.565),(.647,y,.287),.009,'Gunmetal',9)
        arm.box((.642,y,.286),(.021,.094 if i==0 else .051,.072 if i==0 else .101),'Rubber',(0,.361,0))
        for j in range(4):
            arm.box((.628+.006*j,y,.262+.016*j),(.0036,.08 if i==0 else .045,.003),'TyreStamp')
        pedals.append(arm.finish(.0018,pivot=(.551,y,.565),parent=path))
    m.finish(.0049,parent=path);metal.finish(parent=path);vent.finish(.00073,parent=path);dots.finish(parent=path)
    return needles,pedals

def perform(shot=3):
    """Return (placement root, driver rig). Parent the camera to rig.parent.
    The unanimated parent stays at the origin. Its Carriage child moves +3.5 m.
    The timeline and existing city geometry are left intact.
    """
    import bpy,studio,taxi,worker
    from mathutils import Quaternion
    if shot!=3:raise ValueError('Use perform(3) for the interior driver view')
    scene=bpy.context.scene
    before={ob.as_pointer() for ob in scene.objects}
    wheels,doors=taxi.build(reset=False)
    parts=[ob for ob in scene.objects if ob.as_pointer() not in before]
    root=studio.empty('HKI_Drive_03')
    path=studio.empty(TRACK_NAME);path.parent=root
    for ob in parts:
        if ob.parent is None:ob.parent=path
    rim=next(ob for ob in parts if ob.name.startswith('Steering_Wheel'))
    rim.rotation_mode='QUATERNION'
    needles,pedals=_cockpit(path)
    rig=worker.build_worker(animate=False,prefix='Driver_03',detail=True)
    rig.parent=path
    r._seat_yield(parts,3)
    r._bake(rig,shot,solver=solve)
    for frame in range(1,73):
        x=travel(frame);q=steering(frame)
        path.location.x=x
        path.keyframe_insert(data_path='location',index=0,frame=frame)
        rim.rotation_quaternion=Quaternion(tuple(AXIS),q)
        rim.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        for name,ob in wheels.items():
            ob.rotation_euler.y=x/taxi.R
            ob.rotation_euler.z=q/18.7 if name.startswith('Wheel_F') else 0.
            ob.keyframe_insert(data_path='rotation_euler',frame=frame)
        mph=speed(frame)*3.6
        dials=(rad(135.-mph*1.42),rad(109.-31.*segment(frame,28,40)-mph*.517),rad(48.))
        for o,q0 in zip(needles,dials):
            o.rotation_euler.x=q0
            o.keyframe_insert(data_path='rotation_euler',index=0,frame=frame)
        for i,pedal in enumerate(pedals):
            pedal.rotation_euler.y=(-.123*(1-segment(frame,24,31)) if not i else -.119*segment(frame,32,41))
            pedal.keyframe_insert(data_path='rotation_euler',index=1,frame=frame)
    for ob in [path,rim,*needles,*wheels.values(),*pedals]:r._linear(ob)
    root['forward']='+X';root['distance_m']=3.5;root['hold_until']=32
    root['wheel_hub_m']=list(WHEEL);root['steering_radius_m']=RADIUS
    root['camera_carriage']=path.name
    scene.frame_set(1)
    bpy.context.view_layer.update()
    return root,rig
