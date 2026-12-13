#!/usr/bin/env python3
"""Validate infrastructure contracts and run offline behavioral tests."""
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import unittest
from urllib.parse import unquote
from ci_evidence import capture, run_tests
from publication_guard import scan
from select_role import registry_errors, resolve

ROOT = Path(__file__).resolve().parents[1]
ROLES = {"business-analyst", "project-manager", "solution-architect", "tech-lead",
         "frontend-developer", "backend-developer", "fullstack-developer",
         "code-reviewer", "qa-engineer", "devops-engineer", "prompt-engineer"}


def workflow_errors(document):
    if not isinstance(document, dict):
        return ["workflow must be an object"]
    errors = []
    events = document.get("on")
    if not isinstance(events, dict) or "pull_request" not in events or set(events) - {"pull_request", "workflow_dispatch"}:
        errors.append("PR trigger required; no unapproved events")
    if document.get("permissions") != {"contents": "read"}:
        errors.append("CI token permissions too broad")
    jobs = document.get("jobs")
    if not isinstance(jobs, dict) or set(jobs) != {"validate"}:
        return errors + ["one validate job required"]
    for job in jobs.values():
        if not isinstance(job, dict):
            errors.append("job must be an object")
            continue
        timeout = job.get("timeout-minutes")
        if "if" in job or type(timeout) is not int or not 1 <= timeout <= 5:
            errors.append("CI cost guard missing")
        if job.get("runs-on") != "ubuntu-latest" or "strategy" in job:
            errors.append("only a single standard Ubuntu runner is approved")
        steps = job.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append("nonempty steps required")
            continue
        first = steps[0]
        if not isinstance(first, dict) or first.get("env") != {"FACTORY_CI_ENABLED": "${{ vars.FACTORY_CI_ENABLED }}"} or first.get("run") != 'test "$FACTORY_CI_ENABLED" = "true"' or "if" in first or first.get("continue-on-error"):
            errors.append("CI must fail when execution is not approved")
        if job.get("continue-on-error"):
            errors.append("required CI must not ignore failure")
        checkout = [step for step in steps if isinstance(step, dict) and step.get("name") == "Checkout reviewed revision"]
        if (len(checkout) != 1 or checkout[0].get("with") != {"persist-credentials": False}
                or not isinstance(checkout[0].get("uses"), str)
                or not re.fullmatch(r"actions/checkout@[a-f0-9]{40}", checkout[0]["uses"])
                or "if" in checkout[0] or checkout[0].get("continue-on-error")):
            errors.append("required pinned checkout must execute without persisting credentials")
        validation = [step for step in steps if isinstance(step, dict) and step.get("name") == "Validate offline"]
        if len(validation) != 1 or validation[0] != {
            "name": "Validate offline", "run": "python3 scripts/check.py",
            "env": {"FACTORY_CI_EVIDENCE": "1"},
        }:
            errors.append("required offline validation must execute, emit evidence, and propagate failure")
        for step in steps:
            if not isinstance(step, dict):
                errors.append("step must be an object")
                continue
            action = step.get("uses")
            if action is not None and (not isinstance(action, str) or not re.fullmatch(r"[^@]+@[0-9a-f]{40}", action)):
                errors.append("unpinned action")
            if isinstance(action, str) and action.startswith("actions/checkout@") and step.get("with", {}).get("persist-credentials") is not False:
                errors.append("checkout must not persist credentials")
    return errors


def linear_errors(document):
    expected = {"Backlog": "backlog", "Analysis": "unstarted", "Requirements Review": "unstarted",
                "Ready for Development": "unstarted", "In Progress": "started", "Code Review": "started",
                "QA Testing": "started", "Changes Requested": "started", "Ready to Merge": "started",
                "Done": "completed", "Blocked": "started", "Cancelled": "canceled"}
    if not isinstance(document, dict):
        return ["Linear config must be an object"]
    errors = []
    if document.get("schema_version") != 1 or document.get("team") != {"name": "Engineering", "identifier": "ENG"}:
        errors.append("Linear schema/team mismatch")
    projects = document.get("projects")
    if (not isinstance(projects, list) or not projects or
            not all(isinstance(name, str) and name.isprintable() and name == name.strip() for name in projects) or
            len({name.casefold() for name in projects}) != len(projects)):
        errors.append("project configuration requires distinct nonempty names")
    states = document.get("states", [])
    if not isinstance(states, list) or len(states) != len(expected) or not all(isinstance(s, dict) for s in states):
        errors.append("twelve state objects required")
    elif {s.get("name"): s.get("category") for s in states} != expected:
        errors.append("state/category mapping mismatch")
    transitions = document.get("transitions")
    if not isinstance(transitions, dict) or set(transitions) != set(expected):
        errors.append("complete transition graph required")
    else:
        for state, destinations in transitions.items():
            if not isinstance(destinations, list) or not all(isinstance(d, str) and d in expected for d in destinations):
                errors.append(f"invalid transition from {state}")
        required_edges = [("Backlog", "Analysis"), ("Analysis", "Requirements Review"),
                          ("Requirements Review", "Ready for Development"), ("Ready for Development", "In Progress"),
                          ("In Progress", "Code Review"), ("Code Review", "QA Testing"),
                          ("QA Testing", "Ready to Merge"), ("Ready to Merge", "Done"),
                          ("Analysis", "Blocked"), ("Requirements Review", "Analysis"),
                          ("Code Review", "Changes Requested"), ("QA Testing", "Changes Requested"),
                          ("Changes Requested", "In Progress")]
        for start, end in required_edges:
            if not isinstance(transitions.get(start), list) or end not in transitions[start]:
                errors.append(f"missing transition {start} -> {end}")
        if any("Done" in dst for start, dst in transitions.items() if isinstance(dst, list) and start != "Ready to Merge"):
            errors.append("Done only follows Ready to Merge")
    if not isinstance(document.get("label_groups"), dict) or not document.get("initial_labels"):
        errors.append("label configuration required")
    if not isinstance(document.get("views"), dict) or len(document["views"]) != 7:
        errors.append("seven view definitions required")
    return errors


def validate(root=ROOT):
    errors = []
    required = ["AGENTS.md", "README.md", "CHANGELOG.md", "agents/registry.yaml",
                "docs/SETUP_AUDIT.md", "docs/IMPLEMENTATION_REPORT.md",
                "docs/SETUP_GUIDE.md", "docs/SDLC.md", "docs/ARCHITECTURE.md",
                "config/linear-workflow.json", ".github/workflows/validate.yml",
                "templates/ci/python-stdlib.yml",
                "templates/project/.github/workflows/validate.yml"]
    for name in required:
        path = root / name
        if not path.is_file() or not path.stat().st_size:
            errors.append(f"missing/empty required file: {name}")
    try:
        registry = json.loads((root / "agents/registry.yaml").read_text())
        metadata_errors = registry_errors(registry)
        if metadata_errors:
            raise ValueError('; '.join(metadata_errors))
        ids = [r["id"] for r in registry["roles"]]
        if set(ids) != ROLES or len(ids) != len(ROLES):
            errors.append("role registry must contain exactly the eleven unique employees")
        if not (root / registry["shared_contract"]).is_file():
            errors.append("shared contract missing")
        for role in registry["roles"] + registry.get("owner_roles", []):
            prompt = (root / role["prompt"]).read_text()
            skill = (root / role["skill"]).read_text()
            if f'Version: `{role["version"]}`' not in prompt or f'version: "{role["version"]}"' not in skill:
                errors.append(f'version mismatch: {role["id"]}')
            if not skill.startswith("---\nname: factory-" + role["id"] + "\n"):
                errors.append(f'invalid skill frontmatter: {role["id"]}')
            if role.get('enabled'):
                resolve(root, role['id'])
        source = json.loads((root / "agents/lyra-source.json").read_text())
        if source.get("distribution") != "external-local-only" or "bundled_path" in source:
            errors.append("Lyra must remain an external local dependency")
        if not isinstance(source.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", source["sha256"]):
            errors.append("Lyra provenance requires the observed source hash")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"registry: {exc}")
    for folder in ("scripts", "tests"):
        for path in (root / folder).rglob("*.py"):
            try:
                ast.parse(path.read_text(), filename=str(path))
            except SyntaxError as exc:
                errors.append(f"Python syntax: {exc}")
    workflows = [*(root / ".github/workflows").glob("*.yml"),
                 *(root / "templates/ci").glob("*.yml"),
                 *(root / "templates/project/.github/workflows").glob("*.yml")]
    for path in [*(root / "config").glob("*.json"), *workflows]:
        try:
            document = json.loads(path.read_text())
            if path in workflows:
                errors.extend(f"{path.relative_to(root)}: {e}" for e in workflow_errors(document))
            elif path.name == "linear-workflow.json":
                errors.extend(f"Linear config: {e}" for e in linear_errors(document))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"configuration {path.name}: {exc}")
    for path in (root / "config").glob("*.toml"):
        try:
            tomllib.loads(path.read_text())
        except (OSError, ValueError) as exc:
            errors.append(f"configuration {path.name}: {exc}")
    # Check actual relative Markdown references; ignore code examples and URLs.
    for path in root.rglob("*.md"):
        if any(part in {".git", ".factory-runtime"} for part in path.parts):
            continue
        content = re.sub(r"```.*?```", "", path.read_text(), flags=re.S)
        for link in re.findall(r"\]\(([^)]+)\)", content):
            link = link.split("#", 1)[0].strip("<>")
            if not link or "://" in link or link.startswith(("mailto:", "/")) or "{{" in link:
                continue
            if not (path.parent / unquote(link)).exists():
                errors.append(f"broken link: {path.relative_to(root)} -> {link}")
    return errors


def main():
    try:
        observed = capture(ROOT)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
        print("CI checkout or validation evidence unavailable; validation refused.", file=sys.stderr)
        return 1
    os.environ.pop("FACTORY_CI_EVIDENCE", None)
    try:
        _, findings = scan(ROOT)
    except (OSError, ValueError, UnicodeError):
        print('Publication inventory unavailable; validation refused.', file=sys.stderr)
        return 2
    if findings:
        print(json.dumps({'publication_guard': findings}, indent=2), file=sys.stderr)
        return 1
    errors = validate()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Structure, configuration, prompt versions, links and Python syntax: PASS", flush=True)
    try:
        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        return run_tests(suite, observed, "No passing Factory tests executed")
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
        print("CI checkout or validation evidence unavailable; validation refused.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
