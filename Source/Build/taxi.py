from studio import *
from piers import cjk
# X forward. Right hand drive. All lengths in metres.
R=.311; ax1=1.339;ax2=-1.34
profile=[(-2.306,.693,.765),(-2.288,.737,.831),(-2.195,.801,.883),(-1.67,.844,.904),(-1.36,.848,.922),(-1.18,.847,.947),(-.64,.842,.94),(.18,.84,.926),(.955,.838,.903),(1.32,.845,.87),(1.74,.838,.826),(2.185,.798,.771),(2.29,.742,.72)]
def interp(x,segment=profile):
    if x<=segment[0][0]:return segment[0][1:]
    for a,b in zip(segment,segment[1:]):
        if x<=b[0]:
            t=(x-a[0])/(b[0]-a[0]);return [u*(1-t)+t*v for u,v in zip(a[1:],b[1:])]
    return segment[-1][1:]
def road(x):return interp(x)[1]
def width(x,z):
    b,h=interp(x)
    return b + interp(z,[(0,-.105),(.164,-.072),(.215,-.034),(.286,-.013),(.441,-.003),(.64,.002),(h-.058,-.003),(h-.019,-.018),(h,-.047)])[0]
def bottom(x):
    u=min(abs(x-ax1),abs(x-ax2))
    if u<=.35:return .332+sqrt(max(.35**2-u*u,0))
    if u<.376:return .332-(u-.35)*4.8
    return .191+max(0,abs(x)-1.79)*.128
def patch(m,rows,k,wrap=False,smooth=True):
    w=len(rows[0]);faces=[]
    for j in range(len(rows)-1):
        for i in range(w if wrap else w-1):
            a=j*w+i;b=j*w+(i+1)%w;faces.append((a,b,b+w,a+w))
    m.add([v for a in rows for v in a],faces,k,smooth)
def skin(m,sign,x1,x2,top,bot,fill='Red'):
    cuts=[x1,x2]+[p[0] for p in profile if x1<p[0]<x2]
    for base in [ax1,ax2]:
        cuts+=[base+.35*cos(t*pi/34) for t in range(35) if x1<base+.35*cos(t*pi/34)<x2]
        cuts+=[base+j for j in [-.376,.376] if x1<base+j<x2]
    xs=sorted(set(round(x,6) for x in cuts+[x1+(x2-x1)*i/18 for i in range(19)]))
    def points(x):
        l=bot(x);h=top(x)
        pts=[l,l+.015,l+(h-l)*.31,l+(h-l)*.61,h-.061,h-.025,h]
        a=[(x,sign*width(x,z),z) for z in pts]
        return a+[(x,sign*(width(x,h)-.043),h-.01),(x,sign*(width(x,l)-.043),l+.008)]
    rows=[points(x) for x in xs];patch(m,rows,fill,True)
    for j in [0,-1]:m.add(rows[j],[range(len(rows[j]))],fill)
def tire(x,y,sign,label,r=R,half=.095):
    m=Mesh(label);Y=y;z=r
    def surf(rad,p,k):
        m.tube((x,y+sign*p,z),(x,y+sign*(p+.008),z),r*rad,k,44)
    def ring(rad,p,th,k):
        m.ring((x,y+sign*p,z),(0,1,0),r*rad,th,k,56,8)
    rows=[]
    for a in range(65):
        t=tau*a/64
        prof=[(-1,.587),(-1.01,.788),(-.98,.863),(-.87,.948),(-.74,.989),(-.58,1),(.58,1),(.74,.989),(.87,.948),(.98,.863),(1.02,.78),(.945,.56),(-.83,.54)]
        rows.append([(x+d*r*cos(t),y+sign*b*half,z+d*r*sin(t)) for b,d in prof])
    patch(m,rows,'Rubber',True)
    for f in [-.5,-.18,.18,.5]:ring(.993,f*half,.0031,'Black')
    for a in range(48):
        t=tau*a/48
        for s in [-1,1]:
            m.box((x+r*.985*cos(t),y+half*.615*s,z+r*.985*sin(t)),(.008,.7*half,.008),'Tread',(0,-t,.11*s))
    m.tube((x,y-.071,z),(x,y+.071,z),r*.572,'Graphite',40)
    surf(.5,half*.78,'Seal');surf(.364,half*.818,'Steel')
    ring(.598,half*.947,.009,'Chrome');ring(.63,half*.956,.007,'Seal');ring(.82,half*1.006,.002,'Tread')
    for i in range(6):
        t=tau*i/6+.05;q=r*.393
        m.box((x+q*cos(t),y+sign*(half*.938),z+q*sin(t)),(r*.379,.023,.088),'Silver',(0,-t,0))
        a=t+pi/6;b=r*.185
        m.tube((x+b*cos(a),y+sign*half,z+b*sin(a)),(x+b*cos(a),y+sign*(half+.012),z+b*sin(a)),.0115,'Chrome',6)
    surf(.236,half*.944,'Rim');surf(.114,half*1.027,'Chrome')
    ring(.514,half*.924,.014,'Silver');ring(.566,half*.925,.009,'Rim')
    return m.finish(0,pivot=(x,y,r))
def label3(name,word,pos,height,k,yaw=0,typ=None,thick=.001):
    return text3(name,word,pos,height,k,(pi*.5,0,yaw),typ,thick)
def build():
    clean()
    pal['Red']=('ba0711',.184,.31);pal['RedLight']=('980412',.136,.26)
    pal['Clear']=('66888e',.12,.13);pal['PaintedSilver']=('adbbbd',.225,.58)
    body=Mesh('Coachwork');edge=Mesh('Body_Mouldings');pillars=Mesh('Silver_Roof_Pillars');trim=Mesh('Window_Seals')
    glass=Mesh('Cabin_Glazing');dash=Mesh('Right_Hand_Drive');cush=Mesh('Seat_Leather')
    f=Mesh('Front_Grille');l=Mesh('Dual_Lamps');c=Mesh('Taxi_Sign');base=Mesh('Undertray')
    body.box((0,0,.191),(3.93,1.38,.093),'Graphite')
    base.box((-.04,0,.283),(2.32,1.51,.104),'Seal')
    for x in [ax1,ax2]:
        base.tube((x,-.696,.304),(x,.696,.304),.052,'Black')
    base.tube((-2.29,-.535,.193),(-1.44,-.535,.193),.033,'Steel');base.tube((-2.292,-.535,.193),(-2.27,-.535,.193),.026,'Black')
    for sign in (-1,1):
        for a,b in [(-2.306,-1.034),(.916,2.29)]:skin(body,sign,a,b,road,bottom)
        for x in (ax1,ax2):
            lip=[(x+.352*cos(i*pi/36),sign*(width(x,.512)+.002),.332+.352*sin(i*pi/36)) for i in range(37)]
            edge.path(lip,.009,'RedDark',8)
            patch(base,[[(xx,y,z),(xx,y-sign*.26,z-.004)] for xx,y,z in lip],'Black')
        for cx in [-1.91,1.907]:
            edge.box((cx,sign*.815,.437),(.394,.014,.024),'RedDark')
        edge.box((-.006,sign*.793,.189),(1.94,.07,.047),'Red')
        for xx in [-1.704,1.007]:base.box((xx,sign*.715,.192),(.017,.21,.196),'Rubber',(0,-.06,0))
        for x in [-.099]:
            pillars.box((x,sign*.754,1.177),(.104,.066,.558),'PaintedSilver',(sign*.172,-.041,0))
        # A and C pillars are closed swept sections
        for a,b,r in [((.958,sign*.782,.892),(.39,sign*.672,1.448),.048),((-1.4,sign*.773,.92),(-.946,sign*.674,1.461),.073)]:
            pillars.tube(a,b,r,'PaintedSilver',16,r*.86)
        panel=[(-1.432,sign*.779,.923),(-1.054,sign*.779,.938),(-.755,sign*.676,1.451),(-.987,sign*.676,1.448)]
        pillars.add(panel,[(0,1,2,3)],'PaintedSilver')
        pillars.path([(-1.43,sign*.776,.931),(-1.058,sign*.78,.948),(-.099,sign*.795,.928),(.981,sign*.774,.898)],.014,'Chrome',10)
        trim.path([(-1.23,sign*.719,1.223),(-1.052,sign*.674,1.424),(-.935,sign*.669,1.47),(-.38,sign*.663,1.497),(.327,sign*.675,1.472),(.443,sign*.691,1.411)],.023,'PaintedSilver',10)
    # Bonnet, boot and domed silver roof
    for x1,x2 in [(-2.306,-1.38),(.946,2.29)]:
        rows=[]
        for j in range(30):
            x=x1+j*(x2-x1)/29;h=road(x);w=width(x,h)
            rows.append([(x,t*w,h+.025*(1-t*t)+.007*exp(-((abs(t)-.78)*27)**2)) for t in [(i-12)/12 for i in range(25)]])
        patch(body,rows,'Red')
        for i in (2,22):edge.path([row[i] for row in rows],.0033,'RedDark',6)
    rows=[]
    for j in range(21):
        t=j/20;x=-1.013+1.458*t;w=.671-.016*(2*t-1)**4
        rows.append([(x,q*w,1.473-.033*(2*t-1)**4+.041*(1-q*q)) for q in [i/12 for i in range(-12,13)]])
    patch(pillars,rows,'PaintedSilver')
    for i in (0,20):trim.path(rows[i],.018,'PaintedSilver')
    for i in (0,24):trim.path([r[i] for r in rows],.019,'PaintedSilver')
    for x0,x1,z0,z1,sign in [(.988,.406,.91,1.443,1),(-1.419,-.974,.95,1.447,-1)]:
        rows=[]
        for j in range(13):
            t=j/12;x=x0+(x1-x0)*t;w=(.759-.097*t)
            rows.append([(x+sign*.061*(1-q*q),w*q,z0+(z1-z0)*t+.026*(1-q*q)) for q in [i/13 for i in range(-13,14)]])
        patch(glass,rows,'Clear')
        for i in [0,12]:trim.path(rows[i],.017,'Seal')
        for i in (0,26):trim.path([r[i] for r in rows],.014,'Seal')
        if sign<0:
            for j in range(2,11):trim.path(rows[j],.0012,'Copper',6)
        else:
            for a in [-.692,-.021]:
                trim.tube((1.028,a,.946),(.987,a+.367,.997),.007,'Graphite',8)
                trim.tube((.996,a+.108,.98),(.99,a+.61,1.012),.0082,'Black',8)
    # Clear the side apertures through the frame when a door swings
    doors={};children=[];typ=cjk()
    for s in [-1,1]:
        edge.box((-.021,s*.782,.201),(2.074,.054,.064),'RedDark')
        for rear in (True,False):
            x1,x2=(-1.024,-.128) if rear else (-.116,.909)
            prefix='Door_'+('R' if rear else 'F')+('L' if s>0 else 'R')
            m=Mesh(prefix);seal=Mesh(prefix+'_Trim');seal0=Mesh(prefix+'_Glass')
            skin(m,s,x1,x2,road,bottom)
            # Upholstered door back
            zl=.62 if rear else .594
            seal.box(((x1+x2)/2,s*.773,zl),(x2-x1-.034,.036,.559),'Fabric')
            seal.box(((x1+x2)/2,s*.737,.576),(.323,.071,.058),'Graphite')
            seal.box(((x1+x2)/2+.083,s*.718,.702),(.108,.031,.034),'Silver')
            seq=([(x1,.952),(-.872,1.31),(-.8,1.4),(-.691,1.441),(-.153,1.451),(x2,.94)] if rear else [(x1,.942),(-.12,1.451),(.318,1.442),(.403,1.402),(.904,.92)])
            def p3(u,z,dy=0):return (u,s*(.796-.209*(z-.92)+dy),z)
            pg=[p3(x,z) for x,z in seq]
            seal0.add(pg,[list(range(len(pg)))],'Clear')
            seal.path([p3(x,z,.001) for x,z in seq],.014,'Seal',8,True)
            seal.path([p3(x,z,.008) for x,z in seq[1:-1]],.011,'Chrome',8)
            seal.rail(p3(x1,.931),p3(x2,road(x2)+.008),.039,.041,'Seal')
            if rear:
                seal.tube(p3(-.82,.95),p3(-.767,1.403),.012,'Seal')
            for u in [x1+.012,x2-.012]:
                seal.path([(u,s*(width(u,z)+.001),z) for z in [bottom(u)+.012,.499,.738,road(u)-.016]],.003,'RedDark',6)
            seal.box(((x1+x2)/2,s*.845,.43),(x2-x1-.012,.029,.066),'Black')
            seal.box(((x1+x2)/2,s*.861,.46),(x2-x1-.012,.005,.006),'Steel')
            xx=x1+.159
            seal.box((xx,s*.845,.797),(.168,.016,.064),'Silver')
            seal.box((xx,s*.853,.79),(.133,.014,.041),'Black')
            seal.box((xx,s*.868,.806),(.129,.022,.023),'Chrome')
            if not rear:
                seal.tube((.813,s*.774,.944),(.741,s*.936,1.001),.023,'Black',10)
                seal.ell((.741,s*.95,1.028),(.066,.104,.07),'Black')
                seal.ell((.689,s*.952,1.029),(.014,.089,.057),'Steel')
            pivot=(x2,s*.806,.748)
            parent=m.finish(.004,pivot=pivot);doors[prefix]=parent
            children+=[(seal.finish(.0031),parent),(seal0.finish(),parent)]
            if rear:
                ysign=s*.853
                if typ:children.append((label3('TaxiHK','的士',(-.466,ysign,.737),.239,'Pearl',pi if s>0 else 0,typ),parent))
                children.append((label3('TaxiType','TAXI',(-.466,ysign,.587),.139,'Pearl',pi if s>0 else 0),parent))
    bump=Mesh('Wrap_Bumpers')
    # Bumper bars, enclosed ends, radiator and lighting details
    for s in [-1,1]:
        fg=s==1
        body.box((s*2.203,0,.477),(.167,1.502,.459 if fg else .557),'Red')
        # Real swept bumper volume with radius transitions at the quarter panels
        prof=[(-.825,1.993),(-.831,2.105),(-.823,2.182),(-.803,2.246),(-.762,2.293),(-.71,2.319),(-.581,2.335),(-.313,2.344),(0,2.347),(.313,2.344),(.581,2.335),(.71,2.319),(.762,2.293),(.803,2.246),(.823,2.182),(.831,2.105),(.825,1.993)]
        edges=[]
        for j,(y,x) in enumerate(prof):
            a,b=prof[max(0,j-1)];c1,d=prof[min(len(prof)-1,j+1)]
            normal=V((c1-a,b-d)).normalized()
            edges.append([(s*(x+normal.x*dx),y+normal.y*dx,z) for dx,z in [(-.037,.266),(-.017,.267),(-.004,.281),(.0,.314),(.0,.374),(-.006,.388),(-.001,.401),(-.002,.421),(-.014,.434),(-.034,.443),(-.129,.43),(-.12,.275)]])
        patch(bump,edges,'Seal',True)
        for side in (0,-1):bump.add(edges[side],[range(len(edges[0]))],'Seal')
        bump.path([r[6] for r in edges],.0051,'Graphite',8)
        body.box((s*2.192,0,.244),(.197,1.489,.132),'Red')
        xplate=s*(2.349 if fg else 2.312)
        zplate=.326 if fg else .582
        f.box((xplate,0,zplate),(.02,.329,.197),'Graphite')
        f.box((xplate+s*.011,0,zplate),(.006,.313,.187),'Pearl' if fg else 'Yellow')
        for zz,t in [(.041,'HK'),(-.042,'0729')]:
            label3('Plate_Inscription',t,(xplate+s*.016,0,zplate+zz),.087 if zz>0 else .093,'Black',s*pi*.5)
        for dy in [-.134,.134]:
            f.tube((xplate,dy,zplate+.065),(xplate+.019*s,dy,zplate+.065),.006,'Steel',10)
    f.box((2.292,0,.592),(.046,.858,.286),'Rim')
    f.box((2.319,0,.59),(.015,.825,.246),'Black')
    for j in range(10):f.box((2.329,0,.487+j*.0224),(.01,.811,.009),'Graphite')
    f.box((2.326,0,.718),(.023,.88,.027),'Chrome')
    f.box((2.301,0,.24),(.022,.967,.069),'Black')
    f.box((-2.309,0,.714),(.025,.39,.041),'Chrome')
    f.box((-2.292,0,.787),(.016,1.26,.01),'RedDark')
    f.ring((2.337,0,.595),(1,0,0),.049,.007,'Rim')
    f.tube((2.335,0,.557),(2.335,0,.633),.005,'Silver',8)
    for sy in [-1,1]:
        f.box((2.267,sy*.585,.596),(.118,.318,.248),'Graphite',(0,0,-sy*.104))
        f.box((2.313,sy*.584,.597),(.044,.286,.219),'Silver',(0,0,-sy*.106))
        f.box((2.293,sy*.749,.597),(.049,.081,.215),'Amber',(0,0,-sy*.268))
        for j in range(2):
            q=sy*(.518+j*.136)
            l.ell((2.328,q,.6),(.019,.065,.088),'Enamel',20,10)
            l.ring((2.334,q,.6),(1,0,0),.058,.004,'Chrome')
        for j in range(15):l.box((2.351,sy*(.46+j*.017),.598),(.004,.0015,.195),'Steel')
        f.box((2.302,sy*.61,.24),(.02,.18,.061),'Amber')
        f.box((-2.273,sy*.642,.615),(.119,.245,.354),'Black',(0,0,sy*.19))
        for z,h,k in [(.532,.16,'RedLight'),(.665,.083,'Silver'),(.743,.07,'Amber')]:
            l.box((-2.316,sy*.64,z),(.042,.229,h*.957),k,(0,0,sy*.195))
        for j in range(9):l.box((-2.337,sy*.64,.466+j*.034),(.003,.208,.0025),'RedDark',(0,0,sy*.195))
        f.box((-2.223,sy*.788,.628),(.157,.035,.266),'RedDark')
        f.box((-2.225,sy*.806,.709),(.115,.009,.07),'Amber')
    l.tube((-1.564,.546,.918),(-1.564,.546,.973),.032,'Seal',18,.017)
    l.tube((-1.564,.546,.97),(-1.634,.546,1.366),.006,'Black',10,.003)
    # A recessed boot panel and moulded body-colour lower valance.
    body.box((-2.279,0,.787),(.044,1.094,.046),'Red')
    f.box((-2.308,0,.798),(.012,1.015,.009),'RedDark')
    for s in [-1,1]:
        l.box((-2.321,.635*s,.808),(.048,.214,.013),'RedDark',(0,0,s*.16))
        f.box((-2.279,.772*s,.478),(.126,.044,.083),'RedDark')
        edge.path([(-2.172,.801*s,.472),(-2.11,.808*s,.475),(-2.021,.826*s,.479),(-1.95,.828*s,.48)],.0043,'Chrome',6)
    # Roof light is lit, with legible rear and front markings
    c.box((-.278,0,1.534),(.242,.44,.032),'Black')
    c.box((-.278,0,1.607),(.211,.401,.137),'LED')
    for side in [-1,1]:label3('Taxi_Light','TAXI',(-.278+side*.107,0,1.6),.123,'Red',side*pi*.5)
    dash.box((.67,0,.758),(.46,1.528,.256),'Graphite')
    dash.box((.81,0,.873),(.349,1.51,.081),'Seal')
    dash.box((.404,.02,.738),(.151,.37,.21),'Black')
    dash.box((.343,.02,.751),(.057,.304,.142),'Screen')
    dash.box((.556,.1,.955),(.119,.226,.103),'Black')
    dash.box((.494,.1,.96),(.018,.202,.073),'Panel')
    dash.tube((.544,-.41,.717),(.269,-.41,.885),.035,'Black')
    dash.ring((.257,-.41,.888),(-.82,0,.56),.174,.0178,'Seal',40,12)
    dash.box((.26,-.41,.887),(.061,.161,.109),'Graphite',(0,.513,0))
    dash.tube((.253,-.571,.885),(.253,-.245,.885),.0148,'Black',12)
    for y in (-.398,.398):
        cush.box((-.119,y,.432),(.489,.502,.157),'Fabric')
        cush.box((-.369,y,.766),(.142,.485,.627),'Fabric',(0,-.12,0))
        cush.box((-.398,y,1.152),(.13,.29,.162),'Fabric',(0,-.12,0))
        for dy in [-.099,.099]:dash.cyl(-.405,y+dy,1.072,.008,.119,'Chrome')
        cush.box((-1.195,y,1.106),(.115,.29,.161),'Felt')
    cush.box((-.884,0,.472),(.474,1.411,.15),'Felt')
    cush.box((-1.17,0,.786),(.16,1.39,.583),'Felt',(0,-.15,0))
    for m,w in [(bump,0),(body,.008),(edge,.005),(pillars,.008),(trim,0),(glass,0),(f,.005),(l,0),(c,.011),(base,.012),(cush,.037),(dash,.009)]:
        m.finish(w)
    wheels={}
    for x,ax in [(ax1,'F'),(ax2,'R')]:
        for sign,side in [(-1,'R'),(1,'L')]:
            label='Wheel_'+ax+side
            wheels[label]=tire(x,sign*.733,sign,label)
    bpy.context.view_layer.update()
    for ob,parent in children:
        world=ob.matrix_world.copy();ob.parent=parent;ob.matrix_world=world
    bpy.context.view_layer.update()
    return wheels,doors

def rig_car(mapping,bodyName='Coachwork'):
    bpy.context.view_layer.update();obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    pivot={k:ob.matrix_world.translation.copy() for k,ob in mapping.items()}
    for ob in obs:
        parent=ob
        while parent.parent:parent=parent.parent
        name=parent.name if parent.name in pivot else 'Root'
        matrix=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=matrix
        g=ob.vertex_groups.new(name=name);g.add(list(range(len(ob.data.vertices))),1,'REPLACE')
        ob.select_set(True)
    main=bpy.data.objects[bodyName];bpy.context.view_layer.objects.active=main
    bpy.ops.object.join()
    main.name='HKI_VehicleSkin'
    data=bpy.data.armatures.new('Vehicle');obj=bpy.data.objects.new('Armature',data);bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    parent=None
    for k,v in [('Root',V((0,0,0))),*pivot.items()]:
        b=data.edit_bones.new(k);b.head=v;b.tail=v+V((.151,0,0));b.align_roll(V((0,0,1)))
        if parent:b.parent=parent
        else:parent=b
    bpy.ops.object.mode_set(mode='OBJECT');main.parent=obj
    mod=main.modifiers.new('RigidSkin','ARMATURE');mod.object=obj
    return {k:[round(i,5) for i in v] for k,v in pivot.items()}
def produce():
    try:
        import subprocess
        subprocess.run(['curl','--retry','1','-fLsS','--max-time','22','-o','/tmp/HKFont.otf','https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/OTF/TraditionalChineseHK/NotoSansCJKhk-Medium.otf'],check=True)
    except:pass
    wheels,doors=build()
    id='SM_HK_UrbanTaxi'
    inf={'wheel_radius_m':R,'wheelbase_m':ax1-ax2,'track_m':1.466,'axis_source':'+X forward, Z up; driver at -Y','hinges':list(doors.keys())}
    export('Transport',id,'市区红的 · 可拆分','Right-hand-drive four-door saloon, independent wheel and door origins. Body and hardware reconstructed with photographs as visual guides.',extras=inf)
    render(id,(-6.91,5.48,2.086),(0,0,.78),55,1176,1.83,env='motor',samples=11)
    render(id+'_Front',(6.22,-4.556,2.09),(0,0,.76),49,1090,1.74,env='motor',samples=11)
    inf['bones_m']=rig_car({**wheels,**doors})
    export('Transport','SK_HK_UrbanTaxi','市区红的 · 车体骨架','Root, four wheels and four independent door hinge bones. Rigid skinning. Configure vehicle movement in the target engine.',rig=True,extras=inf)
    # Inspect the rig from a third view, keeping the exported bind pose untouched.
    obj=bpy.data.objects['Armature']
    for k,a in [('Door_RL',-55),('Door_FR',53),('Wheel_FL',19),('Wheel_FR',21)]:
        bone=obj.pose.bones[k];p=bone.head.copy();bone.matrix=Mat.Translation(p)@Mat.Rotation(radians(a),4,'Z')@Mat.Translation(-p)@bone.matrix
    bpy.context.view_layer.update()
    render('SK_HK_UrbanTaxi_Open',(2.827,7.01,2.771),(-.18,0,.674),46,1104,1.72,env='motor',samples=10,inspect=turntable)
def turntable(scene,cam):
    import shutil,subprocess,sys
    exe=shutil.which('ffmpeg')
    if not exe:
        subprocess.run([sys.executable,'-m','pip','install','--quiet','imageio-ffmpeg==0.6.0'],check=True)
        import imageio_ffmpeg
        exe=imageio_ffmpeg.get_ffmpeg_exe()
    obj=bpy.data.objects['Armature']
    scene.cycles.samples=3;scene.render.resolution_x=624;scene.render.resolution_y=352
    scene.render.image_settings.file_format='PNG'
    cam.data.lens=47
    folder=Path('/tmp/doorcheck');folder.mkdir(exist_ok=True)
    for j in range(32):
        t=tau*j/32
        a=1.56-1.043*cos(t)
        cam.location=(8*cos(a),8*sin(a),2.03+.56*sin(t+.31))
        cam.rotation_euler=(V((0,0,.767))-cam.location).to_track_quat('-Z','Y').to_euler()
        amt=sin(t/2)**4
        for k,u in [('Door_RL',-63*amt),('Door_FR',0),('Wheel_FL',23*sin(t)),('Wheel_FR',21*sin(t))]:
            bone=obj.pose.bones[k];q=bone.bone.head_local
            bone.matrix=Mat.Translation(q)@Mat.Rotation(radians(u),4,'Z')@Mat.Translation(-q)@bone.bone.matrix_local
        bpy.context.view_layer.update()
        scene.render.filepath=str(folder/f'{j:03d}.png')
        bpy.ops.render.render(write_still=True)
    subprocess.run([exe,'-loglevel','warning','-framerate','9','-i',str(folder/'%03d.png'),'-filter_complex','[0:v]split[i][q];[q]palettegen=stats_mode=diff[p];[i][p]paletteuse=dither=bayer:bayer_scale=3','-loop','0','-y',str(OUT/'Previews/SK_HK_UrbanTaxi_Hinge.gif')],check=True)

