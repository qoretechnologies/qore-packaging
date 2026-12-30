# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
"""Read regular files from verified packages. Never unpack to the filesystem."""
import bz2
import gzip
import io
import json
import lzma
import re
import stat
import struct
import tarfile

MIB = 1024 ** 2
MAX_PACKAGE = 1024 * MIB
MAX_TOTAL = 4096 * MIB
MAX_MEMBER = 1024 * MIB
MAX_METADATA = 16 * MIB
MAX_MEMBERS = 100_000
MAX_PATH = 1024
MODULE = r"[A-Za-z_][A-Za-z0-9_+-]{0,127}"
PREFIX = r"(?:usr(?:/local)?|opt/local)/"
META = re.compile(PREFIX + r"share/qore/metadata/([^/]+)/([^/]+)\.meta\.json")
PAYLOAD = re.compile(PREFIX + r"(?:share|lib64|lib(?:/[\w.-]+)?)/qore-modules/"
                     r"(?:[0-9.]+/)?(?:([^/]+)/)?([^/]+)\.(qm|qmod)")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def take(stream, size):
    data = stream.read(size)
    require(len(data) == size, "truncated archive")
    return data


def skip(stream, size):
    while size:
        chunk = min(size, MIB)
        take(stream, chunk)
        size -= chunk


class ArMember(io.RawIOBase):
    def __init__(self, stream, length):
        self.stream = stream
        self.left = length

    def readable(self):
        return True

    def readinto(self, buf):
        size = min(len(buf), self.left)
        buf[:size] = take(self.stream, size)
        self.left -= size
        return size


def deb_data(stream):
    require(take(stream, 8) == b"!<arch>\n", "bad deb header")
    for _ in range(16):
        header = take(stream, 60)
        size = int(header[48:58])
        require(header[-2:] == b"`\n" and 0 <= size <= MAX_PACKAGE, "bad ar member")
        if header[:16].rstrip().rstrip(b"/").split(b".")[:2] == [b"data", b"tar"]:
            return io.BufferedReader(ArMember(stream, size))
        skip(stream, size + size % 2)
    raise ValueError("missing deb data archive")


def rpm_data(stream):
    require(take(stream, 96)[:4] == b"\xed\xab\xee\xdb", "bad rpm lead")
    for signature in (True, False):
        magic, count, size = struct.unpack(">8sII", take(stream, 16))
        require(magic.startswith(b"\x8e\xad\xe8\x01"), "bad rpm header")
        length = 16 * count + size
        require(length <= 64 * MIB, "oversize rpm header")
        skip(stream, length + ((-length) % 8 if signature else 0))
    return stream


def decompress(stream):
    magic = stream.peek(6)[:6]
    if magic.startswith(b"\x1f\x8b"):
        return gzip.GzipFile(fileobj=stream)
    if magic.startswith(b"BZh"):
        return bz2.BZ2File(stream)
    if magic.startswith(b"\xfd7zXZ"):
        return lzma.LZMAFile(stream)
    if magic.startswith(b"\x28\xb5\x2f\xfd"):
        from compression import zstd
        return zstd.ZstdFile(stream)
    return stream


class Limited:
    def __init__(self, stream):
        self.stream = stream
        self.left = MAX_TOTAL

    def read(self, size):
        require(0 <= size <= min(MAX_METADATA, self.left), "archive read limit")
        data = self.stream.read(size)
        self.left -= len(data)
        return data


def cpio_files(stream):
    for _ in range(MAX_MEMBERS):
        header = take(stream, 110)
        require(header[:6] in (b"070701", b"070702"), "expected newc payload")
        mode, size, length = (int(header[i:i+8], 16) for i in (14, 54, 94))
        require(0 < length <= MAX_PATH + 1 and 0 <= size <= MAX_MEMBER, "cpio limits")
        path = take(stream, length)
        require(path.endswith(b"\0"), "unterminated cpio name")
        skip(stream, -(110 + length) % 4)
        if path == b"TRAILER!!!\0":
            return
        # RPM stores data once for a set of hard links, often at the last name.
        links = int(header[38:46], 16)
        group = (header[62:78], header[6:14]) if links > 1 else None
        offset = stream.left
        yield path[:-1].decode(), size, stream if stat.S_ISREG(mode) else None, group
        skip(stream, size + (-size) % 4 - (offset - stream.left))
    raise ValueError("too many cpio members")


class Header(tarfile.TarInfo):
    @classmethod
    def frombuf(cls, buf, encoding, errors):
        try:
            member = super().frombuf(buf, encoding, errors)
        except (tarfile.InvalidHeaderError, tarfile.TruncatedHeaderError) as exc:
            raise ValueError("invalid tar header") from exc
        # Extension bodies are read by tarfile before it returns the next file.
        if member.type in (tarfile.XHDTYPE, tarfile.XGLTYPE, tarfile.GNUTYPE_LONGNAME,
                           tarfile.GNUTYPE_LONGLINK, tarfile.SOLARIS_XHDTYPE):
            require(0 <= member.size <= 64 * 1024, "oversize extension")
        require(member.type != tarfile.GNUTYPE_SPARSE, "sparse member")
        return member


def tar_files(stream):
    # APK v2 has consecutive gzip streams for signature, control and data.
    with tarfile.open(fileobj=stream, mode="r|", ignore_zeros=True, tarinfo=Header) as archive:
        for index, member in enumerate(archive):
            require(index < MAX_MEMBERS and 0 <= member.size <= MAX_MEMBER, "tar limits")
            require(not member.issparse(), "sparse member")
            content = archive.extractfile(member) if member.isfile() else None
            yield member.name, member.size, content, None


def inspect_package(stream, kind):
    if kind == "deb":
        stream = deb_data(stream)
    elif kind == "rpm":
        rpm_data(stream)
    decoded = Limited(decompress(stream))
    files = cpio_files(decoded) if kind == "rpm" else tar_files(decoded)
    payload, metadata = set(), set()
    seen = set()
    pending, validated = set(), set()
    for path, size, content, group in files:
        require(len(path.encode()) <= MAX_PATH and not path.startswith("/")
                and ".." not in path.split("/") and "\\" not in path and "\0" not in path,
                "unsafe archive path")
        if content is None:
            continue
        path = path.removeprefix("./")
        require(path not in seen, "duplicate member")
        seen.add(path)
        match = META.fullmatch(path)
        if match:
            require(size <= MAX_METADATA, "oversize metadata")
            if group and not size:
                pending.add(group)
            else:
                record = json.loads(take(content, size))
                require(isinstance(record, dict) and record.get("schema_version"), "bad metadata")
                if group:
                    validated.add(group)
            directory, stem = match.groups()
            # A class fragment belongs to its .qm, even in a package-specific directory.
            if stem.endswith(".qc"):
                continue
            name = stem[:-3] if stem.endswith(".qm") else directory
            if name not in ("core", "core-qlib"):
                require(re.fullmatch(MODULE, name), "bad metadata module")
                metadata.add(name)
        match = PAYLOAD.fullmatch(path)
        if match:
            directory, stem, extension = match.groups()
            name = re.sub(r"-api-[0-9.]+$", "", stem) if extension == "qmod" else stem
            if (not directory or directory == name) and re.fullmatch(MODULE, name):
                payload.add(name)
    require(pending <= validated, "missing metadata hard link data")
    require(seen, "no regular files in package")
    return payload, metadata
