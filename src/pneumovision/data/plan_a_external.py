"""Evaluator-only VinBigData builder and reader; no grant of rights or patient identity."""
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path
import hashlib, math, re
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from .plan_a_builder import require, local, BASE_USES, validate_silver, REASONS, digest
from .plan_a_authority import Authority, utc, read_json
from .plan_a_release import require_scope, check_commit, read_configs, registry, verify_sources, verify_frozen, read_table, token
from .release_io import sha256_file
from .build_worklist import opaque
from .validate import audit_pixels
from .real_dataset import SUPPORTED_RECIPE
from .dataset import METADATA_KEYS
from .l07_preview import SYMBOLS
from .external_protocol import protocol, IMAGE_POLICY, PATIENT_POLICY, V2
from .vinbig_profile_v2 import normalize_polarity, SYNTAXES
from ..inference.candidate_transform import transform_candidate_pixels

PROFILE = 'vinbig_native_mono_no_lut_v1'
RULE = 'vinbig_three_reader_consensus_v1'
CLASSES = ('Aortic enlargement','Atelectasis','Calcification','Cardiomegaly','Consolidation','ILD','Infiltration','Lung Opacity','Nodule/Mass','Other lesion','Pleural effusion','Pleural thickening','Pneumothorax','Pulmonary fibrosis','No finding')
STRATA = {'no_finding':0,'lung_opacity':1,'other_positive':2}


def consensus(rows):
    """Conservative candidate mapping of observed labels, not clinical truth."""
    votes=defaultdict(set); readers=set()
    for r in rows:
        name=r['class_name']; reader=r['rad_id']
        require(name in CLASSES and isinstance(reader,str) and bool(reader.strip()),'Invalid annotation')
        require(str(r['class_id'])==str(CLASSES.index(name)),'Invalid class ID')
        votes[name].add(reader); readers.add(reader)
    require(len(readers)==3,'Expected three distinct readers')
    if len(votes['No finding'])==3 and not any(votes[n] for n in CLASSES[:-1]): return 0
    if votes['No finding']: return None
    if len(votes['Lung Opacity'])>=2: return 1
    if not votes['Lung Opacity'] and any(len(votes[n])>=2 for n in CLASSES[:-1] if n!='Lung Opacity'): return 2
    return None


def decode_external(raw):
    """Narrow candidate profile; rejects unsupported DICOM transformations."""
    import pydicom
    require(isinstance(raw,bytes) and 0<len(raw)<=128*1024**2,'Invalid DICOM size')
    ds=pydicom.dcmread(BytesIO(raw))
    syntax=str(ds.file_meta.TransferSyntaxUID); photo=str(ds.PhotometricInterpretation)
    require(syntax in ('1.2.840.10008.1.2','1.2.840.10008.1.2.1') and photo in ('MONOCHROME1','MONOCHROME2'),'Unsupported external transfer syntax or photometry')
    h,w=int(ds.Rows),int(ds.Columns)
    require(0<h<=4096 and 0<w<=4096 and int(ds.SamplesPerPixel)==1 and int(ds.get('NumberOfFrames',1))==1,'Unsupported external dimensions')
    require(int(ds.BitsAllocated) in (8,16) and 0<int(ds.BitsStored)<=int(ds.BitsAllocated) and int(ds.PixelRepresentation) in (0,1) and int(ds.HighBit)==int(ds.BitsStored)-1,'Unsupported bit layout')
    require(not any(k in ds for k in ('PixelPaddingValue','PixelPaddingRangeLimit','ModalityLUTSequence','VOILUTSequence','WindowCenter','WindowWidth','PresentationLUTShape','PresentationLUTSequence','RealWorldValueMappingSequence','ModalityLUTType')),'Unsupported DICOM transformation')
    require(float(ds.get('RescaleSlope',1))==1 and float(ds.get('RescaleIntercept',0))==0,'Nonidentity modality transformation')
    a=ds.pixel_array
    require(a.shape==(h,w) and a.dtype.kind in 'ui','Invalid decoded pixels')
    qc=audit_pixels(a); require(qc['constant'] is False and digest(qc['pixel_hash']),'Constant or invalid pixels')
    fields=dict(height=h,width=w,samples_per_pixel=1,number_of_frames=1,bits_allocated=int(ds.BitsAllocated),bits_stored=int(ds.BitsStored),pixel_representation=int(ds.PixelRepresentation),photometric_interpretation=photo,transfer_syntax_uid=syntax,decoded_dtype=str(a.dtype),pixel_hash=qc['pixel_hash'])
    # Use signed integer arithmetic to avoid unsigned wraparound. Hash raw decoded pixels before inversion.
    if photo=='MONOCHROME1':
        a=a.astype(np.int64); a=int(a.max())+int(a.min())-a
    return a,fields


def decode_external_v2(raw):
    """Same V2 stored-pixel recipe as the approved scientific stage."""
    import pydicom
    require(isinstance(raw,bytes) and 0<len(raw)<=128*1024**2,'Invalid DICOM size')
    ds=pydicom.dcmread(BytesIO(raw))
    syntax=str(ds.file_meta.TransferSyntaxUID)
    require(syntax in SYNTAXES,'Unsupported external transfer syntax')
    require(0<int(ds.Rows)<=4096 and 0<int(ds.Columns)<=4096,'Unsupported dimensions')
    a=ds.pixel_array
    normalized=normalize_polarity(ds,a)
    qc=audit_pixels(a); require(qc['constant'] is False and digest(qc['pixel_hash']),'Invalid raw pixels')
    fields=dict(height=int(ds.Rows),width=int(ds.Columns),samples_per_pixel=1,number_of_frames=1,bits_allocated=int(ds.BitsAllocated),bits_stored=int(ds.BitsStored),pixel_representation=int(ds.PixelRepresentation),photometric_interpretation=str(ds.PhotometricInterpretation),transfer_syntax_uid=syntax,decoded_dtype=str(a.dtype),pixel_hash=qc['pixel_hash'])
    return normalized,fields


def annotation_objects(rows, asset, secret, width=None, height=None):
    labels=[]; boxes=[]; ref='vinbigdata-train-annotations'
    for r in rows:
        name=r['class_name']; idx=None
        coords=[r[k] for k in ('x_min','y_min','x_max','y_max')]
        if name=='No finding': require(all(v=='' for v in coords),'Unexpected normal box')
        elif width is not None and height is not None:
            vals=list(map(float,coords)); x,y,x2,y2=vals
            require(all(math.isfinite(v) for v in vals) and 0<=x<x2<=width and 0<=y<y2<=height,'Invalid original box')
            idx=len(boxes); boxes.append(dict(x_min=x,y_min=y,x_max=x2,y_max=y2,annotation_ref=ref,label_name=name))
        labels.append(dict(annotation_ref=ref,name=name,raw_value=str(r['class_id']),state='categorical',reader_ref=opaque(secret,'vinbigdata','reader',r['rad_id']),box_index=idx))
    prov=dict(annotation_ref=ref,source=asset['source'],source_release=asset['source_release'],access_ref=asset['access_ref'],annotation_path=asset['path'],annotation_sha256=asset['sha256'],annotation_release=asset['annotation_release'],annotation_locator=None,method='three_reader_original_annotations',license_ref=asset['license_ref'],source_ref=asset['source_ref'])
    return labels,[prov],boxes or None


def build_rows(root, review, rights, configs, selection, annotations, metadata, ledger, secret):
    """Inputs already authenticated by CLI; human decisions remain explicit per image."""
    source=configs['sources']['vinbigdata']; release=token(source['source_release'])
    assets=review['assets']; pix=assets['pixels']; ann=assets['annotations']
    for a in (pix,ann):
        require(all(a.get(k) for k in ('source','source_release','license_ref','source_ref','access_ref','acquired_at')),'Missing asset provenance')
        require(a['source']=='vinbigdata' and a['source_release']==release,'Wrong asset scope')
        rights.check(a,BASE_USES+('evaluation',))
    require(ann.get('annotation_release') and ann['path']=='tmp/vinbigdata/train.csv','Missing annotation provenance')
    require(len(selection)==300 and len({r['image_id'] for r in selection})==300,'Selection mismatch')
    ids={r['image_id'] for r in selection}
    require(Counter(r['stratum'] for r in selection)==Counter({k:100 for k in STRATA}),'Selection quotas changed')
    require(set(metadata)==ids and ids<=set(ledger),'Incomplete reviewed metadata or ledger')
    groups=defaultdict(list)
    for a in annotations:
        if a['image_id'] in ids: groups[a['image_id']].append(a)
    require(set(groups)==ids,'Missing annotations')
    result=[]; seen=set()
    for s in selection:
        sid=s['image_id']; m=metadata[sid]
        require(re.fullmatch('[0-9a-f]{32}',sid) is not None,'Invalid source ID')
        require(set(m)=={'patient_group_id','patient_evidence_ref','projection','age_status','population_evidence_ref','label_review_ref','duplicate_review_ref','duplicate_cluster_id','exclusion_reason'},'Unexpected review schema')
        reasons=m['exclusion_reason']; require(isinstance(reasons,list) and reasons==sorted(set(reasons)) and set(reasons)<=REASONS,'Invalid reviewed exclusions')
        require(m['projection'] in ('AP','PA','other','unknown') and m['age_status'] in ('adult','non_adult','unknown'),'Invalid reviewed population')
        group=m['patient_group_id']; require(group is None or digest(group),'Expected opaque verified patient group')
        require(group is None or m['patient_evidence_ref'],'Missing patient evidence')
        require(not m['duplicate_cluster_id'] or m['duplicate_review_ref'],'Missing duplicate review')
        label=consensus(groups[sid]); require(label==STRATA[s['stratum']],'Original candidate consensus changed')
        if not reasons:
            require(group and m['projection'] in ('AP','PA') and m['age_status']=='adult' and all(m[k] for k in ('patient_evidence_ref','population_evidence_ref','label_review_ref','duplicate_review_ref')),'Missing independent patient/population/label/duplicate review')
        path=f'bronze/vinbigdata/{release}/{sid}.dicom'; p=local(root,path)
        raw=p.read_bytes(); h=hashlib.sha256(raw).hexdigest(); require(h==ledger[sid],'Original differs from acquisition ledger')
        fields={k:None for k in ('height','width','samples_per_pixel','number_of_frames','bits_allocated','bits_stored','pixel_representation','photometric_interpretation','transfer_syntax_uid','decoded_dtype','pixel_hash')}
        if not reasons: _,fields=decode_external(raw)
        labels,prov,boxes=annotation_objects(groups[sid],ann,secret,fields['width'],fields['height'])
        if not reasons:
            require(h not in seen and fields['pixel_hash'] not in seen,'Duplicate usable external image'); seen.update((h,fields['pixel_hash']))
        row=dict(image_id=opaque(secret,'vinbigdata','image',sid),source='vinbigdata',source_release=release,source_image_id=None,study_id=None,image_path=path,source_sha256=h,file_size_bytes=len(raw),source_format='dicom',source_partition='train',source_ref=pix['source_ref'],acquired_at=utc(pix['acquired_at']),license_ref=pix['license_ref'],usage_policy=rights.check(pix,BASE_USES)['usage_policy'],access_ref=pix['access_ref'],silver_revision=review['silver_revision'],patient_group_id=group,patient_grouping_confidence='verified_patient' if group else 'unknown',projection=m['projection'],age_status=m['age_status'],duplicate_cluster_id=m['duplicate_cluster_id'],quality_status='review' if reasons else 'pass',original_labels=labels,label_provenance=prov,harmonized_label_candidate=SYMBOLS[label],harmonized_label=None if reasons else label,label_status='excluded' if reasons else 'confirmed',mapping_version=review['mapping_version'],boxes=boxes,exclusion_reason=reasons,**fields)
        result.append(row)
    verify_sources(result,configs)
    validate_silver(result,rights,root,sources={'vinbigdata'},mapping_version=review['mapping_version'],external=True)
    require({r['harmonized_label'] for r in result if not r['exclusion_reason']}=={0,1,2},'External class coverage incomplete')
    return result


class ExternalDataset(Dataset):
    """Reserved evaluator only. Signed, expiring grant + current registry + ACL review.
    Not a substitute for OS isolation or actual independent model/protocol freeze.
    """
    def __init__(self, *, repo, data_root, release_dir, config_dir, approval, public_key, fingerprint):
        self.root=Path(data_root).resolve(); self.repo=Path(repo); self.release=Path(release_dir).resolve(); self.config=Path(config_dir); self.approval=Path(approval)
        self.authority=Authority(public_key,fingerprint)
        review=self._grant(); check_commit(self.repo,review)
        meta=verify_frozen(self.release)
        require(meta['dataset_release_id']==review['dataset_release_id'],'Wrong release')
        d,l,p,e,_,hashes=read_configs(self.config,review)
        self.external_policy=protocol(e)
        require(l['sources']['vinbigdata']['approved_rule_id']==RULE,'Unsupported external rule')
        for name,key in [('labels','mapping_sha256'),('data','split_config_sha256'),('preprocess','preprocess_sha256'),('evaluation','evaluation_config_sha256')]:
            require(hashes[name]==meta[key],'Frozen configuration mismatch')
        rights=registry(self.root,review)
        rows=read_table(self.release/'external_manifest.parquet','gold')
        require(all(r['source']=='vinbigdata' and r['external_test_locked'] is True and r['split'] in ('test_external','excluded') and all(r[k]==meta[k] for k in ('dataset_release_id','mapping_version','split_version','preprocess_version')) for r in rows),'Invalid external partition')
        silver=[{k:v for k,v in r.items() if k not in ('dataset_release_id','split','split_version','preprocess_version','external_test_locked')} for r in rows]
        validate_silver(silver,rights,self.root,sources={'vinbigdata'},mapping_version=meta['mapping_version'],external=True,external_policy=self.external_policy)
        verify_sources(rows,d)
        self.rows=[r for r in rows if r['split']=='test_external']; require(bool(self.rows) and all(not r['exclusion_reason'] for r in self.rows) and all(r['exclusion_reason'] for r in rows if r['split']=='excluded'),'Invalid exclusions')
        self.bound=hashlib.sha256(self.approval.read_bytes()).hexdigest()
        self.split='test_external'

    def _grant(self):
        r=self.authority.verify(self.approval,'plan_a_external_evaluation'); require_scope(r,self.root)
        require(r.get('allowed_splits')==['test_external'] and all(r.get(k) for k in ('model_freeze_ref','protocol_freeze_ref','acl_review_ref','rights_review_ref','external_review_ref')) and digest(r.get('model_bundle_sha256')),'Missing evaluator or model freeze evidence')
        require(sha256_file(self.release/'release.json')==r['release_json_sha256'] and sha256_file(self.release/'external_manifest.parquet')==r['external_manifest_sha256'],'External release changed')
        return r

    def __len__(self): return len(self.rows)
    def __getitem__(self,index):
        if type(index) is not int or not 0<=index<len(self): raise IndexError('Invalid index')
        require(hashlib.sha256(self.approval.read_bytes()).hexdigest()==self.bound,'Grant changed; reopen dataset')
        review=self._grant(); rights=registry(self.root,review); r=self.rows[index]
        rights.check(r,BASE_USES+('evaluation',))
        for a in r['label_provenance']: rights.check(a,BASE_USES+('evaluation',))
        raw=local(self.root,r['image_path']).read_bytes(); require(len(raw)==r['file_size_bytes'] and hashlib.sha256(raw).hexdigest()==r['source_sha256'],'Original changed')
        decoder=decode_external_v2 if self.external_policy==IMAGE_POLICY else decode_external
        a,fields=decoder(raw); require(all(r[k]==v for k,v in fields.items()),'Decoded identity changed')
        # Inference branch is the deterministic shared transform, no augmentation.
        x,_=transform_candidate_pixels(a,split='inference')
        return x,torch.tensor(r['harmonized_label'],dtype=torch.long),{k:r[k] for k in METADATA_KEYS}


def make_external_loader(dataset,batch_size=4):
    require(isinstance(dataset,ExternalDataset) and type(batch_size) is int and batch_size>0,'Invalid evaluator loader')
    return DataLoader(dataset,batch_size=batch_size,shuffle=False,num_workers=0,drop_last=False)
