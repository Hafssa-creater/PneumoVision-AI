import pytest
from pneumovision.data.harmonize import label_state, rsna_candidate, chex_candidate, CHEX_LABELS, candidate_record


@pytest.mark.parametrize('value,expected', [(1,'positive'),(0,'negative'),(-1,'uncertain'),(None,'not_mentioned'),(3,'unknown')])
def test_state(value, expected):
    assert label_state(value) == expected


def test_rsna():
    mapping = {'Lung Opacity':'target_lung_opacity'}
    assert rsna_candidate('Lung Opacity',1,mapping) == 'target_lung_opacity'
    assert rsna_candidate('Lung Opacity',0,mapping) == 'conflict'


def test_chex_devices_and_conflict():
    row = dict.fromkeys(CHEX_LABELS,0)
    row.update({'No Finding':1,'Support Devices':1})
    assert chex_candidate(row) == 'no_annotated_abnormality'
    assert chex_candidate(row,ignore_devices=False) == 'conflict'
    row['Lung Opacity'] = 1
    assert chex_candidate(row) == 'conflict'


def test_no_operational_label():
    result = candidate_record('target_lung_opacity', {'candidate_symbols':['target_lung_opacity'],'mapping_version':'toy'})
    assert result['harmonized_label'] is None
    assert result['label_status'] == 'pending'
