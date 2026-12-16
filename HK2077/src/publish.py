"""Gate the cloud edition. Assemble only derived outputs, never credentials or runner caches."""
from pathlib import Path
import csv,sys,os,shutil,hashlib,json,platform,re,datetime
root=Path(__file__).resolve().parents[1]
temp=root/'Checks'
models=root/'Models'
records=root/'Records'
def check(yes,err):
    if not yes:raise ValueError(err)
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def source(name,suffix):
    p=temp/('HK2077_'+name+'_v2.0.'+suffix)
    check(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<104857600,'Incorrect asset '+p.name)
    return p
def summarize():
    master=source('City','blend')
    a=source('Setting','glb')
    b=source('Districts','glb')
    model_files=[master,a,b]
    log_files=[source(k,'csv') for k in ['Objects','Cameras','Survey','Replanning','Materials']]
    log_files.extend(source(k,'json') for k in ['Scene','Trace'])
    scene=json.loads(source('Scene','json').read_text())
    checks=json.loads(source('Trace','json').read_text())
    checks_ok=scene['checks']
    n=scene['geometry']
    check(n['libraries']==0 and n['cameras']>=112,'Incomplete camera set or dependencies')
    check(n['objects']>=4500 and n['shared_geometry']['triangles']>=6750000,'Partial geometry export')
    check(len(checks['paths'])>=241 and all(v['passed'] for v in checks['paths'].values()),'Unresolved physical clearance or landing')
    check(checks_ok['paths']==checks_ok['full_pass'] and not checks_ok['failed'],'Pass count')
    check(all(k in checks_ok['by_kind'] for k in ['optical','clearance','pedestrian']),'Probe types')
    check(len(checks['views'])==n['cameras'],'Camera count changed')
    for k,total in [('Survey',scene['source_records']['local_records']),('Objects',n['objects']),
                    ('Materials',n['materials']),('Cameras',n['cameras'])]:
        with source(k,'csv').open('rt',encoding='utf-8-sig') as f:
            rows=list(csv.reader(f))
            check(len(rows)==1+total and all(len(q)==len(rows[0]) for q in rows),'CSV shape '+k)
    counts=n['physical']
    check(counts['urban_taxis']>=14 and counts['double_deckers']>=6 and counts['linked_trees']>=1500,'Incomplete vehicle or tree set')
    check(len(scene['source_records']['water_relief'])==2,'Missing water relief')
    check(scene['source_records']['counts'].get('matched podium',0)>=2,'Podium links')
    check(scene['source_records']['source_ids_linked']>=7800,'Parcel registry')
    exchanges=[]
    for path,tab in ((a,'Setting'),(b,'Districts')):
        validation=json.loads(Path(str(path)+'.json').read_text())
        ref=scene['glb'][tab]
        check(not validation['errors'] and not validation['warnings'],path.name+' validator')
        check(validation['triangles']==ref['triangles'] and validation['unique_triangles']==ref['unique_triangles'],'Triangle totals')
        check(validation['comparison']['models']==ref['groups'] and validation['comparison']['cameras']==ref['cameras'],'Native reopen vs GLB')
        check(ref['bytes']==path.stat().st_size,'File size changed')
        exchanges.append(validation)
    report=dict(build=scene['build'],models=[dict(file=p.name,sha256=digest(p),bytes=p.stat().st_size) for p in model_files],
                blender_reopened=True,object_and_camera_alignment=exchanges,checks=checks_ok,scoped_geometry=n,
                limits='Sampled mesh clearance and floor support only. No engine navigation, capacity or structural test.')
    audit=temp/'HK2077_Validation_v2.0.json'
    audit.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    log_files.append(audit)
    print('PREFLIGHT',n['objects'],n['cameras'],checks_ok['paths'],sum(p.stat().st_size for p in model_files),'bytes',flush=True)
    print('FILES',[(p.name,p.stat().st_size) for p in model_files+log_files],flush=True)
    if sys.argv[1:]!=['--stage']:return
    check(os.getenv('GITHUB_REF')=='refs/heads/2077','Branch must be 2077')
    p=records/'HK2077_Checksums_v2.0.sha256'
    check(not p.exists() and all(not (dst/f.name).exists() for dst,files in [(models,model_files),(records,log_files)] for f in files),
          'A release already exists. Advance the version and keep this release intact.')
    lines=[]
    for dst,files in [(models,model_files),(records,log_files)]:
        dst.mkdir(exist_ok=True)
        for f in files:
            target=dst/f.name
            shutil.copyfile(f,target)
            sha=digest(f)
            check(digest(target)==sha,target.name)
            lines.append(sha+'  '+str(target.relative_to(root)))
    p.write_text('\n'.join(lines)+'\n')
if __name__=='__main__':summarize()
