"""Verify an application target from private approvals and observed facts."""

from json import JSONDecodeError
import os
from pathlib import Path
import re
import subprocess

from scope import validate_target
from select_role import checkout_id, load_registry, resolve


_APPROVED_FIELDS = {"checkout_id", "origin", "target", "manifest_sha256"}
_OBSERVED_FIELDS = {"target", "issue_membership"}
_MEMBERSHIP_FIELDS = ("issue_id", "linear_workspace_id", "linear_team_id", "linear_project_id")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_GITHUB_ORIGIN = re.compile(
    r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
    r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_-][A-Za-z0-9_.-]*"
)


def _git_output(root, env, *args, failure="application checkout or Git origin unavailable"):
    try:
        result = subprocess.run(
            ["git", *args], cwd=root, env=env, capture_output=True, check=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        raise ValueError(failure) from None
    return os.fsdecode(result.stdout).removesuffix("\n")


def _verify_checkout(root, origin):
    # Read the checkout's Git settings instead of process-level Git overrides.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    if (root / ".git").is_symlink():
        raise ValueError("symlink in application Git metadata")
    if _git_output(root, env, "rev-parse", "--show-toplevel") != str(root):
        raise ValueError("application target must be the exact checkout root")
    fetch = _git_output(root, env, "remote", "get-url", "--all", "origin")
    push = _git_output(root, env, "remote", "get-url", "--push", "--all", "origin")
    if fetch != origin or push != origin:
        raise ValueError("application Git origin differs from the approved origin")
    return env


def _application_root(checkout):
    raw = Path(checkout).absolute()
    if any(part.is_symlink() for part in (*reversed(raw.parents), raw)):
        raise ValueError("symlink in application checkout path")
    try:
        root = raw.resolve(strict=True)
    except (OSError, RuntimeError):
        raise ValueError("application checkout directory unavailable") from None
    if not root.is_dir():
        raise ValueError("application checkout directory unavailable")
    return root


def _resolve_application(checkout, selection, approved_manifest_sha256=None):
    try:
        if selection is None and approved_manifest_sha256 is not None:
            load_registry(checkout, application_only=True, approved_manifest_sha256=approved_manifest_sha256)
            return None
        return resolve(
            checkout, selection, application_only=True,
            approved_manifest_sha256=approved_manifest_sha256,
        )
    except (OSError, JSONDecodeError, UnicodeError, RecursionError):
        raise ValueError("application pack is unavailable or invalid") from None


def inspect_application(checkout, selection=None):
    """Resolve local application pins when no live binding facts are available."""
    return _resolve_application(_application_root(checkout), selection)


def resolve_verified_application(checkout, selection, *, approved, observed, expected_head=None,
                                 expected_branch=None):
    """Verify incoming binding facts, then resolve only the approved app pack.

    The operator supplies approved binding and independently observed facts
    after checking their provenance. For a role-free decision, validate the
    pinned registry without choosing a role. An expected branch requires an
    attached checkout. A successful result grants no authority.
    """
    if not isinstance(approved, dict) or approved.keys() != _APPROVED_FIELDS:
        raise ValueError("complete approved application binding required")
    if not isinstance(observed, dict) or observed.keys() != _OBSERVED_FIELDS:
        raise ValueError("independently observed target and issue membership required")
    for field in ("checkout_id", "manifest_sha256"):
        pin = approved[field]
        if not isinstance(pin, str) or not _SHA256.fullmatch(pin):
            raise ValueError("approved checkout and manifest SHA-256 pins required")
    origin = approved["origin"]
    if not isinstance(origin, str) or not _GITHUB_ORIGIN.fullmatch(origin):
        raise ValueError("approved credential-free GitHub origin required")

    target = observed["target"]
    validate_target(approved["target"])
    validate_target(target)
    if target != approved["target"]:
        raise ValueError("observed GitHub or Linear target differs from the approved binding")
    if observed["issue_membership"] != {key: target[key] for key in _MEMBERSHIP_FIELDS}:
        raise ValueError("observed issue membership differs from the approved Linear target")

    root = _application_root(checkout)
    if checkout_id(root) != approved["checkout_id"]:
        raise ValueError("application checkout differs from the approved checkout")
    env = _verify_checkout(root, origin)
    if expected_head is not None and _git_output(root, env, "rev-parse", "--verify", "HEAD") != expected_head:
        raise ValueError("application checkout head differs from the verified task head")
    if expected_branch is not None:
        branch_error = "application checkout must be on the verified task branch"
        branch_ref = _git_output(root, env, "symbolic-ref", "--quiet", "--no-recurse", "HEAD", failure=branch_error)
        if branch_ref != f"refs/heads/{expected_branch}":
            raise ValueError(branch_error)
    return _resolve_application(root, selection, approved["manifest_sha256"])
