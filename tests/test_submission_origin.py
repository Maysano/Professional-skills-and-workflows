import copy
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from check_submission_origin import allowed


class SubmissionOriginTests(unittest.TestCase):
    def setUp(self):
        self.repo='Maysano/Professional-skills-and-workflows'
        self.pr={'user':{'login':'store-app[bot]'},'head':{'ref':'store-skill/'+'a'*32+'/example','repo':{'full_name':self.repo}},'base':{'repo':{'full_name':self.repo}}}
        self.files=[{'filename':'skills/example/SKILL.md'},{'filename':'skills/example/RELEASE-HISTORY.md'}]

    def test_store_skill_requires_exact_author_repository_and_scope(self):
        self.assertTrue(allowed(self.pr,self.files,self.repo,'store-app[bot]'))
        self.assertFalse(allowed(self.pr,self.files,self.repo,''))
        self.assertFalse(allowed(self.pr,self.files,self.repo,'other[bot]'))
        self.assertFalse(allowed(self.pr,self.files+[{'filename':'README.md'}],self.repo,'store-app[bot]'))
        self.assertFalse(allowed(self.pr,self.files+[{'filename':'skills/other/SKILL.md'}],self.repo,'store-app[bot]'))
        fork=copy.deepcopy(self.pr);fork['head']['repo']['full_name']='attacker/fork'
        self.assertFalse(allowed(fork,self.files,self.repo,'store-app[bot]'))
        rename=[{'filename':'README.md','previous_filename':'skills/example/SKILL.md'}]
        self.assertFalse(allowed(self.pr,rename,self.repo,'store-app[bot]'))

    def test_direct_pr_skill_changes_are_rejected_and_other_work_is_allowed(self):
        pr=copy.deepcopy(self.pr);pr['user']['login']='contributor';pr['head']['ref']='feature/example'
        self.assertFalse(allowed(pr,self.files,self.repo,'store-app[bot]'))
        self.assertTrue(allowed(pr,[{'filename':'README.md'}],self.repo,'store-app[bot]'))

    def test_store_update_allowed_and_malformed_file_rejected(self):
        pr=copy.deepcopy(self.pr);pr['head']['ref']='store-skill-update/'+'a'*32+'/example/'+'b'*12
        self.assertTrue(allowed(pr,self.files,self.repo,'store-app[bot]'))
        self.assertFalse(allowed(pr,[{}],self.repo,'store-app[bot]'))
