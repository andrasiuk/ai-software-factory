"""Synthetic negative tests; no real credential is used or contacted."""
import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from publication_guard import inspect_file, scan, scan_history
from bootstrap_project import bootstrap

GUARD = Path(__file__).resolve().parents[1] / 'scripts/publication_guard.py'


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Synthetic test')
        self.git('config', 'user.email', 'fixture@example.invalid')

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args], stderr=subprocess.PIPE)

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_synthetic_credentials_are_detected_without_returning_values(self):
        samples = ['gh' + 'p_' + 'A' * 36, 'sk-' + 'proj-' + 'B' * 40,
                   'lin_' + 'api_' + 'C' * 40, 'AK' + 'IA' + 'D' * 16,
                   '-----BEGIN ' + 'PRIVATE KEY-----',
                   'https://' + 'user:' + 'fictional-password@host.invalid',
                   'Authorization: Bearer ' + 'Z' * 24,
                   'client_secret = "' + 'synthetic-only-12345' + '"']
        for sample in samples:
            with self.subTest(kind=sample[:2]):
                result = inspect_file('code.py', sample.encode())
                self.assertTrue(result)
                self.assertNotIn(sample, json.dumps(result))

    def test_private_paths_are_rejected_even_without_credentials(self):
        for name in ['.env', 'nested/.env.production', '.aws/credentials',
                     '.codex/auth.json', '.ssh/id_ed25519', 'dump.har', 'db.sqlite',
                     'key.p12', '.agents/skills/lyra/SKILL.md']:
            with self.subTest(path=name):
                self.assertTrue(inspect_file(name, b'innocent'))
        self.assertEqual(inspect_file('.env.example', b'SERVICE_URL=https://example.invalid\n'), [])

    def test_local_home_paths_are_rejected(self):
        for path in ['/' + 'home/' + 'synthetic/project', '/' + 'Users/' + 'synthetic/project',
                     'C:' + '\\Users\\' + 'synthetic\\project']:
            self.assertTrue(inspect_file('report.txt', path.encode()))
        self.assertEqual(inspect_file('report.txt', b'$FACTORY_ROOT; docs/README.md'), [])

    def test_binary_oversized_and_links_fail_closed(self):
        for content, mode in [(b'\xff', '100644'), (b'\0', '100644'),
                              (b'a' * 2_000_001, '100644'), (b'file', '120000'), (b'', '160000')]:
            self.assertTrue(inspect_file('data.txt', content, mode))

    def test_staged_bytes_cannot_be_hidden_by_clean_worktree(self):
        path = self.put('app.py', 'gh' + 'p_' + 'A' * 36)
        self.git('add', 'app.py')
        path.write_text('safe')
        self.assertTrue(scan(self.root, staged=True)[1])
        self.assertEqual(scan(self.root)[1], [])

    def test_force_added_ignored_file_is_scanned(self):
        self.put('.gitignore', '.env\n')
        self.put('.env', 'synthetic only')
        self.git('add', '-f', '.env')
        self.assertTrue(scan(self.root, staged=True)[1])

    def test_new_untracked_source_is_checked(self):
        self.put('new.py', 'gh' + 'p_' + 'A' * 36)
        self.assertTrue(scan(self.root)[1])

    def test_history_includes_deleted_secrets_and_commit_messages(self):
        self.put('removed.txt', 'gh' + 'p_' + 'A' * 36)
        self.git('add', '.')
        self.git('commit', '-qm', 'Initial synthetic fixture')
        self.git('rm', '-q', 'removed.txt')
        self.git('commit', '-qm', 'Remove fixture')
        self.assertEqual(scan(self.root, revision='HEAD')[1], [])
        commits, _, findings = scan_history(self.root, ['HEAD'])
        self.assertEqual(commits, 2)
        self.assertTrue(findings)
        self.git('commit', '--allow-empty', '-qm', 'gh' + 'p_' + 'B' * 36)
        self.assertTrue(any(f['path'] == '(commit message)' for f in scan_history(self.root, ['HEAD'])[2]))

    def test_symlink_does_not_read_target(self):
        (self.root / 'link.txt').symlink_to(self.root / 'nonexistent')
        self.git('add', 'link.txt')
        self.assertEqual(scan(self.root)[1][0]['rule'], 'unsupported-path-or-mode')

    def test_cli_fails_closed_and_does_not_print_candidate_value(self):
        token = 'gh' + 'p_' + 'A' * 36
        self.put('candidate.txt', token)
        result = subprocess.run([sys.executable, str(GUARD), '--root', str(self.root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(token, result.stdout + result.stderr)
        result = subprocess.run([sys.executable, str(GUARD), '--root', str(self.root), '--revision', 'missing'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_scaffold_inherits_scanner_and_english_policy(self):
        target = bootstrap(self.root / 'product', 'product', ['code-reviewer'])
        self.assertEqual((target / 'scripts/publication_guard.py').read_bytes(), GUARD.read_bytes())
        self.assertIn('in English', (target / 'AGENTS.md').read_text())

    def test_native_hooks_reject_synthetic_secret_without_network(self):
        (self.root / 'scripts').mkdir()
        shutil.copyfile(GUARD, self.root / 'scripts/publication_guard.py')
        hooks = GUARD.parents[1] / '.githooks'
        shutil.copytree(hooks, self.root / '.githooks')
        self.git('config', 'core.hooksPath', '.githooks')
        self.put('candidate.txt', 'gh' + 'p_' + 'A' * 36)
        self.git('add', '.')
        result = subprocess.run(['git', 'commit', '-qm', 'Synthetic rejection'], cwd=self.root, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('github-token', result.stdout + result.stderr)
        # Construct unsafe historical fixture before directly testing pre-push.
        self.git('-c', 'core.hooksPath=/dev/null', 'commit', '-qm', 'Synthetic fixture')
        sha = self.git('rev-parse', 'HEAD').decode().strip()
        line = f'refs/heads/test {sha} refs/heads/test {"0" * 40}\n'
        result = subprocess.run(['sh', '.githooks/pre-push'], cwd=self.root, input=line, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('github-token', result.stdout + result.stderr)

    def test_secret_in_filename_is_detected_and_redacted(self):
        token = 'gh' + 'p_' + 'A' * 36
        self.put(token + '.log', 'ordinary text')
        self.git('add', '.')
        result = subprocess.run([sys.executable, str(GUARD), '--root', str(self.root), '--staged'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(token, result.stdout + result.stderr)
        self.assertIn('(redacted path)', result.stdout)

    def test_annotated_tag_metadata_is_scanned(self):
        self.put('app.py', 'safe')
        self.git('add', '.')
        self.git('commit', '-qm', 'Clean fixture')
        token = 'gh' + 'p_' + 'A' * 36
        self.git('tag', '-a', 'v1', '-m', token)
        findings = scan_history(self.root, ['v1'])[2]
        self.assertTrue(any(f['path'] == '(tag metadata)' for f in findings))
        self.assertNotIn(token, json.dumps(findings))
        self.assertTrue(scan_history(self.root, ['HEAD..v1'])[2])
        (self.root / 'scripts').mkdir()
        shutil.copyfile(GUARD, self.root / 'scripts/publication_guard.py')
        hook = GUARD.parents[1] / '.githooks/pre-push'
        tag_sha = self.git('rev-parse', 'v1').decode().strip()
        line = f'refs/tags/v1 {tag_sha} refs/tags/v1 {"0" * 40}\n'
        result = subprocess.run(['sh', str(hook)], cwd=self.root, input=line, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(token, result.stdout + result.stderr)

    def test_check_entry_points_sanitize_inventory_exceptions(self):
        token = 'gh' + 'p_' + 'A' * 36
        for kind in ('factory', 'product'):
            target = self.root / kind
            if kind == 'product':
                bootstrap(target, 'product', ['code-reviewer'])
            else:
                (target / 'scripts').mkdir(parents=True)
                for name in ('check.py', 'ci_evidence.py', 'publication_guard.py', 'select_role.py'):
                    shutil.copyfile(GUARD.parent / name, target / 'scripts' / name)
            subprocess.run(['git', 'init', '-q', str(target)], check=True)
            candidate = target / (token + '.txt')
            candidate.write_text('safe')
            subprocess.run(['git', '-C', str(target), 'add', '.'], check=True)
            candidate.unlink()
            candidate.mkdir()
            result = subprocess.run([sys.executable, 'scripts/check.py'], cwd=target, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Publication inventory unavailable', result.stdout + result.stderr)
            self.assertNotIn(token, result.stdout + result.stderr)
            self.assertNotIn('Traceback', result.stdout + result.stderr)
