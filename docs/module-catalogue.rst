Published module catalogue
==========================

Use Python 3.14 for standard-library Zstandard support. The generator is
offline. It scans package files without installing anything, extracting
files to disk or running package scripts. Its output is one JSON document
described by ``module-catalogue.schema.json``. The source pins in the
repository's ``catalog.json`` describe a different stage of packaging.

Preparing a snapshot
--------------------

The publisher supplies a trusted JSON snapshot for the releases and
architectures being advertised. Resolve each target against an authenticated
repository index, selecting one version of each relevant binary package.
Use the published package name verbatim. Keep architecture-independent
packages where applicable. Use the SHA-256 of the entire package file in
lowercase hex. Record whether the package belongs to the default Qore
installation in ``bundled``. Set ``complete`` only after covering all runtime
packages for that target, including the standard library and split packages.
Keep it false for a sample, a partially indexed repository or a target
without published binaries. Give each channel/release/architecture tuple
a stable unique target ID. An optional ``modules`` array supplies names from
a snapshot inventory that may be absent from every archive.

Example shape with an invented artifact::

  {
    "schema": 1,
    "modules": ["Example"],
    "targets": [{
      "target": "fedora-44-x86_64-testing",
      "system": "fedora", "release": "44", "architecture": "x86_64",
      "channel": "testing", "complete": false,
      "packages": [{
        "package": "qore-example-module", "version": "1.0-1",
        "architecture": "x86_64", "bundled": false, "format": "rpm",
        "digest": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
        "url": "https://example.invalid/example.rpm"
      }]
    }]
  }

Use Debian Packages records and deb payloads, RPM primary records and
newc payloads, or APKINDEX and APK v2 archives. For FreeBSD pkg and
MacPorts use built tar archives. A port recipe alone gives no package
evidence. Supported format values are ``deb``, ``rpm``, ``apk``, ``pkg``,
``tbz2`` and ``tar``. Repository discovery, signature verification and
converting native indexes to this normalized input belong to the publisher.

Running
-------

Use a private cache. The optional helper fetches the snapshot's HTTPS
URLs, checks digests and stores each file under its digest. Omit URLs if
supplying the cache directly. The generator verifies each digest again::

  python3 tools/download_catalogue.py snapshot.json cache
  python3 tools/module_catalogue.py snapshot.json cache > catalogue.json
  python3 tools/module_catalogue.py snapshot.json cache --receipts results.jsonl > tested.json
  python3 -m unittest discover -s tests -p test_module_catalogue.py

Only use output from a successful run. Input errors, missing archives and
digest mismatches stop generation. Each package is limited to 1 GiB on
disk, 4 GiB decoded, 100,000 members, 1 GiB per file, 16 MiB per metadata
record and 1,024 bytes per member path. The reader verifies RPM metadata hard links by device and inode. It never follows filesystem links. Run with the
usual job memory and CPU limits as decompressor buffers also consume memory.

Evidence and qualification
--------------------------

The sorted matrix covers the union of discovered and inventory modules.
A regular ``.qm`` or ``.qmod`` in a Qore module directory identifies the
provider, including versioned native drivers such as
``freetds-api-2.4.qmod``. Metadata under ``share/qore/metadata`` supplies
documentation evidence across packages of the same target. Class
fragments do not define modules. A pure C++ driver can have
``metadata`` false. Package names must match the token pattern in the
schema. Consumers must also validate names before use. The catalogue
contains no installation commands.

When one package ships a compiled module and requires a separate source
package, copy unconditional exact-version dependencies from the package
index into the optional package field ``requires_exact``, for example
``{"qore-v8-module-common": "2.1-1"}``. Select the unique package that
directly requires every other matching provider at its listed version.
Leave unrelated, mismatched and circular alternatives ambiguous.

A single provider gives ``bundled`` or ``package``. Conflicting providers,
documentation alone and incomplete coverage give ``unknown`` with a reason.
Only a complete target can report ``unavailable``. The snapshot field is
the SHA-256 of the input JSON bytes.

Each optional UTF-8 JSON Lines receipt records an actual install and load
check. For example, a single line for the invented artifact would be::

  {"target":"fedora-44-x86_64-testing","package":"qore-example-module","version":"1.0-1","digest":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","module":"Example","installed":true,"loaded":true,"date":"2026-12-30"}

Match all five identity fields exactly. The latest matching day wins and
a failure takes precedence on a tie. The ``tested`` field holds the ISO
date of a pass, ``failed`` for a failed check or ``unknown`` without a match.
Only a dated pass qualifies a provider. The website and MCP client own
presentation. A partial catalogue is useful for interface tests only.
