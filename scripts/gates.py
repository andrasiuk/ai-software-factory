#!/usr/bin/env python3
"""Fail-closed preflight for attested evidence; not a remote policy enforcer."""
import argparse
import json
import re
from pathlib import Path


def evaluate(record, gate):
    errors = []
    if not isinstance(record, dict):
        return ["record must be an object"]
    if type(record.get("schema_version")) is not int or record.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if gate not in {"ready", "merge", "done"}:
        return ["unknown gate"]

    def text(key):
        value = record.get(key)
        if not isinstance(value, str) or not value.strip() or value.startswith("<"):
            errors.append(f"{key}: nonempty evidence/value required")

    def yes(key):
        if record.get(key) is not True:
            errors.append(f"{key}: must be true")

    for key in ("issue_id", "objective", "repository", "test_plan", "requirements_approval"):
        text(key)
    criteria = record.get("acceptance_criteria")
    if not isinstance(criteria, list) or not criteria or not all(isinstance(v, str) and v.strip() for v in criteria):
        errors.append("acceptance_criteria: nonempty strings required")
        criteria = []
    for key in ("dependencies_clear", "architecture_ready"):
        yes(key)
    if record.get("blockers") != []:
        errors.append("blockers: explicit empty list required")
    if record.get("claim_conflict") is not False:
        errors.append("claim_conflict: must be false")
    if gate == "ready":
        return errors

    head = record.get("head_sha")
    if not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}", head):
        errors.append("head_sha: full Git commit required")
    for key in ("pr_url", "implementation_worker"):
        text(key)
    if record.get("unresolved_findings") != []:
        errors.append("unresolved_findings: explicit empty list required")
    yes("documentation_updated")
    for kind in ("tests", "review", "qa"):
        evidence = record.get(kind)
        if not isinstance(evidence, dict):
            errors.append(f"{kind}: evidence object required")
            continue
        if evidence.get("passed") is not True:
            errors.append(f"{kind}: passing result required")
        if evidence.get("head_sha") != head:
            errors.append(f"{kind}: stale commit evidence")
        if not isinstance(evidence.get("evidence"), str) or not evidence["evidence"].strip():
            errors.append(f"{kind}: evidence reference required")
        if kind == "review":
            worker = evidence.get("worker")
            if not isinstance(worker, str) or not worker.strip() or worker == record.get("implementation_worker"):
                errors.append("review: independent worker required")
        if kind == "qa" and (type(evidence.get("criteria_checked")) is not int or evidence.get("criteria_checked") != len(criteria)):
            errors.append("qa: all acceptance criteria must be checked")
    if gate == "merge":
        return errors
    approval = record.get("merge_approval", {})
    if not isinstance(approval, dict) or approval.get("head_sha") != head or not isinstance(approval.get("evidence"), str) or not approval.get("evidence", "").strip():
        errors.append("merge_approval: owner evidence for current head required")
    for key in ("merged", "linear_reconciled"):
        yes(key)
    for key in ("merge_evidence", "linear_evidence"):
        text(key)
    if record.get("target_branch") != "main":
        errors.append("target_branch: main required by factory policy")
    if record.get("linear_status") != "Done":
        errors.append("linear_status: Done required")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gate", choices=["ready", "merge", "done"])
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        errors = evaluate(json.loads(args.record.read_text()), args.gate)
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    print(json.dumps({"gate": args.gate, "passed": not errors, "errors": errors}, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
