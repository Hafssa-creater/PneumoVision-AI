"""Allocation pure, from reviewed Silver rows. No I/O or authorization grant."""
from collections import Counter, defaultdict
import random
from .l07_preview import SYMBOLS, RATIOS


def allocate_internal(rows, *, sources, mapping_version, split_version, preprocess_version, release_id):
    """Return Gold-shaped rows for a private audit, NOT a frozen release.

    Call only after independent review of provenance, rights and mapping.
    The caller must validate canonical schema and current rights before any write.
    """
    sources = set(sources)
    if sources not in ({'rsna'}, {'rsna','chexpert'}):
        raise ValueError('Unsupported internal sources')
    if not all(isinstance(v,str) and v.strip() for v in (mapping_version,split_version,preprocess_version,release_id)):
        raise ValueError('Missing version')
    if not rows or len({r['image_id'] for r in rows}) != len(rows) or {r['source'] for r in rows} != sources:
        raise ValueError('Invalid internal inventory')
    parent = {r['image_id']:r['image_id'] for r in rows}
    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    seen = {}
    for r in rows:
        for key in ('patient_group_id','study_id','duplicate_cluster_id','source_sha256','pixel_hash'):
            if r.get(key):
                token = (key,r['source'] if key in ('patient_group_id','study_id') else '',r[key])
                if token in seen:
                    a,b=find(r['image_id']),find(seen[token]); parent[max(a,b)]=min(a,b)
                else: seen[token]=r['image_id']
    groups=defaultdict(list); result={}; duplicates=set()
    for r in rows:
        if any(k in r for k in ('split','dataset_release_id','split_version','preprocess_version','external_test_locked')):
            raise ValueError('Expected Silver, not Gold')
        reasons=r['exclusion_reason']
        if not isinstance(reasons,list) or reasons != sorted(set(reasons)):
            raise ValueError('Invalid exclusion reasons')
        if reasons:
            result[r['image_id']]='excluded'; continue
        if (r['quality_status']!='pass' or r['label_status']!='confirmed' or type(r['harmonized_label']) is not int or r['harmonized_label'] not in range(3) or r['mapping_version']!=mapping_version or r['patient_grouping_confidence']!='verified_patient' or not r['patient_group_id'] or r['age_status']!='adult' or r['projection'] not in ('AP','PA') or not all(type(r[k]) is int and r[k]>0 for k in ('height','width')) or not r['source_sha256'] or not r['pixel_hash'] or not r['original_labels'] or not r['label_provenance']):
            raise ValueError('Unreviewed or ineligible row without exclusion')
        for key in ('duplicate_cluster_id','source_sha256','pixel_hash'):
            if r.get(key):
                token=(key,r[key])
                if token in duplicates: raise ValueError('Multiple eligible duplicate representatives')
                duplicates.add(token)
        groups[find(r['image_id'])].append(r)
    if not groups: raise ValueError('No admitted groups')
    def category(r): return (r['source'],r['harmonized_label'])
    totals=Counter(category(r) for g in groups.values() for r in g)
    counts={s:Counter() for s in RATIOS}
    order=sorted(groups); random.Random(42).shuffle(order); order.sort(key=lambda g:-len(groups[g]))
    for group in order:
        n=Counter(category(r) for r in groups[group])
        def cost(s):
            return sum(((counts[s][k]+v-RATIOS[s]*totals[k])**2-(counts[s][k]-RATIOS[s]*totals[k])**2)/max(1,RATIOS[s]*totals[k]) for k,v in n.items())
        split=min(RATIOS,key=cost); counts[split].update(n)
        for r in groups[group]: result[r['image_id']]=split
    if any(not sum(v for (src,label),v in counts[s].items() if label==i) for s in RATIOS for i in range(3)):
        raise ValueError('Missing class in split')
    return [dict(r,dataset_release_id=release_id,split=result[r['image_id']],split_version=split_version,preprocess_version=preprocess_version,external_test_locked=False) for r in rows]
