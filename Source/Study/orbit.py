"""The filmback and paths are shared by the quick study and the editable project."""
import math
import numpy as np
from pathlib import Path
P=Path('Source/Study/Central')
D=Path('Dist/Depth')
fps=24
length=72
names='mancheung curb bus pier terminal gate deck lastlight'.split()
# Lens on 36mm filmback, near limit in virtual metres, first and last position XYZ (Y forward),
# yaw, pitch, roll in degrees, and crop factor. No orthographic or affine animation.
paths=[
 (25,2.60,(-.054,-.14,.018, -1.70,1.7,0.,1.243),(.094,.425,.030,1.56,-1.63,0.,1.167)),
 (33,2.00,(.031,.085,-.02, 1.7,-.45,-.32,1.152),(-.047,-.016,.069,-1.45,1.15,.03,1.177)),
 (27,2.75,(-.12,.05,.0,-2.30,-1.,0.,1.232),(.081,.173,.017,.625,1.5,0.,1.146)),
 (26,3.30,(.125,.146,.056,-1.9,-1.8,-.20,1.206),(-.113,.022,.02,-.53,1.5,.05,1.125)),
 (24,2.20,(.043,-.09,-.019,-1.7,-.22,0.,1.156),(-.026,.42,.017,1.25,.14,0.,1.128)),
 (46,1.04,(-.008,.052,-.009,-1.55,-.65,.05,1.215),(.027,-.002,.01,1.19,.72,-.15,1.136)),
 (27,1.60,(-.026,.047,.009,-1.21,-1.10,-.55,1.139),(.038,.001,.025,1.25,.20,.41,1.098)),
 (48,5.,(.072,.094,-.018,-.6,.2,-.04,1.145),(-.068,.001,.018,.21,.0,.02,1.062))]
def camera(shot,f):
    lens,near,a,b=paths[shot]
    t=f/(length-1)
    u=.61*t+.39*t*t*(3-2*t)
    x,y,z,yaw,pitch,roll,crop=[l+(r-l)*u for l,r in zip(a,b)]
    if shot==6:
        pitch+=.24*math.sin(t*4.85)
        roll-=.27*math.sin(t*5.72)
        z+=.012*math.sin(t*4.85)
    if shot in (0,2,4):x+=.009*math.sin(t*math.pi)
    return [x,y,z,math.radians(yaw),math.radians(pitch),math.radians(roll),crop*lens]
def lattice(w,h):
    return np.meshgrid(np.linspace(0,1,w,dtype=np.float32),np.linspace(0,1,h,dtype=np.float32))
def vertexdata(shot,r):
    h,w=r.shape
    u,v=lattice(w,h)
    lens,near,*_=paths[shot]
    # Far-field silhouettes approach optical infinity.
    if shot==7:r=np.maximum(0.,(v-.722)*2.1)+.007
    if shot==6:r=np.where((v<.52)&(r<.26),r*.15,r)
    z=near/(.036+.964*r)
    x=(u-.5)*36/lens*z
    up=(.5-v)*(36*9/16)/lens*z
    return np.stack((x,z,up,u,v),axis=-1).astype('f4')
def tris(w,h):
    a=np.arange(h*w,dtype='i4').reshape(h,w)[:-1,:-1].reshape(-1,1)
    return a+np.array([0,w,1,1,w,w+1],dtype='i4')
