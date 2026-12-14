#!/usr/bin/env python3
"""Preview, apply, recover, or roll back an explicitly approved local role pack."""

import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from install_skills import ROOT, _build_pack, observed_source_revision
from pack_transaction import (
    MANIFEST,
    PACK_PATHS,
    activate,
    check_storage,
    checkout_journal,
    exclusive_transaction,
    git_target,
    incomplete,
    pack_bytes,
    pending,
    refuse_incomplete_transaction,
    remove_marker,
    safe_path,
    save_journal,
)
from select_role import (
    PROJECT_METADATA,
    ROLE_PROFILES,
    _unique_app_metadata,
    check_pack_profile,
    checkout_id,
    digest,
    load_registry,
    pack_digest,
    read_approved_pack,
    read_project_profile,
    verify_installed_pack,
)

PLAN_VERSION = 1
TOOLING = ['AGENTS.md', '.github/workflows/', '.githooks/', 'scripts/check.py',
           'scripts/ci_evidence.py', 'scripts/publication_guard.py', 'scripts/select_role.py']
_PROFILE = 'role_profile'
_JSON = json.JSONDecoder(object_pairs_hook=_unique_app_metadata)
_WS = re.compile(r'[ \t\r\n]*')


def _profile_spans(raw):
    """Return the validated outer object and the spans of its members."""
    text = raw.decode('utf-8-sig')
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    decoded = _JSON.decode(text)
    if not isinstance(decoded, dict):
        raise ValueError('invalid project role profile')
    fields = {}
    point = _WS.match(text).end() + 1
    previous_comma = None
    for _ in decoded:
        start = _WS.match(text, point).end()
        name, key_end = _JSON.raw_decode(text, start)
        value_start = _WS.match(text, _WS.match(text, key_end).end() + 1).end()
        _, value_end = _JSON.raw_decode(text, value_start)
        point = _WS.match(text, value_end).end()
        fields[name] = (start, value_start, value_end, previous_comma, point if text[point] == ',' else None)
        if text[point] == ',':
            previous_comma = point
            point += 1
    return text, bom, fields


def _set_profile(raw, token):
    """Edit only one JSON member, leaving surrounding bytes intact."""
    if raw is None:
        return None if token is None else ('{"role_profile": ' + token + '}\n').encode()
    text, bom, fields = _profile_spans(raw)
    if _PROFILE not in fields:
        if token is None:
            return raw
        opening = _WS.match(text).end() + 1
        text = text[:opening] + '"role_profile": ' + token + (',' if fields else '') + text[opening:]
    else:
        start, value_start, end, previous, following = fields[_PROFILE]
        if token is not None:
            text = text[:value_start] + token + text[end:]
        elif following is not None:
            text = text[:start] + text[end:following] + text[following + 1:]
        elif previous is not None:
            text = text[:previous] + text[previous + 1:start] + text[end:]
        else:
            text = text[:start] + text[end:]
    return bom + text.encode()


def _profile_token(raw):
    if raw is None:
        return None
    text, _, fields = _profile_spans(raw)
    if _PROFILE in fields:
        _, start, end, _, _ = fields[_PROFILE]
        return text[start:end]
    return None


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def _sha(data):
    return None if data is None else digest(data)


def _prospective(source, roles, profile, bound):
    source = Path(source).absolute()
    files, version, materials = _build_pack(roles, source)
    revision = observed_source_revision(source, materials)
    if revision is None:
        raise ValueError('source role files must match one exact committed Factory revision')
    manifest = {'schema_version': 1, 'factory_version': version, 'roles': roles,
                'files': {path: digest(data) for path, data in files.items()},
                'role_profile': profile, 'project_profile_bound': bound, 'source_revision': revision}
    manifest['pack_digest'] = pack_digest(manifest)
    return files, manifest


def _paths(existing, selected):
    paths = sorted(existing.keys() | selected.keys())
    if set(paths) - PACK_PATHS:
        raise ValueError('manifest contains an unmanaged path')
    return paths


def _changes(root, old_manifest, files):
    paths = _paths(old_manifest['files'], files)
    conflicts = []
    for path in paths:
        try:
            current = pack_bytes(root, path)
            if _sha(current) != old_manifest['files'].get(path):
                conflicts.append({'path': path, 'reason': 'installed pin mismatch or unmanaged destination'})
            if path not in files and path.startswith('.agents/skills/') and current is not None:
                directory = safe_path(root, path).parent
                if any(entry.name != 'SKILL.md' for entry in directory.iterdir()):
                    conflicts.append({'path': path, 'reason': 'unmanaged files accompany a role to be removed'})
        except (OSError, ValueError):
            conflicts.append({'path': path, 'reason': 'unavailable or unsafe managed path'})
    return paths, conflicts


def _delta(before, after):
    return {name: [path for path in sorted(before.keys() | after.keys())
                   if before.get(path) != after.get(path) and condition(before.get(path), after.get(path))]
            for name, condition in (
                ('add', lambda old, new: old is None),
                ('remove', lambda old, new: new is None),
                ('change', lambda old, new: old is not None and new is not None))}


def _plan(root, source, revision, operation):
    if operation not in ('update', 'managed'):
        raise ValueError('choose update or an explicit managed migration')
    if root.resolve().is_relative_to(Path(source).resolve()) or Path(source).resolve().is_relative_to(root.resolve()):
        raise ValueError('use separate Factory source and application checkouts')
    _, _, _, old = load_registry(root, application_only=True)
    raw_profile = pack_bytes(root, PROJECT_METADATA)
    profile = read_project_profile(root)
    old_profile, bound = check_pack_profile(old, profile)
    old_manifest = pack_bytes(root, MANIFEST)
    if operation == 'managed':
        roles, new_profile, new_bound = list(ROLE_PROFILES['managed']), 'managed', True
        new_metadata = raw_profile if profile == 'managed' else _set_profile(raw_profile, '"managed"')
    else:
        roles, new_profile = old['roles'], old_profile or 'custom'
        new_bound = bound if bound is not None else profile is not None
        new_metadata = raw_profile
    files, manifest = _prospective(source, roles, new_profile, new_bound)
    paths, conflicts = _changes(root, old, files)
    if not conflicts:
        try:
            verify_installed_pack(root)
        except (OSError, ValueError, KeyError, TypeError):
            conflicts.append({'path': MANIFEST, 'reason': 'existing role-pack integrity check failed'})
    before = {path: old['files'].get(path) for path in paths}
    after = {path: _sha(files.get(path)) for path in paths}
    new_manifest = json.dumps(manifest, indent=2).encode() + b'\n'
    before.update({MANIFEST: _sha(old_manifest), PROJECT_METADATA: _sha(raw_profile)})
    after.update({MANIFEST: _sha(new_manifest), PROJECT_METADATA: _sha(new_metadata)})
    result = {'schema_version': PLAN_VERSION, 'operation': operation,
              'target': {'checkout_id': checkout_id(root), 'revision': revision},
              'source': {'source_revision': manifest['source_revision'], 'pack_digest': manifest['pack_digest']},
              'previous': {'factory_version': old['factory_version'], 'roles': old['roles'], 'role_profile': old_profile},
              'candidate': {'factory_version': manifest['factory_version'], 'roles': roles,
                            'role_profile': new_profile, 'project_profile_bound': new_bound},
              'expected': before, 'proposed': after, 'managed_delta': _delta(before, after), 'conflicts': conflicts,
              'project_owned_tooling': TOOLING}
    result['plan_digest'] = digest(_canonical(result))
    staged = {path: files.get(path) for path in paths}
    staged.update({MANIFEST: new_manifest, PROJECT_METADATA: new_metadata})
    return result, staged


def preview(target, source=ROOT, operation='update'):
    """Compute an offline plan without touching target, source or private state."""
    root, _, revision = git_target(target)
    return _plan(root, source, revision, operation)[0]


def _approved(root, plan, approved_pack):
    pin_path = Path(approved_pack).absolute()
    if pin_path.resolve().is_relative_to(root.resolve()):
        raise ValueError('approved pack pin must come from outside the application checkout')
    pin = read_approved_pack(pin_path)
    if any(plan['source'].get(key) != pin[key] for key in ('source_revision', 'pack_digest')):
        raise ValueError('plan does not match the independently approved source and pack')
    return pin_path


def _verify_staged(files, storage, approved_pack=None):
    with TemporaryDirectory(prefix='staging-', dir=storage) as temporary:
        root = Path(temporary)
        for path, data in files.items():
            if data is not None:
                entry = safe_path(root, path)
                entry.parent.mkdir(parents=True, exist_ok=True)
                entry.write_bytes(data)
        verify_installed_pack(root, approved_pack=approved_pack)


def _valid_plan(plan, root, revision):
    if (not isinstance(plan, dict) or type(plan.get('schema_version')) is not int
            or plan['schema_version'] != PLAN_VERSION
            or plan.get('target') != {'checkout_id': checkout_id(root), 'revision': revision}):
        raise ValueError('plan version or target checkout revision changed')
    if plan.get('plan_digest') != digest(_canonical({k: v for k, v in plan.items() if k != 'plan_digest'})):
        raise ValueError('plan digest changed')
    if plan.get('conflicts') != []:
        raise ValueError('plan contains unresolved managed conflicts')


def _matches(root, files):
    return all(pack_bytes(root, relative) == data for relative, data in files.items())


def _verify_plan_source(plan, source):
    proposed = plan['candidate']
    _, manifest = _prospective(source, proposed['roles'], proposed['role_profile'], proposed['project_profile_bound'])
    actual = {field: manifest[field] for field in ('source_revision', 'pack_digest')}
    if actual != plan['source']:
        raise ValueError('source revision or pack changed since planning')


def apply(target, plan, approved_pack, source=ROOT, *, checkpoint=lambda _: None):
    root, git_dir, _ = git_target(target)
    with exclusive_transaction(root, git_dir) as path:
        locked_target = git_target(root)
        if locked_target[1] != git_dir:
            raise ValueError('target Git metadata changed before locking')
        _, _, revision = locked_target
        _valid_plan(plan, root, revision)
        pin = _approved(root, plan, approved_pack)
        journal = checkout_journal(root, path)
        refuse_incomplete_transaction(root, journal)
        if journal is not None and journal['state'] == 'applied' and journal.get('plan_digest') == plan['plan_digest']:
            _verify_plan_source(plan, source)
            if not _matches(root, journal['after']):
                raise ValueError('installed files changed since the completed plan')
            verify_installed_pack(root, approved_pack=pin)
            return 'no-op'
        current, staged = _plan(root, source, revision, plan['operation'])
        if _canonical(plan) != _canonical(current):
            raise ValueError('stale or changed migration plan; plan again')
        if not any(current['managed_delta'].values()):
            verify_installed_pack(root, approved_pack=pin)
            return 'no-op'
        _verify_staged(staged, path.parent, pin)
        check_storage(root, path, staged)
        _verify_plan_source(plan, source)
        _approved(root, plan, approved_pack)
        before = {relative: pack_bytes(root, relative) for relative in staged}
        if {relative: _sha(data) for relative, data in before.items()} != plan['expected']:
            raise ValueError('installed files changed during staging')
        journal = {'checkout_id': checkout_id(root), 'plan_digest': plan['plan_digest'], 'state': 'applying',
                   'before': before, 'after': staged}
        if git_target(Path(source).resolve())[2] != plan['source']['source_revision']:
            raise ValueError('source revision changed before activation')
        if git_target(root) != locked_target:
            raise ValueError('target checkout or revision changed before activation')
        save_journal(path, journal)
        activate(root, path, journal, destination='after', finished='applied', checkpoint=checkpoint)
        return 'applied'


def recover(target, *, checkpoint=lambda _: None):
    root, git_dir, _ = git_target(target)
    with exclusive_transaction(root, git_dir) as path:
        journal = checkout_journal(root, path)
        if not incomplete(journal):
            if pending(root):
                destination = 'before' if journal['state'] == 'recovered' else 'after'
                if not _matches(root, journal[destination]):
                    raise ValueError('completed journal differs from installed bytes; recovery refused')
                _verify_staged(journal[destination], path.parent)
                remove_marker(root)
            return 'no-op'
        rolling_back = journal['state'] == 'rolling_back'
        destination, state = ('after', 'rolled_back') if rolling_back else ('before', 'recovered')
        _verify_staged(journal[destination], path.parent)
        activate(root, path, journal, destination=destination, finished=state, checkpoint=checkpoint)
        return state


def rollback(target, *, checkpoint=lambda _: None):
    root, git_dir, _ = git_target(target)
    with exclusive_transaction(root, git_dir) as path:
        journal = checkout_journal(root, path)
        refuse_incomplete_transaction(root, journal)
        if journal is None or journal['state'] not in ('applied', 'rolled_back'):
            raise ValueError('no completed local role-pack change to roll back')
        if journal['state'] == 'rolled_back':
            if any(pack_bytes(root, relative) != data for relative, data in journal['after'].items()
                   if relative != PROJECT_METADATA):
                raise ValueError('managed files changed since the completed rollback')
            verify_installed_pack(root)
            return 'no-op'
        current = {relative: pack_bytes(root, relative) for relative in journal['after']}
        if any(data != journal['after'][relative] for relative, data in current.items()
               if relative != PROJECT_METADATA):
            raise ValueError('managed files changed since application; rollback refused')
        verify_installed_pack(root)
        restored = dict(journal['before'])
        old_meta, new_meta, actual = restored[PROJECT_METADATA], journal['after'][PROJECT_METADATA], current[PROJECT_METADATA]
        if old_meta == new_meta:
            restored[PROJECT_METADATA] = actual
        else:
            if _profile_token(actual) != _profile_token(new_meta):
                raise ValueError('owned project role profile changed; rollback refused')
            restored[PROJECT_METADATA] = old_meta if actual == new_meta else _set_profile(actual, _profile_token(old_meta))
        # Removing a role's wrapper must not hide an unmanaged file added after application.
        for relative, data in restored.items():
            if relative.startswith('.agents/skills/') and data is None and current[relative] is not None:
                if any(entry.name != 'SKILL.md' for entry in safe_path(root, relative).parent.iterdir()):
                    raise ValueError('unmanaged files accompany a role to be removed; rollback refused')
        _verify_staged(restored, path.parent)
        undo = {**journal, 'state': 'rolling_back', 'before': current, 'after': restored}
        check_storage(root, path, restored)
        save_journal(path, undo)
        activate(root, path, undo, destination='after', finished='rolled_back', checkpoint=checkpoint)
        return 'rolled_back'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, required=True)
    actions = parser.add_subparsers(dest='action', required=True)
    plan_parser = actions.add_parser('plan')
    plan_parser.add_argument('--source', type=Path, default=ROOT)
    plan_parser.add_argument('--operation', choices=('update', 'managed'), default='update')
    apply_parser = actions.add_parser('apply')
    apply_parser.add_argument('--source', type=Path, default=ROOT)
    apply_parser.add_argument('--plan', type=Path, required=True)
    apply_parser.add_argument('--approved-pack', type=Path, required=True)
    actions.add_parser('recover')
    actions.add_parser('rollback')
    args = parser.parse_args()
    try:
        if args.action == 'plan':
            result = preview(args.target, args.source, args.operation)
            print(json.dumps(result, indent=2, sort_keys=True))
            return int(bool(result['conflicts']))
        if args.action == 'apply':
            if args.plan.stat().st_size > 64 * 1024:
                raise ValueError('oversized migration plan')
            plan = json.loads(args.plan.read_bytes(), object_pairs_hook=_unique_app_metadata)
            result = apply(args.target, plan, args.approved_pack, args.source)
        elif args.action == 'recover':
            result = recover(args.target)
        else:
            result = rollback(args.target)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, AttributeError):
        parser.exit(1, 'Role-pack operation refused. Inspect the plan, pins and private recovery state.\n')
    print(json.dumps({'status': result}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
