"""Independent Ed25519 authorization receipts; no automatic grant or default signer.
The pinned public key and grant directory must be provisioned via a trusted channel
and protected against modification by the consuming account.
"""
import base64, hashlib, json, re
from datetime import datetime, timezone
from pathlib import Path
from .plan_a_builder import require


def utc(value):
    require(isinstance(value,str), 'Missing UTC timestamp')
    d=datetime.fromisoformat(value.replace('Z','+00:00'))
    require(d.tzinfo is not None and d.utcoffset().total_seconds()==0,'UTC timestamp required')
    return d


def canonical(payload):
    return json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')


def read_json(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            require(k not in d,'Duplicate JSON key'); d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Invalid JSON number')))


class Authority:
    def __init__(self, public_key, fingerprint):
        from cryptography.hazmat.primitives.serialization import load_pem_public_key
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        raw=Path(public_key).read_bytes()
        require(re.fullmatch('[0-9a-f]{64}',fingerprint or '') is not None and hashlib.sha256(raw).hexdigest()==fingerprint,'Authority fingerprint mismatch')
        self.key=load_pem_public_key(raw)
        require(isinstance(self.key,Ed25519PublicKey),'Ed25519 key required')

    def verify(self, envelope, purpose):
        from cryptography.exceptions import InvalidSignature
        obj=read_json(Path(envelope).read_bytes())
        require(set(obj)=={'payload','signature'},'Invalid signed envelope')
        payload=obj['payload']
        try: self.key.verify(base64.b64decode(obj['signature'],validate=True),canonical(payload))
        except (ValueError,InvalidSignature,TypeError) as exc: raise PermissionError('Signature invalid') from exc
        now=datetime.now(timezone.utc)
        require(payload.get('purpose')==purpose and payload.get('status')=='approved' and utc(payload['issued_at'])<=now<utc(payload['expires_at']),'Approval absent, expired or revoked')
        return payload


def current_account():
    import os, subprocess
    if os.name=='nt':
        import ctypes
        # Windows process token account; do not use environment-supplied USERNAME.
        size=ctypes.c_ulong(0)
        ctypes.windll.secur32.GetUserNameExW(2,None,ctypes.byref(size))
        require(size.value>0,'Unable to resolve Windows account')
        buf=ctypes.create_unicode_buffer(size.value)
        require(ctypes.windll.secur32.GetUserNameExW(2,buf,ctypes.byref(size))!=0,'Unable to resolve Windows account')
        return buf.value.casefold()
    import pwd
    return pwd.getpwuid(os.geteuid()).pw_name.casefold()


class ViewAuthorizer:
    """Current signed grant checked on each access, with account and attestation binding.
    The authority must revoke/remove this grant promptly and protect its directory.
    This does NOT establish operating-system ACLs by itself.
    """
    def __init__(self, authority, grant_path, *, environment_ref):
        self.authority=authority; self.grant_path=Path(grant_path); self.environment_ref=environment_ref
        self.account=current_account()

    def __call__(self, att_raw, split):
        try:
            grant=self.authority.verify(self.grant_path,'train_view_access')
            att=read_json(att_raw)
            return bool(grant.get('attestation_sha256')==hashlib.sha256(att_raw).hexdigest()
                and grant.get('authorization_ref')==att['authorization_ref']
                and grant.get('dataset_release_id')==att['dataset_release_id']
                and grant.get('account','').casefold()==self.account
                and grant.get('environment_ref')==self.environment_ref
                and grant.get('member_ref') and grant.get('rights_review_ref') and grant.get('acl_review_ref')
                and split in ('train','val') and split in grant['allowed_splits'] and split in att['allowed_splits'])
        except (OSError,ValueError,PermissionError,KeyError,TypeError): return False
