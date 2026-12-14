"""Reconcile a stored Factory run with independently observed facts, offline."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import re
from uuid import UUID

from ci_evidence import full_sha, positive_int
from gates import assess
from pr_evidence import REPOSITORY, correlate, run_url
from scope import parse_scope, scope_digest, validate_target

_MAX_AGE = timedelta(minutes=5)
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:+-]{0,127}")
_REFERENCE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_./:+#-]{0,511}")
_GIT_REF = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]{0,199}")
_ISSUE_KEY = re.compile(r"[A-Z][A-Z0-9_]*-[1-9][0-9]*")
_WORKSPACE_URL = re.compile(r"https://linear\.app/[A-Za-z0-9_-]+")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_FINGERPRINT_FIELDS = {"create_issue": ("title", "description"), "create_comment": ("body",)}
_KINDS = _FINGERPRINT_FIELDS.keys() | {"create_pr"}
_OUTCOMES = {"intent", "unknown", "confirmed"}
_BOUNDARY_FIELDS = {"run_id", "stop_at", "fix_cycles_used", "stopped"}
_TARGET_FIELDS = {"repo_id", "linear_workspace_id", "linear_team_id", "linear_project_id", "issue_id", "base_ref"}
_MEMBERSHIP_FIELDS = {"issue_id", "linear_workspace_id", "linear_team_id", "linear_project_id"}
_TASK_FIELDS = {"issue_key", "issue_url", "issue_revision", "phase", "membership"}
_PHASES = frozenset({"Backlog", "Analysis", "Requirements Review", "Ready for Development", "In Progress",
                    "Changes Requested", "Code Review", "QA Testing", "Ready to Merge", "Done", "Blocked", "Cancelled"})
_WRITE_HOLDS = {"Done", "Blocked", "Cancelled", "Ready to Merge"}
_PR_FIELDS = {"number", "issue_id", "base_repository_id", "head_repository_id", "base_ref", "branch", "head_sha",
              "base_sha", "test_merge_sha"}
_RUN_FIELDS = {"schema_version", "run_id", "request_id", "repository", "target", "linear_workspace_url",
               "issue_key", "scope_hash", "pack",
               "worker_ref", "branch", "base_sha", "head_sha", "pr_number", "operation", "last_verified",
               "stop_at", "fix_cycles_used", "stopped"}
_OPERATION_FIELDS = {"kind", "sequence", "key", "outcome", "object_id", "parent_comment_id", "intent_fingerprint"}
_AUTHORITY_FIELDS = {"target", "scope_hash", "pack", "branch", "base_sha", "head_sha", "operation_key",
                     "parent_comment_id", "intent_fingerprint", "evidence_ref", "approved_at", "revoked"}


def _match(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _fields(value, expected):
    return isinstance(value, dict) and value.keys() == expected


def _versioned(value):
    return isinstance(value, dict) and type(value.get("schema_version")) is int and value["schema_version"] == 1


def _uuid(value):
    try:
        return isinstance(value, str) and str(UUID(value)) == value
    except ValueError:
        return False


def _target(value):
    if not _fields(value, _TARGET_FIELDS) or not _match(_GIT_REF, value.get("base_ref")):
        return False
    try:
        # Before the first issue exists all other target fields still have the same contract.
        validate_target({**value, "issue_id": value["issue_id"] if value["issue_id"] is not None
                         else value["linear_project_id"]})
    except ValueError:
        return False
    return True


def _pack(value):
    return (_fields(value, {"profile", "sha256"}) and value["profile"] in ("factory", "managed", "worker-only")
            and _match(_SHA256, value["sha256"]))


def _time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None and parsed.utcoffset() == timedelta(0) else None


def _digest(parts):
    encoded = json.dumps(parts, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def request_fingerprint(kind, intent, private_nonce):
    """Commit to normalized issue or comment intent without exposing content or a nonce."""
    fields = _FINGERPRINT_FIELDS.get(kind) if isinstance(kind, str) else None
    if (fields is None or not isinstance(intent, dict) or not _uuid(private_nonce)
            or any(not isinstance(intent.get(field), str) for field in fields)):
        raise ValueError("request fingerprints require a normalized issue or comment and a private nonce")
    return _digest(["factory-request-v1", kind, private_nonce, intent])


def operation_key(run, kind, sequence):
    """Derive a stable marker key without putting the private request ID in provider text."""
    target = run["target"]
    request_id = None
    if kind == "create_issue":
        target = {**target, "issue_id": None}
        request_id = run["request_id"]
        if request_id is None:
            return None
    parts = ["factory-operation-v1", run["run_id"], kind, sequence, target, request_id]
    if kind in _FINGERPRINT_FIELDS:
        operation = run["operation"]
        parts.extend((operation["intent_fingerprint"], operation["parent_comment_id"]))
    return _digest(parts)


def _operation_valid(run):
    op = run["operation"]
    bound = run["target"]["issue_id"] is not None
    if op is None:
        return bound
    if not _fields(op, _OPERATION_FIELDS):
        return False
    kind, sequence, outcome = op["kind"], op["sequence"], op["outcome"]
    if (not isinstance(kind, str) or kind not in _KINDS or not isinstance(outcome, str)
            or outcome not in _OUTCOMES or not positive_int(sequence)
            or (not bound and kind != "create_issue") or (kind == "create_pr" and run["head_sha"] is None)):
        return False
    fingerprint = op["intent_fingerprint"]
    if kind in _FINGERPRINT_FIELDS:
        if not _match(_SHA256, fingerprint):
            return False
    elif fingerprint is not None:
        return False
    object_id = op["object_id"]
    if outcome == "confirmed":
        if not (positive_int(object_id) if kind == "create_pr" else _uuid(object_id)):
            return False
    elif object_id is not None:
        return False
    parent = op["parent_comment_id"]
    if parent is not None and (kind != "create_comment" or not _uuid(parent)):
        return False
    if kind == "create_issue" and outcome == "confirmed" and bound and object_id != run["target"]["issue_id"]:
        return False
    if kind == "create_pr" and outcome == "confirmed" and run["pr_number"] != object_id:
        return False
    if kind == "create_issue" and run["request_id"] is None:
        return _match(_SHA256, op["key"]) or (not bound and op["key"] is None)
    return op["key"] == operation_key(run, kind, sequence)


def _validate_run(run):
    if not (_fields(run, _RUN_FIELDS) and _versioned(run) and _target(run["target"])):
        raise ValueError("a versioned Run v1 checkpoint and stable target are required")
    bound = run["target"]["issue_id"] is not None
    if not (_match(_TOKEN, run["run_id"])
            and (run["request_id"] is None or (not bound and _uuid(run["request_id"])))
            and _match(REPOSITORY, run["repository"]) and not run["repository"].endswith((".", ".git"))
            and _match(_WORKSPACE_URL, run["linear_workspace_url"])
            and (_match(_ISSUE_KEY, run["issue_key"]) if bound else run["issue_key"] is None)
            and _match(_SHA256, run["scope_hash"]) and _pack(run["pack"])
            and (run["worker_ref"] is None or _match(_TOKEN, run["worker_ref"]))):
        raise ValueError("checkpoint identity, scope, pack or claim is invalid")
    if not (full_sha(run["base_sha"]) and (run["head_sha"] is None or full_sha(run["head_sha"]))
            and (_match(_GIT_REF, run["branch"]) and run["branch"] != run["target"]["base_ref"]
                 if run["head_sha"] is not None else run["branch"] is None)
            and (run["pr_number"] is None or (bound and run["head_sha"] is not None and positive_int(run["pr_number"])))
            and _operation_valid(run)):
        raise ValueError("checkpoint revision or operation identity is invalid")
    last = run["last_verified"]
    if not (_fields(last, {"observed_at", "evidence_ref"}) and _time(last["observed_at"])
            and _match(_REFERENCE, last["evidence_ref"]) and _match(_TOKEN, run["stop_at"])
            and type(run["fix_cycles_used"]) is int and run["fix_cycles_used"] >= 0
            and type(run["stopped"]) is bool):
        raise ValueError("checkpoint limits or last verified observation are invalid")


def _task(value, run):
    key = run["issue_key"]
    if key is None:
        return value is None
    workspace = re.escape(run["linear_workspace_url"])
    expected_membership = {field: run["target"][field] for field in _MEMBERSHIP_FIELDS}
    return (_fields(value, _TASK_FIELDS) and value["issue_key"] == key and _match(_TOKEN, value["issue_revision"])
            and value["membership"] == expected_membership
            and isinstance(value["phase"], str) and value["phase"] in _PHASES
            and _match(re.compile(rf"{workspace}/issue/{key}(?:/[A-Za-z0-9_-]+)?"), value["issue_url"]))


def _pr(value, run):
    target = run["target"]
    return (_fields(value, _PR_FIELDS) and positive_int(value["number"]) and full_sha(run["head_sha"])
            and _uuid(value["issue_id"]) and value["issue_id"] == target["issue_id"]
            and all(positive_int(value[field]) and value[field] == target["repo_id"]
                    for field in ("base_repository_id", "head_repository_id"))
            and value["base_ref"] == target["base_ref"] and value["branch"] == run["branch"]
            and value["head_sha"] == run["head_sha"] and value["base_sha"] == run["base_sha"]
            and (value["test_merge_sha"] is None or full_sha(value["test_merge_sha"]))
            and (run["pr_number"] is None or value["number"] == run["pr_number"]))


def _current_context(run, live, now):
    checkpoint_at = _time(run["last_verified"]["observed_at"])
    if not _versioned(live) or live.get("providers_verified") is not True:
        return "provider_unknown"
    read_at = _time(live.get("observed_at"))
    if read_at is None or not timedelta(0) <= now - read_at <= _MAX_AGE or read_at < checkpoint_at:
        return "provider_unknown"
    target = live.get("target")
    workspace = live.get("linear_workspace_url")
    if not _target(target) or not _match(REPOSITORY, live.get("repository")) or not _match(_WORKSPACE_URL, workspace):
        return "provider_unknown"
    if target != run["target"] or live["repository"] != run["repository"] or workspace != run["linear_workspace_url"]:
        return "target_changed"
    if "task" not in live or (live["task"] is None and run["issue_key"] is not None):
        return "provider_unknown"
    if not _task(live["task"], run):
        return "task_conflict"
    boundary = live.get("boundary")
    if (not _fields(boundary, _BOUNDARY_FIELDS) or not _match(_TOKEN, boundary["run_id"])
            or not _match(_TOKEN, boundary["stop_at"]) or type(boundary["stopped"]) is not bool
            or type(boundary["fix_cycles_used"]) is not int or boundary["fix_cycles_used"] < 0):
        return "provider_unknown"
    if any(boundary[field] != run[field] for field in _BOUNDARY_FIELDS):
        return "boundary_changed"
    try:
        digest = scope_digest(parse_scope(live.get("scope_description")))
    except ValueError:
        return "provider_unknown"
    if digest["scope_hash"] != run["scope_hash"]:
        return "scope_changed"
    pack = live.get("pack")
    if not _pack(pack):
        return "provider_unknown"
    if pack != run["pack"]:
        return "pack_changed"
    claim = live.get("active_claim")
    if "active_claim" not in live or (claim is not None and not _match(_TOKEN, claim)):
        return "provider_unknown"
    if claim is not None and claim != run["worker_ref"]:
        return "foreign_claim"
    if not full_sha(live.get("base_sha")):
        return "provider_unknown"
    if live["base_sha"] != run["base_sha"]:
        return "base_changed"
    if not {"branch", "head_sha", "pr"}.issubset(live):
        return "provider_unknown"
    if live["branch"] != run["branch"]:
        return "branch_changed"
    if live["head_sha"] != run["head_sha"]:
        return "head_changed" if full_sha(live["head_sha"]) else "provider_unknown"
    pr = live["pr"]
    if run["pr_number"] is not None and pr is None:
        return "provider_unknown"
    if pr is not None and not _pr(pr, run):
        if isinstance(pr, dict) and full_sha(pr.get("head_sha")) and pr["head_sha"] != run["head_sha"]:
            return "head_changed"
        return "pr_conflict"
    return None


def _found_object(candidate, run, marker):
    op = run["operation"]
    if not (_fields(candidate, {"kind", "marker", "target", "object", "intent_fingerprint"})
            and candidate["kind"] == op["kind"] and candidate["intent_fingerprint"] == op["intent_fingerprint"]
            and candidate["marker"] == marker and _target(candidate["target"])):
        return None
    target, payload = candidate["target"], candidate["object"]
    if op["kind"] == "create_issue":
        expected = run["target"]["issue_id"]
        issue_id = target["issue_id"]
        if (not _uuid(issue_id) or target != {**run["target"], "issue_id": issue_id}
                or (expected is not None and expected != issue_id)
                or not _fields(payload, {"issue_key"}) or not _match(_ISSUE_KEY, payload["issue_key"])
                or (run["issue_key"] is not None and payload["issue_key"] != run["issue_key"])):
            return None
        return {"id": issue_id, **payload}
    if target != run["target"]:
        return None
    if op["kind"] == "create_pr" and _pr(payload, run):
        return {"id": payload["number"], **payload}
    if (op["kind"] == "create_comment" and _fields(payload, {"comment_id", "parent_comment_id"})
            and _uuid(payload["comment_id"]) and payload["parent_comment_id"] == op["parent_comment_id"]
            and payload["comment_id"] != payload["parent_comment_id"]):
        return {"id": payload["comment_id"], **payload}
    return None


def _lookup(run, live):
    op = run["operation"]
    key = op["key"]
    if key is None or (op["kind"] == "create_issue" and run["target"]["issue_id"] is None
                       and run["request_id"] is None):
        return "operation_identity_lost", None
    lookup = live.get("lookup")
    if (not _fields(lookup, {"key", "complete", "definitely_unsent", "candidates"}) or lookup["key"] != key
            or lookup["complete"] is not True or type(lookup["definitely_unsent"]) is not bool
            or not isinstance(lookup["candidates"], list) or len(lookup["candidates"]) > 32):
        return "operation_unknown", None
    found = None
    for candidate in lookup["candidates"]:
        match = _found_object(candidate, run, f"factory-operation-v1:{key}")
        if (match is None or (found is not None and match != found)
                or (op["object_id"] is not None and op["object_id"] != match["id"])):
            return "operation_conflict", None
        found = match
    if found is not None:
        return None, found
    if op["outcome"] == "intent" and lookup["definitely_unsent"]:
        return None, None
    return "operation_unknown", None


def _approved(run, live, key):
    auth = live.get("authorization")
    if not _fields(auth, _AUTHORITY_FIELDS) or auth["revoked"] is not False:
        return False
    approved = _time(auth["approved_at"])
    return (approved is not None and approved <= _time(live["observed_at"])
            and _match(_REFERENCE, auth["evidence_ref"]) and auth["operation_key"] == key
            and all(auth[field] == run["operation"][field] for field in ("parent_comment_id", "intent_fingerprint"))
            and _target(auth["target"]) and all(auth[field] == run[field] for field in (
                "target", "scope_hash", "pack", "branch", "base_sha", "head_sha")))


def _current_checks(run, live, pr):
    observed = live.get("pr_evidence")
    if (not isinstance(observed, dict) or type(observed.get("linked_pr_number")) is not int
            or observed["linked_pr_number"] != pr["number"] or observed.get("current_base_sha") != run["base_sha"]
            or not isinstance(observed.get("pr"), dict) or not full_sha(pr["test_merge_sha"])
            or observed["pr"].get("test_merge_sha") != pr["test_merge_sha"]):
        return {"ci": "unverified", "review": "unverified", "qa": "unverified"}
    pr_url = f"https://github.com/{run['repository']}/pull/{pr['number']}"
    ci = correlate(observed, repository=run["repository"], repository_id=run["target"]["repo_id"],
                   base_ref=run["target"]["base_ref"], head_sha=run["head_sha"], pr_url=pr_url)
    checks = {"ci": ci["status"], "review": "unverified", "qa": "unverified"}
    if ci["status"] != "pass":
        return checks
    checks.update(ci_run_url=run_url(ci), ci_checkout_sha=ci["checkout_sha"], tests_executed=ci["tests_executed"])
    evidence = live.get("quality_evidence")
    task = live["task"]
    if task is None or not isinstance(evidence, dict) or evidence.get("pr_url") != pr_url:
        return checks
    context = {"verified_target": run["target"], "task_reference": {
        "repository": run["repository"], "issue_id": task["issue_key"], "issue_url": task["issue_url"],
        "issue_revision": task["issue_revision"],
    }, "head_sha": run["head_sha"], "scope_description": live["scope_description"],
        "trusted_approval": live.get("trusted_scope_approval"), "pr_evidence": observed}
    if not assess(evidence, "qa", context)["errors"]:
        checks["review"] = "pass"
        if not assess(evidence, "ready_to_request_merge", context)["errors"]:
            checks["qa"] = "pass"
    return checks


def recover(checkpoint, observations, *, mode="status", now=None):
    """Describe verified facts and the remaining manual step without dispatch or authority."""
    result = {"schema_version": 1, "target_mode": "run_recovery", "mode": mode, "dispatch": False,
              "remote_write": False, "authorized": False, "status": "unknown", "action": "hold",
              "reason": "invalid_checkpoint", "last_verified_at": None, "errors": []}
    try:
        _validate_run(checkpoint)
        if mode not in ("status", "resume"):
            raise ValueError("recovery mode must be status or resume")
    except ValueError as error:
        result["errors"].append(str(error))
        return result
    now = datetime.now(timezone.utc) if now is None else now
    run, live = checkpoint, observations
    op = run["operation"]
    result.update(run_id=run["run_id"], last_verified_at=run["last_verified"]["observed_at"], stopped=run["stopped"],
                  stop_at=run["stop_at"], fix_cycles_used=run["fix_cycles_used"],
                  operation_key=op["key"] if op else None, operation_outcome=op["outcome"] if op else None)
    reason = _current_context(run, live, now)
    if reason is not None:
        result.update(reason=reason, status="unknown" if reason == "provider_unknown" else "conflict")
        if reason == "boundary_changed" and live["boundary"]["stopped"]:
            result.update(status="stopped", stopped=True)
        return result
    result.update(task=live["task"], observed_at=live["observed_at"], repository=run["repository"],
                  target=run["target"], linear_workspace_url=run["linear_workspace_url"],
                  scope_hash=run["scope_hash"], pack=run["pack"],
                  active_claim=live["active_claim"], branch=run["branch"], base_sha=run["base_sha"])
    pr = live["pr"]
    if pr is not None:
        result.update(pr_number=pr["number"], head_sha=pr["head_sha"], checks=_current_checks(run, live, pr))
    reason, found = _lookup(run, live) if op is not None else (None, None)
    if reason is not None:
        result.update(reason=reason, status="conflict" if reason == "operation_conflict" else "unknown")
        return result
    if found is not None:
        if op["kind"] == "create_pr":
            found_pr = {field: found[field] for field in _PR_FIELDS}
            if pr is not None and found_pr != pr:
                result.update(reason="pr_conflict", status="conflict")
                return result
            result.update(pr_number=found_pr["number"], head_sha=found_pr["head_sha"],
                          checks=_current_checks(run, live, found_pr))
        result.update(operation_object=found, operation_outcome="confirmed")
    if run["stopped"]:
        result.update(status="stopped", reason="stopped")
    elif found is not None:
        result.update(status="observed", action="reuse_verified_object", reason="object_observed")
    elif op is None:
        result.update(status="observed", action="report_status", reason="no_pending_operation")
    elif ((op["kind"] == "create_issue" and run["target"]["issue_id"] is not None)
          or (op["kind"] == "create_pr" and pr is not None)):
        result.update(status="unknown", reason="operation_unknown")
    elif live["task"] is not None and live["task"]["phase"] in _WRITE_HOLDS:
        result.update(status="held", reason="phase_hold")
    elif not _approved(run, live, op["key"]):
        result.update(status="held", reason="authority_unverified")
    elif mode == "status":
        result.update(status="observed", action="report_status", reason="verified_absence")
    else:
        result.update(status="observed", action="prepare_operator_recheck", reason="verified_absence")
    return result
