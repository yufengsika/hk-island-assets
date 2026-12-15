"""Open-water and berthing geometry for Pier 7. No render-time Python callbacks."""
from marine_core import *
import marine_ferry as boat

BOUNDS=(-41.,41.,-39.,135.)
PERIMETER=7.
def _envelope(v):
    a=np.clip(v,0.,1.)
    return a*a*(3.-2.*a)

def grid(nx,ny,frame=None):
    """Shared exact rectangle for animated surface, static GLB and tests."""
    x0,x1,y0,y1=BOUNDS
    X,Y=np.meshgrid(np.linspace(x0,x1,nx,dtype=np.float32),np.linspace(y0,y1,ny,dtype=np.float32))
    edge=np.minimum.reduce([X-x0,x1-X,Y-y0,y1-Y])
    fade=_envelope(edge/PERIMETER)
    x=X-MOOR_X;y=Y-MOOR_Y
    _,aft=boat._wavefield(x,y,.49)
    # There is no propeller wake from the moored ferry. Its displacement
    # and returning chop are local, strongest near rubbing strakes and piles.
    heel=np.maximum(0.,np.abs(y)-8.84)/8.9
    distance=(np.hypot(x/3.76,heel)-1.)*3.76
    hull=np.exp(-((distance-.21)/.446)**2)
    side=(np.abs(X)-13.35)
    bay=((Y+31.6614+3.13664)%6.27327)-3.13664
    pile=np.exp(-((np.hypot(side,bay)-.599)/.27)**2)*_envelope((39.-np.abs(Y-2.36))/2.)
    islands=np.exp(-((np.abs(X)-17.39)/.974)**2)*np.exp(-((np.abs(y)-3.57)/2.28)**2)
    froth=np.clip(.63*hull+.56*pile+.164*islands+.038*aft,0.,1.)*fade
    base=np.zeros_like(X)
    coords=np.stack((X,Y,base),axis=-1).reshape((-1,3))
    start=np.arange(nx*ny,dtype=np.int32).reshape((ny,nx))[:-1,:-1].ravel()
    faces=np.stack((start,start+1,start+1+nx,start+nx),axis=1)
    motion=[]
    def add(label,height,phase,omega):
        motion.append((label,omega,(height*fade*np.sin(phase)).ravel(),(height*fade*np.cos(phase)).ravel()))
    q=np.clip((np.maximum(np.abs(x)-15.,np.abs(y)-24.)/24.),0.,1.)
    for k,(wave,amplitude,heading,offset) in enumerate([
        (11.42,.056,1.29,.38),(7.69,.036,.66,1.12),(4.062,.025,2.354,2.896),
        (2.697,.018,5.802,.645),(1.764,.012,.644,4.144)]):
        k0=tau/wave
        env=amplitude*(1.-q*.18)*(1.-.108*hull)
        add('Harbour_%02d'%k,env,k0*(X*cos(heading)+Y*sin(heading))+offset,sqrt(9.81*k0))
    add('Reflected',.021*np.exp(-(distance/2.04)**2),distance*3.423+.21*y,4.48)
    add('Pilings',.017*np.exp(-(side/2.4)**2)*_envelope((39.-np.abs(Y-2.36))/3.),np.hypot(side,bay)*2.78,4.11)
    if frame is not None:
        t=(float(frame)-1.)/24.
        for _,w,s,c in motion:coords[:,2]+=s*cos(w*t)-c*sin(w*t)
    return coords,faces,motion,fade.ravel(),froth.ravel()

def water(static=False):
    v,f,motion,edge,foam=grid(145 if static else 241,299 if static else 485,1 if static else None)
    m=bpy.data.meshes.new('P7_Short_Fetch_Mesh')
    m.from_pydata(v.tolist(),[],f.tolist())
    m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.update()
    o=bpy.data.objects.new('P7_Static_Water' if static else 'P7_Berth_Water',m)
    bpy.context.scene.collection.objects.link(o);o.location=(0.,0.,WATER_Z)
    o['bounds_local_xy_m']=list(BOUNDS)
    o['seam_height_m']=WATER_Z;o['boundary_fade_m']=PERIMETER
    o['use']='harbour_water';o['condition']='moored, light oblique swell'
    if static:
        mat=bpy.data.materials.new('M_Tideway_Export_Water');mat.use_nodes=True
        mat.diffuse_color=(*rgb('245b66'),1.)
        p=mat.node_tree.nodes.get('Principled BSDF')
        for k,value in [('Base Color',mat.diffuse_color),('Roughness',.17),('Metallic',.118),('IOR',1.337)]:
            p.inputs[k].default_value=value
        m.materials.append(mat)
    else:
        x,y=v[:,0],v[:,1]
        shore=np.hypot(np.maximum(0.,np.abs(x)-14.),np.maximum(0.,y-38.))
        shallow=.68*edge*np.exp(-(shore/5.44)**2)
        for name,field in [('FW_Envelope',edge),('FW_Foam',foam),('FW_Shallow',shallow)]:
            attr=m.attributes.new(name,'FLOAT','POINT')
            attr.data.foreach_set('value',np.ascontiguousarray(field,dtype=np.float32))
        m.materials.append(boat._marine_shader(T,0.,True))
        o.shape_key_add(name='Chart_datum',from_mix=False)
        for name,w,s,c in motion:
            for trig,off in [('cos',s),('sin',-c)]:
                key=o.shape_key_add(name=name+'_'+trig,from_mix=False)
                key.slider_min=-1.;key.slider_max=1.
                xyz=v.copy();xyz[:,2]+=off
                key.data.foreach_set('co',xyz.ravel())
                drive(key,'value',None,f'{trig}({w:.8f}*{T})')
    return o

def load_driver(obj,index,channel,master,expr):
    """References are object-local, so a rigid root relocation preserves slopes."""
    fc=obj.driver_add(channel,index)
    d=fc.driver;d.type='SCRIPTED'
    for key,prop in [('mx','location[0]'),('mz','location[2]'),('rx','rotation_euler[0]'),('ry','rotation_euler[1]')]:
        v=d.variables.new();v.name=key;v.type='SINGLE_PROP'
        v.targets[0].id=master;v.targets[0].data_path=prop
    d.expression=expr

def brow(ferry,level):
    """Two vertically aligned articulated brows with sliding expansion plates."""
    start=P7_LOWER if level==1 else P7_UPPER
    deck=boat.D0 if level==1 else boat.D1
    width=boat._lower(0) if level==1 else boat._upper(0)
    waterline=deck+.062
    # Lateral overlap at the lip remains after heave, pitch and roll.
    xx=width-.057
    rise=start-WATER_Z-waterline;run=MOOR_X-xx-LAND_X
    length=math.hypot(run,rise)
    b=empty('P7_D%d_Brow_Hinge'%level,(LAND_X,MOOR_Y,start))
    b['use']='boarding_bridge';b['axis']='local Y';b['clear_width_m']=1.82
    b['neutral_slope_deg']=math.degrees(atan2(rise,run))
    b['neutral_length_m']=length
    delta_x=f'(mx-{xx:.5f}*cos(ry)+{waterline:.5f}*sin(ry)*cos(rx)-{LAND_X:.5f})'
    delta_z=f'({start:.5f}-mz-{xx:.5f}*sin(ry)-{waterline:.5f}*cos(ry)*cos(rx))'
    load_driver(b,1,'rotation_euler',ferry,f'atan2({delta_z},{delta_x})')
    load_driver(b,0,'scale',ferry,f'sqrt({delta_x}**2+{delta_z}**2)/{length:.8f}')
    deckm=Mesh('P7_D%d_Brow_Deck'%level)
    truss=Mesh('P7_D%d_Brow_Truss'%level)
    guard=Mesh('P7_D%d_Brow_Handrail'%level)
    detail=Mesh('P7_D%d_Brow_Steps'%level)
    deckm.box((length*.5,0,-.06),(length,1.947,.112),'Boardwalk')
    for s in [-1.,1.]:
        y=.963*s
        truss.rail((.044,y,-.19),(length-.44,y,-.19),.121,.182,'JadeSteel')
        truss.rail((.032,y,.424),(length-.41,y,.425),.063,.075,'JadeSteel')
        truss.rail((.031,y,.112),(length-.056,y,.112),.054,.215,'Enclosure')
        truss.rail((.031,y,.029),(length-.056,y,.029),.089,.058,'Epoxy')
        guard.path([(.017,y,.06),(.017,y,.919),(.091,y,1.019),
                    (length-.411,y,1.019),(length-.281,y,.91),(length-.264,y,.198)],.035,'JadeRail',12)
        for z in (.593,.784):
            guard.rail((.038,y,z),(length-.308,y,z),.033,.036,'Steel')
        centres=np.linspace(.093,length-.435,13)
        for j,x in enumerate(centres):
            truss.box((x,y,.424),(.073,.067,1.158),'JadeSteel')
            guard.box((x,y,.946),(.079,.079,.111),'WhiteTape')
            for zz in [-.176,.392,.619]:
                detail.tube((x,y-.043,zz),(x,y+.043,zz),.018,'Silver',6)
            if j:
                truss.rail((centres[j-1],y,-.13),(x,y,.369),.042,.053,'JadeSteel')
                for u in np.linspace(centres[j-1],x,7)[1:-1]:
                    guard.cyl(u,y,.657,.012,.667,'Steel',7)
        for j in range(10):
            xx1=.55+j*(length-1.21)/9.
            detail.box((xx1,s*.854,.005),(.489,.058,.006),'StepBand')
    for x in np.arange(.11,length-.24,.213):
        detail.box((x,0,.003),( .026,1.612,.008),'BlackTape')
        if int(x*10)%3==0:deckm.box((x,0,-.154),(.079,1.957,.126),'JadeSteel')
    # Ramp end tongues clear the ship's folding leaves.
    deckm.box((length-.008,0,.002),(.377,1.811,.026),'Steel')
    for x in np.linspace(length-.152,length+.137,8):
        detail.box((x,0,.016),(.011,1.721,.004),'StepBand')
    for obj in [deckm,truss,guard,detail]:obj.finish(parent=b)
    socket('P7_D%d_Brow_Foot'%level,(.052,0,0),b,'walk')
    socket('P7_D%d_Brow_Toe'%level,(length,0,0),b,'walk')
    return b


def substructure():
    concrete=Mesh('P7_Pile_Bents');growth=Mesh('P7_Splash_Zone')
    steel=Mesh('P7_Fender_Trusses');piles=Mesh('P7_Berthing_Fenders')
    weather=Mesh('P7_Wet_Sills')
    for j in range(12):
        y=-31.661455+6.273272*j
        concrete.box((-.015,y,-.687),(27.952,.857,.63),'PileStone')
        for x in [-13.35,-6.82,0.,6.82,13.35]:
            concrete.cyl(x,y,-3.52,.493,5.485,'PileStone',18)
            concrete.cyl(x,y,-1.218,.5,.89,'DockGrey',18,.867)
            growth.cyl(x,y,-2.91,.504,1.475,'Splash',18)
            growth.cyl(x,y,-2.587,.512,.296,'Algae',18)
            for z in (-1.831,-2.039,-2.327):growth.cyl(x,y,z,.504,.048,'Salt',18)
    for x in [-13.48,-6.72,0.,6.72,13.48]:
        spans=[(-31.65,MOOR_Y-SLOT),(MOOR_Y+SLOT,37.93)] if x>LAND_X else [(-31.65,37.93)]
        for a,b in spans:
            concrete.box((x,(a+b)/2,-.565),(.748,b-a,.395),'PileStone')
    for y in [MOOR_Y-SLOT,MOOR_Y+SLOT]:
        concrete.box((9.9,y,-.578),(7.81,.319,.415),'DockGrey')
    for level,z in [(1,P7_LOWER),(2,P7_UPPER)]:
        for side in (-1,1):
            y=MOOR_Y+side*1.095
            for xx in [LAND_X-.148,LAND_X+.032]:
                steel.box((xx,y,z-.051),(.141,.133,.243),'JadeSteel')
            steel.tube((LAND_X,y-.211,z-.032),(LAND_X,y+.211,z-.032),.059,'Steel',18)
            for t in [-.151,.149]:
                steel.tube((LAND_X,y+t-.025,z-.032),(LAND_X,y+t+.025,z-.032),.081,'Gunmetal',10)
        steel.box((LAND_X-.07,MOOR_Y,z+.012),(.22,1.914,.023),'Aluminium')
    for sign in [-1.,1.]:
        for dist in [2.224,4.605,9.14]:
            y=MOOR_Y+sign*dist
            piles.cyl(17.395,y,-3.319,.386,5.582,'JadeSteel',20)
            piles.cyl(17.395,y,-2.671,.397,.744,'Splash',20)
            for z in [-2.342,-1.932,-1.26,-.807]:
                steel.cyl(17.395,y,z,.431,.085,'Steel',20)
            piles.box((17.883,y,-1.671),(.342,.907,2.23),'JadeSteel')
            piles.box((18.113,y,-1.645),(.161,.794,2.024),'Rubber')
            for j in range(5):
                piles.box((18.207,y-.309+.1545*j,-1.645),(.037,.111,1.968),'Seal')
            for side in (-1.,1.):
                for z in [-2.45,-.823]:
                    steel.tube((17.63,y+.362*side,z),(18.011,y+.362*side,z),.033,'Chrome',8)
                weather.box((17.891,y+.467*side,-.799),(.315,.024,.225),'StepBand')
            for height in [-.968,-1.537]:
                steel.rail((13.71,y,height),(17.511,y,height),.21,.103,'Enclosure')
            for j in range(6):
                x=13.89+j*.609
                steel.rail((x,y,-1.501),(x+.596,y,-1.01),.066,.066,'JadeSteel')
        for offset in (5.97,17.16):
            y=MOOR_Y+sign*offset
            x=14.847
            steel.box((14.41,y,-.697),(1.587,1.559,.252),'PileStone')
            for side in (-1.,1.):
                steel.rail((13.54,y+side*.54,-1.824),(15.02,y+side*.54,-.761),.163,.209,'JadeSteel')
            piles.box((x,y,-.536),(.579,.875,.099),'Gunmetal')
            for dy in [-.211,.211]:
                piles.cyl(x,y+dy,-.366,.115,.263,'Gunmetal',18)
                piles.cyl(x,y+dy,-.228,.147,.051,'StepBand',18)
                for dx in [-.18,.18]:
                    piles.cyl(x+dx,y+dy,-.469,.024,.058,'Silver',6)
    concrete.finish(.014);steel.finish(.004);piles.finish(.006);growth.finish();weather.finish()

def moorings(ferry):
    """Hawser ends are attached directly to the animated vessel by hook weights."""
    anchor=Mat.Translation((MOOR_X,MOOR_Y,WATER_Z))
    for end in (-1.,1.):
        for j,dist in enumerate((5.97,17.16)):
            y=MOOR_Y+end*dist
            cleat=V((14.847,y+(-.211 if j==0 else .211),-.352))
            port=V((MOOR_X-3.59,MOOR_Y+12.867*end,WATER_Z+boat.D0+boat._sheer(12.867)+.259))
            name='P7_Hawser_'+('Bow' if end>0 else 'Stern')+('_Spring' if j==0 else '_Breast')
            eye=Mesh(name+'_Eye')
            eye.path([(cleat.x+.147*cos(u),cleat.y+.147*sin(u),cleat.z-.011+.006*u)
                      for u in np.linspace(-.19,tau*2.18,87)],.032,'Synthetic',8)
            eye.finish()
            strands=Mesh(name)
            t_values=np.linspace(0,1,87)
            chord=(port-cleat).normalized()
            a=chord.orthogonal().normalized();b=a.cross(chord).normalized()
            offsets=[cleat.lerp(port,float(t))+V((0.,0.,-(.407 if j==0 else .253)*sin(t*pi))) for t in t_values]
            for i in range(3):
                q=[]
                for t,p in zip(t_values,offsets):
                    alpha=t*15*tau+tau*i/3
                    q.append(p+.018*(cos(alpha)*a+sin(alpha)*b))
                strands.path(q,.021,'Synthetic' if i!=1 else 'Jute',6)
            ob=strands.finish()
            gw=ob.vertex_groups.new(name='Vessel_end')
            for k,t in enumerate(t_values):
                indices=[(j0*len(t_values)+k)*6+r for j0 in range(3) for r in range(6)]
                gw.add(indices,float(t),'REPLACE')
            mod=ob.modifiers.new('Moving_fairlead','HOOK')
            mod.object=ferry;mod.vertex_group=gw.name
            mod.falloff_type='NONE';mod.matrix_inverse=anchor.inverted()
            ob['use']='mooring_line';ob['tied_to']=ferry.name

