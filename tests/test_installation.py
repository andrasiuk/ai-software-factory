import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bootstrap_project import bootstrap
from install_skills import ROOT, install, safe_path
from select_role import resolve


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def snapshot(self, target):
        return {p.relative_to(target).as_posix(): p.read_bytes()
                for p in target.rglob("*") if p.is_file()}

    def previous_source(self, roles):
        """Synthetic older pack; no historical app or external dependency is read."""
        source = self.root / "previous-source"
        source.mkdir()
        registry = json.loads((ROOT / "agents/registry.yaml").read_text())
        paths = {"agents/registry.yaml", registry["shared_contract"]}
        for role in registry["roles"]:
            if role["id"] in roles:
                paths.update((role["prompt"], role["skill"]))
        for relative in paths:
            target = source / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, target)
        registry["factory_version"] = "0.9.0"
        (source / "agents/registry.yaml").write_text(json.dumps(registry))
        contract = source / registry["shared_contract"]
        contract.write_text(contract.read_text().replace(
            "Contract version: `1.1.0`", "Contract version: `0.9.0`"))
        return source

    def test_fresh_scaffold_references_and_selected_pack_are_local(self):
        roles = ["project-manager", "qa-engineer"]
        target = bootstrap(self.root / "sample", "sample", roles)
        manifest = json.loads((target / ".factory/manifest.json").read_text())
        expected = {".factory/registry.json", ".factory/prompts/contract.md"}
        for role in roles:
            expected.update((f".factory/prompts/{role}.md",
                             f".agents/skills/factory-{role}/SKILL.md"))
        self.assertEqual(set(manifest["files"]), expected)
        self.assertEqual(manifest["roles"], roles)
        self.assertEqual({p.name for p in (target / ".agents/skills").iterdir()},
                         {f"factory-{role}" for role in roles})
        for relative, expected_hash in manifest["files"].items():
            self.assertEqual(hashlib.sha256((target / relative).read_bytes()).hexdigest(),
                             expected_hash)
        # Check the generated artifacts, where installed links must actually resolve.
        for document in target.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", document.read_text()):
                if "://" in link:
                    continue
                path, _, anchor = link.partition("#")
                destination = document.parent / path if path else document
                self.assertTrue(destination.is_file(), (document.name, link))
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", destination.read_text(), re.M)
                    self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings])
        self.assertEqual(resolve(target)["role_id"], "project-manager")
        self.assertFalse(any("lyra" in path or "ai-systems-architect" in path
                             for path in self.snapshot(target)))

    def test_changed_source_update_preserves_roles_and_project_owned_files(self):
        roles = ["project-manager", "qa-engineer"]
        source = self.previous_source(roles)
        target = bootstrap(self.root / "sample", "sample", roles)
        (target / "AGENTS.md").write_text("Synthetic project-owned policy; preserve on pack update.\n")
        # Model a previously approved pack while keeping project-owned files intact.
        before = install(target, roles, source=source)
        current = resolve(target, "QA")["checkpoint"]
        project_files = {p: data for p, data in self.snapshot(target).items()
                         if p not in before["files"] and p != ".factory/manifest.json"}
        after = install(target, roles)
        self.assertEqual(after["roles"], before["roles"])
        self.assertEqual(set(after["files"]), set(before["files"]))
        self.assertNotEqual(after["files"][".factory/prompts/contract.md"],
                            before["files"][".factory/prompts/contract.md"])
        for path, data in project_files.items():
            self.assertEqual((target / path).read_bytes(), data)
        with self.assertRaisesRegex(ValueError, "pinned instructions changed"):
            resolve(target, current=current)
        selected = resolve(target, "QA", current)
        self.assertEqual(selected["role_id"], current["role_id"])
        for path, actual in selected["checkpoint"]["instruction_sha256"].items():
            self.assertEqual(actual, after["files"][path])
        # An explicit reviewed update to the previous source restores managed bytes.
        restored = install(target, roles, source=source)
        self.assertEqual(restored, before)
        for path, data in project_files.items():
            self.assertEqual((target / path).read_bytes(), data)

    def test_changed_source_conflicts_refuse_before_any_write(self):
        roles = ["project-manager", "qa-engineer"]
        source = self.previous_source(roles)
        for conflict in ("modified", "missing"):
            with self.subTest(conflict=conflict):
                target = bootstrap(self.root / conflict, conflict, roles)
                install(target, roles, source=source)
                last_skill = target / ".agents/skills/factory-qa-engineer/SKILL.md"
                if conflict == "modified":
                    last_skill.write_text("Synthetic project customization.\n")
                else:
                    last_skill.unlink()
                before = self.snapshot(target)
                with self.assertRaisesRegex(ValueError, "local modification or missing"):
                    install(target, roles)
                self.assertEqual(self.snapshot(target), before)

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
        roles = ["project-manager", "qa-engineer"]
        install(self.root, roles)
        before = self.snapshot(self.root)
        for changed in (["qa-engineer", "project-manager"], ["qa-engineer"],
                        [*roles, "code-reviewer"]):
            with self.subTest(roles=changed), self.assertRaisesRegex(ValueError, "same role selection"):
                install(self.root, changed)
            self.assertEqual(self.snapshot(self.root), before)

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
