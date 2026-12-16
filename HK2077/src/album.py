"""Photograph the archived city. All positions, targets and geometry come from the same file."""
from pathlib import Path
import sys,os,math,json,hashlib,time,subprocess,platform,csv
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Views'
MASTER=ROOT/'Models/HK2077_City_v2.0.blend'
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def asset(code,ext='jpg'):return OUT/('HK2077_'+code+'_v2.0.'+ext)
def master():
    file=json.loads((ROOT/'Records/HK2077_Validation_v2.0.json').read_text())
    code=sha(MASTER)
    assert code==next(k['sha256'] for k in file['models'] if k['file']==MASTER.name)
    assert not (ROOT/'Checks'/MASTER.name).exists(),'Use the published master only'
    return code
# Files 01–12 form the four locked triples. All other numbers are individual views.
HERO=['01.Harbour_West','04.Exchange.EX32','05.Shelley.06','08b.Ferry']
JOBS=[[(1+3*j+i,HERO[j],mode,.39 if mode=='blue' else (.19 if j in (1,2) else .07)) for i,mode in enumerate(['day','sunset','blue'])] for j in range(4)]
JOBS.extend([
    [(13,'01.WK09_KowloonEast','day',0.),(14,'01.WK09_South','day',0.),(15,'01.WK09_Exchange','sunset',.20)],
    [(16,'01.WK09_ThroughDoor','day',.32),(17,'01.WK09_HarbourStreet','day',.22),(18,'01.WK09_BingSutt','day',.01)],
    [(19,'02.Austin_Crown','day',.46),(20,'02.AustinPavement','day',.29),(21,'02.AustinCrossing','day',.18)],
    [(22,'03.WK03_ElectricTaxi','day',.03),(23,'03.WK03_BoardCabin','day',.40),(24,'03.Airport_Exterior','sunset',.27)],
    [(25,'04.Exchange.Terrace','day',.18),(26,'04.F2.140m.Boarding','day',.23),(27,'05.MidLevels.Harbour','sunset',.17)],
    [(28,'06.Garden.Overlook','day',.47),(29,'06.Statue_Square.Atrium','day',.48),(30,'07.Queensway.40F','day',.23)],
    [(31,'08e.P7_Ticket_Hall','day',.13),(32,'08g.P7_Waterline','day',.32),(33,'09b.Wave_array','day',.02)],
    [(34,'09c.Harbour_Diner','day',.42),(35,'10.B9_Observation','day',.59),(36,'10c.Bore_East','day',.51)]])
CUTS={entry[0]:entry[1:] for block in JOBS for entry in block}
assert sorted(CUTS)==list(range(1,37)) and len({(key,mode) for key,mode,_ in CUTS.values()})==36
def capture(job):
    import bpy
    from lightstudy import rig
    from views import load,render
    digest=master()
    data=[]
    last=''
    for no,name,mode,trim in JOBS[job]:
        if mode!=last:
            sc,cams=load()
            assert set(name for name,_,_ in CUTS.values())<=set(cams),sorted(set(k for k,_,_ in CUTS.values())-set(cams))
            rig(sc,mode);last=mode;ev=sc.view_settings.exposure
        sc.view_settings.exposure=ev+trim
        c=cams[name];path=asset('%02d'%no);now=time.monotonic()
        assert not path.exists()
        spp=24 if no<=12 else 20
        render(sc,cams,name,path,1920,spp)
        data.append(dict(frame=no,filename=path.name,camera=name,eye_m=list(c.location),target_m=list(c['target_m']),
             lens_mm=c.data.lens,lighting=mode,exposure_ev=round(sc.view_settings.exposure,4),
             transform=sc.view_settings.view_transform,look=sc.view_settings.look,
             width=sc.render.resolution_x,height=sc.render.resolution_y,sample_ceiling=spp,
             adaptive=sc.cycles.use_adaptive_sampling,threshold=sc.cycles.adaptive_threshold,
             seconds=round(time.monotonic()-now,2),blender=bpy.app.version_string,device=sc.cycles.device,engine=sc.render.engine,
             sha256=sha(path),bytes=path.stat().st_size,master_sha256=digest,
             processor=next((r.split(':')[-1].strip() for r in Path('/proc/cpuinfo').read_text().splitlines() if r.startswith('model name')),platform.machine()) if Path('/proc/cpuinfo').exists() else platform.machine(),
             run=os.getenv('GITHUB_RUN_ID',''),revision=os.getenv('GITHUB_SHA','')))
    write(OUT/'receipts'/('%02d.json'%job),data)
def compare_camera(measured,registered):
    # inventory.views passes target_m through mathutils.Vector (float32).
    # Preserve the exact target as well, and check the register at its declared 5 decimals.
    import struct
    triple=struct.unpack('<3f',struct.pack('<3f',*measured))
    assert all(math.isfinite(v) for v in measured)
    assert [round(q,5) for q in triple]==registered,(measured,triple,registered)
    return math.dist(measured,registered)
def inspect():
    from PIL import Image,ImageStat
    digest=master()
    with (ROOT/'Records/HK2077_Cameras_v2.0.csv').open(encoding='utf-8-sig') as f:
        registered={r['name']:r for r in csv.DictReader(f)}
    results={}
    for job,block in enumerate(JOBS):
        records=json.loads((OUT/'receipts'/('%02d.json'%job)).read_text())
        assert len(records)==len(block)
        for r,(no,key,mode,ev) in zip(records,block):
            dest=asset('%02d'%no)
            assert (r['frame'],r['camera'],r['lighting'])==(no,key,mode) and no not in results
            assert r['filename']==dest.name and dest.is_file() and not dest.is_symlink()
            assert r['master_sha256']==digest and sha(dest)==r['sha256'] and r['bytes']==dest.stat().st_size
            q=registered[key]
            assert abs(float(q['lens_mm'])-r['lens_mm'])<.0001
            for src,tag in [('eye_m',''),('target_m','target_')]:
                error=compare_camera(r[src],[float(q[tag+k]) for k in ('X_m','Y_m','Z_mPD')])
                r[src+'_register_delta_m']=round(error,10)
                if error>=.0001:print('CAMERA_PRECISION',no,src,r[src],error,flush=True)
            with Image.open(dest) as image:
                assert image.size==(1920,1080) and image.format=='JPEG'
                y=image.convert('L')
                stats=ImageStat.Stat(y)
                r['mean_luma_8bit']=round(stats.mean[0],2)
                r['std_luma_8bit']=round(stats.stddev[0],2)
                assert stats.stddev[0]>2 and 1<stats.mean[0]<254
            results[no]=r
            print('FRAME_OK',no,key,mode,r['lens_mm'],r['mean_luma_8bit'],r['seconds'],flush=True)
    assert len(set(r['sha256'] for r in results.values()))==len(CUTS)
    for j in range(4):
        triple=[results[1+3*j+n] for n in range(3)]
        for field in ['eye_m','target_m','lens_mm','master_sha256','camera']:
            assert len({str(r[field]) for r in triple})==1
    sheets={}
    for j,title in enumerate(('Light','Kowloon','Island')):
        args=[]
        for no in range(j*12+1,j*12+13):
            r=results[no]
            label='%02d     %s     /     %s     %g mm'%(no,r['camera'],r['lighting'].upper(),round(r['lens_mm'],1))
            args.extend(['-label',label,str(OUT/r['filename'])])
        path=asset(title)
        subprocess.run(['montage','-font','DejaVu-Sans','-pointsize','17','-fill','#d7e8ea','-background','#0d1a21',
                        *args,'-geometry','720x405+7+12','-tile','3x4','-quality','96',str(path)],check=True)
        sheets[path.name]=sha(path)
    write(asset('Photography','json'),dict(master_sha256=digest,frames=[results[i] for i in sorted(results)],
         sheets=sheets,seconds_sum=round(sum(r['seconds'] for r in results.values()),2),
         notes='Parallel wall times summed per image, not elapsed job duration. Four matched triples use identical camera transforms. Lighting is an art direction study. No geometry operations.'))
    print('VERIFIED',len(results),'frames',len(sheets),'sheets from',digest,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='verify':inspect()
    else:capture(int(sys.argv[1]))
