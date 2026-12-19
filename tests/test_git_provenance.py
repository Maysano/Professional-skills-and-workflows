import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from git_provenance import digest_at_commit
from release_check import product_digest

class GitProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        def git(*args):return subprocess.run(['git','-C',str(self.root),*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.decode().strip()
        self.git=git;git('init','-q');git('config','user.email','fixture@example.invalid');git('config','user.name','Fixture')
        self.file=self.root/'source.md';self.file.write_text('version one\n');git('add','source.md');git('commit','-qm','fixture')
        self.commit=git('rev-parse','HEAD')
    def tearDown(self): self.tmp.cleanup()
    def test_matches_committed_blob_and_rejects_changed_tree(self):
        actual=digest_at_commit(self.root,self.commit,['source.md']);data={'source':'source.md','resources':[]}
        self.assertEqual(actual,product_digest(data,self.root))
        self.file.write_text('modified\n');self.assertNotEqual(actual,product_digest(data,self.root))
    def test_missing_commit_traversal_and_symlink_fail(self):
        for commit,paths in [('a'*40,['source.md']),(self.commit,['../outside']),(self.commit,['missing'])]:
            with self.subTest(paths=paths),self.assertRaises(ValueError):digest_at_commit(self.root,commit,paths)
        (self.root/'link').symlink_to('source.md');self.git('add','link');self.git('commit','-qm','link')
        with self.assertRaises(ValueError):digest_at_commit(self.root,self.git('rev-parse','HEAD'),['link'])

class SelectionProvenanceTests(unittest.TestCase):
    def test_release_selection_rejects_wrong_commit_content(self):
        from release_check import validate_selection
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def git(*args):return subprocess.run(['git','-C',str(root),*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.decode().strip()
            git('init','-q');git('config','user.email','test@example.invalid');git('config','user.name','Fixture')
            source=root/'skill.md';source.write_text('first');git('add','skill.md');git('commit','-qm','first');revision=git('rev-parse','HEAD')
            product={'id':'example','version':'0.1.0','source_type':'local','source':'skill.md','resources':[],'owner':'Example','maintainers':['Example'],'license':'Apache-2.0','sdk':{'constraint':'==0.9.0','evidence':'fixture','version_scheme':'pep440'},'plugins':[],'dependencies':[],'workflow_paths':[]}
            selection={'schema_version':1,'approved':True,'products':[{'id':'example','version':'0.1.0','revision':revision,'sha256':product_digest(product,root),'sdk_version':'0.9.0'}]}
            self.assertTrue(validate_selection([product],selection,root=root,verify_git=True))
            source.write_text('uncommitted revision');selection['products'][0]['sha256']=product_digest(product,root)
            with self.assertRaisesRegex(ValueError,'revision does not contain'):
                validate_selection([product],selection,root=root,verify_git=True)
