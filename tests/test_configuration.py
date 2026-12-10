import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check import ROOT, linear_errors, validate, workflow_errors


class ConfigurationTests(unittest.TestCase):
    def test_linear_schema_and_unsafe_done_transition(self):
        self.assertTrue(linear_errors({}))
        config = json.loads((ROOT / "config/linear-workflow.json").read_text())
        self.assertEqual(linear_errors(config), [])
        config["transitions"]["In Progress"].append("Done")
        self.assertTrue(linear_errors(config))

    def test_missing_or_unapproved_ci_is_rejected(self):
        self.assertTrue(workflow_errors({}))
        config = json.loads((ROOT / ".github/workflows/validate.yml").read_text())
        self.assertEqual(workflow_errors(config), [])
        config["jobs"]["validate"].pop("if")
        self.assertTrue(workflow_errors(config))

    def test_validator_reaches_templates_and_linear_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "fixture"
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", "__pycache__", ".codex", ".aws"))
            for name in ("templates/ci/python-stdlib.yml", "templates/project/.github/workflows/validate.yml"):
                (target / name).write_text("not a workflow")
            (target / "config/linear-workflow.json").write_text("{}")
            errors = validate(target)
            self.assertTrue(any("python-stdlib.yml" in e for e in errors))
            self.assertTrue(any("validate.yml" in e for e in errors))
            self.assertTrue(any("Linear config" in e for e in errors))

    def test_missing_ci_templates_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "fixture"
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", "__pycache__", ".codex", ".aws"))
            for name in ("templates/ci/python-stdlib.yml", "templates/project/.github/workflows/validate.yml"):
                (target / name).unlink()
            errors = validate(target)
            self.assertTrue(any("missing/empty required file: templates/ci/python-stdlib.yml" in e for e in errors))
            self.assertTrue(any("missing/empty required file: templates/project/.github/workflows/validate.yml" in e for e in errors))
