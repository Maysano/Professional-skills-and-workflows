"""Build a directory ZIP from a committed skills-only Codex plugin."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

from skill_guidance import SHARED_GUIDANCE, STORE_PURCHASE_GUIDANCE


def build(repository, output):
    members = ['.codex-plugin', 'skills', 'LICENSE']
    source = subprocess.check_output(
        ['git', '-C', str(repository), 'archive', '--format=zip', 'HEAD', '--', *members]
    )
    with zipfile.ZipFile(io.BytesIO(source)) as files:
        manifest = json.loads(files.read('.codex-plugin/plugin.json'))
        if manifest.get('skills') != './skills/' or manifest.get('mcpServers'):
            raise ValueError('Expected a skills-only plugin with skills in ./skills/')
        names = files.namelist()
        skills = [name for name in names if name.endswith('/SKILL.md')]
        if not skills or 'LICENSE' not in names:
            raise ValueError('Missing skills or license')
        with tempfile.TemporaryDirectory(dir=output.parent) as staging:
            temporary = Path(staging) / "plugin.zip"
            with zipfile.ZipFile(temporary, 'w') as archive:
                for entry in files.infolist():
                    data = files.read(entry)
                    if entry.filename in skills:
                        text = data.decode('utf-8')
                        if text.count(SHARED_GUIDANCE) != 1:
                            raise ValueError(f'Unaligned skill: {entry.filename}')
                        text = text.replace('\n\n' + STORE_PURCHASE_GUIDANCE, '', 1)
                        data = text.encode('utf-8')
                    archive.writestr(entry, data)
            # Replace only after every skill passed validation.
            temporary.replace(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.repository, args.output)
