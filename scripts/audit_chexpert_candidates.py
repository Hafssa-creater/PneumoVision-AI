"""Read local development subset only; print aggregate candidate audit."""
import argparse
import json
import os
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from pneumovision.data.chexpert import LABELS, train_key, candidate

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--confirm-local-audit', action='store_true')
    args=parser.parse_args()
    if not args.confirm_local_audit: parser.error('Confirmer les droits de lecture locale avant audit.')
    import pandas as pd
    import pyarrow.parquet as pq
    root=Path(os.environ.get('DATA_ROOT','data')).resolve()/'tmp/chexpert_v1'
    keys=[]; excluded=0; shards=0
    for path in sorted(root.rglob('*.parquet')):
        if not path.resolve().is_relative_to(root.resolve()): raise ValueError('Chemin hors source')
        pf=pq.ParquetFile(path)
        if 'path' not in pf.schema_arrow.names: continue
        shards+=1
        for batch in pf.iter_batches(columns=['path']):
            for raw in batch.column(0).to_pylist():
                key=train_key(raw)
                if key is None: excluded+=1
                else: keys.append(key)
    if not keys or len(keys)!=len(set(keys)): raise ValueError('Clés train absentes ou ambiguës')
    wanted=set(keys)
    cols=['path_to_image','frontal_lateral','ap_pa','deid_patient_id','age']
    meta=pd.read_csv(root/'chexpert_metadata.csv',usecols=cols,dtype='string')
    meta['key']=meta.path_to_image.map(train_key)
    meta=meta[meta.key.isin(wanted)].copy()
    labels=[]
    with (root/'impression_fixed.json').open(encoding='utf-8-sig') as stream:
        for line in stream:
            if not line.strip(): continue
            obj=json.loads(line); key=train_key(obj.get('path_to_image'))
            if key in wanted:
                labels.append({'key':key, **{name:obj[name] if name in obj else None for name in LABELS}})
    lab=pd.DataFrame(labels,columns=['key',*LABELS])
    if meta.key.duplicated().any() or lab.key.duplicated().any(): raise ValueError('Annotations ou métadonnées ambiguës')
    joined=meta.merge(lab,on='key',validate='one_to_one')
    ages=pd.to_numeric(joined.age,errors='coerce')
    adults=ages.between(18,120)&ages.mod(1).eq(0)
    frontal=joined.frontal_lateral.str.strip().str.lower().eq('frontal').fillna(False)
    projection=joined.ap_pa.str.strip().str.upper().isin(['AP','PA'])
    patient=joined.deid_patient_id.fillna('').str.strip().ne('')
    eligible=joined[adults&frontal&projection&patient]
    def count(frame,ignore):
        return dict(Counter(candidate(row,ignore) for row in frame[list(LABELS)].to_dict('records')))
    report={'parquet_shards':shards,'train_keys':len(keys),'non_train_or_invalid_keys':excluded,'joined':len(joined),'unmatched_train':len(keys)-len(joined),'adult_numeric_candidates':int(adults.sum()),'frontal_AP_PA':int((frontal&projection).sum()),'missing_patient':int((~patient).sum()),'population_candidates':len(eligible),'strict_all':count(joined,False),'ignore_devices_all':count(joined,True),'strict_population':count(eligible,False),'ignore_devices_population':count(eligible,True),'age_unit_confirmed':False,'operational_admission':False}
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
