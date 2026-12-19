import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import skill_install as installer
class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.dest=self.root/'dest';self.dest.mkdir();self.source=self.root/'example';self.source.mkdir()
        (self.source/'SKILL.md').write_text('---\nname: example\ndescription: example\n---\n')
        self.manifest=self.root/'manifest.json';self.manifest.write_text(json.dumps({'schema_version':1,'products':[{'id':'example','version':'0.1.0','revision':'a'*40,'approved':True,'sha256':installer.digest(self.source),'dependencies':[]}]}))
        self.target=self.dest/'example';self.target.mkdir();(self.target/'SKILL.md').write_text('locally changed')
        self.backup=self.root/'backup'
    def tearDown(self):self.tmp.cleanup()
    def replace(self):return installer.replace_with_backup(self.dest,'example',self.manifest,'0.1.0',self.source,self.backup)
    def test_modified_copy_and_receipt_are_preserved(self):
        receipts=self.dest/'.sdk-skills/receipts';receipts.mkdir(parents=True);(receipts/'example.json').write_text('malformed')
        self.replace();self.assertEqual((self.backup/'example/SKILL.md').read_text(),'locally changed')
        self.assertEqual((self.backup/'receipt.json').read_text(),'malformed')
        self.assertEqual(installer.receipt_for(self.dest,'example')['version'],'0.1.0')
    def test_failed_replacement_restores_original(self):
        with patch.object(installer,'perform',side_effect=OSError('simulated failure')):
            with self.assertRaises(OSError):self.replace()
        self.assertEqual((self.target/'SKILL.md').read_text(),'locally changed')
        self.assertEqual((self.backup/'example/SKILL.md').read_text(),'locally changed')
    def test_existing_backup_and_symlink_are_blocked(self):
        self.backup.mkdir()
        with self.assertRaises(installer.InstallError):self.replace()
        self.backup.rmdir();(self.target/'link').symlink_to(self.source)
        with self.assertRaises(installer.InstallError):self.replace()
