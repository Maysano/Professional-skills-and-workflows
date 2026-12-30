"""Generate deterministic draft catalog views."""
import json
from library import ROOT, all_products
from plugin_releases import published_releases, release_collections

def build_collections(products, definitions):
    """Expand curated membership in order from the same product revision."""
    by_id = {product['id']: product for product in products}
    result = []
    ids = set()
    for definition in definitions:
        ident = definition['id']
        members = definition['members']
        if ident in ids or not members or len(members) != len(set(members)):
            raise ValueError(f'Invalid collection or duplicate members: {ident}')
        ids.add(ident)
        rows = []
        for member in members:
            product = by_id[member]
            product.setdefault('collections', []).append(ident)
            rows.append({key: product[key] for key in ('id', 'name', 'purpose', 'kind', 'version', 'status')})
        result.append({**definition, 'members': rows})
    return {'schema_version': '1.0', 'collections': result}


def main():
    products=[dict(p,artifact=p['source'] if p['source_type']=='local' else None) for p,_ in all_products()]
    definitions = json.loads((ROOT/'catalog/collection-definitions.json').read_text())
    releases = published_releases(ROOT)
    collections = build_collections(products, definitions + release_collections(releases))
    (ROOT/'catalog/plugin-releases.json').write_text(json.dumps({'schema':1,'releases':releases}, indent=2, ensure_ascii=False)+'\n')
    (ROOT/'catalog/collections.json').write_text(json.dumps(collections, indent=2, ensure_ascii=False)+'\n')
    (ROOT/'catalog').mkdir(exist_ok=True)
    (ROOT/'catalog/index.json').write_text(json.dumps({'schema_version':'0.2.0','products':products},indent=2,ensure_ascii=False)+'\n')
    lines=['# Draft catalog','','These entries are experimental drafts, not approved releases.','']
    for p in products:
        link=p.get('canonical_url') if p['source_type']=='external' else '../'+p['artifact']
        lines.append(f"- [{p['name']}]({link}) — {p['purpose']} ({p['status']}; {p['version']})")
    (ROOT/'catalog/README.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__': main()
