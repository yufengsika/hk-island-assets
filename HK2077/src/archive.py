"""Transfer matched survey records out of expiry-limited Actions storage. Data only."""
from pathlib import Path
from io import BytesIO
import struct,json,gzip,hashlib,collections,math,numpy as np
import survey,geometry_atlas,shapely as S,buildings,garden_road,east_towers
from district import read_map
DB=Path(__file__).resolve().parents[1]/'Sources'
ARCHIVE=DB/'HK2077_Sections_v2.0.dat.gz'
STAMP=b'HK23v20A'
REQUIRED=('3421916245P20060312','3468315577T20050430')
def pack(g):
    DB.mkdir(exist_ok=True)
    rows=survey.old.read('build')
    atlas=geometry_atlas.Register(rows)
    byid={q['id']:q for q in rows}
    modified=set(g.get('clipped',[]))
    scored=[]
    for entry in g['sites']:
        key,typ,uid,name,b,h,x,y,parts,grade=entry
        stem=uid[:10]
        if stem not in atlas.entries or uid not in byid:continue
        if uid in modified or stem in east_towers.IDS or stem in g['measured']:continue
        if key and uid not in REQUIRED:continue
        size=atlas.entries[stem][1]['nf']
        d=min(math.hypot(x-u,y-v) for u,v in [(-225,-255),(-730,-755),(-465,-494),(450,-625),(600,-647),(102,-404),(0,-28),(-110,-115),(153,83)])
        score=(.19+max(.24,1.-d/528))*(max(1.,min(4.,(h-b)/55.)))
        if uid in REQUIRED:score+=10000
        if d>596. or size<38:continue
        scored.append((-score,uid,size))
    buf=BytesIO()
    index={}
    total=0
    for _,uid,n in sorted(scored):
        if uid not in REQUIRED and total+n>724000:continue
        r=byid[uid];p=buildings.gpoly(r)
        res=atlas.load(r,p)
        if res is None:continue
        v,f,source=res
        if uid not in REQUIRED and abs(float(source['min'][2])-r['b'])>9.:continue
        entry=dict(offset=buf.tell(),nv=len(v),nf=len(f),source=source)
        buf.write(np.rint(v*1000).astype('<i4').tobytes())
        buf.write(f.astype('<u4').tobytes())
        index[uid]=entry
        total+=len(f)
    for z in atlas.zip.values():z.close()
    assert all(k in index for k in REQUIRED),list(index)[:12]
    meta=dict(copyright='The Government of the HKSAR and the relevant organisations. Lands Department. Original rights retained.',terms='https://portal.csdi.gov.hk/csdi-webpage/doc/TNC',origin=[834450,816250,0],crs='EPSG:2326',units='mm',sheets=atlas.src,index=index)
    blob=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
    ARCHIVE.write_bytes(gzip.compress(STAMP+struct.pack('<I',len(blob))+blob+buf.getvalue(),compresslevel=6,mtime=0))
    print('SNAPSHOT',len(index),'parts,',total,'triangles,',ARCHIVE.stat().st_size,'bytes',flush=True)
class Archive(geometry_atlas.Register):
    def __init__(self):
        raw=gzip.decompress(ARCHIVE.read_bytes())
        assert raw[:8]==STAMP
        k=12+struct.unpack('<I',raw[8:12])[0]
        meta=json.loads(raw[12:k]);self.data=memoryview(raw)[k:];self.index=meta['index']
        self.probes=collections.Counter();self.stat=collections.Counter();self.snapshot={}
        assert meta['origin']==[834450,816250,0]
        print('SNAPSHOT',len(self.index),'selected registered parts, sha256',hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),flush=True)
    def load(self,b,g):
        x=self.index.get(b['id'])
        if not x:return None
        start,n,m=x['offset'],x['nv'],x['nf']
        v=np.frombuffer(self.data,dtype='<i4',count=n*3,offset=start).reshape(-1,3)*.001
        f=np.frombuffer(self.data,dtype='<u4',count=m*3,offset=start+n*12).reshape(-1,3).astype(np.int32)
        assert f.max()<len(v) and f.min()>=0
        return v,f,x['source']
if __name__=='__main__':
    if not ARCHIVE.exists():pack(read_map())
    a=Archive()
