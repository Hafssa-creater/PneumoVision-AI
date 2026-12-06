import sys
from pathlib import Path
import json
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
from pneumovision.data.rsna import load_rsna_candidates, compare_age


def test_age_comparison():
    assert compare_age('017', 18) == 'adult_threshold_disagreement'
    assert compare_age('045', 45) == 'equal_numeric'
    assert compare_age('999', 45) == 'dicom_out_of_range'
    assert compare_age('045M', 45) == 'not_comparable'


def test_candidate_join(tmp_path):
    base = tmp_path / 'bronze/rsna/stage_2'
    images = base / 'stage_2_train_images'
    meta = tmp_path / 'metadata/rsna'
    images.mkdir(parents=True)
    meta.mkdir(parents=True)
    for key in ('toy1', 'toy2'):
        (images / (key + '.dcm')).touch()
    pd.DataFrame({'patientId':['toy1','toy2'], 'class':['Normal','Lung Opacity']}).to_csv(base/'stage_2_detailed_class_info.csv',index=False)
    pd.DataFrame({'patientId':['toy1','toy2','toy2'], 'Target':[0,1,1]}).to_csv(base/'stage_2_train_labels.csv',index=False)
    records = [{'subset_img_id':f'toy{i}', 'img_id':f'fake{i}.png'} for i in (1,2)]
    path = meta/'pneumonia-challenge-dataset-mappings_2018.json'
    path.write_text(json.dumps(records))
    pd.DataFrame({'Image Index':['fake1.png','fake2.png'], 'Patient ID':['0001','0001'], 'Patient Age':[17,18]}).to_csv(meta/'Data_Entry_2017_v2020.csv',index=False)
    result = load_rsna_candidates(tmp_path)
    assert result.annotation_ok.all()
    assert result['Patient ID'].nunique() == 1
    assert result.age_candidate_adult.tolist() == [False,True]
    path.write_text(json.dumps(records+records[:1]))
    with pytest.raises(pd.errors.MergeError):
        load_rsna_candidates(tmp_path)
