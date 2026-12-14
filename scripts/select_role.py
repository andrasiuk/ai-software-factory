#!/usr/bin/env python3
"""Resolve an explicit role alias and validate conversation-local instruction pins.

Intent recognition belongs to the session instructions, not this exact-alias CLI.
No state is written, no agent is launched, and no authority is granted.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import unicodedata

OPERATIONAL_ROLES = {
    'business-analyst', 'project-manager', 'solution-architect', 'tech-lead',
    'frontend-developer', 'backend-developer', 'fullstack-developer',
    'code-reviewer', 'qa-engineer', 'devops-engineer', 'prompt-engineer',
}
OWNER_ROLES = {'ai-systems-architect'}
DEFAULT_ROLE = 'project-manager'

WORKER_ONLY_ROLES = (
    'business-analyst', 'tech-lead', 'fullstack-developer', 'code-reviewer', 'qa-engineer',
)
ROLE_PROFILES = {'managed': (DEFAULT_ROLE, *WORKER_ONLY_ROLES), 'worker-only': WORKER_ONLY_ROLES}
PROJECT_METADATA = '.factory/project.json'
PACK_TRANSITION = '.factory/role-pack-pending'
PACK_FIELDS = ('role_profile', 'project_profile_bound', 'source_revision', 'pack_digest')


class RoleUnavailable(ValueError):
    """The selected role is absent, disabled or ambiguous in the chosen registry."""


def normalize(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('nonempty role alias required')
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _unique_app_metadata(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError('duplicate field in application role metadata')
    return fields


def checkout_id(root):
    """Identify a checkout in private local state without returning its path."""
    return digest(str(Path(root).absolute()).encode())


def read_local(root, relative):
    """Read bounded regular files without following instruction-path symlinks."""
    if not isinstance(relative, str):
        raise ValueError('relative instruction path required')
    path = PurePosixPath(relative)
    if path.is_absolute() or '..' in path.parts or not path.parts or str(path) != relative:
        raise ValueError('unsafe instruction path')
    target = root.joinpath(*path.parts)
    if any(p.is_symlink() for p in (target, *target.parents)):
        raise ValueError('symlink in instruction path')
    if not target.is_file() or target.stat().st_size > 1024 * 1024:
        raise ValueError('missing or oversized instruction file')
    return target.read_bytes()


def registry_errors(registry, application=False):
    """Validate metadata only; do not load unselected role instruction bodies."""
    errors = []
    if not isinstance(registry, dict):
        return ['registry must be an object']
    legacy = application and 'selection_version' not in registry
    scope = 'application' if application else 'factory'
    if not legacy and (type(registry.get('schema_version')) is not int or
                       type(registry.get('selection_version')) is not int or
                       registry.get('schema_version') != 2 or
                       registry.get('selection_version') != 1 or
                       registry.get('registry_scope') != scope or
                       registry.get('default_role') != DEFAULT_ROLE):
        errors.append('selection schema, scope or PM default mismatch')
    if not isinstance(registry.get('factory_version'), str) or not re.fullmatch(
            r'\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?', registry['factory_version']):
        errors.append('factory version required')
    prefix = '.factory/prompts/' if application else 'agents/prompts/'
    if registry.get('shared_contract') != prefix + 'contract.md':
        errors.append('shared contract path mismatch')
    operational = registry.get('roles')
    owners = registry.get('owner_roles', [])
    if not isinstance(operational, list) or not operational or not isinstance(owners, list):
        return errors + ['role collections must be lists; operational roles required']
    if application and owners:
        errors.append('owner roles are forbidden in application packs')
    ids, aliases = set(), {}
    for collection, entries, allowed, expected_scope in (
            ('roles', operational, OPERATIONAL_ROLES, 'operational'),
            ('owner_roles', owners, OWNER_ROLES, 'owner-only')):
        for role in entries:
            if not isinstance(role, dict):
                errors.append('role must be an object')
                continue
            role_id = role.get('id')
            if not isinstance(role_id, str) or role_id not in allowed or role_id in ids:
                errors.append('unknown, duplicate or incorrectly scoped role')
                continue
            ids.add(role_id)
            if role.get('scope', 'operational' if legacy else None) != expected_scope:
                errors.append('role scope mismatch')
            if type(role.get('enabled')) is not bool:
                errors.append('explicit boolean enabled required')
            if not isinstance(role.get('version'), str) or not re.fullmatch(r'\d+\.\d+\.\d+', role['version']):
                errors.append('role version required')
            if role.get('prompt') != prefix + role_id + '.md':
                errors.append('canonical prompt path mismatch')
            if role.get('skill') != f'.agents/skills/factory-{role_id}/SKILL.md':
                errors.append('canonical skill path mismatch')
            extra = role.get('aliases', [] if legacy else None)
            if not isinstance(extra, list):
                errors.append('alias list required')
                continue
            own_aliases = set()
            for alias in [role_id, role.get('name'), *extra]:
                try:
                    key = normalize(alias)
                except ValueError:
                    errors.append('nonempty string alias required')
                    continue
                if key in own_aliases or (key in aliases and aliases[key] != role_id):
                    errors.append('duplicate or ambiguous role alias')
                own_aliases.add(key)
                aliases[key] = role_id
        if not application and {r.get('id') for r in entries if isinstance(r, dict)
                                and isinstance(r.get('id'), str)} != allowed:
            errors.append(f'{collection} must preserve the canonical role set')
    return errors


def refuse_pack_transition(root):
    marker = Path(root) / PACK_TRANSITION
    if marker.exists() or marker.is_symlink():
        raise ValueError('role-pack transition is pending; verify recovery before use')


def load_registry(root, *, application_only=False, approved_manifest_sha256=None, factory_only=False):
    # Even a broken application marker prevents fallback to factory instructions.
    marker = root / '.factory'
    application = not factory_only and (
        application_only or approved_manifest_sha256 is not None or marker.exists() or marker.is_symlink()
    )
    if application:
        refuse_pack_transition(root)
    relative = '.factory/registry.json' if application else 'agents/registry.yaml'
    raw = read_local(root, relative)
    registry = json.loads(raw, object_pairs_hook=_unique_app_metadata if application else None)
    errors = registry_errors(registry, application)
    if errors:
        raise ValueError('; '.join(errors))
    manifest = None
    if application:
        raw_manifest = read_local(root, '.factory/manifest.json')
        if approved_manifest_sha256 is not None and digest(raw_manifest) != approved_manifest_sha256:
            raise ValueError('application manifest differs from the approved pin')
        manifest = json.loads(raw_manifest, object_pairs_hook=_unique_app_metadata)
        expected = {relative, registry['shared_contract']}
        for role in registry['roles']:
            expected.update((role['prompt'], role['skill']))
        if (not isinstance(manifest, dict) or type(manifest.get('schema_version')) is not int or
                manifest.get('schema_version') != 1 or
                manifest.get('factory_version') != registry['factory_version'] or
                manifest.get('roles') != [r['id'] for r in registry['roles']] or
                not isinstance(manifest.get('files'), dict) or
                set(manifest['files']) != expected or
                manifest['files'].get(relative) != digest(raw)):
            raise ValueError('application manifest or registry pin mismatch')
    return registry, relative, digest(raw), manifest


def instruction_bytes(root, paths, manifest=None):
    """Read role instructions using the same pin checks for selection and CI."""
    contents = {path: read_local(root, path) for path in paths}
    hashes = {path: digest(data) for path, data in contents.items()}
    if manifest and any(manifest['files'].get(path) != value for path, value in hashes.items()):
        raise ValueError('application instruction pin mismatch')
    return contents, hashes


def check_instruction_identity(role, contents, *, application=False):
    prompt = contents[role['prompt']].decode('utf-8')
    skill = contents[role['skill']].decode('utf-8')
    prompt_prefix = '.factory/prompts/' if application else 'agents/prompts/'
    if (f'Role ID: `{role["id"]}`' not in prompt or
            f'Version: `{role["version"]}`' not in prompt or
            not skill.startswith(f'---\nname: factory-{role["id"]}\n') or
            f'version: "{role["version"]}"' not in skill or
            f'role_id: "{role["id"]}"' not in skill or
            f'../../../{prompt_prefix}contract.md' not in skill or
            f'../../../{prompt_prefix}{role["id"]}.md' not in skill):
        raise ValueError('selected prompt/skill identity, version or link mismatch')


def read_project_profile(root):
    path = root / PROJECT_METADATA
    if not path.exists() and not path.is_symlink():
        return None
    data = json.loads(read_local(root, PROJECT_METADATA), object_pairs_hook=_unique_app_metadata)
    if not isinstance(data, dict):
        raise ValueError('invalid project role profile')
    profile = data.get('role_profile')
    if profile is not None and profile not in (*ROLE_PROFILES, 'custom'):
        raise ValueError('invalid project role profile')
    return profile


def check_profile_roles(profile, roles):
    if profile not in (*ROLE_PROFILES, 'custom'):
        raise ValueError('invalid pack role profile')
    if profile in ROLE_PROFILES and tuple(roles) != ROLE_PROFILES[profile]:
        raise ValueError('installed roles do not match the named profile')


def check_pack_profile(manifest, project_profile):
    """Validate the shared installation and CI profile contract."""
    fields = set(PACK_FIELDS) & manifest.keys()
    if not fields:
        if project_profile is not None:
            check_profile_roles(project_profile, manifest['roles'])
        return project_profile, None  # Legacy manifests have no recorded binding.
    if fields != set(PACK_FIELDS):
        raise ValueError('incomplete installed pack metadata')

    profile, bound = manifest['role_profile'], manifest['project_profile_bound']
    check_profile_roles(profile, manifest['roles'])
    if (type(bound) is not bool or (bound and project_profile is None)
            or (project_profile is not None and profile != project_profile)
            or (profile in ROLE_PROFILES and not bound)):
        raise ValueError('pack and project role profile binding mismatch')
    return profile, bound


def pack_digest(manifest):
    """Hash the canonical ordered roster, profile binding, and managed file pins."""
    fields = ('factory_version', 'roles', 'files', 'role_profile', 'project_profile_bound')
    canonical = {name: manifest[name] for name in fields if name in manifest}
    return digest(json.dumps(canonical, sort_keys=True, separators=(',', ':')).encode())


def full_revision(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', value) is not None


def read_approved_pack(path):
    path = Path(path).absolute()
    pin = json.loads(read_local(path.parent, path.name), object_pairs_hook=_unique_app_metadata)
    if (not isinstance(pin, dict) or set(pin) != {'schema_version', 'source_revision', 'pack_digest'}
            or type(pin['schema_version']) is not int or pin['schema_version'] != 1
            or not full_revision(pin['source_revision']) or not isinstance(pin['pack_digest'], str)
            or not re.fullmatch(r'[0-9a-f]{64}', pin['pack_digest'])):
        raise ValueError('invalid independently approved pack pin')
    return pin


def check_installed_role(role, contents):
    check_instruction_identity(role, contents, application=True)
    role_id = role['id']
    prompt = contents[role['prompt']].decode('utf-8')
    skill = contents[role['skill']].decode('utf-8')
    header, separator, body = skill.partition('\n---\n')
    display_name = role['name']
    prompt_ids = re.findall(r'^Role ID:[ \t]*(.+)$', prompt, re.MULTILINE)
    prompt_versions = re.findall(r'^Version:[ \t]*(.+)$', prompt, re.MULTILINE)
    names = re.findall(r'^name:[ \t]*(.+)$', header, re.MULTILINE)
    versions = re.findall(r'^[ \t]+version:[ \t]*(.+)$', header, re.MULTILINE)
    identifiers = re.findall(r'^[ \t]+role_id:[ \t]*(.+)$', header, re.MULTILINE)
    links = re.findall(r'\]\(([^)\r\n]+)\)', body)
    expected_links = ['../../../.factory/prompts/contract.md', f'../../../{role["prompt"]}']
    if (not role['enabled'] or display_name != ' '.join(display_name.split())
            or not prompt.startswith(f'# {display_name}\n')
            or [value.strip() for value in prompt_ids] != [f'`{role_id}`']
            or [value.strip() for value in prompt_versions] != [f'`{role["version"]}`']
            or not separator or names != [f'factory-{role_id}']
            or versions != [f'"{role["version"]}"'] or identifiers != [f'"{role_id}"']
            or sorted(links) != sorted(expected_links)):
        raise ValueError('installed role identity, version, availability or wrapper link mismatch')


def _mode_if_present(path):
    try:
        return path.lstat().st_mode
    except FileNotFoundError:
        return None


def _pinned_removal(root, path, mode, removals):
    relative = path.relative_to(root).as_posix()
    return (stat.S_ISREG(mode) and relative in removals
            and digest(read_local(root, relative)) == removals[relative])


def _check_residual_skill(root, directory, removals):
    directories = [directory]
    while directories:
        for entry in directories.pop().iterdir():
            mode = entry.lstat().st_mode
            if entry.name.casefold() == 'skill.md':
                if entry.parent == directory and _pinned_removal(root, entry, mode, removals):
                    continue
                raise ValueError('unexpected installed Factory role outside the managed roster')
            if stat.S_ISDIR(mode):
                directories.append(entry)
            elif not stat.S_ISREG(mode):
                raise ValueError('unsafe residual Factory skill path')


def check_excluded_role_paths(root, roles, *, removals=None):
    """Reject excluded role instructions while allowing inert operational data."""
    removals = removals or {}
    for role_id in sorted((OPERATIONAL_ROLES | OWNER_ROLES) - set(roles)):
        owner_only = role_id in OWNER_ROLES
        prompt = root / f'.factory/prompts/{role_id}.md'
        prompt_mode = _mode_if_present(prompt)
        if prompt_mode is not None and (owner_only or not _pinned_removal(root, prompt, prompt_mode, removals)):
            raise ValueError('unexpected installed Factory role outside the managed roster')
        directory = root / f'.agents/skills/factory-{role_id}'
        directory_mode = _mode_if_present(directory)
        if directory_mode is None:
            continue
        if owner_only or not stat.S_ISDIR(directory_mode):
            raise ValueError('unexpected installed Factory role outside the managed roster')
        _check_residual_skill(root, directory, removals)


def verify_installed_pack(root, *, approved_pack=None):
    """Check all managed role files without resolving or activating a role."""
    root = Path(root).absolute()
    registry, _, _, manifest = load_registry(root, application_only=True)
    roles = registry['roles']
    profile, bound = check_pack_profile(manifest, read_project_profile(root))
    revision = None
    fingerprint = pack_digest(manifest)
    if bound is not None:
        revision = manifest['source_revision']
        if (revision is not None and not full_revision(revision)) or manifest['pack_digest'] != fingerprint:
            raise ValueError('invalid source revision or pack digest mismatch')

    expected_external = ['lyra'] if 'prompt-engineer' in manifest['roles'] else []
    if registry.get('external_dependencies', []) != expected_external:
        raise ValueError('application pack external dependency mismatch')
    contents, _ = instruction_bytes(root, manifest['files'], manifest)
    for role in roles:
        check_installed_role(role, contents)
    check_excluded_role_paths(root, manifest['roles'])

    provenance = 'unverified'
    if approved_pack is not None:
        pin_path = Path(approved_pack).absolute()
        pin = read_approved_pack(pin_path)
        if pin_path.resolve().is_relative_to(root.resolve()):
            raise ValueError('approved pack pin must be supplied outside the application checkout')
        if revision != pin['source_revision'] or fingerprint != pin['pack_digest']:
            raise ValueError('installed pack differs from the independently approved pin')
        provenance = 'verified'
    return {'integrity': 'verified', 'provenance': provenance, 'role_count': len(roles),
            'role_profile': profile, 'source_revision': revision, 'pack_digest': fingerprint}


def resolve(root, selection=None, current=None, *, application_only=False,
            approved_manifest_sha256=None, factory_only=False):
    """Return selected paths/checkpoint; failure leaves the caller's state intact.

    selection is a single explicit owner-selected alias (None means retain/default).
    current belongs only to this conversation and exact target repository.
    Application-only requests read the installed pack, with an independently
    approved manifest digest when supplied.
    """
    root = Path(root).absolute()
    registry, relative, registry_hash, manifest = load_registry(
        root, application_only=application_only, approved_manifest_sha256=approved_manifest_sha256,
        factory_only=factory_only,
    )
    if current is not None and (not isinstance(current, dict) or
                                type(current.get('schema_version')) is not int or
                                current.get('schema_version') != 1):
        raise ValueError('invalid conversation checkpoint; recover before continuing')
    entries = registry['roles'] + registry.get('owner_roles', [])
    requested = selection if selection is not None else (
        current.get('role_id') if current is not None else DEFAULT_ROLE)
    key = normalize(requested)
    matches = [r for r in entries if key in {
        normalize(a) for a in [r['id'], r['name'], *r.get('aliases', [])]}]
    if len(matches) != 1 or not matches[0]['enabled']:
        raise RoleUnavailable('role unavailable or ambiguous; retain previous role, request owner choice')
    role = matches[0]
    paths = [registry['shared_contract'], role['prompt'], role['skill']]
    contents, hashes = instruction_bytes(root, paths, manifest)
    check_instruction_identity(role, contents, application=manifest is not None)
    checkpoint = {
        'schema_version': 1,
        'target_id': checkout_id(root),
        'registry': relative, 'registry_sha256': registry_hash,
        'factory_version': registry['factory_version'],
        'role_id': role['id'], 'role_version': role['version'],
        'instruction_sha256': hashes,
    }
    if current is not None and current.get('target_id') != checkpoint['target_id']:
        raise ValueError('target repository changed; start a separate target conversation')
    if current is not None and selection is None and current != checkpoint:
        raise ValueError('pinned instructions changed; recover or explicitly reselect before continuing')
    return {'role_id': role['id'], 'role_version': role['version'],
            'scope': role.get('scope', 'operational'), 'instructions': paths,
            'checkpoint': checkpoint, 'dispatch': False, 'remote_write': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--select', help='Exact alias after explicit owner activation only')
    parser.add_argument('--current', type=Path, help='Private conversation checkpoint JSON, if needed')
    parser.add_argument('--verify-pack', action='store_true', help='Verify every installed role without activating one')
    parser.add_argument('--approved-pack', type=Path, help='Independent pack pin for --verify-pack')
    args = parser.parse_args()
    if args.verify_pack and (args.select is not None or args.current is not None):
        parser.error('--verify-pack cannot activate or recover a role')
    if args.approved_pack is not None and not args.verify_pack:
        parser.error('--approved-pack requires --verify-pack')
    try:
        if args.verify_pack:
            result = verify_installed_pack(args.root, approved_pack=args.approved_pack)
            print(json.dumps(result, indent=2))
            return 0
        current = json.loads(args.current.read_text()) if args.current else None
        result = resolve(args.root, args.select, current)
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        # Avoid echoing untrusted content, private filenames or filesystem errors.
        if args.verify_pack:
            print(json.dumps({'error': 'Installed role pack verification failed. Check files, profile and approved pin.'}))
            return 1
        print(json.dumps({'error': 'Role resolution refused. Check alias, availability, target and pins; '
                                   'retain previous selection. Never fall back or install automatically.',
                          'dispatch': False, 'remote_write': False}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
