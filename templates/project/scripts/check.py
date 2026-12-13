#!/usr/bin/env python3
"""Run product tests; an empty suite is not successful validation."""
import os
import subprocess
from pathlib import Path
import sys
import unittest
from ci_evidence import capture, run_tests
from publication_guard import scan

root = Path(__file__).resolve().parents[1]
try:
    observed = capture(root)
except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
    raise SystemExit("CI checkout or validation evidence unavailable; validation refused.") from None
os.environ.pop("FACTORY_CI_EVIDENCE", None)
if (root / ".git").exists():
    try:
        _, findings = scan(root)
    except (OSError, ValueError, UnicodeError):
        raise SystemExit('Publication inventory unavailable; validation refused.') from None
    if findings:
        for finding in findings:
            print(finding)
        raise SystemExit("Publication checks failed")
else:
    print('Publication scan NOT RUN (no Git inventory); product tests only.', flush=True)
sys.path.insert(0, str(root))
if not (root / "tests").is_dir():
    raise SystemExit("No application tests exist; scaffold is not validated")
try:
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    if suite.countTestCases() == 0:
        raise SystemExit("No application tests discovered; scaffold is not validated")
    status = run_tests(suite, observed, "No passing application tests executed; skipped/expected failures do not validate the product")
except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
    raise SystemExit("CI checkout or validation evidence unavailable; validation refused.") from None
raise SystemExit(status)
