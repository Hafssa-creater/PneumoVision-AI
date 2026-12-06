"""Pure stage guards; no real medical data."""
import importlib.util
from datetime import datetime, timezone
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('stage_v3',ROOT/'scripts/build_local_rsna_stage_v3.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def test_requires_local_confirmation(tmp_path):
    with pytest.raises(ValueError,match='confirmed'):
        m.build(tmp_path,confirmed=False)

def test_stage_rights_never_grant_training_or_evaluation():
    records=m.create_records(datetime.now(timezone.utc),'test-fixture','fixture-review','fixture-check')
    rights=m.Rights(records,m.MEMBER,m.ENV)
    for r in records:
        rights.check(r,tuple(m.STAGE_USES))
        for action in ('training','evaluation','internal_share','cloud_transfer','example_publication'):
            assert r['usage_policy'][action]=='unknown'
            with pytest.raises(ValueError,match='Usage not authorized'):
                rights.check(r,(action,))

def test_candidate_demotion():
    r=dict(age_status='adult',harmonized_label=1,harmonized_label_candidate='target_lung_opacity',label_status='confirmed',exclusion_reason=[],quality_status='pass')
    m.demote([r]); assert r['harmonized_label'] is None and r['label_status']=='pending'
    assert r['candidate_age_status']=='adult' and r['age_status']=='unknown'
    assert r['exclusion_reason']==['age_unknown','mapping_pending']
    assert r['harmonized_label_candidate']=='target_lung_opacity'
    assert r['quality_status']=='pass'

def test_exclusions_preserved():
    r=dict(age_status='non_adult',harmonized_label=None,label_status='excluded',exclusion_reason=['duplicate_redundant'])
    m.demote([r]); assert r['label_status']=='excluded' and 'duplicate_redundant' in r['exclusion_reason']

def test_asset_default_still_strict(tmp_path):
    records=m.create_records(datetime.now(timezone.utc),'test-fixture','fixture-review','fixture-check')
    r=next(x for x in records if x['source_release']=='stage_2')
    a={k:r[k] for k in ('source','source_release','access_ref','license_ref')}; a['source_ref']='fixture'
    rights=m.Rights(records,m.MEMBER,m.ENV); review={'assets':{'rsna_pixels':a,'chex_meta':a}}
    assert m.asset(tmp_path,review,rights,'rsna_pixels',stage_only=True)==a
    with pytest.raises(ValueError,match='Usage not authorized'):
        m.asset(tmp_path,review,rights,'rsna_pixels')
    with pytest.raises(ValueError,match='Invalid staging asset'):
        m.asset(tmp_path,review,rights,'chex_meta',stage_only=True)

def test_stage_schemas_are_distinct():
    pytest.importorskip('pyarrow')
    s=m.schemas()
    assert not s['bronze'].field('acquired_at').nullable
    assert s['bronze_stage'].field('acquired_at').nullable
    assert 'stage_profile' not in s['silver'].names
    assert 'stage_profile' in s['silver_stage'].names
    assert not s['silver_stage'].equals(s['silver'])
