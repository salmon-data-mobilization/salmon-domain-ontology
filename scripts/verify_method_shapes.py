#!/usr/bin/env python3
"""Behavioural check for ontology/shapes/method-shapes.ttl.

The shapes hold the method that an smn:AggregatedMeasurement names to one rule:
the value is typed sosa:Procedure, or an entry above it on a skos:broader path
is. Any agency's list may hold it (ruled by Brett Johnson, 2026-12-24). They
read sosa:usedProcedure and also smn:basedOn, which that property replaced on
the same date, because older data still uses it.

The ontology has no smn:AggregatedMeasurement instances of its own, so this
check makes them. Each value below is put on one instance per property, and the
report must name exactly the instances whose value is not a method:

- every concept in ontology/modules/07-controlled-vocabularies.ttl. The ones in
  smn:MethodScheme must pass and all the others must be reported.
- the values of AGENCY, which stands for a method list outside smn. ACCEPTED
  and REPORTED say what must happen to each one.

It also fails when either half of the expected result is empty, because a check
with nothing to accept or nothing to report looks exactly like one that passes.
Requires pyshacl.
"""

from pathlib import Path

from pyshacl import validate
from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import SH, SKOS, SOSA

ROOT = Path(__file__).resolve().parents[1]
SHAPES = ROOT / "ontology" / "shapes" / "method-shapes.ttl"
VOCABULARIES = ROOT / "ontology" / "modules" / "07-controlled-vocabularies.ttl"
SMN = Namespace("https://w3id.org/smn/")
EX = Namespace("http://example.org/")
PROPERTIES = (SOSA.usedProcedure, SMN.basedOn)

AGENCY = """
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix ex: <http://example.org/> .

ex:MethodList a skos:ConceptScheme .
ex:TypedMethod a skos:Concept, sosa:Procedure ; skos:inScheme ex:MethodList ;
  skos:broader ex:Grouping .
ex:NarrowerMethod a skos:Concept ; skos:inScheme ex:MethodList ; skos:broader ex:TypedMethod .
ex:NarrowestMethod a skos:Concept ; skos:inScheme ex:MethodList ; skos:broader ex:NarrowerMethod .
ex:ProcedureInNoList a sosa:Procedure .
ex:Grouping a skos:Concept ; skos:inScheme ex:MethodList .
ex:UntypedEntry a skos:Concept ; skos:inScheme ex:MethodList .
"""
ACCEPTED = {EX.TypedMethod, EX.NarrowerMethod, EX.NarrowestMethod, EX.ProcedureInNoList}
REPORTED = {
    EX.Grouping,  # above a method, not below one
    EX.UntypedEntry,  # in a method list, but nothing says that it is a method
    EX.MethodList,  # the list, not an entry in it
    EX.NotDefinedAnywhere,  # what a value looks like when its file is not loaded
    Literal("visual survey"),
}


def main() -> None:
    vocabularies = Graph().parse(VOCABULARIES, format="turtle")
    concepts = set(vocabularies.subjects(RDF.type, SKOS.Concept))
    methods = set(vocabularies.subjects(SKOS.inScheme, SMN.MethodScheme))
    accepted = methods | ACCEPTED
    reported = (concepts - methods) | REPORTED
    if not methods or not concepts - methods:
        print(f"Found {len(methods)} methods and {len(concepts - methods)} other concepts in "
              f"{VOCABULARIES.relative_to(ROOT).as_posix()}. The check needs both, so it cannot pass.")
        raise SystemExit(1)

    data = vocabularies + Graph().parse(data=AGENCY, format="turtle")
    cases: dict[URIRef, tuple] = {}
    for prop in PROPERTIES:
        for value in accepted | reported:
            instance = EX[f"case-{len(cases)}"]
            cases[instance] = (prop, value)
            data.add((instance, RDF.type, SMN.AggregatedMeasurement))
            data.add((instance, prop, value))

    shapes = Graph().parse(SHAPES, format="turtle")
    _, results, _ = validate(data, shacl_graph=shapes, advanced=True, inference="none")
    # Only the top-level results name an instance; nested ones name the value.
    named = set(results.objects(None, SH.focusNode)) & set(cases)

    failures = []
    for instance, (prop, value) in cases.items():
        text = f"{data.qname(prop)} {value.n3(data.namespace_manager)}"
        if value in accepted and instance in named:
            failures.append(f"reported, but it is a method: {text}")
        elif value in reported and instance not in named:
            failures.append(f"not reported, but it is not a method: {text}")
    if failures:
        print("Method shape check failed.")
        for failure in sorted(failures):
            print(f"  {failure}")
        raise SystemExit(1)
    print(f"Method shapes verified: on each of {len(PROPERTIES)} properties, {len(accepted)} methods "
          f"accepted ({len(methods)} in smn:MethodScheme, {len(ACCEPTED)} in a test agency's file) "
          f"and {len(reported)} other values reported.")


if __name__ == "__main__":
    main()
