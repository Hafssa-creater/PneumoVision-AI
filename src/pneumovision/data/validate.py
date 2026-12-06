"""Contrôles purs sur des métadonnées et pixels déjà chargés en mémoire."""
import hashlib
import json
import math
import re
import numpy as np


def age_years(value, numeric_years_documented=False):
    """Convertir un âge DICOM ; valeurs sans unité bloquées par défaut."""
    text = str(value).strip()
    match = re.fullmatch(r'([0-9]{3})([YMWD])', text)
    if match:
        number, unit = match.groups()
        return int(number) / {'Y': 1, 'M': 12, 'W': 52.1775, 'D': 365.25}[unit]
    if numeric_years_documented is True and re.fullmatch(r'[0-9]{1,3}', text):
        return float(text)
    return None


def age_status(value, numeric_years_documented=False, min_age=18):
    """Règle candidate : 0–120 ans, seuil adulte configurable."""
    years = age_years(value, numeric_years_documented)
    if years is None or not 0 <= years <= 120:
        return 'unknown'
    return 'adult' if years >= min_age else 'non_adult'


def valid_box(x, y, w, h, width, height):
    """Vérifier une boîte xywh dans les dimensions originales."""
    try:
        x, y, w, h, width, height = map(float, (x, y, w, h, width, height))
    except (TypeError, ValueError):
        return False
    return (all(map(math.isfinite, (x, y, w, h, width, height))) and
            x >= 0 and y >= 0 and w > 0 and h > 0 and x+w <= width and y+h <= height)


def audit_pixels(pixels):
    """Contrôle technique ; pas de validation clinique ni de promotion Gold."""
    array = np.asarray(pixels)
    valid = (array.ndim in (2, 3) and array.size > 0 and
             array.dtype.kind in 'uif' and np.isfinite(array).all())
    if not valid:
        return {'quality_status': 'fail', 'constant': None, 'pixel_hash': None}
    constant = bool(array.min() == array.max())
    canonical = np.ascontiguousarray(array.astype(array.dtype.newbyteorder('<'), copy=False))
    header = json.dumps({'version': 'pixels_raw_v1', 'shape': list(canonical.shape),
                         'dtype': canonical.dtype.str, 'order': 'C'}, sort_keys=True)
    digest = hashlib.sha256(header.encode('utf-8') + b'\0' + canonical.tobytes()).hexdigest()
    return {'quality_status': 'review', 'constant': constant, 'pixel_hash': digest}


def duplicate_members(table, column='pixel_hash'):
    """Tous les membres des groupes suspects, sans suppression automatique."""
    values = table[column]
    return table.loc[values.notna() & values.duplicated(keep=False)].copy()
