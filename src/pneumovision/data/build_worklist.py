"""Private L07 worklist, NOT a contractual manifest or an operational dataset."""
from collections import Counter, defaultdict
import hashlib
import hmac
from pathlib import Path


def opaque(secret, source, kind, value):
    if not isinstance(secret, bytes) or len(secret) < 32:
        raise ValueError('Clé locale privée de 32 octets minimum')
    return hmac.new(secret, f'{source}\0{kind}\0{value}'.encode(), hashlib.sha256).hexdigest()


def safe_path(root, path):
    root = Path(root).resolve()
    path = Path(path)
    if not path.resolve().is_relative_to(root):
        raise ValueError('Chemin hors périmètre')
    if any(p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction()) for p in [path, *path.parents]):
        raise ValueError('Lien ou jonction refusé')
    return path


def resolve_duplicates(rows):
    """Connected components over exact-file and raw-pixel hashes. No label promotion."""
    parent = list(range(len(rows)))
    def find(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, row in enumerate(rows):
        for key in ('source_sha256', 'pixel_hash'):
            val = row.get(key)
            if val:
                token = (key, val)
                if token in seen:
                    parent[find(i)] = find(seen[token])
                else:
                    seen[token] = i
    groups = defaultdict(list)
    for i in range(len(rows)):
        groups[find(i)].append(rows[i])
    for group in groups.values():
        if len(group) < 2:
            continue
        cluster = min(r['image_id'] for r in group)
        for r in group:
            r['duplicate_cluster_id'] = cluster
        patients = {(r['source'], r.get('patient_group_candidate')) for r in group}
        labels = {r.get('candidate_symbol') for r in group}
        # Cross-source identity and inconsistent or unknown labels require review.
        if len(patients) != 1 or any(p is None for _, p in patients) or len(labels) != 1 or None in labels:
            for r in group:
                r['reasons'].append('duplicate_unresolved')
        else:
            eligible = sorted((r for r in group if not r['reasons']), key=lambda r: r['image_id'])
            for r in eligible[1:]:
                r['reasons'].append('duplicate_redundant')
    return rows


def summarize(rows):
    return {'scope': 'private_candidate_worklist', 'operational_admission': False,
            'rows_by_source': dict(Counter(r['source'] for r in rows)),
            'candidate_by_source_and_symbol': dict(Counter(r['source'] + ':' + r['candidate_symbol'] for r in rows if not r['reasons'] and r.get('candidate_symbol'))),
            'exclusion_flags': dict(Counter(reason for r in rows for reason in set(r['reasons']))),
            'duplicate_groups': len({r['duplicate_cluster_id'] for r in rows if r.get('duplicate_cluster_id')}),
            'candidate_total': sum(not r['reasons'] and bool(r.get('candidate_symbol')) for r in rows)}
