"""Install a reviewed local skill package using a manifest; no network access."""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from versions import Version

ID = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
REVISION = re.compile(r'^[0-9a-f]{40}$')

class InstallError(ValueError):
    pass

def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value) or len(value) > 64:
        raise InstallError('invalid product id')
    return value

def safe_tree(path):
    if path.is_symlink() or not path.is_dir():
        raise InstallError(f'folder missing or symlink: {path}')
    for item in path.rglob('*'):
        if item.is_symlink() or not (item.is_dir() or item.is_file()):
            raise InstallError(f'symlinks and special files are not accepted: {item}')

def digest(path):
    safe_tree(path)
    h = hashlib.sha256()
    # Length framing prevents ambiguous concatenation; directory names are included.
    for item in sorted(path.rglob('*'), key=lambda p: p.relative_to(path).as_posix()):
        name = item.relative_to(path).as_posix().encode('utf-8')
        content = item.read_bytes() if item.is_file() else b''
        h.update(b'F' if item.is_file() else b'D')
        h.update(len(name).to_bytes(8, 'big')); h.update(name)
        h.update(len(content).to_bytes(8, 'big')); h.update(content)
    return h.hexdigest()

def state_dirs(dest):
    if dest.is_symlink() or not dest.is_dir():
        raise InstallError('destination must be an existing real directory')
    for p in [dest / '.sdk-skills', dest / '.sdk-skills' / 'receipts']:
        if p.is_symlink(): raise InstallError(f'state directory is a symlink: {p}')
    return dest / '.sdk-skills' / 'receipts'

def receipt_for(dest, ident):
    file = state_dirs(dest) / (identifier(ident) + '.json')
    if file.is_symlink(): raise InstallError('receipt is a symlink')
    try:
        record=json.loads(file.read_text())
        if record['schema_version'] != 1 or record['id'] != ident or record['folder'] != ident:
            raise ValueError('invalid receipt identity')
        if digest(dest / ident) != record['sha256']:
            raise ValueError('tree digest differs from receipt')
        return record
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise InstallError(f'unknown or locally modified installation {ident}: {exc}') from exc

def read_manifest(path, ident, version):
    identifier(ident)
    Version(version)
    data=json.loads(path.read_text())
    if data.get('schema_version') != 1: raise InstallError('unsupported manifest schema')
    matches=[x for x in data.get('products',[]) if x.get('id') == ident and x.get('version') == version]
    if len(matches) != 1: raise InstallError('select exactly one manifest product and version')
    p=matches[0]
    if p.get('approved') is not True or not REVISION.fullmatch(p.get('revision','')):
        raise InstallError('product must be approved and pinned to a 40-character source revision')
    if not isinstance(p.get('dependencies'), list): raise InstallError('dependency selection unknown')
    for dep in p['dependencies']:
        identifier(dep.get('id'))
        if not isinstance(dep.get('version'),str) or not dep['version']:
            raise InstallError('dependency version unknown')
    return p

def perform(action, dest, ident, manifest=None, version=None, source=None):
    identifier(ident); receipts=state_dirs(dest); target=dest / ident
    if action == 'inspect':
        if not target.exists(): return {'id':ident,'status':'not installed'}
        return receipt_for(dest,ident)
    if action == 'uninstall':
        receipt_for(dest,ident)
        if receipts.exists():
            for file in receipts.glob('*.json'):
                if file.stem == ident: continue
                record=receipt_for(dest, file.stem)
                if any(d.get('id') == ident for d in record.get('dependencies', [])):
                    raise InstallError(f'{file.stem} depends on {ident}')
        shutil.rmtree(target); (receipts/(ident+'.json')).unlink()
        return {'id':ident,'status':'uninstalled'}
    product=read_manifest(manifest,ident,version)
    if target.is_symlink(): raise InstallError('destination product must not be a symlink')
    if action == 'install' and target.exists(): raise InstallError('existing copy left untouched')
    old=None
    if action in ('upgrade','rollback'):
        old=receipt_for(dest,ident)
        if old['version'] == version: raise InstallError('requested version already installed')
    for dep in product['dependencies']:
        installed=receipt_for(dest,dep['id'])
        if installed['version'] != dep['version']:
            raise InstallError(f"dependency {dep['id']} requires selected version {dep['version']}")
    safe_tree(source)
    if source.name != ident: raise InstallError('source folder must match product id')
    import yaml
    try:
        text=(source/'SKILL.md').read_text()
        front=yaml.safe_load(text.split('---\n',2)[1])
        if front.get('name') != ident: raise ValueError('front matter name mismatch')
    except (OSError, IndexError, AttributeError, ValueError) as exc:
        raise InstallError(f'invalid package: {exc}') from exc
    source_hash=digest(source)
    if product.get('sha256') != source_hash: raise InstallError('source digest does not match reviewed manifest')
    receipts.mkdir(parents=True,exist_ok=True)
    work=Path(tempfile.mkdtemp(prefix='.sdk-skill-stage-',dir=dest))
    backup=work/'previous'
    moved=False
    try:
        stage=work/ident; shutil.copytree(source,stage,symlinks=False)
        if digest(stage) != source_hash: raise InstallError('staged folder digest mismatch')
        record={'schema_version':1,'id':ident,'version':version,'listing_type':product.get('listing_type','local'), 'source_url':product.get('source_url'),'revision':product['revision'],'folder':ident,'installed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'dependencies':product['dependencies'],'sha256':source_hash}
        temp_receipt=work/'receipt.json'; temp_receipt.write_text(json.dumps(record,indent=2)+'\n')
        if old:
            os.replace(target,backup); moved=True
        os.replace(stage,target)
        try: os.replace(temp_receipt,receipts/(ident+'.json'))
        except OSError:
            shutil.rmtree(target)
            if moved: os.replace(backup,target); moved=False
            raise
        if backup.exists():
            shutil.rmtree(backup)
        return record
    except BaseException:
        if moved and not target.exists() and backup.exists(): os.replace(backup,target)
        raise
    finally:
        # Preserve the prior tree if recovery itself failed.
        if not backup.exists():
            shutil.rmtree(work,ignore_errors=True)
        else:
            print(f'Recovery incomplete: previous files remain at {backup}', file=__import__('sys').stderr)

def replace_with_backup(dest, ident, manifest, version, source, backup_path):
    """Back up an untrusted copy before replacing it, restoring on failure."""
    identifier(ident)
    receipts=state_dirs(dest); target=dest/ident
    safe_tree(target)
    if backup_path.exists() or backup_path.is_symlink(): raise InstallError('backup path already exists')
    if backup_path.parent.is_symlink() or not backup_path.parent.is_dir(): raise InstallError('backup parent must be an existing directory')
    backup_resolved=backup_path.resolve(); dest_resolved=dest.resolve(); source_resolved=source.resolve()
    if backup_resolved.is_relative_to(dest_resolved) or backup_resolved.is_relative_to(source_resolved) or dest_resolved.is_relative_to(backup_resolved):
        raise InstallError('backup must be outside destination and source')
    product=read_manifest(manifest,ident,version)
    safe_tree(source)
    if source.name!=ident or digest(source)!=product.get('sha256'): raise InstallError('replacement source does not match manifest')
    import yaml
    try:
        parts=(source/'SKILL.md').read_text().split('---\n',2)
        if len(parts)!=3 or parts[0]!='' or yaml.safe_load(parts[1]).get('name')!=ident: raise ValueError('front matter name mismatch')
    except (OSError,ValueError,AttributeError) as exc: raise InstallError(f'invalid package: {exc}') from exc
    for dep in product['dependencies']:
        if receipt_for(dest,dep['id'])['version']!=dep['version']: raise InstallError(f"dependency {dep['id']} version mismatch")
    for file in receipts.glob('*.json'):
        if file.stem==ident: continue
        record=receipt_for(dest,file.stem)
        for dep in record.get('dependencies',[]):
            if dep['id']==ident and dep['version']!=version: raise InstallError(f'{file.stem} requires installed version {dep["version"]}')
    receipt=receipts/(ident+'.json')
    if receipt.is_symlink(): raise InstallError('receipt is a symlink; move it manually')
    original_hash=digest(target)
    backup_path.mkdir()
    try:
        shutil.copytree(target,backup_path/ident,symlinks=False)
        if digest(backup_path/ident)!=original_hash or digest(target)!=original_hash: raise InstallError('backup verification failed or source changed')
        if receipt.exists(): shutil.copyfile(receipt,backup_path/'receipt.json')
    except BaseException:
        shutil.rmtree(backup_path,ignore_errors=True)
        raise
    work=Path(tempfile.mkdtemp(prefix='.sdk-skill-replace-',dir=dest));old=work/ident;oldreceipt=work/'receipt.json'
    moved=False; receipt_moved=False; completed=False
    try:
        os.replace(target,old);moved=True
        if receipt.exists(): os.replace(receipt,oldreceipt);receipt_moved=True
        record=perform('install',dest,ident,manifest,version,source)
        completed=True
        return {'status':'replaced','backup':str(backup_path),'receipt':record}
    except BaseException as exc:
        try:
            if moved and not target.exists(): os.replace(old,target);moved=False
            if receipt_moved and not receipt.exists(): os.replace(oldreceipt,receipt);receipt_moved=False
        except OSError as restore:
            raise InstallError(f'replacement failed ({exc}); recovery failed ({restore}); previous files remain in {work}; backup at {backup_path}') from exc
        raise
    finally:
        if completed or (not old.exists() and not oldreceipt.exists()): shutil.rmtree(work,ignore_errors=True)
        else: print(f'Previous files remain in {work}; backup at {backup_path}',file=__import__('sys').stderr)

def plan_set(dest, manifest, ident, version, source_root):
    """Validate an explicit version set and return dependencies before dependents."""
    state_dirs(dest)
    planned=[]; seen={}; active=set()
    def visit(name, selected):
        identifier(name)
        if name in active: raise InstallError(f'dependency cycle at {name}')
        if name in seen:
            if seen[name] != selected: raise InstallError(f'conflicting selections for {name}')
            return
        active.add(name)
        product=read_manifest(manifest,name,selected)
        for dep in product['dependencies']: visit(dep['id'],dep['version'])
        source=source_root/name
        safe_tree(source)
        if digest(source)!=product.get('sha256'): raise InstallError(f'{name}: source digest mismatch')
        try:
            import yaml
            content=(source/'SKILL.md').read_text()
            parts=content.split('---\n',2)
            if len(parts)!=3 or parts[0]!='' or yaml.safe_load(parts[1]).get('name')!=name:
                raise ValueError('front matter name mismatch')
        except (OSError,IndexError,ValueError,AttributeError) as exc:
            raise InstallError(f'{name}: invalid package: {exc}') from exc
        target=dest/name
        if target.is_symlink(): raise InstallError(f'{name}: destination is symlink')
        installed=False
        if target.exists():
            old=receipt_for(dest,name)
            if old['version'] != selected or old['sha256']!=product['sha256']:
                raise InstallError(f'{name}: existing installation conflicts with selected release')
            installed=True
        planned.append({'id':name,'version':selected,'installed':installed,'revision':product['revision'],'dependencies':product['dependencies'],'license':product.get('license'),'compatibility':product.get('compatibility')})
        seen[name]=selected;active.remove(name)
    visit(ident,version)
    return planned

def install_set(dest,manifest,ident,version,source_root):
    planned=plan_set(dest,manifest,ident,version,source_root)
    installed=[]
    try:
        for item in planned:
            if not item['installed']:
                perform('install',dest,item['id'],manifest,item['version'],source_root/item['id'])
                installed.append(item['id'])
    except BaseException as exc:
        failures=[]
        for name in reversed(installed):
            try: perform('uninstall',dest,name)
            except Exception as recovery: failures.append(f'{name}: {recovery}')
        if failures: raise InstallError(f'install failed: {exc}; rollback incomplete: {failures}') from exc
        raise
    return {'status':'installed','products':planned}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['inspect','install','install-set','upgrade','rollback','uninstall','backup-replace'])
    p.add_argument('--destination',type=Path,required=True)
    p.add_argument('--id',required=True)
    p.add_argument('--manifest',type=Path); p.add_argument('--version'); p.add_argument('--source',type=Path)
    p.add_argument('--source-root',type=Path,help='Directory of reviewed folders for install-set')
    p.add_argument('--backup',type=Path,help='New backup directory outside the destination')
    p.add_argument('--apply',action='store_true',help='Explicitly apply the requested change')
    args=p.parse_args()
    try:
        if args.action == 'backup-replace':
            if not args.manifest or not args.version or not args.source or not args.backup: p.error('manifest, version, source and backup are required')
            if not args.apply:
                product=read_manifest(args.manifest,args.id,args.version)
                print(json.dumps({'action':args.action,'existing':str(args.destination/args.id),'backup':str(args.backup),'source':str(args.source),'selection':product},indent=2))
                print('Preview only. Pass --apply to make this change.')
                return
            print(json.dumps(replace_with_backup(args.destination,args.id,args.manifest,args.version,args.source,args.backup),indent=2))
            return
        if args.action == 'install-set':
            if not args.manifest or not args.version or not args.source_root: p.error('manifest, version and source-root are required')
            plan=plan_set(args.destination,args.manifest,args.id,args.version,args.source_root)
            if not args.apply:
                print(json.dumps({'action':'install-set','destination':str(args.destination),'products':plan},indent=2))
                print('Preview only. Pass --apply to make this change.')
                return
            print(json.dumps(install_set(args.destination,args.manifest,args.id,args.version,args.source_root),indent=2))
            return
        if args.action not in ('inspect','uninstall') and (not args.manifest or not args.version or not args.source): p.error('manifest, version and source are required')
        if args.action not in ('inspect',) and not args.apply:
            if args.action != 'uninstall':
                product=read_manifest(args.manifest,args.id,args.version)
                print(json.dumps({'action':args.action,'destination':str(args.destination),'selection':product,'source':str(args.source),'existing':args.destination.joinpath(args.id).exists()},indent=2))
            else: print(json.dumps(receipt_for(args.destination,args.id),indent=2))
            print('Preview only. Pass --apply to make this change.')
            return
        print(json.dumps(perform(args.action,args.destination,args.id,args.manifest,args.version,args.source),indent=2))
    except (InstallError,OSError,ValueError,KeyError) as exc:
        p.exit(1,f'Error: {exc}\n')
if __name__ == '__main__': main()
