"""Local academic handoff on artificial fixtures only. Never reads medical data."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import shutil

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT)]
from scripts.prepare_data import build_fixtures, check_candidate_mapping
from pneumovision.data.ingest import load_config, require_synthetic
from pneumovision.data.split import split_candidates, check_splits
from pneumovision.data.dataset import FixtureDataset, make_loader, METADATA_KEYS
import pandas as pd
import torch

NAMES = ('data', 'labels', 'preprocess')
PROFILE = 'academic_local_synthetic_v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8')


def configs(repo=ROOT):
    result = {name: load_config(Path(repo) / 'configs' / (name + '.yaml')) for name in NAMES}
    require_synthetic(result['data'])
    if result['data']['split']['seed'] != 42 or result['data']['split']['candidate_ratios'] != {'train': .7, 'val': .15, 'test_internal': .15}:
        raise ValueError('Expected approved technical split parameters')
    return result


def build(release, repo=ROOT):
    """Create a new isolated toy release. Never overwrite an existing release."""
    release = Path(release)
    if release.exists():
        raise FileExistsError('Release exists; use verification instead')
    cfg = configs(repo)
    check_candidate_mapping(cfg['labels'])
    table, images = build_fixtures(cfg['data'], cfg['labels'], cfg['preprocess'])
    gold = split_candidates(table, cfg['data'])
    check_splits(gold, cfg['data'])
    counts = {str(k): int(v) for k, v in gold.groupby('split').size().items()}
    for s, ratio in cfg['data']['split']['candidate_ratios'].items():
        if abs(counts[s]/len(gold) - ratio) > .02 + 1e-9:
            raise ValueError('Synthetic split outside two-point tolerance')
    view = gold.loc[gold.split.isin(['train', 'val'])].copy()
    release.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix='.toy-', dir=release.parent))
    try:
        (stage/'configs').mkdir(); (stage/'train_val_images').mkdir()
        for name in NAMES:
            shutil.copyfile(Path(repo)/'configs'/f'{name}.yaml', stage/'configs'/f'{name}.yaml')
        (stage/'manifest.synthetic.json').write_bytes(gold.to_json(orient='records', indent=2).encode())
        (stage/'train_val.synthetic.json').write_bytes(view.to_json(orient='records', indent=2).encode())
        for image_id in view.image_id:
            (stage/'train_val_images'/f'{image_id}.png').write_bytes(images[image_id])
        paths = ['manifest.synthetic.json', 'train_val.synthetic.json'] + [f'configs/{n}.yaml' for n in NAMES]
        receipt = dict(profile=PROFILE, mode='synthetic', real_data_admitted=False, external_evaluation=False,
                       counts=counts, class_order=['toy_a','toy_b','toy_c'],
                       sha256={p:sha((stage/p).read_bytes()) for p in paths})
        (stage/'receipt.synthetic.json').write_bytes(encode(receipt))
        # Validate before publishing. No actual images, rights or clinical claims.
        verify(stage)
        if release.exists(): raise FileExistsError('Release exists')
        stage.rename(release)
    finally:
        if stage.exists(): shutil.rmtree(stage)
    return receipt


def _receipt(release):
    r = json.loads((release/'receipt.synthetic.json').read_bytes())
    if r.get('profile') != PROFILE or r.get('mode') != 'synthetic' or r.get('real_data_admitted') is not False or r.get('external_evaluation') is not False or r.get('class_order') != ['toy_a','toy_b','toy_c']:
        raise ValueError('Not a synthetic local receipt')
    return r


def _checked(release, receipt, relative):
    raw = (release/relative).read_bytes()
    if sha(raw) != receipt['sha256'][relative]: raise ValueError('Changed file: '+relative)
    return raw


def build_loaders(release, batch_size=4):
    """M2 interface: reads only toy train/val projection, not the global manifest."""
    release = Path(release); r = _receipt(release)
    for name in NAMES: _checked(release, r, f'configs/{name}.yaml')
    cfg = configs(release)
    view = pd.DataFrame(json.loads(_checked(release, r, 'train_val.synthetic.json')))
    if not view.image_id.map(lambda x: isinstance(x, str) and len(x)==7 and x.startswith('toy-') and x[4:].isdigit()).all():
        raise ValueError('Unsafe or non-fixture image ID')
    if not view.source.eq('toy_internal').all() or not view.split.isin(['train','val']).all():
        raise PermissionError('Only synthetic train/val allowed')
    if view.groupby('split').size().to_dict() != {s:r['counts'][s] for s in ('train','val')}:
        raise ValueError('Unexpected view counts')
    images = {i:(release/'train_val_images'/f'{i}.png').read_bytes() for i in view.image_id}
    return {s:make_loader(FixtureDataset(view, images, s, cfg['data'], cfg['preprocess']), batch_size=batch_size) for s in ('train','val')}


def verify(release):
    """L08: full fixture smoke test; no model fitting, no test evaluation."""
    release = Path(release); r = _receipt(release)
    gold = pd.DataFrame(json.loads(_checked(release,r,'manifest.synthetic.json')))
    view = pd.DataFrame(json.loads(_checked(release,r,'train_val.synthetic.json')))
    cfg = configs(release)
    check_splits(gold,cfg['data'])
    if gold.groupby('split').size().to_dict()!=r['counts'] or not gold.loc[gold.split.isin(['train','val'])].reset_index(drop=True).equals(view.reset_index(drop=True)):
        raise ValueError('Manifest/view mismatch')
    report = dict(profile=PROFILE, real_data_admitted=False, external_evaluation=False,
                  counts=r['counts'], fixture_checks='pass', loaders={})
    for split, loader in build_loaders(release).items():
        count=0; batches=0; first=None
        for x,y,meta in loader:
            if x.ndim!=4 or tuple(x.shape[1:])!=(3,224,224) or x.dtype!=torch.float32 or not torch.isfinite(x).all() or y.dtype!=torch.int64 or y.shape!=(x.shape[0],) or not ((0<=y)&(y<3)).all() or set(meta)!=set(METADATA_KEYS) or any(len(v)!=len(y) for v in meta.values()) or any(s!=split for s in meta['split']):
                raise ValueError('Batch contract failed')
            if first is None: first=list(x.shape)
            count+=len(y); batches+=1
        if count!=r['counts'][split]: raise ValueError('Incomplete loader')
        report['loaders'][split]=dict(images=count,batches=batches,first_batch_shape=first)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--release-dir',type=Path,default=ROOT/'data/tmp/academic_local_synthetic_v1')
    a=p.parse_args(); torch.set_num_threads(1)
    # The default is Git-ignored. Forbid placing toy outputs outside data/tmp.
    target=a.release_dir.resolve(); base=(ROOT/'data/tmp').resolve()
    if base not in target.parents: p.error('Release directory must be inside repository data/tmp')
    if not target.exists(): build(target)
    report=verify(target)
    print(json.dumps(report,indent=2))
    print('L07-L09 synthetic local handoff verified; real Plan A remains pending.')

if __name__=='__main__': main()
