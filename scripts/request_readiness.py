"""Check whether a request-generated skill has been completed for merge."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from packaging.specifiers import SpecifierSet
from library import ROOT, all_products
from versions import satisfies
from request_draft import MARKER

BRANCH=re.compile(r'^skill-request/([1-9][0-9]*)/([a-z0-9]+(?:-[a-z0-9]+)*)$')
PLACEHOLDERS=('Describe the outcome and when to use','Draft for request #','Draft request ','# Skill title','# Workflow title','**Required: keep this section','Describe the initial change, evidence and limitations before merging.','Describe each path, its required and optional plugins','Provide a concise synthetic input and expected outcome','List required and optional inputs and questions','Explain how Claude and Codex can check prerequisites','When a required SDK or plugin is missing','For each required commercial plugin, ask','Test the checks with prerequisites available and unavailable','Provide the ordered, task-specific instructions','Describe blocking questions, review points','Describe deliverables and how to report')

def check(root, ident):
    products={p['id']:p for p,_ in all_products(root)}
    if ident not in products: raise ValueError(f'{ident}: requested skill is missing')
    p=products[ident];skill=root/p['source'];history=root/p['history']
    content=skill.read_text(); history_text=history.read_text()
    body=content.split('---\n',2)[2]
    checking=body.split('## Checks for Claude and Codex',1)[1].split('## Steps',1)[0]
    if MARKER in content or any(x in content or x in history_text for x in PLACEHOLDERS):
        raise ValueError(f'{ident}: finish the template and remove all draft markers')
    if not p.get('owner') or not p.get('license') or not p.get('creators') or not p.get('maintainers'):
        raise ValueError(f'{ident}: owner, license, creator and maintainer are required')
    if p.get('plugins') is None: raise ValueError(f'{ident}: establish whether plugins are required')
    for plugin in p['plugins']:
        if not plugin.get('required'): continue
        diagnostic=plugin.get('check') or {}
        if not plugin.get('version_constraint') or plugin.get('version_scheme') not in ('semver','pep440') or not plugin.get('installation_url') or not plugin.get('installation_command') or not plugin.get('license_class') or diagnostic.get('status')!='verified' or not diagnostic.get('method') or not diagnostic.get('evidence'):
            raise ValueError(f"{ident}: required plugin {plugin['id']} needs verified installation and local-check metadata")
        evidence=urlparse(diagnostic['evidence'])
        if evidence.scheme!='https' or not evidence.hostname or evidence.username or evidence.password:
            raise ValueError(f"{ident}: required plugin {plugin['id']} evidence must be a public HTTPS URL")
        if plugin['version_scheme']=='pep440': SpecifierSet(plugin['version_constraint'])
        else: satisfies('0.0.0',plugin['version_constraint'])
        if plugin['license_class']=='commercial':
            details=plugin.get('details_url');verification=plugin.get('verification') or {}
            url=urlparse(details) if isinstance(details,str) else None
            if not url or url.scheme!='https' or not url.hostname or url.username or url.password or verification.get('status')!='verified' or details not in checking or not re.search(r'licen[sc]e|entitlement',checking,re.IGNORECASE) or not re.search(r'purchase|buy|obtain',checking,re.IGNORECASE):
                raise ValueError(f"{ident}: commercial plugin {plugin['id']} needs inline license and verified purchase guidance")
        if diagnostic['method'] not in checking or plugin['installation_command'] not in checking:
            raise ValueError(f"{ident}: required plugin {plugin['id']} installation command and local check must appear in the skill")
    sdk=p.get('sdk') or {}
    if sdk.get('package'):
        if not sdk.get('constraint') or not sdk.get('evidence'): raise ValueError(f'{ident}: SDK version constraint and evidence are required')
        SpecifierSet(sdk['constraint'])
    if p['version'] not in history_text: raise ValueError(f'{ident}: release history must include its version')
    if not any(env.get('status') in ('untested','supported') for env in p['environments'].values()):
        raise ValueError(f'{ident}: record target environment status')
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--event',type=Path,required=True);args=p.parse_args()
    event=json.loads(args.event.read_text());pr=event.get('pull_request') or {};branch=(pr.get('head') or {}).get('ref','')
    match=BRANCH.fullmatch(branch)
    if not match:
        print('Not a request-generated PR; request readiness check skipped.')
        return
    check(ROOT,match.group(2));print('Request-generated skill readiness checks passed.')
if __name__=='__main__':main()
