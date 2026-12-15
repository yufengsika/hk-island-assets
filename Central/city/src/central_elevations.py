"""Second-stage Central elevations. All output remains inside existing roof datums.

Stock footprints come from the same LandsD perimeter as buildings.stock.
Measured towers use the actual mesh section at their floor breaks instead.
The shop and equipment details are interpretations, not surveyed internals.
No textures, logos, photography or off-project assets used by the builder.

Visual research
https://commons.wikimedia.org/wiki/File:Chater_House_2008.jpg
https://commons.wikimedia.org/wiki/File:HK_中環_Central_干諾道中_Connaught_Road_Central_香港交易廣場_Exchange_Square_facade_May_2026_RA7P_01.jpg
https://commons.wikimedia.org/wiki/File:HK_中環_Central_康樂廣場_Connaught_Place_GPO_General_Post_Office_facade_October_2019_SS2.jpg
https://commons.wikimedia.org/wiki/Category:Buildings_in_Connaught_Road_Central
"""
import math
from math import pi,sin,cos,hypot,tau
import numpy as np
from meshkit import table,ml,mxy,angle
from survey3d import read3d,toaxis
table([
 ('CE_Mica','a78978',.38,.16,0,1,'stone'),('CE_Quoin','78594d',.32,.29),
 ('CE_Sand','c9bfb4',.51,.05,0,1,'stone'),('CE_Metal','a5afb0',.31,.56),
 ('CE_Sill','c8cbc4',.26,.56),('CE_Well','202f34',.53,.19),
 ('CE_Stone','908579',.46,.12,0,1,'stone'),('CE_Lime','d6d3c6',.46,.08),
 ('CE_Ally','686f71',.28,.61),('CE_Bronze','8a6545',.31,.61),
 ('CE_Coral','9e6850',.53,.15),('CE_Grey','636964',.56,.24),
 ('CE_Vent','384649',.46,.39),('CE_Light','ffdfaf',.39,.06,.57),
 ('CE_Porcelain','dfdcd4',.31,.19),('CE_Ash','8c9490',.65,.07)
])
# Colourway, high-sun glazing, cooler glazing, recessed edge, spandrel and blade.
GLASS={
 'cove':('748a91','506774','354b55','CE_Mica','CE_Quoin'),
 'marine':('6b899b','486879','2f4653','CE_Metal','CE_Sill'),
 'bronze':('937a60','67584b','463c34','CE_Bronze','CE_Quoin'),
 'pearl':('829598','617775','435253','CE_Porcelain','CE_Sill'),
 'jade':('678882','496665','30494a','CE_Sand','CE_Ally'),
 'blue':('577b91','3a5a70','243b51','CE_Ally','CE_Metal'),
 'smoke':('74838a','4f5e67','344047','CE_Stone','CE_Well'),
 'old':('738283','526065','363f42','CE_Lime','CE_Sand'),
 'hotel':('796850','534737','403831','CE_Bronze','CE_Quoin'),
 'sky':('8cabb5','618799','415f71','CE_Sill','CE_Metal')
}
for family,items in GLASS.items():
    for i,h in enumerate(items[:3]):
        table([('CE_'+family+str(i),h,.186+.042*i,.40-.037*i,0,1,'mirror',.39)])
def tint(family,row,span,side):
    # Solar reflection changes in coherent floors and adjoining suites.
    k=sin(row*.263+side*1.18)+.58*cos(span*.65+row*.116)+.36*sin(side*.57+span*.89)
    return 'CE_'+family+str(0 if k>.71 else 2 if k<-.84 else 1)

# Survey body parameters align with building.fins. No second primary grid.
SURVEY={
 '3434916064':(88,21.4,182.,42,'cove'), '3433916108':(88,21.4,182.,42,'cove'),
 '3424916181':(72,21.4,138.5,31,'cove'),
 '3421316246':(96,36.6,194.8,39,'marine'), '3445416270':(148,45.3,391.3,83,'sky'),
 '3423516385':(80,26,203.,48,'pearl'), '3418416414':(72,28.,160.,37,'pearl'),
 '3410816072':(72,19.4,143.93,29,'jade'), '3413016183':(72,20.4,134.32,27,'pearl')
}
# Each selection follows the long, street-facing edges of a real building record.
NEAR={
 '3446816065':'post','3429316152':'forum','3437915919':'marine','3430115966':'smoke',
 '3442415907':'bronze','3445915874':'hotel','3436015848':'bronze','3442015820':'old',
 '3429815844':'bronze','3426015892':'jade','3414516134':'marine','3416316112':'old',
 '3410016249':'blue','3421216047':'pearl','3427815992':'smoke','3398216188':'sky',
 '3418516083':'old','3422016110':'old','3421116068':'blue','3423416091':'old',
 '3427816032':'smoke','3428716020':'old','3425416065':'old','3409416156':'market',
 '3436515923':'marine','3413416187':'pearl','3438015847':'bronze','3412016077':'jade',
 '3421916245':'pearl','3401416277':'old','3405516304':'smoke',
 '3406516298':'old','3407616290':'old','3408616283':'old','3406216242':'old',
 '3396016363':'old','3401516413':'pearl','3398616347':'old','3400616335':'old'
}
FAR={
 '3447515691':'truss','3468315577':'diagrid','3458315630':'marine','3468115836':'sky',
 '3471615826':'pearl','3479515799':'blue','3474915699':'sky','3463015827':'pearl',
 '3484015757':'smoke','3482115673':'bronze','3486415616':'fold','3491115582':'fold',
 '3494315688':'bronze','3508215732':'blue','3505215628':'marine','3509915604':'marine',
 '3495815469':'old','3508215440':'smoke','3526315752':'marine','3586915639':'pearl',
 '3574915637':'marine','3580615718':'pearl','3593215701':'centralplaza',
 '3606215699':'bronze','3572615716':'jade','3594815781':'sky','3461315919':'old',
 '3454715722':'old','3463615510':'marine','3457815511':'pearl','3507115501':'old'
}
EXCLUDED={'3467216382','3428516348','3444516024','3432516207','3432516118','3436216090'}
LAYER='06 幕牆 / Central detailing'
def _span(a,b,n):
    for j in range(n):
        yield a+(b-a)*j/n,a+(b-a)*(j+1)/n

def _strip(m,p,a,b,z0,z1,t,k):
    if b-a<.01 or z1-z0<.01:return
    m.quad(p(a,t,z0),p(b,t,z0),p(b,t,z1),p(a,t,z1),k)

def _ledge(m,p,a,b,z,thick,front,k,behind=.022):
    # A projecting blade has three visible faces and an independent underside.
    _strip(m,p,a,b,z,z+thick,front,k)
    m.quad(p(a,behind,z),p(b,behind,z),p(b,front,z),p(a,front,z),'CE_Well')
    m.quad(p(a,front,z+thick),p(b,front,z+thick),p(b,behind,z+thick),
           p(a,behind,z+thick),k)

def _fin(m,p,x,w,lo,hi,depth,k,back=.038):
    a=x-w/2;b=x+w/2
    _strip(m,p,a,b,lo,hi,depth,k)
    m.quad(p(a,back,lo),p(a,depth,lo),p(a,depth,hi),p(a,back,hi),'CE_Well')
    m.quad(p(b,depth,lo),p(b,back,lo),p(b,back,hi),p(b,depth,hi),'CE_Ally')

def _edges(g,focus,far=False):
    """Preserve setbacks and mitres. Merge only almost-collinear consecutive
    vertices, and never build across an open courtyard or through a corner.
    """
    loops=[g] if g.geom_type=='Polygon' else list(g.geoms)
    choices=[]
    for poly in loops:
        if poly.geom_type!='Polygon' or poly.area<40:continue
        q=list(poly.exterior.coords)[:-1]
        signed=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))
        if signed<0:q=q[::-1]
        # Simplify to a 25 mm chord tolerance. Circular corners keep their shape.
        for _ in range(6):
            keep=[];changed=False
            for j,b in enumerate(q):
                a=keep[-1] if keep else q[j-1];c=q[(j+1)%len(q)]
                X=c[0]-a[0];Y=c[1]-a[1];L=hypot(X,Y)
                if L>.01 and abs(X*(b[1]-a[1])-Y*(b[0]-a[0]))<.025*L and len(q)>4:
                    if (b[0]-a[0])*(b[0]-c[0])+(b[1]-a[1])*(b[1]-c[1])<0:
                        changed=True;continue
                keep.append(b)
            if len(keep)<3 or not changed:break
            q=keep
        for a,b in zip(q,q[1:]+q[:1]):
            x,y=a[:2];dx=b[0]-x;dy=b[1]-y;L=hypot(dx,dy)
            if L<(5.6 if far else 3.44):continue
            c=dx/L;s=dy/L
            def pt(t,r,z,x=x,y=y,c=c,s=s):return (x+c*t+s*r,y+s*t-c*r,z)
            # Face visibility from the approach, Island foreshore and Connaught
            # Road route. A high score spends the detailing budget on this side.
            score=-1.
            for px,py in focus:
                vx=px-x-.5*dx;vy=py-y-.5*dy
                score=max(score,(vx*s-vy*c)/max(1.,hypot(vx,vy)))
            choices.append((L*(.56+max(-.5,score)),L,pt,score))
    return sorted(choices,key=lambda q:-q[0])

def _cell(m,p,a,b,lo,hi,face,depth,frame):
    # Recessed pane, two jambs, angled head and sill. All four returns are
    # dimensional rather than a painted rectangle on the original facade.
    left=a+.078;right=b-.078;h=hi-.065;l=lo+.058
    _strip(m,p,left,right,l,h,.059,face)
    m.quad(p(a,depth,lo),p(left,.059,l),p(left,.059,h),p(a,depth,hi),'CE_Well')
    m.quad(p(right,.059,l),p(b,depth,lo),p(b,depth,hi),p(right,.059,h),'CE_Ally')
    m.quad(p(a,depth,hi),p(left,.059,h),p(right,.059,h),p(b,depth,hi),'CE_Well')
    m.quad(p(a,depth,lo),p(b,depth,lo),p(right,.059,l),p(left,.059,l),frame)

def _base(m,p,L,z0,z1,family,level):
    # Cased lobbies and shadowed shop openings only on a clear street frontage.
    n=max(1,round(L/4.6))
    for j,(a,b) in enumerate(_span(.142,L-.142,n)):
        _cell(m,p,a+.05,b-.044,z0+.272,z1-.388,tint(family,0,j,level),.36,'CE_Sill')
        _fin(m,p,a+.036,.106,z0+.14,z1-.081,.390,'CE_Metal')
        _fin(m,p,(a+b)*.5,.044,z0+.28,z1-.399,.137,'CE_Ally')
        if b-a>3.5:
            _strip(m,p,a+.123,b-.120,z1-1.327,z1-1.249,.226,'CE_Sill')
    _ledge(m,p,.052,L-.052,z1-.336,.263,.491,'CE_Stone')
    _ledge(m,p,.037,L-.037,z0+.074,.170,.293,'CE_Stone')
    if L>9:
        _ledge(m,p,.647,L-.647,z1-.791,.077,.926,'CE_Metal')
        for a,b in _span(.85,L-.85,n):
            m.bar(p(a,.17,z1-.123),p(a,.852,z1-.741),.048,.059,'CE_Ally')

def _service(m,p,L,high,wide):
    """Service rails and extraction outlets are set DOWN from the top datum."""
    n=max(2,round((L-.55)/2.60))
    a=.219;b=L-.219
    z=high-1.483
    _ledge(m,p,a,b,z,.148,.535,'CE_Ally')
    for h in (.602,1.163):
        m.bar(p(a,.493,z+h),p(b,.493,z+h),.043,.035,'CE_Sill')
    for j in range(n+1):
        x=a+(b-a)*j/n
        m.bar(p(x,.493,z+.123),p(x,.493,z+1.197),.040,.046,'CE_Metal')
    if wide:
        for i,(u,v) in enumerate(_span(a+.042,b-.042,n)):
            if (i+1)%4==0:continue
            _strip(m,p,u+.023,v-.021,z+.164,z+1.234,.178,'CE_Vent')
            for j in range(5):
                _strip(m,p,u+.073,v-.073,z+.206+.186*j,z+.277+.186*j,.203,'CE_Metal')


def _aged(m,p,L,z0,z1,n,seed):
    N=max(1,round(L/3.48))
    bay=(L-.35)/N; pitch=(z1-z0)/n
    wall=('CE_Lime','CE_Sand','CE_Ash','CE_Stone')[seed%4]
    for i,(lo,hi) in enumerate(_span(z0,z1,n)):
        a=lo+.116*pitch;h=lo+.789*pitch
        _strip(m,p,.112,L-.112,lo,a,.235,wall)
        _strip(m,p,.112,L-.112,h,hi-.024,.235,wall)
        _ledge(m,p,.098,L-.098,a-.075,.073,.342,'CE_Sand',.211)
        for j in range(N):
            x=.175+j*bay
            _cell(m,p,x+.110,x+bay-.103,a,h,tint('old',i,j,seed),.243,'CE_Metal')
            _strip(m,p,x+.462*bay,x+.462*bay+.055,a+.065,h-.049,.131,'CE_Sill')
            _strip(m,p,x+.163,x+bay-.157,h-.442,h-.397,.142,'CE_Ally')
            if (i+2*j+seed)%6==0 and bay>1.90 and lo-z0>1.:
                u=x+bay-.747;v=x+bay-.148
                _strip(m,p,u,v,a+.046,a+.443,.580,'CE_Lime')
                m.quad(p(u,.177,a+.443),p(u,.580,a+.443),p(v,.580,a+.443),
                       p(v,.177,a+.443),'CE_Stone')
                for q in (u,v):
                    m.quad(p(q,.145,a+.046),p(q,.580,a+.046),p(q,.580,a+.443),
                           p(q,.145,a+.443),'CE_Ally')
                    m.bar(p(q,.216,a-.305),p(q,.506,a+.024),.034,.033,'CE_Ally')
                for d in (.117,.196,.275,.354):
                    _strip(m,p,u+.037,v-.044,a+d,a+d+.034,.586,'CE_Vent')
    for j in range(N+1):
        _fin(m,p,.175+bay*j,.216,z0,z1,.261,wall)
    if L>8:
        for u in (.304,L-.296):
            m.pipe(p(u,.327,z0),p(u,.327,z1),.041,'CE_Ash',6)
        for j in range(2,n,4):
            _ledge(m,p,L*.522,L-.261,z0+pitch*j,.172,.712,'CE_Sand')
            _strip(m,p,L*.53,L-.279,z0+pitch*j+.181,z0+pitch*j+.865,.688,'CE_smoke1')
            m.bar(p(L*.523,.689,z0+pitch*j+.92),p(L-.261,.689,z0+pitch*j+.92),.054,.063,'CE_Ally')

def _office(m,p,L,lo,hi,n,k,side,far,gid):
    family={'fold':'blue','diagrid':'blue','truss':'smoke','centralplaza':'marine'}.get(k,k)
    face=GLASS[family][3];blade=GLASS[family][4]
    hotel=k=='hotel'
    deep=.372 if hotel else .215
    step=(hi-lo)/n
    N=max(1,round((L-.24)/(5.70 if far else 3.72 if hotel else 3.09)))
    spans=list(_span(.157,L-.157,N))
    # A sequence of paired panes with separate transom profiles, rather than
    # a uniform rectangular colour grid. Grouped bays on the distant skyline.
    w=(L-.314)/N
    for j in range(N+1):
        x=.157+w*j
        _fin(m,p,x,.139 if hotel or j%4==0 else .074,lo,hi,deep+.031,blade)
    for i,(a,b) in enumerate(_span(lo,hi,n)):
        s=a+step*(.272 if hotel else .15 if k in ('blue','sky','marine') else .218)
        _strip(m,p,.126,L-.126,a+.024,s-.024,.168,face)
        _ledge(m,p,.142,L-.142,s-.084,.071,deep+.075,blade,.118)
        for j,(u,v) in enumerate(spans):
            mat=tint(family,i,j,side)
            if far:
                _strip(m,p,u+.039,v-.039,s,b-.018,.086,mat)
            else:
                _cell(m,p,u+.042,v-.042,s,b-.028,mat,deep,'CE_Metal')
                _strip(m,p,.5*(u+v)-.026,.5*(u+v)+.026,s+.053,b-.097,.137,'CE_Ally')
        if hotel and i>0:
            _ledge(m,p,.098,L-.098,a,.114,.822,'CE_Bronze')
            _strip(m,p,.121,L-.121,a+.187,a+.911,.775,'CE_hotel2')
            _strip(m,p,.121,L-.121,a+.911,a+.988,.792,'CE_Bronze')
        elif k=='fold' and (i//4)%2==0:
            a1=.58 if (i//4)%4 else .12
            _ledge(m,p,L*a1,L*(a1+.31),s+.225,.251,.971,'CE_Metal')
        if n>16 and i in (n//2,n-2) and not hotel:
            _strip(m,p,.167,L-.167,s+.046,b-.094,.27,'CE_Vent')
            for j in range(6):
                h=s+.18+(b-s-.22)*j/6
                _strip(m,p,.206,L-.206,h,h+.086,.322,'CE_Metal')
    if k=='diagrid' and L>18.:
        # The diagonals follow the land-record chamfers. This pass never
        # extends the tower apex, antennae or underlying volume.
        for j,(a,b) in enumerate(_span(lo,hi,6)):
            for s in (-1,1):
                x1=.35 if s<0 else L-.35;x2=L-x1
                m.bar(p(x1,.557,a+.534),p(x2,.557,b-.534),.530,1.091,'CE_Sill')
        for x in (.562,L-.562):
            _fin(m,p,x,1.116,lo,hi,.921,'CE_Sill')
    elif k=='truss' and L>15:
        for a,b in _span(.468,L-.468,max(1,round(L/14.))):
            m.pipe(p(a,.723,lo),p(a,.723,hi),.463,'CE_Sill',8)
            for j in range(5):
                z=lo+(hi-lo)*j/5
                m.bar(p(a,.94,z+.426),p((a+b)/2,.94,z+6.2),.417,.733,'CE_Sill')
                m.bar(p(b,.94,z+.426),p((a+b)/2,.94,z+6.2),.417,.733,'CE_Metal')
                m.bar(p(a,.94,z+6.05),p(b,.94,z+6.05),.511,.532,'CE_Sill')
    elif k=='centralplaza' and L>14:
        for x in (1.15,L-1.15):_fin(m,p,x,1.106,lo,hi,.692,'CE_Bronze')

def _arcade(m,p,L,lo,hi,market):
    """Postal arcade scallops and concrete sun screens, at stock datum."""
    base=lo+.133
    spring=lo+3.295
    shoulders=lo+5.723
    n=max(1,round(L/(5.65 if market else 8.7)))
    for j,(a,b) in enumerate(_span(.149,L-.149,n)):
        _strip(m,p,a+.033,b-.033,base,shoulders,.053,'CE_Well')
        _fin(m,p,a,.291,base,shoulders,.675,'CE_Sand')
        for x0,x1 in _span(a+.142,b-.125,3):
            _cell(m,p,x0+.052,x1-.053,base+.212,spring-.15,'CE_smoke2',.205,'CE_Metal')
        if market:continue
        def f(t):return spring+1.966*math.sqrt(max(0,1.-(2*t-1)**2))
        for t,u in _span(0.,1.,10):
            x=a+(b-a)*t;y=a+(b-a)*u
            m.quad(p(x,.812,f(t)),p(y,.812,f(u)),p(y,.812,shoulders),p(x,.812,shoulders),'CE_Porcelain')
            m.quad(p(x,.121,f(t)),p(y,.121,f(u)),p(y,.812,f(u)),p(x,.812,f(t)),'CE_Stone')
    for r,(a,b) in enumerate(_span(shoulders,hi,4 if market else 5)):
        N=max(2,round(L/(2.33 if r>1 else 2.81)))
        _ledge(m,p,.09,L-.09,a,.227,.873,'CE_Porcelain')
        if not market and r==1:
            _strip(m,p,.143,L-.143,a+.232,b-.073,.556,'CE_Lime')
            continue
        _strip(m,p,.144,L-.144,a+.269,b-.034,.143,'CE_smoke2')
        for q,t in _span(.164,L-.164,N):
            _fin(m,p,q,.199,a+.221,b-.045,.672,'CE_Porcelain',.132)
            _strip(m,p,q+.162,t-.107,b-.287,b-.219,.265,'CE_Ally')
    _ledge(m,p,.125,L-.125,hi-.288,.245,.788,'CE_Lime')

def _forum(m,p,L,lo,hi):
    """Folded inclined return with diamond bracing, confined to the Forum."""
    n=max(1,round(L/3.425))
    R=lambda z:.194+1.552*(z-lo)/(hi-lo)
    for j,(a,b) in enumerate(_span(.087,L-.087,n)):
        for k,(x,y) in enumerate(_span(lo,hi,5)):
            m.quad(p(a+.028,R(x),x),p(b-.027,R(x),x),p(b-.027,R(y),y),
                   p(a+.028,R(y),y),tint('jade',k,j,1))
            start,end=(a,b) if (j+k)%2==0 else (b,a)
            m.bar(p(start,R(x)+.077,x+.059),p(end,R(y)+.077,y-.058),.084,.119,'CE_Sill')
            m.bar(p(a,R(x)+.092,x+.064),p(b,R(x)+.092,x+.064),.054,.054,'CE_Metal')
        m.bar(p(a,R(lo)+.053,lo+.066),p(a,R(hi)+.053,hi-.062),.085,.105,'CE_Metal')
    _ledge(m,p,.076,L-.076,hi-.239,.209,1.822,'CE_Metal')


def _survey(world,b,gid,meta):
    """Use the real outside ray at each floor station of the measured skin."""
    from buildings import follow
    q=read3d(gid)
    if q is None:return
    v,f,_=q
    v=toaxis(v)
    n,z0,z1,levels,kind=SURVEY[gid]
    h=(z1-z0)/levels
    pts=v[(v[:,2]>z0+4)&(v[:,2]<z1+3)]
    if len(pts)<5:pts=v
    center=(pts.max(0)[:2]+pts.min(0)[:2])*.5
    if b['key']=='F2':center=np.array([61.69,70.61])
    x,y=center
    key=b['key'] or gid
    ex=kind=='cove';ifc=key in ('F1','F2')
    if ifc:
        # Sparse mechanical registers only. Leave every original blade,
        # including the swept crown and floor 28 office reveals untouched.
        active=([10,11,35,36,52,53,74,75] if key=='F2' else [10,11,26,27,36])
    else:active=list(range(levels))
    zmax=min(b['h'],float(v[:,2].max()))
    m=world.mesh('CE | '+key+' | surveyed bay returns',LAYER,mxy(0,0),angle,**meta)
    cache={}
    def get(i):
        if i not in cache:cache[i]=follow(v,f,x,y,z0+i*h+.013,n)
        return cache[i]
    for i in active:
        if key in ('E1','E2','E3') and i==12:continue
        z=z0+i*h
        if z+h>zmax-.039 or z<b['b']+.017 or z<v[:,2].min()+.034:continue
        a=get(i);c=get(i+1)
        if a is None or c is None:continue
        # The sampled points already contain the source 54 mm offset.
        step=2 if kind in ('jade','pearl') else 1
        for j in range(0,n,step):
            k=(j+step)%n
            L=math.dist(a[j],a[k]);w=math.dist(c[j],c[k])
            if min(L,w)<.479 or max(L,w)>5.62:continue
            if max(math.dist(a[j],c[j]),math.dist(a[k],c[k]))>1.15:continue
            if ifc and j%13 in (0,1):continue
            # Radial corners receive narrower, independently reflected sheets.
            dx,dy=a[k]-a[j];nx=dy/L;ny=-dx/L
            def pt(t,r,u):
                d=(u-z)/h
                aa=(1-d)*a[j]+d*c[j];bb=(1-d)*a[k]+d*c[k]
                return (aa[0]+(bb[0]-aa[0])*t/L+r*nx,
                        aa[1]+(bb[1]-aa[1])*t/L+r*ny,u)
            lo=z+h*(.157 if ifc else .245)+.035
            hi=z+h-.112
            if ifc:
                _strip(m,pt,.116,L-.116,lo,hi,.037,'CE_Vent')
                for n0 in range(4):
                    t=lo+.15+n0*(hi-lo-.31)/4
                    _strip(m,pt,.111,L-.111,t,t+.104,.056,'CE_Metal')
            else:
                tag=tint(kind,i,j,j//9)
                _cell(m,pt,.016,L-.016,lo,hi,tag,.157,'CE_Metal')
                if ex:
                    _strip(m,pt,.027,L-.029,lo-.041,lo+.007,.203,'CE_Sill')
                    if j%4!=0:_strip(m,pt,.003,.046,lo,hi,.17,'CE_Quoin')
                if gid in ('3410816072','3413016183'):
                    _strip(m,pt,.012,L-.014,z+.011,lo-.019,.141,'CE_Stone' if kind=='jade' else 'CE_Porcelain')
                    _fin(m,pt,L*.5,.093,lo,hi,.216,'CE_Sill')
                if (i+1)%12==0 and ex:
                    _strip(m,pt,.088,L-.089,hi-.33,hi-.049,.096,'CE_Vent')
        if len(m.v)>38000:m.chunksubmit()
    m.done()

def _roof(m,g,b,high):
    # buildings.stock leaves a measured 310 mm depression. Low-profile
    # condensers, louvred housings and catwalks occupy that recess only.
    major=max([g] if g.geom_type=='Polygon' else list(g.geoms),key=lambda q:q.area)
    ctr=major.representative_point()
    r=major.exterior.distance(ctr)
    if r<5.2 or major.interiors:return
    z=high-.305
    count=min(5,max(2,int((r-1.58)/1.59)))
    for s in (-1,1):
        y=ctr.y+s*min(.729*r,5.73)
        for i in range(count):
            x=ctr.x+(i-(count-1)*.5)*1.651
            m.box((x,y,z+.091),(1.473,1.276,.177),'CE_Ally')
            m.box((x,y,z+.196),(1.495,1.299,.046),'CE_Metal')
            m.pipe((x,y,z+.216),(x,y,z+.239),.498,'CE_Vent',12)
            for j in range(7):
                d=(j-3)*.114
                r1=math.sqrt(.462**2-d*d)
                m.box((x,y+d,z+.246),(2*r1,.026,.014),'CE_Ally')
            m.pipe((x,y,z+.242),(x,y,z+.267),.102,'CE_Sill',8)
        for j in (-1,1):
            y0=y+j*.722
            m.bar((ctr.x-count*.819,y0,z+.167),(ctr.x+count*.819,y0,z+.167),.039,.093,'CE_Sill')

def _stock(world,b,g,cx,cy,gid,k,meta):
    low,high=b['b'],b['h']
    far=gid in FAR
    if high-low<9 or g.area<45:return
    focus=[mxy(u,v)[:2] for u,v in ((-45,0),(97,0),(-220,-96),(188,-125),(0,273))]
    edges=_edges(g,focus,far)
    if not edges:return
    m=world.mesh('CE | '+(b.get('name') or gid)+' | '+gid,LAYER,**meta)
    nlevels=int(b['f'] or 0)
    if not nlevels or not 2.76<(high-low)/nlevels<4.94:
        nlevels=max(2,round((high-low)/(3.15 if k in ('old','hotel') else 3.91)))
    z0=low+.086
    zh=high-1.788
    ds=min(6.,max(3.62,(high-low)*.145))
    n=max(2,nlevels-1)
    cap=(4 if k in ('truss','diagrid','post','forum','hotel') else 2 if far else 3)
    if cx < -350 and not far and k!='market':cap=1
    if k=='old' and not far:cap=min(cap,2)
    for j,(_,L,p,score) in enumerate(edges[:cap]):
        if j>0 and score<-.095 and k not in ('truss','diagrid','post','forum'):continue
        if k in ('post','market'):
            _arcade(m,p,L,z0,high-.098,k=='market')
        elif k=='forum':
            _forum(m,p,L,z0,high-.062)
        else:
            if not far and low<13:_base(m,p,L,z0,z0+ds,k,j)
            else:_ledge(m,p,.048,L-.048,z0+.057,.341,.365,'CE_Ally')
            lo=z0+ds if not far and low<13 else z0+.45
            if zh-lo<4.21:continue
            if k=='old' and not far:_aged(m,p,L,lo,zh,n,j+int(gid[-2:]))
            else:_office(m,p,L,lo,zh,n,k,j,far,gid)
            if not far:
                _service(m,p,L,high,j==0 and L>12)
            else:
                _ledge(m,p,.11,L-.11,high-.561,.463,.411,'CE_Metal')
        if len(m.v)>48000:m.chunksubmit()
    if b['core'] and abs(cx)<550 and cy>-385 and g.area>155 and high-low>20:
        _roof(m,g,b,high)
    m.done()

def detail_city(details,b,g,cx,cy,meta):
    """Add a second skin only for selected street-visible, surveyed records.
    Called once per building, after the source base mesh and any existing fins.
    Returns the number of triangles added to the shared details Pack.
    """
    gid=b['id'][:10];key=b.get('key') or ''
    if gid in EXCLUDED or key in ('FM','J1','P2','P3','P4','P5','P6','P7','P8'):return 0
    if gid not in SURVEY and gid not in NEAR and gid not in FAR:return 0
    u,v=ml(cx,cy)
    if 146<=u<=257 and 16<=v<=208:return 0
    if not math.isfinite(b['b']+b['h']) or b['h']<=b['b']+4:return 0
    if gid=='3468115836' and b['type']=='Po':return 0
    before=details.nf
    if gid in SURVEY:_survey(details,b,gid,meta)
    else:_stock(details,b,g,cx,cy,gid,NEAR.get(gid) or FAR[gid],meta)
    result=details.nf-before
    if result:print('Central elevation',gid,key or b.get('name'),result,flush=True)
    return result
