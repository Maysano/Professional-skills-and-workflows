import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from skill_install import InstallError, digest, perform

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.dest=self.root/'dest'; self.dest.mkdir()
        self.sources=self.root/'sources'; self.sources.mkdir()
        self.source=self.sources/'example'; self.source.mkdir()
        (self.source/'SKILL.md').write_text('---\nname: example\ndescription: example\n---\n')
        (self.source/'references').mkdir(); (self.source/'references'/'one.md').write_text('one')
        self.manifest=self.root/'manifest.json'; self.write_manifest('0.1.0')
    def tearDown(self): self.tmp.cleanup()
    def write_manifest(self,version,dependencies=None):
        self.manifest.write_text(json.dumps({'schema_version':1,'products':[{'id':'example','version':version,'revision':'a'*40,'approved':True,'sha256':digest(self.source),'dependencies':dependencies or []}]}))
    def install(self,action='install',version='0.1.0'):
        return perform(action,self.dest,'example',self.manifest,version,self.source)
    def test_install_upgrade_rollback_uninstall(self):
        self.install(); self.assertEqual(perform('inspect',self.dest,'example')['version'],'0.1.0')
        (self.source/'references'/'one.md').write_text('two'); self.write_manifest('0.2.0')
        self.install('upgrade','0.2.0')
        (self.source/'references'/'one.md').write_text('one'); self.write_manifest('0.1.0')
        self.install('rollback','0.1.0')
        perform('uninstall',self.dest,'example'); self.assertFalse((self.dest/'example').exists())
    def test_modified_and_unknown_are_preserved(self):
        self.install(); (self.dest/'example'/'new.md').write_text('local')
        with self.assertRaises(InstallError): perform('uninstall',self.dest,'example')
        self.assertTrue((self.dest/'example'/'new.md').exists())
    def test_missing_dependency_and_bad_digest_are_blocked(self):
        self.write_manifest('0.1.0',[{'id':'missing','version':'0.1.0'}])
        with self.assertRaises(InstallError): self.install()
        self.write_manifest('0.1.0'); (self.source/'SKILL.md').write_text('tampered')
        with self.assertRaises(InstallError): self.install()
        self.assertFalse((self.dest/'example').exists())
    def test_symlink_is_rejected(self):
        (self.source/'link').symlink_to(self.root)
        with self.assertRaises(InstallError): self.install()
    def test_existing_copy_is_preserved(self):
        (self.dest/'example').mkdir()
        with self.assertRaises(InstallError): self.install()
    def test_failed_copy_preserves_original(self):
        self.install(); (self.source/'references'/'one.md').write_text('two'); self.write_manifest('0.2.0')
        with patch('skill_install.shutil.copytree',side_effect=OSError('disk failure')):
            with self.assertRaises(OSError): self.install('upgrade','0.2.0')
        self.assertEqual(perform('inspect',self.dest,'example')['version'],'0.1.0')
