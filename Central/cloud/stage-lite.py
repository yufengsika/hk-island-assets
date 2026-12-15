"""Bundle nine small documents in one request; stage a no-GPU first view."""
from pathlib import Path
import json,gzip
from PIL import Image
d=Path('site/lite')
s=Path('site')
zones={k:json.loads((s/('geo/'+k+'.json')).read_bytes()) for k in ['avenue','interior','footprints','roads','coast']}
zones.update({k:json.loads((s/('models/'+k+'_points.json')).read_bytes()) for k in ['marine','office','taxi','vending']})
for p in (s/'tex').glob('*.jpg'):
 im=Image.open(p).convert('RGB');im.thumbnail((512,512),Image.Resampling.LANCZOS);im.save(d/p.name,'JPEG',quality=85,optimize=True)
u=sum(p.stat().st_size for p in d.glob('*.gz') if p.name!='city.json.gz')
(d/'city.json.gz').write_bytes(gzip.compress(json.dumps({'zones': zones, 'transfer':u},ensure_ascii=False,separators=(',',':')).encode()))
print('CITY TRANSFER',u,(d/'city.json.gz').stat().st_size)
for key in ['arrival','foyer','archive','hero','purchase','passage']:
 image=Image.open(s/('previews/'+key+'.jpg')).convert('RGB');image.thumbnail((1304,734),Image.Resampling.LANCZOS)
 image.save(d/(key+'.webp'),'WEBP',quality=78,method=5)
print('FIRST LOAD', (d/'arrival.webp').stat().st_size)
