import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_codex_plugin import build
from skill_guidance import SHARED_GUIDANCE, STORE_PURCHASE_GUIDANCE


class DirectoryBuildTests(unittest.TestCase):
    def test_export_keeps_store_source_and_removes_sales_from_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / ".codex-plugin/plugin.json"
            manifest.parent.mkdir()
            manifest.write_text(json.dumps({"skills": "./skills/"}))
            (root / "LICENSE").write_text("example")
            skill = root / "skills/demo/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(SHARED_GUIDANCE + "\nTask instructions.")
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "add", "."], check=True)
            def commit():
                subprocess.run(["git", "-C", str(root), "-c", "user.name=Test",
                                "-c", "user.email=test@example.org", "commit", "-qam", "fixture"], check=True)
            commit()
            output = root / "directory.zip"
            build(root, output)
            with zipfile.ZipFile(output) as archive:
                body = archive.read("skills/demo/SKILL.md").decode()
            self.assertIn(STORE_PURCHASE_GUIDANCE, skill.read_text())
            self.assertNotIn("details_url", body)
            self.assertIn("codex_info_url", body)
            self.assertIn("Task instructions.", body)
            skill.write_text("outdated guidance")
            commit()
            with self.assertRaisesRegex(ValueError, "Unaligned"):
                build(root, output)
