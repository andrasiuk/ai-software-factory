"""Regression cases for normalized GitHub observations and bounded public rendering."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock
from urllib.parse import unquote

from test_gates import ATTEMPT, BASE, CHECKOUT, HEAD, JOB, MERGE, REPO_ID, RUN
from test_gates import completed_record, description, pr_observation, scope_context

from ci_evidence import MARKER, capture, run_tests
from gates import assess
from pr_evidence import (
    BEGIN, END, MAX_BODY_BYTES, capture_job_log, correlate, render_body, render_section, replace_section,
)
from scope import scope_digest

ROOT = Path(__file__).resolve().parents[1]


def verify(data):
    return correlate(data, repository="test/fixture", repository_id=REPO_ID, head_sha=HEAD,
                     base_ref="main", pr_url="https://github.com/test/fixture/pull/1")


class CorrelationTests(unittest.TestCase):
    def test_complete_pr13_shape_with_distinct_shas_and_latest_attempt(self):
        data = pr_observation()
        result = verify(data)
        self.assertEqual(result["status"], "pass", result)
        self.assertEqual((result["head_sha"], result["base_sha"], result["checkout_sha"]),
                         (HEAD, BASE, CHECKOUT))
        self.assertEqual(len({HEAD, BASE, CHECKOUT, data["versions"]["actual_merge_sha"]}), 4)
        self.assertEqual(result["tests_executed"], 82)

    def test_missing_pr_events_do_not_prove_a_link_without_the_exact_step(self):
        data = pr_observation()
        data.pop("capture")
        result = verify(data)
        self.assertEqual(result["status"], "unknown", result)
        self.assertIn("validation step marker", result["missing"])

    def test_missing_provider_facts_are_unknown(self):
        for group, field in (
            ("pr", "test_merge_sha"), ("workflow", "source_verified"), ("run", "latest_attempt"),
            ("attempt", "number"), ("checkout", "parents"), ("capture", "step_number"),
        ):
            with self.subTest(group=group, field=field):
                data = pr_observation()
                data[group].pop(field)
                result = verify(data)
                self.assertEqual(result["status"], "unknown", result)
                self.assertTrue(result["missing"])

    def test_foreign_stale_and_unrun_variants_refuse(self):
        cases = (
            (("pr", "number"), 2), (("pr", "head_repository_id"), REPO_ID + 1),
            (("pr", "base_repository_id"), REPO_ID + 1), (("pr", "head_sha"), "d" * 40),
            (("pr", "base_ref"), "release"), (("pr", "base_sha"), "d" * 40),
            (("current_base_sha",), "f" * 40), (("workflow", "path"), ".github/workflows/foreign.yml"),
            (("run", "workflow_id"), 2), (("run", "repository_id"), REPO_ID + 1),
            (("run", "head_repository_id"), REPO_ID + 1), (("run", "latest_applicable_id"), RUN + 1),
            (("run", "latest_attempt"), ATTEMPT + 1), (("run", "pull_request_numbers"), [1, 2]),
            (("run", "status"), "in_progress"), (("run", "conclusion"), "cancelled"),
            (("attempt", "number"), ATTEMPT + 1), (("attempt", "job", "run_id"), RUN + 1),
            (("attempt", "job", "name"), "different"), (("attempt", "job", "conclusion"), "skipped"),
            (("capture", "job_id"), JOB + 1), (("capture", "step_number"), 2),
            (("capture", "record", "head_sha"), "d" * 40), (("capture", "record", "tests_executed"), 0),
            (("capture", "record", "pr_number"), 2), (("checkout", "sha"), "d" * 40),
            (("checkout", "parents"), [HEAD, BASE]), (("checkout", "repository_id"), REPO_ID + 1),
        )
        for path, replacement in cases:
            with self.subTest(path=path):
                data = pr_observation()
                value = data
                for field in path[:-1]:
                    value = value[field]
                value[path[-1]] = replacement
                self.assertEqual(verify(data)["status"], "fail", verify(data))
        for status in ("skipped", "cancelled", "neutral", "failure"):
            data = pr_observation()
            data["attempt"]["job"]["steps"][-1]["conclusion"] = status
            self.assertEqual(verify(data)["status"], "fail")
        data = pr_observation()
        data["attempt"]["job"]["steps"].append(deepcopy(data["attempt"]["job"]["steps"][-1]))
        self.assertEqual(verify(data)["status"], "fail")

    def test_dispatch_is_separate_and_cannot_pass_pr_gate(self):
        data = pr_observation()
        data["run"].update(event="workflow_dispatch", head_sha=CHECKOUT)
        marker = data["capture"]["record"]
        data["capture"]["record"] = {key: marker[key] for key in (
            "repository_id", "run_id", "run_attempt", "checkout_sha", "tests_executed",
        )}
        data["capture"]["record"]["event"] = "workflow_dispatch"
        self.assertEqual(verify(data)["status"], "separate")
        context = scope_context()
        context["pr_evidence"] = data
        self.assertTrue(assess(completed_record(), "merge", context)["errors"])

    def test_actual_quality_gates_require_bound_current_pr_ci(self):
        data = completed_record()
        context = scope_context()
        for gate in ("review", "qa", "merge"):
            self.assertFalse(assess(data, gate, context)["errors"])
            no_pr = {key: value for key, value in context.items() if key != "pr_evidence"}
            self.assertEqual(assess(data, gate, no_pr)["pr_evidence"]["status"], "unknown")
            result = assess({**data, "pr_url": "https://github.com/test/other/pull/1"}, gate, context)
            self.assertEqual(result["pr_evidence"]["status"], "fail")
        data["tests"]["evidence"] = "https://github.com/test/fixture/actions/runs/99"
        self.assertIn("tests: evidence reference differs from the verified CI run",
                      assess(data, "review", context)["errors"])
        self.assertFalse(assess(data, "ready", {**context, "pr_evidence": None})["errors"])


class LogCaptureTests(unittest.TestCase):
    def setUp(self):
        data = pr_observation()
        self.step = {**data["attempt"]["job"]["steps"][-1],
                     "started_at": "2026-01-02T03:04:06Z", "completed_at": "2026-01-02T03:04:08Z"}
        self.record = data["capture"]["record"]
        self.prefix = "2026-01-02T03:04:06.315881100Z ##[group]Run python3 scripts/check.py\n"
        self.suffix = "\n2026-01-02T03:04:09.000000100Z Post job cleanup.\n"
        self.marker = "2026-01-02T03:04:08.315881100Z " + MARKER + json.dumps(self.record)

    def test_marker_from_the_exact_step_only(self):
        result = capture_job_log(JOB, self.step, self.prefix + self.marker + self.suffix)
        self.assertEqual(result, {"job_id": JOB, "step_number": 4, "record": self.record})
        for log in (
            self.marker, self.prefix + self.marker + "\n" + self.marker + self.suffix,
            self.marker + "\n" + self.prefix + self.suffix,
            self.prefix + self.suffix + self.marker,
            self.prefix + self.marker.replace("03:04:08", "03:04:10"),
            self.prefix + self.marker.replace(MARKER, MARKER + " ") + "x" * 3000,
            self.prefix + self.marker.rstrip("}") + ', "pr_number": 1}',
        ):
            with self.subTest(log=log[:80]):
                with self.assertRaises(ValueError):
                    capture_job_log(JOB, self.step, log)


class SummaryTests(unittest.TestCase):
    def data(self):
        data = completed_record()
        context = scope_context()
        context["task_reference"]["issue_url"] = "https://linear.app/fixture/issue/TEST-1/fixture"
        data["qa"]["criteria"][1]["reason"] = "DO_NOT_RENDER_PRIVATE_QA"
        context["pr_evidence"]["raw_log"] = "DO_NOT_RENDER_RAW_LOG"
        context["pr_evidence"]["history"] = [
            {"run_id": RUN - 1, "attempt": 1, "repository_id": REPO_ID, "pr_number": 1,
             "head_sha": "1" * 40, "base_sha": BASE},
            {"run_id": RUN - 2, "attempt": 1, "repository_id": REPO_ID + 1, "pr_number": 1,
             "head_sha": "2" * 40, "base_sha": BASE},
        ]
        return data, context

    def test_byte_preserving_render_and_public_projection(self):
        data, context = self.data()
        section = render_section(data, context)
        body = "Original € summary\r\n" + BEGIN + "\r\nPending\r\n" + END + "\r\nTail\n"
        changed = replace_section(body, section)
        self.assertTrue(changed.startswith("Original € summary\r\n" + BEGIN))
        self.assertTrue(changed.endswith(END + "\r\nTail\n"))
        self.assertEqual(changed, replace_section(changed, render_section(data, context)))
        self.assertNotIn("DO_NOT_RENDER", changed)
        self.assertIn(f"Run {RUN - 1}", changed)
        self.assertNotIn(f"Run {RUN - 2}", changed)
        self.assertIn("Installed pack: `1.0.0-pre.5`", changed)
        self.assertIn(f"Observed actual merge: `{MERGE}`", changed)
        self.assertIn("Pending decision: owner merge decision", changed)
        for malformed in ("Nothing", END + "\n" + BEGIN, "prefix " + BEGIN + "\n" + END,
                          body + BEGIN + "\n" + END, BEGIN + "\n" + END + " suffix"):
            with self.assertRaises(ValueError):
                replace_section(malformed, section)

    def test_render_preserves_normalized_ids_without_markdown_controls(self):
        data, context = self.data()
        criteria = data["approved_scope"]["criteria"]
        criteria[0]["id"] = "AC-Re\u0301sume\u0301"
        criteria[1]["id"] = "AC-`<TAG>\n%[next](#)"
        context["scope_description"] = description(data["approved_scope"])
        digest = scope_digest(data["approved_scope"])
        data["scope_digest"] = digest
        context["trusted_approval"]["scope_digest"] = digest
        for kind in ("review", "qa"):
            data[kind]["scope_digest"] = digest
        data["qa"]["criteria"][0]["id"] = "AC-Résumé"
        data["qa"]["criteria"][1]["id"] = criteria[1]["id"]
        self.assertFalse(assess(data, "merge", context)["errors"])

        public = render_section(data, context)
        rows = [line.strip().removeprefix("- `") for line in public.splitlines()
                if line.startswith("  - `")]
        decoded = {unquote(row.split("`: ", 1)[0]): row.split("`: ", 1)[1] for row in rows}
        self.assertEqual(decoded, {"AC-Résumé": "pass", criteria[1]["id"]: "not_run"})
        self.assertNotIn("<TAG>", public)
        self.assertNotIn("[next](#)", public)
        self.assertEqual(public, render_section(data, context))

    def test_rendered_body_has_the_same_utf8_limit_as_its_input(self):
        data, context = self.data()
        stub = "\n" + BEGIN + "\nPending\n" + END + "\nAuthor tail\n"
        rendered_stub = render_body(data, context, stub)
        room = MAX_BODY_BYTES - len(rendered_stub.encode("utf-8"))
        author = "é" * (room // 2) + "x" * (room % 2)
        original = author + stub
        rendered = render_body(data, context, original)
        self.assertEqual(len(rendered.encode("utf-8")), MAX_BODY_BYTES)
        self.assertTrue(rendered.startswith(author + "\n" + BEGIN))
        self.assertTrue(rendered.endswith(END + "\nAuthor tail\n"))
        self.assertEqual(rendered, render_body(data, context, rendered))
        with self.assertRaisesRegex(ValueError, "Rendered PR body exceeds"):
            render_body(data, context, "x" + original)
        max_input = "x" * (MAX_BODY_BYTES - len(stub.encode("utf-8"))) + stub
        with self.assertRaisesRegex(ValueError, "Rendered PR body exceeds"):
            render_body(data, context, max_input)

    def test_new_hash_keeps_history(self):
        data, context = self.data()
        for field in ("head", "base"):
            with self.subTest(field=field):
                candidate, current = deepcopy(data), deepcopy(context)
                observed = current["pr_evidence"]
                original = {"run_id": RUN, "attempt": ATTEMPT, "repository_id": REPO_ID,
                            "pr_number": 1, "head_sha": HEAD, "base_sha": BASE}
                observed["history"].append(original)
                new = "6" * 40
                if field == "head":
                    candidate["head_sha"] = current["head_sha"] = observed["pr"]["head_sha"] = new
                else:
                    observed["pr"]["base_sha"] = observed["current_base_sha"] = new
                rendered = render_section(candidate, current)
                self.assertIn("Current pull-request proof is pending", rendered)
                self.assertIn(f"Run {RUN}", rendered)
                self.assertNotIn("Pending decision: owner merge decision", rendered)

    def test_private_context_need_not_repeat_previously_rendered_history(self):
        data, context = self.data()
        initial = "Author notes\n" + BEGIN + "\nPending\n" + END
        current = render_body(data, context, initial)
        self.assertIn(f"Run {RUN - 1}", current)
        changed = deepcopy(context)
        changed["pr_evidence"].pop("history")
        changed["pr_evidence"]["current_base_sha"] = "f" * 40
        changed["pr_evidence"]["pr"]["base_sha"] = "f" * 40
        pending = render_body(data, changed, current)
        self.assertIn(f"Run {RUN}", pending)
        self.assertIn(f"Run {RUN - 1}", pending)
        self.assertEqual(pending, render_body(data, changed, pending))
        fenced = "~~~markdown\n" + BEGIN + "\nPending\n" + END + "\n~~~"
        with self.assertRaises(ValueError):
            render_body(data, context, fenced)

    def test_actual_cli_preserves_author_body_bytes(self):
        data, context = self.data()
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            record, observed, body = (folder / name for name in ("gate.json", "observed.json", "body.md"))
            record.write_text(json.dumps(data))
            observed.write_text(json.dumps(context))
            prefix, suffix = "Author ü notes\r\n", "\r\nAuthor tail\n"
            body.write_bytes((prefix + BEGIN + "\r\nPending\r\n" + END + suffix).encode())
            command = [sys.executable, str(ROOT / "scripts/pr_evidence.py"), "render",
                       str(record), "--context", str(observed), "--body", str(body)]
            result = subprocess.run(command, cwd=ROOT, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(result.stdout.startswith((prefix + BEGIN).encode()))
            self.assertTrue(result.stdout.endswith((END + suffix).encode()))
            original = (prefix + BEGIN + "\r\nPending\r\n" + END + suffix).encode()
            self.assertEqual(body.read_bytes(), original)
            maximum = b"x" * (MAX_BODY_BYTES - len(original)) + original
            body.write_bytes(maximum)
            refused = subprocess.run(command, cwd=ROOT, capture_output=True)
            self.assertEqual(refused.returncode, 1)
            self.assertEqual(refused.stdout, b"")
            self.assertEqual(body.read_bytes(), maximum)


class EmitterTests(unittest.TestCase):
    def git(self, root, *arguments):
        return subprocess.check_output(["git", "-C", str(root), *arguments], text=True,
                                       stderr=subprocess.DEVNULL).strip()

    def test_live_git_observation_and_empty_or_changed_checkout_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.git(root, "init", "-q")
            commit = ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
                      "commit", "-q", "--allow-empty", "-m")
            self.git(root, *commit, "Fixture checkout")
            head = self.git(root, "rev-parse", "HEAD")
            payload = root / "synthetic-event.json"
            payload.write_text(json.dumps({
                "number": 1, "repository": {"id": REPO_ID},
                "pull_request": {"base": {"sha": BASE, "repo": {"id": REPO_ID}},
                                 "head": {"sha": HEAD, "repo": {"id": REPO_ID}}},
            }))
            env = {"FACTORY_CI_EVIDENCE": "1", "GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "pull_request",
                   "GITHUB_REPOSITORY_ID": str(REPO_ID), "GITHUB_RUN_ID": str(RUN), "GITHUB_RUN_ATTEMPT": "2",
                   "GITHUB_SHA": head, "GITHUB_EVENT_PATH": str(payload), "GITHUB_REF": "refs/pull/1/merge"}
            capture_before = capture(root, env)
            self.assertEqual(capture_before.fields["checkout_sha"], head)
            with self.assertRaises(ValueError):
                capture_before.emit(0)
            with self.assertRaises(ValueError):
                capture(root, {**env, "GITHUB_SHA": CHECKOUT})
            with self.assertRaises(ValueError):
                capture(root, {**env, "GITHUB_REF": "refs/heads/main"})
            self.assertIsNone(capture(root, {}))
            self.git(root, *commit, "Replacement checkout")
            with self.assertRaises(ValueError):
                capture_before.emit(1)

    def test_all_skipped_or_failed_suites_never_emit_a_record(self):
        class FixtureSkip(unittest.TestCase):
            @classmethod
            def setUpClass(cls):
                raise unittest.SkipTest("optional fixture")

            def test_not_executed(self):
                self.fail("skipped fixture")

        class FailingTests(unittest.TestCase):
            def test_passes(self):
                self.assertTrue(True)

            def test_failure(self):
                self.fail("observed test failure")

        for test_class in (FixtureSkip, FailingTests):
            with self.subTest(test_class=test_class.__name__):
                suite = unittest.defaultTestLoader.loadTestsFromTestCase(test_class)
                observation = Mock()
                with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                    self.assertEqual(run_tests(suite, observation, "No passing tests"), 1)
                observation.emit.assert_not_called()

    def test_standalone_scaffold_emits_after_one_passing_test_only(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "observed-scaffold"
            subprocess.run([sys.executable, "scripts/bootstrap_project.py", "--target", str(target),
                            "--name", target.name], cwd=ROOT, check=True, capture_output=True)
            self.assertIn("observed-scaffold", (target / "README.md").read_text())
            tests = target / "tests"
            tests.mkdir()
            (tests / "test_product.py").write_text(
                "import unittest\nclass TestProduct(unittest.TestCase):\n"
                "    def test_pass(self): self.assertTrue(True)\n"
                "    @unittest.skip('fixture skip')\n    def test_skip(self): pass\n"
                "    @unittest.expectedFailure\n    def test_expected(self): self.fail()\n"
                "    def test_skip_subtest(self):\n"
                "        with self.subTest(case='skipped'): self.skipTest('fixture subtest skip')\n"
                "class TestOptional(unittest.TestCase):\n"
                "    @classmethod\n"
                "    def setUpClass(cls): raise unittest.SkipTest('optional fixture')\n"
                "    def test_never_runs(self): self.fail()\n"
            )
            self.git(target, "init", "-q")
            self.git(target, "add", ".")
            self.git(target, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
                     "commit", "-q", "-m", "Standalone fixture")
            head = self.git(target, "rev-parse", "HEAD")
            env = {**os.environ, "FACTORY_CI_EVIDENCE": "1", "GITHUB_ACTIONS": "true",
                   "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REPOSITORY_ID": str(REPO_ID),
                   "GITHUB_RUN_ID": str(RUN), "GITHUB_RUN_ATTEMPT": str(ATTEMPT), "GITHUB_SHA": head}
            result = subprocess.run([sys.executable, "scripts/check.py"], cwd=target, env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            markers = [line[len(MARKER):] for line in result.stdout.splitlines() if line.startswith(MARKER)]
            self.assertEqual(len(markers), 1)
            evidence = json.loads(markers[0])
            self.assertEqual(evidence["tests_executed"], 1)
            self.assertEqual(evidence["checkout_sha"], head)
            self.assertEqual(evidence["event"], "workflow_dispatch")
            self.assertNotIn("pr_number", evidence)
