"""Acquire the matched daylight environment. CC0 by Poly Haven, no city imagery."""
from pathlib import Path
import hashlib,json,subprocess
def main():
    p=Path('site/tex/hkSky.hdr')
    link='https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kloofendal_48d_partly_cloudy_puresky_2k.hdr'
    subprocess.run(['curl','--proto','=https','-fsSL','--retry','4','--max-time','95',link,'-o',str(p)],check=True)
    assert p.stat().st_size>80000 and p.read_bytes()[:2]==b'#?'
    f=p.parent/'sources.json';rows=json.loads(f.read_text())
    rows.append(['hkSky','https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky',link,hashlib.sha256(p.read_bytes()).hexdigest(),'CC0',[2048,1024],p.stat().st_size])
    f.write_text(json.dumps(rows,indent=2));print('DAYLIGHT',p.stat().st_size,rows[-1][3])
if __name__=='__main__':main()
