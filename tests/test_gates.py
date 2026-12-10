import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gates import evaluate


def ready_record():
    return {"schema_version": 1, "issue_id": "TEST-1", "objective": "Test a bounded change",
            "repository": "test/fixture", "test_plan": "unittest",
            "requirements_approval": "fixture: approved scope", "acceptance_criteria": ["valid input returns expected result"],
            "dependencies_clear": True, "architecture_ready": True,
            "blockers": [], "claim_conflict": False}


def completed_record():
    data = ready_record()
    head = "a" * 40
    data.update(head_sha=head, pr_url="https://example.test/pr/1", implementation_worker="developer",
                unresolved_findings=[], documentation_updated=True,
                tests={"passed": True, "head_sha": head, "evidence": "fixture: test report"},
                review={"passed": True, "head_sha": head, "evidence": "fixture: review", "worker": "reviewer"},
                qa={"passed": True, "head_sha": head, "evidence": "fixture: QA", "worker": "qa-worker", "criteria_checked": 1},
                merge_approval={"head_sha": head, "evidence": "fixture: owner approval"},
                merged=True, target_branch="main", merge_evidence="fixture: merge observed",
                linear_reconciled=True, linear_status="Done", linear_evidence="fixture: read-back")
    return data


class GateTests(unittest.TestCase):
    def test_ready_record_passes(self):
        self.assertEqual(evaluate(ready_record(), "ready"), [])

    def test_missing_readiness_data_fails_closed(self):
        for key in ready_record():
            with self.subTest(key=key):
                data = ready_record()
                del data[key]
                self.assertTrue(evaluate(data, "ready"))

    def test_false_or_string_approval_is_rejected(self):
        data = ready_record()
        data["dependencies_clear"] = "true"
        self.assertTrue(evaluate(data, "ready"))

    def test_blocker_and_claim_conflict_prevent_start(self):
        for key, value in [("blockers", ["missing dependency"]), ("claim_conflict", True)]:
            data = ready_record()
            data[key] = value
            self.assertTrue(evaluate(data, "ready"))

    def test_complete_attested_record_passes(self):
        self.assertEqual(evaluate(completed_record(), "done"), [])

    def test_failed_or_unrun_tests_block_merge_and_done(self):
        for value in (False, None, "true"):
            data = completed_record()
            data["tests"]["passed"] = value
            for gate in ("merge", "done"):
                self.assertTrue(evaluate(data, gate))

    def test_stale_evidence_invalidated_by_new_commit(self):
        data = completed_record()
        data["head_sha"] = "b" * 40
        errors = evaluate(data, "done")
        self.assertEqual(sum("stale commit" in e for e in errors), 3)
        self.assertTrue(any("merge_approval" in e for e in errors))

    def test_self_review_rejected(self):
        data = completed_record()
        data["review"]["worker"] = data["implementation_worker"]
        self.assertTrue(evaluate(data, "merge"))

    def test_partial_qa_and_unresolved_findings_rejected(self):
        data = completed_record()
        data["qa"]["criteria_checked"] = 0
        self.assertTrue(evaluate(data, "merge"))
        data = completed_record()
        data["unresolved_findings"] = ["bug"]
        self.assertTrue(evaluate(data, "merge"))

    def test_unmerged_or_unreconciled_cannot_be_done(self):
        for key, value in [("merged", False), ("linear_reconciled", False), ("linear_status", "In Progress"), ("target_branch", "release"), ("merge_approval", {})]:
            data = completed_record()
            data[key] = value
            self.assertTrue(evaluate(data, "done"))

    def test_malformed_records_return_errors(self):
        for value in ([], None, {}, {"acceptance_criteria": 42}):
            self.assertTrue(evaluate(value, "done"))

    def test_boolean_cannot_impersonate_schema_or_qa_count(self):
        data = completed_record()
        data["schema_version"] = True
        self.assertTrue(evaluate(data, "done"))
        data = completed_record()
        data["qa"]["criteria_checked"] = True
        self.assertTrue(evaluate(data, "merge"))

    def test_cli_failure_has_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "evidence.json"
            path.write_text(json.dumps({}))
            result = subprocess.run([sys.executable, "scripts/gates.py", "done", str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertFalse(json.loads(result.stdout)["passed"])


class QaIndependenceTests(unittest.TestCase):
    def test_missing_empty_and_implementer_qa_are_rejected(self):
        for worker in (None, "", "developer", " developer "):
            record = completed_record()
            if worker is None:
                record["qa"].pop("worker")
            else:
                record["qa"]["worker"] = worker
            for gate in ("merge", "done"):
                self.assertIn("qa: independent worker required", evaluate(record, gate))
