"""逆潮 / NICHAO  —  Central traffic library, metres, +X forward, +Z up.
Run with Python + bpy 5.2.1, Pillow, fontTools. Offline. No rendering or remote I/O.
Each prototype owns its own Blender scene and a single importable collection.
Immutable glyphs are converted to geometry. Sources: see SOURCES.md.
"""
from pathlib import Path
import math, os, json, sys, time, hashlib, random
from math import pi, tau, cos, sin, atan2, acos, asin, sqrt, exp, radians
from functools import lru_cache
import bpy,bmesh
from mathutils import Vector as V,Matrix as M,Euler,geometry
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

ROOT=Path(__file__).resolve().parent
TYPEFILE=next((p for p in (ROOT/'NotoSansCJKhk-Bold.otf',ROOT/'ref/NotoSansCJKhk-Bold.otf',ROOT/'../../nichao-cab/ref/NotoSansCJKhk-Bold.otf',ROOT/'../ref/NotoSansCJKhk-Bold.otf') if p.is_file()),None)
START=time.time()
rng=random.Random(722)
SCALE=1.0
assert TYPEFILE, 'Need NotoSansCJKhk-Bold.otf in the source or ref folder'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
print('BLENDER',bpy.app.version_string,'｜ Prototype modeling only',flush=True)

# Linear-space materials. Noise is evaluated with metre-scale object coordinates;
# object transforms and unapplied unit scale left intact for predictable detail.
def srgb(c):
    c=bytes.fromhex(c)
    return tuple((x/3294.6 if x<10.31 else ((x/255+.055)/1.055)**2.4) for x in c)+(1.,)

def surface(name,c,rough=.34,metal=.0,coat=0,light=0,glass=0,grain=0,dist=0.0,wear=0.0):
    m=bpy.data.materials.new('TR · '+name);m.use_nodes=True
    m.diffuse_color=col=srgb(c);m.metallic=metal;m.roughness=rough
    nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');s=bs.inputs
    for a,v in [('Base Color',col),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',max(.075,rough*.57))]:s[a].default_value=v
    if light:
        s['Emission Color'].default_value=col;s['Emission Strength'].default_value=light
    if glass:
        # Transparent BSDF transmits to the cabin even with a low ray depth.
        s['IOR'].default_value=1.5
        f=nt.nodes.new('ShaderNodeFresnel');f.location=(-360,520);f.inputs[0].default_value=1.50
        a=nt.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.location=(-110,520)
        a.inputs[1].default_value=glass;a.inputs[2].default_value=1-glass
        nt.links.new(f.outputs[0],a.inputs[0])
        tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.location=(100,470)
        tr.inputs[0].default_value=(.82,.905,.94,1)
        mx=nt.nodes.new('ShaderNodeMixShader');mx.location=(340,320)
        nt.links.new(a.outputs[0],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(bs.outputs[0],mx.inputs[2])
        o=nt.nodes.get('Material Output');o.location=(640,200);nt.links.new(mx.outputs[0],o.inputs[0])
        m.surface_render_method='DITHERED';m.show_transparent_back=False
        m.diffuse_color=(*col[:3],1-glass*.72)
    if grain>0:
        t=nt.nodes.new('ShaderNodeTexCoord');t.location=(-1020,40)
        no=nt.nodes.new('ShaderNodeTexNoise');no.location=(-770,40)
        no.inputs['Scale'].default_value=grain;no.inputs['Detail'].default_value=2.5;no.inputs['Roughness'].default_value=.64
        nt.links.new(t.outputs['Object'],no.inputs['Vector'])
        if dist:
            b=nt.nodes.new('ShaderNodeBump');b.location=(-230,-420)
            b.inputs['Strength'].default_value=.34;b.inputs['Distance'].default_value=dist
            nt.links.new(no.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],s['Normal'])
        if wear:
            r=nt.nodes.new('ShaderNodeValToRGB');r.location=(-480,220)
            e=r.color_ramp.elements;e[0].position=.23;e[1].position=.74
            e[0].color=tuple(x*(1-wear) for x in col[:3])+(1,);e[1].color=col
            nt.links.new(no.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],s['Base Color'])
        b=nt.nodes.new('ShaderNodeMath');b.operation='MULTIPLY_ADD';b.location=(-240,-160)
        b.inputs[1].default_value=.14;b.inputs[2].default_value=rough-.067
        nt.links.new(no.outputs[0],b.inputs[0]);nt.links.new(b.outputs[0],s['Roughness'])
    return m

MT={}
def init_materials():
    global MT
    # sRGB base, roughness, metallic, coat, luminous, transparent, grain / m, bump m, wear
    pal={
    'Ochre':('f6bf27',.26,.14,.61,0,0,166,.000025,.055),
    'Sun':('ffd14d',.24,.18,.58),'GoldSeam':('b8851e',.38,.22,.25),
    'Harbour':('134a84',.23,.23,.54),'Indigo':('102e51',.31,.26,.40),
    'Vermilion':('bd3225',.21,.19,.65),'Offwhite':('e4e6e1',.215,.22,.65,0,0,170,.000021,.045),
    'Alabaster':('f4f3e9',.2,.2,.56),'DustPearl':('afb4b0',.37,.21,.26),
    'GreySeal':('52595a',.46,.06,0,0,0,184,.00018,.19),
    'Rubber':('222426',.66,.03,0,0,0,335,.00025,.23),
    'Tyre':('323436',.62,.04,0,0,0,450,.00026,.19),
    'Joint':('14191b',.46,.05),'Night':('091013',.65,.04),'Cowl':('14212a',.21,.4,.32),
    'Lacquer':('1f282b',.28,.19,.38,0,0,104,.000061,.12),
    'Gunmetal':('4d5658',.32,.62,.15,0,0,195,.00013,.17),
    'Rim':('b9c2c6',.27,.64,.10,0,0,180,.00006,.13),
    'Chrome':('d6dadb',.145,.91,.12),'Mirror':('d6dcdd',.052,.96,.40),
    'Silver':('b1b9ba',.31,.68,.18,0,0,107,.000078,.13),
    'Steel':('869398',.395,.67,.08,0,0,98,.00019,.23),
    'Galvanised':('9fa8a3',.41,.66,0,0,0,113,.00029,.33),
    'Post':('95a09c',.39,.54,.14,0,0,80,.00023,.27),
    'Iron':('494845',.52,.59,0,0,0,193,.00073,.44),
    'Oxide':('6b4d36',.67,.42,0,0,0,121,.00067,.5),
    'WetIron':('635f57',.28,.73,.39,0,0,274,.00022,.32),
    'Cement':('888783',.79,0,0,0,0,141,.00135,.38),
    'MarineGlass':('254855',.093,.48,.41,0,.58),'DriverGlass':('455f68',.093,.43,.52,0,.77),
    'PrivacyGlass':('1f3c48',.104,.45,.57,0,.34),'Lens':('b9e0ed',.108,.11,.58,0,.81),
    'LampRed':('fa351e',.18,.13,.47,2.65),'DarkRed':('93211d',.2,.19,.65),
    'LampAmber':('ffac30',.19,.1,.6,1.04),'Amber':('ed8628',.19,.18,.63),
    'LampWhite':('fff5cf',.17,.18,.49,2.28),'RoadLED':('ffecc3',.21,.11,.23,3.95),
    'Opal':('d0d6d2',.21,.2,.37,.3),'Display':('ffb134',.26,.015,.19,3.22),
    'Pixel':('393934',.36,.24,.19),
    'Buff':('dfbd5f',.24,.08,.48),'PlateWhite':('eeebe0',.28,.22,.32),'PlateGold':('f8bd29',.25,.2,.36),
    'Cushion':('304259',.72,0,0,0,0,269,.00034,.28),'CushionTeal':('1e5765',.68,0,0,0,0,290,.00025,.2),
    'Top':('426374',.65,0,0,0,0,314,.00025,.21),'Back':('385166',.42,.09),
    'Handrail':('e7b431',.34,.19,.24),'Carpet':('43515b',.82,0,0,0,0,204,.00023,.42),
    'Interior':('cec7b2',.42,.1,.09),'ClothGrey':('5d6367',.79,0,0,0,0,253,.00029,.19),
    'PaintWhite':('e9e8dc',.51,.04,.03,0,0,133,.0009,.41),
    'PaintYellow':('f4c83d',.49,.05,.06,0,0,123,.00085,.37),
    'SignBlue':('125191',.38,.16,.19,0,0,339,.000066,.11),
    'SignRed':('cb241d',.33,.09,.25,0,0,317,.000068,.12),
    'SignWhite':('f9f9ed',.34,.17,.19,.095,0,323,.00006,.12),
    'TL Black':('242b2d',.4,.22,.1,0,0,136,.00017,.15),
    'TL · stop':('ff2014',.23,.15,.4,5.0),
    'TL · wait':('ffab11',.25,.09,.42,0),
    'TL · go':('11e9a0',.25,.09,.42,0),
    'Ped · stop':('fa230e',.27,.07,.32,0),
    'Ped · walk':('21ffac',.23,.18,.35,4.0),
    'DotOff':('363636',.35,.36,.32),'Button':('eeb52f',.28,.16,.3),
    }
    # Dormant pixels painted dark with saturated emission colours ready to key.
    for a,b in pal.items():
        if a in ('TL · wait','TL · go','Ped · stop'):
            MT[a]=surface(a,'212628',.26,.21,.42)
            MT[a].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=srgb(b[0])
        else:MT[a]=surface(a,*b)
init_materials()

SCENES={}
def proto(tag,title,axis='-X',metadata=None):
    global C,SC
    name='TR_'+tag
    SC=bpy.data.scenes.new('TR '+tag) if SCENES else bpy.context.scene
    SC.name='TR '+tag
    SC.unit_settings.system='METRIC';SC.unit_settings.scale_length=1;SC.render.fps=24
    SC.view_settings.view_transform='AgX'
    C=bpy.data.collections.new(name);SC.collection.children.link(C)
    C['Orientation']=axis;C['Category']='逆潮 • 中環交通';C['Description']=title
    C['Origin']='Centre of base, z=0. Unit 1 metre.'
    meta=metadata or {}
    for k,v in meta.items():C[k]=v
    try:C.asset_mark();C.asset_data.description=title+' · '+axis
    except:pass
    SCENES[name]=(SC,C)
    print(name,title,flush=True)
def link(obj):
    C.objects.link(obj)
    return obj


def lin(a,b,N):
    return [a+(b-a)*i/N for i in range(N+1)]
def rr(w,h,r,n=5):
    a,b=w/2,h/2
    if r<1e-7:return [(a,b),(-a,b),(-a,-b),(a,-b)]
    r=min(a*.999,b*.999,r);out=[]
    for i,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for t in lin(i*pi/2,(i+1)*pi/2,n):out.append((x*(a-r)+r*cos(t),y*(b-r)+r*sin(t)))
    return out
def stretch(a,axis,v):
    q=list(a);q.insert(axis,v);return tuple(q)
def vxy(p):return p[0],p[1]
def rotate2(loop,phi):return [(x*cos(phi)-y*sin(phi),x*sin(phi)+y*cos(phi)) for x,y in loop]
def rel(loop,a,b):return [(x+a,y+b) for x,y in loop]
def basis(n):
    n=V(n).normalized();u=n.orthogonal().normalized();v=n.cross(u)
    return u,v
def orient(n):
    n=V(n).normalized()
    u=V((0,0,1)).cross(n)
    if u.length<1e-5:u=V((0,-1,0))
    u.normalize();v=n.cross(u)
    return u,v

class G:
    """Labelled editable mesh layers. All coordinates local to collection."""
    def __init__(self,name):
        self.name=name;self.v=[];self.f=[];self.m=[];self.s=[]
    def add(self,VV,FF,k,smooth=False):
        of=len(self.v);self.v.extend(VV)
        for i,face in enumerate(FF):
            self.f.append(tuple(q+of for q in face));self.m.append(k if isinstance(k,str) else k[i])
            self.s.append(smooth if isinstance(smooth,bool) else smooth[i])
    def strips(self,rows,k,wrap=True,caps=True,smooth=True,close=False):
        w=len(rows[0]);f=[];ss=[]
        for j in range(len(rows)-int(not close)):
            for i in range(w-int(not wrap)):
                o,p=j*w,(j+1)%len(rows)*w
                a=(i+1)%w;f.append((o+i,o+a,p+a,p+i));ss.append(smooth)
        if not close and caps:
            f.extend([tuple(range(w-1,-1,-1)),tuple(range((len(rows)-1)*w,len(rows)*w))]);ss+=[False,False]
        self.add([v for row in rows for v in row],f,k,ss)
    def poly(self,loop,k,thick,axis=2,offset=0):
        self.strips([[stretch(a,axis,offset+d) for a in loop] for d in (-thick*.5,thick*.5)],k,True,True,False)
    def rect(self,p,d,k,r=0,axis=2,n=5,rot=None):
        dim=list(d);depth=dim.pop(axis)
        if rot is None:
            o=list(p);z=o.pop(axis)
            self.poly(rel(rr(*dim,r,n),*o),k,depth,axis,z)
        else:
            mx=rot if isinstance(rot,M) else Euler(rot).to_matrix();o=V(p)
            self.strips([[tuple(o+mx@V(stretch(t,axis,v))) for t in rr(*dim,r,n)] for v in [-depth*.5,depth*.5]],k,True,True,False)
    def truss(self,a,b,w,h,k):
        ab=V(b)-V(a)
        if ab.length>1e-5:self.rect((V(a)+V(b))*.5,(ab.length,w,h),k,rot=ab.to_track_quat('X','Z').to_matrix())
    def rod(self,a,b,r,k,N=16,r2=None,phase=0):
        a,b=V(a),V(b);u,v=basis(b-a)
        cc=[u*cos(tau*i/N+phase)+v*sin(tau*i/N+phase) for i in range(N)]
        self.strips([[tuple(p+q*z) for q in cc] for p,z in [(a,r),(b,r2 if r2 else r)]],k,True,True,N>8)
    def cyl(self,p,r,h,k,axis=2,N=18,r2=None):
        a,b=list(p),list(p);a[axis]-=h/2;b[axis]+=h/2;self.rod(a,b,r,k,N,r2)
    def path(self,points,r,k,N=10,loop=False):
        pp=[V(p) for p in points];rows=[];u=None
        for i,p in enumerate(pp):
            n=(pp[(i+1)%len(pp) if loop else min(i+1,len(pp)-1)]-pp[i-1 if loop else max(0,i-1)]).normalized()
            if u is None:u=n.orthogonal().normalized()
            v=n.cross(u).normalized();u=v.cross(n).normalized()
            rows.append([tuple(p+(u*cos(tau*j/N)+v*sin(tau*j/N))*r) for j in range(N)])
        self.strips(rows,k,True,not loop,True,loop)
    def lathe(self,p,axis,profile,k,N=32,cycle=False,smooth=True):
        p=V(p);a=V(axis).normalized();u,v=basis(a)
        cc=[u*cos(tau*i/N)+v*sin(tau*i/N) for i in range(N)]
        self.strips([[tuple(p+a*t+q*r) for q in cc] for t,r in profile],k,True,not cycle,smooth,cycle)
    def torus(self,p,axis,rad,minor,k,N=32,m=8):
        self.lathe(p,axis,[(minor*sin(i*tau/m),rad+minor*cos(i*tau/m)) for i in range(m)],k,N,True)
    def nut(self,p,normal,r=0.009,nut='Silver',washer='Steel'):
        p=V(p);n=V(normal)
        self.rod(p,p+n*r*.26,r*1.53,washer,14)
        self.rod(p+n*r*.21,p+n*r*.91,r,nut,6)
        self.rod(p+n*r*.85,p+n*r, r*.5,washer,10)
    def write(self,bevel=0,pivot=(0.,0.,0.),recalc=True,segments=2):
        if not self.v:return
        me=bpy.data.meshes.new(self.name+' · editable')
        vls=(np.array(self.v,dtype=np.float32)-np.asarray(pivot,dtype=np.float32))
        me.from_pydata(vls.tolist(),[],self.f)
        colors=list(dict.fromkeys(self.m));table={k:i for i,k in enumerate(colors)}
        for k in colors:me.materials.append(MT[k])
        me.polygons.foreach_set('material_index',[table[k] for k in self.m]);me.polygons.foreach_set('use_smooth',self.s)
        if me.validate(verbose=False):print('mesh validated',self.name)
        me.update()
        if recalc:
            bm=bmesh.new();bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces));bm.to_mesh(me);bm.free()
        # Editable metre mapping. Curves and bevels stay live.
        me.update()
        uv=me.uv_layers.new(name='m · local box')
        L=len(me.loops);F=len(me.polygons)
        idx=np.empty(L,dtype='i');me.loops.foreach_get('vertex_index',idx)
        nrm=np.empty(F*3,dtype='f');me.polygons.foreach_get('normal',nrm)
        ln=np.empty(F,dtype='i');me.polygons.foreach_get('loop_total',ln)
        dom=np.repeat(np.abs(nrm.reshape(-1,3)).argmax(1),ln)
        uvco=np.column_stack([vls[idx,np.choose(dom,[1,0,0])],vls[idx,np.choose(dom,[2,2,1])]])
        uv.data.foreach_set('uv',uvco.ravel());me.update()
        ob=link(bpy.data.objects.new(self.name,me));ob.location=pivot
        if bevel>0:
            md=ob.modifiers.new('Machined edge · %.2f mm'%(bevel*1000),'BEVEL');md.width=bevel;md.segments=segments
            md.limit_method='ANGLE';md.angle_limit=.57;md.harden_normals=True
            md=ob.modifiers.new('Panel normals','WEIGHTED_NORMAL');md.keep_sharp=True;md.weight=45
        return ob

# CJK and Latin outlines from the same OFL type family; no font dependency in the blend.
tf=TTFont(TYPEFILE,lazy=True);gs=tf.getGlyphSet();cmap=tf.getBestCmap();U=tf['head'].unitsPerEm
class Outline(BasePen):
    def __init__(self):
        super().__init__(gs);self.result=[]
    def _moveTo(self,p):
        self.result.append([p])
    def _lineTo(self,p):
        if self.result[-1][-1]!=p:self.result[-1].append(p)
    def _curveToOne(self,b,c,d):
        a=self.result[-1][-1]
        for t in (1/4,1/2,3/4,1):self._lineTo(tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in (0,1)))
    def _qCurveToOne(self,b,c):
        a=self.result[-1][-1]
        for t in (1/3,2/3,1):self._lineTo(tuple((1-t)**2*a[i]+2*(1-t)*t*b[i]+t*t*c[i] for i in (0,1)))
    def _closePath(self):
        a=self.result[-1]
        if len(a)>1 and a[-1]==a[0]:a.pop()
@lru_cache(None)
def glyph(c):
    n=cmap.get(ord(c))
    if not n:raise ValueError('Missing glyph '+c)
    g=gs[n];p=Outline();g.draw(p);return [lp for lp in p.result if len(lp)>2],g.width

def textmesh(o,text,centre,normal,w,h,mat,spacing=0,rot=0):
    n=V(normal);u,v=orient(n);u,v=u*cos(rot)+v*sin(rot),v*cos(rot)-u*sin(rot)
    ofs=0;paths=[]
    for c in text:
        loops,adv=glyph(c);paths.append([rel(loop,ofs,0) for loop in loops]);ofs+=adv+spacing*U
    pts=[p for ps in paths for loop in ps for p in loop]
    xmin,ymin=np.min(pts,axis=0);xmax,ymax=np.max(pts,axis=0);cx=(xmin+xmax)*.5;cy=(ymin+ymax)*.5
    for ps in paths:
        if not ps:continue
        polys=[[V((x,y,0)) for x,y in lp] for lp in ps]
        vl=[pt for lp in polys for pt in lp];tr=geometry.tessellate_polygon(polys)
        ff=[]
        lookup={tuple(p):i for i,p in enumerate(vl)}
        for a,b,c in tr:
            if not isinstance(a,int):a,b,c=[lookup[tuple(e)] for e in (a,b,c)]
            d=(vl[b]-vl[a]).cross(vl[c]-vl[a]).z
            if abs(d)>1e-7:ff.append((a,b,c) if d>0 else (c,b,a))
        if ff:o.add([tuple(V(centre)+u*((p.x-cx)*w/(xmax-xmin))+v*((p.y-cy)*h/(ymax-ymin))) for p in vl],ff,mat)
def ledmesh(o,text,point,normal,w,h,cols,rows,mat='Display'):
    # Rasterise typography only to choose which individual diode lenses are made.
    font=ImageFont.truetype(str(TYPEFILE),128)
    a,b,c,d=font.getbbox(text);im=Image.new('L',(c-a,d-b))
    ImageDraw.Draw(im).text((-a,-b),text,font=font,fill=255)
    im=im.crop(im.getbbox()).resize((cols,rows),Image.Resampling.LANCZOS)
    mask=np.array(im)>98;u,v=orient(normal);p=V(point);sx=w/cols;sy=h/rows;d0=.427*min(sx,sy)
    for iy,ix in zip(*np.where(mask)):
        q=p+u*((ix-(cols-1)*.5)*sx)+v*(((rows-1)*.5-iy)*sy)
        o.add([tuple(q+u*(d0*a)+v*(d0*b)) for a,b in ((1,.6),(.6,1),(-.6,1),(-1,.6),(-1,-.6),(-.6,-1),(.6,-1),(1,-.6))],[(0,1,2,3,4,5,6,7)],mat)


if '--smoke' in sys.argv:
    proto('Test','glyphs')
    test=G('test');test.rect((.01,0,.1),(.012,.2,.2),'SignBlue',.01,0)
    textmesh(test,'中環碼頭',(.0,0,.1),(-1,0,0),.15,.05,'SignWhite')
    ledmesh(test,'722',(.0,0,.02),(-1,0,0),.15,.05,28,9)
    test.write(.001);print('Test shapes',len(test.f),flush=True);sys.exit(0)


def wheel(tag,x,sign,y,r,w,rt,rimslots=8,bolts=6,steer=False,twin=False):
    # Half-section with a sidewall bulge, carved main channels, tyre shoulder,
    # formed rim, valve, lugs and annular graphic moulding. Local Y is axle.
    g=G(tag);axis=(0,sign,0);P=(x,sign*y,r)
    def profile(pr,mat,n=56,cyc=True,s=True):
        g.lathe(P,axis,[(i*w,j*r) for i,j in pr],mat,n,cyc,s)
    t=rt/r
    section=[(-.405,t-.022),(-.465,t+.048),(-.503,t+.155),(-.491,.872),(-.456,.938),(-.413,.978),(-.368,.993)]
    for z in [-.229,-.077,.077,.229]:
        section.extend([(z-.021,1.),(z-.014,.985),(z+.014,.985),(z+.021,1.)])
    section+=[(.368,.993),(.413,.978),(.456,.938),(.491,.872),(.503,t+.155),(.465,t+.048),(.405,t-.022)]
    profile(section,'Tyre',72)
    for rad,q,minor,mt in [(.78,.503,.0025,'Rubber'),(.846,.497,.002,'GreySeal'),(.88,.486,.002,'Rubber'),(t+.069,.474,.0023,'Rubber')]:
        g.torus((x,sign*(y+w*q),r),axis,r*rad,minor,mt,56,5)
    for j in range(56):
        ang=tau*j/56
        for s in (-1,1):
            vv=[]
            for offset,ratio in [(.252,.999),(.368,.995),(.414,.98),(.455,.94)]:
                phi=ang+offset*.11*s
                for t0 in [-.0045,.0045]:
                    vv.append((x+r*ratio*cos(phi+t0),sign*(y+w*offset*s),r+r*ratio*sin(phi+t0)))
            g.add(vv,[(0,1,3,2),(2,3,5,4),(4,5,7,6)],'Rubber')
    # Formed metal section with a rolled outer lip.
    profile([(-.422,t-.015),(-.42,t+.02),(-.38,t+.03),(-.31,t-.02),(.36,t-.02),(.42,t+.025),(.449,t+.024),(.451,t+.004),(.413,t-.008),(.368,t-.036),(-.404,t-.043)],'Rim')
    dish=.362 if steer else .245
    profile([(-.293,.15),(.09,.15),(.225,.214),(dish,.237),(dish+.007,.322),(dish-.023,t-.14),(.362,t-.079),(.407,t-.063),(.41,t-.044),(-.339,t-.03)],'Silver')
    profile([(.402,t-.031),(.409,t-.051),(.414,t-.047),(.42,t-.028)],'Gunmetal')
    profile([(.401,t-.02),(.425,t-.022),(.441,t-.003),(.452,t+.016),(.441,t+.022),(.424,t+.017)],'Chrome')
    profile([(-.34,.181),(.346,.185),(.396,.169),(.414,.138)],'Gunmetal',32,False)
    profile([(.367,.154),(.41,.153),(.43,.139),(.438,.106)],'Rim',36,False)
    profile([(.432,.103),(.444,.097)],'GreySeal',32,False)
    for j in range(rimslots):
        a=tau*j/rimslots;rr0=r*(t-.151)
        at=(x+rr0*cos(a),sign*(y+w*(dish-.013)),r+rr0*sin(a))
        g.cyl(at,r*.0785,w*.039,'Gunmetal',1,18)
        g.cyl((at[0],at[1]+w*.024*sign,at[2]),r*.063,w*.013,'Joint',1,18)
    for j in range(bolts):
        a=tau*(j+.32)/bolts
        p=(x+r*.265*cos(a),sign*(y+w*(dish+.001)),r+r*.265*sin(a))
        g.nut(p,axis,r*.043,'Chrome','Gunmetal')
    g.cyl((x+r*(t-.07),sign*(y+w*.431),r),r*.011,w*.08,'Joint',1,N=8)
    if twin:
        P=(x,sign*(y-w*1.076),r);profile(section,'Rubber',48)
        g.cyl(P,rt,w*.90,'Gunmetal',1,32)
    ob=g.write(0,(x,sign*y,r))
    ob['rolling_radius_m']=r;ob['wheel_spin']='Y';ob['front_steering']=steer;ob['rear_dual']=twin
    return ob

def plate(tag,x,sign,number,z,w=.515,h=.113,y=0):
    g=G(tag+' · HK reflective')
    g.rect((x,y,z),(.019,w+.015,h+.012),'Joint',.011,0)
    g.rect((x+sign*.012,y,z),(.009,w,h),'PlateWhite' if sign>0 else 'PlateGold',.008,0)
    for s in [-1,1]:
        g.cyl((x+sign*.017,y+w*.452*s,z),.0048,.003,'Gunmetal',0,N=12)
    g.write(.001)
    o=G(tag+' · '+number)
    textmesh(o,number,(x+sign*.01685,y,z), (sign,0,0),w*.779,h*.775,'Night',.06)
    o.write(0,recalc=False)

def mirrors(tag,bus=True):
    for side in (-1,1):
        s=side
        a=G(tag+(' · near' if s==1 else ' · driver'))
        if bus:
            x,y,z=6.182,s*1.409,2.016
            a.rect((5.838,s*1.211,2.287),(.19,.099,.11),'Lacquer',.035,1)
            a.path([(5.827,s*1.241,2.291),(5.879,s*1.307,2.303),(6.12,s*1.421,2.312),(6.193,s*1.422,2.301),(6.216,s*1.414,2.274),(6.216,s*1.414,2.183)],.024,'Lacquer',14)
            w,h=.219,.409
        else:
            x,y,z=2.036,s*1.016,1.216
            a.rect((1.968,s*.844,1.144),(.135,.113,.14),'Joint',.041,1)
            a.path([(1.98,s*.861,1.129),(2.048,s*.931,1.133),(2.063,s*.984,1.151)],.025,'Lacquer')
            w,h=.168,.229
        a.rect((x,y,z),(.085,w,h),'Lacquer',w*.205,0)
        a.rect((x-.044,y,z),(.008,w*.929,h*.953),'GreySeal',w*.19,0)
        if bus:
            a.rect((x-.049,y,z+h*.102),(.006,w*.88,h*.711),'Mirror',.028,0)
            a.rect((x-.049,y,z-h*.359),(.006,w*.88,h*.18),'Mirror',.013,0)
            a.cyl((x+.01,y,z+h/2),.03,.058,'Gunmetal',2,16)
        else:
            a.rect((x-.049,y,z),(.006,w*.88,h*.909),'Mirror',.022,0)
            a.rect((x+.044,y,z-.019),(.007,w*.844,.018),'Amber',.007,0)
        a.write(.0045,(x,y,z),segments=3)
def front_lights(g,x,y,z,rad,lit=True):
    at=(x,y,z)
    g.cyl((x-.02,y,z),rad*1.09,.047,'Night',0,32)
    g.torus(at,(1,0,0),rad*.934,rad*.094,'Chrome',36,8)
    g.lathe(at,(1,0,0),[(-.013,rad*.906),(.002,rad*.79),(.004,rad*.63),(.007,rad*.45),(.01,rad*.25)],'Rim',32)
    g.cyl((x+.01,y,z),rad*.43,.006,'LampWhite' if lit else 'Opal',0,24)
    g.lathe((x+.003,y,z),(1,0,0),[(.002,rad*.9),(.011,rad*.76),(.016,rad*.47),(.018,rad*.12)],'Lens',28,False)
def driver_station(tag,x,y,f,w):
    g=G(tag+' · instruments');z=f+.752
    g.rect((x,y,z-.088),(.298,w,.211),'Gunmetal',.055,1)
    g.rect((x-.131,y,z-.072),(.06,.438,.132),'Night',.038,0)
    for off in [-.095,.095]:
        g.cyl((x-.168,y+off,z-.071),.058,.02,'Joint',0,24)
        g.torus((x-.179,y+off,z-.071),(1,0,0),.053,.0027,'Silver',24,6)
        for t in lin(-.49,pi+.49,11):
            g.truss((x-.18,y+off+.04*cos(t),z-.07+.04*sin(t)),(x-.18,y+off+.048*cos(t),z-.07+.048*sin(t)),.002,.002,'Opal')
        g.truss((x-.182,y+off,z-.07),(x-.182,y+off+.019,z-.037),.003,.002,'LampRed')
    for i in range(9):g.rect((x-.174,y-.222+.046*i,z-.154),(.023,.033,.019),'Joint',.004,0)
    for off in [-.032,.032]:g.rect((x-.186,y+off,z-.078),(.006,.038,.023),'Amber' if off<0 else 'Display',.002,0)
    center=(x-.32,y,z-.162);axis=(-.615,0,.789)
    g.rod((x-.051,y,z-.487),center,.044,'Lacquer',20,.032)
    g.torus(center,axis,.193,.016,'Rubber',40,10)
    u,v=basis(axis)
    for t in [0,pi,1.5*pi]:
        g.truss(center,V(center)+(u*cos(t)+v*sin(t))*.189,.026,.02,'Gunmetal')
    g.rect(center,(.043,.151,.093),'Lacquer',.025,0,rot=(0,.81,0))
    g.write(.003)


def bus_chassis():
    proto('Bus12M','三軸低地台雙層巴士 · 中環碼頭 722','+X',{'body_LWH_m':[12.,2.55,4.40],'axles_X_m':[3.60,-2.,-3.50],'tyre':'305/70 R22.5','entry':'near side, +Y','RHD':True})
    g=G('B · high tensile rails and running gear')
    g.rect((0,0,.294),(11.63,2.445,.073),'Carpet',.134)
    g.rect((-3.85,0,.528),(4.049,2.42,.447),'Gunmetal',.069)
    g.rect((-3.971,0,.77),(3.83,2.423,.104),'Carpet',.062)
    for sy in (-1,1):
        g.rect((-.14,sy*.622,.227),(11.215,.111,.124),'Gunmetal')
        for base in [3.6,-2.,-3.5]:
            g.cyl((base,0,.499),.095,2.153,'Joint',1,N=22)
            g.cyl((base,sy*.792,.499),.195,.189,'Iron',1,N=22)
            g.cyl((base,sy*.856,.499),.26,.08,'Steel',1,N=26)
            d=.617 if base==-2 else .87
            section=[(base-.588,.205),(base+.588,.205)]+[(base+.588*cos(t),.523+.589*sin(t)) for t in lin(0,pi,28)]
            g.poly(section,'Joint',.04,1,sy*d)
            arcs=[[(base+r*cos(t),sy*y,.516+r*sin(t)) for t in lin(0,pi,36)] for r,y in [(.571,d),(.571,1.242),(.604,1.244),(.604,d)]]
            g.strips(arcs,'GreySeal',False,False,True,True)
        # Independent wheel pivots. Four on left/right + two extra drive tyres.
        for index,x in enumerate((3.6,-2.,-3.5)):
            wheel('B · '+['Steer','Drive','Tag'][index]+(' L' if sy==1 else ' R'),x,sy,1.074,.49925,.305,.286,10,10,index==0,index==1)
    g.rect((-5.32,0,.222),(1.195,1.623,.219),'Iron',.122)
    g.path([(-5.156,-.595,.203),(-5.591,-.884,.193),(-5.914,-.884,.193)],.051,'WetIron',20)
    g.cyl((-5.919,-.884,.193),.043,.012,'Night',0,22)
    g.write(.005)
    # Real-wheel clearance in skirt extrusions. No tyre decals on a rectangular shell.
    for s in (-1,1):
        a=G('B · cut fender modules '+str(s));f=G('B · arch beads '+str(s))
        openings=[(-3.5),(-2.),3.6]
        spans=[(-5.797,-4.896),(-4.888,-4.211),(-4.205,-2.756),(-2.746,-1.282),(-1.273,-.758)]
        if s<0:spans+=[(-.75,.355),(.365,1.592),(1.602,2.84)]
        else:spans+=[(.594,1.711),(1.719,2.84)]
        spans+=[(2.85,4.293)]
        if s<0:spans+=[(4.302,5.771)]
        else:spans+=[(4.3,4.456)]
        def skirt(x):
            d=min(abs(x-g) for g in openings)
            if d<.578:return .519+sqrt(max(0,.578**2-d*d))
            if d<.619:return .519-(d-.578)*7.24
            return .222
        for l,r in spans:
            xs=[l,r]
            for ctr in openings:
                xs += [q for q in [ctr-.619,ctr+.619]+[ctr+.578*cos(q) for q in lin(0,pi,40)] if l<q<r]
            shape=[(x,skirt(x)) for x in sorted(set(xs))]+[(r,1.139),(l,1.139)]
            a.poly(shape,'Ochre',.045,1,s*1.248)
            for lo,hi,mat in [(.212,.443,'Harbour'),(.445,.537,'Vermilion'),(.539,.556,'Sun')]:
                for u,v in [(l,r)]:
                    for ctr in openings:
                        if u<ctr< v:
                            for p,q in [(l,ctr-.616),(ctr+.616,r)]:
                                if q>p+.01:a.rect(((p+q)/2,s*1.272,(lo+hi)*.5),(q-p,.004,hi-lo),mat,.003,1)
                            break
                    else:a.rect(((l+r)/2,s*1.272,(lo+hi)*.5),(r-l,.004,hi-lo),mat,.002,1)
            if r-l>.46:
                a.rect((l+.103,s*1.274,1.054),(.101,.011,.032),'GoldSeam',.011,1)
                a.rect((l+.103,s*1.28,1.056),(.076,.005,.01),'Gunmetal',.004,1)
        for x in openings:
            pts=[(x+.616,s*1.262,.239)]+[(x+.585*cos(t),s*1.262,.513+.587*sin(t)) for t in lin(0,pi,34)]+[(x-.616,s*1.262,.239)]
            f.path(pts,.019,'Indigo',10)
            f.rect((x-.602,s*1.058,.224),(.027,.321,.316),'Rubber',.028,0)
            for off in [-.1,-.05,0,.05,.1]:f.rect((x-.617,s*1.058+off,.21),(.011,.012,.204),'GreySeal')
        for x in (-5.43,-4.347,-1.203,1.078,2.761,4.254):
            f.rect((x,s*1.276,.612),(.127,.013,.046),'GoldSeam',.012,1)
            f.rect((x,s*1.285,.613),(.099,.011,.028),'LampAmber',.009,1)
        a.write(.0028);f.write(.001)
    g=G('B · lower deck, ceiling and gallery')
    # Upper deck stair opening is along the right flank above the front axle.
    for x,y,l,w in [(-2.04,0,7.571,2.473),(2.916,.426,2.341,1.625),(4.934,0,1.694,2.473)]:
        g.rect((x,y,2.421),(l,w,.103),'Interior',.025)
        g.rect((x,y,2.487),(l,w,.033),'Carpet',.025)
    for s in (-1,1):
        g.rect((-.01,s*1.218,2.56),(11.598,.072,.171),'Joint',.011,1)
        g.rect((-.013,s*1.25,2.7),(11.586,.05,.549),'Ochre',.024,1)
        g.rect((-.013,s*1.254,2.429),(11.585,.045,.024),'Indigo')
        g.rect((-.013,s*1.253,2.973),(11.584,.046,.024),'Joint')
        g.rect((-.025,s*1.226,4.204),(11.568,.083,.096),'Lacquer')
        for z in (2.331,4.205):
            g.rect((.0,s*.841,z),(11.226,.277,.077),'Interior',.046)
            for i in range(8):
                g.rect((-4.78+i*1.353,s*.76,z-.042),(1.184,.061,.027),'Opal',.024)
                g.rect((-4.78+i*1.353,s*.929,z-.042),(1.116,.024,.018),'Gunmetal',.007)
    g.write(.004)
    # Radiused roof return and a vented cap with separate emergency hatch panels.
    a=G('B · swept aluminium roof')
    a.strips([[(x,y,z) for x,y in rr(L,W,R,9)] for z,L,W,R in [(4.177,11.52,2.543,.202),(4.216,11.595,2.55,.203),(4.269,11.56,2.517,.239),(4.321,11.502,2.423,.274),(4.345,11.397,2.224,.292),(4.35,11.22,2.01,.309)]],'Ochre')
    for x in [3.392,-1.822]:
        a.rect((x,0,4.354),(.818,.839,.015),'Joint',.107)
        a.rect((x,0,4.372),(.786,.815,.025),'DustPearl',.094)
        a.rect((x,0,4.39),(.657,.678,.018),'Alabaster',.078)
    a.rect((-4.491,0,4.365),(1.717,1.986,.044),'Sun',.124)
    for j in range(20):a.rect((-5.207+.074*j,0,4.393),(.04,1.692,.014),'GoldSeam',.014)
    for y in [-.878,.878]:a.rect((.868,y,4.36),(8.657,.036,.024),'Sun',.015)
    a.write(.0024)
def bus_sideglass():
    for s in (-1,1):
        structure=G('B · bonded mullions '+str(s));glass=G('B · side glazing '+str(s))
        # Upper bay spacing set by the interior rows rather than applied windows.
        top=[-5.769,-4.442,-3.01,-1.566,-.138,1.245,2.67,4.08,5.752]
        lower=[-4.564,-3.191,-1.789,-.772,.586,1.92,3.291,4.435,5.764]
        for layer,xs,z0,z1 in [(1,top,2.981,4.195),(0,lower,1.137,2.402)]:
            for i,(x0,x1) in enumerate(zip(xs,xs[1:])):
                if not layer and s>0 and i in (3,7):continue
                center=(x0+x1)*.5;w=x1-x0;z=(z0+z1)/2;h=z1-z0
                structure.rect((x0,s*1.231,z),(.068,.077,h),'Joint',.012,1)
                for p in (z0+.034,z1-.034):structure.rect((center,s*1.235,p),(w,.067,.079),'Cowl')
                # Thin, recessed daylight glass with a real capping strip on each edge.
                glass.rect((center,s*1.242,z),(w-.049,.009,h-.108),'MarineGlass' if x0<4.43 else 'DriverGlass',.037,1,n=6)
                structure.rect((x0+.003,s*1.266,z),(.031,.012,h),'Lacquer')
                structure.rect((x0+.016,s*1.275,z),(.006,.004,h),'Gunmetal')
                if i in (1,5) and layer:
                    structure.rect((center,s*1.253,z+.291),(w-.057,.021,.024),'Joint')
                    structure.rect((center-.241,s*1.255,z+.4),(.023,.019,.222),'Gunmetal')
                # Slim interior aluminium rail, visible through the tinted glass.
                structure.rod((x0,1.178*s,z0+.241),(x1,1.178*s,z0+.241),.013,'Silver',10)
            structure.rect((xs[-1],s*1.222,z),(.09,.072,h),'Lacquer')
        structure.rect((-5.18,s*1.239,1.773),(1.21,.065,1.282),'Ochre',.034,1)
        structure.rect((-5.196,s*1.275,1.731),(.996,.018,.997),'Joint',.051,1)
        for j in range(18):structure.rect((-5.194,s*1.296,1.283+j*.052),(.963,.032,.026),'GoldSeam' if j%3 else 'Ochre',.008,1,rot=(.23*s,0,0))
        for x in [-5.599,-4.789]:structure.rect((x,s*1.311,1.74),(.018,.017,.966),'Ochre')
        structure.write(.0019);glass.write(.0012)
    for tag,start,end in [('Exit',-.772,.586),('Board',4.438,5.768)]:
        for a,(u,v) in enumerate(((start,(start+end)*.5),((start+end)*.5,end))):
            g=G('B · '+tag+' leaf '+str(a+1));mid=(u+v)*.5;width=v-u
            for x in (u+.026,v-.026):
                g.rect((x,1.24,1.312),(.051,.067,2.126),'Joint',.013,1)
            for z,h in [(.314,.137),(1.266,.061),(2.31,.145)]:
                g.rect((mid,1.24,z),(width-.012,.063,h),'Lacquer',.017,1)
            for z,h in [(.807,.84),(1.769,.942)]:
                g.rect((mid,1.24,z),(width-.085,.011,h),'DriverGlass',.035,1,6)
            g.rod((mid,1.19,.619),(mid,1.19,1.948),.016,'Handrail')
            g.rod((mid,1.19,1.395),(mid+.24*(1-2*a),1.215,1.395),.014,'Handrail')
            for z in [.621,1.916]:g.rod((mid,1.196,z),(mid,1.239,z),.02,'Gunmetal')
            g.rect((mid,1.272,1.269),(.279,.01,.032),'Sun',.009,1)
            ob=g.write(.0019,(u+.024 if not a else v-.024,1.239,.304))
            ob['hinge_axis']='Z'
        step=G('B · '+tag+' stepwell')
        step.rect(((start+end)/2,1.157,.282),(end-start,.264,.112),'GreySeal',.026)
        step.rect(((start+end)/2,1.285,.326),(end-start,.016,.029),'Handrail')
        for j in range(4):step.rect(((start+end)/2,1.073+j*.043,.341),(end-start-.044,.018,.007),'Silver')
        step.write(.001)


def bus_face():
    f=G('B · bowed double-deck windshields')
    a=G('B · sculpted cowl and A pillars')
    def xface(y,z):
        return 5.971-.078*(y/1.1)**2-.026*max(z-1.,0)-.081*max(z-3.24,0)**2
    def curved(y,z):return (xface(y,z),y,z)
    for z0,z1,k in [(.875,2.249,'DriverGlass'),(2.882,4.187,'MarineGlass')]:
        f.strips([[curved(y,z) for y in lin(-1.118,1.118,32)] for z in lin(z0,z1,8)],k,False,False)
        for z in [z0,z1]:
            a.path([curved(y,z) for y in lin(-1.119,1.119,24)],.027,'Joint',12)
        for sy in [-1,1]:
            a.path([curved(sy*1.119,z) for z in lin(z0,z1,8)],.031,'Joint',12)
    for sy in (-1,1):
        for l,h,k in [(.21,.428,'Harbour'),(.43,.536,'Vermilion'),(.54,.951,'Ochre'),(.951,2.85,'Lacquer'),(2.85,4.257,'Ochre')]:
            rows=[]
            for z in lin(l,h,8):
                left=xface(1.113,z)
                side=5.766-.065*max(z-3.354,0)
                row=[(side,sy*1.27,z)]+[(side+(left-side)*cos(t),sy*(1.116+.154*sin(t)),z) for t in lin(pi/2-.014,0,11)]
                row +=[(left-.043,sy*1.076,z),(side-.04,sy*1.17,z),(side-.04,sy*1.24,z)]
                rows.append(row)
            a.strips(rows,k)
        a.path([(xface(1.101,z)+.003,sy*1.101,z) for z in lin(.906,4.126,20)],.025,'Joint')
        a.path([(xface(1.126,z)-.008,sy*1.145,z) for z in lin(2.902,4.141,10)],.013,'Sun')
    for l,h,k in [(.189,.409,'Harbour'),(.41,.51,'Vermilion'),(.516,.919,'Ochre'),(2.218,2.9,'Lacquer'),(4.146,4.24,'Ochre')]:
        rows=[]
        for z in lin(l,h,5):
            row=[(xface(y,z)+(.021 if z<.416 else 0),y,z) for y in lin(-1.132,1.132,24)]
            row+=[(5.700,1.086,z),(5.70,-1.086,z)]
            rows.append(row)
        a.strips(rows,k)
    a.path([(xface(y,.909)+.007,y,.91+.066*(y/1.121)**2) for y in lin(-1.121,1.121,25)],.031,'Cowl')
    a.path([(xface(y,.846)+.009,y,.846+.065*(y/1.125)**2) for y in lin(-1.125,1.125,25)],.011,'Chrome')
    for side in (-1,1):
        guide=G('B · blade '+str(side));pivot=(5.944,side*.719,.92)
        def wp(y,z):return xface(y,z)+.025,y,z
        guide.rod(wp(side*.719,.946),wp(side*.168,1.426),.012,'Gunmetal',10)
        guide.rod(wp(side*.761,.946),wp(side*.201,1.416),.009,'Joint',10)
        guide.path([wp(side*(.224-.055*t),1.436+t*.445) for t in lin(-1,1,7)],.01,'Rubber')
        guide.rod(wp(side*.242,1.245),wp(side*.17,1.628),.013,'Lacquer',10)
        guide.cyl(wp(side*.719,.938),.031,.04,'Joint',0)
        guide.write(0,pivot)
    f.write(0,recalc=False);a.write(.0022)
    lamp=G('B · aspheric lamps and lower grille')
    for side in (-1,1):
        y=side*1.009;x=xface(y,.622)
        lamp.rect((x-.018,y,.655),(.091,.239,.63),'Cowl',.082,0,n=8)
        lamp.rect((x+.025,y,.651),(.019,.204,.542),'Joint',.082,0)
        front_lights(lamp,x+.047,y,.532,.074)
        front_lights(lamp,x+.044,y,.727,.082,False)
        lamp.rect((x+.039,y,.869),(.021,.141,.057),'LampAmber',.026,0)
        lamp.rect((x+.034,y,.385),(.016,.111,.033),'Opal',.015,0)
        lamp.cyl((xface(side*.86,4.134)+.012,side*.86,4.134),.031,.027,'LampAmber',0,16)
        for i in range(5):
            lamp.rect((5.962-abs(i-2)*.001,side*(.384+i*.084),.316),(.038,.059,.042),'Indigo',.014,0)
    lamp.rect((5.98,0,.67),(.034,.958,.066),'GoldSeam',.03,0)
    lamp.rect((5.998,0,.671),(.013,.888,.012),'Chrome',.005,0)
    lamp.rect((5.989,0,.259),(.023,.742,.094),'Night',.024,0)
    for j in range(3):lamp.rect((6.003,0,.231+j*.026),(.011,.701,.009),'Gunmetal')
    lamp.write(.0011)
    plate('B · bow',6.003,1,'NT 5722',.475)
    # One physical dot array per face, exchangeable as a named mesh.
    signs=G('B · destination cassette')
    signs.rect((5.912,0,2.55),(.09,2.091,.502),'Night',.057,0)
    signs.rect((5.937,0,2.546),(.051,2.011,.431),'Joint',.039,0)
    signs.rect((5.964,0,2.544),(.012,1.968,.407),'Night',.035,0)
    signs.rect((3.827,1.261,2.104),(1.169,.044,.445),'Night',.042,1)
    signs.rect((-5.98,0,2.814),(.063,1.124,.458),'Night',.043,0)
    signs.write(.003)
    for p,normal,w,h,txt in [((5.971,.653,2.543),(1,0,0),.539,.307,'722'),((5.971,-.321,2.631),(1,0,0),1.011,.179,'中環碼頭'),((5.971,-.321,2.444),(1,0,0),1.099,.097,'CENTRAL PIERS'),((3.797,1.284,2.103),(0,1,0),1.019,.18,'722  中環碼頭'),((-6.013,0,2.814),(-1,0,0),.584,.276,'722')]:
        leds=G('B · matrix '+txt);cols=round(w/.0096);rows=round(h/.0096)
        ledmesh(leds,txt,p,normal,w,h,cols,rows)
        leds.write(0,p,recalc=False)
    back=G('B · engine door and upper cabin backlight')
    for l,h,k in [(.209,.437,'Harbour'),(.441,.536,'Vermilion'),(.541,2.54,'Ochre'),(2.544,3.037,'Lacquer'),(3.038,4.216,'Ochre')]:
        if l>3:
            for s in (-1,1):back.rect((-5.874,s*1.116,3.637),(.194,.305,1.173),'Ochre',.068,2)
            back.rect((-5.931,0,3.647),(.01,1.956,1.054),'PrivacyGlass',.06,0)
            for z in (3.078,4.188):back.rect((-5.923,0,z),(.106,2.141,.091),'Joint',.025,0)
        else:back.rect((-5.862,0,(l+h)*.5),(.245,2.526,h-l),k,.122)
    back.rect((-5.994,0,1.798),(.028,2.029,1.202),'GoldSeam',.065,0)
    for j in range(18):
        z=1.296+j*.058
        back.rect((-6.014,0,z),(.028,1.978,.047),'Ochre',.018,0,rot=(0,-.32,0))
    for y in (-.652,.652):back.rect((-6.03,y,1.803),(.027,.025,1.086),'Sun')
    for s in (-1,1):
        back.rect((-5.988,s*1.117,.876),(.032,.207,.961),'Cowl',.083,0)
        for i,k in enumerate(['Opal','DarkRed','LampRed','LampAmber']):
            p=(-6.003,s*1.114,.549+.201*i)
            back.cyl(p,.074,.049,k,0,24)
            back.torus((-6.027,p[1],p[2]),(-1,0,0),.07,.005,'Chrome',24,6)
        back.rect((-5.992,s*.933,4.082),(.056,.105,.059),'LampRed',.018,0)
        back.rect((-5.991,s*.675,.723),(.036,.558,.074),'PlateGold',.01,0)
        for i in range(5):back.rect((-6.016,s*(.467+.1*i),.723),(.011,.047,.069),'Vermilion',.003,0,rot=(-.4*s,0,0))
    back.rect((-5.996,0,2.338),(.026,.639,.063),'LampRed',.023,0)
    back.write(.0022)
    plate('B · stern',-6.,-1,'NT 5722',.897)
    mirrors('B · outrigger mirrors')


def replicate(ob,name,p,rz=0):
    a=ob.copy();a.data=ob.data;a.name=name;a.location=p;a.rotation_euler.z=rz;link(a);return a
def bus_interior():
    g=G('B · U01 window · linked passenger seats')
    g.rect((0,0,.427),(.448,.424,.076),'Back',.058)
    g.rect((.018,0,.473),(.412,.397,.078),'Cushion',.066)
    g.rect((-.184,0,.776),(.082,.416,.673),'Back',.073,0,rot=(0,-.138,0))
    g.rect((-.141,0,.786),(.088,.381,.529),'CushionTeal',.049,0,rot=(0,-.138,0))
    g.rect((-.184,0,1.039),(.101,.366,.176),'Top',.061,0,rot=(0,-.138,0))
    g.rect((-.023,0,.237),(.112,.094,.347),'Gunmetal',.023)
    g.rect((-.023,0,.046),(.211,.208,.087),'Gunmetal',.025)
    g.path([(-.209,-.117,1.084),(-.222,-.117,1.142),(-.222,-.099,1.165),(-.222,.099,1.165),(-.222,.117,1.142),(-.209,.117,1.084)],.014,'Handrail',8)
    g.rect((-.077,-.191,.528),(.068,.043,.098),'Joint',.019,1)
    g.rect((-.077,-.191,.581),(.054,.029,.011),'Vermilion',.006)
    ob=g.write(.007)
    seats=[]
    for i in range(15):
        x=5.177-i*.734
        for j,y in enumerate((-.979,-.524,.524,.979)):
            if y<0 and 1.476<x<4.406:continue
            seats.append((x,y,2.503,'U'))
    for i,x in enumerate([4.43,3.686,2.984,2.27,1.526,.849,.092,-.673,-1.457,-2.269,-3.048,-3.824,-4.576,-5.307]):
        for y in (-.979,-.538,.538,.979):
            if x>2.14:continue
            if y>0 and -.95<x<.941:continue
            if y<0 and x>1.6:continue
            if x< -1.28:z=1.11 if min(abs(x+2.),abs(x+3.5))<.7 else .822
            else:z=.333
            seats.append((x,y,z,'L'))
    for i,(x,y,z,t) in enumerate(seats):
        name=f'B · {t} · passenger {i+1:02d}'
        if i==0:ob.location=(x,y,z);ob.name=name
        else:replicate(ob,name,(x,y,z))
    replicate(ob,'B · driving seat',(5.018,-.685,.337))
    C['seat_modules_including_driver']=len(seats)+1
    stair=G('B · staircase and stanchions')
    # Clear opening 2.34 x 0.84, ascends above the forward wheelhouse.
    for i in range(11):
        x=1.861+i*.211;z=.336+(i+1)*.197
        stair.rect((x,-.794,z-.05),(.229,.768,.097),'Carpet',.018)
        stair.rect((x-.108,-.796,z-.113),(.015,.759,.218),'Back')
        stair.rect((x-.109,-.794,z-.015),(.034,.75,.032),'Handrail',.008)
    stair.rect((2.905,-.391,1.456),(2.335,.036,2.148),'Back',.023,1)
    stair.rect((2.906,-.399,2.847),(2.329,.016,.733),'DriverGlass',.036,1)
    stair.path([(1.738,-.382,2.52),(1.738,-.382,3.201),(1.762,-.382,3.255),(3.961,-.382,3.255),(4.035,-.382,3.217),(4.035,-.382,2.576)],.022,'Handrail')
    stair.path([(1.702,-1.149,1.29),(1.76,-1.149,1.345),(3.92,-1.149,3.369),(4.01,-1.149,3.394),(4.094,-1.149,3.394)],.018,'Silver')
    for y in [-.339,.339]:
        for h in [2.209,4.086]:
            stair.rod((-5.347,y,h),(5.14,y,h),.016,'Handrail',12)
            for x in [-4.91,-3.711,-1.304,.833,1.609,4.222,5.033]:
                foot=2.545 if h>3 else (.349 if x>-1.35 else 1.101)
                stair.rod((x,y,foot),(x,y,h+.126),.016,'Handrail',12)
                stair.cyl((x,y,h),.024,.058,'Gunmetal')
        for x in [-1.33,-.924,-.488,-.034,.556,1.131,2.818,3.42,4.657]:
            stair.path([(x,y,2.21),(x-.062,y,2.051),(x+.062,y,2.051),(x,y,2.21)],.009,'Handrail',7)
    stair.rect((4.692,.344,.893),(.201,.239,1.127),'Back',.046)
    stair.rect((4.687,.341,1.476),(.198,.222,.098),'Lacquer',.042)
    stair.rect((4.687,.341,1.53),(.152,.175,.018),'Buff',.026)
    stair.rect((4.517,-.789,1.439),(.021,.851,1.802),'DriverGlass',.038,0)
    stair.write(.0019)
    driver_station('B · RHD',5.702,-.69,.341,.869)

def bus():
    bus_chassis();bus_sideglass();bus_face();bus_interior()


# Compact HK right-drive cab-over van. Surface functions set true wheel arch
# voids, continuous reflection creases and glass laid back at the A-pillars.
VAN_AXLES=(1.2975,-1.2725)
def vanwidth(x,z):
    w=.842-.021*((z-.71)/.62)**2-.009*max(0,abs(x)-1.87)**2
    w+=.006*exp(-((z-.864)/.025)**2)+.003*exp(-((z-.43)/.032)**2)
    a=max(0,x-2.028);b=max(0,-x-2.087)
    return w-1.72*a*a-1.39*b*b
def van_nose(y,z):
    return 2.343-.057*(y/.764)**2-.073*(z-.34)**1.1 if z>=.34 else 2.343-.057*(y/.764)**2-.025*(.34-z)/.12
def vanwind(y,z):
    return 2.294-.621*(z-1.046)-.083*(z-1.046)**2-.078*(y/.735)**2
def van_floor(x):
    d=min(abs(x-x0) for x0 in VAN_AXLES)
    if d<.378:return .362+sqrt(.378**2-d*d)
    if d<.412:return .362-(d-.378)*3.78
    return .233+.018*max(0,(abs(x)-1.85)*2.)
def vanside(s):
    q=G('V · pressed side skins '+str(s));f=G('V · beltline, door runner, arch lips '+str(s))
    groups=[(-2.283,-.811),(-.804,.688),(.694,2.162)]
    for lo,hi in groups:
        xx=lin(lo,hi,24)
        for x0 in VAN_AXLES:
            xx+=[x for x in [x0-.412,x0+.412]+[x0+.378*cos(t) for t in lin(0,pi,42)] if lo<x<hi]
        xx=sorted(set(xx));col=[]
        for x in xx:
            foot=van_floor(x);zs=[foot,foot+.008]+[foot+.012+(1.002-foot)*u for u in (.07,.32,.66)]+[.797,.826,.844,.862,.88,.902,.93,.969,1.,1.014,1.035]
            # The lower swage carries into the large sliding door.
            col.append([(x,s*(vanwidth(x,z)-(.009 if i==0 else 0)),z) for i,z in enumerate(zs)]+[(x,s*.712,1.035),(x,s*.712,foot)])
        q.strips(col,'Offwhite')
        for x in [lo+.004,hi-.004]:
            if abs(x)<1.0:
                f.path([(x,s*(vanwidth(x,z)-.002),z) for z in lin(van_floor(x)+.009,1.046,16)],.0048,'GreySeal',7)
    for x0 in VAN_AXLES:
        pts=[(x0+.411,.24)]+[(x0+.381*cos(t),.362+.381*sin(t)) for t in lin(0,pi,40)]+[(x0-.411,.24)]
        f.path([(x,s*vanwidth(x,z),z) for x,z in pts],.0086,'Alabaster',8)
        f.path([(x,s*(vanwidth(x,z)-.012),z-.003) for x,z in pts],.014,'Joint',8)
        f.strips([[(x,.815*s,z),(x,.56*s,z),(x,.56*s,z+.012),(x,.815*s,z+.012)] for x,z in pts],'Joint')
        f.rect((x0-.401,s*.718,.222),(.023,.219,.216),'Rubber',.018,0)
        for j in range(3):f.cyl((x0-.416,s*(.662+.061*j),.294),.006,.008,'Silver',0,8)
    for z,rad,mat in [(.807,.018,'DustPearl'),(.823,.007,'Alabaster'),(.809,.004,'Joint')]:
        f.path([(x,s*(vanwidth(x,z)+(.013 if rad<.01 else -.005)),z) for x in lin(-2.092,-.801,15)],rad,mat,8)
    f.rect((-.017,s*.822,.298),(1.681,.034,.035),'DustPearl',.012,1)
    f.rect((-.023,s*.814,.25),(1.672,.063,.054),'Offwhite',.012,1)
    f.rect((.684,s*.815,1.425),(.058,.037,.886),'Offwhite',.008,1,rot=(-.071*s,0,0))
    for x in [.541,.857]:
        z=.941
        f.rect((x,s*vanwidth(x,z),z),(.169,.014,.067),'GreySeal',.031,1)
        f.rect((x,s*(vanwidth(x,z)+.015),z+.004),(.153,.037,.034),'Lacquer',.015,1)
        f.cyl((x-.051,s*(vanwidth(x,z)+.036),z+.004),.008,.003,'Chrome',1,12)
    if s==-1:
        f.rect((-.612,-.84,.529),(.195,.012,.162),'GreySeal',.024,1)
        f.rect((-.612,-.848,.529),(.186,.007,.154),'Offwhite',.024,1)
    f.rect((1.988,s*.834,.949),(.097,.023,.032),'Amber',.015,1)
    q.write(.0014);f.write(.0014)
    g=G('V · tinted cabin panels '+str(s));r=G('V · aluminium glazing channels '+str(s))
    for bay,(lo,hi) in enumerate(((-2.218,-.809),(-.801,.653),(.717,2.172))):
        def map_pt(t,z,delta=0):
            x1=hi if bay<2 else vanwind(.736,z)-.036
            x=lo+(x1-lo)*t
            return (x,s*(vanwidth(x,z)+delta),z)
        def path(t0,t1,z0,z1):
            return [map_pt(x,z,.005) for x,z in rel(rr(t1-t0,z1-z0,.048,5),(t0+t1)*.5,(z0+z1)*.5)]
        for l,h in [(1.013,1.079),(1.761,1.852)]:
            r.strips([[map_pt(t,z,d) for z,d in [(l,-.017),(l,.002),(h,.002),(h,-.017)]] for t in lin(0,1,16)],'Joint')
        for t in [0,1]:
            r.path([map_pt(t,z,-.008) for z in lin(1.036,1.82,10)],.024,'Joint',10)
        r.path(path(.013,.987,1.069,1.768),.015,'Lacquer',9,True)
        # -Y side of glass faces out when increasing x then z.
        arr=[[map_pt(t,z,-.005) for t in lin(.007,.993,15)] for z in lin(1.055,1.785,9)]
        g.strips(arr[::-1] if s==1 else arr,'PrivacyGlass' if bay<2 else 'DriverGlass',False,False,True)
        if bay==1:
            r.path([map_pt(.433,z,.006) for z in lin(1.066,1.766,12)],.018,'Joint',9)
            r.path(path(.011,.448,1.092,1.743),.008,'GreySeal',8,True)
            r.rect(map_pt(.402,1.141,.015),(.068,.017,.034),'Joint',.009,1)
        if bay==2:
            r.path([map_pt(1.,z,.004) for z in lin(1.032,1.822,13)],.032,'Alabaster')
            r.path([map_pt(.83,z,.012) for z in lin(1.081,1.751,13)],.011,'Joint')
    g.write(0,recalc=False);r.write(.0015)
def van():
    proto('Van','短軸白色客貨車 · 右軚、滑門、雙排座椅','+X',{'body_LWH_m':[4.695,1.695,1.98],'axles_X_m':list(VAN_AXLES),'wheelbase_m':2.57,'RHD':True})
    a=G('V · suspension and cabin floor')
    a.rect((0,0,.342),(4.45,1.426,.105),'Carpet',.071)
    for s in (-1,1):
        vanside(s)
        for i,x in enumerate(VAN_AXLES):
            wheel('V · '+['Front','Aft'][i]+(' L' if s>0 else ' R'),x,s,.734,.3465,.195,.191,8,6,i==0)
            a.cyl((x,0,.3465),.069,1.482,'Gunmetal',1)
            a.cyl((x,s*.608,.3465),.146,.117,'Iron',1)
        a.rect((-.012,s*.427,.268),(4.215,.092,.1),'Gunmetal')
    a.rect((1.28,0,.545),(.876,1.294,.372),'GreySeal',.099)
    a.rect((-1.317,0,.444),(1.849,1.308,.127),'ClothGrey',.061)
    a.path([(-1.246,-.427,.228),(-1.888,-.45,.228),(-2.039,-.546,.221),(-2.312,-.552,.221)],.031,'WetIron',15)
    a.cyl((-2.316,-.552,.221),.025,.007,'Night',0,N=14)
    a.write(.005)
    g=G('V · roof radii and seam gutters')
    g.strips([[(x+cx,y,z) for x,y in rr(l,w,r,7)] for z,cx,l,w,r in [(1.805,-.257,4.017,1.552,.108),(1.862,-.271,4.008,1.56,.118),(1.906,-.285,3.963,1.532,.137),(1.949,-.301,3.862,1.411,.149),(1.965,-.306,3.776,1.28,.159)]],'Offwhite')
    for s in (-1,1):
        g.path([(x,s*.787,1.862) for x in lin(-2.136,1.632,7)],.01,'DustPearl')
        g.path([(x,s*.783,1.875) for x in lin(-2.136,1.632,7)],.009,'Offwhite')
    for i in range(6):g.rect((-.554,-.511+i*.204,1.9725),(2.815,.062,.015),'Alabaster',.029)
    g.write(.0027)
    # Monolithic curved safety glass, its frit and dual blades.
    g=G('V · curved front and rear glass');a=G('V · perimeter and cowl')
    def wind(y,z,r=0):return (vanwind(y,z)+r,y,z)
    g.strips([[wind(y,z) for y in lin(-.736,.736,25)] for z in lin(1.046,1.837,15)],'DriverGlass',False,False,True)
    for z in (1.057,1.831):
        a.path([wind(y,z) for y in lin(-.737,.737,23)],.032,'Joint')
    for s in (-1,1):
        a.path([wind(s*.733,z) for z in lin(1.043,1.833,11)],.024,'Joint')
        a.path([(vanwind(.733,z)-.022,s*.763,z) for z in lin(1.045,1.841,11)],.036,'Offwhite')
        a.path([(-2.244,s*vanwidth(-2.22,z),z) for z in lin(.984,1.824,11)],.059,'Offwhite')
    for base in (-.618,.056):
        a.rod(wind(base,1.051,.028),wind(base+.173,1.16,.028),.008,'Lacquer',10)
        a.path([wind(base+.159+t*.323,1.16+t*.045,.022) for t in lin(-1,1,6)],.01,'Rubber',10)
        a.cyl(wind(base,1.063,.032),.017,.036,'Joint',0,N=12)
    g.write(0,recalc=False);a.write(.0015)
    # The front grille is an actual inset grille, with a separate surround and fine fins.
    f=G('V · rolled nose cap')
    for lo,hi,mt in [(.244,.534,'Offwhite'),(.538,.874,'Offwhite'),(.88,1.043,'Alabaster')]:
        rows=[]
        for z in lin(lo,hi,8):
            profile=[(van_nose(y,z),y,z) for y in lin(-.692,.692,26)]
            pts=[]
            for s in (-1,1):
                pts.append([(van_nose(.692,z)-.128*(1-cos(t)),s*(.692+.102*sin(t)),z) for t in lin(.06,pi/2,8)])
            rows.append(pts[0][::-1]+profile+pts[1]+[(2.122,.794,z),(2.122,-.794,z)])
        f.strips(rows,mt)
    f.write(.0016)
    d=G('V · twin optical clusters')
    for s in (-1,1):
        x=2.307;y=s*.58
        d.rect((x,y,.742),(.081,.336,.244),'Joint',.047,0,n=7)
        d.rect((x+.034,y,.742),(.028,.322,.222),'Rim',.043,0,n=7)
        front_lights(d,x+.048,s*.523,.759,.082)
        front_lights(d,x+.041,s*.652,.776,.046,False)
        for j in range(6):d.rect((x+.051,s*(.618+j*.018),.682),(.021,.014,.054),'Amber',.006,0)
        d.rect((x+.069,y,.742),(.008,.321,.226),'Lens',.041,0,n=7)
        d.rect((x+.018,y,.384),(.041,.247,.113),'Joint',.044,0)
        front_lights(d,x+.043,s*.641,.39,.044,False)
    d.rect((2.339,0,.742),(.049,.844,.243),'Chrome',.037,0)
    d.rect((2.367,0,.74),(.01,.799,.204),'Night',.026,0)
    for j in range(6):d.rect((2.374,0,.658+j*.034),(.012,.773,.009),'Gunmetal',.004,0)
    for z in [.682,.761,.841]:d.rect((2.379,0,z),(.014,.819,.017),'Chrome',.006,0)
    d.rect((2.338,0,.369),(.042,.829,.133),'Joint',.036,0)
    for i in range(4):d.rect((2.361,0,.32+i*.034),(.016,.793,.011),'Gunmetal')
    d.write(.0014)
    plate('V · front',2.353,1,'HY 6321',.531)
    # Liftgate with inset glass, heater wires, washer, handle, number plate, lamps.
    g=G('V · liftgate and lamps')
    for z,h,w,k in [(.351,.224,1.678,'Offwhite'),(.48,.032,1.581,'Joint'),(.771,.573,1.568,'Offwhite'),(1.819,.104,1.529,'Offwhite')]:
        g.rect((-2.261,0,z),(.169,w,h),k,.084)
    g.rect((-2.301,0,1.414),(.021,1.424,.747),'PrivacyGlass',.087,0)
    g.path([(-2.313,y,1.414+z) for y,z in rr(1.408,.726,.084)],.018,'Joint',10,True)
    for j in range(9):g.rod((-2.314,-.633,1.15+.062*j),(-2.314,.633,1.15+.062*j),.00085,'Gunmetal',5)
    g.cyl((-2.329,.105,1.126),.027,.028,'Joint',0)
    g.rod((-2.347,.105,1.126),(-2.347,-.133,1.206),.012,'Lacquer',9)
    g.rod((-2.351,.1,1.186),(-2.351,-.52,1.229),.01,'Rubber',9)
    g.rect((-2.344,0,.882),(.035,.556,.059),'Gunmetal',.018,0)
    g.rect((-2.36,0,.901),(.019,.549,.029),'Chrome',.012,0)
    for s in (-1,1):
        g.rect((-2.317,s*.731,.881),(.096,.145,.776),'DarkRed',.061,0)
        for i,k in enumerate(['DarkRed','LampRed','Opal','Amber','LampRed']):g.rect((-2.361,s*.731,.583+i*.146),(.031,.122,.121),k,.026,0)
        g.rect((-2.341,s*.663,.786),(.011,.009,.571),'GreySeal')
        g.rect((-2.344,s*.664,.346),(.024,.18,.061),'DarkRed',.021,0)
    g.rect((-2.339,0,1.808),(.028,.381,.032),'LampRed',.013,0)
    g.write(.0015,(-2.219,0,1.87))
    plate('V · rear',-2.352,-1,'HY 6321',.709)
    mirrors('V · hinged mirrors',False)
    driver_station('V · RHD',2.103,-.391,.432,.75)
    h=G('V · interior bulkhead, bench and front seats')
    for x,z in [(1.291,.771),(.126,.721)]:
        for y in [-.396,.396]:
            h.rect((x,y,z),(.444,.534,.119),'ClothGrey',.08)
            h.rect((x-.217,y,z+.347),(.107,.501,.686),'ClothGrey',.081,0,rot=(0,-.127,0))
            h.rect((x-.27,y,z+.712),(.126,.249,.17),'GreySeal',.051,0)
            h.rod((x,y,.387),(x,y,z),.062,'Gunmetal')
            h.truss((x-.151,y+.203,z+.689),(x-.146,y-.222,z+.066),.039,.015,'Rubber')
    h.rect((-.291,0,1.143),(.03,1.503,1.34),'DriverGlass',.086,0)
    for j in range(12):h.rod((-.269,-.651+j*.118,.839),(-.269,-.651+j*.118,1.743),.007,'Gunmetal',8)
    h.rect((1.993,0,1.084),(.227,1.443,.128),'Gunmetal',.049)
    h.write(.004)


def post(g,height,r=.058,off=(0,0),foot=True):
    x,y=off
    if foot:
        g.rect((x,y,.021),(r*4.14,r*4.14,.042),'Galvanised',r*.41)
        for i in [-1,1]:
            for j in [-1,1]:g.nut((x+i*1.44*r,y+j*1.44*r,.042),(0,0,1),max(.009,r*.245))
    g.lathe((x,y,0),(0,0,1),[(.014,r*1.44),(.055,r*1.43),(.087,r*1.23),(.236,r*1.13),(.268,r),(height-.071,r*.96),(height-.026,r*.966),(height-.018,r),(height-.005,r*.91),(height,r*.43)],'Post',26)
    for z in [.087,.265]:g.torus((x,y,z),(0,0,1),r*(1.21 if z<.2 else 1.01),.0042,'Steel',24,6)
def clamp(g,y,z,r=.058,x=0):
    g.cyl((x,y,z),r+.008,.038,'Silver',2,20)
    g.rect((x-.052,y,z),(.055,r*2+.04,.033),'Galvanised',.008)
    for s in (-1,1):g.nut((x-.028,y+s*(r+.009),z),(1,0,0),.008)
def visor(g,y,z,r,ext):
    # Matched C-section visor has side cheeks, a rolled lip, and an open bottom.
    def point(t,q,rad):
        return (-.35-q*ext*(.872+.128*sin(t)),y+rad*cos(t),z+rad*sin(t))
    angles=lin(-.435,pi+.435,34)
    a=[(0,r),(.94,r+.006),(1,r+.009),(1,r+.013),(.94,r+.01),(0,r+.004)]
    g.strips([[point(t,q,rad) for q,rad in a] for t in angles],'TL Black')
    g.path([point(t,1,r+.011) for t in angles],.0022,'Gunmetal',7)
def dot_face(g,x,y,z,r,k):
    q=[(x,y+r*cos(i*tau/7),z+r*sin(i*tau/7)) for i in range(6,-1,-1)]
    g.add(q,[tuple(range(7))],k)
def signals(ped=False):
    count=2 if ped else 3;dia=.3 if ped else .2;r=dia*.5
    base=2.301 if ped else 2.479;step=dia+.074;mid=base+(count-1)*step*.5
    height=base+(count-1)*step+r+.201
    tag='P' if ped else 'T'
    proto('PedSignal' if ped else 'TrafficLight','行人過路燈 · 300 mm · 通行' if ped else '三色行車燈 · 200 mm · 停車','-X',{'lens_centre_m':[round(base+i*step,4) for i in range(count)],'nominal_diameter_m':dia})
    support=G(tag+' · galvanised mount')
    post(support,height,.059)
    support.rect((-.058,0,.647),(.022,.079,.39),'Steel',.033,0)
    support.rect((-.073,0,.645),(.011,.067,.36),'Post',.028,0)
    for z in (.482,.799):support.nut((-.08,0,z),(-1,0,0),.006)
    for z in [base-r-.076,height-.117]:
        clamp(support,0,z)
        support.truss((-.08,0,z),(-.211,0,z),.048,.039,'Steel')
        support.cyl((-.201,0,z),.043,.079,'Gunmetal')
        support.nut((-.201,0,z+.041),(0,0,1),.012)
    support.path([(-.055,0,base-.318),(-.089,0,base-.292),(-.124,0,base-.256),(-.142,0,base-.164),(-.204,0,base-.131)],.012,'Joint')
    support.write(.0014)
    w=dia+.112;h=count*step+.021
    if not ped:
        back=G('T · segmented contrast board')
        back.rect((-.186,0,mid),(.019,w+.246,h+.285),'TL Black',.066,0,n=8)
        back.rect((-.201,0,mid),(.013,w+.237,h+.277),'SignWhite',.063,0,n=8)
        back.rect((-.21,0,mid),(.011,w+.17,h+.208),'TL Black',.042,0,n=8)
        for i in (-1,1):
            for j in (-1,1):
                y=i*(w/2+.055);z=mid+j*(h/2+.061)
                back.nut((-.217,y,z),(-1,0,0),.008,'Gunmetal')
                back.rect((-.174,i*.148,z),(.037,.152,.028),'Gunmetal',.006)
        back.write(.0016)
    for index in range(count):
        z=base+step*index
        k=(['Ped · walk','Ped · stop'] if ped else ['TL · go','TL · wait','TL · stop'])[index]
        shell=G(tag+' · case '+str(index))
        shell.rect((-.204,0,z),(.132,w-.041,step-.004),'TL Black',.039,0,6)
        shell.rect((-.274,0,z),(.09,w-.025,step-.004),'Lacquer',.035,0,6)
        shell.rect((-.323,0,z),(.027,w-.007,step-.008),'Joint',.036,0,6)
        shell.rect((-.339,0,z),(.014,w-.012,step-.012),'TL Black',.033,0,6)
        for sy in (-1,1):
            for t in (-1,1):
                shell.nut((-.346,sy*(r+.013),z+t*(r+.002)),(-1,0,0),.006,'Steel','Gunmetal')
            shell.cyl((-.318,sy*(w*.5-.006),z+.032),.012,.103,'Gunmetal')
            shell.cyl((-.318,sy*(w*.5-.006),z+.032),.007,.119,'Silver')
        shell.cyl((-.353,0,z),r+.012,.032,'Joint',0,48)
        shell.cyl((-.371,0,z),r,.01,'Night',0,48)
        shell.torus((-.371,0,z),(-1,0,0),r+.002,.006,'Gunmetal',48,7)
        shell.write(.0017)
        hoods=G(tag+' · sun shield '+str(index));visor(hoods,0,z,r+.012,.248 if ped else .232);hoods.write()
        pixels=G('Emitter '+k)
        if not ped:
            pitch=.0135
            for i in range(-8,9):
                for j in range(-8,9):
                    y=(i+.5*(j%2))*pitch;dz=j*.8660254*pitch
                    if y*y+dz*dz<(.0925)**2:dot_face(pixels,-.377,y,z+dz,.0059,k)
        else:
            def in_segment(p,a,b,r):
                p,a,b=map(V,(p,a,b));d=b-a
                q=a+d*max(0,min(1,(p-a).dot(d)/d.length_squared))
                return (p-q).length<r
            # Facing -X means local +Y points left to a viewer.
            segments=[((.0,.05),(.0,-.014),.025),((.028,.044),(.039,-.009),.01),((-.028,.044),(-.039,-.009),.01),((.012,-.008),(.018,-.094),.012),((-.012,-.008),(-.018,-.094),.012)] if index==1 else [
            ((.016,.05),(-.008,-.008),.023),((.008,.048),(.042,.027),.011),((.042,.027),(.072,.044),.01),
            ((.002,.042),(-.033,.033),.012),((-.033,.033),(-.055,.004),.01),
            ((-.008,-.004),(.026,-.039),.015),((.026,-.039),(.061,-.085),.013),
            ((-.013,-.013),(-.029,-.066),.014),((-.027,-.066),(-.068,-.087),.012)]
            for i in range(-17,18):
                for j in range(-20,21):
                    y=i*.00585;dz=j*.00585
                    if (y-(.029 if index==0 else 0))**2+(dz-.092)**2<.022**2 or any(in_segment((y,dz),a,b,d) for a,b,d in segments):
                        dot_face(pixels,-.377,y,z+dz,.0028,k)
        ob=pixels.write(0,(-.377,0,z),False)
        ob['Emitter']=k;ob['individual_diode_count']=len(pixels.f)
        face=G(tag+' · polycarbonate lens '+str(index))
        face.lathe((-.378,0,z),(-1,0,0),[(.0,r),(.003,r*.92),(.006,r*.761),(.008,r*.53),(.01,r*.21)],'Lens',48)
        face.write()
    if ped:
        g=G('P · raised crossing button and tactile matrix')
        for z in [1.03,1.225]:clamp(g,0,z)
        g.rect((-.121,0,1.123),(.13,.157,.302),'TL Black',.029,0)
        g.rect((-.171,0,1.123),(.091,.149,.292),'Button',.029,0)
        g.rect((-.219,0,1.192),(.016,.125,.123),'Joint',.019,0)
        g.cyl((-.235,0,1.084),.047,.043,'Gunmetal',0,N=32)
        g.cyl((-.257,0,1.084),.039,.009,'Silver',0,N=32)
        g.cyl((-.262,0,1.084),.033,.007,'Button',0,N=32)
        for y in [-.028,-.014,0,.014,.028]:
            g.rect((-.267,y,1.084),(.004,.006,.046-.842*abs(y)),'Buff',.0024,0)
        for j in range(8):g.rect((-.219,0,.996+j*.005),(.009,.062,.002),'Lacquer')
        g.write(.0013)
        o=G('P · call confirmation')
        textmesh(o,'按掣',(-.228,0,1.214),(-1,0,0),.097,.042,'Display')
        textmesh(o,'PRESS',(-.228,0,1.165),(-1,0,0),.088,.022,'SignWhite')
        o.write(0,recalc=False)


def road_signs():
    proto('RoadSign','中環碼頭／金鐘 · 雙語方向指示','-X',{'face_width_m':3.18,'face_height_m':1.742,'lower_clearance_m':2.387,'layout':'illustrative destination directions'})
    a=G('S · uprights and rear channels')
    for y in [-1.015,1.015]:
        post(a,4.097,.053,(0,y))
        for z in (2.573,3.047,3.469,3.938):
            clamp(a,y,z,.053)
    for z in (2.573,3.047,3.469,3.938):
        a.rect((-.102,0,z),(.058,3.047,.024),'Galvanised',.008)
        a.rect((-.113,0,z),(.014,3.034,.083),'Silver',.006)
        for y in [-1.493,-1.234,-.776,-.417,0,.417,.776,1.234,1.493]:a.nut((-.104,y,z+.024),(1,0,0),.009)
    a.rect((-.137,0,3.258),(.037,3.18,1.742),'Silver',.123,0,n=12)
    a.rect((-.158,0,3.258),(.01,3.157,1.717),'SignBlue',.114,0,n=12)
    a.rect((-.164,0,3.258),(.005,3.105,1.663),'SignWhite',.104,0,n=12)
    a.rect((-.167,0,3.258),(.004,3.036,1.597),'SignBlue',.081,0,n=12)
    a.rect((-.171,0,3.255),(.007,3.078,.036),'SignWhite')
    a.write(.0013)
    t=G('S · HK bilingual direction cut vinyl')
    textmesh(t,'Central Piers',(-.171,-.241,3.826),(-1,0,0),1.961,.215,'SignWhite',.003)
    textmesh(t,'中環碼頭',(-.171,-.241,3.489),(-1,0,0),1.083,.273,'SignWhite',.093)
    textmesh(t,'Admiralty',(-.171,-.126,3.012),(-1,0,0),1.577,.218,'SignWhite',.005)
    textmesh(t,'金鐘',(-.171,-.126,2.671),(-1,0,0),.538,.251,'SignWhite',.116)
    p=[(-.309,-.041),(.034,-.041),(.034,-.156),(.316,0),(.034,.156),(.034,.041),(-.309,.041)]
    for y,z,angle in [(1.123,3.669,0),(1.119,2.85,pi*.5)]:t.poly(rel(rotate2(p,angle),y,z),'SignWhite',.002,0,-.171)
    t.write(0,recalc=False)
    for key,kind in [('NoEntry','禁止駛入'),('KeepLeft','靠左駛行')]:
        proto(key,kind,'-X')
        keep=key=='KeepLeft'
        g=G('S · '+key+' circular plate');z=1.485 if keep else 2.41
        post(g,z+.244,.038)
        for h in (z-.167,z+.167):
            clamp(g,0,h,.038)
            g.rect((-.086,0,h),(.043,.471,.049),'Galvanised')
        g.cyl((-.119,0,z),.31,.028,'Galvanised',0,56)
        g.cyl((-.135,0,z),.304,.009,'SignWhite',0,64)
        g.cyl((-.142,0,z),.286,.006,'SignBlue' if keep else 'SignRed',0,64)
        g.torus((-.118,0,z),(-1,0,0),.31,.006,'Silver',64,8)
        if keep:
            g.poly(rel([(x*.739,y*.746) for x,y in p],0,z),'SignWhite',.004,0,-.148)
            g.rect((-.094,0,.992),(.034,.623,.242),'Silver',.014,0)
            g.rect((-.114,0,.992),(.012,.611,.23),'Night',.011,0)
            for yy in (-.157,.108):
                g.poly(rel([(-.099,.115),(.005,.115),(.119,0),(.005,-.115),(-.099,-.115),(.011,0)],yy,.992),'SignWhite',.006,0,-.125)
        else:g.rect((-.149,0,z),(.007,.46,.109),'SignWhite',.007,0)
        g.write(.0014)
    proto('StreetName','民耀街 · Man Yiu Street · 街名牌','-X')
    g=G('S · street blade mount')
    post(g,2.834,.037)
    for z in [2.501,2.701]:
        clamp(g,0,z,.037)
        g.rect((-.089,0,z),(.032,1.023,.028),'Steel')
    g.rect((-.117,0,2.603),(.033,1.28,.39),'Joint',.034,0)
    g.rect((-.136,0,2.603),(.007,1.256,.369),'SignWhite',.026,0)
    g.write(.001)
    t=G('S · Man Yiu Street')
    textmesh(t,'Man Yiu Street',(-.14,0,2.69),(-1,0,0),1.067,.097,'Night')
    textmesh(t,'民耀街',(-.14,0,2.526),(-1,0,0),.473,.135,'Night',.137)
    t.write(0,recalc=False)
def lamp(twin=True):
    proto('StreetLamp' if twin else 'StreetLampSingle','民光街雙臂拋光鋼燈柱' if twin else '民光街單臂燈柱','±Y' if twin else '-Y',{'optical_axis':'-Z'})
    body=G('L · conical mast and maintenance hatch')
    post(body,.734,.094)
    body.rod((0,0,.264),(0,0,9.328),.095,'Post',26,.051)
    body.cyl((0,0,9.337),.057,.048,'Gunmetal',2,22)
    body.cyl((0,0,9.366),.059,.017,'Post',2,22)
    body.rect((-.094,0,1.089),(.009,.114,.579),'Steel',.049,0)
    body.rect((-.101,0,1.089),(.007,.094,.551),'Post',.044,0)
    for z in (.865,1.306):body.nut((-.106,0,z),(-1,0,0),.008)
    body.cyl((0,0,2.817),.094,.047,'Galvanised')
    body.rect((-.097,0,2.795),(.021,.177,.09),'SignWhite',.006,0)
    body.write(.0015)
    t=G('L · asset tag')
    textmesh(t,'57481',(-.108,0,2.795),(-1,0,0),.143,.053,'Night')
    t.write(0,recalc=False)
    for s in ((-1,1) if twin else (-1,)):
        a=G('L · swept arm and vented head '+str(s))
        a.path([(0,0,9.192),(0,.137*s,9.204),(0,.313*s,9.24),(0,1.43*s,9.452),(0,1.633*s,9.471),(0,2.141*s,9.471)],.042,'Post',16)
        a.rod((0,1.888*s,9.471),(0,2.061*s,9.471),.058,'Steel',18)
        for y in [1.917,2.028]:a.nut((0,y*s,9.526),(0,0,1),.01)
        a.strips([[(x,(y+2.342)*s,z) for x,y in rr(w,l,r,8)] for w,l,r,z in [(.284,.723,.121,9.398),(.352,.793,.154,9.422),(.372,.823,.174,9.45),(.362,.798,.161,9.493),(.284,.73,.136,9.533),(.154,.572,.072,9.551)]],'Silver')
        a.rect((0,s*2.342,9.4),(.307,.722,.034),'Gunmetal',.141)
        a.rect((0,s*2.434,9.381),(.267,.49,.013),'Opal',.104)
        for i in range(6):
            for j in range(3):
                a.rect((.064*(j-1),s*(2.272+i*.064),9.371),(.045,.046,.009),'RoadLED',.013)
        for j in range(7):a.rect((0,s*(2.059+j*.041),9.554),(.185,.014,.015),'Steel',.005)
        a.write(.002)



def drains():
    proto('Gully','GA1-450 類路邊雨水口 · 方鑄鐵篦子、活動鉸鏈、積水槽','+X',{'mount':'surface overlay or 0.458 m square opening','nominal_clear_m':.45})
    g=G('G · rebates and chamber')
    g.rect((0,0,-.082),(.523,.523,.023),'Night',.017)
    g.rect((0,0,.002),(.484,.484,.002),'Night',.007)
    g.rect((0,0,.0035),(.429,.421,.0011),'Joint',.008)
    for s in [-1,1]:
        for axis in [0,1]:
            g.rect((s*.244 if axis==0 else 0,s*.244 if axis==1 else 0,-.04),(.034 if axis==0 else .454,.523 if axis==0 else .034,.096),'Iron',.006)
            g.rect((s*.216 if axis==0 else 0,s*.216 if axis==1 else 0,-.013),(.017 if axis==0 else .416,.451 if axis==0 else .017,.046),'WetIron',.003)
            g.rect((s*.232 if axis==0 else 0,s*.232 if axis==1 else 0,.0068),(.005 if axis==0 else .451,.451 if axis==0 else .005,.0021),'Oxide',.001)
    g.write(.0013)
    a=G('G · grate, cast ribs and lifting knuckles')
    for j in range(-5,6):
        y=.0395*j
        a.rect((0,y,-.01),(.421,.014,.038),'Iron',.004)
        a.rect((0,y,.009),(.415,.013,.004),'WetIron',.003)
        for x in (-.164,-.116,-.068,.068,.116,.164):
            a.rect((x,y,.0111),(.026,.009,.002),'Iron',.002,rot=(0,0,.175*(-1)**j))
    for x in (-.095,.095):a.rect((x,0,-.011),(.017,.423,.037),'Iron',.005)
    a.rect((0,0,-.003),(.041,.416,.026),'WetIron',.006)
    for j in range(-8,9):a.rect((0,.022*j,.0105),(.028,.008,.0028),'Iron',.002,rot=(0,0,-.453))
    for sy in (-1,1):
        a.cyl((-.222,.155*sy,-.006),.019,.072,'Iron',1,N=20)
        a.cyl((-.222,.155*sy,-.006),.011,.084,'WetIron',1,N=18)
        a.nut((.239,.209*sy,.007),(0,0,1),.008,'Iron','Oxide')
        for i in range(16):
            a.rect((-.192+i*.025,.243*sy,.0085),(.011,.018,.0017),'WetIron',.003,rot=(0,0,sy*.46))
    a.write(.0008,(-.222,0,-.006))
    proto('Fence','路邊鍍鋅行人欄杆 · 兩米重複段','+X',{'pitch_m':2.0})
    g=G('R · crowd rail with welded infill')
    for x in [-.976,.976]:
        post(g,1.064,.023,(x,0),False)
        g.cyl((x,0,.026),.048,.052,'Steel')
        for z in [.215,.905]:g.cyl((x,0,z),.028,.056,'Steel')
    for z,r in [(.215,.016),(.905,.016),(1.064,.024)]:
        g.rod((-.976,0,z),(.976,0,z),r,'Galvanised',14)
    for j in range(18):g.rod((-.893+j*.105,0,.217),(-.893+j*.105,0,.907),.006,'Galvanised',8)
    for x in [-.944,.944]:
        for z in [.215,.905]:
            g.rect((x,0,z),(.044,.044,.053),'Silver',.004)
            for s in (-1,1):g.nut((x,.022*s,z),(0,s,0),.006)
    g.write(.0011)

def stripe(g,p,q,w,mat='PaintWhite',base=.001):
    # Physical thermoplastic relief with slightly irregular edge shrinkage.
    a,b=V(p),V(q);n=(b-a).normalized();cross=V((-n.y,n.x));L=(b-a).length;N=max(2,round(L/.225))
    path=[]
    for s in (1,-1):
        for i in range(N+1):
            t=i/N if s>0 else 1-i/N
            path.append(tuple(a.lerp(b,t)+s*cross*(w*.5-rng.uniform(.0001,.0019))))
    g.poly(path,mat,.0029,2,base+.00145)
def markings():
    proto('Zebra','燈控過路處 · 雙排路釘及黃色橫條，跨街 7 m','+X',{'road_width_m':7.,'marking_width_m':3.75,'crossing_axis':'Y'})
    g=G('RM · green-man crossing')
    for j in range(-4,5):
        y=j*.739
        stripe(g,(-1.636,y),(1.636,y),.314,'PaintYellow')
    for side in (-1,1):
        for j in range(13):
            y=-3.195+.5325*j
            g.rect((1.825*side,y,.003),(.099,.099,.005),'PaintWhite',.01)
            g.rect((1.825*side,y,.006),(.081,.081,.002),'SignWhite',.008)
    g.write(.00068)
    proto('LineDoubleYellow','路邊雙黃線 · 六米段','+X',{'pitch_m':6.})
    g=G('RM · double yellow')
    for y in (-.099,.099):stripe(g,(-3.,y),(3.,y),.1,'PaintYellow')
    g.write(.00055)
    proto('LaneArrow','車道直行箭嘴 · 四米段','+X')
    g=G('RM · straight arrow')
    g.poly([(-2.,-.084),(.531,-.084),(.461,-.317),(2.,0),(.461,.317),(.531,.084),(-2.,.084)],'PaintWhite',.003,2,.0026)
    g.write(.00068)
    proto('BoxJunction','路口黃色方格 · 7 × 7 m','+X')
    g=G('RM · perimeter and diagonal yellow stripes')
    for sign in [-1,1]:
        stripe(g,(-3.499,3.427*sign),(3.499,3.427*sign),.147,'PaintYellow')
        stripe(g,(3.427*sign,-3.356),(3.427*sign,3.356),.147,'PaintYellow')
        for offset in (-4.9,-2.45,0,2.45,4.9):
            lo=max(-3.32,-3.32+offset);hi=min(3.32,3.32+offset)
            stripe(g,(lo,sign*(lo-offset)),(hi,sign*(hi-offset)),.115,'PaintYellow',.0009+.0005*(sign+1))
    g.write(.00055)
    proto('StopLine','停車線 · 單車道 3.5 m','+X')
    g=G('RM · stop line');stripe(g,(0,-1.75),(0,1.75),.235,'PaintWhite');g.write(.0005)
    proto('LaneDash','車道分隔虛線 · 單段','+X',{'pitch_m':5.})
    g=G('RM · interrupted lane line');stripe(g,(-1,0),(1,0),.1,'PaintWhite');g.write(.0005)

def construct():
    bus();van();signals();signals(True);road_signs();lamp();lamp(False);drains();markings()
construct()


def overview():
    data={}
    for name,(scene,col) in SCENES.items():
        scene.view_layers[0].update()
        unique={ob.data for ob in col.objects}
        bb=np.array([tuple(ob.matrix_world@V(k)) for ob in col.objects for k in ob.bound_box])
        assert np.all(np.isfinite(bb))
        lo=bb.min(0);hi=bb.max(0)
        ng=sum(len(ob.data.polygons) for ob in col.objects)
        nt=sum(len(ob.data.loop_triangles) for ob in col.objects)
        info={'description':col['Description'],'axis_blender':col['Orientation'],'bounds_min_m':lo.round(5).tolist(),'bounds_max_m':hi.round(5).tolist(),'bounds_size_m':(hi-lo).round(5).tolist(),'objects':len(col.objects),'unique_meshes':len(unique),'polygons':ng,'base_triangles':nt,'unique_base_triangles':sum(len(m.loop_triangles) for m in unique)}
        data[name]=info
        print(name,info['bounds_size_m'],info['objects'],ng,nt,'minZ',lo[2],flush=True)
    (ROOT/'manifest.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
    return data
MANIFEST=overview()
for k,m in MT.items():
    if k in ['TL · stop','TL · wait','TL · go','Ped · stop','Ped · walk']:
        m.name={'TL · stop':'TR_Stop','TL · wait':'TR_Wait','TL · go':'TR_Go','Ped · stop':'TR_PedStop','Ped · walk':'TR_PedWalk'}[k]
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Traffic.blend'),compress=True)
print('Saved',round(time.time()-START,3),'s',flush=True)


sys.path.insert(0,str(ROOT))
from web_mesh import traffic_export
traffic_export(SCENES,ROOT)

