"""Small, ephemeral camera proofs in the build log for review of the public assets."""
from PIL import Image
import base64,io,sys
from pathlib import Path
for s in sys.argv[1:]:
    p=Path('site/previews/'+s+'.jpg')
    if not p.is_file():continue
    im=Image.open(p).convert('RGB')
    im.thumbnail((848,542),Image.Resampling.LANCZOS)
    stream=io.BytesIO();im.save(stream,'JPEG',quality=82,optimize=True)
    content=base64.b64encode(stream.getvalue()).decode('ascii')
    for i in range(0,len(content),4600):print('FRAME!'+s+'!'+str(i)+'!'+content[i:i+4600]+'!END')
