from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from coordinate import propose
from install_skills import install
import select_role
from test_gates import (
    RUN, approved_scope, archived_record, completed_record, description, pr_observation, scope_context,
)

NOW = datetime(2026, 12, 10, 10, tzinfo=timezone.utc)


def snapshot(state='Ready for Development'):
    record = completed_record()
    return {'issue_id': 'TEST-1', 'observed_at': NOW.isoformat(), 'issue_url': 'https://example.test/TEST-1',
            'issue_revision': 'fixture-revision-1', 'repository': record['repository'],
            'worker': 'test-worker', 'session': 'test-session', 'active_claim': None, 'state': state,
            'dependencies_clear': True, 'branch': 'codex/test-1',
            'head_sha': record['head_sha'], 'implementation_role': 'backend-developer',
            'evidence': record, 'scope_context': scope_context()}


class CoordinatorTests(unittest.TestCase):
    def test_ready_packet_selects_canonical_role_without_dispatch(self):
        result = propose(snapshot(), NOW)
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['role'], 'backend-developer')
        self.assertFalse(result['dispatch'])
        self.assertFalse(result['remote_write'])
        self.assertEqual(result['source']['issue_revision'], 'fixture-revision-1')

    def test_stale_future_or_naive_observation_stops_handoff(self):
        for date in ['2026-12-10T09:54:59Z', '2026-12-10T10:00:01Z', '2026-12-10T10:00:00', None]:
            data = snapshot(); data['observed_at'] = date
            self.assertTrue(propose(data, NOW)['errors'])

    def test_conflict_dependency_missing_readiness_and_wrong_repo_stop_work(self):
        for key, value in [('active_claim','other-worker'), ('dependencies_clear',False), ('branch','main'), ('implementation_role','prompt-engineer'), ('implementation_role','ai-systems-architect'), ('repository','other/repo'), ('issue_id','TEST-2')]:
            data = snapshot(); data[key] = value
            self.assertTrue(propose(data, NOW)['errors'])
        data = snapshot(); data['evidence'].pop('requirements_approval')
        self.assertTrue(propose(data, NOW)['errors'])

    def test_review_and_qa_cannot_be_performed_by_implementer(self):
        for state in ['Code Review', 'QA Testing']:
            data = snapshot(state); data['worker'] = 'developer'
            self.assertTrue(propose(data, NOW)['errors'])
            data['worker'] = 'independent-worker'
            self.assertEqual(propose(data, NOW)['errors'], [])

    def test_failed_tests_stale_review_and_changed_head_stop_progression(self):
        data = snapshot('Code Review'); data['evidence']['tests']['passed'] = False
        self.assertTrue(propose(data, NOW)['errors'])
        data = snapshot('QA Testing'); data['evidence']['review']['head_sha'] = 'b'*40
        self.assertTrue(propose(data, NOW)['errors'])
        data = snapshot('Ready to Merge'); data['head_sha'] = 'b'*40
        self.assertTrue(propose(data, NOW)['errors'])

    def test_quality_stages_reject_malformed_or_equivalent_worker_ids(self):
        for state in ['Code Review', 'QA Testing']:
            for worker in [' developer ', '', ' ', 7, ['developer']]:
                data = snapshot(state); data['worker'] = worker
                self.assertTrue(propose(data, NOW)['errors'])
            for implementer in ['', ' ', True, ['developer']]:
                data = snapshot(state); data['evidence']['implementation_worker'] = implementer
                self.assertTrue(propose(data, NOW)['errors'])
        for worker in [' developer ', '', ' ', 7, ['reviewer']]:
            data = snapshot('QA Testing'); data['evidence']['review']['worker'] = worker
            self.assertTrue(propose(data, NOW)['errors'])

    def test_quality_stages_reject_nontext_or_blank_evidence_references(self):
        for state, kinds in [('Code Review', ['tests']), ('QA Testing', ['tests', 'review'])]:
            for kind in kinds:
                for reference in ['', ' ', True, 7, ['report']]:
                    data = snapshot(state); data['evidence'][kind]['evidence'] = reference
                    self.assertTrue(propose(data, NOW)['errors'])

    def test_merge_requests_owner_decision_and_done_requires_actual_merge(self):
        data = snapshot('Ready to Merge'); data['evidence']['merge_approval'] = {}
        self.assertEqual(propose(data, NOW)['action'], 'owner_merge_decision')
        data['state'] = 'Done'
        self.assertTrue(propose(data, NOW)['errors'])
        data = snapshot('Done'); data['evidence']['merged'] = False
        self.assertTrue(propose(data, NOW)['errors'])
        self.assertEqual(propose(snapshot('Done'), NOW)['action'], 'verify_completion')

    def test_malformed_and_unknown_state_fail_closed(self):
        for data in [None, [], {}, {'state': []}, {'state': 'In Review'}]:
            self.assertTrue(propose(data, NOW)['errors'])

    def test_analysis_and_blocked_do_not_start_implementation(self):
        for state, role in [('Analysis','business-analyst'), ('Blocked','project-manager')]:
            data = snapshot(state); data['dependencies_clear'] = False
            result = propose(data, NOW)
            self.assertEqual(result['role'], role)
            self.assertEqual(result['errors'], [])
            self.assertFalse(result['dispatch'])

    def test_quality_routing_requires_separate_session_from_implementation_and_review(self):
        for state, session in [('Code Review', 'implementation-session'), ('QA Testing', ' review-session ')]:
            with self.subTest(state=state):
                data = snapshot(state)
                data['session'] = session
                self.assertIn('independent worker and session required for review or QA',
                              propose(data, NOW)['errors'])

    def test_scope_change_blocks_merge_and_done_and_v1_does_not_route_engineering(self):
        for state in ('Ready to Merge', 'Done'):
            with self.subTest(state=state):
                data = snapshot(state)
                scope = approved_scope()
                scope['criteria'][0]['text'] = 'A different result is required'
                data['scope_context']['scope_description'] = description(scope)
                result = propose(data, NOW)
                self.assertEqual(result['action'], 'refresh_or_resolve')
                self.assertEqual(result['code'], 'scope_changed')
                self.assertEqual(result['scope_changes']['modified_criterion_ids'], ['AC-1'])
                self.assertFalse(result['dispatch'])
                self.assertFalse(result['remote_write'])
                data['evidence'] = archived_record()
                self.assertIn('schema_version must be 2', propose(data, NOW)['errors'][0])

    def test_gate_requires_independently_observed_scope_and_head(self):
        data = snapshot()
        data['evidence']['scope_context'] = data.pop('scope_context')
        self.assertIn('scope_context: verified operator context required', propose(data, NOW)['errors'])
        data = snapshot()
        data['scope_context']['head_sha'] = 'b' * 40
        self.assertIn('verified head differs from current checkout', propose(data, NOW)['errors'])

    def test_cli_changes_report_names_the_criterion(self):
        data = snapshot('Ready to Merge')
        data['observed_at'] = datetime.now(timezone.utc).isoformat()
        scope = approved_scope()
        scope['criteria'][0]['text'] = 'A different result is required'
        data['scope_context']['scope_description'] = description(scope)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'snapshot.json'
            path.write_text(json.dumps(data))
            result = subprocess.run([sys.executable, 'scripts/coordinate.py', str(path), '--format', 'text'],
                                    capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('action: refresh_or_resolve', result.stdout)
        self.assertIn('modified_criterion_ids: ["AC-1"]', result.stdout)

    def test_engineering_source_is_bound_to_the_verified_task_reference(self):
        for state in ('Ready for Development', 'Code Review', 'QA Testing', 'Ready to Merge', 'Done'):
            with self.subTest(state=state):
                data = snapshot(state)
                reference = data['scope_context']['task_reference']
                result = propose(data, NOW)
                self.assertEqual(result['errors'], [])
                for field, value in reference.items():
                    self.assertEqual(result['source'][field], value)
                self.assertEqual(result['source']['target'], data['scope_context']['verified_target'])
                for field, value in {
                    'repository': 'other/fixture', 'issue_id': 'TEST-2',
                    'issue_url': 'https://example.test/TEST-2', 'issue_revision': 'other-revision',
                }.items():
                    with self.subTest(field=field):
                        candidate = {**data, field: value}
                        if field in ('repository', 'issue_id'):
                            candidate['evidence'] = {**data['evidence'], field: value}
                        result = propose(candidate, NOW)
                        self.assertEqual(result['action'], 'refresh_or_resolve')
                        self.assertNotIn('source', result)
                        self.assertIn(f'{field}: snapshot differs from the verified task reference', result['errors'])

    def test_cli_rejects_duplicate_nested_snapshot_fields(self):
        data = snapshot('Ready to Merge')
        data['observed_at'] = datetime.now(timezone.utc).isoformat()
        original = json.dumps(data)
        repeated = original.replace('"worker": "reviewer"', '"worker": "fixture", "worker": "reviewer"', 1)
        self.assertNotEqual(repeated, original)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'snapshot.json'
            path.write_text(repeated)
            command = [sys.executable, 'scripts/coordinate.py', str(path)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            failure = json.loads(result.stdout)
            self.assertEqual(failure['errors'], ['Duplicate JSON field in evidence input'])
            self.assertNotIn('source', failure)
            self.assertFalse(failure['dispatch'])
            self.assertFalse(failure['remote_write'])
            path.write_text(original)
            result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)['action'], 'owner_merge_decision')


class ApplicationCoordinatorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.temp = Path(temporary.name)
        self.app, self.data = self.application('primary', ['backend-developer', 'code-reviewer', 'qa-engineer'])

    def git(self, app, *args):
        return subprocess.run(['git', *args], cwd=app, text=True, check=True, capture_output=True).stdout.strip()

    def application(self, name, roles, project_number=3):
        app = self.temp / name
        app.mkdir()
        repository = f'example-org/synthetic-{name}'
        origin = f'https://github.com/{repository}.git'
        self.git(app, 'init', '--quiet', '--initial-branch=main')
        self.git(app, 'remote', 'add', 'origin', origin)
        self.git(app, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test',
                 'commit', '--quiet', '--allow-empty', '-m', 'Synthetic checkout')
        install(app, roles)
        (app / '.factory/project.json').write_text('{"display_name": "Shared Fixture Project"}')
        data = snapshot()
        self.git(app, 'switch', '--quiet', '-c', data['branch'])
        head = self.git(app, 'rev-parse', 'HEAD')
        data.update(head_sha=head, repository=repository, issue_url='https://linear.app/fixture/issue/TEST-1/fixture')
        reference = {field: data[field] for field in ('repository', 'issue_id', 'issue_url', 'issue_revision')}
        context = data['scope_context']
        stable = context['verified_target']
        stable['linear_project_id'] = f'00000000-0000-4000-8000-{project_number:012d}'
        membership = {key: value for key, value in stable.items() if key not in ('base_ref', 'repo_id')}
        context.update(head_sha=head, task_reference=reference, pr_evidence=pr_observation(head))
        context['trusted_approval']['target'] = deepcopy(stable)
        record = data['evidence']
        record.update(repository=repository, head_sha=head, target=deepcopy(stable),
                      pr_url=f'https://github.com/{repository}/pull/1')
        record['tests']['evidence'] = f'https://github.com/{repository}/actions/runs/{RUN}'
        for kind in ('tests', 'review', 'qa', 'merge_approval'):
            record[kind]['head_sha'] = head
        for kind in ('review', 'qa'):
            record[kind]['target'] = deepcopy(stable)
        data['application_binding'] = {
            'approved': {
                'checkout_id': select_role.checkout_id(app),
                'origin': origin,
                'target': deepcopy(stable),
                'manifest_sha256': select_role.digest((app / '.factory/manifest.json').read_bytes()),
            },
            'observed': {'target': deepcopy(stable), 'issue_membership': membership, 'task_reference': deepcopy(reference)},
        }
        return app, data

    def cli(self, *args, cwd=ROOT, status=0):
        cli = subprocess.run([sys.executable, str(ROOT / 'scripts/coordinate.py'), *map(str, args)],
                             cwd=cwd, capture_output=True, text=True)
        self.assertEqual(cli.returncode, status, cli.stdout + cli.stderr)
        result = json.loads(cli.stdout)
        self.assertFalse(result['dispatch'])
        self.assertFalse(result['remote_write'])
        self.assertNotIn(str(self.temp), cli.stdout)
        return result

    def file(self, data):
        path = self.temp / 'private-snapshot.json'
        data = deepcopy(data)
        data['observed_at'] = datetime.now(timezone.utc).isoformat()
        path.write_text(json.dumps(data))
        return path

    def refused(self, data, message, app=None):
        result = propose(data, NOW, target=self.app if app is None else app)
        self.assertEqual(result['action'], 'refresh_or_resolve')
        self.assertFalse(result['dispatch'])
        self.assertFalse(result['remote_write'])
        self.assertIsNone(result['role'])
        self.assertNotIn('source', result)
        self.assertTrue(any(message in error for error in result['errors']), result)
        return result

    def test_application_cli_has_parity_from_factory_and_application(self):
        path = self.file(self.data)
        relative = f'../{ROOT.name}/{os.path.relpath(self.app, ROOT)}'
        central = self.cli('--target', relative, path)
        local = self.cli('--target', '.', path, cwd=self.app)
        self.assertEqual(central, local)
        self.assertEqual(local['target_mode'], 'application')
        self.assertEqual(local['role'], 'backend-developer')
        self.assertEqual(local['prompt'], '.factory/prompts/backend-developer.md')
        self.assertEqual(local['instruction_sha256'][local['prompt']],
                         select_role.digest((self.app / local['prompt']).read_bytes()))
        self.assertEqual(local['source']['issue_id'], 'TEST-1')
        self.assertEqual(local['source']['target']['issue_id'], self.data['scope_context']['verified_target']['issue_id'])
        self.assertEqual(local['source']['head_sha'], self.git(self.app, 'rev-parse', 'HEAD'))
        self.assertNotIn('application_binding', local)
        self.assertNotIn('checkout_id', local)
        self.assertNotIn('manifest_sha256', local)

    def test_application_developer_cli_requires_the_checked_out_task_branch(self):
        state_actions = {
            'Ready for Development': 'prepare_implementation_handoff',
            'In Progress': 'resume_implementation',
            'Changes Requested': 'address_findings',
        }
        task_branch = self.data['branch']
        head = self.data['head_sha']
        self.git(self.app, 'branch', 'codex/other-task', head)
        for state, action in state_actions.items():
            path = self.file({**self.data, 'state': state})
            for other in ('main', 'codex/other-task', '--detach'):
                with self.subTest(state=state, checkout=other):
                    target = (other, head) if other == '--detach' else (other,)
                    self.git(self.app, 'switch', '--quiet', *target)
                    self.assertEqual(self.git(self.app, 'rev-parse', 'HEAD'), head)
                    result = self.cli('--target', '.', path, cwd=self.app, status=1)
                    self.assertEqual(result['action'], 'refresh_or_resolve')
                    self.assertIsNone(result['role'])
                    self.assertNotIn('source', result)
                    self.assertIn('application checkout must be on the verified task branch', result['errors'])
            self.git(self.app, 'switch', '--quiet', task_branch)
            result = self.cli('--target', '.', path, cwd=self.app)
            self.assertEqual(result['action'], action)
            self.assertEqual(result['source']['branch'], task_branch)
            self.assertEqual(result['source']['head_sha'], head)

    def test_application_review_and_qa_cli_accept_detached_verified_head(self):
        head = self.data['head_sha']
        self.git(self.app, 'switch', '--quiet', '--detach', head)
        for state, action in [('Code Review', 'independent_review'), ('QA Testing', 'independent_acceptance')]:
            with self.subTest(state=state):
                path = self.file({**self.data, 'state': state})
                result = self.cli('--target', '.', path, cwd=self.app)
                self.assertEqual(result['action'], action)
                self.assertEqual(result['source']['head_sha'], head)

    def test_factory_mode_and_application_pack_do_not_share_roles(self):
        worker_app, worker_data = self.application('workers', ['qa-engineer'])
        central = self.cli('--factory', self.file(snapshot()), cwd=worker_app)
        self.assertEqual(central['role'], 'backend-developer')
        self.assertEqual(central['prompt'], 'agents/prompts/backend-developer.md')
        self.assertIn(central['prompt'], central['instruction_sha256'])
        self.refused(worker_data, 'role is unavailable in the application pack', app=worker_app)
        self.assertIsNone(self.cli(self.file(worker_data), status=1)['role'])
        for relative, error in (
            ('.factory/manifest.json', 'manifest differs from the approved pin'),
            ('.factory/registry.json', 'operational roles required'),
            ('.factory/prompts/backend-developer.md', 'instruction pin mismatch'),
        ):
            with self.subTest(path=relative):
                path = self.app / relative
                original = path.read_bytes()
                try:
                    path.write_bytes(b'{}')
                    self.refused(self.data, error)
                finally:
                    path.write_bytes(original)

    def test_inspection_requires_explicit_mode_and_has_no_task_outcome(self):
        data = deepcopy(self.data)
        data.pop('application_binding')
        self.refused(data, 'use --inspect-role for local inspection')
        inspection = self.cli('--target', self.app, '--inspect-role', 'Backend Developer')
        self.assertEqual(inspection['action'], 'inspect_application')
        self.assertEqual(inspection['role'], 'backend-developer')
        self.assertNotIn('source', inspection)
        self.assertIn('independently observed', inspection['next_step'])
        self.assertIsNone(self.cli('--target', self.app, '--inspect-role', 'project-manager', status=1)['role'])
        self.assertIsNone(self.cli('--inspect-role', 'backend-developer', status=1)['role'])
        self.assertIsNone(self.cli('--target', self.app, '--inspect-role', 'backend-developer',
                                   self.file(self.data), status=1)['role'])

    def test_app_without_pm_points_to_external_coordinator_and_can_request_owner_decision(self):
        data = deepcopy(self.data)
        data['state'] = 'Blocked'
        result = propose(data, NOW, target=self.app)
        self.assertEqual(result['action'], 'contact_external_coordinator')
        self.assertIsNone(result['role'])
        self.assertEqual(result['errors'], [])
        self.assertFalse(result['dispatch'])
        self.assertFalse(result['remote_write'])
        data['state'] = 'Ready to Merge'
        result = propose(data, NOW, target=self.app)
        self.assertEqual(result['action'], 'owner_merge_decision')
        self.assertIsNone(result['role'])
        self.assertFalse(result['dispatch'])
        self.assertFalse(result['remote_write'])
        data['application_binding']['approved']['manifest_sha256'] = 'd' * 64
        self.refused(data, 'manifest differs from the approved pin')

    def test_foreign_membership_and_other_stable_ids_refuse_before_assessment(self):
        other_app, other = self.application('secondary', ['backend-developer'], project_number=8)
        self.assertEqual((self.app / '.factory/project.json').read_text(),
                         (other_app / '.factory/project.json').read_text())
        self.assertEqual(propose(other, NOW, target=other_app)['errors'], [])
        with patch('coordinate.assess') as assess:
            data = deepcopy(self.data)
            data['scope_context']['verified_target'] = other['scope_context']['verified_target']
            self.refused(data, 'scope_context.verified_target differs')
            data['application_binding']['observed']['target'] = other['scope_context']['verified_target']
            self.refused(data, 'target differs from the approved binding')
            data = deepcopy(self.data)
            data['application_binding']['observed']['issue_membership']['issue_id'] = (
                '00000000-0000-4000-8000-000000000099')
            self.refused(data, 'issue membership differs')
            data = deepcopy(self.data)
            for record in (data['application_binding']['observed']['target'], data['scope_context']['verified_target']):
                record['repo_id'] += 1
            self.refused(data, 'target differs from the approved binding')
            self.refused(self.data, 'checkout differs from the approved checkout', app=other_app)
            assess.assert_not_called()
        self.git(self.app, 'remote', 'set-url', '--push', 'origin', 'git@github.com:example-org/synthetic-other.git')
        self.refused(self.data, 'Git origin differs')

    def test_target_path_refuses_symlink_root_parent_and_git_metadata(self):
        link = self.temp / 'alias'
        link.symlink_to(self.app, target_is_directory=True)
        self.refused(self.data, 'symlink in application checkout path', app=link)
        self.refused(self.data, 'symlink in application checkout path', app=link / '..' / self.app.name)
        self.assertIsNone(self.cli('--target', link, '--inspect-role', 'backend-developer', status=1)['role'])
        git_metadata = self.app / '.git'
        renamed = git_metadata.rename(self.temp / 'other-metadata')
        git_metadata.symlink_to(renamed, target_is_directory=True)
        self.refused(self.data, 'symlink in application Git metadata')

    def test_application_keeps_exact_f03_task_head_scope_and_independence_checks(self):
        with patch('coordinate.assess') as assess:
            data = deepcopy(self.data)
            data['scope_context']['task_reference']['issue_revision'] = 'other-revision'
            self.refused(data, 'scope_context.task_reference differs')
            data = deepcopy(self.data)
            data['head_sha'] = data['scope_context']['head_sha'] = 'b' * 40
            self.refused(data, 'checkout head differs')
            assess.assert_not_called()
        data = deepcopy(self.data)
        data['state'] = 'Code Review'
        data['session'] = 'implementation-session'
        self.refused(data, 'independent worker and session')
        data['session'] = 'test-session'
        self.assertEqual(propose(data, NOW, target=self.app)['action'], 'independent_review')
        data['state'] = 'QA Testing'
        data['session'] = ' review-session '
        self.refused(data, 'independent worker and session')
        data['session'] = 'test-session'
        self.assertEqual(propose(data, NOW, target=self.app)['action'], 'independent_acceptance')
        data['state'] = 'Ready to Merge'
        data['evidence']['qa']['criteria'][1]['reason'] = str(self.temp / 'private-work-log')
        result = propose(data, NOW, target=self.app)
        self.assertEqual(result['action'], 'owner_merge_decision')
        self.assertEqual(result['qa']['criteria'][1], {'id': 'AC-2', 'status': 'not_run'})
        self.assertNotIn('private-work-log', json.dumps(result))
        scope = approved_scope()
        scope['criteria'][0]['text'] = 'A different result is required'
        data['scope_context']['scope_description'] = description(scope)
        result = self.refused(data, 'scope_changed')
        self.assertEqual(result['scope_changes']['modified_criterion_ids'], ['AC-1'])

    def test_pre4_application_role_remains_pinned_after_a_central_registry_change(self):
        registry_path = self.app / '.factory/registry.json'
        registry = json.loads(registry_path.read_text())
        for key in ('schema_version', 'selection_version', 'registry_scope', 'default_role'):
            registry.pop(key)
        registry['factory_version'] = '1.0.0-pre.4'
        for role in registry['roles']:
            role.pop('scope')
            role.pop('aliases')
            if role['id'] == 'backend-developer':
                for kind in ('prompt', 'skill'):
                    path = self.app / role[kind]
                    path.write_text(path.read_text().replace(role['version'], '1.1.0'))
                role['version'] = '1.1.0'
        registry_path.write_text(json.dumps(registry))
        manifest_path = self.app / '.factory/manifest.json'
        manifest = json.loads(manifest_path.read_text())
        manifest['factory_version'] = registry['factory_version']
        manifest['files'] = {name: select_role.digest((self.app / name).read_bytes()) for name in manifest['files']}
        manifest_path.write_text(json.dumps(manifest))
        self.data['application_binding']['approved']['manifest_sha256'] = select_role.digest(manifest_path.read_bytes())
        before = propose(self.data, NOW, target=self.app)
        unaffected_read = select_role.read_local

        def changed_central_registry(root, relative):
            if relative == 'agents/registry.yaml':
                return b'{}'
            return unaffected_read(root, relative)

        with patch.object(select_role, 'read_local', side_effect=changed_central_registry):
            self.assertTrue(propose(snapshot(), NOW)['errors'])
            self.assertEqual(before, propose(self.data, NOW, target=self.app))
        self.assertEqual(before['role'], 'backend-developer')
        self.assertEqual(before['role_version'], '1.1.0')
        self.assertEqual(before['factory_version'], '1.0.0-pre.4')
        self.assertFalse(before['dispatch'])
        self.assertFalse(before['remote_write'])
