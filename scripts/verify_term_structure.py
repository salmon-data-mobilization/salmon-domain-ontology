#!/usr/bin/env python3
"""Fail when the statements about an smn: term contradict each other in structure.

Each of these mistakes passed the whole of make test, and the reasoner gate too, when
it was planted on 2026-12-24. The check fails on:

1. a second definition of a term in the same language, for example one that a merge
   left behind. obo:IAO_0000115 (classes and properties) and skos:definition (concepts)
   count together, because a class that becomes a concept can keep its old definition.
   A definition without a language tag counts in every language, and en-CA and EN count as en;
2. a second rdfs:domain or rdfs:range on a property. In OWL two ranges do not mean
   "one or the other". They mean that every value is both. To allow either, name one
   parent class or one owl:unionOf;
3. a loop in rdfs:subClassOf, rdfs:subPropertyOf or skos:broader. A class loop says
   that all its classes are the same class, and a skos:broader loop has no top;
4. a skos:broader link between two smn: concepts that share no scheme, so that one
   pick list continues into another. A concept that is in no scheme is not tested, and
   nor is a profile concept.

It reads every module, and the vendored imports for the loops. It tests structure only:
a wrong parent, or a wrong definition, still passes when there is just one of it.

Before it reads the ontology, the check runs on a built-in fixture that has each
mistake and a good version of it.

Retires when: smn, gcdfo and the PSC vocabularies run one shared set of these rules.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS, SKOS

from verify_term_definitions import IAO_DEFINITION, SMN, curie

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "ontology" / "modules"
IMPORTS = ROOT / "ontology" / "imports"
PROFILES = SMN + "profile/"

DEFINITIONS = (IAO_DEFINITION, SKOS.definition)
SINGLE = {RDFS.domain: "rdfs:domain", RDFS.range: "rdfs:range"}
HIERARCHIES = {
    RDFS.subClassOf: "rdfs:subClassOf",
    RDFS.subPropertyOf: "rdfs:subPropertyOf",
    SKOS.broader: "skos:broader",
}


def is_smn(term: object) -> bool:
    return isinstance(term, URIRef) and str(term).startswith(SMN)


def smn_subjects(graph: Graph, *predicates: URIRef) -> list[URIRef]:
    terms = {term for predicate in predicates for term in graph.subjects(predicate, None)}
    return sorted(filter(is_smn, terms), key=str)


def second_definitions(graph: Graph) -> list[str]:
    problems = []
    for term in smn_subjects(graph, *DEFINITIONS):
        definitions = {value for predicate in DEFINITIONS for value in graph.objects(term, predicate)}
        languages = Counter((getattr(value, "language", None) or "").lower().split("-")[0] for value in definitions)
        untagged = languages.pop("", 0)
        if untagged + max(languages.values(), default=0) > 1:
            texts = " | ".join(sorted(value.n3() for value in definitions))
            problems.append(f"{curie(term)} has more than one definition in a language: {texts}")
    return problems


def second_domains_or_ranges(graph: Graph) -> list[str]:
    problems = []
    for predicate, name in SINGLE.items():
        for term in smn_subjects(graph, predicate):
            count = len(set(graph.objects(term, predicate)))
            if count > 1:
                problems.append(f"{curie(term)} has {count} values of {name}")
    return problems


def loops(graph: Graph) -> list[str]:
    problems = []
    for predicate, name in HIERARCHIES.items():
        for term in smn_subjects(graph, predicate):
            if any(term in graph.transitive_objects(parent, predicate) for parent in graph.objects(term, predicate)):
                problems.append(f"{curie(term)} is above itself through {name}")
    return problems


def links_across_schemes(graph: Graph) -> list[str]:
    problems = []
    for lower, upper in sorted(graph.subject_objects(SKOS.broader)):
        if not (is_smn(lower) and is_smn(upper)) or str(lower).startswith(PROFILES):
            continue
        schemes = [set(graph.objects(concept, SKOS.inScheme)) for concept in (lower, upper)]
        if all(schemes) and not schemes[0] & schemes[1]:
            problems.append(f"{curie(lower)} has skos:broader {curie(upper)}, which is in another scheme")
    return problems


def find_problems(modules: Graph, imports: Graph) -> list[str]:
    return (
        second_definitions(modules)
        + second_domains_or_ranges(modules)
        + loops(modules + imports)
        + links_across_schemes(modules)
    )


FIXTURE = """
@prefix smn: <https://w3id.org/smn/> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix ex: <http://example.org/> .

# Good: a definition in two languages, a range that is one union, a tree, one list.
smn:Good a owl:Class ; obo:IAO_0000115 "A stock."@en , "Un stock."@fr ; rdfs:subClassOf smn:GoodParent .
smn:goodLink a owl:ObjectProperty ; rdfs:domain smn:Good ;
  rdfs:range [ a owl:Class ; owl:unionOf ( smn:Good smn:GoodParent ) ] .
smn:GoodTop a skos:Concept ; skos:inScheme smn:ListA .
smn:GoodValue a skos:Concept ; skos:inScheme smn:ListA ; skos:broader smn:GoodTop .
smn:GoodNoList a skos:Concept ; skos:broader smn:GoodTop .

# Bad: two definitions in one language: in each definition property, one in each of them,
# one without a language tag, one with a regional tag, and one with a tag in capitals.
smn:TwoMeanings a owl:Class ; obo:IAO_0000115 "A stock."@en , "A clear soup made from bones."@en .
smn:TwoNotes a skos:Concept ; skos:definition "Natural."@en , "From a hatchery."@en .
smn:OneInEach a skos:Concept ; skos:definition "Natural."@en ; obo:IAO_0000115 "From a hatchery."@en .
smn:NoTag a owl:Class ; obo:IAO_0000115 "A stock."@en , "Un stock."@fr , "A clear soup made from bones." .
smn:RegionalTag a owl:Class ; obo:IAO_0000115 "A stock."@en , "A clear soup made from bones."@en-CA .
smn:CapitalTag a owl:Class ; obo:IAO_0000115 "A stock."@en , "A clear soup made from bones."@EN .
# Bad: two ranges, and two domains.
smn:twoRanges a owl:ObjectProperty ; rdfs:range smn:Good , smn:GoodParent .
smn:twoDomains a owl:ObjectProperty ; rdfs:domain smn:Good , smn:GoodParent .
# Bad: a loop of two concepts, of a class with itself, of two properties, and one through another ontology.
smn:LoopA a skos:Concept ; skos:broader smn:LoopB .
smn:LoopB a skos:Concept ; skos:broader smn:LoopA .
smn:SelfLoop a owl:Class ; rdfs:subClassOf smn:SelfLoop .
smn:loopC rdfs:subPropertyOf smn:loopD . smn:loopD rdfs:subPropertyOf smn:loopC .
smn:OuterLoop rdfs:subClassOf ex:Outer . ex:Outer rdfs:subClassOf smn:OuterLoop .
# Bad: a value whose heading is in another list.
smn:Strayed a skos:Concept ; skos:inScheme smn:ListB ; skos:broader smn:GoodTop .
"""
FIXTURE_REPORTED = {
    f"smn:{name}"
    for name in (
        "TwoMeanings TwoNotes OneInEach NoTag RegionalTag CapitalTag twoRanges twoDomains "
        "LoopA LoopB SelfLoop loopC loopD OuterLoop Strayed"
    ).split()
}


def main() -> None:
    fixture = find_problems(Graph().parse(data=FIXTURE, format="turtle"), Graph())
    reported = Counter(problem.split(" ", 1)[0] for problem in fixture)
    if reported != Counter(FIXTURE_REPORTED):
        raise SystemExit(
            "The built-in fixture failed, so the check does not work.\n"
            f"  not reported: {sorted(FIXTURE_REPORTED - reported.keys())}\n"
            f"  reported by mistake: {sorted((reported - Counter(FIXTURE_REPORTED)).keys())}"
        )

    modules, imports = Graph(), Graph()
    for graph, folder in ((modules, MODULES), (imports, IMPORTS)):
        for path in sorted(folder.glob("*.ttl")):
            graph.parse(path, format="turtle")
    problems = find_problems(modules, imports)
    if problems:
        raise SystemExit("\n".join(problems))
    links = sum(1 for predicate in HIERARCHIES for term in modules.subjects(predicate, None) if is_smn(term))
    terms = sum(1 for term in set(modules.subjects(RDF.type, None)) if is_smn(term))
    if not links or not terms:
        raise SystemExit("Found no smn: term or no parent link, so there is nothing to check.")
    print(
        f"Term structure verified: {terms} smn: terms with at most one definition per language, one domain and "
        f"one range; {links} parent links with no loop; no skos:broader link leaves its scheme."
    )


if __name__ == "__main__":
    main()
