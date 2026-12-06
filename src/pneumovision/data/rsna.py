"""RSNA candidate ingestion and QA; no admission or operational labels."""
from pathlib import Path
import json
import re
import pandas as pd
from .ingest import rsna_candidates


def load_rsna_candidates(root):
    """Join local files, RSNA annotations and NIH metadata, without reading pixels."""
    root = Path(root)
    base = root / 'bronze/rsna/stage_2'
    meta = root / 'metadata/rsna'
    paths = sorted((base / 'stage_2_train_images').glob('*.dcm'))
    if not paths:
        raise ValueError('Aucune image RSNA')
    images = pd.DataFrame({'key': [p.stem for p in paths], 'path': paths})
    mapping = pd.DataFrame(json.loads((meta / 'pneumonia-challenge-dataset-mappings_2018.json').read_text(encoding='utf-8-sig')))
    mapping = mapping[['subset_img_id', 'img_id']].copy()
    if mapping.isna().any().any():
        raise ValueError('Correspondance incomplète')
    mapping['key'] = mapping.subset_img_id.map(lambda s: Path(s).stem)
    mapping['nih_image'] = mapping.img_id.map(lambda s: Path(s).stem + '.png')
    nih = pd.read_csv(meta / 'Data_Entry_2017_v2020.csv', usecols=['Image Index', 'Patient ID', 'Patient Age'], dtype={'Patient ID': 'string'})
    classes = pd.read_csv(base / 'stage_2_detailed_class_info.csv')
    boxes = pd.read_csv(base / 'stage_2_train_labels.csv')
    result = rsna_candidates(images, classes, boxes)
    result = result.merge(mapping[['key', 'nih_image']], on='key', how='left', validate='one_to_one')
    result = result.merge(nih, left_on='nih_image', right_on='Image Index', how='left', validate='many_to_one')
    result['nih_age'] = pd.to_numeric(result['Patient Age'], errors='coerce')
    result['candidate_label'] = result.class_value.map({'Normal': 0, 'Lung Opacity': 1, 'No Lung Opacity / Not Normal': 2})
    expected = result.candidate_label.eq(1).astype(int)
    result['annotation_ok'] = result.candidate_label.notna() & result.target.eq(expected) & ~result.class_value_conflict & ~result.target_conflict
    result['age_candidate_adult'] = result.nih_age.between(18, 120) & result.nih_age.mod(1).eq(0)
    result['patient_present'] = result['Patient ID'].notna() & result['Patient ID'].fillna('').str.strip().ne('')
    return result


def compare_age(raw, nih_age):
    """Descriptive comparison only; numeric DICOM unit is not assumed verified."""
    if pd.isna(nih_age):
        return 'nih_missing'
    text = str(raw).strip()
    if not re.fullmatch(r'\d{1,3}Y?', text):
        return 'not_comparable'
    age = int(text.rstrip('Y'))
    if not 0 <= age <= 120:
        return 'dicom_out_of_range'
    if age == nih_age:
        return 'equal_numeric'
    if (age >= 18) != (nih_age >= 18):
        return 'adult_threshold_disagreement'
    return 'different_same_population'
