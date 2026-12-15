"""Public machine contract in Blender metres. No external dependencies."""
from pathlib import Path
import math,json

ITEMS={
    'Tea':dict(zh='港式檸檬茶',en='LEMON TEA',price=10,ml=350,x=-.422,r=.0295,h=.145,accent='Pulp',ink='Grove'),
    'Soda':dict(zh='橙味汽水',en='ORANGE SODA',price=8,ml=330,x=-.157,r=.033,h=.116,accent='Peel',ink='Vanilla'),
    'Water':dict(zh='礦泉水',en='SPRING WATER',price=7,ml=500,x=.108,r=.033,h=.206,accent='SeaBlue',ink='Glacier')
}

DOOR=(-.608,-.412,0.)
FLAP=(-.157,-.423,.556)
SCREEN=(.424,-.4311,1.537)
PAD=(.424,-.447,1.215)
COIN=(.424,-.444,.991)
LEDGER=(.424,-.436,1.406)
ROW_Z=(.930,1.207,1.484)
STORE_Y=-.248
REST_Z=.598
TRAY_Z=.310
DROP_Y=-.248
PUSH_Y=-.340
FLAP_ANGLE=-102.
DOOR_ANGLE=-88.

BUTTON_Y=-.443
PRESS_M=.006
HATCH_FRONT=(-.157,-.448,.421)
DOOR_NAME='Vend_ServiceDoor'
HINGE_NAME='Vend_Flap'
REFUND=(.461,-.451,.876)
ROLLER=(.424,-.439,.764)
OUT_PREFIX='Vend_Out_'
BUTTON_PREFIX='Vend_Button_'

def face(node,center,w,h,parent=DOOR_NAME,**extra):
    return dict(node=node,parent=parent,center=list(center),size_m=[w,h],normal=[0,-1,0],**extra)

def point_table():
    doc=dict(schema='Vending_1.0',asset='Vending_web.glb',
        coordinate_system=dict(unit='metre',space='Vending root, rest pose, all points in Blender axes',
            up='+Z',front='-Y',three_from_blender=['x','z','-y'],
            three_from_normal=[0,0,1],three_rot_x='same sign around X',three_rot_z='same sign around Y'),
        root='Vending',footprint=dict(width=1.28,depth=.84,height=1.95,bounds_xy=[[-.654,-.455],[.654,.45]]),
        approach=[0,-1.14,0],front_normal=[0,-1,0],currency='HKD',
        pier7_suggested_mounts=[dict(parent='Marine',level=i,position=[5.385,-21.86,h],yaw_deg=0,
                                    customer=[5.385,-23.,h]) for i,h in enumerate((.088,3.55),1)],
        interaction_radius=1.8,
        service_door=dict(node=DOOR_NAME,parent='Vending',pivot=list(DOOR),axis='Z',open_deg=DOOR_ANGLE,
            three_channel='rotation.y',opening_default=0,maintenance_only=True),
        screen=face('Vend_Screen',SCREEN,.216,.074,overlay_y=-.432,overlay_size_m=[.208,.064],kind='text'),
        digits=face('Vend_Numeric',LEDGER,.151,.047,overlay_y=-.437,overlay_size_m=[.142,.040],kind='price'),
        reader=face('Vend_Reader',PAD,.173,.172),
        coin=face('Vend_CoinSlot',COIN,.062,.008),
        refund=face('Vend_Refund',REFUND,.102,.041,travel_m=[0,PRESS_M,0]),
        coin_return=face('Vend_ReturnCup',ROLLER,.137,.071),
        flap=face(HINGE_NAME,HATCH_FRONT,.75,.243,pivot=list(FLAP),axis='X',open_deg=FLAP_ANGLE,
            three_channel='rotation.x',opening_default=0),
        pickup=dict(node='Vend_StockChutes',parent='Vending',center=[-.157,-.337,.422],
            opening_size_m=[.752,.247],floor_z=TRAY_Z,approach=[-.157,-1.00,0.]),
        products=[],display_inventory=[],
        notes=['Set THREE coordinates from the GLB node rest transform. Root-space points become [x,z,-y].',
            'Button travel points into the machine. Add [0,0,-.006] in Three local space.',
            'Only animate one Vend_Out_* node at a time. Reset its transform when adding a separate GLB to the bag.',
            'Each drink origin is the centre of its base, including each standalone GLB.',
            'Close the flap before opening the service door. Screen text and price digits are reserved for live overlays.'])
    for i,(key,s) in enumerate(ITEMS.items()):
        x=s['x']
        item={k:s[k] for k in ('zh','en','ml','price')}
        item.update(id=key,num=i+1,standalone=f'Beverage_{key}_web.glb',root=OUT_PREFIX+key,
            dimensions_m=[s['r']*2,s['r']*2,s['h']],
            button=face(BUTTON_PREFIX+key,[x,BUTTON_Y,.791],.213,.058,travel_m=[0,PRESS_M,0]),
            display_center=[x,-.275,round(ROW_Z[1]+s['h']*.5,6)],
            dispense=dict(node=OUT_PREFIX+key,parent='Vending',origin='bottom centre',
                stored=[x,STORE_Y,REST_Z],drop_target=[x,DROP_Y,TRAY_Z],pickup=[x,PUSH_Y,TRAY_Z],
                pickup_center=[x,PUSH_Y,round(TRAY_Z+s['h']*.5,6)],handoff=[x,-.622,.326],
                timeline_s=[0,.31,.42,.68,.88,1.18],sequence=['release','land','advance','open flap','take','stash and reset']))
        doc['products'].append(item)
        for row,z in enumerate(ROW_Z):
            for col in range(3):
                doc['display_inventory'].append(dict(node=f'Vend_{key}_R{row+1}_C{col+1}',parent='Vending',
                    id=key,row=row+1,column=col+1,origin=[round(x+(col-1)*.082,5),-.275,z]))
    return doc

def check_table(tab):
    # Validate lane and glass clearances at every nominal point, without bpy.
    assert len(tab['products'])==3 and len(tab['display_inventory'])==27
    assert len({c['node'] for c in tab['display_inventory']})==27
    for d in tab['products']:
        r=d['dimensions_m'][0]*.5;h=d['dimensions_m'][-1]
        q=d['dispense']
        assert .082-2*r>.01 and r<.044
        assert q['stored'][2]>.563 and q['stored'][2]+h<.863
        assert q['pickup'][2]+h<FLAP[2]-.01 and PUSH_Y-r>FLAP[1]+.02
        assert abs(q['stored'][0]-d['button']['center'][0])<1e-6
        assert ROW_Z[-1]+h<1.72 and all(b-a>h+.03 for a,b in zip(ROW_Z,ROW_Z[1:]))
        # The flap swings outwards. When open it clears the tallest drink
        # by >20 mm along the entire horizontal path to the player.
        for i in range(85):
            angle=math.radians(FLAP_ANGLE*i/84)
            for rel in (0,-.116,-.245):
                yf=FLAP[1]-math.sin(angle)*rel
                assert yf<=PUSH_Y-r-.015
                if i==84:
                    zf=FLAP[2]+math.cos(angle)*rel
                    assert zf>q['handoff'][2]+h+.02
    return {'products':len(tab['products']),'shelf_models':len(tab['display_inventory']),
            'minimum_open_hatch_clearance_m':round(FLAP[2]-.326-max(s['h'] for s in ITEMS.values()),4)}

def write_points(folder):
    tab=point_table();check_table(tab)
    (Path(folder)/'vending_points.json').write_text(json.dumps(tab,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return tab

if __name__=='__main__':
    import sys
    print(check_table(point_table()))
    if '--write' in sys.argv:write_points(Path(__file__).resolve().parent)

