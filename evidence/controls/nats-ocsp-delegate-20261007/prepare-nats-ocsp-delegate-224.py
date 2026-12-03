# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
base=Path('work/nats-prepared-41/nats-server-2.15.0');out=Path('work/nats-ocsp-delegate-224');out.mkdir()
s=(base/'test/ocsp_peer_test.go').read_text();begin=s.index('func TestOCSPPeerBadDelegatedCAResponseSigner');end=s.index('\n}\n',begin)+3;body=s[begin:end]
old='''			s, opts := RunServerWithConfig(conf)
			defer s.Shutdown()
			nc, err := nats.Connect(fmt.Sprintf("tls://localhost:%d", opts.Port), test.opts...)'''
new='''            certificate, err := tls.LoadX509KeyPair("configs/certs/ocsp_peer/mini-ca/client1/UserA1_bundle.pem", "configs/certs/ocsp_peer/mini-ca/client1/private/UserA1_keypair.pem")
            if err != nil { t.Fatal(err) }
            leaf, err := x509.ParseCertificate(certificate.Certificate[0])
            if err != nil { t.Fatal(err) }
            observed := &ocspDelegateRejectionLogger{
                ocspRejectionLogger: ocspRejectionLogger{rejected: make(chan string, 1)},
                subject: certidp.GetSubjectDNForm(leaf), invalidDelegate: make(chan string, 1),
            }
            s, opts := RunServerWithConfigOverrides(conf, nil, func(s *server.Server) {
                s.SetLogger(observed, true, false)
            })
            defer s.Shutdown()
            nc, err := ocspConnect(opts, fmt.Sprintf("tls://localhost:%d", opts.Port), test.opts...)'''
assert body.count(old)==1;body=body.replace(old,new)
old='''				// Error on connect was expected
				if test.err.Error() != err.Error() {
					t.Errorf("Expected error %s, got: %s", test.err, err)
				}
				return'''
new='''                // A TLS 1.3 client can complete its half of the handshake
                // before server verification rejects it. Its next write may
                // see an alert or EPIPE. Require the exact server decision and
                // this certificate's invalid-delegate finding in either case.
                deadline := time.NewTimer(time.Duration(opts.TLSTimeout * float64(time.Second)))
                defer deadline.Stop()
                select {
                case <-observed.invalidDelegate:
                case <-deadline.C: t.Fatalf("Missing invalid-delegate decision; client error: %v", err)
                }
                select {
                case <-observed.rejected:
                case <-deadline.C: t.Fatalf("Missing OCSP connection rejection; client error: %v", err)
                }
                return'''
assert body.count(old)==1;body=body.replace(old,new)
s=s[:begin]+body+s[end:];s=s.replace('Copyright 2023-2025 The NATS Authors','Copyright 2023-2026 The NATS Authors',1)
s+=r'''
// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
// An unrelated TLS/network failure cannot satisfy the bad-delegate test.
type ocspDelegateRejectionLogger struct {
    ocspRejectionLogger
    subject string
    invalidDelegate chan string
}
func (l *ocspDelegateRejectionLogger) Warnf(format string, args ...any) {
    if format == certidp.MsgOCSPResponseDelegationInvalid && len(args) == 1 {
        if subject, ok := args[0].(string); ok && subject == l.subject {
            select { case l.invalidDelegate <- subject: default: }
        }
    }
}
func TestOCSPBadDelegateRejectionObserverScope(t *testing.T) {
    observed := &ocspDelegateRejectionLogger{
        ocspRejectionLogger: ocspRejectionLogger{rejected: make(chan string, 1)},
        subject: "expected certificate", invalidDelegate: make(chan string, 1),
    }
    observed.Warnf(certidp.MsgOCSPResponseDelegationInvalid, "another certificate")
    observed.Warnf(certidp.MsgOCSPResponseDelegationInvalid, 7)
    observed.Warnf(certidp.MsgOCSPResponseDelegationInvalid)
    observed.Warnf(certidp.MsgOCSPResponseDelegationInvalid, observed.subject, "extra")
    observed.Warnf("other failure: %s", observed.subject)
    observed.Errorf("client - TLS handshake error: %v%s", io.EOF, "")
    select { case <-observed.invalidDelegate: t.Fatal("unrelated delegate event accepted"); default: }
    select { case <-observed.rejected: t.Fatal("unrelated TLS failure accepted"); default: }
    observed.Warnf(certidp.MsgOCSPResponseDelegationInvalid, observed.subject)
    observed.Warnf(certidp.MsgOCSPResponseDelegationInvalid, observed.subject) // Never block the server logger.
    select { case subject := <-observed.invalidDelegate:
        if subject != observed.subject { t.Fatal(subject) }
    default: t.Fatal("missing exact delegate event") }
    select { case <-observed.rejected: t.Fatal("delegate finding alone implies no connection rejection"); default: }
    observed.Errorf("client - TLS handshake error: %v%s", errors.New(certidp.MsgTLSClientRejectConnection), "")
    select { case reason := <-observed.rejected:
        if reason != certidp.MsgTLSClientRejectConnection { t.Fatal(reason) }
    default: t.Fatal("missing exact connection rejection") }
}
'''
(out/'ocsp_peer_test.go').write_text(s)
a=s.index('func TestOCSPPeerBadDelegatedCAResponseSigner');b=s.index('\n}\n',a)+3
body=s[a:b];assert body.count('ocsp_peer: true')==1
(out/'negative-ocsp_peer_test.go').write_text(s[:a]+body.replace('ocsp_peer: true','ocsp_peer: false')+s[b:])
subprocess.run(['gofmt','-w',*[str(p) for p in out.glob('*.go')]],check=True)
cases=[]
for target in ['fedora','leap','el10']:
 for mode in ['fixed','negative']:
  cases.append(dict(name=f'{target}-nats-ocsp-delegate-224-{mode}',target=target,sublist=str(base/'server/sublist.go'),overlays={str(out/(('negative-' if mode=='negative' else '')+'ocsp_peer_test.go')):'test/ocsp_peer_test.go'},package='./test',race=True,count=40 if mode=='fixed' else 1,pattern='^(TestOCSPPeerBadDelegatedCAResponseSigner|TestOCSPBadDelegateRejectionObserverScope|TestOCSPPostHandshakeRejection|TestOCSPRejectionObserverScope)$'))
(out/'config.json').write_text(json.dumps(dict(source=str(base),workers=3,cases=cases),indent=2)+'\n')
