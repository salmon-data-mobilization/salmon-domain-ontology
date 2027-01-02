#!/usr/bin/env python3
"""Fail when a superclass IRI asserted in modules is neither declared nor vendored.

The defect (hub queue B-143). A module may assert `smn:X rdfs:subClassOf ns:Y`
where nothing anywhere in this repository says what `ns:Y` is. Nothing in the
build noticed: `sosa:Property` sat under `smn:Characteristic` from 2026-08-10
to 2026-09-14, with the whole characteristic hierarchy hanging off an IRI that
SOSA does not publish, through every CI run in between.

**The reasoner is not this check and must never be offered as one.** ELK reads
an un-axiomatised IRI as a class about which nothing is known. Nothing is
entailed, nothing contradicts, the closure stays consistent, no class is
unsatisfiable, and `make verify-reasoner` passes. That is precisely how the
`sosa:Property` case survived a month of green builds. A reasoner answers "do
these axioms contradict each other"; this script answers "does this name refer
to anything", and no amount of reasoning turns the second question into the
first.

## What "declared" means here

An IRI is **declared** when some file in `ontology/modules/` or
`ontology/imports/` carries a class-declaration axiom for it: `rdf:type
owl:Class`, `rdf:type rdfs:Class`, or `rdf:type owl:DeprecatedClass`. Nothing
else counts, and one exclusion is the entire point: an IRI that appears only
as the *object* of an `rdfs:subClassOf` is not declared by that appearance.
That is the defect, not evidence against it.

Declarations are read from the union of `ontology/modules/` and
`ontology/imports/` because that is the set B-143 names — "declared in those
modules [or] present in a vendored import". A declaration stub in a module is
as good as a vendored file here; CONVENTIONS 5b rule 2 permits a bare stub
(`ex:Term a owl:Class .`) anywhere, so refusing to count one would contradict
the conventions this repository already enforces.

## What is checked

Every object of an `rdfs:subClassOf` triple in `ontology/modules/*.ttl`. The
three object kinds are handled explicitly rather than by falling through a
`URIRef` test:

- `URIRef` — a named superclass. Resolved against the declared set. This is
  the check.
- `BNode` — an anonymous class expression: `owl:Restriction`,
  `owl:intersectionOf` and the `rdf:List` nodes under it. It names no IRI, so
  there is nothing to resolve. Skipped, and **counted in the summary line** so
  that the skip is visible in every run rather than silent.
- `Literal` — malformed RDFS. Reported as its own failure class, because a
  literal is not a `URIRef` and would otherwise leave by the same door as a
  blank node.

## What is deliberately not checked, and why

- **Fillers inside anonymous class expressions.** An IRI in
  `owl:someValuesFrom` is a restriction filler, not an asserted superclass.
  Widening to restriction fillers is a real check and a separate one; B-143 is
  scoped to superclasses.
- **`rdfs:domain`, `rdfs:range`, `rdfs:subPropertyOf`.** Same reason. The
  first run of this script found six undeclared IRIs in domain/range position,
  including the second half of the `sosa:Property` defect, which B-107 fixed
  with the first. The rest are recorded in `docs/tech-debt.md` rather than
  gated here.
- **Whether a declaration reaches the build that uses it.** This asks only
  whether the IRI is axiomatised anywhere in what smn ships or vendors. A
  per-closure variant — module 09's declaration does not reach module 02's
  build — is strictly stronger and is a different question from B-143's.

The fixture below runs first on every invocation and is fatal: it is what
proves the gate works. It also runs the whole check on a small folder, and on an
empty one, because a check that reads no module must fail. The gate landed staged on 2026-09-15, with the IRIs that
already failed it on a recorded list; hub item B-158 resolved the last eight and
removed the list on 2026-12-22.

*Retirement of the whole script:* retires when an upstream gate run identically
by smn, gcdfo and the PSC vocabularies checks referential integrity of asserted
axioms across all three, so that this repo-local check is redundant rather than
load-bearing. Until then it stays: this repository publishes terms other
repositories re-serialize, and it is the only place the invariant is checked at
the source.
"""

from __future__ import annotations

import re
import tempfile
from collections import defaultdict
from pathlib import Path

from rdflib import BNode, Graph, Literal, OWL, RDF, RDFS, URIRef

ROOT = Path(__file__).resolve().parents[1]

# The class-declaration axioms this check accepts. owl:Class is the OWL 2 form;
# rdfs:Class is the RDFS form the vendored SOSA snapshot uses alongside it
# (`sosa:ObservableProperty a rdfs:Class, owl:Class`); owl:DeprecatedClass is
# the form a retired-but-still-referenced term carries.
DECLARATION_TYPES = {OWL.Class, RDFS.Class, OWL.DeprecatedClass}

# Built-in classes of the OWL and RDFS vocabularies. These are defined by the
# specifications rather than by anything this repository ships, so no file here
# declares them and none should. Exercised by the fixture below so the list is
# not untested.
# *Retires when:* the declared set is seeded from vendored copies of the OWL and
# RDFS vocabularies, at which point these resolve like any other IRI and this
# enumeration is deleted rather than maintained.
BUILTIN_CLASSES = {
    OWL.Thing,
    OWL.Nothing,
    RDFS.Resource,
    RDFS.Literal,
    RDFS.Datatype,
}


def _declared_in(graph: Graph) -> set[URIRef]:
    """IRIs carrying a class-declaration axiom in one graph."""
    return {
        subject
        for declaration_type in DECLARATION_TYPES
        for subject in graph.subjects(RDF.type, declaration_type)
        if isinstance(subject, URIRef)
    }


def collect_declared(paths: list[Path]) -> set[URIRef]:
    """IRIs carrying a class-declaration axiom in any of `paths`."""
    declared = set()
    for path in paths:
        graph = Graph()
        graph.parse(path, format="turtle")
        declared |= _declared_in(graph)
    return declared


def _classify(graph: Graph, declared: set[URIRef]) -> tuple[dict, list, int, int]:
    """Sort every asserted superclass in one graph into the three outcomes.

    Returns (undeclared, malformed, anonymous_count, named_count), where `undeclared`
    maps an IRI to the subjects asserting it. The module scan and the fixture both call
    this, so the fixture tests the code the gate runs and not a copy of it.
    """
    undeclared = defaultdict(set)
    malformed = []
    anonymous = 0
    named = 0
    for subject, _, obj in graph.triples((None, RDFS.subClassOf, None)):
        if isinstance(obj, BNode):
            # Anonymous class expression: restriction, intersection/union, or
            # an rdf:List node under one. Names no IRI; nothing to resolve.
            # Counted, not silently dropped.
            anonymous += 1
        elif isinstance(obj, Literal):
            malformed.append(
                f"literal in superclass position — {subject} rdfs:subClassOf {obj!r}"
            )
        elif not isinstance(obj, URIRef):
            malformed.append(
                f"unhandled superclass node kind {type(obj).__name__} — "
                f"{subject} rdfs:subClassOf {obj}"
            )
        else:
            named += 1
            if obj not in BUILTIN_CLASSES and obj not in declared:
                undeclared[str(obj)].add(str(subject))
    return undeclared, malformed, anonymous, named


def _locate(path: Path, obj: URIRef) -> str:
    """Best-effort source lines for `rdfs:subClassOf <obj>` in one file.

    rdflib carries no line information, so this re-reads the file and matches
    on the tokens Turtle could have written the object as: the full IRI in
    angle brackets, or a prefixed name built from a binding the file itself
    declares. Only text to the right of `subClassOf` is searched, so the same
    IRI in subject position on another axiom is not picked up. Reported per
    file rather than per subject, because attributing a line to one of several
    subjects sharing a superclass would be false precision; it degrades to no
    line reference rather than guessing.
    """
    text = path.read_text(encoding="utf-8")
    tokens = [f"<{obj}>"]
    for prefix, namespace in re.findall(
        r"^@prefix\s+([A-Za-z][\w.-]*)?:\s+<([^>]*)>\s*\.", text, flags=re.MULTILINE
    ):
        if namespace and str(obj).startswith(namespace):
            tokens.append(f"{prefix}:{str(obj)[len(namespace):]}")
    hits = []
    for number, line in enumerate(text.splitlines(), start=1):
        _, marker, tail = line.partition("subClassOf")
        if marker and any(token in tail for token in tokens):
            hits.append(str(number))
    return f":{','.join(hits)}" if hits else ""


def scan(module_paths: list[Path], declared: set[URIRef], base: Path) -> tuple[dict, list, int, int]:
    """Undeclared named superclasses, literal superclasses, and the bnode and IRI counts.

    Returns (undeclared, malformed, anonymous_count, named_count) where `undeclared` maps an
    IRI to the sorted list of rendered places asserting it, one per file.
    """
    by_iri = defaultdict(dict)
    malformed = []
    anonymous = 0
    named = 0
    for path in module_paths:
        graph = Graph()
        graph.parse(path, format="turtle")
        found, bad, skipped, links = _classify(graph, declared)
        for iri, subjects in found.items():
            by_iri[iri][path] = subjects
        malformed += [f"{path.relative_to(base).as_posix()}: {item}" for item in bad]
        anonymous += skipped
        named += links

    undeclared = {}
    for iri, by_path in by_iri.items():
        undeclared[iri] = [
            f"{path.relative_to(base).as_posix()}{_locate(path, URIRef(iri))}"
            f" — asserted on {', '.join(sorted(subjects))}"
            for path, subjects in sorted(by_path.items(), key=lambda kv: str(kv[0]))
        ]
    return undeclared, malformed, anonymous, named


# --- Two-direction fixture ---------------------------------------------------
#
# The demonstration B-143 asks for, run on every invocation: a
# module asserting a superclass in a foreign namespace that nothing declares
# turns the gate red, and removing that one assertion turns it green. The two
# fixtures differ by exactly the FOREIGN_ASSERTION line and nothing else, so a
# green second direction cannot be an artefact of some other edit.

_FIXTURE_PREAMBLE = """
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex: <http://example.org/fixture/> .
@prefix foreign: <http://example.org/nothing-declares-this/> .

ex:Declared a owl:Class .
ex:AlsoDeclared a owl:Class ; rdfs:subClassOf ex:Declared .

# A built-in superclass must not be reported (exercises BUILTIN_CLASSES).
ex:UnderThing a owl:Class ; rdfs:subClassOf owl:Thing .

# Anonymous class expressions must not be reported: a restriction, and an
# intersection whose rdf:List nodes are blank too.
ex:Restricted a owl:Class ; rdfs:subClassOf
  [ a owl:Restriction ; owl:onProperty ex:p ; owl:someValuesFrom ex:Declared ] .
ex:Intersected a owl:Class ; rdfs:subClassOf
  [ a owl:Class ; owl:intersectionOf ( ex:Declared ex:AlsoDeclared ) ] .

# The definitional trap: appearing only as the OBJECT of rdfs:subClassOf is not
# a declaration. ex:ObjectOnly is never typed, so asserting it as a superclass
# must be reported.
ex:Orphan a owl:Class ; rdfs:subClassOf ex:ObjectOnly .
"""

FOREIGN_ASSERTION = "ex:Broken a owl:Class ; rdfs:subClassOf foreign:Undeclared .\n"

FIXTURE_RED = _FIXTURE_PREAMBLE + FOREIGN_ASSERTION
FIXTURE_GREEN = _FIXTURE_PREAMBLE

FIXTURE_FOREIGN_IRI = "http://example.org/nothing-declares-this/Undeclared"
FIXTURE_OBJECT_ONLY_IRI = "http://example.org/fixture/ObjectOnly"


def _scan_fixture(turtle: str) -> tuple[set, list, int]:
    """Run the gate's own declaration and superclass logic over a fixture."""
    graph = Graph()
    graph.parse(data=turtle, format="turtle")
    undeclared, malformed, anonymous, _ = _classify(graph, _declared_in(graph))
    return set(undeclared), malformed, anonymous


def self_test() -> list[str]:
    """Both directions, plus the node kinds."""
    failures = []

    red, red_malformed, red_anonymous = _scan_fixture(FIXTURE_RED)
    green, _, green_anonymous = _scan_fixture(FIXTURE_GREEN)

    # Direction 1: the foreign undeclared superclass turns the gate red.
    if FIXTURE_FOREIGN_IRI not in red:
        failures.append(
            "fixture direction 1: the foreign undeclared superclass "
            f"{FIXTURE_FOREIGN_IRI} was NOT reported — the gate does not catch "
            "the defect it exists for"
        )
    # Direction 2: removing that one line turns the gate green for it.
    if FIXTURE_FOREIGN_IRI in green:
        failures.append(
            "fixture direction 2: removing the assertion did not clear "
            f"{FIXTURE_FOREIGN_IRI} — the gate reports an IRI the module no "
            "longer asserts"
        )
    # The two fixtures differ by exactly that one line.
    if FIXTURE_RED != FIXTURE_GREEN + FOREIGN_ASSERTION:
        failures.append(
            "fixture directions differ by more than the foreign assertion, so "
            "a green direction 2 would not be attributable to removing it"
        )
    # Object-only appearance is not a declaration, in both directions.
    for name, result in (("red", red), ("green", green)):
        if FIXTURE_OBJECT_ONLY_IRI not in result:
            failures.append(
                f"fixture ({name}): an IRI appearing only as the object of "
                "rdfs:subClassOf was treated as declared — that is the "
                "definition this check turns on"
            )
    # Anonymous expressions and built-ins are skipped, not reported.
    if red_anonymous != 2 or green_anonymous != 2:
        failures.append(
            "fixture: expected 2 anonymous superclass expressions (a "
            f"restriction and an intersection), saw red={red_anonymous} "
            f"green={green_anonymous}"
        )
    if any("owl#Thing" in iri for iri in red | green):
        failures.append("fixture: owl:Thing was reported; BUILTIN_CLASSES is not applied")
    if red_malformed:
        failures.append(f"fixture: unexpected malformed superclasses {red_malformed}")
    # Exactly two undeclared IRIs in red, one in green: no accidental extras.
    if red != {FIXTURE_FOREIGN_IRI, FIXTURE_OBJECT_ONLY_IRI}:
        failures.append(f"fixture (red): unexpected result set {sorted(red)}")
    if green != {FIXTURE_OBJECT_ONLY_IRI}:
        failures.append(f"fixture (green): unexpected result set {sorted(green)}")

    return failures


def self_test_folders() -> list[str]:
    """The whole check on a folder with the red fixture, on one with the import missing, and on an empty one."""
    failures = []
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        if not verify(base)[0]:
            failures.append("folders: the check passed on a folder with no module")
        for folder, turtle in (("modules", FIXTURE_RED), ("imports", "")):
            (base / "ontology" / folder).mkdir(parents=True)
            (base / "ontology" / folder / "fixture.ttl").write_text(turtle, encoding="utf-8")
        reported = "\n".join(verify(base)[0])
        for iri in (FIXTURE_FOREIGN_IRI, FIXTURE_OBJECT_ONLY_IRI):
            if f"undeclared superclass IRI {iri}\n" not in reported:
                failures.append(f"folders: {iri} in a module file was not reported")
        (base / "ontology" / "imports" / "fixture.ttl").unlink()
        if not any("0 vendored imports" in failure for failure in verify(base)[0]):
            failures.append("folders: the check did not report that there is no vendored import")
    return failures


def verify(base: Path) -> tuple[list[str], str]:
    """Return the failures under base/ontology/, and a sentence that says what was read."""
    module_paths = sorted((base / "ontology" / "modules").glob("*.ttl"))
    import_paths = sorted((base / "ontology" / "imports").glob("*.ttl"))
    declared = collect_declared(module_paths + import_paths)
    undeclared, failures, anonymous, named = scan(module_paths, declared, base)

    for iri in sorted(undeclared):
        rendered = "\n".join(f"      {p}" for p in undeclared[iri])
        failures.append(
            f"undeclared superclass IRI {iri}\n{rendered}\n"
            "      nothing in ontology/modules/ or ontology/imports/ declares "
            "it as a class; add a declaration stub or vendor its ontology "
            "(CONVENTIONS 5b rule 7)"
        )
    if not module_paths or not import_paths or not named:
        failures.append(
            f"read {len(module_paths)} modules, {len(import_paths)} vendored imports and "
            f"{named} superclass links; each must be more than zero"
        )
    return failures, (
        f"Superclass declarations verified: {named} superclass links in {len(module_paths)} modules "
        f"against {len(declared)} declarations "
        f"({len(import_paths)} vendored imports; {anonymous} anonymous "
        "superclass expressions skipped by design)."
    )


def main() -> None:
    fixture_failures = self_test() + self_test_folders()
    if fixture_failures:
        print("The two-direction fixture failed. The gate is not working:")
        for failure in fixture_failures:
            print(f"  {failure}")
        raise SystemExit(1)

    failures, summary = verify(ROOT)
    if failures:
        for failure in failures:
            print(failure)
        raise SystemExit(1)
    print(summary)


if __name__ == "__main__":
    main()
