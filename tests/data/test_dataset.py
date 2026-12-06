from pathlib import Path
import runpy
import pytest
import torch
from pneumovision.data.ingest import load_config
from pneumovision.data.split import split_candidates
from pneumovision.data.dataset import FixtureDataset, make_loader, METADATA_KEYS

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope='module')
def demo():
    data,labels,pre = [load_config(ROOT/'configs'/f'{name}.yaml') for name in ('data','labels','preprocess')]
    build = runpy.run_path(str(ROOT/'scripts/prepare_data.py'))['build_fixtures']
    table,images = build(data,labels,pre)
    table = split_candidates(table,data)
    return table,images,data,pre


def test_batch_and_metadata(demo):
    table,images,data,pre = demo
    dev = table[table.split.isin(['train','val'])]
    ds = FixtureDataset(dev,images,'val',data,pre)
    batches = list(make_loader(ds,batch_size=4))
    x,y,meta = batches[0]
    assert x.shape == (4,3,224,224) and y.shape == (4,)
    assert x.dtype == torch.float32 and y.dtype == torch.long
    assert tuple(meta) == METADATA_KEYS
    assert sum(len(y) for _,y,_ in batches) == len(ds)
    assert len(batches[-1][1]) == 2
    with pytest.raises(IndexError):
        ds[len(ds)]


def test_test_partition_and_hash_rejected(demo):
    table,images,data,pre = demo
    with pytest.raises(ValueError):
        FixtureDataset(table,images,'train',data,pre)
    dev = table[table.split.isin(['train','val'])]
    corrupted = images.copy()
    key = dev[dev.split.eq('val')].iloc[0].image_id
    corrupted[key] = b'invalid'
    ds = FixtureDataset(dev,corrupted,'val',data,pre)
    with pytest.raises(ValueError,match='Empreinte'):
        ds[0]
