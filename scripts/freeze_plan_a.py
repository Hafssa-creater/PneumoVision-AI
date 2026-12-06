"""Reserved evaluator account only: prepare candidate, freeze after signed review, issue a train/val view."""
import argparse,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_authority import Authority
from pneumovision.data.plan_a_builder import require,local
from pneumovision.data.plan_a_release import read_configs,require_scope,registry,check_commit,read_table,prepare_release,finalize_release,issue_view,token
from pneumovision.data.release_io import sha256_file
from pneumovision.data.external_protocol import protocol

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('command',choices=['prepare','freeze','issue-view'])
    for k in ('approval','public-key','fingerprint','config-dir'): ap.add_argument('--'+k,required=True)
    ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); a=ap.parse_args()
    purpose={'prepare':'plan_a_prepare_release','freeze':'plan_a_freeze','issue-view':'plan_a_issue_view'}[a.command]
    root=Path(a.data_root).resolve(); review=Authority(a.public_key,a.fingerprint).verify(a.approval,purpose)
    require_scope(review,root); check_commit(ROOT,review); d,l,p,e,paths,hashes=read_configs(a.config_dir,review)
    rid=token(review['dataset_release_id']); rev=token(review['silver_revision']); rights=registry(root,review)
    require(review.get('reserved_zone_ref'),'Reserved account and storage review required')
    if a.command=='prepare':
        internal=local(root,'metadata/audits/l07/'+rid+'/internal_silver.parquet'); external=local(root,'metadata/audits/l07/'+rid+'/external_silver.parquet')
        require(sha256_file(internal)==review['internal_silver_sha256'] and sha256_file(external)==review['external_silver_sha256'],'Silver digest mismatch')
        prepare_release(root,read_table(internal,'silver'),read_table(external,'silver'),review,d,hashes,rights,external_policy=protocol(e))
        print('Candidate Gold created in reserved zone; NOT frozen.')
    elif a.command=='freeze':
        finalize_release(root,review,d,hashes,rights,external_policy=protocol(e))
        print('Frozen Gold published; training still requires separate authorized view and ACLs.')
    else:
        release=local(root,'gold/'+rid); out=local(root,'metadata/audits/l07/'+rid+'/views/'+token(review['view_id']))
        issue_view(release,out,review,hashes)
        print('Train/val view generated; independent signed current grant required before consumption.')

if __name__=='__main__':
    try: main()
    except Exception as e:
        print('L07 stopped:',type(e).__name__,file=sys.stderr); sys.exit(1)
