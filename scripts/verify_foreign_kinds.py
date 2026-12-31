#!/usr/bin/env python3
"""Fail when smn uses an outside name as another kind of term than its owner publishes.

verify_foreign_names.py asks if the owner publishes a name. This check asks if the name
is a class, a property for links, a property for literal values, an annotation property
or an individual. Until 2026-12-25 smn:SamplingEvent asked for a time:Instant object as
its sosa:resultTime, and release 0.0.5 declares that property as an object property. W3C
publishes it with a date and time as its value, so no correct record could meet the
statement, and every check passed.

The check reads every Turtle file under ontology/ except the copies in ontology/imports/,
and takes the kinds from the copies. It fails when a file here:

(a) declares an outside name as a kind that its owner does not give it;
(b) gives a literal value to an outside object property, or an IRI or a blank node to an
    outside datatype property. A restriction, a shape or an rdfs:range that asks for such
    a value fails too;
(c) puts an outside class where a property must be, such as a predicate or the object of
    rdfs:subPropertyOf, or an outside property where a class must be, such as the object
    of rdf:type, rdfs:subClassOf or owl:someValuesFrom;
(d) puts a property under an outside property of another kind, or calls the two
    equivalent.

It knows the kinds of SOSA, PROV-O and I-ADOPT names, and of dwc:Event and dwc:Organism.
It says nothing about these names, because a guess can be wrong:

- every other Darwin Core name: dwc-terms.ttl lists the names and gives them no kind. A
  name that its owner types only as rdf:Property passes as any kind of property;
- gcdfo: gcdfo-names.txt is a list of names without kinds;
- a vocabulary with no copy in ontology/imports/, such as Dublin Core, SKOS, OBO with the
  Relation Ontology, and QUDT. A declaration here, such as the one of RO_0002351 in
  alignment-main, is the word of smn and not of the owner, so it proves nothing about the
  name itself.

It prints how many such names stand in a place that needs a kind, for each vocabulary. A name
that is only the object of rdfs:seeAlso, dcterms:source or a SKOS mapping needs no kind here,
so it is not counted. The words of RDF, RDFS, OWL and XSD are not counted either.

Before it reads the ontology, the check runs on a built-in list of wrong statements, each
with a good version of it.

Retires when: smn, gcdfo and the PSC vocabularies share one check that looks up every
outside term, with its kind, in a pinned list.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, XSD
from rdflib.term import Node

from verify_foreign_names import FAMILIES, IMPORTS, ROOT, SMN_PREFIXES
from verify_released_terms import KINDS as RELEASED_KINDS

# (file, fault) pairs that may stay for now, each with a comment that says what removes it.
# The fault is the text that the check prints after the name of the file.
KNOWN: set[tuple[str, str]] = set()

# The types that declare a kind. "property" is a property of a kind that the type does not say.
KINDS = RELEASED_KINDS | {
    OWL.DeprecatedClass: "class",
    OWL.Restriction: "class",
    RDFS.Datatype: "datatype",
    OWL.NamedIndividual: "individual",
    RDF.Property: "property",
    OWL.DeprecatedProperty: "property",
    OWL.FunctionalProperty: "property",
    OWL.InverseFunctionalProperty: "object property",
    OWL.SymmetricProperty: "object property",
    OWL.TransitiveProperty: "object property",
}
CLASSES = {"class", "datatype"}
PROPERTIES = {"property", "object property", "datatype property", "annotation property"}
INDIVIDUALS = {"individual", "concept", "scheme", "collection"}
TAKES_LITERAL = {"datatype property", "annotation property"}
TAKES_LINK = {"object property", "annotation property"}

# Predicate -> the kinds that can be its subject and its object. None: the check does not ask.
PLACES = {
    RDF.type: (None, CLASSES),
    RDFS.subClassOf: (CLASSES, CLASSES),
    OWL.equivalentClass: (CLASSES, CLASSES),
    OWL.disjointWith: (CLASSES, CLASSES),
    OWL.complementOf: (None, CLASSES),
    OWL.someValuesFrom: (None, CLASSES),
    OWL.allValuesFrom: (None, CLASSES),
    OWL.onClass: (None, CLASSES),
    SH["class"]: (None, CLASSES),
    SH.targetClass: (None, CLASSES),
    RDFS.domain: (PROPERTIES, CLASSES),
    RDFS.range: (PROPERTIES, CLASSES),
    RDFS.subPropertyOf: (PROPERTIES, PROPERTIES),
    OWL.equivalentProperty: (PROPERTIES, PROPERTIES),
    OWL.inverseOf: ({"object property"}, {"object property"}),
    OWL.onProperty: (None, PROPERTIES),
    SH.path: (None, PROPERTIES),
    SH.targetSubjectsOf: (None, PROPERTIES),
    SH.targetObjectsOf: (None, PROPERTIES),
}
# Predicate -> the kinds that can be a member of the list that is its object.
LISTS = {OWL.unionOf: CLASSES, OWL.intersectionOf: CLASSES, OWL.propertyChainAxiom: {"object property"}}
# Links from a restriction or a shape to what it asks for as a value.
FILLERS = {OWL.someValuesFrom, OWL.allValuesFrom, OWL.onClass, OWL.onDataRange, OWL.hasValue}
FILLERS |= {SH["class"], SH.datatype, SH.hasValue}
LANGUAGE = tuple(map(str, (RDF, RDFS, OWL, XSD)))

Kinds = dict[Node, set[str]]
NAMES = Graph().namespace_manager


def kinds_in(graph: Graph) -> Kinds:
    """The kinds that the graph gives to each term. A plain "property" goes when a type says which one."""
    kinds: Kinds = defaultdict(set)
    for term, rdf_type in graph.subject_objects(RDF.type):
        if rdf_type in KINDS:
            kinds[term].add(KINDS[rdf_type])
    return {term: names - {"property"} if names & (PROPERTIES - {"property"}) else names for term, names in kinds.items()}


def starts_with(term: Node, prefixes: tuple[str, ...]) -> bool:
    """The startswith of an rdflib name reads a tuple of prefixes as one text, so it is never true."""
    return str(term).startswith(prefixes)


def words_for(kinds: set[str]) -> str:
    return " and ".join(f"{'an' if kind[0] in 'aio' else 'a'} {kind}" for kind in sorted(kinds))


def agree(one: set[str], other: set[str]) -> bool:
    """Whether a term can have a kind of both sets. A plain "property" can be each kind of property."""
    return bool(
        one & other
        or ("property" in one | other and one & PROPERTIES and other & PROPERTIES)
        or ("individual" in one | other and one & INDIVIDUALS and other & INDIVIDUALS)
    )


def asked_values(graph: Graph) -> Iterator[tuple[Node, Node, Node]]:
    """(property, link, value) for each restriction, shape or range that says what the property has as its value."""
    for name, value in graph.subject_objects(RDFS.range):
        yield name, RDFS.range, value
    for link_to_property in (OWL.onProperty, SH.path):
        for holder, name in graph.subject_objects(link_to_property):
            for link, value in graph.predicate_objects(holder):
                if link in FILLERS:
                    yield name, link, value


def asks_for_literal(link: Node, value: Node, here: Kinds, owner: Kinds) -> bool | None:
    """Whether the link asks for a literal (True) or for an IRI or a blank node (False). None: nothing says which."""
    if link in (OWL.hasValue, SH.hasValue):
        return isinstance(value, Literal)
    if link in (OWL.onDataRange, SH.datatype) or value in (RDFS.Literal, RDF.langString) or starts_with(value, (str(XSD),)):
        return True
    if link in (OWL.onClass, SH["class"]):
        return False
    kinds = owner.get(value) or here.get(value, set())
    return kinds == {"datatype"} if kinds & CLASSES else None


def uses(graph: Graph, here: Kinds, owner: Kinds) -> Iterator[tuple[Node, set[str], str]]:
    """Each use of a name in the graph, as (name, the kinds that the name can have there, the words for it)."""
    for term, kinds in kinds_in(graph).items():
        for kind in sorted(kinds):
            yield term, {kind}, f"is declared as {words_for({kind})}"
    for subject, predicate, obj in graph:
        link = predicate.n3(NAMES)
        literal = isinstance(obj, Literal)
        yield predicate, TAKES_LITERAL if literal else TAKES_LINK, (
            f"is a predicate with {'a literal' if literal else 'an IRI or a blank node'} as its value"
        )
        places = PLACES.get(predicate, (None, None))
        for term, kinds, place in zip((subject, obj), places, ("subject", "object")):
            if kinds:
                yield term, kinds, f"is the {place} of {link}"
        if predicate in LISTS:
            for member in graph.items(obj):
                yield member, LISTS[predicate], f"is in the list of {link}"
        if predicate in (RDFS.subPropertyOf, OWL.equivalentProperty):
            for term, other in ((obj, subject), (subject, obj)):
                if kinds := owner.get(other) or here.get(other):
                    yield term, kinds, f"is joined by {link} to {other.n3(NAMES)}, which is {words_for(kinds)}"
    for name, link, value in asked_values(graph):
        literal = asks_for_literal(link, value, here, owner)
        if literal is not None:
            yield name, TAKES_LITERAL if literal else TAKES_LINK, (
                f"must have {'a literal' if literal else 'an IRI or a blank node'} as its value by {link.n3(NAMES)}"
            )


def compare(graph: Graph, here: Kinds, owner: Kinds) -> tuple[Counter[Node], set[str], set[Node]]:
    """Return (how often each name was compared with its owner's kind, the faults, the names with no kind to compare)."""
    compared: Counter[Node] = Counter()
    faults, unknown = set(), set()
    for name, kinds, words in uses(graph, here, owner):
        if name in owner:
            compared[name] += 1
            if not agree(kinds, owner[name]):
                term = name.n3(NAMES)
                faults.add(f"{term} {words}, but the owner of {term} publishes it as {words_for(owner[name])}")
        elif isinstance(name, URIRef) and not starts_with(name, (*SMN_PREFIXES, *LANGUAGE)):
            unknown.add(name)
    return compared, faults, unknown


def published_kinds() -> Kinds:
    """The kinds of the names in FAMILIES. A copy also types names of others, such as dcterms:title, and these are left out."""
    copies = Graph()
    for path in sorted(IMPORTS.glob("*.ttl")):
        copies.parse(path, format="turtle")
    families = tuple(prefix for prefixes in FAMILIES for prefix in prefixes)
    return {term: kinds for term, kinds in kinds_in(copies).items() if starts_with(term, families)}


FIXTURE_PREFIXES = """
@prefix ex: <http://example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix own: <http://owner.example/> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""
FIXTURE_OWNER = """
own:Class a owl:Class . own:Other a rdfs:Class . own:entry a skos:Concept . own:person a owl:NamedIndividual .
own:link a owl:ObjectProperty . own:data a owl:DatatypeProperty , rdf:Property . own:note a owl:AnnotationProperty .
own:linkOrNote a owl:ObjectProperty , owl:AnnotationProperty . own:plain a rdf:Property .
"""
# (a wrong statement, a good version of it). own:plain has a kind that its owner does not say.
FIXTURE = [
    # (a) A declaration.
    ("own:data a owl:ObjectProperty .", "own:data a owl:DatatypeProperty ."),
    ("own:link a owl:DatatypeProperty .", "own:link a owl:ObjectProperty , owl:FunctionalProperty ."),
    ("own:link a owl:AnnotationProperty .", "own:linkOrNote a owl:AnnotationProperty ."),
    ("own:Class a owl:ObjectProperty .", "own:Class a owl:Class ."),
    ("own:link a owl:Class .", "own:Other a owl:Class ."),
    ("own:Class a skos:Concept .", "own:entry a skos:Concept , owl:NamedIndividual ."),
    ("own:Class a owl:NamedIndividual .", "own:person a owl:NamedIndividual ."),
    ("own:plain a owl:Class .", "own:plain a owl:DatatypeProperty ."),
    # (b) A value, and a restriction, a shape or a range that asks for one.
    ('ex:x own:link "text" .', "ex:x own:link ex:y , [] ."),
    ("ex:x own:data ex:y .", 'ex:x own:data "text" .'),
    ("ex:x own:data [] .", 'ex:x own:plain [] , "text" .'),
    ("ex:x own:link 5 .", 'ex:x own:note ex:y , "text" ; own:linkOrNote "text" .'),
    (
        "[] owl:onProperty own:data ; owl:someValuesFrom own:Class .",
        "[] owl:onProperty own:data ; owl:someValuesFrom xsd:dateTime .",
    ),
    (
        "[] owl:onProperty own:data ; owl:allValuesFrom ex:C . ex:C a owl:Class .",
        "[] owl:onProperty own:link ; owl:allValuesFrom ex:C . ex:C a owl:Class .",
    ),
    (
        "[] owl:onProperty own:link ; owl:someValuesFrom rdfs:Literal .",
        "[] owl:onProperty own:plain ; owl:someValuesFrom rdfs:Literal .",
    ),
    (
        "[] owl:onProperty own:link ; owl:allValuesFrom ex:D . ex:D a rdfs:Datatype .",
        "[] owl:onProperty own:data ; owl:allValuesFrom ex:D . ex:D a rdfs:Datatype .",
    ),
    ("[] owl:onProperty own:link ; owl:hasValue 5 .", "[] owl:onProperty own:link ; owl:hasValue ex:y ."),
    ("[] sh:path own:data ; sh:class ex:C .", "[] sh:path own:link ; sh:class ex:C ."),
    ("[] sh:path own:link ; sh:datatype xsd:date .", "[] sh:path own:data ; sh:datatype xsd:date ."),
    ("own:link rdfs:range xsd:date .", "own:data rdfs:range xsd:date ."),
    # (c) A class in the place of a property, and a property in the place of a class.
    ("ex:x own:Class ex:y .", "ex:x own:link ex:y ."),
    ("own:Class rdfs:domain ex:C .", "own:link rdfs:domain ex:C ."),
    ("own:link rdfs:subClassOf ex:C .", "own:Class rdfs:subClassOf ex:C ."),
    ("ex:p rdfs:domain own:plain .", "ex:p rdfs:domain own:Other ."),
    ("ex:p owl:inverseOf own:data .", "ex:p owl:inverseOf own:plain ."),
    ("ex:p owl:propertyChainAxiom ( own:link own:Class ) .", "ex:p owl:propertyChainAxiom ( own:link own:plain ) ."),
    ("ex:C owl:unionOf ( own:Class own:link ) .", "ex:C owl:unionOf ( own:Class own:Other ) ."),
    ("ex:C owl:intersectionOf ( own:data ) .", "ex:C owl:intersectionOf ( own:Class ) ."),
    *(
        (f"ex:x {link} own:data .", f"ex:x {link} own:Class .")
        for link in (
            "a rdfs:subClassOf owl:equivalentClass owl:disjointWith owl:complementOf owl:someValuesFrom "
            "owl:allValuesFrom owl:onClass sh:class sh:targetClass rdfs:domain rdfs:range"
        ).split()
    ),
    *(
        (f"ex:x {link} own:Class .", f"ex:x {link} own:link .")
        for link in (
            "rdfs:subPropertyOf owl:equivalentProperty owl:inverseOf owl:onProperty "
            "sh:path sh:targetSubjectsOf sh:targetObjectsOf"
        ).split()
    ),
    # (d) A property under, or equivalent to, an outside property of another kind.
    (
        "ex:p a owl:ObjectProperty ; rdfs:subPropertyOf own:data .",
        "ex:p a owl:DatatypeProperty ; rdfs:subPropertyOf own:data , own:plain .",
    ),
    (
        "ex:p a owl:DatatypeProperty ; rdfs:subPropertyOf own:link .",
        "ex:p a owl:ObjectProperty ; rdfs:subPropertyOf own:link , own:linkOrNote .",
    ),
    (
        "ex:p a owl:AnnotationProperty ; owl:equivalentProperty own:link .",
        "ex:p a owl:AnnotationProperty ; owl:equivalentProperty own:note .",
    ),
]


def self_test() -> list[str]:
    """The statements of the fixture that the check judges wrongly. A wrong one must give exactly one fault."""
    owner = kinds_in(Graph().parse(data=FIXTURE_PREFIXES + FIXTURE_OWNER, format="turtle"))

    def faults(turtle: str) -> set[str]:
        graph = Graph().parse(data=FIXTURE_PREFIXES + turtle, format="turtle")
        return compare(graph, kinds_in(graph), owner)[1]

    return [f"passed or reported twice: {wrong}" for wrong, _ in FIXTURE if len(faults(wrong)) != 1] + [
        f"reported by mistake: {good}" for _, good in FIXTURE if faults(good)
    ]


def main() -> None:
    if mistakes := self_test():
        raise SystemExit("The built-in fixture failed, so the check does not work.\n  " + "\n  ".join(mistakes))

    graphs = {
        path.relative_to(ROOT).as_posix(): Graph().parse(path, format="turtle")
        for path in sorted((ROOT / "ontology").rglob("*.ttl"))
        if IMPORTS not in path.parents
    }
    everything = Graph()
    for graph in graphs.values():
        everything += graph
    here, owner = kinds_in(everything), published_kinds()

    compared: Counter[Node] = Counter()
    found, unknown = set(), set()
    for file, graph in graphs.items():
        counts, faults, names = compare(graph, here, owner)
        compared += counts
        unknown |= names
        found |= {(file, fault) for fault in faults}
    if new := sorted(found - KNOWN):
        raise SystemExit(
            "\n".join(f"{file}: {fault}" for file, fault in new) + "\nUse the name as the kind that its owner publishes "
            "in ontology/imports/. If that needs a change of meaning, ask a person first, and until then put the line "
            "in KNOWN in this script, with a comment that says what removes it."
        )
    # An owner with a list of names and no copy, such as gcdfo, has no kinds.
    counts = {
        owner_name: sum(starts_with(name, prefixes) for name in compared)
        for prefixes, (owner_name, file) in FAMILIES.items()
        if file.endswith(".ttl")
    }
    if unused := [owner_name for owner_name, count in counts.items() if not count]:
        raise SystemExit(f"Compared no {' and no '.join(unused)} name, so the check read nothing or that copy gives no kinds.")
    print(
        f"Kinds verified: {len(compared)} outside names in {len(graphs)} files under ontology/ have the kind that their "
        f"owners publish, in all {compared.total()} places that need one "
        f"({', '.join(f'{owner_name} {count}' for owner_name, count in counts.items())}); known exceptions: {len(found)}."
    )
    vocabularies = Counter(name[: max(name.rfind("/"), name.rfind("#")) + 1] for name in map(str, unknown))
    print(
        f"  Not looked up: {len(unknown)} names, because ontology/imports/ does not give their kind "
        f"({', '.join(f'{address} {count}' for address, count in sorted(vocabularies.items()))})."
    )
    for file, fault in sorted(KNOWN - found):
        print(f"  Remove the entry for {file} from KNOWN: it no longer has this fault: {fault}.")


if __name__ == "__main__":
    main()
