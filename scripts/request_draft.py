"""Create a non-executable draft skill folder from a GitHub issue event."""
import argparse
import json
import re
from pathlib import Path
import yaml
from library import DOMAINS, ID

MARKER = '<!-- skill-request: replace this draft and remove this marker -->'

def fields(body):
    parts=re.split(r'^### ([^\n]+)\s*$',body or '',flags=re.MULTILINE)
    return {parts[i].strip():parts[i+1].strip() for i in range(1,len(parts)-1,2)}

def create(event, root):
    issue=event.get('issue') or {}; number=issue.get('number'); data=fields(issue.get('body'))
    if not isinstance(number,int) or isinstance(number,bool) or number<1:
        raise ValueError('issue number must be a positive integer')
    if not {'Request type','Skill ID','Outcome and problem','Area','Intended users and scenario','Target environments'} <= data.keys():
        raise ValueError('not a skill or workflow request form')
    ident=data['Skill ID'].strip()
    if not ID.fullmatch(ident) or len(ident)>64:
        raise ValueError('Skill ID must use lowercase letters, digits and single hyphens; maximum 64 characters')
    request_type=data['Request type'].strip()
    if request_type not in ('Skill','Workflow','Unsure'): raise ValueError('invalid request type')
    kind='workflow' if request_type=='Workflow' else 'skill'
    area=data['Area'].strip()
    if area not in DOMAINS and area not in ('SDK-wide','cross-domain','another domain'):
        raise ValueError('invalid requested area')
    target=root/'skills'/ident
    if (root/'catalog'/'external'/(ident+'.yaml')).exists(): raise ValueError('skill ID already exists as an external listing')
    if target.exists() or target.is_symlink(): raise ValueError('skill ID already exists')
    template=(root/'templates'/f'{kind}-template.md').read_text()
    _,header,body=template.split('---\n',2)
    front=yaml.safe_load(header);meta=front['metadata']
    front['name']=ident;front['description']=f'Draft for request #{number}; describe the outcome and trigger before merging.'
    meta['odps-display-name']=f'Draft request {number}'
    meta['odps-kind']='workflow' if kind=='workflow' else 'skill'
    meta['odps-scope']='domain' if area in DOMAINS or area=='another domain' else ('cross-domain' if area=='cross-domain' else 'sdk')
    meta['odps-domains']=json.dumps([area] if area in DOMAINS else [])
    target.mkdir(parents=True)
    (target/'SKILL.md').write_text('---\n'+yaml.safe_dump(front,sort_keys=False,allow_unicode=True,width=1000000)+'---\n\n'+MARKER+'\n'+body)
    (target/'RELEASE-HISTORY.md').write_text('# Release history\n\n## 0.1.0 — draft\n\nDescribe the initial change, evidence and limitations before merging.\n')
    return {'issue':number,'id':ident,'kind':kind,'area':area,'branch':f'skill-request/{number}/{ident}'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--event',type=Path,required=True);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();result=create(json.loads(args.event.read_text()),args.root);args.output.write_text(json.dumps(result))
if __name__=='__main__':main()
