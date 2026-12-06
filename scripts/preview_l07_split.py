"""Private aggregate-only planning; not a release, no external test access."""
import argparse, hashlib, json, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from pneumovision.data.build_worklist import safe_path, resolve_duplicates
from pneumovision.data.l07_preview import preview
from pneumovision.data.validate import audit_pixels
from build_l07_worklist import decode_chex_payload


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--confirm-private-derived-audit',action='store_true')
    if not p.parse_args().confirm_private_derived_audit: p.error('Droits locaux et stockage privé requis')
    import numpy as np
    import pyarrow.parquet as pq
    root=Path(os.environ.get('DATA_ROOT','data')).resolve()
    path=safe_path(root,root/'tmp/l07_private_worklist/worklist_v2.jsonl')
    raw=path.read_bytes(); rows=[json.loads(line) for line in raw.splitlines()]
    if len(rows)!=28487 or sum(r['source']=='rsna' for r in rows)!=26684 or sum(r['source']=='chexpert' for r in rows)!=1803: raise ValueError('Inventaire inattendu')
    shards={}
    for r in rows:
        if r['source']=='chexpert': shards.setdefault(r['image_path_private'],[]).append(r)
    equal=0; different=0
    for name, group in shards.items():
        path=safe_path(root,root/name)
        if not path.resolve().is_relative_to((root/'tmp/chexpert_v1').resolve()): raise ValueError('Shard hors périmètre')
        by_index={r['container_row']:r for r in group}
        if len(by_index)!=len(group): raise ValueError('Indices ambigus')
        i=0
        for batch in pq.ParquetFile(path).iter_batches(batch_size=8,columns=['image']):
            for payload in batch.column(0).to_pylist():
                r=by_index[i]; i+=1
                data,arr,mode=decode_chex_payload(payload)
                if hashlib.sha256(data).hexdigest()!=r['source_sha256']: raise ValueError('Octets modifiés')
                if mode=='RGB' and np.array_equal(arr[:,:,0],arr[:,:,1]) and np.array_equal(arr[:,:,0],arr[:,:,2]):
                    equal+=1; r['pixel_hash']=audit_pixels(arr[:,:,0])['pixel_hash']
                else: different+=1
        if i!=len(group): raise ValueError('Inventaire shard modifié')
    for r in rows:
        r['reasons']=[x for x in r['reasons'] if x not in ('duplicate_redundant','duplicate_unresolved')]; r['duplicate_cluster_id']=None
    resolve_duplicates(rows)
    report={'scope':'aggregate_preview_only','operational_admission':False,'worklist_sha256':hashlib.sha256(raw).hexdigest(),'chexpert_rgb_equal_channels':equal,'chexpert_other_profiles':different,'duplicate_groups':len({r['duplicate_cluster_id'] for r in rows if r['duplicate_cluster_id']})}
    # Count distinct sources per cluster without exposing identities.
    clusters={}
    for r in rows:
        if r['duplicate_cluster_id']: clusters.setdefault(r['duplicate_cluster_id'],set()).add(r['source'])
    report['cross_source_duplicate_groups']=sum(len(s)>1 for s in clusters.values())
    report['mono']=preview(rows,{'rsna'}); report['multi']=preview(rows,{'rsna','chexpert'})
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
