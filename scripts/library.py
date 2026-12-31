"""Offline parsing and validation of canonical skill sources."""
import json
import re
import ipaddress
from pathlib import Path
import yaml
from urllib.parse import urlparse
from versions import Version, satisfies

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DOMAINS = frozenset(('education','finance','healthcare','government','retail','manufacturing','transport-logistics','energy-utilities','agriculture-food','telecommunications'))
VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$")

def sources(root=ROOT):
    return sorted((root / 'skills').glob('*/SKILL.md'))

def load(path, root=ROOT):
    if path.is_symlink() or path.parent.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'{path}: skill must be inside repository and not a symlink')
    raw = path.read_text(encoding='utf-8')
    parts = raw.split('---\n', 2)
    if len(parts) != 3 or parts[0] != '':
        raise ValueError(f'{path}: expected YAML front matter')
    front = yaml.safe_load(parts[1])
    if not isinstance(front, dict) or not isinstance(front.get('metadata'), dict):
        raise ValueError(f'{path}: front matter and metadata must be mappings')
    meta = front['metadata']
    if not all(isinstance(k,str) and isinstance(v,str) for k,v in meta.items()):
        raise ValueError(f'{path}: metadata keys and values must be strings')
    try:
        data = {'id': front['name'], 'purpose': front['description'],
                'name': meta['odps-display-name'], 'version': meta['version'],
                'status': meta['odps-status'], 'kind': meta['odps-kind'],
                'scope': meta['odps-scope'], 'history': meta['odps-release-history'],
                'source_type': 'local'}
        for key in ('domains','license','owner','creators','maintainers','sdk','plugins','dependencies','environments','effects','execution_paths','workflow_paths','resources'):
            data[key] = json.loads(meta['odps-'+key.replace('_','-')])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f'{path}: missing or invalid skill metadata: {exc}') from exc
    if data['history'] != 'RELEASE-HISTORY.md':
        raise ValueError(f'{path}: release history must be RELEASE-HISTORY.md in the skill folder')
    data['history']=(path.parent/'RELEASE-HISTORY.md').relative_to(root).as_posix()
    catalog_url='https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json'
    if meta.get('odps-catalog-url') != catalog_url or 'odps-catalog-path' in meta:
        raise ValueError(f'{path}: catalog metadata must use the public catalog URL')
    sdk=data.get('sdk')
    if not isinstance(sdk,dict): raise ValueError(f'{path}: sdk metadata must be a mapping')
    evidence=sdk.get('evidence')
    if evidence is not None:
        url=urlparse(evidence) if isinstance(evidence,str) else None
        if not url or url.scheme!='https' or not url.hostname or url.username or url.password:
            raise ValueError(f'{path}: SDK evidence must be a public HTTPS URL or unknown')
    if data['license'] != front.get('license'):
        raise ValueError(f'{path}: license front matter and metadata disagree')
    body = parts[2]
    instructions = body
    required_sections = ('Goal', 'Inputs', 'Checks for Claude and Codex', 'Steps', 'Decisions and review', 'Output', 'Example')
    last = -1
    for section in required_sections:
        heading = '## ' + section
        matches = list(re.finditer(r'^' + re.escape(heading) + r'[ \t]*$', body, re.MULTILINE))
        if len(matches) != 1 or matches[0].start() <= last:
            raise ValueError(f'{path}: include exactly one {heading} section in the required order in the skill')
        last = matches[0].start()
        remaining = body[matches[0].end():]
        next_section = re.search(r'^#{1,2}[ \t]+', remaining, re.MULTILINE)
        content = remaining[:next_section.start()] if next_section else remaining
        if not re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL).strip():
            raise ValueError(f'{path}: {heading} must not be empty')
    for field in ('id','name','purpose','kind','scope','version','status','history'):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f'{path}: {field} is required')
    if not ID.fullmatch(data['id']) or data['id'] != path.parent.name or len(data['id']) > 64:
        raise ValueError(f'{path}: id must match skill folder and use lowercase letters, digits and hyphens')
    if not VERSION.fullmatch(data['version']) or any(x.isdigit() and len(x)>1 and x.startswith('0') for x in data['version'].split('+')[0].partition('-')[2].split('.') if x):
        raise ValueError(f'{path}: invalid version')
    Version(data['version'])
    if len(data['purpose']) > 1024:
        raise ValueError(f'{path}: purpose must not exceed 1024 characters')
    if data['kind'] not in ('skill','workflow') or data['scope'] not in ('sdk','domain','cross-domain'):
        raise ValueError(f'{path}: invalid kind or scope')
    if data['kind'] == 'workflow':
        steps = instructions.split('## Steps', 1)[1].split('## Decisions and review', 1)[0]
        paths = list(re.finditer(r'^### Paths[ \t]*$', steps, re.MULTILINE))
        if len(paths) != 1 or not steps[paths[0].end():].strip():
            raise ValueError(f'{path}: workflow Steps must include one non-empty ### Paths section')
    domains=data.get('domains')
    if not isinstance(domains,list) or any(not isinstance(d,str) or d not in DOMAINS for d in domains) or len(domains)!=len(set(domains)):
        raise ValueError(f'{path}: invalid or duplicate domain')
    if data['scope']=='domain' and not domains:
        raise ValueError(f'{path}: domain-scoped skills require a domain')
    if data['scope']=='cross-domain' and len(domains)<2:
        raise ValueError(f'{path}: cross-domain skills require at least two domains')
    if data['status'] not in ('experimental','stable','deprecated'):
        raise ValueError(f'{path}: invalid lifecycle status')
    if not isinstance(data.get('environments'), dict):
        raise ValueError(f'{path}: environments must be a mapping')
    for name, env in data['environments'].items():
        if name not in ('codex','claude-code','cli') or not isinstance(env, dict) or env.get('status') not in ('supported','untested','planned','unsupported'):
            raise ValueError(f'{path}: invalid environment {name}')
        if env['status']=='supported' and (not env.get('evidence') or not env.get('tested_versions')):
            raise ValueError(f'{path}: supported environment needs test evidence and versions')
    if data['status']=='stable' and (not data.get('owner') or not data.get('maintainers') or not data.get('license')):
        raise ValueError(f'{path}: stable products need owner, maintainer and license')
    resources=data.get('resources')
    if not isinstance(resources,list) or any(not isinstance(x,str) for x in resources) or len(resources)!=len(set(resources)):
        raise ValueError(f'{path}: invalid resource list')
    for name in resources:
        rel=Path(name)
        if rel.is_absolute() or '..' in rel.parts or rel.as_posix()!=name:
            raise ValueError(f'{path}: invalid resource path {name}')
        candidate=path.parent/name
        if not candidate.resolve().is_relative_to(path.parent.resolve()) or not candidate.is_file() or candidate.is_symlink() or any(p.is_symlink() for p in candidate.parents if p!=path.parent and p.is_relative_to(path.parent)):
            raise ValueError(f'{path}: invalid resource {name}')
        if candidate.resolve() in (path.resolve(), (root/data['history']).resolve()): raise ValueError(f'{path}: skill and history must not be listed as resources')
    data['resources']=[(path.parent/name).relative_to(root).as_posix() for name in resources]
    folder_files=[]
    for candidate in path.parent.rglob('*'):
        if candidate.is_symlink() or not (candidate.is_file() or candidate.is_dir()):
            raise ValueError(f'{path}: invalid resource or symlink {candidate}')
        if candidate.is_file() and candidate not in (path, root/data['history']):
            folder_files.append(candidate.relative_to(root).as_posix())
    if set(folder_files)!=set(data['resources']):
        raise ValueError(f'{path}: invalid resource list; declare every additional file in metadata')
    plugins=data.get('plugins')
    if plugins is not None:
        if not isinstance(plugins,list): raise ValueError(f'{path}: plugins must be a list or null')
        plugin_ids=[]
        for plugin in plugins:
            if not isinstance(plugin,dict) or not ID.fullmatch(plugin.get('id','')) or not isinstance(plugin.get('required'),bool):
                raise ValueError(f'{path}: invalid plugin requirement')
            plugin_ids.append(plugin['id'])
            store_id=plugin.get('store_plugin_id')
            if store_id is not None and (not isinstance(store_id,str) or not ID.fullmatch(store_id) or len(store_id)>64):
                raise ValueError(f'{path}: invalid store plugin ID')
            for field in ('details_url','installation_url'):
                value=plugin.get(field)
                if value is not None:
                    url=urlparse(value)
                    if url.scheme!='https' or not url.hostname or url.username or url.password:
                        raise ValueError(f'{path}: invalid plugin {field}')
        if len(plugin_ids)!=len(set(plugin_ids)): raise ValueError(f'{path}: duplicate plugin ID')
    else: plugin_ids=[]
    paths=data.get('workflow_paths',[])
    if not isinstance(paths,list) or sum(bool(p.get('default')) for p in paths)>1:
        raise ValueError(f'{path}: invalid workflow paths or multiple defaults')
    path_ids=[]
    for item in paths:
        ident=item.get('id','')
        if not ID.fullmatch(ident) or ident in path_ids: raise ValueError(f'{path}: invalid or duplicate path ID')
        path_ids.append(ident)
        for key in ('required_plugins','optional_plugins'):
            values=item.get(key,[])
            if len(values)!=len(set(values)) or any(x not in plugin_ids for x in values):
                raise ValueError(f'{path}: invalid {key} in {ident}')
        if set(item.get('required_plugins',[])) & set(item.get('optional_plugins',[])):
            raise ValueError(f'{path}: plugin cannot be required and optional in the same path')
        skills=[d.get('id') for d in data.get('dependencies',[])]
        if any(x not in skills for x in item.get('required_skills',[])):
            raise ValueError(f'{path}: undeclared path skill')
    history=(root/data['history']).resolve()
    if not history.is_relative_to(root.resolve()) or not history.is_file() or (root / data['history']).is_symlink():
        raise ValueError(f'{path}: invalid history path')
    for target in re.findall(r'(?<!!)\[[^\]]+\]\(([^)]+)\)',body):
        target=target.split('#',1)[0]
        if not target: continue
        parsed=urlparse(target)
        if parsed.scheme:
            if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError(f'{path}: invalid external link {target}')
        elif target.startswith('references/'):
            resources={Path(x).relative_to(path.parent.relative_to(root)).as_posix() for x in data.get('resources',[])}
            if target not in resources: raise ValueError(f'{path}: undeclared packaged reference {target}')
        else:
            reference=(path.parent/target).resolve()
            if not reference.is_relative_to(root.resolve()) or not reference.is_file():
                raise ValueError(f'{path}: broken or unsafe link {target}')
    data['source'] = path.relative_to(root).as_posix()
    if data['kind'] == 'skill':
        from skill_guidance import check_install_commands
        checks = body.split('\n## Checks for Claude and Codex', 1)[1].split('\n## ', 1)[0]
        check_install_commands(re.sub(r'<!--.*?-->', '', checks, flags=re.DOTALL), data.get('plugins'))
    return data, body.strip()


def external_sources(root=ROOT):
    return sorted((root / 'catalog/external').glob('*.yaml'))

def external(path, root=ROOT):
    if path.is_symlink(): raise ValueError(f'{path}: external listing cannot be a symlink')
    data=yaml.safe_load(path.read_text(encoding='utf-8'))
    if not isinstance(data,dict): raise ValueError(f'{path}: external listing must be a mapping')
    for field in ('id','name','purpose','version','owner','license','canonical_url'):
        if not isinstance(data.get(field),str) or not data[field].strip():
            raise ValueError(f'{path}: external listing requires {field}')
    ident=data['id']
    if not ID.fullmatch(ident) or ident!=path.stem or len(ident)>64: raise ValueError(f'{path}: invalid ID')
    Version(data['version'])
    url=urlparse(data['canonical_url'])
    hostname=url.hostname or ''
    try: non_public=not ipaddress.ip_address(hostname).is_global
    except ValueError: non_public=hostname=='localhost' or hostname.endswith(('.localhost','.local','.internal')) or '.' not in hostname
    if url.scheme!='https' or not hostname or url.username or url.password or non_public:
        raise ValueError(f'{path}: canonical_url must be a public HTTPS URL without credentials')
    if data.get('source_type')!='external' or data.get('linking_permission') is not True:
        raise ValueError(f'{path}: external source and linking permission are required')
    if data.get('status') not in ('experimental','stable','deprecated','archived'):
        raise ValueError(f'{path}: invalid status')
    data['source']=path.relative_to(root).as_posix()
    return data,None

def all_products(root=ROOT):
    products = [load(p,root) for p in sources(root)] + [external(p,root) for p in external_sources(root)]
    from plugin_releases import release_products
    products.extend(release_products(root))
    products.sort(key=lambda item: item[0]['id'])
    ids = [p[0]['id'] for p in products]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate product ID')
    for data,_ in products:
        for dep in data.get('dependencies',[]):
            if not isinstance(dep,dict) or not ID.fullmatch(dep.get('id','')) or not isinstance(dep.get('required'),bool):
                raise ValueError(f"{data['id']}: malformed skill dependency")
            constraint=dep.get('constraint')
            if constraint is not None: satisfies('0.0.0',constraint)
            if data['status']=='stable' and dep['required'] and constraint is None:
                raise ValueError(f"{data['id']}: required dependency constraint unknown")
    graph={p[0]['id']:[d['id'] for d in p[0].get('dependencies',[]) if d.get('required')] for p in products}
    def visit(node, active, done):
        if node in active: raise ValueError(f'dependency cycle: {node}')
        if node in done: return
        if node not in graph: raise ValueError(f'missing dependency: {node}')
        active.add(node)
        for dep in graph[node]: visit(dep,active,done)
        active.remove(node); done.add(node)
    done=set()
    for node in graph: visit(node,set(),done)
    return products
