"""Observation wheel as a harbour orientation landmark. Structural detailing is an
illustrative interpretation, not an engineering survey. Coordinates from OSM.
"""
from meshkit import *
from pyproj import Transformer
RIM='24 摩天輪 / Harbour wheel'
table([('WheelPearl','e7e6df',.28,.38),('WheelBlack','213038',.317,.439),
       ('WheelGlass','234252',.123,.43,0,1,'mirror'),('WheelPaint','ae3435',.327,.273),
       ('WheelSilver','b2b6b8',.268,.713),('WheelMarker','ffe5a1',.295,.16,.67)])
def structure(world,marks):
    E,N=Transformer.from_crs(4326,2326,always_xy=True).transform(114.16177,22.28533)
    cx,cy=E-834450,N-816250
    assert 250<cx<510 and -70<cy<200,('CHECK AXIS',cx,cy)
    angle0=pierR+pi/2
    label=lambda text:world.mesh(text,RIM,(cx,cy,4.137),angle0)
    z=31.47;m=label('A frames • legs and yoke')
    m.box((0,0,-.054),(35.,26.,.388),'Paver')
    for a in [-1,1]:
        for b in [-1,1]:
            m.box((a*10.59,b*7.44,.633),(4.49,3.932,1.132),'Stone')
            p=(a*10.59,b*7.44,1.141);q=(a*.459,b*3.082,z-.4)
            m.pipe(p,q,.724,'WheelPearl',16,.543)
            for t in [.031,.325,.65,.943]:
                v=add(p,mul(sub(q,p),t));u=add(p,mul(sub(q,p),t+.0078))
                m.pipe(v,u,.77-.153*t,'WheelSilver',16)
            m.pipe((a*10.59,b*7.44,1.053),(a*.045,b*7.44,1.053),.302,'WheelPearl',10)
            m.pipe((0,b*7.44,1.053),(a*6.393,b*5.798,13.61),.241,'WheelPearl',10)
        m.pipe((0,a*2.21,z),(0,a*3.916,z),1.591,'WheelSilver',32)
        m.pipe((0,a*3.891,z),(0,a*3.98,z),1.574,'WheelPaint',32)
        m.ring((0,a*3.982,z),(0,a,0),1.472,.072,'WheelPearl',32,5)
    m.pipe((0,-3.12,z),(0,3.12,z),1.19,'WheelSilver',32)
    m.done()
    def p(i,r,v):
        a=tau*i/42.-pi/2
        return (r*cos(a),v,z+r*sin(a))
    m=label('Twin rims • bracing and spoke pairs')
    for v in [-1,1]:
        for rad,w,d in [(27.177,.139,1.37),(25.91,.118,1.37),(26.61,.096,1.891)]:
            m.ring((0,v*d,z),(0,1,0),rad,w,'WheelPearl',168,7)
        for i in range(42):
            m.pipe(p(i,1.33,v*1.95),p(i+.491,26.96,v*1.362),.055,'WheelPearl',6,cap=False)
            m.pipe(p(i-1.,1.3,v*1.75),p(i-.47,26.81,v*1.41),.03,'WheelSilver',5,cap=False)
            m.pipe(p(i,26.,v*1.37),p(i+.5,27.24,v*1.37),.065,'WheelPearl',6)
            m.pipe(p(i+.5,27.24,v*1.37),p(i+1,26.,v*1.37),.065,'WheelPearl',6)
            m.pipe(p(i,26.76,v*1.394),p(i,26.6,v*1.91),.087,'WheelPearl',6)
            m.pipe(p(i,26.65,v*1.91),p(i+1,26.86,v*1.394),.071,'WheelPearl',6)
            if v>0:
                m.pipe(p(i,26.59,-1.91),p(i,26.59,1.91),.118,'WheelSilver',9)
                m.pipe(p(i,26.14,-1.39),p(i+1,26.14,1.39),.069,'WheelPearl',6)
    m.done()
    for i in range(42):
        m=label('Cabin %02d'%(i+1));base=p(i,26.59,0)
        def loc(a,b,h):return add(base,(a,b,h))
        # Window and shell rings use the same continuous superellipse silhouette.
        def ringpt(j,t,h):
            a=j*tau/12
            def curve(u):return math.copysign(abs(u)**.64,u)
            return loc(1.098*curve(cos(a))*t,1.213*curve(sin(a))*t,h)
        for j in range(12):
            for a,b,h,g,k in [(.829,.98,-2.747,-2.479,'WheelPearl'),(.98,1.,-2.479,-2.165,'WheelPearl'),(1.,1.,-2.165,-2.093,'WheelPaint'),(1.,.99,-2.093,-.73,'WheelGlass'),(.99,.94,-.73,-.562,'WheelPearl'),(.94,.741,-.562,-.442,'WheelSilver')]:
                m.quad(ringpt(j,a,h),ringpt(j+1,a,h),ringpt(j+1,b,g),ringpt(j,b,g),k)
            if j%3!=0:m.bar(ringpt(j,1.,-2.098),ringpt(j,.986,-.657),.063,.06,'WheelBlack')
            m.tri(ringpt(j,.741,-.442),ringpt(j+1,.741,-.442),loc(0,0,-.442),'WheelPearl')
            m.tri(ringpt(j+1,.829,-2.747),ringpt(j,.829,-2.747),loc(0,0,-2.747),'WheelSilver')
        for v in [-1,1]:
            m.bar(loc(0,.966*v,-.441),loc(0,.966*v,.038),.14,.113,'WheelPearl')
            m.box(loc(0,1.213*v,-2.316),(.19,.067,.132),'WheelMarker')
        m.done()
    m=label('Ground access and canopy')
    for s in (-1,1):
        for x in (-9.,-4.5,0.,4.5,9.):
            m.pipe((x,9.536*s,.123),(x,9.536*s,4.59),.092,'WheelPearl',10)
            m.bar((x,9.536*s,4.576),(x,4.11*s,3.932),.118,.178,'WheelSilver')
        m.box((0,7.188*s,4.329),(18.56,6.12,.087),'Sail',roll=s*.119)
        m.box((0,6.13*s,.894),(17.84,7.1,1.52),'Stone')
        for j in range(10):
            m.box((0,s*(9.794+j*.305),1.559-j*.149),(6.24,.316,.165),'Clad')
    m.done()
    marks['civil']['wheel']={'e':round(cx,3),'n':round(cy,3),'cabins':42,'axis':angle0}
    print('WHEEL',marks['civil']['wheel'],flush=True)
