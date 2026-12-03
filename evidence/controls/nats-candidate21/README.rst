NATS candidate 21 diagnostic controls
====================================

Copyright 2026 Qore Technologies, s.r.o.

These patches are diagnostic inputs, excluded from the RPM recipe. Apply each
to a separate copy of the fully prepared candidate-21 source, using
``patch -p1 --fuzz=0``. The manifest records patch and resulting file digests;
the qualification evidence records the pinned distribution images and logs.
Use Go 1.26, the supplied vendor tree, ``GOTOOLCHAIN=local GOPROXY=off
GOSUMDB=off GOFLAGS=-mod=vendor GOMAXPROCS=2`` and an isolated local interface.

Run the following server-package selections with ``go test -v -short -count=1
-timeout=20m -run PATTERN ./server``. Add ``-race`` except for performance
controls, whose upstream files explicitly exclude race builds.

* ``storage-before-fix.patch``: ``^TestFileStoreConsumerStopJoinsWriter$`` must
  fail because shutdown returns before a held writer completes. The unmodified
  candidate includes this regression plus shutdown-before-worker-start coverage.
* ``consumer-move-original.patch``: the scale/move test must fail with
  ``original state assertion completed before moved consumer leadership``.
  ``consumer-move-completion.patch`` runs the same held startup and must pass.
  Both select ``^TestJetStreamClusterConsumerReplicasAfterScaleMoveConsumer$``.
  This proves the missing startup precondition; it does not reproduce the
  original natural context-deadline failure's exact scheduling site.
* ``delete-slow-algorithm.patch``: select
  ``^TestNoRaceJetStreamDeleteConsumerWithInterestStreamAndHighSeqs$``. Restoring
  unnecessary sequence scanning must exceed the unchanged 100x bound.
* ``reverse-slow-algorithm.patch``: select
  ``^TestNoRaceStoreReverseWalkWithDeletesPerf$``. Restoring linear reads must
  fail the unchanged reverse-walk improvement assertion.
* ``benchmark-error.patch``: use the deletion selection above. A deliberately
  failed benchmark must fail the enclosing test as well.
* ``fixture-lifetime-before-fix.patch`` and ``fixture-lifetime-fixed.patch``:
  select ``^TestLeafNodeIsolatedLeafSubjectPropagation``. The former detects
  twelve unclosed clients; the latter must pass. Cleanup still closes detected
  clients after reporting the failure so the control does not leak resources.

The real-TLS handshake budget control ships as
``TestOCSPClientHandshakeBudget`` in ``./test``. It uses virtual time, validates
the fixture certificate chain and checks both successful and rejected budgets.
The standalone Linux RSS counter control is in ``../nats-rss/counter-control.py``.
