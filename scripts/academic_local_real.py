"""Academic local Plan A: training view and separate final evaluation view."""
import argparse
from collections import Counter, defaultdict
from datetime import date
import getpass
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT/'src', ROOT/'scripts'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

PROFILE = 'academic_local_real_v1'
SCOPE = 'local_noncommercial_research_training_and_preprocessing'
DEPENDENCIES = ('rsna_images_annotations', 'nih_mapping_metadata', 'chexpert_hf_images', 'chexpert_redivis_annotations')
COUNTS = {'train':17882,'val':3831}
CLASS_COUNTS = {'train':{'rsna:0':5859,'rsna:1':3931,'rsna:2':7964,'chexpert:0':96,'chexpert:1':23,'chexpert:2':9},
                'val':{'rsna:0':1255,'rsna:1':842,'rsna:2':1707,'chexpert:0':20,'chexpert:1':5,'chexpert:2':2}}
PLAN_SHA = 'bee930cc6b8d89d2e1642e2e92225509027fe0ab0aaa826443559b9511d30ff1'
QC_SHA = {'rsna':'819b59dba31df39bfdc4d78dba83019275135b8221b7a549465f7e74ec8de604',
          'chexpert':'3f2c6ee764ebc6e046d1140d683071604a0a3c03b8c6416a198be0fc71c32c89'}
INV_SHA = 'c08a5781aff85cf76547920e55c2c28947fbcb4698c74e38412064abef25af87'
BASE = 'metadata/audits/l07/'
VERSIONS = {'dataset_release_id':PROFILE, 'mapping_version':'plan-a-scientific-local-v1',
            'split_version':'plan-a-candidate-seed42-v1', 'preprocess_version':'candidate_transform_v1'}
MAX_CACHE = 128*1024**2


def need(ok, code):
    if not ok:
        raise ValueError(code)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write_json(path, obj):
    with path.open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,ensure_ascii=False)
        f.write('\n')


def rights_path(root):
    return root/'metadata'/f'{PROFILE}_rights.json'


def template():
    return {'profile':PROFILE,'operator':getpass.getuser(),'machine':platform.node(), 'scope':SCOPE,
            'sources':{s:{'allowed':False,'evidence_ref':'','valid_until':None} for s in DEPENDENCIES}}


def check_rights(root):
    from pneumovision.data.build_worklist import safe_path
    p=safe_path(root, rights_path(root))
    if not p.is_file():
        raise PermissionError('rights_file_missing: run init-rights')
    obj=read_json(p)
    if (obj.get('profile')!=PROFILE or obj.get('operator')!=getpass.getuser() or obj.get('machine')!=platform.node()
        or obj.get('scope')!=SCOPE or set(obj.get('sources',{}))!=set(DEPENDENCIES)):
        raise PermissionError('rights_profile_or_operator_mismatch')
    for source,record in obj['sources'].items():
        if record.get('allowed') is not True or not isinstance(record.get('evidence_ref'),str) or not record['evidence_ref'].strip():
            raise PermissionError('rights_not_established: '+source)
        expiry=record.get('valid_until')
        if expiry is not None and date.fromisoformat(expiry)<date.today():
            raise PermissionError('rights_expired: '+source)
    return obj


def recipe_check(path):
    import yaml
    from pneumovision.data.real_dataset import SUPPORTED_RECIPE
    obj=yaml.safe_load(path.read_text(encoding='utf-8-sig'))
    need(obj.get('real_recipe')==SUPPORTED_RECIPE and obj['output']['shape']==[3,224,224],'recipe_mismatch')
    return sha(path)


def selected_rows(root):
    """Bind fixed candidate allocation to original Silver. No re-split or pixel read."""
    from scripts.data_ai import describe_candidate
    from scripts.check_candidate_batches import select
    from scripts.materialize_gold_local import validate_receipts
    from pneumovision.data.plan_a_builder import local
    describe_candidate(root)
    plan=read_json(local(root,BASE+'gold_candidate_plan_v1/candidate_plan_receipt.json'))
    batch=read_json(local(root,BASE+'gold_candidate_plan_v1/batch_qc_receipt.json'))
    validate_receipts(plan,batch)
    for src,digest in QC_SHA.items():
        need(sha(local(root,BASE+'pixel_delivery_qc_v1/'+src+'.json'))==digest==plan['input_sha256'][src]['qc_sha256'],'qc_identity')
    rows={}
    for split, items in select(root).items():
        rows[split]=[]
        for r,y in items:
            row={k:r[k] for k in ('image_id','source','source_sha256','pixel_hash','height','width')}
            row.update(VERSIONS, split=split, harmonized_label=y,
                       image_path=r['image_path'] if r['source']=='rsna' else r['private_container_path'],
                       container_row=None if r['source']=='rsna' else r['container_row'],
                       file_size_bytes=r['file_size_bytes'] if r['source']=='rsna' else None)
            rows[split].append(row)
    validate_rows(rows)
    return rows


def validate_rows(rows):
    need(set(rows)==set(COUNTS),'only_train_val')
    seen=set(); hashes=set(); pixel_hashes=set(); locators=set()
    for split,items in rows.items():
        need(len(items)==COUNTS[split],'split_count')
        need(Counter(r['source']+':'+str(r['harmonized_label']) for r in items)==CLASS_COUNTS[split],'class_counts')
        for r in items:
            need(r['split']==split and r['source'] in ('rsna','chexpert') and type(r['harmonized_label']) is int and r['harmonized_label'] in (0,1,2),'row_scope')
            need(all(r.get(k)==v for k,v in VERSIONS.items()),'row_version')
            need(isinstance(r['image_id'],str) and bool(r['image_id']) and r['image_id'] not in seen,'duplicate_id')
            for k,existing in [('source_sha256',hashes),('pixel_hash',pixel_hashes)]:
                v=r[k]; need(isinstance(v,str) and len(v)==64 and all(c in '0123456789abcdef' for c in v) and v not in existing,'digest_or_duplicate'); existing.add(v)
            need(all(type(r[k]) is int and 0<r[k]<=4096 for k in ('height','width')),'dimensions')
            need(isinstance(r['image_path'],str) and bool(r['image_path']),'path_missing')
            if r['source']=='rsna':
                need(r['container_row'] is None and type(r['file_size_bytes']) is int and r['file_size_bytes']>0,'rsna_locator')
            else:
                need(type(r['container_row']) is int and r['container_row']>=0 and r['file_size_bytes'] is None,'chexpert_locator')
            loc=(r['source'],r['image_path'],r['container_row']); need(loc not in locators,'duplicate_locator'); locators.add(loc)
            seen.add(r['image_id'])


def chexpert_cache(root, rows):
    """Read selected compressed bytes once; bounded memory, no file extraction."""
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import local
    groups=defaultdict(dict)
    for r in rows:
        if r['source']=='chexpert':
            groups[r['image_path']][r['container_row']]=r
    inv_path=local(root,BASE+'remaining_sources_candidate_v1/chexpert_acquisition_inventory.parquet')
    need(sha(inv_path)==INV_SHA,'inventory_identity')
    inv={r['path']:r for r in pq.read_table(inv_path).to_pylist()}
    result={}; size=0
    for shard,indices in sorted(groups.items()):
        p=local(root,shard)
        need(p.stat().st_size==inv[shard]['file_size_bytes'] and sha(p)==inv[shard]['sha256'],'shard_identity')
        offset=0; seen=set()
        for batch in pq.ParquetFile(p).iter_batches(batch_size=8,columns=['image']):
            for j,obj in enumerate(batch.column(0).to_pylist()):
                i=offset+j
                if i not in indices: continue
                r=indices[i]; raw=obj.get('bytes') if isinstance(obj,dict) else obj
                need(isinstance(raw,bytes) and hashlib.sha256(raw).hexdigest()==r['source_sha256'],'chexpert_bytes_identity')
                size+=len(raw); need(size<=MAX_CACHE,'chexpert_cache_exceeds_128_mib')
                result[r['image_id']]=raw; seen.add(i)
            offset+=batch.num_rows
            if seen==set(indices): break
        need(seen==set(indices),'missing_shard_rows')
    return result


import torch
from torch.utils.data import Dataset, DataLoader


class LocalDataset(Dataset):
    def __init__(self,root,rows,split,cache):
        need(split in ('train','val') and all(r['split']==split for r in rows),'only_train_val')
        self.root=root; self.rows=rows; self.split=split; self.cache=cache
        self.generator=torch.Generator().manual_seed(42)

    def __len__(self): return len(self.rows)

    def __getitem__(self,i):
        return self._sample(i)

    def _sample(self,i):
        from pneumovision.data.dataset import METADATA_KEYS
        from pneumovision.data.plan_a_builder import local
        from pneumovision.data.validate import audit_pixels
        from pneumovision.inference.preprocessing import decode_rsna_candidate
        from pneumovision.data.pixel_readers import decode_chexpert_bytes
        from pneumovision.inference.candidate_transform import transform_candidate_pixels
        need(type(i) is int and 0<=i<len(self.rows),'index')
        r=self.rows[i]
        if r['source']=='rsna':
            p=local(self.root,r['image_path'])
            need(p.stat().st_size==r['file_size_bytes'] and sha(p)==r['source_sha256'],'rsna_identity')
            a,_,_=decode_rsna_candidate(p)
        elif r['source']=='chexpert':
            raw=self.cache[r['image_id']]
            need(hashlib.sha256(raw).hexdigest()==r['source_sha256'],'chexpert_identity')
            a=decode_chexpert_bytes(raw)
        elif r['source']=='vinbigdata' and self.split=='test_external':
            from pneumovision.data.plan_a_external import decode_external_v2
            p=local(self.root,r['image_path'])
            need(p.stat().st_size==r['file_size_bytes'] and 0<r['file_size_bytes']<=128*1024**2,'vinbigdata_size')
            raw=p.read_bytes()
            need(hashlib.sha256(raw).hexdigest()==r['source_sha256'],'vinbigdata_identity')
            a,fields=decode_external_v2(raw)
        else: raise ValueError('source_not_allowed')
        # VinBigData V2 returns polarity-corrected pixels and a RAW pixel hash.
        pixel_hash=fields['pixel_hash'] if r['source']=='vinbigdata' else audit_pixels(a)['pixel_hash']
        need(pixel_hash==r['pixel_hash'] and tuple(a.shape[:2])==(r['height'],r['width']),'pixel_identity')
        x,_=transform_candidate_pixels(a,split='train' if self.split=='train' else 'val',generator=self.generator if self.split=='train' else None)
        need(x.shape==(3,224,224) and x.dtype==torch.float32 and bool(torch.isfinite(x).all()),'tensor_contract')
        return x,torch.tensor(r['harmonized_label'],dtype=torch.long),{k:r[k] for k in METADATA_KEYS}


def make_loaders(root, rows):
    check_rights(root)
    validate_rows(rows)
    cache=chexpert_cache(root,rows['train']+rows['val'])
    return {s:DataLoader(LocalDataset(root,rows[s],s,cache),batch_size=4,shuffle=s=='train',num_workers=0,drop_last=False,
                         generator=torch.Generator().manual_seed(42)) for s in ('train','val')}


def smoke(loaders):
    from pneumovision.data.dataset import METADATA_KEYS
    from scripts.verify_data_delivery import tensor_check
    result={}
    with torch.no_grad():
        for split,loader in loaders.items():
            # Verify each source even when the randomly sampled batch is entirely RSNA.
            ds=loader.dataset
            for source in ('rsna','chexpert'):
                i=next(i for i,r in enumerate(ds.rows) if r['source']==source)
                x,y,m=ds[i]; tensor_check(x)
                need(y.dtype==torch.long and y.ndim==0 and int(y) in (0,1,2) and m['source']==source and m['split']==split,'sample_contract')
            x,y,m=next(iter(loader)); tensor_check(x,batch=True)
            need(x.shape==(4,3,224,224) and y.shape==(4,) and y.dtype==torch.long and bool(((y>=0)&(y<=2)).all()) and set(m)==set(METADATA_KEYS) and all(s==split for s in m['split']),'batch_contract')
            result[split]={'images':len(ds),'batches':len(loader),'shape':list(x.shape),'sources_checked':['rsna','chexpert']}
    return result


def prepare(root, preprocess_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    check_rights(root)
    config_sha=recipe_check(preprocess_path)
    rows=selected_rows(root)
    parent=root/'gold'; parent.mkdir(exist_ok=True)
    need(parent.resolve()==parent,'gold_path_redirected')
    dest=parent/PROFILE; need(not dest.exists(),'release_exists_use_check')
    tmp=Path(tempfile.mkdtemp(prefix='.academic_real_',dir=parent))
    try:
        hashes={}; readback={}
        for split,items in rows.items():
            name=split+'.parquet'; table=pa.Table.from_pylist(items)
            pq.write_table(table,tmp/name,compression='zstd')
            back=pq.read_table(tmp/name); need(back.equals(table),'manifest_readback'); readback[split]=back.to_pylist()
            hashes[name]=sha(tmp/name)
        report=smoke(make_loaders(root,readback))
        check_rights(root); need(recipe_check(preprocess_path)==config_sha,'config_changed')
        receipt={'profile':PROFILE,'status':'local_real_train_val_smoke_pass','plan_target':'A','plan_sha256':PLAN_SHA,'seed':42,
                 'preprocess_config_sha256':config_sha,'output_sha256':hashes,'versions':VERSIONS,'split_counts':COUNTS,
                 'loader_smoke':report,'training_ready':True,'training_ready_scope':'local_profile_train_val_smoke_only',
                 'canonical_gold_written':False,'canonical_loader_validated':False,'full_new_loader_epoch_validated':False,
                 'test_internal_reserved':3831,'test_external_reserved':131,'external_evaluation':False,
                 'cross_source_patient_independence_verified':False}
        write_json(tmp/'release.json',receipt)
        need(not dest.exists(),'release_exists_use_check'); tmp.rename(dest)
        return receipt
    finally:
        if tmp.exists(): shutil.rmtree(tmp)


def read_train_val_rows(root, config):
    import pyarrow.parquet as pq
    check_rights(root); cfg_sha=recipe_check(config)
    from pneumovision.data.plan_a_builder import local
    r=read_json(local(root,'gold/'+PROFILE+'/release.json'))
    need(r.get('profile')==PROFILE and r.get('status')=='local_real_train_val_smoke_pass' and r.get('training_ready') is True and r.get('canonical_gold_written') is False and r.get('plan_sha256')==PLAN_SHA and r.get('split_counts')==COUNTS and r.get('versions')==VERSIONS and r.get('preprocess_config_sha256')==cfg_sha,'release_identity')
    rows={}
    for s in COUNTS:
        p=local(root,'gold/'+PROFILE+'/'+s+'.parquet'); need(sha(p)==r['output_sha256'][p.name],'manifest_identity')
        rows[s]=pq.read_table(p).to_pylist()
    validate_rows(rows)
    return rows


def build_loaders(*, data_root=None, preprocess_path=None, batch_size=4):
    need(type(batch_size) is int and batch_size==4,'batch_size_4_required')
    root=Path(data_root or os.environ.get('DATA_ROOT',ROOT/'data')).resolve()
    config=Path(preprocess_path or ROOT/'configs/preprocess.yaml')
    return make_loaders(root,read_train_val_rows(root,config))


# Additive local evaluation profile; no change to the training release.
EVAL_PROFILE = PROFILE + '_evaluation'
TEST_COUNTS = {'test_internal':3831, 'test_external':131}
TEST_CLASS_COUNTS = {'test_internal':dict(CLASS_COUNTS['val']),
                     'test_external':{'vinbigdata:0':10,'vinbigdata:1':61,'vinbigdata:2':60}}
EXTERNAL_PLAN_SHA = '970213500aeb189626cd5820bdd7733e2b891847ebb76d5d2b5f184a30175740'
EXTERNAL_QC_SHA = '140ec3c352d76ac9e508f57779e5e3a9b13a1751004147f921a41765c7068569'
TEST_VERSIONS = dict(VERSIONS)  # Same allocation and pixel transform as development.


def validate_test_rows(tests, dev):
    """Check scope, counts, identities and disjointness from existing Train/Val."""
    need(set(tests)==set(TEST_COUNTS),'only_test_splits')
    validate_rows(dev)
    keys=('image_id','source_sha256','pixel_hash')
    seen={k:{r[k] for items in dev.values() for r in items} for k in keys}
    locators={(r['source'],r['image_path'],r['container_row']) for items in dev.values() for r in items}
    for split,items in tests.items():
        need(len(items)==TEST_COUNTS[split],'test_count')
        need(Counter(r['source']+':'+str(r['harmonized_label']) for r in items)==TEST_CLASS_COUNTS[split],'test_class_counts')
        sources=('rsna','chexpert') if split=='test_internal' else ('vinbigdata',)
        for r in items:
            need(r['split']==split and r['source'] in sources and type(r['harmonized_label']) is int and r['harmonized_label'] in range(3),'test_row_scope')
            need(all(r.get(k)==v for k,v in TEST_VERSIONS.items()),'test_row_version')
            for k in keys:
                v=r[k]
                need(isinstance(v,str) and bool(v),'test_identity')
                if k!='image_id': need(len(v)==64 and all(c in '0123456789abcdef' for c in v),'test_digest')
                need(v not in seen[k],'test_overlap'); seen[k].add(v)
            need(all(type(r[k]) is int and 0<r[k]<=4096 for k in ('height','width')),'test_dimensions')
            need(isinstance(r['image_path'],str) and bool(r['image_path']),'test_path')
            if r['source']=='chexpert':
                need(type(r['container_row']) is int and r['container_row']>=0 and r['file_size_bytes'] is None,'test_chexpert_locator')
            else:
                need(r['container_row'] is None and type(r['file_size_bytes']) is int and r['file_size_bytes']>0,'test_file_locator')
            loc=(r['source'],r['image_path'],r['container_row']); need(loc not in locators,'test_locator_overlap'); locators.add(loc)


def selected_test_rows(root, dev):
    """Recover the *fixed* test rows by joining each allocation to its original Silver."""
    import pyarrow.parquet as pq
    from scripts.check_plan_a_final_local import SPECS, eligible, label
    from scripts.materialize_gold_local import validate_receipts
    from pneumovision.data.plan_a_builder import local
    # Bind persisted Train/Val to the same trusted allocation, not just their receipt.
    need(dev==selected_rows(root),'development_binding')
    base=BASE+'gold_candidate_plan_v1/'
    receipt=read_json(local(root,base+'candidate_plan_receipt.json'))
    validate_receipts(receipt,read_json(local(root,base+'batch_qc_receipt.json')))
    plans={}
    for split,name,digest in [('test_internal','internal_candidate_plan.parquet',PLAN_SHA),('test_external','external_candidate_plan.parquet',EXTERNAL_PLAN_SHA)]:
        path=local(root,base+name)
        need(sha(path)==digest==receipt['output_sha256'][name],'test_plan_identity')
        plans[split]=pq.read_table(path,filters=[('candidate_partition','=',split)]).to_pylist()
    result={s:[] for s in TEST_COUNTS}
    for src in ('rsna','chexpert','vinbigdata'):
        rel,digest,n,_,_=SPECS[src]
        p=local(root,BASE+rel)
        need(sha(p)==digest==receipt['input_sha256'][src]['silver_sha256'],'test_silver_identity')
        qc=local(root,BASE+'pixel_delivery_qc_v1/'+src+'.json')
        expected=EXTERNAL_QC_SHA if src=='vinbigdata' else QC_SHA[src]
        need(sha(qc)==expected==receipt['input_sha256'][src]['qc_sha256'],'test_qc_identity')
        rows=pq.read_table(p).to_pylist(); need(len(rows)==n,'test_silver_count')
        split='test_external' if src=='vinbigdata' else 'test_internal'
        for q in plans[split]:
            if q['source']!=src: continue
            i=q['silver_row_index']; need(type(i) is int and 0<=i<n,'test_row_index')
            r=rows[i]; y=label(r,src)
            need(r['source']==src and r['image_id']==q['image_id'] and eligible(r,src) and q['scientific_candidate'] is True and q['operational_admission'] is False and q['candidate_label']==y and type(y) is int and y in range(3),'test_row_binding')
            row={k:r[k] for k in ('image_id','source','source_sha256','pixel_hash','height','width')}
            row.update(TEST_VERSIONS,split=split,harmonized_label=y,
                       image_path=r['private_container_path'] if src=='chexpert' else r['image_path'],
                       container_row=r['container_row'] if src=='chexpert' else None,
                       file_size_bytes=None if src=='chexpert' else r['file_size_bytes'])
            result[split].append(row)
    validate_test_rows(result,dev)
    return result


class EvaluationDataset(LocalDataset):
    """Separate deterministic dataset; the normal LocalDataset still rejects tests."""
    def __init__(self,root,rows,split,cache):
        sources={'test_internal':('rsna','chexpert'),'test_external':('vinbigdata',)}
        need(split in sources and all(r['split']==split and r['source'] in sources[split] for r in rows),'only_test_splits')
        self.root=root; self.rows=rows; self.split=split; self.cache=cache


def prepare_tests(root, config, *, confirm_authorized_metadata=False):
    """Private metadata only. No test pixels, no model, no metrics."""
    if confirm_authorized_metadata is not True: raise PermissionError('confirm_authorized_test_metadata_required')
    import pyarrow as pa
    import pyarrow.parquet as pq
    cfg=recipe_check(config); dev=read_train_val_rows(root,config)
    rows=selected_test_rows(root,dev)
    parent=root/'gold'; need(parent.resolve()==parent,'gold_path_redirected')
    dest=parent/EVAL_PROFILE; need(not dest.exists(),'test_release_exists')
    tmp=Path(tempfile.mkdtemp(prefix='.academic_eval_',dir=parent))
    try:
        hashes={}
        for split,items in rows.items():
            name=split+'.parquet'; table=pa.Table.from_pylist(items)
            pq.write_table(table,tmp/name,compression='zstd')
            need(pq.read_table(tmp/name).equals(table),'test_manifest_readback')
            hashes[name]=sha(tmp/name)
        check_rights(root); need(recipe_check(config)==cfg,'config_changed')
        report={'profile':EVAL_PROFILE,'status':'local_test_manifests_prepared','plan_target':'A','seed':42,
                'internal_plan_sha256':PLAN_SHA,'external_plan_sha256':EXTERNAL_PLAN_SHA,'preprocess_config_sha256':cfg,
                'versions':TEST_VERSIONS,'split_counts':TEST_COUNTS,'output_sha256':hashes,
                'test_pixels_checked':False,'external_evaluation':False,'canonical_gold_written':False,
                'cross_source_patient_independence_verified':False,'external_evaluation_unit':'image'}
        write_json(tmp/'release.json',report)
        need(not dest.exists(),'test_release_exists'); tmp.rename(dest)
        return report
    finally:
        if tmp.exists(): shutil.rmtree(tmp)


def build_test_loaders(*, data_root=None, preprocess_path=None, batch_size=4, confirm_final_evaluation=False):
    """Evaluator only, AFTER freeze. Confirmation includes actual evaluation rights for all sources.
    Logical separation only; not an ACL or a canonical evaluation authorization.
    """
    if confirm_final_evaluation is not True: raise PermissionError('confirm_final_evaluation_required')
    need(type(batch_size) is int and batch_size==4,'batch_size_4_required')
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import local
    root=Path(data_root or os.environ.get('DATA_ROOT',ROOT/'data')).resolve()
    config=Path(preprocess_path or ROOT/'configs/preprocess.yaml')
    cfg=recipe_check(config); dev=read_train_val_rows(root,config)
    receipt=read_json(local(root,'gold/'+EVAL_PROFILE+'/release.json'))
    need(receipt.get('profile')==EVAL_PROFILE and receipt.get('status')=='local_test_manifests_prepared' and receipt.get('plan_target')=='A' and receipt.get('seed')==42 and receipt.get('internal_plan_sha256')==PLAN_SHA and receipt.get('external_plan_sha256')==EXTERNAL_PLAN_SHA and receipt.get('versions')==TEST_VERSIONS and receipt.get('split_counts')==TEST_COUNTS and receipt.get('preprocess_config_sha256')==cfg and receipt.get('canonical_gold_written') is False,'test_release_identity')
    rows={}
    for split in TEST_COUNTS:
        p=local(root,'gold/'+EVAL_PROFILE+'/'+split+'.parquet')
        need(sha(p)==receipt['output_sha256'][p.name],'test_manifest_identity')
        rows[split]=pq.read_table(p).to_pylist()
    validate_test_rows(rows,dev)
    need(rows==selected_test_rows(root,dev),'test_allocation_binding')
    check_rights(root)
    cache=chexpert_cache(root,rows['test_internal'])
    return {s:DataLoader(EvaluationDataset(root,rows[s],s,cache if s=='test_internal' else {}),batch_size=4,shuffle=False,num_workers=0,drop_last=False) for s in TEST_COUNTS}


def smoke_tests(loaders):
    """Sample one image per source plus one batch per split. No model evaluation."""
    from pneumovision.data.dataset import METADATA_KEYS
    from scripts.verify_data_delivery import tensor_check
    report={}
    with torch.no_grad():
        for split,loader in loaders.items():
            ds=loader.dataset; sources=sorted({r['source'] for r in ds.rows})
            for src in sources:
                i=next(i for i,r in enumerate(ds.rows) if r['source']==src)
                x,y,m=ds[i]; tensor_check(x)
                need(y.ndim==0 and y.dtype==torch.long and int(y) in range(3) and m['source']==src and m['split']==split,'test_sample_contract')
            x,y,m=next(iter(loader)); tensor_check(x,batch=True)
            need(y.shape==(x.shape[0],) and y.dtype==torch.long and bool(((y>=0)&(y<3)).all()) and set(m)==set(METADATA_KEYS) and all(v==split for v in m['split']),'test_batch_contract')
            report[split]={'images':len(ds),'batches':len(loader),'shape':list(x.shape),'sources_checked':sources}
    return {'status':'local_test_loader_smoke_pass','loaders':report,'full_test_epoch_validated':False,'external_evaluation':False}



def record(root, preprocess_path):
    """Append only aggregate facts after a successful local release; no evidence or private paths."""
    check_rights(root)
    from pneumovision.data.plan_a_builder import local
    r=read_json(local(root,'gold/'+PROFILE+'/release.json'))
    need(r.get('profile')==PROFILE and r.get('status')=='local_real_train_val_smoke_pass' and r.get('training_ready') is True and r.get('plan_sha256')==PLAN_SHA and r.get('split_counts')==COUNTS and r.get('preprocess_config_sha256')==recipe_check(preprocess_path),'release_identity')
    for split in COUNTS:
        p=local(root,'gold/'+PROFILE+'/'+split+'.parquet')
        need(sha(p)==r['output_sha256'][p.name],'manifest_identity')
    marker='<!-- academic_local_real_v1_success -->'
    texts={
        'DECISIONS.md': '\n\n'+marker+'\n### AV-DATA-IA-LOCAL-02 — Profil réel académique local\nProfil approuvé explicitement par la porteuse. Pour le périmètre local uniquement : déclaration de droits par opérateur et machine, revue des dépendances, intégrité SHA-256, recette et allocation existantes conservées. Pas de signature indépendante pour ce profil. Les gardes canoniques restent inchangées ; séparation logique des tests. Voir `docs/contracts/AV_DATA_IA_LOCAL_02.md`. Aucune autorisation de diffusion ou promotion clinique.\n',
        'STATUS.md': '\n\n'+marker+'\n### R01 — Gold réel académique local (exécution '+date.today().isoformat()+')\nLa commande `prepare` a produit le profil `academic_local_real_v1` après vérification des déclarations locales, des manifestes et du prétraitement, puis un smoke test réel Train/Validation (RSNA et CheXpert, échantillon de chaque source et un batch par split). Train : 17 882 ; validation : 3 831 ; tests réservés : 3 831 internes et 131 externes. `training_ready: true` pour ce profil local uniquement ; pas de release canonique, pas de nouveau parcours exhaustif, pas de modèle entraîné, pas de résultat externe. Les 5 429 batches précédemment contrôlés appartenaient au pipeline candidat. Le code est à synchroniser ; les fichiers privés restent locaux. Prochaine action : entraînement expérimental M2 dans son environnement autorisé.\n'}
    paths={name:ROOT/'docs/management'/name for name in texts}
    for p in paths.values(): need(p.is_file(),'management_document_missing')
    changed=[]
    for name,p in paths.items():
        if marker not in p.read_text(encoding='utf-8-sig'):
            with p.open('a',encoding='utf-8') as f: f.write(texts[name])
            changed.append(name)
    return {'status':'management_records_updated','changed':changed,'profile':PROFILE,'training_ready_scope':'local_profile_train_val_smoke_only'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('init-rights','prepare','check','record','prepare-tests','check-tests'))
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT',str(ROOT/'data')))
    p.add_argument('--preprocess',default=str(ROOT/'configs/preprocess.yaml'))
    p.add_argument('--confirm-authorized-test-metadata',action='store_true')
    p.add_argument('--confirm-final-evaluation',action='store_true')
    a=p.parse_args(); root=Path(a.data_root).resolve()
    try:
        if a.action=='init-rights':
            from pneumovision.data.build_worklist import safe_path
            path=safe_path(root,rights_path(root)); path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists(): write_json(path,template())
            print('Private rights file: metadata/'+path.name+' (not overwritten)')
            return 0
        torch.set_num_threads(1)
        if a.action=='prepare': report=prepare(root,Path(a.preprocess))
        elif a.action=='record':
            report=record(root,Path(a.preprocess))
        elif a.action=='prepare-tests':
            report=prepare_tests(root,Path(a.preprocess),confirm_authorized_metadata=a.confirm_authorized_test_metadata)
        elif a.action=='check-tests':
            report=smoke_tests(build_test_loaders(data_root=root,preprocess_path=a.preprocess,confirm_final_evaluation=a.confirm_final_evaluation))
        else: report={'status':'local_real_train_val_smoke_pass','loaders':smoke(build_loaders(data_root=root,preprocess_path=a.preprocess)),'training_ready':True,'canonical_loader_validated':False}
        print(json.dumps(report,indent=2)); return 0
    except PermissionError as e:
        print('Academic local real blocked:',str(e),file=sys.stderr); return 1
    except Exception as e:
        # Avoid printing arbitrary library errors containing paths/identifiers.
        print('Academic local real stopped:',type(e).__name__,str(e) if type(e) is ValueError and str(e).replace('_','').isalnum() else '',file=sys.stderr); return 1

if __name__=='__main__': raise SystemExit(main())
