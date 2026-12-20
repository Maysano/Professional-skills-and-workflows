"""Merge only completed request-bot PRs after checks pass, then refresh indexes."""
import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path
from request_readiness import BRANCH
from check_store_submission import CREATE as STORE_CREATE, UPDATE as STORE_UPDATE

SHA=re.compile(r'^[0-9a-f]{40}$')
REPO=re.compile(r'^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$')

def eligible(run, pr, files, repo, main_sha, store_bot=None):
    """Fail closed unless the successful run and PR match the narrowly scoped request."""
    if run.get('event')!='pull_request' or run.get('conclusion')!='success' or run.get('name')!='Validate contributions': return False
    if run.get('path')!='.github/workflows/validate-contributions.yml': return False
    refs=run.get('pull_requests') or []
    if len(refs)!=1 or refs[0].get('number')!=pr.get('number'): return False
    head=pr.get('head') or {};base=pr.get('base') or {};branch=head.get('ref','')
    request_match=BRANCH.fullmatch(branch);create_match=STORE_CREATE.fullmatch(branch);update_match=STORE_UPDATE.fullmatch(branch)
    match=request_match or create_match or update_match
    if not match or len(match.group(2))>64 or not SHA.fullmatch(head.get('sha','')): return False
    if run.get('head_sha')!=head['sha'] or (refs[0].get('head') or {}).get('sha')!=head['sha']: return False
    if base.get('ref')!='main' or base.get('sha')!=main_sha or (refs[0].get('base') or {}).get('sha')!=main_sha: return False
    if (head.get('repo') or {}).get('full_name')!=repo or (base.get('repo') or {}).get('full_name')!=repo: return False
    login=(pr.get('user') or {}).get('login')
    if request_match:
        if login!='github-actions[bot]': return False
    elif not store_bot or login!=store_bot: return False
    if pr.get('state')!='open' or pr.get('draft') is not False: return False
    if pr.get('mergeable') is not True: return False
    prefix=f'skills/{match.group(2)}/'
    required={prefix+'SKILL.md',prefix+'RELEASE-HISTORY.md'}
    names=[entry.get('filename','') for entry in files]
    allowed_statuses = {'added','modified','removed'} if update_match else {'added'}
    return required.issubset(names) and len(names)==len(set(names)) and all(name.startswith(prefix) and '/..' not in name and name!=prefix for name in names) and all(x.get('status') in allowed_statuses and not x.get('previous_filename') for x in files)

def checks_state(checks, statuses):
    if not checks: return 'pending'
    if any(x.get('status')!='completed' for x in checks): return 'pending'
    if any(x.get('conclusion')!='success' for x in checks): return 'failed'
    if any(x.get('state')=='pending' for x in statuses): return 'pending'
    if any(x.get('state')!='success' for x in statuses): return 'failed'
    return 'success'

def gh_json(endpoint, paginate=False):
    command=['gh','api']+(['--paginate','--slurp'] if paginate else [])+[endpoint]
    out=subprocess.run(command,check=True,capture_output=True,text=True)
    data=json.loads(out.stdout)
    if paginate and all(isinstance(page,list) for page in data):
        return [entry for page in data for entry in page]
    return data

def check_runs(repo,sha):
    pages=gh_json(f'repos/{repo}/commits/{sha}/check-runs?per_page=100',paginate=True)
    # The merge workflow can appear on the same commit. Waiting for its own
    # job would deadlock; branch protection still enforces its required checks.
    return [item for page in pages for item in page.get('check_runs',[]) if not (item.get('name') == 'merge' and (item.get('app') or {}).get('slug') == 'github-actions')]

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--event',type=Path,required=True);args=parser.parse_args()
    event=json.loads(args.event.read_text());run=event.get('workflow_run') or {};repo=(event.get('repository') or {}).get('full_name','')
    if not REPO.fullmatch(repo): raise ValueError('invalid repository')
    refs=run.get('pull_requests') or []
    if len(refs)!=1 or not isinstance(refs[0].get('number'),int):
        print('No single associated PR; no merge.');return
    number=refs[0]['number'];pr=gh_json(f'repos/{repo}/pulls/{number}')
    for _ in range(10):
        if pr.get('mergeable') is not None: break
        time.sleep(3);pr=gh_json(f'repos/{repo}/pulls/{number}')
    if pr.get('mergeable') is None: raise RuntimeError('GitHub has not computed mergeability; no merge.')
    files=gh_json(f'repos/{repo}/pulls/{number}/files?per_page=100',paginate=True)
    branch=gh_json(f'repos/{repo}/git/ref/heads/main');main_sha=branch['object']['sha']
    store_bot=os.environ.get('STORE_SKILL_BOT_LOGIN','').strip()
    if not eligible(run,pr,files,repo,main_sha,store_bot):
        print('PR is not an eligible trusted submission for this successful run; no merge.');return
    sha=pr['head']['sha']
    merge_sha=pr.get('merge_commit_sha')
    refs_to_check=[sha]
    if merge_sha and SHA.fullmatch(merge_sha) and merge_sha != sha: refs_to_check.append(merge_sha)
    for _ in range(40):
        checks=[];latest={}
        for ref in refs_to_check:
            checks.extend(check_runs(repo,ref))
            for status in gh_json(f'repos/{repo}/commits/{ref}/statuses?per_page=100',paginate=True):
                latest.setdefault((ref,status.get('context')),status)
        state=checks_state(checks,list(latest.values()))
        if state=='failed': raise RuntimeError('A PR check failed; no merge.')
        if state=='success': break
        time.sleep(15)
    else: raise RuntimeError('PR checks did not complete; no merge.')
    # Revalidate the PR and base after waiting. The merge API also matches head SHA.
    pr=gh_json(f'repos/{repo}/pulls/{number}');files=gh_json(f'repos/{repo}/pulls/{number}/files?per_page=100',paginate=True)
    main_sha=gh_json(f'repos/{repo}/git/ref/heads/main')['object']['sha']
    if not eligible(run,pr,files,repo,main_sha,store_bot) or pr.get('merge_commit_sha') != merge_sha: raise RuntimeError('PR or base changed; no merge.')
    payload=json.dumps({'sha':sha,'merge_method':'merge'})
    result=subprocess.run(['gh','api','--method','PUT',f'repos/{repo}/pulls/{number}/merge','--input','-'],input=payload,text=True,capture_output=True,check=True)
    if json.loads(result.stdout).get('merged') is not True:
        raise RuntimeError('GitHub did not confirm a merge; catalog refresh was not dispatched.')
    print(f'Merged request PR #{number}. Dispatching catalog refresh.')
    subprocess.run(['gh','api','--method','POST',f'repos/{repo}/actions/workflows/update-index.yml/dispatches','-f','ref=main'],check=True)
if __name__=='__main__':main()
