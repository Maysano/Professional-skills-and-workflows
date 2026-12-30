"""Generate public skill and collection records from published release inventories."""
import json


def published_releases(root):
    records = []
    for path in sorted((root / 'catalog/releases').glob('*.json')):
        record = json.loads(path.read_text())
        if record['slug'] != path.stem:
            raise ValueError(f'Unexpected release slug in {path}')
        ids = [skill['id'] for skill in record['skills']]
        if sorted(ids) != sorted(record['inventory']['skills']) or len(ids) != len(set(ids)):
            raise ValueError(f'Skill inventory mismatch in {path}')
        records.append(record)
    return records


def release_products(root):
    for record in published_releases(root):
        slug = record['slug']
        for skill in record['skills']:
            yield dict(
                **skill, kind='skill', scope='domain', status='experimental',
                source_type='external', source=f'catalog/releases/{slug}.json',
                source_revision=record['revision'], canonical_url=f'https://plugins.maysano.com/plugins/{slug}/',
                linking_permission=True, owner='Maysano', license='Proprietary',
                creators=[], maintainers=[], dependencies=[], resources=[], workflow_paths=[],
                history=f'https://plugins.maysano.com/plugins/{slug}/',
                sdk={'package':'open-data-products','constraint':record['sdk_requirement'],'version_scheme':'pep440'},
                plugins=[{'id':slug,'package':record['distribution'],'required':True,
                          'constraint':'==' + record['version'],'version_scheme':'pep440'}],
            ), None


def release_collections(records):
    return [dict(id=r['slug'] + '-skills', name=r['name'] + ' skills', purpose=r['summary'],
                 plugin_id=r['slug'], members=[s['id'] for s in r['skills']]) for r in records if r['skills']]
