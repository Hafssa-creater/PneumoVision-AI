"""Acquisition candidate locale, sans admission dans Bronze/Gold."""
import argparse
import csv
import shutil
import subprocess
import zlib
from pathlib import Path, PurePosixPath

ROOT = Path('data/tmp/chestdr_v1')
URL = 'https://ndownloader.figshare.com/files/39673366'
LIMIT = 2 * 1024**3


def valid_file(path, info):
    if not path.is_file() or path.stat().st_size != info.file_size:
        return False
    crc = 0
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024**2), b''):
            crc = zlib.crc32(chunk, crc)
    return crc == info.CRC


def acquire(z, rows, limit):
    out = ROOT / 'images'
    jobs = []
    names = set()
    for row in rows:
        p = PurePosixPath(row['zip_path'])
        if (str(p.parent) != 'ChestDR/images' or p.suffix.lower() != '.png'
                or '\\' in p.name or ':' in p.name or p.stem != row['key']
                or p.name.casefold() in names):
            raise ValueError('Chemin invalide ou ambigu')
        names.add(p.name.casefold())
        info = z.getinfo(str(p))
        if (info.file_size != int(row['extracted_bytes']) or
                info.compress_size != int(row['compressed_bytes'])):
            raise ValueError('Index different du plan')
        jobs.append((out / p.name, info))
    total = sum(i.file_size for _, i in jobs)
    if total > LIMIT or sum(i.compress_size for _, i in jobs) > LIMIT:
        raise ValueError('Budget depasse')
    jobs = jobs[:limit]
    out.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(out).free < sum(i.file_size for _, i in jobs):
        raise ValueError('Espace libre insuffisant')
    for n, (dest, info) in enumerate(jobs, 1):
        if not valid_file(dest, info):
            tmp = dest.with_suffix('.png.part')
            try:
                with z.open(info) as src, tmp.open('wb') as dst:
                    shutil.copyfileobj(src, dst, length=1024**2)
                if not valid_file(tmp, info):
                    raise ValueError('CRC ou taille incorrecte')
                tmp.replace(dest)
            finally:
                tmp.unlink(missing_ok=True)
        print(f'{n}/{len(jobs)} : taille et CRC OK', flush=True)
    print('Images verifiees dans ce lot :', len(jobs))
    print('Volume du lot (Mio) :', round(sum(i.file_size for _, i in jobs)/1024**2, 2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, choices=[3, 600], default=3)
    parser.add_argument('--confirm-local-rights', action='store_true')
    args = parser.parse_args()
    if not args.confirm_local_rights:
        parser.error('Confirmer les droits locaux et les conditions avant acquisition')
    for p in [ROOT / 'selection_candidate.csv', ROOT / 'images' / 'probe.png']:
        if subprocess.run(['git','check-ignore','-q','--',str(p)]).returncode != 0:
            raise ValueError('Donnees non ignorees par Git')
    with (ROOT / 'selection_candidate.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 600:
        raise ValueError('Plan attendu : 600 images')
    from remotezip import RemoteZip
    with RemoteZip(URL, timeout=30) as z:
        acquire(z, rows, args.limit)


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('Acquisition interrompue :', type(exc).__name__)
        print('Verifier localement la cause; ne pas partager les URL ou identifiants.')
        raise SystemExit(1) from None
