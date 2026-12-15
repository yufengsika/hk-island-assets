"""Fixed room lighting for the as-modelled ceilings. No camera-attached light."""
import math
import exchange_rooms as xr,meshkit
from lobbies import Frame,BEARING,SPAN
from survey import grid
def build(s):
    s.rooms=[]
    s.mat('fit_milk','fcf0d8',rough=.35,emit=1.77)
    s.mat('fit_pearl','effaf8',rough=.31,emit=1.71)
    s.mat('fit_slat','544435',metal=.46,rough=.35)
    s.mat('fit_housing','394147',metal=.7,rough=.34)
    s.mat('fit_al','b0aba0',metal=.68,rough=.27)
    ivory=(1.,.811,.595); ice=(.816,.923,1.);sun=(1.,.936,.789)
    def strip(key,site,span,depth,power,c,angle=0,drop=.15,show=True):
        x,y,z=site
        if show:
            s.group(('WK.' if key.startswith('01') else 'HK.')+key[:2]+'.Lighting.'+key[3:])
            def b(u,v,h,w,d,t,m):
                s.box((x+u*math.cos(angle)-v*math.sin(angle),y+u*math.sin(angle)+v*math.cos(angle),z+h),(w,d,t),m,angle)
            if drop>.39:
                for k in [-1,1]:
                    b(k*span*.426,0,.083+drop/2,.034,.032,drop,'fit_al')
            b(0,0,.102,span+.129,.357,.139,'fit_housing')
            b(0,0,.062,span+.058,.29,.108,'fit_al')
            b(0,0,.029,span,.231,.057,'fit_pearl' if c==ice else 'fit_milk')
        s.rooms.append((key+'_%03d'%len(s.rooms),(x,y,z-.058),(span,depth),power,c,angle))
    # IFC's public floor and the separate end of each Exchange lift lobby.
    for tag,z,uu,vv,h in [('E2',63.30,-11.,-6.,3.34),('E2',112.,-2.19,-5.57,3.95),
                         ('E2',98.,-5.,-6.137,3.95),('F2',63.3,SPAN+6.12,-1.21,3.39),
                         ('F2',112.,SPAN+6.54,5.426,3.95),('F2',140.,SPAN+3.42,-4.59,3.83)]:
        for i in (-1,1):
            x,y=grid(uu,vv+2.14*i)
            strip('04.'+tag+'_'+str(z),(x,y,z+h),3.39,1.37,172,ivory if tag=='E2' else sun,BEARING)
    a,b=meshkit.mxy(61.7,84.75)[:2]
    f=Frame(s,a,b,63.30,meshkit.angle)
    for i,y in enumerate((-2.83,-6.81,-10.591,-14.485,-18.43,-22.4,-26.4)):
        strip('04.IFC_Express',f.p(.14,y,3.523),3.836,1.545,201,sun,meshkit.angle,drop=.65)
    for k in (20.,27.,34.):
        x,y=grid(SPAN+k,8.452)
        strip('04.IFC_Transfer',(x,y,66.821),3.781,1.952,222,sun,BEARING,drop=.69)
    for x,y in [(53.8,11.61),(53.8,8.03),(50.1,9.23)]:
        strip('04.Exchange_Relay',xr._pt(x,y,66.584),3.15,2.213,171,ivory,xr.ROT)
    # The fitted inherited rooms already have linear luminaire meshes.
    for x,y,z,length,width,power in [(46.7,26.13,9.115,4.9,2.1,546),(55.19,25.73,9.11,5.44,2.15,600),
                              (62.552,26.84,9.788,5.44,2.29,477),(87.56,-33.,15.087,7.66,3.99,633),
                              (87.49,-26.771,16.57,7.56,4.12,684),(85.131,5.225,18.001,7.65,5.62,775),
                              (78.954,1.66,17.2,7.,4.8,546)]:
        strip('04.Exchange_Public',xr._pt(x,y,z),length,width,power,ivory,xr.ROT,show=False)
    for x in (69.68,77.046,84.721,92.384,100.125):
        for y in (-30.,-21.6):
            strip('04.Exchange_Office',xr._pt(x,y,xr.office('E1')[0]+2.933),5.83,5.07,374,sun,xr.ROT,show=False)
    # Bottom-lit portal and suspended rafts at the rail concourses.
    for i in range(15):
        x=399+i*12.
        for k in (-1,1):
            strip('01.Platform09',(x,2335+k*11.61,348.61),8.17,2.17,2392.,sun,show=False)
            if i%2:
                strip('01.Departures',(x,2335+k*16.72,338.214),7.8,1.72,858.,ivory,drop=11.43)
    for i in range(10):
        x=482.14+i*9.24
        for y in (-659.177,-650.66):
            strip('07.Queensway',(x,y,169.777),6.33,2.15,573.,sun,show=False)
    # Open the suspended vault with stripwork rather than a camera fill.
    for x in (14.34,57.87):
        for y in (-476.,-447.,-416.,-386.):
            strip('06.B5',(x,y,-2.3),5.,4.25,1621.,ice,show=False)
    # Elements is illuminated locally. Decorative incandescent bars remain in the model.
    for z in (11.19,17.26,23.33,29.40):
        for x in (52.4,65.91,80.35,94.67,109.54):
            for y in (2010.612,2043.87):
                strip('01.Elements_Shops',(x,y,z-.885),9.816,3.622,907.,ivory,show=False)
        for x in (47.922,68.231,85.17,103.49,121.93):
            strip('01.Elements_Atrium',(x,2027.174,z-.921),6.387,4.194,681.,sun,math.pi/2,drop=.4)
    for x,y in [(121.99,2036.27),(83.364,2011.26),(98.68,2037.),(118.75,2007.357)]:
        strip('01.ICC_Desk',(x,y,40.26),5.13,5.27,1891.,ivory,.741,drop=2.5)
    for i,y in enumerate((2119.43,2126.48,2131.14)):
        strip('01.SouthKeel',(504.795,y,10.12),8.455,3.39,582.,sun,show=False)
    strip('01.ExpressUpper',(504.795,2142.61,335.27),7.173,2.453,645.,ivory,show=False)
    for i,y in enumerate([817.27,826.52,833.62]):
        strip('09.Arrivals',(-1204.,y,7.713),7.747,3.078,596.,sun,show=False)
        strip('09.Mezzanine',(-1201.71,y,12.844),7.492,3.274,499.,ivory,show=False)
        strip('09.Dining',(-1135.75,y,6.537),5.38,3.179,290.,ivory,show=False)
    print('LIGHTING',len(s.rooms),'ceiling and service circuits',flush=True)
