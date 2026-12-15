"""Central massing from roof and base records, detailed geometry retained for named buildings."""
from meshkit import *
from landscape import grd,ground
from survey3d import lookup,read3d,tri_normals,togrid,toaxis
from functools import lru_cache
from shapely import affinity as A
from shapely.geometry import Polygon,box
import hashlib,random
def seed(x):return int.from_bytes(hashlib.sha256(str(x).encode()).digest()[:4],'big')
def prng(x):return random.Random(seed(x))
def gpoly(b):
    return S.union_all([S.make_valid(Polygon(x[0],x[1:])) for x in b['p'] if len(x[0])>=3])
def district(x,y):
    if y>940:return 'Kowloon'
    if x<-690:return 'Sheung Wan'
    if x>800:return 'Admiralty'
    if y<-660:return 'Mid Levels'
    return 'Central'
def mat(b):
    n=b['name'];h=b['h']-b['b'];rnd=prng(n if n else b['id'])
    if '中心' in n or '銀行' in n or '廣場' in n or '大廈' in n and b['h']>75:
        return rnd.choice(['OfficeBand','BlueBand','PearlBand','OfficeBand','BronzeBand'])
    if h<7:return rnd.choice(['Roof','Clad','BaseStone','Stone'])
    if h>74 and b['core']:return rnd.choice(['OfficeBand','PearlBand','BlueBand','WhiteTower','CreamWall'])
    return rnd.choice(['OldBlock','Wheat','WhiteTower','CreamWall','SandClad','Slate','CreamWall','OldBlock'])
def outline(s,p,z,t,w,k):
    for poly in parts(p):
        for loop in [poly.exterior,*poly.interiors]:
            q=list(loop.coords)
            for a,b in zip(q,q[1:]):
                if math.dist(a,b)<.18:continue
                s.bar((*a,z),(*b,z),w,t,k)
def stock(world,b,g,cx,cy,roofs,meta):
    low=b['b'];high=b['h']
    if not math.isfinite(low+high):return
    k=mat(b);key=b['id']
    nm=(b['name'] or 'Building')+' · '+key
    layer='04 中環 / Blocks' if b['core'] else '03 周邊 / '+district(cx,cy)
    m=world.mesh(nm,layer,**meta)
    close=b['core'] and abs(cx)<550 and cy>-385
    if low<7.3 and low>=3.7 and not (b['type']=='Po' and low>5.1):
        # Small skirting only where the terrain grid falls short of the measured slab.
        if low>3.94 and b['core'] and low-3.925<1.3:m.extrude(g,3.865,low,'BaseStone',bottom=False)
    if not close and len(g.wkt)>360 and g.area<1100:g=g.simplify(.11 if b['core'] else .45)
    dz=high-low
    if close and g.area>67 and dz>=10:
        m.extrude(g,low,high-.31,k,'Roof')
        rim=g.difference(g.buffer(-.157,join_style=2))
        m.extrude(rim,high-.31,high,'Clad','Stone',False)
        if high-low>20 and g.area>109:
            uv=g.buffer(-.72)
            if not uv.is_empty:
                rng=prng(b['id'])
                pr=uv.representative_point()
                w=min(4.7,max(1.4,g.area**.5*.16));a=pr.x;d=pr.y
                r=box(a-w*.6,d-w*.42,a+w*.6,d+w*.42)
                if uv.contains(r):
                    # Keep annotated overall height. Recess the plant a little into the top slab.
                    m.box((a,d,high-.163),(w*1.18,w*.83,.281),'Clad')
                    m.box((a,d,high-.025),(w*1.2,w*.86,.05),'Steel')
                    for q in (-.27,.27):
                        m.pipe((a+q*w,d,high-.095),(a+q*w,d,high),w*.19,'Iron',14)
        if dz>10 and g.geom_type=='Polygon' and len(g.exterior.coords)<23 and b['type']!='Po' and g.area>110 and k not in ['OfficeBand','BlueBand','PearlBand','BronzeBand']:
            outline(m,g,low+.15,.27,.12,'BaseStone')
    else:m.extrude(g,low,high,k,'Roof',bottom=low>6.01)
    m.done()
def excise(v,f,mi,lo,hi):
    """Remove an axis-aligned space without dropping the long edge triangles.
    Split each intersecting face into convex pieces against six planes.
    """
    lo=np.array(lo);hi=np.array(hi)
    xyz=v[f]
    away=np.any((xyz.max(1)<lo)|(xyz.min(1)>hi),axis=1)
    inside=np.all((xyz.min(1)>lo)&(xyz.max(1)<hi),axis=1)
    vv=[];ff=[];mm=[]
    def send(poly,k):
        if len(poly)<3:return
        o=len(v)+len(vv);vv.extend(poly)
        for j in range(1,len(poly)-1):
            ff.append((o,o+j,o+j+1));mm.append(k)
    for i in np.where(~away&~inside)[0]:
        p=list(xyz[i]);k=mi[i]
        for axis,cut,sign in ((0,lo[0],1),(0,hi[0],-1),(1,lo[1],1),(1,hi[1],-1),(2,lo[2],1),(2,hi[2],-1)):
            if len(p)<3:break
            out=[];keep=[]
            for a,b in zip(p,p[1:]+p[:1]):
                ok=(a[axis]-cut)*sign>=0
                (keep if ok else out).append(a)
                if ok!=((b[axis]-cut)*sign>=0):
                    q=a+(b-a)*((cut-a[axis])/(b[axis]-a[axis]));out.append(q);keep.append(q)
            send(out,k);p=keep
    if not ff:return v,f[away],mi[away]
    v=np.vstack((v,np.array(vv)))
    f=np.vstack((f[away],np.array(ff)));mi=np.hstack((mi[away],mm))
    m=np.linalg.norm(tri_normals(v,f),axis=1)>1.e-7
    ix,remap=np.unique(f[m].ravel(),return_inverse=True)
    return v[ix],remap.reshape(-1,3),mi[m]
def survey_mesh(world,b,meta):
    id=b['id'][:10];k=b['key'] or id;q=read3d(id)
    if q is None:return False
    v,f,si=q;v=toaxis(v)
    from exchange_rooms import cut_exchange
    v,f,si=cut_exchange(k,v,f,si,excise)
    from one_ifc import cut_one
    v,f,si=cut_one(k,v,f,si,excise)
    # The two street facades are replaced by fitted shop bays on this side only.
    if k=='FM':
        v,f,si=excise(v,f,si,(-172.,-1.,-5.),(122.,32.1,33.4))
        v,f,si=excise(v,f,si,(50.,15.,-5.),(73.,89.,15.2))
        # Intersect the as-built podium skin only where fitted floors replace it.
        for lo,hi in [((-127.,27.,3.988),(30.15,77.58,23.26)),((-127.,76.,9.54),(-120.56,83.58,13.38)),
                      ((29.8,27.,4.027),(50.83,44.586,19.958)),((72.52,20.5,8.73),(106.,43.24,14.132)),
                      ((103.6,35.,10.72),(112.26,41.41,14.34))]:
            v,f,si=excise(v,f,si,lo,hi)
    if k=='3432516207':
        v,f,si=excise(v,f,si,(-122.,-43.,-5.),(113.,-8.,23.6))
        # The surveyed station spans the road, with a separate crossing already modelled bay-by-bay.
        # Cut the crossing in the shared axis system, leaving the station's roof outside this span.
        v,f,si=excise(v,f,si,(-122.,-34.8,-5.),(113.,24.5,37.8))
    if k=='F2':
        v,f,si=excise(v,f,si,(50.,7.,-4.),(73.2,89.,15.4))
        v,f,si=excise(v,f,si,(26.,30.,4.),(50.9,43.96,19.57))
        v,f,si=excise(v,f,si,(31.,40.,126.012),(93.,102.,129.462))
    from station import cut_station
    v,f,si=cut_station(k,v,f,si,excise)
    from ifc_mall import cut_mall
    v,f,si=cut_mall(k,v,f,si,excise)
    shade_list=['Clad','Roof','Iron','Stone','BaseStone','BlueBand','BlueGlass','SkyGlass','SkyGlass','Transom','OfficeBand','Granite','PierGreen','P7White','WhiteTower','WarmOffice','Alloy','ThinGlass','WarmStone','BlueGlass']
    nrm=tri_normals(v,f)
    nrm/=np.maximum(np.linalg.norm(nrm,axis=1,keepdims=True),1e-10)
    center=v[f].mean(axis=1);z=center[:,2]
    hd=np.abs(nrm[:,2]);horizontal=hd>.77
    inds=np.full(len(f),3)
    if k in ('F1','F2'):
        skin=(z>(34 if k=='F1' else 42))&(~horizontal)
        inds[:]=np.array([3,1,7,4,0,16,3,2,7])[si%9]
        inds[skin]=17 if k=='F2' else 5
        inds[skin & (z>(393 if k=='F2' else 200))]=16
        # Vertical returns, fins and rooftop machinery pick up different light.
        if k=='F2':
            inds[skin&(np.isin(si,[5,9,13,14,19,20]))&(np.abs(nrm[:,1])<.15)]=0
            inds[skin&(np.isin(si,[3,11,21]))]=17
    elif k.startswith('E'):
        inds[:]=15
        inds[z<21]=4
        inds[z>182 if k!='E3' else z>139]=16
    elif k.startswith('P'):
        inds[:]=np.array([13,12,13,4])[si%4];inds[z<4.25]=4
    elif k in ('FM','3432516207','3432516118'):
        inds[:]=np.array([0,3,6,3,0,2,6,16,4,6])[si%10]
    else:
        inds[:]=np.array([10,14,5,10])[si%4]
        inds[z<11]=4
    inds[horizontal]=np.where(nrm[horizontal,2]>.0,np.where(si[horizontal]%3==0,0,1),4)
    if k.startswith('P'):inds[horizontal&(z>9.6)]=12
    used,tags=np.unique(inds,return_inverse=True)
    data={**meta,'survey':lookup()[id]['source'],'model_top':float(np.max(v[:,2]))}
    world.put((b['name'] or 'Structure')+' · '+k,'05 地標 / Measured sites',togrid(v),f,[shade_list[i] for i in used],tags.reshape(-1),data)
    return True
# Consistent surface IDs for Blender and live render. Glass panels here have
# opaque, reflective backing. Shop glazing is added as open, transparent layers.
table([('ThinGlass','53839b',.168,.45,0,1,'ifc',.57),('WarmOffice','84665e',.32,.28,0,1,'exchange',.3),('Granite','95877e',.45,.15,0,1,'stone'),('WarmStone','b78e6d',.45,.12,0,1,'stone')])
def slices(v,f,z):
    tri=v[f];tri=tri[(tri[:,:,2].min(1)<z)&(tri[:,:,2].max(1)>=z)]
    for abc in tri:
        hits=[]
        for a,b in zip(abc,abc[[1,2,0]]):
            if (a[2]<z)!=(b[2]<z):
                p=a+(b-a)*(z-a[2])/(b[2]-a[2]);hits.append(p[:2])
        if len(hits)==2 and math.dist(*hits)>.002:yield hits
def jardine(world,b,meta):
    """Separate curtain skin cells and deep annular reveals. Continuous piers below the grid."""
    g=gpoly(b);base=world.mesh('J1 · Transfer and core','05 地標 / Measured sites',**meta)
    base.extrude(g.buffer(-2.1),b['b'],14.16,'CoolGlass','Stone')
    base.extrude(g,13.28,14.12,'BaseStone','Stone')
    base.extrude(g,179.2,182.,'Clad','Roof')
    base.extrude(g.buffer(-1.8),182,182.08,'Roof')
    outline(base,g,181.85,.36,.29,'Porcelain')
    base.done()
    m=world.mesh('J1 · Port and spandrel modules','06 幕牆 / Jardine',mxy(184,-152.32,0),angle-.0048,csuid=b['id'],portholes=46*38)
    rz=14.10;pitch=(179.26-rz)/46
    for side in range(4):
        sign=1 if side<2 else -1
        L,W,N=(27.04,17.38,12) if side%2==0 else (17.38,27.04,7)
        span=(L*2-3.18)/N
        def wp(x,y,z):
            return (x*sign,y*sign,z) if side%2==0 else (-y*sign,x*sign,z)
        for j in range(N):
            x=-L+1.59+span*(j+.5)
            for fl in range(46):
                h=rz+pitch*fl+pitch*.5
                # Four straight tile sides, 20-sided circular cutout, chamfer and recessed glazing.
                r=.966
                shell=[];fv=[];tags=[]
                for a in range(20):
                    ang=a*tau/20+pi*.25;u=cos(ang);v=sin(ang)
                    edge=(.5/max(abs(u),abs(v)))
                    shell.extend([wp(x+span*u*edge,-W,h+pitch*v*edge),wp(x+r*u,-W,h+r*v),wp(x+(r-.056)*u,-W+.046,h+(r-.056)*v),wp(x+(r-.112)*u,-W+.214,h+(r-.112)*v)])
                shell.append(wp(x,-W+.214,h))
                for q in range(20):
                    ix=q*4;iy=(q+1)%20*4
                    for n,k in enumerate(('Porcelain','Alloy','BaseStone')):
                        fv.extend(((ix+n,iy+n,iy+n+1),(ix+n,iy+n+1,ix+n+1)));tags.extend((k,k))
                    fv.append((ix+3,iy+3,80));tags.append(('CoolGlass','BlueGlass','Transom','Mirror')[(fl*13+j+side+(fl//6)*3)%4])
                m.add(shell,fv,tags)
            if j%2==0:m.pipe(wp(x,-W+1.7,4.03),wp(x,-W+1.7,13.76),.72,'Clad',12,.97)
        for z in [14,54,96,143,179]:
            m.bar(wp(-L+1.58,-W,z),wp(L-1.58,-W,z),.17,.135,'Steel')
        a=wp(L-1.59,-W,14.08);b1=wp(L,-W+1.59,14.08)
        m.bar((*a[:2],96.64),(*b1[:2],96.64),.18,165.12,'Clad')
    m.done()
def follow(v,f,x,y,z,n):
    # Trace the outside of each horizontal cross section, skipping enclosed plant.
    cuts=np.array(list(slices(v,f,z)))
    if len(cuts)==0:return None
    dirs=np.arange(n)*tau/n
    ux=np.cos(dirs)[:,None];uy=np.sin(dirs)[:,None]
    rx,ry=(cuts[:,0]-[x,y]).T;dx,dy=(cuts[:,1]-cuts[:,0]).T
    det=ux*dy-uy*dx
    den=np.where(abs(det)<1e-10,1e12,det)
    d=(rx*dy-ry*dx)/den;u=(rx*uy-ry*ux)/den
    mask=(d>2.)&(u>-.0001)&(u<1.0001)
    r=np.where(mask,d,0).max(axis=1)
    ok=r>3
    if ok.mean()<.86:return None
    r=np.interp(np.arange(n),np.where(ok)[0],r[ok],period=n)+.054
    return np.column_stack((x+ux[:,0]*r,y+uy[:,0]*r))
def fins(world,b):
    k=b['key'] or b['id'][:10];data=read3d(b['id'])
    if not data:return
    v,f,mi=data;v=toaxis(v)
    is_ifc=k in ('F2','F1')
    n,z0,z1,nfloors,width={'F2':(148,45.3,391.3,83,.115),'F1':(96,36.6,194.8,39,.115),
        'E1':(88,21.4,182.,42,.112),'E2':(88,21.4,182.,42,.112),'E3':(72,21.4,138.5,31,.104),
        '3423516385':(80,26,203.,48,.114),'3418416414':(72,28,160.,37,.129)}[k]
    body=v[(v[:,2]>z0+4)&(v[:,2]<z1+3)]
    if len(body)<5:body=v
    x,y=(body.max(0)[:2]+body.min(0)[:2])*.5
    if k=='F2':x,y=61.69,70.61
    pts=[];h=(z1-z0)/nfloors
    for i in range(nfloors+1):
        z=z0+h*i;g=follow(v,f,x,y,z+.013,n)
        if g is not None:pts.append((z,g))
    if not pts:return
    def occluded(q,z):
        return k=='F2' and 52.45<q[0]<70.93 and q[1]>96 and 125.74<z<129.75
    m=world.mesh(k+' · Transom and spandrel bands','06 幕牆 / Floor rhythms',mxy(0,0),angle,csuid=b['id'])
    for i,(z,g) in enumerate(pts):
        zt=h*(.157 if is_ifc else .245)
        accent='Clad' if is_ifc else 'Granite' if k[0]=='E' else 'Stone'
        ns=1 if is_ifc else 2
        for j in range(0,n,ns):
            p1=g[j];p2=g[(j+ns)%n]
            if occluded(p1,z) or occluded(p2,z):continue
            if math.dist(p1,p2)>5.5:continue
            m.quad((*p1,z),(*p2,z),(*p2,z+zt),(*p1,z+zt),'Transom' if is_ifc else accent)
            p1b=p1+(p1-[x,y])*.002;p2b=p2+(p2-[x,y])*.002
            m.quad((*p1b,z+zt-.087),(*p2b,z+zt-.087),(*p2b,z+zt+.013),(*p1b,z+zt+.013),accent if is_ifc else 'Bronze')
            if i in (0,len(pts)-1) or i%20==0 and is_ifc:
                m.bar((*p1b,z-.12),(*p2b,z-.12),.31,.20,accent)
    m.done()
    m=world.mesh(k+' · Vertical fins','06 幕牆 / Vertical fins',mxy(0,0),angle,csuid=b['id'])
    stp=1 if is_ifc else 4
    for j in range(0,n,stp):
        if not is_ifc and j%8!=0:continue
        start=0
        while start<len(pts)-1:
            stop=min(len(pts)-1,start+(4 if k=='F2' else 7))
            za,p=pts[start];zb,r=pts[stop];a=p[j];c=r[j]
            if k=='F2' and za<129.66 and zb>125.94 and (occluded(a,127) or occluded(c,127)):
                for lo,hi in [(za,125.92),(129.63,zb)]:
                    if hi-lo>.02:m.bar((*a,lo),(*c,hi),width,.16,'Clad')
            else:
                ww=width*(1.62 if j%4==0 else .89)
                if math.dist(a,c)<5:
                    m.bar((*a,za),(*c,zb),ww,.24 if is_ifc else .36,'Clad' if is_ifc else 'Bronze')
            start=stop
    m.done()
def build_all():
    from quayside_piers import detail_piers
    from central_elevations import detail_city
    from harbour_returns import detail_ifc
    detailtot=collections.Counter()
    detailed=[]
    world=Pack('central');far=Pack('skyline');details=Pack('facades')
    hist=[];plan=[];stats=collections.Counter()
    rows=read('build')
    extra=QA/'additional_measured_v1.0.json'
    if extra.exists():
        added=json.loads(extra.read_text())
        assert not set(b['id'] for b in rows).intersection(b['id'] for b in added)
        rows.extend(added)
        print('MEASURED additions',len(added),flush=True)
    from geometry_atlas import Register,Foundation
    from opposite import furnish_opposite
    import east_towers,remnants
    from two_sites import furnish_sites
    from soho_fabric import furnish_soho
    north=QA/'north_bank_v1.0.json'
    if north.exists():
        nrows=json.loads(north.read_text())
        assert not set(b['id'] for b in nrows).intersection(b['id'] for b in rows)
        rows.extend(nrows)
    atlas=Register(rows)
    foundation=Foundation(rows)
    for b in rows:
        if b['key']=='P7':
            stats['Marine model supplied separately']+=1;continue
        gid=b['id'][:10]
        g=gpoly(b)
        if g.is_empty or g.area<.2:continue
        cx,cy=list(g.centroid.coords)[0];meta=dict(csuid=b['id'],bottom=b['b'],top=b['h'],key=b['key'])
        if g.geom_type not in ('Polygon','MultiPolygon'):
            g=S.union_all(list(parts(g)))
            if g.is_empty:continue
        in_atlas=False
        dest=world if b['core'] else far
        if gid=='3467216382':
            stats['Upper gallery and public arcade in roads']+=1
        elif b['key']=='J1':
            jardine(details,b,meta);stats['Round window tower']+=1
        elif gid in lookup():
            survey_mesh(world,b,meta);stats['Survey geometry']+=1
            if b['key'] in ('F1','F2','E1','E2','E3') or gid in ('3423516385','3418416414'):
                fins(details,b)
        elif furnish_sites(dest,details,b,g,cx,cy,meta):
            in_atlas=True;stats['CCB and theatre']+=1
            foundation.support(dest,b,g,cx,cy,4.331 if b['id'].startswith('3468115836P') else b['b'],meta)
        elif furnish_soho(dest,details,b,g,cx,cy,meta):
            in_atlas=True;stats['Soho']+=1
            foundation.support(dest,b,g,cx,cy,b['b'],meta)
        elif atlas.match(dest,details,b,g,cx,cy,meta,mat(b)):
            in_atlas=True
            stats['GLTF0 survey']+=1
            foundation.support(dest,b,g,cx,cy,atlas.used[gid][5],meta)
        elif gid in east_towers.IDS and b['id'][10:11]=='T':
            n=east_towers.furnish_east(dest,b,g,cx,cy,meta)
            assert n>1000,(gid,b['b'],b['h'],g.area,cx,cy)
            in_atlas=True
            print('EAST TOWER',b['id'],n,'triangles',round(g.area,3),'footprint',flush=True)
            stats['Bespoke East']+=1
            if gid==east_towers.H:foundation.support(dest,b,g,cx,cy,b['b'],meta)
        elif remnants.furnish_remaining(dest,details,b,g,cx,cy,meta,atlas):
            in_atlas=True
            base=remnants.foundation_plan(b,g)
            if b.get('type')!='Op' and not base.is_empty:foundation.support(dest,b,base,cx,cy,b['b'],meta)
            stats['Additional surveyed parts']+=1
        elif furnish_opposite(dest,b,g,cx,cy,meta):stats['Opposite shore']+=1
        else:
            stock(dest,b,g,cx,cy,details,meta)
            foundation.support(dest,b,g,cx,cy,b['b'],meta)
            stats['Core infill' if b['core'] else 'Context infill']+=1
        start=details.nf
        detail_piers(details,b,meta)
        if not in_atlas:detail_city(details,b,g,cx,cy,meta)
        detail_ifc(details,b,meta)
        delta=details.nf-start
        if delta:
            detailtot['parts']+=1;detailtot['faces']+=delta
            detailed.append([b['id'],b['key'],b['name'],int(delta)])
        if b['core'] and b['h']>5.15 and b['b']<9 and b.get('type')!='Op':
            for poly in parts(g):
                p=poly.simplify(.21)
                if p.area>1:
                    plan.append([b['key'] or gid,round(b['b'],2),round(b['h'],2),np.round(S.get_coordinates(p.exterior)[:-1,:2],2).tolist()])
        if b['key'] or gid in lookup():hist.append([b['key'] or gid,b['b'],b['h'],b['name']])
    remnants.report(atlas)
    atlas.report()
    foundation.finish()
    print('Breakdown',stats,flush=True)
    print('FACADE',dict(detailtot),flush=True)
    (QA/'architectural_detail_v1.0.json').write_text(json.dumps(detailed,ensure_ascii=False))
    for group in (world,far,details):group.write()
    (OUT/'footprints.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))
    (QA/'coverage.json').write_text(json.dumps({'count':stats,'landmarks':hist},ensure_ascii=False,indent=2))
if __name__=='__main__':build_all()
