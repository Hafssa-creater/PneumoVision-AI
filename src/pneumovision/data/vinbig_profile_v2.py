"""Frozen research pixel recipe for the approved V2 protocol. No data access or admission."""
import numpy as np
PROFILE = 'vinbig_stored_mono_minmax_candidate_v2'
SYNTAXES = {'1.2.840.10008.1.2','1.2.840.10008.1.2.1','1.2.840.10008.1.2.4.90'}

def require(ok, message):
    if not ok: raise ValueError(message)

def normalize_polarity(ds, raw):
    """Integer pixels for the existing minmax transform; raw hash stays separate."""
    a = np.asarray(raw)
    h, w = int(ds.Rows), int(ds.Columns)
    require(0 < h <= 4096 and 0 < w <= 4096 and a.shape == (h,w), 'dimensions')
    photo = str(ds.PhotometricInterpretation)
    require(photo in ('MONOCHROME1','MONOCHROME2'), 'photometry')
    require(int(ds.SamplesPerPixel)==1 and int(ds.get('NumberOfFrames',1))==1, 'frames')
    bits = int(ds.BitsStored)
    require(int(ds.BitsAllocated)==16 and 0<bits<=16 and int(ds.HighBit)==bits-1 and int(ds.PixelRepresentation)==0 and a.dtype.kind=='u', 'bit_layout')
    require(int(a.max()) < (1<<bits), 'pixel_range')
    require(float(ds.get('RescaleSlope',1))==1 and float(ds.get('RescaleIntercept',0))==0, 'rescale')
    require(not any(k in ds for k in ('ModalityLUTSequence','PresentationLUTSequence','RealWorldValueMappingSequence','ModalityLUTType','VOILUTSequence')), 'unsupported_lut')
    # WindowCenter/Width are not applied: fixed stored-pixel minmax for research, not clinical rendering.
    shape = str(ds.get('PresentationLUTShape','')).strip().upper()
    require(shape in ('', 'INVERSE' if photo=='MONOCHROME1' else 'IDENTITY'), 'presentation')
    valid = np.ones(a.shape, dtype=bool)
    if 'PixelPaddingValue' in ds:
        pad = int(ds.PixelPaddingValue)
        end = int(ds.get('PixelPaddingRangeLimit',pad))
        valid = ~((a>=min(pad,end)) & (a<=max(pad,end)))
    else:
        require('PixelPaddingRangeLimit' not in ds, 'padding')
    require(bool(valid.any()), 'padding_only')
    lo, hi = int(a[valid].min()), int(a[valid].max())
    require(hi>lo, 'constant')
    out = a.astype(np.int64)
    if photo=='MONOCHROME1': out=hi-out
    else: out=out-lo
    out[~valid]=0
    return out.astype(np.uint16)


def pixels_from_dataset(ds):
    from .validate import audit_pixels
    require(str(ds.file_meta.TransferSyntaxUID) in SYNTAXES, 'transfer_syntax')
    a = ds.pixel_array
    normalized = normalize_polarity(ds, a)
    qc = audit_pixels(a)
    require(qc['constant'] is False and qc['pixel_hash'], 'raw_pixels')
    return normalized, qc['pixel_hash']

def transform_v2(ds, expected_raw_hash):
    """Pure pixel transform; the future evaluator must verify file and release rights first."""
    from ..inference.candidate_transform import transform_candidate_pixels
    a, raw_hash = pixels_from_dataset(ds)
    require(raw_hash == expected_raw_hash, 'Decoded identity changed')
    return transform_candidate_pixels(a, split='inference')
