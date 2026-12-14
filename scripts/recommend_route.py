#!/usr/bin/env python3
"""Recommend an implementation role and settings from private operator evidence."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re

from ci_evidence import full_sha
from gates import read_evidence_json
from handoff_target import resolve_verified_application
from scope import parse_scope, scope_digest, validate_scope_approval, validate_target
from select_role import (
    RoleUnavailable, check_instruction_identity, instruction_bytes, load_registry, resolve,
)

ROOT = Path(__file__).resolve().parents[1]
ROLES = {
    "ui": ("frontend-developer", "The change is limited to the UI with an accepted API."),
    "api": ("backend-developer", "The change stays within the accepted server or data contract."),
    "vertical_slice": ("fullstack-developer", "A bounded result spans UI, API and persistence."),
    "integration": ("backend-developer", "An accepted server integration contract defines the change."),
    "infrastructure": ("devops-engineer", "The change concerns build, CI or approved local runtime."),
    "split": ("tech-lead", "Independently complex UI and API changes need decomposition first."),
}
PROFILES = ("FAST", "STANDARD", "DEEP")
COMPLEXITY = ("mechanical", "routine", "material")
FIELDS = ("model", "reasoning_effort", "profile")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
MAX_AGE_SECONDS = 300


def _fields(value, names):
    return isinstance(value, dict) and value.keys() == set(names.split())


def _token(value):
    return isinstance(value, str) and TOKEN.fullmatch(value) is not None


def _utc(value):
    if not isinstance(value, str):
        raise ValueError("Timestamp must be a string")
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("Timestamp needs an offset")
    return parsed.astimezone(timezone.utc)


def _settings(value, *, partial=False):
    if not isinstance(value, dict) or value.keys() != set(FIELDS):
        raise ValueError("Invalid settings tuple")
    model, effort, profile = (value[field] for field in FIELDS)
    if not ((_token(model) or (partial and model is None))
            and (_token(effort) or (partial and effort is None))
            and (profile in PROFILES or (partial and profile is None))):
        raise ValueError("Invalid settings tuple")
    return model, effort, profile


def _role_plan(task):
    if not (_fields(task, "change_type complexity requirements_clear design_accepted material_risk")
            and isinstance(task["change_type"], str) and task["change_type"] in ROLES
            and task["complexity"] in COMPLEXITY
            and all(type(task[field]) is bool for field in
                    ("requirements_clear", "design_accepted", "material_risk"))):
        raise ValueError("Invalid task facts")
    if not task["requirements_clear"]:
        return "business-analyst", "Clarify the product outcome and criteria first.", {}, None
    omitted = {"business-analyst": "Product behavior and criteria are settled for this scope."}
    if not task["design_accepted"]:
        return "solution-architect", "The relevant contract or design decision is unresolved.", omitted, None
    omitted["solution-architect"] = "The accepted design covers the declared change and risk."
    role, rationale = ROLES[task["change_type"]]
    if role == "tech-lead":
        return role, rationale, omitted, None
    complexity = task["complexity"]
    if task["change_type"] == "integration" or task["material_risk"]:
        complexity = "material"
    return role, rationale, omitted, PROFILES[COMPLEXITY.index(complexity)]


def _select_role(role, route, target):
    if target is None:
        if route.get("target_mode") != "factory" or route.get("application_binding") is not None:
            raise ValueError("Application binding needs its own checkout")
        return resolve(ROOT, role, factory_only=True)
    binding = route.get("application_binding")
    if (route.get("target_mode") != "application" or not _fields(binding, "approved observed")
            or not isinstance(binding["observed"], dict)):
        raise ValueError("Verified application binding required")
    context = route["scope_context"]
    if (binding["observed"].get("target") != context["verified_target"]
            or not full_sha(context["head_sha"]) or not isinstance(route.get("branch"), str)
            or route["branch"] in ("", "main", "master")):
        raise ValueError("Application task binding mismatch")
    return resolve_verified_application(
        target, role, **binding, expected_head=context["head_sha"], expected_branch=route["branch"],
    )


def _verify_quality_roles(route, target):
    root = ROOT if target is None else Path(target).absolute()
    pin = None if target is None else route["application_binding"]["approved"]["manifest_sha256"]
    registry, _, _, manifest = load_registry(
        root, factory_only=target is None, application_only=target is not None, approved_manifest_sha256=pin,
    )
    roles = {role["id"]: role for role in registry["roles"] if role["enabled"]}
    for needed in ("code-reviewer", "qa-engineer"):
        if needed not in roles:
            raise RoleUnavailable("Independent quality role is unavailable")
        role = roles[needed]
        contents, _ = instruction_bytes(root, [registry["shared_contract"], role["prompt"], role["skill"]], manifest)
        check_instruction_identity(role, contents, application=target is not None)


def _verified_binding(route, selected, target, now):
    context = route["scope_context"]
    current = context["verified_target"]
    scope = parse_scope(context["scope_description"])
    approval = context["trusted_approval"]
    validate_scope_approval(scope, current, approval)
    if (_utc(approval["approved_at"]) > now or not full_sha(context["head_sha"])
            or not _token(route["run_id"]) or not _token(route["host"])):
        raise ValueError("Unverified current scope or routing identity")
    checkpoint = selected["checkpoint"]
    pack = (checkpoint["registry_sha256"] if target is None
            else route["application_binding"]["approved"]["manifest_sha256"])
    return {
        "target": current,
        "checkout_id": checkpoint["target_id"],
        "scope_hash": scope_digest(scope)["scope_hash"],
        "head_sha": context["head_sha"],
        "run_id": route["run_id"],
        "host": route["host"],
        "role": selected["role_id"],
        "role_version": selected["role_version"],
        "pack_sha256": pack,
        "instruction_sha256": checkpoint["instruction_sha256"],
    }


def _attests(record, binding):
    if not isinstance(record, dict) or record.get("verified") is not True:
        return False
    claimed = record.get("binding")
    if not isinstance(claimed, dict) or claimed != binding:
        return False
    validate_target(claimed["target"])
    return _token(record.get("evidence_id"))


def _allowed(policy, binding, observed_at):
    if not (_fields(policy, "schema_version binding verified evidence_id approved_at enabled revoked "
                    "allowlist max_corrections")
            and type(policy["schema_version"]) is int and policy["schema_version"] == 1
            and _attests(policy, binding) and type(policy["enabled"]) is bool
            and policy["revoked"] is False and _utc(policy["approved_at"]) <= observed_at
            and type(policy["max_corrections"]) is int and 0 <= policy["max_corrections"] <= 2
            and isinstance(policy["allowlist"], list) and 1 <= len(policy["allowlist"]) <= 64):
        raise ValueError("Unverified routing policy")
    allowed = [_settings(settings) for settings in policy["allowlist"]]
    if len(set(allowed)) != len(allowed):
        raise ValueError("Ambiguous routing policy")
    return allowed


def _available(entries):
    if not isinstance(entries, list) or len(entries) > 128:
        raise ValueError("Invalid host capabilities")
    rows = {}
    for entry in entries:
        if not (_fields(entry, "settings available access") and type(entry["available"]) is bool
                and entry["access"] in ("free", "included", "paid", "unknown")):
            raise ValueError("Invalid host capabilities")
        settings = _settings(entry["settings"])
        if settings in rows:
            raise ValueError("Ambiguous host capabilities")
        rows[settings] = entry["available"] and entry["access"] in ("free", "included")
    return {settings for settings, available in rows.items() if available}


def _independent_evidence(live, policy, scope_ref):
    reserved = {live["evidence_id"], scope_ref}
    if isinstance(policy, dict) and _token(policy.get("evidence_id")):
        reserved.add(policy["evidence_id"])
    uses = Counter()
    for field in ("actual_route", "existing_route", "escalation_signal"):
        receipt = live.get(field)
        if isinstance(receipt, dict) and receipt.get("verified") is True and _token(receipt.get("evidence_id")):
            uses[receipt["evidence_id"]] += 1
            if field == "escalation_signal":
                failures = receipt.get("independent_failure_ids")
                if isinstance(failures, list) and len(failures) <= 2:
                    uses.update(value for value in failures if _token(value))
    return {reference for reference, count in uses.items() if count == 1 and reference not in reserved}


def _observed(receipt, independent):
    unknown = (dict.fromkeys(FIELDS), None)
    if not (_fields(receipt, "verified evidence_id settings") and receipt["verified"] is True
            and _token(receipt["evidence_id"]) and receipt["evidence_id"] in independent):
        return unknown
    try:
        settings = _settings(receipt["settings"], partial=True)
        return dict(zip(FIELDS, settings)), receipt["evidence_id"] if any(settings) else None
    except ValueError:
        return unknown


def _current_route(receipt, permitted, independent):
    if not (_fields(receipt, "verified evidence_id settings") and receipt["verified"] is True
            and _token(receipt["evidence_id"]) and receipt["evidence_id"] in independent):
        return None
    try:
        settings = _settings(receipt["settings"])
    except ValueError:
        return None
    return settings if settings in permitted else None


def _escalation(result, live, policy, binding, permitted, baseline, independent):
    signal = live["escalation_signal"]
    result["reason"] = "escalation_not_eligible"
    if not (_fields(signal, "verified kind evidence_id independent_failure_ids")
            and signal["verified"] is True and _token(signal["evidence_id"])
            and signal["evidence_id"] in independent
            and isinstance(signal["independent_failure_ids"], list)
            and len(signal["independent_failure_ids"]) <= 2
            and all(_token(value) and value in independent for value in signal["independent_failure_ids"])):
        return result
    failures = signal["independent_failure_ids"]
    triggered = ((signal["kind"] == "new_risk" and not failures)
                 or (signal["kind"] == "repeated_error" and live["execution"] == "failed"
                     and len(failures) == 2))
    if (not triggered or not policy["enabled"] or live["escalation_used"]
            or live["corrections_used"] >= policy["max_corrections"] or baseline is None
            or baseline[2] == "DEEP"):
        return result
    deeper = next((settings for settings in permitted if settings[2] == "DEEP"), None)
    if deeper is None:
        result["reason"] = "no_supported_escalation_tuple"
        return result
    # Stable across signal changes while this same run is waiting for a human decision.
    identity = ["factory-routing-escalation-v1", binding["target"], binding["run_id"]]
    escalation_id = sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    result.update(action="propose_escalation", reason=signal["kind"],
                  recommended=dict(zip(FIELDS, deeper)),
                  escalation={"id": escalation_id, "trigger_evidence_id": signal["evidence_id"],
                              "prior_settings": dict(zip(FIELDS, baseline)),
                              "remaining_corrections": policy["max_corrections"] - live["corrections_used"]})
    return result


def recommend(route, policy=None, *, target=None, now=None):
    """Plan a route without using an execution permit or recording a side effect."""
    now = datetime.now(timezone.utc) if now is None else now
    result = {
        "schema_version": 1, "action": "hold", "reason": "routing_facts_unverified",
        "role": None, "role_version": None, "role_rationale": None, "omitted_stages": {},
        "task_profile": None, "recommended": None, "observed": dict.fromkeys(FIELDS),
        "binding_sha256": None,
        "evidence": {"observation": None, "policy": None, "observed_settings": None},
        "escalation": None, "dispatch": False, "remote_write": False, "authorized": False,
        "required_gates": ["readiness", "tests", "independent_review", "independent_qa", "owner_decision"],
    }
    try:
        if not isinstance(route, dict) or type(route.get("schema_version")) is not int or route["schema_version"] != 1:
            return result
        role, rationale, omitted, profile = _role_plan(route["task"])
    except (KeyError, TypeError, ValueError):
        return result
    result.update(role=role, role_rationale=rationale, omitted_stages=omitted, task_profile=profile)
    try:
        selected = _select_role(role, route, target)
        if profile is not None:
            _verify_quality_roles(route, target)
    except (OSError, KeyError, TypeError, ValueError, RecursionError):
        result["reason"] = "role_or_pins_unavailable"
        return result
    result["role_version"] = selected["role_version"]
    if profile is None:
        result.update(action="needs_prerequisite", reason="implementation_context_incomplete")
        return result
    try:
        binding = _verified_binding(route, selected, target, now)
        live = route["observation"]
        if not _attests(live, binding):
            return result
        observed_at = _utc(live["observed_at"])
        if (not 0 <= (now - observed_at).total_seconds() <= MAX_AGE_SECONDS
                or _utc(route["scope_context"]["trusted_approval"]["approved_at"]) > observed_at):
            result["reason"] = "observation_not_current"
            return result
        scope_ref = route["scope_context"]["trusted_approval"]["evidence_ref"]
        if live["evidence_id"] == scope_ref:
            return result
        independent = _independent_evidence(live, policy, scope_ref)
        result["binding_sha256"] = sha256(json.dumps(binding, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        result["evidence"]["observation"] = live["evidence_id"]
        result["observed"], result["evidence"]["observed_settings"] = _observed(live.get("actual_route"), independent)
        if (live["execution"] not in ("idle", "failed") or live["active_claim"] is not None
                or live["stopped"] is not False):
            result["reason"] = "execution_unresolved_or_claim_in_use"
            return result
        if policy is None:
            result["reason"] = "automatic_selection_disabled"
            return result
        result["reason"] = "routing_policy_unverified"
        allowed = _allowed(policy, binding, observed_at)
        if policy["evidence_id"] in (live["evidence_id"], scope_ref):
            return result
        result["evidence"]["policy"] = policy["evidence_id"]
        result["reason"] = "host_capabilities_unverified"
        available = _available(live["capabilities"])
        permitted = [settings for settings in allowed if settings in available]
        baseline = _current_route(live.get("existing_route"), permitted, independent)
        if live.get("escalation_signal") is not None:
            if (type(live.get("escalation_used")) is not bool
                    or type(live.get("corrections_used")) is not int
                    or not 0 <= live["corrections_used"] <= policy["max_corrections"]):
                result["reason"] = "escalation_history_unverified"
                return result
            return _escalation(result, live, policy, binding, permitted, baseline, independent)
        if live["execution"] == "failed":
            result["reason"] = "failed_outcome_requires_reassessment"
            return result
        recommended = next((item for item in permitted if item[2] == profile), None) if policy["enabled"] else None
        if recommended:
            result.update(action="recommend", reason="allowlisted_supported_tuple",
                          recommended=dict(zip(FIELDS, recommended)))
        elif baseline and PROFILES.index(baseline[2]) >= PROFILES.index(profile):
            result.update(action="retain_existing", reason="verified_existing_route",
                          recommended=dict(zip(FIELDS, baseline)))
        else:
            result["reason"] = "no_supported_tuple" if policy["enabled"] else "automatic_selection_disabled"
    except (KeyError, TypeError, ValueError, OverflowError):
        return result
    return result


def _read(path):
    if not path.is_file() or path.stat().st_size > 512 * 1024:
        raise ValueError("Missing or oversized routing evidence")
    return read_evidence_json(path, strict=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Private verified task and host snapshot")
    parser.add_argument("--policy", type=Path, help="Separate approved routing policy")
    parser.add_argument("--target", type=Path, help="Exact bound application checkout")
    args = parser.parse_args()
    try:
        route = _read(args.snapshot)
        policy = _read(args.policy) if args.policy is not None else None
        result = recommend(route, policy, target=args.target)
    except (OSError, ValueError, RecursionError):
        result = recommend(None)
    print(json.dumps(result, indent=2))
    return int(result["action"] == "hold")


if __name__ == "__main__":
    raise SystemExit(main())
