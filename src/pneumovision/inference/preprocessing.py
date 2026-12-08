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
