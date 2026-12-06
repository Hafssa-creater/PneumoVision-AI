"""Démonstration autonome L04 : aucun accès aux données médicales."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from pneumovision.data.ingest import load_config, require_synthetic, rsna_candidates
from pneumovision.data.validate import audit_pixels
from pneumovision.data.harmonize import rsna_candidate
from pneumovision.data.split import split_candidates
from pneumovision.data.dataset import FixtureDataset, make_loader


def build_fixtures(data, labels, preprocess):
    """Créer 120 images artificielles, sans prétendre valider un label médical."""
    require_synthetic(data)
    order = labels['synthetic_class_order']
    if order != ['toy_a', 'toy_b', 'toy_c']:
        raise ValueError('Ordre fictif inattendu')
    rng = np.random.default_rng(data['split']['seed'])
    rows, images = [], {}
    for i in range(120):
        image_id = f'toy-{i:03d}'
        pixels = rng.integers(0, 256, (32, 40), dtype=np.uint8)
        audit = audit_pixels(pixels)
        if audit['constant'] is not False:
            raise ValueError('Fixture invalide')
        stream = io.BytesIO()
        Image.fromarray(pixels).save(stream, format='PNG')
        png = stream.getvalue()
        images[image_id] = png
        rows.append(dict(image_id=image_id, source='toy_internal',
                         patient_group_id=f'toy-patient-{i//2:03d}', study_id=None,
                         duplicate_cluster_id=audit['pixel_hash'],
                         source_sha256=hashlib.sha256(png).hexdigest(),
                         harmonized_label=i % 3, external_test_locked=False,
                         quality_status='pass', label_status='confirmed', exclusion_reason=[],
                         dataset_release_id='toy-release-01', mapping_version='toy-mapping-01',
                         split_version='toy-split-01', preprocess_version=preprocess['preprocess_version']))
    return pd.DataFrame(rows), images


def check_candidate_mapping(labels):
    """Exercer ingestion/mapping sur trois lignes fictives, sans promotion."""
    mapping = labels['sources']['rsna']['candidate_mapping']
    names = list(mapping)
    keys = [f'toy-{i}' for i in range(len(names))]
    table = rsna_candidates(pd.DataFrame({'key': keys, 'path': ['fixture']*len(keys)}),
                            pd.DataFrame({'patientId': keys, 'class': names}),
                            pd.DataFrame({'patientId': keys, 'Target': [int(n == 'Lung Opacity') for n in names]}))
    for row in table.itertuples(index=False):
        if rsna_candidate(row.class_value, row.target, mapping) != mapping[row.class_value]:
            raise ValueError('Mapping candidat incohérent')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['synthetic'], default='synthetic')
    args = parser.parse_args()
    data, labels, preprocess = [load_config(ROOT / 'configs' / f'{name}.yaml') for name in ('data', 'labels', 'preprocess')]
    require_synthetic(data)
    check_candidate_mapping(labels)
    table, images = build_fixtures(data, labels, preprocess)
    manifest = split_candidates(table, data)
    dev = manifest.loc[manifest.split.isin(['train', 'val'])].copy()
    for split in ('train', 'val'):
        ds = FixtureDataset(dev, images, split, data, preprocess)
        x, y, meta = next(iter(make_loader(ds)))
        print(f'{split}: {len(ds)} images; X={tuple(x.shape)}; y={tuple(y.shape)}')
    # Exclusivement dans un dossier de démonstration distinct du Gold réel.
    output = ROOT / 'data' / 'tmp' / 'l04_synthetic'
    output.mkdir(parents=True, exist_ok=True)
    target = output / 'manifest.synthetic.json'
    content = manifest.to_json(orient='records', indent=2, force_ascii=False).encode('utf-8')
    if target.exists() and target.read_bytes() != content:
        raise FileExistsError('Manifeste existant différent : conserver la version précédente')
    if not target.exists():
        with target.open('xb') as stream:
            stream.write(content)
    print(manifest.groupby('split').size().to_string())
    print('L04 : préparation synthétique OK')


if __name__ == '__main__':
    main()
