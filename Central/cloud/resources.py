"""Resolve openly licensed inputs on the build worker. Reject changed content."""
import hashlib,sys,os,shutil,concurrent.futures,subprocess
from pathlib import Path
from urllib.parse import urlsplit
FONT="https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/OTF/TraditionalChineseHK/NotoSansCJKhk-Bold.otf"
HDR="https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/potsdamer_platz_2k.hdr"
SHA={
"concrete_floor_01_diff_1k.jpg":"db7c800f1464359b5f359fc743e82ac51b34e014fdfd53844f4af34bb1949229",
"concrete_floor_01_nor_gl_1k.jpg":"28be1f6fa82eeab137c84954bf7ea0f5d8a4434352d01c29f15e20926eb7227e",
"plastered_wall_02_diff_1k.jpg":"0a316ffd3f953a902325c06afb5a5863bbf71d13a353f9d85378562adca79603",
"plastered_wall_02_nor_gl_1k.jpg":"0f1b4ea0c4707ea133f133c020923bddd8610a43a153281dad15d49f39ad9624"}
def pull(job):
    url,target,digest=job
    path=Path(target)
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists():
        subprocess.run(['curl','--proto','=https','--retry','3','--max-time','90','--retry-all-errors','-fsSL',url,'-o',str(path)],check=True)
    actual=hashlib.sha256(path.read_bytes()).hexdigest()
    if actual!=digest:raise ValueError((url,actual,digest))
    print(str(path),path.stat().st_size,actual,flush=True)
def fetch(kind):
    work=[]
    if kind not in ('hero','lighting'):
        work.append((FONT,'ref/NotoSansCJKhk-Bold.otf','a9b0265b7beae89767bb952094a1765fb8b4868064974e5f12ec783d8fe97d99'))
    if kind in ('all','marine'):
        for name,sha in SHA.items():
            parent='_'.join(name.split('_')[:3])
            work.append(('https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/'+parent+'/'+name,'marine/textures/'+name,sha))
    if kind in ('all','lighting'):
        work.append((HDR,'ref/Platz.hdr','bd71819f767a03f1342aa4c1abb56dbed7bd53c6b9ce414184366267dc9d8320'))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(pull,work))
    if kind in ('cab','all'):
        target=Path('cab/ref')
        target.mkdir(exist_ok=True)
        shutil.copy('ref/NotoSansCJKhk-Bold.otf',target)
        shutil.copy('marine/ref/OFL.txt',target)
if __name__=='__main__':fetch(sys.argv[1] if len(sys.argv)>1 else 'all')
