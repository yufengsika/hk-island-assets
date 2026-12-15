"""Acquire CC0 material maps on the worker, validate and inventory. No game images."""
from pathlib import Path
from PIL import Image
import hashlib,json,subprocess,concurrent.futures
def transfer(spec):
    target,k,mode,res=spec
    path=Path('site/tex/'+target+'.jpg')
    path.parent.mkdir(exist_ok=True,parents=True)
    link=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{res}/{k}/{k}_{mode}_{res}.jpg'
    subprocess.run(['curl','--proto','=https','--retry','4','--max-time','90','-fsSL',link,'-o',str(path)],check=True)
    b=path.read_bytes();assert b[:2]==b'\xff\xd8' and len(b)>3000
    with Image.open(path) as img:
        img.verify()
        size=img.size
    return [target,'https://polyhaven.com/a/'+k,link,hashlib.sha256(b).hexdigest(),'CC0',size,len(b)]
def main():
    a=[('hkAsphalt','asphalt_02','diff','2k'),('hkNormal','asphalt_02','nor_gl','2k'),('hkRough','asphalt_02','rough','2k'),
       ('hkPaver','concrete_floor_01','diff','2k'),('hkStoneNormal','concrete_floor_01','nor_gl','2k'),('hkStoneRough','concrete_floor_01','rough','2k'),
       ('hkGranite','granite_tile','diff','2k'),('hkMineralNormal','granite_tile','nor_gl','2k'),('hkMineralRough','granite_tile','rough','2k'),
       ('hkSteel','metal_plate_02','rough','2k')]
    with concurrent.futures.ThreadPoolExecutor(4) as p:l=list(p.map(transfer,a))
    Path('site/tex/sources.json').write_text(json.dumps(l,indent=2))
    print('PBR acquisitions',[(r[0],r[5],r[6]) for r in l])
if __name__=='__main__':main()
