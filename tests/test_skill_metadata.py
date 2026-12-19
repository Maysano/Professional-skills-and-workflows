import json
import shutil
import tempfile
import sys
import unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from library import all_products

class SkillMetadataTests(unittest.TestCase):
    def test_installed_skill_metadata_matches_catalog_and_unknown_values(self):
        catalog=json.loads((ROOT/'catalog/index.json').read_text())
        for item in catalog['products']:
            if item['source_type']!='local':continue
            content=(ROOT/item['artifact']).read_text()
            front=yaml.safe_load(content.split('---\n',2)[1]);meta=front['metadata']
            self.assertEqual(meta['version'],item['version'])
            self.assertEqual(meta['odps-status'],item['status'])
            self.assertEqual(meta['odps-kind'],item['kind'])
            self.assertEqual(meta['odps-scope'],item['scope'])
            for field in ('domains','owner','creators','maintainers','sdk','plugins','dependencies','environments','effects','execution_paths','workflow_paths','resources'):
                self.assertEqual(json.loads(meta['odps-'+field.replace('_','-')]),item[field])
            self.assertTrue(all(isinstance(k,str) and isinstance(v,str) for k,v in meta.items()))
            if item['license'] is None:self.assertNotIn('license',front)
            else:self.assertEqual(front['license'],item['license'])
    def test_templates_show_metadata_as_string_values(self):
        for path in (ROOT/'templates').glob('*-template.md'):
            front=yaml.safe_load(path.read_text().split('---\n',2)[1])
            self.assertIn('version',front['metadata'])
            self.assertTrue(all(isinstance(x,str) for x in front['metadata'].values()))

    def test_unknown_and_empty_plugin_metadata_are_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'skills',root/'skills');shutil.copytree(ROOT/'changes',root/'changes')
            source=root/'skills/validate-product-definition/SKILL.md'
            _,front,body=source.read_text().split('---\n',2);data=yaml.safe_load(front)
            def save():source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body)
            data['metadata']['odps-plugins']='null';save()
            selected=lambda:next(p for p,_ in all_products(root) if p['id']=='validate-product-definition')
            self.assertIsNone(selected()['plugins'])
            data['metadata']['odps-plugins']='[]';save()
            self.assertEqual(selected()['plugins'],[])
            data['metadata']['odps-license']='"Apache-2.0"';data['license']='Apache-2.0';save()
            self.assertEqual(selected()['license'],'Apache-2.0')
