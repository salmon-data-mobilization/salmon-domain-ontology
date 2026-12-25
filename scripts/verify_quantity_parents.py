#!/usr/bin/env python3
"""Fail when a class that is defined as a quantity sits under a process.

From its first release to 0.0.5, smn:Escapement was defined as "The number of
mature salmon that ..." and had the parent BFO process. A number is not a
process, and no check saw it. The reasoner could not see it either, because nothing
that smn loads makes BFO process disjoint with any other class.

The check reads the definition (obo:IAO_0000115) of each smn: class and finds the
head noun: the last word before the first word that ends the opening phrase, such
as "of", "that", "representing" or a comma. "The number of salmon" gives "number",
and "A fish length measurement whose ..." gives "measurement". When the head noun
is in QUANTITY_NOUNS, no class above it may be one of PROCESS_ROOTS, however many
steps up.

It reads the opening phrase only. A definition that starts with another word, or a
quantity word that is not in the list, passes. "Measurement" is not in the list,
because a measurement in smn is an act.

Parents come from ontology/modules/ and ontology/imports/ together, so a parent
that a class gets through SOSA, PROV-O or Darwin Core counts too.

Before it reads the ontology, the check runs on a built-in fixture that has the old
smn:Escapement and other cases with a known answer.

Retires when: smn's definitions and parents are written from one template that
gives both, or a check shared with gcdfo and the PSC vocabularies does this.
"""

from __future__ import annotations

import re
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, PROV, RDF, RDFS, SOSA

from verify_term_definitions import IAO_DEFINITION, SMN, curie

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("ontology/modules", "ontology/imports")

OBO = "http://purl.obolibrary.org/obo/"
PROCESS_ROOTS = {
    URIRef(OBO + "BFO_0000003"): "BFO occurrent",
    URIRef(OBO + "BFO_0000015"): "BFO process",
    PROV.Activity: "prov:Activity",
    SOSA.Observation: "sosa:Observation",
    SOSA.Sampling: "sosa:Sampling",
    SOSA.Actuation: "sosa:Actuation",
    URIRef("http://rs.tdwg.org/dwc/terms/Event"): "dwc:Event",
}

QUANTITY_NOUNS = frozenset(
    "abundance amount characteristic count datum estimate fraction index length magnitude mass "
    "number percentage proportion quantity rate ratio size sum total value weight".split()
)
# Words that end the opening phrase of a definition. A word in -ing or -ed after
# the first noun does the same: "a measurement datum recording ...".
PHRASE_END = frozenset(
    "about after as at before between by during for from in into is on per tied to under used when "
    "where which who whose with within of that the".split()
)


def head_nouns(definition: str) -> list[str]:
    """The head noun of the opening phrase, or one for each side of "or" and "and"."""
    opening = re.split(r"[,;:.()]", definition.strip().lower(), maxsplit=1)[0]
    words = re.findall(r"[\w'-]+", opening)
    if words and words[0] in {"a", "an", "the"}:
        words = words[1:]
    heads: list[str] = []
    phrase: list[str] = []
    for word in words:
        if word in PHRASE_END or (phrase and re.search(r"(ing|ed)$", word)):
            break
        if word in {"or", "and"}:
            heads += phrase[-1:]
            phrase = []
            continue
        phrase.append(word)
    return heads + phrase[-1:]


def read_classes(graph: Graph) -> tuple[list[URIRef], list[URIRef], list[str]]:
    """Return the smn: classes defined as a quantity, those under a process, and the problems."""
    quantities: list[URIRef] = []
    processes: list[URIRef] = []
    problems: list[str] = []
    for term in sorted(set(graph.subjects(RDF.type, OWL.Class)), key=str):
        if not str(term).startswith(SMN):
            continue
        above = set(graph.transitive_objects(term, RDFS.subClassOf)) & PROCESS_ROOTS.keys()
        if above:
            processes.append(term)
        for definition in graph.objects(term, IAO_DEFINITION):
            nouns = QUANTITY_NOUNS.intersection(head_nouns(str(definition)))
            if not nouns:
                continue
            quantities.append(term)
            if above:
                problems.append(
                    f"{curie(term)} is defined as a quantity ({', '.join(sorted(nouns))}) and sits "
                    f"under a process ({', '.join(sorted(PROCESS_ROOTS[root] for root in above))}): "
                    f'"{definition}"'
                )
    return quantities, processes, problems


FIXTURE = """
@prefix smn: <https://w3id.org/smn/> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .

# Must be reported: smn:Escapement as releases 0.0.1 to 0.0.5 have it.
smn:BadNumber a owl:Class ; rdfs:subClassOf obo:BFO_0000015 ;
  obo:IAO_0000115 "The number of mature salmon that pass through (or escape) fisheries and return to fresh water to spawn."@en .
# Must be reported: the process is two steps up, and the noun is the second of two.
smn:Act a owl:Class ; rdfs:subClassOf sosa:Observation ;
  obo:IAO_0000115 "A measurement whose result is a number."@en .
smn:BadEstimate a owl:Class ; rdfs:subClassOf smn:Act ;
  obo:IAO_0000115 "A measurement or estimate of escapement tied to a stock."@en .
# Must be reported: a participle ends the phrase.
smn:BadDatum a owl:Class ; rdfs:subClassOf obo:BFO_0000015 ;
  obo:IAO_0000115 "A measurement datum recording the catch."@en .

# Must pass: a quantity under a characteristic.
smn:GoodNumber a owl:Class ; rdfs:subClassOf sosa:ObservableProperty ;
  obo:IAO_0000115 "The number of mature salmon that return."@en .
# Must pass: acts that name a quantity, but not as the head noun.
smn:GoodLengthAct a owl:Class ; rdfs:subClassOf smn:Act ;
  obo:IAO_0000115 "A fish length measurement whose observed property is fork length."@en .
smn:GoodProcess a owl:Class ; rdfs:subClassOf obo:BFO_0000015 ;
  obo:IAO_0000115 "The scientific process of analyzing data to estimate abundance."@en .
"""
FIXTURE_REPORTED = {"smn:BadNumber", "smn:BadEstimate", "smn:BadDatum"}


def check_fixture() -> list[str]:
    graph = Graph().parse(data=FIXTURE, format="turtle")
    reported = {problem.split(" ", 1)[0] for problem in read_classes(graph)[2]}
    return [f"not reported: {name}" for name in sorted(FIXTURE_REPORTED - reported)] + [
        f"reported by mistake: {name}" for name in sorted(reported - FIXTURE_REPORTED)
    ]


def main() -> None:
    wrong = check_fixture()
    if wrong:
        raise SystemExit("The built-in fixture failed, so the check does not work:\n  " + "\n  ".join(wrong))

    graph = Graph()
    for folder in SOURCES:
        for path in sorted((ROOT / folder).glob("*.ttl")):
            graph.parse(path, format="turtle")
    quantities, processes, problems = read_classes(graph)
    if not quantities or not processes:
        raise SystemExit(
            f"Found {len(quantities)} classes defined as a quantity and {len(processes)} under a "
            "process. Both must be more than zero, or there is nothing to check."
        )
    if problems:
        raise SystemExit(
            "\n".join(problems) + "\nGive the class a parent that is not a process, or correct its definition."
        )
    print(
        f"Quantity parents verified: {len(quantities)} smn: classes are defined as a quantity, "
        f"{len(processes)} sit under a process, and none is both."
    )


if __name__ == "__main__":
    main()
