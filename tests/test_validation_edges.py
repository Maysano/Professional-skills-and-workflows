import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from library import all_products

class ValidationEdges(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
        shutil.copytree(ROOT/'skills',self.root/'skills')
    def tearDown(self): self.temp.cleanup()
    def modify(self,relative,fn):
        path=self.root/relative; _,front,body=path.read_text().split('---\n',2)
        frontmatter=yaml.safe_load(front); updates={}; fn(updates)
        for field,value in updates.items():
            key='odps-'+field.replace('_','-')
            frontmatter['metadata'][key]=value if field=='status' else json.dumps(value)
        path.write_text('---\n'+yaml.safe_dump(frontmatter,sort_keys=False,allow_unicode=True)+'---\n'+body)
    def test_missing_dependency_and_cycle(self):
        p='skills/validate-product-definition/SKILL.md'
        self.modify(p,lambda x:x.update(dependencies=[{'id':'absent','required':True,'constraint':None}]))
        with self.assertRaisesRegex(ValueError,'missing dependency'): all_products(self.root)
        self.modify('skills/education-product-definition/SKILL.md',lambda x:x.update(dependencies=[{'id':'validate-product-definition','required':True,'constraint':None}]))
        self.modify(p,lambda x:x.update(dependencies=[{'id':'education-product-definition','required':True,'constraint':None}]))
        with self.assertRaisesRegex(ValueError,'cycle'): all_products(self.root)
    def test_escaping_resource_and_stable_owner(self):
        p='skills/validate-product-definition/SKILL.md'
        self.modify(p,lambda x:x.update(resources=['../../outside']))
        with self.assertRaisesRegex(ValueError,'invalid resource'): all_products(self.root)
        self.modify(p,lambda x:x.update(resources=[],status='stable'))
        with self.assertRaisesRegex(ValueError,'owner'): all_products(self.root)
    def test_schema_and_unknown_schema(self):
        schema=json.loads((ROOT/'catalog/schema.json').read_text()); index=json.loads((ROOT/'catalog/index.json').read_text())
        validator=Draft202012Validator(schema); self.assertFalse(list(validator.iter_errors(index)))
        index['schema_version']='9.0.0'; self.assertTrue(list(validator.iter_errors(index)))
    def test_templates_have_valid_front_matter(self):
        for p in (ROOT/'templates').glob('*.md'):
            _,front,body=p.read_text().split('---\n',2)
            metadata=yaml.safe_load(front)
            self.assertEqual(set(metadata),{'name','description','metadata'})
            self.assertTrue(all(isinstance(v,str) for v in metadata['metadata'].values()))
            self.assertRegex(metadata['name'],r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
            self.assertEqual(body.count('## Checks for Claude and Codex'),1)
            self.assertIn('Required: keep this section',body)
            self.assertIn('normal shell',body)
            self.assertIn('required SDK or plugin is missing',body)
            self.assertIn('recheck it',body)
            self.assertIn('resume the original task',body)
            self.assertNotIn('references/setup.md',body)
            self.assertNotIn('references/plugin-dependencies.md',body)

class LinkTests(unittest.TestCase):
    def test_broken_and_escaping_references_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'skills',root/'skills')
            source=root/'skills/validate-product-definition/SKILL.md'
            original=source.read_text()
            for link in ['[bad](references/missing.md)','[bad](../../../../outside)','[bad](http://example.com)']:
                source.write_text(original+'\n'+link+'\n')
                with self.subTest(link=link), self.assertRaises(ValueError): all_products(root)

class RequiredChecksTests(unittest.TestCase):
    def test_validator_rejects_missing_empty_duplicate_and_misplaced_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            shutil.copytree(ROOT/'skills',root/'skills')
            source=root/'skills/validate-product-definition/SKILL.md'
            original=source.read_text()
            heading='## Checks for Claude and Codex'
            start=original.index(heading)
            next_heading=original.index('\n## ',start+len(heading))
            checks=original[start:next_heading]
            for label,modified in {
                'missing':original.replace(checks,''),
                'empty':original.replace(checks,heading+'\n\n'),
                'duplicate':original.replace(checks,checks+'\n'+checks),
                'misplaced':original.replace(checks,'').replace('## Goal',checks+'\n\n## Goal'),
            }.items():
                with self.subTest(label=label):
                    source.write_text(modified)
                    with self.assertRaisesRegex(ValueError,'Checks for Claude and Codex'):
                        all_products(root)

class StandardStructureTests(unittest.TestCase):
    HEADINGS = ('Goal', 'Inputs', 'Checks for Claude and Codex', 'Steps', 'Decisions and review', 'Output', 'Example')

    def test_templates_and_skills_include_ordered_sections(self):
        files = list((ROOT/'templates').glob('*.md')) + list((ROOT/'skills').glob('*/SKILL.md'))
        self.assertGreaterEqual(len(files),5)
        for path in files:
            text=path.read_text(); positions=[]
            for heading in self.HEADINGS:
                marker='## '+heading
                with self.subTest(path=path, heading=heading):
                    self.assertEqual(text.count(marker),1)
                    positions.append(text.index(marker))
            self.assertEqual(positions,sorted(positions),str(path))

    def test_validator_rejects_missing_and_out_of_order_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'skills',root/'skills')
            source=root/'skills/validate-product-definition/SKILL.md'
            original=source.read_text()
            for changed in (original.replace('## Output','## Result'),original.replace('## Inputs','## TEMP').replace('## Goal','## Inputs').replace('## TEMP','## Goal'), original.replace('Report the validation outcome, errors and warnings. Identify missing prerequisites and unresolved business decisions separately.','')):
                source.write_text(changed)
                with self.assertRaises(ValueError): all_products(root)

    def test_validator_rejects_missing_workflow_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'skills',root/'skills')
            source=root/'skills/prepare-product-handover/SKILL.md'
            source.write_text(source.read_text().replace('### Paths','### Alternatives'))
            with self.assertRaisesRegex(ValueError,'Paths'): all_products(root)

class CommercialLicenseTemplateTests(unittest.TestCase):
    def test_templates_guide_commercial_license_and_purchase_without_secrets(self):
        for path in (ROOT/'templates').glob('*-template.md'):
            text=path.read_text().lower()
            with self.subTest(template=path.name):
                self.assertIn('already has a valid license',text)
                self.assertIn('purchase or obtain',text)
                self.assertIn('do not purchase automatically',text)
                self.assertIn('optional plugins',text)
                self.assertIn('https://plugins.maysano.com/api/plugin-index',text)
                self.assertIn('store_plugin_id',text)
                self.assertIn('details_url',text)
                self.assertIn('do not guess a link',text)
