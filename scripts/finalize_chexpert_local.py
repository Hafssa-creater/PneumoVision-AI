"""Private CheXpert scientific review from existing worklist; no image extraction or admission."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import shutil
from collections import Counter, defaultdict

WORK_SHA = 'e7813c7a10708ee174b33215bebe98df7279f1adabd6554776202f09586fd63d'
INV_SHA = 'c08a5781aff85cf76547920e55c2c28947fbcb4698c74e38412064abef25af87'
BASE = 'tmp/chexpert_v1/'
SHARDS = [BASE+f'train-{i:05d}-of-00625.parquet' for i in (2,100,250,400,600)]
ASSETS = set(SHARDS+[BASE+'chexpert_metadata.csv', BASE+'impression_fixed.json'])
SYMBOLS = ('no_annotated_abnormality','target_lung_opacity','other_annotated_abnormalities')

def require(ok, message):
    if not ok: raise ValueError(message)

def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def age_status(value):
    try: x=float(value)
    except (ValueError,TypeError): return 'unknown'
    if not math.isfinite(x) or not x.is_integer() or not 0 <= x <= 120: return 'unknown'
    return 'adult' if x >= 18 else 'non_adult'

def stage_row(w, age, projection, symbol):
    reasons=set(w['reasons'])
    if age!='adult': reasons.add('age_ineligible' if age=='non_adult' else 'age_unknown')
    if projection not in ('AP','PA'): reasons.add('projection_ineligible')
    if not w.get('patient_group_candidate'): reasons.add('grouping_unresolved')
    if symbol not in SYMBOLS: reasons.add('mapping_unresolved')
    if not w.get('pixel_hash') or not w.get('source_sha256') or not w.get('height') or not w.get('width'):
        reasons.add('pixel_evidence_incomplete')
    return dict(source='chexpert', image_id=w['image_id'], source_partition='train',
        private_container_path=w['image_path_private'], container_row=w['container_row'],
        patient_group_id=w.get('patient_group_candidate'), source_sha256=w.get('source_sha256'),
        pixel_hash=w.get('pixel_hash'), duplicate_cluster_id=w.get('duplicate_cluster_id'),
        height=w.get('height'), width=w.get('width'), age_status=age, projection=projection,
        scientific_label_candidate=SYMBOLS.index(symbol) if symbol in SYMBOLS else None,
        scientific_eligible=not reasons, scientific_exclusion_reasons=sorted(reasons),
        exclusion_reason=sorted(reasons|{'rights_not_established'}), operational_admission=False)

def build(root):
    import pandas as pd
    import pyarrow as pa
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import local, load_worklist
    from pneumovision.data.build_worklist import opaque
    from pneumovision.data.chexpert import LABELS, candidate, train_key
    root=Path(root).resolve()
    out=local(root,'metadata/audits/l07/chexpert_scientific_candidate_v1')
    require(not out.exists(),'Output exists; do not overwrite')
    inventory=local(root,'metadata/audits/l07/remaining_sources_candidate_v1/chexpert_acquisition_inventory.parquet')
    require(sha(inventory)==INV_SHA,'Existing acquisition inventory changed')
    inv=pq.read_table(inventory).to_pylist()
    require(len(inv)==7 and {r['path'] for r in inv}==ASSETS,'Asset inventory mismatch')
    for r in inv:
        p=local(root,r['path']); require(p.is_file() and p.stat().st_size==r['file_size_bytes'] and sha(p)==r['sha256'],'Original asset changed')
    wpath=local(root,'tmp/l07_private_worklist/worklist_v2.jsonl')
    require(sha(wpath)==WORK_SHA,'Worklist changed')
    work=load_worklist(wpath)
    chex=[w for w in work if w['source']=='chexpert']
    key=local(root,'tmp/l07_private_worklist/private_hmac.key').read_bytes()
    require(len(key)>=32,'Private key missing')
    grouped=defaultdict(dict)
    for w in chex:
        p=w['image_path_private']; idx=w['container_row']
        require(p in SHARDS and type(idx) is int and idx>=0 and idx not in grouped[p],'Invalid private locator')
        grouped[p][idx]=w
    require(set(grouped)==set(SHARDS),'Missing shard')
    keys={}; allkeys=set()
    for shard in sorted(grouped):
        names=[train_key(x) for x in pq.ParquetFile(local(root,shard)).read(columns=['path']).column(0).to_pylist()]
        require(None not in names and len(set(names))==len(names) and not allkeys.intersection(names),'Original non-train or duplicate key')
        require(set(grouped[shard])==set(range(len(names))),'Shard rows changed')
        keys[shard]=names; allkeys.update(names)
    meta=pd.read_csv(local(root,BASE+'chexpert_metadata.csv'),usecols=['path_to_image','frontal_lateral','ap_pa','deid_patient_id','age'],dtype='string')
    meta['key']=meta.path_to_image.map(train_key); meta=meta[meta.key.isin(allkeys)]
    require(not meta.key.duplicated().any(),'Duplicate metadata')
    metas=meta.set_index('key').to_dict('index')
    labels={}
    with local(root,BASE+'impression_fixed.json').open(encoding='utf-8-sig') as f:
        for line in f:
            if not line.strip(): continue
            obj=json.loads(line); name=train_key(obj.get('path_to_image'))
            if name in allkeys:
                require(name not in labels,'Duplicate annotation')
                labels[name]={k:obj.get(k) for k in LABELS}
    rows=[]
    for shard in sorted(grouped):
        for idx,name in enumerate(keys[shard]):
            w=grouped[shard][idx]; m=metas.get(name); lab=labels.get(name)
            require(opaque(key,'chexpert','image',name)==w['image_id'],'Image identity changed')
            patient=str(m['deid_patient_id']).strip() if m and pd.notna(m['deid_patient_id']) else ''
            require((opaque(key,'chexpert','patient',patient) if patient else None)==w.get('patient_group_candidate'),'Patient grouping changed')
            value=candidate(lab,ignore_devices=True) if lab is not None else None
            symbol=SYMBOLS[int(value)] if value in ('0','1','2') else None
            require(symbol==w.get('candidate_symbol'),'Mapping differs from audited candidate')
            projection=str(m['ap_pa']).strip().upper() if m and str(m['frontal_lateral']).strip().lower()=='frontal' else 'unknown'
            if projection not in ('AP','PA'): projection='unknown'
            rows.append(stage_row(w,age_status(m['age']) if m else 'unknown',projection,symbol))
    eligible=[r for r in rows if r['scientific_eligible']]
    require(len(rows)==1803,'Unexpected inventory')
    require(len(eligible)<=182,'Unreviewed candidate promotion')
    for k in ('source_sha256','pixel_hash','duplicate_cluster_id'):
        vals=[r[k] for r in eligible if r.get(k)]
        require(len(vals)==len(set(vals)),'Duplicate candidate')
        rsna={r.get(k) for r in work if r['source']=='rsna' and r.get(k)}
        require(not set(vals)&rsna,'Cross-source collision requires review')
    report=dict(status='chexpert_scientific_candidate_not_admitted',plan_target='A',inventory=len(rows),
        scientifically_eligible=len(eligible),excluded=len(rows)-len(eligible),
        classes=dict(Counter(r['scientific_label_candidate'] for r in eligible)),
        eligible_patient_groups=len({r['patient_group_id'] for r in eligible}),
        exclusion_reasons=dict(Counter(x for r in rows for x in r['scientific_exclusion_reasons'])),
        training_ready=False,real_data_admitted=False,training_eligible=0,
        original_images_extracted=False,pixel_evidence='from existing worklist; shard bytes checked; not redecoded',
        rights='local research interpretation accepted by user; article 6 and actual distribution-specific scope not independently cleared; no operational permission granted')
    out.parent.mkdir(parents=True,exist_ok=True); tmp=Path(tempfile.mkdtemp(prefix='.chex-review-',dir=out.parent))
    try:
        table=pa.Table.from_pylist(rows)
        bronze=table.select(['source','image_id','source_partition','private_container_path','container_row','source_sha256'])
        for name,t in [('bronze_candidate.parquet',bronze),('silver_scientific_candidate.parquet',table)]:
            p=tmp/name; pq.write_table(t,p); require(pq.read_table(p).equals(t),'Parquet roundtrip failed'); report[name+'_sha256']=sha(p)
        (tmp/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        require(not out.exists(),'Output exists'); tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    ap.add_argument('--confirm-authorized-private-metadata-review',action='store_true',help='Confirm personal authorized access to both distributions and applicable terms allow this private metadata-only scientific review, no sharing or cloud.')
    a=ap.parse_args()
    if not a.confirm_authorized_private_metadata_review: ap.error('Authorized private metadata review must be confirmed.')
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
    try: print(json.dumps(build(a.data_root),indent=2))
    except ValueError as exc:
        # Only known message text from our checks is safe; avoid disclosing data in library exceptions.
        print('CheXpert stage stopped:',type(exc).__name__,file=sys.stderr); return 1
    except Exception as exc:
        print('CheXpert stage stopped:',type(exc).__name__,file=sys.stderr); return 1
    return 0
if __name__=='__main__': sys.exit(main())
