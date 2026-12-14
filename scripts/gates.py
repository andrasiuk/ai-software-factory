#!/usr/bin/env python3
"""Check offline delivery evidence for a verified current scope and target."""
import argparse
import json
from pathlib import Path
import re

from merge_authorization import AUTHORIZE_MERGE, READY_TO_REQUEST_MERGE, prepare_merge_plan
from merge_reconciliation import RECONCILE_MERGE, reconcile_merge
from pr_evidence import correlate, run_url
from scope import ScopeError, compare_scopes, parse_scope, scope_digest, validate_scope_approval


TASK_REFERENCE_FIELDS = ("repository", "issue_id", "issue_url", "issue_revision")

_QUALITY_REQUIRED = {
    "ready": (),
    "review": ("tests",),
    "qa": ("tests", "review"),
    READY_TO_REQUEST_MERGE: ("tests", "review", "qa"),
    "done": ("tests", "review", "qa"),
}


class DuplicateEvidenceField(ValueError):
    """An evidence input contains two values for the same JSON field."""


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateEvidenceField("Duplicate JSON field in evidence input")
        result[key] = value
    return result


def _reject_json_constant(_value):
    raise ValueError("Non-JSON numeric constant in evidence input")


def read_evidence_json(path, *, strict=False):
    """Read evidence without overwriting duplicate fields or accepting strict-mode constants."""
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_fields,
                      parse_constant=_reject_json_constant if strict else None)


def worker_identity(value):
    """Normalize attested identifiers without accepting non-string identities."""
    return value.strip() if isinstance(value, str) else ""


def _reference(value):
    return isinstance(value, str) and bool(value.strip()) and not value.lstrip().startswith("<")


def _git_head(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{40}", value))


def _same_binding(actual, verified, integer_key):
    return isinstance(actual, dict) and type(actual.get(integer_key)) is int and actual == verified


def _identity(worker, session):
    return worker_identity(worker), worker_identity(session)


def independent_worker(worker, session, record, *, after_review=False):
    """Check that an actor adds no worker or session collision to the record."""
    identity = _identity(worker, session)
    previous = [_identity(record.get("implementation_worker"), record.get("implementation_session"))]
    if after_review:
        review = record.get("review")
        if not isinstance(review, dict):
            return False
        previous.append(_identity(review.get("worker"), review.get("session")))
    return all(identity) and all(
        all(prior) and all(current != other for current, other in zip(identity, prior))
        for prior in previous
    )


def _scope_for_decision(record, context, result):
    errors = result["errors"]
    if not isinstance(context, dict):
        errors.append("scope_context: verified operator context required")
        return None
    task_reference = context.get("task_reference")
    if not isinstance(task_reference, dict) or set(task_reference) != set(TASK_REFERENCE_FIELDS) or not all(
        _reference(task_reference[field]) for field in TASK_REFERENCE_FIELDS
    ):
        errors.append("task_reference: verified repository, issue ID, URL and revision required")
        return None
    for field in ("repository", "issue_id"):
        if record.get(field) != task_reference[field]:
            errors.append(f"{field}: evidence differs from the verified task reference")
    target = context.get("verified_target")
    approval = context.get("trusted_approval")
    approved_scope = record.get("approved_scope")
    try:
        validate_scope_approval(approved_scope, target, approval)
        approved_digest = scope_digest(approved_scope)
    except ScopeError as error:
        errors.append(f"approved_scope: {error}")
        return None
    if not _same_binding(record.get("target"), target, "repo_id"):
        errors.append("target: evidence differs from the verified task target")
    if not _same_binding(record.get("scope_digest"), approved_digest, "schema_version"):
        errors.append("scope_digest: evidence differs from the verified approval")
    if record.get("requirements_approval") != approval["evidence_ref"]:
        errors.append("requirements_approval: reference differs from verified approval evidence")
    if not _git_head(context.get("head_sha")) or record.get("head_sha") != context["head_sha"]:
        errors.append("head_sha: current verified Git head required")
    try:
        current = parse_scope(context.get("scope_description"))
    except ScopeError as error:
        errors.append(f"current_scope: {error}")
        return None
    if scope_digest(current) != approved_digest:
        result["code"] = "scope_changed"
        result["scope_changes"] = compare_scopes(approved_scope, current)
        errors.append("scope_changed: current requirements differ from the approved scope")
    return current


def _quality_errors(record, kind):
    evidence = record.get(kind)
    if not isinstance(evidence, dict):
        return [f"{kind}: evidence object required"]
    errors = []
    if evidence.get("passed") is not True:
        errors.append(f"{kind}: passing result required")
    if evidence.get("head_sha") != record.get("head_sha"):
        errors.append(f"{kind}: stale commit evidence")
    if not _reference(evidence.get("evidence")):
        errors.append(f"{kind}: evidence reference required")
    if kind in {"review", "qa"}:
        if not _same_binding(evidence.get("target"), record.get("target"), "repo_id"):
            errors.append(f"{kind}: target binding differs from the current change")
        if not _same_binding(evidence.get("scope_digest"), record.get("scope_digest"), "schema_version"):
            errors.append(f"{kind}: scope binding differs from the current change")
        if not independent_worker(evidence.get("worker"), evidence.get("session"), record, after_review=kind == "qa"):
            errors.append(f"{kind}: independent worker and session required")
    return errors


def _criteria_evidence(qa, criteria, result):
    errors = result["errors"]
    if not isinstance(qa, dict) or not isinstance(qa.get("criteria"), list):
        errors.append("qa: criterion results array required")
        return
    required = {item["id"]: item["required"] for item in criteria}
    seen = set()
    valid = []
    for item in qa["criteria"]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or item["id"] not in required:
            errors.append("qa: unknown or malformed criterion ID")
            continue
        criterion = item["id"]
        label = f"qa criterion {json.dumps(criterion)}"
        if criterion in seen:
            errors.append(f"{label}: duplicate result")
            continue
        seen.add(criterion)
        status = item.get("status")
        if status not in ("pass", "fail", "not_run"):
            errors.append(f"{label}: status must be pass, fail or not_run")
            continue
        if status == "pass" and not _reference(item.get("evidence")):
            errors.append(f"{label}: pass requires an evidence reference")
            continue
        reason = item.get("reason")
        if status == "not_run" and not worker_identity(reason):
            errors.append(f"{label}: not_run requires a reason")
            continue
        if required[criterion] and status != "pass":
            errors.append(f"{label}: required criterion must pass")
        row = {"id": criterion, "status": status}
        if status == "not_run":
            row["reason"] = reason
        valid.append(row)
    for criterion in sorted(required.keys() - seen):
        errors.append(f"qa criterion {json.dumps(criterion)}: missing result")
    result["qa"] = {
        "criteria_checked": sum(row["status"] != "not_run" for row in valid),
        "criteria": sorted(valid, key=lambda row: row["id"]),
    }


def _assess(record, gate, context):
    """Report validation errors and safe details for an operative v2 decision."""
    result = {"errors": []}
    errors = result["errors"]
    if not isinstance(record, dict):
        errors.append("record must be an object")
        return result
    version = record.get("schema_version")
    if type(version) is not int or version != 2:
        errors.append("schema_version must be 2 for a new decision; use history for v1")
        return result
    if not isinstance(gate, str) or gate not in _QUALITY_REQUIRED:
        errors.append("unknown gate")
        return result

    def text(key):
        if not _reference(record.get(key)):
            errors.append(f"{key}: nonempty evidence/value required")

    def yes(key):
        if record.get(key) is not True:
            errors.append(f"{key}: must be true")

    for key in ("issue_id", "objective", "repository", "test_plan", "requirements_approval"):
        text(key)
    for key in ("dependencies_clear", "architecture_ready"):
        yes(key)
    if record.get("blockers") != []:
        errors.append("blockers: explicit empty list required")
    if record.get("claim_conflict") is not False:
        errors.append("claim_conflict: must be false")
    scope = _scope_for_decision(record, context, result)
    if scope is None or "code" in result:
        return result

    implementation = _identity(record.get("implementation_worker"), record.get("implementation_session"))
    if gate != "ready" and not all(implementation):
        errors.append("implementation: worker and session required")
    for kind in _QUALITY_REQUIRED[gate]:
        errors.extend(_quality_errors(record, kind))
    if gate in {"review", "qa", READY_TO_REQUEST_MERGE}:
        target = context["verified_target"]
        ci = correlate(
            context.get("pr_evidence"), repository=context["task_reference"]["repository"],
            repository_id=target["repo_id"], base_ref=target["base_ref"],
            head_sha=context["head_sha"], pr_url=record.get("pr_url"),
        )
        result["pr_evidence"] = ci
        if ci["status"] != "pass":
            errors.append(f"pr_evidence: {ci['status']}; verified current pull-request CI required")
        elif isinstance(record.get("tests"), dict) and record["tests"].get("evidence") != run_url(ci):
            errors.append("tests: evidence reference differs from the verified CI run")
    if gate in {"qa", READY_TO_REQUEST_MERGE, "done"} and record.get("unresolved_findings") != []:
        errors.append("unresolved_findings: explicit empty list required")
    if gate in {READY_TO_REQUEST_MERGE, "done"}:
        text("pr_url")
        yes("documentation_updated")
        _criteria_evidence(record.get("qa"), scope["criteria"], result)
    if gate == "done":
        approval = record.get("merge_approval")
        if not isinstance(approval, dict) or approval.get("head_sha") != record.get("head_sha") or not _reference(approval.get("evidence")):
            errors.append("merge_approval: owner evidence for current head required")
        for key in ("merged", "linear_reconciled"):
            yes(key)
        for key in ("merge_evidence", "linear_evidence"):
            text(key)
        if record.get("target_branch") != "main" or record.get("target_branch") != context["verified_target"]["base_ref"]:
            errors.append("target_branch: verified main required by factory policy")
        if record.get("linear_status") != "Done":
            errors.append("linear_status: Done required")
    return result


def assess(record, gate, context=None, *, merge_approval=None, reconciliation=None, now=None):
    """Distinguish readiness, authorization and observed-merge reconciliation."""
    if gate == RECONCILE_MERGE:
        def verify_authorization(approval, verified_at):
            return assess(record, AUTHORIZE_MERGE, context, merge_approval=approval, now=verified_at)

        return reconcile_merge(context, reconciliation, verify_authorization, now=now)
    if gate not in ("merge", READY_TO_REQUEST_MERGE, AUTHORIZE_MERGE):
        return _assess(record, gate, context)
    result = _assess(record, READY_TO_REQUEST_MERGE, context)
    result.update(ready_to_request_merge=not result["errors"], authorized=False, remote_write=False)
    if gate == "merge":
        result["deprecated_alias_for"] = READY_TO_REQUEST_MERGE
    if gate == AUTHORIZE_MERGE and result["ready_to_request_merge"]:
        prepare_merge_plan(result, context, merge_approval, now=now)
    return result


def evaluate(record, gate, context=None):
    """Return the validation-error list for a new evidence decision."""
    return assess(record, gate, context)["errors"]


def inspect_history(record):
    """Describe a v1 archive without evaluating a transition or trusting its count."""
    result = {"historical": True, "transition_allowed": False, "errors": []}
    if not isinstance(record, dict) or type(record.get("schema_version")) is not int or record["schema_version"] != 1:
        result["errors"].append("history requires a v1 evidence record")
        return result
    criteria = record.get("acceptance_criteria")
    qa = record.get("qa")
    count = qa.get("criteria_checked") if isinstance(qa, dict) else None
    result.update(schema_version=1,
                  criterion_count=len(criteria) if isinstance(criteria, list) else None,
                  reported_criteria_checked=count if type(count) is int and count >= 0 else None)
    return result


def print_result(result, output_format):
    if output_format == "json":
        print(json.dumps(result, indent=2))
        return
    for key in ("gate", "passed", "action", "role", "role_version", "dispatch", "remote_write",
                "historical", "transition_allowed", "criterion_count", "reported_criteria_checked",
                "ready_to_request_merge", "authorized", "deprecated_alias_for",
                "reconciliation_status", "linear_status"):
        if key in result:
            value = json.dumps(result[key]) if key in {"ready_to_request_merge", "authorized"} else result[key]
            print(f"{key}: {value}")
    for key in ("merge_plan", "merge_receipt", "linear_update"):
        if key in result:
            print(f"{key}: {json.dumps(result[key])}")
    if "pr_evidence" in result:
        ci = result["pr_evidence"]
        print(f"pr_evidence: {ci['status']}")
        for key in ("missing", "conflicts"):
            for reason in ci[key]:
                print(f"pr_evidence_{key}: {reason}")
    for error in result["errors"]:
        print(f"error: {error}")
    for field, values in result.get("scope_changes", {}).items():
        print(f"{field}: {json.dumps(values)}")
    if "qa" in result:
        print(f"criteria_checked: {result['qa']['criteria_checked']}")
        for criterion in result["qa"]["criteria"]:
            print(f"criterion: {json.dumps(criterion)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gate", choices=(*_QUALITY_REQUIRED, "merge", AUTHORIZE_MERGE, RECONCILE_MERGE, "history"))
    parser.add_argument("record", type=Path)
    parser.add_argument("--context", type=Path, help="Operator-verified context (retained pre-merge context for reconciliation)")
    parser.add_argument("--merge-approval", type=Path, help="Separate private owner merge receipt")
    parser.add_argument("--reconciliation", type=Path, help="Private retained and post-merge observations")
    parser.add_argument("--format", choices=("json", "text"), default="json")
    args = parser.parse_args()
    if args.merge_approval is not None and args.gate != AUTHORIZE_MERGE:
        parser.error("--merge-approval requires authorize_merge")
    if args.reconciliation is not None and args.gate != RECONCILE_MERGE:
        parser.error("--reconciliation requires reconcile_merge")
    try:
        record = read_evidence_json(args.record)
        if args.gate == "history":
            result = inspect_history(record)
        else:
            context = read_evidence_json(args.context) if args.context else None
            approval = read_evidence_json(args.merge_approval) if args.merge_approval else None
            observations = read_evidence_json(args.reconciliation) if args.reconciliation else None
            result = assess(record, args.gate, context, merge_approval=approval, reconciliation=observations)
    except DuplicateEvidenceField as error:
        result = {"errors": [str(error)]}
    except (OSError, ValueError, RecursionError):
        result = {"errors": ["Evidence record, context or private input could not be read as JSON"]}
    if args.gate in ("merge", READY_TO_REQUEST_MERGE, AUTHORIZE_MERGE):
        result.setdefault("ready_to_request_merge", False)
        result.setdefault("authorized", False)
        result.setdefault("remote_write", False)
    if args.gate == RECONCILE_MERGE:
        result.setdefault("reconciliation_status", "discrepancy")
        result.setdefault("action", "report_discrepancy")
        for key in ("authorized", "remote_write", "dispatch"):
            result.setdefault(key, False)
    if args.gate == "merge":
        result.setdefault("deprecated_alias_for", READY_TO_REQUEST_MERGE)
    result["gate"] = args.gate
    if args.gate != "history":
        result["passed"] = not result["errors"]
    print_result(result, args.format)
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
