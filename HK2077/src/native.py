"""Write the metric source scene. Preview photographs use the same meshes as the editable file."""
from pathlib import Path
import numpy as np, bpy, math, json
from mathutils import Vector
import assembly, finishes, lights, topology
ROOT=Path(__file__).resolve().parents[1]
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(key,recipe):
    rgb,metal,rough,alpha,emit=recipe
    color=[lin(q) for q in rgb]+[1]
    a=bpy.data.materials.new(key);a.use_nodes=True
    a.diffuse_color=(*color[:3],alpha)
    a.metallic=metal;a.roughness=rough
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=color;p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if alpha<.995:
        p.inputs['Alpha'].default_value=alpha
        p.inputs['IOR'].default_value=1.48
    if emit:
        p.inputs['Emission Color'].default_value=color;p.inputs['Emission Strength'].default_value=3*emit
    finishes.surface(a.node_tree,p,key,color,metal,rough,alpha,emit)
    return a
def mesh(name,parts,materials,collection):
    coords=[];triangles=[];m_ids=[];mats=[];n=0
    for k,part in parts.items():
        v,f=part.arr()
        if len(f)<1:continue
        xyz=v[f]
        f=f[np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)>1.e-7]
        if not len(f):continue
        coords.append(v);triangles.append(f+n);n+=len(v)
        m_ids.append(np.full(len(f),len(mats),dtype=np.int32));mats.append(materials[k])
    if not coords:return
    coords=np.vstack(coords)
    pivot=(coords.min(0)+coords.max(0))*.5
    coords-=pivot
    t=np.vstack(triangles).astype('i4');n=len(t)
    if name=='MAP.00.Terrain.ridge':
        # Adjacent clipped terrain cells share boundary vertices for continuous normals.
        coords,indices=np.unique(coords.round(3),axis=0,return_inverse=True)
        t=indices.ravel()[t].astype('i4')
    me=bpy.data.meshes.new(name)
    for mat in mats:me.materials.append(mat)
    me.vertices.add(len(coords));me.vertices.foreach_set('co',coords.ravel())
    loops,starts,slots=topology.recover(coords,t,np.concatenate(m_ids))
    me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops)
    me.polygons.add(len(starts))
    me.polygons.foreach_set('loop_start',starts)
    me.polygons.foreach_set('material_index',slots)
    terrain=name in ('MAP.03.Horizon.Terrarium','MAP.00.Terrain.ridge') or name.startswith('MAP.00.Harbour.Swell.')
    smooth=terrain or not name.startswith(('MAP.','LANDMARK.','MEASURED.','BASES.'))
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(starts),dtype=bool))
    me.update(calc_edges=True)
    if smooth and not terrain:me.set_sharp_from_angle(angle=math.radians(28. if name.startswith('WK.03.Taxi.') else 38. if name.startswith('WK.02.Taxi.') else 46.0))
    me['source_triangles']=n;me['planar_quads']=n-len(starts)
    obj=bpy.data.objects.new(name,me)
    obj.location=pivot;obj['part_id']=name;collection.objects.link(obj)
    return obj
def environment(sc,lighting):
    sky=bpy.data.worlds.new('Victoria Harbour · summer sky');sc.world=sky;sky.use_nodes=True
    nodes=sky.node_tree.nodes
    links=sky.node_tree.links
    bg=nodes.get('Background')
    tex=nodes.new('ShaderNodeTexCoord');vec=nodes.new('ShaderNodeSeparateXYZ')
    links.new(tex.outputs['Normal'],vec.inputs['Vector'])
    invert=nodes.new('ShaderNodeMath');invert.operation='MULTIPLY';invert.inputs[1].default_value=-1
    links.new(vec.outputs['Z'],invert.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB')
    e=ramp.color_ramp.elements;e[0].color=(.97,1.14,1.26,1);e[1].color=(.13,.32,.63,1)
    e.new(.24).color=(.37,.68,1.15,1)
    links.new(invert.outputs[0],ramp.inputs[0]);links.new(ramp.outputs[0],bg.inputs['Color'])
    tex.location=(-1334,286);vec.location=(-1048,350);invert.location=(-795,342);ramp.location=(-538,352)
    bg.location=(93,22);nodes.get('World Output').location=(386,22)
    finishes.cloud_layer(sky.node_tree,tex.outputs['Normal'],ramp.outputs[0],bg)
    bg.inputs['Strength'].default_value=.612
    d=bpy.data.lights.new('15h42 · soft sun','SUN');d.energy=4.36;d.angle=math.radians(2.05);d.color=(1.,.86,.69)
    sun=bpy.data.objects.new('15h42 · soft sun',d);lighting.objects.link(sun)
    sun.location=(-720,-450,900)
    sun.rotation_euler=Vector((.59,.51,-.86)).to_track_quat('-Z','Y').to_euler()
def native(s):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name='2077 · Victoria Harbour v2.0';sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    sc['grid']='EPSG:2326 · HK1980';sc['origin_easting_m']=834450.;sc['origin_northing_m']=816250.;sc['up']='Z / mPD · designed water = 0.0 m'
    cols={};cams={}
    top={}
    def folder(key,parent=None):
        if key not in top:
            v=bpy.data.collections.new(key)
            (parent if parent is not None else sc.collection).children.link(v)
            top[key]=v
        return top[key]
    def col(c):
        if c not in cols:
            branch=c.split('.')[0]
            title={'WK':'01–03 · 西九 West Kowloon','HK':'04–07 · 港島 Hong Kong Island','VH':'08–10 · 維港 Victoria Harbour',
                   'MAP':'20 · 地形及街廓 Context','LANDMARK':'21 · 地標 Landmarks','BASES':'22 · 基座 Foundations',
                   'MEASURED':'23 · 測繪分體 Survey mesh','SURVEY':'24 · 中環建築 Central','ROOMS':'25 · 室內 Rooms',
                   'Cameras · 2077':'00 · 機位 Cameras','Sky & sun':'99 · 天光與燈具 Lighting',
                   'Physical lighting · 2077':'99 · 天光與燈具 Lighting'}.get(branch,'30 · 其他 Other')
            parent=folder(title)
            if branch in ('WK','HK','VH','MAP') and c.count('.')>=2:
                parent=folder('.'.join(c.split('.')[:2]),parent)
            cols[c]=folder(c,parent)
        return cols[c]
    folder('00 · 機位 Cameras')
    sc['edition']='HK2077 v2.0'
    sc['file_guide']='Text Editor / HK2077_README_v2.0'
    sc['coverage']='Static study • 10 sites • local cut 7180 × 5630 m inc. water • schematic outside'
    sc['credit']='HK SAR Government and relevant organisations / Lands Department · © OpenStreetMap contributors · Mapzen · See HK2077/Sources'
    guide=bpy.data.texts.new('HK2077_README_v2.0')
    guide.use_fake_user=True
    guide.write('逆潮   /   HK2077    2.0\n西九至中環  ·  共享三維母場景\n\n'
                '1 m   /   HK1980  EPSG:2326   /   E 834450 + X    N 816250 + Y    Z mPD\n'
                '00  按區尋找攝影機，選中後 Set Active Camera。鏡頭共用場景，沒有腳本自動執行。\n'
                '01–03  西九換乘、柯士甸道、空中的士\n04–07  中環、半山、皇后像廣場、金鐘\n'
                '08–10  七號碼頭、市集、海底通道\n'
                '20–25  城市底層、測繪建築及室內。物件完整識別碼在 part_id，植栽共用網格在 prototype。\n'
                'source_csuid 對應 Survey 表的完整分體編號。多項以 | 分隔。對應地塊包含設計推斷。\n'
                '99  日光和區內固定燈具。Cycles 靜幀設定 3840 × 2160，AgX。\n'
                '靜態設計研究。現有地形和建築有簡化，未來構築物及室內佈局屬創作，沒有工程或導航用途。\n'
                'Sources and credits / https://github.com/yufengsika/hk-island-assets/tree/2077/HK2077/Sources\n'
                'Lands Department / The Government of the HKSAR and relevant organisations. © OpenStreetMap contributors (ODbL).\n'
                'Mapzen terrain / milleleaf HK building dataset / Noto CJK (OFL).\n\n')
    for name,eye,target,lens in sorted(s.cameras):
        guide.write(f'{name:36}   {lens:5.1f} mm   {eye[2]:8.2f} mPD\n')
    mtl={key:material(key,value) for key,value in s.mats.items()}
    def area_id(name):
        arc=name.split('.')
        return '.'.join(arc[:3 if len(arc)>2 and arc[0] in ('WK','HK','VH','MAP') and not arc[2].isdecimal() else 2])
    for name,parts in s.groups.items():
        prefix=area_id(s.instances[name][0][0] if name in s.instances and s.instances[name] else name)
        if not parts:continue
        ob=mesh(name,parts,mtl,col(prefix))
        if ob is None:continue
        if name in getattr(s,'parcel_refs',{}):ob['source_csuid']=s.parcel_refs[name]
        if name in s.instances:
            pivot=ob.location.copy()
            for i,(label,base,yaw,scale) in enumerate(s.instances[name]):
                o=ob if not i else bpy.data.objects.new(label,ob.data)
                if i:col(area_id(label)).objects.link(o)
                o.name=label;o['part_id']=label;o['prototype']=name
                o.scale=(scale,)*3
                o.rotation_euler[2]=yaw
                o.location=Vector(base)+o.rotation_euler.to_matrix()@(scale*pivot)
    for name,eye,target,lens in s.cameras:
        c=bpy.data.cameras.new(name);c.lens=lens;c.sensor_width=36;c.clip_start=.08;c.clip_end=39500
        o=bpy.data.objects.new(name,c);o.location=eye
        o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        o['target_m']=list(target);c.display_size=1.2;col('Cameras · 2077.'+name[:2]).objects.link(o);cams[name]=o
    sc.camera=cams['01.WK09_South']
    environment(sc,col('Sky & sun'))
    lights.practicals(sc,col('Physical lighting · 2077'),s)
    sc.render.resolution_percentage=100;sc.render.resolution_x=1536;sc.render.resolution_y=864
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=4;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=8
    sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.325
    try:sc.view_settings.look='AgX - Medium High Contrast'
    except TypeError:pass
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
    print('BLENDER SCENE',bpy.app.version_string, len(bpy.data.objects),'objects',len(s.cameras),'cameras',flush=True)
    return sc,cams
def proof(sc,cams,name,basename,path):
    path.mkdir(exist_ok=True,parents=True)
    sc.camera=cams[name];sc.render.filepath=str(path/(basename+'_v2.0.jpg'))
    print('PROOF',name,sc.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)
def setup_ui(sc):
    sc.camera.data.clip_end=39500.
    sc.render.filepath='//Images/HK2077_'
    sc.render.resolution_x=3840;sc.render.resolution_y=2160
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.cycles.samples=128;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=3
    sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.016
    sc.cycles.transparent_max_bounces=12
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.clip_start=.09;sp.clip_end=43000
                sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.shading.show_object_outline=False
                rg=sp.region_3d
                if rg:
                    rg.view_distance=1375
                    rg.view_location=(398.,2256.,383.)
                    rg.view_rotation=sc.camera.rotation_euler.to_quaternion()
                    rg.view_perspective='PERSP'
    bpy.context.view_layer.update()
def save(sc,file):
    setup_ui(sc)
    bpy.context.preferences.filepaths.save_version=0
    # A single native Zstandard stream is supported by Blender itself.
    # Write to runner scratch, optimise disk size, then verify via open_mainfile.
    import subprocess, tempfile, shutil
    if shutil.which('zstd'):
        with tempfile.TemporaryDirectory() as tmp:
            raw=Path(tmp)/file.name
            bpy.ops.wm.save_as_mainfile(filepath=str(raw),compress=False,check_existing=False,relative_remap=False)
            subprocess.run(['zstd','-q','-f','-16','-T2',str(raw),'-o',str(file)],check=True)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,check_existing=False)
    print('NATIVE',file.name,file.stat().st_size,'bytes',flush=True)
def fast(sc,width=1536,spp=5):
    sc.render.resolution_x=width;sc.render.resolution_y=width*9//16
    sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=8
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
