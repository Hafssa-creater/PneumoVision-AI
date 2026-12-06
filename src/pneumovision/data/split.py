"""Partitionnement pédagogique des fixtures, sans accès aux données réelles."""
import random
import pandas as pd
import numpy as np
from .ingest import require_synthetic

SPLITS = ('train', 'val', 'test_internal')
GROUP_KEYS = ('patient_group_id', 'study_id', 'duplicate_cluster_id', 'source_sha256')


def _components(table):
    """Relier transitivement les images partageant un groupe connu."""
    parent = {image_id: image_id for image_id in table.image_id}

    def root(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for column in GROUP_KEYS:
        seen = {}
        for row in table.itertuples(index=False):
            value = getattr(row, column)
            if pd.isna(value):
                continue
            key = (row.source, value) if column in ('patient_group_id', 'study_id') else value
            if key in seen:
                a, b = root(row.image_id), root(seen[key])
                parent[max(a, b)] = min(a, b)
            else:
                seen[key] = row.image_id
    return table.image_id.map(root)


def _validate(table, config):
    require_synthetic(config)
    required = {'image_id', 'source', 'harmonized_label', 'external_test_locked', *GROUP_KEYS}
    if table.empty or not required.issubset(table.columns):
        raise ValueError('Table fictive incomplète ou vide')
    if not table.source.eq('toy_internal').all():
        raise PermissionError('Source réelle interdite dans L03')
    if not table.image_id.map(lambda x: isinstance(x, str) and x.startswith('toy-')).all() or table.image_id.duplicated().any():
        raise ValueError('Identifiants fictifs invalides ou dupliqués')
    if not table.external_test_locked.map(lambda x: x is False or type(x).__name__ == 'bool_' and not x).all():
        raise ValueError('Occurrence externe ou statut inconnu')
    for column in ('patient_group_id', 'source_sha256'):
        if not table[column].map(lambda x: isinstance(x, str) and bool(x.strip())).all():
            raise ValueError('Groupe patient ou empreinte absent')
    if not table.harmonized_label.map(lambda x: isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_)) and 0 <= x < 3).all():
        raise ValueError('Label fictif invalide')


def check_splits(table, config):
    """Vérifier les groupes, les partitions et la couverture des classes."""
    _validate(table, config)
    if set(table.split) != set(SPLITS):
        raise ValueError('Partitions manquantes ou interdites')
    groups = _components(table)
    if table.assign(component=groups).groupby('component').split.nunique().gt(1).any():
        raise ValueError('Fuite entre partitions')
    if not table.groupby('split').harmonized_label.nunique().eq(3).all():
        raise ValueError('Classe absente dans une partition')


def split_candidates(table, config):
    """Répartir des fixtures déjà admissibles ; ratios approximatifs, par groupe.

    Heuristique gloutonne : minimiser les écarts aux effectifs et aux classes
    cibles. Ne garantit pas une solution optimale ; échoue si couverture absente.
    """
    _validate(table, config)
    ratios = config['split']['candidate_ratios']
    if set(ratios) != set(SPLITS) or any(not 0 < ratios[s] < 1 for s in SPLITS) or abs(sum(ratios.values()) - 1) > 1e-9:
        raise ValueError('Ratios invalides')
    result = table.sort_values('image_id').reset_index(drop=True).copy()
    result['component_id'] = _components(result)
    groups = list(result.groupby('component_id', sort=True))
    random.Random(config['split']['seed']).shuffle(groups)
    groups.sort(key=lambda item: -len(item[1]))
    totals = result.harmonized_label.value_counts().reindex(range(3), fill_value=0)
    counts = {s: [0, 0, 0] for s in SPLITS}
    allocation = {}
    for component, rows in groups:
        size = rows.harmonized_label.value_counts().reindex(range(3), fill_value=0).tolist()
        def cost(split):
            # Différence de coût avant/après affectation de ce groupe.
            target = [ratios[split] * totals[i] for i in range(3)]
            return sum(((counts[split][i] + size[i] - target[i])**2 - (counts[split][i] - target[i])**2) / max(target[i], 1) for i in range(3))
        chosen = min(SPLITS, key=cost)
        allocation[component] = chosen
        counts[chosen] = [a+b for a,b in zip(counts[chosen], size)]
    result['split'] = result.component_id.map(allocation)
    check_splits(result, config)
    return result
