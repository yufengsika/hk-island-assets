"""Rig anchors and mechanical checks, pure Python. Running this file only tests numbers."""
from math import radians,sin,cos,sqrt,isclose
def web(v):
    x,y,z=v
    return [x,z,-y]
def mk_points():
    doors={};wheels={}
    for axle,x,pivot,angle in [('F',1.4525,.964,66),('R',-1.3325,-.046,61)]:
        for side,s in [('L',1),('R',-1)]:
            v=[pivot,s*.823,.741]
            doors['Door_'+axle+side]={'blender_pivot':v,'pivot':web(v),'axis':'Y','open_degrees':-s*angle,'open_radians':round(radians(-s*angle),7)}
            q=[x,s*.733,.311]
            wheels['Wheel_'+axle+side]={'blender_pivot':q,'pivot':web(q),'steers':axle=='F','rolling_axis':'Z','radius_m':.311}
    seats={'driver':[-.124,-.393,.51],'front_left':[-.124,.393,.51],'rear_left':[-.904,.448,.525],
           'rear_centre':[-.904,0,.525],'rear_right':[-.904,-.448,.525]}
    cam=[-.163,-.393,1.186];focus=[6.25,-.393,1.054]
    n=sqrt(.82**2+.56**2);axis=[-.82/n,0,.56/n]
    return {'root':'HK_Taxi','units':'metres','blender_axes':'+X forward / +Y left / +Z up',
        'web_axes':'+X forward / +Y up / -Z left. Unprefixed positions use these axes.',
        'nominal_hull_LWH_m':[4.695,1.695,1.515],'axle_distance_m':2.785,'track_m':1.466,'rolling_radius_m':.311,
        'positive_travel':'spin around local +Z by -distance / rolling_radius_m radians. Steer first about +Y using YXZ.',
        'doors':doors,'wheels':wheels,'blender_seat_hips':seats,'seat_hips':{k:web(v) for k,v in seats.items()},
        'driver_camera':{'eye':web(cam),'target':web(focus),'blender_eye':cam,'blender_target':focus,'vertical_fov_deg':63,'near_m':.025},
        'steering':{'name':'Steering_Wheel','pivot':web([.31,-.41,.947]),'blender_pivot':[.31,-.41,.947],'axis':web(axis),'blender_axis':axis},
        'light_materials':{'headlamp':'Cab_Beam','brake':'Cab_BrakeLit','meter':'Cab_MeterRed'},
        'curb_exit':'Door_RL','kerbside_world_anchor_local':web([-.52,1.512,0]),
        'art_direction':'Project reconstruction. Wheelbase and nominal envelope supplied. Other stations, ride height, articulation and seating estimated from proportions.'}
def check():
    data=mk_points()
    for suffix in 'LR':
        f,r=(data['wheels']['Wheel_'+a+suffix]['pivot'] for a in 'FR')
        assert isclose(f[0]-r[0],2.785,abs_tol=1e-8)
        assert abs(f[1]-.311)<1e-7 and abs(r[1]-.311)<1e-7
    for name,d in data['doors'].items():
        # In a Y-up system, the trailing edge must move outward monotonically.
        x,y,z=d['pivot'];arc=d['open_radians']
        dz=[z+(.964 if name[-2]=='F' else .95)*sin(arc*i/60) for i in range(61)]
        assert all(abs(dz[i+1])>abs(dz[i]) for i in range(60))
        assert (dz[-1]<0)==(name[-1]=='L') and abs(dz[-1])>1.645
    assert data['driver_camera']['eye'][2]>0
    assert abs(.895+2.785+1.015-4.695)<1e-9
    print('OK | wheelbase 2.785 m | four opening directions | passenger kerb clearance | driver camera side')
if __name__=='__main__':check()

