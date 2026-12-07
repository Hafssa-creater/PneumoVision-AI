import json
import hashlib
import sys
from pathlib import Path
import pytest
import torch

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from scripts import data_ai
from scripts.l07_l09_local import build

@pytest.fixture(scope='module')
def toy(tmp_path_factory):
    torch.set_num_threads(1)
    p=tmp_path_factory.mktemp('data_ai')/'toy'
    build(p)
    return p

def test_interface(toy):
    r=data_ai.smoke_synthetic(toy)
    assert r['train']=={'images':84,'batches':21,'X':[4,3,224,224],'y':[4]}
    assert r['val']=={'images':18,'batches':5,'X':[4,3,224,224],'y':[4]}

def test_only_train_val(toy):
    assert set(data_ai.build_loaders(mode='synthetic',release_dir=toy))=={'train','val'}

@pytest.mark.parametrize('mode',['candidate','test','auto'])
def test_reject_modes(mode):
    with pytest.raises(ValueError): data_ai.build_loaders(mode=mode)

def test_reject_incomplete_real():
    with pytest.raises(ValueError): data_ai.build_loaders(mode='real')

def test_reject_candidate_real(tmp_path):
    args={k:'placeholder' for k in data_ai.REAL_FIELDS}
    args['view_dir']=tmp_path/'candidate_v1'
    with pytest.raises(PermissionError): data_ai.build_loaders(mode='real',**args)

def test_reject_wrong_batch_size(toy):
    with pytest.raises(ValueError): data_ai.build_loaders(mode='synthetic',release_dir=toy,batch_size=8)

def test_reject_mixed_mode(toy):
    with pytest.raises(ValueError): data_ai.build_loaders(mode='synthetic',release_dir=toy,view_dir='no')

def test_candidate_digest(tmp_path,monkeypatch):
    p=tmp_path/'gold/candidate_v1'; p.mkdir(parents=True)
    hashes={}
    for name in data_ai.CANDIDATE_HASHES:
        raw=name.encode(); (p/name).write_bytes(raw); hashes[name]=hashlib.sha256(raw).hexdigest()
    monkeypatch.setattr(data_ai,'CANDIDATE_HASHES',hashes)
    r={'status':'private_gold_candidate_layout_materialized','plan_target':'A','seed':42,
       'split_counts':data_ai.CANDIDATE_COUNTS,'output_sha256':hashes,'candidate_batches_validated':5429,
       **{k:False for k in ('canonical_gold_written','canonical_loader_validated','real_data_admitted','training_ready','external_evaluation')}}
    (p/'release_candidate.json').write_text(json.dumps(r))
    assert data_ai.describe_candidate(tmp_path)['training_ready'] is False
    (p/'train_candidate.parquet').write_bytes(b'changed')
    with pytest.raises(ValueError,match='digest'): data_ai.describe_candidate(tmp_path)
