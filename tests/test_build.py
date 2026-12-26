import json
import subprocess
import sys
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]

class CatalogBuildTests(unittest.TestCase):
    def test_catalog_points_to_actual_skills(self):
        catalog=json.loads((ROOT/'catalog/index.json').read_text())
        for item in catalog['products']:
            if item['source_type']!='local': continue
            path=ROOT/item['source']
            self.assertEqual(item['source'],item['artifact'])
            self.assertEqual(path.name,'SKILL.md')
            self.assertEqual(path.parent.name,item['id'])
            front=yaml.safe_load(path.read_text().split('---\n',2)[1])
            self.assertEqual(front['name'],item['id'])
            self.assertEqual(front['description'],item['purpose'])

    def test_catalog_is_deterministic(self):
        paths=[ROOT/'catalog/index.json',ROOT/'catalog/README.md',ROOT/'catalog/collections.json']
        subprocess.run([sys.executable,'scripts/build_catalog.py'],cwd=ROOT,check=True)
        before=[p.read_bytes() for p in paths]
        subprocess.run([sys.executable,'scripts/build_catalog.py'],cwd=ROOT,check=True)
        self.assertEqual(before,[p.read_bytes() for p in paths])

if __name__=='__main__':unittest.main()
