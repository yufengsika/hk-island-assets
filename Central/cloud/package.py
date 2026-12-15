"""Package approved procedural assets only. Input directories are produced by the model job."""
import hashlib, os,struct,json,sys,zipfile,shutil,math,collections
from pathlib import Path
D=Path('site');A=D/'models';R=Path('releases')
A.mkdir(parents=True,exist_ok=True);R.mkdir(exist_ok=True)
rel='https://github.com/yufengsika/hk-island-assets/releases/download/central-models-v1.1/'
assets=[
 ('ferry','Ferry','gallery/Ferry.glb','marine/Marine.blend','Harbour','1.1'),
 ('taxi','Taxi','cab/build/Taxi_web.glb','cab/build/Taxi.blend','Taxi','1.2'),
 ('bus','Bus','gallery/Bus.glb','traffic/Traffic.blend','Traffic','1.1'),
 ('pier','Pier7','marine/Marine_web.glb','marine/Marine.blend','Harbour','1.1'),
 ('vendor','Vending','vendors/Vending_web.glb','vendors/Vending.blend','Vending','1.0'),
 ('hero','Ching','hero/Hero_web.glb','hero/Hero.blend','Ching','1.1'),
 ('office','Office','office/Office_web.glb','office/Office.blend','Office','1.0'),
 ('crowd','Commuters','hero/Crowd_web.glb','hero/Crowd.blend','Commuters','1.0'),
 ('tea','Tea','vendors/Beverage_Tea_web.glb','vendors/Vending.blend','Vending','1.0'),
 ('soda','Soda','vendors/Beverage_Soda_web.glb','vendors/Vending.blend','Vending','1.0'),
 ('water','Water','vendors/Beverage_Water_web.glb','vendors/Vending.blend','Vending','1.0'),
 ('traffic','Street','traffic/Traffic.glb','traffic/Traffic.blend','Traffic','1.1')]
counts={}
def cp(f,g):
    if not g.exists():shutil.copyfile(f,g)
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def inspect(f):
    with f.open('rb') as stream:
        magic,ver,size,n,typ=struct.unpack('<4sIIII',stream.read(20))
        assert magic==b'glTF' and size==f.stat().st_size and ver==2
        d=json.loads(stream.read(n))
    for im in d.get('images',[]):
        assert 'uri' not in im or im['uri'].startswith('data:')
    assert '/Users/' not in str(d) and 'jasonlu' not in str(d)
    tri=[]
    for m in d['meshes']:tri.append(sum(d['accessors'][q['indices']]['count']//3 if 'indices' in q else d['accessors'][q['attributes']['POSITION']]['count']//3 for q in m['primitives'] if q.get('mode',4)==4))
    ntri=0
    for ob in d['nodes']:
        if 'mesh' not in ob:continue
        attrs=ob.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes',{})
        ntri+=tri[ob['mesh']]*(d['accessors'][next(iter(attrs.values()))]['count'] if attrs else 1)
    return dict(bytes=size,nodes=len(d['nodes']),materials=len(d['materials']),meshes=len(tri),triangles=ntri,clips=[a.get('name') for a in d.get('animations',[])],images=len(d.get('images',[])),sha256=digest(f))
def put(key,label,f,blend,lib,vers):
    f=Path(f);a=label+'_v'+vers+'.glb';b=lib+'_v'+vers+'.blend'
    cp(f,A/a);cp(f,R/a);cp(blend,R/b)
    counts[key]={'src':'models/'+a,'blend':rel+b,'download':rel+a,'version':vers,**inspect(f)}
    print(key,counts[key]['triangles'],counts[key]['materials'],counts[key]['clips'][:7])
for item in assets:put(*item)
for filename,path in [('Ching_HD_v1.1.glb','hero/Hero.glb'),('Harbour_HD_v1.1.glb','marine/Marine.glb')]:cp(path,R/filename)
for name in ['marine/Marine.json','marine/marine_points.json','cab/build/taxi_points.json','vendors/vending_points.json','office/office_points.json','traffic/manifest.json','hero/Crowd_qa.json']:
    cp(name,A/Path(name).name)
cp('marine/ref/OFL.txt',A/'OFL.txt')
def dump(fp,v):fp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
dump(A/'index.json',counts)
cp(A/'index.json',R/'Inventory_v1.1.json')
with zipfile.ZipFile(R/'Interfaces_and_credits_v1.1.zip','w',zipfile.ZIP_DEFLATED) as z:
    for folder in ['cab','marine','hero','traffic','vendors','office','gallery']:
        for ext in ['*.qa.json','*_qa.json','*.md','OFL.txt','*_points.json','check*.mjs','*manifest.json','Marine.json','Vending.json']:
            for f in Path(folder).rglob(ext):
                if f.is_file() and 'node_modules' not in f.parts:z.write(f)
    z.write('../SOURCES.md','SOURCES.md')
    z.write('site/models/index.json','Assets.json')
print('Native scenes',len(list(R.glob('*.blend'))))
for f in R.glob('*'):assert f.stat().st_size>0
