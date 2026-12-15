"""Central | surveyed roofs, podiums and entrance voids.

This is a registration pass, not a shape generator. Full CSUIDs remain the
primary key. Spatial and vertical checks prevent automatic matches of
different components that happen to use the same 10-digit location stem.
Keep the measured XYZ of every matched triangle. Ancillary finishes stay in
a different Blender layer and can be switched off.
"""
from meshkit import *
from survey3d import tri_normals,lookup
from landscape import grd
from zipfile import ZipFile
from shapely.geometry import Polygon,box
import central_elevations as ce
import garden_road, queens_road
import hashlib
from functools import lru_cache

# These have purpose-built meshes, projections or passable openings.
BESPOKE={'3467216382','3471716291','3472816257','3473816292','3473016305'}
SPECIAL={'3447515691','3468315577','3419015923'}
table([
 ('AT_silver','c6c7bf',.37,.48),('AT_coped','b3b4aa',.51,.19,0,1,'stone'),
 ('AT_ledge','798480',.39,.34),('AT_fascia','697679',.33,.37),
 ('AT_lobby','425a5a',.15,.39,0,1,'mirror',.58),
 ('AT_cornice','d5cdbc',.42,.18,0,1,'stone'),
 ('AT_roof','92928b',.72,.071,0,1,'stone'),
 ('AT_podium','a19182',.48,.14,0,1,'stone'),
 ('AT_core','b4aca1',.58,.14,0,1,'stone'),
 ('AT_well','4d5151',.455,.19,0,1,'stone'),
 ('AT_access','444f52',.475,.42),('AT_plinth','766d63',.565,.101,0,1,'stone'),
 ('AT_harbour','578593',.184,.389,0,1,'curtain',.42),
 ('AT_HS','4a5f65',.214,.375,0,1,'mirror',.391),
 ('AT_BC','51768a',.16,.44,0,1,'curtain',.52),
 ('AT_bead','bcc6c4',.283,.51),('AT_weather','7c7d74',.57,.06,0,1,'stone'),
 ('AT_ceramic','cbc6b7',.41,.12,0,1,'stone')])
ALIAS={'sky':'AT_harbour','blue':'BlueBand','bronze':'BronzeBand','cove':'PearlBand',
       'marine':'OfficeBand','smoke':'OfficeBand','pearl':'PearlBand','truss':'AT_HS',
       'jade':'JadeGlass','hotel':'BronzeBand','fold':'BlueBand','diagrid':'AT_BC',
       'market':'AT_ceramic','post':'AT_ceramic','forum':'JadeGlass','old':'CreamWall'}
def choose(b,original):
    k=b['id'][:10]
    if k=='3447515691':return 'AT_HS'
    if k=='3468315577':return 'AT_BC'
    return ALIAS.get(ce.NEAR.get(k) or ce.FAR.get(k),original)
def labels(b,v,f,material):
    raw=tri_normals(v,f);area=np.linalg.norm(raw,axis=1)*.5
    d=abs(raw[:,2])/np.maximum(area*2,1.e-10)
    zs=v[f,2];zc=zs.mean(1);rise=np.ptp(zs,axis=1)
    xy=v[f,:2];length=np.linalg.norm(np.ptp(xy,axis=1),axis=1)
    offset=zc-min(v[:,2])
    slots=[material,'AT_roof','AT_well','AT_coped','AT_core','AT_ledge','AT_silver','AT_lobby','AT_fascia','AT_plinth','AT_access','AT_weather']
    ii=np.zeros(len(f),dtype='u1')
    # Each group uses coherent faces rather than random colouring per triangle.
    tall=(b['h']-b['b']>9)
    if tall and b['b']<13:ii[(offset<4.07)&(rise<6.75)]=7
    if tall:ii[(rise<1.926)&(length>1.12)]=8
    ii[(length<.98)&(rise>.94)&(d<.24)]=4
    ii[(length<.27)&(d<.42)]=6
    ii[(rise<.83)&(d<.42)]=3
    ii[(offset<1.42)&(d<.46)&(rise<2.6)]=9
    ii[(zc>b['h']+.167)&(rise<8.12)&(area<15.4)]=10
    ii[(d>.34)&(d<=.83)&(area<6.37)]=5
    ii[(d>.83)&(raw[:,2]<0)]=2
    ii[(d>.83)&(raw[:,2]>=0)]=1
    ii[(d>.83)&(raw[:,2]>=0)&(length<1.827)]=11
    k=b['id'][:10]
    if k=='3447515691':
        ii[(d<.61)&(length<1.86)]=6
        ii[(d<.86)&(rise<1.47)&(length>2)]=6
    if k=='3468315577':
        ii[(d<.77)&(length>1.22)&(rise>1.7)]=0
        ii[(d<.4)&(length<.92)]=6
        ii[zc>316]=6
    if k=='3408016626':ii[(zs.max(1)<4.24)&(d<.45)]=9
    used,mi=np.unique(ii,return_inverse=True)
    return [slots[i] for i in used],mi.reshape(-1)
class Register:
    def __init__(self,rows):
        self.root=ROOT.parent/'atlas'
        self.entries={};self.src={};self.zip={};self.stat=collections.Counter()
        self.used={};self.reject=[];self.repeated=[];self.snapshot={}
        self.probes=collections.Counter()
        self.reg=json.loads((QA/'building_register_v1.0.json').read_text())
        self.inside={r[0] for r in self.reg['allParts']}
        stems=collections.Counter(r['id'][:10] for r in rows)
        self.ambiguous={s for s in stems if stems[s]>1}
        for path in sorted(self.root.glob('central_geometry_*_v1.0.json')):
            data=json.loads(path.read_text())
            assert data['grid']=='EPSG:2326' and data['origin']==[834450,816250,0]
            self.src.update(data['sheets'])
            z=ZipFile(path.with_suffix('.zip'));self.zip[path.stem]=z
            for key,stats in data['models'].items():
                if key in self.entries:
                    old=self.entries[key][1]
                    self.repeated.append([key,old['sheet'],stats['sheet'],old['nf'],stats['nf']])
                    if old['nf']>=stats['nf']:continue
                self.entries[key]=(path.stem,stats)
        self.stat['candidate'] = len(self.entries)
        print('ATLAS input',len(self.src),'sheets',len(self.entries),'keys',len(self.repeated),'duplicates',len(self.ambiguous),'multi-part stems',flush=True)
    def load(self,b,g):
        gid=b['id'][:10]
        if gid in BESPOKE or gid in lookup() or b['key'] in ('P7','J1'):return
        if gid not in self.entries:return
        file,e=self.entries[gid]
        low=e['min'];high=e['max']
        pad=box(*low[:2],*high[:2])
        fit=pad.buffer(.44).intersection(g).area/max(.001,g.area)
        cover=box(*g.bounds).buffer(2.8).intersection(pad).area/max(.01,pad.area)
        delta=abs((b['h']-b['b'])-(high[2]-low[2]))
        # Never distribute one survey mesh to two overlapping register rows.
        if gid in self.used or fit<.512 or cover<.285 or high[2]<b['b']-.32 or low[2]>b['h']+1.9 or (gid in self.ambiguous and (fit<.872 or cover<.684 or delta>max(2.,.24*(b['h']-b['b'])))):
            self.reject.append([b['id'],e['source'],round(fit,3),round(cover,3),round(delta,3)])
            return
        raw=np.frombuffer(self.zip[file].read(gid+'.mm'),dtype='<i4')
        n,m=map(int,raw[:2])
        assert [n,m]==[e['nv'],e['nf']] and len(raw)==2+3*(n+m) and m>0
        v=raw[2:2+3*n].reshape(-1,3)*.001
        f=raw[2+3*n:].reshape(-1,3)
        assert np.isfinite(v).all() and 0<=f.min() and f.max()<n
        assert np.max(np.abs(v.min(0)-low))<.0011 and np.max(np.abs(v.max(0)-high))<.0011
        self.stat['measured_mesh']+=1
        self.stat['study_mesh']+=int(b['id'] in self.inside)
        self.stat['source_triangles']+=m
        self.stat['changes_silhouette']+=int(delta>1.)
        self.used[gid]=[b['id'],e['sheet'],e['source'],m,n,low[2],high[2],b['b'],b['h'],round(fit,3)]
        return v,f,e
    def match(self,world,details,b,g,cx,cy,meta,baseline):
        found=self.load(b,g)
        if found is None:return False
        v,f,e=found
        key=b['id'][:10]
        if key=='3421916245':
            from survey3d import toaxis,togrid
            from buildings import excise
            from one_ifc import cut_one
            v,f,_=cut_one(key,toaxis(v),f,np.zeros(len(f),dtype=np.uint8),excise)
            v=togrid(v)
        m={**meta,'sheet':e['sheet'],'survey':e['source'],'model_bottom':float(e['min'][2]),'model_top':float(e['max'][2]),'source_class':'3D Map GLTF0'}
        if key in garden_road.IDS:
            tags,mi=np.unique(garden_road.base_tags(v,f),return_inverse=True)
            tags=tags.tolist();mi=mi.reshape(-1)
        elif key in queens_road.IDS:tags,mi=queens_road.shell_materials(v,f)
        else:tags,mi=labels(b,v,f,choose(b,baseline))
        world.put((b['name'] or 'Building')+' · '+key,'04 測繪 / '+e['sheet'],v,f,tags,mi,m)
        before=details.nf
        status=''
        if key in garden_road.IDS:
            garden_road.furnish_boc(details,b,v,f,meta);status='Garden Road'
        elif key in queens_road.IDS:
            bank=queens_road.furnish_hsbc(details,b,v,f,meta)
            assert bank is not None,'Check recorded frontispiece against the measured volume'
            print('HSBC',bank['extra_triangles'],bank['glass_areas_m2'],flush=True)
            (QA/'hsbc_v1.0.json').write_text(json.dumps(bank,default=lambda x:x.tolist()))
            status='Hongkong Bank'
        elif key not in SPECIAL:
            status=facades(details,b,g,cx,cy,meta,v,f,self.probes)
        if details.nf>before:
            self.stat['reclad']+=1;self.stat['finish_triangles']+=details.nf-before
            self.snapshot[b['id']]=[b['name'],int(details.nf-before),status]
        return True
    def report(self):
        for z in self.zip.values():z.close()
        print('ATLAS VERIFIED',dict(self.stat),'rejected',len(self.reject),dict(self.probes),flush=True)
        print('ATLAS SPECIAL',[(k,self.used.get(k)) for k in sorted(SPECIAL)],flush=True)
        print('ATLAS samples',self.reject[:5],list(self.snapshot.items())[:5],flush=True)
        if self.entries:
            assert len(self.src)==12 and len(self.used)>1300
            assert all(k in self.used for k in SPECIAL)
        obj=dict(credit='© Government of the Hong Kong Special Administrative Region and relevant organisations. Lands Department.',terms='https://portal.csdi.gov.hk/csdi-webpage/doc/TNC',sheets=self.src,counts=self.stat,stats=self.probes,columns=['BuildingCSUID','sheet','GLTF0','triangles','vertices','model_low_mPD','model_top_mPD','registered_base_mPD','registered_roof_mPD','XY_inside_fraction'],matches=list(self.used.values()),rejected=self.reject,repeated=self.repeated,artwork=self.snapshot)
        (QA/'geometry_register_v1.0.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))

def panel_bays(v,f,limit):
    """Map a wall into a vertical plane. Fit rectangles wholly to wall faces,
    never to the outline of a separate podium, a hip roof or a court."""
    raw=tri_normals(v,f);sc=np.linalg.norm(raw[:,:2],axis=1)
    h=np.ptp(v[f,2],axis=1)
    sel=(np.abs(raw[:,2])<sc*.006)&(sc>1.65)&(h>1.264)
    if not np.any(sel):return []
    planes=collections.defaultdict(list)
    q=v[f[sel]]
    dirs=raw[sel,:2]/sc[sel,None]
    centers=np.mean(q[:,:,:2],1)
    around=np.mean(v[:,:2],0)
    delta=centers-around
    # Keep original outward normal, even on recessed facades.
    for index,(nx,ny) in enumerate(dirs):
        dist=np.dot(delta[index],dirs[index])
        if dist<-.24:continue
        planes[round(nx*230),round(ny*230),round(dist*8)].append(index)
    rating=sc[sel]
    result=[]
    for ids in sorted(planes.values(),key=lambda idx:-np.sum(rating[idx]))[:limit*4]:
        idx=ids[int(np.argmax(rating[ids]))]
        normal=dirs[idx];tangent=np.array([-normal[1],normal[0]])
        tri=q[ids];xy=tri[:,:,:2];lam=(xy@normal)
        if np.ptp(lam)>.092:continue
        r=float(np.max(lam))+.012
        px=xy@tangent;pz=tri[:,:,2]
        if np.ptp(px)<3.1 or np.ptp(pz)<4.19:continue
        uv=np.stack((px,pz),axis=-1)
        try:
            flat=S.union_all(S.polygons(uv),grid_size=.008)
        except S.GEOSException:continue
        for area in sorted(parts(flat),key=lambda pp:-pp.area)[:6]:
            s,t,e,u=area.bounds
            if e-s<3.1 or u-t<4.17 or area.area<21:continue
            rectangles=[]
            if area.area/(e-s)/(u-t)>.997 and not area.interiors:
                rectangles.append((s,t,e,u))
            else:
                # Split on actual setback heights. Only use broad strips.
                z=np.unique(np.round(S.get_coordinates(area)[:,1],2))
                if len(z)>28:continue
                for a,b in zip(z[:-1],z[1:]):
                    if b-a<5.1:continue
                    strip=area.intersection(box(s-.05,a+.012,e+.05,b-.012))
                    for p in parts(strip):
                        aa,bb,cc,dd=p.bounds
                        if cc-aa>=4.1 and p.area/((cc-aa)*(dd-bb))>.998 and not p.interiors:
                            rectangles.append((aa,bb,cc,dd))
            for x0,z0,x1,z1 in rectangles:
                if x1-x0<3.1 or z1-z0<4.12:continue
                p0=tangent*(x0+.041)+normal*r
                length=x1-x0-.082
                def emit(x,d,z,q=p0,n=normal,s=tangent):
                    return (q[0]+x*s[0]+d*n[0],q[1]+x*s[1]+d*n[1],z)
                ctr=np.array(emit(.5*length,0,0))[:2]
                view=np.array([-25.,214.])-ctr
                rating1=.81+.318*np.dot(view,normal)/max(1.,np.linalg.norm(view))
                result.append(((z1-z0)*length*rating1,emit,length,float(z0+.047),float(z1-.06)))
    return sorted(result,key=lambda item:-item[0])[:limit]

def simple_bay(m,p,length,z0,z1,finish,depth,pitch):
    """Office spandrels in actual wall planes; no side skins across setbacks."""
    h=z1-z0
    if h<4.03:return
    lv=max(1,round(h/pitch))
    step=h/lv
    if length>4.:
        count=max(1,round(length/(3.35 if depth else 5.527)))
        for i in range(count+1):
            x=.106+(length-.212)*i/count
            w=.037 if i%4 else .069
            ce._strip(m,p,x-w,x+w,z0+.025,z1-.032,.082,finish)
            if depth and i%3==0:ce._fin(m,p,x,w*1.38,z0+.04,z1-.06,.117,finish)
    for i in range(lv):
        h=z0+i*step
        ce._strip(m,p,.058,length-.058,h+.028,h+min(step*.212,.779),.043,'AT_fascia')
        ce._strip(m,p,.061,length-.061,h+.082,h+.167,.05,finish)
        if i in (0,lv-1) and depth:ce._ledge(m,p,.081,length-.081,h+.152,.088,.135,'AT_bead')
    if depth and z0<8.2 and length>5.44:
        ce._base(m,p,length,z0+.011,z0+step-.03,'marine',0)
def facades(details,b,g,cx,cy,meta,v,f,stats):
    k=b['id'][:10];family=ce.NEAR.get(k) or ce.FAR.get(k)
    height=b['h']-b['b']
    if not family and (height<26.7 or g.area<114 or cy< -914 or abs(cx)>1021 or (not b['core'] and height<74)):return ''
    limit=5 if family and k in ce.NEAR else 4 if family else 3 if height>87 and b['core'] else 2
    faces=panel_bays(v,f,limit)
    if not faces:
        stats['complex_faces']+=1
        return ''
    m=details.mesh('Structural bays · '+(b.get('name') or k)+' · '+k,'06 幕牆 / Survey-fitted',**meta)
    step=height/max(1,int(b.get('f') or 0))
    if not 2.63<=step<=4.86:step=3.17 if family=='old' else 3.90
    far=not k in ce.NEAR or cy< -616
    for i,(_,p,L,z0,z1) in enumerate(faces):
        top=min(z1,b['h'])
        if top-z0<4.51:continue
        pitch=step
        if family in ('market','post') and L>9 and top-z0>11:
            ce._arcade(m,p,L,z0,top,family=='market')
        elif family=='forum' and L>9 and top-z0>10.2:
            ce._forum(m,p,L,z0,top)
        elif family and family not in ('market','post','forum','truss','diagrid') and top-z0>9.21 and L>3.6:
            start=z0
            if family in ce.GLASS and family!='old' and z0<10.30 and not far:
                ds=max(3.3,min(5.5,step*1.187))
                ce._base(m,p,L,start,start+ds,family,i)
                start+=ds
            n=max(1,round((top-start)/pitch))
            if family=='old' and not far and i<2:ce._aged(m,p,L,start,top,n,i+int(k[-2:]))
            else:ce._office(m,p,L,start,top,n,family,i,far or i>1,k)
        else:
            finish='AT_silver' if height>62 else 'AT_cornice'
            simple_bay(m,p,L,z0,top,finish,bool(b['core'] and (i==0 or height>98)),step)
        stats['in_plane']+=1
        if len(m.v)>48000:m.chunksubmit()
    m.done()
    return family or 'band'

class Foundation:
    """Inferred retaining faces where a surveyed slab meets sloping terrain.
    Protect measured split podiums and genuine open spans. No whole-block infill."""
    def __init__(self,rows):
        self.ids=[];self.stats=collections.Counter()
        self.low=np.array([r['b'] for r in rows]);self.top=np.array([r['h'] for r in rows])
        self.tree=S.STRtree([box(*self.bounds(r)) for r in rows])
        self.rows=rows
    def bounds(self,r):
        q=np.array([k[:2] for part in r['p'] for k in part[0]])
        return np.r_[q.min(0),q.max(0)] if q.size else (0.,0.,0.,0.)
    def support(self,world,b,g,cx,cy,lo,meta):
        if lo<4.04 or b['key'] or b['id'][:10] in BESPOKE|SPECIAL or g.area<6.7:return
        if cy>650 or cy>102 and abs(cx)<660 or (cy> -283 and abs(cx)<480):return
        if not (b['h']-b['b']>4.23 and abs(cx)<1830 and cy> -1780):return
        if lo-ground_estimate(cx,cy)>14:return
        idx=self.tree.query(g)
        # There may be a lower podium with a very different outline.
        below=idx[(self.low[idx]+.589<lo)&(self.top[idx]>lo-2.767)]
        if len(below):
            for i in below:
                r=self.rows[i]
                if r['id']==b['id']:continue
                for c in r['p']:
                    if len(c[0])<3:continue
                    if Polygon(c[0]).buffer(.14).intersection(g).area>g.area*.117:
                        self.stats['protected']+=1;return
        m=world.mesh('Retaining · '+b['id'],'03 基座 / Inferred retaining walls',**meta)
        for poly in parts(g):
            pts=np.asarray(poly.segmentize(5.1).exterior.coords)[:,:2]
            terrain=grd(pts)
            h=np.minimum(terrain-.305,lo-.014)
            if lo-min(h)<.57 or lo-min(h)>23.5:continue
            for j,(p,q) in enumerate(zip(pts,pts[1:])):
                if lo-min(h[j],h[j+1])<.226:continue
                m.quad((*p,h[j]),(*q,h[j+1]),(*q,lo),(*p,lo),'AT_plinth')
                self.stats['panels']+=1
        if m.v:self.ids.append(b['id'])
        m.done()
    def finish(self):
        print('PLINTH',len(self.ids),dict(self.stats),flush=True)
        (QA/'retaining_walls_v1.0.json').write_text(json.dumps(dict(inferred=self.ids,checks=self.stats)))
def ground_estimate(x,y):
    return float(grd([[x,y]])[0])
