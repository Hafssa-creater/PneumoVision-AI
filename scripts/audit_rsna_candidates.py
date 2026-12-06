"""Local aggregate audit only. No Silver/Gold, splits or training."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from pneumovision.data.rsna import load_rsna_candidates, compare_age
from pneumovision.data.validate import audit_pixels
from pneumovision.inference.preprocessing import decode_rsna_candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--confirm-local-audit', action='store_true')
    parser.add_argument('--limit', type=int, default=0, help='0 = all; positive = technical sample')
    args = parser.parse_args()
    if not args.confirm_local_audit or args.limit < 0:
        parser.error('Confirmer les droits de lecture locale et une limite valide')
    table = load_rsna_candidates(Path(os.environ.get('DATA_ROOT', 'data')))
    rows = table if args.limit == 0 else table.head(args.limit)
    counts, ages, projections, labels = Counter(), Counter(), Counter(), Counter()
    hashes = defaultdict(list)
    for row in rows.to_dict('records'):
        counts['examined'] += 1
        try:
            pixels, raw_age, projection = decode_rsna_candidate(row['path'])
            qa = audit_pixels(pixels)
        except Exception as exc:
            counts['decode_or_profile_failure'] += 1
            counts['error_type_' + type(exc).__name__] += 1
            continue
        counts['decoded'] += 1
        ages[compare_age(raw_age, row['nih_age'])] += 1
        projections[projection if projection in ('AP', 'PA') else 'other_or_unknown'] += 1
        if qa['pixel_hash']:
            hashes[qa['pixel_hash']].append((row['candidate_label'], row['Patient ID'] if row['patient_present'] else None))
        if qa['constant']:
            counts['constant'] += 1
        if not row['annotation_ok']:
            counts['annotation_failure'] += 1
        if not row['patient_present']:
            counts['patient_missing'] += 1
        if (qa['pixel_hash'] and not qa['constant'] and row['annotation_ok'] and row['patient_present'] and row['age_candidate_adult'] and projection in ('AP', 'PA')):
            counts['candidate_before_duplicate_review'] += 1
            labels[str(int(row['candidate_label']))] += 1
    duplicates = [v for v in hashes.values() if len(v) > 1]
    print(json.dumps({'scope': 'full' if args.limit == 0 else 'sample', 'total_local': len(table), 'counts': dict(counts), 'age_comparison': dict(ages), 'projections': dict(projections), 'candidate_class_counts': dict(labels), 'duplicate_groups': len(duplicates), 'duplicate_images': sum(map(len, duplicates)), 'duplicate_label_disagreement_groups': sum(len({label for label, _ in v}) > 1 for v in duplicates), 'duplicate_cross_patient_groups': sum(len({patient for _, patient in v if patient is not None}) > 1 for v in duplicates), 'operational_admission': False}, indent=2))


if __name__ == '__main__':
    main()
