"""Generate deterministic draft catalog views."""
import json
from library import ROOT, all_products

def main():
    products=[dict(p,artifact=('skills/'+p['id']+'/SKILL.md') if p['source_type']=='local' else None) for p,_ in all_products()]
    (ROOT/'catalog').mkdir(exist_ok=True)
    (ROOT/'catalog/index.json').write_text(json.dumps({'schema_version':'0.1.0','products':products},indent=2,ensure_ascii=False)+'\n')
    lines=['# Draft catalog','','These entries are experimental drafts, not approved releases.','']
    for p in products:
        link=p.get('canonical_url') if p['source_type']=='external' else '../'+p['artifact']
        lines.append(f"- [{p['name']}]({link}) — {p['purpose']} ({p['status']}; {p['version']})")
    (ROOT/'catalog/README.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__': main()
