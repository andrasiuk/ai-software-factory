import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from bootstrap_project import bootstrap
from install_skills import install
from migrate_role_pack import _verify_staged, apply, preview, recover, rollback
from pack_transaction import JOURNAL_PATH, exclusive_transaction, git_target, pending
from select_role import PACK_FIELDS, PACK_TRANSITION, ROLE_PROFILES, digest, read_local, resolve, verify_installed_pack

MANIFEST = '.factory/manifest.json'
METADATA = '.factory/project.json'
PROFILE = b'{\r\n  "name": "fixture",\r\n  "nested": {"role_profile":"leave alone"},\r\n  "role_profile" : "worker-only",\r\n  "display": "caf\xc3\xa9"\r\n}\r\n'


def read_json(path):
    return json.loads(path.read_bytes())


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.DEVNULL).decode().strip()


def commit(root, message):
    git(root, 'add', '-A')
    git(root, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test',
        '-c', 'core.hooksPath=/dev/null', 'commit', '-qm', message)


def factory_source(root):
    root.mkdir()
    shutil.copytree(ROOT / 'agents', root / 'agents')
    shutil.copytree(ROOT / '.agents/skills', root / '.agents/skills')
    git(root, 'init', '-q')
    commit(root, 'Synthetic Factory source')
    return root


def snapshot(root):
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob('*')
            if path.is_file() and '.git' not in path.relative_to(root).parts and '__pycache__' not in path.parts}


class Interrupted(RuntimeError):
    pass


class PackMigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = tempfile.TemporaryDirectory()
        cls.addClassCleanup(fixture.cleanup)
        cls.source = factory_source(Path(fixture.name) / 'factory-source')

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def plan(self, app, *, operation='update'):
        return preview(app, self.source, operation)

    def apply_pack(self, app, plan, approved, **kwargs):
        return apply(app, plan, approved, self.source, **kwargs)

    def legacy(self, name='fixture-app', metadata=PROFILE):
        app = bootstrap(self.directory / name, name, profile='worker-only')
        registry = app / '.factory/registry.json'
        manifest = app / MANIFEST
        data = read_json(registry)
        for field in ('schema_version', 'selection_version', 'registry_scope', 'default_role'):
            data.pop(field)
        data['factory_version'] = '1.0.0-pre.4'
        for role in data['roles']:
            for field in ('scope', 'aliases'):
                role.pop(field)
        registry.write_text(json.dumps(data))
        old = read_json(manifest)
        old['factory_version'] = data['factory_version']
        old['files']['.factory/registry.json'] = digest(registry.read_bytes())
        for field in PACK_FIELDS:
            old.pop(field)
        manifest.write_text(json.dumps(old))
        if metadata is None:
            (app / METADATA).unlink()
        else:
            (app / METADATA).write_bytes(metadata)
        (app / 'product.txt').write_bytes(b'owner application bytes\n')
        (app / '.factory/custom.json').write_bytes(b'{"project_owned":true}\n')
        git(app, 'init', '-q')
        commit(app, 'Synthetic pre.4 package')
        return app

    def approved(self, plan):
        data = {'schema_version': 1, **plan['source']}
        p = self.directory / 'approved.json'
        p.write_text(json.dumps(data))
        return p

    def test_preview_cli_and_exact_completed_replay_preserve_tooling(self):
        app = self.legacy()
        before = snapshot(app)
        args = [sys.executable, str(ROOT / 'scripts/migrate_role_pack.py'), '--target', str(app)]
        source = ['--source', str(self.source)]
        p = subprocess.run([*args, 'plan', *source], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        plan = json.loads(p.stdout)
        self.assertEqual(plan, self.plan(app))
        self.assertEqual(plan['target']['revision'], git(app, 'rev-parse', 'HEAD'))
        self.assertEqual(plan['source']['source_revision'], git(self.source, 'rev-parse', 'HEAD'))
        self.assertIn('AGENTS.md', plan['project_owned_tooling'])
        self.assertEqual(set(plan['managed_delta']['change']), {MANIFEST, '.factory/registry.json'})
        self.assertEqual(snapshot(app), before)
        _, gd, _ = git_target(app)
        self.assertFalse((gd / 'factory-role-pack').exists())
        approved = self.approved(plan)
        plan_path = self.directory / 'plan.json'
        plan_path.write_text(json.dumps(plan))
        applied = subprocess.run([*args, 'apply', *source, '--plan', str(plan_path), '--approved-pack', str(approved)],
                                 capture_output=True, text=True)
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(json.loads(applied.stdout)['status'], 'applied')
        self.assertEqual(verify_installed_pack(app, approved_pack=approved)['provenance'], 'verified')
        self.assertEqual((app / METADATA).read_bytes(), PROFILE)
        self.assertEqual(plan['previous']['roles'], plan['candidate']['roles'])
        self.assertEqual(tuple(plan['candidate']['roles']), ROLE_PROFILES['worker-only'])
        self.assertEqual(resolve(app, 'QA Engineer')['role_id'], 'qa-engineer')
        with self.assertRaises(ValueError):
            resolve(app, 'Project Manager')
        after = snapshot(app)
        self.assertEqual(self.apply_pack(app, plan, approved), 'no-op')
        self.assertEqual(self.plan(app)['managed_delta'], {'add': [], 'remove': [], 'change': []})
        self.assertEqual(snapshot(app), after)
        self.assertEqual({name for name in before if before[name] != after[name]},
                         {MANIFEST, '.factory/registry.json'})

    def test_verified_legacy_update_then_explicit_managed_profile_and_rollback(self):
        app = self.legacy()
        initial = self.plan(app)
        self.assertEqual(self.apply_pack(app, initial, self.approved(initial)), 'applied')
        before_managed = snapshot(app)
        previous_pack = verify_installed_pack(app)
        migrate = self.plan(app, operation='managed')
        self.assertEqual(set(migrate['managed_delta']['add']), {
            '.factory/prompts/project-manager.md', '.agents/skills/factory-project-manager/SKILL.md'})
        self.assertEqual(self.apply_pack(app, migrate, self.approved(migrate)), 'applied')
        self.assertEqual((app / METADATA).read_bytes(), PROFILE.replace(b': "worker-only"', b': "managed"'))
        self.assertEqual(tuple(read_json(app / MANIFEST)['roles']), ROLE_PROFILES['managed'])
        self.assertEqual(resolve(app)['role_id'], 'project-manager')
        new_product = b'owner product changed after managed migration\n'
        (app / 'product.txt').write_bytes(new_product)
        (app / METADATA).write_bytes((app / METADATA).read_bytes().replace(b'caf\xc3\xa9', b'new display'))
        companion = '.agents/skills/factory-project-manager/owner-local.txt'
        (app / companion).write_bytes(b'owner file beside the managed wrapper\x00\xff')
        checker = 'scripts/select_role.py'
        (app / checker).write_bytes((app / checker).read_bytes() + b'\n# Application-owned tooling change.\n')
        commit(app, 'Later unrelated product and tooling edits')
        before_managed[companion] = (app / companion).read_bytes()
        before_managed[checker] = (app / checker).read_bytes()
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/migrate_role_pack.py'),
                                 '--target', str(app), 'rollback'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'rolled_back')
        before_managed['product.txt'] = new_product
        before_managed[METADATA] = PROFILE.replace(b'caf\xc3\xa9', b'new display')
        self.assertEqual(before_managed, snapshot(app))
        self.assertEqual(verify_installed_pack(app, approved_pack=self.approved(initial)),
                         {**previous_pack, 'provenance': 'verified'})
        self.assertEqual(resolve(app, 'QA Engineer')['role_id'], 'qa-engineer')
        with self.assertRaises(ValueError):
            resolve(app, 'Project Manager')
        self.assertEqual(rollback(app), 'no-op')

    def test_legacy_missing_profile_metadata_creation_and_undo_preserve_later_keys(self):
        app = self.legacy(metadata=None)
        before = snapshot(app)
        old = verify_installed_pack(app)
        plan = self.plan(app, operation='managed')
        self.assertIn(METADATA, plan['managed_delta']['add'])
        self.assertEqual(self.apply_pack(app, plan, self.approved(plan)), 'applied')
        self.assertEqual((app / METADATA).read_bytes(), b'{"role_profile": "managed"}\n')
        (app / METADATA).write_bytes(b'{"role_profile": "managed", "owner": [1,2]}\n')
        self.assertEqual(rollback(app), 'rolled_back')
        before[METADATA] = b'{ "owner": [1,2]}\n'
        self.assertEqual(snapshot(app), before)
        self.assertEqual(verify_installed_pack(app), old)

    def test_writes_refused_for_drifted_target_source_profile_and_preimage(self):
        changes = {
            'revision': lambda app: git(app, '-c', 'user.name=Fixture', '-c',
                                       'user.email=fixture@example.test', 'commit', '--allow-empty', '-qm', 'Target moved'),
            'profile': lambda app: (app / METADATA).write_bytes(PROFILE.replace(b'caf\xc3\xa9', b'other text')),
            'manifest': lambda app: (app / MANIFEST).write_bytes((app / MANIFEST).read_bytes() + b'\n'),
            'prompt': lambda app: (app / '.factory/prompts/qa-engineer.md').write_bytes(b'owner local edit'),
            'destination': lambda app: (app / '.factory/prompts/project-manager.md').write_bytes(b'owner file'),
        }
        for name, drift in changes.items():
            with self.subTest(name=name):
                app = self.legacy(f'{name}-app')
                plan = self.plan(app, operation='managed')
                approved = self.approved(plan)
                drift(app)
                before = snapshot(app)
                with self.assertRaises(ValueError):
                    self.apply_pack(app, plan, approved)
                self.assertEqual(snapshot(app), before)
                self.assertFalse(pending(app))
        app = self.legacy('source-app')
        source = factory_source(self.directory / 'fixture-source')
        plan = preview(app, source, 'managed')
        pin = self.approved(plan)
        (source / 'agents/prompts/qa-engineer.md').write_bytes(
            (source / 'agents/prompts/qa-engineer.md').read_bytes() + b'\nSynthetic source drift.\n')
        before = snapshot(app)
        with self.assertRaisesRegex(ValueError, 'exact committed'):
            apply(app, plan, pin, source)
        self.assertEqual(snapshot(app), before)
        commit(source, 'Different committed source')
        with self.assertRaisesRegex(ValueError, 'stale or changed'):
            apply(app, plan, pin, source)
        self.assertEqual(snapshot(app), before)

    def test_apply_rechecks_checkout_and_approved_pack_after_staging(self):
        source = factory_source(self.directory / 'moving-source')
        messages = {'source': 'source revision', 'target': 'target checkout or revision',
                    'approval': 'independently approved'}
        for change, message in messages.items():
            with self.subTest(change=change):
                app = self.legacy(f'{change}-app')
                plan = preview(app, source, 'managed')
                pin = self.approved(plan)
                before = snapshot(app)

                def change_after_verification(*args):
                    _verify_staged(*args)
                    if change == 'approval':
                        other = {**read_json(pin), 'pack_digest': '1' * 64}
                        pin.write_text(json.dumps(other))
                    else:
                        checkout = source if change == 'source' else app
                        git(checkout, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test',
                            'commit', '--allow-empty', '-qm', 'Revision change without managed edits')

                with patch('migrate_role_pack._verify_staged', side_effect=change_after_verification):
                    with self.assertRaisesRegex(ValueError, message):
                        apply(app, plan, pin, source)
                self.assertEqual(snapshot(app), before)
                self.assertFalse(pending(app))
                _, git_dir, _ = git_target(app)
                self.assertFalse((git_dir / JOURNAL_PATH).exists())
                self.assertEqual(verify_installed_pack(app)['role_count'], 5)

    def test_apply_requires_the_external_matching_pin_and_exact_plan(self):
        app = self.legacy()
        plan = self.plan(app, operation='managed')
        before = snapshot(app)
        pin = self.approved(plan)
        internal = app / 'untrusted-pin.json'
        internal.write_bytes(pin.read_bytes())
        with self.assertRaisesRegex(ValueError, 'outside'):
            self.apply_pack(app, plan, internal)
        internal.unlink()
        altered = {**plan, 'operation': 'update'}
        with self.assertRaisesRegex(ValueError, 'digest'):
            self.apply_pack(app, altered, pin)
        pin.write_text(json.dumps({'schema_version': 1, 'source_revision': plan['source']['source_revision'],
                                   'pack_digest': '1' * 64}))
        with self.assertRaisesRegex(ValueError, 'independently approved'):
            self.apply_pack(app, plan, pin)
        self.assertEqual(snapshot(app), before)

    def test_recover_after_each_activation_step_and_refuse_mixed_pack(self):
        exercise = ['pending', 'deactivated', '.agents/skills/factory-project-manager/SKILL.md',
                    '.factory/prompts/project-manager.md', '.factory/registry.json', 'profile',
                    'published', 'completed']
        for index, step in enumerate(exercise):
            with self.subTest(step=step):
                app = self.legacy(f'fault-{index}')
                before = snapshot(app)
                plan = self.plan(app, operation='managed')
                pin = self.approved(plan)
                def cut(label):
                    if step == label:
                        # Older manifest-aware readers lack only the pending-marker guard.
                        with patch('select_role.refuse_pack_transition'):
                            if label in ('published', 'completed', 'pending'):
                                report = verify_installed_pack(app)
                                self.assertEqual(report['role_count'], 5 if label == 'pending' else 6)
                            else:
                                with self.assertRaises(ValueError):
                                    verify_installed_pack(app)
                                with patch('select_role.read_local', wraps=read_local) as reader:
                                    with self.assertRaises(ValueError):
                                        resolve(app, 'QA Engineer')
                                    self.assertNotIn('agents/registry.yaml',
                                                     [call.args[1] for call in reader.call_args_list])
                        with self.assertRaisesRegex(ValueError, 'transition is pending'):
                            verify_installed_pack(app)
                        with self.assertRaisesRegex(ValueError, 'another role-pack transaction'):
                            install(app, list(ROLE_PROFILES['worker-only']))
                        raise Interrupted(label)
                with self.assertRaisesRegex(Interrupted, step):
                    self.apply_pack(app, plan, pin, checkpoint=cut)
                changed = snapshot(app)
                with self.assertRaisesRegex(ValueError, 'interrupted'):
                    self.apply_pack(app, plan, pin)
                self.assertEqual(changed, snapshot(app))
                result = recover(app)
                self.assertFalse(pending(app))
                if step == 'completed':
                    self.assertEqual(result, 'no-op')
                    self.assertEqual(verify_installed_pack(app)['role_count'], 6)
                else:
                    self.assertEqual(result, 'recovered')
                    self.assertEqual(before, snapshot(app))
                    self.assertEqual(verify_installed_pack(app)['role_count'], 5)

    def test_recover_before_marker_when_journal_was_persisted(self):
        app = self.legacy()
        plan = self.plan(app, operation='managed')
        pin = self.approved(plan)
        old = snapshot(app)
        with patch('migrate_role_pack.activate', side_effect=Interrupted):
            with self.assertRaises(Interrupted):
                self.apply_pack(app, plan, pin)
        self.assertFalse(pending(app))
        _, git_dir, _ = git_target(app)
        journal = git_dir / JOURNAL_PATH
        old_journal = journal.read_bytes()
        self.assertEqual(json.loads(old_journal)['state'], 'applying')
        self.assertEqual(snapshot(app), old)
        with self.assertRaisesRegex(ValueError, 'interrupted'):
            self.apply_pack(app, plan, pin)
        roles = list(ROLE_PROFILES['worker-only'])
        with self.assertRaisesRegex(ValueError, 'interrupted'):
            install(app, roles, self.source)
        self.assertEqual(snapshot(app), old)
        self.assertEqual(journal.read_bytes(), old_journal)
        self.assertEqual(recover(app), 'recovered')
        self.assertEqual(snapshot(app), old)
        self.assertEqual(verify_installed_pack(app)['role_count'], len(roles))
        updated = install(app, roles, self.source)
        self.assertEqual(updated['roles'], roles)
        self.assertEqual(install(app, roles, self.source), updated)
        self.assertEqual(verify_installed_pack(app)['role_count'], len(roles))

    def test_interrupted_rollback_finishes_and_unknown_owned_drift_does_not_write(self):
        app = self.legacy()
        old = snapshot(app)
        plan = self.plan(app, operation='managed')
        self.apply_pack(app, plan, self.approved(plan))
        role_dir = '.agents/skills/factory-project-manager'
        companion = f'{role_dir}/owner-local.txt'
        old[companion] = b'preserve this across interrupted rollback'
        (app / companion).write_bytes(old[companion])

        def stop(label):
            if label == 'profile':
                raise Interrupted(label)

        with self.assertRaises(Interrupted):
            rollback(app, checkpoint=stop)
        (app / 'product.txt').write_bytes(b'new product while rollback was interrupted')
        nested = app / role_dir / 'nested/SKILL.md'
        nested.parent.mkdir()
        nested.write_text('Unexpected skill entry.')
        interrupted = snapshot(app)
        with self.assertRaisesRegex(ValueError, 'unexpected installed Factory role'):
            recover(app)
        self.assertEqual(snapshot(app), interrupted)
        self.assertTrue(pending(app))
        nested.unlink()
        nested.parent.rmdir()
        self.assertEqual(recover(app), 'rolled_back')
        old['product.txt'] = b'new product while rollback was interrupted'
        self.assertEqual(snapshot(app), old)
        self.assertEqual(verify_installed_pack(app)['role_count'], 5)
        app = self.legacy('drift-app')
        plan = self.plan(app, operation='managed')
        with self.assertRaises(Interrupted):
            self.apply_pack(app, plan, self.approved(plan), checkpoint=stop)
        (app / '.factory/prompts/project-manager.md').write_bytes(b'unknown local bytes')
        drifted = snapshot(app)
        with self.assertRaisesRegex(ValueError, 'unknown managed changes'):
            recover(app)
        self.assertEqual(snapshot(app), drifted)
        self.assertTrue(pending(app))

    def test_transaction_lock_and_rollback_conflicts_fail_closed(self):
        app = self.legacy()
        plan = self.plan(app, operation='managed')
        pin = self.approved(plan)
        old = snapshot(app)
        _, gd, _ = git_target(app)
        with exclusive_transaction(app, gd):
            with self.assertRaisesRegex(ValueError, 'another role-pack transaction'):
                self.apply_pack(app, plan, pin)
            with self.assertRaisesRegex(ValueError, 'another role-pack transaction'):
                install(app, list(ROLE_PROFILES['worker-only']))
        self.assertEqual(snapshot(app), old)
        self.assertEqual(self.apply_pack(app, plan, pin), 'applied')
        skills = app / '.agents/skills/factory-project-manager'
        residual = skills / 'alias.txt'
        residual.symlink_to('absent.txt')
        drift = snapshot(app)
        with self.assertRaisesRegex(ValueError, 'unsafe residual Factory skill path'):
            rollback(app)
        self.assertEqual(snapshot(app), drift)
        self.assertTrue(residual.is_symlink())
        self.assertFalse(pending(app))
        residual.unlink()
        (app / '.factory/prompts/project-manager.md').write_bytes(b'owner drift')
        drift = snapshot(app)
        with self.assertRaisesRegex(ValueError, 'managed files changed'):
            rollback(app)
        self.assertEqual(snapshot(app), drift)

    def test_managed_transition_preserves_data_beside_removed_operational_role(self):
        app = bootstrap(self.directory / 'custom-app', 'custom-app', ['backend-developer'])
        wrapper = app / '.agents/skills/factory-backend-developer/SKILL.md'
        notes = wrapper.parent / 'notes'
        notes.mkdir()
        (notes / 'owner.txt').write_bytes(b'ordinary owner directory')
        git(app, 'init', '-q')
        commit(app, 'Synthetic custom package with owner data')
        before = snapshot(app)
        nested = notes / 'SKILL.md'
        nested.write_text('Unexpected nested skill entry.')
        blocked = self.plan(app, operation='managed')
        self.assertEqual(blocked['conflicts'], [
            {'path': MANIFEST, 'reason': 'unexpected or unsafe residual role paths'},
        ])
        nested.unlink()
        plan = self.plan(app, operation='managed')
        self.assertEqual(plan['conflicts'], [])
        self.assertEqual(self.apply_pack(app, plan, self.approved(plan)), 'applied')
        self.assertFalse(wrapper.exists())
        self.assertEqual((notes / 'owner.txt').read_bytes(), b'ordinary owner directory')
        self.assertEqual(verify_installed_pack(app)['role_count'], 6)
        self.assertEqual(rollback(app), 'rolled_back')
        self.assertEqual(snapshot(app), before)

    def test_marker_blocks_resolution_until_verified_recovery(self):
        app = self.legacy()
        (app / PACK_TRANSITION).mkdir()
        with self.assertRaisesRegex(ValueError, 'transition is pending'):
            resolve(app, 'QA Engineer')
        with self.assertRaisesRegex(ValueError, 'lacks a recoverable journal'):
            recover(app)
        (app / PACK_TRANSITION).rmdir()
        self.assertEqual(resolve(app, 'QA Engineer')['role_id'], 'qa-engineer')
