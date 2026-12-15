"""Man Cheung Street. +X towards Man Yiu Street and +Y towards IFC Two."""
from meshkit import *
import buildings
from shapely.geometry import box as rect
from shapely import affinity as AF
from functools import lru_cache
from random import Random
R=3.968;K=4.115
# The tower axis, the camera and all the street cuts use the same isometry.
origin=mxy(0.,0.)
COL='07 民祥街 / Pavement'
S='08 香港站 / Station'
F='09 國金 / IFC'
B='10 連廊 / Bridges'
table([('SealCoat','2e3338',.46,.02,0,1,'asphalt',.42),('Flint','909500',.48,.08),
 ('CurbMark','ede7d2',.42,.11,0,1,'roadpaint'),('MetalLine','928e86',.33,.52),
 ('Island','7b8178',.47,.09,0,1,'stone'),('Bush','34502a',.72,.06,0,1,'leaf'),
 ('WoodSilk','805335',.32,.12,0,1,'wood',.26),('Walnut','533322',.47,.07,0,1,'wood'),
 ('GlassEdge','438280',.22,.34,0,.84,'glass'),('CyanFilm','28646c',.14,.26,0,.39,'glass'),
 ('Portland','b8b6ae',.46,.11,0,1,'stone'),('WarmTile','c2b5a0',.31,.09,0,1,'tiles',.32),
 ('Armour','525b5e',.28,.68),('Waffle','d6d2c7',.54,.14),('Glint','dce5e3',.24,.52),
 ('Zinc','776858',.386,.57),('ShadowWall','14232a',.61,.04),
 ('LampLine','ffd79a',.29,.09,3.85),('Amber','eba353',.43,.18,.63),
 ('CreamLit','f4b76d',.45,.15,.42),('Paper','eadbbe',.71,.015,.05),
 ('DisplayLeather','644334',.53,.065),('DisplaySea','265761',.34,.18),('DisplayRed','ad462e',.47,.22)])
def along(world,name,group=COL,**kw):
    return world.mesh(name,group,origin,angle,**kw)
def strip(m,a,b,v,w,z,k,depth=.025):
    m.box(((a+b)*.5,v,z-depth*.5),(b-a,w,depth),k)
def tile(m,x0,x1,v0,v1,z,k):
    m.quad((x0,v0,z),(x1,v0,z),(x1,v1,z),(x0,v1,z),k)
def step(m,q,width=1.21):
    x,y,z=q
    for k in range(4):
        m.box((x,y+k*.32,z+.08*(k+1)),(width,.32,.16*(k+1)),'Stone')
def pavement(world,points):
    m=along(world,'Main carriageways · 210 m')
    for y0,y1 in [(-28.35,-17.2),(-13.3,13.3)]:
        m.box((-13.5,(y0+y1)*.5,R-.07),(249.,y1-y0,.14),'Road')
    for a,b in [(-137,32.7),(38.8,109.9)]:
        strip(m,a,b,0,1.06,K+.047,'Porcelain',.22)
        strip(m,a,b,0,.74,K+.073,'Island',.16)
        for sign in (-1,1):strip(m,a,b,.55*sign,.106,R+.012,'CurbMark',.011)
        strip(m,a,b,-15.27,4.1,K+.02,'Portland',.246)
        strip(m,a+.21,b-.21,-15.27,3.52,K+.082,'Earth',.16)
        strip(m,a+.21,b-.21,-15.27,3.2,K+.405,'Deep',.37)
    for a,b in [(-137.9,110.94)]:
        for y,y2 in [(13.25,23.5),(-34.85,-28.25)]:
            m.box(((a+b)*.5,(y+y2)*.5,K-.1225),(b-a,y2-y,.245),'Paver' if y>0 else 'WalkGrey')
    m.done()
    m=along(world,'Granite kerb · channel and expansion joints')
    for y,s in [(13.25,1),(-28.25,-1),(-13.22,-1),(-17.32,1)]:
        # Inset concrete undercut, first paver, eased top arris and recessed joints.
        for i in range(251):
            x=i-138.
            if abs(x-35.7)<3.45 and y<0 and y>-20:continue
            if abs(x-35.7)<2.65 and (y>12 or y<-25):continue
            k='Stone' if i%5 else 'Portland'
            m.box((x+.5,y+.035*s,4.042),(.99,.245,.155),k)
            m.box((x+.5,y-.088*s,4.104),(.991,.022,.024),'Clad',roll=-s*.6)
            m.box((x+.5,y+.284*s,4.115),(.994,.245,.008),'Walk')
        strip(m,-137.8,111.2,y-.303*s,.35,R+.002,'Coarse',.007)
        for i in range(-137,111,4):
            tile(m,i,i+.012,y-.306*s-.181,y-.306*s+.181,R+.004,'Mastic')
        for i in range(-122,110,15):
            u=i+.34
            m.box((u,y-.278*s,R+.006),(.71,.329,.022),'Iron')
            for n in range(14):m.box((u+(n-6.5)*.044,y-.278*s,R+.019),(.018,.238,.01),'Steel')
    for i in range(-135,111,5):
        for v,w in [(18.2,9.52),(-31.37,5.73)]:
            m.box((i,v,K+.001),(.022,w,.003),'BaseStone')
    m.done()
    m=along(world,'Yellow crossing and road markings')
    for sign in (-1,1):
        for v in (4.26,7.84,10.56):
            if sign<0 and v==10.56:continue
            for a in np.arange(-137.,109.,6.24):
                if 29<a<41:continue
                tile(m,a,a+2.30,sign*v-.073,sign*v+.073,R+.012,'CurbMark')
        for d in [.60,.82]:
            for x0,x1 in [(-137.8,32.5),(39,110.95)]:tile(m,x0,x1,sign*(13.26-d)-.059,sign*(13.26-d)+.059,R+.014,'BusYellow')
        for d in [-25.05,-21.38]:
            for x0 in np.arange(-137.,109.,6.24):
                if 29<x0<41 or sign==1:continue
                tile(m,x0,x0+2.35,d-.06,d+.06,R+.014,'CurbMark')
        for x in (-95.,-52.,19.,64.,93.):
            for y in (2.49,6.12,9.27):
                h=x+sign*y*.059
                tile(m,h-2.1,h+1.11,y*sign-.103,y*sign+.103,R+.014,'CurbMark')
                m.tri((h+2.64*sign,y*sign,R+.014),(h+sign*.82,y*sign+.481*sign,R+.014),(h+sign*.82,y*sign-.481*sign,R+.014),'CurbMark')
    for x,y0,y1 in [(35.68,.45,13.14),(36.15,-13.19,-.45),(36.15,-28.1,-17.35),(-92,1,13.2),(-94,-13.2,-1)]:
        for v in np.arange(y0+.27,y1-.15,1.10):tile(m,x-2.52,x+2.52,v,v+.483,R+.017,'BusYellow')
        if y0>0:tile(m,x-5.68,x-5.37,y0,y1,R+.019,'Stripes')
        else:tile(m,x+4.31,x+4.58,y0,y1,R+.019,'Stripes')
    for i in range(15):
        x=i*15.25-129;v=(.072,-.245,.736,-.445,.38)[i%5]*10
        m.pipe((x,v,R+.005),(x,v,R+.014),.363,'Iron',24)
        for r in (.354,.338,.246,.051):m.ring((x,v,R+.015),(0,0,1),r,.007,'Gunmetal' if 'Gunmetal' in P else 'Steel',20,4)
        for j in range(-4,5):
            y=j*.058;h=.28*sqrt(max(.05,1-(y/.291)**2))
            m.box((x,v+y,R+.016),(h*2,.012,.009),'Coarse')
    m.done()
def furniture(world,points):
    m=along(world,'Street furniture · planters, balustrades and bollards')
    def tree(x,y,h=6.5,r=2.5,kind='shade',z=4.49):
        points['trees'].append([round(x,3),round(y,3),h,r,kind,z])
    for i,x in enumerate(np.arange(-127.,108.,12.3)):
        if min(abs(x-36),abs(x-62),abs(x-82))<5:continue
        y=15.03
        w=1.66 if i%3 else 2.1
        # The occupied crossing plates span -120.02..-85.29 and
        # 76.04..97.80. Move the mature trees, roots, planters and
        # pedestrian colliders together, never through an upper floor.
        x={0:-129.525,2:-123.997,3:-81.246,18:102.287}.get(i,float(x))
        m.box((x,y,4.463),(w,1.49,.684),'BaseStone')
        m.box((x,y,4.806),(w+.11,1.57,.087),'Stone')
        m.box((x,y,4.862),(w-.16,1.33,.068),'Earth')
        for dx,dy in [(w*.5,0),(-w*.5,0)]:m.box((x+dx,y,4.547),(.02,.039,.354),'Alloy')
        points['bounds'].append([x-w*.51,y-.79,x+w*.51,y+.79])
        if i%3!=1:tree(x,y,7.75+.42*(i%4),2.61+.22*(i%3),'shade',4.873)
        points['bushes'].append([x,y,w-.053,1.39,4.78,.55])
    for x in range(-129,106,9):
        if abs(x-36)<5:continue
        # Low indoor palms stay below the bridge soffit in the
        # central bed. Keep the two pier columns clear.
        u={-102:-97.682,-93:-91.422,78:81.935,96:91.102}.get(x,x)
        shade=(-122.82<u< -82.48 or 73.42<u<100.42)
        tree(u,-15.37,3.794 if shade else 7.+(x%5)*.25,1.326 if shade else 2.08,'palm',4.38)
    for x in range(-136,110,4):
        if abs(x+2-36)>5:points['bushes'].append([x+2,-15.17,4.04,2.99,4.47,.68])
    for i in range(100):
        x=-134.+2.43*i
        if min(abs(x-36),abs(x-62),abs(x+94))<3.6:continue
        if abs((x+127.)%12.3-6.15)>4.65 or min(abs(x-u) for u in (-129.525,-123.997,-81.246,102.287))<1.19:continue
        v=14.09
        m.pipe((x,v,K),(x,v,K+.929),.084,'Steel',16)
        m.pipe((x,v,K+.929),(x,v,K+.972),.089,'Glint',16,.078)
        for h in [.11,.78,.805]:m.pipe((x,v,K+h),(x,v,K+h+.016),.085,'Bronze',16)
        m.pipe((x,v,K+.003),(x,v,K+.058),.104,'Iron',16,.091)
        points['bounds'].append([x-.09,v-.09,x+.09,v+.09])
    for a,b,group in [(-133,-97,'W'),(-87,32,'M'),(39,108,'E')]:
        for v in (0.0,-13.89):
            for z,r in [(4.345,.022),(5.104,.032),(5.216,.031)]:m.pipe((a,v,z),(b,v,z),r,'Armour',8)
            for i,x in enumerate(np.arange(a,b,.197)):
                if i%12==0:
                    m.pipe((x,v,4.135),(x,v,5.229),.034,'Iron',7)
                    m.box((x,v,4.19),(.113,.119,.16),'Armour')
                else:m.bar((x,v,4.33),(x,v,5.11),.016,.018,'Iron')
            if len(m.v)>80000:m.chunksubmit()
    m.done()
    for x in (-114,-78,-44,-8,26,59,94):
        points['objects'].append(['TR_StreetLamp',x,0,K+.04,0])
    for x,v,rot in [(31.8,13.93,pi),(32.4,.16,pi),(39.8,-.24,0),(39.8,-13.8,0),(39.8,-28.75,0)]:
        points['objects'].append(['TR_TrafficLight',x,v,K,rot])
    for x,v,rot in [(38.51,14.,pi/2),(32.7,.52,-pi/2),(33.55,-.69,pi/2),(39.37,-13.68,-pi/2),(38.51,-28.93,-pi/2)]:
        points['objects'].append(['TR_PedSignal',x,v,K,rot])
    for x,v,rot in [(-49,16.2,pi),(97,16.4,pi),(62,-29.22,0),(9,-29.31,0)]:points['objects'].append(['TR_StreetName',x,v,K,rot])
    for x,v,rot in [(-67,-15.8,0),(11,-15.9,0),(86,-15.31,0),(14,14.4,pi)]:points['objects'].append(['TR_RoadSign',x,v,K+.21,rot])
def display(m,i,x,y,d,scale=1.0):
    # Inset stock, lamps and shelves inside each bay. Avoid generic decals.
    rng=Random(1144+i)
    vv=y+d*2.38
    variant=i%5
    if variant in (0,2):
        for f in range(3):
            y0=vv+d*(.39+f*.79);h=K+1.03
            m.box((x,y0,h-.52),(3.48,.426,1.051),'WoodSilk')
            m.box((x,y0,h+.018),(3.51,.46,.06),'Sand')
            for z in [h+.04,h+.38]:
                m.box((x,y0,z+.318),(3.44,.36,.022),'Clear')
                for n in range(7):
                    xx=x-1.37+n*.449
                    w=rng.uniform(.092,.35);hh=rng.uniform(.087,.26)
                    m.box((xx,y0,z+hh*.5),(w,.177,hh),rng.choice(['Paper','DisplayLeather','WarmStone','Marine','White','DisplayRed']))
                    if f==0:m.box((xx,y0-d*.1,z+.04),(.105,.013,.061),'Paper')
            for dx in [-1.68,1.68]:
                m.bar((x+dx,y0,h),(x+dx,y0,h+.78),.026,.026,'AmberTrim')
    if variant in (1,3):
        for yoff in [0,1.65]:
            for x0 in [-1.65,0,1.65]:
                xx=x+x0;v=vv+yoff*d
                m.pipe((xx,v,K),(xx,v,K+.69),.051,'Iron',9)
                m.pipe((xx,v,K+.706),(xx,v,K+.767),.445,'WoodSilk',16)
                for u in [-.545,.545]:
                    m.box((xx+u,v,K+.417),(.352,.409,.095),'DisplayLeather')
                    for off in [-.143,.143]:
                        m.bar((xx+u,v+off,K+.04),(xx+u,v+off,K+.417),.058,.064,'Iron')
                    m.box((xx+u*1.307,v,K+.664),(.073,.409,.471),'Walnut')
                m.pipe((xx,v,K+.775),(xx,v,K+.951),.06,'White',10,.04)
                m.pipe((xx,v,7.54),(xx,v,8.516),.012,'Iron',6)
                m.pipe((xx,v,7.50),(xx,v,7.746),.245,'Bronze',12,.058)
                m.pipe((xx,v,7.494),(xx,v,7.505),.20,'Fluor',12)
    if variant==4:
        for j in range(-2,3):
            w=x+j*.95;hz=.57+(.14*j)% .54
            m.box((w,vv,K+hz*.5),(.744,.766,hz),'Sand')
            m.box((w,vv,K+hz+.233),(.656,.637,.47),'Tint')
            m.box((w,vv,K+hz+.121),(.23,.16,.236),('White','Vermilion','Amber','LampLine','AmberTrim')[j])
            m.box((w,vv,K+hz+.471),(.684,.653,.023),'AmberTrim')
    if i%2==0:
        for j in range(7):
            m.box((x-2.28+.74*j,y+d*5.28,6.491),(.633,.052,3.62),'WoodSilk')
    m.box((x,y+d*5.52,6.28),(6.15,.12,4.35),('Beige' if 'Beige' in P else 'Clad') if variant==3 else 'Walnut')
    for z in [4.58,5.263,5.98,6.72,7.42]:
        m.box((x,y+d*5.08,z),(5.79,.44,.089),'WoodSilk')
        m.box((x,y+d*4.85,z-.015),(5.78,.053,.042),'CreamLit')
    for a in (-2.34,2.34):
        m.box((x+a,y+d*.38,6.34),(.045,.066,4.04),'LampLine')
def shop(world,points,north):
    if north:group=F;begin=-151.0;end=110.75;v=21.84;d=1
    else:group=S;begin=-119.75;end=110.71;v=-34.17;d=-1
    name='Harbour mall' if north else 'Station hall'
    m=along(world,name+' · Floorplates and shop interiors',group)
    count=round((end-begin)/6.21);gap=(end-begin)/count
    hall=(50.95,72.51)
    for i in range(count):
        a=begin+i*gap;b=a+gap;x=.5*(a+b)
        if north and a<hall[1] and b>hall[0]:continue
        if not north and i==2:continue
        tile(m,a,b,min(v,v+6*d),max(v,v+6*d),K+.004,'WarmTile')
        m.box((x,v+d*3.085,8.436),(gap-.023,6.19,.194),'Sand')
        m.box((x,v+.58*d,7.975),(gap-.054,1.09,.17),'AmberTrim')
        m.box((x,v+.095*d,8.018),(gap-.088,.054,.047),'Lightbox')
        if i%3==1:
            m.box((a,v+2.77*d,6.294),(.271,5.54,4.42),'Stone')
        for j in range(4):
            u=a+(j+.5)*gap/4;span=gap/4
            m.box((u,v,6.075),(span-.031,.034,3.846),'Clear')
            for z,w in [(4.211,.157),(7.385,.089),(7.922,.091)]:
                m.box((u,v-d*.021,z),(span+.025,.089,w),'Bronze' if i%3==0 else 'Armour')
            if i%4==0 and j in (1,2):
                xx=x+(-1 if j==1 else 1)*.135
                m.pipe((xx,v-d*.113,4.86),(xx,v-d*.113,5.98),.021,'Chrome',10)
                for z in [4.93,5.89]:m.pipe((xx,v-d*.119,z),(xx,v,z),.018,'Steel',8)
            if j<3:m.box((u+span*.5,v,6.122),(.045,.121,3.968),'Bronze' if i%3==0 else 'Armour')
            m.pipe((u,v+d*.76,8.285),(u,v+d*.76,8.359),.103,'Steel',10)
            m.pipe((u,v+d*.76,8.270),(u,v+d*.76,8.298),.078,'LampLine',10)
        m.pipe((a,v-.342*d,K),(a,v-.342*d,8.45),.309,'Alloy',18)
        m.pipe((a,v-.342*d,K),(a,v-.342*d,4.36),.334,'Iron',18)
        for z in (4.378,7.09,8.165):m.pipe((a,v-.342*d,z),(a,v-.342*d,z+.026),.32,'Chrome',16)
        m.box((x,v-d*.274,8.302),(gap+.016,.709,.212),'Steel')
        points['bounds'].append([a-.34,v-.342*d-.34,a+.34,v-.342*d+.34])
        display(m,i+(0 if north else 2),x,v,d)
        if len(m.v)>80000:m.chunksubmit()
    m.done()
    m=along(world,name+' · laminated glass canopy',group)
    outer=v-d*5.445
    for i in range(count*3):
        u=begin+i*gap/3;pitch=gap/3
        if north and (u>49.2 and u<72.52):continue
        # Horizontal panel with a shallow water fall. Glass top and return are separate.
        m.box((u+pitch*.5,v-d*2.764,8.106),(pitch-.022,5.315,.041),'CyanFilm',roll=d*.039)
        m.bar((u,v-.14*d,8.238),(u,outer,8.031),.078,.122,'Alloy')
        m.box((u+pitch*.5,outer,8.005),(pitch,.108,.132),'GlassEdge')
        m.box((u+pitch*.5,outer+d*.046,8.081),(pitch,.116,.038),'Glint')
        if i%3==0:
            # Under the western crossing the tension rod terminates in
            # a transverse shoe below the bridge, not inside its passage.
            shoe=(u,v-.698*d,9.103) if -120.15<u< -85.02 or 75.73<u<98.19 else (u,v+.059*d,10.965)
            m.pipe((u,outer+.47*d,8.117),shoe,.038,'Steel',8)
            m.pipe((u,outer+.47*d,8.117),(u,outer+.892*d,8.365),.061,'Clad',8)
        for m0 in [1.25,4.65]:
            y=v-d*m0;z=8.22-.039*m0
            m.pipe((u,y,z-.144),(u,y,z+.025),.043,'Chrome',7)
            m.pipe((u,y,z-.164),(u,y,z-.13),.109,'WarmStone',9,.095)
            m.pipe((u,y,z-.182),(u,y,z-.151),.071,'LampLine',9)
    m.done()
    m=along(world,name+' · sloped curtain bays' if north else name+' · train hall glass',group)
    for deck,z in enumerate((8.48,12.83,17.18,21.53,25.88)):
        if not north and deck>2:break
        y=v+d*((z-8.48)*.29 if north else .336)
        yn=y+d*(1.2615 if north else 0.)
        # The occupied HK Station and harbour galleries carry their own
        # slabs. Return the outer spandrel without an extra floor in either.
        w=(4.716 if north else .504) if deck<=3 else abs(v+12*d-y)
        spans=[(begin,50.682),(72.71,end)] if north and deck<2 else [(begin,end)]
        for head,tail in spans:
            # Occupied bridge junctions need uninterrupted vertical clearance at both ends.
            voids=([(-120.26,-85.11),(76.,97.85)] if north else
                   [(-120.26,-85.11),(76.,97.85)])
            for left,right in (voids if deck<=3 else []):
                if head<left<tail:m.box(((head+left)/2,y+d*w/2,z+.106),(left-head,w,.297),'Roof')
                if left<tail:head=max(head,min(tail,right))
            if tail-head>.001:m.box(((head+tail)/2,y+d*w/2,z+.106),(tail-head,w,.297),'Roof')
        for i in range(count):
            a=begin+i*gap;x=a+.5*gap
            if north and deck<2 and 47.8<x<75.66:continue
            if deck<=3 and min(a+gap,97.8)>max(a,76.05):continue
            if deck<=3 and min(a+gap,-85.11)>max(a,-120.26):continue
            if north and i%2==0:
                m.box((a,y+4*d,z+2.16),(.42,.52,4.35),'Stone')
            if north and i%5!=1:
                m.box((x,y+d*3.1,z+4.092),(3.15,.159,.05),'Lightbox' if (i+deck)%3 else 'LightCool')
            if north and i%4==2 and deck<=2:
                for j in range(3):
                    m.box((a+1.12+j*1.92,y+d*(3.51 if north else 2.18),z+.631),(1.54,.557,.716),'Walnut')
                    m.box((a+1.12+j*1.92,y+d*(3.51 if north else 2.18),z+1.407),(.66,.041,.41),'ShadowWall')
            if deck>3 or (north and not -151.<x<108.):
                m.box((x,y+8*d,z+2.21),(gap,.092,4.355),'Transom' if i%3 else 'BaseStone')
            for j in range(3):
                p=a+j*gap/3;q=p+gap/3
                # A pair of separate glass thickness and painted panel edge returns.
                for t0,t1,k in [(0,.168,'Transom'),(.168,.992,'CyanFilm' if north and (i+j)%9 else 'Tint')]:
                    a0=y+(yn-y)*t0;b0=y+(yn-y)*t1
                    m.quad((p+.028,a0,z+4.35*t0),(q-.028,a0,z+4.35*t0),(q-.028,b0,z+4.35*t1),(p+.028,b0,z+4.35*t1),k)
                    m.box(((p+q)/2,b0-d*.07,z+4.35*t1),(q-p,.154,.068),'Glint' if j==0 else 'Steel')
                m.bar((p,y,z),(p,yn,z+4.36),.093 if j==0 else .054,.215 if j==0 else .115,'Clad' if j==0 else 'Steel')
                if north and j==0:
                    m.bar((p,y+d*.58,z),(p,yn+d*.58,z+4.36),.28,.395,'Porcelain')
                    for e in [.25,.81]:
                        m.bar((p,y+(yn-y)*e,z+4.35*e),(p,y+(yn-y)*e+.57*d,z+4.35*e),.075,.1,'Steel')
        rear=y-d*.29
        if 1<=deck<=3:
            # The two measured circulation spines pass through all three
            # levels. Recess the spandrel at both mouths of each crossing.
            for left,right,walk in ((-110.16,-98.12,(9.88,14.31,18.74)[deck-1]),
                                    (86.84,93.15,(10.934,15.808,20.682)[deck-1])):
                head=walk+2.95
                for u in (left,right):
                    m.box((u,rear,.5*(head+z+.087)),(.143,.39,abs(head-z-.087)),'Steel')
                m.box(((left+right)/2,rear,head),(right-left+.143,.39,.249),'Steel')
                m.box(((left+right)/2,rear,head-.139),(right-left-.251,.105,.027),'LampLine')
            for u,v1 in ((begin,-110.16),(-98.12,86.84),(93.15,end)):
                m.box(((u+v1)*.5,rear,z+.087),(v1-u,.39,.249),'Steel')
        else:
            m.box(((begin+end)*.5,rear,z+.087),(end-begin,.39,.249),'Steel')
        if len(m.v)>100000:m.chunksubmit()
    if north:
        for x,w in [(-148.,5.2),(-93.,9.86),(-15.181,2.37),(45.48,5.6),(75.012,1.54),(109.44,2.87)]:
            m.box((x,26.271,20.57),(w,8.833,24.38),'Portland')
            for z in np.arange(8.9,32.44,.75):
                m.box((x,21.828,z),(w+.036,.11,.047),'Armour')
            for side in [-1,1]:m.box((x+side*w*.49,21.81,20.46),(.164,.27,24.04),'Alloy')
        m.box((-20.15,30.03,31.564),(262.2,5.06,2.94),'Portland')
        for z in (30.41,30.76,31.09,31.42,31.75,32.08,32.41,32.74):m.box((-20.15,27.52,z),(262.12,.21,.077),'Alloy')
    m.done()
def station_roof(world):
    # A surveyed glazed volume already crosses the track hall at the
    # eastern end. A continuous sinusoidal sheet here would slice the
    # occupied third storey and the glass at the two bridge landings.
    m=along(world,'Station · seamed swept zinc roof',S)
    def z(x,r):
        return 21.495+10.948*sin(r*pi*.803)**1.22+.75*sin(x*.048)
    def edge(kind):
        # Start at the actual facing wall of each bridge, in the same
        # units as the surrounding station hall. The figure below the sill
        # is the returned aluminium drip edge, not another floor.
        return ((0.,21.03),((36.10-33.064)/29.1,22.695),((36.05-33.064)/29.1,25.482))[kind]
    def pt(x,r,kind):
        limit=(0.,22.801,25.556)[kind]
        return (x,-33.064-r*29.1,max(z(x,r),limit))
    band=sorted(set([-120.+3.2*t for t in range(73)]+[-85.29,76.04,97.8,110.70]))
    def profile(x):
        return 1 if x<-85.29 else (2 if 76.04<x<97.8 else 0)
    def plate(r0):
        return [r0]+[j/17. for j in range(1,18) if j/17.>r0+1.e-5]
    for u,b in zip(band,band[1:]):
        kind=profile((u+b)*.5)
        eave,lip=edge(kind)
        cuts=plate(eave)
        t=round((u+120.)/3.2)
        for j,(r,q) in enumerate(zip(cuts,cuts[1:])):
            p1,p2,p3,p4=pt(u,r,kind),pt(u,q,kind),pt(b,q,kind),pt(b,r,kind)
            m.quad(p1,p2,p3,p4,'Zinc' if t%3 else 'MetalLine')
            if j<10 or not t%3:m.bar(p1,p2,.093,.14,'Armour')
        p=pt(u,eave,kind);q=pt(b,eave,kind)
        m.bar(p,q,.351,.282,'Iron')
        m.quad((u,p[1]-.071,min(p[2]-.096,lip)),(b,q[1]-.071,min(q[2]-.096,lip)),q,p,'Steel')
        if kind:
            m.bar(add(p,(0,-.09,.114)),add(q,(0,-.09,.114)),.122,.037,'Glint')
    # Close only the sloping cheeks of each returned eave, above the
    # bridge side walls. This leaves the entire lower circulation clear.
    for x,kind in ((-85.29,1),(76.04,2),(97.80,2)):
        eave,lip=edge(kind)
        cuts=plate(eave)
        for a,b in zip(cuts,cuts[1:]):
            p,q=pt(x,a,0),pt(x,b,0);r,s=pt(x,b,kind),pt(x,a,kind)
            if s[2]-p[2]<.001 and r[2]-q[2]<.001:continue
            if r[2]-q[2]<.001:
                m.add([p,q,s],[(0,1,2)],'Clad')
            else:m.quad(p,q,r,s,'Clad')
            m.bar(r,s,.109,.107,'MetalLine')
        p=pt(x,0.,0);q=pt(x,eave,0);s=pt(x,eave,kind)
        if s[2]-p[2]>.061:
            m.quad(p,q,(x,q[1],max(q[2]+.003,s[2])),(x,p[1],s[2]),'Clad')
    m.done()
def bridge(world):
    m=along(world,'Mall · enclosed cross-street volume',B)
    o=86.92;x0=o-10.88;x1=o+10.88
    for level,z in enumerate([10.934,15.808,20.682,25.556]):
        m.box((o,-5.3,z-.452),(21.76,61.5,.889),'Clad')
        m.box((o,-5.3,z-.08),(21.90,61.45,.152),'WarmTile' if level<3 else 'Roof')
        if level==3:break
        for j in range(9):
            v=-34.95+j*6.6
            for u in (x0+2.38,x1-2.38):
                m.pipe((u,v,z),(u,v,z+4.38),.392,'Stone',14)
                for i in range(2):
                    a=u+(-1 if u>o else 1)*(.3+2.1*i)
                    m.box((a,v+2.41,z+3.87),(.138,4.64,.057),'Lightbox' if (j+level)%3 else 'LampLine')
            m.box((o+(j%3-1)*.64,v,z+1.76),(.23,5.937,3.75),'BaseStone' if j%2==0 else 'WoodSilk')
            m.box((x0+4.8,v+1.,z+.65),(1.14,4.4,1.32),'WoodSilk')
            if (j+level)%3:m.box((x0+4.8,v+1.,z+1.31),(1.26,4.42,.09),'Paper')
        for u in (x0,x1):
            for j in range(32):
                v=-35.94+j*1.924
                if j<4 or j>27:
                    m.box((u,v+.96,z+2.132),(.25,1.914,4.466),'Steel')
                else:
                    m.box((u,v+.96,z+2.024),(.052,1.90,4.032),'CyanFilm')
                    m.box((u,v+.96,z+4.171),(.081,1.91,1.15),'BlueGlass')
                    for h in (.18,2.03,3.624,4.174):
                        m.box((u-.049,v+.955,z+h),(.17,1.947,.091),'Steel')
                    if j%3==0:
                        m.box((u+(.718 if u==x0 else -.718),v,z+2.013),(.986,.04,3.871),'GlassEdge')
                m.box((u,v,z+2.14),(.218,.074,4.54),'Glint')
    # Thin projecting galleries divide the spill of the shops from the upper office floors.
    for side in [x0-.235,x1+.235]:
        for j in range(28):
            v=-31.5+j*1.911
            for level,h in enumerate([11.23,16.099,20.966]):
                m.box((side,v,h-.198),(.526,1.896,.137),'Glint')
                m.box((side,v,h-.303),(.443,1.895,.027),'Armour')
                if (j%4!=3 and level==0) or (j%7<4 and level==1):
                    m.box((side-.235,v,h-.244),(.031,1.786,.021),'Fluor')
                m.box((side+.74,v,h+3.657),(.076,1.68,.052),'Lightbox' if (j+level)%5 else 'Steel')
    for j in range(14):
        u=x0+.84+j*1.53
        m.box((u,-5.3,9.957),(1.493,61.14,.13),'Armour')
        if j%4==1:
            for v in range(-33,21,4):
                m.box((u,v,9.864),(.206,2.801,.071),'Mastic')
                m.box((u,v,9.817),(.158,2.78,.066),'LampLine')
    for v in [-31.377,-15.66,0,17.74]:
        for u in [79.2,94.14]:
            m.pipe((u,v,4.05),(u,v,9.037),.648,'Portland',20,.717)
            m.pipe((u,v,9.026),(u,v,9.91),.717,'Steel',20,1.27)
            for h in (4.27,8.96,9.84):m.pipe((u,v,h),(u,v,h+.05),.703 if h<9.1 else 1.26,'Alloy',20)
            m.box((u,v,9.981),(2.38,2.38,.36),'BaseStone')
    for j in range(31):
        v=-35.3+j*1.98
        m.box((x0+.637,v+.973,26.19),(.056,1.94,1.221),'Tint')
        m.bar((x0+.628,v,25.48),(x0+.628,v,26.851),.069,.071,'Steel')
        if j%3==1:
            m.bar((x0+1.8,v,25.52),(x0+1.8,v,28.72),.172,.168,'Alloy')
            m.bar((x0+1.8,v,26.48),(x0+.46,v,28.72),.128,.128,'Clad')
    m.box((x0+.638,-5.5,26.84),(.126,59.94,.08),'Steel')
    m.box((x0+3.04,-5.3,28.8),(5.43,60.53,.157),'Sail')
    for j in range(12):
        m.box((x0+1.984,-5.72,26.79+j*.161),(.14,59.17,.123),'Clad')
    m.done()
def run():
    world=Pack('avenue')
    pts={'bounds':[],'objects':[],'trees':[],'bushes':[],'matrix':{'yaw':angle,'origin':origin},
      'asphalt':R,'kerb':K,'entry':[61.7,21.84,K],'corridor':[61.7,50,K],'crosswalk':[35.68,0,R]}
    pavement(world,pts);furniture(world,pts);shop(world,pts,True);shop(world,pts,False);station_roof(world);bridge(world)
    from frontage import enrich
    enrich(world,pts)
    (OUT/'avenue.json').write_text(json.dumps(pts,ensure_ascii=False,separators=(',',':')))
    print('Prop locations',len(pts['objects']),len(pts['trees']),len(pts['bushes']))
    world.write()
if __name__=='__main__':run()
