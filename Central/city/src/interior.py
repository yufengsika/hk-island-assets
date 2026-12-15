"""Public threshold and through-car lift. The atrium fit-out is an original design,
not surveyed. 01=entrance hallway, 02=landing, 03=cabin and panels."""
from avenue import *
X=61.7;Y=84.75;Z=126.
D='14 大堂 / Concourse'
T='15 升降機 / Car and landings'
table([('Emperador','585145',.248,.16,0,1,'stone'),('SnowQuartz','d4ccba',.301,.14,0,1,'stone'),
 ('Henna','855b3f',.47,.09,0,1,'wood'),('Pearl','bab8ad',.264,.354),
 ('BronzeDark','65503b',.291,.69),('Mezz','242d2c',.258,.42),('Patina','56756d',.4,.425),
 ('Opal','faf0d9',.342,.173,.772),('WarmTube','ffd08c',.26,.015,2.819),
 ('Honed','918a78',.258,.18,0,1,'stone'),('Bevel','ece0c8',.188,.252),
 ('Cavern','172627',.415,.093,0,1,'stone'),('LiftSkin','b3a493',.236,.7),
 ('Lead','242927',.215,.552),('RodLamp','ffebbb',.215,.11,2.14)])
def member(world,label,group=D,key=None,ox=X,oy=0,oz=K):
    args={'pivot':mxy(ox,oy,oz),'rig':key} if key else {}
    return world.mesh(label,group,mxy(ox,oy,oz),angle,**args)
def face(m,a,b,y,lo,hi,tag,depth=.026):
    m.box(((a+b)/2,y,(lo+hi)/2),(b-a,depth,hi-lo),tag)
def foyer(w,out):
    a=member(w,'01.01 Glass fins • sliding lobby threshold')
    # Four-point fins on stainless castings behind laminated glass.
    for s in [-1,1]:
        for i in range(5):
            x=s*(1.399+(i+.5)*2.165)
            for lo,hi in [(.008,3.193),(3.219,6.342),(6.365,9.614)]:
                face(a,x-1.073,x+1.073,21.88,lo,hi,'Clear',.029)
            for y,z in [(21.822,.08),(21.842,3.203),(21.842,6.351),(21.862,9.643)]:
                a.box((x,y,z),(2.165,.096,.093),'Armour')
                a.box((x,y-.052,z-.009),(2.16,.019,.014),'Steel')
            edge=x+s*1.083
            a.box((edge,22.144,4.791),(.052,.484,9.55),'GlassEdge')
            a.box((edge,21.916,4.791),(.028,.079,9.55),'Chrome')
            for height in [.306,2.923,3.487,6.055,6.693,9.391]:
                for l in [-1,1]:
                    xx=edge+l*.182
                    a.pipe((xx,21.815,height),(xx,21.992,height),.035,'Chrome',9)
                    a.pipe((edge,22.058,height-.168*l),(xx,21.985,height),.018,'Steel',8)
            if i in [1,3]:
                for z in [4.583,7.575]:
                    a.pipe((edge,17.317,4.568),(edge,21.94,z),.026,'Alloy',8)
        x=s*1.42
        a.box((x,21.855,1.68),(.075,.182,3.36),'Bronze')
        a.box((x,21.758,1.68),(.037,.019,3.36),'AmberTrim')
    face(a,-1.412,1.412,21.88,3.316,9.6,'Clear',.033)
    a.box((0,21.827,3.258),(5.858,.315,.208),'BronzeDark')
    a.box((0,21.669,3.285),(5.932,.013,.063),'AmberTrim')
    a.box((0,21.631,3.187),(.236,.099,.088),'Black')
    a.box((0,21.566,3.171),(.035,.016,.015),'Mint')
    for i in range(-7,7):
        x=(i+.5)*1.622
        a.box((x,19.172,4.465),(1.611,5.497,.038),'Clear',roll=.015)
        a.bar((x-.811,16.34,4.426),(x-.811,21.95,4.519),.086,.185,'Steel')
        a.pipe((x-.811,16.729,4.471),(x-.811,21.943,6.42),.029,'Alloy')
        a.box((x,16.41,4.42),(1.622,.122,.192),'Clad')
        a.box((x,16.344,4.419),(1.622,.013,.037),'RodLamp')
        for y in [17.03,21.02]:
            a.pipe((x-.811,y,4.312),(x-.811,y,4.385),.11,'BronzeDark',14)
            a.pipe((x-.811,y,4.303),(x-.811,y,4.312),.085,'WarmTube',12)
    a.done()
    for s,t in [(-1,'L'),(1,'R')]:
        a=member(w,'01.02 Automatic door '+t,D,'lobbyGlass'+t,X+.697*s,21.744,K)
        a.box((0,0,1.57),(1.372,.024,3.12),'Clear')
        for side in (-1,1):a.box((side*.682,0,1.57),(.023,.035,3.12),'Bronze')
        for z,h in [(.067,.114),(.971,.025),(1.021,.007),(3.091,.115)]:a.box((0,0,z),(1.386,.048,h),'AmberTrim' if z>.9 else 'Steel')
        a.box((-.261*s,-.029,1.13),(.268,.016,.081),'Clear')
        a.done()
    out['entrance']=[X,21.744,K,1.368,3.131]
def atrium(w,out):
    a=member(w,'01.03 Sandstone nave • brass paving joints')
    out['bounds']=[]
    def block(x,y,dx,dy):
        out['bounds'].append([X+x-.5*dx,y-.5*dy,X+x+.5*dx,y+.5*dy])
    # Two ceiling heights define a sheltered atrium and a long light slot.
    for a0,b0,r,top in [(21.695,48.821,10.98,9.447),(48.821,83.72,5.11,4.824)]:
        a.box((0,(a0+b0)/2,-.083),(r*2+.21,b0-a0,.164),'Honed')
        a.box((0,(a0+b0)/2,top+.176),(r*2+.505,b0-a0,.352),'Pearl')
        a.box((0,(a0+b0)/2,top-.049),(1.804,b0-a0-.02,.09),'Opal')
        for side in [-1,1]:
            x=side*r
            limits=[(a0,b0,0,top)]
            if r>8:
                limits=[(a0,30.665,0,top),(30.665,34.464,0,5.485),(34.464,36.302,0,top)]
                limits+=([(36.302,40.704,3.71,top),(40.704,b0,0,top)] if side<0 else [(36.302,b0,0,top)])
            for start,stop,base,cap in limits:
                a.box((x,(start+stop)/2,(base+cap)/2),(.313,stop-start,cap-base+.006),'Emperador')
                if base==0:a.box((x-side*.182,(start+stop)/2,.09),(.073,stop-start,.185),'Mezz')
            for dist in [1.433,3.891]:
                a.box((dist*side,(a0+b0)/2,top-.056),(.132,b0-a0,.114),'BronzeDark')
                a.box((dist*side,(a0+b0)/2,top-.119),(.042,b0-a0,.016),'RodLamp')
            for i in range(round((b0-a0)/1.36)):
                n=round((b0-a0)/1.36);gap=(b0-a0)/n
                y=a0+(i+.5)*gap
                if r>8 and (30.665-.5*gap<y<34.464+.5*gap or (side<0 and 36.302-.5*gap<y<40.704+.5*gap)):continue
                a.box((x-side*.181,y,top/2),(.026,gap-.013,top-.121),'SnowQuartz' if i%6 not in [2,3] else 'Walnut')
                if i%6 in [2,3]:
                    for j in range(9):a.box((x-side*.245,y+gap*((j+.5)/9.-.5),top/2),(.142,.078,top-.322),'Henna' if j%4 else 'WoodSilk')
                if i%3==1:
                    a.box((x-side*.234,y,2.28),(.198,.115,1.93),'AmberTrim')
                    a.box((x-side*.341,y,2.282),(.022,.078,1.813),'RodLamp')
            a.box((1.585*side,(a0+b0)/2,.006),(.014,b0-a0,.012),'AmberTrim')
            a.box((1.654*side,(a0+b0)/2,.005),(.074,b0-a0,.01),'Emperador')
            for j in range(7 if r>8 else 3):
                x=side*r*(j+1)/(8 if r>8 else 4)
                a.box((x,(a0+b0)/2,.001),(.008,b0-a0,.002),'BaseStone')
        for i in range(1,round((b0-a0)/1.409)):
            a.box((0,a0+i*1.409,.001),(r*2,.009,.002),'BaseStone')
        n=round((b0-a0)/1.522)
        for j in range(n):
            y=a0+(j+.5)*(b0-a0)/n
            a.box((0,y,top-.114),(r*2,.053,.055),'AmberTrim')
    a.box((0,23.079,.004),(5.31,2.293,.012),'Iron')
    for i in range(51):a.box((0,21.967+i*.0445,.014),(5.24,.011,.011),'Coarse')
    for s in [-1,1]:
        a.box((s*8.033,48.775,4.74),(6.04,.513,9.5),'SnowQuartz')
        for x in [s*6.01,s*8.58]:
            for y in [26.3,35.16,44.04]:
                a.pipe((x,y,0),(x,y,9.446),.426,'Honed',24)
                a.pipe((x,y,0),(x,y,.17),.452,'BronzeDark',24)
                a.pipe((x,y,.17),(x,y,.195),.438,'AmberTrim',24)
                for h in [2.373,4.749,7.08,9.12]:
                    a.pipe((x,y,h),(x,y,h+.018),.432,'BronzeDark',24)
                a.pipe((x,y,8.961),(x,y,9.24),.442,'BronzeDark',24,.618)
                a.pipe((x,y,9.249),(x,y,9.314),.621,'RodLamp',24)
                block(x,y,.851,.851)
    a.box((0,48.775,7.238),(10.049,.591,4.854),'Emperador')
    a.done()
    a=member(w,'01.04 Concierge and carved frieze')
    for x,y in [(-6.21,31.07),(6.093,39.774)]:
        a.box((x,y,.481),(3.991,1.549,.958),'Cavern')
        a.box((x,y,.918),(4.093,1.641,.135),'AmberTrim')
        a.box((x,y,.987),(4.143,1.682,.063),'SnowQuartz')
        a.box((x,y-.781,.181),(3.906,.034,.045),'RodLamp')
        a.box((x,y,.071),(4.12,1.584,.138),'BronzeDark')
        block(x,y,4.235,1.77)
        for j in range(37):
            a.box((x-1.921+j*.106,y-.779,.519),(.021,.044,.526),'Bronze')
        for s in [-1,1]:
            p=x+s*1.047
            a.box((p,y+.127,1.03),(.272,.191,.018),'Mezz')
            a.box((p,y+.118,1.159),(.062,.054,.261),'Steel')
            a.box((p,y+.179,1.39),(.571,.043,.341),'Lead',roll=.197)
            a.box((p,y+.206,1.39),(.547,.013,.305),'DisplaySea',roll=.197)
    for i in range(110):
        xx=-4.44+i*.0814
        hh=1.118+.429*sin(xx*2.113)+.541*cos(xx*1.341+.529)+.39*cos(xx*3.13)
        a.box((xx,48.424,5.776+hh/2+.214*sin(xx*1.61)),(.063,.128,hh+.46),'AmberTrim' if i%4 else 'Patina')
    for y in [26.33,41.917]:
        for j in range(3):
            x=sin(j*pi*.66)*1.128;v=y+cos(j*pi*.66)*1.122
            z=6.191+.73*j;radius=2.341-.384*j
            a.ring((x,v,z),(0,0,1),radius,.066,'Bronze',56,8)
            a.ring((x,v,z-.061),(0,0,1),radius,.037,'WarmTube',56,6)
            for angle1 in [0,2.094,4.188]:
                t=x+radius*cos(angle1);l=v+radius*sin(angle1)
                a.pipe((t,l,z),(t,l,9.451),.008,'Steel',5)
    a.done()
def elevator(w,out):
    # Car has opposing door pairs. The G and 28 landings only need one pair each.
    out['lift']={'axis':[X,Y],'ground':K,'top':Z,'door_y':[83.75,85.75],'opening':1.428,'car':[-1.322,-.90,1.322,.9]}
    a=member(w,'02.01 Cased hoistway',T,None,X,Y,0)
    a.box((0,0,1.688),(3.31,2.499,.42),'BaseStone')
    for s in [-1,1]:
        a.box((s*1.503,0,64.723),(.207,2.439,125.874),'BaseStone')
        for t in [-1,1]:
            a.box((s*1.071,t*1.107,64.72),(.732,.167,125.87),'Cavern')
        a.bar((s*1.384,0,1.817),(s*1.384,0,128.83),.074,.063,'Steel')
    a.box((0,-1.114,(K+2.541+129.41)/2),(1.478,.135,129.41-K-2.541),'Lead')
    a.box((0,1.103,(1.575+Z-.073)/2),(1.478,.139,Z-.073-1.575),'Lead')
    a.box((0,0,129.672),(3.11,2.53,.227),'BaseStone')
    for j in range(29):
        h=K+j*(Z-K)/28+.286
        for s in [-1,1]:a.box((s*1.395,0,h),(.037,2.333,.091),'Iron')
    a.done()
    a=member(w,'02.02 Ground landing • brass surrounds',T,None,X,Y,K)
    for s in (-1,1):
        a.box((s*2.946,-1.186,2.371),(4.373,.298,4.951),'Mezz')
        for j in range(9):
            a.box((s*(.986+j*.469),-1.354,2.397),(.46,.057,4.871),'Emperador')
        a.box((s*.748,-1.151,1.264),(.074,.523,2.538),'LiftSkin')
        a.box((s*.792,-1.409,1.27),(.035,.037,2.552),'AmberTrim')
        a.box((s*2.118,-1.414,2.278),(.055,.066,4.439),'WarmTube')
    a.box((0,-1.172,3.709),(1.531,.434,2.37),'Emperador')
    a.box((0,-1.183,2.533),(1.569,.475,.082),'LiftSkin')
    a.box((0,-1.112,-.004),(1.485,.603,.017),'Alloy')
    a.box((0,-1.401,2.976),(.576,.051,.437),'Lead')
    for s in [-1,1]:a.bar((s*.084,-1.438,2.923),(0,-1.438,3.031),.026,.018,'WarmTube')
    a.box((1.24,-1.407,1.203),(.208,.075,.553),'LiftSkin')
    a.box((1.24,-1.449,1.291),(.14,.013,.171),'Lead')
    for x in (-1,1):a.bar((1.24+x*.042,-1.463,1.265),(1.24,-1.463,1.327),.007,.007,'Mint')
    for r,y0,y1,k in [(.059,-1.45,-1.476,'Bronze'),(.051,-1.476,-1.482,'Steel'),(.033,-1.482,-1.483,'Black')]:
        a.pipe((1.24,y0,1.078),(1.24,y1,1.078),r,k,20)
    for j in range(6):a.box((0,-.976-j*.064,.009),(1.501,.013,.007),'Mastic')
    a.done()
    a=member(w,'03.01 Through car • floor, handrails, lamps and return',T,'cab',X,Y,K)
    a.box((0,0,-.062),(2.787,2.004,.12),'Cavern')
    a.box((0,0,-.007),(2.637,1.87,.023),'SnowQuartz')
    a.box((0,0,2.649),(2.72,1.936,.127),'Lead')
    for x in [-1,1]:
        a.box((x*1.341,0,1.293),(.04,1.938,2.62),'Mezz')
        for j in range(5):
            y=(j-2)*.366
            a.box((x*1.312,y,1.276),(.023,.359,2.535),'Mirror' if j%2 else 'LiftSkin')
            a.box((x*1.297,y,1.271),(.022,.349,.079),'BronzeDark')
        a.box((x*1.275,0,.056),(.087,1.846,.117),'Emperador')
        a.box((x*1.222,0,.042),(.018,1.819,.018),'RodLamp')
        a.box((x*1.017,0,.009),(.011,1.773,.006),'AmberTrim')
        a.pipe((x*1.16,-.739,.919),(x*1.16,.739,.919),.029,'Steel',12)
        for y in [-.695,.693]:a.pipe((x*1.16,y,.919),(x*1.321,y,.919),.018,'Alloy')
        for s in (-1,1):
            a.box((x*1.017,s*.908,1.284),(.619,.092,2.627),'LiftSkin')
            a.box((x*.731,s*.876,1.243),(.036,.047,2.51),'Bronze')
            a.box((x*.916,s*.847,1.21),(.227,.044,.98),'Lead')
            for j in range(5):
                z=.88+j*.126
                a.pipe((x*.916,s*.828,z),(x*.916,s*.806,z),.049,'Steel',20)
                a.pipe((x*.916,s*.805,z),(x*.916,s*.8,z),.04,'Black' if j not in (1,4) else 'WarmTube',18)
    for j in range(-3,4):
        a.box((j*.353,0,2.563),(.32,1.712,.015),'BronzeDark' if abs(j)==3 else 'Opal')
        for s in [-1,1]:
            a.pipe((j*.353,s*.704,2.567),(j*.353,s*.704,2.533),.051,'Alloy',12)
            a.pipe((j*.353,s*.704,2.532),(j*.353,s*.704,2.523),.04,'RodLamp',12)
    for s in [-1,1]:a.box((0,s*.904,2.524),(1.46,.129,.098),'LiftSkin')
    a.done()
    for k,y,z in [('ground',-1.062,K),('upper',1.017,Z),('carG',-.971,K),('carU',.957,K)]:
        for s,t in [(-1,'L'),(1,'R')]:
            a=member(w,k+' / '+t,T,k+t,X+s*.357,Y+y,z)
            a.box((0,0,1.231),(.711,.041,2.452),'LiftSkin')
            a.box((s*.338,0,1.229),(.025,.046,2.448),'BronzeDark')
            a.box((-s*.347,0,1.23),(.008,.042,2.46),'Alloy')
            for h in [.114,2.322]:a.box((0,0,h),(.705,.042,.009),'Bronze')
            a.done()
if __name__=='__main__':
    w=Pack('interior');o={}
    foyer(w,o);atrium(w,o);elevator(w,o)
    (OUT/'interior.json').write_text(json.dumps(o,separators=(',',':')))
    w.write()
