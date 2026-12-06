import numpy as np
import pytest
import torch
from pneumovision.data.plan_a_external import consensus,CLASSES,decode_external,annotation_objects,make_external_loader,ExternalDataset
from pneumovision.inference.candidate_transform import transform_candidate_pixels


def rows(names):
    return [dict(class_name=n,class_id=str(CLASSES.index(n)),rad_id=f'R{i}') for i,n in enumerate(names)]

@pytest.mark.parametrize('names,expected',[
    (['No finding']*3,0),(['Lung Opacity','Lung Opacity','Atelectasis'],1),
    (['Cardiomegaly','Cardiomegaly','Atelectasis'],2),
    (['No finding','Lung Opacity','Lung Opacity'],None),
    (['Cardiomegaly','Cardiomegaly','Lung Opacity'],None),
    (['Cardiomegaly','Atelectasis','Infiltration'],None)])
def test_consensus(names,expected): assert consensus(rows(names))==expected

def test_reject_invalid_reader_or_class():
    with pytest.raises(ValueError): consensus(rows(['No finding']*2))
    r=rows(['No finding']*3); r[0]['class_id']='0'
    with pytest.raises(ValueError): consensus(r)

def test_loader_reject_non_evaluator_dataset():
    with pytest.raises(ValueError): make_external_loader(object())

def test_deterministic_shared_transform():
    a=np.arange(35,dtype=np.uint16).reshape(5,7)
    x,_=transform_candidate_pixels(a,split='inference'); y,_=transform_candidate_pixels(a,split='val')
    assert x.shape==(3,224,224) and x.dtype==torch.float32 and torch.isfinite(x).all() and torch.equal(x,y)

def test_dicom_profile_and_polarity():
    pydicom=pytest.importorskip('pydicom')
    from pydicom.dataset import FileDataset,FileMetaDataset
    from pydicom.uid import ExplicitVRLittleEndian,generate_uid,SecondaryCaptureImageStorage
    from io import BytesIO
    def fixture(photo,constant=False,window=False):
        m=FileMetaDataset(); m.TransferSyntaxUID=ExplicitVRLittleEndian; m.MediaStorageSOPClassUID=SecondaryCaptureImageStorage; m.MediaStorageSOPInstanceUID=generate_uid()
        d=FileDataset(None,{},file_meta=m,preamble=b'\0'*128)
        d.SOPClassUID=m.MediaStorageSOPClassUID; d.SOPInstanceUID=m.MediaStorageSOPInstanceUID
        d.Rows=2; d.Columns=2; d.SamplesPerPixel=1; d.PhotometricInterpretation=photo
        d.BitsAllocated=16; d.BitsStored=12; d.HighBit=11; d.PixelRepresentation=0
        d.PixelData=np.array([0,1,2,3] if not constant else [0]*4,dtype='<u2').tobytes()
        if window: d.WindowCenter=1; d.WindowWidth=2
        f=BytesIO(); pydicom.dcmwrite(f,d,enforce_file_format=True); return f.getvalue()
    a,fa=decode_external(fixture('MONOCHROME2')); b,fb=decode_external(fixture('MONOCHROME1'))
    assert np.array_equal(a,np.arange(4).reshape(2,2)) and np.array_equal(b,3-a)
    assert fa['pixel_hash']==fb['pixel_hash']
    for raw in (fixture('MONOCHROME2',constant=True),fixture('MONOCHROME2',window=True)):
        with pytest.raises(ValueError): decode_external(raw)
