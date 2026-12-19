import json
import unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
class Forms(unittest.TestCase):
    def test_form_has_required_fields_and_all_domains(self):
        form=yaml.safe_load((ROOT/'.github/ISSUE_TEMPLATE/skill-workflow-request.yml').read_text())
        fields={x['id']:x for x in form['body']}
        for name in ['type','skill_id','outcome','area','scenario','environment']:
            self.assertTrue(fields[name]['validations']['required'])
        self.assertTrue(fields['environment']['attributes']['multiple'])
        for d in ['education','finance','healthcare','government','retail','manufacturing','transport-logistics','energy-utilities','agriculture-food','telecommunications']:
            self.assertIn(d,fields['area']['attributes']['options'])
    def test_workflows_parse_as_mappings(self):
        for path in (ROOT/'.github/workflows').glob('*.yml'):
            self.assertIsInstance(yaml.safe_load(path.read_text()),dict)

    def test_automation_uses_trusted_workflows_and_dispatches_catalog(self):
        root=ROOT/'.github/workflows'
        draft=yaml.load((root/'create-request-pr.yml').read_text(),Loader=yaml.BaseLoader)
        merge=yaml.load((root/'merge-request-pr.yml').read_text(),Loader=yaml.BaseLoader)
        validate=yaml.load((root/'validate-contributions.yml').read_text(),Loader=yaml.BaseLoader)
        update=yaml.load((root/'update-index.yml').read_text(),Loader=yaml.BaseLoader)
        self.assertEqual(draft['on']['issues']['types'],['opened'])
        self.assertEqual(merge['on']['workflow_run']['workflows'],['Validate contributions'])
        checkout=merge['jobs']['merge']['steps'][0]
        self.assertEqual(checkout['with']['ref'],'main')
        self.assertEqual(checkout['with']['persist-credentials'],'false')
        self.assertEqual(validate['permissions']['contents'],'read')
        self.assertIn('ready_for_review',validate['on']['pull_request']['types'])
        self.assertIn('workflow_dispatch',update['on'])
        self.assertNotIn('pull_request_target',merge['on'])
