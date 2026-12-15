"""Small Blender mesh authoring helpers. Metres, Z up. No network, rendering calls, or scene handlers."""
import bpy, bmesh, json, os, sys, math, random, mathutils, time, pathlib
import numpy as np
from math import pi, cos, sin, sqrt, atan2, radians, tau, floor, ceil, exp
from mathutils import Vector as V, Matrix as Mat, Euler
from pathlib import Path
SRC=Path(__file__).resolve().parent; OUT=SRC; LOG=[]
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

            normal=np.empty(len(mesh.polygons)*3,dtype='f')
            mesh.polygons.foreach_get('normal',normal)
            axis=np.abs(normal.reshape(-1,3)).argmax(axis=1)
            count=np.empty(len(mesh.polygons),dtype=np.int32);mesh.polygons.foreach_get('loop_total',count)
            track=np.repeat(axis,count)
            vertex=np.empty(len(mesh.vertices)*3,dtype='f');mesh.vertices.foreach_get('co',vertex)
            vi=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',vi)
            q=vertex.reshape(-1,3)[vi]
            coords=np.stack((np.where(track==0,q[:,1],q[:,0]),np.where(track==2,q[:,1],q[:,2])),axis=1)
            if hasattr(layer,'uv'):layer.uv.foreach_set('vector',coords.ravel())
            else:layer.data.foreach_set('uv',coords.ravel())
        mesh.update()
        ob=bpy.data.objects.new(s.name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.location=pivot
        if parent:ob.parent=parent
        if bevel>0:
            mod=ob.modifiers.new('EdgeRadius','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.55;mod.harden_normals=True
            wn=ob.modifiers.new('SurfaceNormals','WEIGHTED_NORMAL');wn.keep_sharp=True
        return ob
def empty(name,loc=(0,0,0)):
    obj=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(obj);obj.location=loc;obj.empty_display_type='PLAIN_AXES';obj.empty_display_size=.12;return obj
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
    obj=bpy.data.objects.new(label+'_Mesh',geom);obj['inscription']=body;bpy.context.scene.collection.objects.link(obj);obj.matrix_world=ob.matrix_world.copy()
    bpy.data.objects.remove(ob,do_unlink=True)
    return obj

P7_LOWER=.088
P7_UPPER=3.55
P7_ROOF=7.34
WATER_Z=-2.70
MOOR_X=22.56
MOOR_Y=14.02
LAND_X=5.96
SLOT=1.39
T='((frame-1.)/24.)'
SWAY=f'(.023*sin(1.14*{T})+.009*sin(1.83*{T}))'
HEAVE=f'(.036*sin(1.552*{T}+.53)+.018*sin(2.124*{T}-.29))'
PITCH=f'(.00275*sin(1.47*{T}+.22)+.00084*sin(2.45*{T}+.68))'
ROLL=f'(.0065*sin(1.08*{T}-.17)+.0021*sin(2.31*{T}))'
def cjk():
    """Use a local OFL font first. Linux builds may share one in a sibling directory."""
    paths=[SRC/'ref/NotoSansCJKhk-Bold.otf',
           SRC.parent/'marine/ref/NotoSansCJKhk-Bold.otf',
           SRC.parent/'vendors/ref/NotoSansCJKhk-Bold.otf',
           SRC.parent/'ref/NotoSansCJKhk-Bold.otf',
           SRC/'ref/NotoSansCJKtc-Bold.otf']
    if os.environ.get('HKI_CJK_FONT'):paths.insert(0,Path(os.environ['HKI_CJK_FONT']).expanduser())
    for name in paths:
        if name.is_file():
            try:return bpy.data.fonts.load(str(name),check_existing=True)
            except RuntimeError:continue
    if not getattr(cjk,'warned',False):
        print('Missing CJK font, using English inscriptions. Set HKI_CJK_FONT for bilingual lettering.',flush=True)
        cjk.warned=True
    return None

def physical_texture(key,asset,scale=2.4,kinds=('diff','nor_gl')):
    mat=material(key);nodes=mat.node_tree.nodes;links=mat.node_tree.links;p=nodes.get('Principled BSDF')
    uv=nodes.new('ShaderNodeTexCoord');mapping=nodes.new('ShaderNodeMapping')
    uv.location=(-1070,170);mapping.location=(-881,170)
    links.new(uv.outputs['UV'],mapping.inputs['Vector'])
    mapping.inputs['Scale'].default_value=(1/scale,1/scale,1/scale)
    for i,kind in enumerate(kinds):
        path=OUT/'textures'/f'{asset}_{kind}_1k.jpg'
        tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path),check_existing=True)
        tex.location=(-625,360-340*i);links.new(mapping.outputs[0],tex.inputs['Vector'])
        if kind=='diff':links.new(tex.outputs[0],p.inputs['Base Color'])
        if kind=='nor_gl':
            tex.image.colorspace_settings.name='Non-Color'
            nor=nodes.new('ShaderNodeNormalMap');nor.inputs['Strength'].default_value=.48;nor.location=(-306,-75)
            links.new(tex.outputs['Color'],nor.inputs['Color']);links.new(nor.outputs[0],p.inputs['Normal'])

def drive(obj,channel,index,expression,source=None,param=None):
    f=obj.driver_add(channel,index) if index is not None else obj.driver_add(channel)
    f.driver.type='SCRIPTED'
    if source is not None:
        var=f.driver.variables.new()
        var.name='amount';var.type='SINGLE_PROP';var.targets[0].id=source
        var.targets[0].data_path='["'+param+'"]'
    f.driver.expression=expression
    return f

def action(obj,control,initial,role):
    obj['use']=role
    obj[control]=float(initial)
    obj.id_properties_ui(control).update(min=0.,max=1.,default=float(initial))
    return obj

def socket(name,xyz,parent=None,role='interaction',radius=.07):
    ob=empty(name,xyz)
    if parent:ob.parent=parent
    ob.empty_display_type='CIRCLE';ob.empty_display_size=radius;ob['use']=role
    return ob

def linked(master,name,xyz,heading=0.,parent=None):
    ob=master.copy();bpy.context.scene.collection.objects.link(ob)
    ob.name=name;ob.location=xyz;ob.rotation_euler.z=heading
    if parent:ob.parent=parent
    return ob

def plate_text(label,body,xyz,width,height,mat='Enamel',rot=(pi/2,0,0),parent=None,depth=.0013):
    font=cjk() if any(ord(c)>256 for c in body) else None
    if not font:
        fallback={'自助售票機':'TICKETS','尖沙咀   Tsim Sha Tsui':'Tsim Sha Tsui',
            '成人    ADULT':'ADULT','小童    CHILD':'CHILD','請選擇票種':'SELECT FARE',
            '取票   COLLECT':'COLLECT','入閘　往尖沙咀':'WAY IN   /   Tsim Sha Tsui',
            '中環　—　尖沙咀':'CENTRAL - TST'}
        body=fallback.get(body,body)
    ob=text3(label,body,xyz,height,mat,rot,font,depth)
    bb=np.array(ob.bound_box,dtype=float)
    size=np.ptp(bb,axis=0)
    s=min(width/max(.00001,size[0]),height/max(.00001,size[1]))
    ob.scale.x=s;ob.scale.y=s
    if parent:ob.parent=parent
    return ob

def init_palette():
    pal.update({
        'Gunmetal':('455050',.34,.72),'RibIvory':('dbd4be',.41,.22),
        'Tactile':('d7a33e',.53,.04),'DockGrey':('787b70',.74,.08),'Boardwalk':('5a625d',.75,.04),
        'PileStone':('79786c',.81,.02),'Splash':('3c4a41',.76,.11),'Algae':('354a3c',.8,.03),
        'Rust':('904c2f',.68,.19),'Epoxy':('d8d9c9',.42,.19),'Enclosure':('7f9490',.33,.54),
        'GateBlue':('1b4790',.30,.22),'LCD':('102633',.21,.16),'BlueLight':('83d4df',.25,.06),
        'CardYellow':('e9b44a',.27,.21),'TicketBlue':('18427a',.36,.31),'ShipMist':('adc7bd',.21,.51),
        'StepBand':('ebc853',.51,.08),'JadeSteel':('135249',.39,.37),'JadeRail':('114f42',.29,.36),
        'Synthetic':('b69a67',.65,.04),'Pass':('3ac28f',.24,.06),'Reject':('cf5836',.27,.07),
        'P7Glass':('90b9b2',.135,.12),'Ribbed':('3e4749',.76,.12),'Salt':('c0bdb4',.83,.05),
        'CopperEdge':('ad8055',.41,.59),'GreenPorcelain':('0f554c',.20,.10),'WhiteTape':('e4dfc8',.48,.08),
        'BlackTape':('272824',.46,.12),'SoftGlass':('35525a',.23,.49),'Meter':('b0dcd2',.23,.11),
    })
    for key,amount in [('P7Glass',.27),('Clear',.31)]:
        m=material(key);bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Alpha'].default_value=amount;bs.inputs['IOR'].default_value=1.48
        bs.inputs['Transmission Weight'].default_value=.08
        m.surface_render_method='BLENDED'
    for key,level in [('Pass',1.35),('Reject',.9),('BlueLight',1.1),('Meter',.82)]:
        bs=material(key).node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Strength'].default_value=level
        bs.inputs['Emission Color'].default_value=(*rgb(pal[key][0]),1.)

