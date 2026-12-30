#!/usr/bin/env python3
# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
"""Fetch only the explicitly pinned artifacts in a trusted snapshot."""
import argparse
import hashlib
from pathlib import Path
import tempfile
import urllib.parse
import urllib.request

from module_catalogue import MAX_PACKAGE, require, snapshot


def download(item, cache):
    dest = cache / item["digest"]
    if dest.exists():
        with dest.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == dest.name, "bad cached digest")
        return
    url = item["url"]
    require(urllib.parse.urlsplit(url).scheme == "https", "expected HTTPS")
    with tempfile.TemporaryDirectory(dir=cache) as tmp, (Path(tmp) / "part").open("wb") as out:
        digest = hashlib.sha256()
        with urllib.request.urlopen(url, timeout=60) as response:
            require(urllib.parse.urlsplit(response.url).scheme == "https", "insecure redirect")
            while chunk := response.read(1024 ** 2):
                require(out.tell() + len(chunk) <= MAX_PACKAGE, "oversize package")
                digest.update(chunk)
                out.write(chunk)
        require(digest.hexdigest() == dest.name, "download digest mismatch")
        out.close()
        Path(out.name).replace(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("cache", type=Path)
    args = parser.parse_args()
    data, _ = snapshot(args.snapshot)
    args.cache.mkdir(parents=True, exist_ok=True)
    for target in data["targets"]:
        for package in target["packages"]:
            download(package, args.cache)
