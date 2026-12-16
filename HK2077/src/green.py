"""Linked street planting in the planter axes of the West Kowloon ground plan.
All foliage is geometry, without camera-facing billboards or alpha-masked quads.
"""
from math import cos,sin,pi,tau,hypot,sqrt
from random import Random

PALETTE=['234031','375632','486738','637c3e','79923f','365844','4f7440','314a2b','92a748','234c3d','809547','2d5833']
def plant(s,x,y,scale,planter,rng,near):
    # meter is a proxy for street furniture only; spend the mesh once per genotype.
    host=s.s
    if not hasattr(host,'trees'):host.trees=[]
    if planter:
        s.box((x,y,5.19),(1.36,1.36,.364),'kw_joint')
        s.box((x,y,5.376),(1.169,1.169,.024),'kw_soil')
    idx=rng.randrange(10)
    h=scale*rng.uniform(.86,1.076)
    host.trees.append((idx,(x,y,5.35 if planter else 5.002),rng.uniform(-pi,pi),h))

def palette(s):
    for j,c in enumerate(PALETTE):s.mat('canopy_%02d'%j,c,rough=.64)
    for j,c in enumerate(('413d34','665546','756357')):s.mat('stem_'+str(j),c,rough=.88)
def build(s,g):
    # plan coordinates and local origin remain independent of the actual mesh pivot.
    for j,(variant,origin,yaw,h) in enumerate(s.trees):
        name='WK.01.Ground.Arbor.Form%02d'%variant
        s.instances[name].append(('WK.01.Canopy.%03d.F%02d'%(j+1,variant),origin,yaw,h))
        if name in s.groups:continue
        s.group(name)
        plant_form(s,variant)
    public=[(zone,v) for zone,field in [('HK.07.Admiralty','admiralty_trees'),('HK.06.Greenbelt','square_trees'),('WK.01.SkyGarden','deck_trees'),('WK.02.K9.Gardens','austin_trees'),('HK.04.Greenbelt','public_trees')] for v in getattr(s,field,[])]
    for j,(key,(x,y,z,h,yaw)) in enumerate(public):
        variant=(j*13+5)%10
        name='WK.01.Ground.Arbor.Form%02d'%variant
        assert name in s.groups
        s.instances[name].append((key+'.Tree%04d'%j,(x,y,z),yaw,h))
    print('PLANTING',len(s.trees)+len(public),'physical trees',sum(k.startswith('WK.01.Ground.Arbor') for k in s.instances),'linked forms',flush=True)

def branch(s,p,q,a,b,mat,n=6):
    dx,dy,dz=q[0]-p[0],q[1]-p[1],q[2]-p[2]
    dist=hypot(dx,dy,dz)
    if dist<.01:return
    c=hypot(dx,dy)
    if c>.0001:
        U=(-dy/c,dx/c,0)
        V=(-dz*dx/c/dist,-dz*dy/c/dist,c/dist)
    else:
        U,V=(1.,0.,0.),(0.,1.,0.)
    def ring(k,r):
        return [tuple(k[j]+r*(U[j]*cos(tau*m/n)+V[j]*sin(tau*m/n)) for j in range(3)) for m in range(n)]
    s.loft([ring(p,a),ring(q,b)],mat)

def plant_form(s,j):
    r=Random(401201+j*27)
    bark='stem_'+str(j%3)
    high=r.uniform(6.19,7.92)
    radius=r.uniform(2.03,2.94)
    yaw=r.random()*tau
    def pt(p,a,h,v):return p[0]+h*cos(a),p[1]+h*sin(a),p[2]+v
    foot=(0,0,-.08);base=pt(foot,yaw,.051,.73)
    trunk=pt(base,yaw,.142,1.819)
    crotch=pt(trunk,yaw+.61,.205,1.11)
    branch(s,foot,base,.235,.171,bark,9)
    branch(s,base,trunk,.178,.137,bark,8)
    branch(s,trunk,crotch,.14,.112,bark,7)
    for i in range(6):
        p=pt((0,0,.00),yaw+i*1.046,.482,.016)
        branch(s,p,(.006,.004,.364),.029,.105,bark,5)
    for i in range(10):
        az=yaw+i*2.39996+r.uniform(-.312,.312)
        origin=(trunk if i<3 else crotch)
        t=(i+.33)/10
        u=pt(origin,az,.19+radius*(1.-t)*.29,.52+t*.81)
        v=pt(crotch,az+r.uniform(-.168,.211),radius*(1.-.81*t)*.886,(high-4.18)*t+.223)
        branch(s,origin,u,.087-.035*t,.069-.033*t,bark)
        branch(s,u,v,.059,.032,bark)
        for k in range(4):
            theta=az+(k-1.5)*.685+r.uniform(-.18,.139)
            tip=pt(v,theta,r.uniform(.52,.91),r.uniform(.019,.693))
            branch(s,v,tip,.034,.0167,bark,4)
            for m in range(4):
                phi=theta+(m-1.5)*1.222+r.uniform(-.209,.19)
                t0=pt(tip,phi,r.uniform(.312,.573),r.uniform(-.26,.361))
                branch(s,tip,t0,.017,.0057,bark,4)
                # Leaf sprays follow each twig, with alternating pitch and angle.
                slot=j%4
                shade=[(0,1,2,3,7),(0,5,6,9,11),(1,3,4,10,2),(7,3,2,5,11)][slot]
                axes=[(tip,t0,phi)]
                for sp in (-1.,1.):
                    f=.52+.19*sp
                    stem=tuple(tip[a]+f*(t0[a]-tip[a]) for a in range(3))
                    phase=phi+sp*1.172
                    last=pt(stem,phase,r.uniform(.249,.388),r.uniform(-.137,.219))
                    branch(s,stem,last,.0079,.0022,bark,3)
                    axes.append((stem,last,phase))
                for z in range(23):
                    start,end,azimuth=axes[z%3]
                    f=min(1.,(z//3+.613+r.uniform(-.27,.307))/(7.64 if z%3<2 else 6.59))
                    a=tuple(start[j]+f*(end[j]-start[j]) for j in range(3))
                    h=azimuth+z*2.399963+r.uniform(-.37,.37)
                    length=r.uniform(.125,.267)
                    w=length*r.uniform(.191,.406)
                    pitch=r.uniform(-.641,.391)
                    b=pt(a,h,length,length*pitch)
                    e=pt(a,h,.51*length,.395*length*pitch+.024)
                    left=pt(e,h+pi/2,w,-.019)
                    right=pt(e,h-pi/2,w,-.012)
                    c=r.choice(shade)
                    if a[2]>high*.85 and r.random()<.31:c=r.choice((4,8,10))
                    s.mesh([a,right,b,left,e],(0,1,4,1,2,4,2,3,4,3,0,4),'canopy_%02d'%c)
