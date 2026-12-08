"""Artificial fixtures only; no medical data required."""
import hashlib
import io
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import pytest
import torch
import yaml

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'src')]
from scripts import academic_local_real as a, data_ai
from pneumovision.data.validate import audit_pixels
from pneumovision.data.dataset import METADATA_KEYS
from pneumovision.data.real_dataset import SUPPORTED_RECIPE

@pytest.fixture(autouse=True)
def threads(): torch.set_num_threads(1)


def declare(root):
    r=a.template()
    for source in r['sources'].values(): source.update(allowed=True,evidence_ref='synthetic-test-only')
    p=a.rights_path(root); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(r)); return r,p


def test_rights_missing(tmp_path):
    with pytest.raises(PermissionError,match='missing'): a.check_rights(tmp_path)


def test_rights_pending(tmp_path):
    r,p=declare(tmp_path); r['sources']['chexpert_hf_images']['allowed']=False; p.write_text(json.dumps(r))
    with pytest.raises(PermissionError,match='chexpert_hf_images'): a.check_rights(tmp_path)


def test_rights_expired(tmp_path):
    r,p=declare(tmp_path); r['sources']['nih_mapping_metadata']['valid_until']='2000-01-01'; p.write_text(json.dumps(r))
    with pytest.raises(PermissionError,match='expired'): a.check_rights(tmp_path)


def test_rights_bound_to_operator(tmp_path):
    r,p=declare(tmp_path); r['operator']='different-operator'; p.write_text(json.dumps(r))
    with pytest.raises(PermissionError,match='operator'): a.check_rights(tmp_path)


def test_rights_valid_fixture(tmp_path):
    declare(tmp_path); assert a.check_rights(tmp_path)['profile']==a.PROFILE


def test_recipe(tmp_path):
    p=tmp_path/'pre.yaml'; p.write_text(yaml.safe_dump({'real_recipe':SUPPORTED_RECIPE,'output':{'shape':[3,224,224]}}))
    assert a.recipe_check(p)==a.sha(p)
    p.write_text(yaml.safe_dump({'real_recipe':None,'output':{'shape':[3,224,224]}}))
    with pytest.raises(ValueError,match='recipe_mismatch'): a.recipe_check(p)


def png_row(split='val',ident='fixture-1',offset=0):
    pixels=np.arange(64,dtype=np.uint8).reshape(8,8)+offset
    stream=io.BytesIO(); Image.fromarray(pixels).save(stream,format='PNG'); raw=stream.getvalue()
    return dict(a.VERSIONS,image_id=ident,source='chexpert',split=split,harmonized_label=2,source_sha256=hashlib.sha256(raw).hexdigest(),pixel_hash=audit_pixels(pixels)['pixel_hash'],height=8,width=8,image_path='fixture.parquet',container_row=offset,file_size_bytes=None),raw


def test_png_decoder_and_metadata(tmp_path):
    r,raw=png_row(); ds=a.LocalDataset(tmp_path,[r],'val',{r['image_id']:raw})
    x,y,m=ds[0]; assert x.shape==(3,224,224) and x.dtype==torch.float32 and y.item()==2 and y.dtype==torch.long
    assert set(m)==set(METADATA_KEYS) and torch.equal(x,ds[0][0])


def test_train_brightness_reproducible(tmp_path):
    r,raw=png_row('train'); c={r['image_id']:raw}
    ds=a.LocalDataset(tmp_path,[r],'train',c); first=ds[0][0]; second=ds[0][0]
    assert not torch.equal(first,second)
    assert torch.equal(first,a.LocalDataset(tmp_path,[r],'train',c)[0][0])


def test_corrupt_bytes(tmp_path):
    r,raw=png_row(); ds=a.LocalDataset(tmp_path,[r],'val',{r['image_id']:raw+b'x'})
    with pytest.raises(ValueError,match='chexpert_identity'): ds[0]


def test_wrong_pixel_hash(tmp_path):
    r,raw=png_row(); r['pixel_hash']='0'*64
    with pytest.raises(ValueError,match='pixel_identity'): a.LocalDataset(tmp_path,[r],'val',{r['image_id']:raw})[0]


def test_test_split_rejected(tmp_path):
    r,raw=png_row('test_internal')
    with pytest.raises(ValueError,match='only_train_val'): a.LocalDataset(tmp_path,[r],'test_internal',{})
    with pytest.raises(ValueError,match='only_train_val'): a.validate_rows({'test_internal':[r]})


def test_real_dispatch(monkeypatch):
    monkeypatch.setattr(a,'build_loaders',lambda **kwargs:kwargs)
    assert data_ai.build_loaders(mode='real',profile=a.PROFILE,data_root='example')=={'batch_size':4,'data_root':'example'}
    with pytest.raises(ValueError): data_ai.build_loaders(mode='synthetic',profile=a.PROFILE)


def test_validate_rows_fixture(monkeypatch):
    r,_=png_row('train','a',1); v,_=png_row('val','b',2)
    monkeypatch.setattr(a,'COUNTS',{'train':1,'val':1}); monkeypatch.setattr(a,'CLASS_COUNTS',{'train':{'chexpert:2':1},'val':{'chexpert:2':1}})
    a.validate_rows({'train':[r],'val':[v]})
    v['source_sha256']=r['source_sha256']
    with pytest.raises(ValueError,match='digest_or_duplicate'): a.validate_rows({'train':[r],'val':[v]})


def test_rsna_reader_integration_mock_decoder(tmp_path,monkeypatch):
    from pneumovision.inference import preprocessing
    a_pixels=np.arange(64,dtype=np.uint8).reshape(8,8)
    p=tmp_path/'test.dcm'; p.write_bytes(b'artificial dicom placeholder')
    monkeypatch.setattr(preprocessing,'decode_rsna_candidate',lambda path:(a_pixels,'018Y','AP'))
    r=dict(a.VERSIONS,image_id='fake-rsna',source='rsna',split='val',harmonized_label=1,source_sha256=a.sha(p),pixel_hash=audit_pixels(a_pixels)['pixel_hash'],height=8,width=8,image_path=p.name,container_row=None,file_size_bytes=p.stat().st_size)
    x,y,m=a.LocalDataset(tmp_path,[r],'val',{})[0]; assert x.shape==(3,224,224) and y.item()==1 and m['source']=='rsna'
    p.write_bytes(b'changed');
    with pytest.raises(ValueError,match='rsna_identity'): a.LocalDataset(tmp_path,[r],'val',{})[0]


def test_parquet_cache_fixture(tmp_path,monkeypatch):
    pa=pytest.importorskip('pyarrow'); import pyarrow.parquet as pq
    r,raw=png_row(); p=tmp_path/'fixture.parquet'
    pq.write_table(pa.Table.from_pylist([{'image':{'bytes':raw}}]),p)
    inv=tmp_path/a.BASE/'remaining_sources_candidate_v1/chexpert_acquisition_inventory.parquet'; inv.parent.mkdir(parents=True)
    pq.write_table(pa.Table.from_pylist([{'path':p.name,'file_size_bytes':p.stat().st_size,'sha256':a.sha(p)}]),inv)
    monkeypatch.setattr(a,'INV_SHA',a.sha(inv))
    assert a.chexpert_cache(tmp_path,[r])=={r['image_id']:raw}
