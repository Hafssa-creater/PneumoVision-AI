"""Train/val view consumer. Requires a trusted, independently verified authorization.
No access to global manifests, external/test rows or candidate worklists.
"""
import hashlib
import json
from pathlib import Path
from io import BytesIO
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from .dataset import METADATA_KEYS
from .pixel_readers import decode_chexpert_bytes
from .build_worklist import safe_path
from .release_io import sha256_file
from .manifest_schema import schemas
from .l07_preview import SYMBOLS
from ..inference.candidate_transform import transform_candidate_pixels
from ..inference.preprocessing import decode_rsna_candidate

VIEW_COLUMNS = ('image_id','source','image_path','source_sha256','file_size_bytes','harmonized_label','label_status','quality_status','exclusion_reason','dataset_release_id','split','mapping_version','split_version','preprocess_version','external_test_locked')


def validate_view_rows(rows, att):
    if att.get('data_contract_version') != '1.1' or att.get('audit_result') != 'pass':
        raise PermissionError('Attestation not approved')
    splits = att.get('allowed_splits')
    if not isinstance(splits,list) or not splits or not set(splits) <= {'train','val'} or len(set(splits)) != len(splits):
        raise PermissionError('Unauthorized split')
    if att.get('class_order') != list(SYMBOLS) or att.get('view_columns') != list(VIEW_COLUMNS):
        raise ValueError('Unexpected mapping or projection')
    if not rows or type(att.get('view_row_count')) is not int or len(rows) != att['view_row_count']:
        raise ValueError('View count mismatch')
    if len({r['image_id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate IDs')
    seen = {}
    for r in rows:
        if set(r) != set(VIEW_COLUMNS) or r['split'] not in splits or r['external_test_locked'] is not False or r['source'] not in ('rsna','chexpert'):
            raise PermissionError('Forbidden row')
        if r['quality_status'] != 'pass' or r['label_status'] != 'confirmed' or r['exclusion_reason'] != [] or type(r['harmonized_label']) is not int or r['harmonized_label'] not in (0,1,2):
            raise ValueError('Non-admissible row')
        for k in METADATA_KEYS:
            if not isinstance(r[k],str) or not r[k].strip():
                raise ValueError('Missing metadata')
        for k in ('dataset_release_id','mapping_version','split_version','preprocess_version'):
            if r[k] != att.get(k):
                raise ValueError('Version mismatch')
        if type(r['file_size_bytes']) is not int or r['file_size_bytes'] <= 0 or not isinstance(r['source_sha256'],str) or len(r['source_sha256']) != 64:
            raise ValueError('Invalid file identity')
        for k in ('source_sha256','image_path'):
            token=(k,r[k]); previous=seen.setdefault(token,r['split'])
            if previous != r['split']:
                raise ValueError('Cross-split identity')


class RealViewDataset(Dataset):
    def __init__(self, *, view_path, attestation_path, mapping_path, preprocess_path, data_root, split, authorize=None, seed=42):
        """authorize must independently authenticate attestation, current rights and ACLs.
        No default or supplied bypass. Integration with institutional authority remains required.
        """
        if not callable(authorize) or split not in ('train','val'):
            raise PermissionError('Trusted authorization and train/val required')
        att_raw=Path(attestation_path).read_bytes()
        att=json.loads(att_raw)
        for k in ('issuer_ref','authorization_ref','view_id','issued_at'):
            if not isinstance(att.get(k),str) or not att[k].strip():
                raise PermissionError('Incomplete attestation')
        if authorize(att_raw, split) is not True:
            raise PermissionError('Current authorization refused')
        import pyarrow as pa
        import pyarrow.parquet as pq
        import yaml
        raw=Path(view_path).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=att.get('view_sha256'):
            raise ValueError('View hash mismatch')
        for p,k in ((mapping_path,'mapping_sha256'),(preprocess_path,'preprocess_sha256')):
            if sha256_file(p)!=att.get(k): raise ValueError('Config hash mismatch')
        mapping=yaml.safe_load(Path(mapping_path).read_text(encoding='utf-8'))
        preprocess=yaml.safe_load(Path(preprocess_path).read_text(encoding='utf-8'))
        if mapping.get('approval')!='approved' or mapping.get('class_order')!=list(SYMBOLS) or mapping.get('mapping_version')!=att.get('mapping_version'):
            raise PermissionError('Mapping not approved')
        # No silent fallback to synthetic recipe: bind the exact implementation profile.
        if preprocess.get('approval')!='approved' or preprocess.get('preprocess_version')!=att.get('preprocess_version') or preprocess.get('real_recipe')!=SUPPORTED_RECIPE:
            raise PermissionError('Recipe not approved or unsupported')
        table=pq.read_table(pa.BufferReader(raw))
        gold=schemas()['gold']; expected=pa.schema([gold.field(k) for k in VIEW_COLUMNS])
        if not table.schema.equals(expected,check_metadata=False): raise ValueError('Unexpected view schema')
        rows=table.to_pylist(); validate_view_rows(rows,att)
        self.rows=[r for r in rows if r['split']==split]
        if not self.rows: raise ValueError('Empty split')
        self.root=Path(data_root).resolve(); self.split=split
        self.authorize=authorize; self.att_raw=att_raw
        self.generator=torch.Generator().manual_seed(seed)

    def __len__(self): return len(self.rows)

    def __getitem__(self,index):
        if type(index) is not int or not 0<=index<len(self): raise IndexError('Invalid index')
        if self.authorize(self.att_raw,self.split) is not True: raise PermissionError('Authorization withdrawn')
        r=self.rows[index]; rel=Path(r['image_path'])
        if rel.is_absolute() or '..' in rel.parts: raise ValueError('Unsafe path')
        p=safe_path(self.root,self.root/rel)
        if p.stat().st_size!=r['file_size_bytes'] or sha256_file(p)!=r['source_sha256']: raise ValueError('Original changed')
        if r['source']=='rsna':
            pixels,_,_=decode_rsna_candidate(p)
        else:
            raw=p.read_bytes()
            if hashlib.sha256(raw).hexdigest()!=r['source_sha256']: raise ValueError('Original changed')
            pixels=decode_chexpert_bytes(raw)
        x,_=transform_candidate_pixels(pixels,split=self.split,generator=self.generator)
        return x,torch.tensor(r['harmonized_label'],dtype=torch.long),{k:r[k] for k in METADATA_KEYS}


SUPPORTED_RECIPE={'implementation':'candidate_transform_v1','intensity':'minmax_per_image','resize':'letterbox','interpolation':'bilinear','antialias':True,'padding_value':0.0,'channels':'repeat_grayscale','mean':[.485,.456,.406],'std':[.229,.224,.225],'train_brightness':[.9,1.1],'max_dimension':4096,'rsna_profile':'jpeg_baseline_monochrome2_no_lut','chexpert_profile':'single_frame_grayscale_or_equal_rgb_png_jpeg'}


def make_real_loader(dataset,batch_size=4,seed=42):
    if not isinstance(dataset,RealViewDataset) or type(batch_size) is not int or batch_size<=0: raise ValueError('Invalid loader parameters')
    return DataLoader(dataset,batch_size=batch_size,shuffle=dataset.split=='train',num_workers=0,drop_last=False,generator=torch.Generator().manual_seed(seed))
