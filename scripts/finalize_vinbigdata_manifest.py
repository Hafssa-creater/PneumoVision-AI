"""Build complete external staging schema from verified V2; no Gold or evaluation grant."""
import argparse, json, os, sys, shutil, tempfile
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter, defaultdict
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from pneumovision.data.plan_a_builder import local, require, load_worklist, write_table
from pneumovision.data.plan_a_external import consensus, annotation_objects
from pneumovision.data.manifest_schema import USAGES, schemas
from pneumovision.data.build_worklist import opaque
from pneumovision.data.release_io import sha256_file as sha
from pneumovision.data.l07_preview import SYMBOLS
from pneumovision.data.vinbig_profile_v2 import PROFILE, SYNTAXES
from build_remaining_sources_local import read_csv, read_json, STRATA

EXPECTED='09983c62aa8875acb6c4e9b16ffa9291ff9ac91d78ec1d5c05303f4fa3e479ec'
SOURCE_URL='https://www.kaggle.com/competitions/vinbigdata-chest-xray-abnormalities-detection/data'
RULES_URL='https://www.kaggle.com/competitions/vinbigdata-chest-xray-abnormalities-detection/rules'
STAGE='vinbigdata_scientific_stage_v3'
LICENSE='VinBigData Kaggle Competition Rules B.7; local research only'


def make_row(c, *, asset, annotations, secret, metadata):
    reasons=set(c['scientific_exclusion_reason'])
    ok=not reasons
    require(c['conditional_scientific_eligible']==ok, 'Candidate eligibility mismatch')
    label=consensus(annotations)
    require(label in (0,1,2) and label==c['candidate_label'], 'Consensus changed')
    require(c['patient_group_id'] is None and c['patient_grouping_confidence']=='unknown', 'Unexpected grouping')
    require(c['decode_profile_pass'] and c['decode_profile']==PROFILE, 'V2 decode not established')
    require(c['projection']=='unknown' and c['projection_evidence']=='source_level_PA_only', 'Projection evidence changed')
    require(not ok or c['age_status']=='adult', 'Population mismatch')
    labels,prov,boxes=annotation_objects(annotations,asset,secret,c['width'],c['height'])
    policy={u:'allowed' if u in {'local_research','acquisition','retention','derived_data'} else 'unknown' for u in USAGES}
    # All rows remain blocked for evaluation; never write confirmed numeric targets here.
    return dict(image_id=c['image_id'],source='vinbigdata',source_release=asset['source_release'],source_image_id=None,study_id=None,
        image_path=c['image_path'],source_sha256=c['source_sha256'],file_size_bytes=c['file_size_bytes'],source_format='dicom',source_partition='train',source_ref=SOURCE_URL,
        acquired_at=None,license_ref=LICENSE,usage_policy=policy,access_ref=asset['access_ref'],silver_revision=STAGE,stage_profile=STAGE,
        candidate_age_status=c['age_status'],patient_group_id=None,patient_grouping_confidence='unknown',projection='unknown',age_status=c['age_status'],
        height=c['height'],width=c['width'],pixel_hash=c['pixel_hash'],duplicate_cluster_id=None,quality_status='pass' if ok else 'review',
        original_labels=labels,label_provenance=prov,harmonized_label_candidate=SYMBOLS[label],harmonized_label=None,
        label_status='pending' if ok else 'excluded',mapping_version='vinbig_three_reader_consensus_v1',boxes=boxes,
        exclusion_reason=sorted(reasons|{'rights_not_established'}),**metadata)


def run(root, confirmed):
    import pydicom
    import pyarrow.parquet as pq
    require(confirmed,'Confirm actual authorized private local Kaggle use')
    root=Path(root).resolve()
    previous=local(root,'metadata/audits/l07/vinbigdata_candidate_v2/vinbigdata_silver_candidate_v2.parquet')
    require(sha(previous)==EXPECTED,'V2 hash changed')
    out=local(root,'metadata/audits/l07/vinbigdata_scientific_stage_v3')
    require(not out.exists(),'Output exists; no overwrite')
    base='tmp/vinbigdata/'
    sel=local(root,base+'selection_candidate.csv'); ann=local(root,base+'train.csv')
    meta=read_json(local(root,base+'selection_candidate.json'))
    require(sha(sel)==meta['selection_sha256'] and sha(ann)==meta['source_sha256'],'Selection or annotation changed')
    selection=read_csv(sel); ids={s['image_id'] for s in selection}
    require(len(selection)==len(ids)==300 and Counter(s['stratum'] for s in selection)==Counter({k:100 for k in STRATA}),'Selection mismatch')
    ledger=read_json(local(root,base+'download_integrity.json'))
    secret=local(root,'tmp/l07_private_worklist/private_hmac.key').read_bytes(); require(len(secret)>=32,'Private key')
    work=load_worklist(local(root,'tmp/l07_private_worklist/worklist_v2.jsonl'))
    development={k:{r[k] for r in work if r.get(k)} for k in ('source_sha256','pixel_hash')}
    rows=pq.read_table(previous).to_pylist(); index={r['image_id']:r for r in rows}
    require(len(rows)==len(index)==300,'V2 inventory mismatch')
    require(set(index)=={opaque(secret,'vinbigdata','image',sid) for sid in ids},'V2 IDs mismatch')
    groups=defaultdict(list)
    for a in read_csv(ann):
        if a['image_id'] in ids: groups[a['image_id']].append(a)
    require(set(groups)==ids,'Missing annotations')
    counts={k:Counter(r[k] for r in rows if r.get(k)) for k in development}
    ann_hash=sha(ann); release='kaggle_train_'+ann_hash[:12]
    asset=dict(source='vinbigdata',source_release=release,access_ref='vinbigdata-local-stage-v3',license_ref=LICENSE,
               source_ref=SOURCE_URL,path=base+'train.csv',sha256=ann_hash,annotation_release=release)
    result=[]; classes=Counter()
    for s in selection:
        sid=s['image_id']; c=index[opaque(secret,'vinbigdata','image',sid)]
        require(c['image_path']==base+'images/'+sid+'.dicom','Path changed')
        p=local(root,c['image_path']); require(p.stat().st_size==c['file_size_bytes'] and p.stat().st_size<=128*1024**2 and sha(p)==ledger[sid]==c['source_sha256'],'Original changed')
        require(c['candidate_label']==STRATA[s['stratum']],'Stratum changed')
        if c['conditional_scientific_eligible']:
            for k in development:
                v=c[k]; require(v and counts[k][v]==1 and v not in development[k],'Known duplicate or missing hash')
            classes[c['candidate_label']]+=1
        ds=pydicom.dcmread(p,stop_before_pixels=True)
        syntax=str(ds.file_meta.TransferSyntaxUID); photo=str(ds.PhotometricInterpretation)
        require(syntax in SYNTAXES and photo in ('MONOCHROME1','MONOCHROME2') and (int(ds.Rows),int(ds.Columns))==(c['height'],c['width']),'Header changed')
        require(int(ds.SamplesPerPixel)==1 and int(ds.get('NumberOfFrames',1))==1 and int(ds.BitsAllocated)==16 and int(ds.PixelRepresentation)==0,'Header layout mismatch')
        require(not str(ds.get('PatientID','')).strip(),'Unexpected patient evidence')
        # V2 computed hash on the decoded ndarray; dtype is not guaranteed by header alone.
        fields=dict(samples_per_pixel=1,number_of_frames=1,bits_allocated=16,bits_stored=int(ds.BitsStored),pixel_representation=0,photometric_interpretation=photo,transfer_syntax_uid=syntax,decoded_dtype=None)
        result.append(make_row(c,asset=asset,annotations=groups[sid],secret=secret,metadata=fields))
    require(classes==Counter({0:10,1:61,2:60}),'Approved scientific counts changed')
    require(all(r['harmonized_label'] is None and 'rights_not_established' in r['exclusion_reason'] for r in result),'Unsafe stage')
    report=dict(status='vinbigdata_scientific_schema_stage_complete',plan_target='A',real_data_admitted=False,training_ready=False,external_evaluation=False,inventory=len(result),scientific_candidates=sum(classes.values()),scientific_classes=dict(classes),operational_eligible=0,patient_independence_verified=False,evaluation_unit='image',profile=PROFILE,source_release=release,input_sha256=EXPECTED,annotation_sha256=ann_hash,pending=['actual acquisition dates and canonical access registry','external Gold and reader gate integration','CheXpert training/preprocessing rights and Silver','RSNA final rights','multisource duplicate review and isolation'])
    out.parent.mkdir(parents=True,exist_ok=True); tmp=Path(tempfile.mkdtemp(prefix='.vinbig-stage-',dir=out.parent))
    try:
        report['bronze_sha256']=write_table(tmp/'bronze_stage.parquet',[{k:r[k] for k in schemas()['bronze_stage'].names} for r in result],'bronze_stage')
        report['silver_sha256']=write_table(tmp/'silver_stage.parquet',result,'silver_stage')
        now=datetime.now(timezone.utc)
        prefix=out.relative_to(root).as_posix()
        policy=result[0]['usage_policy']
        record=dict(access_ref=asset['access_ref'],source='vinbigdata',source_release=release,member_ref='M1-local-owner',environment_ref='academic-local-private-external-stage-only',access_status='approved',access_verification_status='verified',access_verified_at=now,access_verification_ref=prefix+'/receipt.json',license_ref=LICENSE,usage_policy=policy,usage_evidence=[dict(usage=u,evidence_ref=prefix+'/local_review.json' if policy[u]=='allowed' else None,conditions='User declaration of authorized local academic access; file and annotation hashes checked; staging only; no sharing or reidentification' if policy[u]=='allowed' else 'Not granted by this staging review',conditions_status='satisfied' if policy[u]=='allowed' else 'pending') for u in USAGES],official_url=RULES_URL,proof_ref=prefix+'/local_review.json',reviewed_at=now,expires_at=None,supersedes_access_ref=None)
        report['stage_access_register_sha256']=write_table(tmp/'stage_access_register.parquet',[record],'access')
        review=dict(source=SOURCE_URL,terms=RULES_URL,approval='User approved V2 protocol and 131 candidates on 2026-12-06; CLI confirms local authorized access',projection='PA documented at source level; individual unknown',patient_grouping='unknown; no claimed independence',evaluation_unit='image',population='adult verified only',pixel_profile=PROFILE,access_ref=asset['access_ref'],acquired_at=None,scope='Local staging only; no final evaluation approval',canonical_registry_unchanged=True,verification_scope='Actual local file readability and hash checks; no independent verification of provider account')
        for name,obj in [('receipt.json',report),('local_review.json',review)]:
            (tmp/name).write_text(json.dumps(obj,indent=2),encoding='utf-8')
        require(not out.exists(),'Output exists'); tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return report

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); ap.add_argument('--confirm-vinbigdata-private-local',action='store_true'); a=ap.parse_args()
    try: print(json.dumps(run(a.data_root,a.confirm_vinbigdata_private_local),indent=2))
    except Exception as e: print('VinBigData stage stopped:',type(e).__name__,file=sys.stderr); sys.exit(1)
