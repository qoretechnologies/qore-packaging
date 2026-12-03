# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json
root=Path('work/nats-prepared-39/nats-server-2.15.0');out=Path('work/nats-kv-benchmark-218');out.mkdir()
path=root/'server/norace_1_test.go';s=path.read_text();a=s.index('func TestNoRaceJetStreamFileStoreLargeKVAccessTiming(');b=s.index('\nfunc ',a+1);function=s[a:b]
cut=function.index('\n\tstart := time.Now()')
function=function[:cut]+r'''

	// A single sub-millisecond wall-clock sample includes unrelated scheduling
	// pauses. Calibrate each operation while retaining the original budgets.
	measure := func(operation func(*testing.B)) time.Duration {
		result := testing.Benchmark(func(b *testing.B) {
			defer func() {
				if b.Failed() {
					t.Error("key lookup benchmark failed")
				}
			}()
			operation(b)
		})
		return time.Duration(result.NsPerOp())
	}
	base := measure(func(b *testing.B) {
		for b.Loop() {
			sm, err := fs.LoadLastMsg(last, nil)
			require_NoError(b, err)
			require_True(b, bytes.Equal(sm.msg, val))
			require_Equal(b, sm.seq, uint64(nkeys))
		}
	})
	fs.mu.RLock()
	firstBlock := fs.blks[0]
	fs.mu.RUnlock()
	slow := measure(func(b *testing.B) {
		for b.Loop() {
			b.StopTimer()
			// The original first-key lookup reads a cold message block. Restore
			// that state before every measured operation instead of warming it.
			firstBlock.mu.Lock()
			_, err := firstBlock.flushPendingMsgsLocked()
			if err == nil {
				firstBlock.clearCache()
			}
			cold := firstBlock.cache == nil && firstBlock.ecache.Value() == nil
			firstBlock.mu.Unlock()
			require_NoError(b, err)
			require_True(b, cold)
			b.StartTimer()
			sm, err := fs.LoadLastMsg(first, nil)
			require_NoError(b, err)
			require_True(b, bytes.Equal(sm.msg, val))
			require_Equal(b, sm.seq, uint64(1))
		}
	})
	t.Logf("last-key warm=%v first-key cold=%v", base, slow)
	if base > 100*time.Microsecond || slow > 200*time.Microsecond {
		t.Fatalf("Took too long to look up first key vs last: %v vs %v", base, slow)
	}

	// Keep the existing locked subject-index workload and both original limits.
	sequenceCost := func(subject string, expected uint64) time.Duration {
		return measure(func(b *testing.B) {
			fs.mu.Lock()
			defer fs.mu.Unlock()
			for b.Loop() {
				seq, err := fs.firstSeqForSubj(subject)
				require_NoError(b, err)
				require_Equal(b, seq, expected)
			}
		})
	}
	base, slow = sequenceCost(first, 1), sequenceCost(last, uint64(nkeys))
	t.Logf("first-sequence=%v last-sequence=%v", base, slow)
	if base > 100*time.Microsecond || slow > 200*time.Microsecond {
		t.Fatalf("Took too long to look up last key by subject vs first: %v vs %v", base, slow)
	}
}

'''.replace('\\t','\t')
# The raw block contains literal tabs in Go source after normalization.
function=function.replace('\\t','\t')
(out/path.name).write_text(s[:a]+function+s[b:])
f=(root/'server/filestore.go').read_text();old='''} else if info, ok := fs.psim.Find(stringToBytes(subj)); ok {
		start, stop = info.lblk, info.fblk''';new='''} else if _, ok := fs.psim.Find(stringToBytes(subj)); ok {
		// Negative control: remove subject block bounds and scan every block.
		start, stop = fs.lmb.index, fs.blks[0].index'''
assert f.count(old)==1
(out/'filestore-linear-control.go').write_text(f.replace(old,new))
config={'source':str(root),'workers':3,'cases':[]}
for target in ('fedora','leap','el10'):
    for mode in ('fixed','linear-control'):
        overlays={str(out/path.name):'server/'+path.name}
        if mode=='linear-control':overlays[str(out/'filestore-linear-control.go')]='server/filestore.go'
        config['cases'].append({'name':f'{target}-nats-kv-benchmark-218-{mode}','target':target,'sublist':str(root/'server/sublist.go'),'overlays':overlays,'race':False,'count':3 if mode=='fixed' else 1,'pattern':'^TestNoRaceJetStreamFileStoreLargeKVAccessTiming$'})
(out/'config.json').write_text(json.dumps(config,indent=2)+'\n')
