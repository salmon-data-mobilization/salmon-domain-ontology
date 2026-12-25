#!/usr/bin/env python3
"""Fail when the default build gives another answer to a question that people ask it.

Release 0.0.5 passed every check, but "Which kinds of salmon entity are there?" did not
give smn:Population, "Which kinds of abundance are there?" gave nothing, and "Which
kinds of measured data are there?" gave targets and limits. Each cause was a wrong or
missing parent link.

Each question follows rdfs:subClassOf over the flat file, as a user's query does, and the
answer must be exactly the names in QUESTIONS. A retired term is not in an answer.

An answer says what a term means. If a change here is intended, change the expected names
in the same pull request and show the full new answer in its text, so that the merge
approves it.

Each question first runs on a copy of the build with one mistake in it, the one that
release 0.0.5 had, and that copy must give another answer.

Retires when: the question register of smn-data-graph asks these questions of this file.
"""

from __future__ import annotations

from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import RDFS

from verify_term_definitions import SMN, curie

BUILD = Path(__file__).resolve().parents[1] / "salmon-domain-ontology.ttl"
OBO = "http://purl.obolibrary.org/obo/"
PROCESS = URIRef(OBO + "BFO_0000015")
MEASUREMENT_DATUM = URIRef(OBO + "IAO_0000109")

KINDS = """
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT DISTINCT ?kind WHERE {
  ?kind rdfs:subClassOf+ ?top .
  FILTER NOT EXISTS { ?kind owl:deprecated true }
}
"""


def smn(name: str) -> URIRef:
    return URIRef(SMN + name)


# The question, the class to look below, the expected names, and the mistake of release
# 0.0.5: a class, the parent that it loses, and the parent that it gets.
QUESTIONS = (
    (
        "Which kinds of salmon entity are there?",
        smn("Entity"),
        "Deme GeographicFeature HabitatUnit IndicatorRiver Population ReportingOrManagementStratum "
        "SalmonGroup SalmonIndividual SalmonPopulationGroup Stock",
        (smn("Population"), smn("Entity"), None),
    ),
    (
        "Which kinds of abundance are there?",
        smn("Abundance"),
        "Escapement",
        (smn("Escapement"), smn("Abundance"), PROCESS),
    ),
    (
        "Which kinds of measured data are there?",
        MEASUREMENT_DATUM,
        "CatchAbundance EscapementEstimate ObservedRateOrAbundance RecruitAbundance",
        (smn("TargetOrLimitRateOrAbundance"), None, MEASUREMENT_DATUM),
    ),
)


def answer(graph: Graph, top: URIRef) -> set[str]:
    return {curie(row.kind) for row in graph.query(KINDS, initBindings={"top": top})}


def with_mistake(graph: Graph, term: URIRef, loses: URIRef | None, gets: URIRef | None) -> Graph:
    copy = Graph() + graph
    if loses:
        copy.remove((term, RDFS.subClassOf, loses))
    if gets:
        copy.add((term, RDFS.subClassOf, gets))
    return copy


def main() -> None:
    graph = Graph().parse(BUILD, format="turtle")
    links = len(set(graph.subject_objects(RDFS.subClassOf)))
    if not links:
        raise SystemExit(f"{BUILD.name} has no rdfs:subClassOf link, so there is nothing to ask.")
    problems, lines = [], []
    for question, top, names, mistake in QUESTIONS:
        expected = {f"smn:{name}" for name in names.split()}
        if answer(with_mistake(graph, *mistake), top) == expected:
            raise SystemExit(
                f"{question} The copy with a known mistake in {curie(mistake[0])} gave the expected "
                "answer, so the check does not work."
            )
        found = answer(graph, top)
        lines.append(f"  {question} {len(found)}: {', '.join(sorted(found))}")
        problems += [f"{question} Missing: {name}" for name in sorted(expected - found)]
        problems += [f"{question} Not expected: {name}" for name in sorted(found - expected)]
    if problems:
        raise SystemExit(
            "\n".join(problems) + "\nCorrect the parent link. If the new answer is intended, change it in "
            "scripts/verify_questions.py and show the full answer in the pull request."
        )
    print(f"Questions verified: {len(lines)} questions over {links} parent links, each with the expected answer.")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
