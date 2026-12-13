#!/usr/bin/env python3
"""Parse and compare offline Scope v1 records without granting authority."""

from datetime import datetime
import hashlib
import json
import re
import unicodedata
from uuid import UUID


SCOPE_SCHEMA_VERSION = 1
SCOPE_HASH_ALGORITHM = "sha256"
SCOPE_FENCE = "factory-scope-v1"

_SCOPE_FIELDS = {"objective", "in_scope", "out_of_scope", "criteria", "decisions"}
_CRITERION_FIELDS = {"id", "text", "required"}
_DIGEST_FIELDS = {"schema_version", "algorithm", "scope_hash"}
_LINEAR_IDS = ("linear_workspace_id", "linear_team_id", "linear_project_id", "issue_id")
_TARGET_FIELDS = {"repo_id", "base_ref", *_LINEAR_IDS}
_APPROVAL_FIELDS = {"target", "scope_digest", "approved_at", "evidence_ref", "revoked"}
_FENCE_LINE = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)$", re.MULTILINE)
_DECISION_PIN = re.compile(
    r"[^@\s]+@(?:v?[0-9]+(?:\.[0-9]+)*(?:[-+][A-Za-z0-9.+-]+)?|sha256:[0-9a-f]{64})"
)
_SHA256 = re.compile(r"[0-9a-f]{64}")
# Bound work on descriptions before splitting or decoding untrusted input.
_MAX_DESCRIPTION_CHARS = 262_144


class ScopeError(ValueError):
    """The supplied scope or approval record does not satisfy the contract."""


def _check_fields(value, fields, label):
    if not isinstance(value, dict) or value.keys() != fields:
        raise ScopeError(f"{label} must contain exactly the documented fields")


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ScopeError(f"{label} must be a nonblank string")
    if any("\ud800" <= char <= "\udfff" for char in value):
        raise ScopeError(f"{label} must contain valid Unicode characters")
    return value


def _lines(value):
    return value.replace("\r\n", "\n").replace("\r", "\n")


def _scope_text(value, label):
    return unicodedata.normalize("NFC", _lines(_text(value, label)))


def _scope_texts(value, label):
    if not isinstance(value, list):
        raise ScopeError(f"{label} must be an array of nonblank strings")
    return [_scope_text(item, label) for item in value]


def _normalize_scope(value):
    _check_fields(value, _SCOPE_FIELDS, "Scope v1")
    objective = _scope_text(value["objective"], "objective")
    in_scope = _scope_texts(value["in_scope"], "in_scope")
    if not in_scope:
        raise ScopeError("in_scope must be a nonempty array")
    out_of_scope = _scope_texts(value["out_of_scope"], "out_of_scope")
    decisions = _scope_texts(value["decisions"], "decisions")
    if any(not _DECISION_PIN.fullmatch(decision) for decision in decisions):
        raise ScopeError("decisions must use a version or SHA-256 pin")

    criteria = value["criteria"]
    if not isinstance(criteria, list) or not criteria:
        raise ScopeError("criteria must be a nonempty array")
    by_id = {}
    for item in criteria:
        _check_fields(item, _CRITERION_FIELDS, "Criterion")
        criterion_id = _scope_text(item["id"], "criterion id")
        text = _scope_text(item["text"], "criterion text")
        required = item["required"]
        if type(required) is not bool:
            raise ScopeError("criterion required must be a JSON boolean")
        if criterion_id in by_id:
            raise ScopeError("Duplicate criterion id after normalization")
        by_id[criterion_id] = {"id": criterion_id, "text": text, "required": required}
    if not any(item["required"] for item in by_id.values()):
        raise ScopeError("Scope v1 must have at least one required criterion")

    return {
        "objective": objective,
        "in_scope": in_scope,
        "out_of_scope": out_of_scope,
        "criteria": [by_id[criterion_id] for criterion_id in sorted(by_id)],
        "decisions": decisions,
    }


def _json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ScopeError("Duplicate JSON key in the scope block")
        result[key] = value
    return result


def _invalid_constant(_value):
    raise ScopeError("Non-JSON constant in the scope block")


def _scope_block(description):
    if not isinstance(description, str) or len(description) > _MAX_DESCRIPTION_CHARS:
        raise ScopeError("Description must be text of at most 262144 characters")
    description = _lines(description)
    delimiter = None
    body_start = None
    body = None
    for fence in _FENCE_LINE.finditer(description):
        marker, info = fence.groups()
        info = info.strip()
        if delimiter is not None:
            if info or marker[0] != delimiter[0] or len(marker) < len(delimiter):
                continue
            delimiter = None
            if body_start is not None:
                body = description[body_start:fence.start()]
                body_start = None
            continue

        # A backtick fence cannot have a backtick in its info string.
        if marker[0] == "`" and "`" in info:
            continue
        delimiter = marker
        if info.startswith("factory-scope-"):
            if info != SCOPE_FENCE:
                raise ScopeError("Unsupported scope fence version")
            if body is not None:
                raise ScopeError("Description contains more than one scope block")
            body_start = fence.end() + 1

    if body_start is not None:
        raise ScopeError("Scope v1 fence is not closed")
    if body is None:
        raise ScopeError("Description has no Scope v1 block")
    return body


def parse_scope(description):
    """Read the single top-level Scope v1 fence and normalize its JSON object."""
    body = _scope_block(description)
    try:
        decoded = json.loads(body, object_pairs_hook=_json_object, parse_constant=_invalid_constant)
    except ScopeError:
        raise
    except (ValueError, RecursionError):
        raise ScopeError("Invalid JSON in the scope block") from None
    return _normalize_scope(decoded)


def scope_digest(scope):
    """Return the versioned digest of the canonical five-field scope payload."""
    canonical = json.dumps(
        _normalize_scope(scope), sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return {
        "schema_version": SCOPE_SCHEMA_VERSION,
        "algorithm": SCOPE_HASH_ALGORITHM,
        "scope_hash": hashlib.sha256(canonical).hexdigest(),
    }


def compare_scopes(previous, current):
    """Summarize material normalized changes without including criterion text."""
    previous = _normalize_scope(previous)
    current = _normalize_scope(current)
    before = {item["id"]: item for item in previous["criteria"]}
    after = {item["id"]: item for item in current["criteria"]}
    return {
        "added_criterion_ids": sorted(after.keys() - before.keys()),
        "removed_criterion_ids": sorted(before.keys() - after.keys()),
        "modified_criterion_ids": sorted(
            criterion_id for criterion_id in before.keys() & after.keys()
            if before[criterion_id] != after[criterion_id]
        ),
        "changed_fields": sorted(
            key for key in previous if key != "criteria" and previous[key] != current[key]
        ),
    }


def _validate_digest(digest):
    _check_fields(digest, _DIGEST_FIELDS, "Scope digest")
    if type(digest["schema_version"]) is not int or digest["schema_version"] != SCOPE_SCHEMA_VERSION:
        raise ScopeError("Unsupported scope schema version")
    if digest["algorithm"] != SCOPE_HASH_ALGORITHM:
        raise ScopeError("Unsupported scope hash algorithm")
    if not isinstance(digest["scope_hash"], str) or not _SHA256.fullmatch(digest["scope_hash"]):
        raise ScopeError("Scope hash must be a lowercase SHA-256 digest")


def _validate_target(target):
    _check_fields(target, _TARGET_FIELDS, "Scope target")
    if type(target["repo_id"]) is not int or target["repo_id"] <= 0:
        raise ScopeError("Scope target requires a positive GitHub repository ID")
    for field in _LINEAR_IDS:
        value = _text(target[field], field)
        try:
            canonical = str(UUID(value))
        except ValueError:
            raise ScopeError(f"{field} must be a canonical Linear UUID") from None
        if canonical != value:
            raise ScopeError(f"{field} must be a canonical Linear UUID")
    base_ref = _text(target["base_ref"], "base_ref")
    if any(char.isspace() or not char.isprintable() for char in base_ref):
        raise ScopeError("base_ref must be a printable reference without whitespace")


def validate_scope_approval(scope, actual_target, trusted_approval):
    """Check binding of separately verified operator evidence to scope and target.

    The operator verifies provenance before supplying evidence. This helper
    neither authenticates the owner nor authorizes external operations.
    """
    digest = scope_digest(scope)
    _validate_target(actual_target)
    _check_fields(trusted_approval, _APPROVAL_FIELDS, "Scope approval")
    _validate_target(trusted_approval["target"])
    _validate_digest(trusted_approval["scope_digest"])
    _text(trusted_approval["evidence_ref"], "evidence_ref")
    approved_at = _text(trusted_approval["approved_at"], "approved_at")
    try:
        timestamp = datetime.fromisoformat(approved_at)
    except ValueError:
        raise ScopeError("approved_at must be a timezone-aware ISO 8601 timestamp") from None
    if timestamp.utcoffset() is None:
        raise ScopeError("approved_at must be a timezone-aware ISO 8601 timestamp")
    if type(trusted_approval["revoked"]) is not bool:
        raise ScopeError("Scope approval revoked must be a JSON boolean")
    if trusted_approval["revoked"]:
        raise ScopeError("Scope approval was revoked")
    if trusted_approval["target"] != actual_target:
        raise ScopeError("Scope approval target differs from the verified task target")
    if trusted_approval["scope_digest"] != digest:
        raise ScopeError("Scope approval digest differs from the current scope")
