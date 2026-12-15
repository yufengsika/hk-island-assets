"""Walkable Central pedestrian network, in the native east / north / mPD frame.

Centreline vertices, bridge status, steps, cover and junctions use the OSM
extract in geo/routes, © OpenStreetMap contributors, ODbL 1.0. No GPS/XY
crossing is taken to mean a connection unless the paths share an OSM node.
Grades are fitted to the local terrain and the section controls already used
by harbour_returns, pier_links, the mall and exchange_rooms. An OSM layer
number is a drawing order, not an altitude. Unmeasured bridge sections,
supports, stair flights, canopy widths and Exchange edge circulation are
interpretations for this world. There are no shortcuts between levels.
"""
from collections import defaultdict, Counter
from math import atan2, ceil, cos, hypot, sin, sqrt
import json
import heapq
import re

import numpy as np
import shapely as S
from shapely.geometry import Point, LineString, Polygon, box
from meshkit import QA, OUT, read, table, mxy, ml, parts
from landscape import grd
from public_piers import WALK_IDS
from pier_links import EXCLUDED, SHARED_END
import western_portals as west
import market_links as market
try:
    import generic_portals as interiors
except ModuleNotFoundError as problem:
    if problem.name!='generic_portals':raise
    interiors=None
LANDINGS=getattr(interiors,'LANDINGS',frozenset()) | {1191427966}
FITTED=getattr(interiors,'INDOOR',frozenset())
# The recorded loops are paths beneath the existing station skylight.
# Its actual roof is already modelled. Do not add a second deck or awning.
STATION_SKY={1243711375,1243711378}

IFC = {364280155,1374946179,1145065720,1145065719}
FINANCE = {32511520,816482296,816482297}
# The compass T at the Exchange frontage does not represent a second
# structure floating through the three surveyed towers. Handle as a gallery.
EXCHANGE = {728778434,1090683504,107302753,
            1229261625,849116696,1229261626,
            1229261627,148554991,1229261629,1229261631,
            148554976,1229261628,1229261632,148554980}
OWNED = set(EXCLUDED) | IFC | FINANCE | EXCHANGE | set(WALK_IDS) | {west.A,west.EXTERIOR} | market.OWNED | STATION_SKY
# Low street shoulders and two-sided grade links. Their layer number orders
# the crossing features. It does not imply a six-metre ascent at either end.
LOW_LINKS={1291189412,1117392676,1267787207,1267787216,1267787225,764334616,1328572530}
UNCONFIRMED={}
FOOT = {'footway','path','pedestrian','steps','cycleway'}
EXTENT = box(-760.,-668.,870.,417.)
NEAR = box(-365.,-380.,365.,315.)
LABEL = '中環行人天橋'
GROUP = '36 中環 / Elevated walkways'

table([
    ('FB granite','a69a8c',.48,.052,0,1,'tiles',.155),
    ('FB tile','a1aaa9',.471,.09,0,1,'tiles',.14),
    ('FB reveal','53605f',.392,.472),
    ('FB turquoise','1e514f',.323,.461),
    ('FB sage','6e8584',.394,.42),
    ('FB quartz','d8d5c9',.47,.19),
    ('FB stone','b4b1a5',.65,.071,0,1,'stone'),
    ('FB fascia','cdc8b9',.407,.284),
    ('FB brass','bd945b',.263,.669),
    ('FB nickel','aeb6b5',.242,.742),
    ('FB tread','8f9490',.628,.043,0,1,'stone'),
    ('FB tactile','d8ad51',.493,.127),
    ('FB frosted','87a7a2',.24,.155,0,.415,'glass',.49),
    ('FB lamp','e8e2d0',.41,.098,1.11),
])


def _num(v,d=0.):
    m=re.match(r'^\s*([+-]?\d+(?:\.\d+)?)',str(v))
    return float(m[1]) if m else d


def _bridge(t):
    return ((t.get('bridge') not in (None,'no','0',False) or _num(t.get('layer'))>0)
            and t.get('footway')!='crossing')


def _deck(t):
    return _bridge(t) or _num(t.get('level'))>0


def _surface(t):
    return (t.get('highway') in FOOT and t.get('tunnel') in (None,'no')
            and _num(t.get('layer'))>=0 and _num(t.get('level'))>=0)


def replaces_walk(row):
    """Only bypass old mesh generation. roads.json retains its source lines."""
    t=row['tag']
    return (row['id'] in OWNED or row['id'] in LANDINGS or
            (_surface(t) and _deck(t)))


def _q(p):
    return [round(float(c),4) for c in p]


def _polygon(g):
    return [[[_q(xy) for xy in rr.coords[:-1]] for rr in (p.exterior,*p.interiors)]
            for p in parts(g) if p.area>.0006]


def _dist(a,b):
    return hypot(b[0]-a[0],b[1]-a[1])


def _lerp(a,b,t):
    return tuple(u+(v-u)*t for u,v in zip(a,b))


def _xy(p):
    return tuple(p[:2])


def _line(p):
    return LineString([_xy(a) for a in p])


def _ground(z):
    return round(float(z)+.013,4)



class _Pavement:
    """Resolve irregular street mouths against the triangles already delivered.

    Terrain is sampled in two distinct ways in the city pack. Land is a
    triangulation of the DTM. Each street or pavement is a ribbon built at
    the centreline elevation. On the hills an outside kerb can be over a
    metre above the terrain below it. Use those rolled-out, physical surfaces
    only for the ends and underlay of links at grade. No elevated road,
    painted marking, overpass or private floor is a street datum here.
    """
    def __init__(self,book):
        self.book=book
        self.index=[]
        self.stats={}
        for name in ('island','roads'):
            path=OUT/(name+'.bin')
            if not path.is_file():
                # Optional when inspecting this module outside a full build.
                self.stats[name]='No generated pack, using landscape.grd'
                continue
            faces=list(self.faces(path,name))
            if not faces:
                raise ValueError('Empty street elevation layer: '+str(path))
            tri=np.concatenate(faces,axis=0)
            lo=tri[:,:,:2].min(axis=1)
            hi=tri[:,:,:2].max(axis=1)
            tree=S.STRtree(S.box(*lo.T,*hi.T))
            a=tri[:,0,:]
            b=tri[:,1,:]-a
            c=tri[:,2,:]-a
            inv=1./(b[:,0]*c[:,1]-b[:,1]*c[:,0])
            self.index.append((tree,a,b,c,inv))
            self.stats[name]=len(tri)
        print('PUBLIC STREET TRIANGLES',self.stats,flush=True)
        book.log['gradeSources'].append(self.stats)

    @staticmethod
    def faces(path,src):
        raw=path.read_bytes()
        n=int.from_bytes(raw[:4],'little')
        head=json.loads(raw[4:4+n].rstrip(b'\x00'))
        if head['src']!=src or head['origin']!=[834450,816250,0]:
            raise ValueError('Conflicting horizontal/vertical datum '+str(path))
        for m in head['objs']:
            if src=='island':
                if m.get('class')!='terrain':
                    continue
            elif m.get('groupKey') not in ('Ground','Ground paths'):
                continue
            o=4+n+m['off']
            nv,nf=m['nv'],m['nf']
            v=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=o).reshape(-1,3)+np.asarray(m['o'])
            o+=nv*12
            fc=np.frombuffer(raw,dtype='<u2' if nv<65536 else '<u4',
                             count=nf*3,offset=o).reshape(-1,3)
            if src=='roads':
                t=np.frombuffer(raw,dtype='<u2',count=nf,offset=o+((fc.nbytes+3)//4)*4)
                ok=np.array([k in ('Road','WalkGrey') for k in m['tags']],dtype=bool)
                fc=fc[ok[t]]
            tri=v[fc]
            x,y=tri[:,:,0],tri[:,:,1]
            area=(x[:,1]-x[:,0])*(y[:,2]-y[:,0])-(x[:,2]-x[:,0])*(y[:,1]-y[:,0])
            good=((x.min(axis=1)<910.) & (x.max(axis=1)>-909.) &
                  (y.min(axis=1)<448.) & (y.max(axis=1)>-795.) & (abs(area)>.000001))
            if good.any():
                yield tri[good]

    def levels(self,xy):
        # At a kerb also check the immediate shoulder under either shoe.
        # Keep flat reclaimed plazas and explicitly levelled piers unchanged.
        p=np.asarray(xy,dtype=float).reshape(-1,2)
        base=np.asarray(grd(p),dtype=float)
        x,y=p.T
        use=np.flatnonzero((y<-235.)|((x<-236.)&(y<69.)))
        if not len(use) or not self.index:
            return base
        offsets=np.array([(0,0),(.208,0),(-.208,0),(0,.208),(0,-.208),
                          (.147,.147),(-.147,.147),(.147,-.147),(-.147,-.147)])
        q=(p[use,None,:]+offsets).reshape(-1,2)
        points=S.points(q)
        ref=np.repeat(base[use],len(offsets))
        top=ref.copy()
        for tree,a,b,c,inv in self.index:
            i,j=tree.query(points)
            d=q[i]-a[j,:2]
            s=(d[:,0]*c[j,1]-d[:,1]*c[j,0])*inv[j]
            t=(d[:,1]*b[j,0]-d[:,0]*b[j,1])*inv[j]
            z=a[j,2]+s*b[j,2]+t*c[j,2]
            ok=(s>=-.00001)&(t>=-.00001)&(s+t<=1.00001)&(z<=ref[i]+1.89)
            np.maximum.at(top,i[ok],z[ok])
        top=top.reshape(-1,len(offsets))
        finish=np.maximum(top[:,0],top.max(axis=1)-.058)
        base[use]=np.where(finish>base[use]+.039,finish,base[use])
        return base

    def thresholds(self,p):
        d=grd(p)
        level=self.levels(p)
        for xy,z,target in zip(p,d,level):
            if target>z+.072:
                self.book.log['streetContacts'].append(
                    [*_q(xy),round(float(z),4),round(float(target),4)])
        return level


class _Book:
    def __init__(self,w,out):
        self.w=w
        self.out=out
        for k in ('floors','slopes','entries','paths','lifts','supports'):
            out.setdefault(k,[])
        self.before={k:len(v) for k,v in out.items() if isinstance(v,list)}
        self.nf=w.nf
        self.seq=Counter()
        self.checked=set()
        self.fittings=[]
        self.tubes=None
        self.bases={}
        self.meshes={}
        self.log=defaultdict(list)
        self.routes={}
        self.way=None
        self.route_ids=defaultdict(list)

    def mesh(self,p,style):
        # Bounded objects let the renderer cull the blocks behind the player.
        key=(style,round(p[0]/106.),round(p[1]/106.))
        if key not in self.meshes:
            self.meshes[key]=self.w.mesh('%s %d · %d'%key,GROUP,
                                          component='public footbridge',detail=style)
        self.meshes[key]._book=self
        return self.meshes[key]

    def code(self,prefix):
        self.seq[prefix]+=1
        return 'FB-%s-%04d'%(prefix,self.seq[prefix])

    def entry(self,p):
        loc=tuple(_q(p))
        if loc in self.checked:
            return
        self.checked.add(loc)
        self.out['entries'].append(list(loc))

    def path(self,p):
        pts=[]
        for q in p:
            if not pts or _dist(pts[-1],q)>.001:
                pts.append(_q(q))
        if len(pts)>1:
            self.route_ids[str(self.way)].append(len(self.out['paths']))
            self.out['paths'].append(pts)

    def flat(self,shape,z,name=LABEL,level='1F',prefix='Deck',blocks=()):
        if shape.is_empty:
            return
        areas=_polygon(shape)
        if not areas:
            return
        self.out['floors'].append(dict(
            id=self.code(prefix),label=name,level=level,z=round(float(z),4),
            areas=areas,blocks=[p for b in blocks for p in _polygon(b)]))

    def grade(self,a,b,width,name=LABEL,level='1F',prefix='Ramp'):
        if _dist(a,b)<.02:
            return
        if abs(a[2]-b[2])<.0005:
            self.flat(_line([a,b]).buffer(width/2,cap_style=2),
                      a[2],name,level,prefix)
            return
        item=dict(id=self.code(prefix),label=name,level=level,width=round(float(width),4))
        item['from']=_q(a)
        item['to']=_q(b)
        self.out['slopes'].append(item)

    def report(self):
        self.tubes=_Passages(self.out['paths'][self.before['paths']:])
        for fn,args in self.fittings:
            fn(*args)
        for m in self.meshes.values():
            m.done()
        count={k:len(self.out[k])-self.before[k]
               for k in ('floors','slopes','entries','paths','supports')}
        count['triangles']=int(self.w.nf-self.nf)
        detail=Counter()
        for m in getattr(self.w,'json',()):
            detail[str(m.get('detail') or m.get('component') or m.get('layer','other'))]+=m['nf']
        self.log['trianglesByDetail']=[dict(detail)]
        print('PUBLIC BRIDGE GEOMETRY',dict(detail.most_common(20)),flush=True)
        notes={
            'counts':count,'units':'EPSG:2326 less 834450,816250. Z in metres PD',
            'source':'OSM contributors, ODbL. geo/routes. LandsD terrain and building silhouettes.',
            'inferred':['Widths without a width tag, abutment heights, steelwork, flight divisions and rail openings',
                        'The public path at Exchange follows the available frontage, not a measured interior',
                        'No ground portal is invented for a route without an open surface tie'],
            'byWay':self.routes,'audit':dict(self.log),'pathsByWay':dict(self.route_ids),
            'unlinkedBridges':self.out.get('unlinkedBridges',[]),
            'nonPublicLinks':self.out.get('nonPublicLinks',[]),
            'assignedElsewhere':sorted(set(EXCLUDED)|IFC|set(WALK_IDS)),
            'financeGeometry':sorted(FINANCE),'exchangeSpurs':sorted(EXCHANGE)}
        (QA/'footbridges_v1.0.json').write_text(
            json.dumps(notes,ensure_ascii=False,indent=1))
        risk={key:notes['audit'].get(key,[]) for key in (
            'unresolvedStair','noGradeAccess','shortLanding','steepStair',
            'lowLinks','exchangeReconciliation','gradeCanopy','highCrossings',
            'westFoyers','carriageways','externalOnly','riseControls','hillFlights','publicInteriors','surveyedTerraces','turnLandings',
            'streetContacts','gradeSources')}
        risk['counts']=count
        risk['sourcePaths']=dict(self.route_ids)
        risk['steepSegments']=[]
        for k,ids in self.route_ids.items():
            for j in ids:
                pts=self.out['paths'][j]
                for leg,(a,b) in enumerate(zip(pts,pts[1:])):
                    ratio=abs(a[2]-b[2])/max(.001,_dist(a,b))
                    if ratio>.81:
                        risk['steepSegments'].append(
                            dict(way=k,path=j,leg=leg,ratio=round(ratio,4),ends=[a,b]))
        (QA/'footbridge_risk_v1.0.json').write_text(json.dumps(risk,ensure_ascii=False,indent=1))
        rises=sorted([e for e in risk['streetContacts'] if e[-1]-e[-2]>.73],key=lambda e:e[-2]-e[-1])
        print('STREET SHOULDER CONTACTS >0.73m',len(rises),rises[:28],flush=True)
        print('UNASSIGNED BRIDGE MOUTHS',risk['unresolvedStair'],risk['noGradeAccess'],flush=True)
        print('STAIR REVIEW',[(r['way'],r['path'],r['leg'],r['ratio']) for r in risk['steepSegments']][:72],flush=True)
        print('BRIDGE ROUTING REVIEW',{k:len(v) for k,v in risk.items() if isinstance(v,list)},flush=True)
        print('PUBLIC FOOTBRIDGES',count,flush=True)
        return count


def _finance(book,rows):
    """Re-use the constructed deck, lift landing and the two real stair rests.
    There is deliberately no lift action at the closed survey shaft."""
    book.way='Finance'
    import harbour_returns as hr
    z=hr.DECK
    name='金融街行人天橋'
    stem=[ml(*p) for p in rows[32511520]['p']]
    arm=[ml(*p) for p in rows[816482296]['p']]
    x=arm[1][0]
    head=[(*stem[-1],z),(x,hr.PLAZA_S,z)]
    pt=lambda v:mxy(*v)
    span=[(x,hr.PLAZA_N),*reversed(stem[:-2])]
    line=LineString(span)
    L=line.length
    stations={0.,L}
    for a in span:
        stations.add(line.project(Point(a)))
    stations.update((1.25,2.5,3.75,5.,L-5.,L-3.75,L-2.5,L-1.25))
    points=[]
    for s in sorted(stations):
        d=.1*s*s if s<5 else (L-5-.1*(L-s)**2 if s>L-5 else s-2.5)
        b=line.interpolate(s)
        points.append(mxy(b.x,b.y,z+(hr.BERTH-z)*d/(L-5)))
    for a,b in zip(points,points[1:]):
        book.grade(a,b,2*hr.HALF-.919,name,'上層','Finance')
    throat=[pt(p) for p in head]
    throat.append(mxy(x,arm[1][1],z))
    apron=Polygon([mxy(u,v)[:2] for u,v in [
        (arm[0][0]-.069,hr.PLAZA_S+.205),(-115.82,hr.PLAZA_S+.205),
        (-115.82,hr.PLAZA_N-.204),(arm[0][0]-.069,hr.PLAZA_N-.204)]])
    area=S.union_all([_line(throat).buffer(hr.HALF-.465,cap_style=2),apron,
                      _line([throat[-1],points[0]]).buffer(1.379,cap_style=2)])
    book.flat(area,z,name,'1F','Finance')
    book.path(throat+points)
    a,b=map(tuple,(rows[816482297]['p'][0],rows[816482297]['p'][-1]))
    L=_dist(a,b)
    rest=(L-36*.296-.36-.202)/2
    run=.202
    stair=[(*a,z),(*_lerp(a,b,run/L),z)]
    for j in range(3):
        run+=12*.296
        dz=(j+1)*(z-hr.GROUND)/3
        stair.append((*_lerp(a,b,run/L),z-dz))
        if j<2:
            run+=rest
            stair.append((*_lerp(a,b,run/L),z-dz))
    stair.append((*b,hr.GROUND))
    for a,b in zip(stair,stair[1:]):
        book.grade(a,b,2.115,name,'樓梯','Flight')
    book.entry(stair[-1])
    book.path([throat[-1],*stair])
    book.log['finance']=[_q(throat[0]),_q(points[-1]),_q(stair[-1])]


def _frame(a,b):
    length=_dist(a,b)
    ux=(b[0]-a[0])/length
    uy=(b[1]-a[1])/length
    def p(s,y=0,h=0):
        return (a[0]+ux*s-uy*y,a[1]+uy*s+ux*y,
                a[2]+(b[2]-a[2])*s/length+h)
    return length,p


def _skin(m,p,w,L,depth,key,edges='FB fascia',ends=True):
    """Positive top winding, vertical reveals. Thickness is vertical even on ramps."""
    h=w/2
    m.quad(p(0,-h),p(L,-h),p(L,h),p(0,h),key)
    m.quad(p(0,h,-depth),p(L,h,-depth),p(L,-h,-depth),p(0,-h,-depth),'FB stone')
    for d in (-1,1):
        y=d*h
        x0,x1=(0,L) if d<0 else (L,0)
        m.quad(p(x0,y,-depth),p(x1,y,-depth),p(x1,y),p(x0,y),edges)
        if ends:
            x=0 if d<0 else L
            m.quad(p(x,-d*h,-depth),p(x,d*h,-depth),
                   p(x,d*h),p(x,-d*h),edges)


class _Passages:
    """Analytic walking corridors used to form physical breaks in handrails.
    Clamp the rail's parameter against each approaching path's transverse,
    longitudinal and height intervals. Soffit posts are evaluated separately.
    No shell geometry, measured building, step or paving is deleted here.
    """
    def __init__(self,paths):
        unique=set()
        self.frames=[]
        lines=[]
        for pts in paths:
            for a,b in zip(pts,pts[1:]):
                if _dist(a,b)<.018:
                    continue
                k=tuple(sorted((tuple(a),tuple(b))))
                if k in unique:
                    continue
                unique.add(k)
                length=_dist(a,b)
                dx=(b[0]-a[0])/length
                dy=(b[1]-a[1])/length
                rate=(b[2]-a[2])/length
                lines.append(_line([a,b]))
                self.frames.append((a,length,dx,dy,rate))
        self.index=S.STRtree(lines)

    def gaps(self,p,x0,x1,y,lo,hi,r=.63):
        x,y0,z=p(x0,y)
        x2,y2,z2=p(x1,y)
        L=max(.001,x1-x0)
        ux,uy,uz=(x2-x)/L,(y2-y0)/L,(z2-z)/L
        query=LineString([(x,y0),(x2,y2)]) if L>.001 else Point(x,y0)
        zones=[]
        for i in self.index.query(query,predicate='dwithin',distance=r*1.42):
            a,d,dx,dy,rate=self.frames[i]
            xh,yh=x-a[0],y0-a[1]
            s=xh*dx+yh*dy
            inc=ux*dx+uy*dy
            left=0.
            right=L
            for value,speed,floor,ceil_ in ((s,inc,-r,d+r),
                                              (yh*dx-xh*dy,uy*dx-ux*dy,-r,r),
                                              (z-a[2]-rate*s,uz-inc*rate,.15-hi,2.306-lo)):
                if abs(speed)<1e-9:
                    if value<floor or value>ceil_:
                        right=-1.
                        break
                else:
                    l=(floor-value)/speed
                    h=(ceil_-value)/speed
                    left=max(left,min(l,h))
                    right=min(right,max(l,h))
                    if right<=left:
                        break
            if right>left:
                zones.append((x0+left-.091,x0+right+.091))
        return zones

    @staticmethod
    def free(x0,x1,zones):
        p=x0
        for a,b in sorted(zones):
            if a>p+.225:
                yield p,min(a,x1)
            p=max(p,b)
        if p<x1-.225:
            yield p,x1

    def post_ok(self,p,s,t,lo,hi):
        return not self.gaps(p,s-.071,s+.071,t,lo,hi,.578)


def _balustrade(m,p,L,w,start,end,close=True,stairs=False,stone=False):
    if L-start-end<.23:
        return
    if m._book.tubes is None:
        m._book.fittings.append((_balustrade,(m,p,L,w,start,end,close,stairs,stone)))
        return
    tubes=m._book.tubes
    for side in (-1,1):
        t=side*(w*.5-.121)
        gaps=tubes.gaps(p,start,L-end,t,.014,1.185,.685)
        if stairs:
            gaps+=tubes.gaps(p,start,L-end,t-side*.112,.753,.941,.594)
        for a,b in tubes.free(start,L-end,gaps):
            material='FB brass' if stone else 'FB nickel'
            if close:
                m.bar(p(a,t,.079),p(b,t,.079),.197,.16,'FB fascia')
                m.bar(p(a,t,.2),p(b,t,.2),.046,.061,'FB reveal')
            m.bar(p(a,t,1.101),p(b,t,1.101),.073,.078,material)
            if stairs:
                m.bar(p(a,t-side*.106,.852),p(b,t-side*.106,.852),.051,.061,material)
            m.quad(p(a,t,.153 if close else .038),p(b,t,.153 if close else .038),
                   p(b,t,1.066),p(a,t,1.066),'FB frosted' if close else 'FB sage')
            n=max(1,ceil((b-a)/(1.976 if close else 4.57)))
            for j in range(n+1):
                s=a+(b-a)*j/n
                m.bar(p(s,t,.008),p(s,t,1.103),.057,.066,'FB reveal')
                if stairs and j%2==0:
                    m.bar(p(s,t,.788),p(s,t-side*.106,.848),.042,.042,material)


def _cover(m,p,L,w,close,a,b,depth=3.19,ground=None):
    if L<.36:
        return
    if m._book.tubes is None:
        m._book.fittings.append((_cover,(m,p,L,w,close,a,b,depth,ground)))
        return
    tubes=m._book.tubes
    half=w*.5+.233
    # Leave a genuine slot where a higher walk ascends through the roof.
    gaps=[]
    for y in np.linspace(-half,half,max(5,ceil(half*2/.635)+1)):
        gaps.extend(tubes.gaps(p,0,L,float(y),depth-.328,depth+.028,.58))
    for u,v in tubes.free(0,L,gaps):
        _continuous_cover(m,p,u,v,w,close,a,L-b,depth,ground,tubes)


def _continuous_cover(m,p,start,end,w,close,a,b,depth,ground,tubes):
    L=end-start
    green='FB turquoise'
    half=w/2+.233
    # Standing seam fascia, thin soffit and a recessed fixture line.
    _skin(m,lambda s,v,h=0:p(start+s,v,depth+h),2*half,L,.163,'FB quartz',green)
    if close:
        for v in (-half+.038,half-.038):
            m.bar(p(start,v,depth-.197),p(end,v,depth-.197),.11,.108,green)
    n=max(1,ceil(L/4.82))
    for j in range(n):
        s=start+(j+.5)*L/n
        if s<a or s>b:
            continue
        for d in (-1,1):
            t=d*(w*.5-.143)
            if not tubes.post_ok(p,s,t,0,depth-.161):
                continue
            if ground is not None:
                if not ground(p(s,t),.102):
                    continue
            m.bar(p(s,t),p(s,t,depth-.161),.129,.141,green)
            if close and tubes.post_ok(p,s,t-d*.657,depth-.855,depth-.246):
                m.bar(p(s,t,depth-.844),p(s,t-d*.742,depth-.253),.085,.108,'FB sage')
                m.bar(p(s,t),p(s,t,.17),.18,.188,'FB nickel')
        m.bar(p(s,-half+.17,depth-.242),p(s,half-.17,depth-.242),.131,.165,'FB sage')
        if close:
            station=L/n
            m.bar(p(s-.405*station,0,depth-.218),p(s-.096*station,0,depth-.218),.159,.067,'FB lamp')


def _flights(book,m,a,b,w,name,cover=False,close=True,skip0=0,skip1=0,rests=True):
    """Upward runs with level rests. Sweep the collision line through tread centres."""
    if b[2]<a[2]:
        return list(reversed(_flights(book,m,b,a,w,name,cover,close,skip1,skip0,rests)))
    L,p=_frame(a,b)
    rise=b[2]-a[2]
    count=max(1,ceil(rise/.172))
    # If there is room, allow an intermediate landing after every 12..15 risers.
    rest=max(0,min((count-1)//13,int((L-count*.266)/1.24))) if rests else 0
    depth=min(1.64,(L-.265*count)/max(1,rest)) if rest else 0.
    run=(L-rest*depth)/count
    stair=[a]
    s=0.
    k=0
    for group in range(rest+1):
        n=round((group+1)*count/(rest+1))-k
        z=rise/count
        low=stair[-1]
        high=(*p(s+n*run)[:2],a[2]+z*(k+n))
        # Step *centres* follow the walkable profile. Half-treads at the
        # street and landing give identical full risers and a flush seam.
        # Placing a full rise exactly at a foot creates a false extra step
        # where two OSM segments meet, especially on a turning staircase.
        for j in range(n+1):
            left=s+max(0.,j-.5)*run
            right=s+min(float(n),j+.5)*run
            surface=a[2]+z*(k+j)
            # Joined folded treads leave no invisible boxes between steps.
            # Both stringers share the continuous inclined soffit below.
            def point(s,v,dz=0.):
                return (*p(s,v)[:2],surface+dz)
            h=w*.5
            m.quad(point(left,-h),point(right,-h),point(right,h),point(left,h),'FB tread')
            if j:
                m.quad(point(left,h,-z),point(left,-h,-z),point(left,-h),
                       point(left,h),'FB reveal' if close else 'FB stone')
            for y in (-h,h):
                x0,x1=(left,right) if y<0 else (right,left)
                m.quad(p(x0,y,-.274),p(x1,y,-.274),point(x1,y),point(x0,y),'FB stone')
            if j and (close or j==1 or j==n):
                u=left+min(.024,.052*run)
                v=u+min(.048,.154*run)
                d=h-.134
                m.quad(point(u,-d,.003),point(v,-d,.003),point(v,d,.003),
                       point(u,d,.003),'FB tactile' if j in (1,n) else 'FB nickel')
        k+=n
        s+=n*run
        stair.append(high)
        d,q=_frame(low,high)
        m.quad(q(0,w*.5,-.274),q(d,w*.5,-.274),
               q(d,-w*.5,-.274),q(0,-w*.5,-.274),'FB stone')
        m.quad(q(0,w*.5,-.274),q(0,-w*.5,-.274),q(0,-w*.5),q(0,w*.5),'FB fascia')
        m.quad(q(d,-w*.5,-.274),q(d,w*.5,-.274),q(d,w*.5),q(d,-w*.5),'FB fascia')
        if group<rest:
            s+=depth
            end=(*p(s)[:2],high[2])
            stair.append(end)
            d,q=_frame(high,end)
            _skin(m,q,w,d,.349,'FB tread')
    for i,(u,v) in enumerate(zip(stair,stair[1:])):
        d,q=_frame(u,v)
        begin=skip0 if i==0 else 0
        end=skip1 if i==len(stair)-2 else 0
        _balustrade(m,q,d,w,begin,end,close,True)
        if cover:
            _cover(m,q,d,w,close,begin,end,3.264)
        book.grade(u,v,w-.49,name,'樓梯','Flight')
    return stair


def _pin(book,p,width,material=None):
    disk=Point(*p[:2]).buffer(width*.5,quad_segs=3)
    if material:
        m=book.mesh(p,'Bridge knuckles')
        # A tiny reveal avoids the coplanar overlay on the adjoining deck.
        m.extrude(disk,p[2]-.388,p[2]+.008,'FB fascia',material)
    return disk


def _exchange(book,rows):
    """Four survey cuts on the IFC side feed the Exchange station frontage.
    EXP already owns the stair well, reception hall and rotunda."""
    book.way='Exchange'
    from exchange_rooms import _pt,P
    def pt(x,y,z=P):
        return tuple(_pt(x,y,z))
    name='交易廣場北廊'
    m=book.mesh(pt(0,26.),'Podium arcade')
    # Arcade aligned to the exposed room cuts. Retain the sky-lit gallery
    # from 34.18 to 65.18, the original lift, the staircase and the atrium.
    cuts=[(-79.67,23.54,34.37,27.664),
          (-79.67,26.7,-75.28,29.11),(-44.56,26.7,-39.93,29.31),
          (-7.94,26.7,-3.49,33.33),(26.01,26.7,30.47,33.44),
          (-46.535,13.452,-42.243,24.51),
          (64.736,27.25,75.606,30.22),(97.981,27.25,114.39,30.22),
          (110.228,-23.227,114.395,28.069),(111.42,-23.227,114.976,-19.28)]
    def rect(a,b,c,d):
        return Polygon([pt(i,j)[:2] for i,j in [(a,b),(c,b),(c,d),(a,d)]])
    face=S.union_all([rect(*c) for c in cuts])
    existing=S.union_all([rect(34.18,21.15,46.607,27.753),rect(44.802,21.27,65.18,28.712),
                          rect(29.66,20.68,36.546,27.753),rect(75.47,13.733,98.113,30.798),
                          rect(-46.562,-17.753,-42.092,13.626)])
    visible=face.difference(existing)
    m.extrude(visible,P-.135,P,'FB stone','FB granite')
    m.extrude(visible,P+3.249,P+3.36,'FB quartz')
    book.flat(visible,P,name,'1F','Exchange')
    def run(pts):
        book.path([pt(*p) for p in pts])
    run([(-77.48,25.53),(-44.36,25.53),(-42.33,25.53),(-5.59,25.53),
         (28.17,25.53),(32.2,26.34),(42.811,26.34),(46.02,26.43),
         (59.55,26.43),(64.276,27.692)])
    run([(-44.36,25.53),(-44.36,10.979)])
    run([(64.276,27.692),(66.439,27.692),(69.29,28.69),(75.564,28.69),(98.024,28.69),(112.18,28.69),
         (112.18,-21.321),(114.79,-21.321)])
    # Metal portals and a cased luminous head at the two real atrium openings.
    for x in (75.564,98.024):
        for y in (27.223,30.243):
            m.bar(pt(x,y),pt(x,y,P+3.354),.155,.087,'FB brass')
        m.bar(pt(x,27.18,P+3.313),pt(x,30.29,P+3.313),.18,.108,'FB nickel')
        m.bar(pt(x,27.42,P+3.242),pt(x,30.08,P+3.242),.074,.039,'FB lamp')
    # Coffer reveals set back from the ramp mouths. No bar spans a through way.
    for a,b,c,d in (cuts[0],cuts[5],cuts[6],cuts[7],cuts[8]):
        lateral=c-a>d-b
        length=max(c-a,d-b)
        n=max(1,round(length/3.52))
        for j in range(n):
            f=(j+.5)/n
            x,y=(a+(c-a)*f,(b+d)*.5) if lateral else ((a+c)*.5,b+(d-b)*f)
            dx,dy=(.797,0.) if lateral else (0.,.797)
            m.bar(pt(x-dx,y-dy,P+3.211),pt(x+dx,y+dy,P+3.211),.146,.072,'FB lamp')
    # Fifth opening at (64.276,28.69) belongs to pier_links / EXP.
    for start,end in [
        ((-76.75,-69.23),(-77.48,29.01)),
        ((-42.30,-70.37),(-42.33,29.18)),
        ((-5.55,-70.54),(-5.89,33.189)),
        ((28.,-70.70),(28.079,33.334))]:
        src=mxy(*start,9.88)
        target=pt(*end)
        # Keep the mall sill level across the wall, then meet the public
        # Exchange floor with a single straight rise. No lower duplicate deck.
        v=mxy(start[0],-74.587,9.88)
        v2=(*_lerp(v,target,.973)[:2],P)
        low=(end[0],25.53)
        for j,(a,b) in enumerate(((src,v),(v,v2),(v2,target))):
            L,q=_frame(a,b)
            if j==1:
                _skin(m,q,4.04,L,.439,'FB granite')
                _balustrade(m,q,L,4.04,.119,.033,True,False,True)
                for side in (-1,1):
                    m.bar(q(0,1.293*side,-.559),q(L,1.293*side,-.559),.36,.267,'FB stone')
                    m.bar(q(0,1.883*side,-.283),q(L,1.883*side,-.283),.331,.127,'FB sage')
                for offset in (.18,L-.18):
                    m.bar(q(offset,-1.78,.009),q(offset,1.78,.009),.066,.016,'FB reveal')
            elif j==0:
                # The IFC hall owns the interior top face. Do not cover its sill.
                # The four separate openings lie on a slightly curved wall.
                # Tie the sill to its own 4.4 m hall centreline. A constant
                # street y coordinate would leave a gap at the western portal.
                threshold=mxy(start[0],start[1]-2.093,9.886)
                L2,face2=_frame(threshold,b)
                _skin(m,face2,3.794,L2,.348,'FB granite')
                m.bar(face2(.106,-1.872,.007),face2(.106,1.872,.007),.074,.015,'FB brass')
            else:
                _skin(m,q,3.928,L,.384,'FB granite')
            book.grade(a,b,3.557,name,'1F','HarbourView')
        book.path([src,v,v2,target,pt(*low)])
        book.log['exchangeThresholds'].append([_q(src),_q(v),_q(v2),_q(target)])
    # Eastern arm slopes gently down into the Jardine bridge. Its shared
    # node is also registered by the route graph. No right-angle end rail.
    a=pt(114.79,-21.321)
    b=(*rows[107302753]['p'][-1],9.88)
    L,q=_frame(a,b)
    _skin(m,q,3.876,L,.491,'FB granite')
    _balustrade(m,q,L,3.876,.592,2.416,True)
    book.grade(a,b,3.396,name,'1F','Exchange')
    book.path([pt(112.18,-21.321),a,b])
    # 728778434's west end is 4.86 mm from the interior of 107302759.
    # A short open hub at the mapped west entrance serves both the six-rise
    # stair into E3 and a separate outer walk, clear of the office reception.
    tie=(*rows[728778434]['p'][0],9.88)
    low=pt(-78.524,-4.224,9.88)
    D,h=_frame(tie,low)
    _skin(m,h,3.016,D,.384,'FB granite')
    _balustrade(m,h,D,3.016,2.014,1.235,True,False,True)
    book.grade(tie,low,2.509,name,'1F','Exchange')
    book.path([tie,low])
    landing=rect(-79.857,-5.736,-77.197,-2.713)
    m.extrude(landing,9.524,9.885,'FB fascia','FB granite')
    book.flat(landing,9.88,name,'1F','Exchange')
    for x0,x1 in [(-79.857,-81.893),(-77.197,-75.156)]:
        tread=_flights(book,m,pt(x0,-4.224,9.88),pt(x1,-4.224),2.621,
                       name,False,True,.062,.062)
        book.path([low,*tread])
    west=S.union_all([rect(-84.584,-5.531,-81.879,25.531),
                      rect(-84.584,23.54,-79.57,27.665),
                      rect(-75.161,-5.534,-70.255,-2.486),
                      rect(-73.469,-2.68,-70.197,-2.184)]).difference(face)
    m.extrude(west,P-.181,P,'FB fascia','FB granite')
    m.extrude(west,P+3.242,P+3.347,'FB quartz')
    book.flat(west,P,name,'1F','Exchange')
    run([(-81.893,-4.224),(-83.229,-4.224),(-83.229,25.53),(-77.48,25.53)])
    run([(-75.156,-4.224),(-71.823,-4.224),(-71.823,-2.192),(-71.823,2.82),(-66.,2.82),(-66.,10.972)])
    for y in (-2.14,1.49,5.12,8.75,12.38,16.01,19.64,23.27):
        m.bar(pt(-83.236,y,P+3.215),pt(-83.236,y+1.33,P+3.215),.149,.059,'FB lamp')
    for x in (-73.444,-70.194):
        m.bar(pt(x,-2.269),pt(x,-2.269,P+3.271),.133,.092,'FB brass')
    m.bar(pt(-73.47,-2.269,P+3.235),pt(-70.159,-2.269,P+3.235),.179,.1,'FB nickel')
    book.log['exchangeReconciliation']=[
        [728778434,'Reuse the station frontage. West return runs just outside the E3 lobby.'],
        [1090683504,'West gallery step tie adjusted to the cut E3 south jamb.'],
        [107302759,'Insert the projected 728778434 endpoint; XY miss under 0.005 m.']]


class _Sites:
    """Reserve ground-level passageways for vehicles and pedestrians."""
    def __init__(self,routes,book):
        self.book=book
        self.post=defaultdict(list)
        self.taken=[]
        self.traffic=[]
        self.build=[]
        self.furniture=[]
        self.paving=[]
        for row in routes.values():
            t=row['tag']
            if t.get('tunnel') not in (None,'no') or _num(t.get('layer'))<0:
                continue
            kind=t.get('highway')
            if not kind or len(row['p'])<2:
                continue
            if kind in FOOT:
                if _deck(t) or kind=='steps':
                    continue
                half=.86
            else:
                lanes=_num(t.get('lanes'),1 if kind in (
                    'service','trunk_link','motorway_link','residential','unclassified') else 2)
                half=.42+.5*min(20.5,_num(t.get('width'),lanes*3.24+.451))
            line=LineString(row['p'])
            if not line.intersects(EXTENT):
                continue
            shape=line.buffer(half,quad_segs=2)
            if kind not in FOOT:
                self.traffic.append(shape)
            self.taken.append(shape)
        for b in read('build'):
            top=b.get('h')
            if not top or top<4.26 or (b.get('b') or 0)>18:
                continue
            for poly in b.get('p',[]):
                if not poly or len(poly[0])<3:
                    continue
                g=Polygon(poly[0],poly[1:])
                if g.intersects(EXTENT):
                    self.build.append(g if g.is_valid else g.buffer(0))
        path=OUT/'avenue.json'
        if path.exists():
            data=json.loads(path.read_text())
            for loops in data.get('paths',[]):
                if loops and len(loops[0])>=3:
                    g=Polygon(loops[0],loops[1:])
                    self.paving.append(g if g.is_valid else g.buffer(0))
            for v in data.get('obstacles',[]):
                if len(v)>=4:
                    x,y,rx,ry=v[:4]
                    angle=v[4] if len(v)>4 else 0.
                    if len(v)>5 and v[5]=='circle':
                        obj=Point(x,y).buffer(rx,quad_segs=4)
                    else:
                        c,s=cos(angle),sin(angle)
                        obj=Polygon([(x+i*c-j*s,y+i*s+j*c) for i,j in
                                     ((-rx,-ry),(rx,-ry),(rx,ry),(-rx,ry))])
                    self.furniture.append(obj)
                    self.taken.append(obj)
            for loop in data.get('newWalls',[]):
                if len(loop)>=3:
                    self.build.append(Polygon(loop))
        self.road=S.STRtree(self.traffic)
        self.walls=S.STRtree(self.build)
        self.hard=S.STRtree(self.taken+self.build)
        self.marked=S.STRtree(self.paving)
        self.props=S.STRtree(self.furniture)

    def clear(self,xy,r,tree):
        return not len(tree.query(Point(*xy[:2]),predicate='dwithin',distance=r))

    def reserve(self,p,r,ground_z=None):
        if not self.clear(p,r+.139,self.hard):
            return False
        grid=(round(p[0]/3),round(p[1]/3))
        for u in (-1,0,1):
            for v in (-1,0,1):
                for a,s in self.post.get((grid[0]+u,grid[1]+v),()):
                    if _dist(p,a)<max(1.15,r+s+.46):
                        return False
        self.post[grid].append((p,r))
        if ground_z is None:
            ground_z=p[2]
        # Existing nav obstacles are planar. Only report supports at pavement height.
        self.book.out['supports'].append([*_q(p[:2]),round(r,3),round(r,3),0.,'circle'])
        return True

    def support(self,m,p,L,w,close):
        if L<8:
            return
        n=max(1,round(L/23.06))
        for i in range(n):
            for shift in (0.,-.19,.19,-.354,.354):
                x=(i+.5+shift)*L/n
                upper=p(x,0,-.499)
                base=self.book.bases.get(_xy(upper))
                if base is None:
                    base=_ground(grd([upper[:2]])[0])
                if upper[2]<base+2.61:
                    continue
                radius=.408 if close else .473
                if not self.reserve(upper,radius+.121,base):
                    continue
                a=(*upper[:2],base-.219)
                m.pipe(a,p(x,0,-1.386),radius,'FB stone',9,radius*.935)
                m.pipe(p(x,0,-1.386),p(x,0,-.945),radius*.935,'FB stone',9,radius*1.65)
                m.bar(p(x,-.35*w,-.79),p(x,.35*w,-.79),.878,.492,'FB stone')
                if close:
                    for y in (-.248*w,.248*w):
                        m.bar(p(x,y-.232,-.537),p(x,y+.232,-.537),.616,.115,'FB reveal')
                    m.pipe(a,(*a[:2],base+.332),radius+.118,'FB fascia',9,radius+.037)
                break


def _covered(t):
    return t.get('covered')=='yes' or t.get('bridge')=='covered'


def _rows(rows,book):
    """Keep the exact projected vertices at joints; do not snap XY crossings."""
    elevated={}
    steps={}
    ground={}
    grade_ties=defaultdict(set)
    shared={tuple(z) for z in SHARED_END.values()}
    portals=set(shared)
    for key,row in rows.items():
        t=row['tag']
        if not _surface(t) or len(row['p'])<2:
            continue
        pts=[]
        for x,y in row['p']:
            if not pts or _dist(pts[-1],(x,y))>.018:
                pts.append((x,y))
        if key in LOW_LINKS:
            ground[key]=pts
            continue
        if key in OWNED:
            if key not in (west.A,west.EXTERIOR):
                portals.update(pts)
            continue
        if len(pts)<2 or not LineString(pts).intersects(EXTENT):
            continue
        if key in west.WEST:
            pts=west.axes(key,rows)
            if key==west.SHUN[0]:
                portals.add(pts[0])
            if key in west.FOYERS:
                portals.add(pts[-2])
        if key in SHARED_END:
            last=SHARED_END[key]
            j=min(range(len(pts)),key=lambda i:_dist(pts[i],last))
            if _dist(pts[j],last)>.08:
                raise ValueError('Changed pier crossing '+str(key))
            pts=pts[:j]+[tuple(last)]
        if key in (32511528,148554992):
            # The remaining metreage belongs to the fitted IFC lobby.
            x=-160.4 if key==32511528 else -159.
            a,b=pts[-2:]
            u=ml(*a)[0]
            v=ml(*b)[0]
            if u<x<v:
                pts.insert(len(pts)-1,_lerp(a,b,(x-u)/(v-u)))
        if key==107302759:
            tie=tuple(rows[728778434]['p'][0])
            if LineString(pts).distance(Point(*tie))>.03:
                raise ValueError('Exchange west junction moved relative to 107302759')
            if tie not in pts:
                seg=min(range(1,len(pts)),key=lambda j:LineString(pts[j-1:j+1]).distance(Point(*tie)))
                pts.insert(seg,tie)
            portals.add(tie)
        if key==728925102:
            # Clip only the portion inside the IFC concourse. The outgoing
            # bridge and the public corridor share a single wall reveal.
            pts[0]=mxy(-126.,46.58878892)[:2]
            portals.add(pts[0])
            # The west arcade has its own slab as far as the glazed edge.
            # Keep the original OSM line through the shop, including its
            # walking surface, and expose the real exit on the same level.
            a,b=pts[2:4]
            u,v=ml(*a)[0],ml(*b)[0]
            if u>-171.42 and v<-174.08:
                pts[3:3]=[_lerp(a,b,(x-u)/(v-u)) for x in (-171.42,-174.08)]
                portals.add(pts[3])
        if key==107361341:
            # Changes of grade on the same span. The road's swept width
            # intersects this axis at stations 15.87..25.52 from the elbow.
            a,b=pts[1:3]
            pts[2:2]=[_lerp(a,b,x/_dist(a,b)) for x in (1.32,14.66,26.08)]
        if t['highway']=='steps':
            steps[key]=pts
        elif _deck(t) or key in LANDINGS:
            elevated[key]=pts
        else:
            for p in pts:
                grade_ties[p].add(key)
            if _covered(t):
                ground[key]=pts
    # Alexandra's descending upper passage ends in a transverse 1/F
    # aisle shared by two other routes. The last two metres are level.
    if 728778440 in elevated:
        pts=elevated[728778440]
        a,b=pts[-2:]
        pts.insert(-1,_lerp(b,a,min(.412,2.356/_dist(a,b))))
    # One plain continuation at the west end is directly connected to the
    # ramp and to the lower public footpath. Use its existing alignment.
    if 728925102 in elevated and 728925103 in rows:
        end=elevated[728925102][-1]
        foot=[tuple(q) for q in rows[728925103]['p']]
        if foot[0]==end and LineString(foot).length>16:
            steps[728925103]=foot
            grade_ties[end].discard(728925103)
            book.log['inferredGradeTie'].append([728925103,'Continuation to the existing west walk below the crossing'])
    return elevated,steps,ground,grade_ties,portals


def _restore_t_junctions(elevated,steps,rows,book):
    """Recover endpoint vertices discarded by straight-line simplification.
    In this extract, centrelines keep coordinates to a millimetre but a
    nearly collinear OSM vertex may be missing from the longer line. Require
    an actual *end* of a second way within eight millimetres of that segment.
    Never fuse an ordinary mid-span intersection, even on identical layers.
    """
    keys=list(elevated)
    lines=[LineString(elevated[k]) for k in keys]
    index=S.STRtree(lines)
    add=defaultdict(set)
    for src in (elevated,steps):
        for k,pts in src.items():
            for xy in (pts[0],pts[-1]):
                pt=Point(*xy)
                for j in sorted(index.query(pt,predicate='dwithin',distance=.008)):
                    key=keys[j]
                    if key==k or xy in elevated[key]:
                        continue
                    a=rows[k]['tag'].get('level')
                    b=rows[key]['tag'].get('level')
                    if src is elevated and a and b and _num(a)!=_num(b):
                        continue
                    gap=lines[j].distance(pt)
                    add[key].add(xy)
                    book.log['restoredT'].append([k,key,_q(xy),round(gap,5)])
    for k,extra in add.items():
        pts=elevated[k]
        line=LineString(pts)
        for xy in sorted(extra,key=lambda a:line.project(Point(*a))):
            if any(_dist(xy,q)<.018 for q in pts):
                continue
            j=min(range(1,len(pts)),key=lambda i:LineString(pts[i-1:i+1]).distance(Point(*xy)))
            pts.insert(j,xy)


def _crossing_heights(elevated,anchors,surface,book):
    """Hold physical crossings in section, preserving each lobby threshold.

    HF40 passes above two raised carriageways. At the crossed sections
    the existing road mesh reaches 11.61 mPD. The broad deck must clear
    both *edges* of the road, rather than using a neighbouring hilltop
    as a datum for the entire approach through Queensway Plaza.
    https://fpf.ccidahk.gov.hk/en/location/detail.php?id=1170

    HF109 in turn passes UNDER the Cotton Tree Drive flyover. Its side
    passages run alongside the road and above the transverse passage.
    https://fpf.ccidahk.gov.hk/en/location/detail.php?id=1165
    Numbers below are section fits to the street meshes and known podium
    mouths, not an assertion of surveyed staircase or soffit dimensions.
    """
    def control(k,z):
        if k not in elevated:return
        pts=elevated[k]
        if isinstance(z,(int,float)):z=[z]*len(pts)
        if len(z)!=len(pts):
            raise ValueError('Changed junctions on '+str(k)+': '+str(pts))
        for p,h in zip(pts,z):
            anchors.setdefault(p,round(h,4))
        book.log['highCrossings'].append([k,[_q((*p,anchors[p])) for p in pts]])
    if 107361341 in elevated:
        control(107361341,(12.760,12.810,12.810,17.374,17.374,15.88,15.604,
                           15.454,14.36,13.836))
    control(242113700,(14.120,14.180,14.211,14.265,15.140))
    control(242113701,(13.57,13.57,13.488,13.425,13.385,13.300))
    control(242113691,(10.770,10.231,10.13))
    control(242113682,15.140)
    control(242113683,(13.300,13.119))
    control(107361339,(12.708,12.708,12.956,13.119))
    control(728783127,(15.88,15.14))
    for p in elevated.get(728925102,()):
        if ml(*p)[0]>=-174.11:
            anchors[p]=9.88


def _fit_rises(book,sites,elevated,flights,heights,grounded,anchors):
    """Fit unmeasured landings to the run actually available for their stairs.
    Fixed mall and berth lips always prevail. Keep traffic spans clear. A
    three-metre staircase to an isolated landing cannot justify raising the
    whole landing by a generic storey regardless of the ground grade.
    """
    links=defaultdict(list)
    deck=defaultdict(list)
    for pts in elevated.values():
        for p,q in zip(pts,pts[1:]):
            cost=.083*_dist(p,q)
            links[p].append((q,cost))
            links[q].append((p,cost))
            deck[p].append(q)
            deck[q].append(p)
    for k,pts in flights.items():
        p,q=pts[0],pts[-1]
        rise=abs(heights[p]-heights[q])
        L=LineString(pts).length
        high,b=(p,pts[1]) if heights[p]>heights[q] else (q,pts[-2])
        cut=0.
        for u in deck.get(high,()):
            c=sum((u[j]-high[j])*(b[j]-high[j]) for j in (0,1))
            c/=_dist(u,high)*_dist(b,high)
            if -.39<c<.83:
                cut=max(cut,1.964/sqrt(max(.294,1.-c*c)))
        allowance=.681*max(L*.592,L-cut)
        links[p].append((q,allowance))
        links[q].append((p,allowance))
    fixed=set(grounded) | set(anchors)
    barrier={p:v for p,v in heights.items() if p in fixed}
    for p in links:
        if p not in barrier:
            floor=book.bases[p]+.038
            if p in deck and not sites.clear(p,.59,sites.road):
                floor=max(floor,book.bases[p]+5.69)
            barrier[p]=min(heights[p],floor)
    def spread(seed,sign):
        value={p:sign*z for p,z in seed.items()}
        queue=[(v,p) for p,v in value.items()]
        heapq.heapify(queue)
        while queue:
            z,p=heapq.heappop(queue)
            if z>value[p]+.0001:
                continue
            for q,cost in links.get(p,()):
                if z+cost+.0001<value.get(q,1.e8):
                    value[q]=z+cost
                    heapq.heappush(queue,(z+cost,q))
        return {p:sign*v for p,v in value.items()}
    cap=spread({p:heights[p] for p in fixed},1.)
    base=spread(barrier,-1.)
    changed={}
    for p in sorted(links):
        if p in fixed:
            continue
        lo=base[p]
        hi=cap.get(p,1.e8)
        z=heights[p]
        # Incompatible structural controls require an explicit review. Do
        # not silently lower a road crossing to make a short step fit.
        if hi<lo:
            new=round(max(barrier[p],min(z,hi)),4)
        else:
            new=round(max(lo,min(z,hi)),4)
        if abs(new-z)>.006:
            changed[p]=new
            book.log['riseControls'].append([_q(p),round(z,4),new])
    heights.update(changed)


def _register_terraces(book,rows,elevated,anchors):
    """Prefer nearby surface controls to a nominal OSM layer in a hill district.

    The connected Garden Road terraces use the upper triangles of surveyed
    3453715595, sheet 11-SW-14A. Preserve the actual change of level between
    the roof of the landing and the next platform, with a 40 mm finish.
    The independent Garden Road crossings have no shared OSM node. Keep
    their centre lines apart in elevation instead of creating a false joint.
    """
    def level(k,z):
        q=elevated.get(k,())
        for p in q:anchors[p]=z
    top=22.735
    lower=20.282
    for k in (295407408,295407448):
        level(k,top)
    a=tuple(rows[94093938]['p'][-1])
    anchors[a]=lower
    book.log['surveyedTerraces'].append(dict(source='11-SW-14A / 3453715595',
        stairs=94093938,rawSurface=[20.242,22.695],finish=.04))
    # Exterior landing 1191427966 is shared by the two short lower flights
    # returning underneath the higher covered arcade. Heights interpolated
    # from the DTM and the number and length of those actual OSM flights.
    for k,z in ((1191427960,17.791),(1191427962,17.043),
                (1191427964,16.294),(1191427966,14.271)):
        level(k,z)
    # Separate mapped walk and escalator running above Cochrane Street.
    for p in elevated.get(817778724,()):
        anchors[p]=round(book.bases[p]+3.684,4)
    for p in elevated.get(862975970,())[:3]:
        anchors[p]=16.994
    for p in elevated.get(107361333,())[-2:]:
        anchors[p]=20.627
    for p in elevated.get(1267787213,()):
        anchors[p]=7.453
    book.log['gradeReturns']=[1191427966,817778724,862975970,107361333,1267787213]


def _profiles(book,rows,sites,elevated,steps,ground,ties,portals):
    """Estimate section controls once per *node*, including mid-way forks."""
    xy=sorted({p for group in (elevated,steps,ground) for line in group.values() for p in line})
    surface=book.bases
    frame={p for line in elevated.values() for p in line}
    surface.update({p:_ground(z) for p,z in zip(xy,grd(xy))})
    # A public bridge itself follows its section controls. Sample only its
    # at-grade approaches, never project an upper deck onto the street.
    street=[p for p in xy if p not in frame]
    if street:
        surface.update({p:_ground(z) for p,z in zip(street,book.paving.thresholds(street))})
    adjacency=defaultdict(set)
    owner=defaultdict(set)
    for key,pts in elevated.items():
        for a,b in zip(pts,pts[1:]):
            adjacency[a].add(b)
            adjacency[b].add(a)
            owner[a].add(key)
            owner[b].add(key)
    for key,pts in steps.items():
        for p in (pts[0],pts[-1]):
            owner[p].add(key)
    heights={}
    anchors={}
    grounded=set()
    for key in (1356576713,32511953,905355580,728925102,244910935,244910936,295407425,
                107302759,148554927,148554992,878894209,665110070,1092047760,*west.WEST):
        for p in elevated.get(key,()):
            anchors[p]=9.88
    for p in elevated.get(32511528,())[-3:]:
        anchors[p]=9.88
    for key in (907228280,907228281,174870826,907227670,913004386,913004387):
        for p in elevated.get(key,()):
            anchors[p]=15.16
    _register_terraces(book,rows,elevated,anchors)
    controls=market.anchors_for_public()
    if interiors is not None:
        controls.update(interiors.anchors_for_public(rows))
    anchors.update({tuple(p):float(v) for p,v in controls.items() if tuple(p) in adjacency})
    if 728778440 in elevated:
        a,b=elevated[728778440][-2:]
        anchors[a]=anchors.get(b,11.045)
    before=set(anchors)
    _crossing_heights(elevated,anchors,surface,book)
    # Carry elevated clearance profiles into short neighbouring landings
    # instead of placing a full-storey drop on a single inlet segment.
    queue=[(-z,p) for p,z in anchors.items() if p not in before]
    heapq.heapify(queue)
    while queue:
        neg,p=heapq.heappop(queue)
        for q in sorted(adjacency[p]):
            value=round(-neg-.082*_dist(p,q),4)
            if q not in before and value>max(surface[q]+5.942,anchors.get(q,0))+.001:
                anchors[q]=value
                heapq.heappush(queue,(-value,q))
    # Preserve shared geography. A higher layer passing over roads needn't
    # be a full storey above the next overpass in the same walkway.
    remaining=set(adjacency)
    while remaining:
        seed=min(remaining)
        stack=[seed]
        group=set()
        while stack:
            p=stack.pop()
            if p in group:
                continue
            group.add(p)
            remaining.discard(p)
            stack.extend(adjacency[p]-group)
        top=any(anchors.get(p)==15.16 for p in group)
        kinds=[rows[k]['tag'] for p in group for k in owner[p] if k in elevated]
        lv=[_num(t.get('level')) for t in kinds]
        default=2 if top or (lv and min(lv)>=2) else 1
        controls={}
        for p in group:
            explicit=[_num(rows[k]['tag'].get('level')) for k in owner[p] if k in elevated]
            level=max([default]+explicit)
            target=surface[p]+5.942+(min(level,3.)-1.)*4.154
            controls[p]=anchors.get(p,round(target,3))
            if p in portals or len(owner[p])!=1 or len(adjacency[p])!=1 or not ties.get(p):
                continue
            k=next(iter(owner[p]))
            path=elevated[k]
            line=LineString(path if p==path[0] else list(reversed(path)))
            ramp=rows[k]['tag'].get('footway')=='ramp'
            # A lower tie requires an explicit mapped surface continuation and
            # enough run before any lane. Never lower a deck over live traffic.
            d=line.length
            if p not in anchors and (d>16.8 or ramp) and all(
                    sites.clear(line.interpolate(x).coords[0],1.11,sites.road)
                    for x in np.arange(0.,min(d,15.48),1.86)):
                controls[p]=surface[p]
                grounded.add(p)
                anchors[p]=surface[p]
        # Mild longitudinal smoothing of the DTM, preserving all thresholds.
        heights.update(controls)
        for _ in range(12):
            update={}
            for p,v in controls.items():
                if p in anchors:
                    continue
                total=.12
                result=.12*v
                for q in sorted(adjacency[p]):
                    wt=1/max(.33,_dist(p,q))
                    result+=wt*heights[q]
                    total+=wt
                update[p]=max(surface[p]+.044,result/total)
            heights.update(update)
        stairset=sorted({k for p in group for k in owner[p] if k in steps})
        groupkeys=sorted({k for p in group for k in owner[p] if k in elevated})
        mode='shared' if any(p in portals for p in group) else 'stairs' if stairset else (
             'grade' if grounded & group else 'no mapped ground tie')
        book.log['components'].append(dict(ways=groupkeys,steps=stairset,access=mode))
        if mode=='no mapped ground tie':
            for k in groupkeys:
                road=elevated[k]
                item=dict(id=k,reason=UNCONFIRMED.get(k,'unverified surface connection'),
                          ends=[_q((*p,heights[p])) for p in (road[0],road[-1])])
                book.out.setdefault('unlinkedBridges',[]).append(item)
                book.log['noGradeAccess'].append(item)
    for p,z in list(heights.items()):
        heights[p]=round(z,4)
    # Resolve real landings joining successive stair ways. A node common
    # to two flights is one landing, even when the second way lacks layer.
    flights={}
    stairs_at=defaultdict(list)
    for k,p in steps.items():
        stairs_at[p[0]].append(k)
        stairs_at[p[-1]].append(k)
    todo=[k for k,p in steps.items() if p[0] in heights or p[-1] in heights]
    while todo:
        k=todo.pop()
        if k in flights:
            continue
        pts=steps[k]
        flights[k]=pts
        for p in (pts[0],pts[-1]):
            for other in stairs_at[p]:
                if other not in flights:
                    todo.append(other)
    internal={}
    for k,pts in flights.items():
        for p in (pts[0],pts[-1]):
            if p in heights:
                continue
            if len(stairs_at[p])>1 and not ties.get(p):
                internal[p]=surface[p]+2.97
            else:
                heights[p]=surface[p]
                grounded.add(p)
    heights.update(internal)
    for _ in range(28):
        for p in sorted(internal):
            total=0.
            z=0.
            for k in stairs_at[p]:
                u=flights[k]
                end=u[-1] if u[0]==p else u[0]
                weight=1/max(.25,_dist(p,end))
                z+=heights[end]*weight
                total+=weight
            heights[p]=round(z/total,4)
    for p in sorted(grounded):
        book.entry((*p,heights[p]))
    for k,pts in steps.items():
        if k in flights:
            continue
        t=rows[k]['tag']
        if _bridge(t):
            book.log['unresolvedStair'].append([k,'No elevated continuation at either endpoint'])
        # A mapped hillside stair can still use its true terrain difference.
        # Do not raise steps into empty space on the level reclaimed streets.
        if abs(surface[pts[-1]]-surface[pts[0]])>.224:
            flights[k]=pts
            for p in (pts[0],pts[-1]):
                if p not in heights:
                    heights[p]=surface[p]
                    grounded.add(p)
                    book.entry((*p,heights[p]))
        elif _covered(t):
            ground[k]=pts
    _fit_rises(book,sites,elevated,flights,heights,grounded,anchors)
    # Two intermediate landings on this particular flight are surveyed
    # separately. They are not road-level entrances.
    if 94093938 in flights:
        for p in flights[94093938][1:-1]:
            heights[p]=22.735
    return heights,flights,grounded


def _keyname(tags,default):
    return (tags.get('name:zh') or tags.get('name') or default)[:44]


def _width(tags,default,ceiling):
    v=_num(tags.get('width'),default)
    return min(ceiling,max(1.68,v))


def _grade_chords(z,controls,above=.103,below=.053):
    """Thin sampled profiles while preserving every original OSM turn."""
    chosen=[0]
    for n in controls[1:]:
        while chosen[-1]<n:
            i=chosen[-1]
            for r in range(n,i,-1):
                if all(-above<z[q]-z[i]-(z[r]-z[i])*(q-i)/(r-i)<below
                       for q in range(i+1,r)):
                    chosen.append(r)
                    break
    return chosen


def _resample(pts,spacing):
    xy=[pts[0]]
    controls=[0]
    for a,b in zip(pts,pts[1:]):
        n=max(1,ceil(_dist(a,b)/spacing))
        xy.extend(_lerp(a,b,i/n) for i in range(1,n))
        xy.append(b)
        controls.append(len(xy)-1)
    return xy,controls


def _hillside(book,k,pts,heights):
    """Fit outdoor flights to the built ground without sinking into the hill.

    Smooth the transition when the street crown or an outside curb ends.
    Densification is used for fitting only. The final deck retains sparse
    grade breaks and does not build a separate mesh at every sample.
    """
    xy,controls=_resample(pts,.294)
    z=[float(v)+.076 for v in book.paving.levels(xy)]
    length=[_dist(a,b) for a,b in zip(xy,xy[1:])]
    n=len(z)-1
    pinned={i:heights[xy[i]] for i in controls if xy[i] in heights}
    for i,v in pinned.items():
        z[i]=v
    for i in range(1,n+1):
        if i not in pinned:
            z[i]=max(z[i],z[i-1]-.653*length[i-1])
    for i in range(n-1,-1,-1):
        if i not in pinned:
            z[i]=max(z[i],z[i+1]-.653*length[i])
    residual=max(abs(z[i]-z[a]-(z[b]-z[a])*(i-a)/(b-a))
                 for a,b in zip(controls,controls[1:]) for i in range(a,b+1))
    path=[(*xy[i],round(z[i],4)) for i in _grade_chords(z,controls)]
    book.log['hillFlights'].append(dict(way=k,controls=len(path),terrainBend=round(residual,3),
            run=round(sum(length),3),start=_q(path[0]),end=_q(path[-1])))
    return path


def _bend(a,b,c):
    l=max(.001,_dist(a,b))
    r=max(.001,_dist(b,c))
    x,y=(b[0]-a[0])/l,(b[1]-a[1])/l
    u,v=(c[0]-b[0])/r,(c[1]-b[1])/r
    return (x*v-y*u)/max(.114,1.+x*u+y*v)


def _landing_profile(book,k,path,w):
    """Lay out the flat treads of a return stair before fitting its rise.

    A centre-line corner denotes a landing, not a pair of diagonal risers.
    The actual overlapping strut widths determine the flight setback.
    Preserve fixed interior junctions by working between adjacent anchors.
    """
    if len(path)<3:
        return path
    left=[0.]*len(path)
    right=[0.]*len(path)
    for j in range(1,len(path)-1):
        b=abs(_bend(path[j-1],path[j],path[j+1]))
        if b<.281:continue
        left[j]=right[j]=min(w*.641,w*.51*b+.089)
    if not any(left):return path
    pairs=list(zip(path,path[1:]))
    d=[_dist(a,b) for a,b in pairs]
    for j,length in enumerate(d):
        a,b=right[j],left[j+1]
        rest=a+b
        if not rest:continue
        if rest>length-.406 or (a*b and length<w*1.827):
            left[j+1]=length*b/rest
            right[j]=length*a/rest
    available=sum(d)-sum(left)-sum(right)
    if available<max(.562,abs(path[0][2]-path[-1][2])/.925):
        # Compact turns still retain a resting pad. The exposed grade
        # remains explicitly reported when there is no room to lengthen.
        fraction=max(.22,min(1.,(sum(d)-abs(path[0][2]-path[-1][2])/.885)/
                                max(.01,sum(left)+sum(right))))
        left=[q*fraction for q in left]
        right=[q*fraction for q in right]
        available=sum(d)-sum(left)-sum(right)
    if available<.246:return path
    poly=[path[0]]
    h=path[0][2]
    rate=(path[-1][2]-h)/available
    def append(p,z):
        xyz=(*p[:2],round(z,4))
        if _dist(poly[-1],xyz)>.045:
            poly.append(xyz)
        else:
            poly[-1]=xyz
    for j,(a,b) in enumerate(pairs):
        x=right[j]
        y=left[j+1]
        if x>.055 and _dist(a,b)-x>.065:
            append(_lerp(a,b,x/d[j]),h)
        h+=max(0.,d[j]-x-y)*rate
        if y>.055 and d[j]-x-y>.09:
            append(_lerp(a,b,1.-y/d[j]),h)
        append(b,h)
    poly[0],poly[-1]=path[0],path[-1]
    book.log['turnLandings'].append([k,len(path),len(poly),round(sum(d)-available,3)])
    return poly


def _origin_decks(book,rows,sites,elevated,flights,heights,grounded,portals):
    # Each junction has a shared height. Rail returns end before a joining
    # path, including a stair that meets the side of a way at a middle vertex.
    axes=defaultdict(list)
    widths={}
    for source,stairs in ((elevated,False),(flights,True)):
        for k,pts in source.items():
            t=rows[k]['tag']
            w=_width(t,2.41 if stairs else 3.88,4.575 if stairs else 7.656)
            # Closely paired runs cannot share a generic deck width.
            # Keep the centre lines measured and allow space for the rail.
            if stairs and len(pts)>3:
                for j in range(1,len(pts)-2):
                    turn0=_bend(*pts[j-1:j+2])
                    turn1=_bend(*pts[j:j+3])
                    if turn0*turn1>.41:
                        w=min(w,max(1.324,_dist(pts[j],pts[j+1])-.168))
            w={107361340:2.209,1203095260:1.364,1267787213:2.012,
               817778729:2.632,817778728:1.548,862975970:2.017,
               1191427966:1.593,1191427964:1.667,1191427962:1.667,
               1191427961:1.612,1191427963:1.612,1191427965:1.612,
               1191427967:1.612,148784108:2.104,94093938:2.262}.get(k,w)
            if k==west.SHUN[0]:
                w=3.968
            widths[k]=w
            for index,(a,b) in enumerate(zip(pts,pts[1:])):
                if not stairs or not index:
                    axes[a].append((k,b,w,stairs))
                if not stairs or index==len(pts)-2:
                    axes[b].append((k,a,w,stairs))
    # A fifth link merges on the side of the north-south Jardine line.
    portals.add(tuple(rows[107302753]['p'][-1]))
    def gap(p):
        if p in portals:
            return 2.253
        adjacent=axes[p]
        if len(adjacent)>2:
            return max(a[2] for a in adjacent)*.5+.237
        if len(adjacent)==2:
            a,b=adjacent
            u,v=a[1],b[1]
            c=sum((u[j]-p[j])*(v[j]-p[j]) for j in (0,1))/(_dist(u,p)*_dist(v,p))
            c=min(1.,max(-1.,c))
            return min(2.4,max(a[2],b[2])*.5*sqrt((1+c)/max(.14,1-c))+.025)
        return .104
    # Miter the top section of ordinary two-way joints. Independent square
    # ends overlap on the inside of a sloping turn, where the player should
    # see a single fascia. Three-way branches keep a separate fan instead.
    mitres={}
    for p,links in axes.items():
        if len(links)!=2 or any(t[3] for t in links) or p in portals:continue
        (_,a,w,_),(_,b,v,_)=links
        if abs(v-w)>.01:continue
        if any(abs(heights[p]-heights[t])>.206*_dist(p,t) for t in (a,b)):continue
        shift=_bend(a,p,b)
        cap=.902*min(_dist(a,p),_dist(b,p))/(w+.49)
        if abs(shift)>.051 and abs(shift)<min(1.82,cap):
            mitres[p,b]=shift
            mitres[p,a]=-shift
    def mitre(a,b,L,p):
        start=mitres.get((a,b),0.)
        end=mitres.get((b,a),0.)
        if not (start or end):return p
        dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
        def q(s,y=0,h=0):
            x0,y0,z=p(s,y,h)
            offset=y*(start+(end-start)*s/L)
            return x0+dx*offset,y0+dy*offset,z
        return q
    # Only the platform side of a stair mouth is extended. A full landing
    # disk extending down a flight would float above the lower few treads.
    joint={}
    for p,links in axes.items():
        dz=heights[p]
        horizontal=[t for t in links if not t[3]]
        if not horizontal or len(links)<2:
            continue
        r=max(t[2] for t in horizontal)*.5
        if all(k==728925102 for k,_,_,_ in horizontal) and ml(*p)[0]>-171.419:
            continue
        if all(k==west.SHUN[0] for k,_,_,_ in horizontal):
            continue
        if any((p,q) in mitres for _,q,_,_ in horizontal):
            joint[p]=Point(*p).buffer(.491,quad_segs=2)
        elif len(horizontal)>=2 and gap(p)>.115:
            # A full horizontal disk would slice across both ends of a ramp.
            # Build the fan only where the perpendicular end sections leave a gap.
            disk=_pin(book,(*p,dz),2*r-.36)
            strips=[LineString([p,q]).buffer(w/2-.024,cap_style=2) for _,q,w,_ in horizontal]
            fillet=disk.difference(S.union_all(strips))
            if not fillet.is_empty:
                m=book.mesh(p,'Bridge knuckles')
                m.extrude(fillet,dz-.373,dz+.007,'FB fascia','FB tile')
            joint[p]=disk if all(abs(heights[q]-dz)<.004 for _,q,_,_ in horizontal) else Point(*p).buffer(.392,quad_segs=3)
        elif len(horizontal)>=2:
            joint[p]=Point(*p).buffer(.48,quad_segs=2)
        if p in joint:
            book.flat(joint[p].buffer(-.139),dz,LABEL,'1F','Land')
    for k,pts in elevated.items():
        book.way=k
        t=rows[k]['tag']
        name=_keyname(t,LABEL)
        if k==west.SHUN[0]:name='信德中心'
        if k in west.FOYERS:name=west.FOYERS[k][1]
        path=[(*p,heights[p]) for p in pts]
        w=widths[k]
        width=w-.492
        level='2F' if k in (907228280,907228281,174870826,907227670,913004386,913004387) else '1F'
        covered=_covered(t)
        profile=[path[0]]
        flat=all(abs(a[2]-path[0][2])<.00045 for a in path)
        if flat:
            book.flat(_line(pts).buffer(width*.5,cap_style=2,join_style=1,quad_segs=3),
                      path[0][2],name,level,'Walk')
        for a,b in zip(path,path[1:]):
            mid=_lerp(a,b,.5)
            u,v=_xy(a),_xy(b)
            L,p=_frame(a,b)
            p=mitre(u,v,L,p)
            m=book.mesh(mid,'Covered walkway' if covered else 'Public footbridge')
            close=NEAR.intersects(Point(*mid[:2]))
            sa=.041 if (u,v) in mitres else gap(u)
            sb=.041 if (v,u) in mitres else gap(v)
            dz=abs(a[2]-b[2])
            if dz>.236 and dz/L>.226:
                profile.extend(_flights(book,m,a,b,w,name,covered,close,sa,sb)[1:])
                continue
            if k==728925102 and ml(*mid[:2])[0]>-171.42:
                # The IFC L1 floor, walls and rail openings exist in ifc_mall.
                # Do not run new bridge rails or a second slab through shops.
                if max(abs(a[2]-9.88),abs(b[2]-9.88))>.002:
                    raise ValueError('IFC L1 threshold changed')
                if not flat:book.grade(a,b,width,name,level,'Link')
                profile.append(b)
                continue
            if k==west.SHUN[0] or (k in west.FOYERS and b==path[-1]):
                assert flat, 'West gallery detached from common 1/F control'
                profile.append(b)
                continue
            fitted=k in FITTED or k in (32511953,148554927,878894209,905355580,665110070) or (
                k in (32511528,148554992) and b==path[-1])
            _skin(m,p,w,L,.498,'FB tile')
            if fitted:
                if not flat:
                    book.grade(a,b,width,name,level,'Link')
                profile.append(b)
                continue
            if close and L>3:
                for side in (-1,1):
                    y=side*w*.383
                    m.bar(p(0,y,-.554),p(L,y,-.554),.236,.186,'FB stone')
                    m.bar(p(0,side*w*.497,-.194),p(L,side*w*.497,-.194),
                          .052,.131,'FB sage')
                bays=max(1,round(L/5.72))
                for j in range(1,bays):
                    x=L*j/bays
                    m.bar(p(x,.404*w,.004),p(x,-.404*w,.004),.024,.008,'FB reveal')
            _balustrade(m,p,L,w,sa,sb,close)
            if covered:
                _cover(m,p,L,w,close,sa,sb)
            if not flat:
                book.grade(a,b,width,name,level,'Link')
            profile.append(b)
            if L>9:
                sites.support(m,p,L,w,close)
        book.path(profile)
        book.routes[k]=dict(type='covered bridge' if covered else 'open bridge',label=name,
                            grade=[round(v[2],4) for v in path],width=w,
                            mouths=[_q(path[0]),_q(path[-1])])
    def inset(p,q,available):
        # Determine the occupied length under the actual slab rather than
        # turning the staircase downwards at the centre of its parent bridge.
        # Collinear end approaches remain flush with the deck's end face.
        d=_dist(p,q)
        if d<.42 or available<.06:
            return 0.
        cut=0.
        u=((q[0]-p[0])/d,(q[1]-p[1])/d)
        for k,other,w,stair in axes.get(p,()):
            if stair:
                continue
            run=_dist(p,other)
            cs=(u[0]*(other[0]-p[0])+u[1]*(other[1]-p[1]))/run
            if -.39<cs<.83:
                cut=max(cut,.5*w/sqrt(max(.294,1-cs*cs)))
        if p in joint and cut:
            cut=max(cut,1.761)
        if cut>available+.18:
            book.log['shortLanding'].append([_q(p),round(cut,3),round(available,3)])
        return min(d-.22,max(0.,min(cut,available)))
    for k,pts in flights.items():
        book.way=k
        t=rows[k]['tag']
        w=widths[k]
        name=_keyname(t,'天橋樓梯')
        start,end=heights[pts[0]],heights[pts[-1]]
        length=LineString(pts).length
        high=0 if start>end else -1
        runleft=length
        shape=list(pts)
        lip=None
        if abs(start-end)>.123:
            a=pts[high]
            b=pts[1 if high==0 else -2]
            setback=inset(a,b,length-abs(start-end)/.871)
            if setback>.015:
                landing=_lerp(a,b,setback/_dist(a,b))
                z=heights[a]
                l0,l1=(*a,z),(*landing,z)
                m=book.mesh(l0,'Bridge knuckles')
                L,q=_frame(l0,l1)
                # A narrow, raised nose provides the junction's finish even
                # at a right-angle terminus where half the pad is cantilevered.
                _skin(m,lambda s,y,h=0:q(s,y,h+.012),w,L,.271,'FB tile')
                book.grade(l0,l1,w-.447,name,'平台','TLanding')
                book.log['sideLandings'].append([k,_q(l0),_q(l1)])
                shape[high]=landing
                lip=l0
                runleft-=setback
        path=[(*shape[0],start)]
        pos=0.
        for a,b in zip(shape,shape[1:]):
            pos+=_dist(a,b)
            z=heights.get(b,start+(end-start)*pos/runleft)
            path.append((*b,z))
        hillside=not lip and pts[0] in grounded and pts[-1] in grounded and not _bridge(t)
        if hillside:
            path=_hillside(book,k,pts,heights)
        elif k==148784108:
            # HF50 on Queensway has one continuous helical stair, not a
            # stack of tiny straight flights. Its section follows the OSM
            # arc and keeps a continuous inner and outer nosing line.
            # https://fpf.ccidahk.gov.hk/en/location/detail.php?id=754
            m=book.mesh(path[0],'HF50 · Queensway spiral')
            market._fold(m,path,w,True,'FB nickel',True)
            for u,v in zip(path,path[1:]):
                book.grade(u,v,w-.281,name,'樓梯','Helix')
            if lip:
                path=([lip]+path) if high==0 else [*path,lip]
            book.path(path)
            book.routes[k]=dict(type='spiral stair',label=name,width=w,
                    mouths=[_q(path[0]),_q(path[-1])],grade_m=round(end-start,4))
            continue
        elif not any(p in axes and any(not step for _,_,_,step in axes[p])
                     for p in pts[1:-1]):
            path=_landing_profile(book,k,path,w)
        profile=[path[0]]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            mid=_lerp(a,b,.5)
            m=book.mesh(mid,'Stairs and landings')
            close=NEAR.intersects(Point(*mid[:2]))
            L,p=_frame(a,b)
            u,v=_xy(a),_xy(b)
            # Separate the handrails just enough for a clear landing.
            begin=.206 if u in grounded or not i else .036
            stop=.206 if v in grounded or i+2==len(path) else .036
            if abs(a[2]-b[2])<=max(.127,.129*L):
                _skin(m,p,w,L,.304,'FB tread')
                _balustrade(m,p,L,w,begin,stop,close)
                if _covered(t):
                    _cover(m,p,L,w,close,begin,stop,3.145)
                book.grade(a,b,w-.49,name,'樓梯','Rest')
                profile.append(b)
            else:
                profile.extend(_flights(book,m,a,b,w,name,_covered(t),close,begin,stop,rests=not hillside)[1:])
            if i+2<len(path):
                # Mould only the outside of the bend. An uncut disk projects
                # over the downhill treads and hides the first three risers.
                c=path[i+2]
                disk=_pin(book,b,min(w-.157,1.62*_dist(a,b),1.62*_dist(b,c)))
                arms=S.union_all([_line(segment).buffer(w*.5-.016,cap_style=2)
                                  for segment in ((a,b),(b,c))])
                fillet=disk.difference(arms)
                if not fillet.is_empty and fillet.area>.002:
                    mk=book.mesh(b,'Bridge knuckles')
                    mk.extrude(fillet,b[2]-.274,b[2]-.002,'FB fascia','FB tread')
                book.flat(_pin(book,b,min(w-.448,.476)),b[2],name,'樓梯','Rest')
        for v in (path[0],path[-1]):
            if _xy(v) in grounded:
                book.flat(Point(*v[:2]).buffer(.573,quad_segs=3),v[2],name,'G','Foot')
        if lip:
            if high==0:
                profile.insert(0,lip)
            else:
                profile.append(lip)
        book.path(profile)
        book.routes[k]=dict(type='stair or connecting ramp',label=name,
                            width=w,mouths=[_q(profile[0]),_q(profile[-1])],
                            grade_m=round(end-start,4),run_m=round(runleft,3))
        if abs(end-start)/runleft>.71:
            book.log['steepStair'].append([k,round(runleft,3),round(end-start,3)])


def _ground_covers(book,sites,ground,rows):
    """Preserve old grades on existing walks and fill only exposed roof bays.
    Match the western pier pavements and Pier 7 apron elevations explicitly.
    A small contour around each real street obstacle is removed from the
    walking polygon as well as from the proposed centreline.
    """
    from meshkit import pxy,pier0,pierR
    clearance=S.STRtree(sites.traffic+sites.build)
    cp,sp=cos(pierR),sin(pierR)
    def pier(x,y):
        return (x-pier0[0])*cp+(y-pier0[1])*sp,-(x-pier0[0])*sp+(y-pier0[1])*cp
    pier_exclusion=Polygon([pxy(x,y)[:2] for x,y in
                            ((-37.9,-39.56),(38.2,-39.56),(38.2,51.),(-37.9,51.))])
    def lower(k,p,g):
        x,y=p
        a,b=pier(x,y)
        if -30.98<a<29.98 and -58.856<=b<-39.654:
            return 4.182
        if len(sites.marked.query(Point(x,y),predicate='intersects')):
            return 4.115
        if k in (174870805,1047369147) and x<=36.116:
            return 4.102
        if 154<x<232 and 139<y<181:
            return 4.117
        return _ground(g)
    covered=drawn=0.
    for k,pts in ground.items():
        book.way=k
        t=rows[k]['tag']
        guide=LineString(pts)
        if guide.length<.41:
            continue
        low=k in LOW_LINKS
        label=_keyname(t,'有蓋行人道' if _covered(t) else '行人通道')
        w=_width(t,2.762 if low else 2.893,4.71)
        half=w*.5+.163
        no_passage=clearance.query(guide,predicate='dwithin',distance=half+.26)
        open_runs=guide.difference(pier_exclusion)
        if len(no_passage):
            mask=S.union_all(clearance.geometries.take(no_passage),grid_size=.016)
            # A short street shoulder terminates at an existing building
            # reveal or crossing. Never trim away an elevated lane over it.
            open_runs=open_runs.difference(mask.buffer(.293 if low else half+.04,quad_segs=2))
        furniture=sites.props.query(guide,predicate='dwithin',distance=half+.34)
        if len(furniture):
            obstacles=S.union_all(sites.props.geometries.take(furniture),grid_size=.003)
            open_runs=open_runs.difference(obstacles.buffer(.508,quad_segs=3))
        runlength=rooflength=0.
        traces=[]
        for span in S.get_parts(open_runs):
            if span.geom_type!='LineString' or span.length<(.63 if low else 1.68):
                continue
            xy=list(span.simplify(.025).segmentize(3.615).coords)
            hill=any(y<-235. or (x<-236. and y<69.) for x,y in xy)
            if hill:
                xy,controls=_resample(xy,.387)
                z=[lower(k,p,v) for p,v in zip(xy,book.paving.levels(xy))]
                points=[(*xy[i],z[i]) for i in _grade_chords(z,controls,.081,.068)]
            else:
                points=[(*p,lower(k,p,v)) for p,v in zip(xy,grd(xy))]
            valid=[]
            for a,b in zip(points,points[1:]):
                length=_dist(a,b)
                if length<.045:
                    continue
                mid=_lerp(a,b,.5)
                x,y=mid[:2]
                u,v=pier(x,y)
                m=book.mesh(mid,'Street cover')
                L,p=_frame(a,b)
                western=k in (174870805,1047369147) and x<=36.116
                plaza=-30.98<u<29.98 and -58.856<=v<-39.654
                if _covered(t) and not western and not plaza:
                    _cover(m,p,L,w,NEAR.intersects(Point(x,y)),.216,.216,3.111,sites.reserve)
                    rooflength+=L
                if (low or t.get('level') is not None or t['highway']=='steps') and not (western or plaza):
                    _skin(m,p,w-.119,L,.121 if low else .056,'FB tile',ends=False)
                if not valid:
                    valid.append(a)
                valid.append(b)
                runlength+=L
            if len(valid)<2:
                continue
            # Only the public central strip is new. A separate walkable
            # boundary must never cover the adjacent bollards and tree wells.
            clear=min(w-.761,.814 if len(furniture) else 1.418)
            if all(abs(v[2]-valid[0][2])<.0004 for v in valid):
                region=_line(valid).buffer(clear*.5,quad_segs=2,cap_style=2)
                if len(furniture):
                    region=region.difference(obstacles.buffer(.214,quad_segs=2))
                book.flat(region,valid[0][2],label,'G','Walkway')
            else:
                for a,b in zip(valid,valid[1:]):
                    book.grade(a,b,clear,label,'G','Pavement')
            book.path(valid)
            traces.append([_q(valid[0]),_q(valid[-1])])
            if low:
                book.entry(valid[0])
                book.entry(valid[-1])
        covered+=guide.length
        drawn+=rooflength
        book.routes[k]=dict(type='grade tie' if low else 'street cover',
                            walked_m=round(runlength,2),roof_m=round(rooflength,2),
                            sheltered_or_excluded_m=round(guide.length-rooflength,2),
                            mouths=traces)
        if low:
            book.log['lowLinks'].append([k,round(runlength,2),round(guide.length,2)])
    book.log['gradeCanopy']=[round(covered,2),round(drawn,2)]


def furnish_bridges(w,out):
    """Extend a shared Pack and manifest. All external coordinates are global."""
    book=_Book(w,out)
    book.paving=_Pavement(book)
    rows={r['id']:r for r in read('routes')}
    _finance(book,rows)
    _exchange(book,rows)
    sites=_Sites(rows,book)
    elevated,steps,ground,ties,portals=_rows(rows,book)
    _restore_t_junctions(elevated,steps,rows,book)
    heights,flights,grounded=_profiles(book,rows,sites,elevated,steps,ground,ties,portals)
    _origin_decks(book,rows,sites,elevated,flights,heights,grounded,portals)
    _ground_covers(book,sites,ground,rows)
    book.log['joints']=[dict(id=k,at=_q([*p,heights[tuple(p)]])) for k,p in SHARED_END.items()
                        if tuple(p) in heights]
    book.log['terrainMouths']=[_q((*p,heights[p])) for p in sorted(grounded)]
    book.log['retainedStationSkylight']=sorted(STATION_SKY)
    market.fit_market(book)
    west.fit_west(book,rows)
    from public_portals import fit_portals
    fit_portals(w,out)
    from generic_portals import fit_generic
    fit_generic(w,out)
    return book.report()
