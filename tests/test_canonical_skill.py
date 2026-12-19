import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from library import all_products

class CanonicalSkillTests(unittest.TestCase):
    def test_catalog_points_to_the_actual_skill(self):
        catalog=json.loads((ROOT/'catalog/index.json').read_text())
        for product in catalog['products']:
            if product['source_type']!='local':continue
            self.assertEqual(product['source'],f"skills/{product['id']}/SKILL.md")
            self.assertEqual(product['artifact'],product['source'])
            front=yaml.safe_load((ROOT/product['source']).read_text().split('---\n',2)[1])
            self.assertNotIn('odps-source-path',front['metadata'])
    def test_edits_to_skill_are_seen_without_a_second_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); shutil.copytree(ROOT/'skills',root/'skills')
            path=root/'skills/validate-product-definition/SKILL.md'
            path.write_text(path.read_text().replace('odps-display-name: Validate a product definition','odps-display-name: Updated validation'))
            product=next(p for p,_ in all_products(root) if p['id']=='validate-product-definition')
            self.assertEqual(product['name'],'Updated validation')

class AdditionalFilesTests(unittest.TestCase):
    def test_declared_reference_is_indexed_and_changes_product_digest(self):
        from release_check import product_digest
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'skills',root/'skills')
            skill=root/'skills/validate-product-definition/SKILL.md'
            folder=skill.parent/'references';folder.mkdir();reference=folder/'guide.md';reference.write_text('Synthetic reference')
            _,front,body=skill.read_text().split('---\n',2);data=yaml.safe_load(front)
            data['metadata']['odps-resources']=json.dumps([reference.relative_to(skill.parent).as_posix()])
            skill.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body+'\n[Guide](references/guide.md)\n')
            product=next(p for p,_ in all_products(root) if p['id']=='validate-product-definition')
            self.assertEqual(product['resources'],['skills/validate-product-definition/references/guide.md'])
            installed=root/'installed/validate-product-definition'
            shutil.copytree(skill.parent,installed)
            self.assertEqual((installed/'SKILL.md').read_bytes(),skill.read_bytes())
            self.assertEqual((installed/'references/guide.md').read_text(),'Synthetic reference')
            before=product_digest(product,root);reference.write_text('Updated reference')
            self.assertNotEqual(before,product_digest(product,root))
    def test_undeclared_and_symlinked_files_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'skills',root/'skills')
            folder=root/'skills/validate-product-definition';extra=folder/'extra.txt';extra.write_text('unlisted')
            with self.assertRaisesRegex(ValueError,'declare every'):all_products(root)
            extra.unlink();extra.symlink_to(root/'skills')
            with self.assertRaisesRegex(ValueError,'symlink'):all_products(root)

class BundledHistoryTests(unittest.TestCase):
    def test_history_copies_with_skill_and_is_covered_by_release_digest(self):
        from release_check import product_digest
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);shutil.copytree(ROOT/'skills',root/'skills')
            product=next(p for p,_ in all_products(root) if p['id']=='validate-product-definition')
            skill_dir=root/'skills'/product['id']
            installed=root/'installed'/product['id'];shutil.copytree(skill_dir,installed)
            self.assertTrue((installed/'RELEASE-HISTORY.md').is_file())
            before=product_digest(product,root)
            (root/product['history']).write_text('Changed history')
            self.assertNotEqual(before,product_digest(product,root))
