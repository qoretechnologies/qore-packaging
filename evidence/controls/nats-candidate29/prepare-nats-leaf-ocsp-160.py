# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json
import subprocess

base = Path('work/nats-prepared-28/nats-server-2.15.0')
out = Path('work/nats-leaf-ocsp-160')
out.mkdir()
source = (base / 'test/leafnode_test.go').read_text()
start = source.index('func TestLeafNodeSplitBuffer(')
end = source.index('\nfunc ', start + 1)
part = source[start:end]
old = '\tsendProto(t, lc, "CONNECT {}\\r\\n")\n\tcheckLeafNodeConnected(t, s)\n\n'
assert part.count(old) == 1
part = part.replace(old, '\t// setupLeaf consumes INFO and sends CONNECT exactly once.\n')
source = source[:start] + part + source[end:]
start = source.index('func TestLeafNodeOperatorAndPermissions(')
end = source.index('\nfunc ', start + 1)
part = source[start:end]
old = '''	// Make sure the interest on "bar" from "sl" server makes it to the "s" server.
	checkSubInterest(t, s, acc.GetName(), "bar", time.Second)
	// Check for local interest too.
	checkSubInterest(t, sl, "$G", "bar", time.Second)
'''
assert part.count(old) == 1
part = part.replace(old, '''	// The hub's existing local "*" subscription already matches "bar";
	// account-wide interest cannot establish remote subscription readiness.
	// Flush above queues both LS+ operations before this publication on the
	// same leaf connection. Receiving it joins their processing at the hub.
	const ready = "leaf subscriptions ready"
	if err := leafnc.Publish("foo", []byte(ready)); err != nil {
		t.Fatal(err)
	}
	for _, subscription := range []*nats.Subscription{srvsubFoo, srvsubStar} {
		message, err := subscription.NextMsg(time.Second)
		if err != nil || string(message.Data) != ready {
			t.Fatalf("Leaf subscription barrier: message=%v error=%v", message, err)
		}
	}
	leaves, err := s.Leafz(&server.LeafzOptions{Account: acc.GetName(), Subscriptions: true})
	if err != nil || len(leaves.Leafs) != 1 {
		t.Fatalf("Leaf subscription snapshot: %v, %v", leaves, err)
	}
	for _, required := range []string{"bar", "*"} {
		found := false
		for _, subject := range leaves.Leafs[0].Subs {
			if subject == required {
				found = true
			}
		}
		if !found {
			t.Fatalf("Remote subscription %q missing after barrier: %v", required, leaves.Leafs[0].Subs)
		}
	}
''')
old = '\tleafsub, err := leafnc.SubscribeSync("bar")'
assert part.count(old) == 1
part = part.replace(old, '''	// Negative control: local wildcard interest is true before either
	// remote subscription exists, so the previous readiness check passes early.
	if !acc.SubscriptionInterest("bar") {
		t.Fatal("Missing local wildcard interest")
	}
	before, err := s.Leafz(&server.LeafzOptions{Account: acc.GetName(), Subscriptions: true})
	if err != nil {
		t.Fatal(err)
	}
	for _, leaf := range before.Leafs {
		for _, subject := range leaf.Subs {
			if subject == "bar" || subject == "*" {
				t.Fatalf("Unexpected early remote subscription %q", subject)
			}
		}
	}

''' + old)
source = source[:start] + part + source[end:]
source += '''
// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
func TestLeafNodeDuplicateConnectProtocol(t *testing.T) {
	s, opts := runLeafServer()
	defer s.Shutdown()
	lc := createLeafConn(t, opts.LeafNode.Host, opts.LeafNode.Port)
	defer lc.Close()
	send, expect := setupLeaf(t, lc, 1)
	// Repeating CONNECT resends INFO and the loop-detection subscription.
	// The split-buffer test used to leave this second batch ahead of PONG.
	send("CONNECT {}\\r\\n")
	expectNumberOfProtos(t, expect, lsubRe, 1, infoStartRe, pingRe)
	send("PING\\r\\n")
	expect(pongRe)
}
'''
(out / 'leafnode_test.go').write_text(source)
source = (base / 'test/ocsp_peer_test.go').read_text()
start = source.index('func TestOCSPPeerUnknownIsGoodOption(')
end = source.index('\nfunc ', start + 1)
part = source[start:end]
old = '\t\t\ts, opts := RunServerWithConfig(conf)'
assert part.count(old) == 1
part = part.replace(old, '''			observed := &ocspRejectionLogger{rejected: make(chan string, 1)}
			s, opts := RunServerWithConfigOverrides(conf, nil, func(s *server.Server) {
				s.SetLogger(observed, true, false)
			})''')
old = '''				// Error on connect was expected
				if test.err.Error() != err.Error() {
					t.Errorf("Expected error %s, got: %s", test.err, err)
				}
				return'''
assert part.count(old) == 1
part = part.replace(old, '''				// TLS 1.3 can complete at the client before the server rejects
				// its certificate. Join the exact server decision; the client's
				// next operation may receive an alert or a transport-close error.
				deadline := time.NewTimer(time.Duration(opts.TLSTimeout * float64(time.Second)))
				defer deadline.Stop()
				select {
				case <-observed.rejected:
				case <-deadline.C:
					t.Fatalf("No server OCSP rejection; client error: %v", err)
				}
				return''')
source = source[:start] + part + source[end:]
(out / 'ocsp_peer_test.go').write_text(source)
subprocess.run(['gofmt', '-w', str(out / 'leafnode_test.go'), str(out / 'ocsp_peer_test.go')], check=True)
config = {'source': str(base), 'workers': 3, 'cases': []}
for target in ('fedora', 'leap', 'el10'):
    config['cases'].append({'target': target, 'name': target + '-nats-leaf-ocsp-fixed-160',
        'package': './test', 'count': 100, 'race': True, 'writable_copy': True,
        'pattern': '^Test(LeafNode(SplitBuffer|OperatorAndPermissions|DuplicateConnectProtocol)|OCSP(PeerUnknownIsGoodOption|RejectionObserverScope|PostHandshakeRejection))$',
        'sublist': str(base / 'server/sublist.go'),
        'overlays': {str(out / name): 'test/' + name for name in ('leafnode_test.go', 'ocsp_peer_test.go')}})
path = out / 'config.json'
path.write_text(json.dumps(config, indent=2) + '\n')
with Path('results/nats-leaf-ocsp-160-driver.log').open('x') as log:
    proc = subprocess.Popen(['python3', '-B', 'work/run-nats-focused-38.py', str(path)],
        stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
print(proc.pid)
