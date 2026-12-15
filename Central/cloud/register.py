"""Audit the working set against the pinned government building layer. No synthetic heights.
Only public data, in a CI worker. Bind to the original CSUID, not the first 10 digits.
"""
from pathlib import Path
import pyarrow.parquet as pq
import shapely as S
from shapely.geometry import box
from shapely import affinity as A
from pyproj import Transformer
import json, numpy as np, hashlib, math, collections, subprocess, gzip
root=Path('city');geo=root/'geo';qa=root/'qa';qa.mkdir(exist_ok=True,parents=True)
src=Path('data/blocks.parquet');src.parent.mkdir(exist_ok=True)
revision='b3dadf06b8336cbf71b001456f8aef92b0a32ac6'
url='https://huggingface.co/datasets/milleleaf/hk-buildings/resolve/'+revision+'/buildings.parquet?download=true'
expected='7d7cd1a4764c1f7cfc6cbd19abef3e44cc44732293b787c0ec294bfcf75993b0'
def matches():return src.is_file() and src.stat().st_size==41346295 and hashlib.sha256(src.read_bytes()).hexdigest()==expected
if not matches():
    subprocess.run(['curl','--proto','=https','--proto-redir','=https','-fsSL','--connect-timeout','25','--max-time','186','--retry','3',url,'-o',str(src)],check=True)
assert matches(),'data checksum'
base=json.loads(gzip.decompress((geo/'build.json.gz').read_bytes()))
ids={s['id']:s for s in base}
stats=collections.Counter();open_structures=[];unresolved=[];missing=[];existing=[];allparts=[];infill=[]
convert=Transformer.from_crs(4326,2326,always_xy=True)
central=box(-961,-942,1051,452)
core=box(-590,-579,590,430)
backdrop=box(-1584,-1338,1560,590)
ross=box(-60,1234,1755,2491)
envelope=backdrop.union(ross)
pick=box(114.136,22.257,114.1845,22.315)
north=[]
def rings(p):
    def loop(r):return np.round(np.array(r.coords)[:-1,:2],3).tolist()
    return [loop(p.exterior),*[loop(h) for h in p.interiors]]
def good(g):
    h=S.make_valid(g)
    return [p for p in S.get_parts(h) if p.geom_type=='Polygon' and p.area>.175]
for chunk in pq.ParquetFile(src).iter_batches(batch_size=32000,columns=['BuildingCSUID','BuildingNameEN','BuildingNameTC','BuildingBlockType','BaseHeight','TopHeight','Storeys','geometry']):
    stats['all']+=chunk.num_rows
    bodies=S.from_wkb(chunk.column('geometry').to_numpy(zero_copy_only=False))
    mask=S.intersects(bodies,pick)
    if not mask.any():continue
    hk=S.transform(bodies[mask],convert.transform,interleaved=False,include_z=False)
    area=S.intersects(hk,A.translate(envelope,834450,816250))
    idxs=np.nonzero(mask)[0][area]
    if not len(idxs):continue
    rows=chunk.select([i for i in range(chunk.num_columns-1)]).take(idxs).to_pylist()
    for g,row in zip(hk[area],rows):
        p=A.translate(g,-834450,-816250)
        far_shore=p.intersects(ross)
        is_near=p.intersects(central);inside=p.intersects(core)
        if is_near:stats['inside_bounds']+=1
        code=row['BuildingCSUID']
        name=row['BuildingNameTC'] or row['BuildingNameEN'] or ''
        low,high=row['BaseHeight'],row['TopHeight']
        if low==None or high==None or not math.isfinite(low+high) or high<=low or p.is_empty:
            if is_near:
                open_structures.append(dict(id=code,name=name,type=row['BuildingBlockType'],p=[rings(a) for a in good(p)],b=low,h=high,f=row['Storeys']))
                unresolved.append([code,name,round(p.area,1),list(map(lambda a:round(a,2),p.bounds))])
            continue
        if is_near:
            stats['measured']+=1
            allparts.append([code,low,high,name,*map(lambda x:round(x,3),p.bounds)])
        if code in ids:
            if is_near:existing.append(code)
            continue
        r=good(p)
        if not r:continue
        if far_shore:
            if not (low<26 or str(row['BuildingBlockType']).startswith('Po')):continue
            if high-low<1.57 or p.area<38:continue
            north.append(dict(id=code,key='',name=name,type=(row['BuildingBlockType'] or 'To')[:2],b=low,h=high,
                f=int(row['Storeys'] or 0),core=False,p=[rings(a.simplify(.206,preserve_topology=True)) for a in r]))
            continue
        if is_near:missing.append([code,name,low,high,round(p.area,1)])
        if not is_near and (high-low<3.7 or p.area<8):continue
        obj=dict(id=code,key='',name=name,type=(row['BuildingBlockType'] or 'To')[:2],b=low,h=high,
          f=int(row['Storeys'] or 0),core=inside,p=[rings(a.simplify(.076 if is_near else .214,preserve_topology=True)) for a in r])
        infill.append(obj)
        stats['new']=stats.get('new',0)+1
        if is_near:stats['new_near']+=1
        if inside:stats['new_core']+=1
print('OPPOSITE added podium and context records',len(north),flush=True)
assert len(set(r['id'] for r in north))==len(north)
(qa/'north_bank_v1.0.json').write_text(json.dumps(north,ensure_ascii=False,separators=(',',':')))
assert stats['all']==342063 and stats['measured']>800 and len(existing)>780
ex=set(x['id'] for x in infill)
assert len(ex)==len(infill) and not ex.intersection(ids)
unresolved.sort(key=lambda q:-q[2])
missing.sort(key=lambda q:-(q[3]-q[2]))
unmapped=[q for q in allparts if q[0] not in ids and q[0] not in ex]
print('REGISTRY',dict(stats),'existing_near',len(existing),'unresolved',len(unresolved),'degenerate',len(unmapped),flush=True)
assert len(open_structures)==len(unresolved)
(qa/'open_structures_v1.0.json').write_text(json.dumps(open_structures,ensure_ascii=False,separators=(',',':')))
print('UNMEASURED TYPE',collections.Counter(b['type'] for b in open_structures),flush=True)
print('SUPPLEMENT',missing[:11],flush=True)
print('SOURCE DATA',len(infill),'rows',len(base)+len(infill),'parts total')
report={'credit':'© HKSAR Government and relevant organisations. Lands Department via CSDI and milleleaf/hk-buildings.',
 'url':url,'sha256':expected,'bounds2326':[833489,815308,835501,816702],'origin':[834450,816250],
 'allParts':allparts,'newMeasured':missing,'unmeasured':unresolved,'degenerate':unmapped,'existing':len(existing),'stats':dict(stats)}
for f,blob in [(qa/'building_register_v1.0.json',report),(qa/'additional_measured_v1.0.json',infill)]:
 f.write_text(json.dumps(blob,ensure_ascii=False,separators=(',',':')))
print('REGISTER DIGEST',hashlib.sha256((qa/'additional_measured_v1.0.json').read_bytes()).hexdigest(),flush=True)
