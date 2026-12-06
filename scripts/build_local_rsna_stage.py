"""Staged RSNA Bronze/Silver only, local academic profile. No Gold or training permission."""
import argparse, json, os, sys, tempfile, shutil
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_builder import (require, local, load_worklist, Rights, reconcile, validate_silver, write_table, BASE_USES)
from pneumovision.data.plan_a_enrich import PATHS, asset, rsna_rows
from pneumovision.data.plan_a_authority import read_json, current_account
from pneumovision.data.plan_a_release import token, read_table
from pneumovision.data.manifest_schema import schemas
from pneumovision.data.release_io import sha256_file

ASSETS=('classes','targets','nih_mapping','nih_metadata','rsna_pixels')
REVIEWS=('scientific_review_ref','population_review_ref','mapping_review_ref','grouping_review_ref','duplicate_review_ref','storage_review_ref','rights_review_ref','private_storage_ref')

def check_review(review, root):
    require(review.get('purpose')=='local_rsna_stage' and review.get('status')=='approved','Actual local staged review required')
    require(review.get('account','').casefold()==current_account() and Path(review['data_root']).resolve()==root,'Review scope mismatch')
    require(all(isinstance(review.get(k),str) and review[k].strip() for k in (*REVIEWS,'member_ref','environment_ref','mapping_version','silver_revision')),'Missing actual review references')
    require(review.get('rsna_rule_id')=='rsna_challenge_class_target_v1','RSNA mapping not reviewed')
    require(review.get('rsna_numeric_age_unit')=='years','RSNA age unit not reviewed')
    require(set(review.get('assets',{}))==set(ASSETS),'RSNA/NIH asset provenance incomplete')
    require(not review.get('extra_exclusions'),'Additional exclusions require reviewed revised worklist')
    token(review['silver_revision']); token(review['mapping_version'])

def build(root, review):
    root=Path(root).resolve(); check_review(review,root)
    reg=local(root,'metadata/access_register.parquet')
    require(sha256_file(reg)==review['access_register_sha256'],'Registry changed')
    rights=Rights(read_table(reg,'access'),review['member_ref'],review['environment_ref'])
    # Check every relevant dependency BEFORE reading images or the worklist.
    assets={k:asset(root,review,rights,k,PATHS[k] if k in PATHS else None) for k in ASSETS}
    for a in assets.values(): rights.check(a,BASE_USES+('acquisition','training','evaluation'))
    require(assets['rsna_pixels']['source']=='rsna' and assets['rsna_pixels']['source_release']=='stage_2','Wrong pixel release')
    w=local(root,'tmp/l07_private_worklist/worklist_v2.jsonl'); key=local(root,'tmp/l07_private_worklist/private_hmac.key')
    require(sha256_file(w)==review['worklist_sha256'] and sha256_file(key)==review['private_hmac_sha256'],'Private continuity inputs changed')
    worklist=[r for r in load_worklist(w) if r['source']=='rsna']
    secret=key.read_bytes(); require(len(secret)>=32,'Invalid private HMAC key')
    out=local(root,'metadata/audits/l07/local_rsna_stage/'+token(review['silver_revision']))
    require(not out.exists(),'Stage exists; no overwrite')
    rows=reconcile(worklist,list(rsna_rows(root,worklist,review,rights,secret,{},assets)))
    validate_silver(rows,rights,root,sources={'rsna'},mapping_version=review['mapping_version'],verify_files=True)
    require(all(r['image_path'].startswith('bronze/rsna/stage_2/') for r in rows),'Noncanonical source path')
    admitted=[r for r in rows if not r['exclusion_reason']]
    require({r['harmonized_label'] for r in admitted}=={0,1,2},'Missing eligible class')
    out.parent.mkdir(parents=True,exist_ok=True); tmp=Path(tempfile.mkdtemp(prefix='.rsna-',dir=out.parent))
    try:
        bh=write_table(tmp/'bronze.parquet',[{k:r[k] for k in schemas()['bronze'].names} for r in rows],'bronze')
        sh=write_table(tmp/'silver.parquet',rows,'silver')
        receipt={'status':'rsna_staged_not_frozen','plan_target':'A','training_ready':False,'external_evaluation':False,'counts':{'inventory':len(rows),'eligible':len(admitted),'excluded':len(rows)-len(admitted)},'classes':dict(Counter(r['harmonized_label'] for r in admitted)),'bronze_sha256':bh,'silver_sha256':sh,'access_register_sha256':review['access_register_sha256']}
        (tmp/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
        require(not out.exists(),'Stage exists'); tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return receipt

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--review',required=True); ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); a=ap.parse_args()
    try: print(json.dumps(build(Path(a.data_root),read_json(Path(a.review).read_bytes())),indent=2))
    except Exception as e:
        # Do not emit identifiers or paths from private data exceptions.
        print('RSNA stage stopped:',type(e).__name__,file=sys.stderr); return 1
    return 0
if __name__=='__main__': sys.exit(main())
