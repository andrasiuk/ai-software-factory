#!/usr/bin/env python3
"""Create a local project scaffold; never creates remote accounts or repositories."""
import argparse
import json
from pathlib import Path
import re
import shutil
import tempfile

from install_skills import ROOT, install


WORKER_ONLY_ROLES = (
    "business-analyst",
    "tech-lead",
    "fullstack-developer",
    "code-reviewer",
    "qa-engineer",
)
ROLE_PROFILES = {
    "managed": ("project-manager", *WORKER_ONLY_ROLES),
    "worker-only": WORKER_ONLY_ROLES,
}


def bootstrap(target, name, roles=None, *, profile=None):
    if roles is not None:
        if profile is not None:
            raise ValueError("profile and roles are mutually exclusive")
        profile = "custom"
    else:
        if profile is None:
            profile = "managed"
        if profile not in ROLE_PROFILES:
            raise ValueError("profile must be managed or worker-only")
        roles = list(ROLE_PROFILES[profile])

    target = Path(target).absolute()
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,62}", name):
        raise ValueError("project name must be 2-63 lowercase letters/digits/hyphens")
    if target.exists() or target.is_symlink():
        raise ValueError("target already exists; refusing to overwrite")
    if not target.parent.is_dir():
        raise ValueError("target parent must exist")
    if any(p.is_symlink() for p in target.parents):
        raise ValueError("target parent must not be a symlink")
    with tempfile.TemporaryDirectory(prefix="factory-scaffold-", dir=target.parent) as temp:
        staging = Path(temp) / "project"
        shutil.copytree(ROOT / "templates/project", staging)
        for support_file in ("publication_guard.py", "ci_evidence.py"):
            shutil.copyfile(ROOT / "scripts" / support_file, staging / "scripts" / support_file)
        for path in staging.rglob("*"):
            if path.is_file():
                path.write_text(path.read_text().replace("{{PROJECT_NAME}}", name))
        metadata_path = staging / ".factory/project.json"
        metadata = json.loads(metadata_path.read_text())
        metadata["role_profile"] = profile
        metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")
        install(staging, roles)
        staging.rename(target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--name", required=True)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--profile", choices=ROLE_PROFILES, help="Role profile (default: managed)")
    selection.add_argument("--roles", nargs="+", help="Explicit role IDs in installation order")
    args = parser.parse_args()
    try:
        path = bootstrap(args.target, args.name, args.roles, profile=args.profile)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Scaffold refused: {exc}\n")
    print(f"Created {path}; remote repository, Linear project and approvals still required")


if __name__ == "__main__":
    main()
