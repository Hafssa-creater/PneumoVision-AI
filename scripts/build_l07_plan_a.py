"""M1: canonical internal Bronze/Silver from the original private worklist; no test access."""
import argparse,json,os,sys,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_authority import Authority
from pneumovision.data.plan_a_builder import require,local,load_worklist,validate_silver,write_table,SOURCES
from pneumovision.data.plan_a_enrich import enrich
from pneumovision.data.plan_a_release import read_configs,require_scope,registry,check_commit,verify_sources,token,write_json
from pneumovision.data.manifest_schema import schemas
from pneumovision.data.release_io import sha256_file
from collections import Counter

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('approval','public-key','fingerprint','config-dir'): ap.add_argument('--'+k,required=True)
    ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); a=ap.parse_args()
    root=Path(a.data_root).resolve(); review=Authority(a.public_key,a.fingerprint).verify(a.approval,'plan_a_admission')
    require_scope(review,root); check_commit(ROOT,review); d,l,p,e,paths,hashes=read_configs(a.config_dir,review); rights=registry(root,review)
    require(review.get('rights_review_ref') and review.get('private_storage_ref'),'Missing rights/storage review')
    workdir='tmp/l07_private_worklist/'; wpath=local(root,workdir+'worklist_v2.jsonl'); keypath=local(root,workdir+'private_hmac.key')
    rev=token(review['silver_revision']); rid=token(review['dataset_release_id'])
    bronze=local(root,'metadata/audits/l07/'+rid+'/internal_bronze.parquet'); silver=local(root,'metadata/audits/l07/'+rid+'/internal_silver.parquet')
    audit=local(root,'metadata/audits/l07/'+rid+'/internal_build.json')
    require(not bronze.exists() and not silver.exists() and not audit.exists(),'Internal staged outputs exist; never overwrite a revision')
    worklist=load_worklist(wpath); require(review['worklist_sha256']==sha256_file(wpath),'Worklist differs from signed review')
    require(sha256_file(keypath)==review['private_hmac_sha256'],'Original HMAC key differs from review')
    rows=enrich(root,worklist,review,rights,keypath.read_bytes())
    validate_silver(rows,rights,root,sources=SOURCES,mapping_version=review['mapping_version'],verify_files=True); verify_sources(rows,d)
    require(len(rows)==len(worklist) and {r['source'] for r in rows if not r['exclusion_reason']}==SOURCES,'Plan A lacks admissible candidates')
    # Publication of the two canonical tables: prepare and check both first. If publication
    # fails, roll back only the newly created links; materialized authorized originals remain.
    audit.parent.mkdir(parents=True,exist_ok=True); silver.parent.mkdir(parents=True,exist_ok=True); bronze.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.build-',dir=audit.parent)); published=[]
    try:
        b=[{k:r[k] for k in schemas()['bronze'].names} for r in rows]
        bh=write_table(tmp/'bronze.parquet',b,'bronze'); sh=write_table(tmp/'silver.parquet',rows,'silver')
        counts=dict(Counter(r['source'] for r in rows if not r['exclusion_reason']))
        write_json(tmp/'internal_build.json',dict(dataset_release_id=rid,silver_revision=rev,bronze_sha256=bh,silver_sha256=sh,worklist_sha256=review['worklist_sha256'],admitted_counts=counts,excluded_count=sum(bool(r['exclusion_reason']) for r in rows),code_commit=review['code_commit'],status='built_not_frozen'))
        for src,dst in ((tmp/'bronze.parquet',bronze),(tmp/'silver.parquet',silver),(tmp/'internal_build.json',audit)):
            os.link(src,dst); published.append(dst)
    except BaseException:
        for p in published: p.unlink(missing_ok=True)
        raise
    finally: shutil.rmtree(tmp)
    print(json.dumps({'status':'internal_built_not_frozen','admitted_counts':counts,'excluded_count':sum(bool(r['exclusion_reason']) for r in rows)},indent=2))

if __name__=='__main__':
    try: main()
    except Exception as e:
        # Never echo source paths, identifiers or private evidence into a shared console log.
        print('L07 stopped:',type(e).__name__,file=sys.stderr); sys.exit(1)
