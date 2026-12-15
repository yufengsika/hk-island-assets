"""Inspect actual glTF matrices and the interaction index. No rendering."""
import json,math,numpy as np
from pathlib import Path
from pack_glb import read
HERE=Path(__file__).resolve().parent
j,_=read(HERE/'Marine_web.glb')
points=json.loads((HERE/'marine_points.json').read_text())
nn={o['name']:o for o in j['nodes']}
def check(z):
    if isinstance(z,list):
        for e in z:check(e)
    if isinstance(z,dict):
        for k,v in z.items():
            if k in ['node','parent','ticket_node','screen_node','door_node','validator_node']:assert v in nn,v
            check(v)
def yaw(n):
    x,y,z,w=n.get('rotation',[0.,0.,0.,1.])
    return math.degrees(2*math.atan2(y,w))
check(points)
assert len(nn)==len(j['nodes'])
assert not [k for k in nn if 'water' in k.lower()]
assert nn['Tideway_Ferry'].get('rotation',[0,0,0,1])==[0,0,0,1]
assert np.allclose(nn['Tideway_Ferry']['translation'],[22.56,-2.70,-14.02])
for key in ['gates','vessel_doors']:
    for o in points[key]:
        for sub in o['hinges']:
            delta=yaw(nn[sub['node']])-o['open_at_load']*sub['swing_deg']
            assert abs(delta)<.001,(sub['node'],delta)
for item in points['boarding']:
    assert abs(nn[item['node']]['translation'][0]-item['pivot'][0])<.001
guard={'nodes':len(nn),'gates':len(points['gates']),'vessel_doors':len(points['vessel_doors']),
       'gate_and_door_leaves':sum(len(q['hinges']) for key in ['gates','vessel_doors'] for q in points[key]),
       'seats':sum(len(q['seated_points']) for q in points['seats']),'water':False,'vessel_at_rest':True}
(HERE/'marine_points.qa.json').write_text(json.dumps(guard,indent=2)+'\n')
print(guard)

