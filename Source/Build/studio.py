"""Small Blender mesh authoring helpers. Metres, Z up. All CPU work runs in an isolated runner."""
import bpy, bmesh, json, os, sys, math, random, mathutils, time, pathlib
import numpy as np
from math import pi, cos, sin, sqrt, atan2, radians, tau, floor, ceil, exp
from mathutils import Vector as V, Matrix as Mat, Euler
from pathlib import Path
OUT=Path('Dist'); SRC=Path('Source'); LOG=[]
def rgb(s):
    if isinstance(s,tuple):return s
    v=bytes.fromhex(s.lstrip('#'))
    return tuple(((c/255+.055)/1.055)**2.4 if c/255>.04045 else c/255/12.92 for c in v)
# sRGB base, roughness, metalness
pal={
'Calcite':('e5dcc6',.56,0),'Sandstone':('c9b99b',.61,0),'Pearl':('f3efe1',.32,.08),'Enamel':('f9f6ed',.23,.14),
'Concrete':('a7a499',.69,0),'Granite':('66675f',.49,.04),'Paver':('a89c8d',.72,0),'Asphalt':('3d4143',.83,.02),
'PortGreen':('226859',.29,.24),'Verdigris':('78a792',.38,.21),'Canopy':('377d71',.34,.39),'Tile':('14544c',.19,.12),'TileLight':('246960',.21,.12),
'DarkJade':('114b47',.27,.38),'Aqua':('72b8b2',.27,.17),'Glass':('325968',.15,.52),'DeepGlass':('192d38',.13,.47),
'OfficeBlue':('517d8c',.16,.54),'Curtain':('6993a0',.18,.54),'ShadeGlass':('2e505d',.21,.42),'IceGlass':('8faeb5',.18,.47),
'Clear':('9bc0c6',.12,.06),'Shadow':('162227',.49,.16),'Steel':('939f9f',.28,.74),'Silver':('c5cccb',.25,.67),
'PaintedSilver':('c8d1d1',.22,.49),'Rim':('bcc2c0',.21,.84),'Chrome':('ced8db',.13,.89),'Aluminium':('8d9799',.32,.66),
'Gold':('b59761',.24,.73),'Brass':('927446',.35,.64),'Copper':('82452d',.4,.5),'Graphite':('353c41',.33,.58),
'Black':('10181b',.33,.1),'Seal':('1b2021',.49,.0),'Rubber':('202526',.62,0),'Tread':('303332',.59,.03),
'Red':('b91820',.21,.38),'Cherry':('cf1320',.18,.34),'RedDark':('6c1119',.26,.28),'Vermilion':('bd3729',.27,.19),'RedLight':('f03228',.17,.17),
'Orange':('ec5f25',.34,.04),'Amber':('ffab31',.26,.16),'Yellow':('ffcc4d',.32,.04),'SandGold':('ccaa6d',.29,.38),
'LED':('fff5da',.2,.09),'Signal':('72f7b4',.26,.11),'Screen':('091820',.21,.37),'Panel':('153d52',.32,.31),
'Navy':('133146',.37,.16),'Blue':('235789',.29,.14),'Sky':('6fbdc1',.26,.13),'Paper':('f3eedd',.7,.0),
'Oak':('b9834c',.39,.01),'Teak':('915532',.34,0),'Walnut':('673e29',.29,0),'Leather':('4d3a30',.48,0),
'Fabric':('384650',.69,0),'Mesh':('48585e',.76,.01),'Felt':('51646c',.79,.02),'Moss':('43592d',.67,0),'Leaf':('658349',.49,0),
'Terrazzo':('c4bcae',.48,0),'Water':('25596a',.14,.31),'RoadPaint':('e4d6aa',.65,0),'Backdrop':('9ba6a6',.79,0)}
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.render.fps=24
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except:pass
def material(k):
    m=bpy.data.materials.get('M_'+k)
    if m:return m
    col,rough,metal=pal[k];color=(*rgb(col),1)
    m=bpy.data.materials.new('M_'+k);m.use_nodes=True;m.diffuse_color=color
    p=m.node_tree.nodes.get('Principled BSDF')
    for key,val in [('Base Color',color),('Metallic',metal),('Roughness',rough)]:p.inputs[key].default_value=val
    if k in ['Red','Cherry','PaintedSilver','RedDark','Tile','TileLight','Enamel','Teak','Screen','Glass','Curtain','OfficeBlue','IceGlass']:
        p.inputs['Coat Weight'].default_value=.38;p.inputs['Coat Roughness'].default_value=.14
    if k=='Clear':
        p.inputs['Alpha'].default_value=.36;p.inputs['Transmission Weight'].default_value=.45
        m.surface_render_method='BLENDED'
    if k in ['LED','RedLight','Signal','Amber']:
        p.inputs['Emission Color'].default_value=color;p.inputs['Emission Strength'].default_value=.72 if k!='LED' else 1.45
    return m
class Mesh:
    def __init__(s,name):
        s.name=name;s.verts=[];s.faces=[];s.tags=[];s.smooth=[];s.mx=Mat.Identity(4)
    def add(s,v,f,k,smooth=False):
        if not v:return
        n=len(s.verts);s.verts.extend(tuple(s.mx@V(p)) for p in v)
        for j,face in enumerate(f):
            if len(face)<3:continue
            s.faces.append(tuple(i+n for i in face))
            s.tags.append(k if isinstance(k,str) else k[j])
            s.smooth.append(smooth if isinstance(smooth,bool) else smooth[j])
    def box(s,o,d,k,rot=None):
        a,b,c=(max(abs(t),.00004)*.5 for t in d)
        p=V(o);pts=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
        if rot is None:v=[p+V(t) for t in pts]
        else:
            z=(Euler(rot).to_matrix() if not hasattr(rot,'to_3x3') else rot.to_3x3());v=[p+z@V(t) for t in pts]
        s.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    def rail(s,a,b,w,h,k):
        ab=V(b)-V(a)
        if ab.length<.0001:return
        s.box((V(b)+V(a))*.5,(ab.length,w,h),k,ab.to_track_quat('X','Z').to_matrix())
    def tube(s,a,b,r,k,n=16,r2=None):
        p=V(a);v=V(b)-p
        if v.length<.00001:return
        m=v.to_track_quat('Z','Y').to_matrix();u=m@V((1,0,0));w=m@V((0,1,0));r2=r if r2 is None else r2
        pts=[p+v*j+(u*cos(tau*i/n)+w*sin(tau*i/n))*(r2 if j else r) for j in range(2) for i in range(n)]
        s.add(pts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))],k,[True]*n+[False,False])
    def cyl(s,x,y,z,r,h,k,n=16,r2=None):
        s.tube((x,y,z-h*.5),(x,y,z+h*.5),r,k,n,r2)
    def path(s,p,r,k,n=12,loop=False):
        pts=[V(a) for a in p];v=[];faces=[];prev=None
        for j,q in enumerate(pts):
            d=(pts[(j+1)%len(pts) if loop else min(j+1,len(pts)-1)]-pts[j-1 if loop else max(j-1,0)]).normalized()
            if prev is None:prev=d.orthogonal().normalized()
            v2=d.cross(prev).normalized();prev=v2.cross(d).normalized()
            v.extend(q+r*(prev*cos(i*tau/n)+v2*sin(i*tau/n)) for i in range(n))
        for j in range(len(pts) if loop else len(pts)-1):
            for i in range(n):
                a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,(b+n)%len(v),(a+n)%len(v)))
        if not loop:faces+=[tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))]
        s.add(v,faces,k,True)
    def ring(s,o,normal,rad,r,k,n=32,m=10):
        mat=V(normal).to_track_quat('Z','Y').to_matrix()
        s.path([V(o)+mat@V((rad*cos(i*tau/n),rad*sin(i*tau/n),0)) for i in range(n)],r,k,m,True)
    def prism(s,loop,a,b,k,axis=2):
        if len(loop)<3:return
        n=len(loop)
        if tuple(loop[0])==tuple(loop[-1]):loop=loop[:-1];n-=1
        def put(p,z):
            q=list(p);q.insert(axis,z);return q
        s.add([put(p,z) for z in (a,b) for p in loop],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))],k)
    def ell(s,c,r,k,n=20,m=12):
        v=[];f=[]
        for h in range(1,m):
            a=pi*(h/m-.5)
            for i in range(n):
                t=i*tau/n;v.append((c[0]+r[0]*cos(a)*cos(t),c[1]+r[1]*cos(a)*sin(t),c[2]+r[2]*sin(a)))
        for j in range(m-2):
            for i in range(n):
                x=j*n+i;y=j*n+(i+1)%n;f.append((x,y,y+n,x+n))
        z=len(v);v.extend([(c[0],c[1],c[2]-r[2]),(c[0],c[1],c[2]+r[2])])
        for i in range(n):
            h=(m-2)*n;f.extend([(z,(i+1)%n,i),(h+i,h+(i+1)%n,z+1)])
        s.add(v,f,k,True)

    def finish(s,bevel=0,pivot=(0,0,0),parent=None,norm=True,uv=True):
        if not s.verts:return None
        mesh=bpy.data.meshes.new(s.name)
        mesh.from_pydata([V(p)-V(pivot) for p in s.verts],[],s.faces)
        tags=list(dict.fromkeys(s.tags)); lookup={k:i for i,k in enumerate(tags)}
        for k in tags:mesh.materials.append(material(k))
        mesh.polygons.foreach_set('material_index',[lookup[k] for k in s.tags])
        mesh.polygons.foreach_set('use_smooth',s.smooth)
        mesh.validate();mesh.update()
        if norm:
            bm=bmesh.new();bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            for e in bm.edges:
                if len(e.link_faces)==2 and e.calc_face_angle(0)>radians(38):e.smooth=False
            bm.to_mesh(mesh);bm.free()
        if uv:
            layer=mesh.uv_layers.new(name='UV0')
            v=mesh.vertices
            for face in mesh.polygons:
                n=face.normal.absolute() if hasattr(face.normal,'absolute') else [abs(t) for t in face.normal]
                i,j=((0,1) if n[2]>=max(n[0],n[1]) else (1,2) if n[0]>n[1] else (0,2))
                for l in face.loop_indices:
                    point=v[mesh.loops[l].vertex_index].co
                    layer.data[l].uv=(point[i],point[j])
        mesh.update()
        ob=bpy.data.objects.new(s.name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.location=pivot
        if parent:ob.parent=parent
        if bevel>0:
            mod=ob.modifiers.new('EdgeRadius','BEVEL');mod.width=bevel;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.55;mod.harden_normals=True
            wn=ob.modifiers.new('SurfaceNormals','WEIGHTED_NORMAL');wn.keep_sharp=True
        return ob
def empty(name,loc=(0,0,0)):
    obj=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(obj);obj.location=loc;return obj
def bound(objects=None):
    objects=bpy.context.scene.objects if objects is None else objects
    bpy.context.view_layer.update()
    pts=np.array([tuple(obj.matrix_world@V(t)) for obj in objects if obj.type=='MESH' for t in obj.bound_box])
    return pts.min(axis=0),pts.max(axis=0)
def keydraw(obj,field,seq):
    for f,val in seq:
        setattr(obj,field,val);obj.keyframe_insert(data_path=field,frame=f,group=obj.name)
    bpy.context.scene.frame_set(1)
def text3(label,body,xyz,size,k,rot=(pi/2,0,0),font=None,depth=.005):
    curve=bpy.data.curves.new(label,'FONT');curve.body=body;curve.size=size;curve.align_x='CENTER';curve.align_y='CENTER'
    curve.extrude=depth;curve.bevel_depth=depth*.28;curve.bevel_resolution=1;curve.resolution_u=3
    if font:curve.font=font
    ob=bpy.data.objects.new(label,curve);bpy.context.scene.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler=rot
    ob.data.materials.append(material(k));bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    geom=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    obj=bpy.data.objects.new(label+'_Mesh',geom);bpy.context.scene.collection.objects.link(obj);obj.matrix_world=ob.matrix_world.copy()
    bpy.data.objects.remove(ob,do_unlink=True)
    return obj
def cjk():
    p=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    if p.exists():return bpy.data.fonts.load(str(p),check_existing=True)
    if Path('/tmp/HKFont.otf').exists():return bpy.data.fonts.load('/tmp/HKFont.otf',check_existing=True)
    return None
def export(cat,id,title,comments='',fbx=True,rig=False,animated=False,extras=None,source='Original',check=True):
    scene=bpy.context.scene;scene.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    objs=[o for o in scene.objects if o.type in ('MESH','EMPTY','ARMATURE')]
    assert len(objs)>0
    for obj in objs:
        if obj.type=='MESH' and obj.modifiers and not rig:
            n=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg,preserve_all_data_layers=True)
            obj.modifiers.clear();obj.data=n
        if obj.type=='MESH':
            if any(len(p.vertices)>4 for p in obj.data.polygons) and any(k.name in ('M_Calcite','M_Terrazzo','M_Oak','M_Asphalt','M_Walnut') for k in obj.data.materials):
                tmp=bmesh.new();tmp.from_mesh(obj.data);bmesh.ops.triangulate(tmp,faces=[p for p in tmp.faces if len(p.verts)>4],ngon_method='EAR_CLIP');tmp.to_mesh(obj.data);tmp.free();obj.data.update()
            for p in obj.data.vertices:
                if not all(math.isfinite(q) for q in p.co):raise ValueError(obj.name+' invalid position')
        obj.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    lo,hi=bound(objs)
    info={'id':id,'category':cat,'name':title,'description':comments,'source':source,'dimensions_m':np.round(hi-lo,5).tolist(),'bounds_m':[np.round(q,5).tolist() for q in (lo,hi)],'parts':[o.name for o in objs if o.type=='MESH'],'materials':sorted({m.name for o in objs if o.type=='MESH' for m in o.data.materials if m}),'fbx':fbx}
    if extras:info.update(extras)
    LOG.append(info)
    parent=OUT/'GLB'/cat;parent.mkdir(parents=True,exist_ok=True)
    print('Write',id,info['dimensions_m'],len(objs),'objects',flush=True)
    glb=parent/(id+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_animations=animated,export_apply=False,export_skins=True,export_cameras=False,export_lights=False,export_materials='EXPORT',export_texcoords=True,export_tangents=True,export_normals=True,export_image_format='AUTO',export_copyright='HK Island Assets | '+source)
    if fbx:
        parent=OUT/'FBX'/cat;parent.mkdir(parents=True,exist_ok=True)
        target=parent/(id+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(target.resolve()),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',bake_space_transform=False,mesh_smooth_type='FACE',use_custom_props=True,use_mesh_modifiers=False,add_leaf_bones=False,armature_nodetype='NULL',primary_bone_axis='X',secondary_bone_axis='Z',bake_anim=False,object_types={'MESH','EMPTY','ARMATURE'},path_mode='STRIP')
        assert target.is_file() and target.stat().st_size>2000
    return info
def light(name,kind,at,energy,color,target=(0,0,0),radius=2):
    l=bpy.data.lights.new(name,kind);l.energy=energy;l.color=color
    if kind=='AREA':l.shape='DISK';l.size=radius
    if kind=='SUN':l.angle=.075
    o=bpy.data.objects.new(name,l);bpy.context.scene.collection.objects.link(o)
    o.location=at;o.rotation_euler=(V(target)-V(at)).to_track_quat('-Z','Y').to_euler()
    return o
def render(id,eye,focus,lens=48,size=1060,ratio=1.72,floor_z=-.008,env='cool',samples=5,back=True,inspect=None):
    import contextlib
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.use_denoising=True;scene.cycles.samples=samples
    scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2;scene.cycles.transparent_max_bounces=5
    scene.render.resolution_x=size;scene.render.resolution_y=round(size/ratio);scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    camdata=bpy.data.cameras.new('Proof');camdata.lens=lens;camdata.clip_start=.02;camdata.clip_end=15000
    cam=bpy.data.objects.new('Proof',camdata);scene.collection.objects.link(cam)
    cam.location=eye;cam.rotation_euler=(V(focus)-V(eye)).to_track_quat('-Z','Y').to_euler();scene.camera=cam
    world=bpy.data.worlds.new('Harbour sky');scene.world=world;world.use_nodes=True
    nodes=world.node_tree.nodes;links=world.node_tree.links;bg=nodes['Background']
    sky=nodes.new('ShaderNodeTexSky')
    for kind in ('NISHITA','MULTIPLE_SCATTERING','SINGLE_SCATTERING'):
        try:sky.sky_type=kind;break
        except:pass
    for key,val in [('sun_elevation',radians(33)),('sun_rotation',radians(223)),('sun_disc',False),('altitude',7.),('air_density',1.1),('dust_density',1.9),('aerosol_density',1.9)]:
        if hasattr(sky,key):setattr(sky,key,val)
    links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.37
    outdoors=env in ['motor','day','build','glass']
    if outdoors:
        import subprocess
        hd='modern_buildings_2' if env in ['day','motor','build'] else 'canary_wharf'
        local='/tmp/'+hd+'.hdr'
        if not os.path.exists(local):
            subprocess.run(['curl','-LfSs','--max-time','25','--retry','1','-o',local,'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/'+hd+'_2k.hdr'])
        if os.path.exists(local):
            e=nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(local,check_existing=True)
            coords=nodes.new('ShaderNodeTexCoord');rot=nodes.new('ShaderNodeMapping')
            rot.inputs['Rotation'].default_value=(0,0,1.254)
            links.new(coords.outputs['Generated'],rot.inputs[0]);links.new(rot.outputs[0],e.inputs[0])
            path=nodes.new('ShaderNodeLightPath');mix=nodes.new('ShaderNodeMixRGB')
            mix.inputs[2].default_value=(.46,.625,.753,1)
            links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);links.new(e.outputs[0],mix.inputs[1]);links.new(mix.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.72
        scene.view_settings.view_transform='AgX'
        try:scene.view_settings.look='AgX - High Contrast'
        except:pass
    sun=light('Sun','SUN',(-6.3,-5,5.73),3.05 if outdoors else 4.6,(1,.868,.68))
    lo,hi=bound();scale=max(hi-lo);cen=V(focus)
    if back:
        b=Mesh('Stage')
        b.box((0,0,floor_z-.08),(scale*16,scale*16,.16),'Asphalt' if env=='motor' else ('Terrazzo' if env=='day' else 'Backdrop'))
        if env=='motor':physical_texture('Asphalt','asphalt_02',3.36)
        if env=='day':physical_texture('Terrazzo','concrete_floor_01',3.12)
        b.finish(0,uv=False)
    if scale<35 and not outdoors:
        light('Softbox','AREA',cen+V((.4,-.5,.75))*scale,scale*scale*24,(1,.915,.82),cen,scale*.9)
        light('Blue rim','AREA',cen+V((-.7,.7,.5))*scale,scale*scale*32,(.7,.89,1),cen,scale*.8)
    if env=='motor':
        v=(V(eye)-cen).normalized();p0=cen+V((v.x,v.y,.38))*scale*1.13
        light('Broad_Reflector','AREA',p0,scale*scale*18.8,(.79,.882,1),cen,scale*1.39)
        light('Studio_Strip','AREA',cen+V((0,1.125,.663))*scale,scale*scale*14.82,(1,.919,.8),cen,scale*.693)
        light('Edge_Strip','AREA',cen+V((1.16,-.283,.31))*scale,scale*scale*8.56,(1,.906,.794),cen,scale*.89)
        try:scene.view_settings.look='AgX - Medium High Contrast'
        except:pass
    if env=='arcade':
        for y in (-32.4,-29.2,-26,-21,-17,-11,-6):
            light('Warm_tube','AREA',(9.17,y,3.02),92,(1,.915,.82),(8,y,0),2.67)
        light('Counterlight','AREA',(7,-28,2.33),38,(1,.82,.59),(7,-31,1.2),1.65)
    scene.view_settings.exposure=.33 if env=='arcade' else (-.27 if env=='motor' else -.47 if outdoors else -.04)
    folder=OUT/'Previews';folder.mkdir(exist_ok=True);scene.render.filepath=str((folder/(id+'.png')).resolve())
    print('Studio proof',id,flush=True)
    bpy.ops.render.render(write_still=True)
    if inspect:inspect(scene,cam)
    for o in list(scene.objects):
        if o.type in ('CAMERA','LIGHT') or o.name=='Stage':bpy.data.objects.remove(o,do_unlink=True)
def finish():
    (OUT/'assets.json').write_text(json.dumps(LOG,indent=2,ensure_ascii=False))
    (OUT/'materials.json').write_text(json.dumps({k:{'srgb':'#'+d[0],'roughness':d[1],'metallic':d[2]} for k,d in pal.items()},indent=2))
    print('Model count',len(LOG))
def physical_texture(key,asset,scale=2.4,kinds=('diff','nor_gl')):
    import subprocess
    mat=material(key);nodes=mat.node_tree.nodes;links=mat.node_tree.links;p=nodes.get('Principled BSDF')
    uv=nodes.new('ShaderNodeTexCoord');mapping=nodes.new('ShaderNodeMapping');links.new(uv.outputs['UV'],mapping.inputs['Vector'])
    mapping.inputs['Scale'].default_value=(1/scale,1/scale,1/scale)
    for kind in kinds:
        path=OUT/'Textures'/f'{asset}_{kind}_1k.jpg';path.parent.mkdir(exist_ok=True)
        if not path.exists():
            url='https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/'+asset+'/'+path.name
            if subprocess.run(['curl','-LsSf','--max-time','28','--retry','1',url,'-o',str(path)]).returncode:
                print('Texture unavailable',asset,kind);continue
        tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path.resolve()),check_existing=True)
        links.new(mapping.outputs[0],tex.inputs['Vector'])
        if kind=='diff':links.new(tex.outputs[0],p.inputs['Base Color'])
        if kind=='nor_gl':
            tex.image.colorspace_settings.name='Non-Color'
            nor=nodes.new('ShaderNodeNormalMap');nor.inputs['Strength'].default_value=.48
            links.new(tex.outputs['Color'],nor.inputs['Color']);links.new(nor.outputs[0],p.inputs['Normal'])
