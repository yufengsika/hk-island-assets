"""Read the official Hong Kong 3D map for the Central catchment without textures.
The source URL is resolved at build time from the government's public catalogue.
Keep survey elevations in mPD. No models are moved to match a camera.
"""
from urllib.parse import urlencode,urlsplit
from urllib.request import urlopen,Request
import json,pathlib,time
def find_sheets():
 endpoint="https://portal.csdi.gov.hk/server/rest/services/common/landsd_rcd_1742809441342_98380/MapServer/0/query"
 query=dict(geometry='833489,815308,835501,816702',geometryType='esriGeometryEnvelope',inSR='2326',outSR='2326',spatialRel='esriSpatialRelIntersects',outFields='SHEETNO,REVISIONDATE,Format_glTF',returnGeometry='true',f='json')
 with urlopen(endpoint+'?'+urlencode(query),timeout=25) as r:dataset=json.load(r)
 cells={}
 if 'features' not in dataset:raise ValueError('GIS catalogue missing sheet attributes.')
 for f in dataset['features']:
    a=f['attributes'];id=a['SHEETNO'];uri=a['Format_glTF'];u=urlsplit(uri)
    if u.scheme!='https' or u.netloc!='download.map.gov.hk' or u.path!='/api/3d-zip/GLTF0/'+id+'.zip':raise ValueError('Unexpected asset URL')
    p=f['geometry']['rings'][0];x,y=zip(*p)
    cells[id]=dict(sheet=id,date=a['REVISIONDATE'],bounds=[round(min(x)-834450),round(min(y)-816250),round(max(x)-834450),round(max(y)-816250)],uri=uri)
 return cells

from pathlib import Path,PurePosixPath
from zipfile import ZipFile,ZIP_DEFLATED
import numpy as np, math, os, json, time, sys, hashlib, collections, re, tempfile, gzip, random, shutil, socket, traceback
from contextlib import closing
out=Path('atlas');out.mkdir(exist_ok=True)
qa=Path('city/qa')
a=json.loads((qa/'building_register_v1.0.json').read_text())
interest={r[0][:10]:r for r in a['allParts']}
unknown={r[0][:10]:r for r in a['unmeasured']}
core=set(interest)|set(unknown)
terrain=collections.Counter()
import io
def pull(url,lo,hi):
    for j in range(4):
        try:
            with urlopen(Request(url,headers={'Range':'bytes=%s-%s'%(lo,hi)}),timeout=65) as r:
                if r.status!=206:raise RuntimeError('Source did not offer byte ranges')
                n=int(r.headers['Content-Range'].split('/')[-1])
                b=r.read(2+hi-lo)
                if len(b)!=hi-lo+1:raise IOError('incomplete archive transfer')
            return n,b
        except Exception as e:
            if j==3:raise
            time.sleep(2+3*j)
def subset(c):
    # A standard ZIP central directory points at byte ranges. Retrieve building entries
    # and the directory, without the terrain orthophoto or unrelated infrastructure files.
    import struct
    p=Path('data')/(c['sheet']+'.zip');p.parent.mkdir(exist_ok=True)
    url=c['uri'];n,lead=pull(url,0,511)
    tailstart=max(0,n-524288);size,tail=pull(url,tailstart,n-1)
    assert size==n and lead[:2]==b'PK'
    e=tail.rfind(b'PK\\x05\\x06')
    assert e>=0 and e+22<=len(tail)
    cd=struct.unpack_from('<I',tail,e+16)[0]
    if cd<tailstart:
        size,first=pull(url,cd,tailstart-1);tail=first+tail;tailstart=cd
    with p.open('w+b') as f:
        f.write(lead);f.seek(tailstart);f.write(tail);f.flush()
    with ZipFile(p) as q:
        allinfo=sorted(q.infolist(),key=lambda o:o.header_offset)
        selected=[j for j,x in enumerate(allinfo) if x.filename.upper().startswith('BUILDING/') and not x.is_dir()]
        if not selected:raise ValueError('missing building group')
        blocks=[]
        for j in selected:
            x=allinfo[j];a0=x.header_offset;b0=allinfo[j+1].header_offset if j+1<len(allinfo) else cd
            if not blocks or a0-blocks[-1][1]>500000:blocks.append([a0,b0])
            else:blocks[-1][1]=b0
    assert len(blocks)<16
    total=0
    with p.open('r+b') as f:
        for a0,b0 in blocks:
            for i in range(a0,b0,2**22):
                nn,data=pull(url,i,min(b0,i+2**22)-1)
                assert n==nn
                total+=len(data);f.seek(i);f.write(data)
    print('EXTRACT',c['sheet'],'building bytes',total,'archive bytes',n,'files',len(selected),flush=True)
    return p
def retrieve(c):
    try:return subset(c)
    except Exception as e:print('Full file',c['sheet'],type(e).__name__,flush=True)
    (Path('data')/(c['sheet']+'.zip')).unlink(missing_ok=True)

    p=Path('data')/(c['sheet']+'.zip')
    p.parent.mkdir(exist_ok=True)
    for attempt in range(4):
        try:
            if not p.exists():
                with urlopen(Request(c['uri'],headers={'User-Agent':'Central3D/1.1 architectural study'}),timeout=75) as r,p.open('wb') as o:
                    if r.status!=200:raise ValueError('Expected a complete ZIP response')
                    shutil.copyfileobj(r,o,2**20)
            with ZipFile(p) as test:assert len(test.filelist)>1
            return p
        except Exception as exc:
            print('RETRY',c['sheet'],type(exc).__name__,flush=True)
            p.unlink(missing_ok=True)
            if attempt<3:time.sleep(2+2**attempt)
    raise RuntimeError('source unavailable '+c['sheet'])
def read_model(z,path):
    desc=json.loads(z.read(path))
    files={}
    def array(i):
        a=desc['accessors'][i];v=desc['bufferViews'][a['bufferView']]
        k=v.get('buffer',0);m=desc['buffers'][k]
        if k not in files:
            uri=m['uri'];assert '/' not in uri and '\\' not in uri and uri.endswith('.bin')
            files[k]=z.read(str(PurePosixPath(path).parent/uri))
            assert len(files[k])>=m['byteLength']
        off=v.get('byteOffset',0)+a.get('byteOffset',0)
        dtype=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        width={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        return np.ndarray((a['count'],width),dtype=dtype,buffer=files[k],offset=off,strides=(v.get('byteStride',width*dtype.itemsize),dtype.itemsize))
    verts=[];faces=[];start=0
    def node(j,parent):
        nonlocal start
        o=desc['nodes'][j]
        if 'matrix'in o:local=np.array(o['matrix'],dtype='float64').reshape(4,4).T
        else:
            local=np.eye(4);local[:3,3]=o.get('translation',[0,0,0])
            if 'rotation' in o:
                from scipy.spatial.transform import Rotation
                local[:3,:3]=Rotation.from_quat(o['rotation']).as_matrix()
            local[:3,:3]*=o.get('scale',[1.,1.,1.])
        t=parent@local
        if 'mesh' in o:
            for part in desc['meshes'][o['mesh']]['primitives']:
                if part.get('mode',4)!=4:continue
                v=array(part['attributes']['POSITION'])
                f=(array(part['indices']).reshape(-1,3) if 'indices' in part else np.arange(len(v)).reshape(-1,3))
                assert np.min(f)>=0 and np.max(f)<len(v)
                xyz=v@t[:3,:3].T+t[:3,3]
                verts.append(xyz);faces.append(f.astype(np.int32)+start);start+=len(v)
        for i in o.get('children',[]):node(i,t)
    transform=np.array([[1,0,0,-834450],[0,0,-1,-816250],[0,1,0,0],[0,0,0,1]],dtype='float64')
    for j in desc['scenes'][desc.get('scene',0)]['nodes']:node(j,transform)
    if not verts:return None
    v=np.concatenate(verts);f=np.concatenate(faces)
    assert np.isfinite(v).all() and np.abs(v[:,:2]).max()<8800 and np.abs(v[:,2]).max()<1800
    points,idx=np.unique(np.rint(v*1000.).astype('<i4'),axis=0,return_inverse=True)
    tri=idx.reshape(-1)[f]
    norm=np.cross(points[tri[:,1]].astype('int64')-points[tri[:,0]],points[tri[:,2]].astype('int64')-points[tri[:,0]])
    valid=(np.abs(norm).max(axis=1)>1)
    return points,tri[valid].astype('<i4')
def prune(g):
    xyz,gidx=g
    if len(gidx)==0:return
    raw=np.concatenate((np.array([len(xyz),len(gidx)],dtype='<i4'),xyz.ravel(),gidx.ravel())).astype('<i4').tobytes()
    return raw
def start():
    for i in range(4):
        try:
            cells=find_sheets();assert len(cells)==12;break
        except Exception:
            if i==3:raise RuntimeError('Unable to locate the 12 official GLTF0 sheets')
            time.sleep(2+i*3)
    chosen=sys.argv[1:] or sorted(cells)
    group=chosen[0].replace('11-SW-','')
    result={};provenance={};infra=[];seen=set();bad=0
    with ZipFile(out/('central_geometry_'+group+'_v1.0.zip'),'w',compression=ZIP_DEFLATED,compresslevel=2) as w:
        for k in chosen:
            c=cells[k];p=retrieve(c)
            source={i:c[i] for i in ('sheet','date','bounds')}
            source.update(building_extract_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
            provenance[k]=source
            count=collections.Counter();nf=0
            with ZipFile(p) as z:
                paths=[n for n in z.namelist() if n.lower().endswith('.gltf')]
                for path in sorted(paths):
                    bits=path.split('/');id=bits[-1].split('.')[0];gid=id[1:11]
                    count[bits[0]]+=1
                    if bits[0] not in ('BUILDING','BUILDINGS'):continue
                    if gid in seen:continue
                    assert re.fullmatch(r'[A-Za-z0-9_+-]{8,42}',id)
                    try:
                        model=read_model(z,path)
                        if model is None:continue
                        v,f=model
                        mn=v.min(axis=0)*.001;mx=v.max(axis=0)*.001
                        if gid not in core and (mx[0]<-1040 or mn[0]>1150 or mx[1]<-1060 or mn[1]>551):continue
                        raw=prune(model)
                        if not raw:continue
                        w.writestr(gid+'.mm',raw)
                        nf+=len(f);seen.add(gid)
                        result[gid]={'sheet':k,'source':id,'nf':len(f),'nv':len(v),'min':np.round(mn,3).tolist(),'max':np.round(mx,3).tolist()}
                    except Exception as ex:
                        if bad<5:
                            print('BAD MODEL',k,id,type(ex).__name__,str(ex)[:108],flush=True)
                            traceback.print_exc(limit=3)
                        bad+=1
                        if bad>40:raise RuntimeError('Unexpected 3D map structure')
            print('SHEET',k,source['bytes'],dict(count),nf,'faces',len(result),'total',flush=True)
            p.unlink()
    report=dict(licence='© Government of the Hong Kong Special Administrative Region and the relevant organisations. Lands Department. Original rights retained in all copies.',catalogue='https://portal.csdi.gov.hk/csdi-webpage/dataset/landsd_rcd_1742809441342_98380',terms='https://portal.csdi.gov.hk/csdi-webpage/doc/TNC',grid='EPSG:2326',origin=[834450,816250,0],sheets=provenance,models=result)
    tables=out/('central_geometry_'+group+'_v1.0.json')
    tables.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':')))
    print('ATLAS',len(result),'registered measured',len(set(interest)&seen),'unmeasured recovered',len(set(unknown)&seen),'faces',sum(r['nf']for r in result.values()),'errors',bad,'bytes',(out/('central_geometry_'+group+'_v1.0.zip')).stat().st_size,flush=True)
    print('COVERAGE',collections.Counter(len(k) for k in seen),collections.Counter(v['nf']//10000 for v in result.values()).most_common(10))
    for k in ('3445416270','3468315577','3447515691','3480216354','3482116274','3450515891','3475616339','3398216188'):print('REFERENCE',k,result.get(k))
    print('SOURCE DIGEST',hashlib.sha256(tables.read_bytes()).hexdigest(),flush=True)
    assert len(result)>0 and bad<5
if __name__=='__main__':start()
