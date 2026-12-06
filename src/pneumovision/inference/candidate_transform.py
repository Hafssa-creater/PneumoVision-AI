"""Proposed shared pixel transform; not an approved real recipe or loader."""
import numpy as np
import torch
import torch.nn.functional as F


def transform_candidate_pixels(array, *, split, generator=None):
    """Pure transformation, no file access. RGB accepted only if identical channels."""
    if split not in ('train','val','inference'):
        raise ValueError('Candidate development or inference fixture only')
    a=np.asarray(array)
    if a.ndim==3 and a.shape[2]==3 and np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,0],a[:,:,2]):
        a=a[:,:,0]
    if a.ndim!=2 or a.dtype.kind not in 'ui' or not all(0<n<=4096 for n in a.shape):
        raise ValueError('Unsupported candidate pixel profile')
    h,w=a.shape
    x=torch.from_numpy(np.array(a,dtype=np.float32,copy=True))
    lo,hi=x.min(),x.max()
    if hi<=lo: raise ValueError('Constant image')
    x=(x-lo)/(hi-lo)
    scale=min(224/h,224/w); nh,nw=max(1,round(h*scale)),max(1,round(w*scale))
    x=F.interpolate(x[None,None],size=(nh,nw),mode='bilinear',align_corners=False,antialias=True)[0,0]
    if split=='train':
        if generator is None: raise ValueError('Explicit generator required')
        x=(x*(.9+.2*torch.rand((),generator=generator).item())).clamp(0,1)
    top,left=(224-nh)//2,(224-nw)//2
    canvas=torch.zeros((224,224)); canvas[top:top+nh,left:left+nw]=x
    rgb=canvas[None].repeat(3,1,1)
    mean=torch.tensor([.485,.456,.406])[:,None,None]; std=torch.tensor([.229,.224,.225])[:,None,None]
    out=(rgb-mean)/std
    if not torch.isfinite(out).all(): raise ValueError('Nonfinite tensor')
    return out,dict(raw_hw=(h,w),resized_hw=(nh,nw),model_hw=(224,224),sx=nw/w,sy=nh/h,left=left,top=top)
