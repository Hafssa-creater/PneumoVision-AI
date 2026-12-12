"""Recette synthétique L01 : min-max, letterbox, trois canaux, normalisation."""
import io
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from ..data.ingest import require_synthetic


def transform_fixture(png_bytes, split, data_config, preprocess_config, generator=None):
    """Retourner un tenseur CPU float32 et la géométrie de la transformation."""
    require_synthetic(data_config)
    if split not in ('train', 'val', 'test_internal', 'test_external', 'inference'):
        raise ValueError('Split invalide')
    recipe = preprocess_config['synthetic_recipe']
    # Explicit synthetic mode above: use only synthetic_recipe, never real_recipe.
    if preprocess_config['output']['shape'] != [3, 224, 224]:
        raise ValueError('Configuration synthétique L01 attendue')
    expected = {'intensity': 'minmax_per_image', 'reject_constant': True, 'resize': 'letterbox', 'interpolation': 'bilinear', 'align_corners': False, 'antialias': True, 'padding_value': 0.0, 'channels': 'repeat_grayscale'}
    if any(recipe.get(k) != v for k, v in expected.items()):
        raise ValueError('Recette non implémentée')
    aug = recipe['augmentation']
    if aug['enabled_for'] != ['train'] or aug['horizontal_flip'] is not False:
        raise ValueError('Augmentation non implémentée ou interdite')
    if not isinstance(png_bytes, bytes) or len(png_bytes) > 2 * 1024 * 1024:
        raise ValueError('Fixture PNG invalide ou trop volumineuse')
    with Image.open(io.BytesIO(png_bytes)) as image:
        if image.format != 'PNG' or image.mode != 'L':
            raise ValueError('PNG gris 8 bits attendu')
        width, height = image.size
        if not (0 < width <= 512 and 0 < height <= 512):
            raise ValueError('Dimensions hors limites de la fixture')
        pixels = torch.from_numpy(np.array(image, dtype=np.float32))
    low, high = pixels.min(), pixels.max()
    if low == high:
        raise ValueError('Image constante')
    pixels = (pixels - low) / (high - low)
    scale = min(224 / height, 224 / width)
    new_h, new_w = max(1, round(height * scale)), max(1, round(width * scale))
    resized = F.interpolate(pixels[None, None], size=(new_h, new_w), mode='bilinear', align_corners=False, antialias=True)[0, 0]
    if split == 'train':
        if generator is None:
            raise ValueError('Générateur explicite requis pour train')
        a, b = aug['brightness_factor_range']
        if not 0 < a <= b or not np.isfinite([a, b]).all():
            raise ValueError('Facteurs invalides')
        factor = a + (b-a) * torch.rand((), generator=generator).item()
        resized = (resized * factor).clamp(0, 1)
    top, left = (224-new_h)//2, (224-new_w)//2
    canvas = torch.zeros((224, 224), dtype=torch.float32)
    canvas[top:top+new_h, left:left+new_w] = resized
    rgb = canvas.unsqueeze(0).repeat(3, 1, 1)
    mean = torch.tensor(recipe['normalization']['mean'], dtype=torch.float32)
    std = torch.tensor(recipe['normalization']['std'], dtype=torch.float32)
    if mean.shape != (3,) or std.shape != (3,) or not torch.isfinite(mean).all() or not torch.isfinite(std).all() or not (std > 0).all():
        raise ValueError('Normalisation invalide')
    tensor = (rgb - mean[:, None, None]) / std[:, None, None]
    geometry = {'raw_hw': (height, width), 'resized_hw': (new_h, new_w), 'model_hw': (224, 224), 'sx': new_w/width, 'sy': new_h/height, 'left': left, 'top': top}
    if not torch.isfinite(tensor).all():
        raise ValueError('Tenseur non fini')
    return tensor, geometry


def decode_rsna_candidate(path):
    """Restricted RSNA decoder for local QA, not an approved inference recipe."""
    import pydicom
    ds = pydicom.dcmread(path)
    if (str(ds.file_meta.TransferSyntaxUID) != '1.2.840.10008.1.2.4.50'
            or str(ds.PhotometricInterpretation) != 'MONOCHROME2'
            or int(ds.SamplesPerPixel) != 1 or int(getattr(ds, 'NumberOfFrames', 1)) != 1):
        raise ValueError('Format RSNA hors profil candidat')
    if not (0 < int(ds.Rows) <= 4096 and 0 < int(ds.Columns) <= 4096):
        raise ValueError('Dimensions hors profil candidat')
    unsupported = ('PixelPaddingValue', 'PixelPaddingRangeLimit', 'RescaleSlope', 'RescaleIntercept', 'ModalityLUTSequence', 'VOILUTSequence', 'WindowCenter', 'WindowWidth', 'PresentationLUTShape', 'PresentationLUTSequence')
    if any(key in ds for key in unsupported):
        raise ValueError('Transformation DICOM non prise en charge')
    array = ds.pixel_array
    if array.shape != (int(ds.Rows), int(ds.Columns)) or array.dtype.kind not in 'ui':
        raise ValueError('Pixels hors profil candidat')
    return array, str(getattr(ds, 'PatientAge', '')), str(getattr(ds, 'ViewPosition', '')).upper()


# ==========================================================
# PREPARATION POUR L'INFERENCE ACADEMIQUE LOCALE
# ==========================================================

def prepare_local_pixels(pixels):
    """Preparer des pixels deja decodes pour le modele local."""

    from .candidate_transform import transform_candidate_pixels

    # 1. Reutiliser exactement le pretraitement d'entrainement
    # Le mode inference desactive les augmentations
    tensor, g = transform_candidate_pixels(
        pixels,
        split="inference"
    )

    # 2. Ajouter la dimension Batch
    # (3, 224, 224) -> (1, 3, 224, 224)
    tensor = tensor.unsqueeze(0)

    # 3. Verifier le contrat d'entree du modele
    if tensor.shape != (1, 3, 224, 224):
        raise ValueError("Dimensions invalides")

    if tensor.dtype != torch.float32:
        raise ValueError("Type du tenseur invalide")

    if not torch.isfinite(tensor).all():
        raise ValueError("Tenseur non fini")

    # 4. Recuperer la geometrie exacte
    h, w = g["raw_hw"]
    nh, nw = g["resized_hw"]

    top = g["top"]
    left = g["left"]

    sx = g["sx"]
    sy = g["sy"]

    # Matrice identite : aucune rotation
    identity = [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0]
    ]

    # Transformation de redimensionnement
    resize_matrix = [
        [sx, 0.0, 0.0],
        [0.0, sy, 0.0],
        [0.0, 0.0, 1.0]
    ]

    # Transformation de padding
    pad_matrix = [
        [1.0, 0.0, float(left)],
        [0.0, 1.0, float(top)],
        [0.0, 0.0, 1.0]
    ]

    # 5. Construire la geometrie pour Grad-CAM
    geometry = {
        "raw_hw": (h, w),
        "canonical_hw": (h, w),
        "model_hw": (224, 224),

        "raw_to_canonical": identity,

        "canonical_to_model": [
            [sx, 0.0, float(left)],
            [0.0, sy, float(top)],
            [0.0, 0.0, 1.0]
        ],

        # Region utile de l'image sans padding
        "model_valid_rect": (
            left,
            top,
            left + nw,
            top + nh
        ),

        "canonical_valid_rect": (0, 0, w, h),

        # Historique des operations geometriques
        "operations": [
            {
                "kind": "resize",
                "input_hw": (h, w),
                "output_hw": (nh, nw),
                "matrix": resize_matrix,
                "rect_xyxy": None
            },
            {
                "kind": "pad",
                "input_hw": (nh, nw),
                "output_hw": (224, 224),
                "matrix": pad_matrix,
                "rect_xyxy": (
                    left,
                    top,
                    left + nw,
                    top + nh
                )
            }
        ],

        "interpolation": "bilinear",
        "align_corners": False
    }

    # Retourner le tenseur et sa geometrie
    return {
        "tensor": tensor,
        "geometry": geometry
    }


# ==========================================================
# DECODAGE DES IMAGES POUR L'INFERENCE LOCALE
# ==========================================================

def decode_local_image_bytes(content):
    """Decoder une image PNG ou JPEG pour le prototype local."""

    from ..data.pixel_readers import decode_chexpert_bytes

    # 1. Verifier le contenu binaire
    if not isinstance(content, bytes) or not content:
        raise ValueError("Contenu image invalide")

    # Limite provisoire du prototype local : 16 Mio
    max_bytes = 16 * 1024**2

    if len(content) > max_bytes:
        raise ValueError("Fichier trop volumineux")

    # 2. Verifier le format reel de l'image
    # Sans se fier a son extension
    with Image.open(io.BytesIO(content)) as image:

        if image.format not in ("PNG", "JPEG"):
            raise ValueError("Format non autorise")

        # Refuser les images contenant plusieurs frames
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Image multiframe interdite")

        # Verifier les dimensions avant decodage
        width, height = image.size

        if not (0 < width <= 4096 and 0 < height <= 4096):
            raise ValueError("Dimensions invalides")

        # Refuser les transformations d'orientation
        orientation = image.getexif().get(274, 1)

        if orientation != 1:
            raise ValueError("Orientation non supportee")

        # Refuser les profils de couleur non pris en charge
        if "icc_profile" in image.info:
            raise ValueError("Profil ICC non supporte")

        # Refuser la transparence
        if "A" in image.getbands() or "transparency" in image.info:
            raise ValueError("Transparence non supportee")

    # 3. Reutiliser le decodeur du Data Engineer
    pixels = decode_chexpert_bytes(content)

    # 4. Controler la taille des pixels decodes
    if pixels.nbytes > 64 * 1024**2:
        raise ValueError("Image decodee trop volumineuse")

    return pixels
