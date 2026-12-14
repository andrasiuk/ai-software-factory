import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_gates import BASE, CHECKOUT, HEAD, MERGE, REPO_ID, approved_scope, description
from test_merge_authorization import NOW, authorization, operation_inputs

from coordinate import reconcile
from gates import assess
from merge_reconciliation import RECONCILE_MERGE


ROOT = Path(__file__).resolve().parents[1]
RECOVERY = NOW + timedelta(days=1)
TREE = "e" * 40
TIP = "f" * 40
REPLAY = "1" * 40


def recovery_inputs(now=RECOVERY):
    record, context, approval = operation_inputs()
    plan = authorization(record, context, approval)["merge_plan"]
    packet = {
        "retained_authorization": {
            "verified_at": NOW.isoformat(), "owner_approval": approval, "plan": plan,
        },
        "tested_checkout": {"repository_id": REPO_ID, "sha": CHECKOUT, "tree": TREE},
        "github": {
            "observed_at": now.isoformat(), "repository_id": REPO_ID,
            "repository": record["repository"], "pr_number": 1, "base_ref": "main",
            "head_sha": HEAD, "state": "closed", "merged": True,
            "merged_at": (NOW + timedelta(minutes=1)).isoformat(),
            "method": "merge", "merge_commit_sha": MERGE, "main_tip_sha": TIP,
            "main_ancestry": {"merge_sha": MERGE, "main_tip_sha": TIP, "included": True},
            "result": {"sha": MERGE, "repository_id": REPO_ID, "parents": [BASE, HEAD], "tree": TREE},
        },
        "linear": {
            "observed_at": now.isoformat(), "target": copy.deepcopy(context["verified_target"]),
            "task_reference": {**context["task_reference"], "issue_revision": "linear-after-merge"},
            "status": "Ready to Merge", "claim_conflict": False, "scope_description": context["scope_description"],
            "previous_write_unknown": False,
        },
    }
    return record, context, packet


def decision(record, context, packet):
    return assess(record, RECONCILE_MERGE, context, reconciliation=packet, now=RECOVERY)


class FakeRecoveryTransport:
    """Track operator calls and model an update whose result can be lost."""

    def __init__(self, packet):
        self.packet = packet
        self.reads = {"github": 0, "linear": 0}
        self.writes = {"merge": 0, "linear": 0}
        self.previous_write_unknown = False
        self.linear_available = True

    def observe(self):
        self.reads["github"] += 1
        self.reads["linear"] += 1
        snapshot = copy.deepcopy(self.packet)
        if self.linear_available:
            snapshot["linear"]["previous_write_unknown"] = self.previous_write_unknown
        else:
            snapshot["linear"] = None
        return snapshot

    def update_linear(self, plan, *, lost_response=False):
        self.writes["linear"] += 1
        assert self.packet["linear"]["status"] == plan["from_status"]
        self.packet["linear"]["status"] = plan["to_status"]
        self.packet["linear"]["completed_at"] = self.packet["linear"]["observed_at"]
        self.packet["linear"]["task_reference"]["issue_revision"] = "linear-done"
        if lost_response:
            self.previous_write_unknown = True
            raise TimeoutError("fixture response lost")


def continue_recovery(record, context, transport, *, lost_response=False):
    result = decision(record, context, transport.observe())
    if result["action"] != "propose_linear_update":
        return result
    try:
        transport.update_linear(result["linear_update"], lost_response=lost_response)
    except TimeoutError:
        pass
    return decision(record, context, transport.observe())


class MergeReconciliationTests(unittest.TestCase):
    def assert_no_transition(self, result, detail=None):
        self.assertTrue(result["errors"])
        self.assertNotIn("linear_update", result)
        self.assertFalse(result["remote_write"])
        self.assertFalse(result["authorized"])
        if detail:
            self.assertTrue(any(detail in error for error in result["errors"]), result)

    def test_interruption_after_merge_updates_once_with_readback_then_noop(self):
        record, context, packet = recovery_inputs()
        transport = FakeRecoveryTransport(packet)
        plan = decision(record, context, transport.observe())
        self.assertEqual(plan["action"], "propose_linear_update")
        self.assertEqual(plan["linear_update"], {
            "issue_id": context["verified_target"]["issue_id"], "issue_revision": "linear-after-merge",
            "from_status": "Ready to Merge", "to_status": "Done", "read_back_required": True,
        })
        self.assertEqual(plan["merge_receipt"]["head_sha"], HEAD)
        self.assertFalse(plan["remote_write"])
        result = continue_recovery(record, context, transport)
        self.assertEqual(result["action"], "no_op")
        self.assertEqual(result["linear_status"], "Done")
        self.assertEqual(transport.reads, {"github": 3, "linear": 3})
        self.assertEqual(continue_recovery(record, context, transport)["action"], "no_op")
        self.assertEqual(transport.reads, {"github": 4, "linear": 4})
        self.assertEqual(transport.writes, {"merge": 0, "linear": 1})

    def test_before_merge_and_after_lost_linear_response_never_replay_writes(self):
        record, context, packet = recovery_inputs()
        transport = FakeRecoveryTransport(packet)
        transport.packet["github"].update(state="open", merged=False)
        self.assertEqual(continue_recovery(record, context, transport)["reconciliation_status"],
                         "reconciliation_pending")
        self.assertEqual(transport.writes, {"merge": 0, "linear": 0})
        transport.packet["github"].update(state="closed", merged=True)
        self.assertEqual(continue_recovery(record, context, transport, lost_response=True)["action"], "no_op")
        self.assertEqual(continue_recovery(record, context, transport)["action"], "no_op")
        self.assertEqual(transport.reads, {"github": 4, "linear": 4})
        self.assertEqual(transport.writes, {"merge": 0, "linear": 1})

    def test_unknown_linear_result_with_no_confirmation_requires_readback(self):
        record, context, packet = recovery_inputs()
        transport = FakeRecoveryTransport(packet)
        transport.previous_write_unknown = True
        result = continue_recovery(record, context, transport)
        self.assert_no_transition(result, "outcome is unknown")
        self.assertEqual(result["reconciliation_status"], "reconciliation_pending")
        self.assertEqual(transport.writes, {"merge": 0, "linear": 0})
        transport.linear_available = False
        result = continue_recovery(record, context, transport)
        self.assert_no_transition(result, "Linear")
        self.assertEqual(result["reconciliation_status"], "reconciliation_pending")
        self.assertEqual(result["merge_receipt"]["merge_commit_sha"], MERGE)
        self.assertNotIn("linear_status", result)
        self.assertEqual(transport.reads, {"github": 2, "linear": 2})
        self.assertEqual(transport.writes, {"merge": 0, "linear": 0})

    def test_absent_or_nonfalse_write_certainty_never_proposes_a_write(self):
        for label, value in [("missing", None), ("null", None), ("unknown", "unknown"),
                             ("true", True), ("integer", 0)]:
            with self.subTest(label=label):
                record, context, packet = recovery_inputs()
                if label == "missing":
                    del packet["linear"]["previous_write_unknown"]
                else:
                    packet["linear"]["previous_write_unknown"] = value
                result = decision(record, context, packet)
                self.assert_no_transition(result, "outcome is unknown")
                self.assertEqual(result["reconciliation_status"], "reconciliation_pending")
                self.assertIn("merge_receipt", result)

    def test_done_completion_must_be_verified_in_the_merge_to_read_window(self):
        record, context, packet = recovery_inputs()
        linear = packet["linear"]
        linear.update(status="Done", previous_write_unknown=True)
        for label, observed in [
            ("missing", {}),
            ("null", {"completed_at": None, "done_transition_at": None}),
            ("premature", {"completed_at": NOW.isoformat()}),
            ("future", {"done_transition_at": (RECOVERY + timedelta(seconds=1)).isoformat()}),
            ("invalid", {"completed_at": "unknown"}),
            ("conflicting", {"completed_at": packet["github"]["merged_at"],
                             "done_transition_at": RECOVERY.isoformat()}),
        ]:
            with self.subTest(label=label):
                result = decision(record, context, {**packet, "linear": {**linear, **observed}})
                self.assert_no_transition(result, "completion timestamp")
                expected = "reconciliation_pending" if label in ("missing", "null") else "discrepancy"
                self.assertEqual(result["reconciliation_status"], expected)
                self.assertIn("merge_receipt", result)
        del linear["previous_write_unknown"]
        for observed in [{"completed_at": packet["github"]["merged_at"]},
                         {"done_transition_at": RECOVERY.isoformat()},
                         {"completed_at": RECOVERY.isoformat(),
                          "done_transition_at": RECOVERY.astimezone(timezone(timedelta(hours=1))).isoformat()}]:
            with self.subTest(observed=observed):
                result = decision(record, context, {**packet, "linear": {**linear, **observed}})
                self.assertEqual(result["action"], "no_op")
                self.assertEqual(result["reconciliation_status"], "reconciled")
                self.assertNotIn("linear_update", result)

    def test_recover_without_a_task_branch_through_both_offline_entrypoints(self):
        record, context, packet = recovery_inputs()
        retained = {"evidence": record, "scope_context": context}
        self.assertEqual(reconcile(retained, packet, now=RECOVERY)["action"], "propose_linear_update")
        now = datetime.now(timezone.utc)
        record, context, packet = recovery_inputs(now)
        with tempfile.TemporaryDirectory() as temp:
            paths = {}
            for name, value in (("record", record), ("context", context), ("packet", packet),
                                ("snapshot", {"evidence": record, "scope_context": context})):
                paths[name] = str(Path(temp) / f"{name}.json")
                Path(paths[name]).write_text(json.dumps(value))
            commands = [
                ["gates.py", "reconcile_merge", paths["record"], "--context", paths["context"],
                 "--reconciliation", paths["packet"]],
                ["coordinate.py", paths["snapshot"], "--reconcile-merge", paths["packet"]],
            ]
            for name, *args in commands:
                with self.subTest(entrypoint=name):
                    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / name), *args],
                                          cwd=temp, capture_output=True, text=True, check=True)
                    self.assertEqual(json.loads(proc.stdout)["action"], "propose_linear_update")

    def test_closed_without_merge_and_wrong_target_do_not_reconcile(self):
        for field, value, detail in [("merged", False, "closed without"), ("base_ref", "dev", "main"),
                                     ("head_sha", REPLAY, "originally approved head"),
                                     ("pr_number", True, "pull request"), ("repository_id", 5, "repository")]:
            with self.subTest(field=field):
                record, context, packet = recovery_inputs()
                packet["github"][field] = value
                result = decision(record, context, packet)
                self.assert_no_transition(result, detail)
                self.assertEqual(result["reconciliation_status"], "discrepancy")
                self.assertNotIn("merge_receipt", result)

    def test_parent_tree_and_main_history_must_be_verified(self):
        cases = [
            (("result", "parents"), [HEAD, BASE], "parents"),
            (("result", "tree"), HEAD, "tested tree"),
            (("result", "sha"), REPLAY, "published pull request"),
            (("main_ancestry", "merge_sha"), REPLAY, "main history"),
            (("main_ancestry", "included"), False, "main history"),
        ]
        for (outer, key), value, detail in cases:
            with self.subTest(outer=outer, key=key):
                record, context, packet = recovery_inputs()
                packet["github"][outer][key] = value
                self.assert_no_transition(decision(record, context, packet), detail)

    def test_squash_and_rebase_use_distinct_method_proof(self):
        record, context, packet = recovery_inputs()
        github = packet["github"]
        github.update(method="squash", main_tip_sha=MERGE)
        github["result"]["parents"] = [BASE]
        self.assertEqual(decision(record, context, packet)["merge_receipt"]["method"], "squash")
        github["result"]["parents"] = [REPLAY]
        self.assert_no_transition(decision(record, context, packet), "squash parent")
        github["method"] = "rebase"
        result = decision(record, context, packet)
        self.assert_no_transition(result, "linked rebase sequence")
        self.assertEqual(result["reconciliation_status"], "reconciliation_pending")
        github["replay"] = [{"sha": REPLAY, "parents": [BASE]}, {"sha": MERGE, "parents": [REPLAY]}]
        self.assertEqual(decision(record, context, packet)["merge_receipt"]["method"], "rebase")
        github["replay"][0]["parents"] = [HEAD]
        self.assert_no_transition(decision(record, context, packet), "approved base")

    def test_already_done_requires_original_approval_and_quality(self):
        cases = [
            ("approval", "merge_approval"),
            ("plan", "saved operation"),
            ("review", "review"),
            ("qa", "criterion"),
            ("ci", "pr_evidence"),
        ]
        for change, detail in cases:
            with self.subTest(change=change):
                record, context, packet = recovery_inputs()
                packet["linear"]["status"] = "Done"
                if change == "approval":
                    packet["retained_authorization"]["owner_approval"]["head_sha"] = REPLAY
                elif change == "plan":
                    packet["retained_authorization"]["plan"]["expected_base_sha"] = REPLAY
                elif change == "review":
                    record["review"]["passed"] = False
                elif change == "qa":
                    record["qa"]["criteria"][0]["status"] = "fail"
                else:
                    context["pr_evidence"]["run"]["latest_applicable_id"] = 1
                result = decision(record, context, packet)
                self.assert_no_transition(result, detail)
                self.assertEqual(result["reconciliation_status"], "discrepancy")

    def test_premature_done_is_a_discrepancy_even_when_merge_is_unknown(self):
        record, context, packet = recovery_inputs()
        packet["linear"]["status"] = "Done"
        packet["github"].update(state="open", merged=False)
        result = decision(record, context, packet)
        self.assert_no_transition(result, "Done is not corroborated")
        self.assertEqual(result["reconciliation_status"], "discrepancy")
        self.assertNotIn("merge_receipt", result)

    def test_linear_wrong_scope_target_claim_or_state_never_opens_transition(self):
        scope = approved_scope()
        scope["objective"] = "A different objective"
        for key, value, detail in [
            ("scope_description", description(scope), "scope differs"),
            ("target", {}, "issue target"),
            ("task_reference", {}, "task reference"),
            ("claim_conflict", True, "claim conflict"),
            ("status", "Canceled", "observed state"),
        ]:
            with self.subTest(key=key):
                record, context, packet = recovery_inputs()
                packet["linear"][key] = value
                result = decision(record, context, packet)
                self.assert_no_transition(result, detail)
                self.assertIn("merge_receipt", result)

    def test_stale_observations_and_invalid_chronology_fail_closed(self):
        record, context, packet = recovery_inputs()
        packet["linear"]["observed_at"] = NOW.isoformat()
        result = decision(record, context, packet)
        self.assert_no_transition(result, "Linear: fresh")
        self.assertEqual(result["reconciliation_status"], "reconciliation_pending")
        self.assertIn("merge_receipt", result)
        packet["github"]["merged_at"] = (NOW - timedelta(seconds=1)).isoformat()
        self.assert_no_transition(decision(record, context, packet), "timestamp conflicts")


if __name__ == "__main__":
    unittest.main()
