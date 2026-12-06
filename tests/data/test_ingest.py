import pandas as pd
import pytest
from pneumovision.data.ingest import train_key, join_candidates, require_synthetic, rsna_candidates, load_config


def test_config(tmp_path):
    path = tmp_path / 'config.yaml'
    path.write_text("data_contract_version: '1.1'\n", encoding='utf-8')
    assert load_config(path)['data_contract_version'] == '1.1'
    path.write_text('[]', encoding='utf-8')
    with pytest.raises(ValueError):
        load_config(path)


@pytest.mark.parametrize('value,expected', [(r'a\train\p\x.png','train/p/x.png'), ('train/../x',None), ('test/x',None), (None,None)])
def test_key(value, expected):
    assert train_key(value) == expected


def test_join_and_unmatched():
    images = pd.DataFrame({'key':['a','b']})
    metadata = pd.DataFrame({'key':['a'], 'age':[42]})
    annotations = pd.DataFrame({'key':['a'], 'label':[1]})
    joined, missing = join_candidates(images, metadata, annotations)
    assert joined.key.tolist() == ['a']
    assert missing.key.tolist() == ['b']
    with pytest.raises(ValueError):
        join_candidates(images, pd.concat([metadata,metadata]), annotations)


def test_multiple_boxes():
    images = pd.DataFrame({'key':['a'], 'path':['fixture']})
    classes = pd.DataFrame({'patientId':['a'], 'class':['Lung Opacity']})
    boxes = pd.DataFrame({'patientId':['a','a'], 'Target':[1,1]})
    result = rsna_candidates(images, classes, boxes)
    assert len(result) == 1 and result.target.iloc[0] == 1
    boxes.loc[1,'Target'] = 0
    assert rsna_candidates(images, classes, boxes).target_conflict.iloc[0]


def test_real_mode_blocked():
    with pytest.raises(PermissionError):
        require_synthetic({'mode':'real','real_execution_enabled':True})
