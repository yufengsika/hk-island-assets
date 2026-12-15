"""Close-up props for a wet crossing. Coordinates paired with the hand and ticket rigs in acting."""
from stage import *
from PIL import Image, ImageDraw, ImageFont
pal.update({
 'Patina':('14544e',.32,.31),'Indigo':('173948',.34,.27),'Bakelite':('112326',.34,.13),
 'Edges':('a2aaa7',.24,.85),'Nickel':('d4cfb8',.213,.83),'Weathered':('7d827e',.411,.66),
 'SeaFilm':('0c3137',.27,.08),'EnamelBlue':('1a4458',.282,.24),'Ivory':('dbc9a4',.5,.13),
 'PaperGold':('f4bf6b',.287,.24),'Reveal':('09171b',.56,.08),'LampJade':('47ffc0',.16,.04),
 'GreenRound':('0c3934',.24,.63),'LampWarm':('ff9b39',.16,.04),'Tar':('3b4749',.52,.15),
 'Pitch':('0b1a1b',.6,.06),'DeckPlank':('684731',.52,.04),'Rope':('b08e63',.79,.01),
 'Reader':('23403b',.25,.22),'GlowGate':('dfffdc',.23,.02),'Lines':('e5ecd9',.29,.14)
})
def coating(name,scale,depth,stretch=(1,1,1),weight=.42):
    m=material(name)
    t=m.node_tree;n=t.nodes;l=t.links
    p=n.get('Principled BSDF')
    g=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath')
    v.operation='MULTIPLY';v.inputs[1].default_value=stretch
    l.new(g.outputs['Object'],v.inputs[0])
    nt=n.new('ShaderNodeTexNoise');l.new(v.outputs[0],nt.inputs[0])
    nt.inputs['Scale'].default_value=scale;nt.inputs['Detail'].default_value=2.2
    b=n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value=weight;b.inputs['Distance'].default_value=depth
    l.new(nt.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    mapper=n.new('ShaderNodeMapRange')
    r=pal[name][1];mapper.inputs[3].default_value=r*.43;mapper.inputs[4].default_value=min(.99,r*1.74)
    l.new(nt.outputs[0],mapper.inputs[0]);l.new(mapper.outputs[0],p.inputs['Roughness'])
    return m
def surfaces():
    for m in ('Nickel','Edges','Steel','Weathered','Rim','Aluminium'):
        coating(m,169,.000055,(.089,1.,3.1),.62)
    for m in ('Indigo','Patina','GreenRound','Bakelite','Pearl','EnamelBlue','Ivory','Tile','TileLight','Reader','Panel'):
        coating(m,457,.000055)
    coating('DeckPlank',38.,.00037,(.067,2.8,1.3),.31)
    for name,col in [('LampJade','86fddb'),('LampWarm','ffc85a')]:
        p=material(name).node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value=(*rgb(col),1)
        p.inputs['Emission Strength'].default_value=1.74
def focus(s,program,stop=4.4):
    camera(s,program)
    dof=s.camera.data.dof;dof.use_dof=True;dof.aperture_fstop=stop;dof.aperture_blades=7
    for f in range(1,73):
        e,t,_=program(f)
        dof.focus_distance=(V(e)-V(t)).length
        dof.keyframe_insert(data_path='focus_distance',frame=f)
    s.frame_set(1)
def icon_ink(ident,plane,pos,w,h,mat='Lines',size=.011):
    return text3(ident,plane,pos,size,mat,(pi/2,0,0),font=cjk(),depth=.00008)
def legend(state):
    # Purpose-built bilingual device graphics, measured independently from the buttons.
    w,h=1200,810
    im=Image.new('RGB',(w,h),'#0c262f');dr=ImageDraw.Draw(im)
    cn='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    en='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    def t(x,y,msg,size=39,col='#fff7df'):
        fa=ImageFont.truetype(cn if any(ord(c)>126 for c in msg) else en,size,index=0)
        dr.text((x,y),msg,font=fa,anchor='lm',fill=col)
    dr.rectangle((0,0,w,112),'#155353')
    # Hull and wake mark
    for j in range(2):
        dr.arc((44,72+10*j,119,87+10*j),7,173,'#ffdf9b',4)
    dr.polygon([(46,60),(125,60),(109,77),(58,77)],'#ffe4b1')
    dr.rectangle((63,38,108,54),'#ffecbf');dr.line((56,33,116,33),'#ffecbf',5)
    t(151,53,'中環碼頭',49);t(428,57,'CENTRAL   /   07',34,'#b5d5cc')
    t(924,57,'繁   |   EN',34,'#bde1d7')
    dr.rounded_rectangle((41,149,1159,458),radius=25,fill='#173b43')
    t(91,222,'中環',59);t(92,311,'CENTRAL',30,'#a4ccc4')
    dr.line((349,258,675,258),'#debe82',5);dr.polygon([(681,258),(650,246),(650,270)],'#f5cb8b')
    dr.ellipse((334,245,360,271),'#ecc68a')
    t(786,223,'尖沙咀',59);t(785,312,'TSIM SHA TSUI',30,'#a4ccc4')
    dr.line((89,358,1110,358),'#396271',2)
    t(92,403,'上層   •   單程',36);t(480,403,'Upper deck  /  Single',32,'#b2ced0')
    t(983,403,'×  1',42)
    if state==0:
        t(65,586,'成人',51);t(65,683,'ADULT',31,'#9ec2c0')
        dr.rounded_rectangle((592,516,1155,731),23,fill='#ddb26d')
        t(720,583,'確認',52,'#10272e');t(718,661,'CONFIRM',31,'#10272e')
        dr.line((985,622,1071,622),'#142b2e',7)
        dr.line((1043,594,1071,622,1043,650),'#142b2e',7)
    else:
        dr.rounded_rectangle((53,512,1145,734),23,fill='#14625e')
        dr.ellipse((123,567,233,677),outline='#b0efd4',width=5)
        dr.line((147,624,166,645,208,602),'#b0efd4',9)
        t(293,579,'請取票',58);t(298,666,'PLEASE TAKE YOUR TICKET',32,'#c3eae0')
        dr.line((1030,573,1030,678),'#ffeac9',8)
        dr.line((995,641,1030,678,1065,641),'#ffeac9',8)
    dr.line((0,806,1200,806),'#2a6262',7)
    p=Path('/tmp/kiosk_'+str(state)+'.png');im.save(p)
    return bpy.data.images.load(str(p),check_existing=True)
def terminal_face():
    x,y,z=.170,.578,1.368
    w,h=.372,.2511
    # Confirm button at (.25, .578, 1.292).
    rect=[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)]
    m=bpy.data.meshes.new('Capacitive LCD');m.from_pydata(rect,[],[(0,1,2,3)])
    uv=m.uv_layers.new()
    for i,pair in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=pair
    ob=bpy.data.objects.new('Passenger display',m);bpy.context.scene.collection.objects.link(ob)
    ma=bpy.data.materials.new('Route selector');ma.use_nodes=True
    n,l=ma.node_tree.nodes,ma.node_tree.links
    p=n.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.265;p.inputs['Metallic'].default_value=.147
    p.inputs['Emission Strength'].default_value=.82
    mix=n.new('ShaderNodeMixRGB')
    for j in range(2):
        layer=n.new('ShaderNodeTexImage');layer.image=legend(j)
        l.new(layer.outputs['Color'],mix.inputs[j+1])
    for i,v in [(1,0.),(16,0.),(19,1.),(72,1.)]:
        mix.inputs[0].default_value=v;mix.inputs[0].keyframe_insert(data_path='default_value',frame=i)
    l.new(mix.outputs[0],p.inputs['Base Color']);l.new(mix.outputs[0],p.inputs['Emission Color'])
    m.materials.append(ma)
def fastener(b,x,y,z,d=.004,rot=0):
    b.tube((x,y,z),(x,y-.00093,z),d,'Rim',20)
    for q in (0,pi/2):b.box((x,y-.001,z),(d*.93,.00028,d*.23),'Graphite',rot=(0,rot+q,0))
def machine(s):
    rig=acting.perform(5);terminal_face()
    b=Mesh('Ticket-machine hull')
    b.box((.16,.942,.831),(.702,.627,1.662),'Indigo')
    b.box((.16,.665,1.139),(.694,.140,.968),'Weathered')
    b.box((.16,.612,.377),(.681,.046,.557),'EnamelBlue')
    b.box((.16,.596,.166),(.687,.02,.132),'Nickel')
    b.box((.171,.603,1.365),(.459,.036,.336),'Bakelite')
    b.box((.171,.587,1.368),(.402,.014,.282),'Pitch')
    b.box((.162,.652,1.636),(.712,.285,.052),'Nickel')
    b.box((.162,.685,1.719),(.692,.136,.122),'Patina')
    b.box((.162,.553,1.610),(.484,.024,.007),'LED')
    b.box((.164,.649,1.762),(.694,.152,.012),'Nickel')
    for side in (-1,1):
        b.box((.16+.344*side,.60,1.147),(.024,.048,.933),'Edges')
        b.box((.16+.331*side,.589,1.147),(.011,.016,.929),'Seal')
    b.finish(.0072)
    m=Mesh('Ticket receiver')
    # The stock at rest and the feed path are both hidden behind the front slot.
    for z in (.956,1.032):m.box((.275,.590,z),(.197,.06,.067),'Nickel')
    for x in (.199,.351):m.box((x,.573,.994),(.046,.026,.011),'Nickel')
    m.box((.275,.587,.994),(.108,.005,.013),'Pitch')
    m.box((.275,.559,1.027),(.131,.0034,.0047),'LampJade')
    m.box((.276,.562,.942),(.084,.006,.015),'Bakelite')
    for j in range(3):
        m.box((.271+.006*j,.558,.94),(.003,.003,.011),'Ivory')
    # Contactless metal bezel and status lamps
    m.box((-.031,.584,1.024),(.167,.043,.193),'Edges')
    m.box((-.031,.558,1.024),(.135,.013,.152),'Bakelite')
    m.box((-.031,.550,1.082),(.087,.003,.0041),'LampWarm')
    for j in range(4):m.path([(-.049+.009*j+.005*cos(t*pi),.549,1.025+(.01+.004*j)*sin(t*pi)) for t in np.linspace(-.446,.446,19)],.0013,'Ivory',10)
    for x in (-.148,.466):
        for z in (.693, .932,1.105,1.564):fastener(m,x,.594,z,.0047,x+z)
    for x in (.204,.346):
        for z in (.938,1.049):fastener(m,x,.558,z,.0035,z)
    for j in range(24):
        for x in (-.121,.444):
            m.box((x,.592,.732+j*.0047),(.051,.017,.0023),'Reveal')
    for i in range(3):
        for j in range(9):m.tube((.414+i*.008,.598,1.299+j*.008),(.414+i*.008,.591,1.299+j*.008),.00194,'Reveal',8)
    m.finish(.00051)
    icon_ink('Stock','取票   /   TICKETS',(.275,.557,1.046),0,0,'Pitch',.012)
    icon_ink('Hop','自助售票     TICKETS',(.160,.615,1.708),0,0,'Lines',.053)
    icon_ink('Unit','07   /   B',(.16,.592,.72),0,0,'Indigo',.014)
    tint=light('LCD radiance','AREA',(.175,.551,1.312),.68,(.48,.921,1.),(.198,.10,1.307),.315)
    tint.data.use_shadow=False
    strip=light('Soffit','AREA',(.13,.532,1.587),1.04,(1.,.779,.457),(.186,.511,.991),.418)
    strip.data.shape='RECTANGLE';strip.data.size_y=.041;strip.data.use_shadow=False
    def cam(i):
        t=smooth(1,72,i);u=smooth(18,41,i);w=smooth(46,67,i)
        return (.646+.143*t,-.129+.383*u-.171*w,1.373-.25*u+.204*w),(.207+.067*u-.073*w,.55-.014*u-.196*w,1.335-.338*u+.151*w),51.+9.*u-5.*w
    focus(s,cam,5.3)
    return cam

def gate(s):
    rig=acting.perform(6)
    # Short fin barriers with a dark sapphire rubber leading edge. Reader on the right.
    for num,x in enumerate((-.614,.347,1.308)):
        b=Mesh('Lane %02d'%(6+num))
        b.box((x,.986,.076),(.196,1.123,.152),'Graphite')
        b.box((x,1.008,.505),(.184,1.104,.844),'Weathered')
        b.box((x,.998,.912),(.202,1.128,.097),'Seal')
        b.box((x,.994,.951),(.213,1.134,.064),'Nickel')
        b.box((x+.011,.444,.464),(.144,.026,.666),'Edges')
        for sign in (-1,1):
            g=x+sign*.0944
            b.box((g,1.016,.496),(.006,1.052,.684),'Edges')
            for yy in (.527,1.313):
                b.box((g+sign*.004,yy,.556),(.006,.11,.57),'Pitch')
                for q in range(3):
                    b.tube((g+sign*.012,yy,.385+q*.188),(g+sign*.001,yy,.385+q*.188),.012,'Glass',18)
        b.box((x,.427,.695),(.154,.035,.142),'Reveal')
        b.box((x,.426,.539),(.09,.027,.044),'Patina')
        b.box((x,.463,.983),(.193,.028,.008),'Graphite')
        b.finish(.007)
        trim=Mesh('Lane trim')
        for xx in (-.067,.067):
            for z in (.621,.772):fastener(trim,x+xx,.407,z)
        for yy in (.77,.843,1.425):trim.box((x,yy,.984),(.183,.002,.003),'Bakelite')
        for xx in (-.089,.089):
            trim.tube((x+xx,.74,.985),(x+xx,1.51,.985),.0023,'Steel')
        trim.box((x,.609,.991),(.2,.272,.017),'Bakelite')
        trim.box((x,.583,.999),(.19,.213,.015),'Rim')
        trim.box((x,.581,1.0075),(.174,.196,.016),'Reader')
        trim.box((x,.642,1.016),(.116,.008,.001),'GlowGate')
        trim.box((x,.685,1.00),(.164,.054,.005),'SeaFilm')
        for j in range(4):
            trim.path([(x-.022+.011*j+.010*cos(t),.564+(.011+.004*j)*sin(t),1.016) for t in np.linspace(-1.56,1.56,22)],.00148,'Lines',9)
        for i in range(-5,6):
            for j in range(-5,6):
                show=(abs(j)<=1 and abs(i)<4) or (abs(abs(j)-(i+4))<1.2 and -4<=i<=-1)
                trim.tube((x+i*.011,.405,.69+j*.011),(x+i*.011,.412,.69+j*.011),.00334,'GlowGate' if show else 'Bakelite',9)
        trim.finish(.00074)
        icon_ink('Bay','0'+str(6+num),(x,.412,.541),0,0,'Lines',.034)
        text3('Tap here','拍卡  /  TAP', (x,.499,1.0168),.013,'Ivory',(0.,0.,0.),font=cjk(),depth=.00015)
    # pivot on each side of lane 07. No deep intersections with the front of the casing.
    for sign,x in ((1,-.50),(-1,.231)):
        pivot=(x,1.155,.608)
        hub=Mesh('Swing hinge')
        hub.cyl(x,1.155,.615,.021,.488,'Nickel',36)
        for h in (.42,.804):hub.cyl(x,1.155,h,.028,.066,'Seal',28)
        hub.finish(.002)
        w=Mesh('Gate flap')
        q=x+.334*sign
        p=[(x,1.155,.826),(q-.053*sign,1.155,.826)]
        p+=[(q+sign*.053*(sin(r)-1.),1.155,.773+.053*cos(r)) for r in np.linspace(.15,pi/2,16)]
        p+=[(q,1.155,.441)]
        p+=[(q+sign*.053*(cos(r)-1.),1.155,.441-.053*sin(r)) for r in np.linspace(.15,pi/2,16)]
        p+=[(x,1.155,.388)]
        w.path(p,.014,'Rim',24)
        w.box((x+.155*sign,1.156,.607),(.315,.008,.397),'Clear')
        for j in range(3):w.box((x+.16*sign,1.15,.683+j*.022),(.288,.004,.008),'Ivory')
        w.cyl(q,1.155,.61,.0156,.30,'GreenRound')
        wing=w.finish(.00078,pivot=pivot)
        for f in range(1,73):
            wing.rotation_euler.z=radians(87)*sign*smooth(9,20,f)
            wing.keyframe_insert(data_path='rotation_euler',frame=f)
    bs=material('GlowGate').node_tree.nodes.get('Principled BSDF')
    for f,txt,pwr in [(1,'c65028',.34),(6,'c65028',.34),(8,'21ff8e',3.2),(13,'29ff8a',1.55),(72,'29ff8a',1.5)]:
        x=(*rgb(txt),1)
        for key,val in [('Base Color',x),('Emission Color',x),('Emission Strength',pwr)]:
            bs.inputs[key].default_value=val;bs.inputs[key].keyframe_insert(data_path='default_value',frame=f)
    l=light('Scan glow','AREA',(.35,.64,1.021),.05,(.13,.99,.54),(.278,.56,1.067),.085)
    l.data.use_shadow=False
    for f,w in ((1,0),(6,0),(8,.126),(13,.021),(21,.006)):
        l.data.energy=w;l.data.keyframe_insert(data_path='energy',frame=f)
    for n in (-.612,.355,1.33):occlusion('Scanner base',n,1.,.231,1.25,.83,.006)
    def cam(i):
        t=smooth(1,72,i);u=smooth(13,49,i)
        return (.709-.041*t,-.075-.417*u,1.478+.231*u),(.287-.209*u,.595+1.41*t,1.017+.255*u),65.-36.*u
    focus(s,cam,6.7)
    return cam
def board(s):
    rig=acting.perform(7)
    b=Mesh('Boarding floor')
    b.box((-.089,.644,-.102),(1.168,6.422,.115),'Pitch')
    for j in range(43):
        y=-2.50+.148*j
        b.box((-.088,y,-.022),(1.106,.144,.044),'DeckPlank')
        for x in (-.534,.353):b.cyl(x,y,.0005,.0062,.0013,'Steel',9)
        if j%2==0:b.box((-.088,y-.056,.002),(1.012,.022,.004),'Rubber')
    b.finish(.0013)
    hand=Mesh('Gunwale')
    for x in (.438,-.601):
        hand.tube((x,-2.63,1.028),(x,3.86,1.028),.018,'Nickel',40)
        for h in (.2,.479,.766):hand.tube((x,-2.63,h),(x,3.86,h),.012,'Patina',20)
        hand.box((x,.617,.042),(.064,6.434,.094),'Patina')
        for y in np.arange(-2.55,3.83,.799):
            hand.cyl(x,y,.505,.0164,1.013,'Patina',24)
            hand.cyl(x,y,.904,.0172,.205,'Edges')
            hand.cyl(x,y,.082,.048,.039,'GreenRound',28)
            for z in (.835,.956):hand.cyl(x,y,z,.0181,.01,'Nickel',24)
            hand.tube((x,y-.013,1.028),(x,y+.013,1.028),.0184,'Edges',32)
    hand.finish(.00065)
    drips=Mesh('Rain beads on rail')
    rnd=random.Random(723)
    for j in range(620):
        y=rnd.uniform(-.55,2.44)
        a=rnd.uniform(1.90,4.50)
        q=rnd.uniform(.00031,.00194)
        drips.ell((.438+.01788*cos(a),y,1.028+.0178*sin(a)),(.84*q,1.03*q,1.39*q),'Clear',7,5)
    drips.finish(uv=False)
    def cam(i):
        u=(i-1)/71;v=smooth(0.,1.,u)
        y=acting.point(acting.pose(7,i),'Root')[1]
        return (1.094+.24*v,-.331+y,1.354-.149*v),(.403,.203+y,1.047+.019*v),56.-4*v
    focus(s,cam,4.6)
    return cam
def twilight(s):
    rig=acting.perform(8)
    def cam(i):
        t=smooth(1,72,i)
        return (1.025+.234*t,-2.82+.24*t,1.51),(-.397,.231,1.404),47.+3*t
    focus(s,cam,9.8)
    hand=Mesh('Weather deck')
    hand.box((0,0,-.06),(4.,7.,.12),'DeckPlank')
    for y in (-1.8,-.8,.2,1.2,2.2):
        hand.cyl(-.76,y,.57,.026,1.12,'Pearl')
    for z in (.728,1.124):hand.tube((-.76,-2.52,z),(-.76,3.33,z),.028,'Pearl',24)
    hand.box((-.76,.25,.223),(.024,5.9,.467),'Patina')
    hand.finish(.002)
    return cam
def takes(s,k):
    surfaces()
    act={5:machine,6:gate,7:board,8:twilight}
    cam=act[k](s)
    env=ART/('terminal.png' if k in [5,6] else 'lastlight.png')
    sky(s,env,.58 if k==5 else .69)
    e,t,f=cam(1)
    if k==5:
        plate(env,(.88,-.93,1.1),(-.031,.43,.98),17.,far=22.,shadow=.36)
    if k==6:
        plate(env,(.73,-.55,1.39),(.0,1.9,1.4),19.,far=26.,shadow=.37)
    if k==7:
        plate(env,(1.2,-.367,1.386),(-1.1,1.25,1.77),24.,far=27.,bottom=-2.,contact=False)
    if k==8:
        plate(env,e,(-.5,.04,1.854),36.,far=72.,bottom=-25.,contact=False)
    rig_light(s,(.23,.386,1.12),inside=k<=6,evening=k>=7)
    l=light('Glint off the sea','AREA',(-1.13,.873,1.515),22 if k==7 else 11,(1.,.646,.367),(.17,.141,1.08),1.11)
    l.data.shape='RECTANGLE';l.data.size_y=.121;l.data.use_shadow=False
    if k>=7:
        l=light('Vapour blue','AREA',(-.822,-1.937,1.43),97,(.254,.515,.945),(.07,.45,1.119),1.681);l.data.use_shadow=False

