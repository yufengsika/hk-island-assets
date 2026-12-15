"""A small Hong Kong commuter cast. Create with the neighbouring build_hero.py.

Run as an independent process with bpy 5.2.1. No rendering or network needed.
The BLEND and GLB are packed, independent of either source file.
"""
from pathlib import Path
import sys,os
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_hero as H
from build_hero import (arc, norm, v, arr, exp, pi, tau, cos, sin, rad, fx, fy, fz, unit,
                        affine, apply, fromto, segment, Parts, Cloth, SIDES, np, json,
                        BONES, weights, blend, sqrt)
from collections import defaultdict
import tempfile,time,hashlib,struct

# Name, bone prefix, action name, height factor and shoulder factor.
CAST=[('Crowd_OfficeWalk','OW','Office_Walk',1.,1.),
      ('Crowd_FerryWait','FW','Ferry_Wait',.928,.916),
      ('Crowd_Umbrella','UR','Rain_Walk',.962,.967),
      ('Crowd_SatchelWalk','SW','Satchel_Walk',.982,.944),
      ('Crowd_Driver','DR','Driver_Idle',1.,1.03)]
B={k:a for k,a in BONES.items() if k!='Satchel' and k.split('.')[0] not in H.FINGERS}
PAL={
    'Skin0':'bd8464','Skin1':'d39c81','Skin2':'c08b70','Skin3':'c99577','Skin4':'bb8366',
    'Ochre':'b87953','Apricot':'dfae8a','Lip':'9e584a','Eye':'32251e','Sclera':'d1c0ac',
    'Coal':'1a1a1d','Scalp':'211d1b','Pony':'32241f','Chestnut':'47342b','Grey':'585252',
    'HairInk':'161619','HairHighlight':'524234','Frost':'756d65','Brow':'352824',
    'Shirt':'a9c2d0','Milk':'e8ece6','Slacks':'282f3a','Greycoat':'748087','Maroon':'633b3f',
    'Vermilion':'9d5540','Cinnamon':'bc7650','Rain':'bf913c','RainSeal':'794e28',
    'Navy':'1b2c39','Canopy':'214353','Ridge':'406877','Storm':'233749',
    'Cream':'d4bca0','ChestTape':'96795a','Wine':'4c4147','Shoes':'382d2a',
    'Leather':'493c33','Rubber':'202022','Pearl':'eae9dd','Suede':'9f937d','Sock':'23252a',
    'Metal':'8e9699','Bronze':'987751','Denim':'394b57','Black':'15191e','Silver':'c1c4c3',
    'Phone':'314258','Ivory':'e8d8c4','Green':'35483c','Yoke':'57736d','Moss':'4b584c',
    'Clock':'acada9','Pebble':'9a9896','Edge':'c1c3b7','Coffee':'463637','Seatbelt':'35363b'}
for key,color in list(PAL.items()):
    metal=key in ('Metal','Bronze','Silver','Clock')
    wet=key in ('Canopy','Rain','Phone','Leather','Shoes','Ridge')
    PAL[key]=(color,.30 if metal else (.40 if wet else .65),.63 if metal else 0.,0.)

def head(G,i):
    k='Skin'+str(i);n='Head';hair=['Scalp','Pony','HairInk','Chestnut','Scalp'][i]
    xx=[1.01,.967,.992,.968,1.057][i]
    def warp(q,z,p):
        x,y,_=p;x*=xx
        d=.020*exp(-((x/.013)**2)-((z-1.614)/.011)**2)+.010*exp(-((x/.011)**2)-((z-1.633)/.032)**2)
        d+=.006*exp(-((abs(x)-.044)/.028)**2-((z-1.629)/.027)**2)
        return v(x,y+d*max(0,sin(q)),z)
    face=Cloth([(1.542,0,.089,.022,.026),(1.561,0,.060,.049,.062),
       (1.589,0,.045,.061,.080),(1.615,0,.035,.068,.093),
       (1.643,0,.032,.073,.094),(1.674,0,.030,.075,.097),
       (1.712,0,.025,.073,.091),(1.751,0,.023,.060,.068),(1.77,0,.022,.023,.018)],None,.89,warp)
    levels=(1.543,1.551,1.561,1.574,1.588,1.600,1.606,1.615,1.626,1.637,1.654,1.672,1.691,1.71,1.742,1.76)
    G.form(face,levels,k,n,28)
    G.form(Cloth([(1.443,0,.018,.072,.072),(1.497,0,.021,.056,.058),
                   (1.552,0,.023,.050,.059),(1.623,0,.021,.064,.069)]),
                   (1.443,1.48,1.512,1.562,1.614),k,
                   lambda x,y,z:blend('Neck','Head',segment(z,1.539,1.597)),14)
    for s,_ in SIDES:
        G.ell((s*.075,.024,1.632),(.013,.014,.025),k,n,7,5)
        G.ell((s*.082,.033,1.631),(.006,.008,.016),'Ochre',n,6,4)
        brow=[face(pi*.5-s*(.2+.54*t),1.671+.0032*sin(pi*t),.0016) for t in np.linspace(0.,1.,7)]
        G.path(brow,[.0015,.0023,.0026,.00245,.00225,.0019,.00065],'Brow',n,5)
        eye=[face(pi*.5-s*(.201+.46*t),1.655+.0025*sin(pi*t)+.0015*t,.0012) for t in np.linspace(0.,1.,7)]
        G.path(eye,[.0005,.0024,.0031,.00328,.0028,.0018,.0005],'Sclera',n,5)
        G.path([p+v(0.,.002,.0017) for p in eye],.0010,'Eye',n,4)
        G.ell(eye[3]+v(0.,.003,-.00015),(.005,.0011,.0036),'Eye',n,6,4)
    G.path([face(pi/2+t*.335,1.586+.0026*t*t,.0016) for t in np.linspace(-1.,1.,9)],
           [.00094,.0025,.0030,.0032,.0031,.0032,.0027,.0015,.00068],'Lip',n,5)
    # Distinct crown heights, inclinations, hairlines and tapered temple locks.
    def scalp(q,t,h=.0):
        front=max(0.,sin(q));a=cos(q)
        boundary=1.587+.055*a*a+.092*front+.021*front**6
        if i==1:boundary-=.027*(1.-front)
        if i==4:boundary+=.022*front
        if i==3:boundary-=.024*front
        tipz=[1.795,1.783,1.793,1.806,1.772][i]
        phi=np.arccos(np.clip((boundary-1.672)/(tipz-1.672),-.997,.997))*(1.-t)+.002
        p=np.sin(phi)
        return v((.085*xx+h)*p*cos(q)+.009*sin(t*pi)*(i==0),
                 .023+(.112+h)*p*sin(q),1.672+(tipz-1.672)*cos(phi)+.003*sin(3*q+t*3)*p)
    G.grid([[scalp(q,t) for q in arc(24)] for t in np.linspace(0.,1.,9)],hair,n)
    for j in range(12):
        q=j*tau/12
        P=[scalp(q+.40*t*(1 if i in (0,1) else -1),.86-.85*t,.003+.004*sin(t*pi)) for t in np.linspace(0.,1.,7)]
        G.path(P,[.0022,.0054,.0062,.0061,.0048,.0035,.00054],
               'Frost' if i==4 and j%3==0 else hair,n,5)
    if i==1:
        G.ell((0,-.077,1.663),(.053,.046,.049),hair,n,12,7)
        G.path([(0,-.090,1.66),(.014,-.100,1.60),(.022,-.094,1.535),(.015,-.089,1.456)],
               [.027,.040,.032,.017],hair,'Neck',8)
    if i==3:
        for s in (-1,1):
            for k0 in range(3):
                G.path([v(s*.009,.086+.008*k0,1.759),v(s*.043,.111+.007*k0,1.734),
                        v(s*.067,.099+.005*k0,1.689),v(s*.072,.093,1.663+.004*k0)],
                    [.01,.015,.013,.002],hair,n,7)

def shirt(G,i):
    main=['Shirt','Cream','Rain','Vermilion','Greycoat'][i]
    edge=['Milk','ChestTape','RainSeal','Cinnamon','Navy'][i]
    width=CAST[i][-1]
    hem=[.982,.836,.915,.983,.976][i]
    shape=Cloth([(hem,0.,-.011,.171*width,.133),(1.015,0.,-.007,.179*width,.132),
             (1.102,0.,-.007,.180*width,.129),(1.17,0.,-.001,.165*width,.128),
             (1.27,0.,.003,.182*width,.138),(1.355,0.,.006,.202*width,.141),
             (1.422,0.,.008,.216*width,.126),(1.46,0.,.010,.194*width,.112),
             (1.502,0.,.016,.096,.082),(1.513,0.,.014,.070,.068)],
             H.folds([(1.045,1.01,.046,.030,.011,2),(1.108,4.26,.042,.021,.009,2),
                       (1.189,4.99,-.045,.022,.009,1),(1.258,1.80,.078,.026,.006,2),
                       (1.393,2.05,-.029,.018,.007,3)]),.936)
    w=H.trunk_weight
    G.form(shape,sorted(set([hem,hem+.011,1.014,1.045,1.066,1.092,1.113,1.134,1.158,1.18,1.222,1.255,1.296,1.344,1.393,1.433,1.459,1.480,1.502])),main,w,20)
    G.form(shape,[hem+.002,hem+.019],edge,w,20,.0022,False)
    G.path([shape(pi*.5,z,.0043) for z in np.linspace(hem+.018,1.478,16)],.0056,edge,w,6)
    if i in (0,1,3,4):
        for s in (-1,1):
            corner=[shape(pi*.5+s*t,z,.009) for t,z in ((.04,1.476),(.49,1.485),(.46,1.441),(.31,1.402))]
            G.add(corner,[(0,1,2,3)],edge,w)
        for h in np.linspace(1.046,1.405,6):
            G.disk(shape(pi*.5,h,.011),(0,1,0),.0046,.002,'Ivory',w,7)
        G.form(shape,(1.478,1.49,1.499),edge,w,22,.0027,False)
    if i==1:
        G.form(shape,[1.051,1.083],edge,w,26,.0042,False)
        G.box(shape(1.57,1.066,.009),(.041,.009,.033),'Bronze',w)
    if i==2:
        G.ell((0,-.064,1.430),(.149,.087,.090),main,'Chest',14,8)
        G.form(shape,[1.474,1.509],edge,w,22,.0086,False)
    if i==3:
        G.box((-.042,.127,1.189),(.206,.061,.132),'Green','Lumbar',H.fy(-.32),.018)
        G.box((-.042,.158,1.189),(.170,.009,.078),'Moss','Lumbar',H.fy(-.32),.004)
        for sign in (-1,1):
            rows=[]
            for t in np.linspace(0.,1.,23):
                z=1.037+.423*t
                rows.append([shape(sign*(2.331-1.50*t+off),z,.0133) for off in (-.126,.126)])
            G.grid(rows,'Coffee',w,False,False,sign<0)
    if i==4:
        for side in (-1,1):
            G.path([shape(pi/2+side*.65,z,.002) for z in np.linspace(1.296,1.421,7)],.0017,'Navy',w,5)
    for s,end in SIDES:
        upper='UpperArm'+end;fore='Forearm'+end;hand='Hand'+end
        def arm_weights(x,y,z):
            if z<1.27:return blend(fore,upper,segment(z,1.052,1.223))
            return blend(upper,'Clavicle'+end,.56*segment(z,1.375,1.504))
        sleeve=Cloth([(.861,s*.290,.046,.037,.044),(.933,s*.285,.025,.051,.055),
              (1.027,s*.274,-.001,.054,.059),(1.142,s*.267,-.032,.058,.064),
              (1.247,s*.248,-.012,.066,.074),(1.324,s*.231,.002,.071,.074),
              (1.409,s*.209,.004,.073,.078),(1.455,s*.195,.001,.065,.068),
              (1.483,s*.185,.003,.038,.041),(1.489,s*.176,.008,.017,.018)],
              H.folds([(1.028,.9,.040,.013,.008,2),(1.13,1.32,-.024,.015,.009,2),
                       (1.366,.33,.028,.018,.007,3)]))
        endh=[1.045,.863,.861,.896,1.219][i]
        zs=[z for z in (.863,.911,.943,.986,1.009,1.033,1.064,1.093,1.124,1.147,1.181,1.229,1.282,1.328,1.370,1.408,1.441,1.472,1.485) if z>endh+.01]
        G.form(sleeve,[endh]+zs,main,arm_weights,13)
        G.form(sleeve,[endh,endh+.029],edge,arm_weights,14,.0028,False)
        if endh>.92:
            qa=np.linspace(.858,endh+.034,12)
            G.form(sleeve,qa,'Skin'+str(i),arm_weights,11,-.0093)
        G.ell((s*.290,.055,.852),(.027,.036,.038),'Skin'+str(i),hand,8,4)
        G.ell((s*.290,.072,.796),(.024,.045,.064),'Skin'+str(i),hand,10,6)
        for j in range(4):
            y=.103-.0207*j
            G.path([(s*.293,y,.782),(s*.290,y,.743),(s*.276,y,.719+.0037*j),(s*.259,y,.716+.005*j)],
                [.012,.011,.010,.006],'Skin'+str(i),hand,6)
        G.path([(s*.28,.096,.829),(s*.254,.118,.788),(s*.249,.107,.758)],
              [.015,.013,.009],'Skin'+str(i),hand,6)
        if i==4 and s==-1:
            G.form(sleeve,(.889,.906),'Coffee',arm_weights,11,-.006,False)
            G.disk((-.320,.042,.898),(-1,0,0),.017,.005,'Silver',arm_weights,12)
    return shape

def legwear(G,i):
    mat=['Slacks','Wine','Navy','Greycoat','Denim'][i]
    shoe=['Shoes','Suede','Black','Pearl','Leather'][i]
    sole=['Rubber','Coffee','Rubber','Rubber','Black'][i]
    for s,end in SIDES:
        def w(x,y,z):
            if z<.735:return blend('Shin'+end,'Thigh'+end,segment(z,.44,.602))
            return blend('Thigh'+end,'Pelvis',segment(z,.824,1.036))
        shape=Cloth([(.114,s*.084,-.005,.058,.066),(.187,s*.085,-.004,.063,.069),
                     (.313,s*.086,-.009,.068,.075),(.41,s*.087,.0,.067,.079),
                     (.521,s*.088,.019,.072,.082),(.637,s*.089,.016,.077,.091),
                     (.742,s*.09,.010,.086,.103),(.844,s*.087,.004,.093,.111),
                     (.910,s*.082,-.006,.099,.119),(.997,s*.088,-.008,.086,.106)],
                     H.folds([(.161,1.35,.038,.015,.009,2),(.215,.283,.041,.021,.009,2),
                       (.435,4.62,-.026,.022,.010,2),(.516,4.71,.022,.015,.012,2),
                       (.571,1.57,-.020,.013,.006,4),(.821,.9,.037,.029,.011,2)]),.942)
        G.form(shape,[.115,.133,.158,.173,.186,.211,.23,.285,.368,.425,.445,.481,.514,.537,.563,.594,.64,.711,.76,.809,.841,.912,.994],mat,w,13)
        G.form(shape,[.115,.13],mat,w,14,.0018,False)
        foot='Foot'+end;front='Ball'+end
        def fw(x,y,z):return blend(foot,front,segment(y,.114,.128))
        x=s*.084
        shoe_p=Cloth([(.0,x,.063,.057,.144),(.034,x,.061,.058,.141),
                  (.053,x,.061,.056,.134),(.071,x,.049,.054,.108),
                  (.11,x,.003,.055,.062),(.141,x,-.007,.051,.054)],None,.69)
        G.form(shoe_p,[.025,.038,.055,.063,.072,.096,.125,.136],shoe,fw,16)
        G.form(shoe_p,[0.,.007,.026,.033],sole,fw,18)
        G.form(shoe_p,[.101,.144],'Sock',fw,12,.001,False)
        for z in (.074,.085,.097):
            G.path([shoe_p(q,z,.003) for q in np.linspace(1.15,1.991,6)],.0025,mat,fw,4)
    waist=Cloth([(.835,0,-.011,.145,.110),(.903,0,-.015,.171,.133),
                (.96,0,-.010,.178,.119),(1.02,0,-.004,.161,.113)])
    G.form(waist,[.835,.873,.906,.951,1.02],mat,'Pelvis',20)

def accessory(G,i):
    if i==0:
        grip='Hand.L'
        c=v(-.287,.071,.596)
        G.box(c,(.069,.357,.231),'Leather',grip,b=.023)
        G.box(c+v(-.038,0.,-.009),(.011,.317,.169),'Coffee',grip,b=.004)
        G.path([(-.286,-.017,.705),(-.286,.015,.749),(-.286,.127,.749),(-.286,.157,.705)],.008,'Coffee',grip,7)
        G.path([(-.33,y,.630) for y in (-.071,.209)],.0021,'Bronze',grip,6)
        G.box((-.333,.011,.626),(.006,.025,.015),'Metal',grip)
    if i==1:
        G.box((.263,.073,.747),(.012,.075,.155),'Phone','Hand.R',b=.004)
        G.box((.256,.073,.745),(.002,.069,.141),'Navy','Hand.R')
    if i==2:
        hand='Hand.R'
        x,y=.267,.072
        G.path([(x,y,.643),(x,y,.740),(x,y,1.657)],.005,'Metal',hand,7)
        G.path([(x,y,.825),(x,y,.661),(x-.019,y,.638),(x-.041,y,.636),(x-.053,y,.659)],.012,'Coffee',hand,7)
        def canopy(q,t):
            r=.574*t
            height=1.634-.216*t*t+.023*t**4*cos(q*8)
            return v(x+r*cos(q),y+r*sin(q),height)
        rows=[[canopy(q,t) for q in arc(48)] for t in np.linspace(.011,1.,7)]
        G.grid(rows,'Canopy',hand,True,False,True)
        G.path(rows[-1],.0038,'Ridge',hand,4,True)
        G.path([(x,y,1.52),(x,y,1.670)],.009,'Rubber',hand,8)
        for q in arc(8):
            edge=[canopy(q,t) for t in np.linspace(.01,1.,7)]
            G.path(edge,.0032,'Ridge',hand,5)
            G.path([v(x,y,1.465),edge[3]],.0026,'Metal',hand,5)
            G.ell(edge[-1],(.006,.006,.008),'Metal',hand,6,4)

def body(i):
    G=Parts(CAST[i][0]+'_body')
    head(G,i);shirt(G,i);legwear(G,i);accessory(G,i)
    H._cap_tris(G)
    return G

def aim(D,upper,lower,end,target,pole):
    par,h,j=B[upper];t=B[lower][2]
    origin=apply(D[par],h)
    c=unit(target-origin)
    a=norm(j-h);b=norm(t-j);d=norm(target-origin)
    assert d<a+b and d>abs(a-b),(upper,d,a+b)
    q=(a*a+d*d-b*b)/(2.*d)
    joint=origin+c*q+unit(pole-c*(pole@c))*sqrt(max(.0,a*a-q*q))
    D[upper]=affine(fromto(j-h,joint-origin),h,origin)
    D[lower]=affine(fromto(t-j,target-joint),j,joint)
    D[end]=affine(np.eye(3),t,target)

def reach(D,side,spot,grip,R):
    hand='Hand'+side;h=B[hand][1]
    target=spot-R@(grip-h)
    sign=1 if side=='.R' else -1
    aim(D,'UpperArm'+side,'Forearm'+side,hand,target,v(.48*sign,-.38,-.96))
    D[hand]=affine(R,h,target)

def poses(i,t):
    a=tau*t
    if i in (0,2,3):
        k=(t+(.0,.0,.38,.194)[i])*H.PERIOD
        p=H.pose_at(k)
        W=H.shift(v(0,-p['Root'][1,3],0))
        D={n:W@m for n,m in p.items()}
    else:D=H.standing(96*t)
    def orient(n,R):
        par,h,_=B[n]
        D[n]=affine(R,h,apply(D[par],h))
    if i in (0,2,3):
        h=B['Head'][1]
        D['Head']=affine(fz(.044*cos(a))@fx(-.039+.015*sin(2*a)),h,apply(D['Neck'],h))
    if i==0:
        orient('UpperArm.L',fy(.080)@fx(-.061*sin(a)))
        orient('Forearm.L',fy(.051)@fx(-.083*sin(a)))
        orient('Hand.L',fx(-.031*sin(a)))
    if i==1:
        orient('Head',fz(-.169+.043*sin(a))@fx(-.33+.031*cos(a)))
        reach(D,'.R',v(.073,.310,1.263+.009*sin(a)),v(.263,.073,.747),fx(2.58)@fz(-.61))
    if i==2:
        # Keep the shaft vertical while the gait solver shifts weight between feet.
        h=v(.190+.012*sin(a),.183+.006*cos(a),1.123+.022*sin(2*a))
        reach(D,'.R',h,v(.267,.072,.746),np.eye(3))
    if i==4:
        D['Pelvis']=affine(fx(.047),B['Pelvis'][1],v(0.,0.,.552))
        orient('Lumbar',fx(.093))
        orient('Chest',fx(.07+.009*sin(a)))
        orient('Neck',fx(-.057))
        orient('Head',fz(.054*sin(a))@fx(-.01+.022*cos(a)))
        for s,end in SIDES:
            orient('Clavicle'+end,D['Chest'][:3,:3])
            p=v(.170,.465,.985) if s>0 else v(-.144,.478,.989)
            reach(D,end,p,v(.277*s,.073,.754),fx(1.365)@fz(-.082*s))
            ankle=v(.121*s,.627 if s>0 else .594,.307 if s>0 else .299)
            aim(D,'Thigh'+end,'Shin'+end,'Foot'+end,ankle,v(.12*s,.36,1.))
            D['Ball'+end]=D['Foot'+end]
    return D

def posed_frame(i,k,frames):
    p={n:m.copy() for n,m in poses(i,k/(frames-1.)).items()};scale=CAST[i][3]
    for n,d in p.items():
        if n in B:d[:3,3]*=scale
    return p

def _new_rig(i,coll,framecount):
    import bpy
    from mathutils import Matrix
    name,tag,action_name,scale,width=CAST[i]
    label=lambda s:tag+'_'+s.replace('.','')
    data=bpy.data.armatures.new(tag+'_Bones')
    rig=bpy.data.objects.new(name,data);coll.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(par,h,t) in B.items():
        b=data.edit_bones.new(label(n));b.head=tuple(h*scale);b.tail=tuple(t*scale)
        if par:b.parent=data.edit_bones[label(par)]
        b.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type='STICK'
    refs={k:data.bones[label(k)].matrix_local.copy() for k in B}
    inv={n:m.inverted() for n,m in refs.items()}
    action=bpy.data.actions.new(action_name)
    rig.animation_data_create().action=action
    prev={}
    for frame in range(framecount):
        D={n:Matrix(m.tolist()) for n,m in posed_frame(i,frame,framecount).items() if n in B}
        for n,(par,h,t) in B.items():
            pb=rig.pose.bones[label(n)];pb.rotation_mode='QUATERNION'
            m=inv[n]@(D[par].inverted()@D[n] if par else D[n])@refs[n]
            loc,q,_=m.decompose()
            if n in prev:q.make_compatible(prev[n])
            prev[n]=q.copy();pb.rotation_quaternion=q
            pb.keyframe_insert('rotation_quaternion',frame=frame+1,group=n)
            if n=='Pelvis' or n.startswith('Ball'):
                pb.location=loc;pb.keyframe_insert('location',frame=frame+1,group=n)
            else:pb.location=(0.,0.,0.)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    rig['asset']=name;rig['clip']=action_name;rig['loop_frames']=framecount-1
    rig['forward']='+Y';rig['up']='+Z'
    rig['step_distance_m']=1.4*scale if i in (0,2,3) else 0.
    return rig,label

def assemble_actor(i,coll,palette):
    import bpy
    f=(31,97,35,33,97)[i]
    rig,label=_new_rig(i,coll,f)
    G=body(i)
    scale=CAST[i][3]
    G.v=[p*scale for p in G.v]
    G.w=[tuple((label(k),v) for k,v in row) for row in G.w]
    ob=H._attach(G,rig,coll,'Cast',False)
    H._finish_web(ob,list(dict.fromkeys(G.tags)),palette)
    return rig,ob

def build(out):
    import bpy
    out.mkdir(exist_ok=True,parents=True)
    temp=out/'.runtime';temp.mkdir(exist_ok=True)
    tempfile.tempdir=str(temp)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC';scene.render.fps=24;scene.render.fps_base=1.
    scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.name='Central | Commuters';scene.frame_start=1;scene.frame_end=97
    H.MATERIALS.update(PAL)
    palette=H._web_palette(PAL,'Commuters')
    collections=[]
    records=[]
    for i,(name,prefix,clip,scale,_) in enumerate(CAST):
        c=bpy.data.collections.new(name);collections.append(c);scene.collection.children.link(c)
        rig,ob=assemble_actor(i,c,palette)
        ob.data.calc_loop_triangles()
        print('CAST',name,len(ob.data.loop_triangles),'triangles',flush=True)
        deps=bpy.context.evaluated_depsgraph_get()
        heights=[];floors=[]
        for f in range(1,rig['loop_frames']+2,4):
            scene.frame_set(f)
            mesh=ob.evaluated_get(deps).data
            p=np.empty(3*len(mesh.vertices),dtype=np.float32)
            mesh.vertices.foreach_get('co',p)
            assert np.isfinite(p).all()
            heights.append(float(p[2::3].max()));floors.append(float(p[2::3].min()))
        row=dict(name=name,clip=clip,vertices=len(ob.data.vertices),triangles=len(ob.data.loop_triangles),
                 max_height_m=max(heights),min_z_m=min(floors),max_support_gap_m=max(floors),
                 loop_seconds=rig['loop_frames']/24.,travel_per_loop_m=rig['step_distance_m'],
                 bones=len(rig.data.bones),prefix=prefix+'_')
        if i==4:row.update(hip_blender=[0,0,.552],left_grip_blender=[-.144,.478,.989],
                         right_grip_blender=[.170,.465,.985],hip_three=[0,.552,0],cab_rot_z_deg=-90,
                         cab_translation_blender=[-.144,-.401,0.])
        records.append(row)
    scene.frame_set(1)
    bpy.context.view_layer.update()
    glb=out/'Crowd_web.glb';blend=out/'Crowd.blend'
    bpy.ops.export_scene.gltf(filepath=str(glb),check_existing=False,export_format='GLB',
        export_materials='EXPORT',export_texcoords=True,export_normals=True,export_tangents=False,
        export_animations=True,export_animation_mode='ACTIONS',export_merge_animation='ACTION',
        export_anim_single_armature=False,export_force_sampling=True,export_frame_range=False,
        export_anim_slide_to_zero=True,export_frame_step=1,export_skins=True,export_apply=False,
        export_morph=False,export_yup=True,export_extras=True)
    H._rest_at_first_key(glb)
    # A lineup preview made from collection instances keeps the real collections
    # at origin. Append or instance a collection by name in another scene.
    for i,c in enumerate(collections):
        scene.collection.children.unlink(c)
        ref=bpy.data.objects.new('Preview_'+CAST[i][1],None)
        ref.instance_type='COLLECTION';ref.instance_collection=c
        ref.location=((i-2)*1.54,0.,0.)
        scene.collection.objects.link(ref)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                from mathutils import Vector
                sp=area.spaces.active;sp.shading.type='SOLID';sp.overlay.show_overlays=False
                sp.shading.color_type='TEXTURE'
                sp.region_3d.view_location=Vector((0.,0.,1.))
                sp.region_3d.view_distance=8.15
                sp.region_3d.view_rotation=Vector((0.,-1.5,-.205)).to_track_quat('-Z','Y')
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,check_existing=False)
    report=dict(forward_blender='+Y',up_blender='+Z',forward_three='-Z',up_three='+Y',actors=records,
                glb=H._manifest(glb),bytes={p.name:p.stat().st_size for p in (blend,glb)})
    (out/'Crowd_qa.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps(report['glb']),flush=True)
if __name__=='__main__':
    output=Path(sys.argv[sys.argv.index('--out')+1]).resolve() if '--out' in sys.argv else HERE
    build(output)
