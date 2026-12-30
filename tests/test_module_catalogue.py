# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
import gzip
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import catalogue_archive as archive
from download_catalogue import download
from module_catalogue import generate
sys.path.pop(0)

BINARY = "usr/lib64/qore-modules/3.0.0/freetds-api-2.4.qmod"
DOC = "usr/share/qore/metadata/freetds/QC_Foo.meta.json"
META = b'{"schema_version":"1.3"}'


def tar(items):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w") as stream:
        for path, body in items:
            info = tarfile.TarInfo(path)
            info.size = len(body)
            stream.addfile(info, io.BytesIO(body))
    return output.getvalue()


def rpm(items, links=1):
    def entry(path, body):
        name = path.encode() + b"\0"
        fields = [0, 0o100644, 0, 0, links, 0, len(body), 0, 0, 0, 0, len(name), 0]
        record = b"070701" + b"".join(b"%08x" % x for x in fields) + name
        return record + bytes(-len(record) % 4) + body + bytes(-len(body) % 4)

    header = struct.pack(">8sII", b"\x8e\xad\xe8\x01", 0, 0)
    payload = b"".join(entry(*pair) for pair in items + [("TRAILER!!!", b"")])
    return b"\xed\xab\xee\xdb" + bytes(92) + header * 2 + gzip.compress(payload)


class CatalogueTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.targets = []
        self.target = self.add_target("ubuntu", "amd64", True)

    def add_target(self, name, arch, complete):
        target = dict(target=name, system=name, release="1", architecture=arch,
                      channel="test", complete=complete, packages=[])
        self.targets.append(target)
        return target

    def add(self, name, data, kind="tar", bundled=False):
        digest = hashlib.sha256(data).hexdigest()
        (self.root / digest).write_bytes(data)
        item = dict(package=name, digest=digest, architecture="amd64", version="1.0-1",
                    format=kind, bundled=bundled)
        self.target["packages"].append(item)
        return item

    def catalogue(self, *receipts):
        path = self.root / "snapshot.json"
        path.write_text(json.dumps(dict(schema=1, targets=self.targets)))
        return generate(path, self.root, map(json.dumps, receipts))

    def row(self, *receipts):
        return self.catalogue(*receipts)["targets"][0]["modules"][0]

    def test_split_packages_and_coverage(self):
        self.add("qore-doc", tar([(DOC, META)]))
        self.add("qore-sybase-module", tar([(BINARY, b"binary")]))
        self.add_target("freebsd", "aarch64", False)
        self.add_target("fedora", "x86_64", True)
        result = self.catalogue()
        self.assertEqual(self.catalogue(), result)
        rows = [t["modules"][0] for t in result["targets"]]
        self.assertEqual([r["state"] for r in rows], ["unavailable", "unknown", "package"])
        self.assertEqual(rows[2]["module"], "freetds")
        self.assertEqual(rows[2]["package"], "qore-sybase-module")
        self.assertTrue(rows[2]["metadata"])
        self.assertEqual(rows[2]["tested"], "unknown")

    def test_qm_and_bundled(self):
        self.add("qore-stdlib", rpm([
            ("usr/share/qore/metadata/core-qlib/Thing.qc.meta.json", META),
            ("usr/share/qore/metadata/core-qlib/Client.qm.meta.json", META),
            ("usr/share/qore-modules/3.0/Client/Client.qm", b"source")]), "rpm", True)
        rows = self.catalogue()["targets"][0]["modules"]
        self.assertEqual([r["module"] for r in rows], ["Client"])
        self.assertEqual(rows[0]["state"], "bundled")
        self.assertTrue(rows[0]["metadata"])

    def test_rpm_metadata_hardlinks(self):
        items = [(DOC, b""), ("usr/share/qore/metadata/more/File.meta.json", META)]
        self.add("docs", rpm(items, links=2), "rpm")
        self.add("driver", tar([(BINARY, b"native")]))
        self.assertTrue(self.row()["metadata"])
        bad = rpm(items[:1], links=2)
        with self.assertRaisesRegex(ValueError, "missing metadata"):
            archive.inspect_package(io.BufferedReader(io.BytesIO(bad)), "rpm")

    def test_ports_prefixes(self):
        for prefix in ("opt/local", "usr/local"):
            name = prefix + "/lib/qore-modules/freetds-api-2.4.qmod"
            with self.subTest(prefix=prefix):
                data = io.BufferedReader(io.BytesIO(tar([(name, b"abc")])))
                self.assertEqual(archive.inspect_package(data, "pkg"), ({"freetds"}, set()))

    def test_class_fragments_do_not_create_modules(self):
        self.add("qore-vss-module", tar([
            ("usr/share/qore/metadata/vss/VssNode.qc.meta.json", META),
            ("usr/share/qore/metadata/vss/VssLoader.qm.meta.json", META),
            ("usr/share/qore-modules/VssLoader/VssLoader.qm", b"source")]))
        rows = self.catalogue()["targets"][0]["modules"]
        self.assertEqual([row["module"] for row in rows], ["VssLoader"])
        self.assertTrue(rows[0]["metadata"])

    def test_no_guessing(self):
        self.add("docs", tar([(DOC, META)]))
        self.assertEqual(self.row()["reason"], "metadata-only")
        for name in ("provider-a", "provider-b"):
            self.add(name, tar([(BINARY, name.encode())]))
        self.assertEqual(self.row()["reason"], "ambiguous")
        self.assertNotIn("package", self.row())

    def test_compiled_package_requires_matching_sources(self):
        self.add("common", tar([("usr/share/qore-modules/Demo/Demo.qm", b"source")]))
        compiled = self.add("binary", tar([("usr/lib/qore-modules/Demo/Demo.qmod", b"compiled")]))
        self.assertEqual(self.row()["reason"], "ambiguous")
        compiled["requires_exact"] = {"common": "1.0-1"}
        self.assertEqual(self.row()["package"], "binary")
        compiled["requires_exact"] = {"common": "0.9"}
        self.assertEqual(self.row()["reason"], "ambiguous")

    def test_receipt_identity_and_history(self):
        data = gzip.compress(tar([(".PKGINFO", b"info")])) + gzip.compress(tar([(BINARY, b"abc")]))
        item = self.add("sybase", data, "apk")
        receipt = dict(target="ubuntu", module="freetds", package="sybase", version="1.0-1",
                       digest=item["digest"], date="2026-12-29", installed=True, loaded=True)
        self.assertFalse(self.row()["metadata"])
        self.assertEqual(self.row(receipt)["tested"], receipt["date"])
        for key in ("target", "module", "package", "version", "digest"):
            stale = dict(receipt, **{key: "a" * 64})
            self.assertEqual(self.row(stale)["tested"], "unknown")
        fail = dict(receipt, loaded=False)
        self.assertEqual(self.row(fail, receipt)["tested"], "failed")
        self.assertEqual(self.row(dict(receipt, date="2026-12-30"), fail)["tested"], "2026-12-30")
        for bad in (dict(receipt, installed=1), dict(receipt, date="2026-02-31")):
            with self.assertRaises(ValueError):
                self.row(bad)

    def test_deb(self):
        data = gzip.compress(tar([("./" + BINARY, b"native")]))
        header = b"data.tar.gz".ljust(48) + str(len(data)).encode().ljust(10) + b"`\n"
        self.add("odd-name", b"!<arch>\n" + header + data, "deb")
        self.assertEqual(self.row()["module"], "freetds")

    def test_reject_bad_inputs(self):
        item = self.add("good", tar([(BINARY, b"x")]))
        for field, value in (("architecture", "arm64"), ("digest", "bad"), ("bundled", "false"),
                             ("package", "--option"), ("package", "cmd;foo"), ("package", "x\n")):
            with self.subTest(field=field), patch.dict(item, {field: value}), self.assertRaises(ValueError):
                self.catalogue()
        (self.root / item["digest"]).write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.catalogue()

    def test_archive_limits(self):
        for name in ("../escape", "/absolute", "a/../b", "x" * 1025):
            with self.subTest(name=name), self.assertRaises(ValueError):
                archive.inspect_package(io.BufferedReader(io.BytesIO(tar([(name, b"x")]))), "tar")
        data = tar([(BINARY, b"abc"), (DOC, META)])
        for limit in ("MAX_MEMBER", "MAX_MEMBERS", "MAX_METADATA", "MAX_TOTAL"):
            with patch.object(archive, limit, 1), self.assertRaises(ValueError):
                archive.inspect_package(io.BufferedReader(io.BytesIO(data)), "tar")
        for bad in (tar([(DOC, b"{}")]), tar([(DOC, META)] * 2), b"x" * 512):
            with self.assertRaises(ValueError):
                archive.inspect_package(io.BufferedReader(io.BytesIO(bad)), "tar")

    def test_download(self):
        url = "https://example.invalid/pkg"
        item = {"url": url, "digest": hashlib.sha256(b"ok").hexdigest()}
        for data in (b"wrong", b"ok"):
            response = io.BytesIO(data)
            response.url = url
            with patch("urllib.request.urlopen", return_value=response):
                if data == b"ok":
                    download(item, self.root)
                else:
                    with self.assertRaises(ValueError):
                        download(item, self.root)
                    self.assertFalse(list(self.root.iterdir()))
        self.assertEqual((self.root / item["digest"]).read_bytes(), b"ok")
