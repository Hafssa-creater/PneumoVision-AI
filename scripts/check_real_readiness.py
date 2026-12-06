"""Contrôle de préparation L06A, en lecture seule des configurations.
Ne lit aucune radiographie, ne valide aucun droit et n'active pas le mode réel.
"""
from pathlib import Path
import importlib.util
import yaml


def inspect_configs(root):
    """Retourner les conditions documentaires non satisfaites."""
    configs = {}
    for name in ('data', 'labels', 'preprocess'):
        with (root / 'configs' / f'{name}.yaml').open(encoding='utf-8') as stream:
            configs[name] = yaml.safe_load(stream)
        if not isinstance(configs[name], dict) or configs[name].get('data_contract_version') != '1.1':
            raise ValueError('Configuration Data V1.1 attendue')
    data, labels, pre = (configs[k] for k in ('data', 'labels', 'preprocess'))
    checks = {
        'Plan A/B/C renseigné': data.get('plan') in ('A', 'B', 'C'),
        'RSNA : référence de revue': bool(data['sources']['rsna'].get('access_ref')),
        'RSNA : admission renseignée': data['sources']['rsna'].get('admission_status') == 'approved',
        'RSNA : unité numérique documentée dans configuration': data['quality'].get('rsna_numeric_age_unit') == 'years',
        'Mapping : approbation et référence': labels.get('approval') == 'approved' and bool(labels.get('approval_ref')),
        'Ordre des trois classes renseigné': isinstance(labels.get('class_order'), list) and len(labels['class_order']) == 3 and set(labels['class_order']) == set(labels['candidate_symbols']),
        'Splitting : approbation et version': data['split'].get('approval') == 'approved' and bool(data['split'].get('version')),
        'Recette réelle renseignée': isinstance(pre.get('real_recipe'), dict) and bool(pre['real_recipe']),
        'Preprocessing : approbation et référence': pre.get('approval') == 'approved' and bool(pre.get('approval_ref')),
    }
    return checks, data


def main():
    root = Path(__file__).resolve().parents[1]
    checks, data = inspect_configs(root)
    print('L06A : contrôle documentaire (aucune donnée médicale lue)')
    for label, ok in checks.items():
        print(f'{label}: {"RENSEIGNE" if ok else "A FINALISER"}')
    print('\nDépendances locales :')
    for name in ('pydicom', 'pyarrow', 'pandas', 'torch', 'yaml'):
        print(f'{name}: {"disponible" if importlib.util.find_spec(name) else "absent"}')
    print('\nMode actuel:', data.get('mode'))
    print('Activation réelle:', data.get('real_execution_enabled'))
    print('Verdict : aucune autorisation réelle délivrée par ce diagnostic.')
    print('Les preuves, groupes patients et permissions effectives restent à auditer.')


if __name__ == '__main__':
    main()
