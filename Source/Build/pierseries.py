from studio import *
from piers import layout,info,source
from shapely.geometry import LineString
def concourse(k):
    clean();d,g,ang=layout(k);xmin,ymin,xmax,ymax=g.bounds;h=d['dz'];w=min(abs(xmin),abs(xmax));i=int(k[1:])
    f=3.86 if i!=8 else 4.46;roof=h-(1.07 if i<8 else 2.51)
    tint=['PortGreen','DarkJade','Blue','Canopy','Navy','Pearl','Navy'][i-2]
    deck=Mesh(k+'_Deck');cols=Mesh(k+'_Columns');truss=Mesh(k+'_Trusses');rails=Mesh(k+'_Rail');windows=Mesh(k+'_Glazing');room=Mesh(k+'_MainHall');rs=Mesh(k+'_Roof');units=Mesh(k+'_RoofPlant');gate=Mesh(k+'_TicketGates')
    pl=list(g.exterior.coords)
    for z,q,col in [(0,.16,'Paver'),(f-.22,f,'Calcite'),(roof-.27,roof,'Pearl'),(roof,roof+.13,'Canopy' if i==5 else 'Aluminium')]:
        deck.prism(pl,z,q,col)
    for j in range(13):
        y=ymin+8.1+(ymax-ymin-9.5)*j/12
        for x in (-w+.71,-4.03,4.03,w-.71):
            cols.cyl(x,y,roof*.5,.18,roof,'Pearl',12)
            for z in [0,f]:
                cols.cyl(x,y,z+.324,.253,.645,'Granite',12)
                cols.cyl(x,y,z+.723,.23,.147,tint,12)
        for z in (f-.29,roof-.34):
            truss.box((0,y,z),(w*2-.42,.253,.31),'Calcite')
        for x in (-7.3,0,7.3):truss.box((x,y,roof-.572),(2.06,.19,.08),'LED')
    for sign in (1,-1):
        x=sign*(w-.43)
        for z in (.16,f):
            for j in range(4):
                a=ymin+8.5+j*16.81
                for step in [.23,.57,1.12]:
                    rails.box((x,a+7.36,z+step),(.041,14.72,.052),tint)
                for q in range(14):rails.box((x,a+q*1.13,z+.565),(.053,.054,1.131),'Steel')
            for j in range(6):
                y=ymin+12+j*10.8
                room.box((x-sign*1.4,y,z+.441),(.515,4.14,.099),'Teak')
                room.box((x-sign*1.13,y,z+.678),(.072,4.14,.484),'Oak')
                for u in (-1.69,1.69):
                    room.box((x-sign*1.37,y+u,z+.216),(.45,.092,.43),tint)
        for z in (f-.211,roof-.266):truss.box((sign*(w-.26),3.3,z),(.192,ymax*2-7,.46),tint)
        for j in range(6):
            y=ymin+10+j*11.515
            truss.tube((x-sign*.57,y,.12),(x-sign*.57,y,roof),.065,'Aluminium',10)
            truss.tube((x-sign*.57,y,f+1.71),(x-sign*.57,y+1.38,roof-.211),.051,'Steel',8)
    cy=-18+(i-3)*1.19
    room.box((0,cy,1.58),(6.23,15.66,2.977),tint)
    room.box((0,cy-7.898,1.839),(6.338,.151,1.45),'OfficeBlue')
    for j in range(7):
        x=-3.02+j
        truss.box((x,cy-7.975,1.86),(.049,.074,1.487),'Silver')
        gate.box((x,cy+13.8,.68),(.223,1.372,1.064),'Steel')
        gate.box((x,cy+13.8,1.228),(.253,1.415,.12),'Graphite')
        gate.box((x,cy+13.08,1.16),(.163,.032,.104),'Signal')
    for sig in [-1,1]:
        room.box((sig*6.71,ymin+9.601,(f+.15)*.5),(3.531,5.742,f-.15),'Calcite')
        windows.box((sig*6.71,ymin+6.694,f*.5),(3.03,.091,1.99),'OfficeBlue')
    head=roof-f
    room.box((0,ymin+9.4,(roof+f)*.5),(w*1.51,6.96,head),'Calcite')
    face=ymin+5.879
    for j in range(16):
        x=(j-7.5)*w*1.448/16
        windows.box((x,face,(roof+f)*.5),(w*1.448/16-.073,.116,head*.624),['Glass','OfficeBlue','ShadeGlass'][(j//3+i)%3])
        truss.box((x+w*1.448/32,face-.036,(roof+f)*.5),(.057,.193,head*.724),'Silver')
    room.box((0,face-.243,f+.15),(w*1.63,.642,.91),tint)
    room.box((0,face-.216,f-.398),(w*1.71,1.394,.18),'Steel')
    text3('Pier_Number','CENTRAL    PIER     '+str(i),(0,face-.596,f+.17),.733,'Enamel')
    for x in (-8.8,8.8):
        room.box((x,face-.523,2.56),(1.14,.163,1.21),tint)
        text3('Pier_Pin',str(i),(x,face-.633,2.55),1.073,'Pearl')
    for j in range(33):
        x=(j-16)*w/16.5
        cut=g.intersection(LineString([(x,-90),(x,90)]))
        if cut.is_empty:continue
        l,r=cut.bounds[1],cut.bounds[3]
        rs.box((x,(l+r)*.5,roof+.165),(.055,r-l,.086),'Silver')
    for sign in (-1,1):
        rs.box((sign*(3.4+i*.3),1.45,roof+.316),(2.27,57,.37),'Silver')
        rs.box((sign*(3.4+i*.3),1.45,roof+.542),(2.52,57.51,.09),'Pearl')
        for j in range(24):rs.box((sign*(3.4+i*.3),-26+j*2.37,roof+.353),(2.31,.168,.39),'Canopy')
    if i==8:
        room.box((0,-21,roof+1.2),(20,16,2.4),'Calcite')
        windows.box((0,-29.061,roof+1.216),(18.74,.17,1.58),'Glass')
        rs.box((0,-21,roof+2.411),(20.48,16.67,.195),'Enamel')
    for j in range(2+i%3):
        x=-1.9; y=-12+j*12
        units.box((x,y,roof+.536),(2.497,3.451,.815),'Silver')
        for sy in (-.688,.688):
            units.cyl(x,y+sy,roof+1.002,.62,.136,'Seal',24)
            for n in range(5):units.box((x,y+sy+(n-2)*.209,roof+1.062),(1.179,.077,.016),'Aluminium')
    for m in [deck,cols,truss,rails,windows,room,rs,units,gate]:m.finish()
    id='SM_CentralPier_'+k
    export('Piers',id,d['cn'],'District detail. Surveyed outline with artist-authored hall, upper deck and ferry furniture.',source=source,extras=info(k,d,ang))
    if k in ('P3','P8'):render(id,(27,-76,13),(0,-19,3.93),44,880,1.69,env='build',samples=4)
def produce():
    for k in ('P2','P3','P4','P5','P6','P8'):concourse(k)
    small_p7()
def small_p7():
    d,g,ang=layout('P7');clean()
    y=g.bounds[1];top=7.34
    a=Mesh('P7_Main');roof=Mesh('P7_LiteRoof');rail=Mesh('P7_Rail');wall=Mesh('P7_LiteFront')
    for z in [.08,3.43,7.33]:
        a.prism(list(g.exterior.coords),z-.079,z+.079,'Terrazzo' if z<1 else 'PortGreen' if z>6 else 'Calcite')
    for j in range(12):
        row=y+8.1+j*(g.bounds[3]-y-8.9)/11
        for x in (-13.196,-5.38,5.38,13.196):
            a.cyl(x,row,3.67,.205,top,'Calcite',8)
        a.box((0,row,7.072),(27.4,.28,.26),'Calcite')
    for sign in (-1,1):
        for z in [.7,4.19]:
            rail.box((13.39*sign,2.4,z),(.084,68.17,.116),'Verdigris')
            for j in range(18):rail.box((13.39*sign,-31+j*3.9,z-.12),(.078,.065,.927),'PortGreen')
        roof.box((5.6*sign,1,7.613),(1.59,52.15,.399),'Silver')
        for j in range(5):
            roof.box((9.18*sign,-23+j*12,7.826),(1.95,2.69,.68),'Concrete')
        start=(7.23*sign,y+.17);end=(13.95*sign,y+7.74)
        for zz in [3.39,7.01]:a.rail((*start,zz),(*end,zz),.51,.45,'Canopy')
        for t in range(1,6):
            a.cyl(start[0]+(end[0]-start[0])*t/5,start[1]+(end[1]-start[1])*t/5,3.62,.154,7.24,'Pearl',8)
    for x in [-6.68,-3.17,3.17,6.68]:a.box((x,y+1,1.79),(.51,.47,3.44),'Calcite')
    wall.box((0,y+2.1,6.077),(14.32,4.16,4.732),'Calcite');wall.box((0,y+2.228,8.744),(7.46,4.21,1.08),'Calcite')
    wall.box((0,y-.65,3.666),(14.62,1.835,.16),'Canopy',(radians(19),0,0))
    wall.box((0,y+2.2,10.5),(2.53,2.55,2.61),'Verdigris')
    wall.box((0,y+2.2,11.87),(3.06,3.1,.18),'DarkJade')
    wall.ell((0,y+2.2,11.996),(1.28,1.28,.69),'Pearl',16,6)
    wall.cyl(0,y+2.2,12.822,.043,.356,'Steel',8)
    for j in range(4):
        wall.mx=Mat.Translation((0,y+2.2,0))@Mat.Rotation(j*pi/2,4,'Z')
        wall.tube((0,-1.26,10.503),(0,-1.347,10.503),.93,'DarkJade',24)
        wall.tube((0,-1.346,10.503),(0,-1.37,10.503),.812,'Pearl',24)
        wall.rail((0,-1.398,10.51),(.59,-1.398,10.739),.04,.055,'Black')
        wall.rail((0,-1.398,10.51),(-.39,-1.398,10.594),.04,.068,'Black')
    wall.mx=Mat.Identity(4)
    for x,r,a0,b0 in [(-5.2,.79,6.25,4.35),(0,2.93,4.615,4.035),(5.2,.79,6.25,4.35)]:
        poly=[(x-r,b0),(x+r,b0)]+[(x+r*cos(i*pi/16),a0+r*sin(i*pi/16)) for i in range(17)]
        wall.prism(poly,y-.069,y+.081,'DeepGlass',1)
        for j in [-.7,-.36,0,.36,.7]:
            hh=a0+r*sqrt(1-j*j)-b0;wall.box((x+r*j,y-.09,b0+hh/2),(.064,.09,hh),'Canopy')
    for x in [-6.85,-3.63,3.63,6.85]:
        height=9.45 if abs(x)<4 else 8.77
        wall.box((x,y-.084,(height+3.54)*.5),(.331,.314,height-3.54),'Verdigris')
    for b in [a,roof,rail,wall]:b.finish()
    export('Piers','SM_CentralPier_P7_LOD1','中环7号码头 · 远景','Matching control point and clock apex, reduced trim for background use. Import separately as LOD1.',source=source,extras=info('P7',d,ang))
