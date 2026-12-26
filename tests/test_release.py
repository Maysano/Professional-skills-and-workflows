import copy
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from versions import Version, satisfies
from library import all_products
from release_check import product_digest,check_baseline,validate_selection

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.products=[p for p,_ in all_products()]; self.prod=next(p for p in self.products if p['source_type']=='local')
    def test_semver_order_and_errors(self):
        chain=['1.0.0-alpha','1.0.0-alpha.1','1.0.0-alpha.beta','1.0.0-beta','1.0.0-beta.2','1.0.0-beta.11','1.0.0-rc.1','1.0.0']
        self.assertEqual([Version(x) for x in chain],sorted(Version(x) for x in reversed(chain)))
        self.assertEqual(Version('1.2.3+one'),Version('1.2.3+two'))
        for invalid in ['1.02.3','1.0','1.0.0-01','v1.0.0','1.0.0+']:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError): Version(invalid)
        self.assertTrue(satisfies('0.1.4','>=0.1.0 <0.2.0'))
        self.assertFalse(satisfies('0.2.0','>=0.1.0 <0.2.0'))
        with self.assertRaises(ValueError): satisfies('1.0.0','>=1.0.0 nonsense')
    def test_approved_baseline_and_modified_content(self):
        record={'id':self.prod['id'],'version':self.prod['version'],'sha256':product_digest(self.prod,ROOT),'revision':'b'*40}
        baseline={'schema_version':1,'approved':True,'products':[record]}
        self.assertTrue(check_baseline(self.products,baseline))
        baseline['products'][0]['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'without version bump'): check_baseline(self.products,baseline)
        baseline['approved']=False
        with self.assertRaisesRegex(ValueError,'approved'): check_baseline(self.products,baseline)
    def test_selection_rejects_unknown_or_incompatible_dependency(self):
        products=copy.deepcopy(self.products)
        for p in products:
            p['owner']='Fictional owner';p['maintainers']=['Fictional maintainer'];p['license']='Apache-2.0';p['sdk'].update(constraint='>=0.9.0',evidence='fixture');p['plugins']=[]
        edu=next(x for x in products if x['id']=='education-product-definition')
        dep=next(x for x in products if x['id']=='validate-product-definition')
        edu['dependencies']=[{'id':'validate-product-definition','required':True,'constraint':None}]
        selection={'schema_version':1,'approved':True,'products':[{'id':p['id'],'version':p['version'],'revision':'a'*40,'sdk_version':'0.9.0','sha256':product_digest(p,ROOT)} for p in [edu,dep]]}
        with self.assertRaisesRegex(ValueError,'unknown'):validate_selection(products,selection)
        edu['dependencies'][0]['constraint']='>=0.4.0'
        with self.assertRaisesRegex(ValueError,'incompatible'):validate_selection(products,selection)
        edu['dependencies'][0]['constraint']='>=0.3.0 <0.4.0'
        self.assertTrue(validate_selection(products,selection))
