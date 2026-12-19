"""Verify product source bytes against a locally available immutable Git commit."""
import hashlib
import re
import subprocess
from pathlib import PurePosixPath

REVISION = re.compile(r'^[0-9a-f]{40}$')

def _run(root, *args):
    result=subprocess.run(['git','-C',str(root),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    if result.returncode:
        raise ValueError(f'git provenance failed: {result.stderr.decode(errors="replace").strip()}')
    return result.stdout

def digest_at_commit(root, revision, files):
    if not REVISION.fullmatch(revision): raise ValueError('revision must be a full Git SHA-1 commit')
    _run(root,'cat-file','-e',revision+'^{commit}')
    if not files or len(files)!=len(set(files)): raise ValueError('provenance file selection is empty or duplicated')
    digest=hashlib.sha256()
    for name in files:
        path=PurePosixPath(name)
        if not name or path.is_absolute() or '..' in path.parts or str(path)!=name or '\\' in name:
            raise ValueError(f'unsafe provenance path: {name}')
        output=_run(root,'ls-tree','-z','--full-tree',revision,'--',name)
        entries=output.rstrip(b'\0').split(b'\0') if output else []
        if len(entries)!=1 or b'\t' not in entries[0]: raise ValueError(f'missing or ambiguous path at commit: {name}')
        header, actual=entries[0].split(b'\t',1)
        mode,kind,blob=header.split(b' ',2)
        if actual.decode('utf-8')!=name or kind!=b'blob' or mode not in (b'100644',b'100755'):
            raise ValueError(f'not a regular file at commit: {name}')
        content=_run(root,'cat-file','blob',blob.decode('ascii'))
        encoded=name.encode('utf8')
        digest.update(len(encoded).to_bytes(8,'big'));digest.update(encoded)
        digest.update(len(content).to_bytes(8,'big'));digest.update(content)
    return digest.hexdigest()
