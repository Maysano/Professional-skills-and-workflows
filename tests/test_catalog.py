import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from library import all_products

class CatalogTests(unittest.TestCase):
    def test_initial_products_and_dependencies(self):
        products=all_products()
        self.assertEqual({p['id'] for p,_ in products},{'validate-product-definition','prepare-product-handover','education-product-definition'})
        edu=next(p for p,_ in products if p['id']=='education-product-definition')
        self.assertEqual(edu['dependencies'],[{'id':'validate-product-definition','required':True,'constraint':None}])
    def test_assistant_instructions_have_setup(self):
        for data,body in all_products():
            self.assertNotIn('references/setup.md',body)
            self.assertNotIn('references/plugin-dependencies.md',body)
            self.assertNotIn('odp-sdk-setup',body)
            self.assertEqual(data['environments']['codex']['status'],'untested')

if __name__=='__main__': unittest.main()
