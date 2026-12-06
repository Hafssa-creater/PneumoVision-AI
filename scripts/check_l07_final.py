"""Read-only documentary gate. Does not access images or grant admission."""
import json, os, sys
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.real_dataset import SUPPORTED_RECIPE
from pneumovision.data.l07_preview import SYMBOLS


def inspect(root, data_root):
    data,labels,pre=(yaml.safe_load((root/'configs'/f'{name}.yaml').read_text(encoding='utf-8-sig')) for name in ('data','labels','preprocess'))
    plan=data.get('plan')
    sources=('rsna','chexpert') if plan=='A' else ('rsna',)
    checks={'plan_ratified':plan in ('A','B','C'),
            'mapping_approval_recorded':labels.get('approval')=='approved' and bool(labels.get('approval_ref')) and labels.get('class_order')==list(SYMBOLS),
            'preprocess_approval_recorded':pre.get('approval')=='approved' and bool(pre.get('approval_ref')) and pre.get('real_recipe')==SUPPORTED_RECIPE,
            'split_approval_recorded':data['split'].get('approval')=='approved' and bool(data['split'].get('version')),
            'evaluation_config_present':(root/'configs/evaluation.yaml').is_file(),
            'access_register_present':(data_root/'metadata/access_register.parquet').is_file(),
            'bronze_inventory_present':(data_root/'metadata/bronze_inventory.parquet').is_file()}
    for source in sources:
        s=data['sources'][source]
        checks[source+'_admission_recorded']=s.get('admission_status')=='approved' and bool(s.get('access_ref')) and bool(s.get('source_release'))
        l=labels['sources'][source]
        checks[source+'_mapping_recorded']=l.get('approval')=='approved' and bool(l.get('evidence_ref'))
    return {'scope':'documentary_only','checks':checks,'missing':[k for k,v in checks.items() if not v], 'operational_admission':False,'manual_reviews_required':['current_rights_per_usage_and_dependency','scientific_mapping_and_population','source_independence_and_external_protocol','effective_test_ACL','authenticated_approvals_M1_M2_M3','canonical_provenance_and_integrity']}

if __name__=='__main__':
    print(json.dumps(inspect(ROOT,Path(os.environ.get('DATA_ROOT',ROOT/'data'))),indent=2))
