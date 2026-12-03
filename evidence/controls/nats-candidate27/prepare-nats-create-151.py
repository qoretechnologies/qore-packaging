# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-26/nats-server-2.15.0');out=Path('work/nats-create-151');out.mkdir()
s=(base/'server/jetstream_batching_test.go').read_text();a=s.index('func TestJetStreamAtomicBatchPublishCommitEob(');b=s.index('\nfunc ',a+1);part=s[a:b];needle='\t\tdefer c.shutdown()';assert part.count(needle)==1
part=part.replace(needle,needle+r'''
        logs := make([]*rpmCreationLogger, len(c.servers))
        for i, srv := range c.servers {
            logs[i] = &rpmCreationLogger{}
            srv.SetLogger(logs[i], true, false)
        }
        defer func() {
            if t.Failed() {
                for i, log := range logs {
                    log.mu.Lock()
                    lines := append([]string(nil), log.lines...)
                    dropped := log.dropped
                    log.mu.Unlock()
                    t.Logf("server %s meta_leader=%v dropped=%d", c.servers[i].Name(), c.servers[i].JetStreamIsLeader(), dropped)
                    for _, line := range lines { t.Log(line) }
                }
            }
        }()
''',1);s=s[:a]+part+s[b:]
s+=r'''
// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
type rpmCreationLogger struct {
    DummyLogger
    mu sync.Mutex
    lines []string
    dropped int
}
func (l *rpmCreationLogger) record(level, format string, values ...any) {
    line := time.Now().Format(time.RFC3339Nano)+" "+level+" "+fmt.Sprintf(format, values...)
    l.mu.Lock()
    defer l.mu.Unlock()
    if len(l.lines) < 10000 { l.lines = append(l.lines, line) } else { l.dropped++ }
}
func (l *rpmCreationLogger) Debugf(format string, values ...any) { l.record("DEBUG",format,values...) }
func (l *rpmCreationLogger) Noticef(format string, values ...any) { l.record("NOTICE",format,values...) }
func (l *rpmCreationLogger) Warnf(format string, values ...any) { l.record("WARN",format,values...) }
func (l *rpmCreationLogger) Errorf(format string, values ...any) { l.record("ERROR",format,values...) }
'''
p=out/'jetstream_batching_test.go';p.write_text(s);subprocess.run(['gofmt','-w',str(p)],check=True)
c={'source':str(base),'cases':[{'target':t,'name':f'{t}-nats-create-151','count':100,'race':True,'pattern':'^TestJetStreamAtomicBatchPublishCommitEob$/^Memory$/^Limits$/^R1$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/'+p.name}} for t in ('fedora','leap','el10')]};p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-create-151-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
