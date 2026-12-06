"""Evaluator-only external Silver import from individually reviewed canonical rows.
No automatic label, age, patient-group or DICOM-profile inference for VinBigData.
"""
import argparse,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_authority import Authority,utc,read_json
from pneumovision.data.plan_a_builder import require,local,validate_silver,write_table
from pneumovision.data.plan_a_release import read_configs,require_scope,registry,check_commit,verify_sources,token
from pneumovision.data.release_io import sha256_file
from pneumovision.data.external_protocol import protocol

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('approval','public-key','fingerprint','config-dir','reviewed-input'): p.add_argument('--'+k,required=True)
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); a=p.parse_args()
    root=Path(a.data_root).resolve(); review=Authority(a.public_key,a.fingerprint).verify(a.approval,'plan_a_external_import')
    require_scope(review,root); check_commit(ROOT,review); d,l,pre,e,paths,hashes=read_configs(a.config_dir,review); rights=registry(root,review)
    require(review.get('external_review_ref') and review.get('reserved_zone_ref'),'External evaluator review required')
    src=Path(a.reviewed_input); require(sha256_file(src)==review['external_input_sha256'],'External reviewed input changed')
    selection=local(root,'tmp/vinbigdata/selection_candidate.csv'); require(sha256_file(selection)==review['external_selection_sha256'],'Selection changed')
    import pandas as pd
    sel=pd.read_csv(selection,dtype=str); require(len(sel)==300 and sel.image_id.nunique()==300,'Unexpected external selection')
    rows=read_json(src.read_bytes()); require(isinstance(rows,list) and len(rows)==300,'Exactly 300 reviewed canonical occurrences required')
    # Exact correspondence with the 300 downloaded original filenames. The opaque image_id
    # and patient groups are independently reviewed by the evaluator; no public identifier emitted.
    names={Path(r['image_path']).stem for r in rows}; require(names==set(sel.image_id) and len(names)==300,'Reviewed selection does not match original filenames')
    for r in rows:
        r['acquired_at']=utc(r['acquired_at']); require(r['silver_revision']==review['silver_revision'],'Wrong Silver revision')
    verify_sources(rows,d); validate_silver(rows,rights,root,sources={'vinbigdata'},mapping_version=review['mapping_version'],external=True,external_policy=protocol(e))
    require({r['harmonized_label'] for r in rows if not r['exclusion_reason']}=={0,1,2},'External admission incomplete')
    dest=local(root,'metadata/audits/l07/'+token(review['dataset_release_id'])+'/external_silver.parquet'); write_table(dest,rows,'silver')
    print('External reviewed Silver written in reserved zone; no evaluation or training authorized.')

if __name__=='__main__':
    try: main()
    except Exception as e: print('L07 external stopped:',type(e).__name__,file=sys.stderr); sys.exit(1)
