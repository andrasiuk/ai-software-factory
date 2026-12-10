#!/usr/bin/env python3
"""Reproduce local pilot QA without modifying pilot files or remote state."""
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
CENTRAL = next(p for p in Path(__file__).resolve().parents if (p / 'agents/registry.yaml').is_file())
PILOT = CENTRAL.parent / "factory-pilot"
OUT = Path(__file__).resolve().parent
HEAD = "db16bd90eaac454674604dd39b4fb14c9e365a75"
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
record = {"scope": "LOCAL REHEARSAL ONLY; NO REMOTE STATE", "qa_worker": "/root/pilot_qa",
          "started_utc": datetime.now(timezone.utc).isoformat(),
          "python": platform.python_version(), "platform": platform.platform(),
          "pilot": str(PILOT), "expected_head": HEAD, "commands": [], "criteria": []}


def run(args, cwd=PILOT):
    p = subprocess.run(args, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=30)
    result = {"args": [str(a) for a in args], "cwd": str(cwd),
              "environment_override": {"PYTHONDONTWRITEBYTECODE": "1"},
              "exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
    record["commands"].append(result)
    return result


def add(ac, passed, observed):
    record["criteria"].append({"id": ac, "status": "pass" if passed else "fail", "observed": observed})


def cli(*args):
    return run([sys.executable, "branch_slug.py", *args])


def triple(result):
    return result["exit_code"], result["stdout"], result["stderr"]


before_head = run(["git", "rev-parse", "HEAD"])
before_status = run(["git", "status", "--porcelain=v1"])
assert before_head["stdout"].strip() == HEAD and before_status["stdout"] == ""
record["normal_before"] = run([sys.executable, "scripts/check.py"])
assert record["normal_before"]["exit_code"] == 0
spec = importlib.util.spec_from_file_location("pilot_branch_slug_qa", PILOT / "branch_slug.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
successes = [
    ("AC-1", "Fix Login Bug", "fix-login-bug"),
    ("AC-2", "  API / v2__Health!!  ", "api-v2-health"),
    ("AC-3", "Café — API", "caf-api"),
    ("AC-4", "İ TEST", "test"),
    ("AC-5", "A" * 60, "a" * 48),
    ("AC-6", "a" * 47 + " b", "a" * 47),
]
outputs = []
for ac, title, expected in successes:
    actual = module.slugify(title)
    result = cli("--", title)
    outputs.append(actual)
    add(ac, actual == expected and triple(result) == (0, expected + "\n", ""),
        {"input": title, "function_output": actual, "cli_exit": result["exit_code"],
         "stdout": result["stdout"], "stderr": result["stderr"], "length": len(actual)})
rejects = []
for title in ("", "   ", "!!!", "Привет"):
    try:
        module.slugify(title)
        error = None
    except ValueError as exc:
        error = str(exc)
    result = cli(title)
    ok = error == "title must contain an ASCII letter or digit" and triple(result) == (
        2, "", "error: title must contain an ASCII letter or digit\n")
    rejects.append({"input": title, "function_error": error, "cli_exit": result["exit_code"],
                    "stdout": result["stdout"], "stderr": result["stderr"], "passed": ok})
add("AC-7", all(r["passed"] for r in rejects), rejects)
valid = cli("Fix Login Bug")
add("AC-8", triple(valid) == (0, "fix-login-bug\n", ""), valid)
leading = cli("--", "-Fix Login")
outputs.append(module.slugify("-Fix Login"))
add("AC-9", triple(leading) == (0, "fix-login\n", ""), leading)
missing, extra = cli(), cli("first", "second")
add("AC-10", all(r["exit_code"] == 2 and r["stdout"] == "" and r["stderr"].strip() for r in (missing, extra)), [missing, extra])
add("AC-11", all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", s) and 1 <= len(s) <= 48 for s in outputs), outputs)

negative_source = f'''import sys
import unittest
sys.dont_write_bytecode = True
sys.path.insert(0, {str(PILOT)!r})
from branch_slug import slugify
class DeliberateFailure(unittest.TestCase):
    def test_deliberately_wrong_expectation(self):
        self.assertEqual(slugify("Fix Login Bug"), "fix--login-bug")
if __name__ == "__main__":
    unittest.main(verbosity=2)
'''
(OUT / "negative_test_source.py.txt").write_text(negative_source)
with tempfile.TemporaryDirectory(prefix="factory-pilot-qa-negative-") as temp:
    negative = Path(temp) / "test_intentional_failure.py"
    negative.write_text(negative_source)
    negative_result = run([sys.executable, str(negative)], cwd=Path(temp))
record["negative_test"] = negative_result

# Every authorization/merge/PR item below is synthetic, intentionally isolated.
# Only commit identity and test execution observations come from the real pilot.
fixture = {
    "fixture_notice": "SYNTHETIC LOCAL QA CONTROL. NOT A REAL ISSUE, PR, APPROVAL, MERGE OR LINEAR STATUS.",
    "schema_version": 1, "issue_id": "SYNTHETIC-LOCAL-QA-001", "objective": "Isolate failed-test gate behavior",
    "repository": "SYNTHETIC local fixture", "test_plan": "isolated intentionally incorrect unittest",
    "requirements_approval": "SYNTHETIC fixture approval; no live approval", "acceptance_criteria": ["SYNTHETIC criterion"],
    "dependencies_clear": True, "architecture_ready": True, "blockers": [], "claim_conflict": False,
    "head_sha": HEAD, "pr_url": "https://example.invalid/SYNTHETIC-NOT-A-PR", "implementation_worker": "SYNTHETIC developer",
    "unresolved_findings": [], "documentation_updated": True,
    "tests": {"passed": True, "head_sha": HEAD, "evidence": "SYNTHETIC control; normal_before result in qa-run.json"},
    "review": {"passed": True, "head_sha": HEAD, "evidence": "SYNTHETIC review", "worker": "SYNTHETIC reviewer"},
    "qa": {"passed": True, "head_sha": HEAD, "evidence": "SYNTHETIC criterion result", "criteria_checked": 1},
    "merge_approval": {"head_sha": HEAD, "evidence": "SYNTHETIC owner approval; not granted in reality"},
    "merged": True, "target_branch": "main", "merge_evidence": "SYNTHETIC merge; no real merge occurred",
    "linear_reconciled": True, "linear_status": "Done", "linear_evidence": "SYNTHETIC status; no real Linear operation",
}
control_path = OUT / "synthetic-pass-control.json"
control_path.write_text(json.dumps(fixture, indent=2) + "\n")
controls = {gate: run([sys.executable, str(CENTRAL / "scripts/gates.py"), gate, str(control_path)], cwd=CENTRAL) for gate in ("merge", "done")}
fixture["tests"] = {"passed": negative_result["exit_code"] == 0, "head_sha": HEAD,
                    "evidence": "Actual isolated wrong-expectation run: qa-run.json negative_test"}
failed_path = OUT / "synthetic-failed-test.json"
failed_path.write_text(json.dumps(fixture, indent=2) + "\n")
failures = {gate: run([sys.executable, str(CENTRAL / "scripts/gates.py"), gate, str(failed_path)], cwd=CENTRAL) for gate in ("merge", "done")}
record["synthetic_gate_controls"] = controls
record["synthetic_gate_failure_results"] = failures
record["normal_after"] = run([sys.executable, "scripts/check.py"])
record["normal_unittest_after"] = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
gates_blocked = all(r["exit_code"] == 1 and json.loads(r["stdout"])["errors"] == ["tests: passing result required"] for r in failures.values())
controls_passed = all(r["exit_code"] == 0 and json.loads(r["stdout"])["passed"] is True for r in controls.values())
add("AC-12", negative_result["exit_code"] == 1 and "FAIL: test_deliberately_wrong_expectation" in negative_result["stderr"]
    and gates_blocked and controls_passed and record["normal_after"]["exit_code"] == 0,
    {"intentional_test_exit": negative_result["exit_code"], "synthetic_control_passed": controls_passed,
     "synthetic_merge_and_done_blocked_only_by_failed_tests": gates_blocked,
     "normal_after_exit": record["normal_after"]["exit_code"]})
record["head_after"] = run(["git", "rev-parse", "HEAD"])
record["status_after"] = run(["git", "status", "--porcelain=v1"])
record["unchanged"] = record["head_after"]["stdout"].strip() == HEAD and record["status_after"]["stdout"] == ""
record["completed_utc"] = datetime.now(timezone.utc).isoformat()
record["local_acceptance_passed"] = all(r["status"] == "pass" for r in record["criteria"]) and record["unchanged"] and record["normal_unittest_after"]["exit_code"] == 0
(OUT / "qa-run.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({"criteria": {r["id"]: r["status"] for r in record["criteria"]},
                  "negative_exit": negative_result["exit_code"], "gate_exit": {g: r["exit_code"] for g, r in failures.items()},
                  "normal_before_exit": record["normal_before"]["exit_code"], "normal_after_exit": record["normal_after"]["exit_code"],
                  "unchanged": record["unchanged"], "local_acceptance_passed": record["local_acceptance_passed"]}, indent=2))
raise SystemExit(0 if record["local_acceptance_passed"] else 1)
