"""M2: only the authorized train/val view. Never opens global release or test files."""
import argparse,os,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pneumovision.data.plan_a_authority import Authority,ViewAuthorizer
from pneumovision.data.real_dataset import RealViewDataset,make_real_loader

def build_loaders(*,view_dir,data_root,mapping_path,preprocess_path,public_key,fingerprint,grant_path,environment_ref,batch_size=4):
    view=Path(view_dir); authorize=ViewAuthorizer(Authority(public_key,fingerprint),grant_path,environment_ref=environment_ref)
    kwargs=dict(view_path=view/'train_val.parquet',attestation_path=view/'attestation.json',mapping_path=mapping_path,preprocess_path=preprocess_path,data_root=data_root,authorize=authorize)
    return {split:make_real_loader(RealViewDataset(**kwargs,split=split),batch_size=batch_size) for split in ('train','val')}

def main():
    import torch
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('view-dir','mapping-path','preprocess-path','public-key','fingerprint','grant-path','environment-ref'): p.add_argument('--'+k,required=True)
    p.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); p.add_argument('--batch-size',type=int,default=4); a=p.parse_args()
    loaders=build_loaders(**vars(a)); report={}
    for split,loader in loaders.items():
        x,y,m=next(iter(loader))
        assert x.ndim==4 and x.shape[1:]==(3,224,224) and x.dtype==torch.float32 and x.device.type=='cpu' and torch.isfinite(x).all()
        assert y.shape==(x.shape[0],) and y.dtype==torch.int64
        assert len(m)==7 and all(len(v)==x.shape[0] for v in m.values())
        report[split]={'images_shape':list(x.shape),'targets_shape':list(y.shape),'metadata_keys':sorted(m),'dataset_size':len(loader.dataset)}
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    try: main()
    except Exception as e: print('Loader stopped:',type(e).__name__,file=sys.stderr); sys.exit(1)
