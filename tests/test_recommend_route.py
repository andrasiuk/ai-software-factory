from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from install_skills import install
from recommend_route import recommend
from scope import scope_digest
from select_role import digest, resolve


NOW = datetime(2026, 12, 14, 11, 0, tzinfo=timezone.utc)
ORIGIN = "https://github.com/example-org/synthetic-app.git"


def settings(profile, model="fixture-model", effort="medium"):
    return {"model": model, "reasoning_effort": effort, "profile": profile}


def capability(profile, model="fixture-model", effort="medium", access="included"):
    return {"settings": settings(profile, model, effort), "available": True, "access": access}


def fixture(role="backend-developer", root=ROOT, pin=None, head="a" * 40):
    target = {"repo_id": 75001, "base_ref": "main"}
    membership = {key: str(UUID(int=offset)) for offset, key in enumerate(
        ("linear_workspace_id", "linear_team_id", "linear_project_id", "issue_id"), start=1,
    )}
    target.update(membership)
    scope = {
        "objective": "Validate synthetic data before saving it.",
        "in_scope": ["Validate an existing field."],
        "out_of_scope": ["Change the storage design."],
        "criteria": [{"id": "T01", "text": "Missing values leave storage unchanged.", "required": True}],
        "decisions": ["ADR-0001@v1"],
    }
    checksum = scope_digest(scope)
    selected = resolve(root, role, application_only=pin is not None, approved_manifest_sha256=pin)
    checkpoint = selected["checkpoint"]
    binding = {
        "target": target, "scope_hash": checksum["scope_hash"], "head_sha": head,
        "checkout_id": checkpoint["target_id"], "run_id": "fixture-run", "host": "fixture-host",
        "role": role, "role_version": selected["role_version"],
        "pack_sha256": pin if pin else checkpoint["registry_sha256"],
        "instruction_sha256": checkpoint["instruction_sha256"],
    }
    route = {
        "schema_version": 1, "target_mode": "application" if pin else "factory",
        "run_id": binding["run_id"], "host": binding["host"],
        "task": {"change_type": "api", "complexity": "routine", "requirements_clear": True,
                 "design_accepted": True, "material_risk": False},
        "scope_context": {
            "verified_target": deepcopy(target), "head_sha": head,
            "scope_description": "```factory-scope-v1\n" + json.dumps(scope) + "\n```\n",
            "trusted_approval": {"target": deepcopy(target), "scope_digest": checksum,
                                 "approved_at": "2026-12-14T10:50:00Z",
                                 "evidence_ref": "fixture-scope-receipt", "revoked": False},
        },
        "observation": {
            "binding": binding, "verified": True, "evidence_id": "fixture-host-receipt",
            "observed_at": "2026-12-14T10:59:00Z", "execution": "idle", "active_claim": None,
            "stopped": False, "escalation_used": False, "corrections_used": 0,
            "capabilities": [capability("FAST", effort="low"), capability("STANDARD"),
                             capability("DEEP", "fixture-deep", "high")],
        },
    }
    if pin:
        route["application_binding"] = {
            "approved": {"origin": ORIGIN, "target": deepcopy(target), "manifest_sha256": pin,
                         "checkout_id": binding["checkout_id"]},
            "observed": {"target": deepcopy(target), "issue_membership": membership},
        }
        route["branch"] = "topic"
    policy = {
        "schema_version": 1, "binding": deepcopy(binding), "verified": True, "revoked": False,
        "evidence_id": "fixture-approved-policy", "approved_at": "2026-12-14T10:51:00Z",
        "enabled": True, "max_corrections": 2,
        "allowlist": deepcopy([entry["settings"] for entry in route["observation"]["capabilities"]]),
    }
    return route, policy


class RoutingTests(unittest.TestCase):
    def assert_hold(self, route, policy, reason=None, **options):
        result = recommend(route, policy, now=NOW, **options)
        self.assertEqual(result["action"], "hold")
        self.assertIsNone(result["recommended"])
        self.assertIsNone(result["escalation"])
        if reason is not None:
            self.assertEqual(result["reason"], reason)
        return result

    def test_technology_routes_keep_the_same_quality_gates(self):
        for change, role, complexity, risk, expected in (
            ("ui", "frontend-developer", "mechanical", False, settings("FAST", effort="low")),
            ("api", "backend-developer", "routine", False, settings("STANDARD")),
            ("vertical_slice", "fullstack-developer", "routine", False, settings("STANDARD")),
            ("integration", "backend-developer", "mechanical", False, settings("DEEP", "fixture-deep", "high")),
            ("infrastructure", "devops-engineer", "routine", True, settings("DEEP", "fixture-deep", "high")),
        ):
            with self.subTest(change=change):
                route, policy = fixture(role)
                route["task"].update(change_type=change, complexity=complexity, material_risk=risk)
                result = recommend(route, policy, now=NOW)
                self.assertEqual((result["action"], result["role"], result["recommended"]),
                                 ("recommend", role, expected))
                self.assertTrue(result["role_version"])
                self.assertTrue(result["role_rationale"])
                self.assertEqual(set(result["omitted_stages"]), {"business-analyst", "solution-architect"})
                self.assertEqual(result["required_gates"],
                                 ["readiness", "tests", "independent_review", "independent_qa", "owner_decision"])
                self.assertFalse(any(result[field] for field in ("dispatch", "remote_write", "authorized")))

    def test_incomplete_or_split_work_names_the_prerequisite_without_settings(self):
        for updates, role, omitted in (
            ({"change_type": "ui", "requirements_clear": False}, "business-analyst", set()),
            ({"change_type": "api", "requirements_clear": False}, "business-analyst", set()),
            ({"change_type": "integration", "design_accepted": False}, "solution-architect", {"business-analyst"}),
            ({"change_type": "split"}, "tech-lead", {"business-analyst", "solution-architect"}),
        ):
            with self.subTest(updates=updates):
                route, policy = fixture()
                route["task"].update(updates)
                result = recommend(route, policy, now=NOW)
                self.assertEqual((result["action"], result["role"]), ("needs_prerequisite", role))
                self.assertEqual(set(result["omitted_stages"]), omitted)
                self.assertIsNone(result["recommended"])

    def test_policy_default_off_and_verified_existing_route(self):
        route, policy = fixture()
        self.assert_hold(route, None, "automatic_selection_disabled")
        policy["enabled"] = False
        self.assert_hold(route, policy, "automatic_selection_disabled")
        route["observation"]["existing_route"] = {
            "verified": True, "evidence_id": "fixture-existing-policy", "settings": settings("STANDARD"),
        }
        self.assertEqual(recommend(route, policy, now=NOW)["action"], "retain_existing")
        route["task"]["material_risk"] = True
        self.assert_hold(route, policy, "automatic_selection_disabled")

    def test_exact_tuple_intersection_policy_order_and_separate_observed(self):
        route, policy = fixture()
        route["observation"]["capabilities"] += [capability("STANDARD", "fixture-second"),
                                                 capability("STANDARD", effort="high", access="paid")]
        policy["allowlist"].insert(0, settings("STANDARD", effort="high"))
        policy["allowlist"].insert(1, settings("STANDARD", "fixture-second"))
        route["observation"]["actual_route"] = {
            "verified": True, "evidence_id": "fixture-prior-turn",
            "settings": {"model": "fixture-previous", "reasoning_effort": None, "profile": None},
        }
        result = recommend(route, policy, now=NOW)
        self.assertEqual(result["recommended"], settings("STANDARD", "fixture-second"))
        self.assertEqual(result["observed"],
                         {"model": "fixture-previous", "reasoning_effort": None, "profile": None})
        self.assertEqual(result["evidence"]["observed_settings"], "fixture-prior-turn")
        self.assertRegex(result["binding_sha256"], r"^[a-f0-9]{64}$")
        route["observation"]["capabilities"].reverse()
        self.assertEqual(recommend(route, policy, now=NOW), result)
        route["observation"]["actual_route"]["verified"] = False
        self.assertEqual(recommend(route, policy, now=NOW)["observed"],
                         dict.fromkeys(("model", "reasoning_effort", "profile")))

    def test_unavailable_unknown_paid_and_cross_product_choices_hold(self):
        for value in (None, "paid", "unknown", "unavailable"):
            with self.subTest(value=value):
                route, policy = fixture()
                row = route["observation"]["capabilities"][1]
                row["settings"]["reasoning_effort"] = "other" if value is None else "medium"
                if value in ("paid", "unknown"):
                    row["access"] = value
                if value == "unavailable":
                    row["available"] = False
                self.assert_hold(route, policy, "no_supported_tuple")

    def test_bad_evidence_never_falls_back_to_retain(self):
        for field, replacement in (("observed_at", "2026-12-14T10:54:59Z"),
                                   ("observed_at", "2026-12-14T11:00:01Z"),
                                   ("verified", False), ("binding", {}), ("active_claim", "other"),
                                   ("stopped", True), ("execution", "pending"), ("execution", "unknown")):
            with self.subTest(field=field, replacement=replacement):
                route, policy = fixture()
                live = route["observation"]
                live["existing_route"] = {"verified": True, "evidence_id": "fixture-existing",
                                          "settings": settings("STANDARD")}
                live[field] = replacement
                self.assert_hold(route, policy)
        route, policy = fixture()
        self.assert_hold(route, {**policy, "revoked": True}, "routing_policy_unverified")
        self.assert_hold(route, {**policy, "evidence_id": route["observation"]["evidence_id"]})
        self.assert_hold(route, {**policy, "enabled": 1}, "routing_policy_unverified")
        route["observation"]["capabilities"].append(deepcopy(route["observation"]["capabilities"][1]))
        self.assert_hold(route, policy, "host_capabilities_unverified")

    def test_scope_and_exact_routing_binding_refuse_transplants(self):
        for field in ("host", "run_id", "head_sha", "scope_hash", "role_version", "pack_sha256",
                      "checkout_id", "instruction_sha256", "target"):
            with self.subTest(field=field):
                route, policy = fixture()
                policy["binding"][field] = "other"
                self.assert_hold(route, policy, "routing_policy_unverified")
        route, policy = fixture()
        route["scope_context"]["scope_description"] = route["scope_context"]["scope_description"].replace(
            "before saving", "after saving",
        )
        self.assert_hold(route, policy)
        route, policy = fixture()
        route["scope_context"]["trusted_approval"]["revoked"] = True
        self.assert_hold(route, policy)

    def test_escalation_is_traceable_and_does_not_consume_or_reset_limits(self):
        route, policy = fixture()
        live = route["observation"]
        live["existing_route"] = {"verified": True, "evidence_id": "fixture-existing",
                                  "settings": settings("STANDARD")}
        live["escalation_signal"] = {"verified": True, "kind": "new_risk", "evidence_id": "fixture-risk",
                                     "independent_failure_ids": []}
        pristine = deepcopy((route, policy))
        first = recommend(route, policy, now=NOW)
        self.assertEqual(first["action"], "propose_escalation")
        self.assertEqual(first["recommended"], settings("DEEP", "fixture-deep", "high"))
        self.assertEqual(first["escalation"]["prior_settings"], settings("STANDARD"))
        self.assertEqual(first["escalation"]["trigger_evidence_id"], "fixture-risk")
        self.assertEqual(first["escalation"]["remaining_corrections"], 2)
        self.assertEqual((route, policy), pristine)
        live["escalation_signal"]["evidence_id"] = "fixture-another-risk"
        self.assertEqual(recommend(route, policy, now=NOW)["escalation"]["id"], first["escalation"]["id"])
        for field, value in (("corrections_used", 2), ("corrections_used", True), ("escalation_used", True),
                             ("execution", "running"), ("active_claim", "occupied"), ("stopped", True)):
            with self.subTest(field=field, value=value):
                changed = deepcopy(route)
                changed["observation"][field] = value
                self.assert_hold(changed, policy)

    def test_repeated_error_needs_distinct_failures_and_a_settled_outcome(self):
        route, policy = fixture()
        live = route["observation"]
        live["execution"] = "failed"
        self.assert_hold(route, policy, "failed_outcome_requires_reassessment")
        live["escalation_signal"] = {"verified": True, "kind": "repeated_error", "evidence_id": "fixture-error",
                                     "independent_failure_ids": ["fixture-first", "fixture-first"]}
        live["existing_route"] = {"verified": True, "evidence_id": "fixture-existing",
                                  "settings": settings("STANDARD")}
        self.assert_hold(route, policy, "escalation_not_eligible")
        live["escalation_signal"]["independent_failure_ids"][1] = "fixture-second"
        self.assertEqual(recommend(route, policy, now=NOW)["reason"], "repeated_error")
        live["execution"] = "idle"
        self.assert_hold(route, policy, "escalation_not_eligible")
        live["execution"] = "failed"
        live["capabilities"][-1]["access"] = "paid"
        self.assert_hold(route, policy, "no_supported_escalation_tuple")

    def test_policy_and_host_ids_cannot_attest_actual_or_existing_settings(self):
        for reserved in ("policy", "host", "scope"):
            with self.subTest(reserved=reserved):
                route, policy = fixture()
                live = route["observation"]
                reused = {
                    "policy": policy["evidence_id"], "host": live["evidence_id"],
                    "scope": route["scope_context"]["trusted_approval"]["evidence_ref"],
                }[reserved]
                live["actual_route"] = {"verified": True, "evidence_id": reused,
                                        "settings": settings("DEEP", "fixture-actual", "high")}
                result = recommend(route, policy, now=NOW)
                self.assertEqual(result["action"], "recommend")
                self.assertEqual(result["observed"], dict.fromkeys(("model", "reasoning_effort", "profile")))
                self.assertIsNone(result["evidence"]["observed_settings"])
                del live["actual_route"]
                policy["enabled"] = False
                live["existing_route"] = {"verified": True, "evidence_id": reused,
                                          "settings": settings("STANDARD")}
                self.assert_hold(route, policy, "automatic_selection_disabled")

    def test_conflicting_optional_receipts_cannot_attest_two_different_facts(self):
        route, policy = fixture()
        live = route["observation"]
        live["existing_route"] = {"verified": True, "evidence_id": "fixture-route",
                                  "settings": settings("STANDARD")}
        live["actual_route"] = {"verified": True, "evidence_id": "fixture-route",
                                "settings": settings("DEEP", effort="high")}
        policy["enabled"] = False
        result = self.assert_hold(route, policy, "automatic_selection_disabled")
        self.assertIsNone(result["evidence"]["observed_settings"])
        live["actual_route"]["evidence_id"] = "fixture-turn"
        result = recommend(route, policy, now=NOW)
        self.assertEqual(result["action"], "retain_existing")
        self.assertEqual(result["observed"], settings("DEEP", effort="high"))

    def test_policy_and_host_ids_cannot_prove_risk_or_repeated_failure(self):
        route, policy = fixture()
        live = route["observation"]
        live["execution"] = "failed"
        live["existing_route"] = {"verified": True, "evidence_id": "fixture-existing",
                                  "settings": settings("STANDARD")}
        live["escalation_signal"] = signal = {
            "verified": True, "kind": "new_risk", "evidence_id": policy["evidence_id"],
            "independent_failure_ids": [],
        }
        self.assert_hold(route, policy, "escalation_not_eligible")
        signal.update(kind="repeated_error", evidence_id="fixture-risk",
                      independent_failure_ids=[policy["evidence_id"], live["evidence_id"]])
        self.assert_hold(route, policy, "escalation_not_eligible")
        signal["independent_failure_ids"] = ["fixture-first-failure", "fixture-second-failure"]
        result = recommend(route, policy, now=NOW)
        self.assertEqual(result["action"], "propose_escalation")
        self.assertEqual(result["recommended"], settings("DEEP", "fixture-deep", "high"))

    def test_pinned_app_route_cannot_substitute_an_uninstalled_role(self):
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            def git(*args):
                return subprocess.check_output(["git", "-C", str(app), *args], text=True).strip()

            git("init", "--quiet", "-b", "topic")
            git("remote", "add", "origin", ORIGIN)
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "commit", "--quiet", "--allow-empty", "-m", "Synthetic baseline")
            install(app, ["backend-developer", "code-reviewer", "qa-engineer"])
            manifest = app / ".factory/manifest.json"
            route, policy = fixture(root=app, pin=digest(manifest.read_bytes()), head=git("rev-parse", "HEAD"))
            self.assertEqual(recommend(route, policy, target=app, now=NOW)["action"], "recommend")
            self.assert_hold(route, policy, "role_or_pins_unavailable")
            route["task"]["change_type"] = "ui"
            result = self.assert_hold(route, policy, "role_or_pins_unavailable", target=app)
            self.assertEqual(result["role"], "frontend-developer")
            self.assertIsNone(result["role_version"])
            route["task"]["change_type"] = "api"
            route["branch"] = "other"
            self.assert_hold(route, policy, "role_or_pins_unavailable", target=app)
            route["branch"] = "topic"
            qa = app / ".factory/prompts/qa-engineer.md"
            original = qa.read_bytes()
            qa.write_bytes(original + b"\nChanged synthetic QA instructions.\n")
            self.assert_hold(route, policy, "role_or_pins_unavailable", target=app)
            qa.write_bytes(original)
            path = app / ".factory/prompts/backend-developer.md"
            path.write_text(path.read_text() + "\nUnapproved synthetic change.\n")
            self.assert_hold(route, policy, "role_or_pins_unavailable", target=app)

    def test_cli_malformed_private_arguments_have_no_partial_advice(self):
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory) / "snapshot.json"
            snapshot.write_text('{"schema_version":1,"schema_version":2,"note":"private synthetic"}')
            execution = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/recommend_route.py"),
                                        str(snapshot)], text=True, capture_output=True, check=False)
            self.assertEqual(execution.returncode, 1)
            self.assertEqual(json.loads(execution.stdout)["action"], "hold")
            self.assertFalse(execution.stderr)
            for private_text in (str(snapshot), "private synthetic"):
                self.assertNotIn(private_text, execution.stdout)


if __name__ == "__main__":
    unittest.main()
