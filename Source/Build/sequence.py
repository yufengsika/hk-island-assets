"""Blocking for the harbour short. Unit metres, filmback 36 mm."""
from stage import *
from mathutils import Quaternion
import riding, drive

def actor_cam(s,k,rig):
    # Keep the prop side of the actor readable. Camera path distance in metres.
    eye2,target2,focal2=riding.EYE_2
    eye4,target4,focal4=riding.EYE_4
    def path(i):
        t=(i-1)/71.;u=smooth(0.,1.,t)
        if k==2:
            eye=V((-2.29+.49*u,-4.92-.29*u,1.34-.18*u))
            focus=V((-.136+.20*u,-1.223+.54*u,.887-.063*u))
            return eye,focus,42.-3.6*u
        if k==3:
            v,targ,f=drive.CAMERA
            return V((-.541+.025*u,.21+.012*u,1.302+.009*u)),V((.74,-.632-.08*u,1.084+.021*u)),22.
        x=riding.travel(4,i)
        return V((-1.84+.48*u,-6.64+.24*u,1.265+.105*u)),V((-.38+x*.38,-.06-.945*u,1.078-.045*u)),36.+7.*u
    cam=camera(s,path)
    if k==3:
        cam.parent=rig.parent
        s.frame_set(1);bpy.context.view_layer.update()
    return path

def auto(s,k):
    root,rig=(drive if k==3 else riding).perform(k)
    path=actor_cam(s,k,rig)
    x,y,lens=path(1)
    base= WET/'pickup.png' if k==2 else ART/('bus.png' if k==3 else 'pier.png')
    # The creative framing is registered to the car, not to a geographic camera.
    if k==3:
        x=V((-.541,.21,1.302))
        y=V((.74,-.553,1.285))
        plate(base,x,y,19.7,far=32.,shadow=.89)
        bus_cross()
        for ob in s.objects:
            if ob.type=='MESH' and any(m and m.name=='M_Clear' for m in ob.data.materials):
                ob.visible_shadow=False
        material('Clear').node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.093
    if k==2:
        y=V((.21,-.98,1.31))
        plate(base,x,y,33.,far=32.,shadow=.40)
    if k==4:
        y=V((-.39,-.52,1.49))
        plate(base,x,y,32.8,far=37.,shadow=.37)
    sky(s,base,1.03)
    rig_light(s,(-.26,-.49,1.1),inside=k==3,scale=1.1)
    if k==3:
        la=light('Cross glass sun','AREA',(1.,.65,1.142),6,(1.,.81,.63),(-.15,-.4,1.13),1.1)
        la.data.use_shadow=False;la.parent=rig.parent
    else:
        l=light('Soft canopy reflection','AREA',(-.65,-4.63,2.58),218,(.76,.85,1),(0.,0.,.71),3.7)
        l.data.shape='RECTANGLE';l.data.size_y=.79;l.data.use_shadow=False
        # Fine beads on paint and on the silver roof.
        dots=Mesh('Needle_beads')
        rand=random.Random(732)
        for _ in range(737):
            px=rand.uniform(-.964,.384);py=rand.uniform(-.58,.58)
            u=2*(px+.97)/1.373-1
            z=1.466-.026*u**4+.041*(1.-(py/(.676-.026*u**4))**2)+.00042
            r=rand.uniform(.00086,.00294)
            dots.ell((px,py,z),(r,r,r*.75),'Silver',5,4)
        dots.finish().parent=rig.parent
    if k in (2,4):
        p=material('Clear').node_tree.nodes.get('Principled BSDF')
        p.inputs['Alpha'].default_value=.245
        q=occlusion('UnderbodyBounce',0.,0.,3.41,1.62,.947,.003)
        q.parent=rig.parent
        for a in (-1.34,1.34):
            for b in (-.73,.73):
                occlusion('TyreShadow',a,b,.42,.295,.92,.008).parent=rig.parent
        for n in ('Foot.L','Foot.R'):
            g=occlusion('StepContact',0.,0.,.36,.22,.67,.0045)
            for i in range(1,73):
                p=V(acting.point(riding.solve(k,i)[0],n))
                g.location=(p.x+.04+riding.travel(k,i),p.y,.004)
                r=max(.005,1.-smooth(.11,.28,p.z));g.scale=(r,r,1)
                g.keyframe_insert(data_path='location',frame=i);g.keyframe_insert(data_path='scale',frame=i)
    return rig

def bus_cross():
    """A left-moving bus crosses the near lane. Camera sees the curb side through the windshield."""
    root=empty('HK_Island_Bus')
    # Side viewed along +X. Body local Y forward.
    pal.update({'Sunbus':('edae22',.33,.24),'Oceanbus':('154678',.32,.26),'BGlass':('1b353e',.105,.52),'Bframe':('111f23',.51,.25)})
    b=Mesh('Island_15')
    b.box((0,0,1.26),(2.363,11.8,2.02),'Sunbus')
    b.box((0,0,2.856),(2.35,11.764,2.475),'Bframe')
    b.box((0,0,4.159),(2.32,11.613,.21),'SandGold')
    for f in (-1,1):
        b.box((f*1.19,0,2.47),(.049,11.672,.462),'Sunbus')
        b.box((f*1.19,0,.55),(.049,11.704,.47),'Oceanbus')
        b.box((f*1.199,0,.807),(.041,11.752,.118),'Red')
        b.box((f*1.185,0,3.958),(.051,11.70,.17),'Sunbus')
        for j in range(9):
            y=-5.157+j*1.293
            for z in (1.73,3.286):
                b.box((1.190*f,y,z),(.054,1.262,1.116),'Bframe')
                b.box((1.223*f,y,z),(.021,1.168,1.035),'BGlass')
                b.box((1.242*f,y,z+.274),(.015,1.199,.027),'Graphite')
                b.box((1.242*f,y+.426,z-.11),(.015,.03,.775),'ShadeGlass')
        for u in (4.84,-.34):
            for j in (-1,1):
                b.box((f*1.237,u+j*.292,1.31),(.039,.58,1.991),'Graphite')
                b.box((f*1.265,u+j*.292,1.33),(.023,.494,1.78),'BGlass')
        for y in (-4.471,-3.025,3.44):
            b.tube((f*.87,y,.531),(f*1.268,y,.531),.524,'Tread',40)
            b.tube((f*1.23,y,.531),(f*1.287,y,.531),.323,'Silver',32)
            b.tube((f*1.28,y,.531),(f*1.322,y,.531),.17,'Steel',24)
            b.ring((f*1.31,y,.531),(1,0,0),.221,.048,'Black',32,5)
        for z in (1.79,3.224):
            b.box((0.,5.90*f,z),(2.22,.045,1.22),'BGlass')
        for x in (-.95,.95):b.box((x,f*5.944,1.015),(.145,.059,.714),'RedLight')
    b.finish(.014,parent=root)
    for i in range(1,73):
        t=(i-1)/24;root.location=(8.38,-.53+5.3*t+.53*t*t,0)
        root.keyframe_insert(data_path='location',frame=i)

def prepare(s,k):
    if k in (2,3,4):auto(s,k)
    else:
        import waterfront
        waterfront.takes(s,k)
