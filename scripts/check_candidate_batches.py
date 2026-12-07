"""Private one-shot batch QC, not a training view or canonical DataLoader.
Use only for authorized local pixel QC. No model, optimizer, tensor export or test decoding.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'src'))
BASE = 'metadata/audits/l07/'
PLAN = BASE + 'gold_candidate_plan_v1/'
INTERNAL_HASH = 'bee930cc6b8d89d2e1642e2e92225509027fe0ab0aaa826443559b9511d30ff1'
EXPECTED = {'train': {'rsna:0':5859,'rsna:1':3931,'rsna:2':7964,'chexpert:0':96,'chexpert:1':23,'chexpert:2':9},
            'val': {'rsna:0':1255,'rsna:1':842,'rsna:2':1707,'chexpert:0':20,'chexpert:1':5,'chexpert:2':2}}


def need(ok, code):
    if not ok:
        raise ValueError(code)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def select(root):
    import pyarrow.parquet as pq
    from check_plan_a_final_local import SPECS, eligible, label
    from pneumovision.data.plan_a_builder import local
    plan=local(root,PLAN+'internal_candidate_plan.parquet')
    need(sha(plan)==INTERNAL_HASH,'plan_identity')
    receipt=json.loads(local(root,PLAN+'candidate_plan_receipt.json').read_text(encoding='utf-8-sig'))
    need(receipt['output_sha256'][plan.name]==INTERNAL_HASH and receipt['status']=='private_gold_candidate_plan_materialized' and receipt['seed']==42 and receipt['training_ready'] is False,'receipt_identity')
    selected=defaultdict(list)
    all_ids=set()
    for src in ('rsna','chexpert'):
        rel,digest,n,_,_=SPECS[src]
        p=local(root,BASE+rel)
        need(sha(p)==digest==receipt['input_sha256'][src]['silver_sha256'],'silver_identity')
        rows=pq.read_table(p).to_pylist()
        need(len(rows)==n,'silver_count')
        for q in pq.read_table(plan,filters=[('source','=',src),('candidate_partition','in',['train','val'])]).to_pylist():
            i=q['silver_row_index']; need(type(i) is int and 0<=i<n,'row_index')
            r=rows[i]; y=label(r,src); split=q['candidate_partition']
            need(r['image_id']==q['image_id'] and r['source']==src and eligible(r,src) and q['scientific_candidate'] is True and q['operational_admission'] is False and q['candidate_label']==y and type(y) is int and 0<=y<3,'row_binding')
            need(r['image_id'] not in all_ids,'duplicate_id'); all_ids.add(r['image_id'])
            selected[split].append((r,y))
    for split,expected in EXPECTED.items():
        need(Counter(r['source']+':'+str(y) for r,y in selected[split])==expected,'partition_counts')
    return selected


def samples(root, selected, split):
    import torch
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import local
    from pneumovision.data.validate import audit_pixels
    from pneumovision.inference.preprocessing import decode_rsna_candidate
    from pneumovision.data.pixel_readers import decode_chexpert_bytes
    from pneumovision.inference.candidate_transform import transform_candidate_pixels
    from verify_data_delivery import tensor_check
    generator=torch.Generator().manual_seed(42)
    def item(r,y,a):
        need(audit_pixels(a)['pixel_hash']==r['pixel_hash'] and tuple(a.shape[:2])==(r['height'],r['width']),'pixel_identity')
        x,_=transform_candidate_pixels(a,split=split,generator=generator if split=='train' else None)
        tensor_check(x)
        return x, torch.tensor(y,dtype=torch.int64), r['image_id'], r['source']
    groups=defaultdict(dict)
    for r,y in selected:
        if r['source']=='rsna':
            p=local(root,r['image_path'])
            need(p.stat().st_size==r['file_size_bytes'] and sha(p)==r['source_sha256'],'file_identity')
            a,_,_=decode_rsna_candidate(p)
            yield item(r,y,a)
        else:
            i=r['container_row']; g=groups[r['private_container_path']]
            need(type(i) is int and i>=0 and i not in g,'shard_locator'); g[i]=(r,y)
    inventory=local(root,BASE+'remaining_sources_candidate_v1/chexpert_acquisition_inventory.parquet')
    need(sha(inventory)=='c08a5781aff85cf76547920e55c2c28947fbcb4698c74e38412064abef25af87','inventory_identity')
    inv={r['path']:r for r in pq.read_table(inventory).to_pylist()}
    for shard,indices in sorted(groups.items()):
        p=local(root,shard)
        need(p.stat().st_size==inv[shard]['file_size_bytes'] and sha(p)==inv[shard]['sha256'],'shard_identity')
        offset=0; seen=set()
        for batch in pq.ParquetFile(p).iter_batches(batch_size=8,columns=['image']):
            for j,obj in enumerate(batch.column(0).to_pylist()):
                i=offset+j
                if i in indices:
                    r,y=indices[i]; raw=obj.get('bytes') if isinstance(obj,dict) else obj
                    need(hashlib.sha256(raw).hexdigest()==r['source_sha256'],'file_identity')
                    yield item(r,y,decode_chexpert_bytes(raw)); seen.add(i)
            offset+=batch.num_rows
            if seen==set(indices): break
        need(seen==set(indices),'missing_shard_rows')


def batch_check(iterator, expected, split, progress=True):
    import torch
    from torch.utils.data import IterableDataset, DataLoader
    from verify_data_delivery import tensor_check
    class _QCOnly(IterableDataset):
        def __iter__(self):
            yield from iterator
    loader=DataLoader(_QCOnly(),batch_size=4,num_workers=0,drop_last=False)
    seen=set(); counts=Counter(); batches=0; last=0
    for x,y,ids,sources in loader:
        tensor_check(x,batch=True); b=x.shape[0]
        need(1<=b<=4 and y.dtype==torch.int64 and y.shape==(b,) and bool(((y>=0)&(y<3)).all()),'batch_contract')
        need(len(ids)==len(sources)==b and len(set(ids))==b and not seen.intersection(ids),'batch_duplicate')
        for i,identity in enumerate(ids):
            need(expected.get(identity)==(sources[i],int(y[i])),'batch_alignment')
            counts[sources[i]+':'+str(int(y[i]))]+=1
        seen.update(ids); batches+=1; last=b
        if progress and batches%500==0: print(f'{split}: {len(seen)}/{len(expected)}',flush=True)
    n=len(expected)
    need(n>0 and seen==set(expected) and batches==(n+3)//4 and last==(n%4 or 4),'batch_coverage')
    return {'images':n,'batches':batches,'last_batch':last,'by_source_class':dict(counts)}


def run(root):
    import torch
    torch.set_num_threads(1)
    selected=select(root); results={}
    with torch.no_grad():
        for split in ('train','val'):
            expected={r['image_id']:(r['source'],y) for r,y in selected[split]}
            results[split]=batch_check(samples(root,selected[split],split),expected,split)
            need(results[split]['by_source_class']==EXPECTED[split],'batch_counts')
    return {'status':'private_candidate_batch_qc_only','plan_sha256':INTERNAL_HASH,'loaders':results,'batch_size':4,'num_workers':0,'train_brightness_seed':42,'test_images_decoded':False,'canonical_loader_validated':False,'canonical_gold_written':False,'real_data_admitted':False,'training_ready':False,'external_evaluation':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    p.add_argument('--confirm-authorized-local-pixel-qc',action='store_true')
    a=p.parse_args()
    if not a.confirm_authorized_local_pixel_qc: p.error('Authorized private pixel QC only; not training permission.')
    try:
        root=Path(a.data_root).resolve()
        from pneumovision.data.plan_a_builder import local
        out=local(root,BASE+'gold_candidate_plan_v1/batch_qc_receipt.json')
        need(not out.exists(),'receipt_exists_no_overwrite')
        result=run(root)
        with out.open('x',encoding='utf-8') as f: json.dump(result,f,indent=2)
        print(json.dumps(result,indent=2)); return 0
    except Exception as e:
        print('Candidate batch QC stopped:',type(e).__name__,file=sys.stderr)
        return 1

if __name__=='__main__': sys.exit(main())
