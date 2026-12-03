#!/usr/bin/python3
# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
"""Run every compiled NATS short-suite test in bounded, recorded groups.

Upstream gives its test families separate 30-minute CI jobs. Applying one such
budget to the entire server package prematurely kills the combined suite.
Enumeration also retains new tests and fuzz seed/example cases automatically.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess


def group_for(package, name):
    if not package.endswith('/server'):
        return 'package'
    for prefix, groups in [('TestNoRace', 2), ('TestJetStreamSuperCluster', 1),
                           ('TestJetStreamCluster', 4), ('TestJetStreamConsumer', 1),
                           ('TestJetStream', 1), ('TestNRG', 1), ('TestMQTT', 1),
                           ('TestMsgTrace', 1), ('TestJWT', 1)]:
        if name.startswith(prefix):
            shard = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'big') % groups
            return prefix + '-' + str(shard + 1)
    if name.startswith(('TestStore', 'TestFileStore', 'TestMemStore')):
        return 'stores'
    return 'server-other'


def inventory(package):
    command = ['go', 'test', '-list', '.', package]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    print(result.stderr, end='', flush=True)
    names = [line for line in result.stdout.splitlines()
             if line.startswith(('Test', 'Example', 'Fuzz'))]
    if any(not re.fullmatch(r'(?:Test|Example|Fuzz)[A-Za-z0-9_]*', name) for name in names):
        raise ValueError('Unrecognized listed test in ' + package)
    if len(names) != len(set(names)):
        raise ValueError('Duplicate listed tests in ' + package)
    return sorted(names)


def group_tests(package, names):
    groups = {}
    for name in names:
        groups.setdefault(group_for(package, name), []).append(name)
    return groups


def terminal_tests(output):
    result = {}
    for line in output.splitlines():
        event = json.loads(line)
        name = event.get('Test', '')
        if name and '/' not in name and event.get('Action') in ('pass', 'skip', 'fail'):
            if name in result:
                raise ValueError('Duplicate terminal test event: ' + name)
            result[name] = event['Action']
    return result


def main():
    packages = subprocess.check_output(['go', 'list', './...'], text=True).splitlines()
    record = {'timeout_per_group': '30m', 'short': True, 'packages': {}, 'groups': []}
    failures = []
    try:
        for package in packages:
            names = inventory(package)
            record['packages'][package] = names
            if not names:
                # Packages without tests must still compile and pass vet.
                result = subprocess.run(['go', 'test', '-short', '-count=1', '-p', '1', package])
                record['groups'].append({'package': package, 'group': 'compile', 'selected': [],
                                         'terminal': {}, 'exit_code': result.returncode})
                if result.returncode:
                    failures.append(package + ' compile')
                continue
            for group, selected in sorted(group_tests(package, names).items()):
                pattern = '^(' + '|'.join(re.escape(name) for name in selected) + ')$'
                command = ['go', 'test', '-json', '-short', '-count=1', '-p', '1',
                           '-timeout', '30m', '-run', pattern, package]
                print('NATS test group:', package, group, len(selected), flush=True)
                result = subprocess.run(command, capture_output=True, text=True)
                print(result.stdout, end='', flush=True)
                print(result.stderr, end='', flush=True)
                terminal = terminal_tests(result.stdout)
                record['groups'].append({'package': package, 'group': group,
                                         'selected': selected, 'terminal': terminal,
                                         'exit_code': result.returncode})
                if (result.returncode or set(terminal) != set(selected)
                        or any(v == 'fail' for v in terminal.values())):
                    failures.append(package + ' ' + group)
        # Finish independent groups to expose all failures in one qualification
        # run, while preserving each failed result and the overall failure.
        if failures:
            raise RuntimeError('Failed or incomplete test groups: ' + ', '.join(failures))
        record['exit_code'] = 0
    except BaseException as error:
        record.update(exit_code=1, error=str(error))
        raise
    finally:
        Path('nats-test-results.json').write_text(json.dumps(record, indent=2) + '\n')


if __name__ == '__main__':
    main()
