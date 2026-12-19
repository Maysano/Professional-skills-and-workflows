import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import skill_install as installer

class InstallSetTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.dest=self.root/'destination'; self.dest.mkdir();self.sources=self.root/'sources';self.sources.mkdir()
        self.records=[]
        for ident,deps in [('child',[]),('parent',[{'id':'child','version':'0.1.0'}])]:
            folder=self.sources/ident;folder.mkdir();(folder/'SKILL.md').write_text(f'---\nname: {ident}\ndescription: sample\n---\n')
            self.records.append({'id':ident,'version':'0.1.0','revision':'a'*40,'approved':True,'sha256':installer.digest(folder),'dependencies':deps})
        self.manifest=self.root/'manifest.json';self.write_manifest()
    def tearDown(self): self.tmp.cleanup()
    def write_manifest(self):self.manifest.write_text(json.dumps({'schema_version':1,'products':self.records}))
    def test_set_installs_ordered_and_reuses_existing(self):
        plan=installer.plan_set(self.dest,self.manifest,'parent','0.1.0',self.sources)
        self.assertEqual([p['id'] for p in plan],['child','parent'])
        installer.install_set(self.dest,self.manifest,'parent','0.1.0',self.sources)
        self.assertTrue(all(p['installed'] for p in installer.plan_set(self.dest,self.manifest,'parent','0.1.0',self.sources)))
        with self.assertRaises(installer.InstallError):installer.perform('uninstall',self.dest,'child')
    def test_failed_later_install_rolls_back_new_dependencies(self):
        real=installer.perform
        def fail(action,dest,ident,*args):
            if action=='install' and ident=='parent': raise OSError('simulated disk failure')
            return real(action,dest,ident,*args)
        with patch.object(installer,'perform',side_effect=fail):
            with self.assertRaises(OSError):installer.install_set(self.dest,self.manifest,'parent','0.1.0',self.sources)
        self.assertFalse((self.dest/'child').exists());self.assertFalse((self.dest/'parent').exists())
    def test_modified_dependency_blocks_set_before_changes(self):
        (self.sources/'child'/'SKILL.md').write_text('changed')
        with self.assertRaises(installer.InstallError):installer.install_set(self.dest,self.manifest,'parent','0.1.0',self.sources)
        self.assertFalse((self.dest/'parent').exists())
