"""Real RSNA-only local Bronze/Silver candidates. Never enables training or Gold."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from pneumovision.data.plan_a_builder import (BASE_USES, Rights, WORKLIST_SHA,
    load_worklist, local, reconcile, require, validate_silver, write_table)
from pneumovision.data.plan_a_enrich import PATHS, asset, rsna_rows
from pneumovision.data.plan_a_authority import current_account, read_json, utc
from pneumovision.data.manifest_schema import USAGES, schemas
from pneumovision.data.release_io import sha256_file
from pneumovision.data.plan_a_release import token

PROFILE = 'rsna_local_candidate_v3'
RSNA_URL = 'https://www.rsna.org/artificial-intelligence/ai-image-challenge/RSNA-Pneumonia-Detection-Challenge-2018'
NIH_URL = 'https://nihcc.app.box.com/v/ChestXray-NIHCC'
KAGGLE_URL = 'https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/rules'
LICENSE = 'RSNA-STR Terms of Use and Attribution (NIH and RSNA); local academic staging review 2026-12-06'
STAGE_USES = set(BASE_USES) | {'acquisition'}
ASSETS = ('classes', 'targets', 'nih_mapping', 'nih_metadata', 'rsna_pixels')
# "rsna" is the scope of this assembly, not a claim that NIH authored RSNA files.
RELEASES = {'classes':'stage_2', 'targets':'stage_2', 'rsna_pixels':'stage_2',
            'nih_mapping':'rsna_nih_mapping_2018', 'nih_metadata':'nih_metadata_v2020'}
MEMBER = 'M1-local-owner'
ENV = 'academic-local-private-rsna-stage-only'

def create_records(now, revision, review_ref, access_check_ref):
    rows = []
    for release in sorted(set(RELEASES.values())):
        ref = revision + '-' + release
        policy = {u: 'allowed' if u in STAGE_USES else 'unknown' for u in USAGES}
        rows.append(dict(access_ref=ref, source='rsna', source_release=release,
            member_ref=MEMBER, environment_ref=ENV, access_status='approved',
            access_verification_status='verified', access_verified_at=now,
            access_verification_ref=access_check_ref, license_ref=LICENSE,
            usage_policy=policy, usage_evidence=[dict(usage=u,
                evidence_ref=review_ref if u in STAGE_USES else None,
                conditions=('Personal authorized local research; no re-identification, no sharing; attribution retained; no training or evaluation under this staging approval.' if u in STAGE_USES else 'Not reviewed for this staging profile.'),
                conditions_status='satisfied' if u in STAGE_USES else 'pending') for u in USAGES],
            official_url=NIH_URL if release=='nih_metadata_v2020' else (KAGGLE_URL if release=='stage_2' else RSNA_URL),
            proof_ref=review_ref, reviewed_at=now, expires_at=None, supersedes_access_ref=None))
    return rows

def demote(rows):
    """Make the intermediate output impossible to mistake for training-ready Silver."""
    for row in rows:
        row['candidate_age_status'] = row['age_status']
        row['age_status'] = 'unknown'  # unit / scientific review not established
        row['harmonized_label'] = None
        row['label_status'] = 'pending' if not row['exclusion_reason'] else 'excluded'
        row['exclusion_reason'] = sorted(set(row['exclusion_reason']) | {'mapping_pending','age_unknown'})
        # Existing pixel QC is preserved, but not claimed to imply eligibility.
    return rows

def write_json(path, obj):
    with path.open('x', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=lambda o: o.isoformat())
        f.write('\n')

def build(root, *, confirmed, acquired_at=None, revision='rsna-candidate-v3'):
    require(confirmed, 'Local private authorized staging must be confirmed')
    root = Path(root).resolve()
    revision = token(revision)
    now = datetime.now(timezone.utc)
    if acquired_at is not None:
        require(utc(acquired_at) <= now, 'Acquisition date in future')
    out = local(root, 'metadata/audits/l07/local_rsna_candidate/'+revision)
    require(not out.exists(), 'Stage already exists: no overwrite')
    print('RSNA: verification des entrees privees et des droits locaux.',flush=True)
    require(shutil.disk_usage(root).free >= 256*1024*1024, 'Insufficient space for staging')
    # Only the original continuity inputs; never open external or CheXpert images.
    inputs = local(root, 'metadata/audits/l07/local_inputs')
    pending = read_json((inputs/'local_rsna_review.pending.json').read_bytes())
    require(Path(pending['data_root']).resolve() == root, 'Review root mismatch')
    w = local(root,'tmp/l07_private_worklist/worklist_v2.jsonl')
    k = local(root,'tmp/l07_private_worklist/private_hmac.key')
    require(sha256_file(w)==WORKLIST_SHA==pending['worklist_sha256'], 'Worklist integrity changed')
    require(sha256_file(k)==pending['private_hmac_sha256'], 'Private key integrity changed')
    secret = k.read_bytes(); require(len(secret)>=32,'Invalid private HMAC key')
    # Explicit private local proof references, created below in the actual output.
    prefix = out.relative_to(root).as_posix()
    proof_ref = prefix+'/local_review.json'
    verification_ref = prefix+'/receipt.json'
    assets = {}
    for name in ASSETS:
        if name == 'rsna_pixels':
            path = 'bronze/rsna/stage_2/stage_2_train_images'
            p = local(root,path); require(p.is_dir(),'Missing RSNA image directory')
            h = None  # every image checked individually, not a fabricated folder hash
        else:
            path = PATHS[name]; p = local(root,path)
            require(p.is_file(),'Missing RSNA/NIH dependency: '+name)
            h = sha256_file(p)
            require(h == pending['assets'][name]['sha256'], 'Dependency changed: '+name)
        release = RELEASES[name]
        assets[name] = dict(source='rsna',source_release=release,
            access_ref=revision+'-'+release,license_ref=LICENSE,
            source_ref=NIH_URL if name=='nih_metadata' else (KAGGLE_URL if release=='stage_2' else RSNA_URL),
            acquired_at=acquired_at if name=='rsna_pixels' else None,
            path=path,sha256=h,annotation_release=release)
    worklist = [r for r in load_worklist(w) if r['source']=='rsna']
    require(len(worklist)==26684,'Unexpected RSNA inventory')
    # Local access check: actual readability of each source file is verified below.
    # Record is private and only published if the entire build succeeds.
    records = create_records(now,revision,proof_ref,verification_ref)
    rights = Rights(records,MEMBER,ENV)
    review = dict(assets=assets,silver_revision=revision,mapping_version='rsna-candidate-v1',
                  scientific_review_ref=proof_ref)
    checked = {n:asset(root,review,rights,n,PATHS.get(n),stage_only=True) for n in ASSETS}
    print('RSNA: construction reelle des candidats Bronze/Silver (26684 occurrences).',flush=True)
    rows = []
    for row in rsna_rows(root,worklist,review,rights,secret,{},checked,stage_only=True):
        row.update(stage_profile=PROFILE,candidate_age_status=row['age_status'])
        rows.append(row)
        if len(rows)%2000==0: print(f'RSNA: {len(rows)}/{len(worklist)}',flush=True)
    print('RSNA: reconciliation et validation des lignes.',flush=True)
    reconcile(worklist,rows)
    validate_silver(rows,rights,root,sources={'rsna'},mapping_version=review['mapping_version'],verify_files=True,stage_only=True)
    require(all(r['image_path'].startswith('bronze/rsna/stage_2/stage_2_train_images/') for r in rows),'Unexpected image path')
    candidates = [r for r in rows if not r['exclusion_reason']]
    classes = dict(Counter(r['harmonized_label_candidate'] for r in candidates))
    counts = dict(inventory=len(rows), candidates=len(candidates), excluded_by_technical_rules=len(rows)-len(candidates), training_eligible=0)
    reasons = dict(Counter(reason for r in rows for reason in r['exclusion_reason']))
    demote(rows)
    validate_silver(rows,rights,root,sources={'rsna'},mapping_version=review['mapping_version'],verify_files=False,stage_only=True)
    print('RSNA: ecriture des manifestes Parquet candidats.',flush=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix='.rsna-candidate-',dir=out.parent))
    try:
        bh = write_table(tmp/'bronze.parquet',[{n:r[n] for n in schemas()['bronze_stage'].names} for r in rows],'bronze_stage')
        sh = write_table(tmp/'silver.parquet',rows,'silver_stage')
        rh = write_table(tmp/'stage_access_register.parquet',records,'access')
        write_json(tmp/'local_review.json',dict(profile=PROFILE,account=current_account(),reviewed_at=now,
            attestation='User confirmed authorized acquisition of RSNA/NIH and AV_DATA_LOCAL_STAGE_02 on 2026-12-06; command confirms private local scope and provenance/terms still applicable.',
            rights_basis=[RSNA_URL,KAGGLE_URL,NIH_URL,LICENSE],
            conditions='Local personal academic research; no reidentification, redistribution, cloud, training or evaluation under this stage; retain NIH/RSNA attribution.',
            evidence_scope='Source terms reviewed and user declaration; local access checked by actual successful read/hash, not independent provider-account verification.',
            assets=assets,worklist_sha256=WORKLIST_SHA,
            unknown_acquisition_dates='null; no invented date',scientific_review='candidate mapping and age unit remain pending; no operational labels',
            canonical_registry_unchanged=True))
        receipt = dict(status='rsna_real_candidate_stage_complete',plan_target='A',profile=PROFILE,
            real_data_processed=True,real_data_admitted=False,training_ready=False,external_evaluation=False,
            counts=counts,candidate_classes=classes,technical_exclusion_reasons=reasons,
            bronze_sha256=bh,silver_sha256=sh,stage_access_register_sha256=rh,
            pending=['actual acquisition timestamps if unknown','scientific mapping and age unit approval','final rights for training/evaluation','CheXpert','VinBigData','Gold and test isolation'])
        write_json(tmp/'receipt.json',receipt)
        require(sum(p.stat().st_size for p in tmp.iterdir() if p.is_file()) <= 3_000_000_000, 'Staging output exceeds metadata budget')
        require(not out.exists(),'Stage already exists')
        tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return receipt

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--confirm-private-local',action='store_true',help='Confirm previously authorized RSNA/NIH sources and terms still apply; private local non-synced data; no reidentification/sharing.')
    ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    ap.add_argument('--revision',default='rsna-candidate-v3')
    ap.add_argument('--acquired-at',help='Optional actual UTC timestamp for the RSNA image lot only; omit if unknown.')
    a = ap.parse_args()
    try:
        print(json.dumps(build(a.data_root,confirmed=a.confirm_private_local,acquired_at=a.acquired_at,revision=a.revision),indent=2))
    except Exception as exc:
        # Never print source identifiers, paths, raw labels or private data.
        print('RSNA candidate stage stopped:',type(exc).__name__,file=sys.stderr)
        return 1
    return 0

if __name__=='__main__': sys.exit(main())
