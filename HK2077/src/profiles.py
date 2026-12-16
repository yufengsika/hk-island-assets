"""Orthographic scale verification using the published GLBs, without Blender or a viewer.
The buffers and node transforms are read at their delivered precision. Only the
fixed drawing view changes. Solid colours distinguish glazing and structure.
"""
from pathlib import Path
import hashlib,struct,json,math,sys
from math import sin,cos,pi
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import numpy as np
BASE=Path(__file__).resolve().parents[1]/'Assets'
OUT=BASE/'Views'
META=json.loads((BASE/'HK2077_Placement_v2.0.json').read_text())['assets']
INK='#122c31';DIM='#425f65';PAPER='#f6f3eb';RULE='#b7c3bb';RUST='#b3482b';SEA='#147a71'
W,H=2560,1820
@lru_cache(None)
def face(n,b):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',n,index=3)
def text(d,x,y,txt,n,c=INK,b=False,a='lm'):
    d.text((x,y),txt,font=face(n,b),fill=c,anchor=a)
def sheet(title,english,page):
    canvas=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(canvas)
    d.rectangle((73,58,93,132),fill=RUST)
    text(d,126,88,title,57,INK,True)
    text(d,940,100,english,26,DIM,True)
    text(d,2485,69,'逆 潮     /     H K   2 0 7 7     +     V 2 . '+('1' if page=='01' else '0'),26,INK,True,'rm')
    text(d,2485,121,'比例核查    /    '+page+'   —   02',24,DIM,True,'rm')
    d.line((72,163,2486,163),fill=INK,width=3)
    d.line((72,1709,2486,1709),fill=INK,width=3)
    text(d,72,1763,'按交付的 GLB 網格正投影。尺寸包含外伸構件，以模型為準。玻璃以實色標示，保留遮擋關係。',23,DIM)
    text(d,2487,1763,'模型尺寸   /   米                 M E T R E S',21,INK,True,'rm')
    return canvas,d

@lru_cache(None)
def profile(no):
    row=META[no-1]
    assert row['key'].startswith('%02d'%no)
    raw=(BASE/row['file']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==row['sha256']
    last=20+struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:last]);bin=memoryview(raw)[last+8:]
    def arr(idx):
        a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(bin,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],
                count=a['count']*(3 if a['type']=='VEC3' else 1),offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    heading={1:0.,3:pi,4:math.atan2(111.,89.),5:math.atan2(-500.,-505.),6:-pi/2,8:math.radians(-32)}.get(no)
    if heading is None:
        r=next(n['rotation'] for n in g['nodes'] if 'rotation' in n)
        heading=2*math.atan2(r[1],r[3])
    batches=[];paints=[]
    for n in g['nodes']:
        ps=g['meshes'][n['mesh']]['primitives']
        a=arr(ps[0]['attributes']['POSITION']).astype('f8')*n.get('scale',[1,1,1])
        _,y,_,w=n.get('rotation',[0,0,0,1])
        x=(1-2*y*y)*a[:,0]+(2*y*w)*a[:,2]+n['translation'][0]
        north=(2*y*w)*a[:,0]-(1-2*y*y)*a[:,2]-n['translation'][2]
        up=a[:,1]+n['translation'][1]
        co=cos(heading);si=sin(heading)
        v=np.column_stack((x*co+north*si,up,x*si-north*co))
        for p in ps:
            f=arr(p['indices'])
            b=v[f]
            batches.append(b)
            material=g['materials'][p['material']]
            m=material['pbrMetallicRoughness']
            col=np.array(m['baseColorFactor'])
            rgb=np.where(col[:3]>.0031308,1.055*col[:3]**(1/2.4)-.055,12.92*col[:3])
            if col[3]<.996:
                rgb=rgb*.395+np.array([.14,.295,.363])
            if max(material.get('emissiveFactor',[0]))>0:
                rgb=rgb*.667+.333*np.array(material['emissiveFactor'])
            normal=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
            normal/=np.linalg.norm(normal,axis=1)[:,None].clip(1.e-12)
            normal[normal[:,2]<0]*=-1.
            diffuse=.734+.277*np.maximum(0,normal@np.array([-.435,.596,.673]))
            shade=((rgb[None,:]*.904+.047)*diffuse[:,None])*255
            paints.append(np.round(shade.clip(0,255)).astype('u1'))
    t=np.concatenate(batches)
    assert len(t)==row['triangles']
    ext=t[:,:,:2].max(axis=(0,1))-t[:,:,:2].min(axis=(0,1))
    t[:,:,0]-=t[:,:,0].min()
    zmin=t[:,:,1].min()
    t[:,:,1]-=zmin
    print('PROFILE',row['key'],'m',np.round(ext,4),'minimum',round(zmin,4),'heading',round(math.degrees(heading),3),len(t),flush=True)
    return t,np.concatenate(paints),ext,zmin

def portrait(canvas,no,x,y,factor,limit=None):
    t,col,extent,low=profile(no)
    width=min(extent[0],limit) if limit else extent[0]
    sw=math.ceil(factor*width)+4;sh=math.ceil(factor*extent[1])+4
    assert 0<=x and x+sw<=W-22 and y-sh>157
    aa=3
    a=t.copy()
    a[:,:,0]=(a[:,:,0]*factor+1.75)*aa
    a[:,:,1]=(sh-2.-a[:,:,1]*factor)*aa
    w,h=sw*aa,sh*aa
    mn=np.maximum(0,np.floor(a[:,:,:2].min(1)).astype(int))
    mx=np.minimum((w,h),np.ceil(a[:,:,:2].max(1)).astype(int))
    span=np.maximum(0,mx-mn)
    area=span[:,0]*span[:,1]
    p=a[:,1]-a[:,0];q=a[:,2]-a[:,0]
    den=p[:,0]*q[:,1]-q[:,0]*p[:,1]
    ids=np.flatnonzero((area>0)&(np.abs(den)>.002))
    depth=np.full(w*h,-np.inf,dtype='f4');paint=np.zeros((w*h,4),'u1')
    # Exact per-pixel depth including overlapping panes, frames and bogies.
    accum=np.cumsum(area[ids]);start=0
    while start<len(ids):
        end=max(start+1,np.searchsorted(accum,accum[start]+220000,side='right'))
        take=ids[start:end];start=end
        hits=np.repeat(take,area[take])
        base=np.repeat(np.cumsum(area[take])-area[take],area[take])
        local=np.arange(len(hits))-base
        xx=mn[hits,0]+local%span[hits,0]
        yy=mn[hits,1]+local//span[hits,0]
        dx=xx+.5-a[hits,0,0];dy=yy+.5-a[hits,0,1]
        u=(dx*q[hits,1]-dy*q[hits,0])/den[hits]
        v=(p[hits,0]*dy-p[hits,1]*dx)/den[hits]
        valid=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<=1.000001)
        at=yy[valid]*w+xx[valid];f=hits[valid]
        z=(a[f,0,2]+u[valid]*p[f,2]+v[valid]*q[f,2]).astype('f4')
        np.maximum.at(depth,at,z)
        show=z>=depth[at]
        paint[at[show],:3]=col[f[show]]
        paint[at[show],3]=255
    view=Image.fromarray(paint.reshape(h,w,4)).resize((sw,sh),Image.Resampling.LANCZOS)
    assert view.getbbox() is not None
    canvas.paste(view,(int(x)-2,int(y)-sh+2),view)
    return extent


def ruler(d,x,y,scale,n,step,number):
    d.line((x,y,x+n*scale,y),fill=RULE,width=2)
    for i in range(0,n+1,step):
        u=x+i*scale;major=i%number==0
        d.line((u,y,u,y+(14 if major else 8)),fill=INK if major else DIM,width=2)
        if major:
            text(d,u,y+34,str(i),20,DIM,False,'mm')
    text(d,x+n*scale+36,y+10,'m',20,DIM,True)

def label(d,x,y,code,zh):
    text(d,x,y,code,28,RUST,True)
    text(d,x+83,y,zh,30,INK,True)

def length(d,x,y,extent):
    text(d,x,y,'全長   %.2f m      /      全高   %.2f m'%tuple(extent),26,DIM,True,'rm')

def save(canvas,slug):
    path=OUT/('HK2077_'+slug+('_v2.1.png' if slug=='Rail' else '_v2.0.png'))
    if path.exists():raise FileExistsError(path)
    canvas.save(path,compress_level=8)
    print('SAVED',path.name,canvas.size,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)

def rail():
    canvas,d=sheet('列車側立面','RAIL      /      ORTHOGRAPHIC   ELEVATIONS','01')
    for no,ys,title,nominal in [
        (1,372,'西九龍高架　／　09 線　　七節',125.906),
        (6,650,'皇后像廣場　／　B5 層　　六節',107.234)]:
        label(d,77,ys-146,'%02d'%no,title)
        ext=portrait(canvas,no,98,ys,18.4)
        assert abs(ext[0]-nominal)<.002
        length(d,2484,ys-146,ext)
        ruler(d,98,ys+14,18.4,120,5,20)
        end=98+ext[0]*18.4
        d.line((end,ys-84,end,ys+14),fill=RUST,width=2)
        d.line((98,ys+4,98+30*18.4,ys+4),fill=RUST,width=4)
    d.line((72,744,2486,744),fill=INK,width=2)
    # Keep the following caption below the preceding ruler and its numbers.
    prior=744
    for no,ys,ty,labeltext in [(1,1167,794,'09 線　／　月台側窗帶與車間連接'),(6,1624,1259,'B5 層　／　車門、貫通道與轉向架')]:
        assert ty-20>prior+10 and ty+20<ys-profile(no)[2][1]*76-14
        label(d,77,ty,'%02d'%no,labeltext)
        text(d,2485,ty,'左端 30 m 局部    /    紅線範圍',25,RUST,True,'rm')
        prior=ys+54
        portrait(canvas,no,98,ys,76,30.)
        ruler(d,98,ys+6,76,30,1,5)
    save(canvas,'Rail')

def fleet():
    canvas,d=sheet('交通工具等比例對照','FLEET      /      COMMON   SCALE','02')
    x,y,scale=93,993,50.
    _,_,ext,low=profile(8)
    assert low<0 and 34<ext[0]<38
    water=y+low*scale
    d.rectangle((73,water,1947,y+20),fill='#dae8e3')
    d.line((73,water,1947,water),fill=SEA,width=2)
    portrait(canvas,8,x,y,scale)
    x0=1992
    text(d,x0,275,'08    /    CENTRAL',26,RUST,True)
    text(d,x0,362,'七號碼頭',48,INK,True)
    text(d,x0,433,'雙頭渡輪',48,INK,True)
    d.line((x0,516,2485,516),fill=RULE,width=2)
    for yy,name,value in [(578,'全長',ext[0]),(661,'全高',ext[1]),(744,'水面以上',ext[1]+low),(827,'水面以下',-low)]:
        text(d,x0,yy,name,25,DIM,True)
        text(d,2484,yy,'%.2f m'%value,32,INK,True,'rm')
    text(d,x0,936,'綠線為模型參考水面',24,SEA,True)
    text(d,x0,986,'上下兩排採同一比例',24,DIM)
    ruler(d,x,1039,scale,35,1,5)
    d.line((72,1115,2486,1115),fill=INK,width=2)
    for no,x,title in [(7,85,'金鐘雙層巴士'),(2,789,'紅的士'),(3,1160,'空中的士'),(5,1744,'高空纜車'),(4,2200,'橫移轎廂')]:
        ext=portrait(canvas,no,x,1543,scale)
        d.line((x-4,1549,x+scale*ext[0]+4,1549),fill=RULE,width=2)
        text(d,x,1595,'%02d'%no,25,RUST,True)
        text(d,x+53,1595,title,26,INK,True)
        text(d,x,1652,'%.2f × %.2f m'%tuple(ext),23,DIM)
    text(d,86,1180,'側視長度 × 高度    /    包括車頂、吊架和起落架',24,DIM,True)
    save(canvas,'Fleet')

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    if 'fleet' not in sys.argv[1:]:rail()
    if 'rail' not in sys.argv[1:]:fleet()
