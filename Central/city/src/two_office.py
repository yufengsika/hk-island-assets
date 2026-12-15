"""Two IFC. Complete the ring around the lift and the hand-authored north suite.
Outer plan comes only from the surveyed section. No inferred desk layout is presented as an as-built plan.
"""
from inside_tools import *
from buildings import slices
from survey3d import toaxis,read3d
N='12C 國金二期 / Office ring'
Z=126.
def suite(w,out):
    v,f,_=read3d('3445416270')
    net=S.union_all(S.linestrings(np.round(np.array(list(slices(toaxis(v),f,Z+1.12))),3)))
    p=max(parts(S.polygonize(S.get_parts(net))),key=lambda g:g.area)
    assert 2870<p.area<2910,p.area
    out['basis']={'outer':'LandsD section 127.12 mPD, 3445416270','envelope_m2':round(p.area,2),
                  'fitout':'Original workplace design, not measured. North suite has separate mesh and collision plan.'}
    # The north suite, incl. cabin, already occupies this part of the same building.
    suite=box(52.70,83.75,70.70,98.75);core=box(49.67,57.1,73.85,83.75)
    cut=S.union_all([suite,core])
    g=p.buffer(-.40,join_style=2).difference(cut).simplify(.026)
    openings=S.union_all([box(52.55,88.04,53.28,89.74),box(70.12,88.04,70.86,89.74)])
    fl=Floor(out,'F2-N28','國金二期辦公層','28',Z,S.union_all([g,openings]))
    def room(name):
        return obj('F2 / '+name,w,N,z=Z,csuid='3445416270',deck='28')
    slab=room('raised access floor and joinery')
    deck=p.buffer(-.095,join_style=2).difference(cut).simplify(.023)
    slab.extrude(deck,-.19,0.,'IN_grain','IN_felt')
    slab.extrude(deck,3.452,3.586,'IN_cream')
    # Clear route bends around the casing, finished in contrasting terrazzo with a bronze edge.
    spine=LineString([(52.7,88.895),(46.67,88.895),(46.67,54.56),(76.91,54.56),(76.91,88.895),(70.7,88.895)])
    strip=spine.buffer(1.36,cap_style='flat',join_style=2)
    slab.panel(strip,.007,'IN_paving');metal_edge(slab,strip,.009,.026,.009,'IN_bronze')
    for j,(a,b) in enumerate(zip(spine.coords,list(spine.coords)[1:])):
        line(slab,a,b,3.409,.097,.061,'IN_frame')
        line(slab,a,b,3.372,.058,.016,'IN_strip')
        n=max(1,int(math.dist(a,b)/1.266))
        for k in range(1,n):
            x=a[0]+(b[0]-a[0])*k/n;y=a[1]+(b[1]-a[1])*k/n
            slab.box((x,y,.011),(2.694 if j%2 else .012,.012 if j%2 else 2.694,.006),'IN_sill')
    for x,y,w1,d in [(49.68,70.42,.212,26.7),(73.84,70.42,.212,26.7),(61.75,57.12,24.2,.212),(51.17,83.69,3.03,.129),(72.29,83.69,3.19,.129)]:
        slab.box((x,y,1.729),(w1,d,3.454),'IN_walnut')
        slab.box((x,y,.072),(w1+.082,d+.082,.144),'IN_frame')
        slab.box((x,y,3.251),(w1+.083,d+.082,.04),'IN_strip')
        fl.rect(x,y,w1,d)
        for i in range(1,round(max(w1,d)/1.099)):
            t=(i/round(max(w1,d)/1.099)-.5)
            slab.box((x+(w1*t if w1>d else 0),y+(d*t if d>w1 else 0),1.718),(.013 if w1>d else w1+.04,.013 if d>w1 else d+.04,3.37),'IN_bronze')
    slab.done()
    wall=room('perimeter glazing · measured bay line')
    perimeter=p.buffer(-.103,join_style=2).simplify(.077)
    ring=list(max(parts(perimeter),key=lambda q:q.area).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        if math.dist(a,b)<.02:continue
        if min(a[1],b[1])>97 and 52.65<(a[0]+b[0])*.5<70.75:continue
        pane(wall,None,a,b,3.459,'IN_glass','IN_mullion',1.271,True)
        line(wall,a,b,.249,.236,.49,'IN_sill')
        line(wall,a,b,.501,.284,.043,'IN_edge')
        line(wall,a,b,3.302,.154,.297,'IN_mullion')
    wall.done()
    for side in (-1,1):
        m=room(('west' if side<0 else 'east')+' / open plan and boardroom')
        x=61.73+side*21.46
        for y in [60.725,69.93,79.162]:
            pod(m,fl,x,y,n=4,a=pi*.5)
        for y in [55.94,65.31,74.65,84.31]:
            pillar(m,fl,61.73+side*18.85,y,3.45,.387)
        x=61.75+side*11.218
        conference(m,fl,x,49.19,4)
        # Glazed meeting rooms with real, unblocked inner doors.
        for a,b in [((x-4.41,46.02),(x+4.41,46.02)),((x-4.41,46.02),(x-4.41,52.28)),
                    ((x+4.41,46.02),(x+4.41,52.28)),((x-4.41,52.28),(x-2.01,52.28)),((x-.35,52.28),(x+4.41,52.28))]:
            pane(m,fl,a,b,3.43,'IN_crystal','IN_bronze')
        x=61.75+side*19.59
        pot(m,fl,x,49.,.566,2.061)
        pot(m,fl,x,91.73,.592,2.27)
        bank(m,fl,x,86.21,0,4)
        bank(m,fl,61.75+side*13.6,92.64,pi,4)
        m.done()
    m=room('south lounge / reading and coffee')
    for x in (57.73,65.81):
        bank(m,fl,x,47.18,0.,4)
        bank(m,fl,x,51.12,pi,4)
        for d in (-1,1):
            m.pipe((x+.637*d,49.21,.006),(x+.637*d,49.21,.412),.094,'IN_frame',10)
            m.pipe((x+.637*d,49.21,.413),(x+.637*d,49.21,.457),.543,'IN_walnut',28)
            fl.post(x+.637*d,49.21,.551)
    pot(m,fl,61.7,45.1,.633,2.376,True)
    for y in (59.,67.,75.,82.1):
        for x in (48.83,74.72):pot(m,fl,x,y,.344,1.525)
    fl.action(61.7,46.7,'眺望山頂','info',note='窗外南面是皇后大道中，山脊向上接太平山。')
    m.done()
    fl.path((53.12,88.895),(46.67,88.895),(46.67,54.56),(76.91,54.56),(76.91,88.895),(70.25,88.895))
    fl.path((61.7,54.56),(61.7,46.7))
    fl.finish()
