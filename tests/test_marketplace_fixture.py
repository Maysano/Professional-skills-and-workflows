import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from marketplace_fixture import estimate

class MarketplaceFixtureTests(unittest.TestCase):
    def test_bundle_and_unknown(self):
        index=json.loads((ROOT/'tests/fixtures/plugin-index.json').read_text())
        result=estimate(index,[{'id':'fictional-a','quantity':2},{'id':'fictional-b','quantity':1}])
        self.assertEqual(result['subtotal'],'250')
        self.assertEqual(result['discount'],'15')
        self.assertEqual(result['total'],'235')
        self.assertEqual(estimate(index,[{'id':'unknown','quantity':1}])['status'],'price to be confirmed')
        self.assertEqual(estimate(index,[{'id':'fictional-a','quantity':1},{'id':'fictional-a','quantity':2}])['status'],'price to be confirmed')
