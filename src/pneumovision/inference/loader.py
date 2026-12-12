"""Chargeur du brouillon prive R02, CPU uniquement.

Ne constitue pas load_engine d'une release G10 approuvee.
Aucun acces aux datasets, checkpoints, scripts ou reseau.
"""
import hashlib
import io
import json
import math
import re
import stat
from pathlib import Path

import torch

from ..models.densenet import DenseNet121Classifier
from ..explainability.gradcam import TARGET_LAYER, ACTIVATION_POINT, IMPLEMENTATION_VERSION
from ..explainability.cam_geometry import CONSTANT_TOLERANCE
from .predictor import LocalPredictor, WARNING

VERSION = 'densenet121-finetuned-local-draft-01'
SCHEMA = 'local-draft-1'
SOURCE_SHA = 'a87418059a05cd2a7206d0c2112b2bb21869282b6a3c50f7e70366744b63f517'
TRAIN_COMMIT = 'a62ae34552b48e48c05fac7864310349053e69e8'
PREPROCESS_SHA = '8b86f465ed8cb8bcaf73b686cef92e293699fc58eb11a6c68c503e2dd295ce98'
LIMITS = {'model.pth': 64*1024**2, 'model_config.json': 256*1024,
          'preprocess.json': 256*1024, 'metrics.json': 256*1024,
          'provenance.json': 256*1024, 'checksums.sha256': 4096}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check_path(path, directory=False):
    # Refuser les liens symboliques et jonctions Windows.
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode) and not
            (getattr(info, 'st_file_attributes', 0) & 0x400), 'Lien ou reparse interdit')
    require(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode),
            'Type de fichier incompatible')
    return info


def read_bounded(path, limit):
    # Lire une seule copie bornee ; les octets verifies seront ceux utilises.
    before = check_path(path)
    require(0 < before.st_size <= limit, 'Taille hors limites : ' + path.name)
    with path.open('rb') as file:
        raw = file.read(limit + 1)
    after = check_path(path)
    require(len(raw) == before.st_size == after.st_size and
            before.st_mtime_ns == after.st_mtime_ns and
            before.st_ino == after.st_ino, 'Fichier modifie pendant lecture')
    return raw


def parse_json(raw):
    # JSON strict : refus des doublons, NaN, infinis et depassements flottants.
    def unique(pairs):
        result = {}
        for key, val in pairs:
            require(key not in result, 'Cle JSON dupliquee')
            result[key] = val
        return result
    def invalid(value):
        raise ValueError('Nombre JSON invalide : ' + value)
    def floating(value):
        x = float(value)
        require(math.isfinite(x), 'Nombre JSON non fini')
        return x
    result = json.loads(raw.decode('utf-8'), object_pairs_hook=unique,
                        parse_constant=invalid, parse_float=floating)
    require(isinstance(result, dict), 'Objet JSON attendu')
    return result


def read_bundle(directory, expected_manifest_sha256):
    # Le chemin et le digest de confiance sont fournis par l'operateur local,
    # jamais par un upload. Le digest doit provenir du propre export verifie.
    require(isinstance(expected_manifest_sha256, str) and
            re.fullmatch(r'[0-9a-f]{64}', expected_manifest_sha256), 'Digest de confiance requis')
    root = Path(directory).absolute()
    require(root.name == VERSION and '..' not in root.parts, 'Dossier brouillon attendu')
    for parent in reversed((root, *root.parents)):
        check_path(parent, directory=True)
    require({p.name for p in root.iterdir()} == set(LIMITS), 'Six fichiers exacts attendus')
    manifest = read_bounded(root / 'checksums.sha256', LIMITS['checksums.sha256'])
    require(digest(manifest) == expected_manifest_sha256, 'Empreinte manifeste incompatible')
    checks = {}
    for line in manifest.decode('ascii').splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  ([a-z_.]+)', line)
        require(match is not None, 'Ligne manifeste invalide')
        sha, name = match.groups()
        require(name in LIMITS and name != 'checksums.sha256' and name not in checks,
                'Nom manifeste interdit ou duplique')
        checks[name] = sha
    require(set(checks) == set(LIMITS) - {'checksums.sha256'}, 'Cinq empreintes attendues')
    raw = {}
    for name, sha in checks.items():
        content = read_bounded(root / name, LIMITS[name])
        require(digest(content) == sha, 'Empreinte incompatible : ' + name)
        raw[name] = content
    return raw, checks


def validate_metadata(raw, checks):
    # Controler le schema prive exact et les invariants de ce profil.
    config, pre, metrics, prov = (parse_json(raw[n]) for n in
        ('model_config.json', 'preprocess.json', 'metrics.json', 'provenance.json'))
    for obj in (config, pre, metrics, prov):
        require(obj.get('draft_schema_version') == SCHEMA and obj.get('model_version') == VERSION
                and obj.get('release_approved') is False and obj.get('serving_allowed') is False,
                'Brouillon non promu attendu')
    require(config.get('architecture') == 'densenet121' and config.get('phase') == 'fine_tuning'
            and config.get('num_classes') == 3 and config.get('input_shape') == [None,3,224,224]
            and config.get('input_dtype') == config.get('output_dtype') == 'float32'
            and config.get('output_type') == 'logits', 'Architecture incompatible')
    require(config.get('local_class_indices') == [0,1,2] and config.get('canonical_class_order') is None
            and config.get('local_class_labels') == ["Absence d'anomalie annotee", 'Opacite pulmonaire cible',
                                                      'Autres anomalies annotees'], 'Classes locales incompatibles')
    require(config.get('mapping_version') == 'plan-a-scientific-local-v1'
            and config.get('preprocess_version') == pre.get('preprocess_version') == 'candidate_transform_v1',
            'Versions locales incompatibles')
    require(config.get('scoring') == metrics.get('scoring') ==
            {'method':'softmax','prediction':'argmax','calibration':None,'abstention':None}, 'Scoring incompatible')
    require(config.get('warning') == WARNING and config.get('gradcam') ==
            {'target_layer':TARGET_LAYER,'activation_point':ACTIVATION_POINT,
             'implementation_version':IMPLEMENTATION_VERSION,'interpolation':'bilinear',
             'align_corners':False,'constant_tolerance':CONSTANT_TOLERANCE}, 'XAI incompatible')
    require(pre.get('preprocess_sha256') == prov.get('preprocess_sha256') == PREPROCESS_SHA
            and pre.get('approved_web_formats') is None, 'Recette ou admission web incompatible')
    snapshot = pre['source_config_snapshot']
    require(snapshot.get('approval') == 'pending' and snapshot.get('approval_ref') is None
            and snapshot.get('preprocess_version') == 'preprocess-candidate-01'
            and snapshot.get('output') == {'shape':[3,224,224],'dtype':'float32','layout':'CHW','finite_required':True},
            'Snapshot incompatible')
    require(snapshot.get('real_recipe') == {'implementation':'candidate_transform_v1','intensity':'minmax_per_image',
            'resize':'letterbox','interpolation':'bilinear','antialias':True,'padding_value':0.0,
            'channels':'repeat_grayscale','mean':[.485,.456,.406],'std':[.229,.224,.225],
            'train_brightness':[.9,1.1],'max_dimension':4096,'rsna_profile':'jpeg_baseline_monochrome2_no_lut',
            'chexpert_profile':'single_frame_grayscale_or_equal_rgb_png_jpeg'}, 'Transformation incompatible')
    require(pre.get('local_decoder') == {'formats':['png','jpeg'],'max_bytes':16*1024**2,
            'max_height':4096,'max_width':4096,'max_decoded_bytes':64*1024**2,'single_frame_only':True,
            'exif_orientation':'reject_non_identity','icc_profile':'reject','alpha':'reject','rgb':'equal_channels_only'},
            'Decodeur incompatible')
    require(prov.get('status') == 'private_unpromoted_draft' and prov.get('promotion_approval_ref') is None
            and prov.get('source_checkpoint_sha256') == metrics.get('checkpoint_sha256') == SOURCE_SHA
            and prov.get('training_code_commit') == TRAIN_COMMIT and prov.get('selected_epoch') == 2
            and prov.get('selection_split') == 'val' and prov.get('selection_metric') == 'val_loss'
            and prov.get('compatibility_ref') == 'R02-EXPORT-COMPATIBILITY-01', 'Provenance incompatible')
    require(re.fullmatch(r'31ce4ac[0-9a-f]{33}', prov.get('export_code_commit','')) is not None,
            'Commit export incompatible')
    require(prov.get('rights') == dict.fromkeys(('redistribution','cloud','public_demo','metrics_disclosure'),'unverified'),
            'Droits incompatibles avec le brouillon')
    versions = prov['data_versions']
    require(versions.get('dataset_release_id') == 'academic_local_real_v1'
            and versions.get('mapping_version') == config['mapping_version']
            and versions.get('preprocess_version') == config['preprocess_version'], 'Provenance Data incompatible')
    parity = prov['export_parity']
    require(parity == {'synthetic_input_shape':[2,3,224,224], 'seed':42, 'rtol':0, 'atol':0,
                       'result':'pass','model_pth_sha256':checks['model.pth']}, 'Preuve export incompatible')
    require(metrics.get('protocol_id') == 'R02-EVALUATION-01' and metrics.get('class_indices') == [0,1,2]
            and set(metrics['entries']) == {'val','test_internal','test_external'}, 'Metriques incompatibles')
    for split, count in (('val',3831),('test_internal',3831),('test_external',131)):
        a = metrics['entries'][split]['aggregate']
        require(a['samples'] == count and all(type(a[k]) in (int,float) and 0 <= a[k] <= 1
                for k in ('accuracy','macro_f1','roc_auc_ovr_macro')), 'Agregats incompatibles')
        cm = a['confusion_matrix']
        require(isinstance(cm,list) and len(cm)==3 and all(isinstance(r,list) and len(r)==3 and
                all(type(x) is int and x>=0 for x in r) for r in cm) and sum(map(sum,cm))==count,
                'Matrice incompatible')
    return config


def load_local_draft(directory, *, expected_manifest_sha256, confirm_private_local=False):
    """Retourner un LocalPredictor uniquement pour le brouillon local connu."""
    require(confirm_private_local is True, 'Confirmation usage prive local requise')
    raw, checks = read_bundle(directory, expected_manifest_sha256)
    config = validate_metadata(raw, checks)
    # Reconstruire sans telecharger de poids ; verifier AVANT strict load.
    model = DenseNet121Classifier(num_classes=3, weights=None, phase='fine_tuning')
    state = torch.load(io.BytesIO(raw['model.pth']), map_location='cpu', weights_only=True)
    template = model.state_dict()
    require(isinstance(state,dict) and set(state)==set(template), 'Etat tensors-only incompatible')
    for name, reference in template.items():
        value = state[name]
        require(type(value) is torch.Tensor and value.device.type=='cpu' and value.layout==torch.strided
                and value.shape==reference.shape and value.dtype==reference.dtype,
                'Tenseur incompatible : '+name)
        require(not value.is_floating_point() or bool(torch.isfinite(value).all()), 'Tenseur non fini')
    model.load_state_dict(state, strict=True)
    model.requires_grad_(False)
    model.eval()
    for name, value in model.state_dict().items():
        require(torch.equal(value,state[name]), 'Poids reconstruit different')
    # Test de forme et finitude, pas une nouvelle evaluation scientifique.
    with torch.no_grad():
        logits = model(torch.zeros(1,3,224,224,dtype=torch.float32))
    require(logits.shape==(1,3) and logits.dtype==torch.float32 and bool(torch.isfinite(logits).all()),
            'Smoke test invalide')
    require(all(torch.equal(v,state[k]) for k,v in model.state_dict().items()), 'Etat modifie')
    return LocalPredictor(model, class_labels=config['local_class_labels'],
                          model_version=config['model_version'], mapping_version=config['mapping_version'],
                          preprocess_version=config['preprocess_version'])
