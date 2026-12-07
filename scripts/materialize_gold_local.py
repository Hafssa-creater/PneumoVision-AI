"""Publish the verified private candidate allocation under data/gold/candidate_v1.
No pixel reads, training, admission changes, or test rows in the published directory.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

BASE = 'metadata/audits/l07/gold_candidate_plan_v1'
HASHES = {
    'internal_candidate_plan.parquet': 'bee930cc6b8d89d2e1642e2e92225509027fe0ab0aaa826443559b9511d30ff1',
    'external_candidate_plan.parquet': '970213500aeb189626cd5820bdd7733e2b891847ebb76d5d2b5f184a30175740',
}
COUNTS = {'train':17882,'val':3831,'test_internal':3831,'test_external':131,'excluded':3112}
SOURCE_COUNTS = {'rsna':25362,'chexpert':182,'vinbigdata':131}

def require(ok, message):
    if not ok: raise ValueError(message)

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()

def read_json(p): return json.loads(p.read_text(encoding='utf-8-sig'))

def validate_receipts(plan, batch):
    require(plan.get('status')=='private_gold_candidate_plan_materialized' and plan.get('seed')==42, 'Unexpected plan status or seed')
    require(plan.get('output_sha256')==HASHES and plan.get('split_counts')=={k:COUNTS[k] for k in ('train','val','test_internal')}, 'Unexpected plan identity or counts')
    require(plan.get('scientific_candidates')==25675 and plan.get('external_candidates')==131 and plan.get('normalized_exact_collisions')==0, 'Unexpected QC population')
    require(batch.get('status')=='private_candidate_batch_qc_only' and batch.get('plan_sha256')==HASHES['internal_candidate_plan.parquet'], 'Batch receipt identity mismatch')
    for s,n,b,last in [('train',17882,4471,2),('val',3831,958,3)]:
        r=batch['loaders'][s]
        require((r['images'],r['batches'],r['last_batch'])==(n,b,last), 'Batch receipt counts mismatch')
    for obj in (plan,batch):
        require(all(obj.get(k) is False for k in ('canonical_gold_written','real_data_admitted','training_ready','external_evaluation')), 'Unexpected operational flags')
    require(batch.get('canonical_loader_validated') is False and batch.get('test_images_decoded') is False, 'Unexpected loader status')

def validate_rows(internal, external):
    seen=set(); counts=Counter(); sources=Counter(); result={'train':[],'val':[]}
    for rows,allowed in [(internal,{'train','val','test_internal','excluded'}),(external,{'test_external','excluded'})]:
        for r in rows:
            ident=r['image_id']; p=r['candidate_partition']; s=r['source']; y=r['candidate_label']
            require(isinstance(ident,str) and bool(ident) and ident not in seen, 'Repeated or invalid image ID')
            seen.add(ident)
            require(p in allowed and s in (('rsna','chexpert') if rows is internal else ('vinbigdata',)), 'Unexpected source or partition')
            require(r['operational_admission'] is False and r['scientific_candidate'] is (p!='excluded'), 'Unexpected admission or eligibility')
            require(type(r['silver_row_index']) is int and r['silver_row_index']>=0, 'Invalid Silver index')
            counts[p]+=1
            if p!='excluded':
                require(type(y) is int and 0<=y<=2,'Invalid class')
                sources[s]+=1
            else: require(y is None,'Excluded row has label')
            if p in result: result[p].append(r)
    require(dict(counts)==COUNTS and dict(sources)==SOURCE_COUNTS,'Unexpected partition/source counts')
    return result

def run(root):
    import pyarrow as pa
    import pyarrow.parquet as pq
    source=root/BASE
    plan=read_json(source/'candidate_plan_receipt.json'); batch=read_json(source/'batch_qc_receipt.json')
    validate_receipts(plan,batch)
    for name,h in HASHES.items(): require(sha(source/name)==h,'Plan file digest mismatch: '+name)
    internal=pq.read_table(source/'internal_candidate_plan.parquet')
    external=pq.read_table(source/'external_candidate_plan.parquet')
    selected=validate_rows(internal.to_pylist(),external.to_pylist())
    for split, rows in selected.items():
        actual=dict(Counter(r['source']+':'+str(r['candidate_label']) for r in rows))
        require(actual==batch['loaders'][split]['by_source_class']==plan['development_by_source_class'][split],'Class count mismatch')
    parent=root/'gold'; parent.mkdir(exist_ok=True)
    require(parent.resolve()==root/'gold','Unexpected Gold directory target')
    dest=parent/'candidate_v1'
    require(not dest.exists(),'Gold candidate already exists; no overwrite')
    tmp=Path(tempfile.mkdtemp(prefix='.candidate_',dir=parent))
    try:
        outputs={}
        for s,rows in selected.items():
            name=s+'_candidate.parquet'
            table=pa.Table.from_pylist(rows,schema=internal.schema)
            pq.write_table(table,tmp/name,compression='zstd')
            require(pq.read_table(tmp/name).equals(table),'Parquet readback failed')
            outputs[name]=sha(tmp/name)
        receipt={
            'status':'private_gold_candidate_layout_materialized','plan_target':'A','seed':42,
            'split_counts':{k:v for k,v in COUNTS.items() if k!='excluded'},
            'excluded':3112,'source_counts':SOURCE_COUNTS,'candidate_batches_validated':5429,
            'source_plan_sha256':HASHES,'output_sha256':outputs,
            'silver_inputs':plan['input_sha256'],
            'reserved_tests':{'location':BASE,'test_internal':3831,'test_external':131,'copied_to_gold':False},
            'canonical_gold_written':False,'canonical_loader_validated':False,'real_data_admitted':False,'training_ready':False,'external_evaluation':False,
            'notes':['Private candidate metadata only; not a training view.', 'No image read or new split; test rows remain in the private audit area.', 'Never commit or share these Parquet files.', 'No cross-source patient independence or absence of near duplicates established.']}
        (tmp/'release_candidate.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
        (tmp/'README.txt').write_text('Private Gold candidate v1. Train and validation candidate metadata only.\nNot a canonical release or training authorization. Do not share.\nTest plans remain in the private audit directory.\n',encoding='utf-8')
        require(not dest.exists(),'Gold candidate already exists; no overwrite')
        tmp.rename(dest)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    a=p.parse_args()
    try:
        print(json.dumps(run(Path(a.data_root).resolve()),indent=2)); return 0
    except ValueError as e:
        print('Gold candidate stopped:',str(e)); return 1
    except Exception as e:
        print('Gold candidate stopped:',type(e).__name__); return 1

if __name__=='__main__': raise SystemExit(main())
