import numpy as np
import pytest
import torch
from pneumovision.inference.candidate_transform import transform_candidate_pixels as transform
from pneumovision.data.manifest_schema import schemas


def test_rgb_equivalence():
    a=np.arange(24,dtype=np.uint8).reshape(4,6)
    x,g=transform(a,split='val'); y,h=transform(np.repeat(a[:,:,None],3,axis=2),split='val')
    assert torch.equal(x,y) and g==h and x.shape==(3,224,224) and x.dtype==torch.float32
    assert g['resized_hw']==(149,224)


def test_invalid_profiles():
    for a in (np.zeros((3,4),dtype=np.uint8),np.arange(12,dtype=np.uint8).reshape(2,2,3),np.ones((2,2),dtype=float)):
        with pytest.raises(ValueError): transform(a,split='val')


def test_train_seed_and_split():
    a=np.arange(12,dtype=np.uint8).reshape(3,4)
    with pytest.raises(ValueError): transform(a,split='train')
    with pytest.raises(ValueError): transform(a,split='test_external')
    assert torch.equal(transform(a,split='train',generator=torch.Generator().manual_seed(42))[0],transform(a,split='train',generator=torch.Generator().manual_seed(42))[0])


def test_arrow_schema():
    pa=pytest.importorskip('pyarrow')
    d=schemas(); assert d['silver'].names[:len(d['bronze'])]==d['bronze'].names
    assert d['gold'].names[:len(d['silver'])]==d['silver'].names
    assert d['gold'].field('harmonized_label').type==pa.int32()
    assert not d['gold'].field('external_test_locked').nullable
    assert d['access'].field('access_verified_at').type==pa.timestamp('us',tz='UTC')
