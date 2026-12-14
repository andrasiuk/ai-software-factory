#!/usr/bin/env python3
"""Propose the next manual handoff from a fresh attested snapshot; never dispatch."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from delivery import DEVELOPERS, advance
from gates import (
    TASK_REFERENCE_FIELDS,
    DuplicateEvidenceField,
    assess,
    independent_worker,
    print_result,
    read_evidence_json,
    worker_identity,
)
from handoff_target import inspect_application, resolve_verified_application
from merge_authorization import AUTHORIZE_MERGE, READY_TO_REQUEST_MERGE
from merge_reconciliation import RECONCILE_MERGE
from run_recovery import recover
from scope import validate_target
from select_role import RoleUnavailable, load_registry, resolve, verify_installed_pack

ROOT = Path(__file__).resolve().parents[1]
DEVELOPER_STATES = {'Ready for Development', 'In Progress', 'Changes Requested'}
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
    'Ready to Merge': READY_TO_REQUEST_MERGE,
    'Done': 'done',
}
NEXT_STEP = 'Refresh the verified facts, resolve the reported problem, then retry.'
INSPECT_STEP = 'Use the approved application binding and independently observed task facts to propose a handoff.'
ISSUE_KEY = re.compile(r'[A-Z][A-Z0-9_]*-[1-9][0-9]*')
REVISION = re.compile(r'[a-zA-Z0-9._:+-]{1,128}')
GIT_REF = re.compile(r'[a-zA-Z0-9_][a-zA-Z0-9_./-]*')


def _result(mode):
    return {'schema_version': 1, 'dispatch': False, 'remote_write': False,
            'target_mode': mode, 'action': 'refresh_or_resolve', 'role': None, 'authorized': False,
            'errors': [], 'next_step': NEXT_STEP}


def _role_fields(selected):
    if selected is None:
        return {'role': None, 'role_version': None, 'prompt': None, 'skill': None, 'shared_contract': None}
    contract, prompt, skill = selected['instructions']
    checkpoint = selected['checkpoint']
    return {'role': selected['role_id'], 'role_version': selected['role_version'],
            'prompt': prompt, 'skill': skill, 'shared_contract': contract,
            'factory_version': checkpoint['factory_version'],
            'registry_sha256': checkpoint['registry_sha256'],
            'instruction_sha256': checkpoint['instruction_sha256']}


def _application_handoff(target, snapshot, source, role):
    binding = snapshot.get('application_binding')
    if not isinstance(binding, dict) or set(binding) != {'approved', 'observed'}:
        raise ValueError('private approved binding and live application observations required; use --inspect-role for local inspection')
    observed = binding['observed']
    if not isinstance(observed, dict) or set(observed) != {'target', 'issue_membership', 'task_reference'}:
        raise ValueError('observed application target, issue membership and task reference required')
    reference = observed['task_reference']
    if not isinstance(reference, dict) or set(reference) != set(TASK_REFERENCE_FIELDS):
        raise ValueError('independently observed application task reference required')
    for field in TASK_REFERENCE_FIELDS:
        if source[field] != reference[field]:
            raise ValueError(f'{field}: snapshot differs from the verified application task reference')
    issue = reference['issue_id']
    if not ISSUE_KEY.fullmatch(issue) or not re.fullmatch(
        rf'https://linear\.app/[a-zA-Z0-9_-]+/issue/{issue}(?:/[a-zA-Z0-9_-]+)?/?',
        reference['issue_url'],
    ) or not REVISION.fullmatch(reference['issue_revision']):
        raise ValueError('canonical Linear issue key, URL and revision required')

    validate_target(observed['target'])
    if not GIT_REF.fullmatch(observed['target']['base_ref']):
        raise ValueError('application base must be a Git reference')
    head = None
    if snapshot['state'] in ENGINEERING_GATES:
        context = snapshot.get('scope_context')
        if not isinstance(context, dict):
            raise ValueError('scope_context: verified operator context required')
        scope_target = context.get('verified_target')
        validate_target(scope_target)
        if scope_target != observed['target']:
            raise ValueError('scope_context.verified_target differs from the observed application target')
        if context.get('task_reference') != reference:
            raise ValueError('scope_context.task_reference differs from the verified application task reference')
        head = context.get('head_sha')
        if not isinstance(head, str) or not re.fullmatch(r'[0-9a-f]{40}', head) or head != source['head_sha']:
            raise ValueError('verified head differs from current checkout')

    facts = {key: observed[key] for key in ('target', 'issue_membership')}
    branch = None
    if snapshot['state'] in DEVELOPER_STATES:
        branch = source['branch']
        if not isinstance(branch, str) or not branch:
            raise ValueError('task branch required')
    external_pm = False
    try:
        selected = resolve_verified_application(target, role, approved=binding['approved'], observed=facts,
                                                expected_head=head, expected_branch=branch)
    except RoleUnavailable:
        if role != 'project-manager':
            raise ValueError('role is unavailable in the application pack; resolve with the project coordinator') from None
        # A missing PM can lead to the project's external coordinator after the pack and target were verified.
        selected = None
        external_pm = True
    origin = binding['approved']['origin']
    repository = re.split(r'github\.com[/:]', origin, maxsplit=1)[1].removesuffix('.git')
    if reference['repository'].casefold() != repository.casefold():
        raise ValueError('repository: verified application task reference differs from the approved Git origin')
    source.update(reference, target=observed['target'])
    if head is None:
        source.update(branch=None, head_sha=None)
    return selected, external_pm


def propose(snapshot, now=None, registry=None, *, target=None):
    """Return a non-authorizing proposal. Snapshot truth needs live verification."""
    result = _result('factory' if target is None else 'application')
    errors = result['errors']
    if not isinstance(snapshot, dict):
        errors.append('snapshot must be an object')
        return result
    if target is None and snapshot.get('application_binding') is not None:
        errors.append('application binding requires --target with the approved application checkout')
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
    if state in DEVELOPER_STATES:
        role = snapshot.get('implementation_role')
        if not isinstance(role, str) or role not in DEVELOPERS:
            errors.append('explicit supported implementation_role required')
    if target is not None:
        if errors:
            return result
        try:
            selected, external_pm = _application_handoff(target, snapshot, source, role)
        except ValueError as error:
            errors.append(str(error))
            return result
    if state in ENGINEERING_GATES:
        context = snapshot.get('scope_context')
        assessment = assess(record, ENGINEERING_GATES[state], context)
        errors.extend(assessment['errors'])
        result.update({key: value for key, value in assessment.items()
                       if key not in ('errors', READY_TO_REQUEST_MERGE)})
        if target is not None and 'qa' in result:
            for criterion in result['qa']['criteria']:
                criterion.pop('reason', None)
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
        elif target is not None and not GIT_REF.fullmatch(branch):
            errors.append('application task branch must be a safe Git reference')
        head = snapshot.get('head_sha')
        if not isinstance(head, str) or not re.fullmatch(r'[0-9a-f]{40}', head):
            errors.append('exact checkout head required')
        elif isinstance(context, dict) and head != context.get('head_sha'):
            errors.append('verified head differs from current checkout')
    if state in {'Code Review', 'QA Testing'} and isinstance(record, dict):
        if not independent_worker(snapshot.get('worker'), snapshot.get('session'), record,
                                  after_review=state == 'QA Testing'):
            errors.append('independent worker and session required for review or QA')
    if errors:
        return result
    next_step = 'Read canonical context and re-read live state, claim and head before any authorized handoff.'
    if target is None:
        try:
            if not registry and role:
                result.update(_role_fields(resolve(ROOT, role, factory_only=True)))
            else:
                registry = registry or load_registry(ROOT, factory_only=True)[0]
                selected = next((r for r in registry['roles'] if r['id'] == role and r.get('enabled')), None)
                if role and selected is None:
                    raise RoleUnavailable()
                result.update(role=role, role_version=selected['version'] if selected else None,
                              prompt=selected['prompt'] if selected else None,
                              skill=selected['skill'] if selected else None,
                              shared_contract=registry['shared_contract'])
        except (OSError, ValueError, UnicodeError, RecursionError):
            errors.append('Factory role or registry unavailable; verify the central instructions')
            return result
    else:
        result.update(_role_fields(selected))
        if external_pm:
            action = 'contact_external_coordinator'
            next_step = 'Contact the external coordinator approved for this application.'
    result.update(action=action, source=source, next_step=next_step)
    if state == 'Ready to Merge':
        result[READY_TO_REQUEST_MERGE] = True
    return result


def authorize(snapshot, approval, *, now=None, target=None):
    """Prepare an offline operation plan only after a normal merge-ready proposal."""
    now = datetime.now(timezone.utc) if now is None else now
    result = propose(snapshot, now=now, target=target)
    if result['errors']:
        return result
    if result.get(READY_TO_REQUEST_MERGE) is not True:
        result['errors'].append('a current Ready to Merge proposal is required')
    else:
        assessment = assess(snapshot['evidence'], AUTHORIZE_MERGE, snapshot['scope_context'],
                            merge_approval=approval, now=now)
        result['errors'].extend(assessment['errors'])
        if assessment['authorized']:
            result.update(action='prepare_merge_operation', authorized=True, merge_plan=assessment['merge_plan'],
                          next_step='Return the plan to the operator for a final base and head read-back.')
            return result
    result.update(action='refresh_or_resolve', next_step=NEXT_STEP)
    return result


def reconcile(snapshot, observations, *, now=None):
    """Plan a post-merge reconciliation without an available task checkout."""
    result = _result('post_merge')
    if not isinstance(snapshot, dict):
        result['errors'].append('retained coordinator snapshot must be an object')
    else:
        assessment = assess(snapshot.get('evidence'), RECONCILE_MERGE, snapshot.get('scope_context'),
                            reconciliation=observations, now=now)
        result.update(assessment)
    result.setdefault('reconciliation_status', 'discrepancy')
    if result['action'] == 'propose_linear_update':
        result['next_step'] = 'Re-read the verified Linear issue, apply the remaining update, and read it back.'
    elif result['action'] == 'no_op':
        result['next_step'] = 'Keep the verified merge receipt and existing Done state.'
    return result


def inspect(target, role):
    """Report local pack information without creating an operative proposal."""
    result = _result('application')
    result.update(action='inspect_application', next_step=INSPECT_STEP)
    try:
        result.update(_role_fields(inspect_application(target, role)))
    except RoleUnavailable:
        result['errors'].append('role is unavailable in the application pack; contact the project coordinator')
    except ValueError as error:
        result['errors'].append(str(error))
    return result


def _delivery_role(role, run, observations, target):
    """Reuse the normal coordinator's checked role pins for a delivery packet."""
    if target is None:
        if run["pack"]["profile"] != "factory" or observations.get("application_binding") is not None:
            raise ValueError("use the bound application checkout")
        selected = resolve(ROOT, role, factory_only=True)
        if selected["checkpoint"]["registry_sha256"] != run["pack"]["sha256"]:
            raise ValueError("Factory registry differs from the verified delivery pin")
        return _role_fields(selected)
    binding = observations.get("application_binding")
    if run["pack"]["profile"] == "factory" or not isinstance(binding, dict):
        raise ValueError("approved application delivery binding required")
    approved = binding.get("approved")
    if not isinstance(approved, dict) or approved.get("manifest_sha256") != run["pack"]["sha256"]:
        raise ValueError("application manifest differs from the verified delivery pin")
    task = observations["task"]
    reference = {"repository": run["repository"], "issue_id": task["issue_key"],
                 "issue_url": task["issue_url"], "issue_revision": task["issue_revision"]}
    snapshot = {"state": task["phase"], "application_binding": binding,
                "scope_context": {"verified_target": run["target"], "task_reference": reference,
                                  "head_sha": run["head_sha"]}}
    source = {**reference, "branch": run["branch"], "head_sha": run["head_sha"]}
    selected, _ = _application_handoff(target, snapshot, source, role)
    if verify_installed_pack(target)["role_profile"] != run["pack"]["profile"]:
        raise ValueError("application role profile differs from the verified delivery pin")
    return _role_fields(selected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', nargs='?', type=Path, help='Private operator snapshot JSON')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--factory', action='store_true', help='Use the central Factory registry (default)')
    mode.add_argument('--target', type=Path, help='Resolve only the app pack at this checkout root')
    mode.add_argument('--reconcile-merge', type=Path, help='Private retained and post-merge observations')
    mode.add_argument('--recover-run', type=Path, help='Private fresh observations for Run v1 recovery')
    parser.add_argument('--delivery-step', type=Path, help='Private fresh observations for one bounded delivery step')
    parser.add_argument('--delivery-authority', type=Path, help='Private current PM execution authority for that step')
    parser.add_argument('--delivery-mode', choices=('status', 'execute', 'stop'), help='Delivery defaults to status')
    parser.add_argument('--recovery-mode', choices=('status', 'resume'), help='Run recovery defaults to status')
    parser.add_argument('--inspect-role', help='Inspect an app role locally without a snapshot or a handoff')
    parser.add_argument('--authorize-merge', action='store_true', help='Validate a separate owner merge receipt')
    parser.add_argument('--merge-approval', type=Path, help='Private owner receipt for --authorize-merge')
    parser.add_argument('--format', choices=('json', 'text'), default='json')
    args = parser.parse_args()
    if args.authorize_merge != (args.merge_approval is not None):
        parser.error('--authorize-merge and --merge-approval must be provided together')
    if args.authorize_merge and (args.snapshot is None or args.inspect_role is not None):
        parser.error('--authorize-merge requires a proposal snapshot')
    if args.reconcile_merge is not None and (args.snapshot is None or args.inspect_role is not None
                                             or args.authorize_merge):
        parser.error('--reconcile-merge requires a retained snapshot and only reconciliation observations')
    if args.recover_run is not None and (args.snapshot is None or args.inspect_role is not None
                                         or args.authorize_merge):
        parser.error('--recover-run requires a Run v1 checkpoint and only recovery observations')
    if args.delivery_step is not None:
        if (args.snapshot is None or args.inspect_role is not None or args.authorize_merge
                or args.recover_run is not None or args.reconcile_merge is not None):
            parser.error('--delivery-step requires a delivery checkpoint and only delivery observations')
    elif args.delivery_mode is not None or args.delivery_authority is not None:
        parser.error('--delivery-mode and --delivery-authority require --delivery-step')
    if args.recovery_mode is not None and args.recover_run is None:
        parser.error('--recovery-mode requires --recover-run')
    mode_name = 'factory' if args.target is None else 'application'
    if args.recover_run is not None:
        mode_name = 'run_recovery'
    if args.delivery_step is not None:
        mode_name = 'bounded_delivery'
    if args.reconcile_merge is not None:
        mode_name = 'post_merge'
    try:
        if args.target is not None and args.inspect_role is not None and args.snapshot is None:
            result = inspect(args.target, args.inspect_role)
        elif args.snapshot is not None and args.inspect_role is None:
            snapshot = read_evidence_json(args.snapshot, strict=args.delivery_step is not None)
            if args.delivery_step is not None:
                try:
                    observations = read_evidence_json(args.delivery_step, strict=True)
                except (OSError, ValueError, RecursionError):
                    observations = None
                try:
                    grant = (read_evidence_json(args.delivery_authority, strict=True)
                             if args.delivery_authority is not None else None)
                except (OSError, ValueError, RecursionError):
                    grant = None

                def resolve_delivery_role(role, run, live):
                    return _delivery_role(role, run, live, args.target)

                result = advance(snapshot, observations, grant, role_resolver=resolve_delivery_role,
                                 mode=args.delivery_mode or 'status')
            elif args.reconcile_merge is not None:
                result = reconcile(snapshot, read_evidence_json(args.reconcile_merge))
            elif args.recover_run is not None:
                try:
                    observations = read_evidence_json(args.recover_run, strict=True)
                except (OSError, ValueError, RecursionError):
                    observations = None
                result = recover(snapshot, observations, mode=args.recovery_mode or 'status')
            elif args.authorize_merge:
                result = authorize(snapshot, read_evidence_json(args.merge_approval), target=args.target)
            else:
                result = propose(snapshot, target=args.target)
        else:
            result = _result(mode_name)
            result['errors'].append('provide a snapshot for a proposal or --target with --inspect-role for local inspection')
    except DuplicateEvidenceField as error:
        result = _result(mode_name)
        result['errors'].append(str(error))
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        result = _result(mode_name)
        result['errors'].append('Snapshot or registry unavailable; no handoff proposed')
    print_result(result, args.format)
    if args.format == 'text':
        for key in ('target_mode', 'prompt', 'skill', 'shared_contract', 'factory_version',
                    'registry_sha256', 'instruction_sha256', 'next_step', 'mode', 'status', 'reason',
                    'run_id', 'last_verified_at', 'observed_at', 'repository', 'target', 'linear_workspace_url', 'scope_hash',
                    'pack', 'active_claim', 'task', 'branch', 'base_sha', 'pr_number', 'head_sha', 'checks',
                    'operation_key', 'operation_outcome', 'operation_object', 'stopped', 'stop_at', 'fix_cycles_used',
                    'execution_mode', 'checkpoint', 'permit', 'receipt', 'recovery', 'evidence'):
            if result.get(key) is not None:
                print(f'{key}: {json.dumps(result[key])}')
    return int(bool(result['errors']))


if __name__ == '__main__':
    raise SystemExit(main())
