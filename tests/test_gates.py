import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gates import assess, evaluate, inspect_history
from scope import SCOPE_FENCE, scope_digest


HEAD = "a" * 40


BASE = "b" * 40
CHECKOUT = "c" * 40
MERGE = "d" * 40
RUN = 841500
ATTEMPT = 2
JOB = 841501
REPO_ID = 75001


def pr_observation(head=HEAD, base=BASE, repo_id=REPO_ID):
    steps = [
        {"name": name, "number": number, "status": "completed", "conclusion": "success"}
        for number, name in enumerate(
            ("Require approved CI execution", "Checkout reviewed revision", "Validate offline"), start=2
        )
    ]
    workflow = ".github/workflows/validate.yml"
    pr_number = 1
    return {
        "linked_pr_number": pr_number, "current_base_sha": base,
        "pr": {"number": pr_number, "base_repository_id": repo_id, "head_repository_id": repo_id,
               "base_ref": "main", "head_sha": head, "base_sha": base, "test_merge_sha": CHECKOUT, "state": "open"},
        "workflow": {"repository_id": repo_id, "id": 384, "path": workflow, "source_verified": True},
        "run": {"id": RUN, "latest_applicable_id": RUN, "attempt": ATTEMPT, "latest_attempt": ATTEMPT,
                "repository_id": repo_id, "head_repository_id": repo_id, "workflow_id": 384, "path": workflow,
                "head_sha": head, "event": "pull_request", "status": "completed", "conclusion": "success",
                "pull_request_numbers": []},
        "attempt": {"run_id": RUN, "number": ATTEMPT,
                    "job": {"id": JOB, "run_id": RUN, "name": "validate", "status": "completed",
                            "conclusion": "success", "steps": steps}},
        "checkout": {"repository_id": repo_id, "sha": CHECKOUT, "parents": [base, head]},
        "capture": {"job_id": JOB, "step_number": 4,
                    "record": {"event": "pull_request", "repository_id": repo_id, "pr_number": pr_number,
                               "head_repository_id": repo_id, "base_repository_id": repo_id,
                               "run_id": RUN, "run_attempt": ATTEMPT, "head_sha": head, "base_sha": base,
                               "checkout_sha": CHECKOUT, "tests_executed": 82}},
        "versions": {"main_sha": base, "actual_merge_sha": MERGE,
                     "installed_pack": {"version": "1.0.0-pre.5", "sha256": "e" * 64}},
    }


def approved_scope():
    return {
        "objective": "Test a bounded change",
        "in_scope": ["Read the selected data"],
        "out_of_scope": [],
        "criteria": [
            {"id": "AC-1", "text": "The selected data is readable", "required": True},
            {"id": "AC-2", "text": "An optional export is readable", "required": False},
        ],
        "decisions": ["ADR-01@v1"],
    }


def description(scope):
    return f"```{SCOPE_FENCE}\n{json.dumps(scope)}\n```\n"


def scope_context():
    target = {
        "repo_id": 75001,
        "linear_workspace_id": "00000000-0000-4000-8000-000000000001",
        "linear_team_id": "00000000-0000-4000-8000-000000000002",
        "linear_project_id": "00000000-0000-4000-8000-000000000003",
        "issue_id": "00000000-0000-4000-8000-000000000004",
        "base_ref": "main",
    }
    return {
        "verified_target": target,
        "task_reference": {
            "repository": "test/fixture",
            "issue_id": "TEST-1",
            "issue_url": "https://example.test/TEST-1",
            "issue_revision": "fixture-revision-1",
        },
        "head_sha": HEAD,
        "pr_evidence": pr_observation(),
        "scope_description": description(approved_scope()),
        "trusted_approval": {
            "target": copy.deepcopy(target),
            "scope_digest": scope_digest(approved_scope()),
            "approved_at": "2026-01-02T03:04:05Z",
            "evidence_ref": "fixture: approved scope",
            "revoked": False,
        },
    }


def ready_record():
    scope = approved_scope()
    return {"schema_version": 2, "issue_id": "TEST-1", "objective": scope["objective"],
            "repository": "test/fixture", "test_plan": "unittest",
            "requirements_approval": "fixture: approved scope", "approved_scope": scope,
            "target": scope_context()["verified_target"], "scope_digest": scope_digest(scope),
            "head_sha": HEAD, "dependencies_clear": True, "architecture_ready": True,
            "blockers": [], "claim_conflict": False}


def completed_record():
    record = ready_record()
    binding = {"target": record["target"], "scope_digest": record["scope_digest"]}
    record.update(pr_url="https://github.com/test/fixture/pull/1", implementation_worker="developer",
                  implementation_session="implementation-session",
                  unresolved_findings=[], documentation_updated=True,
                  tests={"passed": True, "head_sha": HEAD, "evidence": f"https://github.com/test/fixture/actions/runs/{RUN}"},
                  review={"passed": True, "head_sha": HEAD, "evidence": "fixture: review",
                          "worker": "reviewer", "session": "review-session", **copy.deepcopy(binding)},
                  qa={"passed": True, "head_sha": HEAD, "evidence": "fixture: QA",
                      "worker": "qa-worker", "session": "qa-session", **copy.deepcopy(binding),
                      "criteria": [{"id": "AC-1", "status": "pass", "evidence": "fixture: result one"},
                                   {"id": "AC-2", "status": "not_run", "reason": "Export was outside the run"}]},
                  merge_approval={"head_sha": HEAD, "evidence": "fixture: owner approval"},
                  merged=True, target_branch="main", merge_evidence="fixture: merge observed",
                  linear_reconciled=True, linear_status="Done", linear_evidence="fixture: read-back")
    return record


def archived_record():
    return {"schema_version": 1, "issue_id": "TEST-1",
            "acceptance_criteria": ["A result was historically accepted"],
            "qa": {"criteria_checked": 1, "passed": True}, "merged": True}


class GateTests(unittest.TestCase):
    def test_ready_record_passes(self):
        self.assertEqual(evaluate(ready_record(), "ready", scope_context()), [])

    def test_missing_readiness_data_fails_closed(self):
        for key in ready_record():
            with self.subTest(key=key):
                data = ready_record()
                del data[key]
                self.assertTrue(evaluate(data, "ready", scope_context()))

    def test_context_is_required_and_cannot_be_taken_from_the_record(self):
        record = ready_record()
        record["scope_context"] = scope_context()
        self.assertTrue(evaluate(record, "ready"))
        for key in scope_context().keys() - {"pr_evidence"}:
            with self.subTest(key=key):
                context = scope_context()
                del context[key]
                self.assertTrue(evaluate(record, "ready", context))

    def test_blocker_and_claim_conflict_prevent_start(self):
        for key, value in [("dependencies_clear", "true"), ("blockers", ["missing dependency"]), ("claim_conflict", True)]:
            data = ready_record()
            data[key] = value
            self.assertTrue(evaluate(data, "ready", scope_context()))

    def test_complete_attested_record_passes_each_gate(self):
        for gate in ("ready", "review", "qa", "merge", "done"):
            with self.subTest(gate=gate):
                self.assertEqual(evaluate(completed_record(), gate, scope_context()), [])

    def test_failed_or_unrun_tests_block_quality_and_completion(self):
        for value in (False, None, "true"):
            data = completed_record()
            data["tests"]["passed"] = value
            for gate in ("review", "qa", "merge", "done"):
                self.assertTrue(evaluate(data, gate, scope_context()))

    def test_stale_evidence_invalidated_by_new_commit(self):
        data = completed_record()
        context = scope_context()
        data["head_sha"] = context["head_sha"] = "b" * 40
        errors = evaluate(data, "done", context)
        self.assertEqual(sum("stale commit" in e for e in errors), 3)
        self.assertTrue(any("merge_approval" in e for e in errors))
        self.assertTrue(any("review: stale" in e for e in evaluate(data, "qa", context)))

    def test_changed_criterion_with_same_head_and_count_blocks_new_decisions(self):
        data = completed_record()
        context = scope_context()
        modified = approved_scope()
        modified["criteria"][0]["text"] = "A different result is required"
        modified["in_scope"].append("Read a second data source")
        context["scope_description"] = description(modified)
        for gate in ("ready", "review", "qa", "merge", "done"):
            with self.subTest(gate=gate):
                result = assess(data, gate, context)
                self.assertEqual(result["code"], "scope_changed")
                self.assertEqual(result["scope_changes"]["modified_criterion_ids"], ["AC-1"])
                self.assertEqual(result["scope_changes"]["changed_fields"], ["in_scope"])
                self.assertTrue(result["errors"])

    def test_target_scope_and_approval_evidence_must_match(self):
        for component, field, value in (
            ("target", "repo_id", 2), ("scope_digest", "schema_version", True),
            ("review", "target", None), ("review", "scope_digest", None),
            ("qa", "target", None), ("qa", "scope_digest", None),
        ):
            with self.subTest(component=component, field=field):
                record = completed_record()
                record[component][field] = value
                self.assertTrue(evaluate(record, "merge", scope_context()))
        context = scope_context()
        context["trusted_approval"]["target"]["issue_id"] = "00000000-0000-4000-8000-000000000005"
        self.assertTrue(evaluate(completed_record(), "merge", context))
        record = completed_record()
        record["approved_scope"]["criteria"][0]["text"] = "Unavailable approved requirement"
        result = assess(record, "merge", scope_context())
        self.assertTrue(result["errors"])
        self.assertNotIn("scope_changes", result)
        record = completed_record()
        record["requirements_approval"] = "fixture: another reference"
        self.assertTrue(evaluate(record, "merge", scope_context()))

    def test_worker_and_session_collisions_are_rejected(self):
        for kind, field, value in (
            ("review", "worker", " developer "), ("review", "session", "implementation-session"),
            ("qa", "worker", " reviewer "), ("qa", "session", " review-session "),
            ("qa", "worker", None), ("qa", "worker", []), ("qa", "session", " "),
        ):
            with self.subTest(kind=kind, field=field, value=value):
                data = completed_record()
                data[kind][field] = value
                self.assertIn(f"{kind}: independent worker and session required", evaluate(data, "merge", scope_context()))

    def test_invalid_missing_or_duplicate_criterion_results_are_rejected(self):
        rows = completed_record()["qa"]["criteria"]
        cases = (
            rows[:1], rows + [{"id": "AC-unknown", "status": "pass", "evidence": "fixture"}],
            rows + [rows[0]], [{**rows[0], "status": "fail"}, rows[1]],
            [{**rows[0], "status": "not_run", "reason": "Excluded"}, rows[1]],
            [{**rows[0], "status": []}, rows[1]], [{**rows[0], "evidence": "  "}, rows[1]],
            [rows[0], {**rows[1], "reason": " "}],
        )
        for criteria in cases:
            with self.subTest(criteria=criteria):
                data = completed_record()
                data["qa"].update(criteria=criteria, criteria_checked=2)
                self.assertTrue(evaluate(data, "merge", scope_context()))

    def test_optional_reason_is_reported_count_is_derived_and_findings_block(self):
        data = completed_record()
        data["qa"]["criteria_checked"] = 999
        result = assess(data, "merge", scope_context())
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["qa"]["criteria_checked"], 1)
        self.assertEqual(result["qa"]["criteria"][1],
                         {"id": "AC-2", "status": "not_run", "reason": "Export was outside the run"})
        data["unresolved_findings"] = [{"criterion_id": "AC-2", "blocking": True}]
        for gate in ("qa", "merge", "done"):
            self.assertTrue(evaluate(data, gate, scope_context()))

    def test_unmerged_or_unreconciled_cannot_be_done(self):
        for key, value in [("merged", False), ("linear_reconciled", False), ("linear_status", "In Progress"),
                           ("target_branch", "release"), ("merge_approval", {})]:
            data = completed_record()
            data[key] = value
            self.assertTrue(evaluate(data, "done", scope_context()))

    def test_malformed_records_warn_and_v1_is_historical(self):
        for value in ([], None, {}, {"schema_version": True}, {"schema_version": 2.0}):
            self.assertTrue(evaluate(value, "done", scope_context()))
        archive = archived_record()
        self.assertTrue(evaluate(archive, "done", scope_context()))
        self.assertEqual(inspect_history(archive), {
            "historical": True, "transition_allowed": False, "errors": [], "schema_version": 1,
            "criterion_count": 1, "reported_criteria_checked": 1,
        })
        archive["qa"]["criteria_checked"] = True
        self.assertIsNone(inspect_history(archive)["reported_criteria_checked"])
        self.assertTrue(inspect_history(completed_record())["errors"])

    def test_cli_reports_changed_scope_in_json_and_text_and_reads_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "evidence.json"
            context_path = Path(tmp) / "context.json"
            context = scope_context()
            modified = approved_scope()
            modified["criteria"][0]["text"] = "A different result is required"
            context["scope_description"] = description(modified)
            path.write_text(json.dumps(completed_record()))
            context_path.write_text(json.dumps(context))
            command = [sys.executable, "scripts/gates.py", "done", str(path), "--context", str(context_path)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["code"], "scope_changed")
            result = subprocess.run(command + ["--format", "text"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn('modified_criterion_ids: ["AC-1"]', result.stdout)
            path.write_text(json.dumps(archived_record()))
            result = subprocess.run([sys.executable, "scripts/gates.py", "history", str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertFalse(json.loads(result.stdout)["transition_allowed"])

    def test_record_display_identifiers_match_authoritative_task_reference(self):
        for field, foreign in (("repository", "other/fixture"), ("issue_id", "TEST-2")):
            with self.subTest(field=field):
                record = completed_record()
                record[field] = foreign
                self.assertIn(f"{field}: evidence differs from the verified task reference",
                              evaluate(record, "merge", scope_context()))
        for field in scope_context()["task_reference"]:
            with self.subTest(missing=field):
                context = scope_context()
                del context["task_reference"][field]
                self.assertTrue(evaluate(completed_record(), "merge", context))

    def test_cli_rejects_duplicate_nested_fields_in_either_evidence_input(self):
        record = json.dumps(completed_record())
        context = json.dumps(scope_context())
        repeated_record = record.replace('"worker": "reviewer"', '"worker": "fixture", "worker": "reviewer"', 1)
        repeated_context = context.replace('"repo_id": 75001', '"repo_id": 75001, "repo_id": 75001', 1)
        self.assertNotEqual(record, repeated_record)
        self.assertNotEqual(context, repeated_context)
        with tempfile.TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "evidence.json"
            observed = Path(tmp) / "context.json"
            command = [sys.executable, "scripts/gates.py", "merge", str(evidence), "--context", str(observed)]
            for evidence_json, context_json in ((repeated_record, context), (record, repeated_context)):
                with self.subTest(evidence_ambiguous=evidence_json != record):
                    evidence.write_text(evidence_json)
                    observed.write_text(context_json)
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 1)
                    report = json.loads(result.stdout)
                    self.assertFalse(report["passed"])
                    self.assertEqual(report["errors"], ["Duplicate JSON field in evidence input"])
            evidence.write_text(record)
            observed.write_text(context)
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(json.loads(result.stdout)["passed"])

    def test_documented_readiness_cli_uses_current_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "evidence.json"
            observed = Path(tmp) / "current-context.json"
            evidence.write_text(json.dumps(ready_record()))
            observed.write_text(json.dumps(scope_context()))
            command = [sys.executable, "scripts/gates.py", "ready", str(evidence)]
            missing = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(missing.returncode, 1)
            self.assertFalse(json.loads(missing.stdout)["passed"])
            result = subprocess.run(command + ["--context", str(observed)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(json.loads(result.stdout)["passed"])
