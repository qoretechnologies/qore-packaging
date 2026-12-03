# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json, os, subprocess, sys

base = Path('work/nats-prepared-27/nats-server-2.15.0')
out = Path('work/nats-purge-control-159')
out.mkdir()
source = Path('work/nats-purge-158/jetstream_consumer_test.go')
text = source.read_text()
start = text.index('func TestJetStreamConsumerMaxDeliveryRdcCleanedOnStreamPurge(')
end = text.index('\nfunc ', start + 1)
part = text[start:end]
needle = '\t// Burn through MaxDeliver.'
assert part.count(needle) == 1
part = part.replace(needle, '''
    // Hold back exactly the consumer request subscription at a non-leader
    // ingress, reproducing the startup ordering without a scheduling delay.
    leader := c.consumerLeader(globalAccountName, "TEST", "CONSUMER")
    var ingress *Server
    for _, server := range c.servers {
        if server != leader { ingress = server; break }
    }
    require_NotNil(t, ingress)
    nc2, js2 := jsClientConnect(t, ingress)
    defer nc2.Close()
    sub2, err := js2.PullSubscribe(_EMPTY_, "CONSUMER", nats.Bind("TEST", "CONSUMER"))
    require_NoError(t, err)
    defer sub2.Drain()
    awaitConsumerRouteInterest(t, c, nc2, leader)
    list := ingress.GlobalAccount().sl
    subject := "$JS.API.CONSUMER.MSG.NEXT.TEST.CONSUMER"
    subscriptions := append([]*subscription(nil), list.Match(subject).psubs...)
    require_True(t, len(subscriptions) > 0)
    for _, subscription := range subscriptions { require_NoError(t, list.Remove(subscription)) }
    restored := false
    restore := func() {
        if !restored {
            for _, subscription := range subscriptions { require_NoError(t, list.Insert(subscription)) }
            restored = true
        }
    }
    defer restore()
    _, err = sub2.Fetch(3, nats.MaxWait(time.Second))
    require_Error(t, err, nats.ErrNoResponders)
    restore()
    sub = sub2
    t.Log("no-responder failure reproduced with request interest absent; complete purge test follows after restoration")

''' + needle)
overlay = out / source.name
overlay.write_text(text[:start] + part + text[end:])
subprocess.run(['gofmt', '-w', str(overlay)], check=True)
config = {'source': str(base), 'workers': 3, 'cases': []}
for target in ('fedora', 'leap', 'el10'):
    config['cases'].append({'target': target, 'name': target + '-nats-purge-control-159',
        'count': 20, 'race': True,
        'pattern': '^TestJetStreamConsumerMaxDeliveryRdcCleanedOnStreamPurge$',
        'sublist': str(base / 'server/sublist.go'),
        'overlays': {str(overlay): 'server/' + overlay.name}})
path = out / 'config.json'
path.write_text(json.dumps(config, indent=2) + '\n')
with Path('results/nats-purge-control-159-driver.log').open('x') as log:
    actions = [(os.POSIX_SPAWN_OPEN, 0, os.devnull, os.O_RDONLY, 0),
        (os.POSIX_SPAWN_DUP2, log.fileno(), 1), (os.POSIX_SPAWN_DUP2, log.fileno(), 2),
        (os.POSIX_SPAWN_CLOSE, log.fileno())]
    print(os.posix_spawn(sys.executable, [sys.executable, '-B',
        'work/run-nats-focused-38.py', str(path)], os.environ.copy(), file_actions=actions, setsid=True))
