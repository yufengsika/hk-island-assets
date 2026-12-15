"""Obtain CC0 environment and surface samples and author metre-calibrated facade masks.
Executed in the isolated build job. No imagery from a game or a street photograph."""
from pathlib import Path
import json,math,hashlib,subprocess,random
import numpy as np
from PIL import Image, ImageDraw
from materials import main
main()
D=Path('site/tex')
sources=json.loads((D/'sources.json').read_text())
for name,kind in [('kloofendal_48d_partly_cloudy_puresky','day'),('qwantani_dusk_2_puresky','sunset')]:
    link=f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/{name}_2k.hdr'
    p=D/(kind+'.hdr')
    r=subprocess.run(['curl','--proto','=https','--retry','2','--max-time','90','-fsSL',link,'-o',str(p)])
    if r.returncode!=0 or p.stat().st_size<20000:
        print('Procedural sky fallback',name);continue
    sources.append([p.name,'https://polyhaven.com/a/'+name,link,hashlib.sha256(p.read_bytes()).hexdigest(),'CC0'])
(D/'sources.json').write_text(json.dumps(sources,indent=2))
# 12 bays across / 8 floors vertically. Shading and specular masks are separate.
def surface(k,width,height):
    rng=random.Random(843+width+height)
    rows=8;cols=12 if k!='apart' else 8
    W=width*cols;H=height*rows
    rgb=Image.new('RGB',(W,H),'#878f91');rough=Image.new('L',(W,H),165);night=Image.new('RGB',(W,H))
    d=ImageDraw.Draw(rgb);q=ImageDraw.Draw(rough);e=ImageDraw.Draw(night)
    for j in range(rows):
        sun=rng.uniform(.79,1.037);warm=rng.choice(['#ac744a','#978467','#74878d','#a78c6a'])
        policy=rng.random()
        for i in range(cols):
            a=i*width;b=j*height;
            value=rng.uniform(.907,1.14)
            def rect(x,y,xx,yy,clr,mat=96,em=None):
                r=(a+int(x*width),b+int(y*height),a+int(xx*width),b+int(yy*height))
                d.rectangle(r,clr);q.rectangle(r,mat)
                if em:e.rectangle(r,em)
            cut=k=='apart'
            color=(132,133,127) if cut else (63,92,103) if k=='ifc' else (60,83,92)
            color=tuple(int(v*sun*value) for v in color)
            if cut:
                rect(0,0,1,1,tuple(int(v*value) for v in (172,166,154)),183)
                rect(.071,.157,.918,.782,'#6a6864',128)
                rect(.069,.771,.928,.814,'#b9b3a8',141)
            else:
                rect(0,0,1,1,'#36535e' if k!='exchange' else '#725045',93)
                rect(0,.003,1,.019,'#a6a9a7',86)
                rect(.002,.047,1,.065,'#202d31',71)
            lit=(policy>.353 and rng.random()>.336) if not cut else rng.random()>.773
            frames=3 if cut else 1
            for n in range(frames):
                x0=(n/frames)*.789+.104 if cut else .026
                x1=x0+.244 if cut else .975
                y0=.178 if cut else .085;y1=.748 if cut else (.738 if k=='exchange' else .863)
                rect(x0,y0,x1,y1,color,38,warm if lit else '#05090b')
                rect(x0,y0,x1,y0+.026,'#3d4b4c',51)
                rect(x0,y1-.012,x1,y1,'#25393d',54)
                if rng.random()<.304:
                    blind=rng.uniform(.093,.57)
                    rect(x0,y0+.013,x1,y0+blind,tuple(int(v*sun) for v in (129,139,138)),56,'#3b3a32')
                if rng.random()<.7:
                    rect(x0+.01,y0+.062,x0+(x1-x0)*.76,y0+.075,'#839292',49,'#dab791' if lit else '#111716')
            if cut and rng.random()<.54:
                rect(.662,.693,.94,.855,'#a7a499',160)
                for n in range(4):rect(.677,.713+.025*n,.905,.725+.025*n,'#596062',118)
            if not cut:
                rect(.998,.0,1.,1.,'#172b2e',74,'#000000')
                rect(.0,0,.016,1,'#84908c',74,'#010202')
                rect(.016,0,.026,1,'#273b3e',67,'#000000')
                rect(0,.867,1.,.878,'#a4b1b6',77,'#000000')
    for img,suf in [(rgb,'color'),(rough,'rough'),(night,'lights')]:img.save(D/(k+'_'+suf+'.png'))
for c,w,h in [('office',128,256),('apart',248,200),('exchange',127,238),('ifc',144,344),('curtain',116,232)]:
    surface(c,w,h)
print('MATERIALS',len(list(D.iterdir())),sources[-1][1])
