"""Audit local des en-têtes RSNA : uniquement des effectifs agrégés.
Ne produit ni label opérationnel, ni partition, ni fichier de données.
"""
import argparse
from collections import Counter
from pathlib import Path
import os
import re


def summarize(paths, reader):
    counts = Counter()
    ages = Counter()
    ids = Counter()
    studies = Counter()
    syntaxes = Counter()
    profiles = Counter()
    tags = ['PatientID', 'StudyInstanceUID', 'PatientAge', 'ViewPosition',
            'Rows', 'Columns', 'SamplesPerPixel', 'NumberOfFrames',
            'PhotometricInterpretation', 'BitsAllocated', 'BitsStored',
            'HighBit', 'PixelRepresentation', 'PixelPaddingValue',
            'PixelPaddingRangeLimit', 'RescaleSlope', 'RescaleIntercept',
            'ModalityLUTSequence', 'VOILUTSequence', 'WindowCenter',
            'WindowWidth', 'PresentationLUTShape', 'PresentationLUTSequence']
    for path in paths:
        counts['files'] += 1
        try:
            ds = reader(path, stop_before_pixels=True, specific_tags=tags)
        except Exception:
            counts['header_errors'] += 1
            continue
        counts['headers_read'] += 1
        patient = str(ds.get('PatientID', '') or '').strip()
        study = str(ds.get('StudyInstanceUID', '') or '').strip()
        if patient:
            ids[patient] += 1
            counts['patient_tag_present'] += 1
            counts['patient_tag_equals_filename'] += int(patient == path.stem)
        if study:
            studies[study] += 1
            counts['study_tag_present'] += 1
        raw_age = str(ds.get('PatientAge', '') or '').strip()
        if re.fullmatch(r'[0-9]{1,3}', raw_age):
            ages['numeric_without_unit'] += 1
            a = int(raw_age)
            ages['hypothetical_adult' if 18 <= a <= 120 else 'hypothetical_minor' if a < 18 else 'hypothetical_out_of_range'] += 1
        elif re.fullmatch(r'[0-9]{3}[YMWD]', raw_age):
            ages['dicom_with_unit'] += 1
        else:
            ages['missing_or_other'] += 1
        syntax = str(getattr(getattr(ds, 'file_meta', None), 'TransferSyntaxUID', '') or '')
        syntaxes[syntax if re.fullmatch(r'[0-9.]+', syntax) else 'unknown'] += 1
        photo = str(ds.get('PhotometricInterpretation', ''))
        photo = photo if photo in ('MONOCHROME1', 'MONOCHROME2') else 'other_or_missing'
        profiles[photo] += 1
        for tag in ('PixelPaddingValue', 'PixelPaddingRangeLimit', 'RescaleSlope', 'RescaleIntercept', 'ModalityLUTSequence', 'VOILUTSequence', 'WindowCenter', 'WindowWidth', 'PresentationLUTShape', 'PresentationLUTSequence'):
            counts[tag + '_present'] += int(tag in ds)
    counts['distinct_patient_tag_values'] = len(ids)
    counts['repeated_patient_tag_values'] = sum(n > 1 for n in ids.values())
    counts['distinct_study_tag_values'] = len(studies)
    counts['repeated_study_tag_values'] = sum(n > 1 for n in studies.values())
    return {'counts': dict(counts), 'age_formats': dict(ages), 'transfer_syntaxes': dict(syntaxes), 'photometry': dict(profiles)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--confirm-local-audit', action='store_true', help='Attester que la lecture locale des métadonnées est autorisée')
    args = parser.parse_args()
    if not args.confirm_local_audit:
        parser.error('Confirmer uniquement si les conditions applicables autorisent cet audit local.')
    import pydicom
    import json
    root = Path(os.environ.get('DATA_ROOT', 'data')) / 'bronze/rsna/stage_2/stage_2_train_images'
    if not root.is_dir():
        parser.error('Dossier RSNA absent : vérifier DATA_ROOT et exécuter depuis la racine du dépôt.')
    paths = sorted(root.glob('*.dcm'))
    if not paths:
        parser.error('Aucun fichier DICOM trouvé.')
    print(json.dumps(summarize(paths, pydicom.dcmread), indent=2, ensure_ascii=False))
    print('Audit descriptif uniquement. Les identifiants distincts ne prouvent pas une indépendance patient.')


if __name__ == '__main__':
    main()
