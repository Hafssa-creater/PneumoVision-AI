"""CheXpert candidate mapping; never an operational label."""
from pathlib import PurePosixPath
import math

LABELS = ('No Finding','Enlarged Cardiomediastinum','Cardiomegaly','Lung Opacity','Lung Lesion','Edema','Consolidation','Pneumonia','Atelectasis','Pneumothorax','Pleural Effusion','Pleural Other','Fracture','Support Devices')

def train_key(value):
    if not isinstance(value, str):
        return None
    parts = value.replace('\\','/').strip().split('/')
    if parts.count('train') != 1 or any(p in ('.','..') for p in parts):
        return None
    suffix = parts[parts.index('train'):]
    return '/'.join(suffix) if len(suffix)>1 and all(suffix) else None

def state(value):
    if value is None or (isinstance(value,float) and math.isnan(value)):
        return 'not_mentioned'
    if isinstance(value,bool):
        return 'unknown'
    return {1:'positive',0:'negative',-1:'uncertain','1':'positive','0':'negative','-1':'uncertain'}.get(value,'unknown') if isinstance(value,(str,int,float)) else 'unknown'

def candidate(row, ignore_devices=False):
    names = LABELS[:-1] if ignore_devices else LABELS
    if any(k not in row for k in names):
        return 'unknown'
    observations = {k:state(row[k]) for k in names}
    positives = {k for k,v in observations.items() if v=='positive'}
    if 'unknown' in observations.values(): return 'unknown'
    if 'No Finding' in positives and len(positives)>1: return 'conflict'
    if 'uncertain' in observations.values(): return 'uncertain'
    if positives=={'No Finding'}: return '0'
    if 'Lung Opacity' in positives: return '1' if positives=={'Lung Opacity'} else 'review_cooccurrence'
    others=positives-{'Support Devices','No Finding','Lung Opacity'}
    if others and observations['Lung Opacity']=='negative': return '2'
    return 'non_comparable'
