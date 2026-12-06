"""Plan A private assembly. No automatic approval; reviewed canonical inputs required."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
import hashlib, json, re, os, tempfile
from .build_worklist import safe_path, opaque
from .manifest_schema import schemas, USAGES
from .release_io import checked_table, sha256_file
from .l07_preview import SYMBOLS, RATIOS
from .final_allocation import allocate_internal
from .external_protocol import PATIENT_POLICY, IMAGE_POLICY, usable_population

WORKLIST_SHA = 'e7813c7a10708ee174b33215bebe98df7279f1adabd6554776202f09586fd63d'
SOURCES = {'rsna','chexpert'}
REASONS = set('rights_not_established format_unsupported decode_error invalid_dimensions multiframe_unsupported projection_ineligible age_ineligible age_unknown quality_failure label_missing label_uncertain label_conflict label_non_comparable mapping_pending duplicate_unresolved duplicate_redundant grouping_unresolved source_partition_ineligible budget_selection other_documented'.split())

def require(ok, msg):
    if not ok: raise ValueError(msg)

def digest(value):
    return isinstance(value,str) and re.fullmatch(r'[0-9a-f]{64}',value) is not None

def local(root, relative):
    require(isinstance(relative,str) and bool(relative) and not any(c in relative for c in '\\:\x00') and not any(ord(c)<32 for c in relative), 'Invalid relative path')
    require(all(p not in ('','.','..') for p in relative.split('/')), 'Invalid path segment')
    return safe_path(root, Path(root)/PurePosixPath(relative))

def load_worklist(path, expected=WORKLIST_SHA):
    require(sha256_file(path)==expected,'Worklist digest mismatch')
    rows=[json.loads(s) for s in Path(path).read_text(encoding='utf-8-sig').splitlines() if s.strip()]
    require(Counter(r['source'] for r in rows)=={'rsna':26684,'chexpert':1803},'Unexpected source inventory')
    require(len({r['image_id'] for r in rows})==len(rows),'Duplicate worklist ID')
    require(all(r['harmonized_label'] is None for r in rows),'Worklist already promoted')
    require(Counter(r['source'] for r in rows if not r['reasons'] and r['candidate_symbol'] in SYMBOLS)=={'rsna':25362,'chexpert':182},'Unexpected candidate counts')
    return rows

class Rights:
    """Validate a local, reviewed registry; authenticating it is a separate human/authority gate."""
    def __init__(self, rows, member, environment):
        self.rows={r['access_ref']:r for r in rows}; self.member=member; self.environment=environment
        require(len(self.rows)==len(rows),'Duplicate access_ref')
        self.superseded={r['supersedes_access_ref'] for r in rows if r['supersedes_access_ref']}
        for r in rows:
            prev=r['supersedes_access_ref']
            if prev:
                require(prev in self.rows and all(r[k]==self.rows[prev][k] for k in ('source','source_release','member_ref','environment_ref')) and r['reviewed_at']>self.rows[prev]['reviewed_at'],'Invalid rights history')
    def check(self, obj, uses):
        ref=obj['access_ref']; r=self.rows.get(ref); now=datetime.now(timezone.utc)
        require(r is not None and ref not in self.superseded,'Missing or superseded rights')
        require(all(r[k]==obj[k] for k in ('source','source_release','license_ref')) and r['member_ref']==self.member and r['environment_ref']==self.environment,'Rights scope mismatch')
        require(r['access_status']=='approved' and r['access_verification_status']=='verified' and r['proof_ref'] and r['access_verification_ref'] and r['access_verified_at'] and r['access_verified_at']<=now and r['reviewed_at']<=now and (r['expires_at'] is None or r['expires_at']>now),'Rights not current')
        require(set(r['usage_policy'])==set(USAGES) and [e['usage'] for e in r['usage_evidence']]==USAGES,'Incomplete rights evidence')
        evidence={e['usage']:e for e in r['usage_evidence']}
        for u in uses:
            require(r['usage_policy'][u]=='allowed' and evidence[u]['evidence_ref'] and evidence[u]['conditions_status']=='satisfied','Usage not authorized: '+u)
        if 'usage_policy' in obj: require(obj['usage_policy']==r['usage_policy'],'Rights snapshot differs')
        return r

BASE_USES=('local_research','retention','derived_data')

def verify_object(root,r):
    p=local(root,r['image_path'])
    require(p.is_file() and p.stat().st_size==r['file_size_bytes'] and digest(r['source_sha256']) and sha256_file(p)==r['source_sha256'],'Original identity mismatch')


def validate_silver(rows, rights, root, *, sources, mapping_version, verify_files=True, external=False, external_policy=PATIENT_POLICY):
    require(external_policy==PATIENT_POLICY or (external is True and external_policy==IMAGE_POLICY and set(sources)=={'vinbigdata'}),'External exception limited to VinBigData')
    require(bool(rows) and {r['source'] for r in rows}==set(sources),'Unexpected Silver sources')
    require(len({r['silver_revision'] for r in rows})==1,'Mixed Silver revisions')
    checked_table(rows,'silver')
    annotation_hashes={}
    for r in rows:
        reasons=r['exclusion_reason']; require(reasons==sorted(set(reasons)) and set(reasons)<=REASONS,'Invalid exclusion codes')
        uses=BASE_USES+(() if reasons else (('evaluation',) if external else ('training','evaluation')))
        rights.check(r,uses)
        require(r['source_format'] in ('dicom','png','jpeg','unknown') and r['projection'] in ('AP','PA','other','unknown') and r['age_status'] in ('adult','non_adult','unknown'),'Invalid manifest enum')
        require(r['patient_grouping_confidence'] in ('verified_patient','study_only','image_only','unknown') and bool(r['patient_group_id'])==(r['patient_grouping_confidence']=='verified_patient'),'Inconsistent patient group')
        if verify_files: verify_object(root,r)
        if r['label_status']!='confirmed': require(r['harmonized_label'] is None,'Unconfirmed numeric label')
        require(r['quality_status'] in ('pending','pass','fail','review') and r['label_status'] in ('confirmed','uncertain','conflict','excluded','pending','unknown','non_comparable'),'Invalid status')
        prov=r['label_provenance'] or []; refs={p['annotation_ref']:p for p in prov}
        require(len(refs)==len(prov),'Duplicate annotation provenance')
        for p in prov:
            rights.check(p,uses)
            if p['annotation_path'] and verify_files:
                name=p['annotation_path']
                if name not in annotation_hashes: annotation_hashes[name]=sha256_file(local(root,name))
                require(digest(p['annotation_sha256']) and annotation_hashes[name]==p['annotation_sha256'],'Annotation integrity failure')
        for label in r['original_labels'] or []:
            require(label['annotation_ref'] in refs and label['state'] in ('positive','negative','uncertain','not_mentioned','categorical','unknown'),'Invalid or orphan label')
            bi=label['box_index']
            if bi is not None:
                require(r['boxes'] is not None and 0<=bi<len(r['boxes']) and r['boxes'][bi]['annotation_ref']==label['annotation_ref'],'Invalid box link')
        for box in r['boxes'] or []:
            require(box['annotation_ref'] in refs and r['width'] and r['height'] and 0<=box['x_min']<box['x_max']<=r['width'] and 0<=box['y_min']<box['y_max']<=r['height'],'Invalid box geometry')
        if not reasons:
            require(r['source_format']!='unknown' and r['quality_status']=='pass' and r['label_status']=='confirmed' and type(r['harmonized_label']) is int and 0<=r['harmonized_label']<3 and r['mapping_version']==mapping_version and r['age_status']=='adult' and usable_population(r,external_policy) and r['height']>0 and r['width']>0 and r['number_of_frames']==1 and digest(r['pixel_hash']) and r['original_labels'] and prov,'Ineligible usable row')
    return rows


def reconcile(worklist, reviewed):
    """All acquired occurrences must have reviewed rows; never promote candidates automatically."""
    by_id={r['image_id']:r for r in reviewed}
    require(len(by_id)==len(reviewed) and set(by_id)=={r['image_id'] for r in worklist},'Incomplete reviewed inventory')
    for w in worklist:
        r=by_id[w['image_id']]
        require(r['source']==w['source'] and r['source_sha256']==w['source_sha256'],'Worklist identity changed')
        if w['reasons']: require(bool(r['exclusion_reason']),'Candidate exclusion removed without revised worklist')
        if not r['exclusion_reason']:
            require(r['patient_group_id']==w['patient_group_candidate'] and r['pixel_hash']==w['pixel_hash'] and r['height']==w['height'] and r['width']==w['width'] and r['harmonized_label']==SYMBOLS.index(w['candidate_symbol']),'Candidate evidence changed')
        if w['duplicate_cluster_id']: require(r['duplicate_cluster_id']==w['duplicate_cluster_id'],'Duplicate link lost')
    return reviewed


def write_table(path, rows, kind):
    import pyarrow.parquet as pq
    path=Path(path); require(not path.exists(),'Refuse overwrite')
    table=checked_table(rows,kind); path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(dir=path.parent,suffix='.tmp'); os.close(fd)
    try:
        pq.write_table(table,name,use_compliant_nested_type=False); back=pq.read_table(name)
        require(back.schema.equals(table.schema,check_metadata=False) and back.equals(table),'Parquet roundtrip mismatch')
        # Exclusive publication (same filesystem); no replace of existing file.
        os.link(name,path)
    finally: Path(name).unlink(missing_ok=True)
    return sha256_file(path)


def allocate_plan_a(internal,external,*,mapping_version,split_version,preprocess_version,release_id,ratio_tolerance):
    require({r['source'] for r in internal}==SOURCES and bool(external),'Plan A needs both sources and independent external')
    require(0<=ratio_tolerance<=.15,'Invalid approved ratio tolerance')
    # Refuse any exact, decoded or reviewed cross-source cluster overlap, even if excluded.
    for k in ('image_id','source_sha256','pixel_hash','duplicate_cluster_id','patient_group_id','study_id'):
        a={r[k] for r in internal if r.get(k)}; b={r[k] for r in external if r.get(k)}
        require(not a&b,'Internal/external identity overlap: '+k)
    gold=allocate_internal(internal,sources=SOURCES,mapping_version=mapping_version,split_version=split_version,preprocess_version=preprocess_version,release_id=release_id)
    usable=[r for r in gold if r['split']!='excluded']; counts=Counter(r['split'] for r in usable)
    for s,ratio in RATIOS.items():
        require(abs(counts[s]/len(usable)-ratio)<=ratio_tolerance,'Split ratio outside approved tolerance')
        require({r['source'] for r in usable if r['split']==s}==SOURCES,'Missing development source in split')
    ext=[dict(r,dataset_release_id=release_id,split='excluded' if r['exclusion_reason'] else 'test_external',split_version=split_version,preprocess_version=preprocess_version,external_test_locked=True) for r in external]
    require({r['harmonized_label'] for r in ext if r['split']=='test_external'}=={0,1,2},'External class coverage incomplete')
    for k in ('source_sha256','pixel_hash','duplicate_cluster_id'):
        vals=[r[k] for r in ext if r['split']=='test_external' and r.get(k)]
        require(len(vals)==len(set(vals)),'External duplicate representatives')
    return gold,ext
