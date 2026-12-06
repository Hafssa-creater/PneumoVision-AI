"""Prepare reviewed external canonical rows for the existing import_l07_external.py.
Run only in the reserved evaluator zone after actual review. No automatic approval.
"""
import argparse,csv,json,hashlib,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_external import PROFILE,RULE,build_rows
from pneumovision.data.plan_a_authority import Authority,read_json
from pneumovision.data.plan_a_builder import local,require
from pneumovision.data.plan_a_release import require_scope,check_commit,read_configs,registry,token
from pneumovision.data.release_io import sha256_file


def csv_rows(path):
    with path.open('r',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('approval','public-key','fingerprint','config-dir','reviewed-metadata','hmac-key'): p.add_argument('--'+k,required=True)
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); a=p.parse_args()
    root=Path(a.data_root).resolve()
    r=Authority(a.public_key,a.fingerprint).verify(a.approval,'plan_a_external_build')
    require_scope(r,root); check_commit(ROOT,r)
    d,l,pre,e,_,_=read_configs(a.config_dir,r)
    require(e['external_decode_profile']==PROFILE and l['sources']['vinbigdata']['approved_rule_id']==RULE,'External profile/rule not approved')
    require(all(r.get(k) for k in ('external_review_ref','reserved_zone_ref','population_review_ref','grouping_review_ref','duplicate_review_ref','storage_review_ref','rights_review_ref')),'Independent external review incomplete')
    rights=registry(root,r)
    paths={'selection':local(root,'tmp/vinbigdata/selection_candidate.csv'),'annotations':local(root,'tmp/vinbigdata/train.csv'),'ledger':local(root,'tmp/vinbigdata/download_integrity.json'),'metadata':Path(a.reviewed_metadata)}
    require(set(r['input_sha256'])==set(paths) and all(sha256_file(p)==r['input_sha256'][k] for k,p in paths.items()),'Reviewed input changed')
    require(r['assets']['annotations']['sha256']==r['input_sha256']['annotations'],'Annotation asset mismatch')
    secret=Path(a.hmac_key).read_bytes(); require(len(secret)>=32 and hashlib.sha256(secret).hexdigest()==r['private_hmac_sha256'],'Wrong pseudonymization key')
    dest=local(root,'metadata/audits/l07/'+token(r['dataset_release_id'])+'/external_reviewed_rows.json')
    require(not dest.exists(),'Refuse overwrite')
    rows=build_rows(root,r,rights,d,csv_rows(paths['selection']),csv_rows(paths['annotations']),read_json(paths['metadata'].read_bytes()),read_json(paths['ledger'].read_bytes()),secret)
    # The existing external importer expects UTC strings, not datetime objects.
    for row in rows: row['acquired_at']=row['acquired_at'].isoformat().replace('+00:00','Z')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('x',encoding='utf-8') as f: json.dump(rows,f,ensure_ascii=False,sort_keys=True,allow_nan=False)
    print('Reviewed external rows prepared in reserved zone; separate import approval required.')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print('External builder stopped:',type(exc).__name__,file=sys.stderr); sys.exit(1)
