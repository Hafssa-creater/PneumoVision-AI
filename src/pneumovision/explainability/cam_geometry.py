"""Projection Grad-CAM pour un letterbox simple, sans recadrage ni rotation."""

import torch
from torch.nn import functional as F


CONSTANT_TOLERANCE = 1e-6
IMPLEMENTATION_VERSION = "letterbox-cam-projection-v1"


def project_gradcam(raw_cam_224, *, original_height, original_width,
                    resized_height, resized_width, pad_top, pad_left):
    """Projeter une carte brute vers le repere original.

    Les dimensions et paddings doivent provenir du pretraitement reel.
    Cette fonction ne suppose aucun arrondi ni centrage du letterbox.
    Elle ne prend en charge ni rotation ni recadrage de l'image.
    """
    # 1. Verifier la carte et la geometrie effectivement utilisee.
    if not isinstance(raw_cam_224, torch.Tensor):
        raise TypeError("Carte tensorielle attendue")
    if raw_cam_224.shape != (224, 224) or raw_cam_224.dtype != torch.float32:
        raise ValueError("Carte float32 de forme (224, 224) attendue")
    if not torch.isfinite(raw_cam_224).all() or (raw_cam_224 < 0).any():
        raise ValueError("Carte brute invalide")

    sizes = (original_height, original_width, resized_height, resized_width)
    if any(type(v) is not int or v <= 0 for v in sizes):
        raise ValueError("Dimensions invalides")
    if max(original_height, original_width) > 4096:
        raise ValueError("Dimensions originales hors profil local")
    if any(type(v) is not int or v < 0 for v in (pad_top, pad_left)):
        raise ValueError("Padding invalide")
    bottom = pad_top + resized_height
    right = pad_left + resized_width
    if bottom > 224 or right > 224:
        raise ValueError("Region utile hors de la carte")

    # 2. Retirer le padding avant toute interpolation vers l'original.
    # Le crop isole les pixels valides. Pour un letterbox pur,
    # la bilineaire avec align_corners=False utilise les centres de pixels
    # et prolonge les pixels de bord, sans melanger le padding.
    with torch.no_grad():
        valid = raw_cam_224.detach().cpu()[pad_top:bottom, pad_left:right]
        projected = F.interpolate(
            valid[None, None],
            size=(original_height, original_width),
            mode="bilinear", align_corners=False
        )[0, 0]

        if not torch.isfinite(projected).all():
            raise RuntimeError("Projection non finie")

        # 3. Normaliser seulement apres projection.
        minimum = projected.min()
        amplitude = projected.max() - minimum
        if float(amplitude) <= CONSTANT_TOLERANCE:
            # Ne pas inventer de zone importante sur une carte constante.
            return {"status": "unavailable", "reason": "CAM_CONSTANT",
                    "heatmap": None, "valid_mask": None}

        heatmap = ((projected - minimum) / amplitude).clamp(0, 1)
        # Tout l'original est couvert dans un letterbox sans recadrage.
        valid_mask = torch.ones_like(heatmap, dtype=torch.bool)

    return {"status": "available", "reason": None,
            "heatmap": heatmap, "valid_mask": valid_mask}
