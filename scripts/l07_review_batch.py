"""Prepare one private review worksheet and stage reviewed technical YAMLs.
Never grants rights, signs approvals, reads medical images or enables real execution.
"""
import argparse, copy, json, math, os
from pathlib import Path
import yaml

def need(ok, message):
    if not ok: raise ValueError(message)

def write_new(path, value, is_yaml=False):
    with path.open('x', encoding='utf-8') as f:
        if is_yaml: yaml.safe_dump(value, f, sort_keys=False, allow_unicode=True)
        else: json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False); f.write('\n')

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

REVIEWS = ('rights_rsna_nih','rights_chexpert','rights_vinbigdata','mapping','preprocess','split','external_amendment','ed25519','isolation_share','population_grouping_duplicates','storage')

def template(proposed):
    return {'note':'Private worksheet. References must identify actual reviewed evidence. Never fabricate approval.',
        'reviews':{x:{'status':'pending','evidence_ref':None,'reviewed_by':None} for x in REVIEWS},
        'technical':{'class_order':proposed['class_order'],'real_recipe':proposed['real_recipe'],
        'rsna_rule_id':proposed['rsna_rule_id'],'chexpert_rule_id':proposed['chexpert_rule_id'],
        'mapping_version':None,'preprocess_version':None,'split_version':None,'ratio_tolerance':None},
        'source_questions':{'rsna_nih':'Exact rights for images, annotations, mapping and NIH CSV; confirmed age unit',
        'chexpert':'Exact provider, snapshot/revision, terms and provenance for shards, labels and metadata; age unit',
        'vinbigdata':'Kaggle rules, actual patient grouping evidence, adulthood, mapping, decoder and independent reviewer'},
        'external':{'source_release':None,'patient_grouping_evidence_ref':None,'population_evidence_ref':None,'decode_profile':None,'mapping_evidence_ref':None,'evaluation_version':None},
        'local_rights_records':'Complete existing access_records.json using original template; one record per actual scope. No inferred permissions.'}

def approved(r):
    return r.get('status')=='approved' and all(isinstance(r.get(k),str) and r[k].strip() for k in ('evidence_ref','reviewed_by'))

def stage(inputs, out):
    review=load(inputs/'review_batch.pending.json'); prop=load(inputs/'proposed_values.json'); t=review['technical']; r=review['reviews']
    need(all(approved(r[k]) for k in ('mapping','preprocess','split')), 'Mapping, preprocessing and split require actual documented approvals')
    for k in ('class_order','real_recipe','rsna_rule_id','chexpert_rule_id'):
        need(t[k]==prop[k], 'Changed proposed recipe/rule requires separate review and code compatibility: '+k)
    for k in ('mapping_version','preprocess_version','split_version'):
        need(isinstance(t[k],str) and bool(t[k].strip()),'Missing version: '+k)
    tol=t['ratio_tolerance']; need(type(tol) in (int,float) and math.isfinite(tol) and 0<=tol<=.15,'Missing or invalid approved ratio tolerance')
    configs={n:yaml.safe_load((inputs/'configs'/f'{n}.yaml').read_text(encoding='utf-8-sig')) for n in ('data','labels','preprocess','evaluation')}
    d,l,p,e=(configs[n] for n in ('data','labels','preprocess','evaluation'))
    need(d['plan']=='A' and d['sources']['chestdr']['admission_status']=='excluded','Unexpected plan')
    need(d['mode']=='synthetic' and d['real_execution_enabled'] is False,'Refusing to stage from active configs')
    need(d['split']['seed']==42 and d['split']['candidate_ratios']=={'train':.7,'val':.15,'test_internal':.15},'Unexpected split')
    d['split'].update(approval='approved',version=t['split_version'],ratio_tolerance=tol)
    l.update(approval='approved',approval_ref=r['mapping']['evidence_ref'],mapping_version=t['mapping_version'],class_order=t['class_order'])
    for src in ('rsna','chexpert'): l['sources'][src]['approved_rule_id']=t[src+'_rule_id']
    p.update(approval='approved',approval_ref=r['preprocess']['evidence_ref'],preprocess_version=t['preprocess_version'],real_recipe=t['real_recipe'])
    out.mkdir(exist_ok=False)
    for n,v in configs.items(): write_new(out/f'{n}.yaml',v,True)
    print('Technical snapshots staged only; real execution disabled. Source admission and external protocol unchanged.')

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--inputs',required=True); ap.add_argument('action',choices=('init','status','stage')); a=ap.parse_args(); p=Path(a.inputs).resolve(); w=p/'review_batch.pending.json'
    if a.action=='init':
        write_new(w,template(load(p/'proposed_values.json'))); print('Private worksheet created; all reviews pending.')
    elif a.action=='status':
        r=load(w)['reviews']; print('\n'.join(k+': '+('documented (not independently verified)' if approved(r[k]) else 'pending') for k in REVIEWS)); print('Access records supplied:',len(load(p/'access_records.json')))
    else: stage(p,p/'technical_reviewed_draft')
if __name__=='__main__':
    try: main()
    except (ValueError,OSError,KeyError,TypeError) as e: raise SystemExit('L07 review stopped: '+str(e))
