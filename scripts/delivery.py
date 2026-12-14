"""Plan one bounded delivery step from a retained run and fresh observations."""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import re

from ci_evidence import full_sha
from gates import assess, independent_worker
from run_recovery import recover

DEVELOPERS = {"backend-developer", "frontend-developer", "fullstack-developer", "devops-engineer"}
_STAGES = {"implementation", "implementation_failed", "review", "qa", "correction", "owner_decision"}
_PHASES = {
    "implementation": ("Ready for Development", "In Progress"),
    "correction": ("Changes Requested", "In Progress"),
    "review": ("Code Review",),
    "qa": ("QA Testing",),
}
_CHECKPOINT_FIELDS = {"schema_version", "execution_mode", "run", "stage", "implementation_role",
                      "pending", "implementation", "review", "qa", "failure", "max_corrections"}
_BINDING_FIELDS = ("run_id", "target", "repository", "pack", "scope_hash", "branch", "base_sha", "head_sha",
                   "stop_at", "fix_cycles_used", "stopped")
_GRANT_FIELDS = {*_BINDING_FIELDS, "schema_version", "actor", "execution_mode", "verified", "revoked",
                 "allowed_effects", "roles", "max_corrections", "evidence_ref", "approved_at"}
_LAUNCH_FIELDS = {"key", "role", "role_version", "channel", "worker", "session", "stop_requested"}
_RECEIPT_FIELDS = {"key", "role", "role_version", "channel", "worker", "session", "head_sha",
                   "status", "verified", "evidence_ref"}
_LAUNCH_CLAIM_FIELDS = {"key", "role", "role_version", "channel", "worker", "session", "head_sha",
                        "verified", "evidence_ref"}
_RECEIPT_STATUS = {"running", "passed", "failed", "stopped", "refused", "unknown"}
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:+-]{0,127}")
_REFERENCE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_./:+#-]{0,511}")
_KEY = re.compile(r"[a-f0-9]{64}")


def _mapping(value, fields):
    return isinstance(value, dict) and value.keys() == fields


def _match(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _timestamp(value):
    try:
        date = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return date if date.tzinfo is not None else None


def _role(checkpoint):
    if checkpoint["stage"] == "review":
        return "code-reviewer"
    if checkpoint["stage"] == "qa":
        return "qa-engineer"
    return checkpoint["implementation_role"]


def _key(checkpoint, role, version):
    run = checkpoint["run"]
    identity = ["factory-delivery-launch-v1", checkpoint["execution_mode"], checkpoint["stage"], role, version,
                {field: run[field] for field in _BINDING_FIELDS if field != "stopped"}]
    return sha256(json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _actor_valid(worker, session):
    return _match(_TOKEN, worker) and _match(_TOKEN, session)


def _receipt_shape(receipt):
    return (_mapping(receipt, _RECEIPT_FIELDS) and receipt["verified"] is True
            and _match(_KEY, receipt["key"]) and _match(_TOKEN, receipt["role"])
            and _match(_TOKEN, receipt["role_version"]) and receipt["channel"] in ("host", "manual")
            and isinstance(receipt["status"], str) and receipt["status"] in _RECEIPT_STATUS
            and full_sha(receipt["head_sha"]) and _match(_REFERENCE, receipt["evidence_ref"]))


def _accepted_receipt(receipt, role):
    return (_receipt_shape(receipt) and receipt["status"] == "passed" and receipt["role"] == role
            and _actor_valid(receipt["worker"], receipt["session"]))


def _checkpoint_valid(checkpoint):
    if not (_mapping(checkpoint, _CHECKPOINT_FIELDS) and type(checkpoint["schema_version"]) is int
            and checkpoint["schema_version"] == 1 and checkpoint["execution_mode"] in ("simulated", "operator")
            and isinstance(checkpoint["stage"], str) and checkpoint["stage"] in _STAGES
            and isinstance(checkpoint["implementation_role"], str) and checkpoint["implementation_role"] in DEVELOPERS
            and isinstance(checkpoint["run"], dict) and type(checkpoint["max_corrections"]) is int
            and 0 <= checkpoint["max_corrections"] <= 2):
        return False
    run = checkpoint["run"]
    if not (run.get("issue_key") and full_sha(run.get("head_sha")) and run.get("stop_at") == "ready_to_request_merge"
            and run.get("branch") not in ("main", "master")
            and type(run.get("fix_cycles_used")) is int and 0 <= run["fix_cycles_used"] <= checkpoint["max_corrections"]):
        return False
    pending = checkpoint["pending"]
    if pending is not None:
        if not (_mapping(pending, _LAUNCH_FIELDS) and _match(_KEY, pending["key"])
                and pending["role"] == _role(checkpoint) and _match(_TOKEN, pending["role_version"])
                and pending["channel"] in ("host", "manual") and type(pending["stop_requested"]) is bool):
            return False
        has_actor = _actor_valid(pending["worker"], pending["session"])
        if has_actor and run.get("worker_ref") != pending["worker"]:
            return False
        if not has_actor and (pending["worker"] is not None or pending["session"] is not None or pending["stop_requested"]):
            return False
        if pending["stop_requested"] and run.get("stopped") is not True:
            return False
        if checkpoint["stage"] in ("implementation_failed", "owner_decision"):
            return False
    for field, role in (("implementation", checkpoint["implementation_role"]),
                        ("review", "code-reviewer"), ("qa", "qa-engineer")):
        if checkpoint[field] is not None and not _accepted_receipt(checkpoint[field], role):
            return False
    stage, failure = checkpoint["stage"], checkpoint["failure"]
    if stage in ("implementation_failed", "correction"):
        if (not _receipt_shape(failure) or failure["status"] != "failed" or (run.get("stopped") is not True and failure["head_sha"] != run["head_sha"])
                or not _actor_valid(failure["worker"], failure["session"])):
            return False
    elif failure is not None:
        return False
    return ((stage in ("implementation", "implementation_failed") or checkpoint["implementation"] is not None)
            and (stage not in ("qa", "owner_decision") or checkpoint["review"] is not None)
            and (stage != "owner_decision" or checkpoint["qa"] is not None))


def _allowed(grant, checkpoint, observations, effect, role, version):
    run = checkpoint["run"]
    if not (_mapping(grant, _GRANT_FIELDS) and type(grant["schema_version"]) is int and grant["schema_version"] == 1
            and grant["actor"] == "project-manager" and grant["verified"] is True and grant["revoked"] is False
            and grant["execution_mode"] == checkpoint["execution_mode"] and _match(_REFERENCE, grant["evidence_ref"])
            and isinstance(grant["allowed_effects"], list)
            and all(value in ("launch", "stop") for value in grant["allowed_effects"])
            and effect in grant["allowed_effects"] and isinstance(grant["roles"], dict)
            and grant["roles"].get(role) == version
            and type(grant["max_corrections"]) is int and grant["max_corrections"] == checkpoint["max_corrections"]):
        return False
    approved, observed = _timestamp(grant["approved_at"]), _timestamp(observations["observed_at"])
    return (approved is not None and observed is not None and approved <= observed
            and all(type(grant[field]) is type(run[field]) and grant[field] == run[field]
                    for field in _BINDING_FIELDS))


def _host_support(checkpoint, observations, effect):
    host = observations.get("delivery_host")
    if (not _mapping(host, {"execution_mode", "verified", "launch", "stop", "evidence_ref"})
            or host["execution_mode"] != checkpoint["execution_mode"] or host["verified"] is not True
            or not _match(_REFERENCE, host["evidence_ref"]) or type(host[effect]) is not bool):
        return None
    return host[effect]


def _gate_context(run, observations):
    task = observations["task"]
    return {
        "verified_target": run["target"],
        "task_reference": {"repository": run["repository"], "issue_id": task["issue_key"],
                           "issue_url": task["issue_url"], "issue_revision": task["issue_revision"]},
        "head_sha": run["head_sha"],
        "scope_description": observations["scope_description"],
        "trusted_approval": observations.get("trusted_scope_approval"),
        "pr_evidence": observations.get("pr_evidence"),
    }


def _quality_actor(record, field, receipt):
    if not isinstance(record, dict) or receipt is None:
        return False
    if field == "implementation":
        witness = {"worker": record.get("implementation_worker"), "session": record.get("implementation_session"),
                   "head_sha": record.get("head_sha"), "evidence_ref": receipt["evidence_ref"]}
    else:
        witness = record.get(field)
        if not isinstance(witness, dict):
            return False
        witness = {**witness, "evidence_ref": witness.get("evidence")}
    return all(witness.get(key) == receipt[key] for key in ("worker", "session", "head_sha", "evidence_ref"))


def _independent(checkpoint, receipt):
    if checkpoint["stage"] not in ("review", "qa"):
        return True
    implementer = checkpoint["implementation"]
    return independent_worker(receipt["worker"], receipt["session"], {
        "implementation_worker": implementer["worker"],
        "implementation_session": implementer["session"],
        "review": checkpoint["review"],
    }, after_review=checkpoint["stage"] == "qa")


def _historical_launch_claim(observations, receipt, launch_head):
    """Match distinct, verified historical claim evidence to a fast result."""
    claim = observations.get("launch_claim")
    return (_mapping(claim, _LAUNCH_CLAIM_FIELDS) and claim["verified"] is True
            and claim["head_sha"] == launch_head and _match(_REFERENCE, claim["evidence_ref"])
            and claim["evidence_ref"] != receipt["evidence_ref"]
            and all(claim[field] == receipt[field] for field in ("key", "role", "role_version", "channel",
                                                               "worker", "session")))


def _bound_receipt(checkpoint, observations):
    launch, receipt = checkpoint["pending"], observations.get("worker_readback")
    if launch is None or not _receipt_shape(receipt):
        return None
    if any(receipt[key] != launch[key] for key in ("key", "role", "role_version", "channel")):
        return None
    status, run = receipt["status"], checkpoint["run"]
    if status in ("refused", "unknown"):
        if (launch["worker"] is None and receipt["worker"] is None and receipt["session"] is None
                and receipt["head_sha"] == run["head_sha"]):
            return receipt
        return None
    if not _actor_valid(receipt["worker"], receipt["session"]) or not _independent(checkpoint, receipt):
        return None
    if launch["worker"] is not None:
        if any(receipt[key] != launch[key] for key in ("worker", "session")):
            return None
    elif status != "running" and not _historical_launch_claim(observations, receipt, run["head_sha"]):
        return None
    if status == "passed" and checkpoint["stage"] in ("implementation", "correction"):
        if checkpoint["stage"] == "correction" and receipt["head_sha"] == run["head_sha"]:
            return None
    elif receipt["head_sha"] != run["head_sha"]:
        return None
    return receipt


def _launch_gate(checkpoint, observations, recovery):
    stage, run = checkpoint["stage"], checkpoint["run"]
    if observations["task"]["phase"] not in _PHASES[stage]:
        return "phase_not_ready"
    record = observations.get("quality_evidence")
    if stage in ("review", "qa") and not _quality_actor(record, "implementation", checkpoint["implementation"]):
        return "implementation_readback_mismatch"
    if stage == "qa" and not _quality_actor(record, "review", checkpoint["review"]):
        return "review_readback_mismatch"
    checks = recovery.get("checks", {})
    if stage in ("review", "qa") and checks.get("ci") != "pass":
        return "current_gate_unverified"
    if stage == "qa" and checks.get("review") != "pass":
        return "current_gate_unverified"
    gate = {"review": "review", "qa": "qa"}.get(stage, "ready")
    if assess(record, gate, _gate_context(run, observations))["errors"]:
        return "current_gate_unverified"
    return None


def _role_packet(role_resolver, role, run, observations):
    try:
        packet = role_resolver(role, run, observations)
    except (OSError, ValueError, UnicodeError, RecursionError):
        return None
    if not isinstance(packet, dict) or packet.get("role") != role or not _match(_TOKEN, packet.get("role_version")):
        return None
    return packet


def _prepare_launch(result, checkpoint, observations, grant, role_resolver):
    run, stage = checkpoint["run"], checkpoint["stage"]
    if observations["active_claim"] is not None:
        return _hold(result, "claim_in_use")
    reason = _launch_gate(checkpoint, observations, result["recovery"])
    if reason is not None:
        return _hold(result, reason)
    role = _role(checkpoint)
    packet = _role_packet(role_resolver, role, run, observations)
    if packet is None:
        return _hold(result, "role_or_pins_unavailable")
    version = packet["role_version"]
    if not _allowed(grant, checkpoint, observations, "launch", role, version):
        return _hold(result, "execution_authority_unverified")
    limit = checkpoint["max_corrections"]
    if stage == "correction" and run["fix_cycles_used"] >= limit:
        return _hold(result, "correction_limit_reached")
    support = _host_support(checkpoint, observations, "launch")
    if support is None:
        return _hold(result, "launch_support_unknown")
    if stage == "correction":
        run["fix_cycles_used"] += 1
    channel = "host" if support else "manual"
    pending = {"key": _key(checkpoint, role, version), "role": role, "role_version": version, "channel": channel,
               "worker": None, "session": None, "stop_requested": False}
    checkpoint["pending"] = pending
    return _launch_permit(result, checkpoint, observations, packet, pending)


def _permit_binding(checkpoint, observations):
    run, task = checkpoint["run"], observations["task"]
    return {"run_id": run["run_id"], "target": run["target"], "repository": run["repository"],
            "scope_hash": run["scope_hash"], "branch": run["branch"], "base_sha": run["base_sha"],
            "head_sha": run["head_sha"], "issue_url": task["issue_url"], "issue_revision": task["issue_revision"],
            "stage": checkpoint["stage"]}


def _launch_permit(result, checkpoint, observations, packet, pending):
    permit = {**pending, **packet, **_permit_binding(checkpoint, observations)}
    return _step(result, checkpoint, "request_worker" if pending["channel"] == "host" else "manual_handoff",
                 "launch_intent_recorded", permit=permit)

def _hold(result, reason):
    result["reason"] = reason
    return result


def _step(result, checkpoint, action, reason, **details):
    result.update(action=action, reason=reason, checkpoint=checkpoint, **details)
    return result


def _release_terminal_worker(checkpoint, observations, receipt):
    checkpoint["pending"] = None
    checkpoint["run"].update(worker_ref=None, last_verified={
        "observed_at": observations["observed_at"], "evidence_ref": receipt["evidence_ref"]})


def _observe_launch(result, checkpoint, observations, grant, receipt, role_resolver, mode):
    run, pending = checkpoint["run"], checkpoint["pending"]
    claim = observations["active_claim"]
    if receipt is None or receipt["status"] == "unknown":
        if run["stopped"] and pending["worker"] is not None and claim == pending["worker"]:
            return _prepare_stop(result, checkpoint, observations, grant, mode)
        return _hold(result, "launch_or_result_unknown")
    status = receipt["status"]
    if status == "refused":
        if claim is not None:
            return _hold(result, "claim_in_use")
        if run["stopped"]:
            checkpoint["pending"] = None
            return _step(result, checkpoint, "stopped", "launch_refusal_observed")
        if pending["channel"] != "host":
            return _hold(result, "manual_handoff_refused")
        role, version = pending["role"], pending["role_version"]
        if not _allowed(grant, checkpoint, observations, "launch", role, version):
            return _hold(result, "execution_authority_unverified")
        reason = _launch_gate(checkpoint, observations, result["recovery"])
        if reason is not None:
            return _hold(result, reason)
        packet = _role_packet(role_resolver, role, run, observations)
        if packet is None or packet["role_version"] != version:
            return _hold(result, "role_or_pins_unavailable")
        pending["channel"] = "manual"
        return _launch_permit(result, checkpoint, observations, packet, pending)
    if status == "running":
        if claim != receipt["worker"]:
            return _hold(result, "launch_claim_unverified")
        pending.update(worker=receipt["worker"], session=receipt["session"])
        if run["stopped"]:
            return _prepare_stop(result, checkpoint, observations, grant, mode)
        return _step(result, checkpoint, "observe_worker", "launch_confirmed", receipt=receipt)
    if claim is not None:
        return _hold(result, "wait_for_claim_release")
    if run["stopped"] or status == "stopped":
        run["stopped"] = True
        if result["recovery"].get("pr_number") is not None:
            run["pr_number"] = result["recovery"]["pr_number"]
        _release_terminal_worker(checkpoint, observations, receipt)
        return _step(result, checkpoint, "stopped", "worker_termination_observed", receipt=receipt)
    stage = checkpoint["stage"]
    if status == "failed":
        if observations["task"]["phase"] not in (*_PHASES[stage], "Changes Requested"):
            return _hold(result, "phase_not_ready")
        _release_terminal_worker(checkpoint, observations, receipt)
        checkpoint["failure"] = receipt
        if stage == "implementation":
            checkpoint["stage"] = "implementation_failed"
            return _step(result, checkpoint, "hold", "implementation_reconciliation_required", receipt=receipt)
        checkpoint["stage"] = "correction"
        if run["fix_cycles_used"] >= checkpoint["max_corrections"]:
            return _step(result, checkpoint, "hold", "correction_limit_reached", receipt=receipt)
        reason = "correction_failed" if stage == "correction" else "defect_observed"
        return _step(result, checkpoint, "changes_requested", reason, receipt=receipt)
    record = observations.get("quality_evidence")
    phase = observations["task"]["phase"]
    if stage in ("implementation", "correction"):
        if phase not in ("In Progress", "Code Review") or result["recovery"].get("pr_number") is None:
            return _hold(result, "exact_replacement_pr_unverified")
        run["pr_number"] = result["recovery"]["pr_number"]
        checkpoint.update(implementation=receipt, review=None, qa=None, failure=None, stage="review")
    else:
        checks = result["recovery"].get("checks", {})
        if phase not in _PHASES[stage] and not (stage == "qa" and phase == "Ready to Merge"):
            return _hold(result, "phase_not_ready")
        if checks.get(stage) != "pass" or not _quality_actor(record, stage, receipt):
            return _hold(result, "current_gate_unverified")
        checkpoint[stage] = receipt
        checkpoint["stage"] = "qa" if stage == "review" else "owner_decision"
    _release_terminal_worker(checkpoint, observations, receipt)
    return _step(result, checkpoint, "await_current_evidence", "worker_result_observed", receipt=receipt)


def _prepare_stop(result, checkpoint, observations, grant, mode):
    pending = checkpoint["pending"]
    support = _host_support(checkpoint, observations, "stop")
    if pending["stop_requested"]:
        return _step(result, checkpoint, "observe_worker", "stop_outcome_unknown")
    if support is not True:
        return _step(result, checkpoint, "observe_worker", "stop_unsupported" if support is False else "stop_support_unknown")
    if mode != "stop" or not _allowed(grant, checkpoint, observations, "stop", pending["role"], pending["role_version"]):
        return _step(result, checkpoint, "observe_worker", "stop_authority_unverified")
    pending["stop_requested"] = True
    permit = {key: pending[key] for key in ("key", "worker", "session", "role", "role_version")}
    permit.update(_permit_binding(checkpoint, observations))
    return _step(result, checkpoint, "request_worker_stop", "stop_intent_recorded", permit=permit)


def _owner_boundary(result, checkpoint, observations):
    if observations["active_claim"] is not None:
        return _hold(result, "claim_in_use")
    record = observations.get("quality_evidence")
    checks = result["recovery"].get("checks", {})
    if observations["task"]["phase"] != "Ready to Merge":
        return _hold(result, "await_ready_state")
    if not all(checks.get(name) == "pass" for name in ("ci", "review", "qa")):
        return _hold(result, "current_gate_unverified")
    if not all(_quality_actor(record, name, checkpoint[name]) for name in ("implementation", "review", "qa")):
        return _hold(result, "worker_readback_mismatch")
    return _step(result, checkpoint, "owner_merge_decision", "verified_open_reviewed_pr",
                 evidence={"pr_url": record["pr_url"], "head_sha": checkpoint["run"]["head_sha"],
                           "ci": checks["ci_run_url"], "review": record["review"]["evidence"],
                           "qa": record["qa"]["evidence"]})


def advance(checkpoint, observations, grant, *, role_resolver, mode="status", now=None):
    """Return one offline action and its private checkpoint, never a dispatch."""
    result = {"schema_version": 1, "target_mode": "bounded_delivery", "action": "hold", "authorized": False,
              "dispatch": False, "remote_write": False, "errors": []}
    if not _checkpoint_valid(checkpoint) or mode not in ("status", "execute", "stop"):
        result["errors"].append("valid bounded delivery checkpoint and mode required")
        return _hold(result, "invalid_checkpoint")
    result.update(checkpoint=checkpoint, execution_mode=checkpoint["execution_mode"])
    state = deepcopy(checkpoint)
    run = state["run"]
    now = datetime.now(timezone.utc) if now is None else now
    live = observations
    receipt = _bound_receipt(state, live) if mode != "status" and isinstance(live, dict) else None
    if receipt and receipt["status"] not in ("unknown", "refused"):
        run["worker_ref"] = receipt["worker"]
        if receipt["status"] == "passed" and state["stage"] in ("implementation", "correction"):
            run["head_sha"] = receipt["head_sha"]
    recovery = recover(run, live, mode="status", now=now)
    result["recovery"] = recovery
    pending = state["pending"]
    if pending is not None and not recovery.get("errors"):
        if pending["key"] != _key(checkpoint, pending["role"], pending["role_version"]):
            result["errors"].append("pending worker key differs from the retained delivery binding")
            return _hold(result, "invalid_checkpoint")
    if recovery.get("errors"):
        result["errors"].extend(recovery["errors"])
        return _hold(result, "invalid_run_checkpoint")
    if mode == "stop" or recovery["stopped"]:
        state["run"]["stopped"] = True
        result["checkpoint"] = {**checkpoint, "run": {**checkpoint["run"], "stopped": True}}
    if recovery["status"] not in ("observed", "stopped") or "task" not in recovery:
        return _hold(result, recovery["reason"])
    if run["operation"] is not None and recovery["operation_outcome"] != "confirmed":
        return _hold(result, "reconcile_pending_provider_operation")
    if mode == "status":
        return _step(result, result["checkpoint"], "report_status", "read_only_observation")
    if state["pending"] is not None:
        return _observe_launch(result, state, live, grant, receipt, role_resolver, mode)
    if run["worker_ref"] is not None:
        return _hold(result, "retained_worker_unreconciled")
    if run["stopped"]:
        return _step(result, state, "stopped", "no_worker_to_stop")
    if state["stage"] == "owner_decision":
        return _owner_boundary(result, state, live)
    if state["stage"] == "implementation_failed":
        return _hold(result, "implementation_reconciliation_required")
    return _prepare_launch(result, state, live, grant, role_resolver)
