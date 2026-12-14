"""Plan reconciliation of an observed merge from independently retained evidence."""
from datetime import datetime, timedelta, timezone
import re

from scope import ScopeError, parse_scope, scope_digest, validate_target


RECONCILE_MERGE = "reconcile_merge"
_OBSERVATION_AGE = timedelta(minutes=5)
_SHA = re.compile(r"[0-9a-f]{40}")


class _Discrepancy(ValueError):
    """The observations disagree with the original authorized change."""


class _Pending(ValueError):
    """An observation needed to complete reconciliation is unavailable."""


def _require(condition, message, error=_Discrepancy):
    if not condition:
        raise error(message)


def _mapping(value, label, error=_Discrepancy):
    _require(isinstance(value, dict), f"{label}: verified object required", error)
    return value


def _timestamp(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 64:
        return None
    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError:
        return None
    return timestamp if timestamp.utcoffset() is not None else None


def _observation_time(observation, label, now):
    timestamp = _timestamp(observation.get("observed_at"))
    _require(timestamp is not None and timedelta(0) <= now - timestamp <= _OBSERVATION_AGE,
             f"{label}: fresh independent observation required", _Pending)
    return timestamp


def _sha(value):
    return isinstance(value, str) and _SHA.fullmatch(value) is not None


def _reference(value):
    return isinstance(value, str) and 1 <= len(value) <= 512 and value.strip() == value and value.isprintable()


def _matches_target(actual, expected):
    try:
        validate_target(actual)
    except ScopeError:
        return False
    return actual == expected


def _validate_retained(packet, verify_authorization, now):
    retained = _mapping(packet.get("retained_authorization"), "retained_authorization")
    at = _timestamp(retained.get("verified_at"))
    _require(at is not None and at <= now, "retained_authorization: valid historical preflight time required")
    authorization = verify_authorization(retained.get("owner_approval"), at)
    # This is the archived preflight as it ran before the merge, not a new
    # authorization against a closed pull request.
    if authorization["errors"]:
        return authorization, None
    approved = authorization["merge_plan"]
    stored = _mapping(retained.get("plan"), "retained_authorization.plan")
    _require(type(stored.get("pr_number")) is int
             and _matches_target(stored.get("target"), approved["target"])
             and type(_mapping(stored.get("scope_digest"), "retained_authorization.scope_digest")
                      .get("schema_version")) is int
             and stored == approved,
             "retained_authorization: saved operation differs from the original owner-approved plan")
    return authorization, at


def _match_replay(github, result, base):
    replay = github.get("replay")
    _require(isinstance(replay, list) and 1 <= len(replay) <= 250,
             "GitHub: independently linked rebase sequence required", _Pending)
    parent = base
    seen = {base}
    for item in replay:
        _require(isinstance(item, dict) and _sha(item.get("sha")) and item.get("parents") == [parent]
                 and item["sha"] not in seen,
                 "GitHub: rebase sequence must be rooted at the approved base")
        parent = item["sha"]
        seen.add(parent)
    _require(replay[-1] == {"sha": result["sha"], "parents": result["parents"]},
             "GitHub: rebase sequence must end at the published PR result")


def _merge_receipt(packet, quality, plan, verified_at, now):
    github = _mapping(packet.get("github"), "GitHub", _Pending)
    observed_at = _observation_time(github, "GitHub", now)
    repo_id = plan["target"]["repo_id"]
    base, head = plan["expected_base_sha"], plan["expected_head_sha"]
    _require(type(github.get("repository_id")) is int and github["repository_id"] == repo_id
             and github.get("repository") == plan["repository"]
             and type(github.get("pr_number")) is int and github["pr_number"] == plan["pr_number"],
             "GitHub: repository or pull request differs from the approved plan")
    _require(github.get("base_ref") == plan["base_ref"] == "main",
             "GitHub: published pull request must target the approved main branch")
    _require(github.get("head_sha") == head, "GitHub: published PR head differs from the originally approved head")
    if github.get("state") == "closed" and github.get("merged") is False:
        raise _Discrepancy("GitHub: pull request closed without a merge")
    _require(github.get("merged") is True, "GitHub: merge not confirmed", _Pending)
    _require(github.get("state") == "closed", "GitHub: merged and open pull request observations conflict")
    merged_at = _timestamp(github.get("merged_at"))
    _require(merged_at is not None, "GitHub: actual merge timestamp required", _Pending)
    _require(verified_at <= merged_at <= observed_at, "GitHub: merge timestamp conflicts with the approved preflight")

    result = _mapping(github.get("result"), "GitHub merge result", _Pending)
    _require(_sha(github.get("merge_commit_sha")) and _sha(result.get("sha")),
             "GitHub: actual merge result SHA required", _Pending)
    _require(type(result.get("repository_id")) is int and result["repository_id"] == repo_id
             and result["sha"] == github["merge_commit_sha"],
             "GitHub: result commit differs from the published pull request")
    tip = github.get("main_tip_sha")
    _require(_sha(tip), "GitHub: observed main tip required", _Pending)
    if tip != result["sha"]:
        ancestry = _mapping(github.get("main_ancestry"), "GitHub main ancestry", _Pending)
        _require(ancestry.get("merge_sha") == result["sha"] and ancestry.get("main_tip_sha") == tip
                 and ancestry.get("included") is True,
                 "GitHub: merge result is not verified in the observed main history")

    tested = _mapping(packet.get("tested_checkout"), "verified F06 tested checkout", _Pending)
    _require(type(tested.get("repository_id")) is int and tested["repository_id"] == repo_id
             and tested.get("sha") == quality["checkout_sha"],
             "GitHub: tested checkout observation differs from the retained F06 evidence")
    _require(_sha(tested.get("tree")) and _sha(result.get("tree")),
             "GitHub: independently observed tested and published trees required", _Pending)
    _require(tested["tree"] == result["tree"], "GitHub: published result differs from the tested tree")
    method, parents = github.get("method"), result.get("parents")
    _require(parents is not None, "GitHub: published result parents required", _Pending)
    if method == "merge":
        _require(parents == [base, head], "GitHub: merge parents differ from the approved base and head")
    elif method == "squash":
        _require(parents == [base], "GitHub: squash parent differs from the approved base")
    elif method == "rebase":
        _match_replay(github, result, base)
    else:
        raise _Pending("GitHub: merge method and method-specific proof required")

    return {
        "schema_version": 1,
        "repository": plan["repository"],
        "target": dict(plan["target"]),
        "pr_number": plan["pr_number"],
        "base_ref": plan["base_ref"],
        "base_sha": base,
        "head_sha": head,
        "scope_digest": dict(plan["scope_digest"]),
        "approval_ref": plan["approval_ref"],
        "test_checkout_sha": tested["sha"],
        "merged_at": merged_at.isoformat(),
        "merge_commit_sha": result["sha"],
        "merge_tree_sha": result["tree"],
        "method": method,
    }


def _validate_completion(linear, merged_at, observed_at):
    timestamps = [_timestamp(linear[key]) for key in ("completed_at", "done_transition_at")
                  if linear.get(key) is not None]
    _require(timestamps, "Linear: current Done completion timestamp unavailable", _Pending)
    _require(all(timestamp is not None for timestamp in timestamps),
             "Linear: invalid Done completion timestamp")
    _require(len(set(timestamps)) == 1, "Linear: conflicting Done completion timestamps")
    _require(merged_at <= timestamps[0] <= observed_at,
             "Linear: Done completion timestamp falls outside the observed merge-to-read window")


def _linear_decision(output, linear, task, receipt, now):
    linear = _mapping(linear, "Linear", _Pending)
    observed_at = _observation_time(linear, "Linear", now)
    merged_at = _timestamp(receipt["merged_at"])
    _require(observed_at >= merged_at,
             "Linear: re-read the issue after the observed merge",
             _Discrepancy if linear.get("status") == "Done" else _Pending)
    _require(_matches_target(linear.get("target"), receipt["target"]),
             "Linear: independently observed issue target differs from the approved pull request")
    observed_task = _mapping(linear.get("task_reference"), "Linear task_reference")
    _require(all(observed_task.get(field) == task[field] for field in ("repository", "issue_id", "issue_url"))
             and _reference(observed_task.get("issue_revision")),
             "Linear: observed task reference differs from the approved issue")
    try:
        current_digest = scope_digest(parse_scope(linear.get("scope_description")))
    except ScopeError:
        raise _Discrepancy("Linear: current structured scope is unavailable or invalid") from None
    _require(current_digest == receipt["scope_digest"], "Linear: current scope differs from the approved merge")
    _require(linear.get("claim_conflict") is False, "Linear: an active claim conflict remains or is unknown")
    status = linear.get("status")
    _require(status in ("Ready to Merge", "Done"), "Linear: observed state cannot reconcile this merge")
    output["linear_status"] = status
    if status == "Done":
        _validate_completion(linear, merged_at, observed_at)
        output.update(action="no_op", reconciliation_status="reconciled")
        return
    _require(linear.get("previous_write_unknown") is False,
             "Linear: previous update outcome is unknown; resolve it by read-back before another write", _Pending)
    output.update(action="propose_linear_update", reconciliation_status="linear_update_required",
                  linear_update={
                      "issue_id": receipt["target"]["issue_id"],
                      "issue_revision": observed_task["issue_revision"],
                      "from_status": "Ready to Merge",
                      "to_status": "Done",
                      "read_back_required": True,
                  })


def _known_done(linear, context, now):
    if not isinstance(linear, dict) or linear.get("status") != "Done":
        return False
    observed_task = linear.get("task_reference")
    task = context["task_reference"]
    timestamp = _timestamp(linear.get("observed_at"))
    return (timestamp is not None and timedelta(0) <= now - timestamp <= _OBSERVATION_AGE
            and _matches_target(linear.get("target"), context["verified_target"])
            and isinstance(observed_task, dict)
            and all(observed_task.get(field) == task[field] for field in ("repository", "issue_id", "issue_url"))
            and _reference(observed_task.get("issue_revision")))


def reconcile_merge(context, packet, verify_authorization, *, now=None):
    """Return one advisory recovery decision from two independent observations."""
    output = {"errors": [], "action": "report_discrepancy", "authorized": False,
              "remote_write": False, "dispatch": False, "reconciliation_status": "discrepancy"}
    now = datetime.now(timezone.utc) if now is None else now
    try:
        packet = _mapping(packet, "reconciliation")
        authorization, verified_at = _validate_retained(packet, verify_authorization, now)
        if authorization["errors"]:
            output["errors"].extend(authorization["errors"])
            return output
        receipt = _merge_receipt(packet, authorization["pr_evidence"], authorization["merge_plan"],
                                 verified_at, now)
        output["merge_receipt"] = receipt
        _linear_decision(output, packet.get("linear"), context["task_reference"], receipt, now)
    except _Pending as error:
        if "merge_receipt" not in output and _known_done(packet.get("linear"), context, now):
            output["errors"].append("Linear: observed Done is not corroborated by a verified merge")
        else:
            output.update(action="refresh_observations", reconciliation_status="reconciliation_pending")
        output["errors"].append(str(error))
    except _Discrepancy as error:
        output["errors"].append(str(error))
    return output
