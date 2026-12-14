"""Synthetic telemetry only; no model, network, account or real log access."""
import copy
from itertools import permutations
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import summarize_usage as usage

ROOT = Path(__file__).resolve().parents[1]


def meta(sid='session-a', source='cli'):
    return {'type': 'session_meta', 'payload': {'id': sid, 'source': source}}


def event(kind, **fields):
    return {'type': 'event_msg', 'payload': {'type': kind, **fields}}


def tokens(i=100, c=40, o=20, r=5, t=120):
    return dict(zip(usage.METRICS, (i, c, o, r, t)))


def response(rid='response-a', values=None, semantics=True, **extra):
    values = tokens() if values is None else values
    result = event('raw_response_completed', response_id=rid, token_usage=values, **extra)
    if semantics:
        result['payload']['usage_metadata'] = {'metadata': {
            'input_tokens_details': {'cached_tokens': values.get('cached_input_tokens')},
            'output_tokens_details': {'reasoning_tokens': values.get('reasoning_output_tokens')},
        }}
    return result


def counter(second, values=None):
    return {'type': 'event_msg', 'timestamp': f'2026-12-10T00:00:{second:02d}Z',
            'payload': {'type': 'token_count', 'info': {
                'total_token_usage': tokens() if values is None else values,
                'last_token_usage': tokens(999, 99, 99, 9, 1098)}}}


def native_response(rid='response-a', values=None):
    return {'type': 'token_usage_record', 'payload': {
        'thread_id': 'session-a', 'turn_id': 'turn-a', 'session_id': 'session-a',
        'root_turn_id': 'turn-a', 'response_id': rid, 'model': 'synthetic-model',
        'usage': tokens() if values is None else values,
        'turn_token_usage': tokens(900, 400, 200, 50, 1100),
        'thread_token_usage': tokens(9000, 4000, 2000, 500, 11000)}}


class UsageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.index = 0

    def file(self, rows):
        self.index += 1
        path = self.directory / f'synthetic-{self.index}.jsonl'
        path.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        return path

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / 'scripts/summarize_usage.py'),
                               *map(str, args)], capture_output=True, text=True, cwd=self.directory)

    def test_exact_multifile_response_totals_attribution_and_durations(self):
        primary = self.file([
            meta(), response(),
            event('task_started', turn_id='turn-a'),
            {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'call-a',
                                                 'arguments': 'nested calls are opaque'}},
            event('task_complete', turn_id='turn-a', duration_ms=1500, started_at=10, completed_at=12),
            event('task_started', turn_id='interrupted'),
            {'type': 'compacted', 'payload': {'message': 'never emit this'}},
            event('context_compacted'),
            response('approval', tokens(10, 0, 3, 1, 13), guardian={
                'parent_turn_id': 'turn-a', 'model': 'private-model', 'incomplete_error': True}),
            counter(1), counter(2, tokens(150, 50, 30, 7, 180)),
        ])
        worker = self.file([meta('session-b', {'subagent': {'thread_spawn': {'parent_thread_id': 'a'}}}),
                            response('response-b', tokens(40, 0, 10, 0, 50)),
                            event('task_complete', turn_id='b', duration_ms=800, started_at=11, completed_at=12)])
        unknown = self.file([response('response-c', tokens(7, 0, 2, 0, 9), semantics=False)])
        result = usage.summarize([primary, worker, unknown])
        p = result['by_actor']['primary']
        self.assertEqual(p['response_usage']['total_tokens'], {'known_sum': 120, 'known_count': 1, 'unknown_count': 0})
        self.assertEqual(p['response_usage']['cached_input_tokens']['known_sum'], 40)
        self.assertEqual(p['response_usage']['output_tokens']['known_sum'], 20)
        self.assertEqual(p['response_usage']['reasoning_output_tokens']['known_sum'], 5)
        self.assertEqual(result['by_actor']['worker']['response_usage']['total_tokens']['known_sum'], 50)
        self.assertEqual(result['by_actor']['host_approval_review']['response_usage']['total_tokens']['known_sum'], 13)
        self.assertEqual(result['by_actor']['host_approval_review']['incomplete_responses'], 1)
        self.assertEqual(result['by_actor']['unknown']['responses'], 1)
        self.assertEqual(p['activity']['top_level_tool_calls_observed'], 1)
        self.assertIsNone(p['activity']['nested_tool_executions'])
        self.assertEqual(p['activity']['started_turns_without_completion'], 1)
        self.assertEqual(p['activity']['completed_turn_duration_ms']['known_sum'], 1500)
        self.assertEqual(p['activity']['observed_turn_span_ms'], 2000)
        self.assertEqual(p['activity']['compaction_snapshots_observed'], 1)
        self.assertEqual(p['activity']['compaction_notifications_observed'], 1)
        self.assertEqual(result['coverage']['suppressed_counter_sessions'], 1)
        self.assertEqual(result, usage.summarize([primary, worker, unknown]))
        self.assertEqual(result, json.loads(self.run_cli(primary, worker, unknown).stdout))

    def test_duplicate_files_response_mirrors_and_conflicts(self):
        rows = [meta(), response(), response(), event('task_complete', turn_id='a', duration_ms=0)]
        a = self.file(rows)
        b = self.file(rows)
        result = usage.summarize([a, a, b])
        self.assertEqual(result['coverage']['duplicate_files'], 1)
        self.assertEqual(result['coverage']['duplicate_responses'], 3)
        self.assertEqual(result['coverage']['duplicate_activity'], 1)
        self.assertEqual(result['by_actor']['primary']['responses'], 1)
        conflict = self.file([meta(), response(values=tokens(9, 0, 1, 0, 10)),
                              event('task_complete', turn_id='a', duration_ms=4)])
        result = usage.summarize([a, conflict])
        self.assertEqual(result['coverage']['conflicting_responses'], 1)
        self.assertEqual(result['coverage']['conflicting_activity'], 1)
        self.assertIsNone(result['by_actor']['primary']['response_usage']['total_tokens']['known_sum'])

    def test_partial_response_mirrors_keep_known_actor_and_usage_in_either_order(self):
        worker_source = {'subagent': {'thread_spawn': {}}}
        worker = self.file([meta('worker', worker_source), response()])
        short_usage = {'input_tokens': 100, 'output_tokens': 20, 'total_tokens': 120}
        mirrors = (
            self.file([native_response(values=short_usage)]),
            self.file([meta('worker', None), native_response(values=short_usage)]),
            self.file([meta('worker', worker_source), native_response(values=short_usage)]),
        )
        for mirror in mirrors:
            with self.subTest(mirror=mirror.name):
                result = usage.summarize([worker, mirror])
                self.assertEqual(result, usage.summarize([mirror, worker]))
                self.assertEqual(result['coverage']['duplicate_responses'], 1)
                self.assertEqual(result['coverage']['conflicting_responses'], 0)
                group = result['by_actor']['worker']
                self.assertEqual(group['responses'], 1)
                for key, value in tokens().items():
                    self.assertEqual(group['response_usage'][key]['known_sum'], value)
                self.assertEqual(group['cached_subset_known_responses'], 1)
                self.assertEqual(group['reasoning_subset_known_responses'], 1)

    def test_session_fragments_resolve_all_responses_from_confirmed_metadata(self):
        unknown = self.file([meta('shared', None), response('first')])
        known = self.file([meta('shared', {'subagent': {'thread_spawn': {}}}),
                           response('second', tokens(8, 0, 2, 0, 10))])
        result = usage.summarize([unknown, known])
        self.assertEqual(result, usage.summarize([known, unknown]))
        self.assertEqual(result['by_actor']['worker']['response_usage']['total_tokens']['known_sum'], 130)
        self.assertEqual(result['by_actor']['unknown']['responses'], 0)

        guardian = self.file([meta('shared', None), response('approval', tokens(4, 0, 1, 0, 5),
                                                            guardian={'incomplete_error': True})])
        for paths in permutations((unknown, known, guardian)):
            with self.subTest(paths=[path.name for path in paths]):
                groups = usage.summarize(paths)['by_actor']
                approval = groups['host_approval_review']
                self.assertEqual(groups['worker']['response_usage']['total_tokens']['known_sum'], 130)
                self.assertEqual(approval['response_usage']['total_tokens']['known_sum'], 5)
                self.assertEqual(approval['incomplete_responses'], 1)
                self.assertEqual(groups['unknown']['responses'], 0)

    def test_later_session_metadata_exposes_cross_session_mirror_conflicts(self):
        unknown = self.file([meta('shared', None), response()])
        primary_mirror = self.file([meta('primary'), native_response()])
        worker_confirmation = self.file([meta('shared', {'subagent': {'thread_spawn': {}}})])
        expected = usage.summarize([worker_confirmation, unknown, primary_mirror])
        for paths in permutations((unknown, primary_mirror, worker_confirmation)):
            with self.subTest(paths=[path.name for path in paths]):
                self.assertEqual(expected, usage.summarize(paths))
        self.assertEqual(expected['coverage']['conflicting_responses'], 1)
        self.assertEqual(expected['coverage']['duplicate_responses'], 0)
        for group in expected['by_actor'].values():
            self.assertEqual(group['responses'], 0)

        contradictory_metadata = self.file([meta('shared', 'cli')])
        for paths in ([worker_confirmation, contradictory_metadata], [contradictory_metadata, worker_confirmation]):
            result = self.run_cli(*paths)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertNotIn('shared', result.stderr)

    def test_conflicting_known_actors_and_usage_exclude_every_mirror(self):
        worker_source = {'subagent': {'thread_spawn': {}}}
        primary = self.file([meta('primary'), response()])
        mirror = self.file([native_response(values={'total_tokens': 120})])
        conflicts = (
            self.file([meta('worker', worker_source), native_response()]),
            self.file([meta('primary'), native_response(values={**tokens(), 'cached_input_tokens': 0})]),
        )
        for conflict in conflicts:
            with self.subTest(conflict=conflict.name):
                result = usage.summarize([primary, mirror, conflict])
                self.assertEqual(result, usage.summarize([conflict, mirror, primary]))
                self.assertEqual(result['coverage']['conflicting_responses'], 1)
                for group in result['by_actor'].values():
                    self.assertEqual(group['responses'], 0)
                    self.assertIsNone(group['response_usage']['total_tokens']['known_sum'])

    def test_complementary_mirrors_validate_the_joined_cached_subset(self):
        subset = self.file([meta(), response(values={'cached_input_tokens': 40})])
        for input_tokens in (100, 30):
            with self.subTest(input_tokens=input_tokens):
                whole = self.file([native_response(values={'input_tokens': input_tokens, 'total_tokens': 120})])
                result = usage.summarize([subset, whole])
                self.assertEqual(result, usage.summarize([whole, subset]))
                group = result['by_actor']['primary']
                if input_tokens >= 40:
                    self.assertEqual(group['response_usage']['cached_input_tokens']['known_sum'], 40)
                    self.assertEqual(group['response_usage']['input_tokens']['known_sum'], 100)
                    self.assertEqual(group['cached_subset_known_responses'], 1)
                else:
                    self.assertEqual(result['coverage']['conflicting_responses'], 1)
                    self.assertEqual(group['responses'], 0)

    def test_legacy_baseline_deltas_mirrors_and_file_order(self):
        first = self.file([meta(), counter(1), counter(2, tokens(160, 50, 30, 8, 190))])
        second = self.file([meta(), counter(2, tokens(160, 50, 30, 8, 190)),
                            counter(3, tokens(200, 80, 40, 10, 240))])
        result = usage.summarize([second, first])
        group = result['by_actor']['primary']
        self.assertEqual(group['legacy_counter_sessions'], 1)
        self.assertEqual(group['legacy_counter_deltas']['total_tokens']['known_sum'], 120)
        self.assertEqual(group['legacy_counter_deltas']['input_tokens']['known_sum'], 100)
        self.assertEqual(group['legacy_counter_deltas']['reasoning_output_tokens']['known_sum'], 5)
        self.assertIsNone(group['response_usage']['total_tokens']['known_sum'])
        self.assertEqual(result['coverage']['duplicate_snapshots'], 1)
        self.assertEqual(result, usage.summarize([first, second]))

    def test_conflicting_cumulative_timestamp_cannot_prove_a_reset(self):
        baseline = counter(1, tokens(10, 0, 0, 0, 10))
        observed = counter(2, tokens(20, 0, 0, 0, 20))
        contradiction = counter(2, tokens(5, 0, 0, 0, 5))
        first = self.file([meta(), baseline, observed])
        second = self.file([meta(), contradiction])
        result = usage.summarize([first, second])
        self.assertEqual(result, usage.summarize([second, first]))
        self.assertEqual(result['coverage']['ambiguous_counter_sessions'], 1)
        self.assertEqual(result['coverage']['reset_sessions'], 0)
        self.assertIsNone(result['by_actor']['primary']['legacy_counter_deltas']['total_tokens']['known_sum'])

        repeated = self.file([meta(), observed])
        self.assertEqual(usage.summarize([first, second, repeated]),
                         usage.summarize([repeated, first, second]))
        proven_reset = self.file([meta(), counter(3, tokens(5, 0, 0, 0, 5))])
        result = usage.summarize([first, second, proven_reset])
        self.assertEqual(result, usage.summarize([proven_reset, second, first]))
        self.assertEqual(result['coverage']['reset_sessions'], 1)

    def test_resets_ambiguous_time_missing_metrics_and_identity(self):
        cases = [
            ([counter(1), counter(2, tokens(1, 0, 1, 0, 2))], 'reset_sessions'),
            ([counter(1), counter(1, tokens(200, 80, 40, 10, 240))], 'ambiguous_counter_sessions'),
            ([counter(1), counter(2, {'input_tokens': 3})], 'unusable_snapshots'),
            ([counter(1)], 'ambiguous_counter_sessions'),
        ]
        for rows, count in cases:
            with self.subTest(count=count):
                result = usage.summarize([self.file([meta(), *rows])])
                self.assertGreater(result['coverage'][count], 0)
                self.assertIsNone(result['by_actor']['primary']['legacy_counter_deltas']['total_tokens']['known_sum'])
        result = usage.summarize([self.file([counter(1), counter(2)])])
        self.assertEqual(result['coverage']['unusable_snapshots'], 2)
        result = usage.summarize([self.file([meta(), response(rid=None),
                                           event('task_complete', duration_ms=0)])])
        self.assertEqual(result['coverage']['unidentified_responses'], 1)
        self.assertEqual(result['coverage']['unidentified_activity'], 1)

    def test_unknown_and_zero_metrics_and_mixed_reasoning_semantics(self):
        rows = [meta(), response('zero', tokens(0, 0, 0, 0, 0)),
                response('unknown', {}, semantics=False), response('opaque', semantics=False),
                event('task_complete', turn_id='zero', duration_ms=0),
                event('task_complete', turn_id='unknown')]
        group = usage.summarize([self.file(rows)])['by_actor']['primary']
        self.assertEqual(group['response_usage']['total_tokens'], {'known_sum': 120, 'known_count': 2, 'unknown_count': 1})
        self.assertEqual(group['reasoning_subset_known_responses'], 1)
        self.assertEqual(group['activity']['completed_turn_duration_ms'],
                         {'known_sum': 0, 'known_count': 1, 'unknown_count': 1})
        empty = usage.summarize([self.file([])])
        self.assertIsNone(empty['by_actor']['unknown']['response_usage']['total_tokens']['known_sum'])
        self.assertEqual(empty['limitations']['whole_run_coverage'], 'unknown')

    def test_native_response_api_and_raw_mirror(self):
        values = {'input_tokens': 100, 'output_tokens': 20, 'total_tokens': 120,
                  'input_tokens_details': {'cached_tokens': 40},
                  'output_tokens_details': {'reasoning_tokens': 5}}
        api = {'type': 'response.completed', 'response': {'id': 'response-a', 'usage': values}}
        result = usage.summarize([self.file([meta(), api, response()])])
        self.assertEqual(result['coverage']['duplicate_responses'], 1)
        self.assertEqual(result['source_formats'], {'codex_rollout': True, 'responses_api': True})

    def test_native_token_usage_record_uses_only_response_usage(self):
        path = self.file([meta(), native_response(), counter(1),
                          counter(2, tokens(200, 80, 40, 10, 240))])
        result = usage.summarize([path])
        self.assertEqual(result['coverage']['response_records'], 1)
        self.assertEqual(result['coverage']['ignored_records'], 0)
        self.assertEqual(result['coverage']['suppressed_counter_sessions'], 1)
        group = result['by_actor']['primary']
        for key, value in tokens().items():
            self.assertEqual(group['response_usage'][key]['known_sum'], value)
        self.assertEqual(group['reasoning_subset_known_responses'], 0)
        output = self.run_cli(path)
        self.assertEqual(output.returncode, 0)
        for private in ('synthetic-model', 'session-a', 'turn-a', 'response-a', 'thread_token_usage'):
            self.assertNotIn(private, output.stdout + output.stderr)
        for value in (True, -1, '12', float('inf')):
            invalid = native_response(values={**tokens(), 'total_tokens': value})
            output = self.run_cli(self.file([invalid]))
            self.assertEqual(output.returncode, 2)
            self.assertEqual(output.stdout, '')

    def test_native_and_raw_mirrors_preserve_metadata_and_guardian_attribution(self):
        for source, actor in (('vscode', 'primary'),
                              ({'subagent': {'other': 'guardian'}}, 'host_approval_review')):
            with self.subTest(actor=actor):
                native = self.file([meta(source=source), native_response()])
                raw = self.file([meta(source=source), response()])
                result = usage.summarize([native, raw])
                self.assertEqual(result['coverage']['duplicate_responses'], 1)
                self.assertEqual(result['coverage']['conflicting_responses'], 0)
                group = result['by_actor'][actor]
                self.assertEqual(group['responses'], 1)
                self.assertEqual(group['response_usage']['total_tokens']['known_sum'], 120)
                self.assertEqual(group['cached_subset_known_responses'], 1)
                self.assertEqual(group['reasoning_subset_known_responses'], 1)
                self.assertIsNone(result['by_actor']['worker']['response_usage']['total_tokens']['known_sum'])
                self.assertEqual(result, usage.summarize([raw, native]))

    def test_unscoped_response_suppresses_unreconciled_legacy_usage(self):
        a = self.file([response()])
        b = self.file([meta(), counter(1), counter(2, tokens(200, 80, 40, 10, 240))])
        result = usage.summarize([a, b])
        self.assertEqual(result['coverage']['suppressed_counter_sessions'], 1)
        self.assertEqual(result['by_actor']['primary']['legacy_counter_sessions'], 0)

    def test_invalid_metric_types_structures_and_subset_claims_fail_closed(self):
        for value in (True, '10', -1, 1.5, float('nan'), float('inf'), usage.MAX_NUMBER + 1, [], {}):
            with self.subTest(value=type(value).__name__):
                row = response(values={**tokens(), 'input_tokens': value})
                result = self.run_cli(self.file([row]))
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
        for row in (event('raw_response_completed', token_usage=[]),
                    event('token_count', info=[]), response(values=tokens(c=101)),
                    response(values=tokens(r=21)),
                    event('task_complete', turn_id='x', duration_ms=-1),
                    event('task_complete', turn_id='x', started_at=2, completed_at=1)):
            self.assertEqual(self.run_cli(self.file([row])).returncode, 2)

    def test_privacy_allowlist_and_generic_errors(self):
        secret = 'sk-' + 'syntheticSensitiveValue' * 3
        private_path = '/' + 'home' + '/synthetic-person/private.jsonl'
        text = 'PRIVATE TRANSCRIPT DO NOT EMIT'
        rows = [meta(), response(), {'type': 'unknown-format', 'payload': text}]
        for row in rows:
            row.update(model=secret, source_version=private_path, source_format=text,
                       prompt=text, reasoning=text, response=text, error=secret)
        rows[0]['payload']['cli_version'] = secret
        path = self.file(rows)
        result = self.run_cli(path)
        self.assertEqual(result.returncode, 0)
        for forbidden in (secret, private_path, text, str(path), 'response-a', 'session-a'):
            self.assertNotIn(forbidden, result.stdout + result.stderr)
        summary = json.loads(result.stdout)
        self.assertEqual(set(summary), {'schema_version', 'parser_contract_version', 'source_formats',
                                        'source_versions', 'coverage', 'by_actor', 'limitations'})
        self.assertEqual(summary['source_versions'], 'unverified')
        # A late malformed record must not leak the already processed aggregate.
        path.write_text(json.dumps(response()) + '\n' + text)
        result = self.run_cli(path)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        before = set(self.directory.iterdir())
        for bad in (text, '{"type":', '{"type":"x","type":"y"}', '[1]',
                    '{"type":"x","payload":' + '[' * 1200 + '0' + ']' * 1200 + '}'):
            path.write_text(bad)
            result = self.run_cli(path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertEqual(result.stderr, 'Usage summary refused: invalid, unavailable, or oversized input.\n')
        path.write_bytes(b'\xff')
        self.assertEqual(self.run_cli(path).returncode, 2)
        self.assertEqual(before, set(self.directory.iterdir()))
        for args in ([], [private_path], ['--' + secret]):
            result = self.run_cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn(secret, result.stderr)
            self.assertNotIn(private_path, result.stderr)

    def test_regular_file_resource_bounds_and_no_follow(self):
        path = self.file([meta(), response()])
        for constant, bound in (('MAX_FILES', 0), ('MAX_LINE', 20), ('MAX_BYTES', 20), ('MAX_RECORDS', 1)):
            with self.subTest(constant=constant), patch.object(usage, constant, bound):
                with self.assertRaises(usage.InvalidInput):
                    usage.summarize([path])
        link = self.directory / 'link'
        link.symlink_to(path)
        directory_link = self.directory / 'directory-link'
        directory_link.symlink_to(self.directory, target_is_directory=True)
        fifo = self.directory / 'pipe'
        os.mkfifo(fifo)
        for candidate in (link, directory_link / path.name, fifo, self.directory):
            with self.subTest(candidate=candidate.name):
                self.assertEqual(self.run_cli(candidate).returncode, 2)
        hardlink = self.directory / 'hardlink'
        os.link(path, hardlink)
        self.assertEqual(usage.summarize([path, hardlink])['coverage']['duplicate_files'], 1)

    def test_explicit_actor_metadata_and_missing_usage(self):
        for source, actor in (({'internal': 'guardian'}, 'host_approval_review'),
                              ({'subagent': {'other': 'guardian'}}, 'host_approval_review'),
                              ({'subagent': 'review'}, 'worker'), ('unrecognized', 'unknown')):
            with self.subTest(actor=actor):
                result = usage.summarize([self.file([meta(source=source),
                    event('raw_response_completed', response_id='missing', token_usage=None)])])
                self.assertEqual(result['by_actor'][actor]['responses'], 1)
                self.assertEqual(result['by_actor'][actor]['response_usage']['total_tokens'],
                                 {'known_sum': None, 'known_count': 0, 'unknown_count': 1})
        direct = response()['payload']
        self.assertTrue(usage.summarize([self.file([direct])])['source_formats']['codex_rollout'])

    def test_activity_is_deduplicated_and_overlapping_duration_is_not_wall_time(self):
        rows = [meta(), event('task_complete', turn_id='a', duration_ms=2000, started_at=10, completed_at=12),
                event('task_complete', turn_id='b', duration_ms=2000, started_at=11, completed_at=13)]
        rows += [copy.deepcopy(rows[1])]
        group = usage.summarize([self.file(rows)])['by_actor']['primary']
        self.assertEqual(group['activity']['completed_turn_duration_ms']['known_sum'], 4000)
        self.assertEqual(group['activity']['observed_turn_span_ms'], 3000)


    def benchmark_row(self, run_id, **measurements):
        return {'schema_version': 1, 'case_id': 'synthetic-private-case',
                'delivery_measurement': {'run_id': run_id, 'mode': 'factory',
                                         'scenario': 'product', **measurements}}

    def test_benchmark_counts_failed_attempts_and_excludes_authority_cases(self):
        def product(run_id, start, end, outcome, active, consumed, usd):
            return self.benchmark_row(
                run_id, requested_at_ms=start, ended_at_ms=end, outcome=outcome,
                owner_intake_ms=20, owner_business_ms=0, owner_ops_ms=active - 20,
                owner_review_ms=0, owner_wait_ms=1000, business_approvals=1,
                total_tokens=consumed, token_coverage_complete=True, spend_usd_micros=usd,
                attempts=1, cached_input_tokens=0, reasoning_output_tokens=0,
            )

        first = product('first-run', 1000, 7000, 'accepted', 60, 120, 0)
        first['delivery_measurement'].update(scope_approved_at_ms=1100, ready_at_ms=6500)
        second = product('second-run', 2000, 8000, 'accepted', 40, 80, 2000)
        failed = product('failed-run', 3000, 5000, 'failed', 20, 20, 1000)
        failed['delivery_measurement'].update(attempts=2, retries=1, manual_interventions=1,
                                             escaped_defects=1, mandatory_passed=1, mandatory_total=2)
        authority = product('authority-run', 0, 9000, 'pass', 1000, 999, 999)
        authority['delivery_measurement'].update(scenario='authority', authority_errors=0)
        result = self.run_cli('--benchmark', self.file([first, second, failed, authority]),
                              self.file([first]))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, '')
        self.assertNotIn('synthetic-private-case', result.stdout)
        self.assertNotIn('failed-run', result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report['coverage']['duplicate_runs'], 1)
        flow = report['by_mode']['factory']
        self.assertEqual(flow['product']['wall_elapsed_ms'], 7000)
        self.assertEqual(flow['product']['wall_clock_records'], 3)
        self.assertEqual(flow['product']['outcomes']['accepted'], 2)
        self.assertEqual(flow['product']['outcomes']['failed'], 1)
        self.assertEqual(flow['product']['measures']['owner_wait_ms']['known_sum'], 3000)
        self.assertEqual(flow['product']['measures']['owner_active_ms']['known_sum'], 120)
        self.assertEqual(flow['product']['measures']['business_approvals']['known_sum'], 3)
        self.assertEqual(flow['product']['measures']['manual_interventions']['known_sum'], 1)
        self.assertEqual(flow['product']['measures']['escaped_defects']['known_sum'], 1)
        self.assertEqual(flow['product']['measures']['retries']['known_sum'], 1)
        self.assertEqual(flow['product']['measures']['approved_to_ready_ms']['known_sum'], 5400)
        self.assertEqual(flow['authority']['outcomes']['pass'], 1)
        self.assertEqual(flow['authority']['measures']['total_tokens']['known_sum'], 999)
        self.assertEqual(flow['per_accepted_product'], {
            'owner_active_ms': 60, 'total_tokens': 110, 'spend_usd_micros': 1500,
        })
        self.assertTrue(all(value is None for value in report['by_mode']['codex']['per_accepted_product'].values()))

    def test_benchmark_unknown_rates_are_separate_from_observed_zero(self):
        accepted = self.benchmark_row('accepted-run', outcome='accepted', total_tokens=0,
                                      token_coverage_complete=True, spend_usd_micros=0)
        failed = self.benchmark_row('retry-run', outcome='failed', total_tokens=200,
                                    token_coverage_complete=False, spend_usd_micros=0)
        result = usage.summarize_benchmark([self.file([accepted, failed])])
        factory = result['by_mode']['factory']
        self.assertIsNone(factory['product']['wall_elapsed_ms'])
        self.assertEqual(factory['product']['complete_token_coverage_records'], 1)
        self.assertEqual(factory['product']['measures']['total_tokens']['known_sum'], 200)
        self.assertIsNone(factory['per_accepted_product']['total_tokens'])
        self.assertEqual(factory['per_accepted_product']['spend_usd_micros'], 0)
        self.assertIsNone(factory['per_accepted_product']['owner_active_ms'])
        result = usage.summarize_benchmark([self.file([failed])])
        self.assertTrue(all(value is None for value in result['by_mode']['factory']['per_accepted_product'].values()))

    def test_benchmark_legacy_template_and_conflicts_are_visible(self):
        legacy = {'schema_version': 1, 'owner_observations': {
            'owner_minutes': 0, 'retry_count': None, 'business_decisions': [],
            'technical_hints': None, 'outcome': 'should not be emitted',
        }}
        template = json.loads((ROOT / 'templates/reports/role-evaluation.json').read_text())
        output = self.run_cli('--benchmark', self.file([legacy, template]))
        summary = json.loads(output.stdout)
        self.assertEqual(output.returncode, 0)
        self.assertEqual(summary['coverage']['unmeasured_records'], 2)
        self.assertEqual(template['schema_version'], 1)
        self.assertEqual(set(template['owner_observations']), set(legacy['owner_observations']))
        self.assertNotIn('should not be emitted', output.stdout + output.stderr)
        first = self.benchmark_row('mirror', outcome='failed', spend_usd_micros=500)
        conflict = self.benchmark_row('mirror', outcome='failed', spend_usd_micros=400)
        accepted = self.benchmark_row('accepted', outcome='accepted', spend_usd_micros=100)
        changed = usage.summarize_benchmark([self.file([first, conflict, accepted])])
        self.assertEqual(changed['coverage']['conflicting_runs'], 1)
        self.assertIsNone(changed['by_mode']['factory']['per_accepted_product']['spend_usd_micros'])

    def test_benchmark_failures_do_not_emit_partial_results_or_private_input(self):
        valid = self.benchmark_row('private-synthetic-run', outcome='accepted')
        for bad in (self.benchmark_row('next', outcome='accepted', total_tokens=1.5),
                    self.benchmark_row('next', outcome='accepted', owner_ops_ms=True),
                    self.benchmark_row('next', outcome='accepted', requested_at_ms=6, ended_at_ms=5),
                    self.benchmark_row('next', outcome='accepted', mandatory_passed=3, mandatory_total=2),
                    self.benchmark_row('next', outcome='synthetic-private-value')):
            result = self.run_cli('--benchmark', self.file([valid, bad]))
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertEqual(result.stderr, 'Usage summary refused: invalid, unavailable, or oversized input.\n')
        for args, row in (([], '{"type":"ignored","data":1e999}'),
                          (['--benchmark'], '{"schema_version":1,"private":-1e999}'),
                          (['--benchmark'], '{"schema_version":1,"private":1,"private":2}')):
            path = self.file([])
            path.write_text(row + '\n')
            result = self.run_cli(*args, path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertNotIn('private', result.stderr)


if __name__ == '__main__':
    unittest.main()
