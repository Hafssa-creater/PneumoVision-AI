"""Planifier ChestDR sans extraire d'images. Exécuter depuis la racine Git."""
from pathlib import Path, PurePosixPath
import pandas as pd
from remotezip import RemoteZip

ROOT = Path('data/tmp/chestdr_v1')
URL = 'https://ndownloader.figshare.com/files/39673366'
SEED = 42
QUOTA = 200
LIMIT = 2 * 1024**3

def main():
    df = pd.read_csv(ROOT / 'chestdr_published_19d.csv', dtype={'img_id': str})
    y = df.drop(columns=['Unnamed: 0', 'img_id'])
    if len(df) != 4848 or y.shape[1] != 19 or not y.isin([0, 1]).all().all() or df.img_id.isna().any():
        raise ValueError('Annotations inattendues')
    df['key'] = df.img_id.map(lambda x: PurePosixPath(x).stem)
    if df.key.duplicated().any():
        raise ValueError('Identifiants non uniques')
    zero = y.eq(0).all(axis=1)
    target = y.pneumonia.eq(1) | y.consolidation.eq(1)
    df['stratum'] = 'other_positive'
    df.loc[zero, 'stratum'] = 'all_zero'
    df.loc[target, 'stratum'] = 'pneumonia_or_consolidation'
    parts = []
    for group in ['all_zero', 'pneumonia_or_consolidation', 'other_positive']:
        pool = df.loc[df.stratum.eq(group)].sort_values('key')
        parts.append(pool.sample(n=QUOTA, random_state=SEED))
    selected = pd.concat(parts).sort_values('key').copy()
    with RemoteZip(URL, timeout=30) as z:
        index = {}
        for f in z.infolist():
            p = PurePosixPath(f.filename)
            if p.suffix.lower() == '.png' and str(p.parent) == 'ChestDR/images':
                if p.stem in index:
                    raise ValueError('PNG ambigu')
                index[p.stem] = f
        if set(index) != set(df.key):
            raise ValueError('Correspondance incomplete')
        selected['zip_path'] = selected.key.map(lambda k: index[k].filename)
        selected['compressed_bytes'] = selected.key.map(lambda k: index[k].compress_size)
        selected['extracted_bytes'] = selected.key.map(lambda k: index[k].file_size)
    c = int(selected.compressed_bytes.sum())
    e = int(selected.extracted_bytes.sum())
    print(selected.stratum.value_counts().to_string())
    print('Images:', len(selected))
    print('Volume compresse (Gio):', round(c / 1024**3, 4))
    print('Volume extrait (Gio):', round(e / 1024**3, 4))
    if e > LIMIT or c > LIMIT:
        raise ValueError('Budget depasse : revoir les quotas avant acquisition')
    out = ROOT / 'selection_candidate.csv'
    selected.to_csv(out, index=False)
    print('Manifeste prive:', out)
    print('Aucune image extraite. Selection candidate uniquement.')

if __name__ == '__main__':
    main()
