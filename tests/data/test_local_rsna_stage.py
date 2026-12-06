import importlib.util
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('local_stage',ROOT/'scripts/build_local_rsna_stage.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def review(root):
    return dict(purpose='local_rsna_stage',status='approved',account=m.current_account(),data_root=str(root),rsna_rule_id='rsna_challenge_class_target_v1',rsna_numeric_age_unit='years',assets={k:{} for k in m.ASSETS},**{k:'fixture-review' for k in (*m.REVIEWS,'member_ref','environment_ref','mapping_version','silver_revision')})

def test_pending_refused(tmp_path):
    with pytest.raises(ValueError): m.check_review({'status':'pending'},tmp_path)

def test_scope_refused(tmp_path):
    r=review(tmp_path); r['account']='other-account'
    with pytest.raises(ValueError): m.check_review(r,tmp_path)

def test_missing_review_refused(tmp_path):
    r=review(tmp_path); r['mapping_review_ref']=None
    with pytest.raises(ValueError): m.check_review(r,tmp_path)

def test_other_assets_refused(tmp_path):
    r=review(tmp_path); r['assets']['chex_meta']={}
    with pytest.raises(ValueError): m.check_review(r,tmp_path)

def test_complete_shape_only(tmp_path):
    m.check_review(review(tmp_path),tmp_path)
    with pytest.raises(FileNotFoundError): m.build(tmp_path,review(tmp_path))
