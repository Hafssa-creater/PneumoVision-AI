"""Private candidate sampling; no images downloaded, no final labels assigned."""
from pathlib import Path
import hashlib
import json
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'data/tmp/vinbigdata'
SEED = 42
CLASSES = {'Aortic enlargement','Atelectasis','Calcification','Cardiomegaly','Consolidation','ILD','Infiltration','Lung Opacity','No finding','Nodule/Mass','Other lesion','Pleural effusion','Pleural thickening','Pneumothorax','Pulmonary fibrosis'}

def select(df, quota=100):
    required = {'image_id','class_name','class_id','rad_id','x_min','y_min','x_max','y_max'}
    if set(df.columns) != required or df[['image_id','class_name','rad_id','class_id']].isna().any().any():
        raise ValueError('Schema ou identifiants invalides')
    if set(df.class_name) != CLASSES or not df.image_id.map(lambda x: bool(re.fullmatch('[0-9a-f]{32}',str(x)))).all():
        raise ValueError('Categories ou format identifiant invalides')
    if not df.groupby('image_id').rad_id.nunique().eq(3).all():
        raise ValueError('Nombre de lecteurs inattendu')
    v = df.groupby(['image_id','class_name']).rad_id.nunique().unstack(fill_value=0).sort_index()
    normal = v['No finding'].eq(3) & v.drop(columns='No finding').eq(0).all(axis=1)
    opacity = v['Lung Opacity'].ge(2) & v['No finding'].eq(0)
    other = v.drop(columns=['No finding','Lung Opacity']).ge(2).any(axis=1) & v['Lung Opacity'].eq(0) & v['No finding'].eq(0)
    parts=[]
    for name, mask in [('no_finding',normal),('lung_opacity',opacity),('other_positive',other)]:
        print(f'{name}: {int(mask.sum())} candidats')
        if mask.sum()<quota: raise ValueError('Quota impossible')
        s=v.loc[mask].sample(n=quota,random_state=SEED).sort_index()
        parts.append(pd.DataFrame({'image_id':s.index,'stratum':name}))
    result=pd.concat(parts,ignore_index=True)
    if result.image_id.duplicated().any(): raise ValueError('Selection non unique')
    return result

def main():
    source=BASE/'train.csv'; dest=BASE/'selection_candidate.csv'; meta=BASE/'selection_candidate.json'
    if dest.exists() or meta.exists(): raise SystemExit('Selection deja presente : ne pas remplacer sans revue evaluateur.')
    df=pd.read_csv(source,dtype={'image_id':str,'rad_id':str})
    if df.image_id.nunique()!=15000: raise SystemExit('Inventaire inattendu')
    out=select(df)
    payload=out.to_csv(index=False).encode('utf-8')
    dest.write_bytes(payload)
    meta.write_text(json.dumps({'seed':SEED,'quota':100,'pandas_version':pd.__version__,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'selection_sha256':hashlib.sha256(payload).hexdigest(),'status':'candidate_external_only'},indent=2),encoding='utf-8')
    print('Images selectionnees :',len(out)); print(out.stratum.value_counts().to_string()); print('Aucune image telechargee. Selection privee candidate.')

if __name__=='__main__': main()
