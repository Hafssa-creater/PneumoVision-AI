import pytest
from pneumovision.data.final_allocation import allocate_internal


def rows():
    return [dict(image_id=str(i),source='rsna',patient_group_id=str(i//2),study_id=None,duplicate_cluster_id=None,source_sha256='s'+str(i),pixel_hash='p'+str(i),quality_status='pass',label_status='confirmed',harmonized_label=i%3,mapping_version='m',patient_grouping_confidence='verified_patient',age_status='adult',projection='PA',height=20,width=20,original_labels=[{}],label_provenance=[{}],exclusion_reason=[]) for i in range(120)]


def allocate(r):
    return allocate_internal(r,sources={'rsna'},mapping_version='m',split_version='s',preprocess_version='p',release_id='fixture')


def test_grouped_allocation():
    a=allocate(rows()); b=allocate(list(reversed(rows())))
    assert {r['image_id']:r['split'] for r in a}=={r['image_id']:r['split'] for r in b}
    groups={}
    for r in a:
        assert groups.setdefault(r['patient_group_id'],r['split'])==r['split']
    assert len(a)==120


def test_unconfirmed_refused():
    r=rows(); r[0]['label_status']='pending'
    with pytest.raises(ValueError): allocate(r)


def test_excluded_retained():
    r=rows(); r[0]['exclusion_reason']=['mapping_pending']; r[0]['harmonized_label']=None
    assert allocate(r)[0]['split']=='excluded'


def test_duplicate_refused():
    r=rows(); r[1]['pixel_hash']=r[0]['pixel_hash']
    with pytest.raises(ValueError): allocate(r)
