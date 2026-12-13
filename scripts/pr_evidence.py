#!/usr/bin/env python3
"""Correlate independently observed GitHub facts and prepare a read-only PR update."""
import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

from ci_evidence import MARKER, MAX_MARKER_BYTES, full_sha, positive_int, valid_record
from scope import parse_scope

WORKFLOW = ".github/workflows/validate.yml"
VALIDATE_STEP = "Validate offline"
REQUIRED_STEPS = ("Require approved CI execution", "Checkout reviewed revision", VALIDATE_STEP)
REPOSITORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}")
BEGIN = "<!-- factory:pr-evidence:start -->"
END = "<!-- factory:pr-evidence:end -->"
MAX_JOB_LOG_BYTES = 4 * 1024 * 1024
MAX_INPUT_BYTES = 4 * 1024 * 1024
MAX_BODY_BYTES = 65536
LOG_HEADER = "##[group]Run python3 scripts/check.py"
LINEAR_URL = re.compile(
    r"https://linear\.app/[a-zA-Z0-9_-]+/issue/[A-Z][A-Z0-9_]*-[1-9][0-9]*"
    r"(?:/[a-zA-Z0-9_-]+)?(?:#comment-[a-f0-9-]{36})?"
)
PACK_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9.-]+)?")
HEX_DIGEST = re.compile(r"[a-f0-9]{64}")


def _mapping(value):
    return value if isinstance(value, dict) else {}


def _integer_list(value):
    return isinstance(value, list) and all(positive_int(item) for item in value)


def _commit_pair(value):
    return isinstance(value, list) and len(value) == 2 and all(full_sha(sha) for sha in value)


def _utc(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,9})?Z", value,
    ):
        raise ValueError("Invalid CI timestamp")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate evidence field")
        result[key] = value
    return result


def capture_job_log(job_id, step, log):
    """Extract the sole marker from the exact required step's timestamp interval."""
    if not positive_int(job_id) or not isinstance(step, dict) or step.get("name") != VALIDATE_STEP:
        raise ValueError("Exact validation step observation required")
    if not positive_int(step.get("number")) or step.get("status") != "completed" or step.get("conclusion") != "success":
        raise ValueError("Required validation step did not succeed")
    start, end = _utc(step.get("started_at")), _utc(step.get("completed_at"))
    if end < start or end - start > timedelta(minutes=5):
        raise ValueError("Invalid validation step interval")
    # Provider step times are reported to whole seconds. A following runner
    # group closes the interval even when it shares the last API second.
    end += timedelta(seconds=1)
    if not isinstance(log, str) or len(log) > MAX_JOB_LOG_BYTES or len(log.encode("utf-8")) > MAX_JOB_LOG_BYTES:
        raise ValueError("Exact job log is unavailable or too large")
    in_step = False
    headers = 0
    markers = []
    for line in log.splitlines():
        stamp, separator, body = line.partition(" ")
        if not separator or not (body.startswith(MARKER) or body.startswith("##[group]")
                                 or body == "Post job cleanup."):
            continue
        moment = _utc(stamp)
        if body == LOG_HEADER and start <= moment < end:
            headers += 1
            in_step = True
        elif body.startswith(MARKER):
            markers.append(body[len(MARKER):] if in_step and start <= moment < end else None)
        elif body.startswith("##[group]") or body == "Post job cleanup.":
            in_step = False
    if headers != 1 or len(markers) != 1 or markers[0] is None:
        raise ValueError("One evidence marker from the successful validation step is required")
    payload = markers[0]
    if len((MARKER + payload).encode("utf-8")) > MAX_MARKER_BYTES:
        raise ValueError("Validation evidence is too large")
    record = json.loads(payload, object_pairs_hook=_unique_pairs)
    if not valid_record(record):
        raise ValueError("Malformed validation evidence marker")
    return {"job_id": job_id, "step_number": step["number"], "record": record}


class _Checks:
    def __init__(self):
        self.missing = []
        self.conflicts = []

    def require(self, label, value, predicate):
        if value is None:
            self.missing.append(label)
            return None
        if not predicate(value):
            self.conflicts.append(label)
            return None
        return value

    def equal(self, label, seen, expected):
        if seen is not None and expected is not None and (type(seen) is not type(expected) or seen != expected):
            self.conflicts.append(label)

    def report(self, details, *, separate=False):
        status = "fail" if self.conflicts else "unknown" if self.missing else "separate" if separate else "pass"
        return {"status": status, "missing": sorted(set(self.missing)),
                "conflicts": sorted(set(self.conflicts)), **details}


def _step_checks(checks, job):
    steps = checks.require("attempt job steps", job.get("steps"), lambda value: isinstance(value, list))
    if steps is None:
        return None
    numbers = set()
    validated = {}
    for name in REQUIRED_STEPS:
        matches = [step for step in steps if isinstance(step, dict) and step.get("name") == name]
        if len(matches) > 1:
            checks.conflicts.append(f"{name} step is ambiguous")
        elif len(matches) == 0:
            checks.missing.append(f"{name} step")
        else:
            step = matches[0]
            number = checks.require(f"{name} step number", step.get("number"), positive_int)
            if number is not None and number in numbers:
                checks.conflicts.append("required step numbers collide")
            numbers.add(number)
            for field, expected in (("status", "completed"), ("conclusion", "success")):
                checks.require(f"{name} step {field}", step.get(field), lambda value: value == expected)
            validated[name] = number
    if len(validated) == len(REQUIRED_STEPS) and all(validated.values()):
        order = [validated[name] for name in REQUIRED_STEPS]
        if order != sorted(order):
            checks.conflicts.append("required step order")
    return validated.get(VALIDATE_STEP)


def correlate(observation, *, repository, repository_id, base_ref, head_sha, pr_url):
    """Cross-check a private observation, returning only allowlisted facts and reasons."""
    checks = _Checks()
    source = _mapping(observation)
    pr = _mapping(source.get("pr"))
    workflow = _mapping(source.get("workflow"))
    run = _mapping(source.get("run"))
    attempt = _mapping(source.get("attempt"))
    job = _mapping(attempt.get("job"))
    checkout = _mapping(source.get("checkout"))
    capture = _mapping(source.get("capture"))
    marker = _mapping(capture.get("record"))
    slug = checks.require("verified repository slug", repository, lambda value: (
        isinstance(value, str) and REPOSITORY.fullmatch(value) and not value.endswith((".", ".git"))))
    repository_id = checks.require("verified repository ID", repository_id, positive_int)
    head_sha = checks.require("verified head SHA", head_sha, full_sha)
    number = checks.require("issue-linked PR number", source.get("linked_pr_number"), positive_int)
    expected_url = f"https://github.com/{slug}/pull/{number}" if slug and number else None
    supplied_url = checks.require("canonical PR URL", pr_url, lambda value: (
        isinstance(value, str) and re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/[1-9][0-9]*", value) is not None))
    checks.equal("PR URL differs from the verified issue-linked PR", supplied_url, expected_url)
    pr_number = checks.require("observed PR number", pr.get("number"), positive_int)
    checks.equal("observed PR differs from the verified issue-linked PR", pr_number, number)
    for field in ("base_repository_id", "head_repository_id"):
        actual = checks.require(f"PR {field}", pr.get(field), positive_int)
        checks.equal(f"PR {field} differs from verified repository", actual, repository_id)
    checks.require("open PR observation", pr.get("state"), lambda value: value == "open")
    seen_ref = checks.require("observed PR base ref", pr.get("base_ref"), lambda value: isinstance(value, str) and bool(value))
    checks.equal("PR base ref changed", seen_ref, base_ref)
    seen_head = checks.require("observed PR head SHA", pr.get("head_sha"), full_sha)
    checks.equal("PR head changed", seen_head, head_sha)
    base = checks.require("observed PR base SHA", pr.get("base_sha"), full_sha)
    current_base = checks.require("live base tip SHA", source.get("current_base_sha"), full_sha)
    checks.equal("PR base changed", base, current_base)
    pr_checkout = checks.require("current PR test-merge SHA", pr.get("test_merge_sha"), full_sha)
    workflow_id = checks.require("observed workflow ID", workflow.get("id"), positive_int)
    wf_repo = checks.require("workflow repository ID", workflow.get("repository_id"), positive_int)
    checks.equal("workflow repository differs", wf_repo, repository_id)
    checks.require("workflow source path", workflow.get("path"), lambda value: value == WORKFLOW)
    source_verified = workflow.get("source_verified")
    if source_verified is False:
        checks.missing.append("reviewed workflow and test runner source")
    else:
        checks.require("reviewed workflow and test runner source", source_verified, lambda value: value is True)

    run_id = checks.require("provider run ID", run.get("id"), positive_int)
    applicable = checks.require("latest applicable provider run ID", run.get("latest_applicable_id"), positive_int)
    checks.equal("provider run is superseded", run_id, applicable)
    run_attempt = checks.require("provider run attempt", run.get("attempt"), positive_int)
    latest_attempt = checks.require("latest provider run attempt", run.get("latest_attempt"), positive_int)
    checks.equal("provider run attempt is superseded", run_attempt, latest_attempt)
    event = checks.require("provider run event", run.get("event"), lambda value: value in ("pull_request", "workflow_dispatch"))
    run_workflow = checks.require("run workflow ID", run.get("workflow_id"), positive_int)
    checks.equal("run workflow differs", run_workflow, workflow_id)
    checks.require("run workflow path", run.get("path"), lambda value: value == WORKFLOW)
    for field in ("repository_id", "head_repository_id"):
        actual = checks.require(f"run {field}", run.get(field), positive_int)
        checks.equal(f"run {field} differs from verified repository", actual, repository_id)
    checks.require("run status", run.get("status"), lambda value: value == "completed")
    checks.require("run conclusion", run.get("conclusion"), lambda value: value == "success")
    pr_numbers = run.get("pull_request_numbers")
    if pr_numbers is not None and (not _integer_list(pr_numbers) or pr_numbers not in ([], [number])):
        checks.conflicts.append("provider run references a different or ambiguous PR")

    attempt_run = checks.require("attempt-specific jobs run ID", attempt.get("run_id"), positive_int)
    attempt_number = checks.require("attempt-specific jobs number", attempt.get("number"), positive_int)
    checks.equal("job lookup belongs to another run", attempt_run, run_id)
    checks.equal("job lookup belongs to another attempt", attempt_number, run_attempt)
    job_id = checks.require("attempt validation job ID", job.get("id"), positive_int)
    actual_job_run = checks.require("validation job run ID", job.get("run_id"), positive_int)
    checks.equal("validation job belongs to another run", actual_job_run, run_id)
    checks.require("validation job name", job.get("name"), lambda value: value == "validate")
    checks.require("validation job status", job.get("status"), lambda value: value == "completed")
    checks.require("validation job conclusion", job.get("conclusion"), lambda value: value == "success")
    step_number = _step_checks(checks, job)
    capture_job = checks.require("capture job ID", capture.get("job_id"), positive_int)
    capture_step = checks.require("capture validation step number", capture.get("step_number"), positive_int)
    checks.equal("capture job differs", capture_job, job_id)
    checks.equal("capture step differs", capture_step, step_number)
    checked_marker = checks.require("validation step marker", capture.get("record"), valid_record)
    count = None
    tested = checks.require("observed checkout SHA", checkout.get("sha"), full_sha)
    checkout_repo = checks.require("checkout Git object repository ID", checkout.get("repository_id"), positive_int)
    checks.equal("checkout Git object repository differs", checkout_repo, repository_id)
    run_head = checks.require("provider run head field", run.get("head_sha"), full_sha)

    if checked_marker:
        count = marker["tests_executed"]
        for field, expected in (("run_id", run_id), ("run_attempt", run_attempt), ("event", event),
                                ("repository_id", repository_id), ("checkout_sha", tested)):
            checks.equal(f"marker {field} differs", marker[field], expected)
        if event == "pull_request" and marker["event"] == "pull_request":
            for field, expected in (("pr_number", number), ("head_sha", seen_head), ("base_sha", base),
                                    ("head_repository_id", repository_id), ("base_repository_id", repository_id)):
                checks.equal(f"marker {field} differs", marker[field], expected)

    if event == "pull_request":
        parents = checks.require("observed test-merge parents", checkout.get("parents"), _commit_pair)
        if parents and base and seen_head:
            checks.equal("test-merge parent tuple differs", parents, [base, seen_head])
        checks.equal("checkout differs from the current PR test merge", tested, pr_checkout)
        if run_head and seen_head and tested and run_head not in (seen_head, tested):
            checks.conflicts.append("provider run head is unrelated to the tested revision")
    elif event == "workflow_dispatch":
        checks.equal("dispatch checkout differs from the dispatched SHA", tested, run_head)

    return checks.report({
        "pr_number": number, "head_sha": head_sha, "base_sha": current_base,
        "checkout_sha": tested, "repository": slug, "run_id": run_id, "attempt": run_attempt,
        "job_id": job_id, "event": event, "tests_executed": count,
    }, separate=event == "workflow_dispatch")


def run_url(ci):
    if ci.get("repository") and positive_int(ci.get("run_id")):
        return f"https://github.com/{ci['repository']}/actions/runs/{ci['run_id']}"
    return None


def _safe_issue_reference(value, issue_url):
    if not isinstance(value, str) or not LINEAR_URL.fullmatch(value):
        return None
    if not isinstance(issue_url, str) or not LINEAR_URL.fullmatch(issue_url) or "#" in issue_url:
        return None
    if value.split("#", 1)[0] == issue_url:
        return value
    return None


def _previous_links(previous, repository):
    """Recover only the known public link shape from the old rendered section."""
    if not previous or not repository:
        return set()
    escape_slug = re.escape(repository)
    rows = {
        (int(run), int(attempt), head, base)
        for run, attempt, head, base in re.findall(
            rf"^  - \[Run ([1-9][0-9]{{0,18}})\]\(https://github\.com/{escape_slug}/actions/runs/\1\), "
            r"attempt ([1-9][0-9]{0,18}), head `([a-f0-9]{40})`, base `([a-f0-9]{40})`$",
            previous, re.MULTILINE,
        )
    }
    run = re.search(rf"^- CI: \[pass\]\(https://github\.com/{escape_slug}/actions/runs/"
                    r"([1-9][0-9]{0,18})\), attempt ([1-9][0-9]{0,18}), [1-9][0-9]* executed tests$",
                    previous, re.MULTILINE)
    head = re.search(r"^- Development PR head: `([a-f0-9]{40})`$", previous, re.MULTILINE)
    base = re.search(r"^- Target base: `([a-f0-9]{40})`$", previous, re.MULTILINE)
    if run and head and base:
        rows.add((int(run[1]), int(run[2]), head[1], base[1]))
    return rows


def _history(source, ci, previous):
    rows = source.get("history")
    if not ci.get("repository") or not ci.get("pr_number"):
        return []
    rows = rows if isinstance(rows, list) else []
    repo_id = _mapping(source.get("pr")).get("base_repository_id")
    references = {
        (run, attempt, head, base) for run, attempt, head, base in _previous_links(previous, ci["repository"])
        if positive_int(run) and positive_int(attempt) and (head, base) != (ci["head_sha"], ci["base_sha"])
    }
    for row in rows[:30]:
        row = _mapping(row)
        values = [row.get(key) for key in ("run_id", "attempt", "repository_id", "pr_number")]
        head, base = row.get("head_sha"), row.get("base_sha")
        if (all(positive_int(number) for number in values) and values[2:] == [repo_id, ci["pr_number"]]
                and full_sha(head) and full_sha(base) and (head, base) != (ci["head_sha"], ci["base_sha"])):
            references.add((values[0], values[1], head, base))
    return sorted(references)[-30:]


def _identity_lines(ci, source):
    def code(value):
        return f"`{value}`" if full_sha(value) else "unknown"

    lines = [f"- Development PR head: {code(ci['head_sha'])}",
             f"- Target base: {code(ci['base_sha'])}",
             f"- Actions checkout: {code(ci['checkout_sha'])}"]
    versions = _mapping(source.get("versions"))
    lines.append(f"- Observed main: {code(versions.get('main_sha'))}")
    lines.append(f"- Observed actual merge: {code(versions.get('actual_merge_sha'))}")
    pack = _mapping(versions.get("installed_pack"))
    version, digest = pack.get("version"), pack.get("sha256")
    if (isinstance(version, str) and len(version) <= 64 and PACK_VERSION.fullmatch(version)
            and isinstance(digest, str) and HEX_DIGEST.fullmatch(digest)):
        lines.append(f"- Installed pack: `{version}` at `{digest}`")
    else:
        lines.append("- Installed pack: unobserved")
    return lines


def render_section(record, context, *, previous=""):
    """Render a public projection of the current bound scope and quality inputs."""
    from gates import _quality_errors, assess
    from merge_authorization import READY_TO_REQUEST_MERGE

    candidate, observed = _mapping(record), _mapping(context)
    ready = assess(candidate, "ready", observed)
    if ready["errors"]:
        raise ValueError("Current approved scope and target are required for a PR summary")
    qa_result = assess(candidate, "qa", observed)
    readiness = assess(candidate, READY_TO_REQUEST_MERGE, observed)
    ci = readiness["pr_evidence"]
    source = _mapping(observed.get("pr_evidence"))
    if not ci["repository"] or not ci["pr_number"] or any(
        item.startswith("PR URL ") or item.startswith("observed PR differs")
        or item.startswith("PR base_repository_id differs")
        or item.startswith("PR head_repository_id differs")
        for item in ci["conflicts"]
    ) or not candidate.get("pr_url"):
        raise ValueError("Verified PR identity is required for a PR summary")
    expected_url = f"https://github.com/{ci['repository']}/pull/{ci['pr_number']}"
    if candidate["pr_url"] != expected_url or _mapping(source.get("pr")).get("number") != ci["pr_number"]:
        raise ValueError("Verified PR identity is required for a PR summary")

    issue_url = observed["task_reference"]["issue_url"]
    approval = _safe_issue_reference(candidate["requirements_approval"], issue_url)
    digest = candidate["scope_digest"]["scope_hash"]
    lines = [BEGIN, "## Factory PR evidence",
             f"- Approved scope: `{digest}`" + (f" ([approval]({approval}))" if approval else "")]
    lines.extend(_identity_lines(ci, source))
    if ci["status"] == "pass":
        url = run_url(ci)
        lines.append(f"- CI: [pass]({url}), attempt {ci['attempt']}, {ci['tests_executed']} executed tests")
    elif ci["status"] == "separate":
        lines.append("- CI: manual dispatch evidence only. Pull-request proof is pending.")
    else:
        lines.append(f"- CI: {ci['status']}. Current pull-request proof is pending.")

    if ci["status"] != "pass":
        for label, reasons in (("Missing facts", ci["missing"]), ("Conflicting facts", ci["conflicts"])):
            if reasons:
                lines.append(f"- {label}: {', '.join(reasons)}")

    review = _mapping(candidate.get("review"))
    review_url = _safe_issue_reference(review.get("evidence"), issue_url)
    if not qa_result["errors"]:
        lines.append("- Independent Code Review: pass" + (f" ([evidence]({review_url}))" if review_url else ""))
    else:
        lines.append("- Independent Code Review: awaiting current passing evidence")

    qa = _mapping(candidate.get("qa"))
    qa_errors = set(_quality_errors(candidate, "qa")) - {"qa: passing result required"}
    current_qa = not qa_errors and ci["status"] == "pass"
    criterion_status = {
        row["id"]: row["status"] for row in readiness.get("qa", {}).get("criteria", []) if current_qa
    }
    # Criterion IDs come from the already validated approved scope. Free-text QA
    # reasons, issue details, worker names, and evidence references are private.
    qa_url = _safe_issue_reference(qa.get("evidence"), issue_url)
    lines.append("- Independent QA:" + (f" [evidence]({qa_url})" if qa_url and current_qa else ""))
    for item in parse_scope(observed["scope_description"])["criteria"]:
        criterion = item["id"]
        # Reversible UTF-8 percent encoding keeps the display on one Markdown
        # line even when an approved ID contains Unicode, delimiters or spacing.
        label = quote(criterion, safe="")
        lines.append(f"  - `{label}`: {criterion_status.get(criterion, 'pending')}")
    findings = candidate.get("unresolved_findings")
    lines.append(f"- Open findings: {len(findings) if isinstance(findings, list) else 'unknown'}")
    lines.append("- Pending decision: owner merge decision" if readiness["ready_to_request_merge"]
                 else "- Pending decision: current CI, independent review and acceptance evidence")
    history = _history(source, ci, previous)
    if history:
        lines.append("- Historical CI (outside the current readiness decision):")
        for run_id, attempt, head, base in history:
            url = run_url({"repository": ci["repository"], "run_id": run_id})
            lines.append(f"  - [Run {run_id}]({url}), attempt {attempt}, head `{head}`, base `{base}`")
    lines.append(END)
    return "\n".join(lines)


def _section_span(body):
    if not isinstance(body, str) or len(body) > MAX_BODY_BYTES or len(body.encode("utf-8")) > MAX_BODY_BYTES:
        raise ValueError("PR body is unavailable or too large")
    if body.count(BEGIN) != 1 or body.count(END) != 1:
        raise ValueError("Exactly one evidence section is required")
    start, end = body.index(BEGIN), body.index(END)
    stop = end + len(END)
    if (start >= end or (start and body[start - 1] != "\n")
            or not body[start + len(BEGIN):].startswith(("\n", "\r\n"))
            or (stop < len(body) and not body[stop:].startswith(("\n", "\r\n")))):
        raise ValueError("Evidence section boundaries are malformed")
    fence = None
    for line in body[:stop].splitlines():
        if line in (BEGIN, END) and fence is not None:
            raise ValueError("Evidence section markers cannot be inside a fenced example")
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker and fence is None:
            fence = marker[1]
        elif marker and marker[1].startswith(fence) and not marker[2].strip():
            fence = None
    return start, stop


def replace_section(body, section):
    """Replace exactly one line-delimited section and preserve all outside bytes."""
    start, stop = _section_span(body)
    sep = "\r\n" if body[start + len(BEGIN):].startswith("\r\n") else "\n"
    updated = body[:start] + section.replace("\n", sep) + body[stop:]
    if len(updated) > MAX_BODY_BYTES or len(updated.encode("utf-8")) > MAX_BODY_BYTES:
        raise ValueError("Rendered PR body exceeds its byte limit")
    return updated


def render_body(record, context, body):
    """Carry prior safe links into history without using them as current proof."""
    start, stop = _section_span(body)
    section = render_section(record, context, previous=body[start:stop].replace("\r\n", "\n"))
    return replace_section(body, section)


def _read_text(path, max_bytes=MAX_INPUT_BYTES):
    with path.open("rb") as stream:
        raw = stream.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("Evidence input exceeds its byte limit")
    return raw.decode("utf-8")


def _read_json(path):
    return json.loads(_read_text(path), object_pairs_hook=_unique_pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    capture = sub.add_parser("capture", help="Extract the known validation step marker from a private job log")
    capture.add_argument("job", type=Path)
    capture.add_argument("log", type=Path)
    verify = sub.add_parser("verify", help="Verify current PR evidence, offline")
    verify.add_argument("record", type=Path)
    verify.add_argument("--context", required=True, type=Path)
    render = sub.add_parser("render", help="Print the proposed PR body with one replaced section")
    render.add_argument("record", type=Path)
    render.add_argument("--context", required=True, type=Path)
    render.add_argument("--body", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "capture":
            job = _read_json(args.job)
            matches = [step for step in job["steps"] if step.get("name") == VALIDATE_STEP]
            if len(matches) != 1:
                raise ValueError("Exactly one validation step is required")
            print(json.dumps(capture_job_log(job["id"], matches[0], _read_text(args.log))))
            return 0
        record, context = _read_json(args.record), _read_json(args.context)
        if args.command == "render":
            result = render_body(record, context, _read_text(args.body, MAX_BODY_BYTES))
            sys.stdout.buffer.write(result.encode("utf-8"))
            return 0
        from gates import assess
        result = assess(record, "review", context)
        if "pr_evidence" not in result:
            raise ValueError("Current approved scope and target are required for PR evidence")
        ci = result["pr_evidence"]
        print(json.dumps({**ci, "review_gate_passed": not result["errors"],
                          "errors": result["errors"]}, indent=2))
        return int(bool(result["errors"]))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError):
        print("PR evidence could not be read, bound or rendered.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
