"""Estimate a separate inverse-distance buffer for each projective texture."""
import os,sys,math
from pathlib import Path
import cv2,numpy as np
import onnxruntime as rt
def fetch():
    opt=rt.SessionOptions()
    opt.intra_op_num_threads=3
    opt.inter_op_num_threads=1
    return rt.InferenceSession('/tmp/depth.onnx',sess_options=opt,providers=['CPUExecutionProvider'])
def edge_aware(img,d):
    # Guided linear estimates around each pixel to anchor depth edges to features.
    g=cv2.cvtColor(img,cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    def box(x):return cv2.boxFilter(x,-1,(17,17),normalize=True,borderType=cv2.BORDER_REFLECT)
    gm=box(g);dm=box(d)
    a=(box(g*d)-gm*dm)/(box(g*g)-gm*gm+0.001)
    return box(a)*g+box(dm-a*gm)
P=Path('Source/Study/Central')
D=Path('Dist/Depth')
D.mkdir(exist_ok=True,parents=True)
session=fetch()
layer=session.get_inputs()[0]
print(layer.name,layer.shape,flush=True)
for path in sorted(P.glob('*.png')):
    img=cv2.cvtColor(cv2.imread(str(path)),cv2.COLOR_BGR2RGB)
    h,w=img.shape[:2]
    sh,sw=(layer.shape[-2:])
    if not isinstance(sh,int):sh=518
    if not isinstance(sw,int):sw=14*round(w/h*sh/14)
    data=cv2.resize(img,(sw,sh),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255.
    data=(data-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
    d=session.run(None,{layer.name:np.ascontiguousarray(data.transpose(2,0,1)[None])})[0].squeeze().astype(np.float32)
    lo,hi=np.quantile(d,[0.003,.999])
    d=np.clip((d-lo)/(hi-lo),0,1).astype(np.float32)
    print(path.stem,d.shape,float(lo),float(hi),flush=True)
    dep=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC)
    dep=edge_aware(img,dep)
    dep=cv2.bilateralFilter(dep,7,0.042,3.0)
    cv2.imwrite(str(D/(path.stem+'.png')),np.rint(np.clip(dep,0,1)*65535).astype('uint16'))
    assert np.isfinite(dep).all() and dep.std()>.04

