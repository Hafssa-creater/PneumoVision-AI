from pathlib import Path
import pandas as pd
import pytest
from pneumovision.data.ingest import load_config
from pneumovision.data.split import split_candidates, check_splits

ROOT = Path(__file__).resolve().parents[2]


def toy_table():
    return pd.DataFrame([dict(image_id=f'toy-{i}',source='toy_internal',harmonized_label=i%3,
                              external_test_locked=False,patient_group_id=f'p{i//2}',study_id=None,
                              duplicate_cluster_id=None,source_sha256=f'hash-{i}') for i in range(120)])


def test_reproducible_and_grouped():
    config = load_config(ROOT/'configs/data.yaml')
    table = toy_table()
    a = split_candidates(table,config)
    b = split_candidates(table.sample(frac=1,random_state=3),config)
    pd.testing.assert_frame_equal(a,b)
    assert a.groupby('patient_group_id').split.nunique().max() == 1
    check_splits(a,config)
    a.loc[0,'split'] = 'val' if a.loc[1,'split'] != 'val' else 'train'
    with pytest.raises(ValueError,match='Fuite'):
        check_splits(a,config)


def test_external_rejected():
    config = load_config(ROOT/'configs/data.yaml')
    table = toy_table()
    table.loc[0,'external_test_locked'] = True
    with pytest.raises(ValueError):
        split_candidates(table,config)
