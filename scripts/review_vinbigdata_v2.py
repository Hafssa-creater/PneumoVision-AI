"""Private VinBigData candidate review, no operational admission or evaluation."""
import argparse, hashlib, json, os, sys, tempfile, shutil
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
SOURCE_URL = 'https://www.kaggle.com/competitions/vinbigdata-chest-xray-abnormalities-detection/data'
PREVIOUS_SHA = '12e6e5c4e503a935b9812f56bb5a43dc7e7035acb3174de6d51cedce4fa9201b'
WORKLIST_SHA = 'e7813c7a10708ee174b33215bebe98df7279f1adabd6554776202f09586fd63d'
PROFILE = 'vinbig_stored_mono_minmax_candidate_v2'


def require(ok, message):
    if not ok: raise ValueError(message)


def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def normalize_polarity(ds, raw):
    """Integer pixels for the existing minmax transform; raw hash stays separate."""
    a = np.asarray(raw)
    h, w = int(ds.Rows), int(ds.Columns)
    require(0 < h <= 4096 and 0 < w <= 4096 and a.shape == (h,w), 'dimensions')
    photo = str(ds.PhotometricInterpretation)
    require(photo in ('MONOCHROME1','MONOCHROME2'), 'photometry')
    require(int(ds.SamplesPerPixel)==1 and int(ds.get('NumberOfFrames',1))==1, 'frames')
    bits = int(ds.BitsStored)
    require(int(ds.BitsAllocated)==16 and 0<bits<=16 and int(ds.HighBit)==bits-1 and int(ds.PixelRepresentation)==0 and a.dtype.kind=='u', 'bit_layout')
    require(int(a.max()) < (1<<bits), 'pixel_range')
    require(float(ds.get('RescaleSlope',1))==1 and float(ds.get('RescaleIntercept',0))==0, 'rescale')
    require(not any(k in ds for k in ('ModalityLUTSequence','PresentationLUTSequence','RealWorldValueMappingSequence','ModalityLUTType','VOILUTSequence')), 'unsupported_lut')
    # WindowCenter/Width are not applied: fixed stored-pixel minmax for research, not clinical rendering.
    shape = str(ds.get('PresentationLUTShape','')).strip().upper()
    require(shape in ('', 'INVERSE' if photo=='MONOCHROME1' else 'IDENTITY'), 'presentation')
    valid = np.ones(a.shape, dtype=bool)
    if 'PixelPaddingValue' in ds:
        pad = int(ds.PixelPaddingValue)
        end = int(ds.get('PixelPaddingRangeLimit',pad))
        valid = ~((a>=min(pad,end)) & (a<=max(pad,end)))
    else:
        require('PixelPaddingRangeLimit' not in ds, 'padding')
    require(bool(valid.any()), 'padding_only')
    lo, hi = int(a[valid].min()), int(a[valid].max())
    require(hi>lo, 'constant')
    out = a.astype(np.int64)
    if photo=='MONOCHROME1': out=hi-out
    else: out=out-lo
    out[~valid]=0
    return out.astype(np.uint16)


def run(root, confirmed):
    import pyarrow as pa
    import pyarrow.parquet as pq
    import pydicom
    from pneumovision.data.plan_a_builder import local, load_worklist
    from pneumovision.data.validate import audit_pixels
    from pneumovision.data.build_worklist import opaque
    from pneumovision.data.plan_a_external import consensus
    from build_remaining_sources_local import read_json, read_csv, collision_flags, STRATA
    require(confirmed, 'Authorized private local research confirmation required')
    root = Path(root).resolve()
    base = 'tmp/vinbigdata/'
    previous = local(root,'metadata/audits/l07/remaining_sources_candidate_v1/vinbigdata_silver_candidate.parquet')
    require(sha(previous)==PREVIOUS_SHA, 'Previous Silver integrity')
    out=local(root,'metadata/audits/l07/vinbigdata_candidate_v2')
    require(not out.exists(), 'Output already exists; no overwrite')
    work=load_worklist(local(root,'tmp/l07_private_worklist/worklist_v2.jsonl'), WORKLIST_SHA)
    secret=local(root,'tmp/l07_private_worklist/private_hmac.key').read_bytes()
    require(len(secret)>=32, 'Private key')
    sel=local(root,base+'selection_candidate.csv'); ann=local(root,base+'train.csv')
    meta=read_json(local(root,base+'selection_candidate.json'))
    require(sha(sel)==meta['selection_sha256'] and sha(ann)==meta['source_sha256'], 'Selection integrity')
    selection=read_csv(sel); ids={s['image_id'] for s in selection}
    require(len(selection)==len(ids)==300 and Counter(s['stratum'] for s in selection)==Counter({k:100 for k in STRATA}), 'Selection changed')
    ledger=read_json(local(root,base+'download_integrity.json'))
    groups=defaultdict(list)
    for a in read_csv(ann):
        if a['image_id'] in ids: groups[a['image_id']].append(a)
    require(set(groups)==ids, 'Missing annotations')
    rows=pq.read_table(previous).to_pylist(); by_id={r['image_id']:r for r in rows}
    require(len(rows)==len(by_id)==300, 'Previous inventory changed')
    result=[]; failures=Counter()
    for i,s in enumerate(selection,1):
        sid=s['image_id']; row=dict(by_id[opaque(secret,'vinbigdata','image',sid)])
        rel=base+'images/'+sid+'.dicom'; p=local(root,rel)
        require(row['image_path']==rel and p.stat().st_size==row['file_size_bytes'] and p.stat().st_size<=128*1024**2 and sha(p)==ledger[sid]==row['source_sha256'], 'Original changed')
        require(consensus(groups[sid])==row['candidate_label']==STRATA[s['stratum']], 'Consensus changed')
        reasons=set(row['scientific_exclusion_reason'])-{'decode_or_profile_unsupported','projection_ineligible','duplicate_unresolved','label_conflict'}
        row.update(pixel_hash=None,height=None,width=None,decode_profile_pass=False,projection_evidence='not_established',decode_profile=PROFILE)
        try:
            ds=pydicom.dcmread(p)
            syntax=str(ds.file_meta.TransferSyntaxUID)
            require(syntax in ('1.2.840.10008.1.2','1.2.840.10008.1.2.1','1.2.840.10008.1.2.4.90'), 'transfer_syntax')
            a=ds.pixel_array
            normalize_polarity(ds,a)
            qc=audit_pixels(a); require(qc['constant'] is False and qc['pixel_hash'], 'raw_pixels')
            row.update(pixel_hash=qc['pixel_hash'],height=int(a.shape[0]),width=int(a.shape[1]),decode_profile_pass=True)
        except Exception as e:
            failures[str(e) if isinstance(e,ValueError) and str(e) in {'dimensions','photometry','frames','bit_layout','pixel_range','rescale','unsupported_lut','presentation','padding','padding_only','constant','transfer_syntax','raw_pixels'} else type(e).__name__]+=1
            reasons.add('decode_or_profile_unsupported')
        if row['decode_profile_pass']:
            for a in groups[sid]:
                coords=[a[k] for k in ('x_min','y_min','x_max','y_max')]
                try:
                    if a['class_name']=='No finding': require(all(v=='' for v in coords),'normal box')
                    else:
                        x,y,x2,y2=map(float,coords); require(0<=x<x2<=row['width'] and 0<=y<y2<=row['height'],'box')
                except (ValueError,TypeError): reasons.add('label_conflict')
        if row['projection']=='unknown':
            # Kaggle describes this release as PA; individual header remains unknown.
            row['projection_evidence']='source_level_PA_only'
        elif row['projection'] not in ('AP','PA'): reasons.add('projection_ineligible')
        row['scientific_exclusion_reason']=sorted(reasons)
        row['operational_admission']=False
        result.append(row)
        if i%50==0: print(f'VinBigData V2: {i}/300',flush=True)
    development={k:{r[k] for r in work if r.get(k)} for k in ('source_sha256','pixel_hash')}
    collision_flags(result,development)
    for r in result:
        r['conditional_scientific_eligible']=r.pop('scientific_eligible')
        r['scientific_eligible']=False  # protocol change still pending
    eligible=[r for r in result if r['conditional_scientific_eligible']]
    classes=Counter(r['candidate_label'] for r in eligible)
    report=dict(status='vinbigdata_v2_conditional_candidate_only',plan_target='A',training_ready=False,external_evaluation=False,inventory=len(result),conditional_candidates=len(eligible),excluded=len(result)-len(eligible),candidate_classes=dict(classes),all_three_classes_present=set(classes)=={0,1,2},decode_profile_pass=sum(r['decode_profile_pass'] for r in result),decode_failures=dict(failures),exclusion_reasons=dict(Counter(x for r in result for x in r['scientific_exclusion_reason'])),projection_source=SOURCE_URL,projection_individual_unknown=sum(r['projection']=='unknown' for r in result),patient_independence_verified=False,evaluation_unit='image',operational_eligible=0,input_sha256=PREVIOUS_SHA,pending=['approve source-level projection rule and stored-pixel profile','canonical external Silver and reader integration','CheXpert rights and Silver','final RSNA rights and Gold isolation'])
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.vinbig-v2-',dir=out.parent))
    try:
        table=pa.Table.from_pylist(result); target=tmp/'vinbigdata_silver_candidate_v2.parquet'; pq.write_table(table,target)
        require(pq.read_table(target).equals(table), 'Parquet roundtrip')
        report['output_sha256']=sha(target)
        (tmp/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        require(not out.exists(),'Output exists'); tmp.rename(out)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return report


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--data-root',default=os.environ.get('DATA_ROOT','data')); ap.add_argument('--confirm-vinbigdata-private-local',action='store_true'); args=ap.parse_args()
    try: print(json.dumps(run(args.data_root,args.confirm_vinbigdata_private_local),indent=2))
    except Exception as e:
        print('VinBigData V2 stopped:',type(e).__name__,file=sys.stderr); sys.exit(1)
