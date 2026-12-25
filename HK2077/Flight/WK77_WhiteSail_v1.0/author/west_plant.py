"""77 / recessed heat-rejection courts. Authored in metres.
The structural tray follows each ridge break, but heat exchangers sit level
on individual tapered plinths. No projected logo or wing edge is modified.
"""
from studio import *


class Court:
    def __init__(self,w,profile,stations,k,backset):
        self.w=w;self.k=k
        self.rot=Matrix((w.RIGHT,w.REAR,w.UP)).transposed()
        ends=[tuple(w.A(profile(t,s)) for s in (0,1)) for t in stations]
        centres=[(a+b)*.5 for a,b in ends]
        self.o=(centres[0]+centres[-1])*.5
        self.pitch=[((p-self.o).dot(w.RIGHT),p.z-self.o.z) for p in centres]
        self.r=(self.pitch[-1][0]-self.pitch[0][0])*.5
        self.l=min(min((q-self.o).dot(w.REAR), (self.o-p).dot(w.REAR)) for p,q in ends)*backset
    def dz(self,x):
        # The short wing has a shallow knee at t=.6. Split the edge there.
        for (a,b),(c,d) in zip(self.pitch,self.pitch[1:]):
            if x<=c+1.e-4:return b+(x-a)*(d-b)/(c-a)
        return self.pitch[-1][1]
    def p(self,x,y,h):
        return self.o+self.rot@Vector((x,y,h+self.dz(x)))
    def level(self,x,y,h,dx=0,dy=0):
        return self.p(x,y,h)+self.rot@Vector((dx,dy,0))
    def block(self,m,x,y,z,w,d,h):
        box(m,self.p(x,y,z),(w,d,h),rot=self.rot)
    def run(self,m,x,ya,yb,z,r,n=8):
        rod(m,self.p(x,ya,z),self.p(x,yb,z),r,n)
    def edge(self,m,a,b,width,h=None):
        beam(m,self.p(*a),self.p(*b),width,h or width)
    def ballast(self,x,y,width,length,top):
        x0,x1=x-width*.5,x+width*.5
        stations=[x0]+[u for u,h in self.pitch[1:-1] if x0<u<x1]+[x1]
        z=self.dz(x)+top
        for left,right in zip(stations,stations[1:]):
            p=[(left,y-length*.5),(right,y-length*.5),(right,y+length*.5),(left,y+length*.5)]
            low=[self.p(px,py,.21) for px,py in p]
            high=[self.p(px,py,z-self.dz(px)) for px,py in p]
            mesh('steel',low+high,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])


def _recess(a,name='Plant · faceted white coamings'):
    group(name)
    # Fold the existing roof colour back into an inner dark parapet. Its
    # foot follows the unmodified bearing sheet at every x station.
    def rim(c,z):
        x,y=a.r-c,a.l-c
        h=3.34*a.k+.15*c
        knots=[n for n,_ in a.pitch[1:-1]]
        xy=[(-x,-y+h),(-x+h,-y)]+[(u,-y) for u in knots]+[(x-h,-y),(x,-y+h),
            (x,y-h),(x-h,y)]+[(u,y) for u in knots[::-1]]+[(-x+h,y),(-x,y-h)]
        return [a.p(u,v,z) for u,v in xy]
    k=a.k
    # Light folded leading face, shadow gap, metal flashing, inward return.
    bands=[(0.,0.),(1.21*k,1.61*k),(1.31*k,1.69*k),(2.17*k,2.83*k),
           (2.49*k,2.84*k),(2.63*k,2.56*k),(2.63*k,.21)]
    shell=[rim(*q) for q in bands]
    for j,(p,q) in enumerate(zip(shell,shell[1:])):
        for i in range(len(p)):
            b=(i+1)%len(p)
            m=['pearl','aluminium','pearl','titanium','steel','graphite'][j]
            face(m,[p[i],p[b],q[b],q[i]])
            if j==1:
                for r in range(1,max(1,round((p[b]-p[i]).length/9))):
                    f=r/max(1,round((p[b]-p[i]).length/9))
                    beam('aluminium',shell[0][i].lerp(shell[0][b],f)+a.w.UP*.047,
                         shell[3][i].lerp(shell[3][b],f),.041,.047)
    def close(m,ring,inward=False):
        # Explicitly divide at the short wing's ridge. A single non-planar
        # polygon would bridge the crease and leave the machinery hovering.
        sections=([0,1,2,7,8,9],[2,3,4,5,6,7]) if len(ring)==10 else (list(range(len(ring))),)
        for part in sections:
            pts=[ring[i] for i in part]
            face(m,pts[::-1] if inward else pts)
    close('shadow',shell[-1])
    # Close the underside with a shallow arched soffit to avoid a second
    # coplanar face on the white armour below.
    low=rim(.227,.163)
    for i,v in enumerate(low):
        j=(i+1)%len(low)
        face('graphite',[shell[0][i],v,low[j],shell[0][j]])
    close('graphite',low,True)
    for s in [-1,1]:
        for t in [-1,1]:
            x=s*(a.r-1.79*k);y=t*(a.l-7.77*k)
            a.run('nickel',x,y-2.63*k,y+2.63*k,2.36*k,.096,6)
            a.run('warm',x,y-1.99*k,y+1.99*k,2.42*k,.057,5)


def _fan(a,x,y,h,r,polarity):
    # Open impeller well in a rolled collar. Eight twisted blades sit below
    # a stainless guard with four cross spars and two concentric hoops.
    group('Plant · axial fan wells')
    n=20
    def p(rad,t,z):
        return a.level(x,y,h+z*r,rad*r*cos(t),rad*r*sin(t))
    rings=[[p(rad,tau*i/n,z) for i in range(n)] for rad,z in
           [(1,0),(1,.092),(.926,.158),(.853,.155),(.843,.01)]]
    for j,m in enumerate(['steel','aluminium','nickel','graphite']):
        mesh(m,rings[j]+rings[j+1],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],True)
    face('shadow',rings[-1])
    for i in range(8):
        angle=i*tau/8
        coords=[(.14,-.23,.052),(.78,-.37,.034),(.814,-.187,.095),(.23,.16,.126)]
        blade=[p(rho,angle+polarity*t,z) for rho,t,z in coords]
        face('steel',blade if polarity>0 else blade[::-1])
    rod('titanium',p(0.,0.,.013),p(0.,0.,.162),r*.171,10,r*.126)
    rod('black',p(0.,0.,.162),p(0.,0.,.192),r*.092,8)
    for t in [0.,pi/4,pi/2,3*pi/4]:
        beam('steel',p(.888,t,.182),p(-.888,t,.182),.053,.061)
    for rad in (.378,.665):
        # Thin flat straps let the radial shadows read at aerial scale.
        pts=[p(rad+d,tau*i/n,.19) for d in [-.009,.009] for i in range(n)]
        mesh('titanium',pts,[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])


def _chiller(a,x,y,b,l,bank,j):
    k=a.k
    group('Plant · plantroom plinths and grilles')
    base=.92*k+.13
    top=2.396*k+.11
    # The base adapts to the roof pitch. Fan axes remain vertical.
    a.ballast(x,y,b*.94,l*.954,base)
    a.block('graphite',x,y,(top+base)/2,b,l,top-base)
    a.block('aluminium',x,y,top-.073,b+.073,l+.085,.143)
    a.block('steel',x,y,top+.019,b-.179,l-.169,.038)
    # Full-height side grilles and folded intake vanes.
    for s in [-1,1]:
        for i in range(5):
            h=base+.17*k+i*.23*k
            p=a.level(x,y,h,s*(b*.5+.051),0)
            rot=a.rot@Matrix.Rotation(s*.37,3,'Y')
            box('nickel',p,(.18*k,l-.329,.054*k),rot=rot)
        for i in (-1,0,1):
            box('steel',a.level(x,y,(base+top)*.5,s*(b*.5+.138),i*(l*.5-.21)),
                (.098,.164*k,top-base),rot=a.rot)
        box('graphite',a.level(x,y,base+.49*k,0,s*(l*.5+.108)),(b*.82,.241,.76*k),rot=a.rot)
        for k2 in [-1,1]:
            box('nickel',a.level(x,y,base+.51*k,k2*b*.211,s*(l*.5+.248)),
                (.09,.046,.622*k),rot=a.rot)
    # Alternating service panels and dual discharge modules.
    exchange=((j+int(bank>0))%3==0)
    if exchange:
        width=b*.72
        a.block('shadow',x,y,top+.051,width+.142,l*.77,.034)
        for i in range(20):
            offset=(i-9.5)*l*.037
            box('titanium' if i%5 else 'nickel',a.level(x,y,top+.157*k,0,offset),
                (width,l*.022,.061),rot=a.rot@Matrix.Rotation(.46,3,'X'))
        for s in (-1,1):
            a.run('titanium',x+s*width*.213,y-l*.394,y+l*.394,
                  top+.22*k+a.dz(x)-a.dz(x+s*width*.213),.052,5)
        for dy in [-l*.423,l*.423]:
            a.block('graphite',x,y+dy,top+.08,b*.817,l*.05,.092)
            a.block('warm',x,y+dy,top+.135,b*.231,.056,.025)
    else:
        r=min(b*.407,l*.214)
        for s in [-1,1]:
            _fan(a,x,y+s*l*.241,top+.038,r,s*bank)
    group('Plant · service ladders')
    # Keep clear of the central inspection walk. Twin stiles bear on the tray.
    if j%2==0:
        for s in [-1,1]:
            p=(x-bank*(b*.5+.391),y+s*.311)
            h=top+a.dz(x)-a.dz(p[0])
            a.edge('titanium',(*p,.208),(*p,h+.271),.083,.079)
            a.edge('nickel',(*p,h+.269),(p[0]+bank*.454,p[1],h+.269+a.dz(p[0])-a.dz(p[0]+bank*.454)),.079)
        xx=x-bank*(b*.5+.391)
        h=top+a.dz(x)-a.dz(xx)
        count=max(4,round((h-.2)/.314))
        for i in range(count):
            a.run('nickel',xx,y-.319,y+.319,.213+(i+.87)*(h-.205)/count,.034,5)


def _walk(a,start,end):
    group('Plant · inspection catwalk')
    span=end-start
    rise=.236+a.dz(0.)
    a.ballast(0,(start+end)*.5,1.969,span,.796)
    for s in [-1,1]:
        x=s*.911
        for z,b,m in [(.632,.116,'gold'),(1.106,.057,'steel'),(1.666,.067,'nickel')]:
            a.edge(m,(x,start,z+rise-a.dz(x)),(x,end,z+rise-a.dz(x)),b,b)
        N=max(1,round(span/2.76))
        for j in range(N+1):
            y=start+j*span/N
            a.edge('steel',(x,y,.517+rise-a.dz(x)),(x,y,1.682+rise-a.dz(x)),.082)
            if j%3==1:
                a.run('warm',x,y-.782,y+.782,.701+rise-a.dz(x),.039,5)
    for i in range(1,round(span/.36)):
        y=start+.36*i
        a.block('titanium' if i%4 else 'nickel',0,y,.819,1.675,.213,.051)
    for s,y in [(-1,start),(1,end)]:
        for i in range(2):
            height=.666-.153*i
            a.ballast(0,y+s*(.178+.334*i),1.864,.333,height)
            a.block('nickel',0,y+s*(.178+.334*i),height+.018,1.89,.332,.038)
    group('Plant · manifold and valve banks')
    for s in [-1,1]:
        q=s*(a.r-3.61*a.k)
        for i in [-1,1]:
            x=q+i*.271*a.k
            a.run('bronze' if i==1 else 'steel',x,start,end,.735,.193*a.k,8)
            count=max(4,round(span/5.76))
            for j in range(count+1):
                y=start+j*span/count
                a.run('aluminium',x,y-.081,y+.081,.735,.218*a.k,8)
                a.block('graphite',x,y,.397,.23,.151,.411)
        for y in [start+.258,end-.258]:
            a.edge('steel',(q-.418,y,.735),(q+.418,y,.735),.29,.28)
            a.edge('titanium',(q,y,.735),(q,y,1.285),.102)
            tube('red',[a.level(q,y,1.285,.27*cos(tau*i/9),.27*sin(tau*i/9)) for i in range(9)],.04,4,True)


def build(w):
    # Primary setback lies inside a single slope. The short roof court
    # straddles two facets whose shared crease is also the inspection datum.
    def long_roof(t,s):
        return w.mix(w.wing_cross(t,0)[0],w.wing_cross(t,1)[0],s)
    main=Court(w,long_roof,[.319,.408],1.,.593)
    short=Court(w,w.short_roof,[.419,.6,.676],.76,.565)
    for a,count in [(main,5),(short,3)]:
        _recess(a)
        half=a.l-5.93*a.k
        _walk(a,-half-.491,half+.491)
        pitch=2*half/count
        for bank in [-1,1]:
            x=bank*a.r*.428
            width=min(6.846*a.k,a.r*.52)
            for j in range(count):
                y=-half+(j+.5)*pitch
                _chiller(a,x,y,width,pitch*.779,bank,j)

    # A separate low cooling insert on the middle of the long wing.
    _flush_bank(Court(w,long_roof,[.596,.712],.39,.302))


def _flush_bank(a):
    # Unlike the upright primary units these cascade louvres follow the
    # rake. The entire bank sits below the folded white coaming.
    _recess(a,'Plant · low cooling insert')
    angle=atan2(a.pitch[-1][1]-a.pitch[0][1],2*a.r)
    basis=a.rot@Matrix.Rotation(-angle,3,'Y')
    def skin(m,x,y,z,width,depth,height,tilt=0.):
        matrot=basis if not tilt else basis@Matrix.Rotation(tilt,3,'X')
        box(m,a.p(x,y,z),(width/cos(angle),depth,height),rot=matrot)
    pitch=(a.r-2.42)*.5;length=a.l-4.73
    for side in (-1,1):
        for i in range(4):
            x=(i-1.5)*pitch
            y=side*(length*.5+1.89)
            skin('steel',x,y,.293,pitch-.271,length,.178)
            skin('shadow',x,y,.397,pitch-.531,length-.32,.063)
            for s in (-1,1):
                skin('aluminium',x+s*(pitch*.5-.206),y,.489,.122,length,.227)
                skin('nickel',x,y+s*(length*.5-.09),.489,pitch-.44,.162,.233)
            # The last bay in each row is a blanked-off access hatch.
            if i==(3 if side>0 else 0):
                for s in (-1,1):
                    skin('graphite',x+s*pitch*.226,y,.491,pitch*.43,length-.53,.146)
                    for t in (-1,1):
                        skin('steel',x+s*pitch*.226,y+t*length*.32,.601,pitch*.412,.24,.112)
                    skin('red',x+s*.331,y,.617,.182,1.067,.101)
            else:
                for j in range(14):
                    v=y+(j-6.5)*(length-.581)/14
                    skin('steel' if j%4 else 'titanium',x,v,.605,pitch-.493,
                         .88*(length-.581)/14,.056,.59*side)
                skin('aluminium',x,y,.829,.117,length-.152,.126)
            skin('warm',x,side*1.736,.348,1.43,.066,.061)
            skin('steel',x,side*1.736,.267,1.64,.167,.108)
        skin('steel',0,side*.981,.346,4*pitch,.147,.285)
        skin('gold',0,side*.981,.494,4*pitch,.069,.031)
    skin('graphite',0,0,.348,4*pitch,1.824,.279)
    for i in range(72):
        skin('titanium',pitch*(i-35.5)/18.,0,.525,pitch*.036,1.714,.084)
