"""Remote build receipts, derived from the scene rather than production targets."""
from pathlib import Path
from math import atan2,degrees,atan,radians,tan,isfinite
import bpy,sys,csv,json,time,platform,os,collections,hashlib
from mathutils import Vector
from collections import Counter,defaultdict
import numpy as np
import district,fabric
ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/'Checks'
def versioned(key,ext='json'):
    return PATH/('HK2077_'+key+'_v2.0.'+ext)
def dump(dst,obj):
    dst.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=2,default=lambda x:x.item())+'\n','utf-8')
def csv_out(key,fields,rows):
    with versioned(key,'csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def safe(text):
    # Data source titles stay plain text in Excel and LibreOffice.
    return ("'" if str(text).strip().startswith(('=','+','-','@')) else '')+str(text)
def xyz(v):return [round(float(q),5) for q in v]
def srgb(x):
    return max(0.,min(1.,12.92*x if x<=.0031308 else 1.055*x**(1./2.4)-.055))
def survey(s):
    """Identify all the records contributing to each object, even inside a batched block."""
    import waterfront
    shore={getattr(waterfront,i):'WK.01.Shore.'+k for i,k in (
        ('PALACE','Palace'),('FREESPACE','Freespace'),('PAVILION','Pavilion'),
        ('MPLUS','Mplus'),('PODIUM','Mplus'))}
    bespoke={'HSBC':'HK.06.HSBC','ICC':'WK.01.ICC','ICCTail':'WK.01.ICC.Lobby.DragonTail'}
    byprefix=defaultdict(list)
    g=district.read_map()
    public={u:(group,n) for u,group,n in s.context_register}
    old={u:(k,n) for k,u,n in s.source_log}
    named={u:(k,n) for u,k,n in s.reintegrated}
    blocks={u:group for u,group,b,t in s.registry}
    adjusted=set(g['clipped'])
    log=[];tally=Counter()
    for k,typ,uid,name,b,t,x,y,parts,grade in g['sites']:
        if uid in public:cat,link='GLTF0',public[uid][0]
        elif uid in named:cat,link='landmark','LANDMARK.'+named[uid][0]
        elif uid in old:cat,link='survey+detail','SURVEY.'+old[uid][0]
        elif uid in blocks:cat,link='outline',blocks[uid]
        elif uid in s.podium_register:cat,link='matched podium',s.podium_register[uid]
        elif uid in fabric.WATER:cat,link='waterfront design',shore[uid]
        elif k:cat,link='custom',bespoke.get(k,k)
        else:cat,link='reserved',''
        if cat in ('custom','reserved','waterfront design'):print('SITE_NOTE',uid,k,name,cat,b,t,x,y,grade,flush=True)
        if link:byprefix[link].append(uid)
        log.append((uid,k,safe(name),typ,cat,link,b,t,round(t-b,3),x,y,round(grade,3),len(parts),int(uid in adjusted)))
        tally[cat]+=1
    s.parcel_refs={}
    matched=set()
    all_ids=set()
    for part in s.groups:
        key=part
        while key:
            if key in byprefix:
                ids=sorted(set(byprefix[key]))
                s.parcel_refs[part]='|'.join(ids)
                matched.add(key)
                all_ids.update(ids)
                break
            key=key.rpartition('.')[0]
    gaps=set(byprefix)-matched
    print('LOOKUPS',len(all_ids),'ids',len(s.parcel_refs),'groups',len(gaps),'unassigned',sorted(gaps)[:6],flush=True)
    csv_out('Survey','csuid key source_title source_type route lookup source_base_mPD source_top_mPD difference_m east_local_m north_local_m model_ground_mPD footprint_parts clipped',log)
    csv_out('Replanning','csuid condition',[(i,'future site or corridor') for i in g['replaced']]+[(i,'clipped footprint') for i in g['clipped']])
    return dict(source_ids_linked=len(all_ids),unlinked_lookup_keys=sorted(gaps),local_records=len(log),distinct_identifiers=len(set(r[0] for r in log)),
                counts=dict(tally),reserved_sites=len(g['replaced']),clipped_sites=len(g['clipped']),
                augmented_frontages=s.fabric_stats,outer=s.terrain_credits,water_relief=s.swell)
def views(cams,sc,report):
    rows=[];ref={}
    for c in sorted(cams,key=lambda c:c.name):
        name=c.name;d=c.data;pos=c.location;aim=Vector(c['target_m'])
        fwd=c.rotation_quaternion if c.rotation_mode=='QUATERNION' else c.rotation_euler.to_quaternion()
        forward=fwd@Vector((0,0,-1));v=(aim-pos).normalized()
        assert abs(forward.dot(v)-1.) < .00002, name
        assert d.sensor_width==36 and d.type=='PERSP'
        ray=report['views'][name]['ray'] or ('','','')
        rows.append((name,*xyz(pos),*xyz(aim),round(d.lens,4),round(degrees(2*atan(18/d.lens)),3),
                     round(degrees(atan2(v.x,v.y))%360,3),round(degrees(atan2(v.z,v.xy.length)),3),
                     round((aim-pos).length,3),sc.view_settings.view_transform,round(sc.view_settings.exposure,4),
                     ray[0],ray[1],ray[2]))
        ref[name]=dict(pos=xyz(pos),aim=xyz(aim),lens=d.lens)
    csv_out('Cameras','name X_m Y_m Z_mPD target_X_m target_Y_m target_Z_mPD lens_mm horizontal_fov_deg heading_from_north_deg elevation_deg focus_reference_m view_transform exposure_EV first_hit_m first_mesh first_material',rows)
    return ref
def write(sc,counts,report,geo,elapsed):
    bpy.context.view_layer.update()
    objects=[o for o in sc.objects if o.type=='MESH']
    lights=Counter(o.data.type for o in sc.objects if o.type=='LIGHT')
    cams=[o for o in sc.objects if o.type=='CAMERA']
    ph=views(cams,sc,report)
    rows=[];ref={};prototypes={};districts=defaultdict(lambda:Counter());mats=defaultdict(set)
    for o in sorted(objects,key=lambda o:o['part_id']):
        key=o['part_id'];m=o.data
        assert key not in ref and not o.parent and not o.hide_render and not o.modifiers,key
        arc=key.split('.');part='.'.join(arc[:2])
        variant='Districts' if key.startswith(('HK.','WK.','VH.')) else 'Setting'
        inst=o.get('prototype','')
        if m.as_pointer() not in prototypes:
            tri=len(m.loops)-2*len(m.polygons)
            stats=dict(vertices=len(m.vertices),polygons=len(m.polygons),triangles=tri,quads=m.get('planar_quads',0))
            assert m['source_triangles']==tri and tri>0,key
            prototypes[m.as_pointer()]=stats
            districts[part].update(unique_triangles=tri,unique_meshes=1)
            for mat in m.materials:
                if mat:mats[mat.name].add(m.name)
        stats=prototypes[m.as_pointer()]
        districts[part].update(objects=1,instanced=int(bool(inst)),drawn_triangles=stats['triangles'])
        b=np.asarray([tuple(o.matrix_world@Vector(q)) for q in o.bound_box])
        norm=o.rotation_euler.to_quaternion()@Vector((1,0,0))
        assert np.isfinite(b).all() and min(o.scale)>0 and abs(max(o.scale)-min(o.scale))<1e-5,key
        rows.append((key,o.name,inst,m.name,variant,part,*xyz(o.location),round(o.rotation_euler.z,7),round(o.scale.x,7),
                     *xyz(b.min(0)),*xyz(b.max(0)),stats['triangles'],stats['quads'],len(m.materials),o.get('source_csuid','')))
        ref[key]=dict(file=variant,pos=xyz(o.location),east=xyz(norm),scale=o.scale.x,
                      triangles=stats['triangles'],prototype=inst or key,csuid=o.get('source_csuid',''))
    csv_out('Objects','part_id blender_object linked_prototype blender_mesh glb collection pivot_X_m pivot_Y_m pivot_Z_mPD yaw_rad scale min_X_m min_Y_m min_Z_mPD max_X_m max_Y_m max_Z_mPD triangle_equivalent planar_quads material_slots source_csuid',rows)
    csv_out('Materials','material unique_meshes base_srgb_hex metalness roughness alpha node_count',[
        (k,len(mats[k]),'#'+''.join('%02x'%int(255*srgb(q)+.5) for q in bpy.data.materials[k].diffuse_color[:3]),
         round(bpy.data.materials[k].metallic,3),round(bpy.data.materials[k].roughness,3),
         round(bpy.data.materials[k].diffuse_color[3],4),len(bpy.data.materials[k].node_tree.nodes)) for k in sorted(mats)])
    dump(PATH/'_compare.json',dict(objects=ref,cameras=ph))
    pool=Counter()
    for v in prototypes.values():pool.update(v)
    assert sum(item['unique_triangles'] for item in counts['files'].values())==pool['triangles']
    assert len(prototypes)==sum(item['unique_meshes'] for item in counts['files'].values())
    assert not any(img.source in ('FILE','MOVIE','SEQUENCE','TILED') and img.filepath and not img.packed_file for img in bpy.data.images)
    assert not any(t.use_module for t in bpy.data.texts)
    checks=report['totals'].copy()
    checks['by_kind']=dict(Counter(v['kind'] for v in report['paths'].values()))
    checks['by_prefix']=dict(Counter(k[:2] for k in report['paths']))
    checks['failed']=[k for k,v in report['paths'].items() if not v['passed']]
    checks['metres_by_kind']={kind:round(sum(v['length_m'] for v in report['paths'].values() if v['kind']==kind),2) for kind in checks['by_kind']}
    checks['distance_basis']='Sum of test segments. Parallel checks and reused sections count individually.'
    proto_counts=Counter(o.get('prototype','') for o in objects)
    physical=dict(urban_taxis=proto_counts['WK.02.Taxi.Shell'],double_deckers=proto_counts['WK.02.DoubleDecker.Body'],
                  linked_trees=sum(n for k,n in proto_counts.items() if k.startswith('WK.01.Ground.Arbor.Form')),
                  tree_forms=sum(1 for k in proto_counts if k.startswith('WK.01.Ground.Arbor.Form')))
    print('PHYSICAL',physical,flush=True)
    aspects=dict(physical=physical,cameras=len(cams),meshes=len(prototypes),objects=len(objects),lights=dict(lights),
                 collections=len(sc.collection.children_recursive),materials=len(mats),
                 placement_types=dict(Counter(o['prototype'].split('.')[2] for o in objects if o.get('prototype'))),
                 image_textures=sum(1 for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE'),
                 libraries=len(bpy.data.libraries),instances=sum(1 for ob in objects if ob.get('prototype')),
                 shared_geometry=dict(pool),evaluated_triangles=counts['triangles'])
    build=dict(release='2.0',ref=os.getenv('GITHUB_REF',''),sha=os.getenv('GITHUB_SHA',''),
               run=os.getenv('GITHUB_RUN_ID',''),platform=platform.platform(),python=sys.version.split()[0],
               processor=next((r.split(':')[-1].strip() for r in Path('/proc/cpuinfo').read_text().splitlines() if r.startswith('model name')),platform.machine()) if Path('/proc/cpuinfo').exists() else platform.machine(),
               cpus=os.cpu_count(),blender=bpy.app.version_string,engine=sc.render.engine,device=sc.cycles.device,
               build_and_reopen_seconds=round(elapsed,2),units='1 m',coordinates='EPSG:2326',origin_EN=[834450,816250],up='mPD')
    from scenery import X0,Y0,X1,Y1,TERRAIN,CITY
    from archive import ARCHIVE
    build['source_sha256']={}
    for p in (TERRAIN,CITY,ARCHIVE):
        with p.open('rb') as f:build['source_sha256'][str(p.relative_to(ROOT))]=hashlib.file_digest(f,'sha256').hexdigest()
    geo['inner_extent_local_m']=[X0,Y0,X1,Y1]
    geo['inner_rectangle_including_sea_m2']=(X1-X0)*(Y1-Y0)
    geo['areas_note']='Inner working extent, including the sea. Not developed or walkable area.'
    dump(versioned('Scene'),dict(build=build,geometry=aspects,source_records=geo,
                                  groups=dict(sorted(districts.items())),checks=checks,glb=counts['files']))
    print('INVENTORY',aspects,flush=True)
    print('REGISTER',geo['counts'],flush=True)
    print('TESTS',checks['by_kind'],checks['failed'][:15],flush=True)
    print('SOURCE',build,flush=True)
