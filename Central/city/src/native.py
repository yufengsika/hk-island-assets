"""Build AFTERWAVE as a single editable metric scene. Run from Central/ with Blender's bpy.
All source geometry uses EPSG:2326, with origin 834450 E / 816250 N, metres above HKPD.
"""
from pathlib import Path
import os,sys,math,logging,json,gzip,struct,time,collections
import numpy as np
import bpy
from math import sin,cos,pi,tau,radians,sqrt
from mathutils import Vector,Matrix,Euler
start=time.monotonic()
def note(*a):print('MASTER',int(time.monotonic()-start),*a,flush=True)
Ver=os.environ.get('SCENE_VERSION','1.3')
ROOT=Path.cwd();DATA=ROOT/'stage/city/build';TEX=ROOT/'site/tex'
OUT=ROOT/'master';OUT.mkdir(exist_ok=True)
FILE=OUT/('Central_Master_v'+Ver+'.blend')
angle=-math.atan2(.52385,.8518);pr=radians(-22.578291)
def mxy(x,y,z):return Vector((-85+cos(angle)*x-sin(angle)*y,-10+sin(angle)*x+cos(angle)*y,z))
def pxy(x,y,z):return Vector((203.67+cos(pr)*x-sin(pr)*y,215.22+sin(pr)*x+cos(pr)*y,4.10+z))
def room(x,y,z):return mxy(61.7+x,85.75+y,126+z)
def rgb(hexstr):
    a=[i/255 for i in bytes.fromhex(hexstr.lstrip('#'))]
    return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in a)+(1.,)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='逆潮  ·  Central   /   Main'
bpy.context.preferences.filepaths.save_version=0
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
sc['Grid']='EPSG:2326  |  E 834450   N 816250   Z mPD'
sc['Credits']='Lands Department, © HKSAR Government and relevant organisations. OSM contributors ODbL 1.0. Poly Haven CC0. Read the embedded source list.'
sc['Scale']='1 BU = 1 metre. +Y points north. v'+Ver
sc.frame_start=1;sc.frame_end=720;sc.render.fps=24;sc.render.fps_base=1
sc.render.engine='CYCLES';sc.cycles.samples=128;sc.cycles.use_adaptive_sampling=True
sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transmission_bounces=5;sc.cycles.transparent_max_bounces=8
sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.44
try:sc.view_settings.look='AgX - Medium High Contrast'
except:pass
fmt=sc.render.image_settings
def configure_exr(fmt):
    if hasattr(fmt,'media_type'):
        note("Media",list(fmt.bl_rna.properties['media_type'].enum_items.keys()))
        try:fmt.media_type='MULTI_LAYER_IMAGE'
        except Exception as e:note('media fallback',e)
    try:fmt.file_format='OPEN_EXR_MULTILAYER'
    except TypeError:fmt.file_format='OPEN_EXR'
    note('Output',getattr(fmt,'media_type','legacy'),fmt.file_format)
configure_exr(fmt)
sc.render.image_settings.color_depth='16';sc.render.image_settings.exr_codec='ZIP'
sc.render.filepath='//frames/Afterwave_'
vl=sc.view_layers[0]
for tag in ('z','normal','diffuse_direct','diffuse_indirect','diffuse_color','glossy_direct','glossy_indirect','glossy_color','transmission_direct','emit','object_index','cryptomatte_object'):
    key='use_pass_'+tag
    if hasattr(vl,key):setattr(vl,key,True)
C={};objects={};lib={};met={};drivers={};heads={};instances=0
def group(k,parent=None):
    if k not in C:
        C[k]=bpy.data.collections.new(k)
        (parent if parent else sc.collection).children.link(C[k])
    return C[k]
def entity(name,col,data=None,pt=(0.,0.,0.),yaw=0):
    o=bpy.data.objects.new(name,data)
    (group(col) if isinstance(col,str) else col).objects.link(o)
    o.location=pt;o.rotation_euler.z=yaw
    if not data:o.empty_display_size=.19
    return o
def image(p,color=True):
    im=bpy.data.images.load(str(TEX/p),check_existing=True)
    if not color:im.colorspace_settings.name='Non-Color'
    return im
def node(material,kind,x=0,y=0):
    n=material.node_tree.nodes.new('ShaderNode'+kind)
    n.location=(x,y);return n
def connect(m,a,b):m.node_tree.links.new(a,b)
def inp(m,n,label,value):
    if hasattr(value,'is_output'):connect(m,value,n.inputs[label])
    else:n.inputs[label].default_value=value
def mathnode(m,k,a,b,x,y):
    n=node(m,'Math',x,y);n.operation=k;inp(m,n,0,a);inp(m,n,1,b);return n.outputs[0]
def colour(m,a,b,factor,mode,x,y):
    n=node(m,'MixRGB',x,y);n.blend_type=mode
    inp(m,n,0,factor);inp(m,n,1,a);inp(m,n,2,b);return n.outputs[0]
def tex(m,p,uv,x,y,color=True):
    n=node(m,'TexImage',x,y);n.image=image(p,color);n.interpolation='Linear';inp(m,n,'Vector',uv);return n.outputs[0]
def ramp(m,sig,keys,x,y):
    n=node(m,'ValToRGB',x,y);inp(m,n,'Fac',sig)
    seq=n.color_ramp.elements
    for i,(level,k) in enumerate(keys):
        cell=seq[i] if i<2 else seq.new(level)
        cell.position=level;cell.color=rgb(k) if isinstance(k,str) else (k,k,k,1)
    return n.outputs[0]
def noise(m,coord,scale,detail,x,y,rough=.56):
    n=node(m,'TexNoise',x,y);inp(m,n,'Vector',coord);inp(m,n,'Scale',scale)
    inp(m,n,'Detail',detail);inp(m,n,'Roughness',rough);return n.outputs[0]
def scale(m,coord,factor,x,y):
    n=node(m,'VectorMath',x,y);n.operation='MULTIPLY'
    inp(m,n,0,coord);inp(m,n,1,factor);return n.outputs[0]
def bump(m,bs,value,dist=.011,strength=.235,x=-183,y=-308):
    n=node(m,'Bump',x,y);inp(m,n,'Height',value);inp(m,n,'Distance',dist);inp(m,n,'Strength',strength)
    inp(m,bs,'Normal',n.outputs[0]);return n
facade={'office':(18.96,30.88),'ifc':(18.06,33.35),'apart':(25.6,24.40),'exchange':(23.04,30.592),'curtain':(19.04,30.88)}
def material(key,desc):
    global met
    if key in met:return met[key]
    base,rough,metal,light,alpha,kind,coat=desc;v=rgb(base)
    if key in ('Basalt','BaseStone','PaleKerb'):kind='granite'
    m=bpy.data.materials.new('HK | '+key);m.use_nodes=True;m.diffuse_color=v
    met[key]=m;m['family']=kind or 'opaque'
    bs=m.node_tree.nodes.get('Principled BSDF');bs.location=(172,231);m.node_tree.nodes.get('Material Output').location=(561,231)
    inp(m,bs,'Base Color',v);inp(m,bs,'Roughness',rough);inp(m,bs,'Metallic',metal)
    inp(m,bs,'Coat Weight',coat);inp(m,bs,'Coat Roughness',.087)
    if light:inp(m,bs,'Emission Color',v);inp(m,bs,'Emission Strength',light*1.484)
    if kind=='glass':
        inp(m,bs,'Base Color',colour(m,v,rgb('d6efeb'),.72,'MIX',-188,452))
        inp(m,bs,'Transmission Weight',.681);inp(m,bs,'Roughness',.056)
        inp(m,bs,'Metallic',.141);inp(m,bs,'IOR',1.476)
        inp(m,bs,'Alpha',min(.672,alpha+.114))
        try:m.surface_render_method='DITHERED'
        except:pass
    if kind not in [*facade,'asphalt','earth','leaf','water','roadpaint','tiles','stone','wood','mirror','bark','granite'] and not (metal>.45 and light<=0):return m
    uv=node(m,'TexCoord',-1552,410).outputs['UV']
    wp=node(m,'NewGeometry',-1552,-132).outputs['Position']
    if kind in facade:
        pat=tex(m,kind+'_color.png',uv,-884,724)
        roughness=tex(m,kind+'_rough.png',uv,-884,303,False)
        e=tex(m,kind+'_lights.png',uv,-884,-134)
        c=colour(m,pat,v,.184 if kind!='apart' else .286,'MIX',-228,617)
        inp(m,bs,'Base Color',c);inp(m,bs,'Roughness',roughness);inp(m,bs,'Emission Color',e)
        inp(m,bs,'Emission Strength',.165);bump(m,bs,roughness,.017,.198)
    elif kind=='asphalt' or kind=='roadpaint':
        a=tex(m,'hkAsphalt.jpg',uv,-1152,970);r=tex(m,'hkRough.jpg',uv,-1137,419,False)
        nor=tex(m,'hkNormal.jpg',uv,-1148,-13,False)
        grain=noise(m,wp,.735,5.,-1040,-441)
        wet=colour(m,grain,r,.306,'MIX',-699,260)
        rr=ramp(m,wet,[(.312,.052),(.64,.53),(.491,.15),(.567,.332)],-423,224)
        inp(m,bs,'Roughness',rr)
        rain=ramp(m,wet,[(.341,.93),(.629,.017)],-397,-176)
        inp(m,bs,'Coat Weight',rain);inp(m,bs,'Coat Roughness',.073)
        nc=node(m,'NormalMap',-637,-635);nc.inputs['Strength'].default_value=.293;inp(m,nc,'Color',nor)
        b=bump(m,bs,grain,.003,.158,-163,-496);inp(m,b,'Normal',nc.outputs['Normal'])
        if kind=='asphalt':
            ink=colour(m,a,v,.324,'MIX',-708,863)
            inp(m,bs,'Base Color',colour(m,ink,rgb('596473'),rain,'MULTIPLY',-266,814))
        else:inp(m,bs,'Base Color',colour(m,v,a,.134,'MIX',-262,816))
    elif kind=='water':
        # Crossed wave trains and capillary ripples on the tide mesh.
        a=scale(m,wp,(.695,1.781,1.),-1325,642);r=noise(m,a,.676,5,-1028,692)
        b=scale(m,wp,(2.793,.773,1.),-1325,148);e=noise(m,b,.52,3,-1032,116)
        d=colour(m,r,e,.417,'MIX',-702,403);bump(m,bs,d,.278,.418,-382,71)
        base_water=ramp(m,r,[(.16,'09232d'),(.838,'337b7b')],-539,554)
        fw=node(m,'Attribute',-937,992);fw.attribute_name='FW_Foam'
        foam=mathnode(m,'MULTIPLY',fw.outputs['Fac'],.482,-553,895)
        inp(m,bs,'Base Color',colour(m,base_water,rgb('c7e0d8'),foam,'MIX',-223,736))
        inp(m,bs,'Roughness',.157);inp(m,bs,'Metallic',.171);inp(m,bs,'IOR',1.333);inp(m,bs,'Coat Weight',.509)
    elif kind in ('tiles','stone','granite'):
        mineral=kind=='granite'
        p=tex(m,'hkGranite.jpg' if mineral else 'hkPaver.jpg',uv,-1011,575)
        rn=tex(m,'hkMineralNormal.jpg' if mineral else 'hkStoneNormal.jpg',uv,-1130,-696,False)
        rr=tex(m,'hkMineralRough.jpg' if mineral else 'hkStoneRough.jpg',uv,-1170,-230,False)
        mapping=node(m,'NormalMap',-610,-633)
        inp(m,mapping,'Color',rn);inp(m,mapping,'Strength',.335 if mineral else .40)
        inp(m,bs,'Roughness',ramp(m,rr,[(.118,max(.124,rough-.27)),(.9,min(.92,rough+.142))],-367,238))
        col=colour(m,v,p,.47,'MULTIPLY',-324,647)
        ink=noise(m,wp,1.41,4,-956,68)
        if kind=='tiles':
            n=node(m,'TexBrick',-814,-294)
            n.offset=0;inp(m,n,'Vector',uv);inp(m,n,'Color1',rgb('b5ad9d'));inp(m,n,'Color2',rgb('d2c5b4'))
            inp(m,n,'Mortar',rgb('3b3a36'));inp(m,n,'Scale',3.25);inp(m,n,'Mortar Size',.0048);inp(m,n,'Mortar Smooth',.016)
            inp(m,n,'Brick Width',.856);inp(m,n,'Row Height',.572)
            col=colour(m,col,n.outputs[0],.641,'MULTIPLY',-97,636);ink=colour(m,n.outputs[0],p,.21,'MIX',-486,18)
            inp(m,bs,'Roughness',ramp(m,rr,[(.12,.118),(.831,.478)],-274,276))
        inp(m,bs,'Base Color',col);b=bump(m,bs,ink,.016 if kind=='tiles' else .005,.28)
        inp(m,b,'Normal',mapping.outputs['Normal'])
    elif kind=='bark':
        coord=scale(m,wp,(11.53,13.4,1.04),-1242,515)
        surface=noise(m,coord,2.3,4,-885,550)
        bark=ramp(m,surface,[(.19,'31261f'),(.812,'938276'),(.546,'635242')],-600,555)
        inp(m,bs,'Base Color',colour(m,bark,v,.3,'MIX',-290,712));bump(m,bs,surface,.008,.444)
    elif metal>.45 and key in ('Steel','Alloy','Iron','Chrome','AmberTrim','Bronze'):
        rr=tex(m,'hkSteel.jpg',uv,-886,418,False)
        inp(m,bs,'Roughness',ramp(m,rr,[(.09,max(.058,rough-.123)),(.85,rough+.147)],-433,382))
        bump(m,bs,rr,.00045,.077)
    elif kind=='earth':
        a=noise(m,wp,.043,7,-920,614,.73);c=noise(m,wp,.913,4,-920,157,.625);r=colour(m,a,c,.38,'MIX',-665,541)
        elevated=key in ('Alpine','Hill','Ridge','Grass')
        palette=[(.29,'051b1b'),(.697,'455b30'),(.507,'1b3626')] if elevated else [(.28,'686458'),(.74,'a59e8c')]
        inp(m,bs,'Base Color',ramp(m,r,palette,-320,632));bump(m,bs,r,.57 if elevated else .018,.587)
    elif kind=='leaf':
        grain=noise(m,wp,.793,3,-888,470)
        patch=colour(m,v,ramp(m,grain,[(.273,'446859'),(.696,'fff7c2')],-569,512),.53,'MULTIPLY',-268,570)
        inp(m,bs,'Base Color',patch)
        n=node(m,'BsdfTranslucent',167,-221);inp(m,n,'Color',patch)
        q=node(m,'MixShader',492,13);q.inputs[0].default_value=.274
        connect(m,n.outputs[0],q.inputs[2]);connect(m,bs.outputs[0],q.inputs[1])
        out=m.node_tree.nodes.get('Material Output');out.location=(786,231);connect(m,q.outputs[0],out.inputs['Surface'])
    else:
        n=noise(m,wp,15 if metal>.4 else 7.3,3,-967,432)
        strength=.027 if metal>.45 else .138
        inp(m,bs,'Roughness',ramp(m,n,[(.13,max(.039,rough-strength)),(.872,rough+strength)],-383,282))
        bump(m,bs,n,.00076 if metal>.46 else .0021,.164)
    return m
def uvmap(me,v,f,idx,tags,palette,o):
    """World-metre UVs with vertical coordinates on wall triangles and local road axes on flat triangles."""
    xy=(v[f].astype(np.float64)+np.asarray(o))
    a,b,c=xy[:,0],xy[:,1],xy[:,2]
    n=np.cross(b-a,c-a);n/=np.maximum(1.e-9,np.linalg.norm(n,axis=1))[:,None]
    nz=np.abs(n[:,2]);verts=nz<.741
    data=np.empty((len(f),3,2),np.float32)
    u=(xy[:,:,0]+85)*cos(angle)+(xy[:,:,1]+10)*sin(angle)
    w=-(xy[:,:,0]+85)*sin(angle)+(xy[:,:,1]+10)*cos(angle)
    data[:,:,0]=u;data[:,:,1]=w
    vx=-n[:,1];vy=n[:,0]
    length=np.sqrt(vx*vx+vy*vy);vx/=np.maximum(.0001,length);vy/=np.maximum(.0001,length)
    data[verts,:,0]=(xy[verts,:,0]*vx[verts,None]+xy[verts,:,1]*vy[verts,None])
    data[verts,:,1]=xy[verts,:,2]
    for i,k in enumerate(tags):
        cls=palette[k][5];mask=idx==i
        if cls in facade:
            dx,dy=facade[cls]
            data[mask,:,0]/=dx
            data[mask,:,1]=(data[mask,:,1]-(45.26 if cls=='ifc' else .92))/dy
        else:data[mask,:,:]/=3.0 if cls in ('asphalt','roadpaint') else 2.3 if k in ('Basalt','BaseStone','PaleKerb') or cls=='granite' else 3.25
    uv=me.uv_layers.new(name='Metres')
    uv.data.foreach_set('uv',data.ravel())
extra_geometry=list(dict.fromkeys(r['pack'] for r in json.loads((DATA/'interior.json').read_text()).get('rooms',{}).values() if r.get('pack')))
def geometry(key):
    blob=gzip.decompress((DATA/(key+'.bin.gz')).read_bytes())
    size=int.from_bytes(blob[:4],'little');doc=json.loads(blob[4:size+4].rstrip(b'\0'));palette=doc['mats']
    heads[key]=doc['count']
    mats={k:material(k,v) for k,v in palette.items()}
    for rec in doc['objs']:
        if rec.get('web'):continue
        n=rec['nv'];k=rec['nf'];offset=rec['off']+4+size;tags=rec['tags']
        v=np.frombuffer(blob,'<f4',n*3,offset).reshape((n,3))
        fp=offset+n*12;f=np.frombuffer(blob,'<u2' if n<65536 else '<u4',k*3,fp).reshape((-1,3))
        idx=np.frombuffer(blob,'<u2',k,fp+((f.nbytes+3)&~3))
        me=bpy.data.meshes.new(rec['name'])
        me.vertices.add(n);me.vertices.foreach_set('co',v.ravel())
        me.loops.add(k*3);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel())
        me.polygons.add(k);me.polygons.foreach_set('loop_start',np.arange(0,k*3,3,dtype=np.int32))
        for tag in tags:me.materials.append(mats[tag])
        me.polygons.foreach_set('material_index',idx.astype(np.int32))
        me.update(calc_edges=True)
        if key!='flora' and any(palette[t][5] in [*facade,'asphalt','tiles','stone','granite','roadpaint'] or t in ('Steel','Alloy','Iron','Chrome','AmberTrim','Bronze','Basalt','PaleKerb') for t in tags):
            uvmap(me,v,f,idx,tags,palette,rec['o'])
        # Only natural relief and the water share interpolated normals.
        # Protect the surveyed chamfers and planar elevations at all scales.
        smooth=rec.get('class') in ('terrain','sea')
        me.polygons.foreach_set('use_smooth',np.full(k,smooth,dtype=np.bool_))
        me.update()
        assert len(me.polygons)==k and me.polygons[-1].loop_total==3,rec['name']
        o=entity(rec['name'],rec['layer'],me,rec['o'])
        for t in ('source','csuid','top','bottom','key','rig','survey','model_top','model_bottom','sheet','source_class','groupKey'):
            if t in rec and rec[t]!=None:o[t]=rec[t]
        if rec.get('rig'):drivers[rec['rig']]=o
        if key in ['avenue','interior'] and k<70000:
            mod=o.modifiers.new('Machined highlight  ·  2 mm','BEVEL')
            mod.width=.0022 if key=='interior' else .004
            mod.limit_method='ANGLE';mod.angle_limit=.59;mod.segments=2
            mod.show_viewport=False;mod.show_render=True
        o.pass_index=1+(['island','central','skyline','facades','avenue','roads','flora','interior']+extra_geometry).index(key)
    note('layer',key,doc['count'])
def loadgroup(path,keys=None):
    assert (ROOT/path).is_file(),path
    with bpy.data.libraries.load(str(ROOT/path),link=False) as (old,new):
        names=list(old.collections)
        if keys is None:new.objects=list(old.objects)
        if keys is None:
            selection=names
            new.collections=selection[:]
        else:
            selection=[k for k in names if k in keys]
            new.collections=selection[:]
        if path.endswith('Hero.blend'):new.actions=old.actions
    out={n:v for n,v in zip(selection,new.collections) if v}
    if keys is None:
        linked={o.as_pointer() for g in out.values() for o in g.all_objects}
        roots=[o for o in new.objects if o and o.as_pointer() not in linked]
        if roots:
            name=Path(path).stem+'_roots'
            more=bpy.data.collections.new(name)
            for o in roots:more.objects.link(o)
            out[name]=more
            note('roots',path,len(roots),[o.name for o in roots][:6])
    assert out,path
    note('imported',path,len(out),list(out)[:6])
    return out
def pack(path,dest,lab,pt,ang=0):
    cols=loadgroup(path)
    child={c.as_pointer() for t in cols.values() for c in t.children}
    c=group(dest)
    for name,col in cols.items():
        if col.as_pointer() not in child:c.children.link(col)
    named=sorted(list(c.all_objects),key=lambda o:o.name)
    root=entity(lab,c,None,pt,ang)
    for o in named:
        if not o.parent:o.parent=root
        if o.type=='CAMERA':o.hide_render=True
        if o.type=='LIGHT' and not path.endswith('Office.blend'):o.hide_render=True
        if o.type=='MESH':o.pass_index={'Harbour master':31,'Coffee table':36,'Crown 0729':33,'Ching / walk':32,'28 F':34,'Vending':35}.get(lab,29)
    note('mounted',lab,len(named),'parents',[o.name for o in named if o.parent==root][:8])
    objects[lab]=root
    return root
def prototype(collection_name,which,pt,ang=0,col='22 Street / Placed objects',parent=None):
    global instances
    v=lib[collection_name]
    inst=entity(which,col,None,pt,ang)
    inst.instance_type='COLLECTION';inst.instance_collection=v;inst.parent=parent
    instances+=1;return inst
def cast_and_station():
    # Append full resolutions from the corresponding authoring libraries, retaining skeletons and materials.
    boat=pack('marine/Marine.blend','16 天星 / Pier 7  ·  Ferry','Harbour master',pxy(0,0,0),pr)
    water=bpy.data.objects.get('P7_Berth_Water')
    if water is None:water=next((o for o in bpy.data.objects if o.type=='MESH' and o.data.attributes.get('FW_Foam')),None)
    if water is not None and water.type=='MESH':
        assert len(water.data.materials)>0 and water.data.shape_keys
        water.data.materials[0]=met['Harbour']
        note('continuous water',water.name,water.location.z,len(water.data.shape_keys.key_blocks))
    else:raise RuntimeError('No animated water surface found in the marine asset')
    city=pack('office/Office.blend','17 28 樓 / Workroom','28 F',room(0,0,0),angle)
    vend=pack('vendors/Vending.blend','18 飲品 / Vending','Vending',pxy(5.385,-21.86,.088),pr)
    cab=pack('cab/build/Taxi.blend','19 的士 / Crown','Crown 0729',mxy(-24.47,11.69,3.978),angle)
    hero=pack('hero/Hero.blend','20 阿澄 / Avatar','Ching / walk',mxy(-31,11.98,3.984),angle-pi/2)
    coll=loadgroup('hero/Crowd.blend');lib.update(coll)
    traffic=loadgroup('traffic/Traffic.blend');lib.update(traffic)
    proto=group('21 行人 / People')
    for j,(kind,x,y,r) in enumerate([('OfficeWalk',-15.7,17.225,-pi/2),('Umbrella',5.8,15.71,pi/2),('SatchelWalk',13.44,18.29,-pi/2),('FerryWait',44.6,-29.78,0),('FerryWait',53.49,18.22,1.1)]):
        prototype('Crowd_'+kind,'City walker %02d'%j,mxy(x,y,4.124),angle+r,proto)
    prototype('Crowd_FerryWait','Pier passenger 1',pxy(-2.105,-20,.088),pr-.3,proto)
    prototype('Crowd_OfficeWalk','Pier passenger 2',pxy(1.8,-7.72,.088),pr,proto)
    prototype('Crowd_Driver','Driver',(-.144,-.401,0),-pi/2,group('19 的士 / Crown'),cab)
    props=json.loads((DATA/'avenue.json').read_text())
    for i,(key,x,y,z,r) in enumerate(props['objects']):
        prototype(key,key+' • '+str(i+1).zfill(2),mxy(x,y,z),angle+r)
    terminal=json.loads((DATA/'avenue.json').read_text()).get('exchange',{})
    for x,y,h,rz,i in terminal.get('buses',[]):
        coach=prototype('TR_Bus12M','Exchange  ·  '+str(i),(x,y,h),rz,col='22A 總站 / Bus berths')
        prototype('Crowd_Driver','Crew %d'%i,(5.005,-.685,.253),-pi/2,proto,coach)
    for j,(x,y,h,rz,t,scale) in enumerate(terminal.get('waiting',[])):
        a=prototype('Crowd_FerryWait','Stop %02d'%j,(x,y,h),rz,proto)
        a.scale=(scale,)*3
    prototype('TR_Bus12M','722 · Central',mxy(47.51,-6.683,3.976),angle+pi)
    prototype('TR_Van','Panel van 1',mxy(11.11,-23.45,3.974),angle+pi)
    for number,(k,x,y,z,r) in enumerate([
        ('TR_Bus12M',59.2208,-36.2509,3.96,-2.1014),('TR_Van',-82.7975,-23.599,3.968,2.5902),('TR_Van',187.7605,109.9369,3.96,2.5902),('TR_Van',-137.7616,29.4331,3.968,-.5514),
        ('Crowd_FerryWait',-108.4213,-30.5218,4.115,-.0814),('Crowd_SatchelWalk',-81.9361,10.9025,4.115,-2.1222),('Crowd_OfficeWalk',-85.6318,-45.7698,4.115,1.0194),
        ('Crowd_FerryWait',-48.3588,-15.4762,4.115,2.4986),('Crowd_OfficeWalk',-15.7022,-29.6077,4.115,-2.1222),('Crowd_SatchelWalk',-65.144,-60.3889,4.115,1.0194),
        ('Crowd_OfficeWalk',70.8268,-31.3905,4.106,2.5902),('Crowd_SatchelWalk',82.8293,-10.8431,4.106,-.5514),('Crowd_OfficeWalk',114.9465,45.1029,4.106,-.4434),
        ('Crowd_FerryWait',171.8026,146.9422,4.11,-.0241),('Crowd_SatchelWalk',182.4755,154.6123,4.11,-.3941),('Crowd_OfficeWalk',195.9993,150.516,4.11,-1.9649),
        ('Crowd_OfficeWalk',182.0317,170.5004,4.135,-.3941),('Crowd_FerryWait',192.4002,169.2864,4.135,2.3159),('Crowd_SatchelWalk',191.3082,160.3833,4.135,2.7475)]):
        prototype(k,'Quay • '+k+' %02d'%number,(x,y,z),r,proto if k.startswith('Crowd') else '22 Street / Placed objects')
    for j,(x,y,r) in enumerate([(32.1,6.16,0),(-4.2,-26.8,pi)]):
        dest=entity('Crown %02d'%(j+2),'22 Street / Placed objects',None,mxy(x,y,3.979),angle+r)
        def copytree(ordered,owner):
            for item in ordered:
                if item.type=='LIGHT':continue
                twin=item.copy();twin.animation_data_clear();twin.parent=owner
                group('22 Street / Placed objects').objects.link(twin)
                if item.children:copytree(list(item.children),twin)
        copytree(list(cab.children),dest)
    note('instances',instances,'appended characters',[k for k in coll.keys()][:12])
    return hero,cab,boat
def lighting():
    w=sc.world=bpy.data.worlds.new('Cloud break  ·  Victoria Harbour')
    w.use_nodes=True;bg=w.node_tree.nodes.get('Background')
    if bg is None:
        bg=node(w,'Background',0,0);out=node(w,'OutputWorld',277,0);connect(w,bg.outputs[0],out.inputs[0])
    if (TEX/'day.hdr').is_file():
        sky=node(w,'TexEnvironment',-401,93);sky.image=image('day.hdr')
        if (TEX/'sunset.hdr').is_file():
            evening=image('sunset.hdr');evening.use_fake_user=True
        coord=node(w,'TexCoord',-1188,0);rot=node(w,'Mapping',-823,0)
        rot.inputs['Rotation'].default_value[2]=2.372
        connect(w,coord.outputs['Generated'],rot.inputs['Vector']);connect(w,rot.outputs[0],sky.inputs[0])
        connect(w,sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.696
        w['sky']='Kloofendal 48d Partly Cloudy, Poly Haven CC0'
    else:
        sky=node(w,'TexSky',-444,44)
        if hasattr(sky,'sun_elevation'):sky.sun_elevation=radians(25);sky.sun_rotation=radians(-77)
        connect(w,sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.321
    def lamp(name,kind,pt,target,colour,power,size,depth=0):
        data=bpy.data.lights.new(name,kind);data.color=rgb(colour)[:3];data.energy=power
        k=entity(name,'24 實景光 / Lighting',data,pt)
        if kind=='AREA':
            data.shape='RECTANGLE';data.size=size;data.size_y=depth or size
        elif kind=='SUN':data.angle=radians(size)
        elif kind=='POINT':data.shadow_soft_size=size
        if target is not None:k.rotation_euler=(Vector(target)-k.location).to_track_quat('-Z','Y').to_euler()
        return k
    lamp('Rain break • SE','SUN',(84,-173,222),(0,0,0),'ffe6c4',5.254,.878)
    for s in [1,-1]:
        y=20.75 if s>0 else -33.46
        for j,u in enumerate(range(-114,112,11)):
            lamp('Arcade wash %d %d'%(j,s),'AREA',mxy(u,y,7.84),mxy(u,y-s*1.43,4.29),'ffd39c',129,5.899,.709)
    for j,y in enumerate([-30.51,-24.89,-20.72,-13.67,-6.,1.,7.,14.,21.,28.,35.]):
        for k,x in enumerate([-3.016,3.016]):
            lamp('Pier practical %d %d'%(j,k),'AREA',pxy(x,y,3.002),pxy(x*.973,y+.474,.08),'ffe1b1' if j%3==1 else 'ffeeda',52,1.334,.431)
    for j,y in enumerate([27.,30.,35.,39.,45.,51.,57.,62.,69.,76.,80.]):
        z=12.323 if y<49 else 8.521
        lamp('Lobby wash '+str(j),'AREA',mxy(61.7,y,z),mxy(61.7,y+1.86,4.92),'ffe1b4',671 if y<49 else 263,5.117,1.25)
    lamp('Lift threshold','AREA',mxy(61.7,82.47,8.11),mxy(61.7,84.,5.21),'ffcf94',123,1.7,.289)
    lamp('Inside cab','AREA',mxy(61.7,84.86,6.63),mxy(61.7,84.76,4.28),'ffe1b7',56,1.74,.85)
def addtrack():
    camgroup=group('25 分鏡 / Travelling cameras');shots=[]
    W=Vector
    def camera(no,title,start,end,lens,locations,look,far=8100):
        name=f'{no:02d}  {title}'
        cam=entity(name,camgroup,bpy.data.cameras.new(name))
        cam.data.clip_end=far;cam.data.clip_start=.046;cam.data.lens=lens;cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL'
        target=entity('Aim · '+name,camgroup)
        track=cam.constraints.new(type='TRACK_TO');track.track_axis='TRACK_NEGATIVE_Z';track.up_axis='UP_Y';track.target=target
        def point(ctrl,t):
            p=[Vector(x) for x in ctrl]
            return p[0]*(1-t)*(1-t)+p[1]*2*t*(1-t)+p[2]*(t*t)
        for f in range(start,end+1):
            v=(f-start)/(end-start)
            cam.location=point(locations,v);target.location=point(look,v)
            cam.keyframe_insert('location',frame=f,group='Dolly')
            target.keyframe_insert('location',frame=f,group='Look')
        marker=sc.timeline_markers.new(name,frame=start);marker.camera=cam
        if no==1:sc.camera=cam
        cam['take_start']=start;cam['take_end']=end
        shots.append(dict(name=name,start=start,end=end,lens=lens,period='after rain · late afternoon',exposure=sc.view_settings.exposure,position=[list(p) for p in locations],aim=[list(p) for p in look]))
    def seq(a):return [Vector(x) for x in a]
    def m(*rows):return [mxy(*p) for p in rows]
    def b(*rows):return [pxy(*p) for p in rows]
    def r(*rows):return [room(*p) for p in rows]
    camera(1,'His old address · 海上南望',1,72,35,seq([(526,701,228),(433,631,205),(341,557,181)]),seq([(-40,32,145),(-56,0,137),(-82,-56,112)]))
    camera(2,'Across the threshold · 大堂',73,144,23,m((61.01,20.115,5.696),(61.59,24.19,5.76),(62.14,29.08,5.885)),m((62.6,42.,7.392),(61.731,44.1,7.899),(60.98,47.25,8.473)))
    camera(3,'Number 28 · 開門',145,204,28,m((60.381,79.82,5.574),(61.1,81.269,5.613),(61.668,83.068,5.567)),m((62.09,83.778,5.66),(61.87,84.16,5.538),(61.778,85.021,5.516)))
    camera(4,'Window seat · 海景',205,276,30,r((1.31,4.775,1.414),(1.866,6.326,1.299),(2.239,8.026,1.307)),r((4.02,9.36,1.211),(3.88,9.61,1.213),(3.53,9.58,1.213)))
    camera(5,'Man Cheung · 走向的士',277,372,21.8,m((-37.876,9.986,5.381),(-35.723,10.136,5.479),(-33.417,10.551,5.605)),m((13.678,9.728,8.732),(6.411,9.581,8.03),(-5.337,10.117,7.364)))
    camera(6,'For hire · 一道車門',373,432,34,m((-28.451,15.02,5.333),(-26.346,15.502,5.117),(-24.56,15.02,5.062)),m((-25.137,12.442,4.988),(-25.013,12.488,4.966),(-24.992,12.389,4.881)))
    camera(7,'Crossing · 民耀街',433,504,27,m((-34.112,8.121,5.636),(-21.9,6.787,5.827),(-1.48,5.643,6.046)),m((-23.657,11.497,5.138),(-9.547,10.499,5.115),(9.042,9.614,5.175)))
    camera(8,'Ticket window · 候船',505,570,24,b((2.773,-26.619,1.619),(2.42,-24.04,1.607),(1.541,-22.604,1.619)),b((4.126,-21.181,1.471),(2.988,-20.204,1.306),(-.844,-13.449,1.51)))
    camera(9,'Validation · 過閘',571,636,25,b((-.731,-17.791,1.364),(-.355,-15.89,1.482),(-.037,-14.84,1.61)),b((.27,-13.307,1.077),(.23,-12.954,1.104),(.079,-11.46,1.31)))
    camera(10,'Outgoing tide · 回望中環',637,720,36,b((51.09,55.08,6.546),(79.62,34.884,14.214),(76.609,-.724,19.068)),b((19.31,15.678,.901),(17.687,13.86,2.133),(15.036,13.032,3.14)))
    (OUT/('Cameras_v'+Ver+'.json')).write_text(json.dumps(shots,ensure_ascii=False,indent=2))
    return shots
def motion(hero,cab,boat):
    # Full production rig, 30 frame walk loop at 24 fps over 1.4 m. No deformation of a still.
    rig=next((o for o in hero.children if o.type=='ARMATURE'),None)
    if rig is None:rig=next((o for o in C['20 阿澄 / Avatar'].all_objects if o.type=='ARMATURE'),None)
    acts=[a for a in bpy.data.actions if a.name.startswith('03_WalkInPlace')]
    note('animation',rig.name if rig else '-', [a.name for a in acts])
    if rig and acts:
        ad=rig.animation_data_create()
        ad.action=None
        for track in ad.nla_tracks:track.mute=True
        layer=ad.nla_tracks.new();layer.name='Stride · 1.4 m'
        strip=layer.strips.new('Walk · 24 fps',1,acts[0]);strip.repeat=25.
    def key(o,which,n):
        o.keyframe_insert(data_path=which,frame=n)
    def mark(o,f,location,yaw=None):
        o.location=location;key(o,'location',f)
        if yaw!=None:
            o.rotation_euler.z=yaw;key(o,'rotation_euler',f)
    def actor(f,pos,a):mark(hero,f,pos,a)
    # Preserve equal stride lengths; the position jump occurs only at a camera cut.
    for f in range(1,721):
        if f<=72:actor(f,mxy(-35.43+1.4*(f-1)/30.,16.845,4.13),angle-pi*.5)
        elif f<=144:actor(f,mxy(61.26,23.47+(f-73)*1.4/30.,4.13),angle)
        elif f<=204:actor(f,mxy(59.88,74.844+1.4*(f-145)/30.,4.132),angle)
        elif f<=276:actor(f,room(.047,1.64+1.4*(f-205)/30.,.01),angle)
        elif f<=372:
            u=(f-277)/95
            actor(f,mxy(-30.21+u*4.408,12.78+u*.458,3.969+.127*min(1,max(0,(u-.923)*13))),angle-1.467)
        elif f<=432:actor(f,mxy(-26.654-1.4*(f-373)/30.,17.466,4.132),angle+pi/2)
        elif f<=504:actor(f,mxy(-32.31+1.4*(f-433)/30.,17.03,4.132),angle-pi/2)
        elif f<=570:actor(f,pxy(3.205,-26.028+1.4*(f-505)/30.,.088),pr)
        elif f<=636:actor(f,pxy(0.,-15.765+1.4*(f-571)/30.,.088),pr)
        else:actor(f,pxy(0,-2.0+(f-637)*1.4/30.,.088),pr)
    def shift(obj,dx,frame,init):
        obj.location=Vector(init)+Vector((dx*cos(angle),dx*sin(angle),0.));key(obj,'location',frame)
    for stem,a,b,travel in [('lobbyGlass',63,76,1.386),('ground',149,189,.715),('carG',149,189,.713)]:
        for tag,side in [('L',-1),('R',1)]:
            o=drivers[stem+tag];init=o.location.copy()
            for frame,v in [(a-1,0),(b,1),(b+43,1),(b+65,0)]:
                shift(o,side*v*travel,frame,init)
    def swing(o,keys):
        if o is None:return
        o.rotation_mode='XYZ';init=o.rotation_euler.z
        for f,v in keys:
            o.rotation_euler.z=init+radians(v);key(o,'rotation_euler',f)
    swing(bpy.data.objects.get('Door_RL'),[(368,0),(377,-4),(399,-61),(410,-61),(430,0)])
    # Central lower-deck glass gates.
    for suffix,rotate in [('L',-87),('R',87)]:
        o=bpy.data.objects.get('P7_Glass_Swing_'+suffix+'_003') or bpy.data.objects.get('P7_Glass_Swing_'+suffix+'.003')
        swing(o,[(567,0),(590,rotate),(636,rotate),(665,0)])
    tyres=[bpy.data.objects.get('Wheel_'+k) for k in ['FR','FL','RR','RL']]
    for f in range(433,505):
        t=(f-433)/71.;d=30.83*(.516*t+.484*t*t)
        mark(cab,f,mxy(-24.47+d,11.69-2.146*(t*t*(3-2*t)),3.978),angle-.065*sin(t*pi))
        for o in tyres:
            if o is None:continue
            o.rotation_mode='XYZ';o.rotation_euler.y=d/.311;key(o,'rotation_euler',f)
    for j in range(3):
        ob=bpy.data.objects.get('City walker %02d'%j)
        if not ob:continue
        origin=ob.location.copy()
        a=ob.rotation_euler.z
        for f in range(1,721,4):
            dx=((f-322)%709-353)*1.40/30
            mark(ob,f,origin+Vector((-sin(a)*dx,cos(a)*dx,0.)))
    for name in ('02.02','Ching / walk','Tideway_Ferry'):
        note('nodes',name,bool(bpy.data.objects.get(name)))
extras={"buslane":[[-142.454,-91.097,5.702],[-159.277,-114.877,6.16],29],"substructure":[[-129.4,-99.439,5.83],[-139.668,-107.129,6.03],25],"islandbay":[[-139.224,-120.135,5.832],[-128.629,-114.107,6.026],24],"concourse":[[-129.675,-74.86,5.79],[-141.595,-93.565,6.11],30],"garden2":[[-258.773,295.534,38.49],[-274.747,342.954,14.09],38],"promenade2":[[-278.221,330.125,14.675],[-273.378,347.992,15.46],24],"garden3":[[-165.13,293.713,27.79],[-180.37,315.397,13.79],40],"goods5":[[-38.283,216.728,6.24],[-27.202,224.049,5.381],31],"wheelgate":[[232.29,34.57,6.1],[261.46,21.36,8.73],24],"wheelbooth":[[238.9,42.65,5.78],[248.64,37.09,5.91],35],"anchor":[[326.74,55.94,11.93],[300.63,43.09,7.97],35],"eastshore":[[368.3,25.67,25.18],[261.46,21.36,28.65],28]}
def assemble():
    note('Blender',bpy.app.version_string,bpy.app.build_platform)
    for k in ['island','central','skyline','facades','roads','avenue','flora','interior']+extra_geometry:geometry(k)
    hero,cab,boat=cast_and_station()
    lighting();shots=addtrack();motion(hero,cab,boat)
    for label,pose in extras.items():
        pos,target,focal=pose
        data=bpy.data.cameras.new('Survey / '+label);data.lens=focal;data.sensor_width=36;data.sensor_fit='HORIZONTAL'
        data.clip_end=8700;data.clip_start=.063
        o=entity('Inspection · '+label,'25 勘景 / Extra lenses',data,pos)
        o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
        o['look_at']=target
    sc.frame_set(316);bpy.context.view_layer.update()
    sc.camera=bpy.data.objects[shots[4]['name']]
    sc.render.use_motion_blur=True
    sc.render.motion_blur_shutter=.324
    for name,path in [('README · 使用說明','city/README.md'),('Credits · 來源','gallery/credits.html'),('Pier 7','marine/MARINE.md')]:
        p=Path(path)
        if p.is_file():bpy.data.texts.new(name).write(p.read_text(encoding='utf8'))
    for p in sorted(DATA.glob('*.json')):
        if p.name in ('avenue.json','interior.json'):bpy.data.texts.new(p.name).write(p.read_text())
    for p in [TEX/'sources.json',Path('marine/marine_points.json'),Path('office/office_points.json'),Path('vendors/vending_points.json')]:
        if p.is_file():bpy.data.texts.new(p.name).write(p.read_text())
    for p in sorted((DATA.parent/'qa').glob('*.json')):
        if p.name.startswith(('architectural_detail','building_register','open_structures','audit','cover','structures','geometry_register','retaining_walls','built_forms')):
            bpy.data.texts.new(p.name).write(p.read_text())
    hk=bpy.data.texts.new('AFTERWAVE  ·  Read me')
    hk.write('逆潮   /   香港島 中環  v'+Ver+'\n1 unit = 1 metre. HK1980, local origin E834450 N816250. Z = mPD.\nPlay 1–720 at 24 fps; camera markers change automatically. Open at f316 for street lighting.\nAll collections and materials are appended and editable. Geometry far from the harbour is context massing.\nThe lobby and workspace layout are interpretive. See README and Credits.\nInteractive scene: https://yufengsika.github.io/hk-island-assets/central/')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
                v.clip_start=.041;v.clip_end=9700;v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_distance=7.011;v.region_3d.view_location=mxy(-28.5,10.92,5.45)
    for im in bpy.data.images:
        if im.source=='FILE' and not im.packed_file and im.has_data:
            try:im.pack()
            except Exception as ex:note('texture',im.name,str(ex))
    bpy.ops.file.pack_all()
    data={'blender':bpy.app.version_string,'frame_range':[1,720],'fps':24,'source':'central-3d','metres':1,'geography':heads,'collection_instances':instances,
        'collections':len(bpy.data.collections),'data_meshes':len(bpy.data.meshes),'scene_objects':len(sc.objects),'geometry_triangles':sum(max(0,len(m.loops)-2*len(m.polygons)) for m in bpy.data.meshes),
        'materials':len(bpy.data.materials),'actions':len(bpy.data.actions),'cameras':len(shots),'skeletons':len(bpy.data.armatures),'images':len(bpy.data.images),'packed':sum(bool(im.packed_file) for im in bpy.data.images),
        'layers':[k for k in C],'assembly_seconds':time.monotonic()-start,'scene_version':Ver}
    note('stats',str(data)[:776])
    res=bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True,check_existing=False)
    assert 'FINISHED' in res
    data['file_size']=FILE.stat().st_size;data['saved_seconds']=time.monotonic()-start
    (OUT/('Inventory_v'+Ver+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False))
    note('SAVED',FILE,data['file_size'])
if __name__=='__main__':assemble()
