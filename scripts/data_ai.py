"""Stable Data–AI entry point: explicit synthetic or authorized canonical mode.
Candidate Gold is metadata only; the explicit academic profile has its own verified local release.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / 'src') not in sys.path:
    sys.path.insert(0, str(ROOT / 'src'))

REAL_FIELDS = {'view_dir', 'data_root', 'mapping_path', 'preprocess_path',
               'public_key', 'fingerprint', 'grant_path', 'environment_ref'}
DEFAULT_TOY = ROOT / 'data/tmp/academic_local_synthetic_v1'
CANDIDATE_COUNTS = {'train': 17882, 'val': 3831, 'test_internal': 3831, 'test_external': 131}
CANDIDATE_HASHES = {'train_candidate.parquet': '173dac65802b288fb59c5ec7ef3563c513504fcb5823c62b455cfd48379f1f9c',
                    'val_candidate.parquet': 'fbcecdbad96831a6a28b2ef3c513f3eceea413ebd1eda07c4ada5b90432b25b2'}


def build_loaders(*, mode, release_dir=None, batch_size=4, profile=None, **real):
    """Return {'train': DataLoader, 'val': DataLoader} yielding (X,y,metadata).
    No automatic fallback, no test split and no candidate-mode training.
    """
    if type(batch_size) is not int or batch_size != 4:
        raise ValueError('Current Data–AI profile requires batch_size=4')
    if profile is not None:
        if mode != 'real' or profile != 'academic_local_real_v1' or release_dir is not None or not set(real) <= {'data_root','preprocess_path'}:
            raise ValueError('Invalid academic local profile arguments')
        from scripts.academic_local_real import build_loaders as local_loaders
        return local_loaders(batch_size=batch_size, **real)
    if mode == 'synthetic':
        if real:
            raise ValueError('Synthetic mode does not accept real-data arguments')
        from scripts.l07_l09_local import build_loaders as toy_loaders
        return toy_loaders(Path(release_dir) if release_dir is not None else DEFAULT_TOY, batch_size=batch_size)
    if mode != 'real':
        raise ValueError('Choose synthetic or real; candidate manifests are not training views')
    if release_dir is not None or set(real) != REAL_FIELDS or any(v is None or not str(v).strip() for v in real.values()):
        raise ValueError('Real mode requires all canonical view and access arguments')
    view = Path(real['view_dir'])
    if view.name == 'candidate_v1' or (view / 'release_candidate.json').exists():
        raise PermissionError('Gold candidate is not a canonical training view')
    from scripts.l07_train_val_loader import build_loaders as real_loaders
    return real_loaders(batch_size=batch_size, **real)


def build_test_loaders(*, data_root=None, preprocess_path=None, batch_size=4, confirm_final_evaluation=False):
    """Explicit final evaluation entry point, separate from build_loaders()."""
    from scripts.academic_local_real import build_test_loaders as evaluate
    return evaluate(data_root=data_root,preprocess_path=preprocess_path,batch_size=batch_size,
                    confirm_final_evaluation=confirm_final_evaluation)


def describe_candidate(data_root):
    """Bind the already validated local Gold files by digest; no rows/pixels read."""
    root = Path(data_root).resolve()
    folder = root / 'gold/candidate_v1'
    if folder.resolve() != folder:
        raise ValueError('Unexpected candidate directory')
    r = json.loads((folder/'release_candidate.json').read_text(encoding='utf-8-sig'))
    if (r.get('status') != 'private_gold_candidate_layout_materialized' or
        r.get('plan_target') != 'A' or r.get('seed') != 42 or
        r.get('split_counts') != CANDIDATE_COUNTS or r.get('output_sha256') != CANDIDATE_HASHES or
        r.get('candidate_batches_validated') != 5429 or
        any(r.get(k) is not False for k in ('canonical_gold_written', 'canonical_loader_validated', 'real_data_admitted', 'training_ready', 'external_evaluation'))):
        raise ValueError('Unexpected Gold candidate receipt')
    for name, expected in CANDIDATE_HASHES.items():
        path = folder / name
        if path.resolve() != path or not path.is_file():
            raise ValueError('Missing or redirected candidate manifest')
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
                raise ValueError('Candidate manifest digest mismatch')
    return {'status':'candidate_metadata_identity_verified', 'split_counts': dict(CANDIDATE_COUNTS),
            'candidate_batches_previously_validated': 5429, 'training_ready':False}


def smoke_synthetic(release_dir=None):
    import torch
    from pneumovision.data.dataset import METADATA_KEYS
    loaders = build_loaders(mode='synthetic', release_dir=release_dir)
    report = {}
    for split, loader in loaders.items():
        x, y, meta = next(iter(loader))
        if (tuple(x.shape) != (4,3,224,224) or x.dtype != torch.float32 or x.device.type != 'cpu'
            or not bool(torch.isfinite(x).all()) or y.shape != (4,) or y.dtype != torch.int64
            or not bool(((y >= 0) & (y < 3)).all()) or set(meta) != set(METADATA_KEYS)
            or any(len(v)!=4 for v in meta.values()) or any(s != split for s in meta['split'])):
            raise ValueError('Data–AI batch contract failed')
        report[split] = {'images':len(loader.dataset), 'batches':len(loader), 'X':list(x.shape), 'y':list(y.shape)}
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root',type=Path,default=ROOT/'data')
    p.add_argument('--skip-candidate',action='store_true',help='Code-only checkout, no candidate manifests required')
    args=p.parse_args()
    try:
        import torch
        torch.set_num_threads(1)
        from scripts.l07_l09_local import build
        if not DEFAULT_TOY.exists():
            build(DEFAULT_TOY)
        result={'status':'data_ai_synthetic_interface_pass', 'synthetic_loaders':smoke_synthetic(),
                'canonical_loader_validated_on_real_data':False, 'training_ready':False}
        if not args.skip_candidate:
            result['local_gold']=describe_candidate(args.data_root)
        print(json.dumps(result,indent=2)); return 0
    except Exception as e:
        print('Data–AI check stopped:', type(e).__name__,file=sys.stderr); return 1

if __name__ == '__main__':
    raise SystemExit(main())
