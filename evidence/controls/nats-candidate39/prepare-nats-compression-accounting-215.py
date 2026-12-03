# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json
root=Path('work/nats-prepared-38/nats-server-2.15.0')
out=Path('work/nats-compression-accounting-215');out.mkdir(exist_ok=True)
source=(root/'server/routes_test.go').read_text()
old='''func (c *testConnSentBytes) Write(p []byte) (int, error) {
	n, err := c.Conn.Write(p)
	c.Lock()
	c.sent += n
	c.Unlock()
	return n, err
}'''
new='''func (c *testConnSentBytes) Write(p []byte) (int, error) {
	// A peer can receive bytes before Conn.Write returns. Keep snapshots from
	// observing that delivery before its byte count has been committed.
	c.Lock()
	defer c.Unlock()
	n, err := c.Conn.Write(p)
	c.sent += n
	return n, err
}'''
assert source.count(old)==1
control=r'''
// The compression tests read sent bytes as soon as the peer receives a message.
// Hold Write after delivery to force that ordering without sleeps or retries.
type testConnSentBytesWriteGate struct {
	net.Conn
	n int
	err error
	written chan struct{}
	release chan struct{}
	data []byte
}

func (c *testConnSentBytesWriteGate) Write(p []byte) (int, error) {
	c.data = append([]byte(nil), p[:c.n]...)
	close(c.written)
	<-c.release
	return c.n, c.err
}

func TestCompressionSentBytesSnapshotOrdering(t *testing.T) {
	for _, test := range []struct {
		name string
		size int
		n int
		err error
	}{
		{"complete", 128, 128, nil},
		{"partial", 128, 7, io.ErrShortWrite},
		{"failed", 128, 0, io.ErrClosedPipe},
		{"empty", 0, 0, nil},
	} {
		t.Run(test.name, func(t *testing.T) {
			payload := bytes.Repeat([]byte("A"), test.size)
			conn := &testConnSentBytesWriteGate{
				n: test.n, err: test.err,
				written: make(chan struct{}), release: make(chan struct{}),
			}
			counter := &testConnSentBytes{Conn: conn, sent: 11}
			var n int
			var err error
			done := make(chan struct{})
			go func() {
				n, err = counter.Write(payload)
				close(done)
			}()
			<-conn.written
			// The receiver has observed delivery while the underlying Write is
			// deliberately unfinished. A snapshot must not take this mutex yet.
			snapshotBeforeCommit := counter.TryLock()
			if snapshotBeforeCommit {
				counter.Unlock()
			}
			close(conn.release)
			<-done
			if snapshotBeforeCommit {
				t.Error("byte-count snapshot became available before Write committed")
			}
			require_Equal(t, n, test.n)
			require_Equal(t, err, test.err)
			require_Equal(t, len(conn.data), test.n)
			if !bytes.Equal(conn.data, payload[:test.n]) {
				t.Fatal("underlying connection received incorrect bytes")
			}
			counter.Lock()
			sent := counter.sent
			counter.Unlock()
			require_Equal(t, sent, 11+test.n)
		})
	}
}
'''
for name in ('io','bytes'):
 if '"'+name+'"' not in source:
  source=source.replace('import (', 'import (\n\t"'+name+'"',1)
(out/'baseline-routes_test.go').write_text(source+control)
(out/'routes_test.go').write_text(source.replace(old,new)+control)
config={'source':str(root),'workers':3,'cases':[]}
for target in ('fedora','leap','el10'):
 for mode in ('baseline','fixed'):
  config['cases'].append(dict(name=f'{target}-nats-compression-accounting-215-{mode}',target=target,
   sublist=str(root/'server/sublist.go'),overlays={str(out/('baseline-routes_test.go' if mode=='baseline' else 'routes_test.go')):'server/routes_test.go'},
   race=True,count=1 if mode=='baseline' else 50,pattern='^TestCompressionSentBytesSnapshotOrdering$'))
 config['cases'].append(dict(name=f'{target}-nats-compression-accounting-215-integration',target=target,
  sublist=str(root/'server/sublist.go'),overlays={str(out/'routes_test.go'):'server/routes_test.go'},
  race=True,count=30,pattern='^Test(LeafNodeCompression|RouteCompression)$'))
(out/'config.json').write_text(json.dumps(config,indent=2)+'\n')
