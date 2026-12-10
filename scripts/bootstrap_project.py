#!/usr/bin/env python3
"""Create a local project scaffold; never creates remote accounts or repositories."""
import argparse
from pathlib import Path
import re
import shutil
import tempfile

from install_skills import ROOT, install


def bootstrap(target, name, roles):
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
        shutil.copyfile(ROOT / "scripts/publication_guard.py", staging / "scripts/publication_guard.py")
        for path in staging.rglob("*"):
            if path.is_file():
                path.write_text(path.read_text().replace("{{PROJECT_NAME}}", name))
        install(staging, roles)
        staging.rename(target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--roles", nargs="+", default=["business-analyst", "tech-lead", "fullstack-developer", "code-reviewer", "qa-engineer"])
    args = parser.parse_args()
    try:
        path = bootstrap(args.target, args.name, args.roles)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Scaffold refused: {exc}\n")
    print(f"Created {path}; remote repository, Linear project and approvals still required")


if __name__ == "__main__":
    main()
