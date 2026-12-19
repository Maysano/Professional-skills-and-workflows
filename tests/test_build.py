import json
import subprocess
import sys
import tempfile
import unittest
import yaml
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
                checked_in=ROOT/'skills'/item['id']
                expected={p.relative_to(package) for p in package.rglob('*') if p.is_file()}
                actual={p.relative_to(checked_in) for p in checked_in.rglob('*') if p.is_file()}
                self.assertEqual(expected,actual)
                for generated in package.rglob('*'):
                    if generated.is_file():
                        self.assertEqual(generated.read_bytes(),(checked_in/generated.relative_to(package)).read_bytes())
                front=yaml.safe_load(content.split('---\n',2)[1])
                self.assertEqual(front['name'],item['id'])
                self.assertEqual(front['description'],item['purpose'])
                self.assertEqual(expected,{Path('SKILL.md')})
                self.assertIn('## Checks for Claude and Codex',content)
                self.assertNotIn('references/',content)
                self.assertFalse((package / 'references/setup.md').exists())
                self.assertFalse((package / 'references/plugin-dependencies.md').exists())
                for resource in item['resources']:
                    relative=Path(resource).relative_to(Path('resources')/item['id'])
                    self.assertEqual((package/'references'/relative).read_bytes(),(ROOT/resource).read_bytes())

    def test_catalog_is_deterministic(self):
        paths = [ROOT / 'catalog/index.json', ROOT / 'catalog/README.md']
        subprocess.run([sys.executable, 'scripts/build_catalog.py'], cwd=ROOT, check=True)
        before = [p.read_bytes() for p in paths]
        subprocess.run([sys.executable, 'scripts/build_catalog.py'], cwd=ROOT, check=True)
        self.assertEqual(before, [p.read_bytes() for p in paths])

if __name__ == '__main__':
    unittest.main()
