#!/usr/bin/env python3
"""Check that a property which names one concept scheme gets its values from it.

A property such as smn:hasCycleLine has the OWL range skos:Concept, which any
concept satisfies, and names its scheme in rdfs:seeAlso, an annotation that OWL
does not test. The test of the scheme is a SHACL shape in
ontology/shapes/value-list-shapes.ttl, which data publishers can use too. This
check:

1. finds every smn: object property in ontology/modules/ that names one scheme,
   and fails when one has no shape, or when a shape is for any other property;
2. gives each of those properties every concept that ontology/modules/ puts in a
   scheme, and a literal, and requires the shapes to report exactly the values
   that are not in the property's scheme;
3. runs the shapes over the ontology's own statements that use the properties,
   in ontology/modules/ and ontology/examples/, and says how many it looked at.

The scheme of a property is the one in its rdfs:seeAlso. Its definition is read
only when rdfs:seeAlso names no scheme, because a definition can also name
another scheme for contrast. Its rdfs:comment does not count, because a comment
can also name the scheme that the subjects come from, as the one on
smn:hasJuvenileFreshwaterResidenceDuration does. A property that seems to take a
value from a list but does not name exactly one scheme is left out, and the
output lists it.

SHACL runs with inference off: the shapes need only the statements as written.
Requires pyshacl.
"""

from __future__ import annotations

import re
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, SKOS

from verify_term_definitions import IAO_DEFINITION, SMN, curie

ROOT = Path(__file__).resolve().parents[1]
SHAPES = ROOT / "ontology" / "shapes" / "value-list-shapes.ttl"
SOURCES = ("ontology/modules", "ontology/examples")

Statement = tuple[URIRef, URIRef, URIRef | Literal]


def list_properties(graph: Graph) -> tuple[dict[URIRef, URIRef], list[URIRef]]:
    """Return {property: the one scheme it names}, and the properties whose scheme is unclear."""
    schemes = set(graph.subjects(RDF.type, SKOS.ConceptScheme))

    def named_in(prop: URIRef, predicate: URIRef) -> set[URIRef]:
        text = " ".join(map(str, graph.objects(prop, predicate)))
        return schemes & {URIRef(SMN + name) for name in re.findall(r"\bsmn:([\w-]+)", text)}

    clear: dict[URIRef, URIRef] = {}
    unclear: list[URIRef] = []
    for prop in sorted(set(graph.subjects(RDF.type, OWL.ObjectProperty)), key=str):
        if not str(prop).startswith(SMN):
            continue
        named = schemes & set(graph.objects(prop, RDFS.seeAlso)) or named_in(prop, IAO_DEFINITION)
        if len(named) == 1:
            clear[prop] = named.pop()
        elif named or named_in(prop, RDFS.comment) or (prop, RDFS.range, SKOS.Concept) in graph:
            unclear.append(prop)
    return clear, unclear


def shape_problems(properties: dict[URIRef, URIRef], shapes: Graph) -> list[str]:
    """A problem for each property with no shape, and for each shape with no such property."""
    shaped = set(shapes.objects(None, SH.targetSubjectsOf))
    return [
        f"{curie(prop)} takes its values from {curie(properties[prop])} and has no shape"
        for prop in sorted(properties.keys() - shaped, key=str)
    ] + [
        f"there is a shape for {curie(prop)}, which is not a property that names one scheme"
        for prop in sorted(shaped - properties.keys(), key=str)
    ]


def reported(data: Graph, shapes: Graph) -> set[Statement]:
    """The statements that the shapes report in the data."""
    _, report, _ = validate(data, shacl_graph=shapes, inference="none")
    return {
        (report.value(result, SH.focusNode), report.value(result, SH.resultPath),
         report.value(result, SH.value))
        for result in report.objects(None, SH.result)
    }


def value_problems(
    properties: dict[URIRef, URIRef], ontology: Graph, shapes: Graph
) -> tuple[int, list[str]]:
    """Give every property that has a shape every concept and a literal.

    Returns how many values were given, and a problem for each wrong verdict.
    """
    data = Graph()
    for triple in ontology.triples((None, SKOS.inScheme, None)):
        data.add(triple)
    concepts = set(data.subjects(SKOS.inScheme, None))
    problems: list[str] = []
    wrong: set[Statement] = set()
    given: set[Statement] = set()
    for number, (prop, scheme) in enumerate(properties.items()):
        if (None, SH.targetSubjectsOf, prop) not in shapes:
            continue
        subject = URIRef(f"http://example.org/group-{number}")
        right_values = set(data.subjects(SKOS.inScheme, scheme))
        wrong_values = concepts - right_values
        if not right_values or not wrong_values:
            problems.append(f"{curie(prop)}: {len(right_values)} concepts in {curie(scheme)} and "
                            f"{len(wrong_values)} outside it, so its shape cannot be tested")
        wrong |= {(subject, prop, value) for value in wrong_values | {Literal("a text value")}}
        given |= {(subject, prop, value) for value in right_values}
    given |= wrong
    for statement in given:
        data.add(statement)
    verdicts = reported(data, shapes)
    for _, prop, value in sorted(wrong - verdicts, key=str):
        problems.append(f"{curie(prop)}: {curie(value)} is not in {curie(properties[prop])}, "
                        "and the shapes did not report it")
    for _, prop, value in sorted(verdicts - wrong, key=str):
        problems.append(f"{curie(prop)}: the shapes reported {curie(value)}, a correct value")
    return len(given), problems


FIXTURE = """
@prefix smn: <https://w3id.org/smn/> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

smn:AScheme a skos:ConceptScheme . smn:BScheme a skos:ConceptScheme .
smn:a skos:inScheme smn:AScheme . smn:b skos:inScheme smn:BScheme .

smn:hasA a owl:ObjectProperty ; rdfs:range skos:Concept ; rdfs:seeAlso smn:AScheme ;
  obo:IAO_0000115 "Takes a value from smn:AScheme, not from smn:BScheme." ;
  rdfs:comment "Its subjects can come from smn:BScheme." .
smn:hasB a owl:ObjectProperty ; rdfs:range skos:Concept ; rdfs:seeAlso smn:BScheme .
smn:hasUnshaped a owl:ObjectProperty ; obo:IAO_0000115 "Takes a value from smn:AScheme." .
smn:hasEither a owl:ObjectProperty ; rdfs:seeAlso smn:AScheme , smn:BScheme .
smn:hasUnnamed a owl:ObjectProperty ; rdfs:range skos:Concept .
smn:hasOther a owl:ObjectProperty ; rdfs:range owl:Thing .
"""
# The shape for smn:hasB tests the wrong scheme, and smn:hasOther should have no shape.
FIXTURE_SHAPES = """
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix smn: <https://w3id.org/smn/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

smn:AShape a sh:NodeShape ; sh:targetSubjectsOf smn:hasA ; sh:property [ sh:path smn:hasA ;
  sh:node [ sh:property [ sh:path skos:inScheme ; sh:hasValue smn:AScheme ] ] ] .
smn:BShape a sh:NodeShape ; sh:targetSubjectsOf smn:hasB ; sh:property [ sh:path smn:hasB ;
  sh:node [ sh:property [ sh:path skos:inScheme ; sh:hasValue smn:AScheme ] ] ] .
smn:OtherShape a sh:NodeShape ; sh:targetSubjectsOf smn:hasOther .
"""


def self_test() -> list[str]:
    """Run the check on the fixture and return what it got wrong, which is nothing when it works."""
    ontology = Graph().parse(data=FIXTURE, format="turtle")
    shapes = Graph().parse(data=FIXTURE_SHAPES, format="turtle")
    properties, unclear = list_properties(ontology)
    _, wrong_verdicts = value_problems(properties, ontology, shapes)
    checks = {
        "the properties that name one scheme": (
            {curie(prop): curie(scheme) for prop, scheme in properties.items()},
            {"smn:hasA": "smn:AScheme", "smn:hasB": "smn:BScheme", "smn:hasUnshaped": "smn:AScheme"},
        ),
        "the properties left out": (list(map(curie, unclear)), ["smn:hasEither", "smn:hasUnnamed"]),
        "the shape problems": (shape_problems(properties, shapes), [
            "smn:hasUnshaped takes its values from smn:AScheme and has no shape",
            "there is a shape for smn:hasOther, which is not a property that names one scheme",
        ]),
        "the wrong verdicts": (wrong_verdicts, [
            "smn:hasB: smn:a is not in smn:BScheme, and the shapes did not report it",
            "smn:hasB: the shapes reported smn:b, a correct value",
        ]),
    }
    return [f"{what} are {found}, expected {expected}"
            for what, (found, expected) in checks.items() if found != expected]


def main() -> int:
    errors = self_test()
    if errors:
        print("The value list check failed its own fixture, so its verdict "
              "on the ontology cannot be trusted:")
        for error in errors:
            print(f"  {error}")
        return 1

    sources = {
        path.relative_to(ROOT).as_posix(): Graph().parse(path, format="turtle")
        for folder in SOURCES
        for path in sorted((ROOT / folder).glob("*.ttl"))
    }
    ontology = Graph()
    for graph in sources.values():
        ontology += graph
    shapes = Graph().parse(SHAPES, format="turtle")

    properties, unclear = list_properties(ontology)
    problems = shape_problems(properties, shapes)
    tested, wrong_verdicts = value_problems(properties, ontology, shapes)
    statements = [triple for prop in properties for triple in ontology.triples((None, prop, None))]
    if not properties or not statements:
        print(f"Found {len(properties)} properties that name one scheme and {len(statements)} "
              "statements that use them. The check is not reading what it thinks it is, "
              "so it cannot pass.")
        return 1

    wrong_statements = sorted(reported(ontology, shapes) & set(statements), key=str)
    if problems or wrong_verdicts or wrong_statements:
        print("Value list check failed.")
        if problems or wrong_verdicts:
            print(f"\nProblems in {SHAPES.relative_to(ROOT).as_posix()}: "
                  f"{len(problems) + len(wrong_verdicts)}")
            for problem in problems + wrong_verdicts:
                print(f"  {problem}")
        if wrong_statements:
            print(f"\nStatements with a value from outside the property's scheme: "
                  f"{len(wrong_statements)} of {len(statements)}")
            for statement in wrong_statements:
                files = ", ".join(name for name, graph in sources.items() if statement in graph)
                subject, prop, value = statement
                print(f"  {curie(subject)} {curie(prop)} {curie(value)} ({files}): "
                      f"the value must be in {curie(properties[prop])}")
        return 1

    counts = ", ".join(
        f"{curie(prop)} {sum(used == prop for _, used, _ in statements)}" for prop in properties
    )
    print(f"Value list shapes verified: {len(properties)} properties that name one scheme, each "
          f"with a shape; {tested} fixture values judged correctly; {len(statements)} statements "
          f"in the ontology conform ({counts}).")
    if unclear:
        print(f"Left out, because they do not name exactly one scheme: {', '.join(map(curie, unclear))}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
