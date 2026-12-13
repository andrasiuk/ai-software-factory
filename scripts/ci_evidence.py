"""Emit a bounded checkout and validation record inside the existing CI step."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess
import unittest


MARKER = "FACTORY_CI_EVIDENCE_V1 "
MAX_MARKER_BYTES = 2048
MAX_EVENT_BYTES = 2 * 1024 * 1024
EVENTS = ("pull_request", "workflow_dispatch")
COMMON_FIELDS = {"event", "repository_id", "run_id", "run_attempt", "checkout_sha", "tests_executed"}
PR_FIELDS = {"pr_number", "head_sha", "base_sha", "head_repository_id", "base_repository_id"}


def positive_int(value):
    return type(value) is int and 0 < value <= 2**63 - 1


def full_sha(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{40}", value) is not None


def valid_record(record):
    if not isinstance(record, dict) or record.get("event") not in EVENTS:
        return False
    is_pr = record["event"] == "pull_request"
    if set(record) != COMMON_FIELDS | (PR_FIELDS if is_pr else set()):
        return False
    sha_keys = {"checkout_sha"} | ({"head_sha", "base_sha"} if is_pr else set())
    return all(full_sha(record[key]) if key in sha_keys else positive_int(record[key])
               for key in record if key != "event")


def _number(value):
    if not isinstance(value, str) or re.fullmatch(r"[1-9][0-9]{0,18}", value) is None:
        raise ValueError("Invalid CI number")
    number = int(value)
    if not positive_int(number):
        raise ValueError("CI number outside supported range")
    return number


def _head(root):
    value = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD^{commit}"], cwd=root,
        text=True, stderr=subprocess.DEVNULL, timeout=5,
    ).strip()
    if not full_sha(value):
        raise ValueError("Invalid checkout SHA")
    return value


def _unique_fields(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError("Duplicate CI field")
        document[key] = value
    return document


def _pr_fields(env, repository_id):
    with Path(env["GITHUB_EVENT_PATH"]).open("rb") as event_file:
        event_bytes = event_file.read(MAX_EVENT_BYTES + 1)
    if len(event_bytes) > MAX_EVENT_BYTES:
        raise ValueError("CI event exceeds safe input bound")
    event = json.loads(event_bytes, object_pairs_hook=_unique_fields)
    pr = event["pull_request"]
    head, base = pr["head"], pr["base"]
    number = event["number"]
    if not positive_int(number) or env["GITHUB_REF"] != f"refs/pull/{number}/merge":
        raise ValueError("PR event does not match merge ref")
    if type(event["repository"]["id"]) is not int or event["repository"]["id"] != repository_id:
        raise ValueError("CI event does not match repository")
    if type(base["repo"]["id"]) is not int or base["repo"]["id"] != repository_id:
        raise ValueError("PR base does not match repository")
    return {"pr_number": number, "head_sha": head["sha"], "base_sha": base["sha"],
            "head_repository_id": head["repo"]["id"], "base_repository_id": base["repo"]["id"]}


@dataclass(frozen=True)
class Capture:
    root: Path
    fields: dict

    def emit(self, count):
        """Refuse invalid or changed validation evidence without raw diagnostics."""
        if not positive_int(count) or _head(self.root) != self.fields["checkout_sha"]:
            raise ValueError("CI validation did not execute on the original checkout")
        record = {**self.fields, "tests_executed": count}
        if not valid_record(record):
            raise ValueError("Invalid CI validation metadata")
        message = MARKER + json.dumps(record, sort_keys=True, separators=(",", ":"))
        if len(message.encode("ascii")) > MAX_MARKER_BYTES:
            raise ValueError("CI validation metadata exceeds its output bound")
        print(message, flush=True)


def capture(root, env=None):
    """Capture only the documented CI variables, before discovery or tests."""
    env = os.environ if env is None else env
    if env.get("FACTORY_CI_EVIDENCE") != "1":
        return None
    if env.get("GITHUB_ACTIONS") != "true" or env.get("GITHUB_EVENT_NAME") not in EVENTS:
        raise ValueError("CI evidence requires a supported GitHub Actions event")
    root = Path(root)
    fields = {
        "event": env["GITHUB_EVENT_NAME"],
        "repository_id": _number(env["GITHUB_REPOSITORY_ID"]),
        "run_id": _number(env["GITHUB_RUN_ID"]),
        "run_attempt": _number(env["GITHUB_RUN_ATTEMPT"]),
        "checkout_sha": _head(root),
    }
    if fields["checkout_sha"] != env["GITHUB_SHA"]:
        raise ValueError("Actual checkout does not match GitHub Actions SHA")
    if fields["event"] == "pull_request":
        fields.update(_pr_fields(env, fields["repository_id"]))
    if not valid_record({**fields, "tests_executed": 1}):
        raise ValueError("Invalid CI execution context")
    return Capture(root, fields)


class _CountingTestResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passing_count = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passing_count += 1


def run_tests(suite, observed, empty_message):
    result = unittest.TextTestRunner(verbosity=2, resultclass=_CountingTestResult).run(suite)
    if not result.wasSuccessful():
        return 1
    count = result.passing_count
    if count <= 0:
        print(empty_message)
        return 1
    if observed is not None:
        observed.emit(count)
    return 0
