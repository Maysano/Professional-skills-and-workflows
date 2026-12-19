import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from library import all_products

class CatalogTests(unittest.TestCase):
    def test_initial_products_and_dependencies(self):
        products=all_products()
        self.assertTrue({'validate-product-definition','prepare-product-handover','education-product-definition'} <= {p['id'] for p,_ in products})
        edu=next(p for p,_ in products if p['id']=='education-product-definition')
        self.assertEqual(edu['dependencies'],[])
        self.assertEqual(edu['kind'],'skill')
        self.assertEqual(edu['plugins'],[])
        self.assertEqual(next(p for p,_ in products if p['id']=='validate-product-definition')['plugins'],[])
        self.assertEqual(next(p for p,_ in products if p['id']=='prepare-product-handover')['kind'],'workflow')
    def test_assistant_instructions_have_setup(self):
        for data,body in all_products():
            if data['id'] not in ('validate-product-definition','prepare-product-handover','education-product-definition'): continue
            self.assertNotIn('references/setup.md',body)
            self.assertNotIn('references/plugin-dependencies.md',body)
            self.assertIn('## Checks for Claude and Codex',body)
            self.assertIn('open-data-products --version',body)
            self.assertNotIn('references/',body)
            self.assertEqual(data['environments']['codex']['status'],'untested')

if __name__=='__main__': unittest.main()

class SetupAssistanceTests(unittest.TestCase):
    def test_initial_skills_help_install_and_recheck_sdk(self):
        for data, body in all_products():
            if data['id'] not in ('validate-product-definition','prepare-product-handover','education-product-definition'): continue
            with self.subTest(product=data['id']):
                self.assertIn('python3 -m pip install open-data-products',body)
                self.assertIn('recheck',body.lower())
                self.assertIn('resume',body.lower())
