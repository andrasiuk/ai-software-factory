"""Drive one bounded delivery through the public CLI with a counted fake host."""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bootstrap_project import bootstrap
from coordinate import _delivery_role
from delivery import _gate_context, advance
from gates import assess
from select_role import checkout_id
from test_gates import HEAD, JOB, RUN, completed_record, pr_observation, scope_context
from test_run_recovery import NOW, ROOT, _pr, fixture

_ROLES = {name: "1.2.0" for name in ("backend-developer", "code-reviewer", "qa-engineer")}
_BOUNDARY = ("run_id", "stop_at", "fix_cycles_used", "stopped")


def fixture_ci(head, *, base=None, number=1, checkout=None):
    """Prepare a fresh coherent synthetic workflow and test checkout."""
    observation = pr_observation(head, base) if base is not None else pr_observation(head)
    suffix = int(head[:2], 16)
    run_id, job_id = RUN + suffix, JOB + suffix
    checkout = checkout or sha256(f"fixture checkout {head} {base} {number}".encode()).hexdigest()[:40]
    observation.update(linked_pr_number=number)
    observation["pr"].update(number=number, test_merge_sha=checkout)
    observation["run"].update(id=run_id, latest_applicable_id=run_id)
    observation["attempt"].update(run_id=run_id)
    observation["attempt"]["job"].update(id=job_id, run_id=run_id)
    observation["checkout"]["sha"] = checkout
    observation["capture"]["job_id"] = job_id
    observation["capture"]["record"].update(pr_number=number, run_id=run_id, checkout_sha=checkout)
    return observation


class SyntheticSession:
    def __init__(self, *, now=NOW):
        run, self.live = fixture(now=now, profile="factory")
        run.update(operation=None, worker_ref=None, request_id=None)
        run["pack"]["sha256"] = sha256((ROOT / "agents/registry.yaml").read_bytes()).hexdigest()
        self.state = {
            "schema_version": 1, "execution_mode": "simulated", "run": run, "stage": "implementation",
            "implementation_role": "backend-developer", "max_corrections": 2,
            "pending": None, "implementation": None, "review": None, "qa": None, "failure": None,
        }
        self.live.update(pack=deepcopy(run["pack"]), quality_evidence=completed_record(),
                         trusted_scope_approval=scope_context()["trusted_approval"],
                         delivery_host={"execution_mode": "simulated", "verified": True, "launch": True,
                                        "stop": True, "evidence_ref": "fixture:capability-readback"})
        self.live["task"]["phase"] = "Ready for Development"
        self.live.pop("authorization")
        self.live.pop("lookup")
        self.now = now
        self.launches = []
        self.pr_creates = []
        self.stop_calls = []
        self.merges = []

    def boundary(self):
        return {key: self.state["run"][key] for key in _BOUNDARY}

    def grant(self, *, stop=False):
        run = self.state["run"]
        binding = {key: deepcopy(run[key]) for key in (
            "run_id", "target", "repository", "pack", "scope_hash", "branch", "base_sha", "head_sha",
            "stop_at", "fix_cycles_used", "stopped")}
        if stop:
            binding["stopped"] = True
        return {**binding, "schema_version": 1, "actor": "project-manager", "execution_mode": "simulated",
                "verified": True, "revoked": False, "allowed_effects": ["launch", "stop"], "roles": _ROLES,
                "max_corrections": self.state["max_corrections"], "evidence_ref": "fixture:explicit-pm-grant",
                "approved_at": self.now.isoformat()}

    def observations(self):
        return {**deepcopy(self.live), "boundary": self.boundary()}

    def step(self, *, mode="execute", grant=True, keep=True, resolver=None, **changes):
        if grant is True:
            grant = self.grant(stop=mode == "stop")
        observations = {**self.observations(), **changes}
        if resolver is None:
            def resolver(role, run, live):
                return _delivery_role(role, run, live, None)
        result = advance(self.state, observations, grant, role_resolver=resolver, mode=mode, now=self.now)
        if keep:
            self.state = deepcopy(result["checkpoint"])
        return result

    def request_worker(self, permit, *, worker=None, session=None):
        """Apply a retained permit only inside this fake host, never in the runner."""
        self.launches.append((permit["stage"], permit["key"], permit["channel"]))
        receipt = self.worker_readback(
            permit, status="running", worker=worker or f"fixture-worker-{len(self.launches)}",
            session=session or f"fixture-session-{len(self.launches)}")
        historical_claim = {key: value for key, value in receipt.items() if key != "status"}
        historical_claim["evidence_ref"] = f"fixture:historical-claim:{permit['key'][:12]}"
        self.live.update(worker_readback=receipt, active_claim=receipt["worker"], launch_claim=historical_claim)
        if permit["stage"] in ("implementation", "correction"):
            self.live["task"]["phase"] = "In Progress"

    @staticmethod
    def worker_readback(permit, *, status, worker, session):
        receipt = {key: permit[key] for key in ("key", "role", "role_version", "channel", "head_sha")}
        return {**receipt, "worker": worker, "session": session, "status": status, "verified": True,
                "evidence_ref": f"fixture:{status}:{permit['key'][:12]}"}

    def refuse(self, permit):
        self.live["worker_readback"] = self.worker_readback(permit, status="refused", worker=None, session=None)

    def complete(self, *, status="passed", head=None):
        current = self.live["worker_readback"]
        receipt = {**current, "status": status, "head_sha": head or current["head_sha"],
                   "evidence_ref": f"fixture:{status}:{current['key'][:12]}"}
        self.live.update(active_claim=None, worker_readback=receipt)
        stage = self.state["stage"]
        record = self.live["quality_evidence"]
        if status != "passed":
            return
        if stage in ("implementation", "correction"):
            if self.live["pr"] is None:
                self.pr_creates.append(1)
            head = receipt["head_sha"]
            observation = fixture_ci(head)
            self.live.update(head_sha=head, pr={**_pr(self.state["run"]), "head_sha": head,
                                               "test_merge_sha": observation["checkout"]["sha"]},
                             pr_evidence=observation)
            record.update(head_sha=head, implementation_worker=receipt["worker"],
                          implementation_session=receipt["session"])
            record["tests"].update(head_sha=head,
                                   evidence=f"https://github.com/test/fixture/actions/runs/{observation['run']['id']}")
            record.pop("review", None)
            record.pop("qa", None)
        else:
            binding = {"target": record["target"], "scope_digest": record["scope_digest"]}
            record[stage] = {"passed": True, "head_sha": receipt["head_sha"], "evidence": receipt["evidence_ref"],
                             "worker": receipt["worker"], "session": receipt["session"], **binding}
            if stage == "qa":
                record["qa"]["criteria"] = [{"id": "AC-1", "status": "pass", "evidence": "fixture:actual-check"},
                                             {"id": "AC-2", "status": "not_run", "reason": "Optional check"}]

    def request_stop(self, permit):
        self.stop_calls.append((permit["key"], permit["worker"], permit["session"]))


class DeliveryTests(unittest.TestCase):
    def assert_action(self, result, action, reason=None):
        self.assertEqual(result["action"], action, result)
        if reason is not None:
            self.assertEqual(result["reason"], reason)
        self.assertEqual(result["execution_mode"], "simulated")
        self.assertEqual(result["errors"], [])
        for field in ("authorized", "dispatch", "remote_write"):
            self.assertIs(result[field], False)

    def start_worker(self, session, step=None):
        step = step or session.step
        result = step()
        self.assert_action(result, "request_worker")
        self.assertNotIn("receipt", result)
        session.request_worker(result["permit"])
        observed = step()
        self.assert_action(observed, "observe_worker", "launch_confirmed")
        self.assertEqual(observed["receipt"]["worker"], session.live["active_claim"])
        self.assertEqual(observed["receipt"]["session"], session.live["worker_readback"]["session"])

    def cli_step(self, session, directory, *, mode="execute", target=None):
        files = [Path(directory) / f"{name}.json" for name in ("delivery", "observations", "grant")]
        data = (session.state, session.observations(), session.grant(stop=mode == "stop"))
        for path, value in zip(files, data):
            path.write_text(json.dumps(value))
        before = [path.read_bytes() for path in files]
        cmd = [sys.executable, str(ROOT / "scripts/coordinate.py"), str(files[0]),
               "--delivery-step", str(files[1]), "--delivery-authority", str(files[2]), "--delivery-mode", mode]
        if target is not None:
            cmd.extend(("--target", str(target)))
        process = subprocess.run(cmd, cwd=directory, text=True, capture_output=True, check=True)
        self.assertEqual(before, [path.read_bytes() for path in files])
        result = json.loads(process.stdout)
        session.state = deepcopy(result["checkpoint"])
        return result

    def test_ac01_public_cli_completes_one_pr_after_a_real_fixture_correction(self):
        session = SyntheticSession(now=datetime.now(timezone.utc))
        with tempfile.TemporaryDirectory() as working:
            def step():
                return self.cli_step(session, working)
            self.start_worker(session, step)
            session.complete(head=HEAD)
            self.assert_action(step(), "await_current_evidence")
            session.live["task"]["phase"] = "Code Review"
            self.start_worker(session, step)
            session.complete(status="failed")
            self.assert_action(step(), "changes_requested")
            session.live["task"]["phase"] = "Changes Requested"
            self.start_worker(session, step)
            same_pr = session.live["pr"]["number"]
            session.complete(head="f" * 40)
            self.assert_action(step(), "await_current_evidence")
            session.live["task"]["phase"] = "Code Review"
            self.start_worker(session, step)
            session.complete()
            self.assert_action(step(), "await_current_evidence")
            session.live["task"]["phase"] = "QA Testing"
            self.start_worker(session, step)
            session.complete()
            self.assert_action(step(), "await_current_evidence")
            self.assert_action(step(), "hold", "await_ready_state")
            session.live["task"]["phase"] = "Ready to Merge"
            result = step()
            self.assert_action(result, "owner_merge_decision")
            self.assertEqual(result["evidence"]["head_sha"], "f" * 40)
            self.assertEqual(result["evidence"]["pr_url"], "https://github.com/test/fixture/pull/1")
            self.assertEqual(session.live["pr"]["number"], same_pr)
            self.assertEqual(session.pr_creates, [same_pr])
            self.assertEqual([stage for stage, _, _ in session.launches],
                             ["implementation", "review", "correction", "review", "qa"])
            self.assertEqual(len({key for _, key, _ in session.launches}), 5)
            self.assertEqual(len({result["evidence"][name] for name in ("ci", "review", "qa")}), 3)
            self.assertEqual(session.merges, [])

    def test_ac02_fast_terminal_result_requires_an_independent_historical_claim(self):
        session = SyntheticSession()
        proposal = session.step()
        self.assert_action(proposal, "request_worker")
        session.request_worker(proposal["permit"])
        session.complete(head="f" * 40)
        claim = session.live["launch_claim"]
        wrong_claims = (None, {**claim, "verified": False},
                        {**claim, "evidence_ref": session.live["worker_readback"]["evidence_ref"]},
                        *({**claim, key: "unrelated"} for key in ("key", "role", "role_version", "channel", "worker",
                                                                "session", "head_sha")))
        for invalid in wrong_claims:
            self.assert_action(session.step(launch_claim=invalid), "hold")
            self.assertIsNone(session.state["pending"]["worker"])
        current_claim = session.live["worker_readback"]["worker"]
        self.assert_action(session.step(active_claim=current_claim), "hold", "wait_for_claim_release")
        self.assert_action(session.step(active_claim="foreign-worker"), "hold", "foreign_claim")
        session.state = json.loads(json.dumps(session.state))
        result = session.step()
        self.assert_action(result, "await_current_evidence", "worker_result_observed")
        self.assertEqual(result["receipt"]["status"], "passed")
        self.assertEqual(result["receipt"]["session"], claim["session"])
        self.assertEqual(session.state["run"]["head_sha"], "f" * 40)
        self.assertIsNone(session.state["pending"])
        self.assertEqual(len(session.launches), 1)

    def test_ac02_imported_unresolved_worker_cannot_be_replaced_without_verified_terminal_evidence(self):
        session = SyntheticSession()
        session.state["run"]["worker_ref"] = "previous-worker"
        self.assert_action(session.step(), "hold", "retained_worker_unreconciled")
        stopped = session.step(mode="stop")
        self.assert_action(stopped, "hold", "retained_worker_unreconciled")
        self.assertTrue(stopped["checkpoint"]["run"]["stopped"])
        self.assertEqual(session.launches, [])

    def test_ac02_no_fabricated_worker_for_denials_missing_roles_or_pending_launch(self):
        session = SyntheticSession()
        for change in (None, {**session.grant(), "revoked": True}, {**session.grant(), "actor": "developer"},
                       {**session.grant(), "head_sha": "f" * 40}, {**session.grant(), "max_corrections": 1}):
            self.assert_action(session.step(grant=change), "hold", "execution_authority_unverified")
        self.assert_action(session.step(active_claim="somebody-else"), "hold", "foreign_claim")
        self.assert_action(session.step(resolver=lambda *_: {}), "hold", "role_or_pins_unavailable")
        unknown_host = {**session.live["delivery_host"], "launch": None}
        self.assert_action(session.step(delivery_host=unknown_host), "hold", "launch_support_unknown")
        ready = session.step()
        self.assert_action(ready, "request_worker")
        permit = ready["permit"]
        self.assert_action(session.step(), "hold", "launch_or_result_unknown")
        session.refuse(permit)
        foreign = {**session.live["worker_readback"], "key": "1" * 64}
        self.assert_action(session.step(worker_readback=foreign), "hold", "launch_or_result_unknown")
        self.assert_action(session.step(active_claim="somebody-else"), "hold", "foreign_claim")
        manual = session.step()
        self.assert_action(manual, "manual_handoff")
        self.assertIsNone(manual["permit"]["worker"])
        self.assertNotIn("receipt", manual)
        self.assertEqual(manual["permit"]["key"], permit["key"])
        self.assert_action(session.step(), "hold", "launch_or_result_unknown")
        session.request_worker(manual["permit"])
        recorded = session.step()
        self.assert_action(recorded, "observe_worker", "launch_confirmed")
        self.assertEqual(recorded["receipt"]["channel"], "manual")

    def test_ac03_bad_current_evidence_never_launches_and_two_corrections_are_persistent(self):
        session = SyntheticSession()
        self.start_worker(session)
        session.complete()
        self.assert_action(session.step(), "await_current_evidence")
        session.live["task"]["phase"] = "Code Review"
        first_quality = deepcopy(session.live["quality_evidence"])
        first_ci = deepcopy(session.live["pr_evidence"])
        for index, head in enumerate(("e" * 40, "f" * 40), start=1):
            self.start_worker(session)
            session.complete(status="failed")
            self.assert_action(session.step(), "changes_requested")
            session.live["task"]["phase"] = "Changes Requested"
            previous = json.loads(json.dumps(session.state))
            self.start_worker(session)
            current = session.state
            session.state = previous
            self.assert_action(session.step(keep=False, boundary={key: current["run"][key] for key in _BOUNDARY}),
                               "hold", "boundary_changed")
            session.state = current
            self.assertEqual(session.state["run"]["fix_cycles_used"], index)
            session.complete(head=head)
            self.assert_action(session.step(), "await_current_evidence")
            session.live["task"]["phase"] = "Code Review"
            self.assert_action(session.step(pr={**session.live["pr"], "number": 2}), "hold", "pr_conflict")
            self.assert_action(session.step(pr_evidence=first_ci), "hold", "current_gate_unverified")
            self.assert_action(session.step(quality_evidence=first_quality), "hold", "implementation_readback_mismatch")
        self.start_worker(session)
        session.complete(status="failed")
        self.assert_action(session.step(), "hold", "correction_limit_reached")
        session.live["task"]["phase"] = "Changes Requested"
        self.assert_action(session.step(), "hold", "correction_limit_reached")
        self.assertEqual([event[0] for event in session.launches].count("correction"), 2)
        self.assertEqual(session.pr_creates, [1])

    def test_ac03_review_and_qa_refuse_coherent_ci_for_a_different_pr_base_or_test_merge(self):
        session = SyntheticSession(now=datetime.now(timezone.utc))
        self.start_worker(session)
        session.complete()
        self.assert_action(session.step(), "await_current_evidence")
        mismatches = (fixture_ci(HEAD, base="d" * 40), fixture_ci(HEAD, number=2),
                      fixture_ci(HEAD, checkout="d" * 40))
        with tempfile.TemporaryDirectory() as working:
            for stage, phase, gate in (("review", "Code Review", "review"), ("qa", "QA Testing", "qa")):
                session.live["task"]["phase"] = phase
                current_ci = session.live["pr_evidence"]
                current_record = session.live["quality_evidence"]
                for ci in mismatches:
                    session.live["pr_evidence"] = ci
                    record = deepcopy(current_record)
                    record["pr_url"] = f"https://github.com/test/fixture/pull/{ci['linked_pr_number']}"
                    record["tests"]["evidence"] = f"https://github.com/test/fixture/actions/runs/{ci['run']['id']}"
                    session.live["quality_evidence"] = record
                    context = _gate_context(session.state["run"], session.live)
                    self.assertEqual(assess(record, gate, context)["errors"], [])
                    held = self.cli_step(session, working)
                    self.assert_action(held, "hold", "current_gate_unverified")
                    self.assertEqual(held["recovery"]["checks"]["ci"], "unverified")
                    self.assertNotIn("permit", held)
                session.live.update(pr_evidence=current_ci, quality_evidence=current_record)
                self.start_worker(session)
                session.complete()
                self.assert_action(session.step(), "await_current_evidence")
        self.assertEqual(len(session.launches), 3)

    def test_ac03_failed_correction_releases_only_the_verified_terminal_worker_and_spends_one_slot(self):
        session = SyntheticSession()
        self.start_worker(session)
        session.complete()
        self.assert_action(session.step(), "await_current_evidence")
        session.live["task"]["phase"] = "Code Review"
        self.start_worker(session)
        session.complete(status="failed")
        self.assert_action(session.step(), "changes_requested", "defect_observed")
        session.live["task"]["phase"] = "Changes Requested"
        self.start_worker(session)
        worker = session.live["worker_readback"]["worker"]
        session.complete(status="failed")
        self.assert_action(session.step(active_claim=worker), "hold", "wait_for_claim_release")
        self.assertIsNotNone(session.state["pending"])
        failed = session.step()
        self.assert_action(failed, "changes_requested", "correction_failed")
        self.assertEqual(failed["receipt"], session.state["failure"])
        self.assertEqual(session.state["run"]["last_verified"]["evidence_ref"], failed["receipt"]["evidence_ref"])
        self.assertIsNone(session.state["pending"])
        self.assertIsNone(session.state["run"]["worker_ref"])
        self.assertEqual(session.state["run"]["fix_cycles_used"], 1)
        session.state = json.loads(json.dumps(session.state))
        session.live["task"]["phase"] = "Changes Requested"
        self.start_worker(session)
        session.complete(status="failed")
        exhausted = session.step()
        self.assert_action(exhausted, "hold", "correction_limit_reached")
        self.assertEqual(exhausted["receipt"], session.state["failure"])
        self.assertIsNone(session.state["pending"])
        self.assertEqual(session.state["run"]["fix_cycles_used"], 2)
        session.state = json.loads(json.dumps(session.state))
        self.assert_action(session.step(), "hold", "correction_limit_reached")
        self.assertEqual(len([launch for launch in session.launches if launch[0] == "correction"]), 2)

    def test_ac03_initial_implementation_failure_requires_operator_reconciliation(self):
        session = SyntheticSession()
        self.start_worker(session)
        session.complete(status="failed")
        failed = session.step()
        self.assert_action(failed, "hold", "implementation_reconciliation_required")
        self.assertEqual(failed["receipt"], session.state["failure"])
        self.assertIsNone(session.state["pending"])
        self.assert_action(session.step(), "hold", "implementation_reconciliation_required")
        self.assertEqual(len(session.launches), 1)

    def test_ac03_review_and_qa_need_independent_exact_worker_and_session_receipts(self):
        session = SyntheticSession()
        self.start_worker(session)
        session.complete()
        self.assert_action(session.step(), "await_current_evidence")
        session.live["task"]["phase"] = "Code Review"
        permit = session.step()["permit"]
        implementation = session.state["implementation"]
        session.request_worker(permit, session=implementation["session"])
        self.assert_action(session.step(), "hold", "foreign_claim")
        session.request_worker(permit)
        self.assert_action(session.step(), "observe_worker", "launch_confirmed")
        session.complete()
        evidence = deepcopy(session.live["quality_evidence"])
        evidence["review"]["head_sha"] = "e" * 40
        self.assert_action(session.step(quality_evidence=evidence), "hold", "current_gate_unverified")
        self.assert_action(session.step(), "await_current_evidence")
        session.live["task"]["phase"] = "QA Testing"
        permit = session.step()["permit"]
        session.request_worker(permit, worker=session.state["review"]["worker"])
        self.assert_action(session.step(), "hold", "foreign_claim")
        session.request_worker(permit)
        self.assert_action(session.step(), "observe_worker", "launch_confirmed")
        session.complete()
        evidence = deepcopy(session.live["quality_evidence"])
        evidence["qa"]["head_sha"] = "e" * 40
        self.assert_action(session.step(quality_evidence=evidence), "hold", "current_gate_unverified")

    def test_ac04_early_terminal_after_stop_does_not_issue_another_effect(self):
        session = SyntheticSession()
        proposal = session.step()
        self.assert_action(proposal, "request_worker")
        held = session.step(mode="stop", grant=None)
        self.assert_action(held, "hold", "launch_or_result_unknown")
        self.assertTrue(session.state["run"]["stopped"])
        session.request_worker(proposal["permit"])
        session.complete(status="stopped")
        self.assert_action(session.step(), "stopped", "worker_termination_observed")
        self.assertTrue(session.state["run"]["stopped"])
        self.assertIsNone(session.state["pending"])
        self.assert_action(session.step(), "stopped", "no_worker_to_stop")
        self.assertEqual(session.stop_calls, [])
        self.assertEqual(len(session.launches), 1)

    def test_ac04_sticky_stop_observes_one_existing_worker_without_relaunch(self):
        session = SyntheticSession()
        self.start_worker(session)
        old_boundary = session.boundary()
        stop = session.step(mode="stop")
        self.assert_action(stop, "request_worker_stop")
        session.request_stop(stop["permit"])
        self.assert_action(session.step(mode="stop"), "observe_worker", "stop_outcome_unknown")
        self.assert_action(session.step(boundary=old_boundary), "hold", "boundary_changed")
        session.complete(status="stopped")
        self.assert_action(session.step(active_claim=session.live["worker_readback"]["worker"]),
                           "hold", "wait_for_claim_release")
        self.assert_action(session.step(), "stopped", "worker_termination_observed")
        self.assert_action(session.step(), "stopped", "no_worker_to_stop")
        self.assertEqual(len(session.stop_calls), 1)
        self.assertEqual(len(session.launches), 1)

    def test_ac04_stop_holds_unknown_unsupported_and_ungranted_attempts(self):
        pending_session = SyntheticSession()
        self.assert_action(pending_session.step(), "request_worker")
        blocked = pending_session.step(mode="stop")
        self.assert_action(blocked, "hold", "launch_or_result_unknown")
        self.assertTrue(blocked["checkpoint"]["run"]["stopped"])
        session = SyntheticSession()
        self.start_worker(session)
        unsupported = {**session.live["delivery_host"], "stop": False}
        self.assert_action(session.step(mode="stop", delivery_host=unsupported), "observe_worker", "stop_unsupported")
        unknown = {**session.live["delivery_host"], "stop": None}
        self.assert_action(session.step(mode="stop", delivery_host=unknown), "observe_worker", "stop_support_unknown")
        self.assert_action(session.step(mode="stop", grant=None), "observe_worker", "stop_authority_unverified")
        self.assert_action(session.step(), "observe_worker", "stop_authority_unverified")
        self.assertEqual(session.stop_calls, [])
        self.assertEqual(len(session.launches), 1)

    def test_application_cli_uses_only_the_approved_named_pack_and_observed_task(self):
        session = SyntheticSession(now=datetime.now(timezone.utc))
        with tempfile.TemporaryDirectory() as working:
            app = bootstrap(Path(working) / "local-app", "local-app", profile="managed")

            def git(*args):
                return subprocess.run(["git", *args], cwd=app, text=True, capture_output=True, check=True).stdout.strip()

            root = session.state["run"]
            origin = "https://github.com/test/fixture.git"
            git("init", "--quiet", "--initial-branch=main")
            git("remote", "add", "origin", origin)
            git("switch", "--quiet", "-c", root["branch"])
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
                "commit", "--quiet", "--allow-empty", "-m", "Synthetic checkout")
            head = git("rev-parse", "HEAD")
            pack = {"profile": "managed", "sha256": sha256((app / ".factory/manifest.json").read_bytes()).hexdigest()}
            root.update(pack=pack, head_sha=head)
            task = session.live["task"]
            reference = {"repository": root["repository"], "issue_id": task["issue_key"],
                         "issue_url": task["issue_url"], "issue_revision": task["issue_revision"]}
            binding = {"approved": {"checkout_id": checkout_id(app), "origin": origin, "target": root["target"],
                                    "manifest_sha256": pack["sha256"]},
                       "observed": {"target": root["target"], "issue_membership": task["membership"],
                                    "task_reference": reference}}
            session.live.update(pack=pack, head_sha=head, application_binding=binding)
            session.live["quality_evidence"]["head_sha"] = head
            manifest = app / ".factory/manifest.json"
            paths = [manifest, *(app / path for path in json.loads(manifest.read_text())["files"])]
            before = {path: path.read_bytes() for path in paths}
            self.assert_action(self.cli_step(session, working, target=app), "hold", "role_or_pins_unavailable")
            session.state["implementation_role"] = "fullstack-developer"
            expected_roles = {**_ROLES, "fullstack-developer": "1.1.0"}
            def grant(*, stop=False):
                return {**SyntheticSession.grant(session, stop=stop), "roles": expected_roles}
            session.grant = grant
            wrong_pack = {**pack, "profile": "worker-only"}
            session.state["run"]["pack"] = wrong_pack
            session.live["pack"] = wrong_pack
            self.assert_action(self.cli_step(session, working, target=app), "hold", "role_or_pins_unavailable")
            session.state["run"]["pack"] = pack
            session.live["pack"] = pack
            self.assert_action(self.cli_step(session, working), "hold", "role_or_pins_unavailable")
            proposal = self.cli_step(session, working, target=app)
            self.assert_action(proposal, "request_worker")
            self.assertEqual(proposal["permit"]["role"], "fullstack-developer")
            self.assertEqual(proposal["permit"]["prompt"], ".factory/prompts/fullstack-developer.md")
            self.assertEqual({path: path.read_bytes() for path in paths}, before)

    def test_status_is_repeatable_and_keeps_private_state_unchanged(self):
        session = SyntheticSession()
        original = deepcopy(session.state)
        first = session.step(mode="status")
        self.assert_action(first, "report_status")
        self.assertEqual(first, session.step(mode="status"))
        self.assertEqual(original, session.state)
        self.assertEqual(session.launches, [])


if __name__ == "__main__":
    unittest.main()
