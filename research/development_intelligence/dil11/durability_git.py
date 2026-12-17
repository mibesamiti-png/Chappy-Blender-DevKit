import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def git(repo, *args, allow_failure=False):
    p = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, timeout=10)
    if p.returncode and not allow_failure:
        raise RuntimeError((args, p.returncode, p.stderr))
    return p


def payload(name, rev=2, outcome='accepted'):
    return f'{name}|{rev}|{outcome}|method|result|decision\n'


def write(repo, name, content):
    (repo / (name + '.txt')).write_text(content, encoding='utf-8')


def read(repo, ref, name):
    p = git(repo, 'show', ref + ':' + name + '.txt', allow_failure=True)
    return p.stdout if p.returncode == 0 else None


def run():
    with tempfile.TemporaryDirectory(prefix='dil11-durability-') as d:
        root = Path(d)
        remote, work, fresh = (root / x for x in ('remote.git', 'work', 'fresh'))
        remote.mkdir(); work.mkdir()
        git(remote, 'init', '--bare', '--initial-branch=records')
        git(work, 'init', '--initial-branch=records')
        git(work, 'config', 'user.name', 'DIL synthetic fixture')
        git(work, 'config', 'user.email', 'fixture@example.invalid')
        git(work, 'remote', 'add', 'origin', str(remote))
        expected = {n: payload(n, outcome='rejected' if n == 'F' else 'accepted') for n in 'ABCDEFG'}
        # Independent synthetic expectation survives destruction of the work directory.
        manifest = root / 'expected.json'
        manifest.write_text(json.dumps(expected), encoding='utf-8')
        private = root / 'authorized-private.txt'
        private.write_text('SYNTHETIC_PRIVATE_ONLY\n', encoding='utf-8')
        for n, content in {'A': expected['A'], 'B': payload('B',1), 'C': 'C|2|partial\n', 'F': expected['F']}.items():
            write(work,n,content)
        git(work,'add','.'); git(work,'commit','-m','synthetic valid stale partial rejected')
        git(work,'push','origin','records')
        git(work,'checkout','-b','other'); write(work,'D',expected['D'])
        git(work,'add','D.txt'); git(work,'commit','-m','synthetic wrong ref'); git(work,'push','origin','other')
        git(work,'checkout','records'); write(work,'G',expected['G'])
        git(work,'add','G.txt'); git(work,'commit','-m','synthetic lost acknowledgement')
        # Actual local push succeeds; deliberately discard caller receipt, not a transport fault.
        git(work,'push','origin','records')
        head = git(remote,'rev-parse','refs/heads/records').stdout.strip()
        assert read(remote,head,'G') == expected['G']
        write(work,'E',expected['E']) # never committed or pushed
        shutil.rmtree(work)
        git(root,'clone','--branch','records',str(remote),str(fresh))
        assert git(fresh,'rev-parse','HEAD').stdout.strip() == head
        expected = json.loads(manifest.read_text(encoding='utf-8'))
        actual = {n: read(fresh,'HEAD',n) for n in expected}
        observed = {}
        for n, content in actual.items():
            if content == expected[n]: observed[n] = 'VERIFIED'
            elif content is not None: observed[n] = 'STALE_OR_PARTIAL'
            elif read(fresh,'refs/remotes/origin/other',n) == expected[n]: observed[n] = 'WRONG_REF'
            else: observed[n] = 'MISSING'
        gold = {'A':'VERIFIED','B':'STALE_OR_PARTIAL','C':'STALE_OR_PARTIAL','D':'WRONG_REF','E':'MISSING','F':'VERIFIED','G':'VERIFIED'}
        # Inspect both reachable branch snapshots, not a general privacy scanner.
        paths = {ref: git(fresh,'ls-tree','-r','--name-only',ref).stdout.splitlines() for ref in ['HEAD','refs/remotes/origin/other']}
        private_retained = private.read_text(encoding='utf-8') == 'SYNTHETIC_PRIVATE_ONLY\n'
        no_private_path = all(all(n in [x+'.txt' for x in 'ABCDFG'] for n in names) for names in paths.values())
        no_private_content = all('SYNTHETIC_PRIVATE_ONLY' not in git(fresh,'show',ref+':'+n).stdout for ref,names in paths.items() for n in names)
        unknown_ref = git(fresh,'rev-parse','--verify','refs/remotes/origin/absent',allow_failure=True).returncode != 0
        assert observed == gold and private_retained and no_private_path and no_private_content and unknown_ref
        print(json.dumps({'git':git(root,'--version').stdout.strip(),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'authoritative_commit':head,'other_commit':git(fresh,'rev-parse','refs/remotes/origin/other').stdout.strip(),'observed':observed,'gold':gold,'exact':sum(observed[n]==gold[n] for n in gold),'original_workspace_deleted':not work.exists(),'fresh_clone_verified':True,'private_retained_separately':private_retained,'private_absent_from_checked_public_snapshots':no_private_path and no_private_content,'unresolved_ref_is_unknown':unknown_ref,'overall':'INCOMPLETE','lost_ack_simulated_at_caller':True,'scope':'local Git, synthetic data, no remote host loss or ACL proof'},indent=2))


if __name__ == '__main__':
    run()
