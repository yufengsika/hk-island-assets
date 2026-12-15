"""Elements western arcade. Retail reveals, concourse apron, information desk,
escalator returns and floor signage are separate from the ICC shell."""
import math
from wayfinding import _Type
from square import sign
from icc import group
LEVELS=(5.13,11.19,17.26,23.33,29.4)
def build(s,g):
    for tag,c,m,r in [('linen','d1bfa6',.08,.41),('rose','804538',.19,.32),('maple','ac6d42',.13,.45),
                          ('text','f3e4be',.24,.24),('sea','295e62',.26,.27),('stone','afa59a',.22,.35),
                          ('trim','9a704d',.71,.27),('agate','473c37',.22,.26),('back','122a32',.17,.4),
                          ('steel','aba598',.71,.29),('groove','484847',.18,.48)]:
        s.mat('em_'+tag,c,metal=m,rough=r)
    s.mat('em_glow','ffe9be',emit=1.12,rough=.29)
    s.mat('em_directions','ffbb6f',emit=.58,rough=.29)
    B=s.box
    font=_Type()
    try:
        for i,z in enumerate(LEVELS[:-1]):
            group(s,'Elements.Circulation.'+str(i))
            # The last 13 cm to each transfer floor used to be open.
            for j in (-1,1):
                yy=2019.05+5.56*i+j*.98
                out=63.079 if not i%2 else 52.462
                B((out,yy,LEVELS[i+1]-.024),(.465,1.715,.093),'icc_trim')
                for t in range(5):
                    B((out+.053*(t-2),yy,LEVELS[i+1]+.026),(.026,1.51,.009),'em_groove')
            for y in (2015.41,2039.53):
                B((84.37,y,z+.006),(76.74,.052,.012),'em_trim')
                for j in range(42):
                    x=47.07+1.81*j
                    B((x,y,z+.004),(.015,7.54,.008),'em_steel')
            # Inlaid cross joints, flanking bronze guide edges and stone expansion joints.
            for j in range(24):
                x=64.22+j*2.54
                B((x,2027.43,z+.003),(.016,14.32,.006),'em_groove')
            for y in (2020.29,2025.57,2029.40,2034.59):
                B((93.43,y,z+.003),(60.41,.026,.006),'em_steel')
            for x in (70.41,96.77,116.2):
                B((x,2027.43,z+5.359),(.64,21.18,.366),'em_trim')
                for k in (-1,1):
                    B((x+.225*k,2027.43,z+5.14),(.069,20.85,.089),'em_glow')
            for k in (-1,1):
                yy=2027.21+18.86*k
                for j in range(11):
                    x=51.53+7.16*j
                    rich=i==0 and j<6
                    group(s,'Elements.Gallery.%d.%s'%(i,'N' if k>0 else 'S'))
                    for side in (-1,1):
                        B((x+3.538*side,yy+k*1.645,z+2.19),(.151,3.285,4.406),'em_steel')
                        B((x+side*2.212,yy-.09*k,z+.07),(2.343,.257,.14),'em_steel')
                        B((x+side*1.073,yy-.063*k,z+2.15),(.042,.152,4.201),'em_trim')
                        # Depth behind glass. A low cabinet with a smaller raised case.
                        B((x+2.161*side,yy+.765*k,z+.313),(1.804,.835,.615),'em_maple' if (j+i)%2 else 'em_linen')
                        B((x+2.161*side,yy+.765*k,z+.646),(1.856,.89,.062),'em_trim')
                        B((x+2.161*side,yy+.765*k,z+.69),(1.25,.652,.055),'em_steel')
                        for t in (-1,0,1):
                            xx=x+2.161*side+.368*t
                            hh=.28+.086*((j+2*t+side)%4)
                            col=['em_rose','em_maple','em_back','em_text','em_sea'][(j+side+i+t)%5]
                            B((xx,yy+.798*k,z+.71+hh/2),(.245,.271,hh),col,yaw=t*.19)
                            if rich:
                                B((xx,yy+.798*k,z+.714+hh),(.272,.291,.036),'em_trim',yaw=t*.19)
                                B((xx,yy+.632*k,z+.839),(.112,.026,.063),'em_glow')
                        if rich:
                            for m in range(5):
                                p=x+side*1.525+m*.345*side
                                B((p,yy+2.705*k,z+2.631),(.163,.208,3.34),'em_maple')
                            for q in (.94,1.66,2.381,3.1):
                                B((x+1.851*side,yy+2.273*k,z+q),(2.65,.69,.103),'em_linen')
                                B((x+1.851*side,yy+2.04*k,z+q-.072),(2.45,.066,.042),'em_glow')
                    if i==0:
                        title=(('茶室','金工','洋行','藥房','書店','冰室') if k>0 else ('餅家','鐘錶','香水','花店','眼鏡','皮具'))[j%6]
                        B((x,yy-.554*k,z+4.777),(6.55,.112,.843),'em_back' if j%2 else 'em_rose')
                        sign(s,font,title,(x,yy-.632*k,z+4.775),(k,0),3.71,.51,'em_glow',.007)
            if i>0:continue
            group(s,'Elements.StreetInformation')
            # Two concierge islands sit off the public escalator landing.
            for side in (-1,1):
                x=81.5;y=2027.5+side*5.25
                B((x,y,z+.47),(7.56,1.174,.941),'em_maple')
                B((x,y,z+.071),(7.84,1.35,.142),'em_steel')
                B((x,y,z+.949),(7.99,1.391,.131),'em_linen')
                for j in range(42):
                    B((x-3.667+j*.179,y-side*.61,z+.495),(.115,.102,.655),'em_trim')
                for dx in (-2.46,0.,2.46):
                    B((x+dx,y,z+1.047),(.394,.248,.041),'em_back')
                    B((x+dx,y,z+1.219),(.124,.084,.358),'em_steel')
                    B((x+dx,y,z+1.384),(.699,.073,.399),'em_groove')
                    B((x+dx,y-.038*side,z+1.377),(.659,.018,.36),'em_sea')
            for x in (71.01,105.37):
                B((x,2027.432,z+3.893),(.226,8.747,1.276),'em_back')
                for j in (-1,1):
                    B((x,2027.43+j*3.86,z+4.972),(.073,.064,1.253),'em_trim')
                B((x-.141,2027.43,z+3.317),(.057,8.44,.063),'em_directions')
                sign(s,font,'西九龍   九龍站',(x-.144,2027.43,z+4.073),(0,-1),6.49,.481,'em_glow',.007)
                sign(s,font,'KOWLOON   /   09',(x-.144,2027.43,z+3.611),(0,-1),6.55,.216,'em_text',.006)
            for x in (66.47,90.41,117.26):
                for side in (-1,1):
                    y=2027.5+side*5.92
                    B((x,y,z+.31),(2.41,1.63,.644),'em_agate')
                    B((x,y,z+.627),(2.485,1.682,.096),'em_steel')
                    for j in range(7):
                        B((x,y-side*(.966+.093*j),z+.437),(2.435,.079,.074),'em_maple')
                    for j in range(51):
                        a=j*2.399963
                        u=.97*math.sin(a*.28);v=.627*math.cos(a*.59)
                        p=(x+u,y+v,z+.671)
                        tip=(x+u+.263*math.sin(a),y+v+.22*math.cos(a),z+1.1+.48*math.sin(.47*j)**2)
                        b=(x+u+.068*math.cos(a),y+v-.068*math.sin(a),z+.97)
                        c=(x+u-.068*math.cos(a),y+v+.068*math.sin(a),z+.97)
                        s.face([p,b,tip,c],'canopy_%02d'%(j%9))
        group(s,'Elements.TerraceTrellis')
        for x in (129.139,160.362):
            for i in range(4):
                y=2090.16+4.91*i
                s.rod((x,y,29.4),(x,y,33.98),.138,'em_steel',8)
            B((x,2097.45,34.12),(.53,16.81,.463),'em_trim')
            for j in range(48):
                B((x,2089.05+.351*j,34.336),(4.374,.142,.169),'em_maple')
        for k in (-1,1):
            cx=144.673+k*10.781
            B((cx,2097.8,29.672),(2.653,13.49,.52),'em_stone')
            B((cx,2097.8,29.97),(2.424,13.36,.173),'icc_foliage')
    finally:font.close()
