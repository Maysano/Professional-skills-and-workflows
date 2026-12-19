import json
import unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
class Forms(unittest.TestCase):
    def test_form_has_required_fields_and_all_domains(self):
        form=yaml.safe_load((ROOT/'.github/ISSUE_TEMPLATE/skill-workflow-request.yml').read_text())
        fields={x['id']:x for x in form['body']}
        for name in ['type','outcome','area','scenario','environment']:
            self.assertTrue(fields[name]['validations']['required'])
        self.assertTrue(fields['environment']['attributes']['multiple'])
        for d in ['education','finance','healthcare','government','retail','manufacturing','transport-logistics','energy-utilities','agriculture-food','telecommunications']:
            self.assertIn(d,fields['area']['attributes']['options'])
    def test_workflows_parse_as_mappings(self):
        for path in (ROOT/'.github/workflows').glob('*.yml'):
            self.assertIsInstance(yaml.safe_load(path.read_text()),dict)
