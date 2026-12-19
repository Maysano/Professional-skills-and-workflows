"""Build local assistant folders without executing product content."""
import argparse
import json
from pathlib import Path
import shutil
import yaml
from library import ROOT
from library import all_products

def skill_frontmatter(data):
    meta = {'version': data['version'], 'odps-display-name': data['name'], 'odps-status': data['status'], 'odps-kind': data['kind'], 'odps-scope': data['scope'], 'odps-source-type': data['source_type'], 'odps-release-history': data['history'], 'odps-source-path': data['source'], 'odps-catalog-path': 'catalog/index.json'}
    for key in ('domains','license','owner','creators','maintainers','sdk','plugins','dependencies','environments','effects','execution_paths','workflow_paths','resources'):
        meta['odps-'+key.replace('_','-')] = json.dumps(data.get(key),ensure_ascii=False,sort_keys=True,separators=(',',':'))
    front = {'name':data['id'],'description':data['purpose']}
    if data.get('license') is not None: front['license']=data['license']
    front['metadata']=meta
    return front

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path,help='Empty output directory')
    args=parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        parser.error('output must be empty')
    products=all_products()
    for data,body in products:
        if data['source_type'] != 'local':
            continue
        folder=args.output/data['id']; folder.mkdir(parents=True)
        front=skill_frontmatter(data)
        (folder/'SKILL.md').write_text('---\n'+yaml.safe_dump(front,sort_keys=False,allow_unicode=True,width=1000000)+'---\n\n'+body+'\n')
        for resource in data.get('resources', []):
            relative = Path(resource).relative_to(Path('resources') / data['id'])
            dest = folder / 'references' / relative
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT / resource, dest)
if __name__=='__main__': main()
