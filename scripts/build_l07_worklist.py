"""Local private worklist. No Gold, training, external images or annotations."""
import argparse
from collections import Counter
from io import BytesIO
import hashlib
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from pneumovision.data.build_worklist import opaque, safe_path, resolve_duplicates, summarize
from pneumovision.data.rsna import load_rsna_candidates, compare_age
from pneumovision.data.chexpert import LABELS, candidate, train_key
from pneumovision.data.validate import audit_pixels
from pneumovision.inference.preprocessing import decode_rsna_candidate

SYMBOLS = ['no_annotated_abnormality', 'target_lung_opacity', 'other_annotated_abnormalities']


def row_base(root, secret, source, key, path, patient, label, reasons, index=None):
    return {'source': source, 'image_id': opaque(secret, source, 'image', key),
            'patient_group_candidate': opaque(secret, source, 'patient', patient) if patient else None,
            'image_path_private': safe_path(root, path).relative_to(root).as_posix(),
            'container_row': index, 'candidate_symbol': label,
            'harmonized_label': None, 'reasons': reasons, 'source_sha256': None,
            'pixel_hash': None, 'duplicate_cluster_id': None, 'height': None, 'width': None}


def pixels(row, array):
    qa = audit_pixels(array)
    row['pixel_hash'] = qa['pixel_hash']
    if not qa['pixel_hash'] or qa['constant']:
        row['reasons'].append('quality_failure')
    else:
        row['height'], row['width'] = map(int, array.shape[:2])


def rsna_rows(root, secret):
    import pandas as pd
    base = root / 'bronze/rsna/stage_2'
    for p in [base/'stage_2_detailed_class_info.csv', base/'stage_2_train_labels.csv', root/'metadata/rsna/pneumonia-challenge-dataset-mappings_2018.json', root/'metadata/rsna/Data_Entry_2017_v2020.csv', base/'stage_2_train_images']:
        safe_path(root, p)
    for p in (base/'stage_2_train_images').glob('*.dcm'):
        safe_path(root, p)
    table = load_rsna_candidates(root)
    for i, r in enumerate(table.to_dict('records'), 1):
        if i % 2000 == 0: print(f'RSNA : {i}/{len(table)}', file=sys.stderr)
        reasons = []
        if not r['annotation_ok']: reasons.append('annotation_failure')
        if not r['patient_present']: reasons.append('grouping_unresolved')
        if not r['age_candidate_adult']: reasons.append('age_ineligible_or_unknown')
        label = SYMBOLS[int(r['candidate_label'])] if r['annotation_ok'] else None
        row = row_base(root, secret, 'rsna', r['key'], r['path'], str(r['Patient ID']) if r['patient_present'] else None, label, reasons)
        try:
            row['source_sha256'] = hashlib.sha256(r['path'].read_bytes()).hexdigest()
            arr, raw_age, projection = decode_rsna_candidate(r['path'])
            row['age_comparison'] = compare_age(raw_age, r['nih_age'])
            row['projection'] = projection if projection in ('AP', 'PA') else 'unknown'
            if row['age_comparison'] not in ('equal_numeric', 'different_same_population'):
                reasons.append('age_review')
            if projection not in ('AP', 'PA'): reasons.append('projection_ineligible')
            pixels(row, arr)
        except Exception as exc:
            reasons.append('decode_or_read_failure')
            row['error_type'] = type(exc).__name__
        yield row


def decode_chex_payload(payload):
    import numpy as np
    from PIL import Image
    raw = payload.get('bytes') if isinstance(payload, dict) else payload
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        raise ValueError('missing_bytes')
    with Image.open(BytesIO(raw)) as image:
        if image.format not in ('PNG', 'JPEG'):
            raise ValueError('unsupported_format')
        if getattr(image, 'n_frames', 1) != 1:
            raise ValueError('multiple_frames')
        if not (0 < image.width <= 4096 and 0 < image.height <= 4096):
            raise ValueError('unsupported_dimensions')
        mode = image.mode
        arr = np.array(image)
    if not (arr.ndim == 2 and mode in ('L', 'I', 'I;16', 'I;16B', 'I;16L') or
            arr.ndim == 3 and mode == 'RGB' and arr.shape[2] == 3):
        raise ValueError('unsupported_pixel_profile')
    return raw, arr, mode


def chex_rows(root, secret):
    import pandas as pd
    import pyarrow.parquet as pq
    import numpy as np
    from PIL import Image
    base = root / 'tmp/chexpert_v1'
    paths = []
    allkeys = set()
    for p in sorted(base.rglob('*.parquet')):
        safe_path(root, p)
        pf = pq.ParquetFile(p)
        if 'path' not in pf.schema_arrow.names: continue
        if 'image' not in pf.schema_arrow.names: raise ValueError('Colonne image absente')
        keys = [train_key(v) for v in pf.read(columns=['path']).column(0).to_pylist()]
        if None in keys or len(set(keys)) != len(keys) or allkeys.intersection(keys):
            raise ValueError('Clé non-train ou ambiguë : arrêt avant pixels')
        allkeys.update(keys)
        paths.append((p, keys))
    if not paths: raise ValueError('Aucun shard CheXpert')
    cols = ['path_to_image','frontal_lateral','ap_pa','deid_patient_id','age']
    meta = pd.read_csv(safe_path(root, base/'chexpert_metadata.csv'), usecols=cols, dtype='string')
    meta['key'] = meta.path_to_image.map(train_key)
    meta = meta[meta.key.isin(allkeys)]
    if meta.key.duplicated().any(): raise ValueError('Métadonnées ambiguës')
    metadata = meta.set_index('key').to_dict('index')
    labels = {}
    with safe_path(root, base/'impression_fixed.json').open(encoding='utf-8-sig') as stream:
        for line in stream:
            if not line.strip(): continue
            obj = json.loads(line); key = train_key(obj.get('path_to_image'))
            if key in allkeys:
                if key in labels: raise ValueError('Annotations ambiguës')
                labels[key] = {name: obj.get(name) for name in LABELS}
    for p, keys in paths:
        offset = 0
        for batch in pq.ParquetFile(p).iter_batches(batch_size=8, columns=['image']):
            for j, payload in enumerate(batch.column(0).to_pylist()):
                idx = offset+j; key = keys[idx]; m = metadata.get(key); lab = labels.get(key)
                reasons = []; patient = None; label = None
                if m is None or lab is None: reasons.append('unmatched_metadata_or_label')
                if m is not None:
                    v = m['deid_patient_id']; patient = str(v).strip() if pd.notna(v) else None
                    age = pd.to_numeric(m['age'], errors='coerce')
                    if not (pd.notna(age) and 18 <= age <= 120 and age % 1 == 0): reasons.append('age_ineligible_or_unknown')
                    if str(m['frontal_lateral']).strip().lower() != 'frontal' or str(m['ap_pa']).strip().upper() not in ('AP','PA'): reasons.append('projection_ineligible')
                if not patient: reasons.append('grouping_unresolved')
                if lab is not None:
                    result = candidate(lab, ignore_devices=True)
                    if result in ('0','1','2'): label = SYMBOLS[int(result)]
                    else: reasons.append('mapping_' + result)
                row = row_base(root, secret, 'chexpert', key, p, patient, label, reasons, idx)
                try:
                    raw, arr, mode = decode_chex_payload(payload)
                    row['source_sha256'] = hashlib.sha256(raw).hexdigest()
                    row['pixel_mode'] = mode
                    pixels(row, arr)
                except Exception as exc:
                    reasons.append('decode_or_read_failure'); row['error_type'] = type(exc).__name__
                    allowed = {'missing_bytes', 'unsupported_format', 'multiple_frames', 'unsupported_dimensions', 'unsupported_pixel_profile'}
                    row['decode_reason'] = str(exc) if isinstance(exc, ValueError) and str(exc) in allowed else type(exc).__name__
                yield row
            offset += len(batch)
        if offset != len(keys): raise ValueError('Nombre de lignes incohérent')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--confirm-private-derived-audit', action='store_true')
    args = parser.parse_args()
    if not args.confirm_private_derived_audit: parser.error('Droits locaux de lecture, hash, dérivés et stockage privé à vérifier avant exécution.')
    root = Path(os.environ.get('DATA_ROOT','data')).resolve()
    out = safe_path(root, root/'tmp/l07_private_worklist')
    out.mkdir(parents=True, exist_ok=True)
    final = out/'worklist.jsonl'
    if final.exists(): raise SystemExit('Table existante : ne pas écraser une révision. Archiver localement avant nouvelle exécution.')
    key = safe_path(root, out/'private_hmac.key')
    if not key.exists():
        with key.open('xb') as f: f.write(secrets.token_bytes(32))
        if os.name != 'nt': key.chmod(0o600)
    secret = key.read_bytes()
    rows = list(rsna_rows(root, secret)) + list(chex_rows(root, secret))
    if len({r['image_id'] for r in rows}) != len(rows): raise ValueError('Identifiants ambigus')
    resolve_duplicates(rows)
    fd, name = tempfile.mkstemp(dir=out, suffix='.tmp')
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            for r in rows:
                r['reasons'] = sorted(set(r['reasons']))
                f.write(json.dumps(r, allow_nan=False)+'\n')
        if final.exists(): raise ValueError('Table déjà présente')
        os.replace(name, final)
    finally:
        if Path(name).exists(): Path(name).unlink()
    print(json.dumps(summarize(rows), indent=2))

if __name__ == '__main__': main()
