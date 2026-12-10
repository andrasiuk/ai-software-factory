#!/usr/bin/env python3
"""Offline publication checks. Findings never include matched contents.

This bounded pattern scanner is a safety net, not a proof of confidentiality.
Use --staged before commit and --revision before publishing an exact Git tree.
Use --history to inspect every reachable commit, including deleted files.
"""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 2_000_000
PRIVATE_DIRS = {'.aws', '.ssh', '.gnupg', '.codex', '.azure', '.kube',
                '.terraform', '.factory-runtime', '.private', 'node_modules', '.venv'}
PRIVATE_NAMES = {'credentials', 'credentials.json', 'auth.json', '.netrc', '.npmrc',
                 '.pypirc', '.git-credentials', 'id_rsa', 'id_ed25519',
                 'terraform.tfstate', 'terraform.tfstate.backup'}
PRIVATE_SUFFIXES = {'.pem', '.key', '.p12', '.pfx', '.jks', '.har', '.log',
                    '.sqlite', '.sqlite3', '.db', '.zip', '.gz', '.tgz', '.bak'}
PATTERNS = {
    'private-key': r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----',
    'github-token': r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b',
    'api-token': r'\b(?:sk-(?:proj-|svcacct-|ant-api\d{2}-)?[A-Za-z0-9_-]{20,}|lin_api_[A-Za-z0-9]{20,})\b',
    'aws-access-key': r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
    'slack-token': r'\bxox[baprs]-[A-Za-z0-9-]{20,}\b',
    'google-api-key': r'\bAIza[A-Za-z0-9_-]{35}\b',
    'jwt': r'\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b',
    'credential-url': r'(?i)\b[a-z][a-z0-9+.-]*://[^\s/@:]+:[^\s/@]+@',
    'authorization-value': r'(?i)\b(?:bearer|basic)\s+[A-Za-z0-9+/_.=-]{16,}',
    'credential-assignment': r'''(?im)["']?\b(?:[a-z0-9_]*(?:password|passwd|api_key|access_token|refresh_token|client_secret|secret_access_key))["']?\s*[:=]\s*["']([A-Za-z0-9_+/=.!@#$%-]{12,})["']''',
}
HOME_PATH = re.compile(r'(?:/(?:home|Users)/[A-Za-z0-9_.-]+/|[A-Za-z]:\\(?:Users|Documents and Settings)\\[^\\\s]+\\)')
COMPILED = {rule: re.compile(pattern) for rule, pattern in PATTERNS.items()}


def safe_label(name):
    if HOME_PATH.search(name) or any(pattern.search(name) for pattern in COMPILED.values()):
        return '(redacted path)'
    return name


def inspect_file(name, content, mode='100644', metadata=True):
    """Return rule/line only; never return candidate secret values."""
    findings = []
    if safe_label(name) != name:
        findings.append({'rule': 'sensitive-path-name', 'line': 0})
    path = PurePosixPath(name)
    lower = PurePosixPath(name.lower())
    if metadata:
        forbidden = (bool(set(lower.parts) & PRIVATE_DIRS) or lower.name in PRIVATE_NAMES
                     or lower.suffix in PRIVATE_SUFFIXES
                     or (lower.name.startswith('.env') and lower.name != '.env.example')
                     or 'lyra' in lower.parts and '.agents' in lower.parts)
        if forbidden:
            findings.append({'rule': 'private-file', 'line': 0})
    if path.is_absolute() or '..' in path.parts or mode not in {'100644', '100755'}:
        return findings + [{'rule': 'unsupported-path-or-mode', 'line': 0}]
    if len(content) > MAX_BYTES:
        return findings + [{'rule': 'oversized-file-needs-review', 'line': 0}]
    try:
        text = content.decode('utf-8')
    except UnicodeDecodeError:
        return findings + [{'rule': 'non-text-file-needs-review', 'line': 0}]
    if '\0' in text:
        findings.append({'rule': 'non-text-file-needs-review', 'line': 0})
    for rule, pattern in COMPILED.items():
        for match in pattern.finditer(text):
            findings.append({'rule': rule, 'line': text.count('\n', 0, match.start()) + 1})
    if metadata:
        for match in HOME_PATH.finditer(text):
            findings.append({'rule': 'personal-home-path', 'line': text.count('\n', 0, match.start()) + 1})
    return findings


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=False)
    if result.returncode:
        # Git errors may quote secret-bearing filenames or remotes.
        raise ValueError('Git inventory failed; check the selected repository/revision privately')
    return result.stdout


def tree_entries(root, revision=None):
    if revision:
        raw = git(root, 'ls-tree', '-rz', '--full-tree', revision)
        for row in raw.split(b'\0'):
            if row:
                info, name = row.split(b'\t', 1)
                mode, kind, oid = info.decode().split()
                yield name.decode(), mode, oid if kind == 'blob' else None
    else:
        for row in git(root, 'ls-files', '--stage', '-z').split(b'\0'):
            if row:
                info, name = row.split(b'\t', 1)
                mode, oid, stage = info.decode().split()
                if stage != '0':
                    raise ValueError('Unmerged index; publication refused')
                yield name.decode(), mode, oid


def scan(root=ROOT, staged=False, revision=None, metadata=True):
    results = []
    count = 0
    entries = list(tree_entries(root, revision))
    if not staged and not revision:
        entries.extend((name.decode(), '100644', None) for name in
                       git(root, 'ls-files', '--others', '--exclude-standard', '-z').split(b'\0') if name)
    for name, mode, oid in entries:
        count += 1
        if mode not in {'100644', '100755'}:
            content = b''
        elif staged or revision:
            content = git(root, 'cat-file', 'blob', oid)
        else:
            path = root / name
            if path.is_symlink() or any(p.is_symlink() for p in path.parents):
                mode, content = '120000', b''
            elif not path.exists():
                # A tracked deletion has no candidate contents; the staged scan
                # still inspects its old index bytes until the deletion is staged.
                continue
            else:
                content = path.read_bytes()
        for finding in inspect_file(name, content, mode, metadata):
            results.append({'path': safe_label(name), **finding})
    return count, results


def scan_history(root, revisions, metadata=True):
    # Callers choose only the history intended for publication. No implicit --all.
    commits = git(root, 'rev-list', *revisions, '--').decode().splitlines()
    results, files = [], 0
    seen_tags = set()
    for revision in revisions:
        if revision.startswith('^'):
            continue
        # A two-dot range publishes its right endpoint; a three-dot range may
        # contain both. Inspect explicit annotated tags, including nested tags.
        endpoints = revision.split('...') if '...' in revision else [revision.rsplit('..', 1)[-1]]
        for endpoint in endpoints:
            oid = git(root, 'rev-parse', '--verify', endpoint).decode().strip()
            while git(root, 'cat-file', '-t', oid).strip() == b'tag' and oid not in seen_tags:
                seen_tags.add(oid)
                tag = git(root, 'cat-file', 'tag', oid)
                results.extend({'object': oid, 'path': '(tag metadata)', **f}
                               for f in inspect_file('tag.txt', tag, metadata=metadata))
                oid = tag.split(b'\n', 1)[0].split(b' ', 1)[1].decode()
    for commit in commits:
        count, findings = scan(root, revision=commit, metadata=metadata)
        files += count
        results.extend({'commit': commit, **finding} for finding in findings)
        message = git(root, 'show', '-s', '--format=%B', commit)
        results.extend({'commit': commit, 'path': '(commit message)', **f}
                       for f in inspect_file('message.txt', message, metadata=metadata))
    return len(commits), files, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--staged', action='store_true')
    group.add_argument('--revision')
    group.add_argument('--history', nargs='+')
    parser.add_argument('--secrets-only', action='store_true',
                        help='Historical audit only; does not approve publication')
    args = parser.parse_args()
    try:
        if args.history:
            commits, count, findings = scan_history(args.root, args.history, not args.secrets_only)
        else:
            commits = 0
            count, findings = scan(args.root, args.staged, args.revision, not args.secrets_only)
        print(json.dumps({'passed': not findings, 'files_checked': count,
                          'commits_checked': commits, 'secrets_only': args.secrets_only,
                          'findings': findings}, indent=2))
        return int(bool(findings))
    except (OSError, ValueError, UnicodeError):
        print('Publication scan failed; inventory could not be fully inspected.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
