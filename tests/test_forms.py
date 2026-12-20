import json
import unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
class Forms(unittest.TestCase):
    def test_workflows_parse_as_mappings(self):
        for path in (ROOT/'.github/workflows').glob('*.yml'):
            self.assertIsInstance(yaml.safe_load(path.read_text()),dict)

    def test_automation_uses_trusted_workflows_and_dispatches_catalog(self):
        root=ROOT/'.github/workflows'
        merge=yaml.load((root/'merge-request-pr.yml').read_text(),Loader=yaml.BaseLoader)
        validate=yaml.load((root/'validate-contributions.yml').read_text(),Loader=yaml.BaseLoader)
        update=yaml.load((root/'update-index.yml').read_text(),Loader=yaml.BaseLoader)
        self.assertFalse((root/'create-request-pr.yml').exists())
        origin=yaml.load((root/'skill-submission-origin.yml').read_text(),Loader=yaml.BaseLoader)
        self.assertIn('pull_request_target',origin['on'])
        self.assertEqual(origin['permissions']['contents'],'read')
        self.assertEqual(merge['on']['workflow_run']['workflows'],['Validate contributions'])
        checkout=merge['jobs']['merge']['steps'][0]
        self.assertEqual(checkout['with']['ref'],'main')
        self.assertEqual(checkout['with']['persist-credentials'],'false')
        self.assertEqual(validate['permissions']['contents'],'read')
        self.assertIn('ready_for_review',validate['on']['pull_request']['types'])
        self.assertIn('workflow_dispatch',update['on'])
        self.assertNotIn('pull_request_target',merge['on'])
