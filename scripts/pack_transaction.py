"""Private journal and manifest-last transactions for an application role pack."""

import base64
from contextlib import contextmanager
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tempfile

from select_role import (
    OPERATIONAL_ROLES, PACK_TRANSITION, PROJECT_METADATA, _unique_app_metadata,
    check_excluded_role_paths, checkout_id, digest, full_revision, read_local,
)

MANIFEST = ".factory/manifest.json"
JOURNAL_VERSION = 1
MAX_JOURNAL = 128 * 1024 * 1024
JOURNAL_PATH = 'factory-role-pack/journal.json'
PACK_PATHS = {MANIFEST, PROJECT_METADATA, '.factory/registry.json', '.factory/prompts/contract.md'} | {
    path for role in OPERATIONAL_ROLES
    for path in (f'.factory/prompts/{role}.md', f'.agents/skills/factory-{role}/SKILL.md')
}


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



def _checkout_git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    git = ['git', '--no-replace-objects', '-C', str(root)]
    try:
        return subprocess.check_output(
            [*git, 'rev-parse', *args], env=env, stderr=subprocess.DEVNULL, timeout=5,
        ).decode().splitlines()
    except (OSError, UnicodeError, subprocess.SubprocessError) as error:
        raise ValueError('cannot identify the Git checkout') from error


def _git_directory(root, top, git_dir):
    git_dir = Path(git_dir)
    if (Path(top) != root or not git_dir.is_absolute() or not git_dir.is_dir()
            or any(p.is_symlink() for p in (git_dir, *git_dir.parents))):
        raise ValueError('target Git root or metadata directory mismatch')
    return git_dir


def git_target(root):
    """Use Git's own worktree location without honoring ambient repository overrides."""
    root = Path(root).absolute()
    if not root.is_dir() or any(p.is_symlink() for p in (root, *root.parents)):
        raise ValueError('target must be an exact, real application checkout')
    top, git_dir, revision = _checkout_git(root, '--show-toplevel', '--absolute-git-dir', '--verify', 'HEAD^{commit}')
    if not full_revision(revision):
        raise ValueError('exact committed application checkout required')
    return root, _git_directory(root, top, git_dir), revision


def pack_bytes(root, relative):
    if relative not in PACK_PATHS:
        raise ValueError('path outside the role-pack transaction')
    path = safe_path(root, relative)
    if not path.exists():
        return None
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError('managed path must be a regular file')
    return read_local(root, relative)


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_write(path, data, mode, *, staging=None):
    """Publish one complete file and sync its containing directory."""
    with tempfile.NamedTemporaryFile(dir=staging or path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temporary, path)
            sync_directory(path.parent)
            if temporary.parent != path.parent:
                sync_directory(temporary.parent)
        finally:
            temporary.unlink(missing_ok=True)


def write_pack_file(root, relative, data, storage):
    path = safe_path(root, relative)
    if data is None:
        path.unlink(missing_ok=True)
        if relative.startswith('.agents/skills/') and path.parent.is_dir() and not any(path.parent.iterdir()):
            path.parent.rmdir()
            sync_directory(path.parent.parent)
        elif path.parent.is_dir():
            sync_directory(path.parent)
        return
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    missing = []
    for parent in path.parents:
        if parent.is_dir():
            break
        missing.append(parent)
    for parent in reversed(missing):
        parent.mkdir()
        sync_directory(parent.parent)
    atomic_write(path, data, mode, staging=storage)


def _private(path, *, directory):
    metadata = path.lstat()
    kind = stat.S_ISDIR(metadata.st_mode) if directory else stat.S_ISREG(metadata.st_mode)
    if not kind or metadata.st_uid != os.getuid() or metadata.st_mode & 0o077:
        raise ValueError('transaction state must be private and owner-controlled')


@contextmanager
def exclusive_transaction(root, git_dir):
    with pack_writer(root, lock_required=True):
        journal = git_dir / JOURNAL_PATH
        directory = journal.parent
        try:
            directory.mkdir(mode=0o700)
            sync_directory(git_dir)
        except FileExistsError:
            pass
        _private(directory, directory=True)
        yield journal


def _encoded(files):
    return {path: None if data is None else base64.b64encode(data).decode('ascii')
            for path, data in files.items()}


def _decoded(files):
    if not isinstance(files, dict) or MANIFEST not in files or set(files) - PACK_PATHS:
        raise ValueError('invalid journal file inventory')
    decoded = {path: None if data is None else base64.b64decode(data, validate=True)
               for path, data in files.items()}
    if any(data is not None and len(data) > 1024 * 1024 for data in decoded.values()):
        raise ValueError('oversized journal file')
    return decoded


def _pins(files):
    return {path: None if data is None else digest(data) for path, data in files.items()}


def read_journal(path):
    if not os.path.lexists(path.parent):
        return None
    _private(path.parent, directory=True)
    if not os.path.lexists(path):
        return None
    _private(path, directory=False)
    with path.open('rb') as stream:
        data = stream.read(MAX_JOURNAL + 1)
    if len(data) > MAX_JOURNAL:
        raise ValueError('oversized role-pack journal')
    document = json.loads(data, object_pairs_hook=_unique_app_metadata)
    if (not isinstance(document, dict) or type(document.get('schema_version')) is not int
            or document['schema_version'] != JOURNAL_VERSION
            or document.get('state') not in ('applying', 'applied', 'rolling_back', 'rolled_back', 'recovered')):
        raise ValueError('unknown role-pack journal state')
    before, after = (_decoded(document[key]) for key in ('before', 'after'))
    if (set(before) != set(after) or not before[MANIFEST] or not after[MANIFEST]
            or document.get('before_hashes') != _pins(before)
            or document.get('after_hashes') != _pins(after)):
        raise ValueError('incomplete transaction preimages')
    document.update(before=before, after=after)
    return document


def checkout_journal(root, path):
    journal = read_journal(path)
    if journal is not None and journal.get('checkout_id') != checkout_id(root):
        raise ValueError('role-pack journal belongs to another checkout')
    if journal is None and pending(root):
        raise ValueError('pending transition lacks a recoverable journal')
    return journal


def incomplete(journal):
    return journal is not None and journal['state'] in ('applying', 'rolling_back')


def refuse_incomplete_transaction(root, journal):
    if pending(root) or incomplete(journal):
        raise ValueError('interrupted role-pack transaction; run recover first')


def refuse_install_during_transaction(root):
    """Check both transition indicators while holding the checkout writer lock."""
    journal = None
    if os.path.lexists(root / '.git'):
        top, git_dir = _checkout_git(root, '--show-toplevel', '--absolute-git-dir')
        journal = checkout_journal(root, _git_directory(root, top, git_dir) / JOURNAL_PATH)
    refuse_incomplete_transaction(root, journal)


def save_journal(path, journal):
    document = {**journal, 'schema_version': JOURNAL_VERSION,
                'before': _encoded(journal['before']), 'after': _encoded(journal['after']),
                'before_hashes': _pins(journal['before']), 'after_hashes': _pins(journal['after'])}
    atomic_write(path, json.dumps(document, sort_keys=True).encode(), 0o600)


def pending(root):
    return os.path.lexists(root / PACK_TRANSITION)


def _marker(root):
    path = safe_path(root, PACK_TRANSITION)
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError('unexpected role-pack transition marker')
    return path


def remove_marker(root):
    marker = _marker(root)
    if marker.is_dir():
        marker.rmdir()
        sync_directory(marker.parent)


def _verify_known(root, before, after):
    for relative, old in before.items():
        actual = pack_bytes(root, relative)
        if actual not in (old, after[relative]) and not (relative == MANIFEST and actual is None):
            raise ValueError(f'unknown managed changes at {relative}; recovery refused')


def check_storage(root, journal_path, files):
    """Keep atomic replacement temp files out of tracked application paths."""
    device = journal_path.parent.stat().st_dev
    for relative in files:
        location = safe_path(root, relative).parent
        while not location.exists():
            location = location.parent
        if location.stat().st_dev != device:
            raise ValueError('managed paths and private transaction storage must share a filesystem')


def check_pack_residue(root, files, *, replacing=None):
    """Check real residual paths for the destination represented by staged bytes."""
    manifest = json.loads(files[MANIFEST], object_pairs_hook=_unique_app_metadata)
    removals = {name: digest(data) for name, data in (replacing or {}).items()
                if data is not None and files[name] is None}
    check_excluded_role_paths(root, manifest['roles'], removals=removals)


def activate(root, path, journal, *, destination, finished, checkpoint=lambda _: None):
    """Apply a journaled file set while the activation manifest is unavailable."""
    before, after = journal['before'], journal['after']
    _verify_known(root, before, after)
    files = journal[destination]
    replaced = before if destination == 'after' else after
    check_pack_residue(root, files, replacing=replaced)
    check_storage(root, path, files)
    marker = _marker(root)
    try:
        marker.mkdir(mode=0o700)
        sync_directory(marker.parent)
    except FileExistsError:
        pass
    checkpoint('pending')
    if pack_bytes(root, MANIFEST) not in (before[MANIFEST], after[MANIFEST], None):
        raise ValueError('active manifest changed before deactivation')
    write_pack_file(root, MANIFEST, None, path.parent)
    checkpoint('deactivated')
    for relative, data in sorted(files.items(), key=lambda item: (item[0] == PROJECT_METADATA, item[0])):
        if relative == MANIFEST:
            continue
        actual = pack_bytes(root, relative)
        if actual not in (before[relative], after[relative]):
            raise ValueError(f'unknown managed changes at {relative}; activation refused')
        if actual != data:
            write_pack_file(root, relative, data, path.parent)
            checkpoint('profile' if relative == PROJECT_METADATA else relative)
    if (pack_bytes(root, MANIFEST) is not None
            or any(pack_bytes(root, relative) != data for relative, data in files.items() if relative != MANIFEST)):
        raise ValueError('managed bytes changed before activation')
    check_pack_residue(root, files)
    write_pack_file(root, MANIFEST, files[MANIFEST], path.parent)
    checkpoint('published')
    save_journal(path, {**journal, 'state': finished})
    checkpoint('completed')
    remove_marker(root)
