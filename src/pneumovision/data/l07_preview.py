"""Private planning only: no operational labels, manifests or persistent splits."""
from collections import Counter, defaultdict
import random
from .build_worklist import resolve_duplicates

SYMBOLS = ('no_annotated_abnormality','target_lung_opacity','other_annotated_abnormalities')
RATIOS = {'train': .70, 'val': .15, 'test_internal': .15}


def preview(rows, sources):
    if not sources or not set(sources) <= {'rsna','chexpert'}:
        raise ValueError('Sources non autorisées dans cette simulation')
    if any(r['source'] not in {'rsna','chexpert'} for r in rows):
        raise ValueError('Source inattendue')
    if len({r['image_id'] for r in rows}) != len(rows):
        raise ValueError('Identifiants dupliqués')
    # Preserve constraints through excluded occurrences as well.
    parent = {r['image_id']:r['image_id'] for r in rows}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    seen = {}
    for r in rows:
        for field in ('patient_group_candidate','duplicate_cluster_id','source_sha256','pixel_hash'):
            value = r.get(field)
            if value:
                key = (field, r['source'] if field == 'patient_group_candidate' else '', value)
                if key in seen:
                    a,b = find(r['image_id']),find(seen[key]); parent[max(a,b)] = min(a,b)
                else: seen[key] = r['image_id']
    groups = defaultdict(list)
    for r in rows:
        if r['source'] in sources and not r['reasons']:
            if not r.get('patient_group_candidate') or r.get('candidate_symbol') not in SYMBOLS or not r.get('source_sha256') or not r.get('pixel_hash') or r.get('harmonized_label') is not None:
                raise ValueError('Candidat incohérent')
            groups[find(r['image_id'])].append(r)
    if not groups: raise ValueError('Aucun candidat')
    def category(r): return r['source']+':'+r['candidate_symbol']
    total = Counter(category(r) for g in groups.values() for r in g)
    counts = {s:Counter() for s in RATIOS}
    order = sorted(groups); random.Random(42).shuffle(order); order.sort(key=lambda g:-len(groups[g]))
    for g in order:
        n = Counter(category(r) for r in groups[g])
        def cost(s):
            return sum(((counts[s][k]+v-RATIOS[s]*total[k])**2-(counts[s][k]-RATIOS[s]*total[k])**2)/max(1,RATIOS[s]*total[k]) for k,v in n.items())
        counts[min(RATIOS,key=cost)].update(n)
    for s,c in counts.items():
        if any(not sum(v for k,v in c.items() if k.endswith(':'+symbol)) for symbol in SYMBOLS):
            raise ValueError('Couverture des classes insuffisante')
    return {'candidate_total':sum(total.values()),'components':len(groups),'split_counts':{s:sum(c.values()) for s,c in counts.items()},'by_source_symbol':{s:dict(c) for s,c in counts.items()}}
