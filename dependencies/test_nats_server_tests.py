# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
import importlib.util
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

loader = importlib.util.spec_from_file_location('nats_tests', Path(__file__).with_name('nats-server-tests.py'))
nats = importlib.util.module_from_spec(loader)
loader.loader.exec_module(nats)


class NatsTestGroups(unittest.TestCase):
    def test_partition_is_complete_deterministic_and_preserves_new_tests(self):
        names = ['TestNewFeature', 'FuzzNewFeature', 'ExampleNewFeature', 'TestFileStoreFoo',
                 'TestJetStreamFoo', 'TestJetStreamClusterFoo', 'TestJetStreamConsumerFoo',
                 'TestJetStreamSuperClusterFoo', 'TestNoRaceFoo', 'TestNRGFoo', 'TestMQTTFoo',
                 'TestMsgTraceFoo', 'TestJWTFoo']
        grouped = nats.group_tests('example/server', names)
        flattened = [name for group in grouped.values() for name in group]
        self.assertCountEqual(names, flattened)
        self.assertEqual(len(set(flattened)), len(names))
        self.assertEqual(grouped, nats.group_tests('example/server', names))
        self.assertEqual(nats.group_tests('example/other', names), {'package': names})
        for name in names[4:-1]:
            self.assertNotEqual(nats.group_for('example/server', name), 'server-other')

    def test_terminal_events_include_skips_and_fuzz_but_not_subtests(self):
        events = [{'Action': 'run', 'Test': 'TestA'}, {'Action': 'pass', 'Test': 'TestA/child'},
                  {'Action': 'pass', 'Test': 'TestA'}, {'Action': 'skip', 'Test': 'TestB'},
                  {'Action': 'pass', 'Test': 'FuzzC'}, {'Action': 'pass'}]
        output = '\n'.join(json.dumps(event) for event in events)
        self.assertEqual(nats.terminal_tests(output), {'TestA': 'pass', 'TestB': 'skip', 'FuzzC': 'pass'})

    def test_failures_duplicates_and_malformed_events_are_not_lost(self):
        event = json.dumps({'Action': 'fail', 'Test': 'TestA'})
        self.assertEqual(nats.terminal_tests(event), {'TestA': 'fail'})
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            nats.terminal_tests(event + '\n' + event)
        with self.assertRaises(json.JSONDecodeError):
            nats.terminal_tests('not JSON')

    def test_empty_package_has_no_groups(self):
        self.assertEqual(nats.group_tests('example/empty', []), {})

    def test_main_completes_later_packages_without_losing_earlier_failures(self):
        # A failed event, missing terminal event or failed command must each
        # keep the overall failure even after a later package succeeds.
        for status, events in ((1, [{'Action': 'fail', 'Test': 'TestA'}]),
                               (0, [{'Action': 'fail', 'Test': 'TestA'}]),
                               (0, []),
                               (1, [{'Action': 'pass', 'Test': 'TestA'}])):
            first = subprocess.CompletedProcess([], status, '\n'.join(map(json.dumps, events)), '')
            second = subprocess.CompletedProcess([], 0, json.dumps({'Action': 'pass', 'Test': 'TestB'}), '')
            with self.subTest(status=status, events=events), tempfile.TemporaryDirectory() as directory, \
                    contextlib.chdir(directory), contextlib.redirect_stdout(io.StringIO()), \
                    patch.object(nats.subprocess, 'check_output', return_value='example/one\nexample/two\n'), \
                    patch.object(nats, 'inventory', side_effect=[['TestA'], ['TestB']]), \
                    patch.object(nats.subprocess, 'run', side_effect=[first, second]) as run:
                with self.assertRaisesRegex(RuntimeError, 'example/one package'):
                    nats.main()
                self.assertEqual(run.call_count, 2)
                record = json.loads(Path('nats-test-results.json').read_text())
                self.assertEqual(record['exit_code'], 1)
                self.assertEqual(record['groups'][0]['exit_code'], status)
                self.assertEqual(record['groups'][1]['terminal'], {'TestB': 'pass'})

    def test_compile_failure_is_recorded_and_remaining_tests_run(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.chdir(directory), \
                contextlib.redirect_stdout(io.StringIO()), \
                patch.object(nats.subprocess, 'check_output', return_value='example/empty\nexample/test\n'), \
                patch.object(nats, 'inventory', side_effect=[[], ['TestA']]), \
                patch.object(nats.subprocess, 'run', side_effect=[subprocess.CompletedProcess([], 2),
                             subprocess.CompletedProcess([], 0, json.dumps({'Action': 'pass', 'Test': 'TestA'}), '')]):
            with self.assertRaisesRegex(RuntimeError, 'example/empty compile'):
                nats.main()
            record = json.loads(Path('nats-test-results.json').read_text())
            self.assertEqual(record['exit_code'], 1)
            self.assertEqual([g['exit_code'] for g in record['groups']], [2, 0])
            self.assertEqual(record['groups'][1]['terminal'], {'TestA': 'pass'})

    def test_complete_success_and_skip_are_recorded(self):
        events = [{'Action': 'pass', 'Test': 'TestA'}, {'Action': 'skip', 'Test': 'TestB'}]
        with tempfile.TemporaryDirectory() as directory, contextlib.chdir(directory), \
                contextlib.redirect_stdout(io.StringIO()), \
                patch.object(nats.subprocess, 'check_output', return_value='example/test\n'), \
                patch.object(nats, 'inventory', return_value=['TestA', 'TestB']), \
                patch.object(nats.subprocess, 'run', return_value=subprocess.CompletedProcess(
                    [], 0, '\n'.join(map(json.dumps, events)), '')):
            nats.main()
            record = json.loads(Path('nats-test-results.json').read_text())
            self.assertEqual(record['exit_code'], 0)
            self.assertEqual(record['groups'][0]['terminal'], {'TestA': 'pass', 'TestB': 'skip'})
