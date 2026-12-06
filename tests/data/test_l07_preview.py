import pytest
from pneumovision.data.l07_preview import preview, SYMBOLS


def fixtures():
    return [dict(image_id=str(i),source='rsna',patient_group_candidate=str(i//2),candidate_symbol=SYMBOLS[i%3],source_sha256='s'+str(i),pixel_hash='p'+str(i),harmonized_label=None,reasons=[]) for i in range(120)]


def test_preview_reproducible():
    rows=fixtures(); a=preview(rows,{'rsna'}); b=preview(list(reversed(rows)),{'rsna'})
    assert a==b and sum(a['split_counts'].values())==120 and a['components']==60
    assert all(v%2==0 for v in a['split_counts'].values())


def test_reject_external():
    rows=fixtures(); rows[0]['source']='vinbigdata'
    with pytest.raises(ValueError): preview(rows,{'rsna'})


def test_missing_patient():
    rows=fixtures(); rows[0]['patient_group_candidate']=None
    with pytest.raises(ValueError): preview(rows,{'rsna'})
