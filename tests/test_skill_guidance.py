import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from skill_guidance import SHARED_GUIDANCE, check_guidance

class GuidanceTests(unittest.TestCase):
    def test_rejects_missing_empty_comment_and_placeholder(self):
        for text in ('','<!-- Check and install dependencies locally. -->','Useful instructions.'):
            with self.subTest(text=text),self.assertRaises(ValueError):
                check_guidance('## Checks for Claude and Codex\n\n'+text+'\n\n## Steps\n')
    def test_accepts_explicit_prerequisite_paths(self):
        self.assertTrue(check_guidance('## Checks for Claude and Codex\n\n'+SHARED_GUIDANCE+'\n\nCheck the SDK with `open-data-products --version`. If missing, run `python -m pip install open-data-products` and repeat the check.\n'))
        self.assertTrue(check_guidance('## Checks for Claude and Codex\n\n'+SHARED_GUIDANCE+'\n\nCheck the SDK with `open-data-products --version`. If missing, run `python -m pip install "open-data-products>=0.9"` and repeat the check.\n'))

    def test_required_plugin_needs_store_and_licence_guidance(self):
        plugin={'id':'example-plugin','required':True,'store_plugin_id':'store-xyz','license_class':'commercial'}
        text='## Checks for Claude and Codex\n\n'+SHARED_GUIDANCE+'\n\nCheck the example-plugin version; if missing, use `python -m pip install open-data-products example-plugin`.\n'
        with self.assertRaisesRegex(ValueError,'store ID'):
            check_guidance(text,[plugin])
        text+='Use store-xyz to identify the product in the store index.\n'
        with self.assertRaisesRegex(ValueError,'commercial'):
            check_guidance(text,[plugin])
        self.assertTrue(check_guidance(text+'Confirm the licence, and obtain it before installation.\n',[plugin]))

    def test_shared_guidance_must_remain_unchanged(self):
        section='## Checks for Claude and Codex\n\n'+SHARED_GUIDANCE+'\n\nCheck the SDK with `open-data-products --version`. If missing, run `python -m pip install open-data-products` and repeat the check.\n'
        self.assertTrue(check_guidance(section))
        with self.assertRaisesRegex(ValueError,'unchanged'):
            check_guidance(section.replace('Do not purchase automatically','Purchase automatically'))
        with self.assertRaisesRegex(ValueError,'task-specific'):
            check_guidance('## Checks for Claude and Codex\n\n'+SHARED_GUIDANCE+'\n')

    def test_both_templates_contain_identical_required_shared_guidance(self):
        for name in ('skill-template.md','workflow-template.md'):
            with self.subTest(template=name):
                self.assertIn(SHARED_GUIDANCE,(ROOT/'templates'/name).read_text())

    def test_rejects_unedited_task_specific_template(self):
        placeholder = (ROOT / 'templates' / 'skill-template.md').read_text()
        with self.assertRaisesRegex(ValueError, 'task-specific'):
            check_guidance(placeholder)


class InstallCommandTests(unittest.TestCase):
    def test_skill_needs_named_install_commands(self):
        section = '## Checks for Claude and Codex\n\n' + SHARED_GUIDANCE + '\n\nCheck the environment. '
        with self.assertRaisesRegex(ValueError, 'open-data-products'):
            check_guidance(section + 'Install the SDK using the README.')
        with self.assertRaisesRegex(ValueError, 'example-plugin'):
            check_guidance(section + '`python -m pip install open-data-products`. Verify example-plugin.', [{'id': 'example-plugin', 'required': False}])
        assert check_guidance(section + '`python -m pip install "open-data-products @ git+https://example.org/sdk.git@v1"`')
