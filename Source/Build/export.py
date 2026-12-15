"""On-demand model export. No runtime game files."""
import os, json, sys, re, struct, math, pathlib, hashlib
from pathlib import Path
import numpy as np
SRC=Path('Source')
OUT=Path('Dist')
OUT.mkdir(exist_ok=True)
def region():
    f=bytearray((SRC/'Terrain/Atlas_v1.0.glb').read_bytes())
    n=struct.unpack_from('<I',f,12)[0]
    doc=json.loads(f[20:20+n])
    data=bytearray(f[20+n:])
    table=doc['nodes'][0]
    table['scale']=[1.,1.,1.]
    table['name']='HK_Regional_Land'
    table['extras']={'origin':'EPSG:2326 E832000 N824000','unit':'metre','frame':'X east, Y elevation, -Z north','type':'regional visualisation model','verticalScale':1}
    doc['asset']['generator']='HK Island Assets / regional metrical conversion'
    doc['asset']['copyright']='Land and buildings © HKSAR Government and relevant organisations, Lands Department, CSDI Portal. Map features © OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright'
    for i in range(2,len(doc['nodes'])):
        doc['nodes'][i]['name']=['Land','Highrise','Midrise','Bridges','Sea','Support'][i-2]
    seen=set()
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            key=p['attributes']['POSITION']
            if key in seen:continue
            seen.add(key); a=doc['accessors'][key]
            assert a['componentType']==5126 and a['type']=='VEC3'
            v=doc['bufferViews'][a['bufferView']]
            off=8+v.get('byteOffset',0)+a.get('byteOffset',0)
            arr=np.frombuffer(data,dtype='<f4',offset=off,count=3*a['count']).reshape((-1,3))
            arr*=1000
            a['min']=arr.min(axis=0).tolist()
            a['max']=arr.max(axis=0).tolist()
    h=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    h+=b' '*((-len(h))%4)
    out=OUT/'GLB/Region';out.mkdir(exist_ok=True,parents=True)
    (out/'SC_HongKong_Metric.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(h)+len(data),len(h),b'JSON')+h+data)
    print('Regional GLB exported')
which=(SRC/'Build/sets.txt').read_text().split()
if 'region' in which:region()
if any(k!='region' for k in which):
    sys.path.insert(0,str((SRC/'Build').resolve()))
    from studio import *
    for m in which:
        if m!='region':
            print('Exporting',m,flush=True)
            __import__(m).produce()
    finish()

