"""Geographic backdrop at true scale. Use public sources on the GitHub worker only."""
import numpy as np, json, io, gzip, time, hashlib, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, Request
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image
from pyproj import Transformer
import shapely as S
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'Sources'
TERRAIN=DB/'HK2077_Horizon_v2.0.npz'
CITY=DB/'HK2077_OuterBlocks_v2.0.json.gz'
X0,Y0=-3420,-2130
X1,Y1=3760,3500
DX,DY=834450.,816250.
HF='https://huggingface.co/datasets/milleleaf/hk-buildings'
S3='https://s3.amazonaws.com/elevation-tiles-prod/terrarium/'
def fetch(url,cap,timeout=29):
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':'HK2077-city-study/2.0'}),timeout=timeout) as f:
                a=f.read(cap+1)
                if len(a)>cap:raise ValueError('data too large')
                return a
        except Exception as error:
            if attempt==2:raise
            time.sleep(1.4*(attempt+1))
def cuts(a,b):
    def side(z,sign):
        return z+sign*np.r_[np.arange(0,1100,40),np.arange(1100,6800,84),np.arange(6800,18501,185)]
    return np.unique(np.r_[side(a,-1),np.linspace(a,b,int((b-a)/66)+1),side(b,1)])
def terrain():
    if TERRAIN.exists():return
    x=cuts(X0,X1);y=cuts(Y0,Y1)
    xx,yy=np.meshgrid(x,y)
    tr=Transformer.from_crs(2326,3857,always_xy=True)
    u,v=tr.transform(xx+DX,yy+DY)
    n=2**12;w=2*np.pi*6378137.
    u=(u/w+.5)*n;v=(.5-v/w)*n
    xL,xR=int(u.min()),int(u.max())
    yL,yR=int(v.min()),int(v.max())
    Z=np.zeros(((yR-yL+1)*256,(xR-xL+1)*256),np.float32);meta={}
    def tile(arg):
        i,j=arg
        name='12/%d/%d.png'%(i,j)
        a=fetch(S3+name,320000)
        src=Image.open(io.BytesIO(a))
        assert src.size==(256,256)
        data=np.asarray(src.convert('RGB'),np.float32)
        h=data[:,:,0]*256+data[:,:,1]+data[:,:,2]/256-32768
        return i,j,h,name,hashlib.sha256(a).hexdigest()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i,j,h,name,sha in pool.map(tile,[(i,j) for i in range(xL,xR+1) for j in range(yL,yR+1)]):
            c=(i-xL)*256;r=(j-yL)*256
            Z[r:r+256,c:c+256]=h;meta[name]=sha
    z=map_coordinates(gaussian_filter(np.maximum(Z,-3.5),.58),[(v-yL)*256-.5,(u-xL)*256-.5],order=1,mode='nearest')
    z=np.clip(z,-3.5,1080)
    # Blend into the measured inner plate. The near DTM is sampled only for the edge.
    dem=np.load(ROOT.parent/'Central/city/geo/elevation.npz')
    m=gaussian_filter(np.clip(dem['h'].astype(float),2.8,600),1.15)
    x0=float(np.asarray(dem['x']).ravel()[0]);y0=float(np.asarray(dem['y']).ravel()[0])
    h=map_coordinates(m,[(y0-yy)/5,(xx-x0)/5],order=1,mode='nearest')
    with gzip.open(ROOT.parent/'Central/city/geo/coast.json.gz','rt') as f:
        shape=S.union_all([S.Polygon(p[0],p[1:]).buffer(0) for _,p in json.load(f)])
    S.prepare(shape)
    mask=S.intersects_xy(shape,np.clip(xx,X0+.2,X1-.2),np.clip(yy,Y0+.2,Y1-.2))
    fade=np.clip(np.maximum.reduce([X0-xx,Y0-yy,xx-X1,yy-Y1])/195,0,1)
    h=np.where(yy>825,5,np.where(yy>-43,4.10,h))
    h=np.where(mask,h,-2.4)
    z=h*(1-fade)+z*fade
    assert np.isfinite(z).all() and z.max()>500.
    np.savez_compressed(TERRAIN,x=x,y=y,z=z.astype('f4'),tiles=json.dumps(meta,sort_keys=True))
    print('HORIZON',len(meta),'Terrarium tiles',z.shape,round(float(z.max()),2),TERRAIN.stat().st_size,flush=True)
def outer():
    if CITY.exists():return
    import pyarrow.parquet as pq
    from shapely.affinity import translate
    from shapely.ops import transform
    import mapbox_earcut
    listing=json.loads(fetch('https://huggingface.co/api/datasets/milleleaf/hk-buildings',4000000))
    revision=listing['sha']
    assert re.fullmatch('[0-9a-f]{40}',revision)
    files=[a['rfilename'] for a in listing['siblings'] if a['rfilename'].endswith('.parquet')]
    print('OUTER_SOURCE',revision,files[:3],flush=True)
    assert 1<=len(files)<=8
    data=[];origins={}
    polycrs=Transformer.from_crs(4326,2326,always_xy=True)
    for path in files:
        assert re.fullmatch(r'[a-zA-Z0-9._/\-]+',path) and '..' not in path
        raw=fetch(HF+'/resolve/'+revision+'/'+path,220_000_000,95)
        origins[path]=hashlib.sha256(raw).hexdigest()
        table=pq.read_table(io.BytesIO(raw),columns=['BuildingCSUID','BaseHeight','TopHeight','geometry'])
        geom=table['geometry'].to_numpy(zero_copy_only=False)
        low=table['BaseHeight'].to_numpy()
        top=table['TopHeight'].to_numpy()
        idx=np.flatnonzero(np.isfinite(top)&np.isfinite(low)&(top-low>21.))
        ids=table['BuildingCSUID'].to_pylist()
        polys=S.from_wkb(geom[idx],on_invalid='ignore')
        cent=S.centroid(polys)
        cx,cy=S.get_x(cent),S.get_y(cent)
        lonlat=np.nanmedian(cx)<180
        if lonlat:cx,cy=polycrs.transform(cx,cy)
        cx-=DX;cy-=DY
        radius=np.hypot(cx,cy-1180)
        outside=~((cx>=X0)&(cx<=X1)&(cy>=Y0)&(cy<=Y1))
        mask=outside&(radius<13300)&((top[idx]-low[idx])>(23+.007*np.maximum(0,radius-3400)))
        for i in np.flatnonzero(mask):
            j=idx[i];g=polys[i]
            if lonlat:g=transform(polycrs.transform,g)
            g=translate(g,xoff=-DX,yoff=-DY)
            if g.area<70 or not g.is_valid:continue
            for p in S.get_parts(g):
                if p.geom_type!='Polygon' or p.area<70:continue
                p=S.orient_polygons(p.simplify(1.6+radius[i]*.00042))
                xy=np.asarray(p.exterior.coords)[:-1,:2].round(2)
                if len(xy)<3:continue
                f=mapbox_earcut.triangulate_float64(xy,np.array([len(xy)],'u4'))
                data.append([ids[j],round(float(low[j]),2),round(float(top[j]),2),xy.tolist(),f.tolist()])
    assert len(data)>850
    payload=dict(source=HF,revision=revision,hashes=origins,records=data)
    CITY.write_bytes(gzip.compress(json.dumps(payload,separators=(',',':')).encode(),compresslevel=9,mtime=0))
    print('OUTER_BUILDINGS',len(data),CITY.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
    DB.mkdir(exist_ok=True)
    terrain()
    outer()
