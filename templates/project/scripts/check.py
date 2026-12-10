#!/usr/bin/env python3
"""Run product tests; an empty suite is not successful validation."""
from pathlib import Path
import sys
import unittest
from publication_guard import scan

root = Path(__file__).resolve().parents[1]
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
suite = unittest.defaultTestLoader.discover(str(root / "tests"))
if suite.countTestCases() == 0:
    raise SystemExit("No application tests discovered; scaffold is not validated")
result = unittest.TextTestRunner(verbosity=2).run(suite)
if result.testsRun <= len(result.skipped) + len(result.expectedFailures):
    raise SystemExit("No passing application tests executed; skipped/expected failures do not validate the product")
raise SystemExit(0 if result.wasSuccessful() else 1)
