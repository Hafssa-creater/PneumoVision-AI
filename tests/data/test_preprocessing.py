from pathlib import Path
import io
import numpy as np
import torch
import pytest
from PIL import Image
from pneumovision.data.ingest import load_config
from pneumovision.inference.preprocessing import transform_fixture

ROOT = Path(__file__).resolve().parents[2]


def png(array):
    stream = io.BytesIO()
    Image.fromarray(array).save(stream,format='PNG')
    return stream.getvalue()


def test_shape_geometry_and_eval():
    data = load_config(ROOT/'configs/data.yaml')
    pre = load_config(ROOT/'configs/preprocess.yaml')
    image = png(np.arange(128,dtype=np.uint8).reshape(8,16))
    x,g = transform_fixture(image,'val',data,pre)
    y,_ = transform_fixture(image,'inference',data,pre)
    assert x.shape == (3,224,224) and x.dtype == torch.float32
    assert torch.isfinite(x).all() and torch.equal(x,y)
    assert g['resized_hw'] == (112,224) and g['top'] == 56
    a,_ = transform_fixture(image,'train',data,pre,torch.Generator().manual_seed(2))
    b,_ = transform_fixture(image,'train',data,pre,torch.Generator().manual_seed(2))
    assert torch.equal(a,b) and not torch.equal(a,x)


def test_constant_rejected():
    data = load_config(ROOT/'configs/data.yaml')
    pre = load_config(ROOT/'configs/preprocess.yaml')
    with pytest.raises(ValueError,match='constante'):
        transform_fixture(png(np.zeros((8,8),dtype=np.uint8)),'val',data,pre)
