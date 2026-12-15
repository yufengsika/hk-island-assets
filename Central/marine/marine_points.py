"""The gameplay map is measured from the final, neutral web rig in Blender."""
from marine_core import *
import marine_ferry as ferry

def a(p):return [round(float(t),6) for t in p]
def world(o,p=(0.,0.,0.)):return a(o.matrix_world@V(p))
def by_name(name):return bpy.data.objects[name]
def role(ob,key):return [c for c in ob.children if c.get('use')==key]
def ease(flags):return dict(enabled=True,**flags)

def collect(state):
    launch=state['launch']
    obs=sorted(state['main'].all_objects,key=lambda x:x.name)
    o_by=lambda kind:[o for o in obs if o.get('use')==kind]
    y0=-39.76145544342696
    out={
        'schema':'Marine_1.0','asset':'Marine_web.glb',
        'coordinate_system':{
            'unit':'metre','space':'Marine root, Blender axes. Apply the parent placement transform once.',
            'positive_y':'toward harbour','positive_x':'east side of the pontoon','up':'+Z',
            'three_from_blender':['x','z','-y'],
            'three_up_axis':'Y','three_yaw_from_blender_z':'same sign',
            'three_pitch_from_blender_y':'negative local Z',
            'position_epsg2326_m':[834653.67,816465.22,4.1],'root_rotation_z_deg':-22.578291,
            'blender_origin_m':[0.,0.,0.],'still_water_z_m':WATER_Z,'water_rectangle_xy':[-41,41,-39,135]},
        'nodes':{'root':'Marine','pier':'Marine_Pier','ferry_group':'Marine_Ferry','vessel':launch.name},
        'ferry_rest':{'position':world(launch),'angles_xyz_rad':[0.,0.,0.],
            'deck_z_local':[ferry.D0,ferry.D1],'deck_z_at_center':[WATER_Z+ferry.D0,WATER_Z+ferry.D1],
            'deck_z_formula':'z = deck_z_local + 0.22*(y/18.15)^2 + 0.18*(y/18.15)^4, in vessel frame',
            'ride_parent':launch.name,'passenger_door_side':'PORT',
            'sway_x_max_m':.032,'heave_max_m':.054,'pitch_x_max_rad':.0036,'roll_y_max_rad':.0086},
        'ground':{'outline_xy':np.array(state['Pier']['outline_local_m']).reshape((-1,2)).tolist(),
            'lower_z':P7_LOWER,'upper_z':P7_UPPER,
            'ramp_void_xy':[LAND_X,MOOR_Y-SLOT,14.0072,MOOR_Y+SLOT],
            'upper_stair_void_xy':[-2.42,round(y0+1.2,5),2.42,round(y0+11.75,5)]},
        'entrances':[{'side':'street','point':[4.99,round(y0+.22,5),P7_LOWER],
                     'approach':[4.99,round(y0+2.33,5),P7_LOWER],'forward':[0,1,0]},
                    {'side':'street','point':[-4.99,round(y0+.22,5),P7_LOWER],
                     'approach':[-4.99,round(y0+2.33,5),P7_LOWER],'forward':[0,1,0]}],
        'stairs':{'object':'P7_Central_Stairs','treads':22,'run_y':(11.75-2.91)/22.,
             'rise_z':(P7_UPPER-P7_LOWER)/22,'y_min':y0+2.91,'y_max':y0+11.75,
             'z_min':P7_LOWER,'z_max':P7_UPPER,'width':4.73,'handrail_x':[-2.27,0.,2.27],
             'usable_aisle_x':[-1.12,1.12],'nodes':[[1.12,y0+2.37,P7_LOWER],[1.12,y0+12.29,P7_UPPER]]},
        'kiosks':[],'windows':[],'gates':[],'boarding':[],'vessel_doors':[],'seats':[],
        'door_convention':'Set local rotation.y on each glTF hinge to radians(swing_deg)*opening. Nested leaf pivots use their own parent transforms.',
        'pier_posts':{'x':[-13.307143,-5.38,5.38,13.307143],'y':[round(y0+8.1+69.005994*j/11,6) for j in range(12)],'radius':.25},
        'blocking_rectangles_xy':{'ticket_offices':[[-8.75,-29.64,-4.71,-24.54],[4.71,-29.64,8.75,-24.54]],
             'gate_fence_left':[-13.63,-14.10,-3.94,-13.90],
             'gate_fence_right':[3.94,-14.10,13.63,-13.90],
             'bench_bands':[[-12.85,-28.5,-12.1,34.5],[12.1,-28.5,12.85,11.75],[12.1,16.50,12.85,34.5]]},
        'vessel_clearances_local':{
             'lower':{'central_engine_xy':[-1.05,-2.06,1.05,2.06],'cross_aisle_y':[-2.684,2.684],
               'walk_center_x':[-.91,.91],'walk_y':[-12.91,12.91]},
             'upper':{'central_casing_xy':[-.696,-1.16,.696,1.16],'cross_aisle_y':[-2.07,2.07],
               'walk_center_x':[-.91,.91],'walk_y':[-12.91,12.91]}},
    }
    for o in o_by('buy_ticket'):
        select=lambda kind:role(o,kind)[0]
        out['kiosks'].append({'node':o.name,'deck':1 if o.location.z<1 else 2,
            'base':world(o),'screen_node':select('choose_ticket').name,'screen':world(select('touch_screen')),
            'user':world(select('ticket_user')),'pay':world(select('card_reader')),
            'collect':world(select('collect_ticket')),'local_bounds_xy':[-.405,-.555,.405,.344],
            'ticket_node':next(c.name for c in o.children if 'Paper_slide' in c.name),
            'ticket_from_local':[-.035,-.329,.651],'ticket_to_local':[-.035,-.435,.651]})
    for o in o_by('counter_window'):out['windows'].append({'node':o.name,'user':world(o)})
    for o in o_by('gate'):
        leaves=sorted([c for c in o.children if 'swing_deg' in c.keys()],key=lambda q:q.name)
        roll=[{'node':v.name,'pivot_parent':a(v.location),'pivot':world(v),'swing_deg':v['swing_deg']} for v in leaves]
        xyz=world(o)
        out['gates'].append({'node':o.name,'deck':1 if o.location.z<1 else 2,'center':xyz,
            'open_at_load':float(o['opening']),'width_open_m':.746,'ticket_required':True,
            'validator_node':role(o,'tap_ticket')[0].name,'validator':world(role(o,'tap_ticket')[0]),
            'passage':[world(o,(0,-1.27,0)),xyz,world(o,(0,1.27,0))],
            'closed_barrier_xy':[round(xyz[0]-.4,5),-14.052,round(xyz[0]+.4,5),-13.929],
            'hinges':roll})
    for gate in o_by('boarding_door'):
        leaves=sorted([c for c in gate.children_recursive if 'swing_deg' in c.keys()],key=lambda q:q.name)
        out['vessel_doors'].append({'node':gate.name,'deck':int(gate.name[4]),'side':'port' if 'PORT' in gate.name else 'starboard',
            'local_pivot':a(gate.location),'open_at_load':gate['opening'],'clear_m':1.851,
            'hinges':[{'node':v.name,'parent':v.parent.name,'pivot_parent':a(v.location),'swing_deg':v['swing_deg']} for v in leaves]})
    for i,b in enumerate(state['bridges']):
        end=world(b,(b['neutral_length_m'],0,0));start=world(b)
        deck=[ferry.D0,ferry.D1][i];d=i+1
        ay=[2.684,2.07][i]
        c=world(launch,(-2.751,0.,deck+.016))
        cross=world(launch,(-2.751,ay,deck+ferry._sheer(ay)))
        mid=world(launch,(0.,ay,deck+ferry._sheer(ay)))
        out['boarding'].append({'deck':d,'node':b.name,'pivot':start,'end':end,'clear_m':1.82,
             'door_node':f'FW_D{d}_PORT_Boarding','hinge_axis':'Blender +Y = Three -Z',
             'rest_pitch_deg':b['neutral_slope_deg'],'length_rest':b['neutral_length_m'],
             'ride_threshold_x':end[0],'entrance_ship_local':[-2.751,0.,deck+.016],
             'toe_target_ship_local':[-(4.045 if d==1 else 4.015)+.057,0.,deck+.062],
             'walk_path':[world(b,(-.0,0.,0.)),end,c,cross,mid]})
    for o in o_by('bench'):
        settle=np.array(o['seat_xyz_local_m']).reshape(2,3)
        direction=V((0,1,0));direction.rotate(o.rotation_euler)
        ship_xyz=a(o.location)
        deck=1 if ship_xyz[2]<2 else 2
        out['seats'].append({'node':o.name,'id':o['bench_id'],'deck':deck,'parent':launch.name,
            'ship_local':ship_xyz,'facing_ship_local':a(direction),
            'seat_offsets':settle.tolist(),'seated_points':[world(o,p) for p in settle],
            'seated_ship_local':[a(o.matrix_local@V(p)) for p in settle],
            'stand_ship_local':[round(math.copysign(1.045,ship_xyz[0]),4),ship_xyz[1],ship_xyz[2]]})
    out['seats'].sort(key=lambda o:o['id'])
    out['recommended_passage']=[]
    for d in (1,2):
        z=P7_LOWER if d==1 else P7_UPPER
        base=([out['entrances'][0]['point'],[4.67,-35.86,z],[3.36,-31.2,z],[3.36,-26.2,z]] if d==1
              else [out['stairs']['nodes'][0],out['stairs']['nodes'][1],[1.36,-25.,z]])
        lane=next(g for g in out['gates'] if g['node']==f'P7_D{d}_Lane_04')
        base.extend([out['kiosks'][(d-1)*2]['user'],[1.45,-22.87,z],[.05,-18.,z]])
        base.extend(lane['passage'])
        base.extend([[0.,9.14,z],[0.,MOOR_Y,z],[4.6,MOOR_Y,z]])
        base.extend(out['boarding'][d-1]['walk_path'])
        out['recommended_passage'].append({'deck':d,'gate':lane['node'],'walk':base})
    (SRC/'marine_points.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    return out

