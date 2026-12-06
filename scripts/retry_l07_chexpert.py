"""Reprise privée CheXpert ; aucun pixel RSNA relu, aucun test externe ouvert."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
from build_l07_worklist import safe_path, chex_rows, resolve_duplicates, summarize


def recombine(old, new):
    rsna = [dict(r, reasons=[x for x in r['reasons'] if x not in ('duplicate_redundant', 'duplicate_unresolved')], duplicate_cluster_id=None) for r in old if r['source'] == 'rsna']
    previous = [r for r in old if r['source'] == 'chexpert']
    if len(rsna) + len(previous) != len(old) or not rsna or not previous:
        raise ValueError('Sources de la table initiale inattendues')
    if len(new) != len(previous) or {r['image_id'] for r in new} != {r['image_id'] for r in previous}:
        raise ValueError('Inventaire CheXpert modifié : arrêt')
    rows = rsna + new
    if len({r['image_id'] for r in rows}) != len(rows):
        raise ValueError('Identifiants dupliqués')
    return resolve_duplicates(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--confirm-private-derived-audit', action='store_true')
    if not parser.parse_args().confirm_private_derived_audit:
        parser.error('Autorisations et stockage privé requis')
    root = Path(os.environ.get('DATA_ROOT', 'data')).resolve()
    out = safe_path(root, root / 'tmp/l07_private_worklist')
    oldpath = safe_path(root, out / 'worklist.jsonl')
    final = safe_path(root, out / 'worklist_v2.jsonl')
    if final.exists(): raise SystemExit('Révision v2 déjà présente : aucun écrasement')
    key = safe_path(root, out / 'private_hmac.key').read_bytes()
    with oldpath.open(encoding='utf-8') as f:
        old = [json.loads(line) for line in f]
    previous = summarize(old)
    if previous['rows_by_source'] != {'rsna': 26684, 'chexpert': 1803}:
        raise ValueError('Inventaire initial inattendu')
    new = list(chex_rows(root, key))
    rows = recombine(old, new)
    report = summarize(rows)
    report['previous_chexpert_error_types'] = dict(Counter(r.get('error_type','unknown') for r in old if r['source']=='chexpert' and 'decode_or_read_failure' in r['reasons']))
    report['chexpert_decode_reasons'] = dict(Counter(r['decode_reason'] for r in new if 'decode_reason' in r))
    report['chexpert_pixel_modes'] = dict(Counter(r['pixel_mode'] for r in new if 'pixel_mode' in r))
    report['previous_worklist_sha256'] = hashlib.sha256(oldpath.read_bytes()).hexdigest()
    # Only publish a complete new revision; never replace v1.
    import tempfile
    fd, name = tempfile.mkstemp(dir=out, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            for r in rows:
                r['reasons'] = sorted(set(r['reasons']))
                f.write(json.dumps(r, allow_nan=False)+'\n')
        if final.exists(): raise ValueError('Révision déjà présente')
        os.replace(name, final)
    finally:
        if Path(name).exists(): Path(name).unlink()
    print(json.dumps(report, indent=2))

if __name__ == '__main__': main()
