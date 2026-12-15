"""28 / Central. Parametric HK harbour office, x right, y towards glazing, z up.

Python 3.13, numpy, Pillow and bpy 5.2.1. No source artwork, fonts, network,
render or image capture required. One unit is one metre. Run in a fresh Python
process. --check inspects geometry and interaction points without importing bpy.
"""
from __future__ import annotations
import os, sys, time, json, math, struct, tempfile, hashlib, argparse
from pathlib import Path
from math import tau, pi, sin, cos, sqrt, radians as rad
for flag in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS',
             'OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','TBB_NUM_THREADS'):
    os.environ[flag]='1'
import numpy as np

# One definition for both the editable scene and the light Three.js version.
# The three.js parent may rotate and translate the complete GLB as a unit.
OUT = Path(__file__).resolve().parent
WEB = False
PARTS = {}
SEATS = []
PROPS = {}
HULLS = []
AREAS = []
RNG = np.random.default_rng(2801)

# Hex values are encoded sRGB. Other channels are linear.
COLOURS = {
 'WarmWhite':('e5e2d9',.62,0), 'Ivory':('f1eee3',.36,0),
 'Plaster':('d9d8d2',.79,0), 'Reveal':('30383c',.64,0),
 'Mineral':('aeb3b1',.66,0), 'Slate':('475158',.52,0),
 'StoneEdge':('b8b6ac',.67,0), 'Ceramic':('e1d9c8',.24,0),
 'Black':('181c20',.54,0), 'Recess':('11171c',.74,0),
 'Tungsten':('464d53',.30,.58), 'Steel':('a7adb1',.27,.73),
 'Pewter':('7d8385',.31,.62), 'Champagne':('bd9a68',.29,.77),
 'Polished':('d5d2c9',.19,.87), 'Bronze':('836142',.32,.63),
 'SilkBronze':('a4774a',.33,.65), 'DarkOak':('523524',.49,0),
 'Amber':('a7693c',.51,0), 'Cork':('98663d',.65,0),
 'Cognac':('965335',.49,0), 'Tan':('bd8051',.44,0),
 'Tobacco':('70442e',.44,0), 'Salt':('c4c0b4',.76,0),
 'Teal':('295359',.58,0), 'Ink':('162d3c',.51,0),
 'Oxford':('233d4b',.66,0), 'Ocean':('426573',.64,0),
 'Boucle':('c6bba6',.82,0), 'Mushroom':('9e9280',.76,0),
 'Petrol':('1d4148',.49,0), 'Piping':('61767a',.69,0),
 'GeoBlue':('496774',.67,0), 'Mist':('97abaa',.63,0),
 'Oyster':('dbd3c4',.61,0), 'Persimmon':('b4623c',.60,0),
 'Dust':('827866',.69,0), 'Page':('eee9dc',.78,0),
 'Clay':('a45843',.75,0), 'Well':('242d33',.62,0),
 'MetalEdge':('9b9e9d',.27,.67), 'Keycap':('363d45',.38,0),
 'Cable':('1f2226',.58,0), 'Keyboard':('202930',.42,.32),
 'Coffee':('40231a',.22,0), 'Crema':('a16739',.50,0),
 'Soil':('402d23',.91,0), 'Bark':('614a36',.86,0),
 'Moss':('4b673e',.79,0), 'Leaf':('285342',.48,0),
 'Jade':('346149',.53,0), 'LeafLight':('52734c',.46,0),
 'Sprout':('829555',.61,0), 'LeafVein':('65814b',.63,0),
 'DeepLeaf':('1e4035',.50,0), 'Felt':('465761',.85,0),
 'Leather':('273238',.51,0), 'PaperEdge':('b0aa96',.65,0),
 'Citrus':('c28649',.56,0), 'Lacquer':('253846',.28,.06),
 'BlueSteel':('526975',.31,.48),'Signal':('88b2a6',.36,.12),
 'Walnut':('865132',.45,0),'Terrazzo':('c5c2b8',.48,0),
 'Carpet':('505e65',.84,0),'AshRug':('9c9588',.88,0),
 'WhiteStone':('d4cdc2',.35,0),'Saddle':('904f31',.51,0),
 'Glass':('b0d5da',.13,.11),'Etch':('d4e3df',.48,0),
 'Water':('aac8cd',.17,.13),'Display':('101b24',.37,.03),
 'LightWarm':('ffdeab',.44,0),'LightCool':('fff4df',.46,0),
 'LightTask':('ffedcd',.47,0),'Pilot':('d8ac5e',.39,.04)
}
TRANSPARENT={'Glass':.085,'Etch':.44,'Water':.25}
EMISSION={'LightWarm':2.1,'LightCool':1.6,'LightTask':2.8,'Pilot':1.0}
TEXTURED={'Walnut':(2.40,1.25),'Terrazzo':(2.20,2.20),'Carpet':(1.50,1.50),
          'AshRug':(1.23,1.23),'WhiteStone':(2.70,1.35),'Saddle':(.27,.27)}
SPECIAL=set(TRANSPARENT)|set(EMISSION)|set(TEXTURED)|{'Display'}

def axis(p):
    return [round(float(p[0]),6),round(float(p[2]),6),round(float(-p[1]),6)]
def vec(p):
    return [round(float(t),6) for t in p]
def paired(p):
    return {'blender':vec(p),'three':axis(p)}
def yaw2(a):
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1.]])
def unit(p):
    q=np.asarray(p,float)
    return q/max(float(np.linalg.norm(q)),1.e-14)
def quality(low,high):
    return low if WEB else high
def arc(n):
    return [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
def register(name,kind,x,y,dx,dy,z0=0.,z1=1.,angle=0.):
    HULLS.append(dict(name=name,kind=kind,center=paired((x,y,(z0+z1)/2)),
         size_blender=vec((dx,dy,z1-z0)),size_three=vec((dx,z1-z0,dy)),
         yaw=round(float(angle),8)))
def lamp(name,p,target,w,h,colour,watts):
    AREAS.append(dict(name=name,position=paired(p),target=paired(target),
                      width=w,height=h,colour=colour,watts=watts))

class Part:
    """Object-space geometry, explicit pivot and optional mesh instancing."""
    def __init__(self,name,group,p=(0.,0.,0.),angle=0.,source=None,role=''):
        assert name not in PARTS, name
        self.name=name
        self.group=group
        self.origin=np.asarray(p,dtype=float)
        self.yaw=float(angle)
        self.source=source
        self.vertices=[]
        self.faces=[]
        self.mat=[]
        self.smooth=[]
        self.role=role
        PARTS[name]=self
    def world(self,p):
        return self.origin+yaw2(self.yaw)@np.array(p,dtype=float)
    def clone(self,name,p,angle):
        return Part(name,self.group,p,angle,self.name,self.role)
    def face(self,indices,mat,smooth=False):
        self.faces.append(tuple(indices));self.mat.append(mat);self.smooth.append(smooth)
    def poly(self,pts,mat):
        b=len(self.vertices);self.vertices.extend(pts)
        self.face(range(b,b+len(pts)),mat)
    def rings(self,rings,mat,smooth=True,closed=False,cap=True):
        b=len(self.vertices);n=len(rings[0]);m=len(rings)
        for r in rings:self.vertices.extend(r)
        for j in range(m if closed else m-1):
            lo=b+j*n;hi=b+((j+1)%m)*n
            for i in range(n):
                k=(i+1)%n
                self.face((lo+i,lo+k,hi+k,hi+i),mat,smooth)
        if cap and not closed:
            self.face(range(b+n-1,b-1,-1),mat)
            self.face(range(b+(m-1)*n,b+m*n),mat)
    def box(self,p,d,mat,ang=0.):
        x,y,z=p;hx,hy,hz=(u*.5 for u in d)
        assert min(hx,hy,hz)>0,(self.name,p,d)
        C=cos(ang);S=sin(ang)
        corners=[(x+C*u-S*v,y+S*u+C*v) for u,v in
                 ((-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy))]
        self.rings([[(a,b,z+w) for a,b in corners] for w in (-hz,hz)],mat,False)
    def rr(self,p,d,r,mat,edge=0.,ang=0.,steps=None,vertical=False):
        """Round footprint and optional bevel. 'vertical' maps the face to x,z."""
        if not r:return self.box(p,d,mat,ang)
        hx=d[0]/2;hy=d[2 if vertical else 1]/2;hz=d[1 if vertical else 2]/2
        x,y,z=p
        assert min(hx,hy,hz)>0
        n=steps or quality(2,6)
        r=min(r,hx*.997,hy*.997);e=min(edge,.94*r,.95*hz)
        C=cos(ang);S=sin(ang)
        bands=[(-hz,e),(-hz+e,0.),(hz-e,0.),(hz,e)] if e else [(-hz,0.),(hz,0.)]
        if e and not WEB:
            bands=[(-hz,e),(-hz+e*.293,e*.293),(-hz+e,0.),(hz-e,0.),
                   (hz-e*.293,e*.293),(hz,e)]
        rings=[]
        for h,inset in bands:
            row=[]
            for i,(cx,cy) in enumerate(((hx-r,hy-r),(-hx+r,hy-r),
                                          (-hx+r,-hy+r),(hx-r,-hy+r))):
                for j in range(n+1):
                    a=(i+j/n)*pi*.5
                    u=cx+(r-inset)*cos(a)
                    v=cy+(r-inset)*sin(a)
                    v,w=(-h,v) if vertical else (v,h)
                    row.append((x+C*u-S*v,y+S*u+C*v,z+w))
            rings.append(row)
        self.rings(rings,mat)
    def lathe(self,p,profile,mat,n=None):
        x,y,z=p
        pts=arc(n or quality(12,32))
        self.rings([[(x+r*c,y+r*s,z+h) for c,s in pts] for h,r in profile],mat)
    def path(self,pts,r,mat,n=None,loop=False,curve=0):
        """Parallel transported circular sweeps. Dimensions are radii, not widths."""
        pts=np.asarray(pts,dtype=float)
        if curve and len(pts)>=3:
            c=[]
            for i in range(len(pts)-1):
                a,b,p,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
                for j in range(curve):
                    t=j/curve
                    c.append(.5*(2*b+(p-a)*t+(2*a-5*b+4*p-d)*t*t+(3*(b-p)+d-a)*t*t*t))
            pts=np.asarray(c+[pts[-1]])
        pts=pts[np.r_[True,np.linalg.norm(np.diff(pts,axis=0),axis=1)>1.e-8]]
        if len(pts)<2:return
        T=pts[1]-pts[0]
        if not loop and len(pts)==2 and abs(T[0])+abs(T[1])<1.e-8:
            lo,hi=sorted((pts[0,2],pts[1,2]))
            self.lathe((pts[0,0],pts[0,1],lo),[(0,r),(hi-lo,r)],mat,n or quality(8,16))
            return
        circles=arc(n or quality(6,12))
        side=None;rs=[]
        for i,p in enumerate(pts):
            tangent=unit(pts[(i+1)%len(pts) if loop else min(i+1,len(pts)-1)]-
                         pts[(i-1)%len(pts) if loop else max(0,i-1)])
            if side is None or abs(side@tangent)>.989:
                seed=(1.,0.,0.) if abs(tangent[0])<.83 else (0.,1.,0.)
                side=unit(np.cross(tangent,seed))
            else:side=unit(side-(side@tangent)*tangent)
            up=np.cross(tangent,side)
            rs.append([tuple(p+r*(side*c+up*s)) for c,s in circles])
        self.rings(rs,mat,True,loop,not loop)
    def rod(self,a,b,r,mat,n=None):
        self.path([a,b],r,mat,n)
    def ring(self,p,r,t,mat,n=None):
        x,y,z=p
        self.path([(x+c*r,y+s*r,z) for c,s in arc(n or quality(16,40))],t,
                  mat,quality(5,8),loop=True)
    def oval(self,p,d,mat,n=None,rows=None):
        x,y,z=p;rx,ry,rz=[a/2 for a in d]
        circ=arc(n or quality(10,24))
        rows=rows or quality(6,14)
        rings=[]
        for j in range(1,rows):
            a=pi*(j/rows-.5)
            rings.append([(x+rx*c*cos(a),y+ry*s*cos(a),z+rz*sin(a)) for c,s in circ])
        self.rings(rings,mat,True,cap=False)
        b=len(self.vertices)-len(circ)*(rows-1)
        for i,h in enumerate((-rz,rz)):
            idx=len(self.vertices);self.vertices.append((x,y,z+h))
            k=b+i*len(circ)*(rows-2)
            for j in range(len(circ)):
                a=k+j;d=k+((j+1)%len(circ))
                self.face((idx,a,d) if i else (idx,d,a),mat,True)
    def panel(self,rows,mat,reverse=False,two=False):
        """Rectangular grid. Rows progress along local height."""
        b=len(self.vertices);m=len(rows);n=len(rows[0])
        for r in rows:self.vertices.extend(r)
        for j in range(m-1):
            for i in range(n-1):
                k=b+j*n+i;face=(k,k+1,k+n+1,k+n)
                self.face(face[::-1] if reverse else face,mat,True)
        if two:self.panel(rows,mat,not reverse)


def shell():
    a=Part('Floor_28','01_Shell')
    # No floor, ceiling, doors or cabin mesh within the lift car reserved space.
    for sx,width in [(0,18),(-5.2,7.6),(5.2,7.6)]:
        sy,depth=(6.5,13) if sx==0 else (-1,2)
        a.box((sx,sy,-.086),(width,depth,.16),'StoneEdge')
        a.box((sx,sy,3.525),(width,depth,.09),'WarmWhite')
    for i in range(-8,8):
        x=(i+.5)*1.125
        for j in range(13):
            a.box((x,j+.5,-.003),(1.123,.998,.006),'Terrazzo')
    for s in (-1,1):
        for j in range(-2,0):
            for i in range(7):
                a.box((s*(1.4+(i+.5)*7.6/7),j+.5,-.003),(7.6/7-.002,.998,.006),'Terrazzo')
        a.box((s*5.52,8.57,.002),(6.51,8.03,.004),'Carpet')
        a.box((s*2.261,8.57,.0023),(.009,8.03,.0046),'Champagne')
        a.box((s*5.52,4.549,.0023),(6.526,.009,.0046),'Champagne')
        a.box((s*1.71,6.43,.0006),(.008,12.68,.0012),'Bronze')
    a=Part('Enclosure','01_Shell')
    for s in (-1,1):
        # Side portals to the rest of the occupied 28/F plate. The two
        # clear widths remain aligned with the interactive floor's nav cells.
        for h0,h1 in [(-2.,2.21),(4.08,13.)]:
            yc=(h0+h1)/2;w=h1-h0
            a.box((s*8.93,yc,1.74),(.14,w,3.48),'Plaster')
            a.box((s*8.841,yc,.047),(.038,w,.094),'Tungsten')
            register('Return_'+str(s)+'_'+str(h0),'wall',s*8.925,yc,.15,w,0,3.48)
        a.box((s*8.93,3.145,3.065),(.14,1.87,.83),'Plaster')
        for y in [2.231,4.059]:
            a.box((s*8.913,y,1.338),(.17,.071,2.676),'Bronze')
            a.box((s*8.824,y,1.338),(.009,.031,2.676),'Champagne')
        a.box((s*8.913,3.145,2.655),(.17,1.87,.092),'Bronze')
        a.box((s*8.824,3.145,2.654),(.009,1.855,.036),'Champagne')
        a.box((s*8.89,3.145,.004),(.19,1.78,.008),'Champagne')
        a.box((s*5.2,-1.925,1.74),(7.6,.15,3.48),'Plaster')
        a.box((s*1.465,-1.,1.74),(.13,2.,3.48),'Walnut')
        a.box((s*1.134,.06,1.74),(.828,.12,3.48),'Ink')
        a.box((s*.756,.130,1.25),(.072,.020,2.50),'Bronze')
        a.box((s*.733,.144,1.25),(.026,.008,2.50),'Champagne')
        a.box((s*1.273,.135,1.74),(.45,.030,3.48),'BlueSteel')
        a.box((s*1.506,.150,1.74),(.012,.018,3.48),'Champagne')
        register('Back_'+str(s),'wall',s*5.2,-1.925,7.60,.15,0,3.48)
        register('CarSide_'+str(s),'wall',s*1.47,-1,.140,2.,0,3.48)
        register('CarJamb_'+str(s),'wall',s*1.134,.075,.828,.15,0,2.5)
    a.box((0,.06,2.99),(1.44,.12,.98),'Ink')
    a.box((0,.136,2.533),(1.44,.032,.066),'Champagne')
    a.box((0,.126,2.988),(1.77,.015,.60),'Oxford')
    # Sculpted brass numerals, no font files.
    a.path([(-.192,.164,3.045),(-.170,.164,3.100),(-.114,.164,3.119),
            (-.052,.164,3.088),(-.059,.164,3.020),(-.184,.164,2.882)],
           .012,'Champagne',curve=quality(3,7))
    a.rod((-.189,.164,2.882),(-.039,.164,2.882),.012,'Champagne')
    for z,rx,rz in [(3.061,.061,.056),(2.94,.070,.065)]:
        a.path([(.112+rx*c,.164,z+rz*s) for c,s in arc(quality(18,44))],
               .012,'Champagne',loop=True)
    a=Part('Elevator_Call','01_Shell',role='Lift call panel, outside the cabin')
    a.rr((-1.226,.17,1.19),(.122,.033,.218),.018,'Tungsten',vertical=True)
    for z in [1.145,1.237]:
        a.rod((-1.226,.187,z),(-1.226,.192,z),.033,'Steel',quality(12,32))
        a.rod((-1.226,.192,z),(-1.226,.194,z),.028,'Ink',quality(12,32))
        s=1 if z>1.19 else -1
        a.path([(-1.24,.197,z-.006*s),(-1.226,.197,z+.008*s),(-1.212,.197,z-.006*s)],
               .0022,'LightCool',5)
    PROPS['Elevator_Call']={'kind':'lift','anchor':paired((-1.226,.198,1.19))}
    # Curtain glazing is a single sheet, never a stack of dark alpha layers.
    g=Part('Harbour_Glazing','02_Glazing')
    g.poly([(-8.87,12.955,.073),(8.87,12.955,.073),
            (8.87,12.955,3.431),(-8.87,12.955,3.431)],'Glass')
    g.box((0,12.922,.064),(17.76,.155,.128),'BlueSteel')
    g.box((0,12.918,3.418),(17.76,.164,.124),'BlueSteel')
    g.box((0,12.913,2.876),(17.76,.146,.043),'BlueSteel')
    g.box((0,12.836,2.884),(17.76,.012,.014),'Pewter')
    for i in range(-6,7):
        x=i*1.475
        g.box((x,12.895,1.74),(.078,.171,3.48),'Tungsten')
        g.box((x,12.808,1.74),(.060,.009,3.48),'Pewter')
        for s in [-1,1]:g.box((x+.044*s,12.934,1.74),(.011,.044,3.48),'Black')
        if i<6:
            for h in [.959,1.00]:
                g.box((x+.738,12.948,h),(1.366,.002,.007),'Etch')
    g.box((0,12.727,.004),(17.59,.202,.008),'Slate')
    for i in range(8):g.box((0,12.643+i*.024,.012),(17.59,.012,.016),'Pewter')
    for i in range(-6,7):g.box((i*1.452,12.724,.011),(.026,.196,.019),'Pewter')
    register('Harbour_Glazing','glazing',0,12.904,17.78,.192,0,3.48)
    # Fine screen-printing, with an opening opposite the cross-aisle.
    g=Part('Meeting_Glass','02_Glazing')
    for x,y,dx,dy in [(-5.56,4.514,6.58,.018),(-2.27,4.911,.018,.794),
                      (-2.27,9.818,.018,5.636)]:
        if dx>dy:
            g.poly([(x-dx/2,y,.052),(x+dx/2,y,.052),
                    (x+dx/2,y,3.421),(x-dx/2,y,3.421)],'Glass')
        else:
            g.poly([(x,y-dy/2,.052),(x,y+dy/2,.052),
                    (x,y+dy/2,3.421),(x,y-dy/2,3.421)],'Glass')
        L=max(dx,dy);n=round(L/1.5)
        for i in range(n+1):
            px=x+(i/n-.5)*dx if dx>dy else x
            py=y+(i/n-.5)*dy if dy>dx else y
            g.box((px,py,1.74),(.046,.046,3.48),'Bronze')
        for z in [.033,3.447]:
            g.box((x,y,z),(max(dx,.056),max(dy,.056),.066),'Tungsten')
        for j in range(12):
            h=.914+.047*j
            g.box((x,y,h),(dx,dy,.006+.025*sin(j*pi/11.)**2),'Etch')
        register('Meeting_Glass|'+str(y),'glazing',x,y,max(dx,.06),max(dy,.06),0,3.48)

def ceiling():
    g=Part('Ceiling_Channels','03_Ceiling')
    for s in (-1,1):
        for x in [.96,3.18,5.68,7.87]:
            x*=s
            for y,length in [(2.08,3.66),(8.41,7.51)]:
                g.box((x,y,3.471),(.092,length,.018),'Ink')
                g.box((x,y,3.458),(.049,length-.08,.011),'LightCool')
                for yy in [-1,1]:
                    g.box((x,y+yy*length*.5,3.462),(.082,.042,.028),'Tungsten')
        for y in [1.02,3.38,5.98,8.81,11.32]:
            for x in (2.14,4.42,6.76,8.34):
                if y==8.81 and x in (4.42,6.76):continue
                g.lathe((s*x,y,3.448),[(0,.068),(.012,.092),(.032,.092)],'Mineral')
                g.lathe((s*x,y,3.444),[(0,.055),(.005,.055)],'LightWarm')
        for x,y in [(2.55,2.13),(4.1,7.11),(6.82,11.23),(8.3,4.4)]:
            g.box((s*x,y,3.469),(.277,1.669,.022),'Mineral')
            for i in range(6):
                g.box((s*x+.039*(i-2.5),y,3.455),(.018,1.594,.008),'Slate')
        for i in range(26):
            x=s*(2.58+i*.234)
            g.box((x,12.31,3.389),(.069,.77,.182),'Walnut')
        lamp('Harbour_'+str(s),(s*4.37,12.73,1.92),(s*4.37,5.7,1.36),
             7.12,2.75,'e7f1ff',680)
        lamp('DeskWash_'+str(s),(s*4.32,8.01,3.39),(s*4.32,8.01,.78),
             4.,2.65,'fff2dd',124)
        lamp('LobbyWash_'+str(s),(s*4.29,1.58,3.35),(s*4.29,1.58,.72),
             3.7,2.1,'ffe0b8',160)
    g.box((0,12.694,3.414),(17.78,.134,.10),'Bronze')
    g.box((0,12.652,3.354),(17.70,.034,.023),'LightWarm')
    for y in [1.3,3.7,7.5,11.08]:
        g.lathe((0,y,3.418),[(0,.053),(.025,.068),(.062,.072)],'Ivory')
        g.lathe((0,y,3.414),[(0,.012),(.005,.012)],'Pilot')
    lamp('LiftWash',(0,2.84,3.391),(0,.09,1.78),2.65,.76,'ffe8cb',76)

def seat(g,z=.478,hip=.567,space=.79,width=.62,depth=.62,obstacle=True):
    p=g.world((0,0,0))
    SEATS.append(dict(node=g.name,seat=paired(p),hip=paired(g.world((0.,0.,hip-z))),
               facing=paired(yaw2(g.yaw)@np.array((0.,1.,0.))),yaw=round(g.yaw,8),
               approach=paired(g.world((0.,-space,-z)))))
    if obstacle:register(g.name,'seat',p[0],p[1],width,depth,0,p[2]+.39,g.yaw)

def task_chair():
    g=Part('Chair_Work','05_Desk',(3.55,8.18,.478),role='Swivel seat pivot')
    mat='Tungsten'
    g.lathe((0,0,0),[(-.372,.047),(-.351,.063),(-.325,.061),(-.313,.057),
              (-.282,.052),(-.266,.049),(-.263,.035),(-.143,.035)],mat,quality(14,36))
    g.lathe((0,0,0),[(-.245,.029),(-.122,.029)],'Polished')
    for i in range(5):
        a=i*tau/5+.14;F=yaw2(a)
        def p(x,y,z):return F@np.array((x,y,z))
        g.path([p(.03,0,-.307),p(.105,0,-.322),p(.226,0,-.342),p(.298,0,-.372)],
               .021,mat,quality(7,14),curve=quality(1,4))
        g.rod(p(.298,0,-.364),p(.298,0,-.416),.014,'Steel')
        g.box(p(.296,0,-.403),(.049,.045,.025),'Black',a)
        for s in (-1,1):
            g.rod(p(.301,s*.006,-.44),p(.301,s*.026,-.44),.034,'Cable',quality(10,28))
            g.rod(p(.301,s*.026,-.44),p(.301,s*.028,-.44),.013,'Pewter',quality(8,20))
    g.rr((0,-.016,-.119),(.333,.291,.060),.045,'Black',.009)
    g.rr((0,-.013,-.09),(.484,.442,.056),.077,'Tungsten',.010)
    g.rr((0,.009,-.045),(.517,.481,.090),.094,'Leather',.030,steps=quality(4,9))
    for s in (-1,1):
        g.path([(s*.190,0,-.103),(s*.258,-.03,-.052),(s*.270,-.07,.037),
                (s*.270,-.010,.163)],.018,'Tungsten',curve=quality(1,4))
        g.rod((s*.270,-.01,.155),(s*.270,-.01,.196),.014,'Steel')
        g.rr((s*.270,.018,.213),(.067,.226,.034),.028,'Leather',.009)
        g.path([(s*.092,-.123,-.123),(s*.166,-.233,-.103),(s*.179,-.286,.045),
                (s*.184,-.269,.222)],.017,'Tungsten',curve=quality(2,4))
        g.rod((s*.123,.036,-.121),(s*.194,.105,-.127),.008,'Pewter')
        g.rr((s*.201,.126,-.131),(.063,.043,.015),.009,'Black',.004)
    def curve(t,u):
        z=.038+.619*t
        x=u*(.228-.027*math.sin(t*pi)+.018*math.sin(1.1*t*pi))
        y=-.221-.081*t+.046*sin(1.80*pi*t)+.063*u*u
        return (x,y,z-.021*abs(u)**5*t)
    n,m=quality(10,28),quality(11,24)
    rows=[[curve(t/m,i*2/n-1) for i in range(n+1)] for t in range(m+1)]
    g.panel(rows,'Oxford')
    g.path(rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1]+[r[0] for r in rows[-2:0:-1]],
           .016,'Tungsten',loop=True)
    for i in range(quality(11,58)):
        t=(1+i)/(quality(11,58)+1)
        pts=[np.array(curve(t,idx/4-1))+(0,-.002,0) for idx in range(9)]
        g.path(pts,quality(.0016,.0009),'Piping',4)
    for s in (-1,1):
        g.path([(s*.167,-.284,.080),(s*.175,-.231,.204),(s*.096,-.270,.313),
                (s*.026,-.335,.420)],.012,'Tungsten',curve=quality(2,5))
    g.rr((0,-.295,.395),(.127,.056,.088),.029,'Black',.009,vertical=True)
    seat(g,width=.68,depth=.694)


def mug(g,x,y,z,angle=0,colour='Ceramic',filled=True):
    g.lathe((x,y,z),[(0,.035),(.004,.037),(.011,.039),(.090,.044),(.095,.044),
            (.097,.042),(.097,.040),(.095,.039),(.012,.035)],colour,quality(12,36))
    F=yaw2(angle)
    g.path([F@(u,0,h)+(x,y,z) for u,h in [(.039,.077),(.058,.078),(.069,.071),
             (.068,.045),(.060,.030),(.038,.023)]],.0045,colour,curve=quality(1,4))
    if filled:
        g.lathe((x,y,z),[(.076,.039),(.078,.039)],'Coffee')
        if not WEB:g.ring((x,y,z+.078),.034,.00085,'Crema')

def notebook(g,x,y,z,a=0.,colour='Oxford',w=.16,h=.225):
    F=yaw2(a)
    def point(u,v,w):return tuple(np.array((x,y,z))+F@(u,v,w))
    for dz in [.002,.019]:
        g.rr((x,y,z+dz),(w,h,.004),.005,colour,.001,a,steps=quality(1,3))
    g.box((x,y,z+.010),(w-.005,h-.006,.015),'Page',a)
    g.box(point(-w*.488,0,.011),(.006,h-.005,.018),colour,a)
    g.box(point(.34*w,0,.022),(.007,h,.002),'Bronze',a)
    g.box(point(.13*w,-.498*h,.009),(.007,.027,.0015),'Clay',a)
    if not WEB:
        for dz in [.009,.011,.015]:
            g.box(point(.49*w,.000,dz),(.001,h*.96,.0003),'PaperEdge',a)
        for i in range(3):g.box(point(-.13*w,h*(.22-.05*i),.0214),
                          (.036+.014*(i==1),.0017,.0008),'Champagne',a)

def pen(g,p,a=0.):
    F=yaw2(a)
    def at(y,z=0):return F@(0,y,z)+p
    g.rod(at(-.058),at(.065),.0042,'Ink',quality(8,20))
    g.rod(at(-.066),at(-.058),.0028,'Bronze')
    g.rod(at(.054),at(.059),.0044,'Champagne')
    g.rod(at(.023,.0048),at(.056,.0048),.0013,'Champagne',5)

def workplace():
    g=Part('Desk_Work','05_Desk',(3.55,9.10,0),role='Partner desk')
    top=.757;w=2.64;d=1.03
    g.rr((0,0,.734),(w,d,.046),.061,'Walnut',.005,steps=quality(4,8))
    g.rr((0,0,.703),(2.61,1.,.016),.056,'Bronze',.004)
    g.rr((0,0,.682),(2.58,.971,.034),.059,'DarkOak',.004)
    for x in [-1.191,.598,1.194]:
        g.rr((x,.012,.341),(.065,.782,.65),.025,'Walnut',.008)
        g.box((x,.012,.021),(.059,.777,.034),'Tungsten')
    g.rr((0,.406,.489),(2.357,.056,.35),.025,'Walnut',.003,vertical=True)
    g.rr((0,.309,.627),(1.538,.162,.053),.016,'Tungsten',.005)
    g.rr((0,-.204,top+.002),(.95,.51,.004),.044,'Oxford',.001)
    for x in [-.557,.505]:
        g.lathe((x,.304,top),[(0,.042),(.002,.042),(.004,.040)],'Pewter')
        g.lathe((x,.304,top+.004),[(0,.030),(.001,.030)],'Black')
    for i in range(8):
        x=-.17+.047*i
        g.box((x,.227,.629),(.028,.009,.014),'Black')
        g.box((x,.220,.629),(.012,.004,.006),'Steel')
    # Cased lockable pedestal and working drawers with visible linings.
    x=.898
    g.box((x,.346,.342),(.543,.057,.647),'DarkOak')
    g.box((x,-.061,.063),(.535,.768,.095),'DarkOak')
    for z in [.106,.385,.637]:
        g.box((x,-.06,z),(.534,.795,.012),'Tungsten')
    for j,(z,h) in enumerate([(.511,.240),(.245,.258)]):
        name='DeskDrawer_'+('B' if j else 'A')
        q=Part(name,'05_Desk',(3.55+x,8.626,z),role='Pull toward -Y')
        q.rr((0,0,0),(.527,.033,h),.011,'Walnut',.003,vertical=True)
        q.box((0,.341,-.41*h),(.479,.634,.012),'DarkOak')
        q.box((0,.650,-.043*h),(.476,.018,.755*h),'DarkOak')
        for s in [-1,1]:
            q.box((s*.241,.332,-.04*h),(.014,.645,.769*h),'Walnut')
            q.box((s*.251,.335,-.280*h),(.009,.648,.018),'Pewter')
            q.rod((s*.067,-.016,.28*h),(s*.067,-.047,.28*h),.006,'Champagne')
        q.rod((-.077,-.047,.28*h),(.077,-.047,.28*h),.007,'Champagne')
        if not j:
            q.rod((.192,-.018,0),(.192,-.022,0),.011,'Pewter')
            q.box((.192,-.023,0),(.002,.001,.011),'Black')
            notebook(q,-.082,.197,-.41*h+.006,-.02,'Teal')
            pen(q,(.071,.179,-.41*h+.010),.12)
            q.rr((.105,.438,-.41*h+.028),(.124,.136,.043),.014,'Mushroom')
        else:
            for k,mat in enumerate(['Ink','Amber','Teal','Salt']):
                q.box((.026,.228,-.41*h+.012+.024*k),(.286,.326,.022),mat,.015*k)
        PROPS[name]={'kind':'drawer','anchor':paired(q.world((0,-.047,.28*h))),
                     'pivot':paired(q.origin),'slide':paired((0,-.341,0))}
    register('Desk_Work','desk',3.55,9.10,w,d,0,top)
    # Desk-top mini computer. Circular button, rubber feet, ports and slits.
    q=Part('PC_Work','05_Desk',(4.33,9.223,top),role='Desktop computer')
    q.rr((0,0,.006),(.178,.181,.012),.020,'Black')
    q.rr((0,0,.052),(.214,.202,.085),.024,'Pewter',.004)
    q.rr((0,0,.096),(.208,.198,.006),.023,'Slate',.001)
    for i in range(12):
        q.box((-.1068,-.063+i*.010,.056),(.0018,.003,.036),'Recess')
    q.rod((.071,-.101,.051),(.071,-.104,.051),.009,'Tungsten')
    for x in [-.070,-.043]:
        q.box((x,-.101,.052),(.014,.002,.005),'Black')
    q.rod((-.016,-.100,.051),(-.016,-.103,.051),.003,'Recess')
    s=Part('PC_Status','05_Desk',q.world((.071,-.105,.051)),role='Power lamp')
    s.rod((0,.001,0),(0,-.001,0),.0041,'Pilot')
    PROPS['PC_Work']={'kind':'power','anchor':paired(s.origin),'indicator':s.name,
                      'monitor':'Monitor_Work','screen':'Screen_Work','pivot':paired(q.origin)}
    # All outer layers sit *behind* the display plane, viewed from the chair.
    m=Part('Monitor_Work','05_Desk',(3.55,9.13,1.145),role='Display housing')
    m.rr((0,.024,-.003),(.676,.044,.398),.013,'Keyboard',.004,vertical=True)
    m.rr((0,.046,-.004),(.654,.016,.384),.014,'Tungsten',.003,vertical=True)
    m.rr((0,.077,-.064),(.331,.046,.188),.010,'Slate',vertical=True)
    m.rr((0,.075,-.3815),(.305,.216,.013),.018,'Pewter',.003)
    m.rr((0,.120,-.190),(.058,.053,.363),.009,'Steel',.004)
    m.rod((-.081,.097,-.046),(.081,.097,-.046),.028,'Pewter')
    m.box((0,.001,-.193),(.385,.0014,.002),'BlueSteel')
    for i in range(23):
        m.box((-.134+i*.012,.100,-.061),(.004,.001,.056),'Recess')
    m.rod((.308,.0008,-.192),(.308,.0000,-.192),.0019,'Pilot')
    s=Part('Screen_Work','05_Desk',(3.55,9.13,1.145),role='Unoccluded 16:9 desktop target')
    s.poly([(-.324,0,-.18225),(.324,0,-.18225),(.324,0,.18225),(-.324,0,.18225)],'Display')
    PROPS['Screen_Work']={'kind':'display','center':paired(s.origin),'normal':paired((0,-1,0)),
        'size_m':[.648,.3645],'up':paired((0,0,1)),'pixels':[1920,1080],
        'three_texture_flipY':False,'front_center_seated_eye':paired((3.55,8.267,1.218))}
    # Work surface. Key rows include stagger, modifiers and a wide space key.
    k=Part('Keyboard_Work','05_Desk',(3.508,8.814,.761),role='Keyboard and switches')
    k.rr((0,0,.007),(.388,.148,.014),.009,'Keyboard',.002)
    k.rr((0,0,.014),(.382,.144,.004),.007,'Recess')
    for row,units in enumerate([[1.2,1.2,1.2,5.8,1.2,1.2,1.,1.,1.,1.],
        [2.1]+[1.]*10+[2.1,1.,1.,1.],[1.75]+[1.]*11+[2.45,1.,1.],
        [1.5]+[1.]*12+[1.7,1.,1.],[1.]+[1.]*12+[2.2,1.,1.],[1.2]+[1.]*15]):
        scale=.355/sum(units);x=-.1775
        for j,width in enumerate(units):
            y=-.055+row*.022
            xx=x+width*scale*.5;x+=width*scale
            d=(width*scale-.0023,.018,.0075)
            mat='BlueSteel' if j in (0,len(units)-1) else 'Keycap'
            if WEB:k.box((xx,y,.0195),d,mat)
            else:k.rr((xx,y,.0195),d,.0018,mat,.001,steps=2)
            if j and row:
                k.box((xx-.0045,y+.003,.0234),(.0024,.0008,.0003),'Salt')
                if not WEB:k.box((xx-.005,y+.002,.0234),(.00056,.0024,.0003),'Salt')
    q=Part('Mouse_Work','05_Desk',(3.808,8.82,.761),-.135,role='Mouse')
    q.rr((0,0,.009),(.067,.115,.018),.031,'Cable',.004)
    q.oval((0,-.003,.019),(.068,.114,.041),'Tungsten',quality(14,24))
    q.box((0,.026,.035),(.0012,.040,.003),'Black')
    q.rod((-.004,.022,.037),(.004,.022,.037),.008,'Cable')
    for o in [k,q]:PROPS[o.name]={'kind':'input','anchor':paired(o.origin),'screen':'Screen_Work'}
    c=Part('Desk_Cables','05_Desk')
    for pts in [
        [(3.766,8.86,.77),(3.837,8.992,.786),(4.014,9.060,.764),(4.050,9.31,.767),(4.056,9.405,.762)],
        [(3.51,8.887,.77),(3.507,8.923,.779),(3.114,9.102,.766),(2.998,9.272,.767),(2.991,9.405,.763)],
        [(3.597,9.234,1.037),(3.63,9.324,.873),(3.765,9.424,.769),(4.05,9.418,.766)],
        [(4.30,9.316,.806),(4.26,9.393,.781),(4.187,9.438,.766),(4.056,9.404,.764)],
        [(4.06,9.401,.665),(3.98,9.411,.523),(3.774,9.385,.522),(3.662,9.316,.625)]]:
        c.path(pts,.003,'Cable',curve=quality(2,6))
    q=Part('Desk_Accessories','05_Desk')
    notebook(q,2.794,8.885,top,-.17,'Teal',.172,.243)
    pen(q,(2.813,8.897,top+.027),-.23)
    mug(q,4.234,8.867,top,.25,'Ivory')
    q.rr((4.631,8.828,top+.017),(.176,.234,.034),.017,'Tobacco',.003,-.091)
    for j in range(4):
        q.box((4.631+j*.002,8.828-j*.006,top+.036+j*.0015),(.139,.20,.0014),'Page',-.091+j*.013)
    for i in range(8):
        q.box((4.602+i*.0006,8.89-.009*i,top+.0422),(.073-.009*(i%3),.0018,.0005),'Dust',-.052)
    q.lathe((2.462,8.973,top),[(0,.041),(.090,.038),(.091,.038),(.091,.034),(.008,.034)],'Petrol')
    for i in range(6):
        x=2.46+.016*cos(i);y=8.971+.016*sin(i)
        q.rod((x,y,top+.035),(x+.016*cos(i),y+.022*sin(i),top+.13+.016*(i%3)),.004,
              ['Cork','Ink','Tungsten'][i%3])
    # The lamp pivots at the base. Its light follows the owner via a separate node.
    q=Part('DeskLamp','05_Desk',(2.576,9.312,top),role='Desk light base pivot')
    q.lathe((0,0,0),[(0,.095),(.009,.095),(.014,.091),(.019,.069)],'Bronze',quality(16,40))
    for x in [-.016,.016]:
        q.rod((x,0,.015),(x,.081,.357),.005,'Champagne')
        q.rod((x,.081,.357),(x+.166,-.116,.518),.005,'Champagne')
    q.rod((-.037,.081,.357),(.037,.081,.357),.017,'Bronze')
    q.rod((.166,-.116,.518),(.166,-.116,.481),.010,'Bronze')
    q.lathe((.166,-.116,.463),[(0,.1),(.011,.1),(.032,.034),(.041,.018)],'Ink',quality(16,36))
    status=Part('DeskLamp_Head','05_Desk',q.world((.166,-.116,.461)),role='Desk light diffuser')
    status.lathe((0,0,0),[(0,.091),(.003,.091)],'LightTask',quality(16,40))
    q.rod((.053,-.014,.017),(.053,-.014,.022),.011,'Tungsten')
    PROPS['DeskLamp']={'kind':'task_light','pivot':paired(q.origin),'anchor':paired(q.world((.053,-.014,.022))),
                    'emitter':status.name,'light':paired(status.world((0,0,-.025)))}
    lamp('Desk_Practical',status.world((0,0,-.025)),(2.753,8.902,.757),.181,.181,'ffe2bd',6)
    task_chair()


def side_chair(name,group,x,y,yaw,source=None,material='Saddle'):
    g=Part(name,group,(x,y,.478),yaw,source,role='Meeting seat pivot')
    seat(g,width=.552,depth=.596)
    if source:return
    for s in [-1,1]:
        for d in [-1,1]:
            g.rod((s*.206,d*.207,-.460),(s*.179,d*.150,-.068),
                  .011,'Tungsten',quality(7,16))
            g.rod((s*.206,d*.207,-.473),(s*.206,d*.207,-.448),.012,'Black')
        g.path([(s*.179,.150,-.066),(s*.179,-.166,-.066),(s*.183,-.257,.078),
                (s*.179,-.240,.174)],.013,'Tungsten',curve=quality(1,4))
    g.rr((0,-.001,-.068),(.434,.418,.026),.086,'Tungsten',.005)
    g.rr((0,0,-.029),(.490,.479,.058),.081,material,.019)
    def wing(s,t,w):
        return (.243*s*(1+.058*t),-.241-.053*t+(.096+.019*t)*s*s+w,
                .069+.348*t-.028*t*abs(s)**4)
    n=quality(10,24)
    rows=[]
    for t,a in [(0,-.010),(.024,-.019),(.68,-.017),(.975,-.019),(1,-.011),
                (1,.012),(.974,.022),(.67,.027),(.024,.026),(0,.014)]:
        rows.append([wing(i*2/n-1,t,a) for i in range(n+1)])
    g.panel(rows+[rows[0]],material,reverse=True)
    for i in [0,-1]:g.poly([r[i] for r in rows][::1 if i==-1 else -1],material)
    g.path([wing(i*2/n-1,.955,.022) for i in range(n+1)],.0024,'Tan')

def conference():
    x,y=-5.54,8.54
    g=Part('Table_Meeting','04_Meeting',(x,y,0))
    g.rr((0,0,.735),(1.515,3.862,.050),.724,'Walnut',.005,steps=quality(9,21))
    g.rr((0,0,.701),(1.491,3.830,.018),.707,'Champagne',.004,steps=quality(8,16))
    g.rr((0,0,.673),(1.268,3.651,.040),.588,'DarkOak',.008)
    for s in [-1,1]:
        hy=s*.98
        g.lathe((0,hy,0),[(.005,.352),(.037,.352),(.047,.321),(.066,.303),
             (.285,.246),(.537,.248),(.646,.301),(.666,.301)],'Ink',quality(24,48))
        g.lathe((0,hy,.041),[(0,.331),(.016,.311)],'Champagne',quality(22,45))
        for c,v in arc(quality(12,32)):
            g.path([(.297*c,hy+.297*v,.080),(.247*c,hy+.247*v,.285),
                    (.251*c,hy+.251*v,.538),(.302*c,hy+.302*v,.645)],.005,'BlueSteel',5)
    for hy in [-.585,.585]:
        g.rr((0,hy,.763),(.137,.437,.006),.012,'Champagne',.001)
        g.rr((0,hy,.766),(.115,.423,.003),.008,'Tungsten')
        g.box((0,hy,.768),(.010,.411,.001),'Black')
    register(g.name,'table',x,y,1.515,3.862,0,.76)
    spots=[(x+1.122*s,y+d,pi*.5*s) for d in [-1.19,0,1.19] for s in [-1,1]]
    spots+=[(x,y-2.290,0),(x,y+2.290,pi)]
    for idx,(cx,cy,a) in enumerate(spots):
        name='Chair_Meet_'+str(idx+1).zfill(2)
        side_chair(name,'04_Meeting',cx,cy,a,'Chair_Meet_01' if idx else None)
        F=yaw2(a)
        def xy(u,v,z=0):return F@(u,v,z)+(cx-x,cy-y,0)
        g.rr(xy(0,.640,.762),(.484,.350,.004),.019,'Oxford',ang=a)
        if idx in (1,4,6):
            j,k,_=xy(-.041,.640)
            notebook(g,j,k,.764,a+.037,'Mushroom' if idx==4 else 'Teal',.142,.216)
            pen(g,xy(.084,.631,.769),a-.054)
        if idx in (1,3,6):
            j,k,_=xy(.168,.747)
            g.lathe((j,k,.764),[(0,.037),(.084,.039),(.088,.039),(.088,.035),(.009,.033)],
                    'Water',quality(11,32))
            g.ring((j,k,.851),.037,.0012,'Pewter',quality(12,32))
    g.lathe((-.044,.039,.76),[(0,.074),(.014,.075),(.154,.057),(.191,.036),
           (.250,.031),(.258,.035),(.263,.032)],'Water',quality(14,36))
    g.lathe((-.044,.039,1.022),[(0,.032),(.026,.037)],'Cork')
    # Suspended oval conference light, no camera-facing sprites.
    g=Part('Pendant_Meeting','04_Meeting',(x,y,2.544))
    for sy in [-.946,.946]:
        for sx in [-.263,.263]:
            g.rod((sx,sy,.031),(sx,sy,.914),.0028,'Tungsten',5)
            g.rod((sx,sy,.886),(sx,sy,.936),.020,'Bronze')
    for width,z,mat in [(.028,.031,'Bronze'),(.011,0,'LightWarm')]:
        g.path([(.452*c,1.316*s,z) for c,s in arc(quality(44,80))],width,mat,
               quality(8,16),loop=True)
    lamp('Conference_Practical',(x,y,2.498),(x,y,.76),.72,2.10,'ffe5c0',63)
    # Honed stone acoustic wall with inset hand-set brass tide contours.
    g=Part('Meeting_Relief','04_Meeting',(-8.772,8.41,1.71),pi/2)
    g.box((0,0,0),(5.69,.069,3.292),'Walnut')
    g.box((0,-.044,0),(4.301,.053,1.698),'Bronze')
    g.box((0,-.070,0),(4.257,.021,1.654),'Oxford')
    for i in range(quality(12,23)):
        f=i/(quality(12,23)-1)
        pts=[(-1.963+3.926*t,-.086,-.369+.739*f+.172*sin(4*pi*t+.88*f)+.068*sin(9*pi*t+f*5))
             for t in np.linspace(0,1,quality(27,62))]
        g.path(pts,.005 if i%3 else .008,('Champagne','Mist','GeoBlue')[i%3],quality(4,7))
    for s in [-1,1]:
        g.box((0,-.051,s*1.377),(5.315,.026,.024),'LightWarm')
    register(g.name,'wall',-8.772,8.41,.19,5.69,0,3.48)

def lounge():
    z=.45
    g=Part('Lobby_Joinery','06_Lounge')
    g.box((-5.317,-1.8,1.74),(6.96,.099,3.48),'DarkOak')
    for i in range(63):
        x=-8.724+i*.11
        g.box((x,-1.717,1.74),(.071,.085,3.48),'Walnut')
    g.box((-5.40,-1.648,3.23),(6.887,.054,.052),'Champagne')
    g.box((-5.40,-1.643,3.192),(6.851,.050,.016),'LightWarm')
    g.box((-5.47,-1.600,1.87),(3.410,.121,1.532),'Champagne')
    g.box((-5.47,-1.534,1.87),(3.364,.036,1.486),'Oyster')
    # A made-for-the-lobby relief made of cut paper and weathering brass.
    for r,mat in enumerate(['Mist','GeoBlue','Oxford','Teal']):
        pts=[]
        for i,t in enumerate(np.linspace(0,1,46)):
            u=-1.574+t*3.148
            h=2.086-.159*r+.186*sin(5.81*t+1.2*r)+.083*cos(11.22*t-.78*r)
            pts.append((-5.47+u,-1.506+.0-.004*r,h))
        bottom=[(xx,yy,1.231) for xx,yy,zz in pts]
        g.panel([bottom,pts],mat,reverse=True)
    g.rod((-4.612,-1.513,2.234),(-4.612,-1.501,2.234),.191,'Persimmon',quality(36,80))
    for i in range(3):
        g.rod((-6.775,-1.483,1.495+i*.027),(-5.963+.117*i,-1.483,1.495+i*.027),
              .0053,'Champagne')
    g.rr((-5.43,1.286,.004),(5.551,4.133,.008),.239,'AshRug',steps=quality(4,8))
    for j in range(5):
        g.box((-5.43,2.892+j*.030,.0085),(5.106,.010,.001),'Piping')
    for i in range(3):
        x=-6.474+i*1.024
        a=Part('Chair_Lounge_'+str(i+1),'06_Lounge',(x,-.685,z),
               role='Sectional seat',source=('Chair_Lounge_1' if i else None))
        seat(a,z,z+.089,.72,.999,.868,obstacle=False)
        SEATS[-1]['approach']=paired((x,.126,0))
        if not i:
            for s in [-1,1]:
                for v in [-1,1]:
                    a.rod((s*.417,v*.323,-.44),(s*.417,v*.323,-.326),.024,'Bronze')
            a.rr((0,-.051,-.254),(1.019,.88,.191),.048,'Ink',.019)
            a.rr((0,.022,-.081),(1.017,.797,.162),.085,'Oxford',.048)
            a.rr((0,-.421,.066),(1.020,.189,.682),.087,'Ink',.035,vertical=True)
            a.rr((0,-.273,.181),(1.012,.232,.405),.101,'Oxford',.058,vertical=True)
            a.path([(-.457,.405,-.052),(-.408,.420,-.046),(.408,.420,-.046),(.457,.405,-.052)],
                   .003,'Piping')
    g=Part('Lounge_Arms','06_Lounge')
    for s in (-1,1):
        x=-5.45+1.623*s
        g.rr((x,-.721,.402),(.183,.880,.593),.065,'Ink',.027)
        g.rr((x,-.721,.699),(.188,.891,.033),.061,'Walnut',.006)
        g.rr((x-.291*s,-.769,.632),(.453,.266,.372),.106,'Saddle' if s<0 else 'Boucle',
             .073,.185*s,vertical=True)
    register('Lounge_Sofa','seat',-5.45,-.725,3.47,.98,0,.887)
    for i,x in enumerate([-6.412,-4.497]):
        g=Part('Chair_Club_'+str(i+1),'06_Lounge',(x,2.565,.45),
               pi+.277*(1-2*i),source='Chair_Club_1' if i else None,role='Club chair')
        seat(g,.45,.539,.78,.831,.820)
        if not i:
            g.lathe((0,0,-.44),[(0,.284),(.026,.284),(.045,.210),(.181,.090)],'Bronze')
            g.rr((0,0,-.207),(.808,.775,.175),.176,'Tobacco',.048)
            g.rr((0,.072,-.076),(.643,.626,.152),.108,'Saddle',.041)
            g.rr((0,-.303,.054),(.811,.197,.659),.094,'Tobacco',.048,vertical=True)
            g.rr((0,-.206,.157),(.613,.149,.420),.069,'Saddle',.045,vertical=True)
            for s in [-1,1]:
                g.rr((s*.347,.015,-.006),(.119,.677,.408),.055,'Saddle',.036)
    g=Part('Lounge_Table','06_Lounge',(-5.46,1.035,0))
    for x in [-.488,.488]:
        g.lathe((x,0,0),[(.010,.232),(.043,.232),(.049,.195),(.336,.145),
                 (.349,.231)],'Bronze',quality(16,40))
    g.rr((0,0,.358),(1.81,.813,.026),.394,'DarkOak',.010,steps=quality(6,14))
    g.rr((0,0,.393),(1.850,.849,.049),.408,'WhiteStone',.007,steps=quality(6,14))
    register(g.name,'table',-5.46,1.035,1.85,.85,0,.4175)
    for j,tag in enumerate(['Ink','Tan','Teal']):
        notebook(g,-.364,.036,.418+j*.022,.11*j-.105,tag,.263,.327)
    g.lathe((.384,.021,.418),[(0,.062),(.011,.083),(.091,.135),(.147,.136),
            (.255,.071),(.286,.043),(.294,.045),(.296,.037),(.269,.036)],
            'Ceramic',quality(17,42))
    for k in range(7):
        pts=[(.384,.021,.692),(.384+.045*cos(k),.021+.031*sin(k),.814),
             (.384+.162*cos(k),.021+.150*sin(k),.943+.114*sin(3*k))]
        g.path(pts,.0028,'Bark',5,curve=quality(1,3))
        g.oval(pts[-1],(.051,.062,.076),'Moss',quality(5,10),quality(4,7))
    register('Lobby_Joinery','wall',-5.32,-1.662,6.96,.369,.0,3.48)


def pantry():
    g=Part('Tea_Counter','07_Pantry',(5.286,-1.43,0))
    g.box((0,0,.113),(6.281,.573,.221),'DarkOak')
    g.box((0,0,.454),(6.383,.706,.779),'Walnut')
    g.box((0,0,.888),(6.432,.777,.065),'WhiteStone')
    g.box((0,-.325,1.475),(6.340,.063,1.105),'WhiteStone')
    g.box((0,-.154,2.631),(6.385,.415,1.411),'Ink')
    g.box((0,-.103,1.920),(6.33,.356,.020),'Champagne')
    g.box((0,.011,1.904),(6.266,.039,.012),'LightWarm')
    for i in range(10):
        x=-2.845+i*.632
        g.box((x,.364,.475),(.622,.027,.723),'Walnut')
        g.box((x,.069,2.647),(.622,.035,1.358),'Oxford')
        g.rod((x-.076,.384,.777),(x+.076,.384,.777),.008,'Champagne')
        g.rod((x-.076,.089,2.015),(x+.076,.089,2.015),.007,'Champagne')
    for i in [0,1,2]:
        x=-2.753+i*.214
        g.lathe((x,.045,.921),[(0,.086),(.013,.088),(.255,.084),
                 (.263,.072),(.266,.066)],('Ceramic','Petrol','Cognac')[i])
        g.lathe((x,.045,1.189),[(0,.074),(.023,.074)],'Walnut')
    g.rr((1.422,.026,.924),(.867,.466,.016),.059,'Steel',.003)
    g.rr((1.422,.026,.930),(.810,.409,.009),.047,'Slate',.002)
    g.rr((1.422,.026,.934),(.764,.363,.003),.026,'Pewter')
    g.lathe((1.484,.112,.937),[(0,.053),(.004,.053)],'Slate')
    for j in range(6):g.box((1.452+.012*j,.112,.942),(.005,.055,.002),'Black')
    g.lathe((1.421,-.230,.921),[(0,.043),(.015,.043),(.026,.023),(.084,.023)],'Steel')
    g.path([(1.421,-.230,.982),(1.421,-.230,1.226),(1.421,-.184,1.274),
            (1.421,-.071,1.273),(1.421,-.013,1.225),(1.421,-.013,1.176)],
            .014,'Polished',quality(9,20),curve=quality(2,6))
    g.rod((1.437,-.230,.996),(1.545,-.230,1.035),.008,'Pewter')
    for i in range(7):
        g.box((2.013+i*.091,.022,.924),(.014,.424,.008),'Steel')
    register(g.name,'counter',5.286,-1.43,6.432,.794,0,1.86)
    # Lever-operated espresso machine, two analog gauges, steam wand, trays.
    q=Part('Espresso','07_Pantry',(4.366,-1.435,.921),pi,role='Espresso machine')
    q.rr((0,0,.041),(.708,.499,.082),.029,'Tungsten',.008)
    q.rr((0,.106,.223),(.694,.288,.431),.032,'Pewter',.009)
    q.rr((0,.014,.422),(.712,.488,.137),.037,'BlueSteel',.007,vertical=True)
    q.rr((0,-.114,.086),(.585,.237,.012),.017,'Steel')
    for i in range(13):q.box((-.253+.042*i,-.114,.093),(.010,.209,.003),'Tungsten')
    for side in (-1,1):
        x=.149*side
        q.lathe((x,-.140,.281),[(0,.044),(.017,.066),(.044,.066),(.063,.080),
                    (.088,.080)],'Polished')
        q.rod((x,-.190,.313),(x+side*.043,-.336,.312),.016,'Cable')
        q.rod((x,-.226,.421),(x,-.241,.421),.045,'Steel')
        q.rod((x,-.242,.421),(x,-.245,.421),.037,'Ivory')
        q.rod((x,-.247,.421),(x-.013*side,-.247,.443),.0016,'Black')
        q.rod((x+.104*side,-.219,.419),(x+.104*side,-.249,.419),.022,'Black')
        mug(q,x,-.143,.094,-.21,'Ivory',False)
    q.path([(.298,-.096,.336),(.311,-.174,.301),(.346,-.195,.168)],
           .006,'Polished',curve=3)
    for i in range(3):mug(q,-.201+.182*i,.030,.490,.07,'Ceramic',False)
    g=Part('Island_Tea','07_Pantry',(5.54,1.264,0))
    g.rr((0,0,.056),(3.745,.816,.108),.132,'Tungsten',.007)
    g.rr((0,0,.508),(3.881,.934,.853),.159,'Ink',.015)
    for i in range(47):
        x=-1.711+i*.0745
        g.box((x,.477,.508),(.032,.029,.813),'Walnut')
    g.rr((0,0,.935),(3.964,1.011,.014),.175,'Bronze',.003)
    g.rr((0,0,.977),(4.015,1.058,.073),.178,'WhiteStone',.009)
    g.rr((-.992,.041,1.026),(.591,.374,.024),.067,'Walnut',.007,-.10)
    for i in range(4):
        mug(g,-1.177+i*.126,.03-(i-1)*.012,1.038,pi/2+.09*i,'Ivory',False)
    g.lathe((.801,.023,1.014),[(0,.103),(.013,.109),(.113,.215),
             (.118,.214),(.118,.207),(.024,.094)],'Teal',quality(17,46))
    for i in range(7):
        g.oval((.801+.114*cos(i),.023+.114*sin(i),1.101+.044*(i%2)),
               (.105,.103,.095),'Citrus' if i%3 else 'Sprout',quality(7,14),quality(5,9))
    register(g.name,'island',5.54,1.264,4.015,1.058,0,1.014)
    for i in range(3):
        x=5.54+(i-1)*1.135
        g=Part('Pendant_Tea_'+str(i+1),'07_Pantry',(x,1.264,2.13),source=
               ('Pendant_Tea_1' if i else None))
        if not i:
            g.rod((0,0,.247),(0,0,1.35),.003,'Tungsten')
            g.lathe((0,0,0),[(0,.167),(.018,.169),(.048,.171),(.172,.122),
                     (.202,.046),(.238,.027),(.265,.023)],'Bronze',quality(22,46))
            g.lathe((0,0,-.014),[(0,.138),(.015,.158)],'LightWarm',quality(20,44))
        lamp('Tea_Practical_'+str(i+1),(x,1.264,2.077),(x,1.264,1.024),.314,.314,'ffe6bd',18)
    lamp('Counter_Practical',(5.286,-1.315,1.862),(5.286,-1.416,1.061),
         5.962,.255,'ffe2ba',26)

def archive():
    g=Part('Library','08_Archive',(8.591,8.148,0),-pi/2)
    g.box((0,.169,1.664),(6.667,.116,3.322),'DarkOak')
    for j in range(7):g.box((-3.28+j*1.094,-.008,1.684),(.043,.487,3.326),'Walnut')
    for h in [.099,.844,1.414,1.983,2.553,3.217]:
        g.box((0,-.008,h),(6.611,.476,.042),'Walnut')
        if h>1:g.box((0,-.219,h-.023),(6.543,.013,.009),'LightWarm')
    for j in range(6):
        x=-2.734+j*1.094
        g.box((x,-.055,.451),(1.034,.379,.691),'Oxford')
        g.box((x,-.257,.67),(.169,.028,.011),'Champagne')
    register('Library','shelf',8.585,8.148,.556,6.667,0,3.34)
    g=Part('Library_Dressing','08_Archive',(8.591,8.148,0),-pi/2)
    pal=['Ink','Oxford','Teal','Mist','Amber','Ceramic','Clay','Pewter']
    for j in range(6):
        x=-2.734+j*1.094
        for i,height in enumerate([.865,1.435,2.004,2.574]):
            style=(i+j*4+i*j)%7
            if style in [0,3,4]:
                start=x-.406+RNG.uniform(-.047,.071);tall=RNG.uniform(.215,.338)
                for k in range(int(RNG.integers(6,13))):
                    w=RNG.uniform(.025,.061);h=tall*RNG.uniform(.88,1.10)
                    y=-.031+RNG.uniform(-.027,.027)
                    g.box((start,y,height+h*.5),(w,.204,h),pal[(i+j+k//3)%len(pal)])
                    g.box((start,y-.103,height+h*.62),(.715*w,.002,.019),'Page')
                    if not WEB:
                        g.box((start,y-.103,height+h*.732),(.681*w,.002,.003),'Champagne')
                        g.box((start,y+.012,height+h),(.85*w,.163,.001),'Page')
                    start+=w+.003
                g.box((start+.034,-.051,height+.086),(.013,.185,.172),'Bronze')
            elif style==1:
                for n,mat in enumerate(['Mist','Oxford']):
                    g.rr((x-.182+n*.354,-.034,height+.104),(.322,.296,.208),.013,mat)
                    g.rr((x-.182+n*.354,-.034,height+.204),(.335,.303,.027),.014,mat)
                    g.box((x-.182+n*.354,-.183,height+.125),(.134,.008,.040),'Champagne')
                    g.box((x-.182+n*.354,-.188,height+.125),(.124,.002,.030),'Page')
            elif style in [2,5]:
                for n in range(3):notebook(g,x-.176,-.061,height+n*.022,
                              .04*n-.07,pal[(3+n+j)%len(pal)],.198,.263)
                g.lathe((x+.215,0,height),[(0,.073),(.017,.093),(.167,.097),
                        (.211,.075),(.266,.031),(.279,.043)],'Ceramic' if i%2 else 'Teal')
            else:
                g.rr((x,-.048,height+.019),(.374,.204,.038),.013,'WhiteStone')
                pts=[(x+.156*c,-.023+.062*sin(2*tau*k/quality(22,52)),height+.204+.154*s)
                     for k,(c,s) in enumerate(arc(quality(22,52)))]
                g.path(pts,.024,'Champagne',quality(7,16),loop=True)
    # Independent standing presentation wall and return, no other live screen.
    g=Part('Library_Credenza','08_Archive',(6.657,8.684,0))
    g.rr((0,0,.057),(.694,2.627,.111),.103,'Ink',.007)
    g.rr((0,0,.442),(.748,2.741,.683),.108,'Walnut',.011)
    g.rr((0,0,.800),(.784,2.793,.051),.111,'WhiteStone',.007)
    for j in range(4):
        g.box((-.377,-.949+.633*j,.451),(.028,.619,.639),'Ink')
        g.rod((-.404,-1.023+.633*j,.635),(-.404,-.875+.633*j,.635),.007,'Champagne')
    notebook(g,.061,.638,.826,.104,'Cognac',.216,.272)
    notebook(g,.069,.632,.848,-.104,'Oxford',.215,.252)
    register(g.name,'counter',6.657,8.684,.784,2.793,0,.826)

def stem(g,p,a,span,width,drop,colour,short=False):
    # Cambered, split leaves grow in horizontal fans. The web leaves use
    # a two-sided material to avoid duplicate triangles on the return surface.
    f=np.array((cos(a),sin(a),0));u=np.array((-sin(a),cos(a),0))
    m=quality(4,9) if short else quality(6,14)
    phase=RNG.uniform(-pi,pi)
    rows=[];rib=[]
    for k in range(m+1):
        t=k/m;w=width*(.032+.968*sin(pi*t)**.69)
        mid=np.asarray(p)+f*(span*t)+u*(.137*span*sin(pi*t)*sin(phase))
        mid[2]+=drop*t+.18*span*sin(pi*t)
        rib.append(mid)
        row=[]
        for v in [-1.,0.,1.] if WEB else [-1.,-.53,0.,.53,1.]:
            point=mid+u*(w*v)
            point[2]-=.26*w*abs(v)**1.35-.16*w*v*cos(t*tau+phase)
            row.append(point)
        rows.append(row)
    g.panel(rows,colour,reverse=True)
    if not WEB or not short:g.path(rib,.0015 if short else .0024,'LeafVein',4)
    if not WEB and not short:
        for j in [2,4,6,8,10]:
            for side in [0,-1]:
                g.rod(rib[j],rows[j+2][side],.0007,'LeafVein',4)
def planting():
    cols=['DeepLeaf','Jade','Leaf','LeafLight','Moss','Sprout']
    for j,(x,y,h) in enumerate([(-2.417,-.478,1.763),(7.835,11.981,1.799),
                         (-7.714,11.713,1.945),(8.115,.106,1.771)]):
        g=Part('Fig_'+str(j+1),'09_Planting',(x,y,0))
        g.lathe((0,0,0),[(.006,.173),(.043,.193),(.526,.278),(.551,.278),
                (.562,.272),(.562,.252),(.491,.241)],
                ['Ceramic','Ink','Ceramic','Terrazzo'][j],quality(17,44))
        g.lathe((0,0,.506),[(0,.241),(.014,.243)],'Soil')
        g.ring((0,0,.069),.198,.005,'Bronze')
        for i in range(5):
            a=i*2.402+j*1.07;r=.164*RNG.uniform(.66,1.)
            H=h*(1-i*.083)
            F=np.array((cos(a),sin(a),0))
            pts=[F*r*.37+(0,0,.496),F*r*.53+(0,0,.844),
                 F*r*.85+(0,0,(H+.844)*.5),F*r*1.247+(0,0,H)]
            g.path(pts,.013 if i else .019,'Bark',quality(6,12),curve=quality(1,4))
            for k in range(quality(4,8)):
                t=k/(quality(4,8)-1);b=a+k*2.242
                here=F*(r*(.53+t*.71))+(0,0,.844+(H-.844)*t)
                tip=here+np.array((.091*cos(b),.091*sin(b),.079))
                g.rod(here,tip,.004,'Moss',quality(4,7))
                stem(g,tip,b,RNG.uniform(.216,.338),RNG.uniform(.067,.112),
                     -.097+.193*t,cols[(k+i+j)%6])
        register(g.name,'plant',x,y,.556,.556,0,.627)
    g=Part('Planter_Rail','09_Planting',(6.336,4.634,0))
    g.rr((0,0,.058),(4.109,.464,.114),.059,'Tungsten')
    g.rr((0,0,.396),(4.258,.553,.667),.071,'Walnut',.018)
    g.rr((0,0,.737),(4.268,.566,.033),.079,'Champagne',.009)
    g.rr((0,0,.755),(4.187,.478,.012),.064,'Soil')
    register(g.name,'planter',6.336,4.634,4.268,.566,0,1.017)
    for j in range(17):
        cx=-1.941+j*.243;cy=.112*sin(2.21*j)
        for i in range(quality(6,13)):
            a=i*2.398+1.192*j
            stem(g,(cx,cy,.759),a,RNG.uniform(.092,.224),RNG.uniform(.026,.066),
                 RNG.uniform(.106,.440),cols[(i+j)%6],short=True)
    # Desk plant in a hand-glazed pot on the credenza.
    g=Part('Archive_Sansevieria','09_Planting',(6.653,7.845,.826))
    g.lathe((0,0,0),[(0,.106),(.017,.119),(.216,.145),(.229,.136),(.229,.125),(.192,.121)],
            'Ceramic',quality(17,44))
    g.rod((0,0,.197),(0,0,.209),.125,'Soil')
    for i in range(quality(13,29)):
        stem(g,(0,0,.203),i*2.388,.051+.102*sin(i)**2,.038,.20+.282*cos(i*.611)**2,
             cols[i%6],True)


def populate(web):
    global WEB,RNG
    WEB=web
    RNG=np.random.default_rng(2801)
    PARTS.clear();PROPS.clear();SEATS.clear();HULLS.clear();AREAS.clear()
    shell()
    ceiling()
    workplace()
    conference()
    lounge()
    pantry()
    archive()
    planting()

def metadata():
    return {
        'scope':'28th floor, original Central office interior; excludes exterior and lift car',
        'unit':'m','transform':'Blender (x,y,z) to Three (x,z,-y); yaw Z becomes yaw Y in radians',
        'room':{'bounds_blender':[[-9,-2,0],[9,13,3.48]],'bounds_three':[[-9,0,-13],[9,3.48,2]],
            'root':'Office_28','spawn':paired((0,1.33,0)), 'forward':paired((0,1,0)),
            'entrance_blender':[[-.72,0.,0.],[.72,.15,2.50]],
            'reserved_lift_blender':[[-1.4,-2.,0.],[1.4,0.,3.48]],
            'curtain_wall':paired((0,12.955,1.74)),
            'side_openings_blender':[[-9.,2.27,4.02,2.608],[9.,2.27,4.02,2.608]],
            'meeting_opening_blender':[[-2.30,5.331,0.],[-2.24,6.977,3.48]]},
        'seat_pivots':SEATS,'interactions':PROPS,'collision_boxes':HULLS,
        'suggested_area_lights':AREAS,'lift_car_included':False,
        'cameras':[
          dict(name=name,at=paired(at),target=paired(target),lens_mm=f)
          for name,at,target,f in (
             ('Lift_to_Bay',(.27,1.30,1.62),(.18,9.77,1.47),24.),
             ('Partner',(.518,6.583,1.448),(3.82,9.24,1.153),35.),
             ('Task',(3.46,8.187,1.211),(3.57,9.135,1.125),39.),
             ('Conference',(-2.688,5.514,1.633),(-5.70,8.627,1.273),27.),
             ('Lounge',(-1.01,3.936,1.272),(-5.187,-.634,1.183),33.),
             ('Counter',(1.13,3.405,1.43),(5.07,.332,1.41),30.),
             ('Bay_return',(-.918,12.242,1.54),(1.098,.626,1.34),25.))]}

def source_part(g):
    return PARTS[g.source] if g.source else g
def world_points(g):
    return np.asarray(source_part(g).vertices)@yaw2(g.yaw).T+g.origin

def selfcheck():
    """Independent of bpy. Checks pivots, free paths, topology and export budget."""
    used=set();stats=[];points=[];tri=verts=loops=groups=0
    for name,part in PARTS.items():
        p=source_part(part)
        xyz=world_points(part)
        assert xyz.ndim==2 and xyz.shape[1]==3 and np.isfinite(xyz).all(),name
        points.append(xyz)
        assert xyz[:,0].min()>=-9.00001 and xyz[:,0].max()<=9.00001,(name,'x',xyz.min(0),xyz.max(0))
        assert xyz[:,1].min()>=-2.00001 and xyz[:,1].max()<=13.00001,(name,'y',xyz.min(0),xyz.max(0))
        assert xyz[:,2].min()>=-.16601 and xyz[:,2].max()<=3.57001,(name,'z',xyz.min(0),xyz.max(0))
        assert not np.any((np.abs(xyz[:,0])<1.39999)&(xyz[:,1]<-.00001)),name
        assert not np.any((np.abs(xyz[:,0])<.719999)&(xyz[:,1]<.157)&
                         (xyz[:,2]<2.499999)&(xyz[:,2]>.000001)),name
        assert len(p.mat)==len(p.faces)==len(p.smooth) and len(p.faces)>0
        used.update(p.mat)
        groups+=len({m if m in SPECIAL else 'Atlas' for m in p.mat})
        if part.source:continue
        corners=sum(map(len,p.faces));nt=corners-2*len(p.faces)
        assert max(max(f) for f in p.faces)<len(xyz) and all(len(set(f))==len(f)>=3 for f in p.faces),name
        tri+=nt;verts+=len(xyz);loops+=corners
        stats.append((name,len(xyz),nt,corners))
    assert used.issubset(set(COLOURS)),used-set(COLOURS)
    screen=world_points(PARTS['Screen_Work'])
    assert np.allclose(screen.mean(0),(3.55,9.13,1.145))
    assert np.allclose(screen.max(0)-screen.min(0),(.648,0,.3645))
    assert np.allclose(unit(np.cross(screen[1]-screen[0],screen[2]-screen[0])),(0,-1,0))
    assert SEATS[0]['node']=='Chair_Work' and SEATS[0]['hip']['blender']==[3.55,8.18,.567]
    assert np.allclose(SEATS[0]['facing']['three'],(0,0,-1))
    assert all(q['node'] in PARTS for q in SEATS)
    for name in PROPS:
        assert name in PARTS
    # Check a continuous 64 cm wide, 2.1 m tall envelope along the entry axis.
    for box in HULLS:
        x,y,z=box['center']['blender']
        dx,dy,dz=box['size_blender'];a=box['yaw']
        if y+.5*dy<=0 or y-.5*dy>12.15 or z-.5*dz>2.1:continue
        assert abs(x)-.5*(abs(cos(a))*dx+abs(sin(a))*dy)>.32,box
    pts=np.vstack(points)
    return dict(objects=len(PARTS),unique_meshes=len(stats),vertices=verts,triangles=tri,
         loops=loops,instanced_triangles=sum(sum(len(f)-2 for f in source_part(p).faces)
                                  for p in PARTS.values()),materials=len(used),web_draws=groups,
         extent_blender=[vec(pts.min(0)),vec(pts.max(0))],seats=len(SEATS),anchors=len(PROPS),
         largest=sorted(stats,key=lambda a:a[2],reverse=True)[:10])

def encoded(key):
    return np.frombuffer(bytes.fromhex(COLOURS[key][0]),dtype=np.uint8).astype(np.float32)/255.
def linear(h):
    c=np.frombuffer(bytes.fromhex(h),dtype=np.uint8).astype(np.float32)/255.
    return tuple(float(x) for x in np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
def texture_fields(key,size):
    """Metric grain and weave. Periodic synthesis, no photos or baked reflections."""
    rng=np.random.default_rng(171+list(TEXTURED).index(key))
    v,u=np.mgrid[0:size,0:size].astype(np.float32)/size
    def field(nx,ny):
        x=nx*u;y=ny*v
        i=x.astype('i');j=y.astype('i')
        s=x-i;t=y-j;s=s*s*(3-2*s);t=t*t*(3-2*t)
        n=rng.standard_normal((ny,nx),dtype=np.float32)
        return (1-t)*((1-s)*n[j,i]+s*n[j,(i+1)%nx])+t*((1-s)*n[(j+1)%ny,i]+s*n[(j+1)%ny,(i+1)%nx])
    broad=field(5,5);fine=field(37,41);fuzz=rng.standard_normal((size,size),dtype=np.float32)
    tint=np.zeros((size,size,3),dtype=np.float32)
    if key=='Walnut':
        plank=field(3,11);rays=field(5,min(size//3,115))
        drift=.0048*field(3,5)+.0014*field(8,13)
        rings=np.sin(tau*(38*(v+drift)+.25*plank+.018*rays))
        cut=np.exp(-24*(rings+.81)**2)
        pores=np.maximum(field(16,min(300,size//2))-1.1,0)
        shade=.072*plank+.034*broad+.074*rays+.018*rings-.102*cut-.033*pores+.008*fuzz
        tint[:,:,0]=.013*plank
        height=.031*rays-.043*cut-.020*pores+.006*fuzz
    elif key=='Terrazzo':
        # Warm ground with two distributions of pale and graphite aggregate.
        shade=.012*broad+.014*fine+.012*fuzz
        chip=np.zeros_like(fuzz)
        for density,lo,hi in [(2300,.0013,.0038),(196,.0042,.0092)]:
            for _ in range(density):
                x,y=rng.integers(0,size,2);r=rng.uniform(lo,hi)*size
                a=rng.uniform(-pi,pi);w=r*rng.uniform(.4,.9)
                m=math.ceil(r)
                t,s=np.mgrid[-m:m+1,-m:m+1]
                keep=((cos(a)*s+sin(a)*t)/r)**2+((sin(a)*s-cos(a)*t)/w)**2<1.
                chip[(y+t[keep])%size,(x+s[keep])%size]=rng.choice([-.22,-.088,.06,.12])
        shade+=chip
        height=.005*fine+.004*fuzz+.077*chip
    elif key in ['Carpet','AshRug']:
        frequency=72 if key=='Carpet' else 44
        weave=(np.sin(frequency*tau*u+.14*fine)*np.cos(frequency*tau*v-.19*fine))
        a=field(16,size//2);b=field(size//2,21)
        directional=np.where((np.floor(3*u)+np.floor(3*v))%2,a,b)
        if key=='AshRug':directional=.4*a+.6*b
        shade=.017*broad+.066*directional+.057*weave+.063*fuzz
        height=.057*weave+.066*directional+.037*fuzz
    elif key=='WhiteStone':
        vein=np.exp(-40*(broad+.3*field(17,11)+.07*fine)**2)
        shade=.029*broad-.066*vein+.012*fine+.005*fuzz
        tint[:,:,0]=.020*vein
        height=.012*broad-.004*vein+.002*fuzz
    else:
        patina=field(52,57)
        shade=.023*broad+.021*fine+.034*patina+.032*fuzz
        height=.019*fine+.019*patina+.021*fuzz
    base=encoded(key)*(1+shade[:,:,None])+tint
    grad=lambda axis:np.roll(height,-1,axis)-np.roll(height,1,axis)
    strength={'Walnut':.52,'WhiteStone':.62,'Terrazzo':.85}.get(key,.76)
    ndi=np.stack((-grad(1)*strength,-grad(0)*strength,np.ones_like(height)),axis=2)
    ndi=.5+.5*ndi/np.linalg.norm(ndi,axis=2,keepdims=True)
    return np.clip(base,0,1),ndi

def pack_map(name,arr,linear_data=False):
    import bpy
    from PIL import Image
    px=np.clip(np.rint(arr[::-1]*255),0,255).astype(np.uint8)
    with tempfile.TemporaryDirectory(prefix='h28-') as d:
        f=Path(d)/(name+'.png')
        Image.fromarray(px).save(str(f),compress_level=6)
        image=bpy.data.images.load(str(f),check_existing=False)
        image.name=name
        image.colorspace_settings.name='Non-Color' if linear_data else 'sRGB'
        image.pack()
        image.filepath_raw='//Packed/'+name+'.png'
    return image

def new_material(k):
    import bpy
    m=bpy.data.materials.new('28_'+k)
    m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links
    bs=n.get('Principled BSDF')
    return m,n,l,bs

def image_node(nodes,name,arr,x,y,raw=False):
    img=nodes.new('ShaderNodeTexImage');img.image=pack_map(name,arr,raw)
    img.location=(x,y);img.label=name
    return img

def library():
    used={m for p in PARTS.values() for m in p.mat}
    materials={};swatches={}
    if WEB:
        # Share solid finishes, retaining correct roughness and metalness per swatch.
        keys=sorted(used-SPECIAL)
        side=8 if len(keys)<=64 else 16
        array=np.zeros((side*16,side*16,3),'f')
        packed=np.zeros_like(array)
        for i,k in enumerate(keys):
            x,y=i%side,i//side
            c,r,a=COLOURS[k]
            array[y*16:y*16+16,x*16:x*16+16]=encoded(k)
            packed[y*16:y*16+16,x*16:x*16+16]=(1.,r,a)
            swatches[k]=((x+.5)/side,(y+.5)/side)
        m,n,l,bs=new_material('ArchitecturalFinishes')
        base=image_node(n,'28_Colour',array,-751,410)
        pack=image_node(n,'28_PackedORM',packed,-751,80,True)
        base.interpolation='Closest';pack.interpolation='Closest'
        sep=n.new('ShaderNodeSeparateColor');sep.location=(-381,-121);sep.mode='RGB'
        l.new(base.outputs['Color'],bs.inputs['Base Color'])
        l.new(pack.outputs['Color'],sep.inputs['Color'])
        l.new(sep.outputs[1],bs.inputs['Roughness'])
        l.new(sep.outputs[2],bs.inputs['Metallic'])
        materials['Atlas']=m
    for key in sorted(used):
        if key in swatches:continue
        colour,roughness,metalness=COLOURS[key]
        m,n,l,bs=new_material(key)
        rgba=(*linear(colour),TRANSPARENT.get(key,1.))
        bs.inputs['Base Color'].default_value=rgba
        bs.inputs['Metallic'].default_value=metalness
        bs.inputs['Roughness'].default_value=roughness
        m.diffuse_color=rgba
        if key in TRANSPARENT:
            bs.inputs['Alpha'].default_value=TRANSPARENT[key]
            m.surface_render_method='BLENDED'
            if hasattr(m,'use_transparency_overlap'):m.use_transparency_overlap=False
        if key in EMISSION:
            bs.inputs['Emission Color'].default_value=rgba
            bs.inputs['Emission Strength'].default_value=EMISSION[key]
        if key in TEXTURED:
            scale=quality(256,768)
            if key=='Walnut':scale=quality(512,1024)
            base,normal=texture_fields(key,scale)
            im=image_node(n,'28_'+key+'_base',base,-780,360)
            l.new(im.outputs['Color'],bs.inputs['Base Color'])
            if not WEB or key in ('Walnut','Terrazzo','Carpet','Saddle'):
                nm=image_node(n,'28_'+key+'_normal',normal,-780,-75,True)
                normalnode=n.new('ShaderNodeNormalMap');normalnode.location=(-366,-53)
                normalnode.inputs['Strength'].default_value=.69
                l.new(nm.outputs['Color'],normalnode.inputs['Color'])
                l.new(normalnode.outputs['Normal'],bs.inputs['Normal'])
        materials[key]=m
    return materials,swatches

def map_loops(p,swatches):
    # Texture coordinates normalised by physical span, not the object bounding box.
    if p.name=='Screen_Work':
        return np.asarray([(0,0),(1,0),(1,1),(0,1)],dtype=np.float32)
    xyz=np.asarray(p.vertices,dtype=np.float32)
    keys=list(dict.fromkeys(p.mat))
    index={k:i for i,k in enumerate(keys)}
    facekey=np.asarray([index[k] for k in p.mat],dtype=np.int32)
    cornercount=np.asarray([len(f) for f in p.faces],dtype=np.int32)
    indices=np.fromiter((i for f in p.faces for i in f),dtype=np.int32)
    corners=xyz[indices]
    starts=np.cumsum(cornercount)-cornercount
    nxt=np.roll(corners,-1,axis=0);nxt[starts+cornercount-1]=corners[starts]
    base=np.repeat(corners[starts],cornercount,axis=0)
    normals=np.add.reduceat(np.cross(corners-base,nxt-base),starts,axis=0)
    assert np.all(np.linalg.norm(nxt-corners,axis=1)>1.e-6),p.name
    assert np.all(np.linalg.norm(normals,axis=1)>2.e-11),p.name
    major=np.repeat(np.argmax(np.abs(normals),axis=1),cornercount)
    perloopkey=np.repeat(facekey,cornercount)
    uv=corners[:,:2].copy()
    uv[major==0]=corners[major==0,1:3]
    uv[major==1]=corners[major==1][:,[0,2]]
    for k in keys:
        m=perloopkey==index[k]
        if k in swatches:uv[m]=swatches[k]
        else:
            if k=='Walnut':
                vertical=m&(major!=2)
                uv[vertical]=uv[vertical][:,::-1]
            uv[m]/=TEXTURED.get(k,(1.,1.))
    return uv

def convert(p,materials,swatches):
    import bpy
    me=bpy.data.meshes.new(p.name+'_mesh')
    me.from_pydata([tuple(v) for v in p.vertices],[],p.faces)
    me.update()
    assert len(me.polygons)==len(p.faces)
    tags=['Atlas' if k in swatches else k for k in p.mat]
    slots={tag:j for j,tag in enumerate(dict.fromkeys(tags))}
    for tag in slots:me.materials.append(materials[tag])
    me.polygons.foreach_set('material_index',[slots[t] for t in tags])
    me.polygons.foreach_set('use_smooth',p.smooth)
    layer=me.uv_layers.new(name='DisplayUV' if p.name=='Screen_Work' else 'MetricUV')
    tex=map_loops(p,swatches)
    assert len(tex)==len(me.loops) and np.isfinite(tex).all(),p.name
    layer.uv.foreach_set('vector',tex.ravel())
    me.update()
    return me


def make_blender():
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.name='Central | 28'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1.
    scene.render.threads_mode='FIXED'
    scene.render.threads=2
    scene.render.fps=24
    scene.render.fps_base=1.
    groups={}
    for name in sorted({p.group for p in PARTS.values()}|({'10_Light_Camera'} if not WEB else set())):
        group=bpy.data.collections.new(name)
        groups[name]=group;scene.collection.children.link(group)
    root=bpy.data.objects.new('Office_28',None)
    scene.collection.objects.link(root)
    root.empty_display_type='PLAIN_AXES';root.empty_display_size=.207
    root['floor_level']=28;root['clear_height_m']=3.48
    materials,swatches=library()
    lookup={}
    seats={s['node']:s for s in SEATS}
    for p in PARTS.values():
        mesh=lookup[p.source].data if p.source else convert(p,materials,swatches)
        ob=bpy.data.objects.new(p.name,mesh)
        groups[p.group].objects.link(ob)
        ob.parent=root;ob.location=tuple(p.origin);ob.rotation_euler.z=p.yaw
        if p.role:ob['role']=p.role
        if p.name in PROPS:ob['interaction']=PROPS[p.name]['kind']
        if p.name in seats:ob['interaction']='seat'
        lookup[p.name]=ob
    if not WEB:
        def aimed(name,data,at,target):
            ob=bpy.data.objects.new(name,data)
            groups['10_Light_Camera'].objects.link(ob)
            ob.parent=root;ob.location=tuple(at)
            ob.rotation_euler=(Vector(target)-Vector(at)).to_track_quat('-Z','Y').to_euler()
            return ob
        for spec in AREAS:
            data=bpy.data.lights.new(spec['name'],'AREA')
            data.shape='RECTANGLE'
            data.size=spec['width'];data.size_y=spec['height']
            data.energy=spec['watts'];data.color=linear(spec['colour'])
            aimed(spec['name'],data,spec['position']['blender'],spec['target']['blender'])
        for i,spec in enumerate(metadata()['cameras']):
            cam=bpy.data.cameras.new(spec['name'])
            cam.lens=spec['lens_mm'];cam.sensor_width=36
            cam.clip_start=.025;cam.clip_end=10000
            ob=aimed('View_'+spec['name'],cam,spec['at']['blender'],spec['target']['blender'])
            if i==0:scene.camera=ob
        txt=bpy.data.texts.new('office_points.json')
        txt.write(json.dumps(metadata(),indent=2,ensure_ascii=False)+'\n')
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active
                    sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
                    sp.overlay.show_overlays=False
                    sp.region_3d.view_perspective='CAMERA';sp.clip_start=.02
    bpy.context.view_layer.update()
    s=lookup['Screen_Work']
    assert (s.matrix_world.translation-Vector((3.55,9.13,1.145))).length<1.e-5
    assert len(s.data.materials)==1 and len(s.data.polygons)==1
    assert s.data.polygons[0].normal.y<-.999
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
    return dict(blender=bpy.app.version_string,materials=len(bpy.data.materials),
         images=len([i for i in bpy.data.images if i.packed_file]),
         meshes=len(bpy.data.meshes),lights=len(bpy.data.lights),cameras=len(bpy.data.cameras))

def inspect_glb(path):
    """Verify actual exported bytes, not just the authored scene."""
    blob=path.read_bytes()
    magic,version,size,jlen,tag=struct.unpack_from('<4sIII4s',blob)
    assert magic==b'glTF' and version==2 and size==len(blob) and tag==b'JSON'
    doc=json.loads(blob[20:20+jlen])
    assert not any('uri' in img for img in doc.get('images',[]))
    assert not any('uri' in b for b in doc['buffers'])
    nodes={node.get('name'):node for node in doc['nodes']}
    required=set(PARTS)|{'Office_28'}
    assert not required-set(nodes),sorted(required-set(nodes))
    node=nodes['Screen_Work']
    assert np.allclose(node['translation'],[3.55,1.145,-9.13]),node
    primitives=doc['meshes'][node['mesh']]['primitives']
    assert len(primitives)==1 and 'TEXCOORD_0' in primitives[0]['attributes']
    primitive=primitives[0]
    def unpack(name,width):
        acc=doc['accessors'][primitive['attributes'][name]]
        assert acc['componentType']==5126
        view=doc['bufferViews'][acc['bufferView']]
        offset=28+jlen+acc.get('byteOffset',0)+view.get('byteOffset',0)
        return np.ndarray((acc['count'],width),dtype='<f4',buffer=blob,offset=offset,
                  strides=(view.get('byteStride',4*width),4))
    points=unpack('POSITION',3);normals=unpack('NORMAL',3);uv=unpack('TEXCOORD_0',2)
    assert np.allclose(np.ptp(points,axis=0),[.648,.3645,0.],atol=1.e-6)
    assert np.allclose(normals,[0.,0.,1.])
    assert np.allclose(uv[:,0],points[:,0]/.648+.5,atol=1.e-5)
    assert np.allclose(uv[:,1],.5-points[:,1]/.3645,atol=1.e-5)
    assert len(blob)<=12_000_000,('Web byte budget',len(blob))
    primitives=[p for mesh in doc['meshes'] for p in mesh['primitives']]
    count=sum(doc['accessors'][p['indices']]['count']//3 for p in primitives)
    return dict(bytes=len(blob),root='Office_28',primitives=len(primitives),
        triangles=count,images=len(doc.get('images',[])),materials=len(doc['materials']),
        extensions=doc.get('extensionsUsed',[]),screen_uv_checked=True)

def test_geometry():
    stats=selfcheck()
    for p in PARTS.values():
        if p.source:continue
        uv=map_loops(p,{})
        assert np.isfinite(uv).all() and len(uv)==sum(map(len,p.faces)),p.name
    return stats

def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=OUT,help='Directory for generated files')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true',help='Numerical checks only, writes no files and never imports bpy')
    mode.add_argument('--points-only',action='store_true',help='Write only office_points.json, without bpy')
    mode.add_argument('--web',action='store_true',help='Omit the high-detail Blender file')
    mode.add_argument('--blend',action='store_true',help='Omit the Three.js asset')
    options=p.parse_args()
    out=options.out.resolve()
    if options.check:
        prior=None
        for web in [True,False]:
            populate(web)
            print('CHECK',('web' if web else 'blend'),json.dumps(test_geometry()),flush=True)
            if prior is not None:assert prior==json.dumps(metadata(),sort_keys=True)
            prior=json.dumps(metadata(),sort_keys=True)
        for key in TEXTURED:
            c,n=texture_fields(key,64)
            assert np.isfinite(c).all() and np.isfinite(n).all()
        print('Geometry, anchors, UVs and texture arithmetic passed. No files written.')
        return
    out.mkdir(exist_ok=True,parents=True)
    if options.points_only:
        populate(True);selfcheck()
        write_json(out/'office_points.json',metadata())
        return
    runtime=out/'.runtime';runtime.mkdir(exist_ok=True)
    tempfile.tempdir=str(runtime)
    import bpy
    report={}
    start=time.monotonic()
    prior=None
    for web in ([True] if options.web else [False] if options.blend else [False,True]):
        mode='web' if web else 'blend'
        populate(web)
        stats=test_geometry()
        print('MODEL',mode,json.dumps(stats),flush=True)
        if prior is not None:assert prior==json.dumps(metadata(),sort_keys=True)
        prior=json.dumps(metadata(),sort_keys=True)
        stats['blender_result']=make_blender()
        if web:
            dst=out/'Office_web.glb'
            bpy.ops.export_scene.gltf(filepath=str(dst),check_existing=False,export_format='GLB',
                export_image_format='AUTO',export_materials='EXPORT',export_texcoords=True,
                export_normals=True,export_tangents=False,export_animations=False,
                export_yup=True,export_extras=True,export_cameras=False,export_lights=False,
                export_apply=False)
            stats['glb']=inspect_glb(dst)
        else:
            dst=out/'Office.blend'
            bpy.ops.wm.save_as_mainfile(filepath=str(dst),check_existing=False,compress=True)
        stats['filename']=dst.name;stats['bytes']=dst.stat().st_size
        stats['sha256']=hashlib.sha256(dst.read_bytes()).hexdigest()
        print('WROTE',dst.name,stats['bytes'],flush=True)
        report[mode]=stats
    report['elapsed_s']=round(time.monotonic()-start,2)
    write_json(out/'office_points.json',metadata())
    write_json(out/'Office_qa.json',report)

if __name__=='__main__':
    main()
