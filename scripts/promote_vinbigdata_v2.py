"""Promote the exact V2 staging revision only under independently evidenced rights.
Never sign or create a grant, never fill unknown dates, never admit an assumed permission.
"""
import argparse, hashlib, os, sys
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_authority import Authority, utc
from pneumovision.data.plan_a_builder import require, local, BASE_USES, validate_silver, write_table, verify_object
from pneumovision.data.plan_a_release import read_configs, require_scope, registry, check_commit, verify_sources, token
from pneumovision.data.plan_a_external import decode_external_v2
from pneumovision.data.external_protocol import protocol, IMAGE_POLICY
from pneumovision.data.manifest_schema import schemas
from pneumovision.data.release_io import sha256_file
from pneumovision.data.l07_preview import SYMBOLS
STAGE_HASH='131d77d09908eee635d3192affdc4ff6fdceeb4ea408911f50ab7faffc9f160d'
STAGE='metadata/audits/l07/vinbigdata_scientific_stage_v3/silver_stage.parquet'

def stage_reasons(row):
    reasons=set(row['exclusion_reason'])
    require('rights_not_established' in reasons and reasons <= {'rights_not_established','age_unknown','age_ineligible'},'Unexpected stage exclusion')
    require(row['harmonized_label'] is None and row['projection']=='unknown' and row['patient_group_id'] is None and row['patient_grouping_confidence']=='unknown','Invalid V2 staging row')
    require(row['age_status'] in ('adult','unknown','non_adult'),'Unknown age enum')
    expected={'adult':set(),'unknown':{'age_unknown'},'non_adult':{'age_ineligible'}}[row['age_status']]
    require(reasons-{'rights_not_established'}==expected,'Stage population mismatch')
    return sorted(expected)

def run(a):
    import pyarrow.parquet as pq
    root=Path(a.data_root).resolve()
    review=Authority(a.public_key,a.fingerprint).verify(a.approval,'plan_a_external_import')
    require_scope(review,root); check_commit(ROOT,review)
    d,l,p,e,paths,hashes=read_configs(a.config_dir,review)
    require(protocol(e)==IMAGE_POLICY and l['sources']['vinbigdata']['approved_rule_id']=='vinbig_three_reader_consensus_v1','V2 protocol and mapping required')
    require(all(review.get(k) for k in ('external_review_ref','reserved_zone_ref','rights_review_ref','population_review_ref','duplicate_review_ref','storage_review_ref')),'Review missing')
    stage=local(root,STAGE); require(sha256_file(stage)==review['external_input_sha256']==STAGE_HASH,'Staging digest changed')
    rows=pq.read_table(stage).to_pylist(); require(len(rows)==300 and len({r['image_id'] for r in rows})==300,'Unexpected selection')
    rights=registry(root,review); assets=review['assets']; pix=assets['pixels']; ann=assets['annotations']
    source=d['sources']['vinbigdata']; release=token(source['source_release']); rid=token(review['dataset_release_id'])
    for asset in (pix,ann):
        require(asset['source']=='vinbigdata' and asset['source_release']==release and asset['source_ref'],'Asset scope mismatch')
        rights.check(asset,BASE_USES+('evaluation',))
        require(utc(asset['acquired_at'])<=datetime.now(timezone.utc) and asset.get('acquisition_evidence_ref'),'Actual acquisition evidence required')
    require(ann['path']=='tmp/vinbigdata/train.csv' and sha256_file(local(root,ann['path']))==ann['sha256'] and ann['annotation_release'],'Annotation provenance changed')
    dest=local(root,'metadata/audits/l07/'+rid+'/external_silver.parquet'); require(not dest.exists(),'External Silver exists')
    result=[]; published=[]
    try:
        for row in rows:
            reasons=stage_reasons(row)
            require(row['source']=='vinbigdata' and row['source_release']==release and row['source_partition']=='train','Unexpected staged source')
            verify_object(root,row); original=local(root,row['image_path']); require(row['image_path'].startswith('tmp/vinbigdata/images/'),'Unexpected original path')
            raw=original.read_bytes(); require(len(raw)==row['file_size_bytes'] and hashlib.sha256(raw).hexdigest()==row['source_sha256'],'Original changed')
            _,fields=decode_external_v2(raw)
            require(all(row[k]==v for k,v in fields.items() if k!='decoded_dtype'),'Decoded evidence changed')
            prov=row['label_provenance']; require(len(prov)==1 and prov[0]['annotation_sha256']==ann['sha256'] and prov[0]['annotation_path']==ann['path'],'Annotation evidence changed')
            newprov=dict(prov[0],source=ann['source'],source_release=ann['source_release'],access_ref=ann['access_ref'],license_ref=ann['license_ref'],source_ref=ann['source_ref'],annotation_release=ann['annotation_release'])
            rel=f'bronze/vinbigdata/{release}/{original.name}'
            new=dict({k:row[k] for k in schemas()['silver'].names},**fields)
            new.update(image_path=rel,source_ref=pix['source_ref'],acquired_at=utc(pix['acquired_at']),license_ref=pix['license_ref'],access_ref=pix['access_ref'],usage_policy=rights.check(pix,BASE_USES)['usage_policy'],silver_revision=review['silver_revision'],label_provenance=[newprov],mapping_version=review['mapping_version'],exclusion_reason=reasons,harmonized_label=None if reasons else SYMBOLS.index(row['harmonized_label_candidate']),label_status='excluded' if reasons else 'confirmed',quality_status='review' if reasons else 'pass')
            # Same-volume hardlink, no modification of pixels. Verify actual rights for the canonical local location.
            rights.check(new,BASE_USES+('acquisition',)+(() if reasons else ('evaluation',)))
            target=local(root,rel); target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists(): os.link(original,target); published.append(target)
            verify_object(root,new); result.append(new)
        require(Counter(r['harmonized_label'] for r in result if not r['exclusion_reason'])=={0:10,1:61,2:60},'Approved V2 population changed')
        verify_sources(result,d); validate_silver(result,rights,root,sources={'vinbigdata'},mapping_version=review['mapping_version'],external=True,external_policy=IMAGE_POLICY)
        write_table(dest,result,'silver')
    except BaseException:
        for target in published: target.unlink(missing_ok=True)
        raise
    return {'status':'external_silver_written_not_frozen','scientific_population':131,'evaluation_unit':'image','patient_independence_verified':False,'external_evaluation':False}

if __name__=='__main__':
    import json
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('approval','public-key','fingerprint','config-dir'): ap.add_argument('--'+k,required=True)
    ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); a=ap.parse_args()
    try: print(json.dumps(run(a),indent=2))
    except Exception as exc: print('External promotion stopped:',type(exc).__name__,file=sys.stderr); sys.exit(1)
