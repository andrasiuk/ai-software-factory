#!/usr/bin/env python3
"""Install pinned, selected instruction snapshots; refuse unmanaged conflicts."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from select_role import registry_errors, resolve

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ".factory/manifest.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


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
    registry = json.loads((source / "agents/registry.yaml").read_text())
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
    files = {".factory/prompts/contract.md": (source / registry["shared_contract"]).read_bytes()}
    for role in selected:
        resolve(source, role['id'])
        files[f'.factory/prompts/{role["id"]}.md'] = (source / role["prompt"]).read_bytes()
        wrapper = (source / role["skill"]).read_text().replace("../../../agents/prompts/", "../../../.factory/prompts/")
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
    return files, registry["factory_version"]


def install(target, roles, source=ROOT):
    target = Path(target).absolute()
    if not target.is_dir():
        raise ValueError("target must be an existing project directory")
    files, version = build_pack(roles, source)
    manifest_path = safe_path(target, MANIFEST)
    previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    if previous is not None and (not isinstance(previous, dict) or not isinstance(previous.get("files"), dict)):
        raise ValueError("invalid managed manifest")
    old_files = previous.get("files", {}) if previous else {}
    if previous and (previous.get("schema_version") != 1 or previous.get("roles") != roles):
        raise ValueError("use the same role selection for managed updates")
    if previous and set(old_files) != set(files):
        raise ValueError("managed file set changed; review migration explicitly")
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
    manifest = {"schema_version": 1, "factory_version": version, "roles": roles,
                "files": {p: digest(data) for p, data in files.items()}}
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
