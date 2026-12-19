import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from library import all_products
from jsonschema import Draft202012Validator

class ExternalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        shutil.copytree(ROOT/'skills',self.root/'skills');shutil.copytree(ROOT/'changes',self.root/'changes');shutil.copytree(ROOT/'resources',self.root/'resources')
        self.dir=self.root/'catalog/external';self.dir.mkdir(parents=True)
        sample=copy.deepcopy(all_products(self.root)[0][0]);sample.update(id='example-external',name='Fictional external',source_type='external',owner='Fictional owner',license='Apache-2.0',canonical_url='https://example.org/skill',linking_permission=True,source_revision=None,listing_revision='1')
        sample['dependencies']=[];self.sample=sample
    def tearDown(self): self.tmp.cleanup()
    def write(self): (self.dir/'example-external.yaml').write_text(json.dumps(self.sample))
    def test_external_is_catalog_metadata_only(self):
        self.write();products=all_products(self.root)
        record,body=next(x for x in products if x[0]['id']=='example-external')
        self.assertIsNone(body);self.assertEqual(record['source'],'catalog/external/example-external.yaml')
        schema=json.loads((ROOT/'catalog/schema.json').read_text())
        Draft202012Validator(schema).validate({'schema_version':'0.1.0','products':[p for p,_ in products]})
    def test_private_credential_url_and_rights_fail(self):
        for url in ['http://example.org','https://secret@example.org','https://localhost/']:
            self.sample['canonical_url']=url;self.write()
            with self.assertRaises(ValueError): all_products(self.root)
        self.sample['canonical_url']='https://example.org';self.sample['linking_permission']=False;self.write()
        with self.assertRaisesRegex(ValueError,'permission'): all_products(self.root)
