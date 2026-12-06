import numpy as np
import pytest
from pneumovision.data.vinbig_profile_v2 import normalize_polarity

class Fake(dict):
    def __getattr__(self,key): return self[key]

def fixture(photo='MONOCHROME2', **kwargs):
    data=dict(Rows=2,Columns=2,PhotometricInterpretation=photo,SamplesPerPixel=1,BitsStored=12,BitsAllocated=16,HighBit=11,PixelRepresentation=0)
    data.update(kwargs)
    return Fake(data)

def test_mono2():
    a=np.array([[10,20],[30,40]],dtype=np.uint16)
    assert normalize_polarity(fixture(),a).tolist()==[[0,10],[20,30]]

def test_mono1():
    a=np.array([[10,20],[30,40]],dtype=np.uint16)
    assert normalize_polarity(fixture('MONOCHROME1'),a).tolist()==[[30,20],[10,0]]

def test_padding():
    a=np.array([[0,20],[30,40]],dtype=np.uint16)
    assert normalize_polarity(fixture(PixelPaddingValue=0),a).tolist()==[[0,0],[10,20]]

@pytest.mark.parametrize('kwargs',[{'RescaleSlope':2},{'BitsStored':8},{'VOILUTSequence':[]},{'PresentationLUTShape':'INVERSE'}])
def test_reject_unsupported(kwargs):
    with pytest.raises(ValueError): normalize_polarity(fixture(**kwargs),np.array([[10,20],[30,40]],dtype=np.uint16))

def test_constant():
    with pytest.raises(ValueError): normalize_polarity(fixture(),np.zeros((2,2),dtype=np.uint16))
