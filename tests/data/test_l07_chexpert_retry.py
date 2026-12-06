from pathlib import Path
import sys
from io import BytesIO
import numpy as np
import pytest
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from build_l07_worklist import decode_chex_payload
from retry_l07_chexpert import recombine

@pytest.mark.parametrize('mode,shape', [('L',(4,5)),('RGB',(4,5,3))])
def test_decode(mode,shape):
    a=np.arange(np.prod(shape),dtype=np.uint8).reshape(shape)
    f=BytesIO(); Image.fromarray(a).save(f,format='PNG')
    raw,actual,actual_mode=decode_chex_payload({'bytes':f.getvalue()})
    assert actual_mode==mode and np.array_equal(actual,a)

def test_no_bytes():
    with pytest.raises(ValueError,match='missing_bytes'): decode_chex_payload({'bytes':None})

def test_no_alpha():
    f=BytesIO(); Image.new('RGBA',(3,3)).save(f,format='PNG')
    with pytest.raises(ValueError,match='unsupported_pixel_profile'): decode_chex_payload(f.getvalue())

def row(i,s,sha,flags=()):
    return dict(image_id=i,source=s,source_sha256=sha,patient_group_candidate='p',candidate_symbol='a',pixel_hash=None,reasons=list(flags),duplicate_cluster_id=None)

def test_recombine():
    old=[row('a','rsna','x'),row('b','rsna','x',['duplicate_redundant']),row('c','chexpert',None,['decode_or_read_failure'])]
    new=[row('c','chexpert','x')]
    result=recombine(old,new)
    assert all('duplicate_unresolved' in r['reasons'] for r in result)
    assert old[1]['reasons']==['duplicate_redundant']

def test_inventory_change():
    with pytest.raises(ValueError): recombine([row('a','rsna','x'),row('b','chexpert',None)], [row('c','chexpert','x')])
