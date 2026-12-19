"""Resolve a selected workflow path using explicit local product and plugin snapshots."""
from versions import satisfies

def resolve(products, product_id, selected_versions, plugin_index, path_id=None, optional_plugins=()):
    """Return disclosed requirements and blockers; never infer unknown compatibility."""
    by_id={p['id']:p for p in products}
    plugins={p['id']:p for p in plugin_index.get('plugins',[])} if plugin_index and plugin_index.get('schema_version')=='1.0' and plugin_index.get('revision') else {}
    found={}; blockers=[]; visited=set(); active=set()
    def add_plugin(reference, origin, required):
        ident=reference['id']; entry=found.setdefault(ident,{'id':ident,'origins':[],'required':False,'constraints':[],'record':plugins.get(ident)})
        entry['required'] |= required
        if origin not in entry['origins']:entry['origins'].append(origin)
        constraint=reference.get('constraint')
        if constraint and constraint not in entry['constraints']:entry['constraints'].append(constraint)
        if required and not constraint: blockers.append(f'{origin}: {ident} plugin compatibility unknown')
        if required and ident not in plugins: blockers.append(f'{origin}: {ident} missing from pinned plugin index')
    def visit(ident):
        if ident in active: blockers.append(f'cycle at {ident}');return
        if ident in visited:return
        p=by_id.get(ident)
        if not p: blockers.append(f'missing skill {ident}');return
        active.add(ident)
        declared=p.get('plugins')
        if declared is None: blockers.append(f'{ident}: plugin requirements unknown')
        else:
            for ref in declared:
                if ref.get('required') or ref['id'] in optional_plugins: add_plugin(ref,ident,bool(ref.get('required')))
        for dep in p.get('dependencies',[]):
            if not dep.get('required'): continue
            version=selected_versions.get(dep['id'])
            if not version or not dep.get('constraint'):
                blockers.append(f"{ident}: {dep['id']} selected version or compatibility unknown")
            elif not satisfies(version,dep['constraint']):
                blockers.append(f"{ident}: {dep['id']} selected version incompatible")
            elif dep['id'] in by_id and by_id[dep['id']]['version'] != version:
                blockers.append(f"{ident}: selected source for {dep['id']} is unavailable")
            visit(dep['id'])
        active.remove(ident); visited.add(ident)
    visit(product_id)
    p=by_id.get(product_id,{})
    paths=p.get('workflow_paths',[])
    if path_id:
        path=next((x for x in paths if x['id']==path_id),None)
        if path is None: blockers.append(f'unknown workflow path {path_id}')
        else:
            declared={x['id']:x for x in p.get('plugins') or []}
            for ident in path.get('required_plugins',[]):
                if ident not in declared: blockers.append(f'{path_id}: undeclared plugin {ident}')
                else: add_plugin(declared[ident],f'path:{path_id}',True)
            for ident in path.get('optional_plugins',[]):
                if ident in optional_plugins:
                    if ident not in declared: blockers.append(f'{path_id}: undeclared plugin {ident}')
                    else:add_plugin(declared[ident],f'path:{path_id}',False)
            for ident in path.get('required_skills',[]):
                declaration=next((d for d in p.get('dependencies',[]) if d['id']==ident),None)
                if not declaration: blockers.append(f'{path_id}: undeclared skill {ident}')
                else:
                    version=selected_versions.get(ident)
                    if not version or not declaration.get('constraint') or not satisfies(version,declaration['constraint']): blockers.append(f'{path_id}: {ident} version unknown or incompatible')
                    visit(ident)
    for ident, entry in found.items():
        if not entry['required']: continue
        record=entry['record'] or {}
        selected=record.get('selected_version')
        scheme=record.get('version_scheme')
        if not selected or scheme not in ('semver','pep440'):
            blockers.append(f'{ident}: selected plugin version or version scheme unknown')
            continue
        for constraint in entry['constraints']:
            try:
                if scheme=='semver': compatible=satisfies(selected,constraint)
                else:
                    from packaging.specifiers import SpecifierSet
                    compatible=selected in SpecifierSet(constraint)
                if not compatible: blockers.append(f'{ident}: incompatible selected plugin version')
            except (ValueError,TypeError): blockers.append(f'{ident}: invalid plugin version constraint')
    return {'requirements':sorted(found.values(),key=lambda x:x['id']),'blockers':sorted(set(blockers)),'complete':not blockers}
