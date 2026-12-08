"""Academic local Plan A training view. No canonical promotion or test loader."""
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
        else: raise ValueError('source_not_allowed')
        need(audit_pixels(a)['pixel_hash']==r['pixel_hash'] and tuple(a.shape[:2])==(r['height'],r['width']),'pixel_identity')
        x,_=transform_candidate_pixels(a,split=self.split,generator=self.generator if self.split=='train' else None)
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


def build_loaders(*, data_root=None, preprocess_path=None, batch_size=4):
    import pyarrow.parquet as pq
    need(type(batch_size) is int and batch_size==4,'batch_size_4_required')
    root=Path(data_root or os.environ.get('DATA_ROOT',ROOT/'data')).resolve()
    config=Path(preprocess_path or ROOT/'configs/preprocess.yaml')
    check_rights(root); cfg_sha=recipe_check(config)
    from pneumovision.data.plan_a_builder import local
    r=read_json(local(root,'gold/'+PROFILE+'/release.json'))
    need(r.get('profile')==PROFILE and r.get('status')=='local_real_train_val_smoke_pass' and r.get('training_ready') is True and r.get('canonical_gold_written') is False and r.get('plan_sha256')==PLAN_SHA and r.get('split_counts')==COUNTS and r.get('versions')==VERSIONS and r.get('preprocess_config_sha256')==cfg_sha,'release_identity')
    rows={}
    for s in COUNTS:
        p=local(root,'gold/'+PROFILE+'/'+s+'.parquet'); need(sha(p)==r['output_sha256'][p.name],'manifest_identity')
        rows[s]=pq.read_table(p).to_pylist()
    return make_loaders(root,rows)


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
    p.add_argument('action',choices=('init-rights','prepare','check','record'))
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT',str(ROOT/'data')))
    p.add_argument('--preprocess',default=str(ROOT/'configs/preprocess.yaml'))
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
        else: report={'status':'local_real_train_val_smoke_pass','loaders':smoke(build_loaders(data_root=root,preprocess_path=a.preprocess)),'training_ready':True,'canonical_loader_validated':False}
        print(json.dumps(report,indent=2)); return 0
    except PermissionError as e:
        print('Academic local real blocked:',str(e),file=sys.stderr); return 1
    except Exception as e:
        # Avoid printing arbitrary library errors containing paths/identifiers.
        print('Academic local real stopped:',type(e).__name__,str(e) if type(e) is ValueError and str(e).replace('_','').isalnum() else '',file=sys.stderr); return 1

if __name__=='__main__': raise SystemExit(main())
