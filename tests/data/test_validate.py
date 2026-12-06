import numpy as np
import pandas as pd
import pytest
from pneumovision.data.validate import age_status, valid_box, audit_pixels, duplicate_members


@pytest.mark.parametrize('value,expected', [('018Y','adult'),('017Y','non_adult'),('216M','adult'),('45','unknown'),('999Y','unknown')])
def test_age(value, expected):
    assert age_status(value) == expected


def test_numeric_age_requires_evidence():
    assert age_status('45', numeric_years_documented=True) == 'adult'


@pytest.mark.parametrize('box,expected', [((0,0,10,10,10,10),True), ((1,0,10,10,10,10),False), ((0,0,0,2,10,10),False), ((float('nan'),0,1,1,10,10),False)])
def test_box(box, expected):
    assert valid_box(*box) == expected


def test_pixels_and_duplicates():
    x = np.arange(16,dtype=np.uint8).reshape(4,4)
    a = audit_pixels(x)
    assert a['constant'] is False
    assert audit_pixels(x.copy())['pixel_hash'] == a['pixel_hash']
    assert audit_pixels(x.T)['pixel_hash'] != a['pixel_hash']
    assert audit_pixels(np.zeros((4,4)))['constant'] is True
    assert audit_pixels(np.array([[np.nan]]))['quality_status'] == 'fail'
    table = pd.DataFrame({'pixel_hash':[a['pixel_hash'],a['pixel_hash'],None,None]})
    assert len(duplicate_members(table)) == 2
