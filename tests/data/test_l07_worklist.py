from pneumovision.data.build_worklist import opaque, resolve_duplicates, summarize, safe_path
import pytest


def row(i, source='rsna', patient='p', label='a', sha='same', pix=None, reasons=None):
    return dict(image_id=i, source=source, patient_group_candidate=patient, candidate_symbol=label, source_sha256=sha, pixel_hash=pix, reasons=list(reasons or []), duplicate_cluster_id=None)


def test_deterministic_representative():
    rows = resolve_duplicates([row('b'),row('a')])
    assert rows[0]['reasons'] == ['duplicate_redundant']
    assert summarize(rows)['candidate_total']==1


def test_cross_source_quarantine():
    rows=resolve_duplicates([row('a'),row('b',source='chexpert')])
    assert all('duplicate_unresolved' in r['reasons'] for r in rows)


def test_transitive_duplicate_and_conflict():
    rows=resolve_duplicates([row('a',pix='one'),row('b',pix='two'),row('c',sha='different',pix='two',label='b')])
    assert all('duplicate_unresolved' in r['reasons'] for r in rows)


def test_no_bad_representative():
    rows=resolve_duplicates([row('a',reasons=['age_review']),row('b')])
    assert not rows[1]['reasons']


def test_pseudonyms_separated():
    key=b'x'*32
    assert opaque(key,'rsna','patient','a') == opaque(key,'rsna','patient','a')
    assert opaque(key,'rsna','patient','a') != opaque(key,'chexpert','patient','a')


def test_path_escape(tmp_path):
    with pytest.raises(ValueError): safe_path(tmp_path,tmp_path/'..'/'other')
