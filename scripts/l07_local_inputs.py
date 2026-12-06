"""Prepare private input templates and compile an actual reviewed rights register.
Templates are intentionally pending; this script never grants rights.
"""
import argparse,json,os,sys,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_builder import require,local,write_table,WORKLIST_SHA,BASE_USES
from pneumovision.data.plan_a_authority import utc,read_json
from pneumovision.data.plan_a_release import CONFIG_NAMES,write_json,token
from pneumovision.data.plan_a_enrich import PATHS
from pneumovision.data.manifest_schema import USAGES
from pneumovision.data.release_io import sha256_file
from pneumovision.data.real_dataset import SUPPORTED_RECIPE
from pneumovision.data.l07_preview import SYMBOLS

def dump_yaml(p,obj):
    import yaml
    with Path(p).open('x',encoding='utf-8') as f: yaml.safe_dump(obj,f,sort_keys=False,allow_unicode=True)

def template_asset(path=None):
    return dict(source=None,source_release=None,access_ref=None,license_ref=None,source_ref=None,acquired_at=None,path=path,sha256=None,annotation_release=None)

def init(root,folder):
    import yaml
    folder=local(root,folder); require(not folder.exists(),'Template directory already exists')
    folder.mkdir(parents=True); configs=folder/'configs'; configs.mkdir()
    values={n:yaml.safe_load((ROOT/'configs'/f'{n}.yaml').read_text(encoding='utf-8-sig')) for n in CONFIG_NAMES}
    d,l,p,e=[values[n] for n in CONFIG_NAMES]
    d.update(plan='A',mode='synthetic',real_execution_enabled=False); d['split'].update(approval='pending',version=None,ratio_tolerance=None)
    for src in ('rsna','chexpert','vinbigdata'):
        d['sources'][src].update(admission_status='pending',access_ref=None)
        l['sources'][src].update(approval='pending',evidence_ref=None)
    d['sources']['vinbigdata']['contract_source_approval']=False; d['sources']['chestdr']['admission_status']='excluded'
    l.update(approval='pending',approval_ref=None,class_order=None); p.update(approval='pending',approval_ref=None,real_recipe=None); e.update(approval='pending',approval_ref=None,external_avenant_ref=None,external_decode_profile=None)
    l['sources']['rsna']['approved_rule_id']=None; l['sources']['chexpert']['approved_rule_id']=None
    l['sources']['vinbigdata']['source_release']=None; l['sources']['vinbigdata']['evidence_ref']=None
    for n in CONFIG_NAMES: dump_yaml(configs/f'{n}.yaml',values[n])
    write_json(folder/'proposed_values.json',{'class_order':list(SYMBOLS),'real_recipe':SUPPORTED_RECIPE,'rsna_rule_id':'rsna_challenge_class_target_v1','chexpert_rule_id':'chexpert_candidate_ignore_support_devices_v1','note':'Proposal only; apply approved fields after real review.'})
    access=dict(access_ref=None,source=None,source_release=None,member_ref=None,environment_ref=None,access_status='not_requested',access_verification_status='not_verified',access_verified_at=None,access_verification_ref=None,license_ref=None,usage_policy={u:'unknown' for u in USAGES},usage_evidence=[dict(usage=u,evidence_ref=None,conditions='',conditions_status='pending') for u in USAGES],official_url=None,proof_ref=None,reviewed_at=None,expires_at=None,supersedes_access_ref=None)
    write_json(folder/'access_record_template.json',access); write_json(folder/'access_records.json',[])
    base=dict(purpose='plan_a_admission',status='pending',issued_at=None,expires_at=None,account=None,member_ref=None,environment_ref=None,data_root=str(root),approved_by=[],dataset_release_id=None,silver_revision=None,mapping_version=None,split_version=None,preprocess_version=None,code_commit=None,config_sha256={},access_register_sha256=None,external_avenant_ref=None,audit_refs=[],ratio_tolerance=None,rights_review_ref=None,private_storage_ref=None,scientific_review_ref=None,population_review_ref=None,mapping_review_ref=None,grouping_review_ref=None,duplicate_review_ref=None,storage_review_ref=None,worklist_sha256=WORKLIST_SHA,private_hmac_sha256=None,max_new_bytes=None,assets={**{n:template_asset(p) for n,p in PATHS.items()},'rsna_pixels':template_asset()},extra_exclusions={})
    # Shard paths are discovered without opening medical files. The signer must review every shard.
    chex=local(root,'tmp/chexpert_v1')
    if chex.exists():
        for p in sorted(chex.rglob('*.parquet')):
            rel=p.relative_to(root).as_posix(); base['assets'][rel]=template_asset(rel)
    write_json(folder/'admission.pending.json',base)
    shared={k:v for k,v in base.items() if k not in ('assets','extra_exclusions','max_new_bytes','private_hmac_sha256','worklist_sha256','scientific_review_ref','population_review_ref','mapping_review_ref','grouping_review_ref','duplicate_review_ref','storage_review_ref','private_storage_ref')}
    for purpose,fields in [('plan_a_external_import',{'external_input_sha256':None,'external_review_ref':None,'reserved_zone_ref':None,'external_selection_sha256':None}),('plan_a_prepare_release',{'internal_silver_sha256':None,'external_silver_sha256':None,'reserved_zone_ref':None}),('plan_a_freeze',{'candidate_sha256':{},'reserved_zone_ref':None,'acl_review_ref':None,'leakage_review_ref':None,'external_review_ref':None,'independent_release_review_ref':None}),('plan_a_issue_view',{'release_json_sha256':None,'reserved_zone_ref':None,'view_id':None,'view_authorization_ref':None,'acl_review_ref':None,'issuer_ref':None,'recipient_rights_review_ref':None,'allowed_splits':['train','val']})]:
        write_json(folder/(purpose+'.pending.json'),dict(shared,purpose=purpose,**fields))
    write_json(folder/'train_view_access.pending.json',dict(purpose='train_view_access',status='pending',issued_at=None,expires_at=None,attestation_sha256=None,dataset_release_id=None,authorization_ref=None,account=None,member_ref=None,environment_ref=None,rights_review_ref=None,acl_review_ref=None,allowed_splits=['train','val']))
    print('Private templates created; all approvals remain pending.')

def records(path):
    rows=read_json(Path(path).read_bytes()); require(isinstance(rows,list) and bool(rows),'No reviewed access records supplied')
    for r in rows:
        for k in ('access_verified_at','reviewed_at','expires_at'):
            if r[k] is not None: r[k]=utc(r[k])
        require(r['reviewed_at'] is not None and all(r.get(k) for k in ('access_ref','source','source_release','member_ref','environment_ref','official_url')),'Incomplete review record')
        require(set(r['usage_policy'])==set(USAGES) and [u['usage'] for u in r['usage_evidence']]==USAGES,'All 14 usages required')
        for u in r['usage_evidence']:
            policy=r['usage_policy'][u['usage']]
            require(policy in ('allowed','denied','unknown','not_applicable'),'Invalid policy')
            if policy in ('allowed','denied'): require(u['evidence_ref'],'Missing rights evidence')
            if policy=='allowed': require(u['conditions_status']=='satisfied','Allowed usage without satisfied conditions')
        if r['access_status']=='approved': require(r['proof_ref'] and r['license_ref'],'Missing administrative proof')
        if r['access_verification_status']=='verified': require(r['access_verified_at'] and r['access_verification_ref'],'Missing access verification proof')
    require(len({r['access_ref'] for r in rows})==len(rows),'Duplicate review reference')
    return rows

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); sub=ap.add_subparsers(dest='command',required=True)
    i=sub.add_parser('init'); i.add_argument('--folder',default='metadata/audits/l07/local_inputs')
    r=sub.add_parser('registry'); r.add_argument('--records',required=True); r.add_argument('--confirm-reviewed',action='store_true')
    f=sub.add_parser('fingerprint'); f.add_argument('--input',required=True); f.add_argument('--output',required=True); f.add_argument('--config-dir'); f.add_argument('--external-input'); f.add_argument('--attestation'); f.add_argument('--confirm-authorized-read',action='store_true')
    a=ap.parse_args(); root=Path(a.data_root).resolve()
    if a.command=='init': init(root,a.folder)
    elif a.command=='registry':
        require(a.confirm_reviewed,'Actual rights review required'); p=local(root,'metadata/access_register.parquet'); write_table(p,records(a.records),'access'); print('Register written; no rights independently validated.')
    else:
        require(a.confirm_authorized_read,'Private input hashing requires authorization')
        v=read_json(Path(a.input).read_bytes()); purpose=v['purpose']; require(v.get('status')=='pending','Fingerprint only an unsigned pending review')
        if purpose=='train_view_access':
            att=Path(a.attestation); obj=read_json(att.read_bytes()); v.update(attestation_sha256=sha256_file(att),dataset_release_id=obj['dataset_release_id'],authorization_ref=obj['authorization_ref'])
        else:
            require(a.config_dir,'Config directory required'); cfg=Path(a.config_dir)
            v['config_sha256']={n:sha256_file(cfg/f'{n}.yaml') for n in CONFIG_NAMES}; v['access_register_sha256']=sha256_file(local(root,'metadata/access_register.parquet'))
            v['code_commit']=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
            rid=token(v['dataset_release_id']); rev=token(v['silver_revision']); path='metadata/audits/l07/'+rid+'/'
            if purpose=='plan_a_admission':
                for asset in v['assets'].values():
                    if asset.get('path'): asset['sha256']=sha256_file(local(root,asset['path']))
                v['worklist_sha256']=sha256_file(local(root,'tmp/l07_private_worklist/worklist_v2.jsonl')); v['private_hmac_sha256']=sha256_file(local(root,'tmp/l07_private_worklist/private_hmac.key'))
                require(v['worklist_sha256']==WORKLIST_SHA,'Worklist digest differs from continuity archive')
            elif purpose=='plan_a_external_import':
                require(a.external_input,'Reviewed external canonical rows required'); v['external_input_sha256']=sha256_file(a.external_input); v['external_selection_sha256']=sha256_file(local(root,'tmp/vinbigdata/selection_candidate.csv'))
            elif purpose=='plan_a_prepare_release':
                v['internal_silver_sha256']=sha256_file(local(root,'metadata/audits/l07/'+rid+'/internal_silver.parquet')); v['external_silver_sha256']=sha256_file(local(root,path+'external_silver.parquet'))
            elif purpose=='plan_a_freeze': v['candidate_sha256']={n:sha256_file(local(root,path+'candidate_gold/'+n)) for n in ('manifest.parquet','external_manifest.parquet','release.json')}
            elif purpose=='plan_a_issue_view': v['release_json_sha256']=sha256_file(local(root,'gold/'+rid+'/release.json'))
            else: raise ValueError('Unknown purpose')
        write_json(a.output,v); print('Fingerprints filled; review still pending.')

if __name__=='__main__':
    try: main()
    except Exception as e: print('L07 stopped:',type(e).__name__,file=sys.stderr); sys.exit(1)
