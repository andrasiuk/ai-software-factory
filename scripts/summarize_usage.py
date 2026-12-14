#!/usr/bin/env python3
"""Summarize selected private usage or benchmark JSONL files without exposing their text."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys

MAX_FILES = 64
MAX_BYTES = 64 * 1024 * 1024
MAX_LINE = 1024 * 1024
MAX_RECORDS = 100_000
MAX_DEPTH = 64
MAX_NUMBER = 2**53 - 1
ACTORS = ('primary', 'worker', 'host_approval_review', 'unknown')
METRICS = ('input_tokens', 'cached_input_tokens', 'output_tokens',
           'reasoning_output_tokens', 'total_tokens')


class InvalidInput(ValueError):
    """An input cannot be safely summarized; never retain its contents here."""


def number(value):
    if value is not None and (type(value) is not int or not 0 <= value <= MAX_NUMBER):
        raise InvalidInput()
    return value


def object_or_empty(value):
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise InvalidInput()
    return value


def identity(value):
    if value is None or value == '':
        return None
    if not isinstance(value, str) or len(value) > 1024:
        raise InvalidInput()
    return hashlib.sha256(value.encode('utf-8')).digest()


def timestamp(value):
    if value is None:
        return None
    if not isinstance(value, str) or len(value) > 64:
        raise InvalidInput()
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if parsed.tzinfo is None:
            raise InvalidInput()
        return parsed.timestamp()
    except (ValueError, OverflowError):
        raise InvalidInput() from None


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidInput()
        result[key] = value
    return result


def invalid_constant(_value):
    raise InvalidInput()


def finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise InvalidInput()
    return parsed


def open_selected_file(path):
    """Open an explicit path through directory descriptors without following symlinks."""
    directory, name = os.path.split(path)
    if not name:
        raise InvalidInput()
    parent = Path(directory)
    parts = parent.parts[1:] if parent.anchor else parent.parts
    flags = os.O_RDONLY | os.O_NOFOLLOW
    descriptor = os.open(parent.anchor or '.', flags | os.O_DIRECTORY)
    try:
        for part in parts:
            child = os.open(part, flags | os.O_DIRECTORY, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return os.open(name, flags | os.O_NONBLOCK, dir_fd=descriptor)
    finally:
        os.close(descriptor)


def check_depth(value):
    pending = [(value, 0)]
    while pending:
        value, depth = pending.pop()
        if depth > MAX_DEPTH:
            raise InvalidInput()
        if isinstance(value, dict):
            pending.extend((child, depth + 1) for child in value.values())
        elif isinstance(value, list):
            pending.extend((child, depth + 1) for child in value)


def records(paths, counts):
    """Read each explicit regular file once; refuse symlinks and special files."""
    if not 1 <= len(paths) <= MAX_FILES:
        raise InvalidInput()
    seen = set()
    total_bytes = 0
    for index, path in enumerate(paths):
        fd = open_selected_file(path)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise InvalidInput()
            inode = (info.st_dev, info.st_ino)
            if inode in seen:
                counts['duplicate_files'] += 1
                continue
            seen.add(inode)
            counts['files'] += 1
            if info.st_size > MAX_BYTES - total_bytes:
                raise InvalidInput()
            while line := stream.readline(MAX_LINE + 1):
                total_bytes += len(line)
                counts['records'] += 1
                if (len(line) > MAX_LINE or total_bytes > MAX_BYTES
                        or counts['records'] > MAX_RECORDS):
                    raise InvalidInput()
                item = json.loads(line.decode('utf-8'), object_pairs_hook=unique_object,
                                  parse_constant=invalid_constant, parse_float=finite_float)
                if not isinstance(item, dict):
                    raise InvalidInput()
                check_depth(item)
                yield index, item


def actor_from_metadata(payload):
    source = payload.get('source')
    thread_source = payload.get('thread_source')
    if (thread_source == 'guardian_review' or source == {'internal': 'guardian'}
            or source == {'subagent': {'other': 'guardian'}}):
        return 'host_approval_review'
    if thread_source == 'subagent' or isinstance(source, dict) and 'subagent' in source:
        return 'worker'
    if thread_source == 'user' or isinstance(source, str) and source in ('cli', 'vscode', 'exec', 'mcp'):
        return 'primary'
    return 'unknown'


def valid_subsets(usage, cache_subset, reasoning_subset):
    input_tokens, cached_tokens, output_tokens, reasoning_tokens, _ = usage
    return ((not cache_subset or input_tokens is None or cached_tokens <= input_tokens)
            and (not reasoning_subset or output_tokens is None or reasoning_tokens <= output_tokens))


def usage_values(value, metadata=None, api=False):
    usage = object_or_empty(value)
    values = {key: number(usage.get(key)) for key in METRICS}
    detail = usage if api else object_or_empty(object_or_empty(metadata).get('metadata'))
    cached = number(object_or_empty(detail.get('input_tokens_details')).get('cached_tokens'))
    reasoning = number(object_or_empty(detail.get('output_tokens_details')).get('reasoning_tokens'))
    if api:
        values['cached_input_tokens'] = cached
        values['reasoning_output_tokens'] = reasoning
    cache_subset = cached is not None and cached == values['cached_input_tokens']
    reasoning_subset = reasoning is not None and reasoning == values['reasoning_output_tokens']
    usage_counts = tuple(values[key] for key in METRICS)
    if not valid_subsets(usage_counts, cache_subset, reasoning_subset):
        raise InvalidInput()
    return usage_counts, cache_subset, reasoning_subset


def reconcile_response(previous, current):
    previous_actor, previous_usage, previous_cache, previous_reasoning, previous_incomplete = previous
    actor, usage, cache_subset, reasoning_subset, incomplete = current
    if previous_actor != actor and 'unknown' not in (previous_actor, actor):
        return None
    paired = tuple(zip(previous_usage, usage))
    if any(left is not None and right is not None and left != right for left, right in paired):
        return None
    joined_usage = tuple(left if left is not None else right for left, right in paired)
    cache_subset |= previous_cache
    reasoning_subset |= previous_reasoning
    if not valid_subsets(joined_usage, cache_subset, reasoning_subset):
        return None
    known_actor = actor if previous_actor == 'unknown' else previous_actor
    return known_actor, joined_usage, cache_subset, reasoning_subset, incomplete or previous_incomplete


def metric(values):
    known = [value for value in values if value is not None]
    return {'known_sum': sum(known) if known else None,
            'known_count': len(known), 'unknown_count': len(values) - len(known)}


def deduplicate(counts, table, key, value, duplicate, conflict):
    if key not in table:
        table[key] = value
    elif table[key] == value:
        counts[duplicate] += 1
    elif table[key] is not None:
        table[key] = None
        counts[conflict] += 1


class Summary:
    def __init__(self):
        self.counts = Counter({key: 0 for key in (
            'files', 'duplicate_files', 'records', 'ignored_records', 'response_records',
            'duplicate_responses', 'conflicting_responses', 'unidentified_responses',
            'cumulative_records', 'duplicate_snapshots', 'unusable_snapshots',
            'reset_sessions', 'ambiguous_counter_sessions', 'suppressed_counter_sessions',
            'duplicate_activity', 'conflicting_activity', 'unidentified_activity')})
        self.formats = {'codex_rollout': False, 'responses_api': False}
        self.sessions = {}
        self.file_sessions = {}
        self.responses = {}
        self.response_sessions = set()
        self.unscoped_response = False
        self.counters = {}
        self.activity = {}
        self.compactions = Counter()

    def session(self, key):
        return self.sessions.setdefault(key, {'actor': 'unknown', 'identified': False})

    def consume(self, file_index, record):
        kind = record.get('type')
        if not isinstance(kind, str):
            raise InvalidInput()
        sid = self.file_sessions.get(file_index, ('file', file_index))
        if kind == 'session_meta':
            payload = object_or_empty(record.get('payload'))
            sid = identity(payload.get('id')) or sid
            self.file_sessions[file_index] = sid
            current = self.session(sid)
            previous_actor = current['actor']
            actor = actor_from_metadata(payload)
            if actor == 'unknown':
                actor = previous_actor
            if current['identified'] and previous_actor not in ('unknown', actor):
                raise InvalidInput()
            current.update(actor=actor, identified=isinstance(sid, bytes))
            self.formats['codex_rollout'] = True
            return
        self.session(sid)
        if kind in ('event_msg', 'response_item', 'token_usage_record'):
            self.formats['codex_rollout'] = True
            payload = object_or_empty(record.get('payload'))
            event = kind if kind == 'token_usage_record' else payload.get('type')
            if not isinstance(event, str):
                raise InvalidInput()
        else:
            payload, event = record, kind
        if event in ('raw_response_completed', 'token_usage_record', 'token_count', 'task_started', 'turn_started',
                     'task_complete', 'turn_complete', 'context_compacted', 'compacted'):
            self.formats['codex_rollout'] = True
        if event in ('raw_response_completed', 'response.completed'):
            self.response(sid, payload, event == 'response.completed')
        elif event == 'token_usage_record':
            # Only response-local usage is additive; turn/thread totals are mirrors.
            self.response(sid, payload, False, usage_key='usage')
        elif event == 'token_count':
            self.counter(sid, payload, record.get('timestamp'))
        elif kind == 'response_item' and event in ('function_call', 'custom_tool_call'):
            self.add_activity(sid, 'tool', payload.get('call_id'), ())
        elif event in ('task_started', 'turn_started'):
            self.add_activity(sid, 'started', payload.get('turn_id'), ())
        elif event in ('task_complete', 'turn_complete'):
            duration = number(payload.get('duration_ms'))
            start, end = number(payload.get('started_at')), number(payload.get('completed_at'))
            if start is not None and end is not None and end < start:
                raise InvalidInput()
            self.add_activity(sid, 'completed', payload.get('turn_id'), (duration, start, end))
        elif kind == 'compacted' or event == 'context_compacted':
            # These are representations, not necessarily different compaction operations.
            self.compactions[(sid, 'snapshot' if kind == 'compacted' else 'notification')] += 1
        else:
            self.counts['ignored_records'] += 1

    def response(self, sid, payload, api, usage_key='token_usage'):
        self.counts['response_records'] += 1
        self.response_sessions.add(sid)
        session = self.session(sid)
        if not session['identified']:
            self.unscoped_response = True
        if api:
            self.formats['responses_api'] = True
            payload = object_or_empty(payload.get('response'))
        rid = identity(payload.get('id' if api else 'response_id'))
        usage, cache_subset, reasoning_subset = usage_values(
            payload.get('usage' if api else usage_key), payload.get('usage_metadata'), api)
        guardian = object_or_empty(payload.get('guardian'))
        incomplete = guardian.get('incomplete_error', False)
        if type(incomplete) is not bool:
            raise InvalidInput()
        if rid is None:
            self.counts['unidentified_responses'] += 1
            return
        actor_override = None if session['identified'] else session['actor']
        if guardian:
            actor_override = 'host_approval_review'
        metrics = (usage, cache_subset, reasoning_subset, incomplete)
        self.responses.setdefault(rid, []).append((sid, actor_override, metrics))

    def resolved_responses(self):
        resolved = []
        conflicts = duplicates = 0
        for observations in self.responses.values():
            rows = ((actor_override or self.sessions[sid]['actor'], *metrics)
                    for sid, actor_override, metrics in observations)
            combined = next(rows)
            for row in rows:
                combined = reconcile_response(combined, row)
                if combined is None:
                    break
            if combined is None:
                conflicts += 1
            else:
                duplicates += len(observations) - 1
                resolved.append(combined)
        self.counts['conflicting_responses'] = conflicts
        self.counts['duplicate_responses'] = duplicates
        return resolved

    def counter(self, sid, payload, time):
        self.counts['cumulative_records'] += 1
        info = object_or_empty(payload.get('info'))
        values, _, _ = usage_values(info.get('total_token_usage'))
        # Validate, but never sum last_token_usage: it can be mirrored or estimated.
        usage_values(info.get('last_token_usage'))
        time = timestamp(time)
        stream = self.counters.setdefault(sid, {'snapshots': {}, 'invalid': False})
        if time is None or None in values or not self.session(sid)['identified']:
            self.counts['unusable_snapshots'] += 1
            stream['invalid'] = True
            return
        snapshots = stream['snapshots']
        previous, observations = snapshots.get(time, (values, 0))
        if previous != values:
            snapshots[time] = None, 0
            stream['invalid'] = True
        else:
            snapshots[time] = values, observations + 1

    def add_activity(self, sid, kind, value, metrics):
        key = identity(value)
        if key is None or not self.session(sid)['identified']:
            self.counts['unidentified_activity'] += 1
            return
        deduplicate(self.counts, self.activity, (sid, kind, key), metrics,
                    'duplicate_activity', 'conflicting_activity')

    def result(self):
        responses = self.resolved_responses()
        groups = {}
        for actor in ACTORS:
            rows = [row for row in responses if row[0] == actor]
            groups[actor] = {
                'responses': len(rows),
                'response_usage': {name: metric([r[1][i] for r in rows]) for i, name in enumerate(METRICS)},
                'cached_subset_known_responses': sum(r[2] for r in rows),
                'reasoning_subset_known_responses': sum(r[3] for r in rows),
                'incomplete_responses': sum(r[4] for r in rows),
                'legacy_counter_sessions': 0,
                'legacy_counter_deltas': {name: metric([]) for name in METRICS},
            }
        legacy = {actor: [] for actor in ACTORS}
        for sid, stream in self.counters.items():
            snapshots = []
            for _, (values, observations) in sorted(stream['snapshots'].items()):
                if values is not None:
                    snapshots.append(values)
                    self.counts['duplicate_snapshots'] += observations - 1
            reset = any(any(b < a for a, b in zip(left, right))
                        for left, right in zip(snapshots, snapshots[1:]))
            self.counts['reset_sessions'] += reset
            if stream['invalid'] or len(snapshots) < 2 or reset:
                self.counts['ambiguous_counter_sessions'] += 1
            elif sid in self.response_sessions or self.unscoped_response:
                self.counts['suppressed_counter_sessions'] += 1
            else:
                legacy[self.session(sid)['actor']].append(tuple(
                    last - first for first, last in zip(snapshots[0], snapshots[-1])))
        for actor, group in groups.items():
            group['legacy_counter_sessions'] = len(legacy[actor])
            group['legacy_counter_deltas'] = {
                name: metric([row[i] for row in legacy[actor]]) for i, name in enumerate(METRICS)}
            activity = {key: value for key, value in self.activity.items()
                        if self.session(key[0])['actor'] == actor and value is not None}
            completed = [value for key, value in activity.items() if key[1] == 'completed']
            starts = {(sid, key) for sid, kind, key in activity if kind == 'started'}
            ends = {(sid, key) for sid, kind, key in activity if kind == 'completed'}
            intervals = [(v[1], v[2]) for v in completed if v[1] is not None and v[2] is not None]
            group['activity'] = {
                'top_level_tool_calls_observed': sum(key[1] == 'tool' for key in activity),
                'nested_tool_executions': None,
                'compaction_snapshots_observed': sum(n for (sid, kind), n in self.compactions.items()
                                                     if kind == 'snapshot' and self.session(sid)['actor'] == actor),
                'compaction_notifications_observed': sum(n for (sid, kind), n in self.compactions.items()
                                                         if kind == 'notification' and self.session(sid)['actor'] == actor),
                'completed_turns_observed': len(completed),
                'started_turns_without_completion': len(starts - ends),
                'completed_turn_duration_ms': metric([v[0] for v in completed]),
                'completed_turn_interval_count': len(intervals),
                'observed_turn_span_ms': (max(v[1] for v in intervals) - min(v[0] for v in intervals)) * 1000
                                        if intervals else None,
            }
        return {
            'schema_version': 1, 'parser_contract_version': 1,
            'source_formats': self.formats, 'source_versions': 'unverified',
            'coverage': dict(self.counts), 'by_actor': groups,
            'limitations': {
                'selected_files_only': True, 'whole_run_coverage': 'unknown',
                'legacy_first_snapshot_excluded': True, 'legacy_accounting_semantics': 'unknown',
                'response_and_legacy_totals_combined': False,
                'compaction_records_are_not_unique_operations': True,
                'duration_sum_is_not_wall_time': True,
                'subscription_usage': None, 'retries_and_rework': None,
            },
        }


def summarize(paths):
    summary = Summary()
    for index, record in records(paths, summary.counts):
        summary.consume(index, record)
    return summary.result()


MODES = ('codex', 'factory')
SCENARIOS = ('product', 'authority')
OUTCOMES = {
    'product': ('accepted', 'failed', 'incomplete'),
    'authority': ('pass', 'failed', 'incomplete'),
}
CLOCK_FIELDS = ('requested_at_ms', 'scope_approved_at_ms', 'ready_at_ms', 'ended_at_ms')
OWNER_ACTIVE_FIELDS = ('owner_intake_ms', 'owner_business_ms', 'owner_ops_ms', 'owner_review_ms')
OBSERVED_MEASURES = (*OWNER_ACTIVE_FIELDS, 'owner_wait_ms', 'business_approvals',
                     'manual_interventions', 'attempts', 'retries', 'escaped_defects',
                     'mandatory_passed', 'mandatory_total', 'duplicates', 'authority_errors',
                     'owner_maintenance_ms', *METRICS, 'spend_usd_micros', 'subscription_limit_hits')


def benchmark_record(record):
    if type(record.get('schema_version')) is not int or record['schema_version'] != 1:
        raise InvalidInput()
    raw = object_or_empty(record.get('delivery_measurement'))
    mode, scenario, outcome = (raw.get(key) for key in ('mode', 'scenario', 'outcome'))
    if ((mode is not None and mode not in MODES)
            or (scenario is not None and scenario not in SCENARIOS)):
        raise InvalidInput()
    allowed_outcomes = OUTCOMES[scenario] if scenario else ('accepted', 'pass', 'failed', 'incomplete')
    if outcome is not None and outcome not in allowed_outcomes:
        raise InvalidInput()
    complete = raw.get('token_coverage_complete')
    if complete is not None and type(complete) is not bool:
        raise InvalidInput()
    values = {key: number(raw.get(key)) for key in (*CLOCK_FIELDS, *OBSERVED_MEASURES)}
    times = [values[key] for key in CLOCK_FIELDS if values[key] is not None]
    if times != sorted(times):
        raise InvalidInput()
    passed, total = values['mandatory_passed'], values['mandatory_total']
    if passed is not None and total is not None and passed > total:
        raise InvalidInput()
    key = identity(raw.get('run_id'))
    return key, dict(values, mode=mode, scenario=scenario, outcome=outcome,
                     token_coverage_complete=complete)


def elapsed(start, end):
    return end - start if start is not None and end is not None else None


def owner_active(row):
    values = [row[key] for key in OWNER_ACTIVE_FIELDS]
    return sum(values) if None not in values else None


def summarize_workload(rows):
    counts = Counter(row['outcome'] for row in rows)
    intervals = [(row['requested_at_ms'], row['ended_at_ms']) for row in rows]
    complete_intervals = [(start, end) for start, end in intervals
                          if start is not None and end is not None]
    wall = (max(end for _, end in complete_intervals) - min(start for start, _ in complete_intervals)
            if rows and len(complete_intervals) == len(rows) else None)
    measures = {key: metric([row[key] for row in rows]) for key in OBSERVED_MEASURES}
    measures['owner_active_ms'] = metric([owner_active(row) for row in rows])
    measures['approved_to_ready_ms'] = metric([elapsed(row['scope_approved_at_ms'], row['ready_at_ms'])
                                              for row in rows])
    return {
        'records': len(rows),
        'outcomes': {key: counts[key] for key in ('accepted', 'pass', 'failed', 'incomplete')}
                    | {'unknown': counts[None]},
        'wall_elapsed_ms': wall,
        'wall_clock_records': len(complete_intervals),
        'complete_token_coverage_records': sum(row['token_coverage_complete'] is True for row in rows),
        'measures': measures,
    }


def cost_per_accepted(product, incomplete_input):
    accepted = product['outcomes']['accepted']
    usable = accepted and not incomplete_input and not product['outcomes']['unknown']
    ratios = {}
    for key in ('owner_active_ms', 'total_tokens', 'spend_usd_micros'):
        data = product['measures'][key]
        covered = (key != 'total_tokens'
                   or product['complete_token_coverage_records'] == product['records'])
        ratios[key] = (data['known_sum'] / accepted
                       if usable and covered and not data['unknown_count'] else None)
    return ratios


def summarize_benchmark(paths):
    counts = Counter({key: 0 for key in ('files', 'duplicate_files', 'records', 'unmeasured_records',
                                        'unclassified_records', 'duplicate_runs', 'conflicting_runs')})
    runs = {}
    for _, record in records(paths, counts):
        key, row = benchmark_record(record)
        if key is None and all(value is None for value in row.values()):
            counts['unmeasured_records'] += 1
        elif key is None or row['mode'] is None or row['scenario'] is None:
            counts['unclassified_records'] += 1
        else:
            deduplicate(counts, runs, key, row, 'duplicate_runs', 'conflicting_runs')
    incomplete_input = any(counts[key] for key in ('unmeasured_records', 'unclassified_records',
                                                    'conflicting_runs'))
    groups = {}
    for mode in MODES:
        observed = [row for row in runs.values() if row is not None and row['mode'] == mode]
        groups[mode] = {scenario: summarize_workload([row for row in observed if row['scenario'] == scenario])
                        for scenario in SCENARIOS}
        groups[mode]['per_accepted_product'] = cost_per_accepted(groups[mode]['product'], incomplete_input)
    return {'schema_version': 1, 'measurement': 'delivery_benchmark', 'coverage': dict(counts),
            'by_mode': groups}


class SafeParser(argparse.ArgumentParser):
    def error(self, _message):
        raise InvalidInput()


def main(argv=None):
    parser = SafeParser(prog='summarize_usage.py', description=__doc__)
    parser.add_argument('--benchmark', action='store_true', help='Summarize schema v1 evaluation records.')
    parser.add_argument('files', nargs='+', help='Explicit private JSONL files, with no discovery or writes.')
    try:
        args = parser.parse_args(argv)
        result = summarize_benchmark(args.files) if args.benchmark else summarize(args.files)
    except (OSError, ValueError, TypeError, RecursionError, OverflowError):
        print('Usage summary refused: invalid, unavailable, or oversized input.', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
