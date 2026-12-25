#!/usr/bin/env python3
"""Parse all ontology Turtle files, and fail on a syntax error or when there is no file.

First the check runs on a built-in folder with one good file and one broken file, and on an
empty folder. It must report both.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from rdflib import Graph

ROOT = Path(__file__).resolve().parents[1]


def parse_all(base: Path) -> tuple[list[str], list[str]]:
    """Return the files under base/ontology/ that parse, and the problems."""
    good, problems = [], []
    for path in sorted((base / "ontology").rglob("*.ttl")):
        name = path.relative_to(base).as_posix()
        try:
            Graph().parse(path, format="turtle")
            good.append(name)
        except Exception as error:  # rdflib raises more than one type for a file that it cannot read
            problems.append(f"FAIL {name}: {error}")
    if not good and not problems:
        problems.append("FAIL found no Turtle file under ontology/")
    return good, problems


def self_test() -> bool:
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        empty = parse_all(base)
        (base / "ontology" / "modules").mkdir(parents=True)
        (base / "ontology" / "good.ttl").write_text("<http://example.org/a> a <http://example.org/B> .", encoding="utf-8")
        (base / "ontology" / "modules" / "bad.ttl").write_text("<http://example.org/a> a .", encoding="utf-8")
        good, problems = parse_all(base)
    return (
        empty == ([], ["FAIL found no Turtle file under ontology/"])
        and good == ["ontology/good.ttl"]
        and len(problems) == 1
        and problems[0].startswith("FAIL ontology/modules/bad.ttl")
    )


def main() -> int:
    if not self_test():
        print("The check failed its own fixture, so its result cannot be trusted.")
        return 1
    good, problems = parse_all(ROOT)
    for name in good:
        print(f"OK {name}")
    if problems:
        print("\n".join(problems))
        return 1
    print(f"Ontology files parsed: {len(good)} Turtle files under ontology/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
