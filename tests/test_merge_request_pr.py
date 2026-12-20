import copy
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from merge_request_pr import eligible,checks_state

class MergePolicyTests(unittest.TestCase):
    def setUp(self):
        self.sha='a'*40;self.base='b'*40;self.repo='Maysano/Professional-skills-and-workflows'
        self.run={'event':'pull_request','conclusion':'success','name':'Validate contributions','path':'.github/workflows/validate-contributions.yml','head_sha':self.sha,'pull_requests':[{'number':9,'head':{'sha':self.sha},'base':{'sha':self.base}}]}
        self.pr={'number':9,'user':{'login':'store-app[bot]'},'head':{'ref':'store-skill/'+'c'*32+'/example','sha':self.sha,'repo':{'full_name':self.repo}},'base':{'ref':'main','sha':self.base,'repo':{'full_name':self.repo}},'state':'open','draft':False,'mergeable':True}
        self.files=[{'filename':'skills/example/SKILL.md','status':'added'},{'filename':'skills/example/RELEASE-HISTORY.md','status':'added'}]
    def test_only_matching_ready_bot_request_is_eligible(self):
        self.assertTrue(eligible(self.run,self.pr,self.files,self.repo,self.base,'store-app[bot]'))
        for key,value in [('draft',True),('mergeable',False),('state','closed')]:
            p=copy.deepcopy(self.pr);p[key]=value;self.assertFalse(eligible(self.run,p,self.files,self.repo,self.base,'store-app[bot]'))
        p=copy.deepcopy(self.pr);p['user']['login']='someone';self.assertFalse(eligible(self.run,p,self.files,self.repo,self.base,'store-app[bot]'))
        self.assertFalse(eligible(self.run,self.pr,self.files+[{'filename':'.github/workflows/other.yml','status':'added'}],self.repo,self.base,'store-app[bot]'))
        self.assertTrue(eligible(self.run,self.pr,self.files+[{'filename':'skills/example/references/guide.md','status':'added'}],self.repo,self.base,'store-app[bot]'))
        self.assertFalse(eligible(self.run,self.pr,self.files,self.repo,'c'*40,'store-app[bot]'))
        run=copy.deepcopy(self.run);run['head_sha']='d'*40;self.assertFalse(eligible(run,self.pr,self.files,self.repo,self.base,'store-app[bot]'))
        run=copy.deepcopy(self.run);run['conclusion']='failure';self.assertFalse(eligible(run,self.pr,self.files,self.repo,self.base,'store-app[bot]'))
    def test_requires_all_checks_and_statuses_to_succeed(self):
        self.assertEqual(checks_state([],[]),'pending')
        self.assertEqual(checks_state([{'status':'in_progress'}],[]),'pending')
        self.assertEqual(checks_state([{'status':'completed','conclusion':'failure'}],[]),'failed')
        self.assertEqual(checks_state([{'status':'completed','conclusion':'success'}],[{'state':'pending'}]),'pending')
        self.assertEqual(checks_state([{'status':'completed','conclusion':'success'}],[{'state':'success'}]),'success')

    def test_merge_and_refresh_only_after_confirmed_merge(self):
        import json,tempfile
        from types import SimpleNamespace
        from unittest.mock import patch
        import merge_request_pr as controller
        with tempfile.TemporaryDirectory() as tmp:
            event=Path(tmp)/'event.json';event.write_text(json.dumps({'repository':{'full_name':self.repo},'workflow_run':self.run}))
            def api(endpoint,paginate=False):
                if '/pulls/9/files' in endpoint:return self.files
                if endpoint.endswith('/pulls/9'):return self.pr
                if '/git/ref/heads/main' in endpoint:return {'object':{'sha':self.base}}
                if '/statuses?' in endpoint:return []
                raise AssertionError(endpoint)
            args=['merge_request_pr.py','--event',str(event)]
            with patch.object(sys,'argv',args),patch.dict('os.environ',{'STORE_SKILL_BOT_LOGIN':'store-app[bot]'}),patch.object(controller,'gh_json',side_effect=api),patch.object(controller,'check_runs',return_value=[{'status':'completed','conclusion':'success'}]),patch.object(controller.subprocess,'run',side_effect=[SimpleNamespace(stdout='{"merged":true}'),SimpleNamespace(stdout='')]) as calls:
                controller.main();self.assertEqual(calls.call_count,2)
                self.assertIn('update-index.yml/dispatches',calls.call_args_list[1].args[0][-3])
            with patch.object(sys,'argv',args),patch.dict('os.environ',{'STORE_SKILL_BOT_LOGIN':'store-app[bot]'}),patch.object(controller,'gh_json',side_effect=api),patch.object(controller,'check_runs',return_value=[{'status':'completed','conclusion':'success'}]),patch.object(controller.subprocess,'run',return_value=SimpleNamespace(stdout='{"merged":false}')) as calls:
                with self.assertRaisesRegex(RuntimeError,'did not confirm'):controller.main()
                self.assertEqual(calls.call_count,1)

class StoreMergePolicyTests(MergePolicyTests):
    def test_store_pr_requires_trusted_app_and_exact_scope(self):
        pr=copy.deepcopy(self.pr);pr['user']['login']='store-app[bot]';pr['head']['ref']='store-skill/'+'c'*32+'/example'
        self.assertFalse(eligible(self.run,pr,self.files,self.repo,self.base))
        self.assertTrue(eligible(self.run,pr,self.files,self.repo,self.base,'store-app[bot]'))
        self.assertFalse(eligible(self.run,pr,self.files,self.repo,self.base,'another-app[bot]'))
        self.assertFalse(eligible(self.run,pr,self.files+[{'filename':'.github/workflows/x.yml','status':'added'}],self.repo,self.base,'store-app[bot]'))
        self.assertFalse(eligible(self.run,pr,self.files+[{'filename':'skills/other/SKILL.md','status':'added'}],self.repo,self.base,'store-app[bot]'))
        pr['head']['ref']='store-skill-update/'+'c'*32+'/example/'+'d'*12
        modified=[{'filename':x['filename'],'status':'modified'} for x in self.files]
        self.assertTrue(eligible(self.run,pr,modified,self.repo,self.base,'store-app[bot]'))
        self.assertFalse(eligible(self.run,pr,modified+[{'filename':'skills/example/evil.py','status':'renamed','previous_filename':'README.md'}],self.repo,self.base,'store-app[bot]'))

    def test_does_not_wait_for_its_own_merge_job(self):
        from unittest.mock import patch
        import merge_request_pr as controller
        page={'check_runs':[{'name':'validate','status':'completed','conclusion':'success','app':{'slug':'github-actions'}},{'name':'merge','status':'in_progress','app':{'slug':'github-actions'}}]}
        with patch.object(controller,'gh_json',return_value=[page]):
            checks=controller.check_runs(self.repo,self.sha)
        self.assertEqual([c['name'] for c in checks],['validate'])
        self.assertEqual(checks_state(checks,[]),'success')
