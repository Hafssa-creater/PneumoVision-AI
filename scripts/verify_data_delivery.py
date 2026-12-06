"""Private, non-admitting pixel QC and exhaustive authorized train/val acceptance.
Never creates Gold, grants rights, fits a model or opens a test DataLoader.
Run from scripts/ in the PneumoVision-AI repository.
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
SOURCES = ('rsna', 'chexpert', 'vinbigdata')


def need(condition, message):
    if not condition:
        raise ValueError(message)


SAFE_REASONS = {'tensor_dtype_device','tensor_shape','nonfinite_tensor','tensor_range','channel_mismatch','raw_pixel_identity','dimensions','file_identity','file_size'}

def failure_code(e):
    return str(e) if type(e) is ValueError and str(e) in SAFE_REASONS else type(e).__name__

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def tensor_check(x, *, batch=False):
    import torch
    need(x.dtype == torch.float32 and x.device.type == 'cpu', 'tensor_dtype_device')
    need(tuple(x.shape[1:] if batch else x.shape) == (3,224,224), 'tensor_shape')
    need(bool(torch.isfinite(x).all()), 'nonfinite_tensor')
    # Input [0,1] before the approved ImageNet normalization.
    channel = 1 if batch else 0
    shape = [1] * x.ndim
    shape[channel] = 3
    mean = torch.tensor([.485,.456,.406]).reshape(shape)
    std = torch.tensor([.229,.224,.225]).reshape(shape)
    restored = x * std + mean
    need(bool(((restored >= -1e-5) & (restored <= 1+1e-5)).all()), 'tensor_range')
    if batch:
        need(bool(torch.allclose(restored[:,0],restored[:,1],atol=2e-6,rtol=0) and torch.allclose(restored[:,0],restored[:,2],atol=2e-6,rtol=0)), 'channel_mismatch')
    else:
        need(bool(torch.allclose(restored[0],restored[1],atol=2e-6,rtol=0) and torch.allclose(restored[0],restored[2],atol=2e-6,rtol=0)), 'channel_mismatch')


def check_pixels(a, raw_hash, row, source):
    from pneumovision.data.normalized_review import normalized_digest
    from pneumovision.inference.candidate_transform import transform_candidate_pixels
    need(raw_hash == row['pixel_hash'], 'raw_pixel_identity')
    need(tuple(a.shape[:2]) == (row['height'],row['width']), 'dimensions')
    digest = normalized_digest(a)
    # QC only. Deterministic preprocessing, no use of labels, no model.
    x,_ = transform_candidate_pixels(a, split='val')
    tensor_check(x)
    return digest


def scan_source(root, source):
    import pyarrow.parquet as pq
    from check_plan_a_final_local import SPECS, eligible
    from pneumovision.data.plan_a_builder import local
    from pneumovision.data.validate import audit_pixels
    from pneumovision.inference.preprocessing import decode_rsna_candidate
    from pneumovision.data.plan_a_external import decode_external_v2
    from pneumovision.data.pixel_readers import decode_chexpert_bytes
    rel, expected, n, m, _ = SPECS[source]
    p = local(root, BASE+rel)
    need(sha(p) == expected, 'manifest_identity')
    rows = pq.read_table(p).to_pylist()
    selected = [r for r in rows if eligible(r,source)]
    need(len(rows)==n and len(selected)==m and len({r['image_id'] for r in selected})==m, 'candidate_count')
    need(all(r['source']==source for r in selected), 'source_mismatch')
    digests = []; failures = Counter(); failed_ids=[]
    def consume(row, raw, pixels=None):
        try:
            if raw is not None:
                need(hashlib.sha256(raw).hexdigest()==row['source_sha256'], 'file_identity')
            if source=='vinbigdata':
                a,fields=decode_external_v2(raw); h=fields['pixel_hash']
            elif source=='chexpert':
                a=decode_chexpert_bytes(raw); h=audit_pixels(a)['pixel_hash']
            else:
                a=pixels; h=audit_pixels(a)['pixel_hash']
            d=check_pixels(a,h,row,source)
            digests.append({'image_id':row['image_id'],'normalized_sha256':d})
        except Exception as e:
            # Never emit file paths, raw headers or library exception messages.
            failures[failure_code(e)]+=1; failed_ids.append(row['image_id'])
    if source == 'chexpert':
        groups=defaultdict(dict)
        for r in selected:
            k=r['private_container_path']; i=r['container_row']
            need(type(i) is int and i>=0 and i not in groups[k], 'locator')
            groups[k][i]=r
        # Verify the exact shard identities already captured by the acquisition audit.
        inventory=local(root,BASE+'remaining_sources_candidate_v1/chexpert_acquisition_inventory.parquet')
        need(sha(inventory)=='c08a5781aff85cf76547920e55c2c28947fbcb4698c74e38412064abef25af87','inventory_identity')
        inv={r['path']:r for r in pq.read_table(inventory).to_pylist()}
        for shard,idx in groups.items():
            p=local(root,shard); need(p.stat().st_size==inv[shard]['file_size_bytes'] and sha(p)==inv[shard]['sha256'],'shard_identity')
            offset=0; visited=set()
            for batch in pq.ParquetFile(p).iter_batches(batch_size=8,columns=['image']):
                for j,obj in enumerate(batch.column(0).to_pylist()):
                    i=offset+j
                    if i in idx:
                        raw=obj.get('bytes') if isinstance(obj,dict) else obj
                        consume(idx[i],raw); visited.add(i)
                offset+=batch.num_rows
            need(visited==set(idx),'missing_shard_rows')
    else:
        for i,r in enumerate(selected,1):
            try:
                p=local(root,r['image_path'])
                need(p.stat().st_size==r['file_size_bytes'],'file_size')
                if source=='rsna':
                    need(sha(p)==r['source_sha256'],'file_identity')
                    a,_,_=decode_rsna_candidate(p); consume(r,None,a)
                else:
                    consume(r,p.read_bytes())
            except Exception as e:
                failures[failure_code(e)]+=1; failed_ids.append(r['image_id'])
            if i%500==0 or i==m: print(f'{source}: {i}/{m}',flush=True)
    need(len(digests)+len(failed_ids)==m,'scan_coverage')
    return {'source':source,'manifest_sha256':expected,'expected':m,'passed':len(digests),'failed':len(failed_ids),'failure_types':dict(failures),'failed_ids_private':failed_ids,'normalized_index_private':digests}


def collision_summary(reports):
    index=defaultdict(list)
    for r in reports:
        for x in r['normalized_index_private']:
            index[x['normalized_sha256']].append((r['source'],x['image_id']))
    groups=[v for v in index.values() if len(v)>1]
    return {'duplicate_groups':len(groups),'images_in_duplicate_groups':sum(map(len,groups)),'cross_source_groups':sum(len({a for a,_ in g})>1 for g in groups)},groups


def qc(args):
    import torch
    from pneumovision.data.plan_a_builder import local
    from check_plan_a_final_local import SPECS
    root=Path(args.data_root).resolve()
    torch.set_num_threads(1)
    out=local(root,BASE+'pixel_delivery_qc_v1'); out.mkdir(parents=True,exist_ok=True)
    # Private cached results, not an authorization or a substitute for rechecking
    # originals in the canonical freeze. Never overwrite earlier evidence.
    for s in args.sources:
        p=out/(s+'.json')
        if p.exists():
            print(s+': private QC result already exists; reused, not rescanned')
            continue
        r=scan_source(root,s)
        with p.open('x',encoding='utf-8') as f: json.dump(r,f,indent=2)
    reports=[]
    for s in SOURCES:
        p=out/(s+'.json')
        if p.exists():
            r=json.loads(p.read_text(encoding='utf-8'))
            rel,expected,_,m,_=SPECS[s]
            need(sha(local(root,BASE+rel))==r['manifest_sha256']==expected,'cached_manifest_identity')
            need(r['source']==s and r['expected']==m and r['passed']+r['failed']==m and len(r['normalized_index_private'])==r['passed'],'cached_report_structure')
            reports.append(r)
    summary,groups=collision_summary(reports)
    # No IDs, paths to medical files, or hashes in stdout.
    result={'status':'candidate_pixel_qc_only','sources':{r['source']:{k:r[k] for k in ('expected','passed','failed','failure_types')} for r in reports},'not_scanned':[s for s in SOURCES if s not in {r['source'] for r in reports}],**summary,'gold_written':False,'training_ready':False,'external_evaluation':False}
    # Collision/failed occurrence IDs remain in private per-source indexes.
    print(json.dumps(result,indent=2))
    return 1 if groups or any(r['failed'] for r in reports) else 0


def verify_loaders(loaders):
    import torch
    from pneumovision.data.dataset import METADATA_KEYS
    need(set(loaders)=={'train','val'},'unexpected_splits')
    report={}; all_ids=set()
    for split,loader in loaders.items():
        n=len(loader.dataset); need(n>0,'empty_split')
        need(loader.batch_size==4 and loader.num_workers==0 and not loader.drop_last,'loader_config')
        seen=set(); classes=Counter(); sources=Counter(); by_source_class=Counter(); count=0; batches=0; last=0
        expected={r['image_id']:r for r in loader.dataset.rows}
        need(len(expected)==n,'view_count')
        expected_ids=set(expected)
        for x,y,meta in loader:
            tensor_check(x,batch=True); b=x.shape[0]
            need(1<=b<=4 and y.shape==(b,) and y.dtype==torch.int64 and y.device.type=='cpu' and bool(((y>=0)&(y<3)).all()),'target_contract')
            need(set(meta)==set(METADATA_KEYS) and all(len(v)==b for v in meta.values()),'metadata_contract')
            need(all(s==split for s in meta['split']) and all(s in ('rsna','chexpert') for s in meta['source']),'split_or_source')
            ids=set(meta['image_id']); need(len(ids)==b and not ids&seen and not ids&all_ids,'duplicate_id')
            for i, image_id in enumerate(meta['image_id']):
                need(image_id in expected,'unexpected_id')
                r=expected[image_id]
                need(y[i].item()==r['harmonized_label'] and all(meta[k][i]==r[k] for k in METADATA_KEYS),'view_row_mismatch')
                by_source_class[(r['source'],int(y[i]))]+=1
            seen.update(ids); classes.update(y.tolist()); sources.update(meta['source']); count+=b; batches+=1; last=b
            if batches%500==0: print(f'{split}: {count}/{n}',flush=True)
        need(count==n and seen==expected_ids and batches==(n+3)//4 and last==(n%4 or 4),'incomplete_loader')
        need(set(by_source_class)=={(s,c) for s in ('rsna','chexpert') for c in range(3)},'plan_a_coverage')
        all_ids.update(seen)
        report[split]={'images':count,'batches':batches,'last_batch':last,'classes':dict(classes),'sources':dict(sources)}
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('pixels'); q.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); q.add_argument('--sources',nargs='+',choices=SOURCES,required=True); q.add_argument('--confirm-authorized-local-pixel-qc',action='store_true')
    l=sub.add_parser('loaders'); l.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    for k in ('view-dir','mapping-path','preprocess-path','public-key','fingerprint','grant-path','environment-ref'): l.add_argument('--'+k,required=True)
    a=p.parse_args()
    try:
        if a.command=='pixels':
            if not a.confirm_authorized_local_pixel_qc: p.error('Only run on sources for which private pixel QC is authorized.')
            return qc(a)
        from l07_train_val_loader import build_loaders
        args=vars(a).copy(); args.pop('command'); report=verify_loaders(build_loaders(**args,batch_size=4))
        print(json.dumps({'status':'authorized_train_val_full_pass','loaders':report,'external_evaluation':False,'model_trained':False},indent=2))
        return 0
    except Exception as e:
        print('Delivery check stopped:',type(e).__name__,file=sys.stderr); return 1

if __name__=='__main__': sys.exit(main())
