import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_gates import BASE, HEAD, completed_record, scope_context

from coordinate import authorize, propose
from gates import assess
from merge_authorization import AUTHORIZE_MERGE, READY_TO_REQUEST_MERGE
from pr_evidence import render_section
from test_coordinator import snapshot


ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 10, 10, tzinfo=timezone.utc)
OWNER_REFERENCE = "fixture: independent owner decision for one pull request"


def operation_inputs(now=NOW):
    record = completed_record()
    context = scope_context()
    context["pr_evidence"]["pr"].update(draft=False, merged=False, mergeable=True)
    context["merge_observation"] = {
        "github_observed_at": now.isoformat(),
        "linear_observed_at": now.isoformat(),
        "linear_status": "Ready to Merge",
        "claim_conflict": False,
        "operator_route": {"name": "github_merge_pull_request", "expected_head_sha_supported": True},
    }
    approval = {
        "schema_version": 1,
        "repository": record["repository"],
        "target": copy.deepcopy(context["verified_target"]),
        "scope_digest": copy.deepcopy(record["scope_digest"]),
        "decision": "approve_merge",
        "approved_at": (now - timedelta(minutes=1)).isoformat(),
        "evidence_ref": OWNER_REFERENCE,
        "revoked": False,
        "pr_number": 1,
        "base_ref": "main",
        "base_sha": BASE,
        "head_sha": HEAD,
    }
    return record, context, approval


def authorization(record, context, approval, now=NOW):
    return assess(record, AUTHORIZE_MERGE, context, merge_approval=approval, now=now)


class FakeMergeTransport:
    """The test operator is the only caller that can simulate the REST request."""

    def __init__(self):
        self.base_sha = BASE
        self.head_sha = HEAD
        self.supports_expected_head = True
        self.writes = []
        self.reads = []

    def reread(self):
        self.reads.append((self.base_sha, self.head_sha))
        return self.base_sha, self.head_sha

    def request(self, repository, pr_number, *, sha):
        self.writes.append((repository, pr_number, sha))
        return 200 if sha == self.head_sha else 409


def simulate_separate_operator_action(plan, transport, current_base):
    """Model the runbook in tests, including the last read and no replay."""
    if not transport.supports_expected_head or plan["expected_base_sha"] != current_base:
        return "refresh"
    status = transport.request(plan["repository"], plan["pr_number"], sha=plan["expected_head_sha"])
    if status == 409:
        transport.reread()
        return "refresh"
    return "observed"


class MergeAuthorizationTests(unittest.TestCase):
    def assert_denied(self, result, detail=None):
        self.assertFalse(result["authorized"])
        self.assertFalse(result["remote_write"])
        self.assertNotIn("merge_plan", result)
        self.assertTrue(result["errors"])
        if detail is not None:
            self.assertTrue(any(detail in error for error in result["errors"]), result)

    def test_readiness_and_alias_cannot_authorize_even_with_approval_shaped_data(self):
        record, context, approval = operation_inputs()
        record["merge_approval"] = approval
        context["merge_approval"] = approval
        for gate in (READY_TO_REQUEST_MERGE, "merge"):
            with self.subTest(gate=gate):
                result = assess(record, gate, context, merge_approval=approval)
                self.assertEqual(result["errors"], [])
                self.assertTrue(result["ready_to_request_merge"])
                self.assertFalse(result["authorized"])
                self.assertFalse(result["remote_write"])
                self.assertNotIn("merge_plan", result)
                self.assertNotIn(OWNER_REFERENCE, json.dumps(result))
        self.assertEqual(assess(record, "merge", context)["deprecated_alias_for"], READY_TO_REQUEST_MERGE)
        self.assert_denied(authorization(record, context, None), "separate private owner receipt")

    def test_approval_is_explicit_separate_and_current(self):
        record, context, approval = operation_inputs()
        scope_receipt = context["trusted_approval"]
        for invalid in (
            scope_receipt,
            True,
            "yes",
            {**approval, "decision": "show"},
            {**approval, "decision": "do_not_merge"},
            {**approval, "decision": "ambiguous_yes"},
            {**approval, "revoked": True},
            {**approval, "revoked": 0},
            {**approval, "schema_version": True},
            {**approval, "approved_at": (NOW + timedelta(seconds=1)).isoformat()},
            {**approval, "approved_at": "2026-12-10T09:00:00"},
            {**approval, "evidence_ref": scope_receipt["evidence_ref"]},
            {**approval, "evidence_ref": "fixture\nprivate value"},
        ):
            with self.subTest(invalid=invalid):
                self.assert_denied(authorization(record, context, invalid), "merge_approval")

    def test_authorizes_one_plan_to_the_original_target_and_versions(self):
        record, context, approval = operation_inputs()
        result = authorization(record, context, approval)
        self.assertEqual(result["errors"], [])
        self.assertTrue(result["ready_to_request_merge"])
        self.assertTrue(result["authorized"])
        self.assertFalse(result["remote_write"])
        plan = result["merge_plan"]
        self.assertEqual(plan, {
            "operator_route": "github_merge_pull_request", "repository": record["repository"],
            "target": record["target"], "pr_number": context["pr_evidence"]["linked_pr_number"],
            "base_ref": "main", "expected_base_sha": BASE, "expected_head_sha": HEAD,
            "scope_digest": record["scope_digest"], "approval_ref": OWNER_REFERENCE,
        })
        approval["head_sha"] = "f" * 40
        approval["scope_digest"]["scope_hash"] = "0" * 64
        context["verified_target"]["linear_project_id"] = "00000000-0000-4000-8000-000000000099"
        self.assertEqual(plan["expected_head_sha"], HEAD)
        self.assertEqual(plan["scope_digest"], record["scope_digest"])
        self.assertEqual(plan["target"], record["target"])

    def test_approval_for_another_pr_in_the_same_issue_cannot_be_reused(self):
        record, context, approval = operation_inputs()
        record["pr_url"] = "https://github.com/test/fixture/pull/2"
        evidence = context["pr_evidence"]
        evidence["linked_pr_number"] = 2
        evidence["pr"]["number"] = 2
        evidence["capture"]["record"]["pr_number"] = 2
        self.assertTrue(assess(record, READY_TO_REQUEST_MERGE, context)["ready_to_request_merge"])
        self.assert_denied(authorization(record, context, approval), "pr_number differs")

    def test_approved_target_head_base_and_scope_remain_exact(self):
        record, context, approval = operation_inputs()
        for key, value in (
            ("repository", "test/other"), ("base_ref", "release"),
            ("base_sha", "f" * 40), ("head_sha", "f" * 40),
            ("scope_digest", {**approval["scope_digest"], "scope_hash": "0" * 64}),
            ("target", {**approval["target"],
                        "linear_project_id": "00000000-0000-4000-8000-000000000099"}),
            ("target", {**approval["target"], "linear_workspace_id": "00000000-0000-4000-8000-000000000099"}),
        ):
            with self.subTest(key=key):
                self.assert_denied(authorization(record, context, {**approval, key: value}), "merge_approval")
        context["scope_description"] = context["scope_description"].replace("bounded change", "new work")
        self.assertEqual(authorization(record, context, approval)["code"], "scope_changed")

    def test_current_provider_state_mergeability_and_quality_fail_closed(self):
        for path, key, value in (
            (("pr_evidence", "pr"), "draft", True),
            (("pr_evidence", "pr"), "merged", True),
            (("pr_evidence", "pr"), "mergeable", None),
            (("pr_evidence", "pr"), "mergeable", 1),
            (("pr_evidence", "pr"), "state", "closed"),
            (("pr_evidence", "pr"), "base_ref", "release"),
            (("pr_evidence", "pr"), "head_sha", "f" * 40),
            (("pr_evidence",), "current_base_sha", "f" * 40),
            (("pr_evidence",), "linked_pr_number", None),
            (("merge_observation",), "linear_status", "QA Testing"),
            (("merge_observation",), "claim_conflict", True),
            (("merge_observation", "operator_route"), "expected_head_sha_supported", False),
            (("merge_observation", "operator_route"), "name", "unchecked_client"),
            (("merge_observation",), "github_observed_at", (NOW - timedelta(seconds=301)).isoformat()),
            (("merge_observation",), "linear_observed_at", (NOW + timedelta(seconds=1)).isoformat()),
            (("merge_observation",), "linear_observed_at", (NOW - timedelta(minutes=2)).isoformat()),
        ):
            with self.subTest(path=path, key=key, value=value):
                record, context, approval = operation_inputs()
                nested = context
                for part in path:
                    nested = nested[part]
                nested[key] = value
                self.assert_denied(authorization(record, context, approval))
        record, context, approval = operation_inputs()
        context.pop("pr_evidence")
        self.assert_denied(authorization(record, context, approval), "pr_evidence")
        for key, value in (("claim_conflict", True), ("blockers", ["blocked"]), ("unresolved_findings", ["open"])):
            with self.subTest(key=key):
                record, context, approval = operation_inputs()
                record[key] = value
                self.assert_denied(authorization(record, context, approval))

    def test_fresh_validated_ready_to_merge_coordinator_proposal_required(self):
        record, context, approval = operation_inputs()
        data = snapshot("Ready to Merge")
        data.update(evidence=record, scope_context=context, inspected_merge_approval=approval)
        result = propose(data, NOW)
        self.assertEqual(result["action"], "owner_merge_decision")
        self.assertTrue(result[READY_TO_REQUEST_MERGE])
        self.assertFalse(result["authorized"])
        result = authorize(data, approval, now=NOW)
        self.assertEqual(result["action"], "prepare_merge_operation")
        self.assertEqual(result["merge_plan"]["expected_head_sha"], HEAD)
        self.assertFalse(result["remote_write"])
        self.assertTrue(result["authorized"])
        data["active_claim"] = "other-worker"
        self.assert_denied(authorize(data, approval, now=NOW), "active claim")
        data.update(active_claim=None, state="QA Testing")
        self.assert_denied(authorize(data, approval, now=NOW))

    def test_public_summary_ignores_private_receipt_and_does_not_open_transport(self):
        record, context, approval = operation_inputs()
        record["merge_approval"] = approval
        context["merge_approval"] = approval
        report = render_section(record, context)
        self.assertIn("Pending decision: owner merge decision", report)
        self.assertNotIn(OWNER_REFERENCE, report)

    def test_stale_head_rereads_once_without_retry_or_head_substitution(self):
        record, context, approval = operation_inputs()
        transport = FakeMergeTransport()
        assess(record, READY_TO_REQUEST_MERGE, context)
        render_section(record, context)
        plan = authorization(record, context, approval)["merge_plan"]
        self.assertEqual(transport.reads, [])
        self.assertEqual(transport.writes, [])

        current_base, _ = transport.reread()
        advanced_head = "f" * 40
        transport.head_sha = advanced_head
        status = simulate_separate_operator_action(plan, transport, current_base)
        self.assertEqual(status, "refresh")
        self.assertEqual(transport.writes, [("test/fixture", 1, HEAD)])
        self.assertEqual(transport.reads, [(BASE, HEAD), (BASE, advanced_head)])

    def test_changed_base_and_unsupported_client_make_zero_calls(self):
        record, context, approval = operation_inputs()
        plan = authorization(record, context, approval)["merge_plan"]
        transport = FakeMergeTransport()
        actual_base = "f" * 40
        self.assertEqual(simulate_separate_operator_action(plan, transport, actual_base), "refresh")
        transport.supports_expected_head = False
        self.assertEqual(simulate_separate_operator_action(plan, transport, BASE), "refresh")
        self.assertEqual(transport.writes, [])

    def test_cli_uses_private_receipt_only_for_explicit_authorization(self):
        now = datetime.now(timezone.utc)
        record, context, approval = operation_inputs(now)
        data = snapshot("Ready to Merge")
        data.update(evidence=record, scope_context=context, observed_at=now.isoformat())
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            paths = [folder / name for name in ("record.json", "context.json", "private.json", "snapshot.json")]
            for path, value in zip(paths, (record, context, approval, data)):
                path.write_text(json.dumps(value), encoding="utf-8")
            evidence, observed, receipt, proposal = paths
            alias = self.run_cli("gates.py", "merge", evidence, "--context", observed)
            self.assertEqual(alias.returncode, 0, alias.stderr)
            alias_report = json.loads(alias.stdout)
            self.assertTrue(alias_report["ready_to_request_merge"])
            self.assertFalse(alias_report["authorized"])
            self.assertNotIn(OWNER_REFERENCE, alias.stdout)

            result = self.run_cli("gates.py", "authorize_merge", evidence, "--context", observed)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assert_denied(json.loads(result.stdout))

            result = self.run_cli("gates.py", "authorize_merge", evidence, "--context", observed,
                                  "--merge-approval", receipt)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["merge_plan"]["expected_head_sha"], HEAD)

            result = self.run_cli("coordinate.py", proposal, "--authorize-merge", "--merge-approval", receipt)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["action"], "prepare_merge_operation")

            receipt.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            result = self.run_cli("gates.py", "authorize_merge", evidence, "--context", observed,
                                  "--merge-approval", receipt)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assert_denied(json.loads(result.stdout), "Duplicate JSON field")

    @staticmethod
    def run_cli(script, *args):
        return subprocess.run([sys.executable, f"scripts/{script}", *args], cwd=ROOT,
                              text=True, capture_output=True, check=False)


if __name__ == "__main__":
    unittest.main()
