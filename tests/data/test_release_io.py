import pytest
from pneumovision.data.release_io import sha256_file,verify_digest,write_fixture_manifest
from pneumovision.data.real_dataset import RealViewDataset,validate_view_rows,VIEW_COLUMNS
from pneumovision.data.l07_preview import SYMBOLS


def test_digest(tmp_path):
    p=tmp_path/'a'; p.write_bytes(b'fixture'); h=sha256_file(p); verify_digest(p,h)
    p.write_bytes(b'changed')
    with pytest.raises(ValueError): verify_digest(p,h)


def test_no_default_authority():
    with pytest.raises(PermissionError): RealViewDataset(view_path='missing',attestation_path='missing',mapping_path='missing',preprocess_path='missing',data_root='missing',split='train')


def example():
    r=dict(image_id='toy',source='rsna',image_path='toy.dcm',source_sha256='a'*64,file_size_bytes=1,harmonized_label=0,label_status='confirmed',quality_status='pass',exclusion_reason=[],dataset_release_id='r',split='train',mapping_version='m',split_version='s',preprocess_version='p',external_test_locked=False)
    a={k:r[k] for k in ('dataset_release_id','mapping_version','split_version','preprocess_version')}
    a.update(data_contract_version='1.1',audit_result='pass',allowed_splits=['train','val'],class_order=list(SYMBOLS),view_columns=list(VIEW_COLUMNS),view_row_count=1)
    return r,a


def test_view_contract():
    r,a=example(); validate_view_rows([r],a)
    r['split']='test_internal'
    with pytest.raises(PermissionError): validate_view_rows([r],a)


def test_view_version():
    r,a=example(); r['mapping_version']='wrong'
    with pytest.raises(ValueError): validate_view_rows([r],a)


def test_view_duplicate():
    r,a=example(); a['view_row_count']=2
    with pytest.raises(ValueError): validate_view_rows([r,r],a)


def test_no_real_writer(tmp_path):
    pytest.importorskip('pyarrow')
    with pytest.raises(PermissionError): write_fixture_manifest([{'source':'rsna'}],'gold',tmp_path/'a.parquet')
