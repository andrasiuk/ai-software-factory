from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from handoff_target import inspect_application, resolve_verified_application
from install_skills import install
import select_role


ORIGIN = "https://github.com/example-org/synthetic-app.git"
OTHER_ORIGIN = "git@github.com:example-org/synthetic-other.git"


class ApplicationHandoffTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.app = self.application("app", ["qa-engineer"], ORIGIN)
        self.approved, self.observed = self.binding(self.app, ORIGIN, 10)

    def git(self, root, *args):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

    def application(self, name, roles, origin):
        root = self.temp / name
        root.mkdir()
        self.git(root, "init", "--quiet")
        self.git(root, "remote", "add", "origin", origin)
        install(root, roles)
        return root

    def binding(self, root, origin, number):
        membership = {key: str(UUID(int=number + offset)) for offset, key in enumerate(
            ("linear_workspace_id", "linear_team_id", "linear_project_id", "issue_id")
        )}
        target = {**membership, "repo_id": number, "base_ref": "main"}
        approved = {
            "checkout_id": inspect_application(root, "qa-engineer")["checkpoint"]["target_id"],
            "manifest_sha256": select_role.digest((root / ".factory/manifest.json").read_bytes()),
            "origin": origin,
            "target": target,
        }
        return approved, {"target": deepcopy(target), "issue_membership": membership}

    def resolve(self, selection="qa-engineer", **overrides):
        return resolve_verified_application(
            overrides.get("checkout", self.app),
            selection,
            approved=overrides.get("approved", self.approved),
            observed=overrides.get("observed", self.observed),
        )

    def repin_pack(self, root, registry):
        """Create a coherent synthetic package for pinning and legacy checks."""
        registry_path = root / ".factory/registry.json"
        registry_path.write_text(json.dumps(registry))
        manifest_path = root / ".factory/manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["factory_version"] = registry["factory_version"]
        for name in manifest["files"]:
            manifest["files"][name] = select_role.digest((root / name).read_bytes())
        manifest_path.write_text(json.dumps(manifest))

    def test_exact_binding_resolves_only_the_installed_app_role(self):
        result = self.resolve()
        self.assertEqual(result, inspect_application(self.app, "qa-engineer"))
        self.assertEqual(result["checkpoint"]["registry"], ".factory/registry.json")
        self.assertEqual(result["role_id"], "qa-engineer")
        self.assertFalse(result["dispatch"])
        self.assertFalse(result["remote_write"])
        self.assertNotIn(str(self.app), json.dumps(result))
        self.assertNotIn(ORIGIN, json.dumps(result))

        with self.assertRaisesRegex(ValueError, "role unavailable"):
            self.resolve("backend-developer")
        with self.assertRaisesRegex(ValueError, "role unavailable"):
            inspect_application(self.app)
        with self.assertRaisesRegex(ValueError, "missing or oversized instruction file"):
            inspect_application(ROOT, "backend-developer")

    def test_missing_empty_and_modified_pack_refuse_application_resolution(self):
        registry = self.app / ".factory/registry.json"
        manifest = self.app / ".factory/manifest.json"
        prompt = self.app / ".factory/prompts/qa-engineer.md"
        for path, replacement in ((registry, None), (registry, "{}"), (manifest, None),
                                  (manifest, "{}"), (prompt, "Changed synthetic input")):
            with self.subTest(path=path.name, replacement=replacement):
                prior = path.read_bytes()
                try:
                    if replacement is None:
                        path.unlink()
                    else:
                        path.write_text(replacement)
                    with self.assertRaises(ValueError):
                        self.resolve()
                finally:
                    path.write_bytes(prior)

    def test_self_consistent_replacement_does_not_match_approved_pack_pin(self):
        name = ".factory/registry.json"
        registry = json.loads((self.app / name).read_text())
        registry["factory_version"] = "1.0.0-pre.3"
        self.repin_pack(self.app, registry)
        self.assertEqual(inspect_application(self.app, "QA")["checkpoint"]["factory_version"], "1.0.0-pre.3")
        with self.assertRaisesRegex(ValueError, "manifest differs from the approved pin"):
            self.resolve()

    def test_application_metadata_refuses_duplicate_fields_even_when_pinned(self):
        registry = self.app / ".factory/registry.json"
        original = registry.read_text()
        registry.write_text('{"factory_version":"1.0.0-pre.3",' + original[1:])
        with self.assertRaisesRegex(ValueError, "duplicate field in application role metadata"):
            self.resolve()
        registry.write_text(original)

        manifest = self.app / ".factory/manifest.json"
        original = manifest.read_text()
        manifest.write_text('{"schema_version":1,' + original[1:])
        self.approved["manifest_sha256"] = select_role.digest(manifest.read_bytes())
        with self.assertRaisesRegex(ValueError, "duplicate field in application role metadata"):
            self.resolve()

    def test_mismatched_target_and_foreign_issue_refuse_handoff(self):
        for field in ("linear_workspace_id", "linear_team_id", "linear_project_id", "issue_id", "repo_id", "base_ref"):
            with self.subTest(field=field):
                changed = deepcopy(self.observed)
                replacement = {"repo_id": 25, "base_ref": "other-base"}.get(field, str(UUID(int=25)))
                changed["target"][field] = replacement
                with self.assertRaisesRegex(ValueError, "target differs"):
                    self.resolve(observed=changed)
        for field in self.observed["issue_membership"]:
            with self.subTest(membership=field):
                changed = deepcopy(self.observed)
                changed["issue_membership"][field] = str(UUID(int=25))
                with self.assertRaisesRegex(ValueError, "issue membership differs"):
                    self.resolve(observed=changed)

    def test_incomplete_live_facts_do_not_become_local_inspection(self):
        with self.assertRaisesRegex(ValueError, "approved application binding required"):
            self.resolve(approved=None)
        with self.assertRaisesRegex(ValueError, "observed target and issue membership required"):
            self.resolve(observed={"target": self.observed["target"]})
        with self.assertRaisesRegex(ValueError, "issue membership differs"):
            self.resolve(observed={"target": self.observed["target"], "issue_membership": {}})
        self.assertEqual(inspect_application(self.app, "QA")["role_id"], "qa-engineer")

    def test_application_read_errors_do_not_report_private_input(self):
        with patch("handoff_target.resolve", side_effect=OSError("private diagnostic detail")):
            with self.assertRaisesRegex(ValueError, "^application pack is unavailable or invalid$"):
                self.resolve()
        (self.app / ".factory/registry.json").write_bytes(b"\xff")
        with self.assertRaisesRegex(ValueError, "^application pack is unavailable or invalid$"):
            inspect_application(self.app, "qa-engineer")

    def test_wrong_checkout_nested_path_and_changed_origins_refuse_handoff(self):
        other = self.application("other", ["qa-engineer"], OTHER_ORIGIN)
        other_binding, other_facts = self.binding(other, OTHER_ORIGIN, 20)
        self.assertEqual(self.resolve(checkout=other, approved=other_binding, observed=other_facts)["role_id"],
                         "qa-engineer")
        with self.assertRaisesRegex(ValueError, "checkout differs"):
            self.resolve(checkout=other)

        nested = self.app / "nested"
        nested.mkdir()
        forged = dict(self.approved, checkout_id=select_role.checkout_id(nested))
        with self.assertRaisesRegex(ValueError, "exact checkout root"):
            self.resolve(checkout=nested, approved=forged)

        self.git(self.app, "remote", "set-url", "--push", "origin", OTHER_ORIGIN)
        with self.assertRaisesRegex(ValueError, "origin differs"):
            self.resolve()
        self.git(self.app, "config", "--unset-all", "remote.origin.pushurl")
        self.git(self.app, "remote", "set-url", "--add", "origin", OTHER_ORIGIN)
        with self.assertRaisesRegex(ValueError, "origin differs"):
            self.resolve()
        self.git(self.app, "remote", "set-url", "--delete", "origin", OTHER_ORIGIN)
        self.git(self.app, "remote", "set-url", "origin", OTHER_ORIGIN)
        with patch.dict(os.environ, {"GIT_DIR": str(other / ".git"), "GIT_WORK_TREE": str(self.app)}):
            with self.assertRaisesRegex(ValueError, "origin differs"):
                self.resolve()

    def test_pre4_package_uses_its_own_name_version_and_pins(self):
        registry = json.loads((self.app / ".factory/registry.json").read_text())
        for key in ("schema_version", "selection_version", "registry_scope", "default_role"):
            registry.pop(key)
        registry["factory_version"] = "1.0.0-pre.4"
        role = registry["roles"][0]
        role.pop("scope")
        role.pop("aliases")
        prior_version = role["version"]
        role["version"] = "0.9.0"
        for key in ("prompt", "skill"):
            path = self.app / role[key]
            path.write_text(path.read_text().replace(prior_version, role["version"]))
        self.repin_pack(self.app, registry)
        self.approved["manifest_sha256"] = select_role.digest((self.app / ".factory/manifest.json").read_bytes())

        central_read = select_role.read_local

        def changed_central_registry(root, relative):
            if relative == "agents/registry.yaml":
                return b'{"roles":[]}'
            return central_read(root, relative)

        with patch.object(select_role, "read_local", side_effect=changed_central_registry) as read:
            selected = self.resolve("QA Engineer")
            self.assertNotIn("agents/registry.yaml", [call.args[1] for call in read.call_args_list])
        self.assertEqual(selected["role_version"], "0.9.0")
        self.assertEqual(selected["checkpoint"]["factory_version"], "1.0.0-pre.4")
        with self.assertRaisesRegex(ValueError, "role unavailable"):
            self.resolve("QA")


if __name__ == "__main__":
    unittest.main()
