"""Studio for a linked sequence of acted Blender scenes: foreground geometry in metres, +Z up."""
from studio import *
import acting
import os,subprocess as sp,time
ART=Path('Source/Study/Central')
WET=Path('Source/Stage')
N=72
START=time.time()
def lerp(a,b,t):return a*(1-t)+t*b
def smooth(a,b,x):
    u=max(0.,min(1.,(x-a)/(b-a)))
    return u*u*(3-2*u)
def opt(o,name,x):
    if hasattr(o,name):
        try:setattr(o,name,x)
        except (TypeError,ValueError):pass
def project(s,res=960,spp=2,ray=False,blur=False):
    s.render.engine='BLENDER_EEVEE'
    s.render.resolution_x=res;s.render.resolution_y=round(res*9/16)
    s.render.resolution_percentage=100
    s.render.fps=24;s.render.fps_base=1
    s.frame_start=1;s.frame_end=N
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=5
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=0.
    e=s.eevee
    for name,v in [('taa_render_samples',spp),('use_raytracing',ray),('use_shadow_jitter_viewport',False),('use_gtao',True),('volumetric_tile_size','8'),('volumetric_samples',16),('shadow_pool_size','256')]:opt(e,name,v)
    opt(s.render,'use_motion_blur',blur);opt(s.render,'motion_blur_shutter',.32)
    print('STAGE ENGINE',s.render.engine,'size',res,'samples',spp,'ray',getattr(e,'use_raytracing',False),'shutter',getattr(s.render,'use_motion_blur',False),'Blender',bpy.app.version_string,flush=True)
def camera(s,path):
    cd=bpy.data.cameras.new('Filmback_36')
    cd.clip_start=.018;cd.clip_end=5000;cd.sensor_width=36.;cd.sensor_fit='HORIZONTAL'
    cam=bpy.data.objects.new('Tracking',cd);s.collection.objects.link(cam)
    cam.rotation_mode='QUATERNION';s.camera=cam
    for i in range(1,N+1):
        eye,target,lens=path(i)
        cam.location=eye;cam.rotation_quaternion=(V(target)-V(eye)).to_track_quat('-Z','Y')
        cam.keyframe_insert(data_path='location',frame=i)
        cam.keyframe_insert(data_path='rotation_quaternion',frame=i)
        cd.lens=lens;cd.keyframe_insert(data_path='lens',frame=i)
    s.frame_set(1);bpy.context.view_layer.update()
    return cam
def sky(s,src,brightness=.64,evening=False):
    world=bpy.data.worlds.new('City radiance');s.world=world;world.use_nodes=True
    n=world.node_tree.nodes;l=world.node_tree.links;b=n['Background']
    m=n.new('ShaderNodeTexEnvironment')
    m.image=bpy.data.images.load(str(src.resolve()),check_existing=True)
    tc=n.new('ShaderNodeTexCoord')
    rot=n.new('ShaderNodeMapping');rot.inputs['Rotation'].default_value=(.024,.046,1.36)
    l.new(tc.outputs['Generated'],rot.inputs[0]);l.new(rot.outputs[0],m.inputs[0])
    l.new(m.outputs[0],b.inputs[0]);b.inputs[1].default_value=brightness
def rig_light(s,center=(0.,1.,1.),inside=False,evening=False,scale=1.):
    p=V(center)
    shade=.58 if inside else (.54 if evening else 1.)
    sun=light('West through cloud','SUN',p+V((-6,3.4,6.7)),2.26*shade,(1.,.818,.616),p)
    sun.data.angle=.082
    key=light('Sky fill','AREA',p+V((3.4,-3.,5.3))*scale,271*shade*scale**2,(.73,.855,1.),p,5.6*scale)
    edge=light('Sunlit rim','AREA',p+V((-2,3.,2.8))*scale,454*shade*scale**2,(1.,.72,.43),p,2.8*scale)
    edge.data.use_shadow=False;key.data.use_shadow=False
    fill=light('Warm reflected pavement','AREA',p+V((-3,-1.,1.6))*scale,66*shade*scale**2,(1.,.816,.596),p,2.79*scale); fill.data.use_shadow=False
def plate(src,eye,focus,lens,far=42.,bottom=0.,shadow=.6,widen=1.,contact=True):
    # Intersect the image rays with real ground first, then an upright far-field cyclorama.
    # This keeps the feet on the moving street under a real perspective dolly.
    eye=V(eye); rot=(V(focus)-eye).to_track_quat('-Z','Y').to_matrix()
    m=bpy.data.meshes.new('Street_projection')
    pts=[];uv=[];f=[]
    # Add two upright street fronts. Their intersections with the paving follow the vanishing point.
    # The end of the street is upright too: shadow-casting pavement must never climb a facade.
    width=111 if src.stem=='rainstreet' else 2
    height=121
    sidesteps=(5.36,4.21)
    for j in range(height):
        v=.5+((j/(height-1))-.5)*1.46
        for i in range(width):
            u=.5+(i/(width-1)-.5)*1.5
            d=rot@V(((u-.5)*36./lens*widen,(v-.5)*20.25/lens*widen,-1))
            depth=min(far,(bottom-eye.z)/d.z) if d.z<-.00001 else far
            if src.stem=='rainstreet':
                depth=min(depth,sidesteps[d.x>0]/max(abs(d.x),.0001))
            pts.append(eye+d*depth);uv.append((u,v))
            if j and i:
                k=j*width+i
                f.append((k-width-1,k-width,k,k-1))
    m.from_pydata(pts,[],f);m.update()
    lyr=m.uv_layers.new()
    for loop in m.loops:lyr.data[loop.index].uv=uv[loop.vertex_index]
    obj=bpy.data.objects.new('Wet road and skyline',m);s=bpy.context.scene;s.collection.objects.link(obj)
    obj.visible_shadow=False
    mat=bpy.data.materials.new('Painted city • camera projection');mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links
    n.clear();out=n.new('ShaderNodeOutputMaterial')
    tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(src.resolve()),check_existing=True)
    tex.extension='EXTEND';tex.interpolation='Linear'
    # Fixed pinhole source. Divide in shader rather than interpolating across the depth break.
    src_cam=empty('Plate lens',eye)
    src_cam.rotation_mode='QUATERNION';src_cam.rotation_quaternion=rot.to_quaternion()
    tc=n.new('ShaderNodeTexCoord');tc.object=src_cam
    sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sep.inputs[0])
    z=n.new('ShaderNodeCombineXYZ')
    for j in range(3):l.new(sep.outputs[2],z.inputs[j])
    div=n.new('ShaderNodeVectorMath');div.operation='DIVIDE'
    l.new(tc.outputs['Object'],div.inputs[0]);l.new(z.outputs[0],div.inputs[1])
    sc=n.new('ShaderNodeVectorMath');sc.operation='MULTIPLY_ADD'
    sc.inputs[1].default_value=(-lens/(36.*widen),-lens/(20.25*widen),0.)
    sc.inputs[2].default_value=(.5,.5,0.)
    l.new(div.outputs[0],sc.inputs[0]);l.new(sc.outputs[0],tex.inputs[0])
    em=n.new('ShaderNodeEmission')
    l.new(tex.outputs[0],em.inputs['Color'])
    if contact:
        diff=n.new('ShaderNodeBsdfDiffuse')
        diff.inputs[0].default_value=(1,1,1,1)
        rgb=n.new('ShaderNodeShaderToRGB');l.new(diff.outputs[0],rgb.inputs[0])
        rng=n.new('ShaderNodeMapRange')
        for q,val in enumerate([.16,.59,shadow,1.]):rng.inputs[q+1].default_value=val
        l.new(rgb.outputs['Color'],rng.inputs[0])
        pos=n.new('ShaderNodeNewGeometry');split=n.new('ShaderNodeSeparateXYZ')
        l.new(pos.outputs['Position'],split.inputs[0])
        mask=n.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.inputs[1].default_value=bottom+.01
        l.new(split.outputs['Z'],mask.inputs[0])
        mx=n.new('ShaderNodeMath');mx.operation='MAXIMUM';l.new(mask.outputs[0],mx.inputs[0]);l.new(rng.outputs[0],mx.inputs[1])
        l.new(mx.outputs[0],em.inputs[1])
    if src.stem=='rainstreet' and contact:
        # Pavement under the shoes is a shallow, partial mirror.
        # Reflected geometry is the same animated rig mirrored in world Z.
        root=empty('Waterline reflecting plane')
        for ob in list(s.objects):
            if ob==obj or ob.type!='MESH' or not any(mod.type=='ARMATURE' for mod in ob.modifiers):continue
            mod=ob.modifiers.new('Reflection in pavement','MIRROR')
            mod.use_axis=(False,False,True);mod.use_mirror_merge=False;mod.mirror_object=root
        fac=n.new('ShaderNodeMapRange')
        for q,val in enumerate([bottom+.002,bottom+.03,.142,.0]):fac.inputs[q+1].default_value=val
        l.new(split.outputs['Z'],fac.inputs[0])
        tr=n.new('ShaderNodeBsdfTransparent')
        tr.inputs[0].default_value=(.57,.69,.78,1.)
        mm=n.new('ShaderNodeMixShader')
        l.new(fac.outputs[0],mm.inputs[0]);l.new(em.outputs[0],mm.inputs[1]);l.new(tr.outputs[0],mm.inputs[2])
        l.new(mm.outputs[0],out.inputs[0]);mat.surface_render_method='BLENDED'
    else:l.new(em.outputs[0],out.inputs['Surface'])
    m.materials.append(mat)
    return obj
def occlusion(name,x,y,wx,wy,amount=.6,z=.006):
    # A smooth near-contact term. Directional shadows come from the sun.
    m=bpy.data.meshes.new(name);m.from_pydata([(-wx,-wy,0),(wx,-wy,0),(wx,wy,0),(-wx,wy,0)],[],[(0,1,2,3)])
    layer=m.uv_layers.new()
    for i,uv in enumerate(((0,0),(1,0),(1,1),(0,1))):layer.data[i].uv=uv
    obj=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(obj);obj.visible_shadow=False;obj.location=(x,y,z)
    mat=bpy.data.materials.new('Penumbra '+name);mat.use_nodes=True;mat.surface_render_method='BLENDED'
    n=mat.node_tree.nodes;l=mat.node_tree.links
    out=n['Material Output'];t=n.new('ShaderNodeTexCoord');dist=n.new('ShaderNodeVectorMath');dist.operation='DISTANCE'
    l.new(t.outputs['UV'],dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,0)
    r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHERSTEP';r.inputs[2].default_value=.49;r.inputs[3].default_value=1.-amount;r.inputs[4].default_value=1.
    l.new(dist.outputs[1],r.inputs[0]);e=n.new('ShaderNodeBsdfTransparent')
    dark=n.new('ShaderNodeEmission');dark.inputs[0].default_value=(.001,.0025,.003,1)
    mix=n.new('ShaderNodeMixShader');l.new(r.outputs[0],mix.inputs[0]);l.new(dark.outputs[0],mix.inputs[1]);l.new(e.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
    m.materials.append(mat)
    return obj
def footcontact(shot,origin=(0,0,0),heading=0):
    for side in ['L','R']:
        o=occlusion('Sole '+side,0,0,.22,.378,.85)
        o.rotation_euler.z=heading
        for i in range(1,73):
            p=V(acting.point(acting.pose(shot,i),'Foot.'+side))
            off=V((p.x,p.y+.06,.003))
            o.location=V(origin)+Mat.Rotation(heading,3,'Z')@off
            w=1-smooth(.09,.21,p.z)*.91;o.scale=(w,w,1)
            o.keyframe_insert(data_path='location',frame=i);o.keyframe_insert(data_path='scale',frame=i)
def walk(s):
    rig=acting.perform(1)
    footcontact(1)
    sh=occlusion('Reflected light falloff',0.,0.,.82,.56,.50,.001)
    for i in range(1,73):
        sh.location=(.112,3.*(i-1)/71,.0017)
        sh.keyframe_insert(data_path='location',frame=i)
    src=WET/'rainstreet.png'
    def path(i):
        t=(i-1)/71;u=smooth(0,1,t)
        y=(i-1)*3./71
        eye=V((1.877-.091*u,-6.42+.29*t,1.120+.002*sin(i*.375)))
        focus=V((1.814-.164*u,y,.914+.015*u))
        return eye,focus,34.8+5.3*u
    camera(s,path)
    eye,focus,lens=path(1)
    plate(src,eye,(1.803,0.,1.22),31.7,far=34.,shadow=.3)
    sky(s,src,.39)
    rig_light(s,(0,1.5,.92))
    for name,gain in [('West through cloud',.72),('Sunlit rim',.87),('Sky fill',.6)]:
        bpy.data.lights[name].energy*=gain
    return rig
def build(shot,res=960,samples=2,ray=False,blur=False):
    clean();s=bpy.context.scene;project(s,res,samples,ray,blur)
    if shot==1:walk(s)
    else:
        import sequence
        sequence.prepare(s,shot)
    s.frame_set(1);bpy.context.view_layer.update()
    print('ASSET BUILD',shot,'time',round(time.time()-START,2),len(s.objects),'objects',flush=True)
    return s
def save(s,shot):
    p=OUT/'Blender';p.mkdir(parents=True,exist_ok=True)
    s.render.filepath='//Images/Central_'
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str((p/f'Central_{shot:02}.blend').resolve()),compress=True)
def sample_camera(s,shot):
    rows=[]
    for i in range(1,N+1):
        s.frame_set(i)
        cam=s.camera;vd=cam.matrix_world.inverted()
        projection=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1920,y=1080)@vd
        m=np.array(projection).tolist()
        soles={}
        if shot==1:
            pose=acting.pose(shot,i)
            for b in ('Foot.L','Foot.R'):
                soles[b]=list(map(float,acting.point(pose,b)))
        rows.append({'mat':m,'feet':soles})
    (OUT/f'path_{shot:02}.json').write_text(json.dumps(rows))
    s.frame_set(1)
def render_batch(s,shot,frames,folder):
    folder.mkdir(parents=True,exist_ok=True)
    s.render.filepath=str((folder/'c_').resolve())
    starts=time.time()
    if frames=='all':
        bpy.ops.render.render(animation=True)
    else:
        for j in frames:
            s.frame_set(j)
            s.render.filepath=str((folder/f'c_{j:04}.png').resolve())
            bpy.ops.render.render(write_still=True)
            print('FRAME',shot,j,'elapsed',round(time.time()-starts,2),flush=True)
    print('FINISHED',shot,'elapsed',round(time.time()-starts,2),flush=True)
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    req=json.loads(Path('Source/Stage/take.json').read_text())
    for shot in req['shots']:
        s=build(shot,req['width'],req['samples'],req.get('ray',False),req.get('blur',False))
        sample_camera(s,shot)
        if req.get('save',False):save(s,shot)
        folder=OUT/'Proof'/str(shot) if req['frames']!='all' else Path('/tmp/cut')/str(shot)
        render_batch(s,shot,req['frames'],folder)
