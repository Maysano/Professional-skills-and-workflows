import copy
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from dependencies import resolve

class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.products=[{'id':'workflow','version':'0.1.0','plugins':[{'id':'a','required':False,'constraint':'>=1.0.0'}],'dependencies':[{'id':'skill','required':True,'constraint':'>=0.1.0 <0.2.0'}],'workflow_paths':[{'id':'extended','required_plugins':['a'],'optional_plugins':[],'required_skills':[]}]},{'id':'skill','version':'0.1.0','plugins':[{'id':'a','required':True,'constraint':'>=1.0.0'}],'dependencies':[]}]
        self.index={'schema_version':'1.0','revision':'fixture-revision','plugins':[{'id':'a','name':'Example','selected_version':'1.1.0','version_scheme':'semver'}]}
    def test_transitive_deduplicated_and_path_origins(self):
        result=resolve(self.products,'workflow',{'skill':'0.1.0'},self.index,'extended')
        self.assertTrue(result['complete']); self.assertEqual(len(result['requirements']),1)
        self.assertEqual(result['requirements'][0]['origins'],['skill','path:extended'])
    def test_incomplete_unknown_and_incompatible(self):
        product=copy.deepcopy(self.products);product[1]['plugins']=None
        result=resolve(product,'workflow',{'skill':'0.2.0'},None,'extended')
        self.assertFalse(result['complete']); self.assertTrue(any('incompatible' in x for x in result['blockers']))
        self.assertTrue(any('unknown' in x for x in result['blockers']))
        self.assertTrue(any('pinned plugin index' in x for x in result['blockers']))
