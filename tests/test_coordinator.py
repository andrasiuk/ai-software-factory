from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from coordinate import propose
from test_gates import approved_scope, archived_record, completed_record, description, scope_context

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
