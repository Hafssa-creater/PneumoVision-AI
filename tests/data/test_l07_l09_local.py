from pathlib import Path
import importlib.util
import json
import shutil
import pytest
import torch

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('l07_l09_local',ROOT/'scripts/l07_l09_local.py')
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

@pytest.fixture(scope='module')
def release(tmp_path_factory):
    torch.set_num_threads(1)
    path=tmp_path_factory.mktemp('local')/'release'
    mod.build(path)
    return path


def test_full_local_handoff(release):
    report=mod.verify(release)
    assert report['counts']=={'train':84,'val':18,'test_internal':18}
    assert report['real_data_admitted'] is False
    assert report['external_evaluation'] is False
    assert report['loaders']['train']['first_batch_shape']==[4,3,224,224]
    assert report['loaders']['val']['images']==18
    with pytest.raises(FileExistsError): mod.build(release)


def test_loader_works_without_global_manifest(release,tmp_path):
    target=tmp_path/'view'; shutil.copytree(release,target)
    (target/'manifest.synthetic.json').unlink()
    loaders=mod.build_loaders(target)
    assert set(loaders)=={'train','val'}
    x,y,m=next(iter(loaders['val']))
    x2,y2,m2=next(iter(loaders['val']))
    assert torch.equal(x,x2) and torch.equal(y,y2) and m==m2


@pytest.mark.parametrize('file',['train_val.synthetic.json','configs/preprocess.yaml'])
def test_tamper_metadata(release,tmp_path,file):
    target=tmp_path/'copy'; shutil.copytree(release,target)
    p=target/file; p.write_bytes(p.read_bytes()+b' ')
    with pytest.raises(ValueError,match='Changed file'): mod.build_loaders(target)


def test_tamper_pixels(release,tmp_path):
    target=tmp_path/'copy'; shutil.copytree(release,target)
    image=next((target/'train_val_images').glob('*.png'))
    image.write_bytes(image.read_bytes()+b' ')
    with pytest.raises(ValueError,match='Empreinte incohérente'): mod.verify(target)


def test_refuse_real_config(tmp_path):
    (tmp_path/'configs').mkdir()
    for name in mod.NAMES: shutil.copyfile(ROOT/'configs'/f'{name}.yaml',tmp_path/'configs'/f'{name}.yaml')
    p=tmp_path/'configs/data.yaml'
    p.write_text(p.read_text().replace('mode: synthetic','mode: real'),encoding='utf-8')
    with pytest.raises(PermissionError): mod.build(tmp_path/'output',repo=tmp_path)
    assert not (tmp_path/'output').exists()
