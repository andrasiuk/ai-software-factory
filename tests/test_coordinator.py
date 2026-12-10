from datetime import datetime, timezone
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from coordinate import propose
from test_gates import completed_record

NOW = datetime(2026, 12, 10, 10, tzinfo=timezone.utc)


def snapshot(state='Ready for Development'):
    record = completed_record()
    return {'issue_id': 'TEST-1', 'observed_at': NOW.isoformat(), 'issue_url': 'https://example.test/TEST-1',
            'issue_revision': 'fixture-revision-1', 'repository': record['repository'],
            'worker': 'test-worker', 'active_claim': None, 'state': state,
            'dependencies_clear': True, 'branch': 'codex/test-1',
            'head_sha': record['head_sha'], 'implementation_role': 'backend-developer',
            'evidence': record}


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
