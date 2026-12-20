"""Require community skill pull requests to originate from the store publisher."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

CREATE = re.compile(r'^store-skill/([0-9a-f]{32})/([a-z0-9]+(?:-[a-z0-9]+)*)$')
UPDATE = re.compile(r'^store-skill-update/([0-9a-f]{32})/([a-z0-9]+(?:-[a-z0-9]+)*)/([0-9a-f]{12})$')


def allowed(pr, files, repository, trusted_bot):
    """Allow unrelated changes and tightly scoped store-authored skill changes."""
    paths = []
    for item in files:
        if not isinstance(item, dict) or not isinstance(item.get('filename'), str):
            return False
        paths.append(item['filename'])
        if item.get('previous_filename'):
            paths.append(item['previous_filename'])
    if not any(path.startswith('skills/') for path in paths):
        return True
    head = pr.get('head') or {}
    base = pr.get('base') or {}
    match = CREATE.fullmatch(head.get('ref', '')) or UPDATE.fullmatch(head.get('ref', ''))
    if not match or not trusted_bot or (pr.get('user') or {}).get('login') != trusted_bot:
        return False
    if (head.get('repo') or {}).get('full_name') != repository or (base.get('repo') or {}).get('full_name') != repository:
        return False
    prefix = 'skills/' + match.group(2) + '/'
    return all(path.startswith(prefix) and '/..' not in path for path in paths)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--event', type=Path, required=True)
    args=parser.parse_args()
    event=json.loads(args.event.read_text())
    pr=event.get('pull_request') or {}
    repo=(event.get('repository') or {}).get('full_name', '')
    number=pr.get('number')
    if not isinstance(number, int) or number < 1 or not repo:
        raise ValueError('Invalid pull request event')
    current=subprocess.run(['gh','api',f'repos/{repo}/pulls/{number}'], check=True, capture_output=True, text=True)
    latest=json.loads(current.stdout)
    if (latest.get('head') or {}).get('sha') != (pr.get('head') or {}).get('sha'):
        raise ValueError('Pull request changed during the check; retry')
    result=subprocess.run(['gh','api','--paginate','--slurp',f'repos/{repo}/pulls/{number}/files?per_page=100'], check=True, capture_output=True, text=True)
    pages=json.loads(result.stdout)
    if not isinstance(pages,list) or any(not isinstance(page,list) for page in pages):
        raise ValueError('Could not verify changed files')
    files=[item for page in pages for item in page]
    if not isinstance(latest.get('changed_files'), int) or latest['changed_files'] != len(files):
        raise ValueError('Changed file list is incomplete; retry the check')
    if not allowed(pr,files,repo,os.environ.get('STORE_SKILL_BOT_LOGIN','').strip()):
        print('::error::Community skill changes must be submitted through the store form: https://plugins.maysano.com/skills/submit/')
        raise SystemExit(1)
    print('Contribution source accepted.')


if __name__ == '__main__':
    main()
