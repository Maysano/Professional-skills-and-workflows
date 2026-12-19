import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class BuildTests(unittest.TestCase):
    def test_build_packages_preserve_id_and_purpose(self):
        catalog = json.loads((ROOT / 'catalog/index.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, 'scripts/build_skills.py', tmp], cwd=ROOT, check=True)
            for item in catalog['products']:
                package = Path(tmp) / item['id']
                content = (package / 'SKILL.md').read_text()
                self.assertIn('name: ' + json.dumps(item['id']), content)
                self.assertIn('description: ' + json.dumps(item['purpose'], ensure_ascii=False), content)
                self.assertTrue((package / 'references/setup.md').is_file())
                self.assertTrue((package / 'references/plugin-dependencies.md').is_file())

    def test_catalog_is_deterministic(self):
        paths = [ROOT / 'catalog/index.json', ROOT / 'catalog/README.md']
        subprocess.run([sys.executable, 'scripts/build_catalog.py'], cwd=ROOT, check=True)
        before = [p.read_bytes() for p in paths]
        subprocess.run([sys.executable, 'scripts/build_catalog.py'], cwd=ROOT, check=True)
        self.assertEqual(before, [p.read_bytes() for p in paths])

if __name__ == '__main__':
    unittest.main()
