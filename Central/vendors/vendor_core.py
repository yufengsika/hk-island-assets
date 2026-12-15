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
    curve.extrude=depth;curve.bevel_depth=0;curve.bevel_resolution=1;curve.resolution_u=2
    if font:curve.font=font
    ob=bpy.data.objects.new(label,curve);bpy.context.scene.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler=rot
    ob.data.materials.append(material(k));bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    geom=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    obj=bpy.data.objects.new(label+'_Mesh',geom);obj['inscription']=body;bpy.context.scene.collection.objects.link(obj);obj.matrix_world=ob.matrix_world.copy()
    bpy.data.objects.remove(ob,do_unlink=True)
    return obj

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
    ob=text3(label,body,xyz,height,mat,rot,font,depth)
    bb=np.array(ob.bound_box,dtype=float)
    size=np.ptp(bb,axis=0)
    s=min(width/max(.00001,size[0]),height/max(.00001,size[1]))
    ob.scale.x=s;ob.scale.y=s
    if parent:ob.parent=parent
    return ob


def init_vendor():
    pal.update({
        'Vanilla':('f4e7cf',.32,.10),'Oyster':('d9ccaf',.39,.14),'CabinetRed':('bc362c',.29,.18),
        'TailRed':('831b18',.31,.18),'RedEnamel':('d6402d',.21,.16),'DullGarnet':('642723',.39,.18),
        'WarmStripe':('f3aa57',.25,.16),'Pulp':('ffcf49',.22,.09),'Brew':('d8891e',.29,.27),
        'Citrus':('f6a21a',.26,.17),'Peel':('eb6a24',.23,.21),'Grove':('246357',.22,.16),
        'SeaBlue':('18629d',.22,.16),'Marine':('238dba',.20,.13),'Glacier':('a4e4e6',.17,.13),
        'Bottle':('9fd3df',.15,.15),'Liquid':('65b5c8',.18,.08),'Mica':('3d4342',.4,.48),
        'IceLED':('e3fcff',.25,.01),'CitrusLED':('fff2d8',.25,.03),'DisplayWhite':('f4f1dd',.35,.13),
        'TransitLED':('aef7ed',.22,.06),'Vitrine':('83ceda',.115,.10),'ClearRed':('a32720',.18,.27),
        'Grime':('644c3e',.70,.10),'CastSteel':('aeb3af',.42,.54),'Bakelite':('201f1c',.33,.08),
        'PaymentBlue':('0a464c',.30,.24),'Oxide':('8a4c2d',.75,.03),'Inox':('bac4c5',.24,.69)})
    for key in ['CabinetRed','RedEnamel','Vanilla','Pulp','Brew','Citrus','Peel','Grove','SeaBlue','Glacier','Liquid','Bottle','ClearRed']:
        m=material(key);p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat Weight'].default_value=.32
        p.inputs['Coat Roughness'].default_value=.16
    for key,e in [('Vitrine',.099),('Bottle',.57)]:
        m=material(key);p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Alpha'].default_value=e;m.diffuse_color=(*m.diffuse_color[:3],e)
        m.surface_render_method='BLENDED'
        if hasattr(m,'use_backface_culling'):m.use_backface_culling=True
    for key,e in [('IceLED',1.8),('CitrusLED',.94),('DisplayWhite',.21),('TransitLED',.63)]:
        m=material(key);p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=e

def rectangle(x,z,w,h,r,n=5):
    r=max(.00002,min(r,h/2-.00001,w/2-.00001))
    return [(x+sx*(w*.5-r)+r*cos(pi*.5*(q+i/n)),z+sz*(h*.5-r)+r*sin(pi*.5*(q+i/n)))
        for q,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(n+1)]

def plate(m,x,y,z,w,d,h,r,k,n=5):
    m.prism(rectangle(x,z,w,h,r,n),y-d/2,y+d/2,k,axis=1)

def rim(m,x,y,z,w,d,h,r,t,k,n=5):
    outer=rectangle(x,z,w,h,r,n);inner=rectangle(x,z,w-2*t,h-2*t,max(.00004,r-t),n)
    N=len(outer)
    pt=[(a,yy,b) for yy in [y+d/2,y-d/2] for path in [outer,inner] for a,b in path]
    f=[]
    for i in range(N):
        j=(i+1)%N
        f.extend(((i,j,2*N+j,2*N+i),(N+j,N+i,3*N+i,3*N+j),(i,N+i,N+j,j),(2*N+i,2*N+j,3*N+j,3*N+i)))
    m.add(pt,f,k)

def disc(m,x,y,z,r,d,k,n=24):
    m.tube((x,y-d*.5,z),(x,y+d*.5,z),r,k,n)

def screw(m,x,y,z,r=.004,a=.36):
    disc(m,x,y,z,r,.0016,'Inox',12)
    for t in [a,a+pi*.5]:
        m.box((x,y-.00083,z),(1.25*r,.00012,.23*r),'Graphite',(0,t,0))

def wave(m,x,y,z,w,h,thick,k,cycles=2.5,N=40):
    p=[(x+w*(i/N-.5),z+h*sin(i*tau*cycles/N)) for i in range(N+1)]
    p+=[(a,b-thick) for a,b in p[::-1]]
    m.prism(p,y-.00051,y+.00051,k,axis=1)

def caption(m,body,x,y,z,width,height,k='Vanilla',thick=.00055,radius=None,depth_shift=0,extrude=True):
    # Convert Noto glyphs to real relief in the part's local space. Positive
    # thickness grows toward the viewer. Cylindrical labels conform to the can.
    font=cjk() if any(ord(c)>255 for c in body) else None
    if not font:
        fallback={'港 島 冰 室':'HONG KONG','取 飲 品':'COLLECT','檸檬茶':'LEMON',
            '橙汽水':'ORANGE','礦泉水':'WATER','港式檸檬茶':'LEMON TEA','橙味汽水':'ORANGE SODA',
            '輕觸付款':'TAP TO PAY','投幣':'COINS','退幣':'RETURN','選擇飲品':'SELECT',
            'HKI   /   0727   •   230 V':'HKI   /   0727   -   230 V'}
        body=fallback.get(body,body)
    label=text3('TEMP_Print',body,(0,0,0),height,k,(0,0,0),font,(thick*.5 if extrude else 0))
    mesh=label.data
    points=np.array([v.co[:] for v in mesh.vertices],dtype=np.float64)
    if not len(points):raise ValueError('Missing glyphs '+body)
    c=(np.min(points,axis=0)+np.max(points,axis=0))*.5
    size=np.ptp(points,axis=0)
    s=min(width/max(.000001,size[0]),height/max(.000001,size[1]))
    coords=[]
    for a,b,d in points-c:
        xx=x+s*a;zz=z+s*b;depth=depth_shift+d
        if radius:
            rr=radius+depth
            coords.append((rr*sin(xx/radius),y-rr*cos(xx/radius),zz))
        else:coords.append((xx,y-depth,zz))
    m.add(coords,[p.vertices[:] for p in mesh.polygons],k)
    bpy.data.objects.remove(label,do_unlink=True)
    if mesh.users==0:bpy.data.meshes.remove(mesh)

def turn(m,profile,k,n=48):
    v=[];faces=[]
    for r,z in profile:v.extend((r*sin(i*tau/n),-r*cos(i*tau/n),z) for i in range(n))
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
    tags=([k]*len(faces) if isinstance(k,str) else [key for key in k for i in range(n)])
    if len(tags)!=len(faces):raise ValueError((profile,k))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    m.add(v,faces,tags+[tags[0],tags[-1]],[True]*(len(faces)-2)+[False,False])

def wrap_band(m,r,z0,z1,k,a=-pi,b=pi,n=48,d=0.0):
    pts=[((r+d)*sin(a+(b-a)*i/n),-(r+d)*cos(a+(b-a)*i/n),z) for z in (z0,z1) for i in range(n+1)]
    m.add(pts,[(i,i+1,n+2+i,n+1+i) for i in range(n)],k,True)

def wrap_patch(m,pts,r,k,offset=.0004):
    # A convex print patch projected onto the cylindrical label.
    x=sum(t[0] for t in pts)/len(pts);z=sum(t[1] for t in pts)/len(pts)
    ring=[((r+offset)*sin(a/r),-(r+offset)*cos(a/r),b) for a,b in pts+[(x,z)]]
    n=len(pts)
    m.add(ring,[(i,(i+1)%n,n) for i in range(n)],k,True)

def arc_path(m,x,y,z,r,a,b,thick,k,n=16):
    m.path([(x+r*cos(a+(b-a)*i/n),y,z+r*sin(a+(b-a)*i/n)) for i in range(n+1)],thick,k,6)


def print_patch(m,poly,r,k,offset=.0002):
    def trim(loop,x,side):
        out=[]
        if not loop:return out
        for p,q in zip(loop,loop[1:]+loop[:1]):
            inp=(p[0]-x)*side>=0;inq=(q[0]-x)*side>=0
            if inp:out.append(p)
            if inp!=inq:
                f=(x-p[0])/(q[0]-p[0])
                out.append((x,p[1]+f*(q[1]-p[1])))
        return out
    xlo=min(t[0] for t in poly);xhi=max(t[0] for t in poly)
    width=xhi-xlo;n=max(1,ceil(width/.003))
    for i in range(n):
        q=trim(trim(poly,xlo+width*i/n,1),xlo+width*(i+1)/n,-1)
        p=[]
        for a,b in q:
            if (not p) or abs(p[-1][0]-a)+abs(p[-1][1]-b)>1.e-7:p.append((a,b))
        if len(p)>1 and abs(p[-1][0]-p[0][0])+abs(p[-1][1]-p[0][1])<1.e-7:p.pop()
        if len(p)<3:continue
        coords=[((r+offset)*sin(a/r),-(r+offset)*cos(a/r),b) for a,b in p]
        m.add(coords,[tuple(range(len(p)))],k)

def print_dot(m,x,z,w,h,r,k,d=.0002,n=24):
    print_patch(m,[(x+w*cos(tau*i/n),z+h*sin(tau*i/n)) for i in range(n)],r,k,d)

