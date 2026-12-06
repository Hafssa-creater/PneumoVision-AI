from pneumovision.data.chexpert import LABELS, candidate, train_key, state

def test_keys():
    assert train_key('prefix/train/patient/study/image.jpg')=='train/patient/study/image.jpg'
    assert train_key('valid/patient/image.jpg') is None
    assert train_key('train/../image.jpg') is None

def test_states():
    assert [state(x) for x in (1,0,-1,None,2)]==['positive','negative','uncertain','not_mentioned','unknown']

def test_mapping():
    row=dict.fromkeys(LABELS,None)
    assert candidate(row)=='non_comparable'
    row['No Finding']=1
    assert candidate(row)=='0'
    row['Support Devices']=1
    assert candidate(row)=='conflict' and candidate(row,True)=='0'
    row['Lung Opacity']=1
    assert candidate(row,True)=='conflict'

def test_opacity_and_uncertainty():
    row=dict.fromkeys(LABELS,None); row['Lung Opacity']=1
    assert candidate(row)=='1'
    row['Pneumonia']=1
    assert candidate(row)=='review_cooccurrence'
    row['Pneumonia']=-1
    assert candidate(row)=='uncertain'
    row['Pneumonia']=1; row['Lung Opacity']=0
    assert candidate(row)=='2'
    row['Lung Opacity']=None
    assert candidate(row)=='non_comparable'
