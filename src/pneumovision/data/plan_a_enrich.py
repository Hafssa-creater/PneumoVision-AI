"""Build reviewed internal canonical rows from source metadata and the existing worklist.
No new selection or EDA. Requires a signed source-level review and exact input digests.
"""
from collections import defaultdict
from pathlib import Path
import hashlib, json, math
from io import BytesIO
from .plan_a_builder import (require, local, digest, BASE_USES, Rights, SYMBOLS, REASONS, reconcile)
from .plan_a_authority import utc
from .release_io import sha256_file
from .build_worklist import opaque
from .chexpert import LABELS, candidate, train_key, state
from .validate import valid_box, audit_pixels

RSNA_BASE='bronze/rsna/stage_2/'
CHEX_BASE='tmp/chexpert_v1/'
PATHS={'classes':RSNA_BASE+'stage_2_detailed_class_info.csv','targets':RSNA_BASE+'stage_2_train_labels.csv',
       'nih_mapping':'metadata/rsna/pneumonia-challenge-dataset-mappings_2018.json','nih_metadata':'metadata/rsna/Data_Entry_2017_v2020.csv',
       'chex_meta':CHEX_BASE+'chexpert_metadata.csv','chex_labels':CHEX_BASE+'impression_fixed.json'}
FLAG_MAP={'annotation_failure':'label_conflict','grouping_unresolved':'grouping_unresolved',
          'age_ineligible_or_unknown':'age_unknown','age_review':'age_unknown','projection_ineligible':'projection_ineligible',
          'quality_failure':'quality_failure','decode_or_read_failure':'decode_error','unmatched_metadata_or_label':'label_missing',
          'mapping_unknown':'label_missing','mapping_conflict':'label_conflict','mapping_uncertain':'label_uncertain',
          'mapping_review_cooccurrence':'label_non_comparable','mapping_non_comparable':'label_non_comparable',
          'duplicate_unresolved':'duplicate_unresolved','duplicate_redundant':'duplicate_redundant'}

def reason_flags(w):
    require(all(x in FLAG_MAP for x in w['reasons']),'Unmapped candidate reason; review required')
    return set(FLAG_MAP[x] for x in w['reasons'])

def asset(root, review, rights, name, path=None, *, stage_only=False):
    a=review['assets'][name]
    require(all(a.get(k) for k in ('source','source_release','license_ref','access_ref','source_ref')),'Incomplete source provenance')
    require(not stage_only or (a['source']=='rsna' and name in ('classes','targets','nih_mapping','nih_metadata','rsna_pixels')),'Invalid staging asset')
    rights.check(a,BASE_USES+('acquisition',) if stage_only else BASE_USES+('training','evaluation'))
    if path:
        require(a.get('path')==path and digest(a.get('sha256')) and sha256_file(local(root,path))==a['sha256'],'Source asset hash mismatch')
    return a

def label_prov(a, ref, method):
    return dict(annotation_ref=ref,source=a['source'],source_release=a['source_release'],access_ref=a['access_ref'],annotation_path=a['path'],annotation_sha256=a['sha256'],annotation_release=a['annotation_release'],annotation_locator=None,method=method,license_ref=a['license_ref'],source_ref=a['source_ref'])

def original(ref,name,raw,st,box_index=None):
    return dict(annotation_ref=ref,name=name,raw_value=raw,state=st,reader_ref=None,box_index=box_index)

def common(w,a,r,fmt,size,path,rights,projection,age,labels,prov,fields,extra, *, stage_only=False):
    reasons=reason_flags(w)|set(extra.get('reasons',[]))
    require(reasons<=REASONS,'Invalid reviewed exclusion')
    if 'other_documented' in reasons: require(extra.get('audit_ref'),'Other exclusion lacks audit reference')
    if age!='adult': reasons.add('age_ineligible' if age=='non_adult' else 'age_unknown')
    if projection not in ('AP','PA'): reasons.add('projection_ineligible')
    if not w.get('patient_group_candidate'): reasons.add('grouping_unresolved')
    if not labels or not prov or w.get('candidate_symbol') not in SYMBOLS: reasons.add('label_non_comparable')
    require(not extra.get('reasons') or extra.get('audit_ref'),'Reviewed exclusion lacks audit reference')
    return dict(image_id=w['image_id'],source=w['source'],source_release=a['source_release'],source_image_id=None,study_id=None,
        image_path=path,source_sha256=w['source_sha256'],file_size_bytes=size,source_format=fmt,source_partition='train',source_ref=a['source_ref'],
        acquired_at=None if stage_only and a['acquired_at'] is None else utc(a['acquired_at']),license_ref=a['license_ref'],usage_policy=rights.check(a,BASE_USES)['usage_policy'],access_ref=a['access_ref'],
        silver_revision=r['silver_revision'],patient_group_id=w.get('patient_group_candidate'),
        patient_grouping_confidence='verified_patient' if w.get('patient_group_candidate') else 'unknown',projection=projection,age_status=age,
        height=w['height'],width=w['width'],pixel_hash=w['pixel_hash'],duplicate_cluster_id=w['duplicate_cluster_id'],
        quality_status='pass' if not reasons else ('fail' if reasons&{'decode_error','quality_failure','format_unsupported'} else 'review'),
        original_labels=labels or None,label_provenance=prov or None,harmonized_label_candidate=w.get('candidate_symbol'),
        harmonized_label=None if reasons else SYMBOLS.index(w['candidate_symbol']),label_status='excluded' if reasons else 'confirmed',
        mapping_version=r['mapping_version'],boxes=fields.pop('boxes',None),exclusion_reason=sorted(reasons),**fields)

def age_status(value):
    try:
        x=float(value)
        return ('adult' if x>=18 else 'non_adult') if math.isfinite(x) and 0<=x<=120 and x.is_integer() else 'unknown'
    except (TypeError,ValueError): return 'unknown'

def rsna_rows(root,worklist,review,rights,secret,extra,assets, *, stage_only=False):
    import pandas as pd
    import pydicom
    from ..inference.preprocessing import decode_rsna_candidate
    from .rsna import load_rsna_candidates,compare_age
    a=asset(root,review,rights,'rsna_pixels',stage_only=stage_only)
    require(a['source']=='rsna','Wrong RSNA source')
    table=load_rsna_candidates(root)
    meta={r['key']:r for r in table.to_dict('records')}
    classes=pd.read_csv(local(root,PATHS['classes']),dtype=str,keep_default_na=False).groupby('patientId',sort=False)
    targets=pd.read_csv(local(root,PATHS['targets']),dtype=str,keep_default_na=False).groupby('patientId',sort=False)
    cprov=label_prov(assets['classes'],'rsna-class','challenge'); tprov=label_prov(assets['targets'],'rsna-target','challenge')
    for w in worklist:
        if w['source']!='rsna': continue
        p=local(root,w['image_path_private']); key=p.stem; m=meta[key]
        require(opaque(secret,'rsna','image',key)==w['image_id'],'RSNA ID mismatch')
        patient=opaque(secret,'rsna','patient',str(m['Patient ID'])) if m['patient_present'] else None
        require(patient==w['patient_group_candidate'],'RSNA patient group mismatch')
        require(p.stat().st_size>0 and sha256_file(p)==w['source_sha256'],'RSNA original changed')
        labels=[]; prov=[]; boxes=[]; reasons=set()
        if key in classes.groups:
            for v in classes.get_group(key)['class']:
                labels.append(original('rsna-class','class',v,'categorical'))
            prov.append(cprov)
        if key in targets.groups:
            for x in targets.get_group(key).to_dict('records'):
                v=x['Target']; bi=None
                if v=='1':
                    if valid_box(x['x'],x['y'],x['width'],x['height'],w['width'],w['height']):
                        bx,by,bw,bh=map(float,(x['x'],x['y'],x['width'],x['height'])); bi=len(boxes)
                        boxes.append(dict(x_min=bx,y_min=by,x_max=bx+bw,y_max=by+bh,annotation_ref='rsna-target',label_name='Target'))
                    else: reasons.add('label_conflict')
                labels.append(original('rsna-target','Target',v,{'0':'negative','1':'positive'}.get(v,'unknown'),bi))
            prov.append(tprov)
        f={k:None for k in ('samples_per_pixel','number_of_frames','bits_allocated','bits_stored','pixel_representation','photometric_interpretation','transfer_syntax_uid','decoded_dtype')}
        # No new candidate audit: recover missing canonical fields and verify the existing pixel identity.
        if 'decode_or_read_failure' not in w['reasons']:
            ds=pydicom.dcmread(p,stop_before_pixels=True)
            arr,raw_age,projection=decode_rsna_candidate(p)
            projection=projection if projection in ('AP','PA') else 'unknown'
            require(audit_pixels(arr)['pixel_hash']==w['pixel_hash'] and (w['height'] is None or arr.shape==(w['height'],w['width'])) and projection==w.get('projection'),'RSNA decoded evidence changed')
            if w['height'] is None: w=dict(w,height=int(arr.shape[0]),width=int(arr.shape[1]))
            require(compare_age(raw_age,m['nih_age'])==w.get('age_comparison'),'RSNA age evidence changed')
            f=dict(samples_per_pixel=int(ds.SamplesPerPixel),number_of_frames=int(getattr(ds,'NumberOfFrames',1)),bits_allocated=int(ds.BitsAllocated),bits_stored=int(ds.BitsStored),pixel_representation=int(ds.PixelRepresentation),photometric_interpretation=str(ds.PhotometricInterpretation),transfer_syntax_uid=str(ds.file_meta.TransferSyntaxUID),decoded_dtype=str(arr.dtype))
        else: projection=w.get('projection','unknown')
        expected=SYMBOLS[int(m['candidate_label'])] if m['annotation_ok'] else None
        require(expected==w['candidate_symbol'],'RSNA annotation mapping changed')
        f['boxes']=boxes if prov and 'label_conflict' not in reasons else None
        if f['boxes'] is None:
            for label in labels: label['box_index']=None
        e=dict(extra.get(w['image_id'],{})); e['reasons']=sorted(set(e.get('reasons',[]))|reasons)
        if reasons and not e.get('audit_ref'): e['audit_ref']=review['scientific_review_ref']
        age=age_status(m['nih_age']) if w.get('age_comparison') in ('equal_numeric','different_same_population') else 'unknown'
        yield common(w,a,review,'dicom',p.stat().st_size,w['image_path_private'],rights,projection,age,labels,prov,f,e,stage_only=stage_only)

def chex_rows(root,worklist,review,rights,secret,extra,assets):
    import numpy as np
    import pandas as pd
    import pyarrow.parquet as pq
    from PIL import Image
    from .plan_a_builder import verify_object
    rsna_pixel_hashes={w['pixel_hash'] for w in worklist if w['source']=='rsna' and w['pixel_hash']}
    metas=pd.read_csv(local(root,PATHS['chex_meta']),dtype='string')
    groups=defaultdict(dict)
    for w in worklist:
        if w['source']=='chexpert':
            require(w['image_path_private'].startswith(CHEX_BASE),'Unexpected CheXpert shard')
            group=groups[w['image_path_private']]; i=w['container_row']; require(type(i) is int and i>=0 and i not in group,'Duplicate shard row'); group[i]=w
    keys=set()
    # Only read path columns after asset-level approval; no test split accepted.
    for shard,indices in groups.items():
        a=asset(root,review,rights,shard,shard); require(a['source']=='chexpert','Wrong CheXpert source')
        pf=pq.ParquetFile(local(root,shard))
        shard_keys=[train_key(x) for x in pf.read(columns=['path']).column(0).to_pylist()]
        require(None not in shard_keys and len(shard_keys)==len(set(shard_keys)) and not keys.intersection(shard_keys) and set(indices)==set(range(len(shard_keys))),'Shard inventory changed')
        keys.update(shard_keys)
    metas['key']=metas.path_to_image.map(train_key); metas=metas[metas.key.isin(keys)]
    require(not metas.key.duplicated().any(),'Duplicate CheXpert metadata'); metadata=metas.set_index('key').to_dict('index')
    labels={}
    with local(root,PATHS['chex_labels']).open(encoding='utf-8-sig') as f:
        for line in f:
            if not line.strip(): continue
            obj=json.loads(line); key=train_key(obj.get('path_to_image'))
            if key in keys:
                require(key not in labels,'Duplicate CheXpert annotation'); labels[key]={k:obj.get(k) for k in LABELS}
    pprov=label_prov(assets['chex_labels'],'chexpert-labels','report_derived')
    max_new=review['max_new_bytes']; require(type(max_new) is int and max_new>=0,'Invalid budget'); total=0
    for shard,indices in groups.items():
        a=review['assets'][shard]; offset=0
        for batch in pq.ParquetFile(local(root,shard)).iter_batches(batch_size=8,columns=['path','image']):
            for j,obj in enumerate(batch.to_pylist()):
                w=indices[offset+j]; key=train_key(obj['path']); m=metadata.get(key); lab=labels.get(key)
                require(key and opaque(secret,'chexpert','image',key)==w['image_id'],'CheXpert HMAC mismatch')
                patient=opaque(secret,'chexpert','patient',str(m['deid_patient_id']).strip()) if m and pd.notna(m['deid_patient_id']) and str(m['deid_patient_id']).strip() else None
                require(patient==w['patient_group_candidate'],'CheXpert group mismatch')
                result=candidate(lab,ignore_devices=True) if lab is not None else None
                require((SYMBOLS[int(result)] if result in ('0','1','2') else None)==w['candidate_symbol'],'CheXpert annotation mapping changed')
                raw=obj['image'].get('bytes') if isinstance(obj['image'],dict) else obj['image']
                require(isinstance(raw,bytes) and raw and hashlib.sha256(raw).hexdigest()==w['source_sha256'],'CheXpert embedded bytes changed')
                fields={k:None for k in ('samples_per_pixel','number_of_frames','bits_allocated','bits_stored','pixel_representation','photometric_interpretation','transfer_syntax_uid','decoded_dtype')}
                fmt='unknown'; reasons=set()
                if 'decode_or_read_failure' not in w['reasons']:
                    with Image.open(BytesIO(raw)) as im:
                        fmt=im.format.lower(); arr=np.array(im); fields.update(samples_per_pixel=arr.shape[2] if arr.ndim==3 else 1,number_of_frames=getattr(im,'n_frames',1),decoded_dtype=str(arr.dtype))
                    require(fmt in ('png','jpeg') and (w['height'] is None or arr.shape[:2]==(w['height'],w['width'])) and audit_pixels(arr)['pixel_hash']==w['pixel_hash'],'CheXpert pixel evidence changed')
                    if w['height'] is None: w=dict(w,height=int(arr.shape[0]),width=int(arr.shape[1]))
                    if arr.ndim==3:
                        require(arr.shape[2]==3 and np.array_equal(arr[:,:,0],arr[:,:,1]) and np.array_equal(arr[:,:,0],arr[:,:,2]),'Unequal RGB')
                        if audit_pixels(arr[:,:,0])['pixel_hash'] in rsna_pixel_hashes:
                            require(bool(extra.get(w['image_id'],{}).get('reasons')),'Cross-source grayscale identity requires reviewed exclusion')
                projection=str(m['ap_pa']).strip().upper() if m and str(m['frontal_lateral']).strip().lower()=='frontal' else 'unknown'
                projection=projection if projection in ('AP','PA') else 'unknown'
                age=age_status(m['age']) if m else 'unknown'
                ls=[original('chexpert-labels',name,None if value is None else str(value),state(value)) for name,value in lab.items()] if lab else []
                # No raw source identifier in the materialization path.
                require('/' not in a['source_release'] and '\\' not in a['source_release'] and a['source_release'] not in ('.','..'),'Source release must be path-safe')
                rel=f"bronze/chexpert/{a['source_release']}/objects/{w['image_id']}.{fmt if fmt!='unknown' else 'bin'}"
                row=common(w,a,review,fmt,len(raw),rel,rights,projection,age,ls,[pprov] if lab else [],fields,extra.get(w['image_id'],{}))
                rights.check(row,BASE_USES)
                p=local(root,rel); p.parent.mkdir(parents=True,exist_ok=True)
                require(total+len(raw)<=max_new,'Materialization budget exceeded (including existing objects)')
                if p.exists(): verify_object(root,row)
                else:
                    import os,shutil
                    require(shutil.disk_usage(p.parent).free>len(raw),'Insufficient disk space')
                    with p.open('xb') as f:
                        try: f.write(raw); f.flush(); os.fsync(f.fileno())
                        except BaseException: f.close(); p.unlink(); raise
                total+=len(raw)
                yield row
            offset+=batch.num_rows
        require(offset==len(indices),'Incomplete shard read')

def enrich(root, worklist, review, rights, secret):
    require(isinstance(secret,bytes) and len(secret)>=32,'Missing original private HMAC key')
    require(all(review.get(k) for k in ('scientific_review_ref','population_review_ref','mapping_review_ref','grouping_review_ref','duplicate_review_ref','storage_review_ref')),'Missing independent review')
    assets={k:asset(root,review,rights,k,v) for k,v in PATHS.items()}
    extra=review.get('extra_exclusions',{})
    require(set(extra)<={w['image_id'] for w in worklist},'Unknown reviewed exclusion')
    rows=list(rsna_rows(root,worklist,review,rights,secret,extra,assets))+list(chex_rows(root,worklist,review,rights,secret,extra,assets))
    return reconcile(worklist,rows)
