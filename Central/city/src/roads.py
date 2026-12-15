"""Central surface transport. OSM carriageway and bridge alignments, inferred clearances."""
from meshkit import *
from landscape import grd
import public_piers
from collections import defaultdict
from shapely.geometry import LineString,box
from shapely import affinity as AF
from functools import lru_cache
import re
from avenue import R,K
@lru_cache(50000)
def base(x,y):
    if -232<x<615 and y>-230 and y<440:return 3.925
    return float(grd([[x,y]])[0])
def val(a,d):
    f=re.search(r'[-+]?[0-9.]+',str(a or ''))
    try:return float(f[0]) if f else d
    except:return d
def road_info(t):
    k=t.get('highway')
    small=k in ('footway','path','pedestrian','steps','cycleway')
    path=t.get('bridge') not in (None,'no','0',False) or val(t.get('layer'),0)>0
    if small and t.get('footway')=='crossing':path=False
    if not k or t.get('tunnel') not in (None,'no') or val(t.get('layer'),0)<0 or (t.get('level') is not None and not path):return None
    count=int(val(t.get('lanes'),1 if k in ('service','motorway_link','unclassified','trunk_link','residential') else 2))
    w=val(t.get('width'),(3.73 if path else 2.51) if small else count*3.24+.451)
    return k,small,path,min(20.5,max(1.,w)),count
def course(p):
    xy=np.asarray(p)[:,:2];diff=xy[1:]-xy[:-1];seg=np.linalg.norm(diff,axis=1)
    valid=np.r_[True,seg>.075]
    if valid.sum()<2:return
    xy=xy[valid];diff=xy[1:]-xy[:-1];seg=np.linalg.norm(diff,axis=1)
    unit=diff/np.maximum(.001,seg[:,None])
    l=np.vstack([unit[0],unit]);r=np.vstack([unit,unit[-1]])
    avg=l+r;avg/=np.maximum(.001,np.linalg.norm(avg,axis=1)[:,None])
    norm=avg[:,::-1]*[-1,1]/np.maximum(.53,(avg*l).sum(axis=1)[:,None])
    return xy,seg,unit,norm
def line_mesh(m,pts,w,lift,tag,guard=False,covered=False,lanes=1,close=False):
    low=min(v[1] for v in pts)
    if (low< -235 or min(v[0] for v in pts)<-248 and low<100) and len(pts)>1 and lift<1.0:
        pts=list(LineString(np.asarray(pts)[:,:2]).segmentize(1.5 if low< -235 and low> -805 and -880<pts[0][0]<880 else 4.2).coords)
    rr=course(pts)
    if not rr:return
    xy,seg,unit,normal=rr;n=len(xy)
    roadZ=np.array([base(round(x,2),round(y,2)) for x,y in xy])+lift
    if lift>1 and min(roadZ)<18:roadZ=np.maximum(roadZ,3.93+lift)
    def edge(d,h):
        return np.column_stack((xy+normal*d,roadZ+h)).tolist()
    def ribbon(a,b,ha,hb,k):
        v=edge(a,ha);w1=edge(b,hb)
        for j in range(n-1):m.quad(v[j],v[j+1],w1[j+1],w1[j],k)
    a=w/2
    ribbon(-a,a,0,0,tag)
    if lift<1 and not guard and not close:return
    if guard or lift>1:
        drop=.608 if covered else 1.02
        ribbon(a,-a,-drop,-drop,'BaseStone')
        for side in (1,-1):
            r=side*a
            ribbon(r,r,-drop,.079,'Clad')
            ribbon(r-.093,r+.093,.092,.092,'Stone')
            if not guard:continue
            if not close:
                ribbon(r,r,0,.91,'Stone');continue
            if not covered:ribbon(r,r,.05,.696,'Clad')
            else:ribbon(r,r,.03,.712,'PierGreen' if lift<4 else 'Clad')
            for z in ((.78,.998,1.14) if covered else (.899,)):
                u=edge(r,z)
                for p,q in zip(u,u[1:]):m.bar(p,q,.061,.06,'Steel')
        if covered:
            ribbon(-a-.28,a+.28,3.31,3.31,'Sail')
            for side in (1,-1):
                r=side*(a+.275)
                ribbon(r,r,3.09,3.38,'PierGreen')
            ribbon(-.071,.071,3.159,3.159,'Fluor')
        last=6;total=0
        for j,d in enumerate(seg):
            if d<.03:continue
            u=unit[j];sx,sy=-u[1],u[0]
            if covered and close:
                for t in np.arange(0,d,4.3):
                    x,y=xy[j]+u*t;z=roadZ[j]+(roadZ[j+1]-roadZ[j])*t/d
                    for s in [-1,1]:
                        p=(x+sx*(a-.125)*s,y+sy*(a-.125)*s)
                        m.pipe((*p,z),(*p,z+3.151),.084,'PierGreen',8)
                        m.bar((*p,z+2.552),(p[0]-sx*s*.65,p[1]-sy*s*.65,z+3.162),.083,.089,'PierGreen')
                    m.bar((x+sx*a,y+sy*a,z+3.17),(x-sx*a,y-sy*a,z+3.17),.189,.169,'Steel')
            while last<total+d:
                x,y=xy[j]+u*(last-total);z=roadZ[j]+(roadZ[j+1]-roadZ[j])*(last-total)/d
                floor=base(round(x,2),round(y,2))-.1
                ax=(x-pier0[0])*cos(pierR)+(y-pier0[1])*sin(pierR)
                ay=-(x-pier0[0])*sin(pierR)+(y-pier0[1])*cos(pierR)
                aa,bb=ml(x,y)
                if covered and -47.9<aa<47.3 and -97.8<bb<-86.4:floor=max(floor,10.817)
                approach=abs(ax)<10.26 and -72<ay<-37.6
                boulevard=121.23<aa<127.24 and -3<bb<132
                atrium=50.36<aa<73.6 and 17<bb<87
                if z-drop-floor>1.2 and not (approach or boulevard or atrium):
                    r=.427 if covered else .805
                    m.pipe((x,y,floor),(x,y,z-drop-.48),r,'Stone',9,r*1.067)
                    m.pipe((x,y,z-drop-.48),(x,y,z-drop),r*1.067,'Stone',9,r*1.83)
                    m.bar((x+sx*w*.32,y+sy*w*.32,z-drop-.13),(x-sx*w*.32,y-sy*w*.32,z-drop-.13),.96,.381,'Stone')
                last+=21.56 if covered else 29.18
            total+=d
    if not close or tag!='Road':return
    for i in range(1,lanes):
        dd=w*(i/lanes-.5)
        lines=edge(dd,.008)
        for j,d in enumerate(seg):
            p,q=lines[j:j+2]
            for t in np.arange(.81,d-.12,5.91):
                r=add(p,mul(sub(q,p),t/d));r2=add(p,mul(sub(q,p),min(d,t+2.3)/d))
                m.bar(r,r2,.107,.004,'CurbMark')

def junction(w):
    m=w.mesh('Man Yiu · junction and crossing','11 中環 / Streets',mxy(0,0),angle)
    m.box((122.6,-1.3,3.889),(25.72,27.0,.141),'Road')
    for i in (-1,1):
        if i==1:m.bar((116.1,-11.96,3.969),(116.1,-.11,3.969),.39,.007,'CurbMark')
        for a in (np.arange(-12.64,13.,1.12) if i==1 else []):
            m.bar((112.25,a,3.97),(115.95,a,3.97),.529,.008,'BusYellow')
        for k in range(-2,3):
            x=128.7;z=3.978
            p=LineString([(x-14,-14.+k*6.12),(x+14,14.+k*6.12)]) if i==1 else LineString([(x-14,14.+k*6.12),(x+14,-14.+k*6.12)])
            p=p.intersection(box(118,-11,139.3,12.24))
            if p.length>.041:
                m.bar((*p.coords[0],z),(*p.coords[-1],z),.137,.006,'BusYellow')
    for a,b in [((118,-11),(139.3,-11)),((118,12.24),(139.3,12.24)),((118,-11),(118,12.24)),((139.3,-11),(139.3,12.24))]:
        m.bar((*a,3.979),(*b,3.979),.139,.007,'BusYellow')
    m.done()
def waterfront(world):
    m=world.mesh('Pier apron and promenade','12 碼頭 / Shore',pxy(0,0),pierR)
    m.box((.53,-48.62,-.052),(59.28,20.4,.171),'WalkGrey')
    m.box((.28,-41.14,-.029),(28.17,4.03,.209),'Stone')
    for y in (-54.,-49.,-44.,-39.):
        for x in (13.64,-13.64):
            m.pipe((x,y,-.06),(x,y,.852),.092,'Steel',10)
            m.pipe((x,y,.761),(x,y,.788),.096,'Safety',10)
    for xi in (-18.49,18.5):
        for y in [-51.,-42.65]:
            m.box((xi,y,.249),(4.02,1.8,.63),'BaseStone')
            m.box((xi,y,.589),(4.19,1.92,.089),'Clad')
            m.box((xi,y,.678),(3.953,1.651,.103),'Earth')
    for x in (-6.41,-4.73,4.73,6.41):
        for y in np.arange(-56.,-39.5,.259):
            m.box((x,y,.045),(.241,.23,.017),'BusYellow')
            for i in (-1,0,1):m.box((x+.071*i,y,.059),(.024,.195,.012),'Safety')
    m.done()
def build():
    from footbridges import replaces_walk
    world=Pack('roads');geo=[];jobs=collections.defaultdict(list)
    primary=box(-760.,-668.,870.,417.)
    zone=box(-345.,-383.,392.,305.)
    active=AF.rotate(AF.translate(box(-135.9,-32.7,110.,21.4),-85,-10),math.degrees(angle),origin=(-85,-10))
    dock=AF.rotate(AF.translate(box(-15.4,-39.8,15.4,40),*pier0[:2]),math.degrees(pierR),origin=pier0[:2])
    for r in read('routes'):
        if r['id'] in public_piers.WALK_IDS:continue
        if r['id'] in (1243711375,1243711378):continue  # station skylight, neither a crosswalk nor a ramp
        spec=road_info(r['tag'])
        if not spec:continue
        k,small,height,w,count=spec
        guide=LineString(r['p']);coords=guide
        if not guide.intersects(primary) and (small or k in ('service','unclassified')):continue
        if guide.length<.42:continue
        if guide.intersects(active) and r['core']:coords=coords.difference(active)
        if r['id']==364280155:coords=coords.difference(active.buffer(3.12))
        if guide.intersects(dock):coords=coords.difference(dock)
        name=r['tag'].get('name:en','')
        close=guide.intersects(zone)
        if small and not height and (not r['core'] or guide.length<4.2):continue
        if k=='steps' and not height:continue
        # Grades and median widths are inferred. Keep edges at distinct depths.
        level=max(1,min(3,val(r['tag'].get('layer'),1.)))
        if height:lift=(5.95 if small else 5.786)+(level-1)*5.28
        else:lift=.013 if small else (.024+.001*(r['id']%7))
        if height and small and guide.distance(S.Point(173.,157.))<56:lift=4.22
        for c in S.get_parts(coords):
            if c.geom_type!='LineString' or c.length<.12:continue
            c=c.simplify(.042 if close else .36)
            if c.length>51 and not close:c=c.segmentize(26)
            p=list(c.coords)
            upper=r['id'] in (27593614,817797279,148461539)
            if r['core'] or upper:
                geo.append([k,round(w,2),round(lift,3),name,[[round(x,2),round(y,2)] for x,y in p],r['id']])
            index='Elevated' if height else 'Ground'
            if small:index+=' paths'
            if not r['core']:index='Regional'
            tile=(index,round(p[0][0]/221),round(p[0][1]/221))
            # Preserve the transport index above. Traversable upper meshes and
            # their access ramps are built once in the pedestrian pack.
            if small and replaces_walk(r):continue
            if upper:continue
            jobs[tile].append((p,w,lift,'WalkGrey' if small else 'Road',height,small and height,count,close and not small or height and close))
    for (index,x,y),ls in sorted(jobs.items()):
        m=world.mesh(index+' %d %d'%(x,y),'11 中環 / Streets',groupKey=index)
        for args in ls:
            line_mesh(m,*args)
            if len(m.v)>75000:m.chunksubmit()
        m.done()
    waterfront(world);junction(world)
    from quays import dress
    dress(world,geo)
    (OUT/'coast.json').write_text(json.dumps(read('coast'),separators=(',',':')))
    (OUT/'roads.json').write_text(json.dumps(geo,ensure_ascii=False,separators=(',',':')))
    print('Spatial paths',len(geo),len(jobs),flush=True)
    world.write()
if __name__=='__main__':build()