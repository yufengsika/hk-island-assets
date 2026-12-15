"""West-end joins and Upper Albert Road. EPSG:2326 less 834450 / 816250.

Source record. Plan alignments are the project OSM extract, ODbL 1.0,
and Lands Department surveyed building outlines. The public, elevated
connection from 1/F Shun Tak Centre to 1/F Infinitus Plaza via Rumsey
Street is shown on the Health Bureau's walking map:
https://rfs1.healthbureau.gov.hk/images/RFS_Map.pdf
https://www.shuntakgroup.com/tc/business/property/portfolio/2268
https://www.tourism.gov.hk/symphony/textonly/tc_chi/participating/participating_hk_26.html
The bridge carrying Upper Albert Road above Albany Road is recorded here:
https://www.legco.gov.hk/yr07-08/chinese/counmtg/floor/cm0312-confirm-ec.pdf
The separate link 1203093334 has no evidenced public street tie, including
in the MTR vicinity plan. Keep exterior geometry only:
https://www.mtr.com.hk/archive/en/services/maps/adm.pdf

Interpretation, not survey: 1/F Z key is shared with the existing walkway;
hinge between two surveyed ends, short foyers and gallery finishes inferred.
Bridge levels fitted to road and terrain controls. No implied access beyond
the ends of the passages. Never turn a service shaft into a public lift.
"""
from functools import lru_cache
from math import atan2, ceil, hypot
import numpy as np
import shapely as S
from shapely.geometry import LineString, Point

SHUN=(178593595,32511528)
FOYERS={559149800:('3386916494','林士街')}
CENTRE=('3369016558','3376016519')
CUT=set(CENTRE)|{v[0] for v in FOYERS.values()}
WEST=(*SHUN,*FOYERS,559149801,559149803,209792876)
L=9.88
A=993413498
AUTO=(817797279,27593614,148461539)
EXTERIOR=1203093334
GROUP='36 中環 / Elevated walkways'


def _more(a,b,d):
    dx=b[0]-a[0]
    dy=b[1]-a[1]
    f=d/hypot(dx,dy)
    return (b[0]+dx*f,b[1]+dy*f)


def axes(k,rows):
    pts=[tuple(p) for p in rows[k]['p']]
    if k==SHUN[0]:
        # Enter normal to the surveyed east wall. The angular return is
        # tucked inside the podium, clear of the outgoing exterior bridge.
        q,t=[tuple(p) for p in rows[SHUN[1]]['p'][:2]]
        if not 6.73<hypot(pts[0][0]-q[0],pts[0][1]-q[1])<6.94:
            raise ValueError('Review east Shun Tak entrance joint')
        return [q,_more(t,q,2.483),*pts]
    if k in FOYERS:
        return [*pts,_more(*pts[-2:],4.21)]
    if k==559149803:
        # An adjacent mapped shaft is not the entrance of a through route.
        return [*pts[:-1],_more(*pts[-2:],-1.97)]
    return pts


def _gallery(k,rows):
    path=axes(k,rows)
    pts=path if k==SHUN[0] else path[-2:]
    return [*pts[:-1],_more(*pts[-2:],.94)]


@lru_cache(1)
def _sections():
    from meshkit import read,ml
    from public_portals import Run
    rows={p['id']:p for p in read('routes') if p['id'] in WEST}
    cuts={}
    for k in (SHUN[0],*FOYERS):
        keys=CENTRE if k==SHUN[0] else (FOYERS[k][0],)
        pts=_gallery(k,rows)
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            r=Run((*ml(*a),L),(*ml(*b),L))
            half=2.296 if k==SHUN[0] else 2.125
            # Tight at the east threshold; allow a mitre's worth at the
            # quarter turn farther west. Split by exact oriented local boxes.
            lead=(.48 if k==SHUN[0] else 4.167) if not i else 2.375
            tail=.128 if i+2==len(pts) else 2.375
            lo=(-lead,-half,-.187)
            hi=(r.d+tail,half,3.266)
            bounds=np.asarray([r(t,d,z) for t in (lo[0],hi[0]) for d in (lo[1],hi[1]) for z in (lo[2],hi[2])])
            for key in keys:
                cuts.setdefault(key,[]).append((r,lo,hi,bounds.min(0),bounds.max(0)))
    return cuts


def _source(pack,name,attrs):
    if pack not in ('central','facades','skyline') or attrs.get('rig'):
        return None
    for key in (str(attrs.get('csuid',''))[:10],name.split(' · ')[-1][:10]):
        if key in CUT:return key
    return None


def trim_west(pack,name,attrs,v,f,idx):
    """Clip a small active subset of each object. The attribute and tag
    dictionaries and all unaffected topology are preserved by the caller."""
    key=_source(pack,name,attrs)
    if key is None:return v,f,idx
    # Existing production face splitter works for the sheared local section
    # too. Import here to keep meshkit's import order independent of GIS.
    from buildings import excise
    v=np.asarray(v,dtype=np.float64)
    f=np.asarray(f,dtype=np.int64).reshape((-1,3))
    idx=np.asarray(idx).reshape(-1)
    if not len(f):return v,f,idx
    a0,a1=v.min(0),v.max(0)
    changed=False
    for r,lo,hi,b0,b1 in _sections().get(key,()):
        if not len(f):break
        if np.any(b0>a1) or np.any(b1<a0):continue
        use=np.ones(len(f),dtype=bool)
        for axis in range(3):
            axisvals=v[:,axis]
            use&=~((axisvals>b1[axis])[f].all(1)|(axisvals<b0[axis])[f].all(1))
        if not use.any():continue
        ids,remap=np.unique(f[use].ravel(),return_inverse=True)
        points=r.local(v[ids])
        faces=remap.reshape((-1,3))
        pv,pf,pi0=excise(points,faces,idx[use],lo,hi)
        changed=True
        if len(pf):
            ff=pf+len(v)
            v=np.vstack((v,r.world(pv)))
            f=np.vstack((f[~use],ff))
            idx=np.r_[idx[~use],pi0]
        else:
            f,idx=f[~use],idx[~use]
    if changed and len(f):
        use,back=np.unique(f.ravel(),return_inverse=True)
        v,f=v[use],back.reshape((-1,3))
    return v,f,idx


def _finish():
    from meshkit import table
    table([
        ('WM shell','ded7c8',.476,.076,0,1,'stone',.13),
        ('WM travertine','c2b7a3',.392,.093,0,1,'tiles',.22),
        ('WM Verde','486561',.356,.243,0,1,'stone',.19),
        ('WM rose','895342',.371,.158,0,1,'stone',.16),
        ('WM mullion','6c5e50',.307,.537),
        ('WM bronze','b39061',.286,.678),
        ('WM dark','273f3e',.424,.373),
        ('WM opal','ffdba3',.386,.071,1.03),
        ('WM pane','7c9b96',.173,.18,0,.324,'glass',.344),
        ('WM rail','657776',.364,.37),
        ('WM plinth','b1aca2',.706,.042,0,1,'stone'),
        ('WM white','e6e3d7',.624,.024),
    ])


def _frame(a,b):
    d=hypot(b[0]-a[0],b[1]-a[1])
    x,y=(b[0]-a[0])/d,(b[1]-a[1])/d
    def p(u,v,h):
        return (a[0]+x*u-y*v,a[1]+y*u+x*v,L+h)
    return d,p


def _showcase(m,a,b,sign,i):
    # Shallow alcoves behind laminated panels. Deep units with a recessed
    # sill alternate with solid reveals rather than using a photographic wall.
    d,p=_frame(a,b)
    if d<.09:return
    def rail(t0,t1,y,h,w,d,key):
        m.bar(p(t0,y*sign,h),p(t1,y*sign,h),w,d,key)
    rail(0,d,0,1.625,.089,3.27,'WM shell')
    rail(0,d,.074,.115,.087,.222,'WM dark')
    rail(0,d,.115,.231,.018,.024,'WM bronze')
    rail(0,d,.11,2.973,.156,.357,'WM travertine')
    rail(0,d,.197,2.807,.028,.071,'WM mullion')
    rail(0,d,.196,2.865,.029,.018,'WM opal')
    count=max(1,round(d/4.192))
    step=d/count
    if step<1.13:return
    for j in range(count):
        s0=step*j
        s1=s0+step
        m.bar(p(s0,.127*sign,.115),p(s0,.127*sign,2.824),.218,.167,'WM mullion')
        if (i+j)%5==1:
            rail(s0+.135,s1-.135,.122,1.47,.128,2.38,'WM Verde')
            rail(s0+.155,s1-.155,.191,.94,.014,.035,'WM bronze')
            rail(s0+.155,s1-.155,.191,2.30,.014,.027,'WM bronze')
            for c in range(1,4):
                x=s0+c*step/4
                m.bar(p(x,.191*sign,.26),p(x,.191*sign,2.67),.022,.013,'WM mullion')
            continue
        rail(s0+.107,s1-.107,.145,.377,.197,.284,'WM rose' if j%3 else 'WM Verde')
        rail(s0+.096,s1-.096,.157,.535,.221,.041,'WM bronze')
        rail(s0+.121,s1-.121,.067,1.594,.025,2.001,'WM dark' if j%2 else 'WM rose')
        rail(s0+.115,s1-.115,.231,1.628,.019,2.112,'WM pane')
        for f in (.333,.667):
            u=s0+step*f
            m.bar(p(u,.231*sign,.53),p(u,.231*sign,2.72),.029,.039,'WM mullion')
        rail(s0+.102,s1-.102,.171,2.671,.177,.071,'WM mullion')
        rail(s0+.154,s1-.154,.145,2.605,.044,.028,'WM opal')
        if step>2.6 and j%3==2:
            rail(s0+.36,s0+.36+step*.42,.139,1.49,.059,1.184,'WM travertine')
            rail(s1-.35-step*.25,s1-.35,.132,1.258,.058,.734,'WM Verde')


def _arcade(book,rows,k):
    path=_gallery(k,rows)
    spine=LineString(path)
    name='信德中心' if k==SHUN[0] else FOYERS[k][1]
    m=book.w.mesh(name+' · 1/F 公共連廊',GROUP,osm=k,part='enclosed passage')
    half=2.264 if k==SHUN[0] else 2.103
    deck=spine.buffer(half+.067,cap_style=2,join_style=2)
    strip=spine.buffer(half-.588,cap_style=2,join_style=2)
    m.extrude(deck,L-.164,L,'WM plinth','WM travertine')
    m.extrude(deck,L+3.113,L+3.249,'WM shell')
    for sign in (-1,1):
        for edge in S.get_parts(spine.offset_curve(sign*half,join_style=2)):
            # Shapely 2 / GEOS >=3.11 keeps orientation even on the right.
            pts=list(edge.coords)
            if Point(*pts[-1]).distance(Point(*path[0]))<Point(*pts[0]).distance(Point(*path[0])):
                pts.reverse()
            for i,(a,b) in enumerate(zip(pts,pts[1:])):
                _showcase(m,a,b,-sign,i+(0 if sign<0 else 3))
        for off,z,w,tag in ((half-.526,.004,.101,'WM Verde'),
                            (half-.618,.005,.018,'WM bronze'),
                            (half-.486,3.062,.157,'WM mullion'),
                            (half-.486,3.038,.091,'WM opal')):
            for edge in S.get_parts(spine.offset_curve(sign*off,join_style=2)):
                for a,b in zip(list(edge.coords),list(edge.coords)[1:]):
                    m.bar((*a,L+z),(*b,L+z),w,.006 if z<1 else .043,tag)
    for i,(a,b) in enumerate(zip(path,path[1:])):
        d,p=_frame(a,b)
        bays=max(1,round(d/4.72))
        for j in range(1,bays):
            u=j*d/bays
            if u<2.26 or d-u<2.26:continue
            m.bar(p(u,-half,.004),p(u,half,.004),.017,.007,'WM mullion')
            m.bar(p(u,-half,2.993),p(u,half,2.993),.151,.177,'WM shell')
            if (i+j)%3==1:
                for v in (-.635,.635):
                    m.bar(p(u,v,2.989),p(u,v,2.963),.385,.032,'WM opal')
    # Recessed end wall is behind the playable terminal, not across it.
    d,p=_frame(*path[-2:])
    for z,h,w,tag in ((1.55,3.17,.102,'WM travertine'),(.109,.21,.12,'WM dark'),
                      (1.435,1.865,.142,'WM Verde'),(1.441,1.502,.156,'WM pane')):
        m.bar(p(d,-half,z),p(d,half,z),w,h,tag)
    for y in (-1.63,-.824,.824,1.63):
        m.bar(p(d-.092,y,.505),p(d-.092,y,2.375),.04,.044,'WM bronze')
    # An open throat, with framed side-lights and a canopy stop at the junction.
    d,p=_frame(*path[:2])
    for side in (-1,1):
        m.bar(p(.065,side*1.786,.021),p(.065,side*1.786,2.874),.101,.128,'WM bronze')
        m.bar(p(.059,side*1.786,1.404),p(.059,side*half,1.404),.051,2.782,'WM pane')
    m.bar(p(.041,-half,2.975),p(.041,half,2.975),.187,.285,'WM dark')
    m.bar(p(-.057,-1.789,2.871),p(-.057,1.789,2.871),.028,.026,'WM opal')
    m.done()
    book.log['westFoyers'].append(dict(way=k,name=name,axis=[list(p) for p in path],z=L,
        exposed_area=round(deck.area,2),central_clear_width=round(strip.area/spine.length,3),
        source='OSM spine; surveyed building contours; 1/F government walking map; fitout inferred'))

def _upper_albert(book,rows):
    """One carriageway, one raised pavement, and a separate underpass.
    Keep the OSM plan controls at changes of heading. Terrain segments in
    the road approach are only subdivided for vertical interpolation.
    """
    from landscape import grd
    east,bridge,west=(rows[k]['p'] for k in AUTO)
    if tuple(east[-1])!=tuple(bridge[0]) or tuple(bridge[-1])!=tuple(west[0]):
        raise ValueError('Review Upper Albert carriageway tangencies')
    main=LineString([*east[:-1],*bridge,*west[1:]])
    under=LineString(rows[23212209]['p'])
    crossing=main.intersection(under)
    if crossing.geom_type!='Point':raise ValueError('No unique Albany Road crossing')
    walk=LineString(rows[A]['p'])
    leg=main.project(crossing)
    soffit=.584
    # Preserve road grade on grade-separated approaches, including both
    # terminal seams. Establish clearance against the lower *road* surface.
    low=under.project(crossing)
    samples=[under.interpolate(low+x).coords[0] for x in np.linspace(-7.,7.,25)]
    lower=max(float(z) for z in grd(samples))+.029
    target=lower+5.12+soffit
    coords=np.asarray(main.segmentize(2.03).coords,dtype=float)[:,:2]
    diff=coords[1:]-coords[:-1]
    lengths=np.linalg.norm(diff,axis=1)
    unit=diff/lengths[:,None]
    left=np.vstack((unit[0],unit))
    right=np.vstack((unit,unit[-1]))
    normal=left+right
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    normals=normal[:,::-1]*[-1,1]/np.maximum(.53,(normal*left).sum(axis=1)[:,None])
    s=np.r_[0.,np.cumsum(lengths)]
    ground=np.asarray(grd(coords),dtype=np.float64)
    terrain=np.asarray(grd(coords-normals*4.52),dtype=np.float64)
    raw=ground+.029
    raw[0]=ground[0]+.024+.001*(1000056350%7)
    raw[-1]=ground[-1]+.024+.001*(1000056386%7)
    # Lower-road through width plus edge allowance. From here back to the
    # street tie, a slope-limited upper envelope avoids abrupt grade breaks.
    span=np.abs(s-leg)<=7.19
    controls=raw.copy()
    controls[span]=np.maximum(target,controls[span])
    priority=max(.062, max((controls[1:]-raw[0])/s[1:]),
                          max((controls[:-1]-raw[-1])/(s[-1]-s[:-1])))+.0002
    grade=controls.copy()
    for j,d in enumerate(lengths):
        grade[j+1]=max(grade[j+1],grade[j]-d*priority)
    for j in range(len(lengths)-1,-1,-1):
        grade[j]=max(grade[j],grade[j+1]-lengths[j]*priority)
    for _ in range(5):
        soft=(grade[:-2]+grade[2:]+grade[1:-1]*2.)*.25
        grade[1:-1]=np.maximum(controls[1:-1],soft)
    # The OSM sidewalk line follows the inner kerb in places. Use the
    # measured offset where it leaves two usable lanes, otherwise keep the
    # established 6.931m road section and a minimum clear footway.
    edge=3.4655
    sep=[]
    for xy,v in zip(coords,normals):
        a=Point(*xy)
        off=walk.interpolate(walk.project(a))
        sep.append(-np.dot(np.asarray(off.coords[0])-xy,v)/np.dot(v,v))
    sep=np.asarray(sep)
    sep=np.clip(sep,edge+.947,edge+1.269)
    sep[1:-1]=(sep[1:-1]*2+sep[:-2]+sep[2:])*.25
    outer=2*sep-edge
    curb=.126*np.minimum(1.,np.minimum(s,s[-1]-s)/2.31)+.008
    # At the street ties the pavement meets the actual ground at its own
    # offset, not the sampled height of the middle of the road.
    offset=terrain-ground
    curb+=np.clip(offset,-.112,.238)*np.clip(1-np.minimum(s,s[-1]-s)/4.61,0,1)
    name='上亞厘畢道'
    surface=book.w.mesh(name+' · 跨雅賓利道行車面',GROUP,osm=27593614,
        driveSurface='UpperAlbert',groupKey='Upper Albert elevated carriageway')
    m=book.w.mesh(name+' · 北側行人路與混凝土邊梁',GROUP,osm=A)
    def p(i,v,h=0.):
        return (float(coords[i,0]+normals[i,0]*v),float(coords[i,1]+normals[i,1]*v),
                float(grade[i]+h))
    point=[p(i,-sep[i],curb[i]) for i in range(len(coords))]
    book.way=A
    for i,j in zip(range(len(point)-1),range(1,len(point))):
        surface.quad(p(i,-edge),p(j,-edge),p(j,edge),p(i,edge),'Road')
        # Reinforced concrete deck with separate stringcourses and kerbs.
        m.quad(p(i,edge,-soffit),p(j,edge,-soffit),p(j,-outer[j],-soffit),p(i,-outer[i],-soffit),'WM plinth')
        m.quad(p(i,-outer[i],curb[i]),p(j,-outer[j],curb[j]),
               p(j,-edge,curb[j]),p(i,-edge,curb[i]),'FB tread')
        m.quad(p(j,-edge),p(i,-edge),p(i,-edge,curb[i]),p(j,-edge,curb[j]),'WM shell')
        m.quad(p(i,-outer[i],-soffit),p(j,-outer[j],-soffit),
               p(j,-outer[j],curb[j]),p(i,-outer[i],curb[i]),'WM plinth')
        m.quad(p(j,edge,-soffit),p(i,edge,-soffit),p(i,edge),p(j,edge),'WM plinth')
        m.bar(p(i,-edge-.071,curb[i]),p(j,-edge-.071,curb[j]),.141,.011,'WM shell')
        m.bar(p(i,-edge+.133,.008),p(j,-edge+.133,.008),.092,.011,'WM white')
        m.bar(p(i,edge-.133,.008),p(j,edge-.133,.008),.092,.011,'WM white')
        if i%3==0:
            m.bar(p(i,0,.008),p(j,0,.008),.093,.011,'WM white')
        book.grade(point[i],point[j],2*min(sep[i],sep[j])-2*edge-.259,name,'G','Sidewalk')
        on_bridge=(s[i]>.125*s[-1] and s[j]<.924*s[-1])
        if not on_bridge:continue
        for side in (-1,1):
            def rail(t,z):
                return p(t,-outer[t]+.093,curb[t]+z) if side<0 else p(t,edge-.129,z)
            m.bar(rail(i,.105),rail(j,.105),.183,.202,'WM plinth')
            for rise in (.368,.716,1.132):
                m.pipe(rail(i,rise),rail(j,rise),.037 if rise>1 else .024,'WM rail',7)
            m.bar(rail(i,.141),rail(i,1.143),.071,.074,'WM rail')
            m.bar(rail(i,-.354),rail(j,-.354),.217,.155,'FB fascia')
            if j+1>=len(s) or s[j+1]>=.924*s[-1]:
                m.bar(rail(j,.141),rail(j,1.143),.071,.074,'WM rail')
            # Do not put abutments in the crossing envelope on Albany Road.
            if abs(s[i]-leg)>8.3 and abs(s[j]-leg)>8.3 and min(grade[i]-ground[i],grade[j]-ground[j])>.56:
                a=rail(i,-.427)
                b=rail(j,-.427)
                m.quad(a,b,(*b[:2],ground[j]-.31),(*a[:2],ground[i]-.31),'WM plinth')
    surface.done()
    m.done()
    # The adjacent hillside is 1.2 to 3.1m below the outer kerb in the
    # local DTM. Return on the shoulder of the neighbouring road instead
    # of ending the walk there or lowering the entire vehicle carriageway.
    from market_links import _fold
    returns=[]
    mouths=[]
    for edge_id,index,road_id in ((0,0,1000056350),(1,-1,1000056386)):
        a,b=rows[road_id]['p'][:2]
        d=hypot(b[0]-a[0],b[1]-a[1])
        dx,dy=(b[0]-a[0])/d,(b[1]-a[1])/d
        dst=a if not edge_id else b
        mouth=(dst[0]+4.629*dy,dst[1]-4.629*dx)
        height=round(float(grd([mouth])[0])+.055,4)
        target=(*mouth,height)
        start=point[index]
        dist=hypot(start[0]-target[0],start[1]-target[1])
        m=book.w.mesh(name+' · 行人接坡 '+str(edge_id+1),GROUP,osm=A)
        # A short level head and foot keep the first nosings off the kerb.
        steep=abs(height-start[2])>.231*dist
        if steep:
            t=.366/dist
            head=tuple(x+t*(y-x) for x,y in zip(start[:2],target[:2]))+(start[2],)
            foot=tuple(y+t*(x-y) for x,y in zip(start[:2],target[:2]))+(height,)
            run=[start,head,foot,target]
        else:
            run=[start,target]
        for aa,bb in zip(run,run[1:]):
            book.grade(aa,bb,1.317,name,'G','SidewalkTie')
            _fold(m,[aa,bb],1.561,steep and abs(aa[2]-bb[2])>.12,'WM rail',True)
        m.done()
        returns.append(run)
        mouths.append(target)
        book.entry(target)
    book.path([*list(reversed(returns[0]))[:-1],*point,*returns[1][1:]])
    book.routes[A]=dict(type='sidewalk on vehicle bridge',label=name,
        mouths=[list(p) for p in mouths],carriageway=list(AUTO))
    info=dict(way=A,upper=list(AUTO),lower=23212209,crossing=list(crossing.coords[0]),
              clearance_m=round(float(min(grade[span])-soffit-lower),3),
              maxGrade=round(float(max(np.abs(np.diff(grade)/lengths))),4),
              curbResidual=[round(float(p[2]-grd([p[:2]])[0]),4) for p in mouths],
              previousCurb=[round(float(point[k][2]-terrain[k]),4) for k in (0,-1)],
              surface=[[round(float(x),4) for x in p(k,0)] for k in range(len(point))],
              source='OSM plan, centreline and bearings; DTM approach grades; clearance and section inferred')
    book.log['carriageways'].append(info)
    book.out.setdefault('carriageways',[]).append(info)
    print('UPPER ALBERT',info['clearance_m'],info['maxGrade'],info['curbResidual'],flush=True)


def _unverified(book,rows):
    # Cosmetic outer shell only. No points in paths, floors or slopes.
    from landscape import grd
    pts=rows[EXTERIOR]['p']
    top=max(float(q) for q in grd(pts))+5.942
    m=book.w.mesh('Footway · external envelope',GROUP,osm=EXTERIOR,public=False)
    g=LineString(pts).buffer(1.841,cap_style=2)
    m.extrude(g,top-.497,top,'FB fascia','FB tile')
    for side in (-1,1):
        line=LineString(pts).offset_curve(1.771*side)
        for a,b in zip(list(line.coords),list(line.coords)[1:]):
            m.bar((*a,top+.54),(*b,top+.54),.109,1.091,'WM plinth')
    m.done()
    item=dict(id=EXTERIOR,public=False,reason='No confirmed public access, external envelope only')
    book.out.setdefault('nonPublicLinks',[]).append(item)
    book.log['externalOnly'].append(item)


def fit_west(book,rows):
    _finish()
    for k in (SHUN[0],*FOYERS):_arcade(book,rows,k)
    _upper_albert(book,rows)
    _unverified(book,rows)
