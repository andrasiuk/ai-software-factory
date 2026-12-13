#!/usr/bin/env python3
"""Propose the next manual handoff from a fresh attested snapshot; never dispatch."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from gates import (
    TASK_REFERENCE_FIELDS,
    DuplicateEvidenceField,
    assess,
    independent_worker,
    print_result,
    read_evidence_json,
    worker_identity,
)

ROOT = Path(__file__).resolve().parents[1]
DEVELOPERS = {'backend-developer', 'frontend-developer', 'fullstack-developer', 'devops-engineer'}
ROUTES = {
    'Backlog': ('business-analyst', 'clarify_scope'),
    'Analysis': ('business-analyst', 'prepare_requirements'),
    'Requirements Review': (None, 'owner_requirements_review'),
    'Ready for Development': (None, 'prepare_implementation_handoff'),
    'In Progress': (None, 'resume_implementation'),
    'Changes Requested': (None, 'address_findings'),
    'Code Review': ('code-reviewer', 'independent_review'),
    'QA Testing': ('qa-engineer', 'independent_acceptance'),
    'Ready to Merge': (None, 'owner_merge_decision'),
    'Done': (None, 'verify_completion'),
    'Blocked': ('project-manager', 'resolve_blocker'),
    'Cancelled': (None, 'no_work'),
}


ENGINEERING_GATES = {
    'Ready for Development': 'ready',
    'In Progress': 'ready',
    'Changes Requested': 'ready',
    'Code Review': 'review',
    'QA Testing': 'qa',
    'Ready to Merge': 'merge',
    'Done': 'done',
}


def propose(snapshot, now=None, registry=None):
    """Return a non-authorizing proposal. Snapshot truth needs live verification."""
    result = {'schema_version': 1, 'dispatch': False, 'remote_write': False,
              'action': 'refresh_or_resolve', 'role': None, 'errors': []}
    errors = result['errors']
    if not isinstance(snapshot, dict):
        errors.append('snapshot must be an object')
        return result
    now = now or datetime.now(timezone.utc)
    try:
        observed = datetime.fromisoformat(snapshot['observed_at'].replace('Z', '+00:00'))
        if observed.tzinfo is None or not 0 <= (now - observed).total_seconds() <= 300:
            errors.append('live observation must be timezone-aware and no older than five minutes')
    except (KeyError, TypeError, ValueError, AttributeError):
        errors.append('valid observed_at required')
    for key in ('issue_id', 'issue_url', 'issue_revision', 'repository', 'worker'):
        if not isinstance(snapshot.get(key), str) or not snapshot[key].strip():
            errors.append(f'{key}: nonempty value required')
    state = snapshot.get('state')
    if not isinstance(state, str) or state not in ROUTES:
        errors.append('known Linear state required')
        return result
    claim = snapshot.get('active_claim')
    if 'active_claim' not in snapshot or (claim is not None and (not isinstance(claim, str) or not claim.strip())):
        errors.append('active_claim: explicit null or worker identity required')
    elif claim is not None and worker_identity(claim) != worker_identity(snapshot.get('worker')):
        errors.append('another worker has an active claim')
    if snapshot.get('dependencies_clear') is not True and state not in {'Backlog', 'Analysis', 'Blocked', 'Cancelled'}:
        errors.append('dependencies must be verified clear before progression')
    role, action = ROUTES[state]
    record = snapshot.get('evidence')
    source = {key: snapshot.get(key) for key in (*TASK_REFERENCE_FIELDS, 'observed_at', 'branch', 'head_sha')}
    if state in ENGINEERING_GATES:
        context = snapshot.get('scope_context')
        assessment = assess(record, ENGINEERING_GATES[state], context)
        errors.extend(assessment['errors'])
        result.update({key: value for key, value in assessment.items() if key != 'errors'})
        task_reference = context.get('task_reference') if isinstance(context, dict) else None
        if isinstance(task_reference, dict):
            for field in TASK_REFERENCE_FIELDS:
                if source[field] != task_reference.get(field):
                    errors.append(f'{field}: snapshot differs from the verified task reference')
            source.update({field: task_reference.get(field) for field in TASK_REFERENCE_FIELDS})
            source['target'] = context.get('verified_target')
        branch = snapshot.get('branch')
        if not isinstance(branch, str) or not branch.strip() or branch in {'main', 'master'}:
            errors.append('task branch required')
        head = snapshot.get('head_sha')
        if not isinstance(head, str) or not re.fullmatch(r'[0-9a-f]{40}', head):
            errors.append('exact checkout head required')
        elif isinstance(context, dict) and head != context.get('head_sha'):
            errors.append('verified head differs from current checkout')
    if state in {'Ready for Development', 'In Progress', 'Changes Requested'}:
        role = snapshot.get('implementation_role')
        if not isinstance(role, str) or role not in DEVELOPERS:
            errors.append('explicit supported implementation_role required')
    if state in {'Code Review', 'QA Testing'} and isinstance(record, dict):
        if not independent_worker(snapshot.get('worker'), snapshot.get('session'), record,
                                  after_review=state == 'QA Testing'):
            errors.append('independent worker and session required for review or QA')
    if errors:
        return result
    registry = registry or json.loads((ROOT / 'agents/registry.yaml').read_text())
    selected = next((r for r in registry['roles'] if r['id'] == role and r.get('enabled')), None)
    if role and selected is None:
        errors.append('selected role is unavailable')
        return result
    result.update(action=action, role=role, role_version=selected['version'] if selected else None,
                  prompt=selected['prompt'] if selected else None,
                  skill=selected['skill'] if selected else None,
                  shared_contract=registry['shared_contract'],
                  source=source,
                  next_step='Read canonical context, re-read live state/claim/head, then perform only the authorized handoff. This proposal grants no permission.')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('--format', choices=('json', 'text'), default='json')
    args = parser.parse_args()
    try:
        result = propose(read_evidence_json(args.snapshot))
    except DuplicateEvidenceField as error:
        result = {'dispatch': False, 'remote_write': False, 'errors': [str(error)]}
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        result = {'dispatch': False, 'remote_write': False, 'errors': ['Snapshot or registry unavailable; no handoff proposed']}
    print_result(result, args.format)
    return int(bool(result['errors']))


if __name__ == '__main__':
    raise SystemExit(main())
