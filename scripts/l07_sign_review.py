"""Authority-side key generation and signing. Keep the secret key off the repository.
Signing records an actual completed human review; this script never approves a review.
"""
import argparse, base64, getpass, hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,PublicFormat,BestAvailableEncryption,load_pem_private_key
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from pneumovision.data.plan_a_authority import canonical,read_json,utc
from datetime import datetime,timezone


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    g=sub.add_parser('keygen'); g.add_argument('--private',required=True); g.add_argument('--public',required=True)
    s=sub.add_parser('sign'); s.add_argument('--private',required=True); s.add_argument('--input',required=True); s.add_argument('--output',required=True)
    s.add_argument('--confirm-reviewed',action='store_true'); a=p.parse_args()
    if a.command=='keygen':
        private,public=Path(a.private),Path(a.public)
        if private.exists() or public.exists(): p.error('Existing key: no overwrite')
        pw=getpass.getpass('Passphrase: ')
        if len(pw)<12 or pw!=getpass.getpass('Repeat: '): p.error('Passphrase mismatch or too short')
        key=Ed25519PrivateKey.generate()
        import os
        fd=os.open(private,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f: f.write(key.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,BestAvailableEncryption(pw.encode())))
        raw=key.public_key().public_bytes(Encoding.PEM,PublicFormat.SubjectPublicKeyInfo)
        with public.open('xb') as f: f.write(raw)
        print('Public key fingerprint:',hashlib.sha256(raw).hexdigest())
    else:
        if not a.confirm_reviewed: p.error('Actual independent review required')
        payload=read_json(Path(a.input).read_bytes()); now=datetime.now(timezone.utc)
        if payload.get('status')!='approved' or not utc(payload['issued_at'])<=now<utc(payload['expires_at']): p.error('Not an active approved review')
        key=load_pem_private_key(Path(a.private).read_bytes(),password=getpass.getpass('Passphrase: ').encode())
        if not isinstance(key,Ed25519PrivateKey): p.error('Wrong key type')
        envelope={'payload':payload,'signature':base64.b64encode(key.sign(canonical(payload))).decode('ascii')}
        with Path(a.output).open('xb') as f: f.write(canonical(envelope)+b'\n')
        print('Signed envelope written; approval is the signer’s responsibility.')

if __name__=='__main__': main()
