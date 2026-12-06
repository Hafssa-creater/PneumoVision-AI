"""Download one authorized DICOM at a time; private candidate acquisition only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
import pandas as pd
import pydicom

BASE=Path(__file__).resolve().parents[1]/'data/tmp/vinbigdata'
COMP='vinbigdata-chest-xray-abnormalities-detection'
BUDGET=5*1024**3
MAX_ITEM=128*1024**2

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def used():
    return sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file())

def validate(p):
    d=pydicom.dcmread(p)
    modality=str(d.get('Modality','') or '').strip().upper()
    if modality and modality not in ('DX','CR'): raise ValueError('Modalite inattendue')
    if str(d.get('PhotometricInterpretation','')).strip() not in ('MONOCHROME1','MONOCHROME2'): raise ValueError('Photometrie inattendue')
    a=d.pixel_array
    if a.ndim!=2 or a.size==0 or a.shape!=(int(d.Rows),int(d.Columns)): raise ValueError('Pixels invalides')
    missing=[k for k in ('Modality','BodyPartExamined','ViewPosition','PatientAge','PatientID') if not str(d.get(k,'') or '').strip()]
    if missing: print('  Reserve metadonnees : '+', '.join(missing),flush=True)
    return digest(p)

def fetch(image_id, work):
    exe=Path(sys.executable).parent/('kaggle.exe' if os.name=='nt' else 'kaggle')
    cmd=[str(exe),'competitions','download',COMP,'-f',f'train/{image_id}.dicom','-p',str(work)]
    with subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
        start=time.monotonic()
        try:
            while proc.poll() is None:
                if used()>BUDGET or sum(p.stat().st_size for p in work.rglob('*') if p.is_file())>MAX_ITEM or time.monotonic()-start>180:
                    raise RuntimeError('Limite de taille ou de temps atteinte')
                time.sleep(.25)
            if proc.returncode: raise RuntimeError('Kaggle a signale une erreur')
        finally:
            if proc.poll() is None: proc.kill(); proc.wait()
    archives=list(work.rglob('*.zip'))
    if len(archives)!=1: raise ValueError('Archive individuelle absente ou ambigue')
    return archives[0]

def extract(archive, image_id, target):
    with zipfile.ZipFile(archive) as z:
        entries=[i for i in z.infolist() if not i.is_dir()]
        if len(entries)!=1 or Path(entries[0].filename).name!=image_id+'.dicom': raise ValueError('Contenu ZIP inattendu')
        i=entries[0]
        if i.file_size>MAX_ITEM or used()+i.file_size>BUDGET: raise ValueError('Budget insuffisant')
        with z.open(i) as src, target.open('wb') as dst: shutil.copyfileobj(src,dst,1024**2)
        if target.stat().st_size!=i.file_size: raise ValueError('Taille extraite incorrecte')
    return validate(target) # zipfile verifies CRC on reading to EOF

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--limit',type=int,required=True); ap.add_argument('--confirm-local-rights',action='store_true'); args=ap.parse_args()
    if not args.confirm_local_rights or not 1<=args.limit<=300: ap.error('Confirmer droits locaux et limite 1..300')
    selection=BASE/'selection_candidate.csv'; meta=json.loads((BASE/'selection_candidate.json').read_text(encoding='utf-8'))
    if digest(selection)!=meta['selection_sha256'] or digest(BASE/'train.csv')!=meta['source_sha256']: raise SystemExit('Selection ou source modifiee')
    df=pd.read_csv(selection,dtype=str)
    if len(df)!=300 or df.image_id.duplicated().any() or not df.image_id.map(lambda x:bool(re.fullmatch('[0-9a-f]{32}',x))).all() or df.stratum.value_counts().to_dict()!={'no_finding':100,'lung_opacity':100,'other_positive':100}: raise SystemExit('Selection invalide')
    images=BASE/'images'; images.mkdir(exist_ok=True)
    ledger=BASE/'download_integrity.json'; records=json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else {}
    # Reject concurrent downloads; stale lock requires manual review.
    lock=BASE/'download.lock'
    try: fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY); os.close(fd)
    except FileExistsError: raise SystemExit('Verrou actif : verifier le processus avant toute reprise')
    done=0; reused=0
    try:
        if used()>BUDGET: raise RuntimeError('Budget deja depasse')
        for image_id in df.image_id.iloc[:args.limit]:
            target=images/(image_id+'.dicom')
            if target.exists():
                if records.get(image_id)!=validate(target): raise ValueError('Fichier existant sans preuve valide : revue necessaire')
                reused+=1
            else:
                if used()+2*MAX_ITEM>BUDGET or shutil.disk_usage(BASE).free<2*MAX_ITEM: raise RuntimeError('Marge disque insuffisante')
                with tempfile.TemporaryDirectory(prefix='item_',dir=BASE) as tmp:
                    work=Path(tmp); arc=fetch(image_id,work); part=work/'candidate.part'; sha=extract(arc,image_id,part)
                    # Write ledger before atomic promotion: interruption can safely redownload if target absent.
                    records[image_id]=sha; pending=ledger.with_suffix('.tmp'); pending.write_text(json.dumps(records,sort_keys=True),encoding='utf-8'); os.replace(pending,ledger); os.replace(part,target)
            done+=1; print(f'{done}/{args.limit} : DICOM lisible, integrite OK',flush=True)
        print('Images verifiees dans ce lot :',done); print('Images reutilisees :',reused); print('Volume dossier VinBigData (Gio) :',round(used()/1024**3,4))
    except Exception as e:
        # Avoid printing paths or source identifiers from exceptions.
        print('Arret au rang',done+1,'; type erreur :',type(e).__name__,file=sys.stderr)
        safe_messages = {
            'Modalite inattendue', 'Pixels invalides', 'Photometrie inattendue',
            'Archive individuelle absente ou ambigue', 'Contenu ZIP inattendu',
            'Budget insuffisant', 'Taille extraite incorrecte',
            'Fichier existant sans preuve valide : revue necessaire',
            'Limite de taille ou de temps atteinte', 'Kaggle a signale une erreur',
            'Budget deja depasse', 'Marge disque insuffisante',
        }
        if str(e) in safe_messages:
            print('Diagnostic :', str(e), file=sys.stderr)
        else:
            print('Diagnostic : erreur non repertoriee; details prives masques', file=sys.stderr)
        raise SystemExit(1) from None
    finally: lock.unlink(missing_ok=True)

if __name__=='__main__': main()
