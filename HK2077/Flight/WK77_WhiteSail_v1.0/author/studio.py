"""Shared metric authoring API. All design modules supply local x, y, z-up metres.
No part of this file runs on the client. Studio records full-resolution Blender
geometry and product metadata before we batch the game assets."""
import bpy, math, random, os, json
from math import *
from mathutils import Vector, Matrix
from pathlib import Path
from layout import ROOT,sections
from collections import defaultdict
# sRGB base colour, metal, perceptual roughness, emission multiplier, opacity
palette={
 'ivory':('e7dac2',.02,.32,0,1),'onyx':('edcb92',.04,.24,.32,1),
 'travertine':('bfae94',.03,.41,0,1),'bronze':('9c6c3d',.83,.32,0,1),
 'gold':('e1af64',.87,.24,0,1),'steel':('516173',.83,.31,0,1),
 'nickel':('b9c5cc',.79,.22,0,1),'black':('28252a',.45,.31,0,1),
 'glass':('a3cad8',.18,.09,0,.19),'darkglass':('223347',.39,.16,0,1),
 'oak':('694331',.01,.37,0,1),'leather':('884527',.0,.48,0,1),
 'marble':('e6e1d5',.03,.23,0,1),'floor':('363639',.07,.15,0,1),
 'slate':('434246',.02,.4,0,1),'warm':('ffd190',.0,.33,3.9,1),
 'white':('fff4dc',0,.29,2.4,1),'amber':('ff9e43',.0,.2,2.5,1),'honey':('ffb654',.0,.21,3.2,1),
 'cyan':('6fe5fc',.0,.24,2.6,1),'red':('d51b25',.31,.28,.18,1),
 'leaf':('496039',.0,.59,0,1),'moss':('7e904d',0,.68,0,1),
 'bark':('513a2b',.0,.71,0,1),'shadow':('16171c',.02,.74,0,1),
 'ceiling':('514035',.16,.57,0,1),'pearl':('f1f2f3',.29,.24,0,1),
 'office':('263b57',.31,.17,0,1),'terminal':('a97338',.22,.18,.20,1),
 'ruby':('ff0c18',.13,.22,2.2,1),'graphite':('2e3741',.68,.36,0,1),
 'titanium':('adb1bd',.72,.28,0,1),'screen':('0f2f42',.25,.21,.12,1),
 'cherry':('951f25',.28,.31,0,1),'aluminium':('c1c7cf',.68,.33,0,1),
}
def lin(h):
    def v(x):
        f=int(x,16)/255
        return f/12.92 if f<=.04045 else ((f+.055)/1.055)**2.4
    return [v(h[i:i+2]) for i in (0,2,4)]
def _bucket():return ([],[],[])
blocks=defaultdict(_bucket)
lights=defaultdict(list)
_current=['none','default','']
def section(name):
    if name not in sections: raise ValueError('Undefined section '+name)
    _current[:]=[name,'Structure','']
def group(name,rig=''):
    _current[1:]=[name,rig or '']
def down(x,y,z,power=1,radius=3):
    lights[_current[0]].append([x,y,z,power,radius])
def mesh(mat,verts,faces,smooth=False,bevel=0):
    if mat not in palette:raise ValueError('Unknown material '+str(mat))
    if _current[0]=='none': raise ValueError('select a section first')
    v,f,s=blocks[(*_current,mat,round(bevel,6))]
    k=len(v);v.extend([tuple(p) for p in verts])
    for j,indices in enumerate(faces):
        ii=tuple(k+i for i in indices)
        if len(ii)<3 or len(set(ii))<3:continue
        f.append(ii);s.append(bool(smooth[j]) if isinstance(smooth,(list,tuple)) else bool(smooth))
def face(mat,points):
    points=list(points)
    if len(points)>2 and points[0]==points[-1]:points.pop()
    if len(points)>=3:mesh(mat,points,[range(len(points))])
def _prismfaces(n):
    return [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
def prism(mat,xy_points,zlo,zhi,bevel=0):
    pts=list(xy_points)
    if pts[0]==pts[-1]:pts.pop()
    if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
    mesh(mat,[(a,b,z) for z in sorted((zlo,zhi)) for a,b in pts],_prismfaces(len(pts)),bevel=bevel)
_C=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
_F=_prismfaces(4)
def _cuboid(mat,o,sx,sy,sz,bevel):
    mesh(mat,[o+x*sx+y*sy+z*sz for x,y,z in _C],_F,bevel=bevel)
def box(mat,center,size,bevel=0,rot=0):
    x,y,z=[abs(v)*.5 for v in size]
    if min(x,y,z)<1e-7: return
    M=(Matrix.Rotation(rot,3,'Z') if isinstance(rot,(int,float)) else rot)
    _cuboid(mat,Vector(center),M@Vector((x,0,0)),M@Vector((0,y,0)),M@Vector((0,0,z)),min(.91*min(x,y,z),bevel))
def _axes(a,b):
    u=(b-a).normalized()
    p=u.cross(Vector((0,0,1))) if abs(u.z)<.99999 else Vector((1,0,0))-u*u.x
    p.normalize()
    return p,u.cross(p)
def beam(mat,a,b,w,d=None,bevel=0):
    a,b=Vector(a),Vector(b);d=d if d is not None else w
    if (b-a).length<1e-6:return
    p,q=_axes(a,b)
    _cuboid(mat,(a+b)/2,p*w*.5,q*d*.5,(b-a)*.5,min(bevel,.45*min(w,d,(b-a).length)))
def rod(mat,a,b,r,n=12,r2=None):
    a,b=Vector(a),Vector(b);n=int(max(3,n))
    if (b-a).length<1e-7:return
    p,q=_axes(a,b)
    ring=[p*cos(i*tau/n)+q*sin(i*tau/n) for i in range(n)]
    v=[o+u*rr for o,rr in ((a,r),(b,r2 if r2 is not None else r)) for u in ring]
    mesh(mat,v,_prismfaces(n),[False,False]+[True]*n)
def cyl(mat,center,r,h,n=24,r2=None):
    v=Vector(center);d=Vector((0,0,h*.5))
    rod(mat,v-d,v+d,r,n,r2)
def ellipsoid(mat,center,radii,n=12,m=6):
    x,y,z=center;rx,ry,rz=radii
    n=max(3,int(n));m=max(2,int(m))
    v=[(x+rx*cos(tau*i/n)*sin(pi*j/m),y+ry*sin(tau*i/n)*sin(pi*j/m),z-rz*cos(pi*j/m)) for j in range(1,m) for i in range(n)]
    lo=len(v);hi=lo+1;v.extend([(x,y,z-rz),(x,y,z+rz)])
    f=[]
    for i in range(n):
        k=(i+1)%n
        f.extend([(lo,k,i),(hi,(m-2)*n+i,(m-2)*n+k)])
        for j in range(m-2):f.append((j*n+i,j*n+k,j*n+k+n,j*n+i+n))
    mesh(mat,v,f,True)
def tube(mat,points,r,n=8,closed=False):
    pts=[]
    for x in points:
        v=Vector(x)
        if not pts or (v-pts[-1]).length>1e-6:pts.append(v)
    if len(pts)<2:return
    if (pts[0]-pts[-1]).length<1e-6:pts.pop();closed=True
    count=len(pts);vs=[];fs=[]
    p,_=_axes(pts[0],pts[1])
    for j,o in enumerate(pts):
        pre=pts[(j-1)%count] if closed or j else o
        post=pts[(j+1)%count] if closed or j<count-1 else o
        d=((o-pre).normalized()+(post-o).normalized()).normalized()
        p=(p-d*p.dot(d)).normalized();q=d.cross(p)
        vs.extend([o+r*(p*cos(i*tau/n)+q*sin(i*tau/n)) for i in range(n)])
        if j<count-1 or closed:
            a=j*n;b=((j+1)%count)*n
            fs.extend([(a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n)])
    sm=[True]*len(fs)
    if not closed:
        fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]);sm.extend([False]*2)
    mesh(mat,vs,fs,sm)
_fonts={}
def text3(mat,string,center,size,rot=0,depth=.01,spacing=1.05,font='sans'):
    # Font glyphs are converted to editable mesh. Fonts themselves stay external.
    file={'serif':'Times New Roman','sans':'Arial','bold':'Arial Bold','italic':'Arial Bold Italic','heavy':'Arial Black','sign':'DIN Alternate Bold','narrow':'DIN Condensed Bold','cjk':'Arial Unicode'}.get(font,font)
    if any(ord(c)>256 for c in string) and not Path(file).exists():file='Arial Unicode'
    candidates=[Path(file),Path('/System/Library/Fonts/Supplemental/'+file+'.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVu'+('Serif' if font=='serif' else 'Sans')+'.ttf')]
    path=next((p for p in candidates if p.is_file()),None)
    crv=bpy.data.curves.new('Outline','FONT')
    if path:
        if file not in _fonts:_fonts[file]=bpy.data.fonts.load(str(path))
        crv.font=_fonts[file]
    crv.body=string;crv.size=size;crv.align_x='CENTER';crv.align_y='TOP_BASELINE'
    crv.space_character=spacing;crv.extrude=depth/2;crv.resolution_u=5;crv.fill_mode='BOTH'
    ob=bpy.data.objects.new('type',crv);bpy.context.scene.collection.objects.link(ob)
    geo=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    R=Matrix.Rotation(rot,3,'Z')@Matrix.Rotation(pi*.5,3,'X');v=Vector(center)
    mesh(mat,[(R@p.co)+v for p in geo.vertices],[tuple(p.vertices) for p in geo.polygons])
    ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(crv)
