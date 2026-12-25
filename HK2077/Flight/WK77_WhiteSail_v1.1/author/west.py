"""77 / White Sail. Freestanding architectural study without skybridges.

Authored in metres, Z up. Lift paths and panel seams share the tower's own
section stations. The central curtain, terminal, plate sweeps, trusses and
aprons are reconstructed as 3D solids from one common elevation.
"""
from studio import *
from layout import sections

# Plan basis of the elevation. D is positive towards the rear of the building.
# The 9.25 m double-height grid is locked to the floor at 0.00 m.
C=cos(radians(50));S=sin(radians(50))
RIGHT=Vector((-C,-S,0));REAR=Vector((S,-C,0));UP=Vector((0,0,1))
K=639.0/(1242-18);PITCH=9.25/K
def V(x):return Vector(x)
def A(x):return RIGHT*((x[0]-405.)*K)+REAR*(x[2]*K)+UP*((1242.-x[1])*K)
def val(floor):return 1242.-floor*PITCH
def mix(a,b,t):return V(a).lerp(V(b),t)
def seg(a,b,n):return [a+(b-a)*j/n for j in range(n+1)]
def pairs(seq,close=False):return zip(seq,seq[1:]+(seq[:1] if close else []))
def fld(m,poly):face(m,[A(point) for point in poly])
def line(m,a,b,w,t=None,bevel=0):beam(m,A(a),A(b),w*K,(t or w)*K,bevel*K)
def pipe(m,pts,w,n=6,loop=False):tube(m,[A(v) for v in pts],w*K*.5,n,loop)
def cyl3(m,pt,r,h,n=12,r2=None):cyl(m,A(pt),r*K,h*K,n,(r2*K if r2 else None))
def box3(m,pt,size,b=0,rot=0):box(m,A(pt),[abs(q)*K for q in size],b*K,radians(-130)+rot)
def dup(pt,x=0,y=0,d=0):return V(pt)+V((x,y,d))
def slab(m,poly,level,depth=1,bv=0):
    prism(m,[A((x,level,z)).xy for x,z in poly],K*(1242.-level-depth),K*(1242.-level),bv*K)
def flat(m,poly,level):fld(m,[(x,level,z) for x,z in poly])
def belt(m,points,radius,sides=4):
    """Faceted constant-thickness perimeter, joins closed on the last station."""
    pts=[A(v) for v in points]
    loops=[];faces=[];n=len(points)
    for i,pt in enumerate(pts):
        d=((pt-pts[i-1]).normalized()+(pts[(i+1)%n]-pt).normalized()).normalized()
        p=d.cross(UP).normalized()
        ring=[pt+K*(p*x+UP*y) for x,y in [(-radius,-radius),(radius,-radius),(radius,radius),(-radius,radius)]]
        k=len(loops);loops.extend(ring)
        f=((i+1)%n)*4
        for j in range(4):faces.append((k+j,k+(j+1)%4,f+(j+1)%4,f+j))
    mesh(m,loops,faces)
def plate(m,boundary,delta):
    """Sheet with closed edge returns, used for discrete red triangular insets."""
    n=len(boundary)
    mesh(m,[A(v) for v in boundary]+[A(V(v)+V(delta)) for v in boundary],
        [tuple(reversed(range(n))),tuple(range(n,2*n))]+
        [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def loft(m,rings,cap=True):
    n=len(rings[0]);k=(len(rings)-1)*n
    quads=[(a*n+j,a*n+(j+1)%n,a*n+(j+1)%n+n,a*n+j+n)
           for a in range(len(rings)-1) for j in range(n)]
    if cap:quads.extend([tuple(reversed(range(n))),tuple(range(k,k+n))])
    mesh(m,[A(v) for r in rings for v in r],quads)
def table(x,rows):
    for a,b in pairs(rows):
        if x<=b[0]+1e-5:
            t=max(0.,min(1.,(x-a[0])/(b[0]-a[0])))
            return [p+(q-p)*t for p,q in zip(a[1:],b[1:])]
    return list(rows[-1][1:])
def octagon(u,d,w,l,c):
    return [(u+x,d+y) for x,y in [(-w+c,-l),(w-c,-l),(w,-l+c),(w,l-c),
                 (w-c,l),(-w+c,l),(-w,l-c),(-w,-l+c)]]
def edge(m,path,w=1.0,t=None):
    for a,b in pairs(path):line(m,a,b,w,t)
def xbraced(a,b,c,d,n=6,w=1.8,mat='steel',double=False):
    for j in range(n):
        li,ri=j/n,(j+1)/n
        a0,a1=mix(a,b,li),mix(a,b,ri)
        b0,b1=mix(c,d,li),mix(c,d,ri)
        line(mat,a0,b0,w*.87)
        line(mat,a0 if j%2 else a1,b1 if j%2 else b0,w)
        if double:line(mat,a1 if j%2 else a0,b0 if j%2 else b1,w*.6)
    line(mat,b,d,w)

# v, left chine, right chine, centre of the external lift, front/rear depth.
# The crest is a true closed knife-edge. There is no cleft in the core.
_S=[
 (20.0,520.4,523.1,522,1.1,1.2), (53,489,514,508,12,15),
 (110,444,498,493,31,33), (231,387,486,466,58,65), (353,331,481,437,82,91),
 (462,284,478,411.5,101,111), (497,268,475,405,111,118),
 (586,245,477,402,124,130), (686,226,515,402,137,143),
 (798,204,555,397,145,148),(915,188,590,394,154,154),
 (1028,170,635,389,163,161), (1155,156,692,385,169,168),
 (1242,150,709,384,175,172)]
def bias(v):
    return table(v,[(18,-94),(110,-77),(231,-45),(353,-24),(462,-9),(497,0)])[0]
def hull(v,inset=0):
    lo,hi,u,f,b=table(v,_S)
    lo+=inset;hi-=inset;f-=inset;b-=inset
    # Break the glass into a shallow fan of long, planar sheets. The fold at u
    # carries both rails; the tangencies to each edge remain continuous.
    a=[(0,.03),(.072,.41),(.24,.71),(.495,.89),(.744,.97),(.9,.997),(1,1)]
    c=[(.26,.973),(.58,.86),(.834,.603),(.962,.29),(1,0)]
    outline=[(lo+(u-lo)*t,v,-f*i) for t,i in a]+[(u+(hi-u)*t,v,-f*i) for t,i in c]+[
       (u+(hi-u)*t,v,b*i) for t,i in c[-2::-1]]+[(u,v,b)]+[
       (lo+(u-lo)*t,v,b*i) for t,i in a[-2:0:-1]]
    return [(x,y,d+bias(y)) for x,y,d in outline]
def core():
    group('01 · folded curtain / opaque spandrels')
    # Glass is held off real inner illuminated surfaces at the entrance,
    # the three passenger galleries and the observation floors.
    glazed=[(0,5),(12,16),(19,22),(26,29)]
    gates=[13,19,26]
    apertures=[(val(n)-7.6,val(n)) for n in gates]+[(1231.,1242.)]
    cuts={v for a in apertures for v in a}
    breaks=sorted({a[0] for a in _S}|{val(i) for pair in glazed for i in pair}|cuts)
    for top,base in pairs(breaks):
        grade=(1242-(top+base)*.5)/PITCH
        opens=any(a<=grade<=b for a,b in glazed)
        layer=[hull(v) for v in (base,top)]
        inside=[hull(v,17.5) for v in (base,top)] if opens or grade<12 else []
        for i in range(len(layer[0])):
            j=(i+1)%len(layer[0])
            front=6<=i<=11 or i in (12,13,14)
            warm=grade<5 or (front and grade<34.) or (grade<26.1 and i in (4,5,15,16))
            def quad(r):
                return [r[0][i],r[0][j],r[1][j],r[1][i]]
            if (opens and warm) or (5<grade<12 and 8<=i<=14):
                doorway=i==7 and any(a<=top and base<=b for a,b in apertures)
                if not doorway:fld('glass',quad(layer))
                fld('terminal',quad(inside))
                # One solid return on each lateral edge of the sky room.
                if grade>=5 and i in ((8,14) if grade<12 else (4,16) if grade<26.1 else (6,14)):
                    k=i if i<10 else j
                    fld('bronze',[layer[0][k],inside[0][k],inside[1][k],layer[1][k]])
            else:fld('terminal' if warm else 'office',quad(layer))
    roof=hull(20.)
    for a,b in pairs(roof,True):fld('nickel',[a,b,(523,18,bias(18))])
    # The podium finish at datum closes the footprint without a doubled floor.
    group('02 · gallery decks / coffer reveal')
    for low,high in glazed:
        for n in range(low,high+1):
            if low==0 and n in (1,3,4):continue
            if n==0:continue
            ring=hull(val(n))
            slab('graphite',[(x,d) for x,y,d in ring],val(n),2.2)
            inner=hull(val(n)+2.31,4.0)
            belt('warm',inner,.37)
            if n>=high:continue
            for a,b in ([(5,8),(8,16)] if n in gates else [(5,16)]):
                edge('bronze',hull(val(n)-2.6,2.8)[a:b],.58)
                edge('glass',hull(val(n)-1.5,2.8)[a:b],.16,2.1)
        # Vertical mullions with visible offset through the first layer of glazing.
        for v,w in zip(hull(val(low),9),hull(val(high),9)):
            line('bronze',v,w,1.15,1.45)
    group('03 · horizontal stainless rails')
    for n in range(1,69):
        v=val(n)
        if v<38:continue
        band=1.07 if n in (5,12,19,26,34) else .68 if n%3==0 else .36
        belt('graphite',hull(v,-.34),band)
        if n in (5,12,19,26,34,43,54,64):
            belt('nickel',hull(v+band*.62,-.74),band*.20)
    group('04 · stainless mullion fins')
    # Full-height structural corners with secondary fins stopping as bays narrow.
    for i in range(len(hull(500))):
        path=[hull(v,-.55)[i] for v,*_ in _S[1:]]
        edge('graphite',path,1.78 if i%2 else 1.36,2.05)
        mullions=sorted({v for v,*_ in _S[1:]} | (cuts if i==7 else set()))
        for a,b in pairs(mullions):
            if i==7 and any(lo<=a and b<=hi for lo,hi in apertures):continue
            ra,rb=hull(a,-.38),hull(b,-.38)
            j=(i+1)%len(ra)
            span=(V(rb[i])-V(rb[j])).length
            count=1 if span<14 else 2 if span<29 else 4 if span<56 else 8
            for k in range(1,count):
                t=k/count
                line('steel' if k%2 else 'graphite',mix(ra[i],ra[j],t),mix(rb[i],rb[j],t),.62,.69)
    for i in (0,1,2,5,8,11,14,17,20):
        path=[hull(v,-2.25)[i] for v,*_ in _S[2:]]
        edge('graphite',path,2.1,3.3)
        edge('nickel',[dup(t,d=-1.35 if t[2]<0 else 1.35) for t in path],.34,.54)

def lifts():
    group('05 · twin scarlet lift tracks')
    track=[20,53,110,231,353,462,497,586,686,798]
    def rail(y,s):
        lo,hi,u,f,b=table(y,_S)
        return V((u,y,(b if s==1 else f)*s+bias(y)))
    for s in (-1,1):
        rings=[]
        for y in track:
            width=min(1.,max(.035,(y-18.)/79.))
            v=rail(y,s)
            rings.append([dup(v,x*width,d=s*h*width) for x,h in [(-10,-2),(-10,1),(-6.9,6.2),
                             (0,6.7),(6.9,6.2),(10,1),(10,-2)]])
        loft('graphite',rings)
        for start,end in pairs(track):
            def f(x,y,d):
                k=min(1.,max(.035,(y-18.)/79.))
                return dup(rail(y,s),x*k,d=s*d*k)
            for x,X,t,m in [(-6.,6.,6.9,'cherry'),(-5.9,-4.46,7.25,'ruby'),
                     (4.46,5.9,7.25,'ruby'),(-.36,.36,7.22,'red')]:
                fld(m,[f(x,start,t),f(X,start,t),f(X,end,t),f(x,end,t)])
            for x in (-9.5,9.5):
                line('nickel',f(x,start,3),f(x,end,3),.85)
        for y in range(90,797,17):
            line('titanium',dup(rail(y,s),-4.01,d=s*7),dup(rail(y,s),4.01,d=s*7),.37)
        for k,y in enumerate((166,232,362,502,674)):
            group('06 · panoramic capsules / %s%d'%('N' if s<0 else 'S',k+1))
            v=rail(y,s);r=V((0,0,s));L=(rail(y+1,s)-rail(y-1,s)).normalized()
            T=V((L[1],-L[0],0)).normalized()
            Z=T.cross(L).normalized()*s
            def u(x,h,d):return v+T*x+L*h+r*7+Z*d
            h=11 if k==0 else 15.7;w=6.5 if k==0 else 8.3
            def ring(t,rr=1):
                return [u(x*rr,h*t,d*rr+6.5) for x,d in octagon(0,0,w,6,2.1)]
            loft('red',[ring(-1,.74),ring(-.85,.98),ring(.85,.98),ring(1,.74)])
            loft('darkglass',[ring(-.68,1.02),ring(.68,1.02)])
            for a,b in [(-.72,-.645),(.645,.72)]:
                loft('ruby',[ring(a,1.06),ring(b,1.06)])
            for x in [-w+1.75,-w*.32,w*.32,w-1.75]:
                line('red',u(x,-.72*h,12.82),u(x,.72*h,12.82),.77)
            for z in (-.25,.52):
                line('warm',u(-w*.68,h*z,12.78),u(w*.68,h*z,12.78),.85)
            for sign in [-1,1]:
                line('ruby',u(sign*(w-1.4),-.84*h,12.27),u(sign*(w-1.4),.84*h,12.27),.62)
        group('05 · twin scarlet lift tracks')


# 1:1 sections through the leading blade; dimensions are the four chine lines
# (crest / cutting edge / underside bevel / folded lip), then the end bearings.
_W=[
 (0,   375,581, 376,582, 451,587, 455,596, -219,150),
 (.31, 576,427, 550,487, 609,542, 616,554, -221,147),
 (.415,641,415, 617,461, 659,528, 668,541, -211,140),
 (.56, 731,401, 705,430, 732,508, 747,525, -196,124),
 (.81, 887,377, 868,389, 857,469, 878,489, -171,85),
 (1,   997,358, 993,361, 942,446, 964,465, -145,34)]
def wing_cross(t,side):
    a,b,c,d,e,f,g,h,near,far=table(t,_W);s=(-1,1)[side]
    z=far if side else near
    taper=(1-t)**.7
    span=1-t*.51
    return [(a,b,z-s*(40*taper+9)),(c,d,z+s*4*span),
        (e,f,z+s*span),(g,h,z-s*27*span),(g-6,h-6,z-s*32*span)]
def winguv(t,v,side=0,i=1,off=0.):
    w=wing_cross(t,side)
    return dup(mix(w[i],w[i+1],v),d=(-1,1)[side]*off)
def wing():
    group('10 · folded landing canopy')
    stations=[row[0] for row in _W]
    for s in range(2):
        for t,u in pairs(stations):
            E,F=wing_cross(t,s),wing_cross(u,s)
            for i,m in enumerate(('pearl','pearl','aluminium','steel')):
                if i==0 and t in (.31,.415):
                    # Integrate the diamond directly into both skins. An overlay
                    # would disappear behind the changing dihedral in this bay.
                    cut=winguv(.415,.575,s,0)
                    if t==.31:
                        fld('pearl',[E[0],F[0],E[1]])
                        fld('red',[E[1],F[0],cut])
                        fld('pearl',[E[1],cut,F[1]])
                        line('cherry',E[1],cut,1.22,.96)
                        line('ruby',E[1],mix(E[1],cut,.74),.69,.76)
                    else:
                        fld('red',[E[0],F[0],cut])
                        fld('pearl',[cut,F[0],F[1],E[1]])
                        line('cherry',cut,F[0],1.16,.92)
                else:
                    fld(m,[E[i],F[i],F[i+1],E[i+1]])
            # Visible reverse seam, the shallow lip stands clear of the truss.
            line('nickel',E[3],F[3],1.48,1.37)
            line('graphite',E[4],F[4],1.17,1.41)
            line('pearl',E[1],F[1],.78,.79)
        def uv(t,v,i=1,offset=.5):return winguv(t,v,s,i,offset)
        group('11 · diamond seam pattern')
        for a,b in pairs(stations):
            count=max(1,round((b-a)*13))
            for t,u in pairs(seg(a,b,count)):
                for j in (0,1,2):
                    line('titanium',uv(t,0,j,.19),uv(t,1,j,.19),.26)
                line('aluminium',uv(t,1,1,.13),uv(u,0,1,.13),.14)
        group('12 · scarlet delta inlay')
        seam=(-1,1)[s]
        line('cherry',uv(.415,.015,0,.36),uv(.415,.55,0,.36),.47,.44)
        group('13 · raised 77 / front and reverse')
        for j in range(2):
            # Four extruded plates. The two sevens are optically raked with
            # the knife-edge and are read correctly from the harbour side too.
            def stencil(t,v):
                u=.728+(j*1.075+t)*.09
                if s:u=1.641-u
                return uv(u,.196+v*.602,1,1.3)
            corners=[(0,0),(1,0),(1,.222),(.458,1),(.147,1),(.684,.236),(0,.236)]
            plate('shadow',[stencil(*q) for q in corners],(0,0,-seam*.97))
    group('14 · upper plates and recessed undertray')
    for a,b in pairs(stations):
        for k,m in ((0,'pearl'),(4,'shadow')):
            fld(m,[wing_cross(t,s)[k] for t,s in [(a,0),(b,0),(b,1),(a,1)]])
    for end in (0,1):
        near=wing_cross(end,0);far=wing_cross(end,1)
        for i in range(4):
            fld('aluminium' if i<3 else 'graphite',[near[i],near[i+1],far[i+1],far[i]])
    for ta,tb in pairs(stations):
        for t in seg(ta,tb,max(1,round((tb-ta)*16)))[:-1]:
            p,q=[wing_cross(t,s)[0] for s in (0,1)]
            line('aluminium',dup(p,y=-.12),dup(q,y=-.12),.26,.21)
    # Open inverted keel plates and a real double Warren truss.
    group('15 · canopy keel / diagonal load path')
    def u(t,l):
        a,b=[wing_cross(t,s)[4] for s in [0,1]]
        return mix(a,b,l)
    def toe(t,l):
        # A continuous diminishing space frame folds back to the core.
        a=V((544,746,-112));b=V((544,746,107))
        a=mix(a,wing_cross(1,0)[3],t);b=mix(b,wing_cross(1,1)[3],t)
        return mix(a,b,l)+V((0,-32*sin(t*pi),0))
    bays=seg(0,1,12)
    for l in (.03,.36,.66,.97):
        for k,(a,b) in enumerate(pairs(bays)):
            A0,A1=u(a,l),u(b,l)
            B0,B1=toe(a,l),toe(b,l)
            line('graphite',A0,A1,8.5,8.5)
            line('steel',B0,B1,8,7)
            line('steel',A0,B0,3.7,3.9)
            line('graphite',A0 if k%2 else A1,B1 if k%2 else B0,4.4,4.4)
            if k<8:
                m=mix(A0,B0,.46)
                M=mix(A1,B1,.46)
                line('steel',m,M,2,2)
                line('titanium',B0,M,2.1,2.6)
                line('steel',M,A0,2.2,2.6)

    # The interior thermal envelope runs between the two outboard webs.
    # Its stations include the exact breaks in the white skin.
    deep=sorted(set(stations+bays))
    loft('graphite',[[u(t,.194),u(t,.806),toe(t,.806),toe(t,.194)] for t in deep])
    for t in (.14,.34,.64,.86):
        line('graphite',u(t,.01),toe(t,.99),5.2)
        line('steel',u(t,.99),toe(t,.01),5.2)
    group('15 · cheek support bearings')
    # Tie both heel plates physically into the curtain wall and the mast.
    for sg in (-1,1):
        rings=[]
        for x,y,z,w,h in [(426,552,70,44,52),(481,618,94,42,38),
                          (532,695,108,38,36),(554,752,105,21,22)]:
            rings.append([(x+t*w,y,z*sg+d*h) for t,d in
                          [(-.6,-.26),(-.45,-.5),(.28,-.5),(.57,-.16),(.4,.39),(-.4,.42)]])
        loft('graphite',rings)
        edge('nickel',[t[4] for t in rings],3.8)
        edge('titanium',[t[2] for t in rings],3.3)
        for v in range(4):
            t=(v+.5)/4
            x,y,z=mix((469,592,93),(539,736,102),t)
            line('steel',(x,y,sg*z),(x-85,y,sg*64),9.6)
            line('graphite',(x,y,sg*z),(x-49,y-63,sg*121),7.6)
        line('steel',(548,740,sg*104),(446,743,sg*63),13,14)
        line('titanium',(539,743,sg*102),(497,650,sg*95),5.4)
    group('15 · canopy keel / diagonal load path')
    for l in (.015,.985):
        for a,b in pairs(bays):
            line('aluminium',toe(a,l),toe(b,l),6.7,8)
        root=toe(.046,l)
        for t in (.067,.267,.577):
            a,b=root,u(t,l)
            line('steel',a,b,11.4,11.4)
            line('aluminium',dup(a,d=(l-.5)*11),dup(b,d=(l-.5)*11),5.9,7.5)
        for a,b,t in [(.319,.61,.368),(.529,.831,.59)]:
            line('titanium',u(a,l),toe(t,l),8.3)
            line('steel',u(b,l),toe(t,l),6.7)
    group('16 · triple Warren diagonal web')
    for l in (.021,.979):
        for level in (.28,.63):
            front=[];back=[]
            for j,t in enumerate(bays[:11]):
                A0,B0=u(t,l),toe(t,l)
                x=mix(A0,B0,level)
                a=dup(x,d=(l-.5)*5.4)
                b=dup(x,d=-(l-.5)*37.6)
                front.append(a);back.append(b)
                line('graphite',a,b,4.2)
            edge('steel',front,3.42,3.32)
            edge('graphite',back,4.26,4.7)
            for j,t in enumerate(bays[:10]):
                a,b=front[j],front[j+1]
                c,d=back[j],back[j+1]
                line('titanium',a,d,2.36,2.23)
                line('steel',c,b,2.11)
                if level>.5:
                    xbraced(a,b,toe(t,l),toe(bays[j+1],l),2,2.17,'steel')
                else:
                    xbraced(u(t,l),u(bays[j+1],l),a,b,2,2.31,'steel')
            for j in (2,5,7):
                a=front[j];b=back[j]
                line('nickel',dup(a,y=4.),dup(b,y=4.),2.57)
    group('16 · underwing light wells')
    for j,t in enumerate(bays[:-1]):
        a,b=u(t,.018),u(t,.982)
        line('graphite',a,b,6.5,8.7)
        line('steel',toe(t,.024),toe(t,.976),3.2,5.6)
        line('steel',a,u(t+1/12,.97),2.6)
        if j%2:
            for l in (.021,.695):
                a,b=u(t,l),u(t,l+.278)
                line('black',dup(a,y=5),dup(b,y=5),8.7,6.8)
                line('amber',dup(a,y=8),dup(b,y=8),4.71,2.31)
                line('white',dup(a,y=9.22),dup(b,y=9.22),1.57,.82)
            for s in (0,1):
                x=u(t,.002 if not s else .998)
                y=u(t,.265 if not s else .735)
                # Recessed angled inspection lamps just inside the folded edge.
                a=dup(x,x=-14,y=8.2,d=(-3.8 if not s else 3.8))
                b=dup(x,x=23,y=13.6,d=(6.1 if not s else -6.1))
                line('shadow',dup(a,x=-3),dup(b,x=4),7.2,7.05)
                line('amber',dup(a,y=1.26,d=(-3.3 if not s else 3.3)),dup(b,y=1.26,d=(-3.3 if not s else 3.3)),4.4,3.5)
                line('white',dup(a,y=2.2,d=(-5.7 if not s else 5.7)),dup(b,y=2.2,d=(-5.7 if not s else 5.7)),2.2,1.17)
    group('17 · rear root diamond')
    for side in (0,1):
        anchor=wing_cross(0,side)
        r=wing_cross(.31,side)
        p=(463,467,(-1,1)[side]*42)
        fld('office',[anchor[0],p,r[0]])
        line('nickel',p,r[0],2.1)
        line('graphite',p,anchor[1],2.2)
        xbraced(p,r[0],anchor[0],r[1],6,1.65)


def spar(path,mat='pearl',seams=True):
    """Reinforced folded shell, 10-sided variable section with a central crease."""
    rings=[]
    for i,(u,v,z,w,b) in enumerate(path):
        x,y=path[max(0,i-1)][:2];X,Y=path[min(len(path)-1,i+1)][:2]
        c=y-Y;s=X-x;h=hypot(c,s)
        # In-plane offset is perpendicular to the trajectory in elevation.
        section=[(-1,.22),(-1,-.12),(-.66,-.73),(-.04,-1),(.78,-.62),
                 (1,-.21),(1,.23),(.61,.79),(.045,1),(-.76,.63)]
        rings.append([(u+c*a*w/(2*h),v+s*a*w/(2*h),z+dd*b*.5) for a,dd in section])
    loft(mat,rings)
    if seams:
        for i,(a,b) in enumerate(pairs(rings)):
            n=max(1,round((V(a[3])-V(b[3])).length/32))
            for j in range(n):
                ring=[mix(l,r,j/n) for l,r in zip(a,b)]
                for e in [2,3,7,8]:
                    line('aluminium',ring[e],ring[e+1],.23,.23)
                if i%2==0:
                    for e in [3,7]:
                        line('aluminium',ring[e],mix(a[e+1],b[e+1],(j+1)/n),.19,.17)
        for k in (0,5):edge('nickel',[t[k] for t in rings],.73,1.03)
    return rings

def braces():
    group('20 · primary sweeps')
    main=[(100,1242.4,-171,13,19),(145,1162,-186,81,114),
          (195,1073,-193,52,84),(248,927,-199,41,68),(316,753,-203,38,50),
          (374,612,-208,48,51),(401,582,-208,47,55),(450,579,-211,17,27)]
    spar(main)
    spar([(u,v,abs(d)*.77,w*.84,b*.94) for u,v,d,w,b in main])
    # The two load paths have visibly different footprints.
    flanking=[(64,1242.3,12,9,13),(111,1144,13,58,93),(164,1058,7,35,78),
              (201,877,-5,26,63),(237,703,-17,21,48),(299,545,-26,19,39),(339,488,-34,1,4)]
    spar(flanking)
    spar([(u+16,v,-d+55,w*.7,b*.79) for u,v,d,w,b in flanking])
    group('21 · spur ties and inner keels')
    for s in (-1,1):
        D=1 if s==-1 else -.74
        loop=[(182,1124,-185*D),(229,977,-176*D),(254,912,-173*D),(328,730,-160*D),(395,583,-157*D)]
        edge('graphite',loop,16,13)
        behind=[(217,1114,-139*D),(250,992,-138*D),(276,923,-134*D),(334,735,-127*D),(391,588,-132*D)]
        edge('steel',behind,7.8,7.4)
        for i,(a,b) in enumerate(pairs(loop)):
            xbraced(a,b,behind[i],behind[i+1],4,2.7,'steel')
        spar([(186,1156,-173*D,18,15),(249,966,-181*D,16,23),(276,920,-182*D,6,7)],'aluminium',False)
        spar([(244,946,-179*D,7,13),(264,983,-184*D,19,31),
                (357,1127,-197*D,17,19),(408,1191,-195*D,4,11)],'pearl',False)
        edge('steel',[(136,1140,-24*D),(175,1033,-50*D),(201,875,-53*D),(255,689,-61*D)],11)
    group('22 · east chine / aft legs')
    for s in (-1,1):
        r=-1 if s==-1 else .97
        # Keep the glass tower tied down to a separate pier past the last apron.
        spar([(688,1242.2,86*r,12,18),(730,1169,93*r,57,80),(703,1095,95*r,44,62),
              (633,930,83*r,22,27),(568,738,78*r,23,30),(511,568,57*r,12,16)])
        a=[(697,1183,83*r),(670,1085,81*r),(611,933,73*r),(548,746,65*r)]
        b=[(723,1184,85*r),(700,1082,87*r),(633,933,78*r),(574,732,79*r)]
        edge('graphite',a,13,17)
        for i,(p,q) in enumerate(pairs(a)):
            xbraced(p,q,b[i],b[i+1],6,3.4)
        spar([(531,1010,46*r,6,9),(625,1086,66*r,19,17),(713,1172,84*r,17,18)],'titanium',False)
    # Longitudinal links tie both sides into the structural shell.
    group('23 · transverse members')
    for u,v,near,far in [(166,1090,-165,-41),(226,990,-187,-84),
                         (313,747,-200,-101),(359,646,-203,-113),
                         (635,934,-86,93),(707,1109,-79,83)]:
        for j in (-1,1):
            line('graphite',(u,v+j*5,near),(u,v+j*5,far),3.2)
        xbraced((u,v-5,near),(u,v-5,far),(u,v+5,near),(u,v+5,far),7,1.3)
        if far<0:
            line('steel',(u,v,-near*.77),(u,v,-far),7.2,10.4)

def short_roof(t,s):
    # Exposed top line of the short outboard shoulder.
    x,y,d=table(t,[(0,126,609,-67),(.2,149,562,-74),(.4,191,527,-79),
                   (.6,214,523,-83),(.8,277,508,-95),(1,341,487,-108)])
    return V((x,y,d*(1.-1.91*s)))
def shoulder():
    group('24 · short angular shoulder')
    # A fully terminated angular cheek; no incoming or suspended bridge stub.
    shoulder=[
      [(126,609,-67),(128,607,-70),(136,611,-62),(147,610,-49)],
      [(149,562,-74),(143,575,-87),(183,580,-76),(185,591,-52)],
      [(191,527,-79),(181,555,-93),(220,564,-81),(223,576,-54)],
      [(214,523,-83),(209,544,-97),(241,553,-83),(243,566,-54)],
      [(277,508,-95),(273,520,-108),(287,530,-93),(289,541,-62)],
      [(341,487,-108),(339,488,-109),(337,490,-105),(335,495,-86)]]
    contours=[]
    for row in shoulder:contours.append(row+[(x,v,abs(d)*.91) for x,v,d in row[::-1]])
    for j,(E,F) in enumerate(pairs(contours)):
        for k in range(8):
            z=(k+1)%8
            if j in (1,2) and k in (0,6):
                x=0 if k==0 else 7;y=1 if k==0 else 6
                cut=mix(contours[2][x],contours[2][y],.44)
                if j==1:
                    fld('pearl',[E[x],F[x],E[y]])
                    fld('red',[E[y],F[x],cut])
                    fld('pearl',[E[y],cut,F[y]])
                    line('cherry',E[y],cut,.81)
                else:
                    fld('red',[E[x],F[x],cut])
                    fld('pearl',[cut,F[x],F[y],E[y]])
                    line('cherry',cut,F[x],.81)
            else:fld('pearl',[E[k],F[k],F[z],E[z]])
    fld('pearl',contours[0][::-1]);fld('pearl',contours[-1])
    for s in (-1,1):
        def z(d):return d if s==-1 else -d*.91
        a,b=(143,575,z(-87)),(184,544,z(-86))
        line('cherry',a,mix(a,b,.43),.42)
        for r,R in pairs(shoulder):
            for j in (0,1,2):
                line('aluminium',(*r[j][:2],z(r[j][2])),(*r[j+1][:2],z(r[j+1][2])),.21)
        top=[(132,609,z(-59)),(185,588,z(-66)),(239,561,z(-74)),(287,535,z(-76)),(337,491,z(-97))]
        bottom=[(211,716,z(-38)),(220,696,z(-43)),(239,648,z(-47)),(268,590,z(-57)),(335,495,z(-88))]
        for i,(a,b) in enumerate(pairs(top)):
            xbraced(a,b,bottom[i],bottom[i+1],3,2.87,'steel',True)
            line('titanium',a,b,4.7)
            line('graphite',bottom[i],bottom[i+1],8)
            fld('graphite',[dup(t,d=-27*s) for t in [a,b,bottom[i+1],bottom[i]]])
        for end in [1,3]:
            line('steel',bottom[0],top[end],7.23)
        line('titanium',top[0],bottom[0],6)
        line('pearl',top[4],bottom[0],10)
        for t in [.12,.29,.55]:
            a=mix(top[0],top[3],t)
            line('amber',dup(a,y=3),dup(a,x=21,y=5,d=-12*s),3.4,2.6)


# The same plan controls the airside shell, both parked craft and the
# queuing court. Coordinates are (u,d), in elevation station units.
_APRON={26:0,19:1,13:2}

def berths(n):
    i=_APRON[n]
    return [(x+45*i,-271-90*i) for x in (624,710)]

def boardwalk(n):
    i=_APRON[n]
    return [(474+13*i,-169-9*i),(520+21*i,-225-45*i),(574+45*i,-271-90*i)]

def apron_outline(n):
    i=_APRON[n];a=45*i;z=berths(n)[0][1]
    h=[(x,d) for x,v,d in hull(val(n))]
    # The four inboard nodes follow the glass at this level. A single
    # continuously flaring deck reaches both airlocks without a floor seam.
    return [h[6],(402,-174-11*i),(450+4*i,-204-26*i),
            (526+a,z-24),(568+a,z-42),(754+a,z-42),
            (777+a,z-20),(781+a,z+15),(759+a,z+42),(640+a,z+42),
            (555+32*i,-173-24*i),h[9],h[8],h[7]]

def apron(floor,add):
    v=val(floor);i=_APRON[floor]
    assert add==45*i
    z=berths(floor)[0][1]
    raw=apron_outline(floor)
    group('30 · double-skin aprons / %02d'%floor)
    slab('slate',raw,v,2.8)
    # Signed mitres keep the nose and flank folds a constant distance from
    # the perimeter, including the oblique section that widens at the gate.
    rim=[V((x,v,d)) for x,d in raw]
    def normal(a,b):
        t=(b-a).normalized()
        return V((-t.z,0,t.x))
    off=[]
    for j,p in enumerate(rim):
        m=normal(rim[j-1],p);n=normal(p,rim[(j+1)%len(rim)])
        off.append((m+n)/max(.52,1+m.dot(n)))
    def at(j,w,y):
        return dup(rim[j]+off[j]*w,y=y)
    height=[16,19,24,34,29,13,8,8,10,20,25,18,16,14]
    def profile(j):
        h=height[j]
        return [at(j,.18,.06),at(j,-.82,2.87),at(j,-.31,5),
                at(j,.39*h,h),at(j,.52*h,h-.51),at(j,.52*h,2.8)]
    for j in range(11):
        p,q=profile(j),profile(j+1)
        for k,m in enumerate(('aluminium','pearl','pearl','steel','graphite')):
            fld(m,[p[k],p[k+1],q[k+1],q[k]])
        line('nickel',p[0],q[0],.49,.37)
        line('titanium',p[1],q[1],.56,.48)
        line('steel',p[3],q[3],.48,.55)
        count=max(1,round((p[2]-q[2]).length/18))
        for t in seg(0,1,count)[:-1]:
            line('titanium',mix(p[2],q[2],t),mix(p[3],q[3],t),.16)
    for j in (0,11):
        fld('graphite',profile(j))

    group('31 · apron perimeter / %02d'%floor)
    for j in range(11):
        a,b=at(j,2.31,-.16),at(j+1,2.31,-.16)
        line('bronze',a,b,.74,.41)
        line('aluminium',dup(a,y=-2.22),dup(b,y=-2.22),.25)
        fld('glass',[a,b,dup(b,y=-2.2),dup(a,y=-2.2)])
        count=max(1,round((b-a).length/9))
        for k in range(count):
            p=mix(a,b,k/count)
            line('steel',dup(p,y=.21),dup(p,y=-2.28),.25)
            q=mix(a,b,(k+.51)/count)
            cyl3('black',q,.57,.5,8)
            cyl3('cyan',dup(q,y=-.34),.39,.38,8)
        if j in (3,4,5,6,7,8,9):
            p,q=at(j,1.12,-.44),at(j+1,1.12,-.44)
            line('graphite',p,mix(p,q,.142),1.93,1.02)
            line('cyan',dup(p,y=-.55),dup(mix(p,q,.131),y=-.55),1.47,.45)
    line('steel',at(11,2.31,.05),at(11,2.31,-2.44),.28)

    # White landing frame and amber outer edge. The landside opening is
    # aligned to the final point of boardwalk(), clear of both taxi circles.
    group('32 · airside ground lines / %02d'%floor)
    def paint(x,d):return V((x+add,v-.061,d+z))
    frame=[paint(x,d) for x,d in ((562,-10),(562,-16),(579,-35),
           (750,-35),(770,-16),(772,13),(754,35),(585,35),(562,16),(562,10))]
    edge('pearl',frame,1.04,.052)
    for j in range(3,9):
        line('gold',at(j,4.6,-.052),at(j+1,4.6,-.052),.64,.04)

    # Tapered three-dimensional Warren truss with two landing shoes deep
    # in the structural ring, continuous top chords and transverse box ties.
    group('33 · triangular keel / %02d'%floor)
    endring=hull(v+57,3)
    roots=[mix(endring[7],endring[8],.19),mix(endring[8],endring[9],.25)]
    tracks=[]
    for j,root in enumerate(roots):
        sg=2*j-1
        box3('graphite',root,(23,20,14),1.1)
        box3('titanium',dup(root,d=-9),(18,9,9),.81)
        for k in (-1,1):
            box3('bronze',dup(root,x=6*k,d=-13.2),(1.36,7.11,1.6),.16)
        chord=[root,V((555+31*j+add,v+33,z+sg*16)),
               V((649+add,v+23,z+sg*22)),V((744+add,v+12,z+sg*20))]
        top=[V((p.x,v+4,p.z)) for p in chord]
        tracks.append(chord)
        edge('graphite',top,6.7,4.2)
        for k,(a,b) in enumerate(pairs(chord)):
            c,d=top[k],top[k+1]
            count=max(3,round((b-a).length/24))
            line('graphite',a,b,8 if k==0 else 5.28,6.41 if k==0 else 4.6)
            line('aluminium',dup(a,d=sg*3.03),dup(b,d=sg*3.03),3.8,3.56)
            xbraced(a,b,c,d,count,2.49,'steel')
            line('titanium',a,c,4.2,3.6)
        line('steel',dup(root,y=-39),chord[1],5.1,5.26)
    for k in range(3):
        n=(5+2*i) if k==0 else 4
        for h in range(n):
            a,b=[mix(q[k],q[k+1],h/n) for q in tracks]
            c=mix(tracks[1][k],tracks[1][k+1],(h+1)/n)
            line('steel',a,b,3.6,3.8)
            line('graphite',a,c,2.71)
    line('steel',tracks[0][-1],tracks[1][-1],3.8,4)

    group('34 · inspection lamps / %02d'%floor)
    def mount(x,d):
        return V((x+add,v+34.2-.11*(x-555),z+d))
    for k in range(4):
        # The underside fixtures share the falling line of the front spar.
        a,b=mount(580+k*40,-17),mount(605+k*40,-8)
        line('shadow',dup(a,x=-2.8),dup(b,x=2.8),8.02,4.21)
        line('nickel',dup(a,x=-1.1,y=2),dup(b,x=1.1,y=2),7.21,2.51)
        line('amber',dup(a,y=3.31),dup(b,y=3.31),4.1,2.03)
        line('white',dup(a,y=4.36),dup(b,y=4.36),1.82,.92)
        for p in (a,b):
            line('steel',p,V((p.x,v+2.7,p.z)),2.03)

def podium():
    group('40 · waterfront bed')
    plan=[(43,-14),(62,-153),(120,-235),(242,-269),(410,-296),(578,-287),(717,-247),
          (853,-166),(906,-85),(914,16),(856,128),(704,213),(541,253),(312,236),(103,144)]
    slab('slate',plan,1242.98,5.32,.55)
    slab('travertine',[(439+(u-439)*.995,d*.995) for u,d in plan],1242.,.98,.16)
    for i in [1,2,3]:
        belt('nickel' if i!=2 else 'bronze',[(x,1242.+i*1.42,d) for x,d in plan],.18)
    group('41 · ground floor porticoes')
    # Folded vaulted aprons hold each of the splayed white pylons at the ground.
    for side in (-1,1):
        # Crown, brow and eave on the public side, then the upper return into the lobby.
        for path in [
          [(84,1242.25,115,13,10),(113,1174,170,75,60),(172,1156,187,91,65),
           (247,1164,193,74,54),(332,1181,192,54,37),(419,1210,175,30,19),(459,1241.99,164,7,2)],
          [(684,1242.25,106,9,4),(715,1167,103,68,46),(745,1151,100,89,63),
           (804,1168,82,87,48),(860,1199,65,51,31),(902,1242.15,50,4,6)]]:
            rings=[]
            for x,y,d,b,h in path:
                rings.append([(x,y,d*side),(x,y+h*.38,(d+b*.13)*side),
                    (x,y+h*.48,(d+b*.03)*side),(x,y+h*.62,(d-b*.7)*side),
                    (x,y-h*.1,(d-b*.86)*side),(x,y-h*.25,(d-b*.56)*side)])
            loft('pearl',rings)
            for j,(u,U) in enumerate(pairs(rings)):
                line('nickel',u[1],U[1],.72)
                a,b=dup(u[2],y=1.01),dup(U[2],y=1.01)
                line('bronze',a,b,1.9,.84)
                line('warm',dup(a,y=.62),dup(b,y=.62),1.09,.56)
                xbraced(u[2],U[2],u[3],U[3],3,1.28)
                for q in range(5):
                    line('aluminium',mix(u[0],U[0],q/5),mix(u[1],U[1],q/5),.17)
                if j%2:
                    x=path[j][0]
                    toe=(x+7,1241.95,path[j][2]*side*.87)
                    line('steel',toe,dup(a,y=1.1,d=-8*side),3.9)
                    line('steel',toe,dup(mix(a,b,.53),d=-12*side),2.6)
                    line('warm',dup(toe,x=-2),dup(dup(a,y=1.,d=-8*side),x=-2),.38)
    group('42 · western cantilever')
    for side in (-1,1):
        spar([(50,1180,side*1,2,5),(86,1155,side*18,18,44),(142,1117,side*39,16,31),(185,1082,side*48,3,9)],'pearl')
        line('steel',(53,1180,side*7),(149,1166,side*39),5)
        xbraced((68,1173,side*12),(161,1107,side*42),(67,1176,side*12),(153,1168,side*39),7,2.15)
def cordage():
    group('25 · inset diagonal elevator struts')
    # Left shoulder heel, interleaved with the two legs of the long spar.
    for s in (-1,1):
        def R(x,y,d):return (x,y,d*s)
        A0=R(208,747,53);B0=R(271,586,68);C0=R(319,511,89)
        g=R(206,734,9)
        for a,b in [(A0,B0),(B0,C0)]:
            line('graphite',a,b,17,13.8)
            line('pearl',dup(a,x=5,d=5*s),dup(b,x=5,d=5*s),9.7,9.2)
        line('steel',A0,R(259,712,44),13,16)
        line('titanium',R(202,737,16),R(247,732,26),7.6,8.1)
        line('graphite',A0,g,13.9)
        line('steel',g,R(267,641,24),11.4)
        # Exposed outriggers tie each suspended truss into the folded shell.
        spine=[R(151,1118,47),R(185,1010,48),R(220,786,61),R(222,682,53)]
        chord=[R(221,1088,105),R(256,976,132),R(309,779,153),R(351,681,135)]
        edge('graphite',spine,11,11)
        edge('steel',chord,5.1,7.2)
        for index,(a,b) in enumerate(pairs(spine)):
            c,d=chord[index],chord[index+1]
            xbraced(a,b,c,d,5,4.1,'graphite',True)
            for j in range(4):
                x=mix(a,b,j/4);z=mix(c,d,j/4)
                line('steel',x,dup(z,x=-9,d=24*s),3.5)
                line('graphite',z,dup(z,x=-9,d=24*s),4.2)
        for y,u,D in [(775,256,74),(918,207,87),(1065,189,74)]:
            line('steel',R(u,y,D),R(u+74,y,D+39),9.5)
            line('graphite',R(u,y,D),R(u+47,y,D-17),8.6)
        line('steel',R(125,1162,47),R(145,1162,171),14.5,12)
    # A closed transfer belt and an extra oblique mast are visible on the back.
    group('26 · rear transfer belt')
    spar([(160,1164,164,15,18),(263,1086,177,29,38),(412,1058,196,22,27),
          (570,1022,183,19,28),(669,989,128,14,28)],'pearl')
    spar([(196,1152,144,8,23),(346,913,178,17,25),(453,761,166,19,31),
          (534,703,123,4,7)],'aluminium',False)
    spar([(462,1053,191,5,13),(599,887,133,15,24),(617,879,97,3,12)],'pearl',False)
    for a,b in [((240,1110,166),(268,1039,68)), ((342,1074,179),(334,999,83)),
                ((412,1058,199),(421,1046,127)),((570,1020,182),(540,992,107)),
                ((668,989,129),(624,984,83)),((625,885,113),(535,879,54)),
                ((343,905,179),(352,900,137)),((451,769,157),(436,733,114))]:
        line('graphite',a,b,7.8,9.3)
        line('nickel',dup(a,y=5),dup(b,y=5),4.85)
    group('27 · heel shoes / folded tracery')
    # Substantial hard points where the large white legs meet the foundations.
    for x,d,u,v,D,w,b in [(103,-171,147,1164,-187,62,58),(103,132,147,1164,145,61,44),
                          (685,-86,733,1157,-92,51,46),(685,85,731,1157,92,48,39),
                          (69,12,121,1134,14,52,65),(83,41,129,1136,43,36,43)]:
        rings=[]
        for t,h,span,depth in [(0.,1242.47,15,21),(.17,1227,19,29),(.69,v+18,w,b),(1.,v,w*.36,b*.58)]:
            center=x+(u-x)*t;z=d+(D-d)*t
            rings.append([(k,h,j) for k,j in octagon(center,z,span*.5,depth*.5,span*.15)])
        loft('pearl',rings)
        outer=-1 if d<0 else 1
        for t in [.18,.83]:
            x1=x+(u-x)*t
            line('steel',(x1,1242,d+2),(u,v,D),3.9,4.2)
        slab('graphite',octagon(x,d,11.8,14.3,3.5),1240.49,1.63)
        slab('bronze',octagon(x,d,11.7,14.1,3.15),1240.27,.68)
        # Foot-level red chamfer echoes the two red flight-deck marks above.
        z1=d+outer*(depth*.63+3)
        z2=D+outer*(b*.63+3)
        tri=[(x+1,1234,z1),(u-4,v+8,z2),(u-17,v+17,z2)]
        plate('red',tri,(0,0,-outer*1.7))
        line('cherry',tri[0],tri[2],.74)
    group('28 · harbour atrium / sculptural steel web')
    # A lit and recessed multi-storey loggia, with a branching diagonal
    # structure that follows the curving line of the glass on both sides.
    def web(y,t,s):
        ring=hull(y,-4.67)
        a=7+t*3.89
        i=int(a);pt=mix(ring[i],ring[i+1],a-i)
        return V((pt.x,y,abs(pt.z)*s))
    for s in (-1,1):
        stations=[0,.095,.196,.30,.41,.535,.69,.83,1]
        for i,t in enumerate(stations):
            low=1199.+10*t; high=1053.+40*t
            base=web(low,t,s)
            crown=web(high,t,s)
            knee=web(1150.+21*t,t,s)
            line('titanium',base,knee,2.7,2.5)
            line('steel',knee,crown,2.78)
            if s==1 or i>2:
                line('graphite',base,web(1242.1,t,s),2.9,2.4)
            else:
                # Transfer the lowest three cells above the clear entrance.
                line('graphite',base,dup(base,y=-2.4,d=13.8),3.2,3.5)
                if i==0:
                    line('steel',base,(433,1195,-172),4.8,4.3)
                    line('steel',(433,1195,-172),(399,1192,-176),3.9,4.1)
            line('bronze',dup(base,d=2*s),dup(knee,d=2*s),.77)
            line('titanium',crown,dup(crown,d=-10*s),5.4)
            if i==len(stations)-1:continue
            T=stations[i+1]
            upper=web(1053.+40*T,T,s)
            last=web(1199.+10*T,T,s)
            mid=web(1150.+21*T,T,s)
            line('bronze',knee,upper,2.8)
            line('steel',mid,crown,2.1)
            if i>0:line('nickel',mid,base,1.82)
            else:line('bronze',knee,last,1.81)
            line('graphite',base,last,4.4)
            line('gold',dup(base,y=2.6),dup(last,y=2.6),.92)
            line('graphite',crown,upper,5.24)
            line('warm',dup(crown,y=2.8,d=-1*s),dup(upper,y=2.8,d=-1*s),1.37)
        for u,v,d in [(677,1132,75),(622,1078,94)]:
            line('steel',(u,v,d*s),(u-71,v+12,d*s),6.4)
        # Reach into both folded feet, and span the eastern lobby opening.
        spar([(559,1032,s*107,3,6),(652,1106,s*104,17,26),(731,1171,s*101,15,22)],'aluminium',False)
        line('steel',(695,1189,95*s),(610,1178,s*69),5.6)
    group('29 · roof and loading court stiffeners')
    for x,y,d in [(694,1136,90),(719,1166,94),(706,1219,82),(146,1174,165)]:
        a=(x,y,-d);b=(x,y,d)
        line('steel',a,b,8.1,8.5)
        xbraced(a,b,dup(a,y=19),dup(b,y=19),9,2.9)
        line('bronze',dup(a,y=19),dup(b,y=19),3.4)
    # Warm silver wrap connecting the separated side footings.
    for x,upper,w,centre in [(719,1146,32,0),(161,1134,22,4)]:
        path=[]
        for t in seg(-1,1,12):
            y=upper+36*t*t
            z=centre+(105 if x>500 else 166)*t
            path.append((x+34*(1-t*t)*(1 if x>500 else -1),y,z))
        edge('pearl',path,w,13.1)
        edge('amber',[dup(v,y=6.9) for v in path],2.32,1.66)
        for i in (1,3,6,9,11):
            a=path[i];b=dup(a,x=-47 if x>500 else 42,y=1242-a[1])
            line('titanium',a,b,3.36)
            line('steel',path[i-1],b,2.53)

def preview():
    section('K77')
    core()
    lifts()
    wing()
    braces()
    shoulder()
    podium()
    cordage()
    for floor,delta in [(26,0),(19,45),(13,90)]:apron(floor,delta)
def build():
    import sys,importlib
    preview()
    for module in ('west_lobby','west_craft','west_plant'):
        if (ROOT/'author'/(module+'.py')).is_file():
            section('K77')
            importlib.import_module(module).build(sys.modules[__name__])
