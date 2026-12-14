#!/usr/bin/env python3
"""Install pinned, selected instruction snapshots; refuse unmanaged conflicts."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path, PurePosixPath
import subprocess

from select_role import (
    check_instruction_identity,
    check_pack_profile,
    digest,
    full_revision,
    pack_digest,
    read_local,
    read_project_profile,
    refuse_pack_transition,
    registry_errors,
)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ".factory/manifest.json"


def safe_path(root, relative):
    path = PurePosixPath(relative)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"unsafe managed path: {relative}")
    if not (relative.startswith(".factory/") or relative.startswith(".agents/skills/")):
        raise ValueError(f"unexpected managed path: {relative}")
    target = root.joinpath(*path.parts)
    if root.is_symlink() or any(p.is_symlink() for p in (target, *target.parents)):
        raise ValueError(f"symlink in target path: {relative}")
    if any(p.exists() and not p.is_dir() for p in target.parents):
        raise ValueError(f"non-directory parent in target path: {relative}")
    return target


def build_pack(roles, source=ROOT):
    files, version, _ = _build_pack(roles, source)
    return files, version


def _build_pack(roles, source):
    source = Path(source).absolute()
    registry_path = "agents/registry.yaml"
    materials = {registry_path: read_local(source, registry_path)}
    registry = json.loads(materials[registry_path])
    errors = registry_errors(registry)
    if errors:
        raise ValueError('invalid source role registry')
    available = {r["id"]: r for r in registry["roles"]}
    unknown = set(roles) - set(available)
    if unknown or not roles or len(roles) != len(set(roles)):
        raise ValueError(f"invalid role selection: {sorted(unknown)}")
    selected = [available[r] for r in roles]
    if any(not role['enabled'] for role in selected):
        raise ValueError('disabled role cannot be installed')
    contract = registry["shared_contract"]
    materials[contract] = read_local(source, contract)
    files = {".factory/prompts/contract.md": materials[contract]}
    for role in selected:
        for name in (role["prompt"], role["skill"]):
            materials[name] = read_local(source, name)
        check_instruction_identity(role, materials)
        files[f'.factory/prompts/{role["id"]}.md'] = materials[role["prompt"]]
        wrapper = materials[role["skill"]].decode().replace("../../../agents/prompts/", "../../../.factory/prompts/")
        files[role["skill"]] = wrapper.encode()
    files[".factory/registry.json"] = json.dumps({
        "schema_version": 2,
        "selection_version": 1,
        "registry_scope": "application",
        "default_role": registry["default_role"],
        "factory_version": registry["factory_version"],
        "shared_contract": ".factory/prompts/contract.md",
        "roles": [{**r, "prompt": f'.factory/prompts/{r["id"]}.md'} for r in selected],
        "external_dependencies": ["lyra"] if "prompt-engineer" in roles else [],
    }, indent=2).encode() + b"\n"
    return files, registry["factory_version"], materials


def observed_source_revision(source, materials):
    """Report a revision only when every actual pack input matches that Git commit."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    git = ["git", "--no-replace-objects", "-C", str(source)]
    try:
        top = subprocess.check_output(
            [*git, "rev-parse", "--show-toplevel"],
            env=env, stderr=subprocess.DEVNULL, timeout=5,
        ).decode().rstrip("\n")
        if Path(top).resolve() != source.resolve():
            return None
        revision = subprocess.check_output(
            [*git, "rev-parse", "--verify", "HEAD^{commit}"],
            env=env, stderr=subprocess.DEVNULL, timeout=5,
        ).decode().strip()
        if not full_revision(revision):
            return None
        tree = subprocess.check_output(
            [*git, "ls-tree", "-r", "-z", revision, "--", *materials],
            env=env, stderr=subprocess.DEVNULL, timeout=5,
        )
        entries = [item.split(b"\t", 1) for item in tree.split(b"\0") if item]
        regular_files = {
            path.decode() for metadata, path in entries
            if metadata.split(b" ", 1)[0] in (b"100644", b"100755")
        }
        if regular_files == set(materials) and all(
            subprocess.check_output(
                [*git, "show", f"{revision}:{path}"],
                env=env, stderr=subprocess.DEVNULL, timeout=5,
            ) == data
            for path, data in materials.items()
        ):
            return revision
    except (OSError, UnicodeError, subprocess.SubprocessError):
        pass
    return None


@contextmanager
def pack_writer(target, *, lock_required=False):
    """Share the checkout writer lock with planned migration on POSIX."""
    try:
        import fcntl
    except ImportError:
        if lock_required:
            raise ValueError('planned migration requires a POSIX checkout lock') from None
        yield
        return
    fd = os.open(target, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError('another role-pack transaction is active') from error
        yield
    finally:
        os.close(fd)


def install(target, roles, source=ROOT):
    target = Path(target).absolute()
    if not target.is_dir():
        raise ValueError("target must be an existing project directory")
    with pack_writer(target):
        return _install(target, roles, Path(source).absolute())


def _install(target, roles, source):
    refuse_pack_transition(target)
    files, version, materials = _build_pack(roles, source)
    manifest_path = safe_path(target, MANIFEST)
    previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    if previous is not None and (not isinstance(previous, dict) or not isinstance(previous.get("files"), dict)):
        raise ValueError("invalid managed manifest")
    old_files = previous.get("files", {}) if previous else {}
    if previous and (previous.get("schema_version") != 1 or previous.get("roles") != roles):
        raise ValueError("use the same role selection for managed updates")
    if previous and set(old_files) != set(files):
        raise ValueError("managed file set changed; review migration explicitly")
    manifest = {"schema_version": 1, "factory_version": version, "roles": roles,
                "files": {p: digest(data) for p, data in files.items()}}
    project_profile = read_project_profile(target)
    profile, bound = check_pack_profile(previous if previous is not None else manifest, project_profile)
    if previous is None:
        profile, bound = profile or "custom", profile is not None
    if bound is not None:
        manifest.update(role_profile=profile, project_profile_bound=bound,
                        source_revision=observed_source_revision(source, materials))
        manifest["pack_digest"] = pack_digest(manifest)

    # Validate the entire destination before writing any file.
    for relative, content in files.items():
        path = safe_path(target, relative)
        if relative in old_files:
            if not path.is_file() or digest(path.read_bytes()) != old_files[relative]:
                raise ValueError(f"local modification or missing managed file: {relative}")
        elif path.exists():
            raise ValueError(f"unmanaged destination exists: {relative}")
    for relative, content in files.items():
        path = safe_path(target, relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--roles", nargs="+", required=True)
    args = parser.parse_args()
    try:
        result = install(args.target, args.roles)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Installation refused: {exc}\n")
    print(f'Installed {len(result["roles"])} roles; factory {result["factory_version"]}')
    if "prompt-engineer" in args.roles:
        print("Prompt Engineer requires an existing user-installed Lyra skill; no Lyra files were copied.")


if __name__ == "__main__":
    main()
