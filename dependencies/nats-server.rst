NATS server dependency
======================

Copyright 2026 Qore Technologies, s.r.o.

Candidate 55 combines upstream 2.15.0 with 118 patches. Its complete RPM builds
pass on Fedora 44, Leap 16.0 and AlmaLinux 10, each with 10,171 passing top-level
and nested test results and 72 unchanged upstream skips. Every selected test
has a terminal result and the produced RPM hashes are verified.

Two exact expected test-log families and two historical, unreproduced stream-
creation failures remain documented for an explicit qualification decision.
Their root causes are not claimed fixed. Current assertions, request deadlines,
performance bounds and failure-context instrumentation remain unchanged. Native
OBS builds and installed server/client/module qualification remain required.
See ``evidence/nats-candidate55-full-20261008.json``.

The upstream release supplies the migration implementation qualified by 20
race-enabled reverse-migration runs per distribution. Its go.mod/go.sum are
byte-identical to the prior verified vendored input. Sources and all vendored
licenses are pinned by the dependency manifest.

The patch stack includes qualified consumer-information lifetime/startup fixes,
route-capacity and accounting corrections, storage and shutdown fixes, and
fixture changes that join the required protocol or storage event. Original
workloads and performance thresholds remain in force. The sections below
explain the latest changes and link their focused qualification evidence.

Distributed assignment response ownership retains upstream behavior. Earlier
proposals that changed its ``responded`` flag were withdrawn after they repeated
creation advisories and sourcing resets. Their synthetic controls did not
establish a real pending-request defect; see
``evidence/nats-reply-withdrawal-20261007.json``. The rejected-proposal correction
below leaves that ownership unchanged.

Metadata API readiness after restart
------------------------------------

The restart fixture joins application-level metadata leadership before creating
another stream. Restored stream and consumer leaders can already answer state
queries while the new metadata leader has not yet enabled its API handler.
A creation request sent during that interval is discarded and times out even
if metadata leadership becomes available shortly afterward.

The fixture observes real Raft traffic until metadata API leadership is ready,
preserves the original request deadline, and removes every temporary observer
on success, cancellation or failure. A controlled restart reproduces the same
delete/recreate history, 22 messages and five acknowledged deliveries while
placing stream, consumer and metadata leadership on the restarted server.
The experiment's scheduler gates are excluded from the RPM patch. The clean
patch and deterministic controls pass the race detector on Fedora, Leap and
AlmaLinux; see ``evidence/nats-meta-readiness-20261008.json``.

The replica-update fixture also joins this readiness boundary after intentionally
restarting a server and before reducing a stream from three replicas to one.
The restarted non-stream leader may also be the metadata leader; stream recovery
and message publication do not establish metadata API readiness. Paired controls
hold the real metadata callback, prove the original update is discarded, and
verify that the corrected first request succeeds while preserving all 25 ordered,
deduplicated messages. The corrected fixture passes 30 race-enabled runs
across the three distributions. See ``evidence/nats-failtracking-meta-20261008.json``
for the source identity, scheduling controls and their limits.

The extended stream-info fixture joins its consumer pull-handler interest before
the first fetch. Consumer creation replies arrive independently on the API route;
they do not prove that the randomly connected server has the pull-request
subscription on its account route. The clean fixture passes 60 race-enabled
runs, and 30 controls remove the exact interest, verify ``nats.ErrNoResponders``,
restore it, then complete the original message and replica checks. See
``evidence/nats-extended-interest-20261008.json``. No request retry or timeout
change is included.

Consumer information during metadata deletion
---------------------------------------------

A consumer leader can acknowledge deletion before the metadata leader has
applied it locally. The latter still sees the old assignment and discards an
information request in favor of a consumer leader that has already stopped.
The client ``AddConsumer`` operation begins with this information probe, so it
can time out without ever sending its creation request.

The metadata leader now retains that request until the outstanding consumer
proposals finish, then re-evaluates it through the normal bounded API queue.
A still-live consumer leader remains free to answer immediately. Retention
uses the configured information-queue limit; complete application, leadership
changes and shutdown release owned request data and accounting. Shutdown
cannot replay requests merely because stepping down Raft closes a term.
There is no retry timer, timeout change or unconditional not-found response.

A real update/delete/recreate control reproduces the timeout against the old
server and verifies five fresh consumer lifetimes with all 40 workqueue
messages preserved against the fix. Separate lifetime tests cover a live
remote consumer, copied request data, capacity rejection, partial application,
term changes, refused goroutine starts and shutdown. All 25 broader named
consumer and metadata suites also pass on each distribution. See
``evidence/nats-consumer-apply-20261008.json`` for the withdrawn immediate-error
proposal, exact controls, audit and historical reproduction limits.

MQTT storage before retained-message recovery
---------------------------------------------

The invalid-DEL recovery fixture joins valid retained-message storage before
closing its QoS0 publisher and restarting the server. Neither a successful socket
write nor PubAck for a different record on an independent NATS connection proves
that this publication has been read and stored. A controlled publisher read path
demonstrates that all those earlier operations can finish while the valid record
is absent. After release and the retained-completion join, the unchanged restart
checks recover the valid payload and reject the invalid DEL subject.

The small fixture change passes 60 clean runs and 15 ordering controls across
Fedora, Leap and AlmaLinux with the race detector. The existing runtime replay
readiness fix remains unchanged and independently necessary. See
``evidence/nats-mqtt-retained-20261008.json`` for the exact failure, control model,
source identity and qualification limits.

Stream creation rejected during a metadata leader transfer
----------------------------------------------------------

The metadata term can change after a stream-create request passes its API
leadership check. If Raft rejects the proposal, there is no assignment that can
reply later. The handler now returns the existing cluster-unavailable error
(code 503, JetStream error 10008), allowing the caller to handle the failure
immediately. It records no inflight assignment for a rejected proposal.

A real request/leader-transfer control reproduces the old 30-second timeout on
all three distributions. The permanent regression gates entry to the real Raft
implementation, checks the exact error and absence of rejected state, and
verifies a fresh request after API leadership recovers. All 138 race-enabled
results from the focused controls and 17 broader suites pass, as do the three
full 250-stream publication, snapshot and rolling-restart tests.

This does not establish the exact interleaving of the earlier untraced creation
timeouts or guarantee transparent completion through failover. Those release
gates remain open. See ``evidence/nats-create-rejection-20261008.json`` for the
source, audit, negative controls and qualification limits.

Sparse memory-store delivery
----------------------------

Literal filtered delivery previously scanned every sequence between a subject's
first and last message. Four messages separated by two million unrelated messages
therefore required two million map lookups. Profiles limited to the delivery
benchmark attribute 62–75% of sampled CPU to this scan.

Memory-store subjects now retain a compressed sequence index after first growing
beyond one message. Insertions and removals update it under the existing store
mutex; literal delivery seeks the next matching sequence through the AVL tree.
Existing lazy bounds, external subject-state results and wildcard semantics are
preserved. Purge, reset and final subject deletion release the associated index.
Sequence-set range comparisons also avoid unsigned overflow in the final uint64
block; the original fails the maximum-sequence regression on all three targets.

All 975 focused results pass on Fedora, Leap and AlmaLinux, including 948 under
the race detector. The original sparse workload and 500 ms bound remain in force;
memory delivery measures 61–79 microseconds per operation in these runs. Storage
controls measure allocation increases of approximately 0.08%, 1.3% and 5.5% for
10,000 messages across one, 16 and 10,000 subjects respectively. Their three-sample
medians show no throughput regression, but do not cover every workload or native
architecture. See ``evidence/nats-sparse-index-20261008.json`` for controls, source,
audit, exact measurements and limits. Full combined RPM/native and installed
qualification remains required.

Stream-creation failure context
-------------------------------

The atomic-batch and 250-stream restart tests now record bounded real API
callback entry/return and existing server diagnostics during creation. A failed
test also records assignment and Raft state under the owning locks. Original
callbacks and logging are restored after creation and during failure cleanup.
The observer changes no request result, timeout, retry policy or workload.
Snapshots are per-server observations, not an atomic cluster snapshot or proof
that a reply reached its client.

All 54 final focused results pass across the three distributions, including
51 race-enabled results and each complete 250-stream restart workload. Earlier
controls passed another 156 results. These controls qualify the observer; they
do not establish the cause of the historical untraced creation timeouts. The
complete combined build must still pass, and any new failure retains context
for diagnosis. See ``evidence/nats-create-diagnostics-20261008.json``.

Multiple-filter setup publication
---------------------------------

The multiple-filter last-per-subject test now joins the existing event-driven
stream route-interest check before publishing its six setup messages. The
stream-creation API reply travels independently from subscription propagation
to the randomly selected client server. Without that ordering the first
publication can correctly receive ``no responders`` before interest arrives.
Production behavior, request deadlines, message counts and consumer assertions
are unchanged.

All 90 focused race-enabled runs pass on Fedora, Leap and AlmaLinux. Thirty
controls temporarily remove the relevant subscription, reproduce the exact
error and restore it before completing the full fixture. These controls model
the ordering boundary; they are not a trace of the original failed schedule.
Candidate 53 exposed this fixture ordering; candidate 54 includes the
correction and still requires complete RPM/native qualification.

Committed peer-removal restart
------------------------------

The in-memory Raft restart fixture now joins committed removal through the
existing application-progress notification before stopping the leader. Its old
peer-count predicate observed speculative membership; the durable peer file
still contained three peers until commit. The two-second budget and post-restart
assertions are unchanged. No production source changes are added.

All 300 focused top-level results pass with the race detector across Fedora,
Leap and AlmaLinux. The manual-node control proves that the old count predicate
succeeds while the durable file still contains three peers, then drives the real
commit path and verifies that exactly two peers are persisted. Observer controls
cover unknown, speculative, still-present, pending, committed, closed and occupied
observer states. Existing truncation and progress-notification tests also pass.
Candidate 55 includes this correction and the multiple-filter setup correction;
the complete three-distribution RPM matrix passes. Native and installed-package
qualification remain required.
