#!/usr/bin/env python3
"""Fail when a release folder has no MANIFEST.sha256, or the file disagrees with the folder.

metasalmon compares a release file that it downloads with MANIFEST.sha256, and it stops
when the file is not listed there. Each line is what the command sha256sum writes: 64 hex
digits, a space, a space or *, and the plain file name. `make snapshot-release` writes the
file. The page index.html, which no program reads, and hidden files are not listed.

A wrong checksum means that a release file changed after its release. Restore the file, and
do not write a new list. This check cannot see a change that writes the file and its line
together, as `make snapshot-release FORCE=1` does. The CI step "Reject a change to a released
file" sees it, because it compares a pull request with its base commit.

Before it reads the releases, the check runs on built-in wrong lists, and it must report
each of them.
"""

from __future__ import annotations

import re
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "docs" / "releases"
MANIFEST = "MANIFEST.sha256"
LINE = re.compile(r"([0-9a-f]{64}) [ *](.+)")


def find_problems(manifest: str | None, files: dict[str, bytes]) -> list[str]:
    if manifest is None:
        return [f"has no {MANIFEST}"]
    if not files:
        return ["has no release file"]
    problems, listed = [], set()
    for line in manifest.splitlines():
        match = LINE.fullmatch(line)
        if match is None:
            problems.append(f"{MANIFEST} has a line that sha256sum does not write: {line!r}")
            continue
        checksum, name = match.groups()
        listed.add(name)
        if name not in files:
            problems.append(f"{MANIFEST} lists {name}, which is not in the folder")
        elif checksum != sha256(files[name]).hexdigest():
            problems.append(f"{name} does not have the checksum in {MANIFEST}")
    return problems + [f"{MANIFEST} does not list {name}" for name in sorted(files.keys() - listed)]


def self_test() -> bool:
    files = {"smn.owl": b"owl", "smn.ttl": b"ttl"}
    good = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in files.items())
    first_line = good.splitlines(keepends=True)[0]
    return (
        find_problems(good, files) == []
        and find_problems(None, files) == ["has no MANIFEST.sha256"]
        and find_problems("", {}) == ["has no release file"]
        and find_problems(good, files | {"smn.ttl": b"changed"})
        == ["smn.ttl does not have the checksum in MANIFEST.sha256"]
        and find_problems(first_line, files) == ["MANIFEST.sha256 does not list smn.ttl"]
        and find_problems(good, {"smn.owl": b"owl"}) == ["MANIFEST.sha256 lists smn.ttl, which is not in the folder"]
        and len(find_problems(good.replace("smn.ttl", "docs/smn.ttl"), files)) == 2
        and len(find_problems(first_line + "SHA256 (smn.ttl) = " + "0" * 64, files)) == 2
    )


def main() -> int:
    if not self_test():
        print("The check failed its own fixture, so its result cannot be trusted.")
        return 1

    folders = sorted(path for path in RELEASES.glob("*") if path.is_dir())
    checked, failed = 0, False
    for folder in folders:
        path = folder / MANIFEST
        files = {
            file.name: file.read_bytes()
            for file in folder.iterdir()
            if file.name not in (MANIFEST, "index.html") and not file.name.startswith(".")
        }
        checked += len(files)
        for problem in find_problems(path.read_text(encoding="utf-8") if path.exists() else None, files):
            failed = True
            print(f"FAIL {folder.relative_to(ROOT).as_posix()}: {problem}")
    if not folders:
        print("FAIL docs/releases/ has no release folder")
        return 1
    if not failed:
        print(f"Release checksums verified: {checked} files in {len(folders)} releases agree with {MANIFEST}.")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
