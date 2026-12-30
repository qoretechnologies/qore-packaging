#!/usr/bin/env python3
# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
"""Generate the Qore provider matrix offline from a pinned package snapshot."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

from catalogue_archive import MAX_PACKAGE, MODULE, inspect_package, require

TOKEN = r"[A-Za-z0-9][A-Za-z0-9._+-]{0,127}"
KEY = ("target", "package", "version", "digest", "module")


def check_package(item):
    require(re.fullmatch(TOKEN, item["package"]), "invalid package name")
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+~:-]{0,199}", item["version"]), "invalid version")
    require(re.fullmatch(r"[a-f0-9]{64}", item["digest"]), "invalid SHA-256")


def snapshot(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    require(data["schema"] == 1 and isinstance(data["targets"], list), "invalid snapshot")
    seen = set()
    for target in data["targets"]:
        for field in ("target", "system", "release", "architecture", "channel"):
            require(re.fullmatch(TOKEN, target[field]), "invalid " + field)
        require(target["target"] not in seen, "duplicate target")
        seen.add(target["target"])
        require(type(target["complete"]) is bool and isinstance(target["packages"], list),
                "bad target coverage")
        names = set()
        for item in target["packages"]:
            check_package(item)
            require(item["package"] not in names, "select one version per package")
            names.add(item["package"])
            require(isinstance(item.get("requires_exact", {}), dict), "bad exact dependency map")
            require(item["architecture"] in (target["architecture"], "all", "noarch"),
                    "wrong architecture")
            require(item["format"] in ("tar", "apk", "deb", "rpm", "pkg", "tbz2"), "bad format")
            require(type(item["bundled"]) is bool, "missing bundle status")
    return data, hashlib.sha256(raw).hexdigest()


def receipts(lines):
    results = {}
    for line in lines:
        row = json.loads(line)
        check_package(row)
        key = tuple(row[k] for k in KEY)
        require(re.fullmatch(TOKEN, row["target"]) and re.fullmatch(MODULE, row["module"]),
                "invalid receipt key")
        require(all(type(row[k]) is bool for k in ("installed", "loaded")), "invalid result")
        date = datetime.date.fromisoformat(row["date"]).isoformat()
        require(date == row["date"], "expected YYYY-MM-DD")
        passed = row["installed"] and row["loaded"]
        # Latest result wins. A failure on the same day takes precedence.
        results[key] = max((date, not passed), results.get(key, ("", False)))
    return {key: ("failed" if failed else date) for key, (date, failed) in results.items()}


def generate(path, cache, lines=()):
    data, digest = snapshot(path)
    tests = receipts(lines)
    modules = set(data.get("modules", []))
    require(isinstance(data.get("modules", []), list) and
            all(re.fullmatch(MODULE, m) for m in modules), "invalid inventory")
    targets = []
    scans = {}
    for source in sorted(data["targets"], key=lambda t: t["target"]):
        providers = {}
        documented = set()
        for item in source["packages"]:
            sha = item["digest"]
            key = sha, item["format"]
            if key not in scans:
                with (cache / sha).open("rb") as stream:
                    require(stream.seek(0, 2) <= MAX_PACKAGE, "oversize package")
                    stream.seek(0)
                    require(hashlib.file_digest(stream, "sha256").hexdigest() == sha, "digest mismatch")
                    stream.seek(0)
                    scans[key] = inspect_package(stream, item["format"])
            payload, metadata = scans[key]
            documented.update(metadata)
            for module in payload:
                providers.setdefault(module, []).append(item)
        modules.update(documented | providers.keys())
        target = {k: source[k] for k in ("target", "system", "release", "architecture", "channel", "complete")}
        targets.append((target, providers, documented))

    for target, providers, documented in targets:
        target["modules"] = rows = []
        for module in sorted(modules):
            matches = providers.get(module, [])
            row = {"module": module, "state": "unknown", "tested": "unknown"}
            if len(matches) > 1:
                # A compiled package can pull in the corresponding source package.
                # Only collapse a split when one choice brings in every other match.
                roots = [p for p in matches if all(
                    p is other or p.get("requires_exact", {}).get(other["package"]) == other["version"]
                    for other in matches)]
                if len(roots) == 1:
                    matches = roots
            if len(matches) == 1:
                item = matches[0]
                row.update({field: item[field] for field in ("package", "version", "digest")})
                row["state"] = "bundled" if item["bundled"] else "package"
                row["metadata"] = module in documented
                key = (target["target"], row["package"], row["version"], row["digest"], module)
                row["tested"] = tests.get(key, "unknown")
            elif matches:
                row["reason"] = "ambiguous"
            elif module in documented:
                row["reason"] = "metadata-only"
            elif target["complete"]:
                row["state"] = "unavailable"
            else:
                row["reason"] = "incomplete"
            rows.append(row)
    return {"schema": 1, "snapshot": digest, "targets": [t for t, _, _ in targets]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--receipts", type=Path)
    args = parser.parse_args()
    lines = args.receipts.read_text(encoding="utf-8").splitlines() if args.receipts else ()
    print(json.dumps(generate(args.snapshot, args.cache, lines), indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, EOFError) as error:
        sys.exit(f"catalogue: {error}")
