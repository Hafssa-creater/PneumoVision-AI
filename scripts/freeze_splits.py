"""Empreintes de démonstration uniquement : ni attestation ni ACL réelle."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from pneumovision.data.ingest import load_config, require_synthetic
from pneumovision.data.split import check_splits


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    config = load_config(ROOT / 'configs/data.yaml')
    require_synthetic(config)
    directory = ROOT / 'data/tmp/l04_synthetic'
    manifest = directory / 'manifest.synthetic.json'
    table = pd.DataFrame(json.loads(manifest.read_text(encoding='utf-8')))
    check_splits(table, config)
    paths = [manifest] + [ROOT / 'configs' / f'{n}.yaml' for n in ('data', 'labels', 'preprocess')]
    record = {'mode': 'synthetic', 'rows': len(table), 'counts': table.groupby('split').size().to_dict(),
              'sha256': {p.relative_to(ROOT).as_posix(): fingerprint(p) for p in paths}}
    content = (json.dumps(record, sort_keys=True, indent=2) + '\n').encode('utf-8')
    receipt = directory / 'freeze.synthetic.json'
    if args.verify or receipt.exists():
        if receipt.read_bytes() != content:
            raise ValueError('Empreintes ou effectifs modifiés')
        print('L04 : vérification des empreintes OK')
    else:
        with receipt.open('xb') as stream:
            stream.write(content)
        print('L04 : gel synthétique OK')


if __name__ == '__main__':
    main()
