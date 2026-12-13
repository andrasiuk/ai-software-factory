"""Validate a separate owner decision and prepare one offline merge plan."""
from datetime import datetime, timedelta, timezone

from scope import ScopeError, validate_target


READY_TO_REQUEST_MERGE = "ready_to_request_merge"
AUTHORIZE_MERGE = "authorize_merge"
_MAX_OBSERVATION_AGE = timedelta(minutes=5)
_APPROVAL_FIELDS = {
    "schema_version", "repository", "target", "pr_number", "base_ref", "base_sha",
    "head_sha", "scope_digest", "decision", "approved_at", "evidence_ref", "revoked",
}


def _timestamp(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 64:
        return None
    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError:
        return None
    return timestamp if timestamp.utcoffset() is not None else None


def _reference(value):
    return (isinstance(value, str) and 1 <= len(value) <= 512 and value.strip() == value
            and not value.startswith("<") and value.isprintable())


def prepare_merge_plan(result, context, approval, *, now=None):
    """Add an operator-only plan to a successful readiness report.

    Receipt provenance and observations come from the trusted operator. This
    module makes no provider calls and does not authenticate the owner.
    """
    errors = result["errors"]
    observed = context.get("merge_observation")
    if not isinstance(observed, dict):
        errors.append("merge_observation: fresh operator-verified GitHub and Linear facts required")
        return
    ci = result["pr_evidence"]
    target = context["verified_target"]
    pr = context["pr_evidence"]["pr"]
    if target["base_ref"] != "main" or pr["base_ref"] != "main":
        errors.append("base_ref: a verified main target is required")
    if pr.get("draft") is not False or pr.get("merged") is not False:
        errors.append("pull request: a non-draft, unmerged PR must be observed")
    if pr.get("mergeable") is not True:
        errors.append("mergeability: an affirmative provider observation is required")
    if observed.get("linear_status") != "Ready to Merge":
        errors.append("linear_status: Ready to Merge must be observed")
    if observed.get("claim_conflict") is not False:
        errors.append("claim_conflict: no competing claim must be observed")

    now = datetime.now(timezone.utc) if now is None else now
    github_time = _timestamp(observed.get("github_observed_at"))
    linear_time = _timestamp(observed.get("linear_observed_at"))
    for name, timestamp in (("github_observed_at", github_time), ("linear_observed_at", linear_time)):
        if timestamp is None or not timedelta(0) <= now - timestamp <= _MAX_OBSERVATION_AGE:
            errors.append(f"{name}: a verified observation within the last five minutes is required")
    route = observed.get("operator_route")
    if (not isinstance(route, dict) or route.get("name") != "github_merge_pull_request"
            or route.get("expected_head_sha_supported") is not True):
        errors.append("operator_route: a verified GitHub merge route with expected-head support is required")

    if (not isinstance(approval, dict) or set(approval) != _APPROVAL_FIELDS
            or type(approval["schema_version"]) is not int or approval["schema_version"] != 1):
        errors.append("merge_approval: a separate private owner receipt is required")
        return
    if approval["decision"] != "approve_merge" or approval["revoked"] is not False:
        errors.append("merge_approval: current explicit owner approval is required")
    approved_at = _timestamp(approval["approved_at"])
    if approved_at is None or approved_at > now:
        errors.append("merge_approval: a valid decision timestamp is required")
    elif any(value is not None and value < approved_at for value in (github_time, linear_time)):
        errors.append("merge_observation: re-read GitHub and Linear after the owner decision")
    if (not _reference(approval["evidence_ref"])
            or approval["evidence_ref"] == context["trusted_approval"]["evidence_ref"]):
        errors.append("merge_approval: a separate owner decision reference is required")
    try:
        validate_target(approval["target"])
    except ScopeError:
        errors.append("merge_approval: a valid stable target is required")
    scope_digest = context["trusted_approval"]["scope_digest"]
    approved_digest = approval["scope_digest"]
    if (not isinstance(approved_digest, dict) or type(approved_digest.get("schema_version")) is not int
            or approved_digest != scope_digest):
        errors.append("merge_approval: scope digest differs from the verified scope")
    for field, expected in (
        ("repository", ci["repository"]), ("target", target), ("pr_number", ci["pr_number"]),
        ("base_ref", pr["base_ref"]), ("base_sha", ci["base_sha"]), ("head_sha", ci["head_sha"]),
    ):
        actual = approval[field]
        if (field == "pr_number" and type(actual) is not int) or actual != expected:
            errors.append(f"merge_approval: {field} differs from the verified pull request")

    if not errors:
        result["authorized"] = True
        result["merge_plan"] = {
            "operator_route": route["name"],
            "repository": ci["repository"],
            "target": dict(target),
            "pr_number": ci["pr_number"],
            "base_ref": pr["base_ref"],
            "expected_base_sha": approval["base_sha"],
            "expected_head_sha": approval["head_sha"],
            "scope_digest": dict(scope_digest),
            "approval_ref": approval["evidence_ref"],
        }
