"""Exact normalized duplicate check on admitted rows only, before Gold publication."""
import hashlib, struct
import numpy as np
from .plan_a_builder import require,local,verify_object,BASE_USES
from .pixel_readers import decode_chexpert_bytes
from .validate import audit_pixels

def normalized_digest(array):
    a=np.asarray(array)
    if a.ndim==3 and a.shape[2]==3 and np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,0],a[:,:,2]): a=a[:,:,0]
    require(a.ndim==2 and a.dtype.kind in 'ui' and all(0<n<=4096 for n in a.shape),'Invalid grayscale array')
    a=a.astype(np.float64); lo,hi=a.min(),a.max(); require(hi>lo,'Constant image')
    q=np.ascontiguousarray(np.rint((a-lo)/(hi-lo)*65535).astype('<u2'))
    return hashlib.sha256(b'normalized_exact_v1\0'+struct.pack('<II',*q.shape)+q.tobytes()).hexdigest()

def compare_admitted(root, rows, rights):
    from ..inference.preprocessing import decode_rsna_candidate
    from .plan_a_external import decode_external_v2
    seen={}; evidence=hashlib.sha256(); count=0
    for r in sorted(rows,key=lambda r:r['image_id']):
        if r['exclusion_reason']: continue
        uses=BASE_USES+ (('evaluation',) if r['source']=='vinbigdata' else ('training','evaluation'))
        rights.check(r,uses)
        for dep in r['label_provenance']: rights.check(dep,uses)
        verify_object(root,r); p=local(root,r['image_path'])
        if r['source']=='rsna':
            a,_,_=decode_rsna_candidate(p); rawhash=audit_pixels(a)['pixel_hash']
        elif r['source']=='chexpert':
            a=decode_chexpert_bytes(p.read_bytes()); rawhash=audit_pixels(a)['pixel_hash']
        elif r['source']=='vinbigdata':
            a,fields=decode_external_v2(p.read_bytes()); rawhash=fields['pixel_hash']
        else: raise ValueError('Unknown source')
        require(rawhash==r['pixel_hash'] and a.shape[:2]==(r['height'],r['width']),'Decoded identity changed')
        h=normalized_digest(a)
        require(h not in seen,'Normalized collision: review privately before creating Gold')
        seen[h]=r['image_id']; count+=1
        evidence.update(r['image_id'].encode()+b'\0'+h.encode()+b'\n')
    require(count>0,'No rows reviewed')
    return 'normalized_exact_v1:'+str(count)+':'+evidence.hexdigest()
