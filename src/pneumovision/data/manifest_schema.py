"""Arrow schema definitions, Data V1.1 §§4, 6, 8. No release writer."""
USAGES = ('local_research acquisition retention training evaluation internal_share cloud_transfer cloud_storage cloud_processing derived_data code_publication metrics_publication weights_publication example_publication').split()


def schemas():
    import pyarrow as pa
    s,i,l,b,f,t = pa.string(),pa.int32(),pa.int64(),pa.bool_(),pa.float64(),pa.timestamp('us',tz='UTC')
    def fields(spec):
        return [pa.field(name,typ,nullable=optional) for name,typ,optional in spec]
    def req(names,typ): return [(n,typ,False) for n in names.split()]
    def opt(names,typ): return [(n,typ,True) for n in names.split()]
    def seq(typ): return pa.list_(pa.field('item',typ,nullable=False))
    def struct(spec): return pa.struct(fields(spec))
    policy=struct(req(' '.join(USAGES),s))
    original=struct(req('annotation_ref name',s)+opt('raw_value',s)+req('state',s)+opt('reader_ref',s)+opt('box_index',i))
    provenance=struct(req('annotation_ref source source_release access_ref',s)+opt('annotation_path annotation_sha256',s)+req('annotation_release',s)+opt('annotation_locator',s)+req('method license_ref source_ref',s))
    box=struct(req('x_min y_min x_max y_max',f)+req('annotation_ref label_name',s))
    bronze=req('image_id source source_release',s)+opt('source_image_id study_id',s)+req('image_path source_sha256',s)+req('file_size_bytes',l)+req('source_format',s)+opt('source_partition',s)+req('source_ref',s)+req('acquired_at',t)+req('license_ref',s)+req('usage_policy',policy)+req('access_ref',s)
    silver=bronze+req('silver_revision',s)+opt('patient_group_id',s)+req('patient_grouping_confidence projection age_status',s)+opt('height width samples_per_pixel number_of_frames bits_allocated bits_stored pixel_representation',i)+opt('photometric_interpretation transfer_syntax_uid decoded_dtype pixel_hash duplicate_cluster_id',s)+req('quality_status',s)+opt('original_labels',seq(original))+opt('label_provenance',seq(provenance))+opt('harmonized_label_candidate',s)+opt('harmonized_label',i)+req('label_status',s)+opt('mapping_version',s)+opt('boxes',seq(box))+req('exclusion_reason',seq(s))
    gold=silver+req('dataset_release_id split split_version preprocess_version',s)+req('external_test_locked',b)
    evidence=struct(req('usage',s)+opt('evidence_ref',s)+req('conditions conditions_status',s))
    access=req('access_ref source source_release member_ref environment_ref access_status access_verification_status',s)+opt('access_verified_at',t)+opt('access_verification_ref license_ref',s)+req('usage_policy',policy)+req('usage_evidence',seq(evidence))+req('official_url',s)+opt('proof_ref',s)+req('reviewed_at',t)+opt('expires_at',t)+opt('supersedes_access_ref',s)
    # Explicitly noncanonical local staging schemas; never accepted by Gold readers.
    def stage(spec):
        return [(n,typ,True if n=='acquired_at' else optional) for n,typ,optional in spec]+req('stage_profile',s)
    return {name:pa.schema(fields(spec)) for name,spec in [('bronze',bronze),('silver',silver),('gold',gold),('access',access),('bronze_stage',stage(bronze)),('silver_stage',stage(silver)+opt('candidate_age_status',s))]}
