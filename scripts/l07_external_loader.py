"""Evaluator-only smoke test after model and evaluation protocol freeze."""
import argparse,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_external import ExternalDataset,make_external_loader

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('release-dir','config-dir','approval','public-key','fingerprint'): p.add_argument('--'+k,required=True)
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); p.add_argument('--batch-size',type=int,default=4); a=p.parse_args()
    ds=ExternalDataset(repo=ROOT,data_root=a.data_root,release_dir=a.release_dir,config_dir=a.config_dir,approval=a.approval,public_key=a.public_key,fingerprint=a.fingerprint)
    # No metrics, labels, IDs or images printed. No training or test selection.
    x,y,m=next(iter(make_external_loader(ds,a.batch_size)))
    print('External loader smoke test: image shape',tuple(x.shape),'target shape',tuple(y.shape))
    print('No model evaluated; keep this output in the reserved zone.')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print('External loader stopped:',type(exc).__name__,file=sys.stderr); sys.exit(1)
