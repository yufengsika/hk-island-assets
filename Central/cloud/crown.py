from pathlib import Path
import json,shutil,hashlib,struct
def transfer():
    src=Path('cab/build')
    out=Path('crown')
    out.mkdir(exist_ok=True)
    dest=Path('site/models')
    address='https://github.com/yufengsika/hk-island-assets/releases/download/taxi-v1.3/'
    idx=dest/'index.json'
    info=json.loads(idx.read_text())
    t=info['taxi']
    for f,dl in [('Taxi_web.glb','Taxi_v1.3.glb'),('Taxi.blend','Taxi_v1.3.blend'),('taxi_points.json','Taxi_points_v1.3.json'),('Taxi_web.glb.qa.json','Taxi_check_v1.3.json')]:
        shutil.copy(src/f,out/dl)
    shutil.copy(src/'Taxi_web.glb',dest/'Taxi_v1.3.glb')
    shutil.copy(src/'taxi_points.json',dest)
    data=(src/'Taxi_web.glb').read_bytes()
    j=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    print(json.loads((src/'taxi_points.json').read_text())['crown'])
    tris=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
    t.update(src='models/Taxi_v1.3.glb',version='1.3',download=address+'Taxi_v1.3.glb',blend=address+'Taxi_v1.3.blend',
       triangles=tris,materials=len(j['materials']),meshes=len(j['meshes']),nodes=len(j['nodes']),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    idx.write_text(json.dumps(info,ensure_ascii=False,indent=2))
    print(t)
transfer()