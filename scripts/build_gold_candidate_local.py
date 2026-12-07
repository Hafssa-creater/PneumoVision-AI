"""Private Plan A allocation candidate, never a canonical Gold or training view.
Uses existing scientific Silver and pixel QC receipts; reads no radiographs.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
from check_plan_a_final_local import SPECS, BASE, eligible, label, sha, check

RATIOS = {'train': .70, 'val': .15, 'test_internal': .15}
DEV = ('rsna', 'chexpert')
SOURCES = (*DEV, 'vinbigdata')

def need(condition, message):
    if not condition:
        raise ValueError(message)


def verify_qc(source, report, selected, expected):
    ids = {r['image_id'] for r in selected}
    n = len(ids)
    need(report['source'] == source and report['manifest_sha256'] == expected, 'QC source or manifest mismatch')
    need(report['expected'] == report['passed'] == n and report['failed'] == 0 and not report['failure_types'] and not report['failed_ids_private'], 'QC not fully passed')
    items = report['normalized_index_private']
    need(len(items) == n and {r['image_id'] for r in items} == ids, 'QC coverage mismatch')
    need(all(isinstance(r['normalized_sha256'], str) and re.fullmatch(r'[0-9a-f]{64}', r['normalized_sha256']) for r in items), 'Invalid normalized digest')
    return [r['normalized_sha256'] for r in items]


def allocate(rows):
    """Candidate-only assignment. Preserve patient/study links through exclusions."""
    need({r['source'] for r in rows} == set(DEV), 'Missing development source')
    parent = {r['image_id']: r['image_id'] for r in rows}
    need(len(parent) == len(rows), 'Duplicate image IDs')
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    seen = {}
    for r in rows:
        for field in ('patient_group_id', 'study_id', 'duplicate_cluster_id', 'source_sha256', 'pixel_hash'):
            v = r.get(field)
            if v:
                key = (field, r['source'] if field in ('patient_group_id','study_id') else '', v)
                if key in seen:
                    a,b = find(r['image_id']), find(seen[key])
                    parent[max(a,b)] = min(a,b)
                else:
                    seen[key] = r['image_id']
    groups = defaultdict(list)
    result = {}
    for r in rows:
        if eligible(r, r['source']):
            need(r.get('patient_group_id') and r['projection'] in ('AP','PA') and r['age_status'] == 'adult', 'Missing scientific grouping or population')
            need(type(label(r,r['source'])) is int and label(r,r['source']) in range(3), 'Invalid candidate label')
            groups[find(r['image_id'])].append(r)
        else:
            result[r['image_id']] = 'excluded'
    def category(r): return (r['source'], label(r,r['source']))
    totals = Counter(category(r) for g in groups.values() for r in g)
    total = sum(totals.values())
    need(total > 0, 'No candidates')
    counts = {s: Counter() for s in RATIOS}
    order = sorted(groups)
    random.Random(42).shuffle(order)
    order.sort(key=lambda g: -len(groups[g]))
    for group in order:
        n = Counter(category(r) for r in groups[group])
        def cost(s):
            return sum(((counts[s][k]+v-RATIOS[s]*totals[k])**2-(counts[s][k]-RATIOS[s]*totals[k])**2)/max(1,RATIOS[s]*totals[k]) for k,v in n.items())
        split = min(RATIOS,key=cost)
        counts[split].update(n)
        for r in groups[group]: result[r['image_id']] = split
    for s,c in counts.items():
        need(abs(sum(c.values())/total-RATIOS[s]) <= .02, 'Ratio outside tolerance')
        need(set(c) == {(src,i) for src in DEV for i in range(3)}, 'Missing source/class in partition')
    need(len(result)==len(rows), 'Incomplete assignment')
    need(all(len({result[r['image_id']] for r in g})==1 for g in groups.values()), 'Group leakage')
    return result, {s: sum(c.values()) for s,c in counts.items()}, len(groups), {s:{src+':'+str(i):v for (src,i),v in c.items()} for s,c in counts.items()}


def build(root):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import local
    # Existing check() reads only metadata, checks known links to all inventory,
    # and previews allocation. No pytest run, no medical image reads.
    audit = check(root)
    need(audit['known_candidate_cross_source_links_clear'], 'Known intersource links unresolved')
    data = {}; inputs = {}; normalized = []
    for s in SOURCES:
        rel, expected, n, m, _ = SPECS[s]
        p = local(root, BASE+rel)
        need(sha(p)==expected, 'Silver identity mismatch')
        rows = pq.read_table(p).to_pylist()
        need(len(rows)==n, 'Inventory count mismatch')
        selected = [r for r in rows if eligible(r,s)]
        need(len(selected)==m, 'Candidate count mismatch')
        report_path = local(root, BASE+'pixel_delivery_qc_v1/'+s+'.json')
        report = json.loads(report_path.read_text(encoding='utf-8-sig'))
        normalized.extend(verify_qc(s,report,selected,expected))
        inputs[s] = {'silver_sha256': expected, 'qc_sha256': sha(report_path)}
        data[s] = rows
    need(len(normalized)==len(set(normalized)), 'Normalized exact collisions unresolved')
    need(len({r['image_id'] for rows in data.values() for r in rows})==sum(map(len,data.values())), 'Global occurrence IDs collide')
    assignments, counts, groups, by_class = allocate([r for s in DEV for r in data[s]])
    # Deliberately NOT canonical schema: no operational labels, image paths,
    # rights, dataset_release_id, or authorized training view are emitted.
    def plan_rows(s):
        for i,r in enumerate(data[s]):
            ok = eligible(r,s)
            partition = assignments[r['image_id']] if s in DEV else ('test_external' if ok else 'excluded')
            yield {'image_id':r['image_id'], 'source':s, 'silver_row_index':i,
                   'candidate_partition':partition, 'candidate_label':label(r,s) if ok else None,
                   'scientific_candidate':ok, 'operational_admission':False,
                   'exclusion_reason':r['exclusion_reason']}
    schema = pa.schema([('image_id',pa.string()),('source',pa.string()),('silver_row_index',pa.int64()),('candidate_partition',pa.string()),('candidate_label',pa.int32()),('scientific_candidate',pa.bool_()),('operational_admission',pa.bool_()),('exclusion_reason',pa.list_(pa.string()))])
    parent = local(root, BASE.rstrip(chr(47)))
    out = parent/'gold_candidate_plan_v1'
    need(not out.exists(), 'Candidate plan already exists; no overwrite')
    tmp = Path(tempfile.mkdtemp(prefix='.candidate_plan_',dir=parent))
    try:
        internal = [r for s in DEV for r in plan_rows(s)]
        external = list(plan_rows('vinbigdata'))
        tables = {'internal_candidate_plan.parquet':internal,'external_candidate_plan.parquet':external}
        output_hashes = {}
        for name,rows in tables.items():
            t = pa.Table.from_pylist(rows,schema=schema)
            pq.write_table(t,tmp/name,compression='zstd')
            need(pq.read_table(tmp/name).equals(t), 'Parquet readback mismatch')
            output_hashes[name] = sha(tmp/name)
        result = {'status':'private_gold_candidate_plan_materialized','plan_target':'A','seed':42,
                  'scientific_candidates':len(normalized),'development_candidates':sum(counts.values()),
                  'split_counts':counts,'development_group_components':groups,'development_by_source_class':by_class,
                  'external_candidates':sum(r['scientific_candidate'] for r in external),
                  'excluded_internal':sum(r['candidate_partition']=='excluded' for r in internal),
                  'excluded_external':sum(r['candidate_partition']=='excluded' for r in external),
                  'normalized_exact_collisions':0,'input_sha256':inputs,'output_sha256':output_hashes,
                  'canonical_gold_written':False,'real_data_admitted':False,'training_ready':False,'external_evaluation':False,
                  'cross_source_patient_independence_verified':False,'external_evaluation_unit':'image',
                  'limitations':['private allocation only; not an authorized view','no image read or new pixel check','no proof of absence of near duplicates or cross-source patient links','logical separation only; keep both files private','canonical freeze must independently revalidate and may change counts']}
        (tmp/'candidate_plan_receipt.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        # Destination must remain unique. Atomic directory rename on Windows.
        need(not out.exists(),'Candidate plan already exists; no overwrite')
        tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    p.add_argument('--confirm-private-metadata-review',action='store_true')
    a=p.parse_args()
    if not a.confirm_private_metadata_review: p.error('Only run where private metadata planning is permitted.')
    try:
        print(json.dumps(build(Path(a.data_root).resolve()),indent=2))
        return 0
    except Exception as e:
        # Avoid exposing private paths and IDs from external library exceptions.
        print('Candidate plan stopped:',type(e).__name__,file=sys.stderr)
        if type(e) is ValueError and str(e) in {'Candidate plan already exists; no overwrite','QC coverage mismatch','QC not fully passed','Normalized exact collisions unresolved','Ratio outside tolerance','Missing source/class in partition','Known intersource links unresolved','QC source or manifest mismatch'}:
            print(str(e),file=sys.stderr)
        return 1

if __name__=='__main__': sys.exit(main())
