"""B5 interchange | two six-car formations in Hong Kong metre coordinates.
The inboard platform side is opened at four doors on every car. The opposite
(leeward) pair stays in its seals. The enclosed gangways span the actual car pitch.
"""
from math import pi, cos,sin
from square import LEVEL,sign

DOORS=(-6.435,-2.145,2.145,6.435)
PITCH=17.86
ORIGINS=((34.45,-480.18,-1),(43.15,-466.65,1))

def build(s,font):
    for k,c,m,r in [('inox','c7c9c0',.83,.24),('sand','efe9cf',.11,.36),('teal','11615e',.16,.29),
                    ('floor','747773',.15,.56),('slate','263138',.37,.25),('fibre','1f282c',.01,.76),
                    ('signal','faac34',.18,.42),('oxblood','b32627',.31,.27),('seat','a7adb2',.69,.32),
                    ('bead','5a7479',.46,.29)]:
        s.mat('b5_'+k,c,metal=m,rough=r)
    s.mat('b5_laminated','75b3bf',metal=.09,rough=.078,alpha=.191)
    s.mat('b5_energy','fff3d9',rough=.37,emit=1.71)
    s.mat('b5_release','71ffca',rough=.33,emit=.84)
    s.mat('b5_closed','ed533e',rough=.41,emit=.75)
    s.deep_lights=[]
    for j,(x,y0,side) in enumerate(ORIGINS):
        for i in range(6):
            car(s,font,x,y0+PITCH*i,i,side)
    s.camera('06.Statue_Square.Carriage',(34.32,-450.22,-26.746),(34.58,-432.74,-26.93),22.)
    s.camera('06.Statue_Square.Boarding',(30.365,-445.573,-26.634),(35.11,-447.193,-26.965),26.5)

def car(s,font,x,y,idx,access):
    label='HK.06.Line_%s.Unit%02d'%('West' if access<0 else 'East',idx+1)
    def xyz(t,u,v):return (x+t,y+u,LEVEL+v)
    def b(t,u,v,dx,dy,dz,m):s.box(xyz(t,u,v),(dx,dy,dz),m)
    def r(p,q,w,m,n=7):s.rod(xyz(*p),xyz(*q),w,m,n)
    def extrude(points,u,width,mat):
        s.loft([[xyz(t,u+du,v) for t,v in points] for du in (-width*.5,width*.5)],mat)
    def cross(points,t,width,mat):
        s.loft([[xyz(t+dt,u,v) for u,v in points] for dt in (-width*.5,width*.5)],mat)
    def window(t,u,w,low,high,seal):
        a=w/2;ch=min(.1,a*.18)
        def octa(tuck):
            return [(u-a+ch,low+tuck),(u+a-ch,low+tuck),(u+a-tuck,low+ch),
                    (u+a-tuck,high-ch),(u+a-ch,high-tuck),(u-a+ch,high-tuck),
                    (u-a+tuck,high-ch),(u-a+tuck,low+ch)]
        outer,inner=octa(0),octa(.051)
        # The glazing is an independent leaf set back within a deep gasket.
        t1=t-.036;t2=t+.036
        loops=[[xyz(z,v,h) for v,h in pts] for z,pts in ((t1,outer),(t1,inner),(t2,inner),(t2,outer))]
        for l0,l1 in zip(loops,loops[1:]+[loops[0]]):
            for k in range(8):s.face([l0[k-1],l0[k],l1[k],l1[k-1]],seal)
        # One optical boundary, not a solid dark sheet in front of the seats.
        q=[xyz(t,v,h) for v,h in inner]
        s.mesh(q,[v for k in range(1,7) for v in (0,k,k+1)],'b5_laminated')
    close=access<0 and idx in (1,2,3,4)
    s.group(label+'.Chassis')
    b(0,0,-.46,2.967,17.497,.564,'sq_rail')
    b(0,0,-.104,3.102,17.54,.177,'sq_al')
    b(0,0,-.019,2.968,17.562,.043,'b5_floor')
    for k in (-1,1):
        b(k*1.204,0,-.64,.216,15.12,.229,'sq_tyre')
        for j in (-1,1):
            r((-.93,k*6+j*.965,-.647),(.93,k*6+j*.965,-.647),.109,'sq_rail')
            for z in (-1,1):
                yy=k*6+j*.965
                r((z*.664,yy,-.647),(z*.843,yy,-.647),.375,'b5_fibre',10)
                r((z*.711,yy,-.647),(z*.758,yy,-.647),.39,'sq_al',10)
                r((z*.844,yy,-.647),(z*.997,yy,-.647),.202,'sq_al',8)
        b(k*1.435,0,-.136,.156,17.582,.185,'b5_slate')
    s.group(label+'.Body')
    crown=[(1.576*cos(pi*j/12),2.336+.46*sin(pi*j/12)) for j in range(13)]
    extrude(crown,0,17.492,'sq_rib')
    b(0,0,2.336,2.967,17.5,.091,'b5_sand')
    for k in (-1,1):
        b(0,5.17*k,2.908,1.711,3.146,.287,'sq_cast')
        for z in range(7):b(0,k*5.17-.878+z*.295,3.062,1.42,.112,.063,'sq_rail')
        b(1.492*k,0,2.231,.153,17.492,.257,'b5_inox')
        b(1.573*k,0,2.278,.063,17.491,.067,'b5_oxblood')
        b(1.023*k,0,2.291,.17,17.401,.029,'b5_energy')
        b(.278*k,0,2.285,.042,17.469,.075,'sq_al')
        b(k*1.325,0,2.134,.236,17.344,.223,'b5_sand')
        # Five window bays separated by four open reveals.
        for j,(lo,hi) in enumerate(zip((-8.703,)+tuple(u+.844 for u in DOORS),tuple(u-.844 for u in DOORS)+(8.703,))):
            u=(lo+hi)/2;w=hi-lo
            b(k*1.493,u,.439,.153,w,.867,'b5_inox')
            b(k*1.573,u,.745,.026,w,.127,'b5_oxblood')
            b(k*1.493,u,2.039,.153,w,.153,'b5_inox')
            for j2 in (-1,1):
                b(1.492*k,u+j2*(w*.5-.076),1.428,.161,.15,1.137,'b5_slate')
            window(1.514*k,u,w-.285,.851,1.986,'b5_slate')
            b(1.413*k,u,.842,.125,w,.063,'b5_bead')
    s.group(label+'.Doors')
    for k in (-1,1):
        opened=(k==access)
        for u in DOORS:
            b(k*1.511,u,2.185,.179,1.72,.135,'b5_slate')
            b(k*1.614,u,2.202,.046,1.267,.049,'b5_release' if opened else 'b5_closed')
            if opened:
                b(1.636*k,u,-.014,.336,1.694,.061,'b5_inox')
                b(1.745*k,u,.027,.045,1.671,.015,'b5_signal')
            for j in (-1,1):
                b(k*1.473,u+.844*j,1.065,.219,.072,2.13,'b5_fibre')
                t=k*(1.625 if opened else 1.532);v=u+j*(1.259 if opened else .416)
                b(t,v,.413,.071,.807,.811,'b5_oxblood')
                b(t,v,1.97,.071,.807,.259,'b5_oxblood')
                for m in (-1,1):b(t,v+m*.369,1.33,.076,.078,1.078,'b5_oxblood')
                window(t,v,.687,.797,1.86,'b5_fibre')
                b(t,v-j*.406,1.06,.092,.042,2.054,'b5_fibre')
                b(t+k*.043,v,.147,.023,.811,.039,'b5_inox')
    s.group(label+'.Saloon')
    for k in (-1,1):
        r((k*.742,-8.22,1.993),(k*.742,8.22,1.993),.025,'b5_inox')
        for j in (-1,0,1):
            u=j*4.29
            # Folded seat pan, raked seat back, toe space and a real armrest.
            b(k*1.226,u,.278,.381,2.18,.281,'b5_slate')
            b(k*1.249,u,.125,.294,2.077,.072,'sq_al')
            for t in range(5):
                p=u+(t-2)*.477
                extrude([(k*v,z) for v,z in ((.895,.416),(.942,.476),(1.325,.457),(1.334,.396),(.938,.383))],p,.464,'b5_teal' if not j else 'b5_seat')
                extrude([(k*v,z) for v,z in ((1.252,.455),(1.34,.838),(1.394,.838),(1.32,.444))],p,.464,'b5_seat')
                if close or t%2==0:
                    r((k*.745,p,1.993),(k*.745,p,1.861),.012,'b5_fibre',5)
                    for a,b0 in [((0,1.877),(-.083,1.754)),((-.083,1.754),(.083,1.754)),((.083,1.754),(0,1.877))]:
                        r((k*.745,p+a[0],a[1]),(k*.745,p+b0[0],b0[1]),.012,'b5_signal',5)
            for d in (-1,1):
                p=u+1.195*d
                r((k*.794,p,.008),(k*.794,p,2.305),.027,'b5_inox')
                r((k*.794,p,.701),(k*1.41,p,.701),.025,'b5_inox')
                b(k*1.102,p,.82,.56,.022,.789,'b5_laminated')
                b(k*.794,p,1.093,.053,.059,.175,'b5_oxblood')
        for u in DOORS:
            b(k*1.303,u,2.126,.13,1.771,.194,'b5_slate')
            b(k*1.224,u,2.115,.023,1.551,.015,'sq_stripe')
            for m in range(8):
                b(k*1.224,u-.649+.186*m,2.135,.023,.046,.054,'b5_release' if m<3 else 'b5_sand')
    s.deep_lights.append(('06 · '+label[6:],xyz(0,0,2.173),(1.45,14.8),425.,(.92,.958,1.)))
    s.group(label+'.Gangway')
    for k in (-1,1):
        terminal=(idx==0 and k<0) or (idx==5 and k>0)
        if not terminal:
            for j in (-1,1):
                b(j*1.086,k*8.673,1.148,.876,.151,2.297,'b5_sand')
                b(j*.658,k*8.597,1.045,.055,.126,2.102,'b5_inox')
            b(0,k*8.68,2.195,1.44,.159,.266,'b5_sand')
        else:
            b(0,k*8.727,1.13,3.003,.18,2.307,'sq_black')
            for j in (-1,1):
                b(1.095*j,k*8.845,.427,.36,.13,.112,'sq_bulb' if k>0 else 'sq_stripe')
                b(.851*j,k*8.835,1.318,.779,.113,1.04,'sq_smoke')
                b(.662*j,k*8.531,1.218,.077,.098,2.168,'b5_signal')
            b(0,k*8.84,1.235,.672,.193,1.855,'sq_rib')
            b(0,k*8.946,1.271,.544,.042,1.057,'sq_smoke')
            b(0,k*8.883,2.054,1.811,.069,.263,'sq_black')
            sign(s,font,'中環' if k==1 else '九龍',xyz(0,k*8.929,2.054),(-k,0),1.26,.169,'sq_dot',.006)
    if idx<5:
        b(0,8.93,-.063,1.394,.443,.152,'b5_bead')
        for t in range(5):
            p=8.756+t*.087
            for j in (-1,1):
                b(j*.71,p,1.07,.136+.043*(t%2),.094,2.208,'b5_fibre')
            b(0,p,2.135,1.49,.094,.125+.043*(t%2),'b5_fibre')
