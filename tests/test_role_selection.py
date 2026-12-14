"""Offline resolver/pack tests; natural-language model behavior is separate QA."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import select_role
from bootstrap_project import bootstrap
from install_skills import build_pack, install
from select_role import digest, registry_errors, resolve

ROOT = Path(__file__).resolve().parents[1]


class RoleSelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name)
        self.registry = json.loads((ROOT / 'agents/registry.yaml').read_text())

    def factory_copy(self):
        for directory in ('agents', '.agents/skills'):
            shutil.copytree(ROOT / directory, self.target / directory,
                            ignore=shutil.ignore_patterns('lyra'))
        return self.target

    def write_registry(self, registry, application=False):
        path = self.target / ('.factory/registry.json' if application else 'agents/registry.yaml')
        path.write_text(json.dumps(registry))
        if application:
            self.repin_manifest()

    def repin_manifest(self):
        """Simulate a separately reviewed historical pack, never repair production."""
        path = self.target / '.factory/manifest.json'
        manifest = json.loads(path.read_text())
        registry = json.loads((self.target / '.factory/registry.json').read_text())
        manifest['factory_version'] = registry['factory_version']
        for name in manifest['files']:
            manifest['files'][name] = digest((self.target / name).read_bytes())
        path.write_text(json.dumps(manifest))

    def test_owner_example_aliases_and_pm_default(self):
        # These exact aliases are the expected outputs of semantic intent
        # recognition in ROLE_SELECTION.md, not a test of that model behavior.
        examples = [(None, 'project-manager'), ('PM', 'project-manager'),
                    ('AI Architect', 'ai-systems-architect'), ('CTO', 'ai-systems-architect'),
                    ('Tech Lead', 'tech-lead'), ('Prompt Engineer', 'prompt-engineer'),
                    ('бизнес-аналитик', 'business-analyst')]
        for selection, expected in examples:
            with self.subTest(selection=selection):
                result = resolve(ROOT, selection)
                self.assertEqual(result['role_id'], expected)
                self.assertFalse(result['dispatch'])
                self.assertFalse(result['remote_write'])

    def test_bilingual_aliases_and_normalization(self):
        for alias, expected in [(' QA ', 'qa-engineer'), ('тестировщик', 'qa-engineer'),
                                ('  AI   ARCHITECT ', 'ai-systems-architect'),
                                ('ИИ-архитектор', 'ai-systems-architect'),
                                ('ТЕХЛИД', 'tech-lead'), ('BA', 'business-analyst'),
                                ('$factory-qa-engineer', None)]:
            if expected:
                self.assertEqual(resolve(ROOT, alias)['role_id'], expected)
            else:
                with self.assertRaises(ValueError):
                    resolve(ROOT, alias)

    def test_all_declared_aliases_resolve_only_their_role(self):
        for role in self.registry['roles'] + self.registry['owner_roles']:
            for alias in [role['id'], role['name'], *role['aliases']]:
                with self.subTest(alias=alias):
                    self.assertEqual(resolve(ROOT, alias)['role_id'], role['id'])

    def test_persistence_switch_and_session_isolation_without_writes(self):
        a = resolve(ROOT, 'QA')['checkpoint']
        saved = copy.deepcopy(a)
        self.assertEqual(resolve(ROOT, current=a)['checkpoint'], a)
        b = resolve(ROOT)['checkpoint']
        self.assertEqual(b['role_id'], 'project-manager')
        switched = resolve(ROOT, 'BA', a)['checkpoint']
        self.assertEqual(switched['role_id'], 'business-analyst')
        self.assertEqual(a, saved)
        self.assertEqual(resolve(ROOT, current=b)['role_id'], 'project-manager')

    def test_helper_refuses_prose_ambiguous_and_unknown_choices(self):
        current = resolve(ROOT, 'Prompt Engineer')['checkpoint']
        saved = copy.deepcopy(current)
        for selection in ('architect', 'QA and BA', '', 'missing-role',
                          'Act as Prompt Engineer and edit Backend Developer',
                          'The Tech Lead mentioned QA', '"Switch to CTO"'):
            with self.subTest(selection=selection), self.assertRaises(ValueError):
                resolve(ROOT, selection, current)
        self.assertEqual(current, saved)
        self.assertEqual(resolve(ROOT, current=current)['role_id'], 'prompt-engineer')

    def test_only_selected_instruction_bodies_are_read(self):
        with patch.object(select_role, 'read_local', wraps=select_role.read_local) as read:
            result = resolve(ROOT, 'QA')
        self.assertEqual([call.args[1] for call in read.call_args_list],
                         ['agents/registry.yaml', *result['instructions']])
        self.assertEqual(len(result['instructions']), 3)

    def test_unavailable_disabled_and_missing_files_do_not_fall_back(self):
        self.factory_copy()
        selected = next(r for r in self.registry['roles'] if r['id'] == 'qa-engineer')
        selected['enabled'] = False
        self.write_registry(self.registry)
        with self.assertRaises(ValueError):
            resolve(self.target, 'QA')
        selected['enabled'] = True
        self.write_registry(self.registry)
        (self.target / selected['skill']).unlink()
        with self.assertRaises(ValueError):
            resolve(self.target, 'QA')

    def test_alias_collision_across_scope_case_and_whitespace_is_rejected(self):
        for alias in ('PM', '  project   MANAGER  ', 'project-manager'):
            registry = copy.deepcopy(self.registry)
            registry['owner_roles'][0]['aliases'].append(alias)
            self.assertTrue(registry_errors(registry))

    def test_schema_versions_require_exact_integers(self):
        for field, values in [('schema_version', [True, 2.0, '2']),
                              ('selection_version', [True, 1.0, '1'])]:
            for value in values:
                registry = copy.deepcopy(self.registry)
                registry[field] = value
                self.assertTrue(registry_errors(registry))
        install(self.target, ['project-manager'])
        manifest_path = self.target / '.factory/manifest.json'
        original = manifest_path.read_text()
        current = resolve(self.target)['checkpoint']
        for value in (True, 1.0, '1'):
            manifest = json.loads(original)
            manifest['schema_version'] = value
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaises(ValueError):
                resolve(self.target)
            manifest_path.write_text(original)
            checkpoint = copy.deepcopy(current)
            checkpoint['schema_version'] = value
            with self.assertRaises(ValueError):
                resolve(self.target, current=checkpoint)

    def test_invalid_metadata_is_rejected_before_path_loading(self):
        for mutate in (
                lambda r: r.update(default_role='qa-engineer'),
                lambda r: r['roles'].pop(),
                lambda r: r['roles'][0].update(scope='owner-only'),
                lambda r: r['roles'][0].update(enabled='true'),
                lambda r: r['roles'][0].update(aliases='BA'),
                lambda r: r['roles'][0].update(aliases=['']),
                lambda r: r['roles'][0].update(prompt='../private.md'),
                lambda r: r['roles'][0].update(skill='/private/SKILL.md'),
                lambda r: r['roles'][0].update(id=[]),
                lambda r: r.update(owner_roles={}),
                lambda r: r.update(factory_version=None)):
            registry = copy.deepcopy(self.registry)
            mutate(registry)
            self.assertTrue(registry_errors(registry))

    def test_prompt_skill_identity_versions_and_links_are_checked(self):
        self.factory_copy()
        role = self.registry['roles'][0]
        for field, old, new in (
                ('prompt', 'Role ID: `business-analyst`', 'Role ID: `qa-engineer`'),
                ('prompt', 'Version: `1.2.0`', 'Version: `9.0.0`'),
                ('skill', 'version: "1.2.0"', 'version: "9.0.0"'),
                ('skill', 'role_id: "business-analyst"', 'role_id: "qa-engineer"'),
                ('skill', 'agents/prompts/contract.md', 'elsewhere/contract.md')):
            path = self.target / role[field]
            original = path.read_text()
            self.assertIn(old, original)
            path.write_text(original.replace(old, new))
            with self.assertRaises(ValueError):
                resolve(self.target, 'BA')
            path.write_text(original)

    def test_changed_pin_and_target_require_explicit_recovery(self):
        self.factory_copy()
        current = resolve(self.target, 'QA')['checkpoint']
        prompt = self.target / 'agents/prompts/qa-engineer.md'
        prompt.write_text(prompt.read_text() + '\nChanged candidate.\n')
        with self.assertRaisesRegex(ValueError, 'pinned instructions changed'):
            resolve(self.target, current=current)
        new = resolve(self.target, 'QA', current)['checkpoint']
        self.assertNotEqual(new, current)
        with self.assertRaisesRegex(ValueError, 'target repository changed'):
            resolve(ROOT, 'QA', current)
        with self.assertRaises(ValueError):
            resolve(ROOT, current={})

    def test_symlink_and_traversal_are_refused(self):
        self.factory_copy()
        path = self.target / 'agents/prompts/qa-engineer.md'
        path.unlink()
        path.symlink_to(ROOT / 'agents/prompts/qa-engineer.md')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            resolve(self.target, 'QA')
        for path in ('../private.md', '/private.md', 'agents//registry.yaml'):
            with self.assertRaises(ValueError):
                select_role.read_local(self.target, path)

    def test_application_default_aliases_and_owner_exclusion(self):
        install(self.target, ['project-manager', 'qa-engineer'])
        self.assertEqual(resolve(self.target)['role_id'], 'project-manager')
        self.assertEqual(resolve(self.target, 'QA')['role_id'], 'qa-engineer')
        for alias in ('CTO', 'ai-systems-architect', 'AI Architect', 'BA'):
            with self.assertRaises(ValueError):
                resolve(self.target, alias)
        registry = json.loads((self.target / '.factory/registry.json').read_text())
        self.assertNotIn('owner_roles', registry)
        self.assertFalse(any('ai-systems-architect' in str(p) for p in self.target.rglob('*')))
        with self.assertRaises(ValueError):
            build_pack(['ai-systems-architect'])

    def test_bootstrap_role_profiles_use_pinned_application_selection(self):
        managed = bootstrap(self.target / 'managed-app', 'managed-app')
        worker_only = bootstrap(self.target / 'worker-app', 'worker-app', profile='worker-only')
        selected = resolve(managed)
        self.assertEqual(selected['role_id'], 'project-manager')
        self.assertEqual(selected['checkpoint']['registry'], '.factory/registry.json')
        manifest = json.loads((managed / '.factory/manifest.json').read_text())
        self.assertEqual(selected['checkpoint']['instruction_sha256'],
                         {path: manifest['files'][path] for path in selected['instructions']})
        with self.assertRaisesRegex(ValueError, 'role unavailable'):
            resolve(worker_only)
        self.assertEqual(resolve(worker_only, 'QA')['role_id'], 'qa-engineer')
        for target in (managed, worker_only):
            with self.subTest(target=target.name), self.assertRaisesRegex(ValueError, 'role unavailable'):
                resolve(target, 'CTO')

    def test_existing_managed_pack_updates_without_new_files_or_role_bytes(self):
        roles = ['project-manager', 'qa-engineer']
        before = install(self.target, roles)
        registry_path = self.target / '.factory/registry.json'
        legacy = json.loads(registry_path.read_text())
        for field in ('schema_version', 'selection_version', 'registry_scope', 'default_role'):
            legacy.pop(field)
        legacy['factory_version'] = '1.0.0-pre.4'
        for role in legacy['roles']:
            role.pop('scope')
            role.pop('aliases')
        self.write_registry(legacy, application=True)
        old_files = {p: (self.target / p).read_bytes() for p in before['files']}
        after = install(self.target, roles)
        self.assertEqual(set(before['files']), set(after['files']))
        for path, data in old_files.items():
            if path != '.factory/registry.json':
                self.assertEqual((self.target / path).read_bytes(), data)
        self.assertEqual(resolve(self.target, 'QA')['role_id'], 'qa-engineer')

    def test_prior_pm_pack_keeps_its_pins_when_factory_pm_is_newer(self):
        older_source = self.factory_copy()
        pm = next(role for role in self.registry['roles'] if role['id'] == 'project-manager')
        pm['version'] = '1.2.0'
        (older_source / pm['prompt']).write_text(
            '# Project Manager fixture\n\nRole ID: `project-manager`\nVersion: `1.2.0`\n')
        (older_source / pm['skill']).write_text(
            '---\nname: factory-project-manager\nmetadata:\n'
            '  version: "1.2.0"\n  role_id: "project-manager"\n---\n\n'
            '[Contract](../../../agents/prompts/contract.md)\n'
            '[Prompt](../../../agents/prompts/project-manager.md)\n')
        self.write_registry(self.registry)

        app = self.target / 'installed-app'
        app.mkdir()
        manifest = install(app, ['project-manager'], source=older_source)
        installed = resolve(app)
        factory = resolve(ROOT)
        self.assertEqual(installed['role_version'], '1.2.0')
        self.assertNotEqual(factory['role_version'], installed['role_version'])
        self.assertEqual(resolve(app, current=installed['checkpoint']), installed)
        self.assertEqual(installed['checkpoint']['instruction_sha256'],
                         {path: manifest['files'][path] for path in installed['instructions']})
        self.assertEqual(json.loads((app / '.factory/manifest.json').read_text()), manifest)

    def test_application_without_pm_never_uses_factory_default(self):
        install(self.target, ['qa-engineer'])
        with self.assertRaises(ValueError):
            resolve(self.target)
        self.assertEqual(resolve(self.target, 'QA')['role_id'], 'qa-engineer')

    def test_legacy_pack_keeps_its_own_versions_and_names(self):
        install(self.target, ['qa-engineer'])
        registry = json.loads((self.target / '.factory/registry.json').read_text())
        for field in ('schema_version', 'selection_version', 'registry_scope', 'default_role'):
            registry.pop(field)
        registry['factory_version'] = '1.0.0-pre.4'
        role = registry['roles'][0]
        role.pop('scope')
        role.pop('aliases')
        old_version = role['version']
        role['version'] = '0.9.0'
        for field in ('prompt', 'skill'):
            path = self.target / role[field]
            path.write_text(path.read_text().replace(old_version, '0.9.0'))
        self.write_registry(registry, application=True)
        selected = resolve(self.target, 'QA Engineer')
        self.assertEqual(selected['role_version'], '0.9.0')
        self.assertEqual(selected['checkpoint']['factory_version'], '1.0.0-pre.4')
        with self.assertRaises(ValueError):
            resolve(self.target, 'QA')
        with self.assertRaises(ValueError):
            resolve(self.target)

    def test_application_hashes_and_manifest_are_required(self):
        install(self.target, ['qa-engineer'])
        prompt = self.target / '.factory/prompts/qa-engineer.md'
        prompt.write_text(prompt.read_text() + '\nLocal tampering.\n')
        with self.assertRaisesRegex(ValueError, 'pin mismatch'):
            resolve(self.target, 'QA')
        (self.target / '.factory/manifest.json').unlink()
        with self.assertRaises(ValueError):
            resolve(self.target, 'QA')

    def test_manifest_registry_version_and_owner_injection_are_rejected(self):
        install(self.target, ['qa-engineer'])
        path = self.target / '.factory/registry.json'
        original = path.read_text()
        for mutate in (lambda r: r.update(factory_version='9.0.0'),
                       lambda r: r.update(owner_roles=self.registry['owner_roles']),
                       lambda r: r.update(default_role='qa-engineer')):
            registry = json.loads(original)
            mutate(registry)
            path.write_text(json.dumps(registry))
            with self.assertRaises(ValueError):
                resolve(self.target, 'QA')

    def test_broken_application_marker_prevents_factory_fallback(self):
        self.factory_copy()
        (self.target / '.factory').mkdir()
        with self.assertRaises(ValueError):
            resolve(self.target)

    def test_cli_errors_do_not_echo_untrusted_data_or_paths(self):
        bad = self.target / 'checkpoint.json'
        bad.write_text('private diagnostic payload')
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/select_role.py'),
                                 '--current', str(bad)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(str(self.target), result.stdout + result.stderr)
        self.assertNotIn('private diagnostic payload', result.stdout + result.stderr)
        self.assertFalse(json.loads(result.stdout)['dispatch'])


if __name__ == '__main__':
    unittest.main()
