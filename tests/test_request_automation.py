import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from request_draft import create, MARKER
from request_readiness import check

FORM='''### Request type\n\nWorkflow\n\n### Skill ID\n\nnew-handover\n\n### Outcome and problem\n\nCreate a handover\n\n### Area\n\neducation\n\n### Intended users and scenario\n\nData owners\n\n### Target environments\n\nCodex\n'''
class RequestAutomationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        shutil.copytree(ROOT/'skills',self.root/'skills');shutil.copytree(ROOT/'templates',self.root/'templates')
        self.event={'issue':{'number':123,'body':FORM}}
    def tearDown(self):self.tmp.cleanup()
    def test_issue_creates_draft_only_and_blocks_readiness(self):
        result=create(self.event,self.root);self.assertEqual(result['branch'],'skill-request/123/new-handover')
        folder=self.root/'skills/new-handover';raw=(folder/'SKILL.md').read_text();front=yaml.safe_load(raw.split('---\n',2)[1])
        self.assertEqual(front['name'],'new-handover');self.assertEqual(front['metadata']['odps-kind'],'workflow')
        self.assertEqual(json.loads(front['metadata']['odps-domains']),['education']);self.assertIn(MARKER,raw)
        self.assertTrue((folder/'RELEASE-HISTORY.md').is_file())
        with self.assertRaisesRegex(ValueError,'finish the template'):check(self.root,'new-handover')
    def test_invalid_and_duplicate_ids_are_rejected_without_files(self):
        for ident in ['../escape','danger;touch-pwn','UPPER','validate-product-definition']:
            event={'issue':{'number':123,'body':FORM.replace('new-handover',ident)}}
            with self.subTest(ident=ident),self.assertRaises(ValueError):create(event,self.root)
        self.assertFalse((self.root/'escape').exists())
    def test_non_form_is_rejected(self):
        with self.assertRaises(ValueError):create({'issue':{'number':5,'body':'ordinary issue'}},self.root)
    def test_completed_skill_must_have_attribution_and_known_plugins(self):
        source=self.root/'skills/validate-product-definition/SKILL.md'
        with self.assertRaisesRegex(ValueError,'owner, license'):check(self.root,'validate-product-definition')
        _,front,body=source.read_text().split('---\n',2);data=yaml.safe_load(front);meta=data['metadata']
        meta['odps-owner']=json.dumps('Example owner');meta['odps-creators']=json.dumps(['Example creator']);meta['odps-maintainers']=json.dumps(['Example maintainer']);meta['odps-license']=json.dumps('Apache-2.0');data['license']='Apache-2.0'
        meta['odps-plugins']='null'
        source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body)
        with self.assertRaisesRegex(ValueError,'plugins'):check(self.root,'validate-product-definition')
        meta['odps-plugins']='[]';source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body)
        self.assertTrue(check(self.root,'validate-product-definition'))

    def test_required_plugin_needs_verified_setup_and_inline_check(self):
        source=self.root/'skills/validate-product-definition/SKILL.md'
        _,front,body=source.read_text().split('---\n',2);data=yaml.safe_load(front);meta=data['metadata']
        meta['odps-owner']=json.dumps('Example owner');meta['odps-creators']=json.dumps(['Example creator']);meta['odps-maintainers']=json.dumps(['Example maintainer']);meta['odps-license']=json.dumps('Apache-2.0');data['license']='Apache-2.0'
        plugin={'id':'example-plugin','required':True,'purpose':'Example','version_constraint':'>=1.0.0','version_scheme':'semver','installation_url':'https://example.org/install','installation_command':'install-example-plugin','license_class':'open','check':{'status':'unknown'}}
        meta['odps-plugins']=json.dumps([plugin]);source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body)
        with self.assertRaisesRegex(ValueError,'verified installation'):check(self.root,'validate-product-definition')
        plugin['check']={'status':'verified','method':'example --version','evidence':'https://example.org/check'}
        meta['odps-plugins']=json.dumps([plugin]);source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body)
        with self.assertRaisesRegex(ValueError,'installation command and local check must appear'):check(self.root,'validate-product-definition')
        source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body.replace('## Steps','Install with `install-example-plugin`, then check `example --version`.\n\n## Steps',1))
        self.assertTrue(check(self.root,'validate-product-definition'))
        plugin['license_class']='commercial';plugin['details_url']='https://example.org/product';plugin['verification']={'status':'verified'}
        meta['odps-plugins']=json.dumps([plugin])
        checks=body.replace('## Steps','Install with `install-example-plugin`, then check `example --version`.\n\n## Steps',1)
        source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+checks)
        with self.assertRaisesRegex(ValueError,'license and verified purchase'):check(self.root,'validate-product-definition')
        checks=checks.replace('## Steps','Ask whether the user has a license; if not, purchase or obtain one at https://example.org/product.\n\n## Steps',1)
        source.write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+checks)
        self.assertTrue(check(self.root,'validate-product-definition'))

    def test_cross_domain_request_is_not_mislabeled_as_sdk(self):
        event={'issue':{'number':124,'body':FORM.replace('education','cross-domain')}}
        create(event,self.root)
        source=self.root/'skills/new-handover/SKILL.md';front=yaml.safe_load(source.read_text().split('---\n',2)[1])
        self.assertEqual(front['metadata']['odps-scope'],'cross-domain')
        with self.assertRaisesRegex(ValueError,'at least two domains'):check(self.root,'new-handover')

    def test_request_can_be_completed_for_readiness(self):
        event={'issue':{'number':123,'body':FORM.replace('Workflow','Skill')}}
        create(event,self.root)
        folder=self.root/'skills/new-handover'
        existing=(self.root/'skills/validate-product-definition/SKILL.md').read_text()
        _,front,body=existing.split('---\n',2);data=yaml.safe_load(front);meta=data['metadata']
        data['name']='new-handover';data['license']='Apache-2.0';meta['version']='0.1.0';meta['odps-display-name']='Example request'
        meta['odps-owner']=json.dumps('Example owner');meta['odps-creators']=json.dumps(['Example creator']);meta['odps-maintainers']=json.dumps(['Example maintainer']);meta['odps-license']=json.dumps('Apache-2.0');meta['odps-plugins']='[]'
        (folder/'SKILL.md').write_text('---\n'+yaml.safe_dump(data,sort_keys=False)+'---\n'+body)
        (folder/'RELEASE-HISTORY.md').write_text('# Release history\n\n## 0.1.0\n\nInitial contribution; assistant behavior untested.\n')
        self.assertTrue(check(self.root,'new-handover'))

    def test_skill_request_uses_skill_kind(self):
        event={'issue':{'number':125,'body':FORM.replace('Workflow','Skill')}}
        create(event,self.root)
        raw=(self.root/'skills/new-handover/SKILL.md').read_text()
        front=yaml.safe_load(raw.split('---\n',2)[1])
        self.assertEqual(front['metadata']['odps-kind'],'skill')
