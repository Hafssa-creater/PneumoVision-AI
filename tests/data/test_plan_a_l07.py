import base64,json,hashlib
from datetime import datetime,timedelta,timezone
from pathlib import Path
import pytest
from pneumovision.data.plan_a_builder import allocate_plan_a,reconcile,local,Rights
from pneumovision.data.plan_a_authority import Authority,ViewAuthorizer,canonical,current_account
from pneumovision.data.manifest_schema import USAGES
from pneumovision.data.l07_preview import SYMBOLS


def rows(src,n=120):
    return [dict(image_id=f'{src}-{i}',source=src,patient_group_id=f'{src}-patient-{i//2}',study_id=None,duplicate_cluster_id=None,source_sha256=f'{src}-s-{i}',pixel_hash=f'{src}-p-{i}',quality_status='pass',label_status='confirmed',harmonized_label=i%3,mapping_version='m',patient_grouping_confidence='verified_patient',age_status='adult',projection='PA',height=20,width=20,original_labels=[{}],label_provenance=[{}],exclusion_reason=[]) for i in range(n)]


def allocate(a,b): return allocate_plan_a(a,b,mapping_version='m',split_version='s',preprocess_version='p',release_id='r',ratio_tolerance=.06)


def test_plan_a_deterministic_and_reserved():
    a=rows('rsna')+rows('chexpert'); b=rows('vinbigdata',30)
    x,y=allocate(a,b); x2,y2=allocate(list(reversed(a)),b)
    assert {r['image_id']:r['split'] for r in x}=={r['image_id']:r['split'] for r in x2}
    assert {r['split'] for r in x}=={'train','val','test_internal'} and all(not r['external_test_locked'] for r in x)
    assert all(r['split']=='test_external' and r['external_test_locked'] for r in y)


def test_no_fallback_or_external_overlap():
    a=rows('rsna')+rows('chexpert'); b=rows('vinbigdata',30)
    with pytest.raises(ValueError): allocate(rows('rsna'),b)
    with pytest.raises(ValueError): allocate(a,[])
    b[0]['pixel_hash']=a[0]['pixel_hash']
    with pytest.raises(ValueError): allocate(a,b)


def test_external_class_required():
    a=rows('rsna')+rows('chexpert'); b=rows('vinbigdata',30)
    for r in b: r['harmonized_label']=0
    with pytest.raises(ValueError): allocate(a,b)


def test_no_worklist_promotion():
    w=dict(image_id='i',source='rsna',source_sha256='a',reasons=['duplicate_redundant'],duplicate_cluster_id='d',patient_group_candidate='p',pixel_hash='p',height=20,width=20,candidate_symbol=SYMBOLS[0])
    r=dict(image_id='i',source='rsna',source_sha256='a',exclusion_reason=[],duplicate_cluster_id='d')
    with pytest.raises(ValueError): reconcile([w],[r])
    r['exclusion_reason']=['duplicate_redundant']; assert reconcile([w],[r])==[r]
    with pytest.raises(ValueError): reconcile([w],[])


@pytest.mark.parametrize('name',['../a','/a','a//b','C:/a','a\\b','a/./b'])
def test_unsafe_paths(tmp_path,name):
    with pytest.raises(ValueError): local(tmp_path,name)


def rights_row():
    now=datetime.now(timezone.utc); policy={u:'unknown' for u in USAGES}; policy['training']='allowed'
    return dict(access_ref='r',source='rsna',source_release='fixture',license_ref='l',member_ref='M1',environment_ref='fixture-local',access_status='approved',access_verification_status='verified',proof_ref='fixture-proof',access_verification_ref='fixture-verified',access_verified_at=now-timedelta(hours=1),reviewed_at=now-timedelta(hours=1),expires_at=now+timedelta(hours=1),supersedes_access_ref=None,usage_policy=policy,usage_evidence=[dict(usage=u,evidence_ref='fixture' if u=='training' else None,conditions_status='satisfied' if u=='training' else 'pending') for u in USAGES])


def test_rights_independent_and_revoked():
    r=rights_row(); rights=Rights([r],'M1','fixture-local'); assert rights.check(r,['training'])==r
    with pytest.raises(ValueError): rights.check(r,['internal_share'])
    revoked=dict(r,access_ref='new',access_status='revoked',reviewed_at=datetime.now(timezone.utc),supersedes_access_ref='r')
    with pytest.raises(ValueError): Rights([r,revoked],'M1','fixture-local').check(r,['training'])


def test_signed_grant_and_revocation(tmp_path):
    pytest.importorskip('cryptography')
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
    key=Ed25519PrivateKey.generate(); pub=key.public_key().public_bytes(Encoding.PEM,PublicFormat.SubjectPublicKeyInfo)
    p=tmp_path/'public.pem'; p.write_bytes(pub); a=Authority(p,hashlib.sha256(pub).hexdigest()); grant=tmp_path/'grant.json'
    att=canonical(dict(dataset_release_id='toy',authorization_ref='toy-auth',allowed_splits=['train','val']))
    now=datetime.now(timezone.utc)
    payload=dict(purpose='train_view_access',status='approved',issued_at=(now-timedelta(minutes=1)).isoformat(),expires_at=(now+timedelta(minutes=1)).isoformat(),account=current_account(),environment_ref='toy-env',member_ref='toy-m2',attestation_sha256=hashlib.sha256(att).hexdigest(),authorization_ref='toy-auth',dataset_release_id='toy',allowed_splits=['train','val'],rights_review_ref='toy',acl_review_ref='toy')
    def put(v): grant.write_bytes(canonical(dict(payload=v,signature=base64.b64encode(key.sign(canonical(v))).decode())))
    put(payload); auth=ViewAuthorizer(a,grant,environment_ref='toy-env')
    assert auth(att,'train') and auth(att,'val') and not auth(att,'test_internal') and not auth(att+b' ','train')
    put(dict(payload,status='revoked')); assert not auth(att,'train')
    put(dict(payload,expires_at=(now-timedelta(seconds=1)).isoformat())); assert not auth(att,'train')
    put(payload); obj=json.loads(grant.read_bytes()); obj['payload']['account']='tampered'; grant.write_bytes(canonical(obj)); assert not auth(att,'train')
    grant.unlink(); assert not auth(att,'train')


def test_reasons_conversion():
    from pneumovision.data.plan_a_enrich import reason_flags
    assert reason_flags({'reasons':['age_review','duplicate_redundant']})=={'age_unknown','duplicate_redundant'}
    with pytest.raises(ValueError): reason_flags({'reasons':['unrecognized']})


def test_canonical_arrow_roundtrip_no_overwrite(tmp_path):
    pytest.importorskip('pyarrow')
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import write_table
    from pneumovision.data.plan_a_release import read_table
    from pneumovision.data.manifest_schema import schemas
    now=datetime.now(timezone.utc)
    row=dict(image_id='toy-fixture',source='rsna',source_release='fixture',source_image_id=None,study_id=None,image_path='bronze/rsna/fixture/toy.png',source_sha256='a'*64,file_size_bytes=10,source_format='png',source_partition='train',source_ref='toy',acquired_at=now,license_ref='toy',usage_policy={u:'unknown' for u in USAGES},access_ref='toy')
    path=tmp_path/'manifest.parquet'; h=write_table(path,[row],'bronze')
    assert len(h)==64 and read_table(path,'bronze')==[row] and pq.read_schema(path).equals(schemas()['bronze'])
    with pytest.raises(ValueError): write_table(path,[row],'bronze')
