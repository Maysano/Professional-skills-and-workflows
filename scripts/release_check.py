"""Validate an explicitly approved release baseline and selected source tree offline."""
import argparse
import hashlib
import json
from pathlib import Path
from library import ROOT, all_products
from versions import Version, satisfies
from dependencies import resolve
from git_provenance import digest_at_commit
from packaging.specifiers import SpecifierSet

def product_files(data):
    files=[data['source']]
    if data.get('history'): files.append(data['history'])
    return files+sorted(data.get('resources',[]))

def product_digest(data, root):
    h=hashlib.sha256()
    files=product_files(data)
    for name in files:
        blob=(root/name).read_bytes(); key=name.encode('utf8')
        h.update(len(key).to_bytes(8,'big'));h.update(key)
        h.update(len(blob).to_bytes(8,'big'));h.update(blob)
    return h.hexdigest()

def check_baseline(products, baseline, root=ROOT):
    if baseline.get('schema_version') != 1 or baseline.get('approved') is not True:
        raise ValueError('baseline must be an approved version 1 release record')
    selected={p['id']:p for p in products}
    seen=set()
    for old in baseline.get('products',[]):
        ident=old['id']; version=old['version']; Version(version)
        revision=old.get('revision',''); checksum=old.get('sha256','')
        if len(revision)!=40 or any(c not in '0123456789abcdef' for c in revision) or len(checksum)!=64 or any(c not in '0123456789abcdef' for c in checksum):
            raise ValueError(f'{ident}: baseline needs immutable revision and content digest')
        if ident in seen: raise ValueError(f'duplicate baseline product: {ident}')
        seen.add(ident)
        if ident not in selected: continue
        product=selected[ident]
        if product['source_type']!='local': continue
        new=Version(product['version']); previous=Version(version)
        if new < previous: raise ValueError(f'{ident}: version decreased')
        if new == previous and product_digest(product,root) != old['sha256']:
            raise ValueError(f'{ident}: product content changed without version bump')
        history=(root/product['history']).read_text()
        if product['version'] not in history: raise ValueError(f'{ident}: missing history entry')
    return True

def validate_selection(products, selection, root=ROOT, plugin_index=None, verify_git=False):
    if selection.get('schema_version') != 1 or selection.get('approved') is not True:
        raise ValueError('selection must be approved schema version 1')
    selected={}
    for item in selection.get('products',[]):
        if item['id'] in selected: raise ValueError('duplicate selected product')
        Version(item['version'])
        rev=item.get('revision','')
        if len(rev)!=40 or any(c not in '0123456789abcdef' for c in rev): raise ValueError('selection needs immutable revision')
        selected[item['id']]=item
    available={p['id']:p for p in products}
    for ident,item in selected.items():
        if ident not in available or available[ident]['version'] != item['version']:
            raise ValueError(f'{ident}: selected source version unavailable')
        p=available[ident]
        if p['source_type']=='local':
            if item.get('sha256') != product_digest(p,root):
                raise ValueError(f'{ident}: selected content digest does not match source')
            if verify_git:
                files=product_files(p)
                if digest_at_commit(root,item['revision'],files) != item['sha256']:
                    raise ValueError(f'{ident}: source revision does not contain selected product bytes')
        if not p.get('owner') or not p.get('license') or not p.get('maintainers'):
            raise ValueError(f'{ident}: owner, maintainer and license are required for release')
        sdk=p.get('sdk') or {}
        if not sdk.get('constraint') or not sdk.get('evidence'):
            raise ValueError(f'{ident}: SDK compatibility or evidence unknown')
        if sdk.get('version_scheme') != 'pep440': raise ValueError(f'{ident}: SDK version scheme unknown')
        versions=SpecifierSet(sdk['constraint'])
        if not item.get('sdk_version') or item['sdk_version'] not in versions:
            raise ValueError(f'{ident}: selected SDK version unknown or incompatible')
        for dep in p.get('dependencies',[]):
            if not dep['required']: continue
            selected_dep=selected.get(dep['id']); constraint=dep.get('constraint')
            if not selected_dep or not constraint:
                raise ValueError(f"{ident}: required dependency {dep['id']} selection or compatibility unknown")
            if not satisfies(selected_dep['version'],constraint):
                raise ValueError(f"{ident}: incompatible dependency {dep['id']}")
    versions={key:item['version'] for key,item in selected.items()}
    for ident in selected:
        paths=[None]+[path['id'] for path in available[ident].get('workflow_paths',[])]
        for path in paths:
            result=resolve(products,ident,versions,plugin_index,path)
            if result['blockers']: raise ValueError(f"{ident}: incomplete requirements: {'; '.join(result['blockers'])}")
    return True

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True); parser.add_argument('--selection',type=Path,required=True)
    parser.add_argument('--plugin-index',type=Path)
    args=parser.parse_args(); products=[p for p,_ in all_products()]
    check_baseline(products,json.loads(args.baseline.read_text()))
    validate_selection(products,json.loads(args.selection.read_text()),plugin_index=json.loads(args.plugin_index.read_text()) if args.plugin_index else None,verify_git=True)
    print('Release metadata checks passed; human review and release evidence still required.')
if __name__=='__main__': main()
