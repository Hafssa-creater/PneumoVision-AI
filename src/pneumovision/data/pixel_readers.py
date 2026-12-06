"""Pure file decoders; caller must establish rights and verify file identity."""
from io import BytesIO
import numpy as np
from PIL import Image

def decode_chexpert_bytes(raw):
    if not isinstance(raw,bytes) or not raw or len(raw)>128*1024**2:
        raise ValueError('Invalid image size')
    with Image.open(BytesIO(raw)) as img:
        if img.format not in ('PNG','JPEG') or getattr(img,'n_frames',1)!=1 or img.mode not in ('L','RGB','I;16','I;16B','I;16L','I') or not all(0<n<=4096 for n in img.size):
            raise ValueError('Unsupported CheXpert profile')
        a=np.array(img)
    if a.ndim==3 and (a.shape[2]!=3 or not np.array_equal(a[:,:,0],a[:,:,1]) or not np.array_equal(a[:,:,0],a[:,:,2])):
        raise ValueError('Unequal RGB')
    if a.dtype.kind not in 'ui' or a.ndim not in (2,3) or a.min()==a.max():
        raise ValueError('Unsupported or constant pixels')
    return a
