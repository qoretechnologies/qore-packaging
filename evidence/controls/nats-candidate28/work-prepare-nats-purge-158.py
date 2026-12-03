# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json, os, subprocess, sys

base = Path('work/nats-prepared-27/nats-server-2.15.0')
out = Path('work/nats-purge-158')
out.mkdir()
source = base / 'server/jetstream_consumer_test.go'
text = source.read_text()
start = text.index('func TestJetStreamConsumerMaxDeliveryRdcCleanedOnStreamPurge(')
end = text.index('\nfunc ', start + 1)
part = text[start:end]
needle = '\t// Burn through MaxDeliver.'
assert part.count(needle) == 1
part = part.replace(needle, '''\t// Consumer creation replies on a different route from the pull-request
\t// subscription. Join that interest before sending the first fetch.
\tc.waitOnConsumerLeader(globalAccountName, "TEST", "CONSUMER")
\tawaitConsumerRouteInterest(t, c, nc, c.consumerLeader(globalAccountName, "TEST", "CONSUMER"))

''' + needle)
overlay = out / source.name
overlay.write_text(text[:start] + part + text[end:])
subprocess.run(['gofmt', '-w', str(overlay)], check=True)
config = {'source': str(base), 'workers': 3, 'cases': []}
for target in ('fedora', 'leap', 'el10'):
    config['cases'].append({'target': target, 'name': target + '-nats-purge-fixed-158',
        'count': 100, 'race': True,
        'pattern': '^TestJetStreamConsumerMaxDeliveryRdcCleanedOnStreamPurge$',
        'sublist': str(base / 'server/sublist.go'),
        'overlays': {str(overlay): 'server/' + overlay.name}})
path = out / 'config.json'
path.write_text(json.dumps(config, indent=2) + '\n')
with Path('results/nats-purge-158-driver.log').open('x') as log:
    actions = [(os.POSIX_SPAWN_OPEN, 0, os.devnull, os.O_RDONLY, 0),
        (os.POSIX_SPAWN_DUP2, log.fileno(), 1), (os.POSIX_SPAWN_DUP2, log.fileno(), 2),
        (os.POSIX_SPAWN_CLOSE, log.fileno())]
    print(os.posix_spawn(sys.executable, [sys.executable, '-B',
        'work/run-nats-focused-38.py', str(path)], os.environ.copy(), file_actions=actions, setsid=True))
