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
    outside datatype property. It also fails on a restriction, an rdfs:range or a shape that
    asks for such a value: owl:someValuesFrom, owl:allValuesFrom, owl:onClass, owl:onDataRange,
    owl:hasSelf and owl:hasValue, also on the owl:inverseOf of a property, and sh:class,
    sh:datatype, sh:nodeKind, sh:in and sh:hasValue beside sh:path or sh:targetObjectsOf, or in
    a shape that sh:node, sh:property, sh:qualifiedValueShape, sh:and, sh:or or sh:xone names
    there;
(c) puts an outside class where a property must be, such as a predicate, the object of
    rdfs:subPropertyOf or a step of a SHACL path, or an outside property where a class must
    be, such as the object of rdf:type, rdfs:subClassOf or owl:someValuesFrom. PLACES and
    LISTS name every position that it reads;
(d) puts a property under an outside property of another kind, or calls the two equivalent,
    inverse or disjoint. A property of this repository that has such a link must have a
    declaration as an object, datatype or annotation property. So no property between two
    others can hide a wrong kind.

A type that nothing declares counts as a class when it is the object of owl:someValuesFrom,
owl:allValuesFrom or rdfs:range. time:Instant had no declaration here in release 0.0.5, so a
check that said nothing about such a type would pass that release. An outside datatype, such as
geo:wktLiteral, thus needs a declaration as rdfs:Datatype here: without it, an outside datatype
property that asks for it fails, and an outside object property that asks for it passes. The
check prints how many such types it met.

These forms are not read, so a wrong kind passes there: sh:not, sh:languageIn, sh:equals and
the other SHACL words that are not in this script, owl:onProperties, a value that a shape asks
for at the end of a path expression, the place where a shape contains itself, two properties of
different kinds in one owl:AllDisjointProperties list, and qb:concept and the SKOS links, which
need a concept. Two properties of this repository are not compared with each other. A kind that only follows from another statement, such as the one of
a property that has no type and an owl:inverseOf, is not read either.
A class or a property that is an instance of another class, such as sosa:Sensor a
sosa:Procedure, passes too: only the types in KINDS declare a kind.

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
so it is not counted. The words of RDF, RDFS, OWL and XSD are not counted either. A SOSA,
PROV-O or I-ADOPT name in such a place must have a kind in the copy, or the check fails.

Before it reads the ontology, the check runs on a built-in list of wrong statements, each
with a good version of it.

Retires when: smn, gcdfo and the PSC vocabularies share one check that looks up every
outside term, with its kind, in a pinned list.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator
from typing import NamedTuple

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import OWL, QB, RDF, RDFS, SH, SKOS, XSD
from rdflib.term import Node

from verify_foreign_names import FAMILIES, IMPORTS, OWN_ADDRESSES, ROOT, SMN_PREFIXES
from verify_released_terms import KINDS as RELEASED_KINDS

# (file, fault) pairs that may stay for now, each with a comment that says what removes it.
# The fault is the text that the check prints after the name of the file.
KNOWN: set[tuple[str, str]] = set()

# The types that declare a kind. "property" is a property of a kind that the type does not say.
KINDS = RELEASED_KINDS | {
    OWL.DeprecatedClass: "class",
    OWL.Restriction: "class",
    RDFS.Datatype: "datatype",
    OWL.DataRange: "datatype",
    OWL.NamedIndividual: "individual",
    RDF.Property: "property",
    RDFS.ContainerMembershipProperty: "property",
    OWL.DeprecatedProperty: "property",
    OWL.OntologyProperty: "ontology property",
    OWL.FunctionalProperty: "property",
    OWL.InverseFunctionalProperty: "object property",
    OWL.SymmetricProperty: "object property",
    OWL.TransitiveProperty: "object property",
    OWL.AsymmetricProperty: "object property",
    OWL.ReflexiveProperty: "object property",
    OWL.IrreflexiveProperty: "object property",
    SKOS.OrderedCollection: "collection",
}
CLASSES = {"class", "datatype"}
PROPERTIES = {"property", "object property", "datatype property", "annotation property", "ontology property"}
INDIVIDUALS = {"individual", "concept", "scheme", "collection"}
TAKES_LITERAL = {"datatype property", "annotation property"}
TAKES_LINK = {"object property", "annotation property"}

# The links of a SHACL path expression to the property, or the list of properties, in it.
PATHS = {SH.inversePath, SH.alternativePath, SH.zeroOrMorePath, SH.oneOrMorePath, SH.zeroOrOnePath}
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
    OWL.onDataRange: (None, {"datatype"}),
    OWL.onDatatype: (None, {"datatype"}),
    OWL.datatypeComplementOf: (None, {"datatype"}),
    SH["class"]: (None, CLASSES),
    SH.datatype: (None, {"datatype"}),
    SH.targetClass: (None, CLASSES),
    RDFS.domain: (PROPERTIES, CLASSES),
    RDFS.range: (PROPERTIES, CLASSES),
    RDFS.subPropertyOf: (PROPERTIES, PROPERTIES),
    OWL.equivalentProperty: (PROPERTIES, PROPERTIES),
    OWL.propertyDisjointWith: (PROPERTIES, PROPERTIES),
    OWL.inverseOf: ({"object property"}, {"object property"}),
    OWL.onProperty: (None, PROPERTIES),
    SH.path: (None, PROPERTIES),
    SH.targetSubjectsOf: (None, PROPERTIES),
    SH.targetObjectsOf: (None, PROPERTIES),
    QB.dimension: (None, PROPERTIES),
    QB.measure: (None, PROPERTIES),
    QB.attribute: (None, PROPERTIES),
    QB.componentProperty: (None, PROPERTIES),
    QB.measureType: (None, PROPERTIES),
} | {link: (None, PROPERTIES) for link in PATHS}
# Predicate -> the kinds that can be a member of the list that is its object. For owl:members, a type of its subject.
LISTS = {
    OWL.unionOf: CLASSES,
    OWL.intersectionOf: CLASSES,
    OWL.disjointUnionOf: CLASSES,
    OWL.AllDisjointClasses: CLASSES,
    OWL.AllDisjointProperties: PROPERTIES,
    OWL.hasKey: PROPERTIES,
    OWL.propertyChainAxiom: {"object property"},
    SH.path: PROPERTIES,
} | {link: PROPERTIES for link in PATHS}
# Links between two properties that must have the same kind. PLACES gives the same kinds for both.
JOINS = {RDFS.subPropertyOf, OWL.equivalentProperty, OWL.inverseOf, OWL.propertyDisjointWith}

# Links to the type of a value, which is a class, a datatype or an expression of them.
TYPE_LINKS = {OWL.someValuesFrom, OWL.allValuesFrom, RDFS.range}
# Links that say directly whether the value is a literal. True: it is.
DIRECT = {OWL.onClass: False, OWL.hasSelf: False, SH["class"]: False, OWL.onDataRange: True, SH.datatype: True}
DIRECT |= {OWL.onDatatype: True, OWL.datatypeComplementOf: True}
VALUES = {OWL.hasValue, SH.hasValue}
VALUE_LISTS = {OWL.oneOf, SH["in"]}
SHAPES = {SH.node, SH.property, SH.qualifiedValueShape, SH.targetObjectsOf}
# Links to a list: one member must fit, or every member. The value is the link that reads a member.
ANY = {OWL.unionOf: RDFS.range, SH["or"]: SH.node, SH.xone: SH.node}
EVERY = {OWL.intersectionOf: RDFS.range, SH["and"]: SH.node}
# The links that say something about the value itself, in a restriction or a shape, and in a type with no name.
ASKS = {OWL.someValuesFrom, OWL.allValuesFrom, OWL.onClass, OWL.onDataRange, OWL.hasSelf, OWL.hasValue}
ASKS |= {SH["class"], SH.datatype, SH.hasValue, SH["in"], SH.nodeKind}
ASKS |= {SH.node, SH.property, SH.qualifiedValueShape, SH["and"], SH["or"], SH.xone}
EXPRESSIONS = {OWL.unionOf, OWL.intersectionOf, OWL.oneOf, OWL.onDatatype, OWL.datatypeComplementOf}
# The datatypes of RDF, RDFS and OWL. Every name in XSD is one too.
DATATYPES = {RDFS.Literal, RDF.langString, RDF.HTML, RDF.XMLLiteral, RDF.PlainLiteral, RDF.JSON, OWL.real, OWL.rational}

LANGUAGE = tuple(map(str, (RDF, RDFS, OWL, XSD)))
# The owners whose copy must give a kind to each name in use. The other copies are lists of names.
WITH_KINDS = tuple(
    prefix for prefixes, (owner, _) in FAMILIES.items() if owner in ("SOSA", "PROV-O", "I-ADOPT") for prefix in prefixes
)

Kinds = dict[Node, set[str]]
NAMES = Graph().namespace_manager


class Known(NamedTuple):
    """What the check knows when it reads one file: all the files together, and the kinds that they and the owners give."""

    everything: Graph
    here: Kinds
    owner: Kinds

    def kinds_of(self, name: Node) -> set[str]:
        return self.owner.get(name) or self.here.get(name, set())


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


def members(graph: Graph, head: Node) -> Iterator[Node]:
    """The members of a list, and of the lists in it."""
    for member in graph.items(head):
        if (member, RDF.first, None) in graph:
            yield from members(graph, member)
        else:
            yield member


def asked_values(graph: Graph, everything: Graph) -> Iterator[tuple[Node, bool, Node, Node]]:
    """Each restriction, shape or range that says what a property has as its value: (property, False, link, value).

    With True it says what the inverse of the property has as its value.
    """
    for name, value in graph.subject_objects(RDFS.range):
        yield name, False, RDFS.range, value
    for shape, name in graph.subject_objects(SH.targetObjectsOf):
        yield name, False, SH.targetObjectsOf, shape
    for link_to_property in (OWL.onProperty, SH.path):
        for holder, name in graph.subject_objects(link_to_property):
            inverse = everything.value(name, OWL.inverseOf) if isinstance(name, BNode) else None
            for link, value in everything.predicate_objects(holder):
                if link in ASKS:
                    yield inverse or name, inverse is not None, link, value


def allows(literal: bool, link: Node, value: Node, known: Known, seen: frozenset[tuple[Node, Node]] = frozenset()) -> bool:
    """Whether a literal can be what the link asks for. With literal=False: whether an IRI or a blank node can."""
    graph = known.everything
    if (link, value) in seen:
        return True  # A shape that contains itself. SHACL gives it no meaning, so it says nothing about the value.
    seen |= {(link, value)}
    if link in DIRECT:
        return DIRECT[link] == literal
    if link in VALUES:
        return isinstance(value, Literal) == literal
    if link in VALUE_LISTS:
        return any(isinstance(member, Literal) == literal for member in graph.items(value))
    if link == SH.nodeKind:
        return "Literal" in value if literal else value != SH.Literal
    if link in ANY:
        return any(allows(literal, ANY[link], member, known, seen) for member in graph.items(value))
    if link in EVERY:
        return all(allows(literal, EVERY[link], member, known, seen) for member in graph.items(value))
    if link in SHAPES:
        if path := graph.value(value, SH.path):
            # The shape is about a property of the value, and a literal has none. A path expression can lead back to it.
            return not (literal and isinstance(path, URIRef))
        return all(allows(literal, *part, known, seen) for part in graph.predicate_objects(value) if part[0] in ASKS)
    # The value is a type. rdfs:Resource holds the literals too, so it says nothing.
    if value == RDFS.Resource:
        return True
    if value in DATATYPES or starts_with(value, (str(XSD),)) or "datatype" in known.kinds_of(value):
        return literal
    parts = [part for part in graph.predicate_objects(value) if part[0] in EXPRESSIONS] if isinstance(value, BNode) else []
    return all(allows(literal, *part, known, seen) for part in parts) if parts else not literal


def undeclared_types(graph: Graph, known: Known) -> Iterator[set[Node]]:
    """For each type that the value of an outside property must have: the names in it that nothing declares as a type."""

    def names_in(value: Node) -> Iterator[Node]:
        if isinstance(value, URIRef):
            yield value
        for link in (OWL.unionOf, OWL.intersectionOf) if isinstance(value, BNode) else ():
            for head in known.everything.objects(value, link):
                for member in known.everything.items(head):
                    yield from names_in(member)

    for name, _, link, value in asked_values(graph, known.everything):
        if link in TYPE_LINKS and name in known.owner:
            yield {part for part in names_in(value) if not starts_with(part, LANGUAGE) and not known.kinds_of(part) & CLASSES}


def uses(graph: Graph, known: Known) -> Iterator[tuple[Node, set[str], str]]:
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
        for key in graph.objects(subject, RDF.type) if predicate == OWL.members else (predicate,):
            for member in members(graph, obj) if key in LISTS else ():
                yield member, LISTS[key], f"is in the list of {link}"
        if predicate in JOINS:
            # Begin with the same name of two outside ones, so that one statement gives one fault.
            outside = [name for name in (subject, obj) if name in known.owner]
            # PLACES reports an outside name that cannot stand here.
            if outside and all(agree(PLACES[predicate][0], known.owner[name]) for name in outside):
                name = max(outside)
                other = subject if name == obj else obj
                kinds = known.kinds_of(other) - {"property"}
                if kinds or starts_with(other, SMN_PREFIXES) or OWN_ADDRESSES.match(other):
                    yield name, kinds, (
                        f"is joined by {link} to {other.n3(NAMES)}, which is "
                        f"{words_for(kinds) or 'not declared here as an object, a datatype or an annotation property'}"
                    )
    for name, of_inverse, link, value in asked_values(graph, known.everything):
        kinds = known.owner.get(name, set())
        # Only a property for links has an inverse, and PLACES reports the inverse of another property.
        if kinds & PROPERTIES and not (of_inverse and "object property" not in kinds):
            literal, other = (allows(is_literal, link, value, known) for is_literal in (True, False))
            asked = " or ".join(["a literal"] * literal + ["an IRI or a blank node"] * other)
            yield name, (TAKES_LITERAL if literal and not of_inverse else set()) | (TAKES_LINK if other else set()), (
                f"must have {'an inverse with ' * of_inverse}{asked or 'something that is and is not a literal'} as its value "
                f"by {link.n3(NAMES)}{f' {value.n3(NAMES)}' if isinstance(value, URIRef) else ''}"
            )


def compare(graph: Graph, known: Known) -> tuple[Counter[Node], set[str], set[Node]]:
    """Return (how often each name was compared with its owner's kind, the faults, the names with no kind to compare)."""
    compared: Counter[Node] = Counter()
    faults, unknown = set(), set()
    for name, kinds, words in uses(graph, known):
        if name in known.owner:
            compared[name] += 1
            if not agree(kinds, known.owner[name]):
                term = name.n3(NAMES)
                faults.add(f"{term} {words}, but the owner of {term} publishes it as {words_for(known.owner[name])}")
        elif starts_with(name, WITH_KINDS):
            faults.add(f"{name.n3(NAMES)} {words}, but the copy of its owner's file gives it no kind")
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
@prefix dwc: <http://rs.tdwg.org/dwc/terms/> .
@prefix qb: <http://purl.org/linked-data/cube#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""
FIXTURE_OWNER = """
own:Class a owl:Class . own:Other a rdfs:Class . own:entry a skos:Concept . own:person a owl:NamedIndividual .
own:link a owl:ObjectProperty . own:data a owl:DatatypeProperty , rdf:Property . own:text a owl:DatatypeProperty . own:note a owl:AnnotationProperty .
own:linkOrNote a owl:ObjectProperty , owl:AnnotationProperty . own:plain a rdf:Property . own:Type a rdfs:Datatype .
"""
# What another file under ontology/ says. Nothing declares ex:Unknown.
FIXTURE_ELSEWHERE = """
ex:C a owl:Class . ex:D a rdfs:Datatype . ex:E a owl:DataRange . ex:LinkShape sh:class ex:C . ex:LiteralShape sh:nodeKind sh:Literal .
ex:PathShape sh:class ex:C . ex:Term a skos:Concept . ex:x a owl:ObjectProperty .
ex:Loop sh:node ex:Loop . ex:OrLoop sh:or ( ex:OrLoop [ sh:class ex:C ] ) .
"""
# Statements that ask for an IRI or a blank node as the value of {}, and statements that ask for a literal.
ASKS_FOR_LINK = [
    "ex:x {} ex:y .",
    "ex:x {} [] .",
    "{} rdfs:range own:Class .",
    "{} rdfs:range ex:Unknown .",
    "[] owl:onProperty {} ; owl:onClass ex:C .",
    "[] owl:onProperty {} ; owl:hasValue ex:y .",
    "[] owl:onProperty {} ; owl:hasSelf true .",
    "[] owl:onProperty {} ; owl:allValuesFrom ex:C .",
    *(
        f"[] owl:onProperty {{}} ; owl:someValuesFrom {value} ."
        for value in (
            "own:Class",
            "ex:C",
            "ex:Unknown",  # as time:Instant was in release 0.0.5
            "owl:Thing",
            "[ owl:unionOf ( own:Class ex:Unknown ) ]",
            "[ owl:intersectionOf ( rdfs:Resource own:Class ) ]",
            "[ owl:unionOf ( xsd:date ex:C ) ; owl:intersectionOf ( ex:C ) ]",
            "[ owl:oneOf ( ex:y ex:z ) ]",
            "[ a owl:Class ; owl:complementOf own:Class ]",
            "[ owl:onProperty own:note ; owl:someValuesFrom xsd:date ]",
        )
    ),
    *(
        f"[] sh:path {{}} ; {asks} ."
        for asks in (
            "sh:class ex:C",
            "sh:hasValue ex:y",
            "sh:in ( ex:y ex:z )",
            "sh:nodeKind sh:IRI",
            "sh:nodeKind sh:BlankNode",
            "sh:nodeKind sh:BlankNodeOrIRI",
            "sh:node [ sh:class ex:C ]",
            "sh:node ex:LinkShape",
            "sh:qualifiedValueShape [ sh:class ex:C ]",
            "sh:or ( [ sh:class ex:C ] [ sh:nodeKind sh:IRI ] )",
            "sh:xone ( [ sh:class ex:C ] [ sh:nodeKind sh:IRI ] )",
            "sh:and ( [ sh:minCount 1 ] [ sh:class ex:C ] )",
            "sh:property [ sh:path ex:p ; sh:datatype xsd:date ]",
            "sh:node [ sh:property [ sh:path ex:p ; sh:hasValue 5 ] ]",
            "sh:or ( [ sh:path ex:p ; sh:datatype xsd:date ] [ sh:path ex:q ; sh:minCount 1 ] )",
        )
    ),
    "ex:PathShape sh:path {} .",
    "[] sh:targetObjectsOf {} ; sh:class ex:C .",
]
ASKS_FOR_LITERAL = [
    'ex:x {} "text" .',
    "ex:x {} 5 .",
    "{} rdfs:range xsd:date .",
    "[] owl:onProperty {} ; owl:onDataRange ex:Unknown .",
    "[] owl:onProperty {} ; owl:hasValue 5 .",
    "[] owl:onProperty {} ; owl:allValuesFrom ex:D .",
    "[] owl:onProperty {} ; owl:allValuesFrom ex:E .",
    *(
        f"[] owl:onProperty {{}} ; owl:someValuesFrom {value} ."
        for value in (
            "xsd:dateTime",
            "ex:D",
            "own:Type",
            *"rdfs:Literal rdf:langString rdf:HTML rdf:XMLLiteral rdf:PlainLiteral rdf:JSON owl:real owl:rational".split(),
            "[ owl:unionOf ( xsd:date xsd:dateTime ) ]",
            "[ owl:intersectionOf ( rdfs:Resource xsd:date ) ]",
            '[ owl:oneOf ( "a" "b" ) ]',
            "[ owl:onDatatype ex:Unknown ]",
            "[ owl:datatypeComplementOf ex:Unknown ]",
            "[ a rdfs:Datatype ; owl:unionOf ( ex:Unknown ) ]",
        )
    ),
    *(
        f"[] sh:path {{}} ; {asks} ."
        for asks in (
            "sh:datatype ex:Unknown",
            "sh:hasValue 5",
            'sh:in ( "weir" "sonar" )',
            "sh:nodeKind sh:Literal",
            "sh:node [ sh:datatype xsd:date ]",
            "sh:node ex:LiteralShape",
            "sh:qualifiedValueShape [ sh:datatype xsd:date ]",
            "sh:or ( [ sh:datatype xsd:date ] [ sh:nodeKind sh:Literal ] )",
            "sh:xone ( [ sh:datatype xsd:date ] [ sh:nodeKind sh:Literal ] )",
            "sh:and ( [ sh:minCount 1 ] [ sh:datatype xsd:date ] )",
        )
    ),
    "[] sh:targetObjectsOf {} ; sh:datatype xsd:date .",
]
# (a wrong statement, a good version of it). own:plain has a kind that its owner does not say.
FIXTURE = [
    # (a) A declaration.
    ("own:data a owl:ObjectProperty .", "own:data a owl:DatatypeProperty ."),
    ("own:link a owl:DatatypeProperty .", "own:link a owl:ObjectProperty , owl:FunctionalProperty ."),
    ("own:link a owl:AnnotationProperty .", "own:linkOrNote a owl:AnnotationProperty ."),
    ("own:Class a rdfs:Datatype .", "own:Type a rdfs:Datatype ."),
    ("own:Class a owl:DataRange .", "own:Type a owl:DataRange ."),
    ("own:link a owl:OntologyProperty .", "own:plain a owl:OntologyProperty ."),
    ("own:Class a skos:Concept .", "own:entry a skos:Concept , owl:NamedIndividual ."),
    ("own:entry a skos:ConceptScheme .", "own:person a skos:ConceptScheme ."),
    ("own:person a rdf:Property .", "own:plain a rdf:Property ."),
    *(
        (f"own:link a {kind} .", f"own:Class a {kind} . own:Other a {kind} .")
        for kind in "owl:Class rdfs:Class owl:DeprecatedClass owl:Restriction".split()
    ),
    *(
        (f"own:Class a {kind} .", f"own:link a {kind} . own:data a {kind} . own:plain a {kind} .")
        for kind in "rdf:Property rdfs:ContainerMembershipProperty owl:DeprecatedProperty owl:FunctionalProperty".split()
    ),
    *(
        (f"own:data a owl:{kind}Property .", f"own:link a owl:{kind}Property . own:plain a owl:{kind}Property .")
        for kind in "InverseFunctional Symmetric Transitive Asymmetric Reflexive Irreflexive".split()
    ),
    *(
        (f"own:Class a {kind} .", f"own:person a {kind} .")
        for kind in "owl:NamedIndividual skos:Concept skos:ConceptScheme skos:Collection skos:OrderedCollection".split()
    ),
    # (b) A value, and a restriction, a range or a shape that asks for one.
    *((asks.format("own:data"), asks.format("own:link")) for asks in ASKS_FOR_LINK),
    *((asks.format("own:link"), asks.format("own:data")) for asks in ASKS_FOR_LITERAL),
    ("ex:x own:link 5 .", 'ex:x own:note ex:y , "text" ; own:linkOrNote "text" ; own:plain [] , "text" .'),
    ("own:data rdfs:range owl:Thing .", "own:data rdfs:range rdfs:Resource . own:link rdfs:range rdfs:Resource ."),
    (
        "[] owl:onProperty own:link ; owl:someValuesFrom [ owl:intersectionOf ( ex:C xsd:date ) ] .",
        "[] owl:onProperty own:link , own:data ; owl:someValuesFrom [ owl:unionOf ( ex:C xsd:date ) ] .",
    ),
    (
        "[] sh:path own:data ; sh:and ( [ sh:class ex:C ] [ sh:datatype xsd:date ] ) .",
        "[] sh:path own:data , own:link ; sh:or ( [ sh:class ex:C ] [ sh:datatype xsd:date ] ) .",
    ),
    (
        "[] owl:onProperty [ owl:inverseOf own:link ] ; owl:someValuesFrom xsd:date .",
        "[] owl:onProperty [ owl:inverseOf own:link ] ; owl:someValuesFrom ex:C .",
    ),
    (  # An inverse is always a property for links, also of a property that is an annotation property too.
        "[] owl:onProperty [ owl:inverseOf own:linkOrNote ] ; owl:someValuesFrom xsd:date .",
        "[] owl:onProperty [ owl:inverseOf own:linkOrNote ] ; owl:someValuesFrom ex:C .",
    ),
    (  # The wrong part is the inverse, and not the value.
        "[] owl:onProperty [ owl:inverseOf own:data ] ; owl:someValuesFrom ex:C .",
        "[] owl:onProperty [ owl:inverseOf own:plain ] ; owl:someValuesFrom ex:C .",
    ),
    (
        "[] owl:onProperty own:link ; owl:someValuesFrom xsd:date . own:link owl:inverseOf ex:x .",
        "[] owl:onProperty own:link ; owl:someValuesFrom ex:C . own:link owl:inverseOf ex:x .",
    ),
    (  # A shape that contains itself says nothing about the value, but the rest of it does.
        "[] sh:path own:data ; sh:class ex:C ; sh:or ( ex:Loop ex:Loop ) ; sh:node ex:OrLoop .",
        "[] sh:path own:data , own:link ; sh:or ( [ sh:class ex:C ] ex:Loop ) ; sh:node ex:OrLoop ; sh:and ( ex:AndLoop ) . "
        "ex:AndLoop sh:and ( ex:AndLoop [ sh:node ex:AndLoop ] ) .",
    ),
    ("[] owl:onProperty own:data ; owl:onClass xsd:date .", "[] owl:onProperty own:data ; owl:onDataRange xsd:date ."),
    ("[] sh:path own:data ; sh:class xsd:date .", "[] sh:path own:data ; sh:datatype xsd:date ."),
    (
        "[] sh:path own:data ; sh:node [ sh:minCount 1 ; sh:class ex:C ; sh:nodeKind sh:IRIOrLiteral ] .",
        "[] sh:path own:data ; sh:node [ sh:minCount 1 ; sh:datatype xsd:date ; sh:nodeKind sh:IRIOrLiteral ] .",
    ),
    (
        "[] sh:path own:data ; sh:nodeKind sh:BlankNode .",
        "[] sh:path own:data , own:link ; sh:nodeKind sh:BlankNodeOrLiteral , sh:IRIOrLiteral .",
    ),
    (
        "[] sh:path own:data ; sh:property [ sh:path ex:p ; sh:maxCount 1 ] .",
        "[] sh:path own:data ; sh:property [ sh:path [ sh:inversePath own:data ] ; sh:maxCount 1 ] .",
    ),
    # (c) A class in the place of a property, and a property in the place of a class.
    ("ex:x own:Class ex:y .", "ex:x own:link ex:y ."),
    ("ex:p rdfs:domain own:plain .", "ex:p rdfs:domain own:Other ."),
    ("ex:x owl:inverseOf own:data .", "ex:x owl:inverseOf own:plain ."),
    ("own:data owl:inverseOf ex:x .", "own:plain owl:inverseOf ex:x ."),
    *(
        (f"ex:x {link} own:Class .", f"ex:x {link} own:Type .")
        for link in "owl:onDataRange owl:onDatatype owl:datatypeComplementOf sh:datatype".split()
    ),
    *(
        (f"ex:x {link} own:data .", f"ex:x {link} own:Class .")
        for link in (
            "a rdfs:subClassOf owl:equivalentClass owl:disjointWith owl:complementOf owl:someValuesFrom "
            "owl:allValuesFrom owl:onClass sh:class sh:targetClass rdfs:domain rdfs:range"
        ).split()
    ),
    *(
        (f"own:link {link} ex:C .", f"own:Class {link} ex:C .")
        for link in "rdfs:subClassOf owl:equivalentClass owl:disjointWith".split()
    ),
    *(
        (f"ex:x {link} own:Class .", f"ex:x {link} own:link .")
        for link in (
            "rdfs:subPropertyOf owl:equivalentProperty owl:propertyDisjointWith owl:inverseOf owl:onProperty "
            "sh:path sh:targetSubjectsOf sh:targetObjectsOf sh:inversePath sh:alternativePath sh:zeroOrMorePath "
            "sh:oneOrMorePath sh:zeroOrOnePath qb:dimension qb:measure qb:attribute qb:componentProperty qb:measureType"
        ).split()
    ),
    *(
        (f"own:Class {link} ex:x .", f"own:link {link} ex:x .")
        for link in (
            "rdfs:domain rdfs:range rdfs:subPropertyOf owl:equivalentProperty owl:propertyDisjointWith owl:inverseOf"
        ).split()
    ),
    *(
        (f"ex:x {link} ( own:Class own:link ) .", f"ex:x {link} ( own:Class own:Other ) .")
        for link in (
            *"owl:unionOf owl:intersectionOf owl:disjointUnionOf".split(),
            "a owl:AllDisjointClasses ; owl:members",
            "a owl:Thing , owl:AllDisjointClasses , ex:C ; owl:members",
        )
    ),
    *(
        (f"ex:x {link} ( own:link own:Class ) .", f"ex:x {link} ( own:link own:plain ) .")
        for link in (
            *"owl:propertyChainAxiom owl:hasKey sh:path sh:alternativePath sh:inversePath".split(),
            *"sh:zeroOrMorePath sh:oneOrMorePath sh:zeroOrOnePath".split(),
            "a owl:AllDisjointProperties ; owl:members",
            "a owl:Thing , owl:AllDisjointProperties , ex:C ; owl:members",
        )
    ),
    ("ex:p owl:propertyChainAxiom ( own:link own:data ) .", "ex:p owl:hasKey ( own:link own:data ) ."),
    ("ex:x sh:alternativePath ( ex:p ( ex:q own:Class ) ) .", "ex:x sh:alternativePath ( ex:p ( ex:q own:link ) ) ."),
    ("ex:x sosa:noKind ex:y .", "ex:x dwc:noKind ex:y ."),
    # (d) A property that is joined to an outside property of another kind.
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
    *(
        (f"ex:p a owl:DatatypeProperty ; {link} own:link .", f"ex:p a owl:ObjectProperty ; {link} own:link .")
        for link in ("owl:inverseOf", "owl:propertyDisjointWith")
    ),
    ("own:data rdfs:subPropertyOf own:link .", "own:data rdfs:subPropertyOf own:plain ."),
    ("own:link rdfs:subPropertyOf own:Class .", "own:link rdfs:subPropertyOf own:linkOrNote ."),
    (
        "own:data rdfs:subPropertyOf ex:p . ex:p a owl:ObjectProperty .",
        "own:link rdfs:subPropertyOf ex:p . ex:p a owl:ObjectProperty .",
    ),
    *(
        (f"own:data {link} own:link . own:link {link} own:data .", f"own:link {link} own:linkOrNote .")
        for link in ("owl:equivalentProperty", "owl:propertyDisjointWith")
    ),
    *(  # A property of this repository with no declaration, or with one that does not say enough.
        (f"{ours} rdfs:subPropertyOf own:data .", f"{ours} a owl:DatatypeProperty ; rdfs:subPropertyOf own:data .")
        for ours in ("ex:q", "<https://w3id.org/smn/q>", "<https://w3id.org/smn/views/v#q>")
    ),
    (
        "ex:q a owl:FunctionalProperty ; rdfs:subPropertyOf own:data .",
        "ex:q a owl:FunctionalProperty , owl:DatatypeProperty ; rdfs:subPropertyOf own:data .",
    ),
    # Nobody here says which kind of property a name of another vocabulary is.
    ("own:data owl:inverseOf dwc:noKind .", "own:link owl:inverseOf dwc:noKind . dwc:noKind rdfs:subPropertyOf own:data ."),
    (
        "ex:p a owl:ObjectProperty ; rdfs:subPropertyOf ex:q . ex:q rdfs:subPropertyOf own:data .",
        "ex:p a owl:ObjectProperty ; rdfs:subPropertyOf ex:q . ex:q a owl:ObjectProperty ; rdfs:subPropertyOf own:link .",
    ),
    (  # Only the wrong link is a fault, and not the other links of the two names.
        "ex:p a owl:ObjectProperty ; rdfs:subPropertyOf own:linkOrNote . own:linkOrNote rdfs:subPropertyOf own:data .",
        "ex:p a owl:ObjectProperty ; owl:inverseOf own:linkOrNote . own:linkOrNote rdfs:subPropertyOf own:note .",
    ),
]
# (a wrong statement, the words of the fault between the outside name and the kind that its owner gives it).
FIXTURE_WORDS = [
    (
        "ex:p a owl:ObjectProperty ; rdfs:subPropertyOf own:data .",
        "is joined by rdfs:subPropertyOf to <http://example.org/p>, which is an object property",
    ),
    (
        "ex:q rdfs:subPropertyOf own:data .",
        "is joined by rdfs:subPropertyOf to <http://example.org/q>, which is not declared here as an object, a datatype or an annotation property",
    ),
    (
        "[] owl:onProperty [ owl:inverseOf own:link ] ; owl:someValuesFrom xsd:date .",
        "must have an inverse with a literal as its value by owl:someValuesFrom xsd:date",
    ),
    ("ex:x own:link 5 .", "is a predicate with a literal as its value"),
    ("[] owl:onProperty own:data ; owl:onClass ex:C .", "must have an IRI or a blank node as its value by owl:onClass <http://example.org/C>"),
]


def self_test() -> list[str]:
    """The statements of the fixture that the check judges wrongly. A wrong one must give exactly one fault."""

    def read(turtle: str) -> Graph:
        return Graph().parse(data=FIXTURE_PREFIXES + turtle, format="turtle")

    owner, elsewhere = kinds_in(read(FIXTURE_OWNER)), read(FIXTURE_ELSEWHERE)

    def with_others(graph: Graph) -> Known:
        everything = elsewhere + graph
        return Known(everything, kinds_in(everything), owner)

    def faults(turtle: str) -> set[str]:
        graph = read(turtle)
        return compare(graph, with_others(graph))[1]

    mistakes = [f"passed or reported twice: {wrong}" for wrong, _ in FIXTURE if len(faults(wrong)) != 1]
    mistakes += [f"reported by mistake: {good}" for _, good in FIXTURE if faults(good)]
    mistakes += [f"reported in other words: {wrong}" for wrong, words in FIXTURE_WORDS if words not in "".join(faults(wrong))]
    types = read(
        "[] owl:onProperty own:link ; owl:someValuesFrom ex:C , ex:D , ex:1 , [ owl:unionOf ( own:Class ex:2 ) ] , [ owl:intersectionOf ( ex:4 ) ] ; "
        "owl:allValuesFrom owl:Thing , ex:3 . own:link rdfs:range own:Class , ex:Term . ex:p rdfs:range ex:Unknown ."
    )
    found = set().union(*undeclared_types(types, with_others(types)))
    undeclared = sorted(name.n3(types.namespace_manager) for name in found)
    if undeclared != ["ex:1", "ex:2", "ex:3", "ex:4", "ex:Term"]:
        mistakes.append(f"the types of a value that nothing declares: {undeclared}")
    names = read("ex:x dwc:noKind 1 ; <https://w3id.org/smn/p> 1 ; rdf:value 1 ; rdfs:label 1 ; owl:versionInfo 1 ; a xsd:date .")
    unknown = sorted(name.n3(names.namespace_manager) for name in compare(names, with_others(names))[2])
    if unknown != ["dwc:noKind"]:
        mistakes.append(f"the names with no kind to compare: {unknown}")
    return mistakes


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
    known = Known(everything, kinds_in(everything), published_kinds())

    compared: Counter[Node] = Counter()
    found, unknown = set(), set()
    for file, graph in graphs.items():
        counts, faults, names = compare(graph, known)
        compared += counts
        unknown |= names
        found |= {(file, fault) for fault in faults}
    if new := sorted(found - KNOWN):
        raise SystemExit(
            "\n".join(f"{file}: {fault}" for file, fault in new) + "\nUse the name as the kind that its owner publishes "
            "in ontology/imports/. A type of a value that nothing declares counts as a class, so declare it here as "
            "rdfs:Datatype if its owner publishes a datatype. If the repair needs a change of meaning, ask a person first, "
            "and until then put the line in KNOWN in this script, with a comment that says what removes it."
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
        f"owners publish, in {compared.total()} comparisons "
        f"({', '.join(f'{owner_name} {count}' for owner_name, count in counts.items())}); known exceptions: {len(found)}."
    )
    types = [names for graph in graphs.values() for names in undeclared_types(graph, known)]
    undeclared = sorted(name.n3(NAMES) for name in set().union(*types))
    print(
        f"  Types of values: {len(types)} restrictions and ranges name the type that a value of such a property must have. "
        f"{sum(map(bool, types))} of them name a type that nothing declares, which counts as a class"
        f"{': ' * bool(undeclared)}{', '.join(undeclared)}."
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
