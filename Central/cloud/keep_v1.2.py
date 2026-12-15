"""Retain one previous milestone without running the renderer or altering its files."""
from pathlib import Path
import hashlib, json, zipfile, shutil, struct
out=Path('archive');out.mkdir(exist_ok=False)
master=Path('model'); pics=Path('pictures')
src=master/'Central_Master_v1.2.blend'
inv=json.loads((master/'Inventory_v1.2.json').read_text())
assert src.stat().st_size==358991988==inv['file_size']
assert inv['packed']==79==inv['images'] and inv['scene_objects']==14309
assert inv['geometry_triangles']==11310937
assert len(json.loads((master/'Travel_v1.0.json').read_text()))==10
expected={'approach','driver','bank','return','cross','marina','north','harbour'}
data=[s for m in pics.glob('measures-*.json') for s in json.loads(m.read_text())]
assert {s['id'] for s in data}==expected and len(data)==8
for x in data:
    k='bk'+x['id']
    assert x['master']==src.name and x['samples']==12 and x['resolution']==[1920,1080]
    assert x['engine']=='Cycles' and x['hardware']=='CPU'
    with (pics/(k+'.png')).open('rb') as f:hdr=f.read(26)
    assert hdr[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>IIB',hdr[16:25])==(1920,1080,16)
    jpg=pics/(k+'.jpg')
    assert jpg.read_bytes()[:2]==b'\xff\xd8' and jpg.stat().st_size>64000
    print('CHECKED ORIGINAL',k,x['lens_mm'],x['exposure'],x['view'],x['elapsed_seconds'])
shutil.copy2(src,out/src.name)
shutil.copy2(pics/'bkapproach.jpg',out/'Central_View_v1.2.jpg')
notes=Path('Central/Previews/Renders/Review_v1.2.md')
text=notes.read_text().replace('![民祥街，往玻璃連廊方向](bkapproach_v1.2.jpg)','![民祥街](https://raw.githubusercontent.com/yufengsika/hk-island-assets/central-3d/Central/Previews/Renders/bkapproach_v1.2.jpg)')
Path('notes.md').write_text(text)
def archive(p,files):
    with zipfile.ZipFile(out/p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for file in sorted(files):
            z.write(file,file.as_posix())
        z.writestr('Credits_v1.2.md',text)
    with zipfile.ZipFile(out/p) as z:assert z.testzip() is None
archive('Central_Cycles_v1.2.zip',list(pics.glob('bk*.png'))+list(pics.glob('bk*.jpg'))+list(pics.glob('measures-*.json')))
qa=Path('geometry/city/qa')
assert (qa/'coverage.json').exists() and (qa/'building_register_v1.0.json').exists()
archive('Central_Checks_v1.2.zip',list(qa.glob('*.json'))+list(master.glob('*.json'))+[Path('Central/gallery/credits.html')])
checks=[]
for p in sorted(out.iterdir()):
    with p.open('rb') as f:d=hashlib.file_digest(f,'sha256').hexdigest()
    checks.append(f'{d}  {p.name}')
    print('ARCHIVE FILE',d,p.name,p.stat().st_size)
(out/'SHA256SUMS_v1.2.txt').write_text('\n'.join(checks)+'\n')
