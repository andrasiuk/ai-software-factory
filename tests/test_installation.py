import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bootstrap_project import bootstrap
from install_skills import install, safe_path


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_selected_pack_and_hashes(self):
        manifest = install(self.root, ["code-reviewer"])
        self.assertEqual(manifest["roles"], ["code-reviewer"])
        for path, digest in manifest["files"].items():
            self.assertEqual(hashlib.sha256((self.root / path).read_bytes()).hexdigest(), digest)
        wrapper = self.root / ".agents/skills/factory-code-reviewer/SKILL.md"
        self.assertIn("../../../.factory/prompts/code-reviewer.md", wrapper.read_text())
        self.assertFalse((self.root / ".agents/skills/factory-backend-developer").exists())

    def test_idempotent_update_preserves_unmanaged_files(self):
        unrelated = self.root / "user.txt"
        unrelated.write_text("user data")
        first = install(self.root, ["code-reviewer"])
        self.assertEqual(install(self.root, ["code-reviewer"]), first)
        self.assertEqual(unrelated.read_text(), "user data")

    def test_local_changes_block_update_before_any_write(self):
        install(self.root, ["code-reviewer"])
        prompt = self.root / ".factory/prompts/code-reviewer.md"
        prompt.write_text("local customization")
        before = {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with self.assertRaises(ValueError):
            install(self.root, ["code-reviewer"])
        self.assertEqual(before, {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_unmanaged_conflict_and_unknown_role(self):
        path = self.root / ".factory/prompts/contract.md"
        path.parent.mkdir(parents=True)
        path.write_text("user file")
        with self.assertRaises(ValueError):
            install(self.root, ["code-reviewer"])
        self.assertEqual(path.read_text(), "user file")
        with self.assertRaises(ValueError):
            install(self.root, ["unknown"])

    def test_parent_file_conflict_makes_no_partial_writes(self):
        (self.root / ".agents").write_text("user-owned file")
        with self.assertRaises(ValueError):
            install(self.root, ["code-reviewer"])
        self.assertFalse((self.root / ".factory").exists())
        self.assertEqual((self.root / ".agents").read_text(), "user-owned file")

    def test_symlink_and_traversal_refused(self):
        (self.root / ".factory").symlink_to(self.root / "elsewhere", target_is_directory=True)
        with self.assertRaises(ValueError):
            install(self.root, ["code-reviewer"])
        with self.assertRaises(ValueError):
            safe_path(self.root, ".factory/../../outside")

    def test_prompt_engineer_keeps_lyra_external(self):
        manifest = install(self.root, ["prompt-engineer"])
        self.assertFalse((self.root / ".agents/skills/lyra").exists())
        self.assertFalse(any("/lyra/" in p for p in manifest["files"]))
        registry = json.loads((self.root / ".factory/registry.json").read_text())
        self.assertEqual(registry["external_dependencies"], ["lyra"])

    def test_install_preserves_user_lyra(self):
        local = self.root / ".agents/skills/lyra/SKILL.md"
        local.parent.mkdir(parents=True)
        local.write_text("user-owned local dependency")
        install(self.root, ["prompt-engineer"])
        self.assertEqual(local.read_text(), "user-owned local dependency")

    def test_legacy_bundled_pack_requires_explicit_migration(self):
        manifest = install(self.root, ["prompt-engineer"])
        local = self.root / ".agents/skills/lyra/SKILL.md"
        local.parent.mkdir(parents=True)
        local.write_text("old managed dependency")
        manifest["files"][".agents/skills/lyra/SKILL.md"] = hashlib.sha256(local.read_bytes()).hexdigest()
        (self.root / ".factory/manifest.json").write_text(json.dumps(manifest))
        before = {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with self.assertRaisesRegex(ValueError, "managed file set changed"):
            install(self.root, ["prompt-engineer"])
        self.assertEqual(before, {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_corrupt_manifest_is_refused(self):
        (self.root / ".factory").mkdir()
        (self.root / ".factory/manifest.json").write_text("[]")
        with self.assertRaises(ValueError):
            install(self.root, ["code-reviewer"])

    def test_role_changes_require_explicit_migration(self):
        install(self.root, ["code-reviewer"])
        with self.assertRaises(ValueError):
            install(self.root, ["qa-engineer"])

    def test_bootstrap_refuses_existing_target(self):
        with self.assertRaises(ValueError):
            bootstrap(self.root, "sample", ["code-reviewer"])

    def test_bootstrap_is_portable_and_empty_tests_fail(self):
        target = bootstrap(self.root / "sample", "sample", ["code-reviewer"])
        self.assertIn("# sample", (target / "README.md").read_text())
        self.assertTrue((target / "docs/SDLC.md").is_file())
        result = subprocess.run([sys.executable, "scripts/check.py"], cwd=target, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No application tests", result.stdout + result.stderr)

    def test_invalid_bootstrap_leaves_no_partial_project(self):
        target = self.root / "sample"
        with self.assertRaises(ValueError):
            bootstrap(target, "sample", ["unknown"])
        self.assertFalse(target.exists())

    def test_all_skipped_or_expected_failure_suites_fail(self):
        for name, decorator, body in [("skip", "@unittest.skip('unavailable')", "pass"),
                                      ("expected", "@unittest.expectedFailure", "self.fail('known bug')")]:
            target = bootstrap(self.root / name, name, ["code-reviewer"])
            (target / "tests").mkdir()
            (target / "tests/test_product.py").write_text(
                f"import unittest\nclass TestProduct(unittest.TestCase):\n    {decorator}\n    def test_product(self):\n        {body}\n")
            result = subprocess.run([sys.executable, "scripts/check.py"], cwd=target, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("No passing application tests", result.stdout + result.stderr)

    def test_invalid_name_refused(self):
        with self.assertRaises(ValueError):
            bootstrap(self.root / "sample", "../escape", ["code-reviewer"])
