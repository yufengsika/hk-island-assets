"""Read-only delivery QA. Run on the checked-out edition. No rendering or repo writes."""
from pathlib import Path
from PIL import Image
import csv, hashlib, json, math, re, struct, sys
from urllib.parse import unquote,urlsplit

root=Path(__file__).resolve().parents[1]
rec=root/'Records'
imgs=root/'Views'
assets=root/'Assets'
plates=assets/'Views'
name=lambda s:'HK2077_'+s+'_v2.0'
def load(folder,key):
    return json.loads((folder/(name(key)+'.json')).read_text(encoding='utf-8'))
def size(path,wanted=None):
    assert path.is_file() and not path.is_symlink() and path.stat().st_size>0,path
    if wanted is not None:assert path.stat().st_size==wanted,path
def digest(path,wanted):
    size(path)
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==wanted,path
def image(path,dims=None):
    size(path)
    with Image.open(path) as im:
        assert im.format=={'.jpg':'JPEG','.png':'PNG'}[path.suffix] and im.mode in ('RGB','RGBA','L'),path
        if dims:assert im.size==dims,(path,im.size)
        im.load()
        assert im.convert('L').getextrema()[1]-im.convert('L').getextrema()[0]>15,path
def rows(key):
    with (rec/(name(key)+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def unique(key,field):
    src=rows(key)
    ids={r[field]:r for r in src}
    assert len(src)==len(ids) and '' not in ids,key
    return ids
def parseglb(p):
    with p.open('rb') as f:
        magic,version,length,n,j=struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,length,j)==(b'glTF',2,p.stat().st_size,b'JSON')
        doc=json.loads(f.read(n))
        assert not doc.get('images') and len(doc['buffers'])==1 and 'uri' not in doc['buffers'][0]
        data,typ=struct.unpack('<I4s',f.read(8))
        assert typ==b'BIN\0' and data==length-n-28 and 0<=data-doc['buffers'][0]['byteLength']<4
    return doc

def inspect_release():
    scene=load(rec,'Scene')
    report=load(rec,'Validation')
    assert report['blender_reopened'] and scene['geometry']==report['scoped_geometry']
    assert scene['build']['ref']=='refs/heads/2077' and scene['build']['blender'].startswith('5.2.1')
    geo=scene['geometry']
    for tag,value in scene['build']['source_sha256'].items():digest(root/tag,value)
    hashes={e['file']:e['sha256'] for e in report['models']}
    objects=unique('Objects','part_id')
    cameras=unique('Cameras','name')
    survey=unique('Survey','csuid')
    assert len(survey)==scene['source_records']['local_records']==7831
    assert all(abs(float(r['source_top_mPD'])-float(r['source_base_mPD'])-float(r['difference_m']))<.003 for r in survey.values())
    linked={s for row in objects.values() for s in row['source_csuid'].split('|') if s}
    # Group metadata precedes the ground-height filter in the v2.0 model.
    # Distinguish the declared group, an existing mesh, and actual triangles.
    exception=unique('OutlineAudit','csuid')
    skipped={k for k,r in survey.items() if r['route']=='outline'
             and float(r['source_top_mPD'])<float(r['model_ground_mPD'])+.08}
    assert skipped==set(exception) and len(skipped)==130
    assert all(abs(float(v['source_top_mPD'])-float(v['model_ground_mPD'])-float(v['top_minus_ground_m']))<1.e-5 for v in exception.values())
    assert all(all(float(v[k])==float(survey[i][k]) for k in ('source_base_mPD','source_top_mPD','east_local_m','north_local_m','model_ground_mPD')) for i,v in exception.items())
    assert all(v['exported_outline_triangles']=='0' for v in exception.values())
    unbatched={k for k,q in exception.items() if q['batch_link_only']=='0'}
    assert len(unbatched)==26 and linked==set(survey)-unbatched
    assert set(exception)-unbatched=={k for k,q in exception.items() if q['batch_link_only']=='1'}
    assert len(linked-skipped)==7701
    for k,q in survey.items():
        if q['route']=='outline':
            group=q['lookup']
            if k in unbatched:assert group not in objects,k
            else:assert k in objects[group]['source_csuid'].split('|'),k
    print('AUDIT parcel ledger',len(survey),'registered',len(linked),'IDs on populated groups',len(skipped),'outline exceptions. Geometry is verified during replay.',flush=True)
    assert len(objects)==geo['objects']==6541 and len(cameras)==geo['cameras']==112
    assert len(unique('Materials','material'))==geo['materials']==1105
    assert sum(int(v['triangle_equivalent']) for v in objects.values())==geo['evaluated_triangles']
    assert len({v['blender_mesh'] for v in objects.values()})==geo['meshes']
    by_model=set()
    for m in report['models']:
        path=root/'Models'/m['file']
        size(path,m['bytes'])
        digest(path,m['sha256'])
        if path.suffix!='.glb':continue
        g=parseglb(path)
        tag=path.name.split('_')[1]
        ids=[n['name'] for n in g['nodes'] if 'mesh' in n]
        assert len(ids)==len(set(ids))
        assert not by_model.intersection(ids)
        assert set(ids)=={k for k,v in objects.items() if v['glb']==tag}
        by_model.update(ids)
        shots={n['name'] for n in g['nodes'] if 'camera' in n}
        assert shots==(set(cameras) if tag=='Districts' else set())
    assert by_model==set(objects)
    checks=load(rec,'Trace')
    assert len(checks['paths'])==241 and all(r['passed'] and not r['support_discontinuities'] for r in checks['paths'].values())
    assert len(checks['views'])==112
    print('AUDIT source and geometry',len(hashes),'models',len(survey),'source parts',len(by_model),'mesh placements',len(checks['paths']),'paths',flush=True)
    placement=load(assets,'Placement')
    studio=load(plates,'Studio')
    assert hashes[placement['source']]==placement['source_sha256']
    assert len(placement['assets'])==len(studio['plates'])==12
    extracted=set()
    for a,p in zip(placement['assets'],studio['plates']):
        glb=assets/a['file']
        assert p['source']==a['file'] and p['source_sha256']==a['sha256']
        digest(glb,a['sha256']);size(glb,a['bytes'])
        original=set(a['source_objects'])
        assert len(original)==a['parts']==p['objects'] and not extracted.intersection(original)
        extracted.update(original)
        assert original=={n['name'] for n in parseglb(glb)['nodes'] if 'mesh' in n}
        assert sum(int(objects[k]['triangle_equivalent']) for k in original)==a['triangles']==p['triangles']
        assert a['errors']==a['warnings']==0
        digest(plates/p['jpeg'],p['sha256']);image(plates/p['jpeg'],(1200,800))
    board=plates/(name('AssetBoard')+'.jpg')
    digest(board,studio['board']);image(board)
    assert len(extracted)==156
    image(plates/'HK2077_Rail_v2.1.png',(2560,1820))
    digest(plates/'HK2077_Rail_v2.1.png','2ea3429c8dafe50742ae2f55741029b11702a35bf491095795ee1f25db9f5d11')
    image(plates/'HK2077_Fleet_v2.0.png',(2560,1820))
    digest(plates/'HK2077_Fleet_v2.0.png','403e8652da9246b578bfbc2f771478a126fc3cf916dc48b5aca4b98be2e4bf7a')
    for key in ('Plan','Elevation'):image(root/'Studies'/'Pass07'/(name(key)+'.png'),(2432,1728))
    print('AUDIT component matches',len(extracted),'nodes in 12 extracts, 12 portraits, contact sheet, 4 measured drawings',flush=True)
    photo=load(imgs,'Photography')
    assert photo['master_sha256']==hashes[name('City')+'.blend']
    frames=photo['frames']
    assert [f['frame'] for f in frames]==list(range(1,37))
    assert len({f['sha256'] for f in frames})==36 and len({f['camera'] for f in frames})==28
    assert {f['camera'][:2] for f in frames}=={'%02d'%i for i in range(1,11)}
    for f in frames:
        p=imgs/f['filename']
        digest(p,f['sha256']);size(p,f['bytes']);image(p,(1920,1080))
        assert f['master_sha256']==photo['master_sha256'] and f['engine']=='CYCLES' and f['device']=='CPU'
        c=cameras[f['camera']]
        assert abs(float(c['lens_mm'])-f['lens_mm'])<.0001
        for source,prefix in (('eye_m',''),('target_m','target_')):
            vec=struct.unpack('<3f',struct.pack('<3f',*f[source]))
            nominal=[float(c[prefix+k]) for k in ('X_m','Y_m','Z_mPD')]
            assert [round(x,5) for x in vec]==nominal
            assert abs(f[source+'_register_delta_m']-math.dist(f[source],nominal))<1e-9
    for left in range(0,12,3):
        tr=frames[left:left+3]
        assert [f['lighting'] for f in tr]==['day','sunset','blue']
        assert all(f[k]==tr[0][k] for f in tr for k in ['eye_m','target_m','lens_mm','camera'])
    assert len(photo['sheets'])==3
    for path,h in photo['sheets'].items():
        digest(imgs/path,h);image(imgs/path)
    print('AUDIT 36 verified 1080p frames, 28 registered cameras, 10 locations, 4 locked triples, 3 index sheets',flush=True)

def links():
    count=0
    paths=[root/'README.md',root/(name('Atlas')+'.md'),assets/(name('Assets')+'.md'),
           imgs/(name('Plates')+'.md'),root/'Sources'/(name('Sources')+'.md')]
    paths.append(root/'HK2077_Atlas_v2.1.md')
    for md in paths:
        size(md)
        s=md.read_text(encoding='utf-8')
        targets=re.findall(r'\]\(([^)]+)\)',s)
        assert targets and 'undefined' not in s and 'NaN' not in s,md
        for target in targets:
            u=urlsplit(target)
            if u.scheme:continue
            if u.path:
                p=(md.parent/unquote(u.path)).resolve()
                assert p.is_relative_to(root.parent) and p.exists(),(md,target)
                count+=1
    print('AUDIT',len(paths),'readers,',count,'relative references verified',flush=True)

def replay():
    # Observe an unchanged build. Record each footprint's own triangle contribution
    # before merging by tile, even if it shares a tile with other parcels.
    import district,check,numpy as np
    from collections import Counter
    survey=unique('Survey','csuid')
    source={k:v for k,v in survey.items() if v['route']=='outline'}
    ledger=unique('OutlineAudit','csuid')
    original=district.infill
    seen={};grouped=Counter()
    def observe(scene,row,registry,plan):
        uid=row[2]
        assert uid not in seen and uid in source,uid
        group=source[uid]['lookup']
        before={k:len(v.i)//3 for k,v in scene.groups.get(group,{}).items()}
        original(scene,row,registry,plan)
        assert registry[-1][0:2]==(uid,group),(registry[-1],uid,group)
        count=0
        for k,batch in scene.groups[group].items():
            if len(batch.i)//3==before.get(k,0):continue
            v,t=batch.arr()
            tris=v[t[before.get(k,0):]]
            normals=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
            count+=int((np.linalg.norm(normals,axis=1)>1e-7).sum())
        seen[uid]=count
        if count:grouped[group]+=count
        else:
            assert row[5]<row[-1]+.08,(uid,row[5],row[-1])
    district.infill=observe
    try:check.run()
    finally:district.infill=original
    assert set(seen)==set(source) and len(seen)==7131
    assert {k for k,n in seen.items() if n==0}==set(ledger)
    ref={k:int(v['triangle_equivalent']) for k,v in unique('Objects','part_id').items() if k.startswith(('MAP.01.','MAP.02.'))}
    assert dict(grouped)==ref,(len(grouped),len(ref),[(key,n,ref.get(key)) for key,n in grouped.items() if ref.get(key)!=n][:8])
    print('FOOTPRINTS',len(seen),'tested',sum(bool(n) for n in seen.values()),'nonempty',
          len(ledger),'without geometry',len(ref),'published meshes',sum(ref.values()),'triangles',flush=True)

def compare_buffers():
    # Verify every accessor of each outline against the published GLB, independent
    # of global buffer offsets. A matching object count alone is insufficient.
    def capture(p):
        doc=parseglb(p)
        nodes={n['name']:n for n in doc['nodes'] if 'mesh' in n and n['name'].startswith(('MAP.01.','MAP.02.'))}
        result={}
        with p.open('rb') as f:
            f.seek(12);start=28+struct.unpack('<I',f.read(4))[0]
            def data(idx):
                a=doc['accessors'][idx];b=doc['bufferViews'][a['bufferView']]
                assert a.get('byteOffset',0)==0
                f.seek(start+b.get('byteOffset',0))
                buf=f.read(b['byteLength'])
                assert len(buf)==b['byteLength']
                return a['count'],a['componentType'],hashlib.sha256(buf).digest()
            for key,n in nodes.items():
                mesh=doc['meshes'][n['mesh']]
                ps=mesh['primitives']
                point=ps[0]['attributes']['POSITION']
                assert all(q['attributes']['POSITION']==point for q in ps)
                result[key]=(n['translation'],data(point),[(doc['materials'][q['material']]['name'],data(q['indices'])) for q in ps])
        return result
    fn=name('Setting')+'.glb'
    x=capture(root/'Models'/fn);y=capture(root/'Checks'/fn)
    assert x==y and len(x)==1323
    print('BUFFERS',len(x),'matching outline mesh positions, indices, material slots and translations in the archived GLB',flush=True)

def compare():
    compare_buffers()
    a=load(rec,'Scene');b=load(root/'Checks','Scene')
    assert a['geometry']==b['geometry']
    assert a['build']['source_sha256']==b['build']['source_sha256']
    for k in ['source_ids_linked','counts','water_relief','outer','reserved_sites','clipped_sites','augmented_frontages']:
        assert a['source_records'][k]==b['source_records'][k],k
    x=load(rec,'Trace');y=load(root/'Checks','Trace')
    assert x['paths'].keys()==y['paths'].keys() and x['views'].keys()==y['views'].keys()
    for k,r in x['paths'].items():
        assert y['paths'][k]['passed'] and r['points_m']==y['paths'][k]['points_m'],k
    print('REBUILD sample coordinates, identifiers, meshes, material counts, water and placements match published edition',flush=True)

if __name__=='__main__':
    if sys.argv[1:]==['compare']:compare()
    elif sys.argv[1:]==['replay']:replay()
    else:
        inspect_release()
        links()
