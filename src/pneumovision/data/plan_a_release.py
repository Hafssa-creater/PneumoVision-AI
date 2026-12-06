"""Private L07 release assembly and publication, separate from train/val consumption."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,tempfile
from collections import Counter
from .plan_a_builder import require,local,validate_silver,allocate_plan_a,write_table,Rights,SOURCES,BASE_USES
from .plan_a_authority import canonical,read_json,current_account
from .manifest_schema import schemas
from .release_io import sha256_file,checked_table
from .real_dataset import VIEW_COLUMNS,SUPPORTED_RECIPE,validate_view_rows,RealViewDataset,make_real_loader
from .l07_preview import SYMBOLS,RATIOS
from .external_protocol import protocol, PATIENT_POLICY, IMAGE_POLICY

CONFIG_NAMES=('data','labels','preprocess','evaluation')

def timestamp(): return datetime.now(timezone.utc).isoformat().replace('+00:00','Z')

def token(value):
    require(isinstance(value,str) and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,95}',value) is not None,'Invalid revision identifier')
    return value

def write_json(p,obj):
    with Path(p).open('xb') as f: f.write(canonical(obj)+b'\n')

def read_table(p,kind):
    import pyarrow.parquet as pq
    table=pq.read_table(p)
    require(table.schema.equals(schemas()[kind],check_metadata=False),'Unexpected '+kind+' schema')
    rows=table.to_pylist(); checked_table(rows,kind); return rows

def read_configs(config_dir,review):
    import yaml
    paths={n:Path(config_dir)/(n+'.yaml') for n in CONFIG_NAMES}
    hashes={n:sha256_file(p) for n,p in paths.items()}
    require(hashes==review['config_sha256'],'Config hashes differ from signed review')
    d,l,p,e=[yaml.safe_load(paths[n].read_text(encoding='utf-8-sig')) for n in CONFIG_NAMES]
    require(all(c.get('data_contract_version')=='1.1' for c in (d,l,p,e)),'Wrong Data contract')
    require(d.get('plan')=='A' and d.get('mode')=='real' and d.get('real_execution_enabled') is True,'Plan A not explicitly enabled')
    require(d['split']['approval']=='approved' and d['split']['seed']==42 and d['split']['candidate_ratios']==RATIOS and d['split']['group_by_patient'] is True and d['split']['group_known_studies_and_duplicates'] is True and d['split']['external_locked'] is True and d['split']['training_allowed_splits']==['train','val'],'Unsupported split protocol')
    require(l.get('approval')=='approved' and l.get('approval_ref') and l.get('class_order')==list(SYMBOLS) and l.get('mapping_version')==review['mapping_version'],'Unapproved mapping')
    require(p.get('approval')=='approved' and p.get('approval_ref') and p.get('real_recipe')==SUPPORTED_RECIPE,'Unapproved or unsupported internal preprocessing')
    require(e.get('approval')=='approved' and e.get('approval_ref') and e.get('external_source')=='vinbigdata' and e.get('external_avenant_ref') and e.get('test_selection_locked') is True and e.get('evaluation_after_model_freeze') is True,'External protocol missing')
    require(d['sources']['chestdr']['admission_status']=='excluded','ChestDR must stay excluded')
    require(d['split'].get('ratio_tolerance')==review['ratio_tolerance'] and type(review['ratio_tolerance']) in (int,float) and 0<=review['ratio_tolerance']<=.15,'Missing approved ratio tolerance')
    require(l['sources']['rsna'].get('approved_rule_id')=='rsna_challenge_class_target_v1' and l['sources']['chexpert'].get('approved_rule_id')=='chexpert_candidate_ignore_support_devices_v1','Mapping implementation not explicitly approved')
    require(e.get('evaluation_version'),'External evaluation version missing')
    protocol(e)
    for src in SOURCES|{'vinbigdata'}:
        a=d['sources'][src]; b=l['sources'][src]
        require(a['admission_status']=='approved' and a.get('source_release') and a.get('access_ref') and b.get('approval')=='approved' and b.get('evidence_ref') and b.get('source_release')==a['source_release'],'Source admission not recorded')
    require(d['sources']['vinbigdata'].get('contract_source_approval') is True and e['external_avenant_ref']==review.get('external_avenant_ref'),'External amendment not approved')
    for field,value in [('split_version',d['split']['version']),('preprocess_version',p['preprocess_version'])]:
        require(review[field]==value,'Version mismatch')
    require(all(token(review[k]) for k in ('silver_revision','dataset_release_id','mapping_version','split_version','preprocess_version')),'Missing identifiers')
    require(isinstance(review['audit_refs'],list) and review['audit_refs'] and all(isinstance(x,str) and x.strip() for x in review['audit_refs']),'Missing audit references')
    return d,l,p,e,paths,hashes

def require_scope(review,root):
    require(review.get('account','').casefold()==current_account() and review.get('environment_ref') and review.get('member_ref'),'Approval not scoped to current account/environment')
    require(Path(review['data_root']).resolve()==Path(root).resolve(),'Approval scoped to another private root')
    require(set(review.get('approved_by',[]))>={'M1','M2','M3','evaluator'},'Required team reviews missing')

def check_commit(repo,review):
    commit=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
    require(re.fullmatch('[0-9a-f]{40,64}',commit) and commit==review['code_commit'],'Code commit differs from signed review')
    # Untracked or modified source/config/script files invalidate the reviewed commit.
    changes=subprocess.check_output(['git','-C',str(repo),'status','--porcelain','--','src','scripts','configs'],text=True)
    require(not changes.strip(),'Commit reviewed code and configs first')
    return commit

def registry(root,review):
    p=local(root,'metadata/access_register.parquet')
    require(sha256_file(p)==review['access_register_sha256'],'Rights registry differs from signed review')
    return Rights(read_table(p,'access'),review['member_ref'],review['environment_ref'])

def verify_sources(rows,configs):
    for row in rows:
        c=configs['sources'][row['source']]
        require(row['source_release']==c['source_release'],'Source release mismatch')
        require(row['image_path'].startswith('bronze/'+row['source']+'/'+row['source_release']+'/'),'Original outside canonical source/release Bronze path')
        # Multiple approved batches/rights records are allowed; registry checks each independently.
        require(c.get('access_ref'),'Missing approved source review')

def prepare_release(root, internal, external, review, configs, hashes, rights, *, external_policy=PATIENT_POLICY):
    """Create candidate Gold in an isolated private directory, never frozen by this step."""
    root=Path(root).resolve(); rid=token(review['dataset_release_id']); rev=token(review['silver_revision'])
    validate_silver(internal,rights,root,sources=SOURCES,mapping_version=review['mapping_version'],verify_files=True)
    validate_silver(external,rights,root,sources={'vinbigdata'},mapping_version=review['mapping_version'],verify_files=True,external=True,external_policy=external_policy)
    require(len(external)==300,'Reviewed external selection differs from 300 candidates')
    require({r['silver_revision'] for r in internal+external}=={rev},'Silver revision mismatch')
    verify_sources(internal+external,configs)
    normalized_ref=None
    if external_policy==IMAGE_POLICY:
        from .normalized_review import compare_admitted
        normalized_ref=compare_admitted(root,internal+external,rights)
    kwargs=dict(mapping_version=review['mapping_version'],split_version=review['split_version'],preprocess_version=review['preprocess_version'],release_id=rid,ratio_tolerance=review['ratio_tolerance'])
    gold,ext=allocate_plan_a(internal,external,**kwargs)
    again,_=allocate_plan_a(list(reversed(internal)),external,**kwargs)
    require({r['image_id']:r['split'] for r in gold}=={r['image_id']:r['split'] for r in again},'Non-deterministic allocation')
    # Preserve exact population and group-link constraints in reserved audit.
    for k in ('patient_group_id','study_id','source_sha256','pixel_hash','duplicate_cluster_id'):
        seen={}
        for r in gold+ext:
            if r['split']=='excluded' or not r.get(k): continue
            identity=(r['source'] if k in ('patient_group_id','study_id') else '',r[k])
            require(seen.setdefault(identity,r['split'])==r['split'],'Cross-split identity')
    out=local(root,'metadata/audits/l07/'+rid+'/candidate_gold'); require(not out.exists(),'Candidate already exists')
    canonical_bronze=local(root,'metadata/bronze_inventory.parquet'); canonical_silver=local(root,'silver/manifests/'+rev+'/manifest.parquet')
    require(not canonical_bronze.exists() and not canonical_silver.exists(),'Global inventory/revision already exists; review instead of overwriting')
    canonical_bronze.parent.mkdir(parents=True,exist_ok=True); canonical_silver.parent.mkdir(parents=True,exist_ok=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.candidate-',dir=out.parent))
    published=[]
    try:
        mh=write_table(tmp/'manifest.parquet',gold,'gold'); eh=write_table(tmp/'external_manifest.parquet',ext,'gold')
        write_table(tmp/'global_bronze.parquet',[{k:r[k] for k in schemas()['bronze'].names} for r in internal+external],'bronze')
        write_table(tmp/'global_silver.parquet',internal+external,'silver')
        sources=sorted({(r['source'],r['source_release'],'external' if r['source']=='vinbigdata' else 'development',r['license_ref']) for r in gold+ext})
        require(len({(s[0],s[1]) for s in sources})==len(sources),'Multiple licenses for source/release: review contract')
        meta=dict(data_contract_version='1.1',dataset_release_id=rid,silver_revision=rev,plan='A',status='draft',created_at=timestamp(),frozen_at=None,
            sources=[dict(zip(('source','source_release','role','license_ref'),s)) for s in sources],mapping_version=review['mapping_version'],split_version=review['split_version'],preprocess_version=review['preprocess_version'],mapping_sha256=hashes['labels'],split_config_sha256=hashes['data'],preprocess_sha256=hashes['preprocess'],evaluation_config_sha256=hashes['evaluation'],class_order=list(SYMBOLS),seed=42,manifest_sha256=mh,external_manifest_sha256=eh,external_status='reserved',audit_refs=review['audit_refs']+([normalized_ref] if normalized_ref else []),approved_by=[],code_commit=review['code_commit'])
        write_json(tmp/'release.json',meta)
        for n,dst in (('global_bronze.parquet',canonical_bronze),('global_silver.parquet',canonical_silver)):
            os.link(tmp/n,dst); published.append(dst); (tmp/n).unlink()
        require(not out.exists(),'Candidate already exists'); tmp.rename(out)
    except BaseException:
        for p in published: p.unlink(missing_ok=True)
        raise
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return out

def finalize_release(root,approval,configs,hashes,rights, *, external_policy=PATIENT_POLICY):
    """Only the reserved account may publish, after a separate signed exact-candidate review."""
    root=Path(root).resolve(); rid=token(approval['dataset_release_id'])
    candidate=local(root,'metadata/audits/l07/'+rid+'/candidate_gold')
    expected=approval['candidate_sha256']; require(set(expected)=={'manifest.parquet','external_manifest.parquet','release.json'},'Incomplete candidate fingerprint')
    for n,h in expected.items(): require(sha256_file(candidate/n)==h,'Candidate changed after review')
    meta=read_json((candidate/'release.json').read_bytes())
    require(meta['status']=='draft' and meta['plan']=='A' and meta['dataset_release_id']==rid and meta['code_commit']==approval['code_commit'] and meta['silver_revision']==approval['silver_revision'],'Candidate identity mismatch')
    require(meta['manifest_sha256']==expected['manifest.parquet'] and meta['external_manifest_sha256']==expected['external_manifest.parquet'],'Candidate digest mismatch')
    require(all(meta[k]==hashes[n] for k,n in [('mapping_sha256','labels'),('split_config_sha256','data'),('preprocess_sha256','preprocess'),('evaluation_config_sha256','evaluation')]),'Config snapshot mismatch')
    require(all(approval.get(k) for k in ('acl_review_ref','leakage_review_ref','external_review_ref','independent_release_review_ref')),'Missing final review')
    gold=read_table(candidate/'manifest.parquet','gold'); ext=read_table(candidate/'external_manifest.parquet','gold')
    # Revalidate current rights for every row and its annotation dependencies; not a model evaluation.
    def to_silver(rows): return [{k:r[k] for k in schemas()['silver'].names} for r in rows]
    silver,exsilver=to_silver(gold),to_silver(ext)
    global_silver=read_table(local(root,'silver/manifests/'+meta['silver_revision']+'/manifest.parquet'),'silver')
    require(global_silver==silver+exsilver,'Global Silver differs from candidate')
    global_bronze=read_table(local(root,'metadata/bronze_inventory.parquet'),'bronze')
    require(global_bronze==[{k:r[k] for k in schemas()['bronze'].names} for r in global_silver],'Bronze/Silver mismatch')
    validate_silver(silver,rights,root,sources=SOURCES,mapping_version=meta['mapping_version'],verify_files=True)
    validate_silver(exsilver,rights,root,sources={'vinbigdata'},mapping_version=meta['mapping_version'],verify_files=True,external=True,external_policy=external_policy)
    if external_policy==IMAGE_POLICY:
        count=sum(not r['exclusion_reason'] for r in silver+exsilver)
        prefix='normalized_exact_v1:'+str(count)+':'
        matches=[ref for ref in meta['audit_refs'] if isinstance(ref,str) and ref.startswith('normalized_exact_v1:')]
        require(len(matches)==1 and re.fullmatch(re.escape(prefix)+r'[0-9a-f]{64}',matches[0]) is not None,'Normalized comparison evidence missing')
    expected_gold,expected_ext=allocate_plan_a(silver,exsilver,mapping_version=meta['mapping_version'],split_version=meta['split_version'],preprocess_version=meta['preprocess_version'],release_id=rid,ratio_tolerance=approval['ratio_tolerance'])
    require(gold==expected_gold and ext==expected_ext,'Allocation differs from approved algorithm')
    out=local(root,'gold/'+rid); require(not out.exists(),'Frozen release already exists')
    out.parent.mkdir(parents=True,exist_ok=True); tmp=Path(tempfile.mkdtemp(prefix='.freeze-',dir=out.parent))
    try:
        for n in ('manifest.parquet','external_manifest.parquet'):
            shutil.copyfile(candidate/n,tmp/n); require(sha256_file(tmp/n)==expected[n],'Copy digest mismatch')
        meta.update(status='frozen',frozen_at=timestamp(),external_status='locked',approved_by=approval['approved_by'],audit_refs=sorted(set(meta['audit_refs']+approval['audit_refs']+[approval[k] for k in ('acl_review_ref','leakage_review_ref','external_review_ref','independent_release_review_ref')])))
        write_json(tmp/'release.json',meta)
        with (tmp/'checksums.sha256').open('x',encoding='utf-8',newline='\n') as f:
            for n in ('manifest.parquet','external_manifest.parquet','release.json'): f.write(sha256_file(tmp/n)+'  '+n+'\n')
        # OS ACL enforcement must already be provisioned on parent directory by M3.
        for p in tmp.iterdir(): p.chmod(0o444)
        require(not out.exists(),'Release already exists'); tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return out

def verify_frozen(release):
    release=Path(release); names={'manifest.parquet','external_manifest.parquet','release.json'}
    checks={}
    for line in (release/'checksums.sha256').read_text(encoding='utf-8').splitlines():
        h,n=line.split('  ',1); require(n in names and n not in checks,'Invalid checksum index'); checks[n]=h
    require(set(checks)==names,'Incomplete checksum index')
    for n,h in checks.items(): require(sha256_file(release/n)==h,'Frozen release changed')
    meta=read_json((release/'release.json').read_bytes())
    require(meta['status']=='frozen' and meta['plan']=='A' and meta['external_status']=='locked' and meta['manifest_sha256']==checks['manifest.parquet'] and meta['external_manifest_sha256']==checks['external_manifest.parquet'],'Invalid frozen release')
    return meta

def issue_view(release,out,approval,hashes):
    """M1/evaluator only. A signed grant bound to the exact attestation is issued separately."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    meta=verify_frozen(release); require(meta['dataset_release_id']==approval['dataset_release_id'],'Release scope mismatch')
    require(approval.get('view_authorization_ref') and approval.get('acl_review_ref') and approval.get('issuer_ref') and approval.get('recipient_rights_review_ref'),'View approval incomplete')
    require(meta['mapping_sha256']==hashes['labels'] and meta['preprocess_sha256']==hashes['preprocess'],'View config mismatch')
    require(approval['release_json_sha256']==sha256_file(Path(release)/'release.json'),'Approval not bound to frozen release')
    allowed=approval['allowed_splits']; require(allowed==['train','val'],'Only complete train/val projection supported')
    rows=[{k:r[k] for k in VIEW_COLUMNS} for r in read_table(Path(release)/'manifest.parquet','gold') if r['split'] in allowed]
    out=Path(out); require(not out.exists(),'View already exists'); out.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix='.view-',dir=out.parent))
    try:
        schema=pa.schema([schemas()['gold'].field(k) for k in VIEW_COLUMNS]); table=pa.Table.from_pylist(rows,schema=schema)
        pq.write_table(table,temp/'train_val.parquet',use_compliant_nested_type=False); back=pq.read_table(temp/'train_val.parquet'); require(back.equals(table) and back.schema.equals(schema,check_metadata=False),'View roundtrip mismatch')
        att={k:meta[k] for k in ('data_contract_version','dataset_release_id','mapping_version','split_version','preprocess_version','mapping_sha256','preprocess_sha256','class_order')}
        att.update(view_id=token(approval['view_id']),allowed_splits=allowed,view_sha256=sha256_file(temp/'train_val.parquet'),view_row_count=len(rows),issued_at=timestamp(),issuer_ref=approval['issuer_ref'],authorization_ref=approval['view_authorization_ref'],audit_result='pass',view_columns=list(VIEW_COLUMNS))
        validate_view_rows(rows,att); write_json(temp/'attestation.json',att)
        require(not out.exists(),'View already exists'); temp.rename(out)
    finally:
        if temp.exists(): shutil.rmtree(temp)
    return out
