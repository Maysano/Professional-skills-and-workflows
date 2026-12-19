"""Build local assistant folders without executing product content."""
import argparse
import json
from pathlib import Path
import shutil
from library import ROOT
from library import all_products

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
        for resource in data.get('resources', []):
            relative = Path(resource).relative_to(Path('resources') / data['id'])
            dest = folder / 'references' / relative
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT / resource, dest)
if __name__=='__main__': main()
