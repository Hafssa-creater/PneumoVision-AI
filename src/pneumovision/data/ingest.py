"""Ingestion de tables de travail, sans ouverture automatique des données réelles."""
from pathlib import Path
import pandas as pd
import yaml


def load_config(path):
    """Lire une configuration YAML et vérifier son type."""
    with Path(path).open(encoding='utf-8') as stream:
        config = yaml.safe_load(stream)
    if not isinstance(config, dict) or config.get('data_contract_version') != '1.1':
        raise ValueError('Configuration Data V1.1 requise')
    return config


def require_synthetic(config):
    """Blocage explicite : le registre de droits réel reste à intégrer."""
    if config.get('mode') != 'synthetic' or config.get('real_execution_enabled') is not False:
        raise PermissionError('L02 : exécution réelle non disponible')


def train_key(value):
    """Clé CheXpert exacte à partir de train/, sans rapprochement approximatif."""
    if pd.isna(value):
        return None
    parts = str(value).replace('\\', '/').strip().split('/')
    if parts.count('train') != 1:
        return None
    suffix = parts[parts.index('train'):]
    if len(suffix) < 2 or any(p in ('', '.', '..') for p in suffix):
        return None
    return '/'.join(suffix)


def join_candidates(images, metadata, annotations, key='key'):
    """Jointure 1:1 ; conserver séparément les images non jointes."""
    for table in (images, metadata, annotations):
        if key not in table or table[key].isna().any() or table[key].duplicated().any():
            raise ValueError('Clés absentes ou ambiguës')
    result = images.merge(metadata, on=key, validate='one_to_one')
    result = result.merge(annotations, on=key, validate='one_to_one')
    unmatched = images.loc[~images[key].isin(result[key])].copy()
    return result, unmatched


def rsna_candidates(images, classes, boxes):
    """Une ligne par image ; plusieurs boîtes ne sont pas des doublons image.

    images : key, path ; classes : patientId, class ; boxes : patientId, Target.
    Entrées fournies en mémoire, sans lecture de disque.
    """
    for table, columns in [(images, ['key', 'path']), (classes, ['patientId', 'class']), (boxes, ['patientId', 'Target'])]:
        if not set(columns).issubset(table.columns):
            raise ValueError('Colonnes requises absentes')
    if images['key'].isna().any() or images['key'].duplicated().any():
        raise ValueError('Clés image ambiguës')
    result = images.copy()
    for table, column, output in [(classes, 'class', 'class_value'), (boxes, 'Target', 'target')]:
        groups = table.groupby('patientId')[column]
        unique = groups.agg(lambda values: values.iloc[0] if values.notna().all() and values.nunique() == 1 else None)
        result[output] = result['key'].map(unique)
        result[output + '_conflict'] = result['key'].map(groups.nunique(dropna=False)).gt(1)
    return result
