"""Recover editable planar quads from ordered views of the indexed triangles.
Only an internal diagonal of a convex coplanar pair with one material is eligible.
Seams between independent parts and all coordinates remain intact.
"""
import numpy as np
def recover(v,t,mats):
    n=len(t)
    if n<2:return t.ravel(),np.arange(0,3*n,3,dtype=np.int32),mats
    a,b=t[:-1],t[1:]
    forward=(a[:,0]==b[:,0])&(a[:,2]==b[:,1])
    reverse=(a[:,0]==b[:,0])&(a[:,1]==b[:,2])
    idx=np.flatnonzero((mats[1:]==mats[:-1])&(forward|reverse))
    if not len(idx):return t.ravel(),np.arange(0,3*n,3,dtype=np.int32),mats
    q=np.column_stack((a[idx],b[idx,2]))
    rev=reverse[idx]
    q[rev]=np.column_stack((b[idx[rev]],a[idx[rev],2]))
    coords=v[q].astype('f8')
    d=np.roll(coords,-1,axis=1)-coords
    normals=np.cross(d,np.roll(d,-1,axis=1))
    norm=np.linalg.norm(normals,axis=2)
    unit=normals/np.maximum(norm[:,:,None],1e-14)
    diff=unit-unit[:,:1,:]
    valid=(norm.min(1)>1.e-7)&(np.abs(diff).max(axis=(1,2))<1.45e-4)
    idx=idx[valid];q=q[valid]
    if not len(idx):return t.ravel(),np.arange(0,3*n,3,dtype=np.int32),mats
    # Long planar fans can have overlapping candidate pairs; pick alternate pairs.
    run=np.r_[True,np.diff(idx)>1];order=np.arange(len(idx))
    keep=(order-np.maximum.accumulate(np.where(run,order,0)))%2==0
    idx=idx[keep];q=q[keep]
    mask=np.ones(n,dtype=bool);mask[idx+1]=False
    lens=np.full(n,3,'i4');lens[idx]=4;lens[~mask]=0
    offsets=np.cumsum(lens,dtype='i4')-lens
    loops=np.empty(3*n-2*len(idx),dtype='i4')
    for c in range(3):loops[offsets[mask]+c]=t[mask,c]
    for c in range(4):loops[offsets[idx]+c]=q[:,c]
    return loops,offsets[mask],mats[mask]
