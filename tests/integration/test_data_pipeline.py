from pathlib import Path
import shutil
import subprocess
import sys
import os
import json

ROOT = Path(__file__).resolve().parents[2]


def test_prepare_freeze_verify_and_tamper(tmp_path):
    # Copie isolée : ne jamais modifier les manifestes du dépôt utilisateur.
    for folder in ('src','configs','scripts'):
        shutil.copytree(ROOT/folder,tmp_path/folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    env = dict(os.environ, OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    def run(script,*args):
        return subprocess.run([sys.executable,str(tmp_path/'scripts'/script),*args],cwd=tmp_path,env=env,capture_output=True,text=True,timeout=120)
    for script,args in [('prepare_data.py',()),('freeze_splits.py',()),('freeze_splits.py',('--verify',))]:
        result = run(script,*args)
        assert result.returncode == 0, result.stderr
    manifest = tmp_path/'data/tmp/l04_synthetic/manifest.synthetic.json'
    original = manifest.read_bytes()
    assert len(json.loads(original)) == 120
    assert run('prepare_data.py').returncode == 0
    assert manifest.read_bytes() == original
    manifest.write_bytes(original+b'\n')
    result = run('freeze_splits.py','--verify')
    assert result.returncode != 0 and 'modifiés' in result.stderr
