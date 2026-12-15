"""Shared bay positions for Blender and WebGL. Traffic stays out of crossings."""
from exchange_floor import BAYS,PASS,ROT,BASE,STREET,KERB,xy
from math import sin,cos,hypot,pi
from shapely.geometry import Polygon,Point,LineString
import shapely as S

def placements(marks):
    ex=marks['exchange']
    obstacles=marks.get('obstacles',[])
    fixed=[Polygon(p).buffer(.025) for p in marks['newWalls'] if len(p)>=3 and min(x for x,y in p)<-32]
    if not fixed:raise RuntimeError('Missing surveyed Exchange walls')
    fence=S.union_all(fixed)
    def hit(x,y,pad=.46):
        for shape in obstacles:
            ax,ay,w,d,r=shape[:5];t=shape[5] if len(shape)>5 else 'box'
            u=x-ax;v=y-ay
            if abs(u)>w+d+pad or abs(v)>w+d+pad:continue
            if t=='circle':
                if hypot(u,v)<w+pad:return True
            elif abs(u*cos(r)+v*sin(r))<w+pad and abs(v*cos(r)-u*sin(r))<d+pad:return True
        return False
    duty=[];spacing=[];openings=[]
    for i,(x,lo,hi,r) in enumerate(BAYS):
        if i in (3,5,7,9):
            strips=[(x+.061,6.17),(x-.102,8.35),(x+.092,3.08),(x,-1.04),(x,-4.31)]
        else:
            strips=[(x-r+.97,9.254),(x+r-.915,4.22),(x-r+.97,2.923),(x+r-.961,2.83),(x-r+1.17,-5.92)]
        for j,(a,b) in enumerate(strips):
            if not lo+1<b<hi-.992 or abs(b-PASS[i])<1.848:continue
            X,Y=xy(a,b)
            if hit(X,Y,.461) or fence.distance(Point(X,Y))<.517:continue
            if any(hypot(X-q[0],Y-q[1])<1.062 for q in duty):continue
            if j>2 and i not in (2,4,8):continue
            yaw=ROT+(-pi*.518 if a<x else pi*.51)+.51*sin(i*1.123+j*8.137)
            duty.append([round(X,4),round(Y,4),KERB+.003,round(yaw,5),i*3+j,.929+.021*((i+j*4)%6)])
    buses=[]
    for i,width,axis in ex['axes']:
        (a,b),(u,v)=axis
        # Keep the four marked crossings and a 1.75 m envelope clear.
        if i not in (1,3,5,7,9):continue
        d=hypot(a-u,b-v)
        if d<14.6 or width<3.45:continue
        assert i<len(BAYS)-1
        lo,hi=max(BAYS[i][1],BAYS[i+1][1])+.72,min(BAYS[i][2],BAYS[i+1][2])-.72
        t=max(PASS[i],PASS[i+1])
        if hi-t<14.3:continue
        stop=min(hi-1.05,max(t+13.914,11.89+.414*(i%4)))
        cy=stop-6.0
        left=BAYS[i][0]+BAYS[i][3]
        right=BAYS[i+1][0]-BAYS[i+1][3]
        cx=(left+right)*.5
        body=Polygon([xy(cx+e,cy+t) for e,t in [(-1.344,6.09),(1.344,6.09),(1.344,-6.09),(-1.344,-6.09)]])
        gap=body.distance(fence)
        if gap<.144:continue
        assert cy-6.09>lo and cy+6.09<hi
        if any(hit(*xy(cx+u,cy+v),.198) for u in (-1.34,0,1.34) for v in [-6.+.5*i for i in range(25)]):continue
        X,Y=xy(cx,cy)
        buses.append([round(X,4),round(Y,4),STREET+.011,round(ROT+pi/2,6),i])
        spacing.append(round(gap,3))
        openings.append(round(cy-6.09-t,3))
    ex.update(waiting=duty,buses=buses,sideClearance=spacing,crossingGap=openings)
    print('EXCHANGE PARKED',len(buses),len(duty),'wall gaps',spacing,'crossings',openings,flush=True)
    assert len(buses)>=2 and min(openings)>1.4 and len(duty)>5
