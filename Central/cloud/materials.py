"""Worker-only CC0 resources, with an inventory of the byte content actually used."""
from pathlib import Path
import hashlib,json,subprocess,concurrent.futures
def transfer(spec):
    target,k,mode=spec
    path=Path('site/tex/'+target+'.jpg')
    path.parent.mkdir(exist_ok=True,parents=True)
    link='https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/'+k+'/'+k+'_'+mode+'_1k.jpg'
    subprocess.run(['curl','--proto','=https','--retry','4','--max-time','60','-fsSL',link,'-o',str(path)],check=True)
    b=path.read_bytes();assert b[:2]==b'\xff\xd8' and len(b)>3000
    return [target,'https://polyhaven.com/a/'+k,link,hashlib.sha256(b).hexdigest(),'CC0']
def main():
    a=[('hkPaver','concrete_floor_01','diff'),('hkAsphalt','asphalt_02','diff'),('hkNormal','asphalt_02','nor_gl'),('hkRough','asphalt_02','rough')]
    with concurrent.futures.ThreadPoolExecutor(4) as p:l=list(p.map(transfer,a))
    Path('site/tex/sources.json').write_text(json.dumps(l,indent=2))
    print(l)
if __name__=='__main__':main()