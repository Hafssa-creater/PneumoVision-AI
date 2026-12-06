"""Scientific RSNA Silver review only. No pixel reads, training or Gold admission."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
EXPECTED = '4bd574fd7541fe067408f595856f25716aec768d1ceefa0c63db451c1bfe0c4c'
STAGE = 'metadata/audits/l07/local_rsna_candidate/rsna-candidate-v3'
SYMBOLS = ('no_annotated_abnormality','target_lung_opacity','other_annotated_abnormalities')
AGE_SOURCE = 'https://f10409.github.io/RadHarmony/reference/datasets/cxr-labels/chestxray14.html'
AGE_STUDY = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12716848/'

def need(condition, message):
    if not condition:
        raise ValueError(message)

def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def scientific_age(value, comparison):
    try:
        age = float(value)
    except (TypeError, ValueError):
        return 'unknown'
    if not math.isfinite(age) or not age.is_integer() or not 0 <= age <= 120:
        return 'unknown'
    if comparison not in ('equal_numeric', 'different_same_population'):
        return 'unknown'
    return 'adult' if age >= 18 else 'non_adult'

def review_row(row, w, meta, original_reasons):
    need(row['harmonized_label'] is None, 'Unexpected operational label')
    need(row['patient_group_id'] == w['patient_group_candidate'], 'Patient group changed')
    need(row['source_sha256'] == w['source_sha256'] and row['pixel_hash'] == w['pixel_hash'], 'Identity changed')
    need(row['harmonized_label_candidate'] == w['candidate_symbol'], 'Candidate changed')
    age = scientific_age(meta['nih_age'], w.get('age_comparison'))
    need(age == row['candidate_age_status'], 'Age audit differs from prior staging')
    # Remove only blanket staging flags; restore original worklist exclusions.
    reasons = (set(row['exclusion_reason']) - {'mapping_pending', 'age_unknown'}) | set(original_reasons)
    if age != 'adult':
        reasons.add('age_unknown' if age == 'unknown' else 'age_ineligible')
    if row['projection'] not in ('AP','PA'):
        reasons.add('projection_ineligible')
    if not row['patient_group_id'] or row['patient_grouping_confidence'] != 'verified_patient':
        reasons.add('grouping_unresolved')
    symbol = row['harmonized_label_candidate']
    label = None
    if bool(meta['annotation_ok']) and symbol in SYMBOLS and int(meta['candidate_label']) == SYMBOLS.index(symbol):
        label = SYMBOLS.index(symbol)
    else:
        reasons.add('label_conflict')
    if row['quality_status'] != 'pass' and not reasons:
        reasons.add('quality_failure')
    if not row['pixel_hash'] or row['number_of_frames'] != 1 or not row['height'] or not row['width']:
        reasons.add('quality_failure')
    if not row['original_labels'] or not row['label_provenance']:
        reasons.add('label_missing')
    # Separate scientific eligibility from operational rights: never emit a canonical label.
    out = dict(row, age_status=age, scientific_label=label if not reasons else None,
               scientific_exclusion_reason=sorted(reasons), scientific_eligible=not reasons,
               harmonized_label=None, label_status='excluded' if reasons else 'pending',
               exclusion_reason=sorted(reasons | {'rights_not_established'}),
               mapping_version='rsna-scientific-local-v1', stage_profile='rsna_local_scientific_v1',
               silver_revision='rsna-scientific-v1')
    return out

def run(root):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import load_worklist, local, WORKLIST_SHA
    from pneumovision.data.plan_a_enrich import PATHS, reason_flags
    from pneumovision.data.rsna import load_rsna_candidates
    from pneumovision.data.manifest_schema import schemas
    root = Path(root).resolve()
    stage = local(root, STAGE)
    source = stage / 'silver.parquet'
    receipt = json.loads((stage/'receipt.json').read_text(encoding='utf-8-sig'))
    rev = json.loads((stage/'local_review.json').read_text(encoding='utf-8-sig'))
    need(digest(source) == EXPECTED == receipt['silver_sha256'], 'Silver SHA-256 mismatch')
    need(receipt['training_ready'] is False and receipt['real_data_admitted'] is False, 'Unexpected stage')
    need(digest(stage/'stage_access_register.parquet') == receipt['stage_access_register_sha256'], 'Staging registry changed')
    for name in ('classes','targets','nih_mapping','nih_metadata'):
        asset = rev['assets'][name]
        need(asset['path'] == PATHS[name] and digest(local(root, PATHS[name])) == asset['sha256'], 'Source metadata changed: '+name)
    need(rev['worklist_sha256'] == WORKLIST_SHA, 'Worklist reference changed')
    work = {r['image_id']:r for r in load_worklist(local(root,'tmp/l07_private_worklist/worklist_v2.jsonl')) if r['source']=='rsna'}
    table = pq.read_table(source)
    need(table.schema.equals(schemas()['silver_stage'], check_metadata=False), 'Unexpected Silver schema')
    rows = table.to_pylist()
    need(len(rows)==26684 and len(work)==26684 and {r['image_id'] for r in rows}==set(work), 'Inventory mismatch')
    # This function lists DICOM filenames only; it reads CSV/JSON metadata, not image contents.
    meta = {m['key']:m for m in load_rsna_candidates(root).to_dict('records')}
    need(len(meta)==26684, 'Metadata inventory mismatch')
    reviewed=[]
    for row in rows:
        w=work[row['image_id']]
        need(row['source']=='rsna' and row['image_path']==w['image_path_private'], 'Source mismatch')
        need(row['usage_policy']['training']!='allowed' and row['usage_policy']['evaluation']!='allowed', 'Unexpected rights profile')
        reviewed.append(review_row(row,w,meta[Path(row['image_path']).stem],reason_flags(w)))
    eligible=[r for r in reviewed if r['scientific_eligible']]
    need(bool(eligible) and {r['scientific_label'] for r in eligible}=={0,1,2}, 'Scientific class coverage incomplete')
    for key in ('source_sha256','pixel_hash','duplicate_cluster_id'):
        vals=[r[key] for r in eligible if r[key]]
        need(len(vals)==len(set(vals)), 'Duplicate eligible identity: '+key)
    schema=schemas()['silver_stage'].append(pa.field('scientific_label',pa.int32())).append(pa.field('scientific_exclusion_reason',pa.list_(pa.string()),nullable=False)).append(pa.field('scientific_eligible',pa.bool_(),nullable=False))
    output=stage.parent/'rsna-scientific-v1'
    need(not output.exists(), 'Output exists; no overwrite')
    tmp=Path(tempfile.mkdtemp(prefix='.scientific-',dir=stage.parent))
    try:
        result=pa.Table.from_pylist(reviewed,schema=schema)
        p=tmp/'silver_scientific.parquet'
        pq.write_table(result,p,use_compliant_nested_type=False)
        back=pq.read_table(p)
        need(back.schema.equals(result.schema,check_metadata=False) and back.equals(result),'Parquet roundtrip mismatch')
        report=dict(status='rsna_scientific_review_complete_not_admitted',plan_target='A',real_data_admitted=False,training_ready=False,external_evaluation=False,inventory=len(reviewed),scientifically_eligible=len(eligible),scientifically_excluded=len(reviewed)-len(eligible),training_eligible=0,age_status=dict(Counter(r['age_status'] for r in reviewed)),scientific_classes=dict(Counter(r['scientific_label'] for r in eligible)),scientific_exclusion_reasons=dict(Counter(x for r in reviewed for x in r['scientific_exclusion_reason'])),eligible_patient_groups=len({r['patient_group_id'] for r in eligible}),input_silver_sha256=EXPECTED,output_sha256=digest(p),age_basis='NIH Patient Age interpreted in years; existing numeric DICOM comparison used only as a consistency filter, not proof of bare DICOM units',age_sources=[AGE_SOURCE,AGE_STUDY],pending=['final training/evaluation rights','canonical acquisition timestamps','CheXpert','VinBigData','Gold and test isolation'])
        (tmp/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        need(not output.exists(),'Output exists')
        tmp.rename(output)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    args=parser.parse_args()
    try:
        print(json.dumps(run(args.data_root),indent=2))
    except Exception as exc:
        print('Scientific review stopped:',type(exc).__name__,file=sys.stderr)
        if isinstance(exc,ValueError) and str(exc).startswith(('Silver SHA','Source metadata changed','Age audit differs','Output exists','Duplicate eligible','Scientific class coverage','Unexpected Silver','Inventory mismatch')):
            print(str(exc),file=sys.stderr)
        sys.exit(1)
