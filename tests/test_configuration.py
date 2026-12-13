from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check import ROOT, linear_errors, validate, workflow_errors


@contextmanager
def configuration_fixture(source=ROOT):
    source = source.resolve(strict=True)
    # Capture file names before allocating the fixture, even if TMPDIR is in source.
    names = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=source,
    ).split(b"\0")
    try:
        temporary = tempfile.TemporaryDirectory(prefix="factory-configuration-")
    except OSError:
        raise RuntimeError("could not allocate a private configuration fixture directory") from None

    with temporary as directory:
        target = Path(directory) / "fixture"
        target.mkdir()
        invalid_source = "configuration fixture requires regular files inside the checkout"
        for raw_name in filter(None, names):
            name = Path(os.fsdecode(raw_name))
            path = source / name
            if not path.is_relative_to(source) or path.resolve() != path:
                raise ValueError(invalid_source)
            try:
                mode = path.lstat().st_mode
            except FileNotFoundError:
                # The index still lists paths with unstaged deletions.
                continue
            if not stat.S_ISREG(mode):
                raise ValueError(invalid_source)
            destination = target / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
        yield target


class ConfigurationTests(unittest.TestCase):
    def test_linear_schema_and_unsafe_done_transition(self):
        self.assertTrue(linear_errors({}))
        config = json.loads((ROOT / "config/linear-workflow.json").read_text())
        self.assertEqual(linear_errors(config), [])
        config["transitions"]["In Progress"].append("Done")
        self.assertTrue(linear_errors(config))

    def test_linear_project_configuration_is_independent_of_transition_policy(self):
        config = json.loads((ROOT / "config/linear-workflow.json").read_text())
        config["projects"].append("Synthetic Third Project")
        self.assertEqual(linear_errors(config), [])
        config["projects"] = ["Synthetic Single Project"]
        self.assertEqual(linear_errors(config), [])
        config["states"][0]["category"] = "completed"
        config["transitions"]["Analysis"].append("Done")
        self.assertIn("state/category mapping mismatch", linear_errors(config))
        self.assertIn("Done only follows Ready to Merge", linear_errors(config))

    def test_linear_project_configuration_refuses_invalid_names(self):
        for projects in ("not a list", [], [False], [" "], ["First", "first"], ["First\nSecond"]):
            with self.subTest(projects=projects):
                config = json.loads((ROOT / "config/linear-workflow.json").read_text())
                config["projects"] = projects
                self.assertIn("project configuration requires distinct nonempty names", linear_errors(config))

    def test_missing_or_unapproved_ci_is_rejected(self):
        self.assertTrue(workflow_errors({}))
        config = json.loads((ROOT / ".github/workflows/validate.yml").read_text())
        self.assertEqual(workflow_errors(config), [])
        config["jobs"]["validate"]["if"] = "false"
        self.assertTrue(workflow_errors(config))

    def test_validator_reaches_templates_and_linear_configuration(self):
        with configuration_fixture() as target:
            self.assertEqual(validate(target), [])
            for name in ("templates/ci/python-stdlib.yml", "templates/project/.github/workflows/validate.yml"):
                (target / name).write_text("not a workflow")
            (target / "config/linear-workflow.json").write_text("{}")
            errors = validate(target)
            self.assertTrue(any("python-stdlib.yml" in e for e in errors))
            self.assertTrue(any("validate.yml" in e for e in errors))
            self.assertTrue(any("Linear config" in e for e in errors))

    def test_missing_ci_templates_are_rejected(self):
        with configuration_fixture() as target:
            self.assertEqual(validate(target), [])
            for name in ("templates/ci/python-stdlib.yml", "templates/project/.github/workflows/validate.yml"):
                (target / name).unlink()
            errors = validate(target)
            self.assertTrue(any("missing/empty required file: templates/ci/python-stdlib.yml" in e for e in errors))
            self.assertTrue(any("missing/empty required file: templates/project/.github/workflows/validate.yml" in e for e in errors))

    def test_configuration_fixture_omits_an_unstaged_deletion(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            subprocess.run(["git", "init", "--quiet", str(source)], check=True)
            optional = source / "optional.txt"
            optional.write_text("Synthetic tracked content.\n")
            subprocess.run(["git", "add", "--", optional.name], cwd=source, check=True)
            optional.unlink()
            (source / "present.txt").write_text("Synthetic current content.\n")

            with configuration_fixture(source) as target:
                self.assertFalse((target / optional.name).exists())
                self.assertEqual((target / "present.txt").read_text(), "Synthetic current content.\n")

    def test_configuration_fixture_rejects_a_symlink(self):
        for link_target in ("outside.txt", "absent.txt"):
            with self.subTest(link_target=link_target), tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / "source"
                subprocess.run(["git", "init", "--quiet", str(source)], check=True)
                outside = Path(tmp) / "outside.txt"
                outside.write_text("Synthetic content outside the fixture source.\n")
                target = outside if link_target == outside.name else Path(link_target)
                (source / "linked.txt").symlink_to(target)
                with self.assertRaisesRegex(ValueError, "regular files inside the checkout"):
                    with configuration_fixture(source):
                        self.fail("configuration fixture accepted a symlink")

    def test_configuration_fixture_reports_an_unavailable_temporary_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            unavailable = Path(tmp) / "file-instead-of-directory"
            unavailable.touch()
            with mock.patch.object(tempfile, "tempdir", str(unavailable)):
                with self.assertRaisesRegex(
                    RuntimeError, "could not allocate a private configuration fixture directory"
                ):
                    with configuration_fixture():
                        self.fail("configuration fixture unexpectedly allocated a directory")


class CiExecutionTests(unittest.TestCase):
    def test_disabled_execution_fails_and_enabled_execution_passes(self):
        config = json.loads((ROOT / ".github/workflows/validate.yml").read_text())
        command = config["jobs"]["validate"]["steps"][0]["run"]
        for value, expected in (("", 1), ("false", 1), ("true", 0)):
            result = subprocess.run(["sh", "-c", command], env={**os.environ, "FACTORY_CI_ENABLED": value})
            self.assertEqual(result.returncode, expected)
        config["jobs"]["validate"]["steps"].pop(0)
        self.assertTrue(workflow_errors(config))

    def test_validation_cannot_be_removed_skipped_or_ignored(self):
        for change in ('remove', 'skip', 'ignore', 'remove evidence switch', 'alternate checkout', 'alternate job'):
            config = json.loads((ROOT / ".github/workflows/validate.yml").read_text())
            steps = config['jobs']['validate']['steps']
            if change == 'remove':
                steps.pop()
            elif change == 'skip':
                steps[-1]['if'] = 'false'
            elif change == 'ignore':
                steps[-1]['continue-on-error'] = True
            elif change == 'remove evidence switch':
                steps[-1].pop('env')
            elif change == 'alternate checkout':
                steps[1]['with']['ref'] = 'another-revision'
            else:
                config['jobs']['alternate'] = config['jobs'].pop('validate')
            self.assertTrue(workflow_errors(config))
