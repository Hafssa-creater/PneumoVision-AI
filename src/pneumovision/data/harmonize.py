"""Mapping candidat : jamais d'indice médical opérationnel dans L02."""
import pandas as pd

CHEX_LABELS = ('No Finding', 'Enlarged Cardiomediastinum', 'Cardiomegaly',
               'Lung Opacity', 'Lung Lesion', 'Edema', 'Consolidation', 'Pneumonia',
               'Atelectasis', 'Pneumothorax', 'Pleural Effusion', 'Pleural Other',
               'Fracture', 'Support Devices')


def label_state(value):
    """Ne jamais assimiler une annotation manquante à une négative."""
    if pd.isna(value) or (isinstance(value, str) and not value.strip()):
        return 'not_mentioned'
    try:
        return {1: 'positive', 0: 'negative', -1: 'uncertain'}.get(float(value), 'unknown')
    except (ValueError, TypeError):
        return 'unknown'


def rsna_candidate(class_value, target, mapping, conflict=False):
    """Contrôler la cohérence classe/Target avant une proposition de symbole."""
    if conflict:
        return 'conflict'
    if pd.isna(class_value) or pd.isna(target) or class_value not in mapping:
        return 'unknown'
    if target != int(class_value == 'Lung Opacity'):
        return 'conflict'
    return mapping[class_value]


def chex_candidate(row, ignore_devices=True):
    """Simulation issue de l'audit V2.0 ; cooccurrences ambiguës non promues."""
    if not set(CHEX_LABELS).issubset(row):
        return 'unknown'
    states = {name: label_state(row[name]) for name in CHEX_LABELS}
    if ignore_devices:
        del states['Support Devices']
    if 'unknown' in states.values():
        return 'unknown'
    positives = {name for name, state in states.items() if state == 'positive'}
    if 'No Finding' in positives and len(positives) > 1:
        return 'conflict'
    if 'uncertain' in states.values():
        return 'uncertain'
    if positives == {'No Finding'}:
        return 'no_annotated_abnormality'
    if 'Lung Opacity' in positives:
        return 'target_lung_opacity' if positives == {'Lung Opacity'} else 'review_cooccurrence'
    others = positives - {'Support Devices', 'No Finding', 'Lung Opacity'}
    if others and states['Lung Opacity'] == 'negative':
        return 'other_annotated_abnormalities'
    return 'non_comparable'


def candidate_record(symbol, config):
    """Conserver la proposition sans transformer une simulation en cible."""
    is_candidate = symbol in config['candidate_symbols']
    status = 'pending' if is_candidate or symbol == 'review_cooccurrence' else symbol
    if status not in {'pending', 'unknown', 'uncertain', 'conflict', 'non_comparable'}:
        raise ValueError('État de mapping inconnu')
    return {'harmonized_label_candidate': symbol if is_candidate else None,
            'harmonized_label': None, 'label_status': status,
            'mapping_version': config['mapping_version'], 'exclusion_reason': ['mapping_pending']}
