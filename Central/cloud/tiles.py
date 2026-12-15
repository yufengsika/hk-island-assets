"""Streamlined WebGL data built independently of the editorial models."""
import gzip,json,math
from pathlib import Path
import numpy as np
D=Path('site/lite');D.mkdir(exist_ok=True,parents=True)
def prep(k):
 src=gzip.decompress(Path('site/geo/'+k+'.bin.gz').read_bytes())
 size=int.from_bytes(src[:4],'little');doc=json.loads(src[4:4+size].rstrip(b'\0'));p=doc['mats']
 chunks=bytearray();out=[]; nv=0;nf=0
 def put(a):
    chunks.extend(a.tobytes());chunks.extend(b'\0'*((-len(chunks))%4))
 for r in doc['objs']:
    if r.get('native') or r.get('blenderOnly'):continue
    n=r['nv'];m=r['nf'];o=4+size+r['off']
    v=np.frombuffer(src,'<f4',n*3,o).reshape(-1,3)
    tris=np.frombuffer(src,'<u2' if n<65536 else '<u4',m*3,o+12*n).reshape(-1,3)
    labels=np.frombuffer(src,'<u2',m,o+12*n+((tris.nbytes+3)&~3))
    orig=np.array(r['o'])
    cen=v[tris].mean(1)+orig
    radius=np.hypot(cen[:,0]-35,cen[:,1]-66)
    area=np.cross(v[tris[:,1]]-v[tris[:,0]],v[tris[:,2]]-v[tris[:,0]])
    area=np.sqrt((area*area).sum(1))*.5
    keep=np.ones(m,bool)
    if k=='roads':keep=(radius<500)&((radius<266)|(area>.7))
    if k=='skyline':keep=(radius<1120)|((cen[:,2]>84)&(area>25)&(radius<2600))
    if k=='central':keep=(area>.36)|(radius<288)|(cen[:,2]>103)
    if k=='facades':keep=(area>.064)|(radius<101)
    if k=='island':keep=(radius<1660)|(cen[:,2]>34)|(area>410.)
    if k=='avenue':keep=(area>.00141)|(np.hypot(cen[:,0]+108,cen[:,1]-15)<43)|(cen[:,2]<4.51)
    if k=='flora':
       green=np.array([p[t][5]=='leaf' for t in r['tags']])[labels]
       scale=3 if np.hypot(np.mean(cen[:,0])+108,np.mean(cen[:,1])-15)<30 else 6
       keep=(np.arange(m)//2%scale==0)|~green
       # Keep nearby branch silhouettes and leaf pairs. Increase leaf area within a tuft.
       use=tris[keep&green]
       if len(use):
          q=use.reshape(-1)
          centers=v[use].mean(1)[:,None,:];v=v.copy()
          v[q]=((v[use]-centers)*(scale**.355)+centers).reshape(-1,3)
    if r.get('rig'):keep[:]=True
    if not keep.any():continue
    cell={'roads':101,'island':305,'avenue':29,'central':136,'facades':105,'flora':26,'skyline':328}.get(k,100)
    if m>4800 and not r.get('rig'):
        key=np.floor(cen[:,0]/cell).astype(np.int32)*10000+np.floor(cen[:,1]/cell).astype(np.int32)
    else:key=np.zeros(m,dtype=np.int32)
    for j in np.unique(key[keep]):
        pick=keep&(key==j);idx=tris[pick]
        points,rev=np.unique(idx.ravel(),return_inverse=True)
        xyz=v[points];count=len(points)
        c=(xyz.mean(0)+orig)
        rec={**r,'off':len(chunks),'nv':count,'nf':len(idx),'tile':str(math.floor(c[0]/cell))+'_'+str(math.floor(c[1]/cell))}
        put(xyz);put(rev.astype('<u2' if count<65536 else '<u4'));put(labels[pick]);out.append(rec)
        nv+=count;nf+=len(idx)
 doc['objs']=out;doc['count']=[len(out),nv,nf]
 hd=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();hd+=b'\0'*((-len(hd))%4)
 path=D/(k+'.bin.gz')
 path.write_bytes(gzip.compress(len(hd).to_bytes(4,'little')+hd+chunks,compresslevel=5))
 print('ENV',k,doc['count'],path.stat().st_size)
for k in ('island','central','skyline','facades','avenue','roads','interior','flora'):prep(k)
