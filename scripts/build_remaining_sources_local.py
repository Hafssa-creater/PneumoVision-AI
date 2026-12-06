"""Private candidate staging only; no Gold, no training or evaluation authorization."""
import argparse, csv, hashlib, json, os, re, sys, tempfile, shutil
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
WORKLIST_SHA = 'e7813c7a10708ee174b33215bebe98df7279f1adabd6554776202f09586fd63d'
STRATA = {'no_finding':0,'lung_opacity':1,'other_positive':2}

def require(ok, message):
    if not ok: raise ValueError(message)

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def read_json(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def read_csv(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def age_status(value):
    m=re.fullmatch(r'(\d{3})([DWMY])',str(value).strip())
    if not m: return 'unknown'
    n=int(m[1]); unit=m[2]
    if unit=='Y': return 'adult' if 18<=n<=120 else ('non_adult' if n<18 else 'unknown')
    # DICOM day/week/month ages near adulthood require explicit review.
    if (unit=='M' and n<216) or (unit=='W' and n<939) or (unit=='D' and n<6570): return 'non_adult'
    return 'unknown'

def collision_flags(rows, development):
    counts={k:Counter(r[k] for r in rows if r.get(k)) for k in ('source_sha256','pixel_hash')}
    for r in rows:
        reasons=set(r['scientific_exclusion_reason'])
        for k in counts:
            v=r.get(k)
            if v and (counts[k][v]>1 or v in development[k]): reasons.add('duplicate_unresolved')
        r['scientific_exclusion_reason']=sorted(reasons)
        r['scientific_eligible']=not reasons
        r['exclusion_reason']=sorted(reasons|{'rights_not_established'})
    return rows

def build(root, confirmed):
    import pyarrow as pa
    import pyarrow.parquet as pq
    import pydicom
    from pneumovision.data.plan_a_builder import load_worklist, local
    from pneumovision.data.build_worklist import opaque
    from pneumovision.data.plan_a_external import consensus, decode_external
    require(confirmed,'Confirmation of authorized VinBigData access and private local use required')
    root=Path(root).resolve()
    out=local(root,'metadata/audits/l07/remaining_sources_candidate_v1')
    require(not out.exists(),'Output already exists; no overwrite')
    w=local(root,'tmp/l07_private_worklist/worklist_v2.jsonl')
    require(sha(w)==WORKLIST_SHA,'Worklist changed')
    work=load_worklist(w)
    secret=local(root,'tmp/l07_private_worklist/private_hmac.key').read_bytes()
    require(len(secret)>=32,'Missing private key')
    chex=[r for r in work if r['source']=='chexpert']
    # Only file-level acquisition inventory and existing audit counts. Do not open CheXpert shards,
    # labels or metadata, copy row-level annotations, or materialize derived images.
    rels=['tmp/chexpert_v1/'+n for n in ('chexpert_metadata.csv','impression_fixed.json','train-00002-of-00625.parquet','train-00100-of-00625.parquet','train-00250-of-00625.parquet','train-00400-of-00625.parquet','train-00600-of-00625.parquet')]
    inv=[]
    for rel in rels:
        p=local(root,rel); require(p.is_file(),'CheXpert inventory incomplete')
        inv.append(dict(path=rel,file_size_bytes=p.stat().st_size,sha256=sha(p),scope='acquisition_inventory_only'))
    chex_candidates=sum(not r['reasons'] and bool(r.get('candidate_symbol')) for r in chex)
    require(len(chex)==1803 and chex_candidates==182,'CheXpert audit counts changed')
    print('CheXpert: inventaire prive, 7 fichiers; revue existante conservee, Silver bloque par les droits.',flush=True)
    base='tmp/vinbigdata/'
    sel=local(root,base+'selection_candidate.csv'); ann=local(root,base+'train.csv')
    meta=read_json(local(root,base+'selection_candidate.json'))
    require(sha(sel)==meta['selection_sha256'] and sha(ann)==meta['source_sha256'],'VinBigData selection or annotations changed')
    selection=read_csv(sel); ids={r['image_id'] for r in selection}
    require(len(selection)==len(ids)==300 and Counter(r['stratum'] for r in selection)==Counter({k:100 for k in STRATA}),'Selection quotas changed')
    require(all(re.fullmatch('[0-9a-f]{32}',i) for i in ids),'Invalid source ID')
    ledger=read_json(local(root,base+'download_integrity.json'))
    annotations=defaultdict(list)
    for a in read_csv(ann):
        if a['image_id'] in ids: annotations[a['image_id']].append(a)
    require(set(annotations)==ids,'Missing annotations')
    dev={k:{r[k] for r in work if r.get(k)} for k in ('source_sha256','pixel_hash')}
    rows=[]
    for i,s in enumerate(selection,1):
        sid=s['image_id']; rel=base+'images/'+sid+'.dicom'; p=local(root,rel)
        require(p.is_file() and p.stat().st_size<=128*1024**2,'Invalid VinBigData file')
        raw=p.read_bytes(); h=hashlib.sha256(raw).hexdigest(); require(h==ledger.get(sid),'Acquisition integrity mismatch')
        label=consensus(annotations[sid]); require(label==STRATA[s['stratum']],'Consensus changed')
        reasons=set(); age='unknown'; projection='unknown'; pixel=None; height=None; width=None; decode_ok=False
        try:
            ds=pydicom.dcmread(p,stop_before_pixels=True)
            age=age_status(ds.get('PatientAge',''))
            projection=str(ds.get('ViewPosition','')).strip().upper()
            if projection not in ('AP','PA'): projection='unknown'
        except Exception: reasons.add('decode_error')
        if age!='adult': reasons.add('age_ineligible' if age=='non_adult' else 'age_unknown')
        if projection=='unknown': reasons.add('projection_ineligible')
        try:
            _,fields=decode_external(raw)
            pixel=fields['pixel_hash']; height=fields['height']; width=fields['width']; decode_ok=True
        except Exception: reasons.add('decode_or_profile_unsupported')
        if decode_ok:
            for a in annotations[sid]:
                coords=[a[k] for k in ('x_min','y_min','x_max','y_max')]
                try:
                    if a['class_name']=='No finding': require(all(v=='' for v in coords),'Unexpected normal box')
                    else:
                        x,y,x2,y2=map(float,coords); require(0<=x<x2<=width and 0<=y<y2<=height,'Invalid box')
                except (ValueError,TypeError): reasons.add('label_conflict')
        rows.append(dict(image_id=opaque(secret,'vinbigdata','image',sid),source='vinbigdata',source_partition='train',image_path=rel,source_sha256=h,file_size_bytes=len(raw),pixel_hash=pixel,height=height,width=width,projection=projection,age_status=age,patient_group_id=None,patient_grouping_confidence='unknown',candidate_label=label,scientific_exclusion_reason=sorted(reasons),decode_profile_pass=decode_ok,external_only=True,operational_admission=False))
        if i%50==0: print(f'VinBigData: {i}/300',flush=True)
    collision_flags(rows,dev)
    eligible=[r for r in rows if r['scientific_eligible']]
    report=dict(status='remaining_sources_candidate_only',plan_target='A',training_ready=False,external_evaluation=False,chexpert=dict(files=len(inv),previous_inventory=len(chex),previous_candidates=chex_candidates,silver_created=False,reason='training/preprocessing/derived-data rights unresolved'),vinbigdata=dict(inventory=len(rows),scientific_candidates=len(eligible),excluded=len(rows)-len(eligible),candidate_classes=dict(Counter(r['candidate_label'] for r in eligible)),age_status=dict(Counter(r['age_status'] for r in rows)),projection=dict(Counter(r['projection'] for r in rows)),decode_profile_pass=sum(r['decode_profile_pass'] for r in rows),exclusion_reasons=dict(Counter(x for r in rows for x in r['scientific_exclusion_reason'])),patient_independence_verified=False,evaluation_unit='image',operational_eligible=0),pending=['CheXpert rights and canonical Silver','VinBigData eligible class coverage and population/decode review','final RSNA rights','cross-source review','Gold and actual test isolation'])
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.remaining-',dir=out.parent))
    try:
        pq.write_table(pa.Table.from_pylist(inv),tmp/'chexpert_acquisition_inventory.parquet')
        table=pa.Table.from_pylist(rows)
        pq.write_table(table.select(['image_id','source','source_partition','image_path','source_sha256','file_size_bytes']),tmp/'vinbigdata_bronze_candidate.parquet')
        pq.write_table(table,tmp/'vinbigdata_silver_candidate.parquet')
        for p in tmp.glob('*.parquet'): report[p.stem+'_sha256']=sha(p)
        (tmp/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        require(not out.exists(),'Output exists'); tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data'))
    ap.add_argument('--confirm-vinbigdata-private-local',action='store_true',help='Confirm your authorized Kaggle acquisition and private noncommercial local research use, no unauthorized sharing.')
    a=ap.parse_args()
    try: print(json.dumps(build(a.data_root,a.confirm_vinbigdata_private_local),indent=2))
    except Exception as e:
        print('Staging stopped:',type(e).__name__,file=sys.stderr); return 1
    return 0
if __name__=='__main__': sys.exit(main())
