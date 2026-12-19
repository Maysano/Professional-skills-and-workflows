"""Build local assistant folders without executing product content."""
import argparse
import json
from pathlib import Path
import shutil
from library import ROOT
from library import all_products
from dependencies import resolve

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
        folder=args.output/data['id']; (folder/'references').mkdir(parents=True)
        (folder/'SKILL.md').write_text('---\nname: '+json.dumps(data['id'])+'\ndescription: '+json.dumps(data['purpose'],ensure_ascii=False)+'\n---\n\n'+body+'\n')
        (folder/'references/setup.md').write_text('# SDK setup\n\nCheck `open-data-products --version`. See https://github.com/Open-Data-Product-Initiative/odp-agent-sdk for installation and diagnostics. Ask before installation or sending data to a provider.\n')
        all_data=[p for p,_ in products]
        selected={p['id']:p['version'] for p in all_data}
        views=[('Global requirements',None)] + [(p.get('name',p['id']),p['id']) for p in data.get('workflow_paths',[])]
        lines=['# Plugin dependencies','','No approved plugin index or dependency selection is bundled; links, availability and compatibility remain unverified.']
        for title,path_id in views:
            result=resolve(all_data,data['id'],selected,None,path_id)
            lines.extend(['','## '+title])
            for entry in result['requirements']:
                lines.append('- '+entry['id']+'; required: '+str(entry['required']).lower()+'; origins: '+', '.join(entry['origins'])+'; constraints: '+(', '.join(entry['constraints']) or 'unknown')+'; product and installation links: unknown')
            if not result['requirements'] and not result['blockers']:
                lines.append('No plugins required for this verified selection.')
            for problem in result['blockers']: lines.append('- Blocked or unknown: '+problem)
        optional=[p['id'] for p in data.get('plugins') or [] if not p.get('required')]
        if optional: lines.extend(['','Optional plugins (verify before selection): '+', '.join(optional)])
        (folder/'references/plugin-dependencies.md').write_text('\n'.join(lines)+'\n')
        for resource in data.get('resources', []):
            relative = Path(resource).relative_to(Path('resources') / data['id'])
            dest = folder / 'references' / relative
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT / resource, dest)
if __name__=='__main__': main()
