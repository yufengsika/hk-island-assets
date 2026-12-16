"""Survey sheets drawn from the actual geodata, model mesh triangles and object transforms.
The plan and orthographic elevation keep a constant metric scale in both axes.
No photograph, camera perspective or height exaggeration enters these drawings.
"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
import json,struct,math,sys
from district import read_map

ROOT=Path(__file__).resolve().parents[1]
W,H=2432,1728
INK='#10292f'; MUTED='#385c63';LIGHT='#859692'
PAPER='#f5f2e9'; RULE='#b9c3be'; WHITE='#fefbf3'
RUST='#ac492e';AZURE='#176a87';JADE='#0a736a'
@lru_cache(None)
def font(n,b=False,roman=False):
    key='Bold' if b else 'Regular'
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+key+'.ttc',n,index=3)

def label(draw,xy,string,n,ink=INK,heavy=False,anchor='lm',bg=None):
    draw.text(xy,string,font=font(n,heavy),anchor=anchor,fill=ink,stroke_width=2 if bg else 0,stroke_fill=bg)
def sheet(title,sub,edition):
    sheet=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(sheet)
    d.rectangle((62,55,83,126),fill=RUST)
    label(d,(110,87),title,58,INK,True)
    label(d,(1180,101),sub,25,MUTED,False,'rm')
    label(d,(2363,68),'逆 潮     /     H K   2 0 7 7     +     V 2 . 0',27,INK,True,'rm')
    label(d,(2363,118),edition,21,MUTED,True,'rm')
    d.line([(62,157),(2366,157)],fill=INK,width=3)
    d.line([(62,1593),(2366,1593)],fill=INK,width=2)
    label(d,(62,1635),'坐標   HK1980   /   EPSG 2326             原點   E 834450   N 816250             高程   mPD',21,INK,True)
    label(d,(2366,1635),'香港特別行政區政府及有關機構  ·  © OpenStreetMap contributors  ·  ODbL 1.0',21,MUTED,False,'rm')
    label(d,(62,1680),'概念場景   /   2077 年的新增結構及交通為虛構設計。圖面反映模型，不能用作測量、施工或導航。',20,MUTED)
    label(d,(2366,1680),'V I C T O R I A    H A R B O U R      •      H O N G   K O N G',18,MUTED,True,'rm')
    return sheet,d

class Mesh:
    def __init__(self):
        q=ROOT/'Checks/HK2077_Districts_v2.0.glb'
        if not q.exists():q=ROOT/'Models'/q.name
        self.buf=q.read_bytes()
        magic,v,size,metadata,section=struct.unpack_from('<4sIIII',self.buf)
        assert magic==b'glTF' and v==2 and len(self.buf)==size and section==1313821514
        self.g=json.loads(self.buf[20:20+metadata]); self.start=28+metadata
        self.nodes=[n for n in self.g['nodes'] if 'mesh' in n]
        self.ext={}
    def access(self,index):
        a=self.g['accessors'][index]
        t={'VEC3':3,'SCALAR':1}[a['type']]
        view=self.g['bufferViews'][a['bufferView']]
        offset=self.start+a.get('byteOffset',0)+view.get('byteOffset',0)
        return np.frombuffer(self.buf,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],
                             count=t*a['count'],offset=offset).reshape((-1,3))
    def each(self,plan):
        for node in self.nodes:
            key=node['name']
            # Shared individual trees and vehicle subassemblies aren't part of the building profile.
            if 'rotation' in node or not key.startswith(('WK.','HK.','VH.')):continue
            if not plan and not key.startswith('WK.'):continue
            m=self.g['meshes'][node['mesh']]
            parts=m['primitives']
            pt=self.access(parts[0]['attributes']['POSITION'])
            pt=(pt+np.array(node['translation'],dtype=np.float32))[:,[0,2,1]]; pt[:,1]*=-1
            zmax=pt[:,2].max()
            self.ext[key]=float(zmax)
            if plan:
                if key.startswith('WK.01.Ground.') or 'Ground' in key or key.startswith(('VH.10.Channel.Shoal','VH.10.Bed.')) or 'Seabed' in key:continue
                if key.startswith('WK.01.ICC.'):continue
                if key.startswith(('WK.01','WK.03')) and zmax<160:continue
            else:
                if pt[:,1].min()<1710 or pt[:,1].max()>3110:continue
                if key.startswith('WK.01.Ground.') and zmax<25:continue
            # Per-material geometry shares one position accessor within each object.
            assert len({p['attributes']['POSITION'] for p in parts})==1
            yield key,pt,parts
    def raster(self,canvas,xy,plan=True):
        draw=ImageDraw.Draw(canvas)
        items=[];tr=0
        for k,xyz,parts in self.each(plan):
            axial=xyz[:,2] if plan else -xyz[:,1]
            items.append((float(axial.mean()),k,xyz,parts))
        for _,key,xyz,parts in sorted(items,key=lambda r:r[0]):
            pts=np.asarray([xy(xyz[:,0],xyz[:,1 if plan else 2])]).reshape(2,-1).T
            if plan:
                tone='#f8c58a' if key.startswith('WK.') else '#57e1c0' if key.startswith('HK.') else '#7bc4e3'
                if key.startswith('WK.01.Deck'):tone='#b9704c'
                if key.startswith('VH.10'):tone='#8ac7de'
            else:
                tone='#386372'
                if key.startswith('WK.01.ICC.'):tone=RUST
                if key.startswith(('WK.01.Deck.','WK.01.Plaza','WK.01.CBD.')):tone='#49837a'
                if key.startswith('WK.02.'):tone='#52747b'
                if key.startswith('WK.03.'):tone='#275261'
            for p in parts:
                mat=self.g['materials'][p['material']]['name'].lower()
                tris=pts[self.access(p['indices'])]
                vec=tris[:,1:,:]-tris[:,:1,:]
                area=np.abs(vec[:,0,0]*vec[:,1,1]-vec[:,0,1]*vec[:,1,0])
                # Drop subpixel triangles only for this plotted projection.
                tris=tris[area>(.103 if plan else .42)]
                if not len(tris):continue
                c=tone
                if not plan:
                    if any(t in mat for t in ('titan','steel','anod','cable','rail','baffle','frame','rivet','alloy','spand')):c=INK if not key.startswith('WK.01.ICC.') else '#753627'
                    elif any(t in mat for t in ('neon','cream','warm','baylit','hotel','bronze','amber','lobby','led')):c='#e89d56'
                    elif any(t in mat for t in ('blind','haze','silver','spandrel','pearl','sky')):c='#76959c' if not key.startswith('WK.01.ICC.') else '#d89164'
                tr+=len(tris)
                for poly in tris.round().astype('int32').reshape(-1,6).tolist():draw.polygon(poly,fill=c)
        print('CHART',len(items),'source parts',tr,'visible-scale triangles',flush=True)
    def high(self,prefix):return max(z for k,z in self.ext.items() if k.startswith(prefix))

def plan(mesh,obj):
    from harbour import _axis
    sheet0,d=sheet('維港城市總圖','01     /     DISTRICT PLAN','01    —    10 個場景位置')
    sf=2
    offset=(62,194)
    w,h=1424,1364
    scale=.34
    def local(x,y):
        return ((x+1810.)*scale*sf,(2960.-y)*scale*sf)
    def xy(x,y):return (offset[0]+local(x,y)[0]/sf,offset[1]+local(x,y)[1]/sf)
    chart=Image.new('RGB',(sf*w,sf*h),'#102b38')
    c=ImageDraw.Draw(chart)
    def line(points,m,t):
        a=[local(u,v) for u,v,*_ in points]
        if len(a)>1:c.line(a,fill=m,width=t,joint='curve')
    def poly(rings,base,void):
        for j,r in enumerate(rings):
            if len(r)>2:c.polygon([local(x,y) for x,y,*_ in r],fill=void if j else base)
    for zone,(rings,index) in obj['plates']:poly(rings,'#264349','#102b38')
    for rings,index in obj['roadmesh']:poly(rings,'#38595b','#264349')
    for r in obj['roads']:line(r,'#547274',1)
    for r in obj['edges']:line(r,'#8baba4',3)
    for k,ty,uid,title,b,t,x,y,parts,grade in sorted(obj['sites'],key=lambda e:e[5]):
        hue='#456668' if t<45 else '#597878' if t<105 else '#678689' if t<180 else '#7b9796'
        if k:hue='#93a9a0'
        for p,indices in parts:poly(p,hue,'#243d40')
    for x in range(-1500,2400,500):
        for y in range(-1000,3000,500):
            a,b=local(x,y);c.line((a-6,b,a+6,b),'#719091',2);c.line((a,b-6,a,b+6),'#719091',2)
    mesh.raster(chart,local)
    for i in range(0,2058,41):line([_axis(u)[0] for u in range(i,min(i+28,2061),3)],'#c2edf7',3)
    sheet0.paste(chart.resize((w,h),Image.Resampling.LANCZOS),offset)
    # A circular tag sits away from each physical point. The dot marks its true position.
    data=[
        ('西九龍','空中商業區','斜拉索支承的商業街與 09 線月台',(453,2332),(802,2750)),
        ('柯士甸','地面街谷','穿過塔腳的巴士線、紅的士與市場',(720,1961),(1030,1750)),
        ('西九海旁','空中的士港','高空停機坪、登機廊與載客艙',(-123,2090),(-541,2310)),
        ('中環','交易廣場至國金二期','三層換乘連廊、橫移轎廂與空中茶座',(-58,-58),(-458,29)),
        ('中環至半山','高空纜車','兩座塔樓承接高差 96 米的雙向纜線',(-477,-505),(-1015,-539)),
        ('皇后像廣場','下沉車站','四個步行標高連到地下月台與列車',(33,-429.5),(224,-775)),
        ('金鐘','高架轉乘層','金鐘道上方的車站、升降井與街角前地',(526,-655),(936,-756)),
        ('中環','七號碼頭','保留渡輪層，售票、閘口與登船橋相連',(203.67,215.22),(656,415)),
        ('西區海面','浮式街市','兩道登岸橋接駁魚市、餐廳與波能陣列',(-1220,780),(-1517,1147)),
        ('維港水下','海底鐵路','沉管、透明觀察段與海床檢修平台',(290,1500),(677,1158))]
    palette=('#ffbf80','#75e3c1','#8dd3ef')
    for i,row in enumerate(data):
        loc,name,sub,point,tag=row
        n='%02d'%(i+1);m=0 if i<3 else 1 if i<7 else 2
        a,b=xy(*point);u,v=xy(*tag)
        r=27
        fill=palette[m]
        d.line([(a,b),(u,v)],fill=INK,width=6);d.line([(a,b),(u,v)],fill=fill,width=2)
        d.ellipse((a-5,b-5,a+5,b+5),fill=fill,outline=INK,width=2)
        d.ellipse((u-r,v-r,u+r,v+r),fill=fill,outline=INK,width=2)
        label(d,(u,v-1),n,24,INK,True,'mm')
    for x,y,title in [(-1420,1668,'西 九 龍'),(1370,1065,'尖 沙 咀'),(-924,380,'上 環'),(1169,-159,'港 島 北 岸'),(-383,990,'維 多 利 亞 港')]:
        label(d,xy(x,y),title,25,'#dcf1e7',True,'mm',INK)
    # Compass and scale share the exact pixel-to-metre conversion used above.
    mx,my=(130,284)
    d.polygon([(mx,my-26),(mx+12,my+20),(mx,my+12),(mx-12,my+20)],fill=WHITE)
    label(d,(mx,my-47),'N',23,WHITE,True,'mm')
    bx,by=1097,1511
    d.rectangle((bx-23,by-55,bx+368,by+30),fill='#102b38')
    for j in range(4):
        d.rectangle((bx+85*j,by,bx+85*(j+1),by+8),fill=WHITE if j%2==0 else '#5ba29a')
    for dx,t in [(0,'0'),(170,'500'),(340,'1 km')]:label(d,(bx+dx,by-24),t,20,WHITE,False,'mm')
    x=1543
    label(d,(x,219),'從地面到千米高空',37,INK,True)
    label(d,(x,282),'數字旁的圓點為場景定位，虛線為海底鐵路軸線。',23,MUTED)
    for i,(loc,name,sub,point,tag) in enumerate(data):
        y=370+i*116+(27 if i>=3 else 0)+(27 if i>=7 else 0)
        m=0 if i<3 else 1 if i<7 else 2
        color=(RUST,JADE,AZURE)[m]
        d.line((x,y-41,2368,y-41),fill=color if i in (0,3,7) else RULE,width=3 if i in (0,3,7) else 1)
        label(d,(x,y+1),'%02d'%(i+1),31,color,True)
        label(d,(x+78,y),name,29,INK,True)
        label(d,(2367,y),loc,24,color,True,'rm')
        label(d,(x+78,y+46),sub,22,MUTED)
    return sheet0

def elevation(mesh):
    sheet0,d=sheet('西九龍南立面','02     /     ORTHOGRAPHIC ELEVATION','02    —    南望北    /    垂直比例 1 ∶ 1')
    sf=2
    left,top=156,197; w,h=1713,1288
    factor=1.126
    x0=-280.
    limit=1112.
    def uv(x,z):return ((x-x0)*factor*sf,(limit-z)*factor*sf)
    def xy(x,z):return (left+(x-x0)*factor,top+(limit-z)*factor)
    drawing=Image.new('RGB',(sf*w,sf*h),PAPER)
    dd=ImageDraw.Draw(drawing)
    for h0 in range(0,1001,100):
        a,b=uv(x0,h0);dd.line((0,b,w*sf,b),fill='#c7d1c9' if not h0%200 else '#a3b6b1',width=2)
        label(d,(135,xy(0,h0)[1]),str(h0),20,MUTED,False,'rm')
    for u in range(-200,1250,200):
        px,_=uv(u,0);dd.line((px,uv(0,1000)[1],px,uv(0,0)[1]),fill='#d6ded5',width=1)
    mesh.raster(drawing,uv,False)
    def datum(pt1,pt2):
        dd.line([uv(*pt1),uv(*pt2)],fill=RUST,width=sf*2)
    datum((-280,328.50),(1233,328.50))
    sheet0.paste(drawing.resize((w,h),Image.Resampling.LANCZOS),(left,top))
    label(d,(135,254),'mPD',19,INK,True,'rm')
    z0=xy(0,0)[1]
    d.line((left,z0,left+w,z0),fill=INK,width=3)
    for x in range(-200,1250,200):
        xx,yy=xy(x,0)
        d.line((xx,yy,xx,yy+11),fill=INK,width=2)
        label(d,(xx,yy+36),str(x),19,MUTED,False,'mm')
    label(d,(left,1542),'X  /  向東距原點（米）',20,MUTED)
    label(d,(left+w,1542),'從維港向北作平行投影。前後重疊的塔樓保留原坐標。',22,INK,False,'rm')
    tags=[('WK.01.A.NorthSpine','A',440,'主承重塔'),('WK.01.C.EastVault','C',930,'東側塔'),
          ('WK.01.E.StationBlade','E',453,'車站塔'),('WK.03.B.AirGateway','B',-32,'空港塔'),
          ('WK.01.ICC.','ICC',102.3,'環球貿易廣場')]
    for i,(prefix,mark,x,title) in enumerate(tags):
        z=mesh.high(prefix)
        color=RUST if mark=='ICC' else INK
        point=xy(x,z);p=point[0]+(132 if mark=='E' else 0);q=point[1]-66
        d.line((point[0],point[1]-3,p,q+14),fill=color,width=2)
        label(d,(p,q),mark+'   '+('%.1f'%z),23,color,True,'mm',PAPER)
    x=1925
    label(d,(x,230),'同一把尺',37,INK,True)
    label(d,(x,297),'塔頂取自各組網格的最高點，',22,MUTED)
    label(d,(x,333),'包括屋頂設備及標誌燈。',22,MUTED)
    for i,(prefix,mark,e,title) in enumerate(tags):
        z=mesh.high(prefix);yy=393+i*154
        c=RUST if mark=='ICC' else INK
        d.line((x,yy,2365,yy),fill=RULE,width=2)
        label(d,(x,yy+38),mark+'     '+title,25,c,True)
        label(d,(x,yy+97),'%.1f'%z,39,c,True)
        label(d,(2364,yy+101),'mPD',22,MUTED,False,'rm')
    for i,(t,z) in enumerate([('09 線車廂地板',331.135),('商業街室外鋪面',328.5),('主平台桁架下層',298.)]):
        y=1182+i*98
        d.line((x,y,2366,y),fill=RULE,width=2)
        label(d,(x,y+42),t,24,MUTED,True)
        label(d,(2364,y+42),'%.2f'%z,26,RUST,True,'rm')
    label(d,(x,1517),'紅線   +328.50 mPD',22,RUST,True)
    return sheet0

def build(out):
    out.mkdir(exist_ok=True,parents=True)
    mesh=Mesh()
    for key,figure in [('Plan',plan(mesh,read_map())),('Elevation',elevation(mesh))]:
        path=out/('HK2077_'+key+'_v2.0.png')
        figure.save(path,compress_level=8)
        print('CHART',key,path.stat().st_size,flush=True)
    print('CHART extents',{p:mesh.high(p) for p in ('WK.01.A.','WK.03.B.','WK.01.C.','WK.01.D.','WK.01.E.','WK.01.ICC.')},flush=True)
if __name__=='__main__':
    build(ROOT/'Studies'/sys.argv[1])
