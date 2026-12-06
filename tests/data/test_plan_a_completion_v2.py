import io
import numpy as np
import pytest
import torch
from PIL import Image
from pneumovision.data.external_protocol import protocol,usable_population,IMAGE_POLICY,PATIENT_POLICY,V2,LEGACY
from pneumovision.data.normalized_review import normalized_digest
from pneumovision.data.pixel_readers import decode_chexpert_bytes
from pneumovision.inference.candidate_transform import transform_candidate_pixels
from pneumovision.data.plan_a_builder import validate_silver
from scripts.promote_vinbigdata_v2 import stage_reasons


def cfg():
    return dict(external_decode_profile=V2,external_grouping_policy=IMAGE_POLICY,external_evaluation_unit='image',external_projection_basis='source_level_PA_only',external_patient_independence_verified=False)


def test_protocol_is_explicit_and_legacy_stays_valid():
    assert protocol(cfg())==IMAGE_POLICY
    assert protocol(dict(external_decode_profile=LEGACY,external_grouping_policy=PATIENT_POLICY))==PATIENT_POLICY
    for k,v in [('external_patient_independence_verified',True),('external_projection_basis','individual'),('external_evaluation_unit','patient'),('external_decode_profile',LEGACY)]:
        with pytest.raises(ValueError): protocol(dict(cfg(),**{k:v}))


def test_population_does_not_invent_patient_or_projection():
    row=dict(source='vinbigdata',source_partition='train',projection='unknown',patient_grouping_confidence='unknown',patient_group_id=None)
    assert usable_population(row,IMAGE_POLICY)
    assert not usable_population(row,PATIENT_POLICY)
    for k,v in [('patient_group_id','fake'),('projection','PA'),('source','chexpert'),('source_partition','test')]:
        assert not usable_population(dict(row,**{k:v}),IMAGE_POLICY)
    with pytest.raises(ValueError,match='External exception'):
        validate_silver([],None,None,sources={'rsna'},mapping_version='x',external_policy=IMAGE_POLICY)


def test_stage_rights_not_assumed():
    r=dict(exclusion_reason=['rights_not_established'],harmonized_label=None,projection='unknown',patient_group_id=None,patient_grouping_confidence='unknown',age_status='adult')
    assert stage_reasons(r)==[] # pure scientific reason filter only; CLI enforces actual rights before use
    assert stage_reasons(dict(r,age_status='unknown',exclusion_reason=['age_unknown','rights_not_established']))==['age_unknown']
    for patch in [dict(exclusion_reason=[]),dict(harmonized_label=0),dict(age_status='unknown')]:
        with pytest.raises(ValueError): stage_reasons(dict(r,**patch))


def png(a):
    f=io.BytesIO(); Image.fromarray(a).save(f,format='PNG'); return f.getvalue()


def test_normalized_exact_and_channel_equivalence():
    a=np.arange(20,dtype=np.uint8).reshape(4,5)
    rgb=np.repeat(a[:,:,None],3,axis=2)
    assert normalized_digest(a)==normalized_digest(rgb)==normalized_digest(a.astype(np.uint16)*100+7)
    assert normalized_digest(a)!=normalized_digest(a.T)
    with pytest.raises(ValueError): normalized_digest(np.zeros_like(a))
    assert np.array_equal(decode_chexpert_bytes(png(rgb)),rgb)


def test_shared_reader_transform_and_batch_contract():
    a=np.arange(20,dtype=np.uint8).reshape(4,5)
    raw=png(a); pixels=decode_chexpert_bytes(raw)
    x,_=transform_candidate_pixels(pixels,split='val'); y,_=transform_candidate_pixels(a,split='inference')
    assert torch.equal(x,y) and x.shape==(3,224,224) and x.dtype==torch.float32 and torch.isfinite(x).all()
    rgb=np.repeat(a[:,:,None],3,axis=2); rgb[0,0,1]=1
    with pytest.raises(ValueError): decode_chexpert_bytes(png(rgb))


def test_v2_dicom_reader_on_synthetic_native_file():
    pydicom=pytest.importorskip('pydicom')
    from pydicom.dataset import FileDataset,FileMetaDataset
    from pydicom.uid import ExplicitVRLittleEndian,generate_uid,SecondaryCaptureImageStorage
    from pneumovision.data.plan_a_external import decode_external_v2
    def fixture(photo):
        m=FileMetaDataset(); m.TransferSyntaxUID=ExplicitVRLittleEndian; m.MediaStorageSOPClassUID=SecondaryCaptureImageStorage; m.MediaStorageSOPInstanceUID=generate_uid()
        d=FileDataset(None,{},file_meta=m,preamble=b'\0'*128); d.SOPClassUID=m.MediaStorageSOPClassUID; d.SOPInstanceUID=m.MediaStorageSOPInstanceUID
        d.Rows=2; d.Columns=2; d.SamplesPerPixel=1; d.PhotometricInterpretation=photo; d.BitsAllocated=16; d.BitsStored=12; d.HighBit=11; d.PixelRepresentation=0
        d.PixelData=np.array([0,1,2,3],dtype='<u2').tobytes(); d.WindowCenter=2; d.WindowWidth=4
        f=io.BytesIO(); pydicom.dcmwrite(f,d,enforce_file_format=True); return f.getvalue()
    a,fa=decode_external_v2(fixture('MONOCHROME2')); b,fb=decode_external_v2(fixture('MONOCHROME1'))
    assert np.array_equal(a,np.arange(4).reshape(2,2)) and np.array_equal(b,3-a) and fa['pixel_hash']==fb['pixel_hash']


def test_real_train_val_reader_on_artificial_files(tmp_path):
    pa=pytest.importorskip('pyarrow'); import pyarrow.parquet as pq
    import hashlib,json,base64,yaml
    from datetime import datetime,timedelta,timezone
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
    from pneumovision.data.plan_a_authority import Authority,ViewAuthorizer,canonical,current_account
    from pneumovision.data.manifest_schema import schemas
    from pneumovision.data.real_dataset import VIEW_COLUMNS,SUPPORTED_RECIPE,RealViewDataset,make_real_loader
    from pneumovision.data.l07_preview import SYMBOLS
    from pneumovision.data.dataset import METADATA_KEYS
    def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
    rows=[]
    for i,split in enumerate(('train','train','val')):
        raw=png(np.arange(20,dtype=np.uint8).reshape(4,5)+i)
        p=tmp_path/f'fixture{i}.png'; p.write_bytes(raw)
        rows.append(dict(image_id=f'toy-{i}',source='chexpert',image_path=p.name,source_sha256=sha(p),file_size_bytes=len(raw),harmonized_label=i,label_status='confirmed',quality_status='pass',exclusion_reason=[],dataset_release_id='synthetic-test',split=split,mapping_version='toy-m',split_version='toy-s',preprocess_version='toy-p',external_test_locked=False))
    view=tmp_path/'view.parquet'; pq.write_table(pa.Table.from_pylist(rows,schema=pa.schema([schemas()['gold'].field(k) for k in VIEW_COLUMNS])),view,use_compliant_nested_type=False)
    mapping=tmp_path/'mapping.yaml'; mapping.write_text(yaml.safe_dump(dict(approval='approved',class_order=list(SYMBOLS),mapping_version='toy-m')))
    pre=tmp_path/'pre.yaml'; pre.write_text(yaml.safe_dump(dict(approval='approved',preprocess_version='toy-p',real_recipe=SUPPORTED_RECIPE)))
    att=tmp_path/'att.json'; now=datetime.now(timezone.utc)
    att.write_bytes(canonical(dict(data_contract_version='1.1',audit_result='pass',allowed_splits=['train','val'],class_order=list(SYMBOLS),view_columns=list(VIEW_COLUMNS),view_row_count=3,dataset_release_id='synthetic-test',mapping_version='toy-m',split_version='toy-s',preprocess_version='toy-p',issuer_ref='toy-fixture',authorization_ref='toy-fixture',view_id='toy-view',issued_at=now.isoformat(),view_sha256=sha(view),mapping_sha256=sha(mapping),preprocess_sha256=sha(pre))))
    key=Ed25519PrivateKey.generate(); public=tmp_path/'pub.pem'; public.write_bytes(key.public_key().public_bytes(Encoding.PEM,PublicFormat.SubjectPublicKeyInfo))
    grant=tmp_path/'grant.json'; payload=dict(purpose='train_view_access',status='approved',issued_at=(now-timedelta(seconds=5)).isoformat(),expires_at=(now+timedelta(minutes=5)).isoformat(),account=current_account(),environment_ref='toy-env',member_ref='toy',attestation_sha256=sha(att),authorization_ref='toy-fixture',dataset_release_id='synthetic-test',allowed_splits=['train','val'],rights_review_ref='toy-fixture-only',acl_review_ref='toy-fixture-only')
    grant.write_bytes(canonical(dict(payload=payload,signature=base64.b64encode(key.sign(canonical(payload))).decode())))
    auth=ViewAuthorizer(Authority(public,sha(public)),grant,environment_ref='toy-env')
    kwargs=dict(view_path=view,attestation_path=att,mapping_path=mapping,preprocess_path=pre,data_root=tmp_path,authorize=auth)
    for split,n in [('train',2),('val',1)]:
        ds=RealViewDataset(**kwargs,split=split); x,y,m=next(iter(make_real_loader(ds)))
        assert x.shape==(n,3,224,224) and y.shape==(n,) and y.dtype==torch.int64 and x.dtype==torch.float32 and set(m)==set(METADATA_KEYS)
    with pytest.raises(PermissionError): RealViewDataset(**kwargs,split='test_internal')
    grant.unlink()
    with pytest.raises(PermissionError): ds[0]
