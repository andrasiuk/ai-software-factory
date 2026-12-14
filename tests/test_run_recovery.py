"""Exercise interruption and repeat readback using fake observed provider results."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_gates import BASE, CHECKOUT, HEAD, REPO_ID, approved_scope, completed_record, description, pr_observation
from test_gates import scope_context
from run_recovery import operation_key, recover, request_fingerprint

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)
ISSUE_ID = "00000000-0000-4000-8000-000000000004"
COMMENT_ID = "00000000-0000-4000-8000-000000000005"
REQUEST_ID = "00000000-0000-4000-8000-000000000006"
PARENT_ID = "00000000-0000-4000-8000-000000000007"
COMMENT_NONCE = "00000000-0000-4000-8000-000000000008"


def _intent(kind, content="Example private message"):
    if kind == "create_issue":
        return {"title": "Approved fixture issue", "description": content}
    return {"body": content}


def _fingerprint(kind, content="Example private message"):
    if kind == "create_pr":
        return None
    nonce = REQUEST_ID if kind == "create_issue" else COMMENT_NONCE
    return request_fingerprint(kind, _intent(kind, content), nonce)


def _task(target, revision="fixture-revision-2"):
    return {"issue_key": "TEST-1", "issue_url": "https://linear.app/fixture/issue/TEST-1", "phase": "In Progress",
            "issue_revision": revision, "membership": {key: value for key, value in target.items()
                                                       if key not in ("repo_id", "base_ref")}}


def fixture(kind="create_pr", *, now=NOW, profile="managed"):
    scope = scope_context()
    run = json.loads((ROOT / "templates/reports/run-checkpoint.json").read_text())
    run.update(repository="test/fixture", target=scope["verified_target"], issue_key="TEST-1",
               linear_workspace_url="https://linear.app/fixture",
               scope_hash=scope["trusted_approval"]["scope_digest"]["scope_hash"], base_sha=BASE, head_sha=HEAD)
    run["pack"]["profile"] = profile
    run["last_verified"]["observed_at"] = (now - timedelta(minutes=10)).isoformat()
    op = run["operation"]
    op.update(kind=kind, parent_comment_id=None, outcome="intent", intent_fingerprint=_fingerprint(kind))
    task = _task(run["target"])
    if kind == "create_issue":
        run.update(issue_key=None, request_id=REQUEST_ID, branch=None, head_sha=None)
        run["target"]["issue_id"] = None
        task = None
    if kind == "create_comment":
        op["parent_comment_id"] = PARENT_ID
    op["key"] = operation_key(run, kind, op["sequence"])
    live = {key: deepcopy(run[key]) for key in ("repository", "target", "linear_workspace_url", "pack", "branch",
                                               "head_sha", "base_sha")}
    live.update(schema_version=1, providers_verified=True, observed_at=now.isoformat(), task=task,
                boundary={key: run[key] for key in ("run_id", "stop_at", "fix_cycles_used", "stopped")},
                scope_description=scope["scope_description"], active_claim=None, pr=None,
                lookup={"key": op["key"], "complete": True, "definitely_unsent": True, "candidates": []},
                authorization=_authorization(run, now))
    return run, live


def _authorization(run, now):
    receipt = {key: deepcopy(run[key]) for key in ("target", "pack", "branch", "base_sha", "head_sha", "scope_hash")}
    receipt.update(operation_key=run["operation"]["key"], parent_comment_id=run["operation"]["parent_comment_id"],
                   intent_fingerprint=run["operation"]["intent_fingerprint"],
                   evidence_ref="fixture:owner-authority", approved_at=(now - timedelta(minutes=1)).isoformat(),
                   revoked=False)
    return receipt


def _pr(run):
    return {"number": 1, "issue_id": run["target"]["issue_id"], "base_repository_id": REPO_ID,
            "head_repository_id": REPO_ID, "base_ref": "main",
            "branch": run["branch"], "head_sha": HEAD, "base_sha": BASE, "test_merge_sha": CHECKOUT}


def _candidate(run, *, content="Example private message"):
    op = run["operation"]
    kind = op["kind"]
    target = deepcopy(run["target"])
    if kind == "create_issue":
        target["issue_id"] = ISSUE_ID
        payload = {"issue_key": "TEST-1"}
    elif kind == "create_pr":
        payload = _pr(run)
    else:
        payload = {"comment_id": COMMENT_ID, "parent_comment_id": op["parent_comment_id"]}
    return {"kind": kind, "marker": f"factory-operation-v1:{op['key']}", "target": target, "object": payload,
            "intent_fingerprint": _fingerprint(kind, content)}


class FakeProvider:
    def __init__(self):
        self.objects = []
        self.send_calls = 0

    def lose_response_after_accepting(self, run):
        self.send_calls += 1
        self.objects.append(_candidate(run))
        raise TimeoutError("synthetic response lost")

    def refresh_lookup(self, observation, *, visible=True):
        observation["lookup"]["candidates"] = deepcopy(self.objects) if visible else []
        observation["lookup"]["definitely_unsent"] = self.send_calls == 0


class RecoveryTests(unittest.TestCase):
    def assert_read_only(self, result):
        for field in ("dispatch", "remote_write", "authorized"):
            self.assertIs(result[field], False, result)

    def test_ac01_new_process_recovers_linked_pr_and_current_quality(self):
        now = datetime.now(timezone.utc)
        run, live = fixture(now=now)
        run.update(pr_number=1, operation=None, request_id=None)
        live.update(pr=_pr(run), pr_evidence=pr_observation(), quality_evidence=completed_record(),
                    trusted_scope_approval=scope_context()["trusted_approval"])
        live.pop("authorization")
        with tempfile.TemporaryDirectory() as clean:
            directory = Path(clean)
            checkpoint, observations = directory / "checkpoint.json", directory / "provider-read.json"
            checkpoint.write_text(json.dumps(run))
            observations.write_text(json.dumps(live))
            before = {path.name: path.read_bytes() for path in directory.iterdir()}
            invocation = [sys.executable, str(ROOT / "scripts/coordinate.py"), str(checkpoint),
                          "--recover-run", str(observations)]
            results = [subprocess.run(invocation, cwd=directory, text=True, capture_output=True, check=True)
                       for _ in range(2)]
            self.assertEqual(results[0].stdout, results[1].stdout)
            self.assertEqual(before, {path.name: path.read_bytes() for path in directory.iterdir()})
            result = json.loads(results[0].stdout)
        self.assert_read_only(result)
        self.assertEqual((result["task"]["issue_key"], result["pr_number"], result["head_sha"]), ("TEST-1", 1, HEAD))
        self.assertEqual((result["checks"]["ci"], result["checks"]["review"], result["checks"]["qa"]),
                         ("pass", "pass", "pass"), result)
        for field in ("current_base_sha", "linked_pr_number", "pr"):
            with self.subTest(field=field):
                stale = deepcopy(live)
                stale["pr_evidence"].pop(field)
                self.assertEqual(recover(run, stale, now=now)["checks"]["ci"], "unverified")
        stale = deepcopy(live)
        stale["pr_evidence"]["pr"]["test_merge_sha"] = "d" * 40
        self.assertEqual(recover(run, stale, now=now)["checks"]["ci"], "unverified")

    def test_ac01_foreign_task_membership_or_workspace_url_cannot_recover_quality(self):
        run, live = fixture()
        run.update(pr_number=1, operation=None)
        live.update(pr=_pr(run), pr_evidence=pr_observation(), quality_evidence=completed_record(),
                    trusted_scope_approval=scope_context()["trusted_approval"])
        self.assertEqual(recover(run, live, now=NOW)["checks"]["ci"], "pass")
        task = live["task"]
        foreign_url = {**task, "issue_url": "https://linear.app/another-workspace/issue/TEST-1"}
        wrong_members = [{**task, "membership": {**task["membership"], field: COMMENT_ID}}
                         for field in task["membership"]]
        for conflict in [foreign_url, *wrong_members]:
            with self.subTest(conflict=conflict):
                result = recover(run, {**live, "task": conflict}, mode="resume", now=NOW)
                self.assert_read_only(result)
                self.assertEqual((result["action"], result["reason"]), ("hold", "task_conflict"))
                self.assertNotIn("checks", result)
        result = recover(run, {**live, "linear_workspace_url": "https://linear.app/another-workspace"}, now=NOW)
        self.assertEqual(result["reason"], "target_changed")
        self.assertNotIn("checks", result)

    def test_ac01_resume_holds_until_exact_independent_authority_is_verified(self):
        run, live = fixture("create_comment")
        self.assertEqual(recover(run, live, mode="resume", now=NOW)["action"], "prepare_operator_recheck")
        for change in ({"revoked": True}, {"operation_key": "d" * 64}, {"parent_comment_id": None},
                       {"intent_fingerprint": "d" * 64},
                       {"approved_at": (NOW + timedelta(seconds=1)).isoformat()}, {"base_sha": "d" * 40},
                       {"target": {**run["target"], "repo_id": REPO_ID + 1}}):
            with self.subTest(change=change):
                result = recover(run, {**live, "authorization": {**live["authorization"], **change}},
                                 mode="resume", now=NOW)
                self.assert_read_only(result)
                self.assertEqual((result["action"], result["reason"]), ("hold", "authority_unverified"))
        self.assertEqual(recover(run, {**live, "authorization": None}, mode="resume", now=NOW)["reason"],
                         "authority_unverified")
        self.assertEqual(recover(run, live, now=NOW)["action"], "report_status")

    def test_ac02_same_operation_is_reused_after_loss_and_temporary_invisibility(self):
        for kind in ("create_issue", "create_pr", "create_comment"):
            with self.subTest(kind=kind):
                run, live = fixture(kind)
                provider = FakeProvider()
                intended = run["operation"]["key"]
                self.assertNotEqual(intended, operation_key(run, kind, run["operation"]["sequence"] + 1))
                provider.refresh_lookup(live)
                self.assertEqual(recover(run, live, mode="resume", now=NOW)["action"], "prepare_operator_recheck")
                # The operator stores possible dispatch before sending to the provider.
                run["operation"]["outcome"] = "unknown"
                with self.assertRaises(TimeoutError):
                    provider.lose_response_after_accepting(run)
                run = json.loads(json.dumps(run))
                old_intent = deepcopy(run)
                old_intent["operation"]["outcome"] = "intent"
                for _ in range(2):
                    provider.refresh_lookup(live, visible=False)
                    delayed = recover(run, live, mode="resume", now=NOW)
                    self.assert_read_only(delayed)
                    self.assertEqual((delayed["reason"], delayed["operation_key"]), ("operation_unknown", intended))
                    self.assertEqual(recover(old_intent, live, mode="resume", now=NOW)["reason"],
                                     "operation_unknown")
                provider.refresh_lookup(live)
                recovered = recover(run, {**live, "authorization": None}, mode="resume", now=NOW)
                self.assert_read_only(recovered)
                self.assertEqual((recovered["action"], recovered["operation_outcome"], recovered["operation_key"]),
                                 ("reuse_verified_object", "confirmed", intended))
                # Seeing the same ID twice is not two results, and no retry is sent.
                live["lookup"]["candidates"] *= 2
                self.assertEqual(recover(run, live, now=NOW)["operation_object"], recovered["operation_object"])
                before_send = deepcopy(run)
                before_send["operation"]["outcome"] = "intent"
                self.assertEqual(recover(before_send, live, now=NOW)["action"], "reuse_verified_object")
                self.assertEqual(provider.send_calls, 1)

    def test_ac02_mismatched_and_multiple_candidates_stay_on_hold(self):
        for kind in ("create_issue", "create_pr", "create_comment"):
            with self.subTest(kind=kind):
                run, live = fixture(kind)
                match = _candidate(run)
                wrong_marker = {**match, "marker": match["marker"] + "-other"}
                wrong_repository = {**match, "target": {**match["target"], "repo_id": REPO_ID + 1}}
                second = deepcopy(match)
                if kind == "create_issue":
                    second["target"]["issue_id"] = COMMENT_ID
                elif kind == "create_pr":
                    second["object"]["number"] = 2
                else:
                    second["object"]["comment_id"] = ISSUE_ID
                for rows in ([wrong_marker], [wrong_repository], [match, second], [{**match, "object": None}]):
                    live["lookup"]["candidates"] = rows
                    result = recover(run, live, mode="resume", now=NOW)
                    self.assert_read_only(result)
                    self.assertEqual((result["action"], result["reason"]), ("hold", "operation_conflict"))
                live["lookup"].update(complete=False, candidates=[match])
                self.assertEqual(recover(run, live, now=NOW)["reason"], "operation_unknown")
        run, live = fixture("create_comment")
        wrong_parent = _candidate(run)
        wrong_parent["object"]["parent_comment_id"] = None
        live["lookup"]["candidates"] = [wrong_parent]
        self.assertEqual(recover(run, live, now=NOW)["reason"], "operation_conflict")
        live["lookup"].update(key="d" * 64, candidates=[])
        self.assertEqual(recover(run, live, now=NOW)["reason"], "operation_unknown")

    def test_ac02_copied_marker_cannot_replace_issue_or_comment_intent(self):
        for kind in ("create_issue", "create_comment"):
            with self.subTest(kind=kind):
                run, live = fixture(kind)
                run["operation"]["outcome"] = "unknown"
                observed = _candidate(run)
                same_marker_other_intent = _candidate(run, content="Unrelated private message")
                self.assertEqual(same_marker_other_intent["marker"], observed["marker"])
                self.assertEqual(same_marker_other_intent["target"], observed["target"])
                self.assertNotEqual(same_marker_other_intent["intent_fingerprint"], observed["intent_fingerprint"])
                for candidate in (same_marker_other_intent, {**observed, "intent_fingerprint": None}):
                    live["lookup"]["candidates"] = [candidate]
                    result = recover(run, live, mode="resume", now=NOW)
                    self.assert_read_only(result)
                    self.assertEqual((result["action"], result["reason"]), ("hold", "operation_conflict"))
                    self.assertNotIn("operation_object", result)
                live["lookup"]["candidates"] = [observed]
                result = recover(run, live, mode="resume", now=NOW)
                self.assertEqual(result["operation_outcome"], "confirmed")
                evidence = json.dumps({"candidate": observed, "result": result})
                self.assertNotIn("Example private message", evidence)
                self.assertNotIn(REQUEST_ID, evidence)
                self.assertNotIn(COMMENT_NONCE, evidence)

    def test_ac02_missing_private_request_and_existing_pr_cannot_offer_a_duplicate(self):
        run, live = fixture("create_issue")
        run["request_id"] = None
        self.assertEqual(recover(run, live, mode="resume", now=NOW)["reason"], "operation_identity_lost")
        run, live = fixture()
        live["pr"] = _pr(run)
        self.assertEqual(recover(run, live, mode="resume", now=NOW)["reason"], "operation_unknown")
        run["pr_number"] = 1
        live["pr"] = None
        live["lookup"]["candidates"] = [_candidate(run)]
        self.assertEqual(recover(run, live, mode="resume", now=NOW)["reason"], "provider_unknown")
        live["pr"] = {**_pr(run), "number": 2}
        self.assertEqual(recover(run, live, now=NOW)["reason"], "pr_conflict")
        live["pr"] = {**_pr(run), "issue_id": COMMENT_ID}
        self.assertEqual(recover(run, live, now=NOW)["reason"], "pr_conflict")

    def test_ac02_private_request_is_not_needed_after_exact_issue_attachment(self):
        run, live = fixture("create_issue")
        candidate = _candidate(run)
        run.update(request_id=None, issue_key="TEST-1", target=candidate["target"])
        run["operation"].update(outcome="confirmed", object_id=ISSUE_ID)
        live["target"] = candidate["target"]
        live["task"] = _task(candidate["target"], "fixture-version-3")
        live["lookup"]["candidates"] = [candidate]
        self.assertEqual(recover(run, live, now=NOW)["operation_object"]["id"], ISSUE_ID)

    def test_ac03_distinct_drift_and_provider_unknown_preserve_last_known_time(self):
        for profile in ("managed", "worker-only"):
            run, live = fixture(profile=profile)
            self.assertEqual(recover(run, live, now=NOW)["pack"]["profile"], profile)
            scope = approved_scope()
            scope["criteria"][0]["text"] = "Changed acceptance condition"
            for change, reason in (({"head_sha": "d" * 40}, "head_changed"),
                                   ({"scope_description": description(scope)}, "scope_changed"),
                                   ({"pack": {**run["pack"], "sha256": "d" * 64}}, "pack_changed"),
                                   ({"active_claim": "different-session"}, "foreign_claim"),
                                   ({"base_sha": "d" * 40}, "base_changed"),
                                   ({"target": {**run["target"], "repo_id": REPO_ID + 1}}, "target_changed"),
                                   ({"providers_verified": False}, "provider_unknown"),
                                   ({"observed_at": (NOW - timedelta(minutes=6)).isoformat()}, "provider_unknown")):
                with self.subTest(profile=profile, reason=reason):
                    result = recover(run, {**live, **change}, now=NOW)
                    self.assert_read_only(result)
                    self.assertEqual(result["action"], "hold")
                    self.assertEqual(result["reason"], reason)
                    self.assertEqual(result["last_verified_at"], run["last_verified"]["observed_at"])
        self.assertEqual(recover(run, None, now=NOW)["status"], "unknown")
        self.assertEqual(recover(run, {**live, "observed_at": "2026-12-14T08:00:00"}, now=NOW)["reason"],
                         "provider_unknown")

    def test_ac04_stop_and_terminal_phase_do_not_become_a_new_handoff(self):
        run, live = fixture()
        live["boundary"].update(stopped=True, fix_cycles_used=2)
        stale = recover(run, live, mode="resume", now=NOW)
        self.assertEqual((stale["status"], stale["reason"], stale["action"]), ("stopped", "boundary_changed", "hold"))
        run.update(stopped=True, fix_cycles_used=2)
        for mode in ("status", "resume"):
            result = recover(run, live, mode=mode, now=NOW)
            self.assert_read_only(result)
            self.assertEqual(result, recover(deepcopy(run), deepcopy(live), mode=mode, now=NOW))
            self.assertEqual((result["status"], result["action"], result["fix_cycles_used"]), ("stopped", "hold", 2))
        live["lookup"]["candidates"] = [_candidate(run)]
        result = recover(run, live, mode="resume", now=NOW)
        self.assertEqual((result["reason"], result["operation_outcome"]), ("stopped", "confirmed"))
        run["stopped"] = live["boundary"]["stopped"] = False
        live["lookup"]["candidates"] = []
        live["task"]["phase"] = "Done"
        self.assertEqual(recover(run, live, mode="resume", now=NOW)["reason"], "phase_hold")

    def test_ac03_unusable_provider_json_preserves_unknown_and_sticky_stop_in_cli(self):
        run, _ = fixture()
        run.update(stopped=True, fix_cycles_used=2)
        with tempfile.TemporaryDirectory() as clean:
            checkpoint, observations = Path(clean) / "run.json", Path(clean) / "provider-read.json"
            checkpoint.write_text(json.dumps(run))
            command = [sys.executable, str(ROOT / "scripts/coordinate.py"), str(checkpoint), "--recover-run",
                       str(observations), "--recovery-mode", "resume"]
            for provider_bytes in (None, b'{malformed', b'{"schema_version":1,"schema_version":1}',
                                   b'\xff', b'{"not_json":NaN}'):
                with self.subTest(provider_bytes=provider_bytes):
                    if provider_bytes is not None:
                        observations.write_bytes(provider_bytes)
                    result = json.loads(subprocess.run(command, cwd=clean, text=True, capture_output=True,
                                                        check=True).stdout)
                    self.assert_read_only(result)
                    self.assertEqual((result["status"], result["reason"], result["action"]),
                                     ("unknown", "provider_unknown", "hold"))
                    self.assertEqual(result["last_verified_at"], run["last_verified"]["observed_at"])
                    self.assertIs(result["stopped"], True)
                    self.assertEqual(result["fix_cycles_used"], 2)

    def test_invalid_operation_cannot_change_identity_or_promote_without_object_id(self):
        run, live = fixture()
        for edit in ({"key": "d" * 64}, {"sequence": True}, {"outcome": "confirmed"}, {"kind": []}):
            invalid = {**run, "operation": {**run["operation"], **edit}}
            result = recover(invalid, live, now=NOW)
            self.assert_read_only(result)
            self.assertEqual(result["reason"], "invalid_checkpoint")
            self.assertTrue(result["errors"])
        self.assertEqual(recover({**run, "schema_version": True}, live, now=NOW)["reason"], "invalid_checkpoint")


if __name__ == "__main__":
    unittest.main()
