"""Botanical geometry for the harbour edge: pinnate palms, camphors and hedges.
All dimensions are metres. No billboards or front-facing sprites."""
from avenue import *
from random import Random
from math import asin
rng=Random(20261120)
u=rng.uniform
pick=rng.choice
table([('Bark','615240',.88,.022,0,1,'wood'),('Cortex','817159',.89,.011,0,1,'wood'),
       ('GreenBark','7b8144',.72,.02),('Tip','aeb95e',.56,.07,0,1,'leaf'),
       ('ShadeLeaf','28451e',.714,.02,0,1,'leaf'),('Chestnut','537328',.65,.025,0,1,'leaf'),
       ('Olive','75823a',.72,.017,0,1,'leaf'),('Juniper','35613e',.626,.04,0,1,'leaf'),
       ('Blossom','eb8054',.558,.01,0,1,'leaf'),('Rosebud','d84530',.58,.01,0,1,'leaf')])
G='13 行道樹 / Planting'
def pol(a,w,h=0):return (cos(a)*w,sin(a)*w,h)
def palm(m,x,y,z,h,r,near):
    a=u(-pi,pi)
    br=add((x,y,z+h*.769),pol(a,u(.09,.37)))
    prev=(x,y,z)
    for j in range(12):
        t=(j+1)/12;next=add((x,y,z),mul(sub(br,(x,y,z)),t))
        next=add(next,pol(a-.5,.133*sin(t*pi)))
        r0=.148+.105*(1-t)**4+.034*t*t
        m.pipe(prev,next,r0,'Bark' if j%3==0 else 'Cortex',8,r0*.94,False)
        if near:m.pipe(next,add(next,(0,0,.042)),r0*1.017,'Root',8,r0*.96,False)
        prev=next
    end=add(br,(0,0,.73))
    m.pipe(br,end,.221,'GreenBark',9,.156)
    count=16 if near else 12
    for i in range(count):
        theta=a+2.39996*i+u(-.108,.108)
        hz=(i+.59)/count
        start=add(br,(0,0,.156+.594*hz))
        size=r*(1.06-.64*hz**3)*u(.941,1.071)
        d=u(-.26,.26)
        bend=.466+1.54*hz
        def point(t):
            return add(start,pol(theta+t*d,size*(.792*t+.215*t*t),size*(bend*t-(1.296-.381*hz)*t*t)))
        blade=pick(['Chestnut','Deep','Canopy','Juniper','ShadeLeaf','Sap'])
        secondary=pick(['Chestnut','Canopy','Sap'])
        n=17 if near else 10
        for j in range(5):
            s=j/5
            m.bar(point(s),point(s+.2),.018+.042*(1-s),.015+.038*(1-s),'GreenBark')
        for j in range(n):
            t=.053+.947*j/n
            pt=point(t)
            for side in (-1,1):
                k=theta+side*(1.025*pow(1.07-t,.31)+u(-.12,.13))
                f=.493*pow(max(.001,sin(t*pi)),.59)*u(.876,1.235)
                middle=add(pt,pol(k,f*.65,u(-.095,.103)+f*.07))
                tip=add(pt,pol(k+u(-.19,.19),f,-f*(.204+(.74-hz)*.664)+u(-.174,.03)))
                wing=pol(k+pi*.5,.034 if near else .069,u(-.038,.021))
                m.quad(pt,sub(middle,wing),tip,add(middle,wing),blade if rng.random()<.74 else secondary)
    for j in range(6):
        pt=add(br,pol(a+2.399*j,.178,.17))
        m.pipe(pt,add(pt,(0,0,-u(.165,.24))),.06,'GreenBark',6,.087)
def lance(m,start,a,b,w,k,lt):
    end=add(start,pol(a,b,lt))
    h=add(start,mul(sub(end,start),.453))
    delta=pol(a+pi*.5,w,u(-.37,.37)*w)
    h=add(h,(0,0,.224*w))
    m.quad(start,sub(h,delta),end,add(h,delta),k)
def tuft(m,pos,r,zr,n,lit,small=False):
    keys=['Deep','Canopy','ShadeLeaf','Green','Green','Chestnut','Canopy','Chestnut','Chestnut','Olive','Lime','Sap','Tip']
    for i in range(n):
        t=u(-1.,1.)
        a=u(-pi,pi)
        d=pow(rng.random(),.46)*sqrt(1.-t*t)
        b=add(pos,pol(a,r*d,zr*t))
        lf=u(.12,.243) if small else u(.198,.423)
        level=min(12,max(0,int(4.1+lit*4.7+t*3.15+u(-3.07,2.961))))
        lance(m,b,a+u(-1.4,1.4),lf,lf*u(.215,.483),keys[level],lf*u(-.85,.733))
def shade_tree(m,x,y,z,h,r,near):
    a=rng.uniform(0,tau);v=(x,y,z)
    root=add(v,pol(a,.103,h*.303))
    middle=add(root,pol(a,.197,h*.19))
    m.pipe(v,root,.194,'Bark',12,.145)
    m.pipe(root,middle,.149,'Bark',10,.121)
    for i in range(7):
        b=a+tau*i/7
        foot=add(v,pol(b,u(.24,.471),.018))
        m.pipe(foot,add(v,pol(b,.107,u(.26,.92))),.072,'Root',7,.066)
    for j in range(8):
        k=a+j*2.3999+u(-.23,.23)
        node=add(root,mul(sub(middle,root),u(.03,1.17)))
        if j>5:node=middle
        t=.59+j*.045+u(-.061,.059)
        dist=r*(1.22-t*.816)
        fork=add((x,y,z+h*t*.9),pol(k,dist*.617))
        arm=add((x,y,z+h*t),pol(k,dist))
        m.pipe(node,fork,.105-.0046*j,'Bark',7,.064)
        m.pipe(fork,arm,.069,'Bark',6,.048)
        for i in (-1,0,1):
            c=k+i*.952+u(-.26,.21)
            bud=add(arm,pol(c,u(.29,.38)*r,u(-.084,.54)))
            m.pipe(arm,bud,.042,'Root',5,.018)
            for j2 in (-1,1):
                leaf=add(bud,pol(c+.97*j2,u(.076,.172)*r,u(-.099,.253)))
                if near:m.pipe(bud,leaf,.021,'Root',5,.008)
                tuft(m,leaf,r*.268,r*.189,182 if near else 89,t*.905-.41)
def hedge(m,x,y,w,d,z,h,near,flowers=False):
    n=max(3,math.ceil(w/.38))
    for i in range(n):
        t=(i+.5)/n
        a=x+w*(t-.5)
        for s in [-1,1]:
            centre=(a,y+d*.228*s,z+h*(.497+u(-.083,.076)))
            tuft(m,centre,.351,h*.406,94 if near else 57,u(-.126,.39),True)
            if flowers and rng.random()>.49:
                for j in range(4):
                    q=add(centre,(u(-.22,.24),u(-.25,.25),u(.159,.312)))
                    c=u(0,tau)
                    for e in range(3):lance(m,q,c+e*2.094,u(.073,.096),.04,'Blossom' if e==1 else 'Rosebud',u(-.028,.032))
def run():
    pts=json.loads((OUT/'avenue.json').read_text())
    w=Pack('flora')
    for i,(x,y,h,r,k,z) in enumerate(pts['trees']):
        m=along(w,k+' %02d'%(i+1),G)
        (palm if k=='palm' else shade_tree)(m,x,y,z,h,r,abs(x+12.)<67.)
        m.done()
    for i,b in enumerate(pts['bushes']):
        m=along(w,'Hedge %03d'%(i+1),G)
        hedge(m,*b,abs(b[0]+18)<72.,b[1]<0 and i%5<2)
        m.done()
    for i,x in enumerate([-18.49,18.5]):
        for j,y in enumerate([-51.,-42.65]):
            m=w.mesh('Quay garden %d'%(i*2+j+1),G,pxy(0.,0.),pierR)
            shade_tree(m,x,y,.692,u(5.15,6.12),2.253,True)
            hedge(m,x,y,3.9,1.64,.685,.481,True,True)
            m.done()
    for i,(x,y,z,h,r,kind) in enumerate(pts.get('canopy',[])):
        m=w.mesh('Harbour • '+kind+' %03d'%i,G,(x,y,z))
        (palm if kind=='palm' else shade_tree)(m,0.,0.,0.,h,r,kind=='palm')
        m.done()
    for i,(x,y,dx,dy,z,h,rot,flowers) in enumerate(pts.get('shrub',[])):
        m=w.mesh('Roadside shrub %03d'%i,G,(x,y,z),rot)
        hedge(m,0.,0.,dx,dy,0.,h,False,flowers)
        m.done()
    w.write()
if __name__=='__main__':run()
