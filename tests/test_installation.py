import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from bootstrap_project import bootstrap
from install_skills import install, safe_path
from select_role import PACK_FIELDS, pack_digest, verify_installed_pack


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_bootstrap(self, target, *options, source=ROOT):
        return subprocess.run(
            [sys.executable, str(source / "scripts/bootstrap_project.py"),
             "--target", str(target), "--name", target.name, *options],
            capture_output=True, text=True,
        )

    def test_bootstrap_profiles_record_metadata_and_preserve_order(self):
        worker_roles = ["business-analyst", "tech-lead", "fullstack-developer",
                        "code-reviewer", "qa-engineer"]
        managed_roles = ["project-manager", *worker_roles]
        custom_roles = ["qa-engineer", "code-reviewer"]
        cases = [
            ("default-app", [], "managed", managed_roles),
            ("managed-app", ["--profile", "managed"], "managed", managed_roles),
            ("worker-app", ["--profile", "worker-only"], "worker-only", worker_roles),
            ("custom-app", ["--roles", *custom_roles], "custom", custom_roles),
        ]
        for name, options, profile, roles in cases:
            with self.subTest(name=name):
                target = self.root / name
                result = self.run_bootstrap(target, *options)
                self.assertEqual(result.returncode, 0, result.stderr)
                metadata = json.loads((target / ".factory/project.json").read_text())
                registry = json.loads((target / ".factory/registry.json").read_text())
                manifest = json.loads((target / ".factory/manifest.json").read_text())
                self.assertEqual(metadata["role_profile"], profile)
                self.assertEqual(registry["schema_version"], 2)
                self.assertEqual([role["id"] for role in registry["roles"]], roles)
                self.assertEqual(manifest["roles"], roles)
                self.assertNotIn(".factory/project.json", manifest["files"])
                self.assertNotIn("owner_roles", registry)
                self.assertEqual(registry["external_dependencies"], [])
                self.assertFalse(any("lyra" in path or "ai-systems-architect" in path
                                     for path in manifest["files"]))

    def test_generated_context_and_handoff_stay_portable_in_both_profiles(self):
        source = self.root / "scaffold-source"
        for directory in ("agents", ".agents/skills", "scripts", "templates/project"):
            shutil.copytree(ROOT / directory, source / directory,
                            ignore=shutil.ignore_patterns("__pycache__"))
        registry = source / "agents/registry.yaml"
        previous_registry = json.loads(registry.read_text())
        previous_registry["factory_version"] = "0.9.0"
        registry.write_text(json.dumps(previous_registry))

        profiles = ("managed", "worker-only")
        for profile in profiles:
            result = self.run_bootstrap(self.root / profile, "--profile", profile,
                                        source=source)
            self.assertEqual(result.returncode, 0, result.stderr)
        shutil.rmtree(source)

        required = {"README.md", "docs/SDLC.md", "docs/PRODUCT_SPECIFICATION.md",
                    "docs/BUSINESS_REQUIREMENTS.md", "docs/ARCHITECTURE.md",
                    "docs/adr/README.md", "docs/TEST_STRATEGY.md",
                    "docs/SDLC.md#handoff"}
        for profile in profiles:
            with self.subTest(profile=profile):
                target = self.root / profile
                for document in target.rglob("*.md"):
                    content = re.sub(r"```.*?```", "", document.read_text(), flags=re.S)
                    links = set(re.findall(r"\]\(([^)]+)\)", content))
                    if document == target / "AGENTS.md":
                        self.assertLessEqual(required, links)
                    for link in links:
                        if "://" in link:
                            continue
                        relative, _, anchor = link.partition("#")
                        destination = (document.parent / relative).resolve()
                        if not relative:
                            destination = document
                        self.assertTrue(destination.is_relative_to(target), link)
                        self.assertTrue(destination.is_file(), link)
                        if anchor:
                            headings = re.findall(r"^#+ (.+)$", destination.read_text(), re.M)
                            self.assertIn(anchor, [heading.lower().replace(" ", "-")
                                                   for heading in headings], link)

                default = self.run_standalone(target, "select_role")
                if profile == "managed":
                    self.assertEqual(default.returncode, 0, default.stdout)
                    self.assertEqual(json.loads(default.stdout)["role_id"], "project-manager")
                else:
                    self.assertEqual(default.returncode, 1, default.stdout)
                    self.assertIn("Role resolution refused", json.loads(default.stdout)["error"])
                explicit = self.run_standalone(target, "select_role", "--select", "QA")
                self.assertEqual(explicit.returncode, 0, explicit.stdout)
                self.assertEqual(json.loads(explicit.stdout)["role_id"], "qa-engineer")

                agents = target / "AGENTS.md"
                owned_instructions = agents.read_bytes() + b"\n## Local project decision\n"
                agents.write_bytes(owned_instructions)
                prior_manifest = json.loads((target / ".factory/manifest.json").read_text())
                self.assertNotIn("AGENTS.md", prior_manifest["files"])
                updated = install(target, prior_manifest["roles"])
                self.assertNotEqual(updated["pack_digest"], prior_manifest["pack_digest"])
                self.assertEqual(updated["role_profile"], profile)
                self.assertEqual(updated["roles"], prior_manifest["roles"])
                self.assertNotIn("AGENTS.md", updated["files"])
                self.assertEqual(agents.read_bytes(), owned_instructions)

    def test_bootstrap_rejects_invalid_or_conflicting_profile_options_before_writes(self):
        target = self.root / "sample"
        for options in (["--profile", "unknown"],
                        ["--profile", "worker-only", "--roles", "qa-engineer"]):
            with self.subTest(options=options):
                result = self.run_bootstrap(target, *options)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(list(self.root.iterdir()), [])
        with self.assertRaisesRegex(ValueError, "profile must be managed or worker-only"):
            bootstrap(target, target.name, profile="")
        with self.assertRaisesRegex(ValueError, "mutually exclusive"):
            bootstrap(target, target.name, ["qa-engineer"], profile="worker-only")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_bootstrap_refuses_disabled_role_and_removes_its_staging_directory(self):
        source = self.root / "factory-source"
        for directory in ("agents", "scripts", "templates/project"):
            shutil.copytree(ROOT / directory, source / directory,
                            ignore=shutil.ignore_patterns("__pycache__"))
        registry_path = source / "agents/registry.yaml"
        registry = json.loads(registry_path.read_text())
        next(role for role in registry["roles"] if role["id"] == "project-manager")["enabled"] = False
        registry_path.write_text(json.dumps(registry))
        target = self.root / "sample"
        result = self.run_bootstrap(target, source=source)
        self.assertEqual(result.returncode, 1)
        self.assertIn("disabled role cannot be installed", result.stderr)
        self.assertEqual(list(self.root.iterdir()), [source])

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

    def test_bound_profile_repeat_preserves_managed_bytes(self):
        target = bootstrap(self.root / "sample", "sample")
        manifest_path = target / ".factory/manifest.json"
        previous = json.loads(manifest_path.read_text())
        paths = [manifest_path, *(target / name for name in previous["files"])]
        before = {path: path.read_bytes() for path in paths}

        self.assertEqual(install(target, previous["roles"]), previous)
        self.assertEqual({path: path.read_bytes() for path in paths}, before)
        self.assertEqual(verify_installed_pack(target)["role_profile"], "managed")

    def test_bound_profile_repeat_refuses_invalid_project_metadata_before_write(self):
        target = bootstrap(self.root / "sample", "sample")
        metadata = target / ".factory/project.json"
        manifest_path = target / ".factory/manifest.json"
        previous = json.loads(manifest_path.read_text())
        paths = [manifest_path, *(target / name for name in previous["files"])]
        before = {path: path.read_bytes() for path in paths}
        invalid = (
            ("different profile", '{"role_profile": "custom"}', "profile binding mismatch"),
            ("missing file", None, "profile binding mismatch"),
            ("missing profile", '{}', "profile binding mismatch"),
            ("malformed JSON", '{', "Expecting property name"),
            ("malformed profile", '{"role_profile": ["managed"]}', "invalid project role profile"),
            ("duplicate fields", '{"role_profile": "managed", "role_profile": "managed"}',
             "duplicate field"),
        )
        for name, content, error in invalid:
            with self.subTest(name=name):
                if content is None:
                    metadata.unlink()
                else:
                    metadata.write_text(content)
                with (
                    patch.object(Path, "write_bytes") as write_bytes,
                    patch.object(Path, "write_text") as write_text,
                ):
                    with self.assertRaisesRegex(ValueError, error):
                        install(target, previous["roles"])
                    write_bytes.assert_not_called()
                    write_text.assert_not_called()
                self.assertEqual({path: path.read_bytes() for path in paths}, before)

    def test_installer_and_verifier_share_the_profile_contract(self):
        histories = (
            ("bound-managed", "managed", "custom", True),
            ("unbound-custom", "custom", "managed", False),
            ("legacy-managed", "managed", "worker-only", False),
            ("legacy-custom", "custom", "managed", False),
        )
        for history, profile, conflicting, bound in histories:
            cases = (
                ("missing", None, not bound),
                ("unspecified", "{}", not bound),
                ("matching", json.dumps({"role_profile": profile}), True),
                ("conflicting", json.dumps({"role_profile": conflicting}), False),
                ("malformed", "{", False),
            )
            for case, contents, accepted in cases:
                with self.subTest(history=history, case=case):
                    name = f"{history}-{case}"
                    target = self.root / name
                    if history == "unbound-custom":
                        target.mkdir()
                        install(target, ["qa-engineer"])
                    elif profile == "managed":
                        bootstrap(target, name, profile="managed")
                    else:
                        bootstrap(target, name, ["qa-engineer"])

                    manifest_path = target / ".factory/manifest.json"
                    previous = json.loads(manifest_path.read_text())
                    if history.startswith("legacy-"):
                        for field in PACK_FIELDS:
                            previous.pop(field)
                        manifest_path.write_text(json.dumps(previous, indent=2) + "\n")

                    metadata = target / ".factory/project.json"
                    if contents is None:
                        if metadata.exists():
                            metadata.unlink()
                    else:
                        metadata.write_text(contents)
                    paths = [manifest_path, *(target / path for path in previous["files"])]
                    before = {path: path.read_bytes() for path in paths}

                    if accepted:
                        verified = verify_installed_pack(target)
                        self.assertEqual(verified["integrity"], "verified")
                        if history.startswith("legacy-"):
                            self.assertIsNone(verified["source_revision"])
                            self.assertEqual(verified["provenance"], "unverified")
                        self.assertEqual(install(target, previous["roles"]), previous)
                        self.assertEqual(verify_installed_pack(target), verified)
                    else:
                        with self.assertRaises(ValueError):
                            verify_installed_pack(target)
                        with (
                            patch.object(Path, "write_bytes") as write_bytes,
                            patch.object(Path, "write_text") as write_text,
                        ):
                            with self.assertRaises(ValueError):
                                install(target, previous["roles"])
                            write_bytes.assert_not_called()
                            write_text.assert_not_called()
                    self.assertEqual({path: path.read_bytes() for path in paths}, before)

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

    def test_bootstrap_refuses_existing_target_without_mutating_it(self):
        target = self.root / "sample"
        target.mkdir()
        owned_file = target / "project.txt"
        owned_file.write_text("Existing project data.")
        result = self.run_bootstrap(target)
        self.assertEqual(result.returncode, 1)
        self.assertIn("target already exists", result.stderr)
        self.assertEqual(list(self.root.iterdir()), [target])
        self.assertEqual(list(target.iterdir()), [owned_file])
        self.assertEqual(owned_file.read_text(), "Existing project data.")

    def test_legacy_worker_pack_update_keeps_role_order_and_project_files(self):
        target = bootstrap(self.root / "sample", "sample", profile="worker-only")
        metadata_path = target / ".factory/project.json"
        metadata = json.loads(metadata_path.read_text())
        metadata.pop("role_profile")
        metadata_path.write_text(json.dumps(metadata))
        manifest_path = target / ".factory/manifest.json"
        manifest = json.loads(manifest_path.read_text())
        for field in PACK_FIELDS:
            manifest.pop(field)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
        roles = manifest["roles"]
        before = {p.relative_to(target): p.read_bytes() for p in target.rglob("*") if p.is_file()}
        self.assertEqual(install(target, roles), manifest)
        self.assertEqual({p.relative_to(target): p.read_bytes() for p in target.rglob("*")
                          if p.is_file()}, before)
        for changed in (roles[::-1], ["project-manager", *roles]):
            with self.subTest(changed=changed):
                with self.assertRaisesRegex(ValueError, "same role selection"):
                    install(target, changed)
                self.assertEqual({p.relative_to(target): p.read_bytes() for p in target.rglob("*")
                                  if p.is_file()}, before)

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


    def run_standalone(self, target, script, *options):
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env.pop("FACTORY_CI_EVIDENCE", None)
        env.update(PATH="", PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, f"scripts/{script}.py", *map(str, options)],
                              cwd=target, env=env, capture_output=True, text=True)

    def write_product_test(self, target, body="pass"):
        path = target / "tests/test_product.py"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"import unittest\nclass TestProduct(unittest.TestCase):\n"
                        f"    def test_product(self):\n        {body}\n")

    def rewrite_pack_manifest(self, target):
        path = target / ".factory/manifest.json"
        manifest = json.loads(path.read_text())
        for name in manifest["files"]:
            manifest["files"][name] = hashlib.sha256((target / name).read_bytes()).hexdigest()
        if "pack_digest" in manifest:
            manifest["pack_digest"] = pack_digest(manifest)
        path.write_text(json.dumps(manifest))
        return manifest

    def test_standalone_check_rejects_an_inactive_role_and_accepts_restoration(self):
        target = bootstrap(self.root / "sample", "sample")
        self.write_product_test(target)
        verify = self.run_standalone(target, "select_role", "--verify-pack")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertEqual(json.loads(verify.stdout)["role_count"], 6)
        success = self.run_standalone(target, "check")
        self.assertEqual(success.returncode, 0, success.stdout + success.stderr)
        self.assertIn("provenance: unverified", success.stdout)
        prompt = target / ".factory/prompts/qa-engineer.md"
        original = prompt.read_bytes()
        prompt.write_bytes(original + b"\nChanged inactive role.\n")
        result = self.run_standalone(target, "check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("role pack verification failed", result.stderr)
        self.assertNotIn("Ran 1 test", result.stderr)
        prompt.write_bytes(original)
        self.assertEqual(self.run_standalone(target, "check").returncode, 0)

    def test_verify_all_refuses_canonical_name_version_link_and_symlink_changes(self):
        target = bootstrap(self.root / "sample", "sample", ["code-reviewer", "qa-engineer"])
        registry = target / ".factory/registry.json"
        manifest = target / ".factory/manifest.json"
        wrapper = target / ".agents/skills/factory-qa-engineer/SKILL.md"
        prompt = target / ".factory/prompts/qa-engineer.md"
        original_manifest = manifest.read_bytes()
        role = next(role for role in json.loads(registry.read_text())["roles"] if role["id"] == "qa-engineer")
        version = f'Version: `{role["version"]}`'.encode()
        changes = (
            (registry, b'"name": "QA Engineer"', b'"name": "Unknown Role"'),
            (registry, b'"id": "qa-engineer"', b'"id": "ai-systems-architect"'),
            (prompt, version, b'Version: `9.9.9`'),
            (wrapper, b'../../../.factory/prompts/qa-engineer.md', b'../../../outside.md'),
        )
        for path, old, bad in changes:
            with self.subTest(path=path.name, old=old):
                original = path.read_bytes()
                self.assertIn(old, original)
                path.write_bytes(original.replace(old, bad, 1))
                self.rewrite_pack_manifest(target)
                with self.assertRaises(ValueError):
                    verify_installed_pack(target)
                path.write_bytes(original)
                manifest.write_bytes(original_manifest)
        original = prompt.read_bytes()
        prompt.unlink()
        with self.assertRaises(ValueError):
            verify_installed_pack(target)
        outside = self.root / "outside.md"
        outside.write_bytes(original)
        prompt.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "symlink"):
            verify_installed_pack(target)
        prompt.unlink()
        prompt.write_bytes(original)
        injected = target / ".factory/prompts/ai-systems-architect.md"
        injected.write_text("Owner-only fixture.")
        with self.assertRaisesRegex(ValueError, "unexpected installed Factory role"):
            verify_installed_pack(target)

    def test_verify_pack_checks_excluded_operational_entries_and_strict_owner_only_paths(self):
        target = bootstrap(self.root / "sample", "sample", ["qa-engineer"])
        skill = target / ".agents/skills/factory-project-manager"
        notes = skill / "notes"
        notes.mkdir(parents=True)
        (notes / "owner.txt").write_bytes(b"ordinary owner data")
        self.assertEqual(verify_installed_pack(target)["integrity"], "verified")
        prompt = target / ".factory/prompts/project-manager.md"
        for entry in (skill / "SKILL.md", notes / "SKILL.md", notes / "Skill.md", prompt):
            with self.subTest(entry=entry.name, parent=entry.parent.name):
                entry.write_text("Unexpected installed instruction.")
                with self.assertRaisesRegex(ValueError, "unexpected installed Factory role"):
                    verify_installed_pack(target)
                entry.unlink()
        alias = notes / "alias.txt"
        alias.symlink_to("absent.txt")
        with self.assertRaisesRegex(ValueError, "unsafe residual Factory skill path"):
            verify_installed_pack(target)
        alias.unlink()
        malformed = target / ".agents/skills/factory-backend-developer"
        malformed.write_text("Expected a real directory.")
        with self.assertRaisesRegex(ValueError, "unexpected installed Factory role"):
            verify_installed_pack(target)
        malformed.unlink()
        owner_only = target / ".agents/skills/factory-ai-systems-architect"
        owner_only.mkdir()
        with self.assertRaisesRegex(ValueError, "unexpected installed Factory role"):
            verify_installed_pack(target)
        owner_only.rmdir()
        self.assertEqual(verify_installed_pack(target)["integrity"], "verified")

    def test_named_profile_refuses_a_coherently_reduced_roster(self):
        target = bootstrap(self.root / "sample", "sample")
        manifest_path = target / ".factory/manifest.json"
        registry_path = target / ".factory/registry.json"
        registry = json.loads(registry_path.read_text())
        manifest = json.loads(manifest_path.read_text())
        role = registry["roles"].pop()
        registry_path.write_text(json.dumps(registry))
        manifest["roles"].remove(role["id"])
        for field in ("prompt", "skill"):
            (target / role[field]).unlink()
            manifest["files"].pop(role[field])
        manifest_path.write_text(json.dumps(manifest))
        self.rewrite_pack_manifest(target)
        with self.assertRaisesRegex(ValueError, "named profile"):
            verify_installed_pack(target)

    def test_manifest_binds_scaffold_profile_to_project_metadata(self):
        target = bootstrap(self.root / "sample", "sample", ["qa-engineer"])
        path = target / ".factory/project.json"
        data = json.loads(path.read_text())
        data["role_profile"] = "worker-only"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "profile binding"):
            verify_installed_pack(target)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "profile binding"):
            verify_installed_pack(target)

    def committed_pack_source(self):
        source = self.root / "source"
        for directory in ("agents", ".agents/skills"):
            shutil.copytree(ROOT / directory, source / directory,
                            ignore=shutil.ignore_patterns("lyra", "__pycache__"))
        subprocess.run(["git", "init", "-q", str(source)], check=True)
        subprocess.run(["git", "-C", str(source), "add", "agents", ".agents"], check=True)
        subprocess.run(["git", "-C", str(source), "-c", "user.name=Fixture",
                        "-c", "user.email=fixture@example.test", "commit", "-qm", "Fixture"], check=True)
        return source

    def test_recorded_source_and_separately_approved_pin(self):
        target = bootstrap(self.root / "sample", "sample", ["qa-engineer"])
        self.write_product_test(target)
        source = self.committed_pack_source()
        manifest = install(target, ["qa-engineer"], source=source)
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
        self.assertEqual(manifest["source_revision"], revision)
        pin = self.root / "approved-pack.json"
        pin.write_text(json.dumps({"schema_version": 1, "source_revision": revision,
                                   "pack_digest": manifest["pack_digest"]}))
        verified = self.run_standalone(target, "select_role", "--verify-pack", "--approved-pack", pin)
        self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
        self.assertEqual(json.loads(verified.stdout)["provenance"], "verified")
        self.assertEqual(self.run_standalone(target, "check", "--approved-pack", pin).returncode, 0)

        prompt = target / ".factory/prompts/qa-engineer.md"
        prompt.write_text(prompt.read_text() + "\nLocally repinned fixture.\n")
        rewritten = self.rewrite_pack_manifest(target)
        self.assertEqual(verify_installed_pack(target)["provenance"], "unverified")
        inside = target / ".factory/approved-pack.json"
        inside.write_text(json.dumps({"schema_version": 1, "source_revision": revision,
                                      "pack_digest": rewritten["pack_digest"]}))
        with self.assertRaisesRegex(ValueError, "outside the application checkout"):
            verify_installed_pack(target, approved_pack=inside)
        refused = self.run_standalone(target, "check", "--approved-pack", pin)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("role pack verification failed", refused.stderr)

    def test_source_revision_is_unknown_when_pack_material_is_dirty(self):
        source = self.committed_pack_source()
        prompt = source / "agents/prompts/qa-engineer.md"
        prompt.write_text(prompt.read_text() + "\nUncommitted source fixture.\n")
        target = self.root / "app"
        target.mkdir()
        manifest = install(target, ["qa-engineer"], source=source)
        self.assertIsNone(manifest["source_revision"])
        self.assertEqual(verify_installed_pack(target)["provenance"], "unverified")

    def test_legacy_pack_keeps_its_own_metadata_and_reports_integrity_only(self):
        target = bootstrap(self.root / "sample", "sample", ["qa-engineer"])
        registry_path = target / ".factory/registry.json"
        registry = json.loads(registry_path.read_text())
        for field in ("schema_version", "selection_version", "registry_scope", "default_role"):
            registry.pop(field)
        registry["factory_version"] = "1.0.0-pre.4"
        role = registry["roles"][0]
        role.pop("scope")
        role.pop("aliases")
        before = role["version"]
        role.update(name="Earlier QA", version="0.9.0")
        for field in ("prompt", "skill"):
            path = target / role[field]
            path.write_text(path.read_text().replace(before, role["version"]).replace("QA Engineer", role["name"]))
        registry_path.write_text(json.dumps(registry))
        manifest_path = target / ".factory/manifest.json"
        manifest = json.loads(manifest_path.read_text())
        for field in PACK_FIELDS:
            manifest.pop(field)
        manifest["factory_version"] = registry["factory_version"]
        manifest_path.write_text(json.dumps(manifest))
        self.rewrite_pack_manifest(target)
        result = verify_installed_pack(target)
        self.assertEqual(result["integrity"], "verified")
        self.assertEqual(result["provenance"], "unverified")
        self.assertIsNone(result["source_revision"])

    def test_valid_pack_does_not_hide_failed_product_tests(self):
        target = bootstrap(self.root / "sample", "sample", ["qa-engineer"])
        self.write_product_test(target, "self.fail('product regression')")
        failure = self.run_standalone(target, "check")
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn("role pack integrity: pass", failure.stdout)
        self.assertIn("product regression", failure.stderr)

    def test_invalid_name_refused(self):
        with self.assertRaises(ValueError):
            bootstrap(self.root / "sample", "../escape", ["code-reviewer"])
