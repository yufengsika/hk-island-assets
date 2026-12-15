"""Resolve circulation at the boundary of the inherited towers and the new public floors."""
import numpy as np, math
import shapely as S
from shapely.geometry import Polygon
import survey, exchange_rooms as xr, meshkit, lobbies
from survey import grid,region,SHAFT
from survey3d import toaxis,togrid
from lobbies import Frame
from buildings import excise

def legacy(key):
    if key=='E2':
        return Polygon([xr._pt(x,y)[:2] for x,y in ((51.965,14.29),(55.635,14.29),(55.635,17.991),(51.965,17.991))])
    return Polygon([meshkit.mxy(x,y)[:2] for x,y in ((60.04,83.477),(63.36,83.477),(63.36,86.023),(60.04,86.023))])

def fit_existing(tag,name,v,f,mi,attrs):
    if tag=='ROOMS.Exchange':
        if name.startswith('EX_CAR_E2_') and (name.endswith('_L') or name.endswith('_R')):
            v=v.copy()
            v[:,:2]+=(1 if name.endswith('_R') else -1)*np.asarray(xr._vec(.84,0))
        if np.max(v[:,2])>67 and np.min(v[:,2])<71:
            q=v.copy()
            q[:,:2]=(q[:,:2]-survey.OFFSET)@survey.R
            a,b,c,d=SHAFT['E2']
            q,f,mi=excise(q,f,mi,[a-.005,b-.004,67.00],[c+.005,d+.004,71.4])
            q[:,:2]=q[:,:2]@survey.R.T+survey.OFFSET
            v=q
    elif tag=='ROOMS.IFC2lift':
        if name.startswith(('ground /','carG /')):
            v=v.copy()
            offs=.759 if name.endswith('R') else -.759
            v[:,:2]+=offs*np.array([math.cos(meshkit.angle),math.sin(meshkit.angle)])
        if name.startswith('02.01'):
            q=toaxis(v)
            q,f,mi=excise(q,f,mi,(60.962,83.376,63.297),(62.438,83.795,65.854))
            v=togrid(q)
    elif tag=='ROOMS.IFC2office':
        q=toaxis(v)
        q,f,mi=excise(q,f,mi,(52.987,56.94,126.016),(65.042,57.338,129.393))
        v=togrid(q)
    return v,f,mi

def build(s):
    # Keep the full 15F office slab at 67.1797 mPD. Shorten only the dropped
    # ceiling and upper fittings inside the new 63.30 m Exchange lobby.
    for name,group in s.groups.items():
        if name.startswith('HK.04.Interiors.E2.63m30.'):
            for b in group.values():
                v,_=b.arr()
                roof=v[:,2]>66.25
                v[roof,2]=66.25+.514*(v[roof,2]-66.25)
    d=Frame(s,*xr._pt(53.8,14.29),0,xr.ROT)
    d.group('E2.1F_to_15F.Express')
    lo,hi=17.238,67.172
    for sign in (-1,1):
        d.box(sign*1.728,1.85,(lo+hi)*.5,.205,3.681,hi-lo,'lob_onyxEdge')
        d.box(sign*1.592,1.91,(lo+hi)*.5,.093,.219,hi-lo,'lob_guide')
        for i in range(13):
            d.box(sign*1.616,1.946,18.01+i*3.92,.158,.447,.098,'lob_nickel')
    d.box(0,3.606,(lo+hi)/2,3.601,.151,hi-lo,'lob_onyxEdge')
    for a,b in [(lo,63.30),(65.922,hi)]:
        d.box(0,.086,(a+b)/2,3.591,.159,b-a,'lob_redstone')
    g=d.sub(0,0,63.30)
    lobbies.lift_front(g,0,True,True)
    d.group('E2.1F_to_15F.ChangeCar')
    lobbies.cabin(g,0,True)
    for k in (-1,1):
        g.box(k*1.814,-.06,1.843,.241,.21,3.67,'lob_redstone')
    g.box(0,-.024,3.472,3.88,.333,.301,'lob_bronze')
    g.box(0,-.212,3.429,2.224,.049,.035,'lob_warm')
    g.cam('E2.Direct_stop',(1.2,-6.13,1.635),(.005,1.22,1.37),27)
    # The original office ring is behind a 212 mm core wall. Rebuild the
    # opened return using the measured angle, with continuous free floor.
    part=Polygon([meshkit.mxy(x,y)[:2] for x,y in ((52.94,57.09),(65.06,57.09),(65.06,63.07),(52.94,63.07))])
    piece=part.difference(region(*SHAFT['F2']))
    s.group('HK.04.Interiors.F2.ExchangeOfficeLanding')
    survey.plate(s,piece,125.81,126.,'lob_sand')
    survey.plate(s,piece,129.407,129.566,'lob_onyxEdge')
    a,b=meshkit.mxy(61.7,84.75)[:2]
    q=Frame(s,a,b,63.30,meshkit.angle)
    q.group('F2.63m30.Direct_stop')
    # The car is parked on the lower floor. Here the hall leaves protect the empty well.
    for k in (-1,1):
        q.box(.367*k,-1.112,1.249,.721,.073,2.476,'lob_inox')
        q.box(.707*k,-1.176,1.254,.043,.046,2.488,'lob_nickel')
        q.box(1.137*k,-1.286,1.817,.806,.135,3.635,'lob_wood')
        q.box(.796*k,-1.31,1.293,.106,.154,2.644,'lob_onyx')
        q.box(1.613*k,-1.321,2.159,.138,.167,4.30,'lob_inox')
    q.box(0,-1.302,3.373,1.727,.154,1.511,'lob_pearl')
    q.box(0,-1.397,3.12,1.185,.069,.083,'lob_warm')
    q.box(0,-1.216,-.072,1.546,.39,.144,'lob_nickel')
    q.cam('F2.Direct_stop',(1.56,-8.8,1.653),(0,-1.318,1.58),27.4)
    # Arrival carpet and directional relief in the original transfer geometry.
    base=Frame(s,-102,-113,63.3,lobbies.BEARING)
    base.group('E2.63m30.TransferCarpet')
    lobbies.corridor(base,[(-11.611,-10.844),(-13.898,-10.844),(-13.898,-15.31),(-9.123,-15.86)])
    u,v=(np.array(q.p(0,-4.57)[:2])-survey.OFFSET)@survey.R
    base.group('F2.63m30.TransferCarpet')
    lobbies.corridor(base,[(survey.M+8.21,3.64),(survey.M+8.21,8.452),(u,8.452),(u,v)])
    print('TRANSFER',s.ground,'IFC office at 126.0','E2 15F at',xr.office('E2')[0]+.04,'grade above',63.30+3.835,flush=True)
