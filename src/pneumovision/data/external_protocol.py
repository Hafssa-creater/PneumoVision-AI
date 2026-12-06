"""Protocol choices bound to the signed evaluation configuration; no access grant."""
from .vinbig_profile_v2 import PROFILE as V2
LEGACY = 'vinbig_native_mono_no_lut_v1'
IMAGE_POLICY = 'image_level_source_pa_v2'
PATIENT_POLICY = 'verified_patient_only'

def protocol(config):
    pair=(config.get('external_decode_profile'),config.get('external_grouping_policy'))
    if pair==(LEGACY,PATIENT_POLICY): return PATIENT_POLICY
    if pair==(V2,IMAGE_POLICY) and config.get('external_evaluation_unit')=='image' and config.get('external_projection_basis')=='source_level_PA_only' and config.get('external_patient_independence_verified') is False:
        return IMAGE_POLICY
    raise ValueError('Unsupported external protocol')

def usable_population(row, policy=PATIENT_POLICY):
    if policy==PATIENT_POLICY:
        return bool(row['projection'] in ('AP','PA') and row['patient_grouping_confidence']=='verified_patient' and row['patient_group_id'])
    if policy==IMAGE_POLICY:
        return bool(row['source']=='vinbigdata' and row['source_partition']=='train' and row['projection']=='unknown' and row['patient_grouping_confidence']=='unknown' and row['patient_group_id'] is None)
    raise ValueError('Unknown population policy')
