#!/usr/bin/env python3
"""Fail the build when a released smn term disappears or changes its kind.

Data outside this repository uses the terms that a release published, so a
term that vanishes, or that turns from a class into a concept, breaks that data
without a message. This check reads every committed docs/releases/<version>/smn.ttl
in version order, then the default build as it is now
(ontology/salmon-domain-ontology.ttl and the modules it imports), which is what
the next release will publish. Each step at which a published term is gone, or
has another kind, needs a row in ontology/released-term-changes.csv.

A term is an smn: IRI with an rdf:type, other than the IRI of an ontology or a
module. Its kind is class, object property, datatype property, annotation
property, concept, scheme or collection. Adding a term needs no row, and
neither does marking one owl:deprecated true, because it is still there.

The columns of the file are:

  term         the released term, such as smn:EscapementMeasurement
  change       "removed", or the old and new kind, such as "class to concept"
  release      the first release with the change; for a change that no release
               has yet, the version of the release that will carry it
  replacement  for a removed term, an smn: term that this release or a later
               build declares, the full http(s) IRI of a profile term
               (https://w3id.org/smn/profile/...) or of a term outside smn, or
               "none"; for a change of kind, the term itself, because its IRI
               stays

A row that is malformed, or that matches no change, is an error. Rows are
history, so a correct row stays for good, also when its replacement is removed
later, because that removal needs a row of its own.

While a release is being made, owl:versionInfo names a version that
docs/releases/ does not have yet. A row for an unreleased change must then name
that version, so that a wrong one is found before the release file is written.

Before it reads the ontology, the check runs against a built-in fixture in which
a term vanishes, a term changes kind and several rows are wrong, and it must
report exactly those.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS

from build_flat_smn_ttl import collect_import_closure, discover_local_ontology_index
from verify_term_definitions import SMN, curie

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ontology" / "salmon-domain-ontology.ttl"
RELEASES = ROOT / "docs" / "releases"
RECORDED = ROOT / "ontology" / "released-term-changes.csv"

COLUMNS = ["term", "change", "release", "replacement"]
KINDS = {
    OWL.Class: "class",
    RDFS.Class: "class",
    OWL.ObjectProperty: "object property",
    OWL.DatatypeProperty: "datatype property",
    OWL.AnnotationProperty: "annotation property",
    SKOS.Concept: "concept",
    SKOS.ConceptScheme: "scheme",
    SKOS.Collection: "collection",
}
ONTOLOGY = URIRef("https://w3id.org/smn")
PROFILES = SMN + "profile/"
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
# Stands for the release that will publish the default build as it is now.
NEXT = "next"

Terms = dict[URIRef, str]
Changes = dict[tuple[URIRef, str], tuple[str, str]]


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def published_terms(graph: Graph) -> Terms:
    """Every smn: term in the graph with its kind. An ontology or module IRI is not a term."""
    kinds: dict[URIRef, set[str]] = {}
    for term, rdf_type in graph.subject_objects(RDF.type):
        if (
            isinstance(term, URIRef)
            and str(term).startswith(SMN)
            and (term, RDF.type, OWL.Ontology) not in graph
        ):
            kinds.setdefault(term, set()).update({KINDS[rdf_type]} if rdf_type in KINDS else ())
    return {term: " and ".join(sorted(names)) or "other" for term, names in kinds.items()}


def find_changes(releases: dict[str, Terms], current: Terms) -> Changes:
    """Map each (term, release it changed in) to (what happened, last release before that)."""
    changes: Changes = {}
    last: dict[URIRef, tuple[str, str]] = {}
    removed: set[URIRef] = set()
    ordered = sorted(releases, key=version_key)
    for version, terms in [*((v, releases[v]) for v in ordered), (NEXT, current)]:
        for term, (kind, seen) in last.items():
            if term not in terms:
                if term not in removed:
                    changes[term, version] = ("removed", seen)
                    removed.add(term)
            elif terms[term] != kind:
                changes[term, version] = (f"{kind} to {terms[term]}", seen)
        for term, kind in terms.items():
            last[term] = (kind, version)
            removed.discard(term)
    return changes


def check_rows(
    lines: list[str], changes: Changes, releases: dict[str, Terms], current: Terms,
    coming: str | None,
) -> tuple[set[tuple[URIRef, str]], list[str]]:
    """Return the changes that a row records, and a problem for each row that is wrong.

    coming is the version of the release that is being made, or None when none is.
    """
    recorded: set[tuple[URIRef, str]] = set()
    problems: list[str] = []
    reader = csv.DictReader(lines)
    if reader.fieldnames != COLUMNS:
        return recorded, [f"the header must be exactly '{','.join(COLUMNS)}', not {reader.fieldnames!r}"]
    latest = max(map(version_key, releases))
    for row in reader:
        where = f"line {reader.line_num}"
        if None in row or None in row.values():
            problems.append(f"{where}: a row has exactly four fields, {', '.join(COLUMNS)}")
            continue
        name, change, release, replacement = (row[column].strip() for column in COLUMNS)
        if not name.startswith("smn:") or name == "smn:":
            problems.append(f"{where}: {name!r} is not an smn: term")
            continue
        if not VERSION.fullmatch(release):
            problems.append(f"{where}: {name} names {release!r}, which is not a release version")
            continue
        if release not in releases and version_key(release) <= latest:
            problems.append(f"{where}: {name} names release {release}, which docs/releases/ does not have")
            continue
        if release not in releases and coming not in (None, release):
            problems.append(f"{where}: {name} names release {release}, but the release being made is {coming}")
            continue
        term = URIRef(SMN + name[len("smn:"):])
        key = (term, release if release in releases else NEXT)
        if key not in changes:
            problems.append(f"{where}: stale row, {name} did not change in release {release}")
            continue
        if key in recorded:
            problems.append(f"{where}: {name} already has a row for release {release}")
            continue
        recorded.add(key)
        happened = changes[key][0]
        if change != happened:
            problems.append(f"{where}: {name} says {change!r}, but what happened is {happened!r}")
        if happened != "removed":
            if replacement != name:
                problems.append(f"{where}: {name} kept its IRI, so its replacement is {name} itself")
        elif replacement.startswith("smn:"):
            builds = [current, *(terms for version, terms in releases.items()
                                 if version_key(version) >= version_key(release))]
            if not any(URIRef(SMN + replacement[len("smn:"):]) in terms for terms in builds):
                problems.append(f"{where}: {name} names {replacement} as its replacement, which neither "
                                f"the default build nor any release from {release} on declares")
        elif replacement != "none" and (
            not re.match(r"https?://[^\s/]", replacement)
            or (replacement.startswith(SMN) and not replacement.startswith(PROFILES))
        ):
            problems.append(f"{where}: {name} needs a replacement: an smn: term, the full IRI of a "
                            f"profile term or of a term outside smn, or none, not {replacement!r}")
    return recorded, problems


PREFIXES = """
@prefix smn: <https://w3id.org/smn/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
"""
FIXTURE_RELEASES = {
    "0.10.0": """
        smn:Kept a owl:Class . smn:Retired a owl:Class . smn:Vanished a owl:Class .
        smn:Retyped a owl:Class . smn:RecordedRetype a skos:Concept .
        <https://w3id.org/smn/modules/gone> a owl:Ontology .""",
    "0.9.0": """
        smn:Kept a owl:Class . smn:Vanished a owl:Class . smn:RecordedRetype a owl:Class .
        smn:RecordedRemoval a owl:ObjectProperty .""",
}
FIXTURE_CURRENT = """
    smn:Kept a owl:Class . smn:Retired a owl:Class ; owl:deprecated true .
    smn:Retyped a skos:Concept . smn:RecordedRetype a skos:Concept . smn:New a skos:Concept ."""
# The replacement in the first row is itself gone from the current build.
FIXTURE_ROWS = """term,change,release,replacement
smn:RecordedRemoval,removed,0.10.0,smn:Vanished
smn:RecordedRetype,class to concept,0.10.0,smn:RecordedRetype"""
# Each bad row with the words its problem must contain.
FIXTURE_BAD_ROWS = {
    "smn:Kept,removed,0.10.0,none": "stale row",
    "smn:Vanished,removed,0.10.0,none": "stale row",
    "smn:Vanished,removed,0.9.5,none": "does not have",
    "smn:Vanished,removed,soon,none": "not a release version",
    "smn:Vanished,removed,0.12.0,none": "the release being made is 0.11.0",
    "smn:Vanished,removed,0.11.0,smn:Missing": "neither the default build nor",
    "smn:Vanished,removed,0.11.0,smn:RecordedRemoval": "neither the default build nor",
    "smn:Vanished,removed,0.11.0,": "needs a replacement",
    "smn:Vanished,removed,0.11.0,https://w3id.org/smn/Kept": "needs a replacement",
    "smn:Retyped,removed,0.11.0,smn:Retyped": "what happened is",
    "smn:Retyped,class to concept,0.11.0,smn:Kept": "kept its IRI",
    "smn:RecordedRemoval,removed,0.10.0,none": "already has a row",
    "Vanished,removed,0.11.0,none": "not an smn: term",
    "smn:Vanished,removed,0.11.0": "exactly four fields",
}
FIXTURE_GOOD_REPLACEMENTS = (
    "smn:New", "https://w3id.org/smn/profile/program/New", "http://example.org/New", "none"
)


def self_test() -> list[str]:
    """Run the check on the fixture and return what it got wrong, which is nothing when it works."""
    def terms(turtle: str) -> Terms:
        return published_terms(Graph().parse(data=PREFIXES + turtle, format="turtle"))

    releases = {version: terms(turtle) for version, turtle in FIXTURE_RELEASES.items()}
    current = terms(FIXTURE_CURRENT)
    changes = find_changes(releases, current)
    rows = FIXTURE_ROWS.splitlines()
    errors = []

    recorded, problems = check_rows(rows, changes, releases, current, "0.11.0")
    unrecorded = {(curie(term), version) for term, version in changes.keys() - recorded}
    if unrecorded != {("smn:Vanished", NEXT), ("smn:Retyped", NEXT)}:
        errors.append(f"reported {sorted(unrecorded)} as changed with no row, "
                      "expected smn:Vanished and smn:Retyped")
    if problems:
        errors.append(f"reported correct rows: {problems}")

    for bad_row, expected in FIXTURE_BAD_ROWS.items():
        _, problems = check_rows([*rows, bad_row], changes, releases, current, "0.11.0")
        if len(problems) != 1 or expected not in problems[0]:
            errors.append(f"the row {bad_row!r} gave {problems}, expected one problem with {expected!r}")

    for replacement in FIXTURE_GOOD_REPLACEMENTS:
        for coming in (None, "0.11.0"):
            good = [*rows, f"smn:Vanished,removed,0.11.0,{replacement}",
                    "smn:Retyped,class to concept,0.11.0,smn:Retyped"]
            recorded, problems = check_rows(good, changes, releases, current, coming)
            if recorded != changes.keys() or problems:
                errors.append(f"with the replacement {replacement}, still reported problems after "
                              f"every change had a correct row: {problems}")
    return errors


def main() -> int:
    errors = self_test()
    if errors:
        print("The released term check failed its own fixture, so its verdict "
              "on the ontology cannot be trusted:")
        for error in errors:
            print(f"  {error}")
        return 1

    releases: dict[str, Terms] = {}
    for folder in sorted(path for path in RELEASES.glob("*") if path.is_dir()):
        path = folder / "smn.ttl"
        if not VERSION.fullmatch(folder.name) or not path.exists():
            print(f"{folder.relative_to(ROOT).as_posix()}/ is not a release: it needs a name "
                  "such as 0.0.5 and an smn.ttl file.")
            return 1
        releases[folder.name] = published_terms(Graph().parse(path, format="turtle"))
    build = collect_import_closure(SOURCE, discover_local_ontology_index())[0]
    current = published_terms(build)
    version = str(build.value(ONTOLOGY, OWL.versionInfo))
    coming = None if version in releases else version

    published = {term for terms in releases.values() for term in terms}
    if not published or not current:
        print(f"Found {len(published)} terms in {len(releases)} release files and {len(current)} in "
              "the default build. The check is not reading what it thinks it is, so it cannot pass.")
        return 1

    changes = find_changes(releases, current)
    recorded_path = RECORDED.relative_to(ROOT).as_posix()
    lines = RECORDED.read_text(encoding="utf-8").splitlines() if RECORDED.exists() else []
    recorded, problems = check_rows(lines, changes, releases, current, coming)
    unrecorded = sorted(changes.keys() - recorded, key=lambda key: (str(key[0]), key[1]))

    if unrecorded or problems:
        print("Released term check failed.")
        if unrecorded:
            print(f"\nReleased terms that are gone or changed kind, with no row in {recorded_path}: "
                  f"{len(unrecorded)}")
            print("Outside data may use them. Restore the term (to retire it, mark it "
                  "owl:deprecated true), or add a row that records the change.")
            for term, version in unrecorded:
                happened, seen = changes[term, version]
                now = "the default build" if version == NEXT else f"release {version}"
                print(f"  {curie(term)}: {happened} in {now}, last published before that in release {seen}")
        if problems:
            print(f"\nWrong rows in {recorded_path}: {len(problems)}")
            for problem in problems:
                print(f"  {problem}")
        return 1

    gone = sum(happened == "removed" for happened, _ in changes.values())
    print(f"Released terms verified: {len(published)} terms published in {len(releases)} releases, "
          f"compared with {len(current)} in the default build; {gone} removed and "
          f"{len(changes) - gone} changed kind, all recorded in {recorded_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
