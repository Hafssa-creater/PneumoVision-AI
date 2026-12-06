"""One local candidate consolidation check. No rights grant, Gold, or medical training."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

BASE = 'metadata/audits/l07/'
SPECS = {
    'rsna': ('local_rsna_candidate/rsna-scientific-v1/silver_scientific.parquet', '3568a38bb56f79f16cb107a8e49d76f7c1358c7faadf45a990dd6e1907f92772', 26684, 25362, 'scientific_label'),
    'chexpert': ('chexpert_scientific_candidate_v1/silver_scientific_candidate.parquet', 'cd6a2ef5e3aef6cb3bd63e375bbf0d237b7577da11bb20762a09aaf94d7c3d6a', 1803, 182, 'scientific_label_candidate'),
    'vinbigdata': ('vinbigdata_scientific_stage_v3/silver_stage.parquet', '131d77d09908eee635d3192affdc4ff6fdceeb4ea408911f50ab7faffc9f160d', 300, 131, None),
}
SYMBOLS = ('no_annotated_abnormality','target_lung_opacity','other_annotated_abnormalities')
FIELDS = ('source_sha256','pixel_hash','duplicate_cluster_id','image_id')

def require(ok, msg):
    if not ok: raise ValueError(msg)

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def eligible(r, source):
    if source == 'vinbigdata':
        return set(r['exclusion_reason']) == {'rights_not_established'} and r['label_status'] == 'pending'
    return r['scientific_eligible'] is True

def label(r, source):
    return SYMBOLS.index(r['harmonized_label_candidate']) if source == 'vinbigdata' else r[SPECS[source][4]]

def overlaps(data):
    index = {source:{key:{r[key] for r in rows if r.get(key)} for key in FIELDS} for source,rows in data.items()}
    names=list(index)
    return {a+' / '+b:{key:len(index[a][key]&index[b][key]) for key in FIELDS} for i,a in enumerate(names) for b in names[i+1:]}

def check(root):
    import pyarrow.parquet as pq
    from pneumovision.data.plan_a_builder import local
    from pneumovision.data.l07_preview import preview
    data={}; candidates={}; counts={}
    for source,(rel,expected,n,m,_) in SPECS.items():
        p=local(root,BASE+rel)
        require(sha(p)==expected,'Manifest digest mismatch: '+source)
        rows=pq.read_table(p).to_pylist()
        require(len(rows)==n and len({r['image_id'] for r in rows})==n,'Inventory mismatch: '+source)
        require(all(r['source']==source and 'rights_not_established' in r['exclusion_reason'] for r in rows),'Unexpected source or operational state: '+source)
        selected=[r for r in rows if eligible(r,source)]
        require(len(selected)==m,'Scientific count mismatch: '+source)
        require(all(type(label(r,source)) is int and label(r,source) in range(3) and r['age_status']=='adult' for r in selected),'Invalid scientific candidate: '+source)
        require(all(r.get('source_sha256') and r.get('pixel_hash') for r in selected),'Missing identity: '+source)
        if source!='vinbigdata': require(all(r.get('patient_group_id') and r['projection'] in ('AP','PA') for r in selected),'Missing development group or projection')
        for key in FIELDS:
            values=[r[key] for r in selected if r.get(key)]
            require(len(values)==len(set(values)),'Repeated candidate identity: '+source+' '+key)
        data[source]=rows; candidates[source]=selected
        counts[source]={'inventory':n,'scientific_candidates':m,'classes':dict(Counter(label(r,source) for r in selected))}
    all_overlaps=overlaps(data)
    selected_overlaps=overlaps(candidates)
    # Any link between a candidate on one side and any occurrence on the other
    # needs review. No automatic exclusion or scientific relabeling.
    mixed={}
    for a in data:
        for b in data:
            if a==b: continue
            mixed[a+' candidates / '+b+' inventory']=overlaps({a:candidates[a],b:data[b]})[a+' / '+b]
    clear=not any(v for group in mixed.values() for v in group.values())
    result={'status':'private_candidate_consolidation_only','plan_target':'A','counts':counts,
            'overlap_all_inventory':all_overlaps,'overlap_candidates':selected_overlaps,
            'overlap_candidate_to_other_inventory':mixed,'known_candidate_cross_source_links_clear':clear,
            'cross_source_patient_independence_verified':False,'normalized_pixel_comparison_done':False,
            'real_data_admitted':False,'training_ready':False,'external_evaluation':False,'gold_written':False}
    if clear:
        planning=[]
        for source in ('rsna','chexpert'):
            for r in data[source]:
                ok=eligible(r,source)
                planning.append(dict(image_id=r['image_id'],source=source,patient_group_candidate=r.get('patient_group_id'),duplicate_cluster_id=r.get('duplicate_cluster_id'),source_sha256=r.get('source_sha256'),pixel_hash=r.get('pixel_hash'),candidate_symbol=SYMBOLS[label(r,source)] if ok else None,harmonized_label=None,reasons=[] if ok else ['excluded_scientifically']))
        p=preview(planning,{'rsna','chexpert'})
        ratios={'train':.70,'val':.15,'test_internal':.15}
        result['split_feasibility_aggregate_only']=p
        result['split_ratios_within_tolerance']=all(abs(p['split_counts'][s]/p['candidate_total']-ratio)<=.02 for s,ratio in ratios.items())
        result['both_development_sources_and_three_classes_per_split']=all(all(p['by_source_symbol'][s].get(source+':'+symbol,0)>0 for source in ('rsna','chexpert') for symbol in SYMBOLS) for s in ratios)
    else:
        result['split_feasibility_aggregate_only']='blocked by candidate cross-source links; review required'
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    ap.add_argument('--confirm-private-metadata-review',action='store_true')
    a=ap.parse_args()
    if not a.confirm_private_metadata_review: ap.error('Confirm that private metadata review is authorized for all three sources.')
    repo=Path(__file__).resolve().parents[1]
    sys.path.insert(0,str(repo/'src'))
    root=Path(a.data_root).resolve()
    try:
        result=check(root)
        # Run the complete existing data test set, not just the previously passed lots.
        rc=subprocess.run([sys.executable,'-m','pytest','tests/data','tests/integration/test_data_pipeline.py','-q','-rs'],cwd=repo).returncode
        result['data_test_suite_exit_code']=rc
        result['pending']=['operational rights and provenance','canonical CheXpert reader/materialization if permitted','external Gold reader integration','normalized duplicate review if permitted','Gold and test isolation','real DataLoaders']
        out=root/BASE/'final_candidate_consolidation_v1.json'
        with out.open('x',encoding='utf-8') as f: json.dump(result,f,indent=2)
        print(json.dumps(result,indent=2))
        print('Private report:',out.name)
        return 0 if rc == 0 and result['known_candidate_cross_source_links_clear'] and result.get('split_ratios_within_tolerance') and result.get('both_development_sources_and_three_classes_per_split') else 1
    except FileExistsError:
        print('Report already exists; no overwrite.',file=sys.stderr); return 1
    except Exception as e:
        print('Consolidation stopped:',type(e).__name__,file=sys.stderr)
        if isinstance(e,ValueError) and str(e).startswith(('Manifest digest mismatch','Inventory mismatch','Unexpected source','Scientific count mismatch','Invalid scientific candidate','Missing identity','Missing development','Repeated candidate')): print(str(e),file=sys.stderr)
        return 1

if __name__=='__main__': sys.exit(main())
