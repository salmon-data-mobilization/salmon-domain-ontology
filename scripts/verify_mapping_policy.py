#!/usr/bin/env python3
"""Enforce CONVENTIONS section 5b mapping placement and coherence rules.

Six checks, all CI-fatal:

1. Foreign-subject statements outside alignment modules: a subject smn does
   not own may carry only documentation annotations (comment/seeAlso/
   isDefinedBy) and bare declaration stubs. Everything else — Tier-1 axioms
   AND instance-level property assertions — is confined to the alignment
   modules, with no exception.
2. One strongest mapping per subject-object pair, checked two ways: within
   every single module/view file (covers 08/09, alignment-research, views —
   the promotion-staging exception is cross-module by definition and can
   never apply within one file), and across the default build with all that
   it imports (which excludes alignment-research, the documented staging
   exception). A new module counts as soon as the default build imports it.
3. No IRI may be typed both as a class or property and as a SKOS concept or
   concept scheme (the dual-representation rule). The check reads every Turtle
   file under ontology/ as one graph, because one file can declare the class
   and another the concept. An IRI that is both a class and a property passes.
4. No lexical labels on foreign-namespace subjects, anywhere in smn's
   sources — alignment modules included. Upstream owns its own labels
   (CONVENTIONS 5b rule 3, "import upstream alignments; do not restate
   them"); smn may declare a foreign term and annotate it with prose, but
   restating its name is how a mirror drifts out of agreement with the
   thing it mirrors.
5. Label unambiguity across each build closure: at most one rdfs:label and
   one skos:prefLabel per subject per language tag, no rdfs:label that
   disagrees with its subject's skos:prefLabel by case or whitespace alone,
   and no two shared smn terms with the same label. Case and spaces do not
   make two labels different, and case does not make two language tags
   different. A retired term may keep the label of its replacement. A profile
   term may have the label of any other term, because it keeps the words of its
   agency. The check reads each build file in ontology/ with its imports.
6. No SKOS link may have a class at either end. The links are the twelve
   predicates below, which entail skos:Concept typing at both ends through
   skos:semanticRelation (SKOS Reference S19-S22, S39-S42), and
   skos:hasTopConcept and skos:topConceptOf, which entail a concept at one end
   and a concept scheme at the other (S5, S6, S8). The dual-representation rule
   keeps a class apart from a concept, and this check applies the same rule to a
   concept scheme. A property that a file declares as an rdfs:subPropertyOf one
   of these counts too.
   A class is a name with a type in CLASS_KINDS, or a name that an axiom shows
   to be a class: it stands at an end of rdfs:subClassOf, owl:equivalentClass or
   owl:disjointWith, or it is the object of rdfs:domain or rdfs:range and is not
   a datatype.
   The check reads the default build, each other build file in ontology/ (the
   research, case-study and integration-harness builds), and every module and
   view in ontology/modules/, ontology/views/ and their sub-folders, with all
   that they import. It finds these files by the extension .ttl. A module counts
   before any build imports it. The check reads them all as one graph, because a
   link in one file can end on a class that only another file declares: the
   views do not import the default build, and a build can declare a class that no
   other build has.
   The check does not cover the following. It does not read a build file, module
   or view with another extension, or a file in another folder of ontology/,
   such as the case-study walkthrough
   (10-rda-integrated-metamodel-walkthrough.ttl) or the files in examples/ and
   shapes/, unless a file that it reads imports it. A link to an outside class
   passes when none of the files that it reads shows that the name is a class.
   A name does not count as a class when it is only used as a type, or stands
   only in another class axiom, such as owl:disjointUnionOf, or inside a class
   expression, for example as the value of owl:someValuesFrom. A property that a
   file ties to a SKOS property in another way than rdfs:subPropertyOf, for
   example with owl:inverseOf, does not count as a SKOS link.

Checks 4 and 5 were added 2026-08-16. A label-consuming renderer given two
equally-valid English labels for one subject picks one arbitrarily, so its
output changes between runs with no semantic change behind it — that is what
OWL2VOWL did to dfo-salmon-ontology's docs pipeline, which had to pin to
skos:prefLabel to work around it (its ADR-007). Check 4 stops smn creating
that ambiguity in someone else's terms; check 5 stops it appearing in smn's
own merged artifacts from any direction.

Retirement condition for checks 4 and 5: retire them when label uniqueness is
enforced for the whole ecosystem by a shared upstream gate — a SHACL shape or
ROBOT report run identically by smn, gcdfo, and the PSC vocabularies — so that
this repo-local restatement is redundant rather than load-bearing. Until then
they stay: this repo publishes terms other repos re-serialize, and it is the
only place the invariant is checked at the source.

Checks 2, 5 and 6 find an import in ontology/catalog-v001.xml, as the reasoner
gate does. scripts/build_flat_smn_ttl.py does not read the catalog: it takes the
file that declares the ontology. So these checks fail when the catalog does not
name that file, or when a second file declares the same ontology. A wrong path
could otherwise hide a mistake that is in the flat file. The import of a module
must have its exact address, because the flat file leaves the module out when the
import has the version address. The flat file never has the outside copies in
ontology/imports/, so the import of a copy may have the version address too, and
there a # at the end makes no difference.

Before they read the ontology, the six checks run on a small built-in ontology
that they must accept, and on copies of it with one error each, which they must
report. Each check says how much it read, and fails when that is
nothing.

Retirement condition for check 6: retire it only when a shared ecosystem gate
enforces the same invariant on all published ontology builds and verifies their
import closure.
"""

import os
import re
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from itertools import product
from pathlib import Path

from rdflib import Graph, Literal, RDF, RDFS, OWL, URIRef
from rdflib.namespace import SKOS, XSD
from rdflib.util import guess_format

ROOT = Path(__file__).resolve().parents[1]
SMN = "https://w3id.org/smn"
# A shared term, and not a profile, a module or a name below one of them.
SHARED_TERM = re.compile(r"https://w3id\.org/smn/[^/#]+")
CATALOG_NS = "{urn:oasis:names:tc:entity:xmlns:xml:catalog}"
DEFAULT_BUILD_ROOT = Path("ontology") / "salmon-domain-ontology.ttl"
MODULES = Path("ontology") / "modules"
VIEWS = Path("ontology") / "views"
LEXICAL_LABEL_PREDICATES = (RDFS.label, SKOS.prefLabel, SKOS.altLabel)
ALIGNMENT_MODULES = {
    "alignment-main.ttl",
    "alignment-upper.ttl",
    "alignment-research.ttl",
}
TIER1 = {
    RDFS.subClassOf,
    RDFS.subPropertyOf,
    OWL.equivalentClass,
    OWL.equivalentProperty,
    OWL.sameAs,
}
TIER2 = {SKOS.exactMatch}
TIER3 = {SKOS.closeMatch, SKOS.broadMatch, SKOS.narrowMatch, SKOS.relatedMatch}
# The two sides of the dual-representation rule, for check 3. The first has every type whose members
# are classes, datatypes or properties: those in table 5.2 of the OWL 2 RDF-Based Semantics, and
# rdfs:ContainerMembershipProperty. The definition check and the foreign name check use it too.
SCHEMA_KINDS = frozenset({
    OWL.Class,
    RDFS.Class,
    OWL.DeprecatedClass,
    OWL.Restriction,
    RDFS.Datatype,
    OWL.DataRange,
    OWL.ObjectProperty,
    OWL.DatatypeProperty,
    OWL.AnnotationProperty,
    OWL.OntologyProperty,
    OWL.DeprecatedProperty,
    OWL.FunctionalProperty,
    OWL.InverseFunctionalProperty,
    OWL.SymmetricProperty,
    OWL.AsymmetricProperty,
    OWL.ReflexiveProperty,
    OWL.IrreflexiveProperty,
    OWL.TransitiveProperty,
    RDF.Property,
    RDFS.ContainerMembershipProperty,
})
CONCEPT_KINDS = frozenset({SKOS.Concept, SKOS.ConceptScheme})
# The types that declare a class, for check 6. Darwin Core types its classes only as rdfs:Class.
CLASS_KINDS = (OWL.Class, RDFS.Class, OWL.DeprecatedClass, OWL.Restriction)
# The transitive sub-property closure of skos:semanticRelation, including the
# root property itself. This set is about SKOS typing, not mapping strength:
# skos:broader on an owl:Class is the same kind of pun as skos:closeMatch.
SKOS_SEMANTIC_RELATIONS = frozenset({
    SKOS.semanticRelation,
    SKOS.broaderTransitive,
    SKOS.narrowerTransitive,
    SKOS.broader,
    SKOS.narrower,
    SKOS.related,
    SKOS.mappingRelation,
    SKOS.closeMatch,
    SKOS.exactMatch,
    SKOS.broadMatch,
    SKOS.narrowMatch,
    SKOS.relatedMatch,
})


# Predicates a foreign-namespace subject may carry outside alignment
# modules: declaration stubs and prose annotations only.
# Everything else — Tier-1 axioms AND instance-level property assertions
# (the old `sosa:FeatureOfInterest sosa:hasSample sosa:Sample` class of
# mistake) — must live in an alignment module (CONVENTIONS 5b rule 2).
FOREIGN_ALLOWED_PREDICATES = {
    RDFS.comment,
    RDFS.seeAlso,
    RDFS.isDefinedBy,
}
FOREIGN_ALLOWED_TYPE_OBJECTS = {
    OWL.Class,
    OWL.ObjectProperty,
    OWL.DatatypeProperty,
    OWL.AnnotationProperty,
    OWL.NamedIndividual,
    OWL.Ontology,
}


def _result(number: int, failures: list[str], counts: dict[str, int]) -> tuple[list[str], str]:
    """The failures of a check, with one more if it read nothing, and a sentence that says what it read."""
    if missing := [what for what, count in counts.items() if not count]:
        failures.append(f"check {number} found no {' and no '.join(missing)}, so it tested nothing")
    return failures, f"Check {number} read " + ", ".join(f"{count} {what}" for what, count in counts.items()) + "."


def _foreign(graph: Graph) -> list[tuple]:
    """The statements whose subject is an IRI that smn does not own."""
    return [
        triple for triple in sorted(graph, key=lambda triple: tuple(map(str, triple)))
        if isinstance(triple[0], URIRef) and not str(triple[0]).startswith(SMN)
    ]


def check_foreign_subjects(base: Path = ROOT) -> tuple[list[str], str]:
    failures = []
    modules = [path for path in sorted((base / MODULES).glob("*.ttl")) if path.name not in ALIGNMENT_MODULES]
    views = sorted((base / VIEWS).glob("*.ttl"))
    count = 0
    for path in modules + views:
        graph = Graph().parse(path, format="turtle")
        for subject, predicate, obj in _foreign(graph):
            count += 1
            if predicate in FOREIGN_ALLOWED_PREDICATES:
                continue
            if predicate in LEXICAL_LABEL_PREDICATES:
                continue  # delegated to check_foreign_subject_labels(), which
                # covers alignment modules too — reporting here as well would
                # print two failures for one defect.
            if predicate == RDF.type and obj in FOREIGN_ALLOWED_TYPE_OBJECTS:
                continue  # bare declaration stub
            failures.append(
                f"{path.relative_to(base)}: foreign-subject statement "
                f"{subject.n3(graph.namespace_manager)} "
                f"{predicate.n3(graph.namespace_manager)} "
                f"{obj.n3(graph.namespace_manager)}"
            )
    return _result(1, failures, {
        "module files": len(modules), "view files": len(views), "statements about outside terms": count,
    })


def _pair_tiers(graph: Graph) -> dict:
    tiers_by_pair = defaultdict(set)
    for subject, predicate, obj in graph:
        if not (isinstance(subject, URIRef) and isinstance(obj, URIRef)):
            continue
        if predicate in TIER1:
            tiers_by_pair[(subject, obj)].add("1")
        elif predicate in TIER2:
            tiers_by_pair[(subject, obj)].add("2")
        elif predicate in TIER3:
            tiers_by_pair[(subject, obj)].add("3")
    return tiers_by_pair


def check_tier_mixing(base: Path = ROOT) -> tuple[list[str], str]:
    failures = []
    # (a) No pair mixes tiers WITHIN any single module or view file — this
    # covers 08/09, alignment-research, and the views, where the
    # promotion-staging exception (a cross-module pattern by definition)
    # can never apply.
    modules = sorted((base / MODULES).glob("*.ttl"))
    views = sorted((base / VIEWS).glob("*.ttl"))
    for path in modules + views:
        pairs = _pair_tiers(Graph().parse(path, format="turtle"))
        for (subject, obj), tiers in sorted(pairs.items()):
            if len(tiers) > 1:
                failures.append(
                    f"{path.relative_to(base)}: tier-mixed pair within one "
                    f"module (tiers {'/'.join(sorted(tiers))}): {subject} -> {obj}"
                )
    # (b) No pair mixes tiers across the default build and all that it imports
    # (which excludes alignment-research — the documented promotion-staging
    # exception).
    pairs = _pair_tiers(_import_closure(base / DEFAULT_BUILD_ROOT, base=base, require_resolved_imports=True))
    for (subject, obj), tiers in sorted(pairs.items()):
        if len(tiers) > 1:
            failures.append(
                f"tier-mixed pair across the default build "
                f"(tiers {'/'.join(sorted(tiers))}): {subject} -> {obj}"
            )
    return _result(2, failures, {
        "module files": len(modules), "view files": len(views), "mapped pairs in the default build": len(pairs),
    })


def check_dual_typing(base: Path = ROOT) -> tuple[list[str], str]:
    files = sorted((base / "ontology").rglob("*.ttl"))
    schema_terms, concepts, places = set(), set(), defaultdict(set)
    for path in files:
        for term, _, kind in Graph().parse(path, format="turtle").triples((None, RDF.type, None)):
            if isinstance(term, URIRef) and kind in SCHEMA_KINDS | CONCEPT_KINDS:
                (schema_terms if kind in SCHEMA_KINDS else concepts).add(term)
                places[term].add(str(path.relative_to(base)))
    failures = [
        f"IRI typed both as a class or property and as a SKOS concept: {term} in {', '.join(sorted(places[term]))}"
        for term in sorted(schema_terms & concepts)
    ]
    return _result(3, failures, {
        "files": len(files), "classes and properties": len(schema_terms), "SKOS concepts and schemes": len(concepts),
    })


def _declared_classes(graph: Graph) -> set:
    return {term for class_type in CLASS_KINDS for term in graph.subjects(RDF.type, class_type)}


# The datatypes that OWL 2 and RDF define outside the XSD namespace.
OTHER_DATATYPES = frozenset({
    RDFS.Literal, RDF.PlainLiteral, RDF.XMLLiteral, RDF.HTML, RDF.JSON, RDF.langString, OWL.real, OWL.rational,
})


def _axiom_classes(graph: Graph) -> set:
    """The names that no file declares as a class, but that an axiom shows to be one.

    A datatype can stand in the same places, so it is left out, also when only a
    datatype property shows that it is one.
    """
    named = {
        term
        for axiom in (RDFS.subClassOf, OWL.equivalentClass, OWL.disjointWith)
        for pair in graph.subject_objects(axiom)
        for term in pair
    }
    named |= {term for axiom in (RDFS.domain, RDFS.range) for term in graph.objects(None, axiom)}
    datatypes = OTHER_DATATYPES | {
        term for kind in (RDFS.Datatype, OWL.DataRange) for term in graph.subjects(RDF.type, kind)
    } | {
        term for data_property in graph.subjects(RDF.type, OWL.DatatypeProperty)
        for term in graph.objects(data_property, RDFS.range)
    }
    return {
        term
        for term in named - datatypes - _declared_classes(graph)
        if isinstance(term, URIRef) and not term.startswith(str(XSD))
    }


def _skos_links(graph: Graph) -> list[tuple]:
    """The statements that make a SKOS concept, or a concept scheme, of both their ends."""
    predicates = {
        below
        for predicate in SKOS_SEMANTIC_RELATIONS | {SKOS.hasTopConcept, SKOS.topConceptOf}
        for below in graph.transitive_subjects(RDFS.subPropertyOf, predicate)
    }
    return [triple for triple in graph if triple[1] in predicates]


def _class_semantic_relations(graph: Graph) -> list[tuple]:
    """Find asserted SKOS relations that imply a class is a concept."""
    classes = _declared_classes(graph) | _axiom_classes(graph)
    return [
        (subject, predicate, obj)
        for subject, predicate, obj in sorted(_skos_links(graph), key=lambda triple: tuple(map(str, triple)))
        if subject in classes or obj in classes
    ]


def check_class_semantic_relations(base: Path = ROOT) -> tuple[list[str], str]:
    """Return the failures of check 6, and a sentence that says what it read."""
    base = base.resolve()
    default = base / DEFAULT_BUILD_ROOT
    overlays = sorted(set(default.parent.glob("*.ttl")) - {default})
    modules = sorted((default.parent / "modules").rglob("*.ttl"))
    views = sorted((default.parent / "views").rglob("*.ttl"))
    failures = []
    if not overlays:
        failures.append(f"check 6 found no build file beside {DEFAULT_BUILD_ROOT}")
    if not modules:
        failures.append(f"check 6 found no module in {DEFAULT_BUILD_ROOT.parent / 'modules'}")
    if not views:
        failures.append(f"check 6 found no view in {DEFAULT_BUILD_ROOT.parent / 'views'}")
    parsed = {}
    graph = Graph()
    try:
        graph = _import_closure(
            default, *overlays, *modules, *views, base=base, require_resolved_imports=True, parsed=parsed
        )
    except (FileNotFoundError, ValueError) as error:
        failures.append(f"check 6 cannot read all the files: {error}")
    links = _skos_links(graph)
    declared = [term for term in _declared_classes(graph) if isinstance(term, URIRef)]
    shown = _axiom_classes(graph)
    for triple in _class_semantic_relations(graph):
        subject, predicate, obj = triple
        files = ", ".join(
            str(path.relative_to(base)) for path, local in parsed.items() if triple in local
        )
        failures.append(
            f"{files}: SKOS link on a class: "
            f"{subject} {predicate} {obj}"
        )
    if not links or not (declared or shown):
        failures.append(
            f"check 6 found {len(links)} SKOS links and {len(declared) + len(shown)} "
            "classes, so it tested nothing"
        )
    return failures, (
        f"Check 6 tested {len(links)} SKOS links against {len(declared) + len(shown)} classes "
        f"({len(declared)} declared, {len(shown)} shown by an axiom only), "
        f"in {len(overlays) + 1} build files, {len(modules)} module files and {len(views)} view files "
        f"({len(parsed)} files with their imports)."
    )


def self_test_class_semantic_relations() -> None:
    """Each of the twelve SKOS predicates must fail at both class positions."""
    if len(SKOS_SEMANTIC_RELATIONS) != 12:
        raise AssertionError("SKOS pun detector does not cover twelve relations")
    class_iri = URIRef("https://example.org/Class")
    concept_iri = URIRef("https://example.org/Concept")
    class_types = (OWL.Class, RDFS.Class, OWL.DeprecatedClass, OWL.Restriction)
    for predicate, class_type in product(SKOS_SEMANTIC_RELATIONS, class_types):
        graph = Graph()
        graph.add((class_iri, RDF.type, class_type))
        graph.add((concept_iri, RDF.type, SKOS.Concept))
        graph.add((class_iri, predicate, concept_iri))
        graph.add((concept_iri, predicate, class_iri))
        if len(_class_semantic_relations(graph)) != 2:
            raise AssertionError(f"SKOS pun detector missed {predicate} on {class_type}")
        graph.remove((class_iri, predicate, concept_iri))
        graph.remove((concept_iri, predicate, class_iri))
        graph.add((concept_iri, predicate, concept_iri))
        if _class_semantic_relations(graph):
            raise AssertionError(f"SKOS pun detector rejected concept relation {predicate}")
    # A missing import can hide the class declaration that makes a relation
    # unsafe, so a clean result requires proving that the catalog reached it.
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory) / "missing-import.ttl"
        root.write_text(
            "<https://example.org/root> a <http://www.w3.org/2002/07/owl#Ontology> ; "
            "<http://www.w3.org/2002/07/owl#imports> <https://example.org/missing> .",
            encoding="utf-8",
        )
        try:
            _import_closure(root, base=ROOT, require_resolved_imports=True)
        except ValueError:
            pass
        else:
            raise AssertionError("SKOS pun detector ignored an unresolved import")
    self_test_class_axioms()
    self_test_class_link_files()


CLASS_LINK_PREFIXES = """
@prefix ex: <https://example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""


def self_test_class_axioms() -> None:
    """Check 6 must know a class from an axiom, and a SKOS link from its parent property."""
    wrong = (
        "ex:C rdfs:subClassOf ex:D . ex:A skos:closeMatch ex:C .",
        "ex:D rdfs:subClassOf ex:C . ex:A skos:closeMatch ex:C .",
        "ex:C owl:equivalentClass ex:D . ex:A skos:closeMatch ex:C .",
        "ex:D owl:equivalentClass ex:C . ex:A skos:closeMatch ex:C .",
        "ex:C owl:disjointWith ex:D . ex:A skos:closeMatch ex:C .",
        "ex:D owl:disjointWith ex:C . ex:A skos:closeMatch ex:C .",
        "ex:p rdfs:domain ex:C . ex:A skos:closeMatch ex:C .",
        "ex:p rdfs:range ex:C . ex:A skos:closeMatch ex:C .",
        "ex:p a owl:ObjectProperty ; rdfs:range ex:C . ex:A skos:closeMatch ex:C .",
        "ex:C a owl:Class . ex:Scheme skos:hasTopConcept ex:C .",
        "ex:C a owl:Class . ex:C skos:topConceptOf ex:Scheme .",
        "ex:C a owl:Class . ex:C skos:hasTopConcept ex:A .",
        "ex:C a owl:Class . ex:A skos:topConceptOf ex:C .",
        "ex:C a owl:Class . ex:near rdfs:subPropertyOf skos:closeMatch . ex:A ex:near ex:C .",
        "ex:C a owl:Class . ex:near rdfs:subPropertyOf ex:mid . ex:mid rdfs:subPropertyOf skos:related . "
        "ex:A ex:near ex:C .",
    )
    # A property and a datatype are not classes, and rdfs:seeAlso is not a SKOS link.
    right = (
        "ex:p rdfs:domain ex:C ; rdfs:range xsd:gYear . ex:A skos:closeMatch ex:p , xsd:gYear .",
        *(
            f"ex:p rdfs:range {datatype} . ex:A skos:closeMatch {datatype} ."
            for datatype in (
                "rdfs:Literal", "rdf:PlainLiteral", "rdf:XMLLiteral", "rdf:HTML", "rdf:JSON", "rdf:langString",
                "owl:real", "owl:rational",
            )
        ),
        "ex:p rdfs:range ex:Code . ex:Code a rdfs:Datatype ; owl:equivalentClass xsd:string . "
        "ex:A skos:closeMatch ex:Code .",
        "ex:p rdfs:range ex:Code . ex:Code a owl:DataRange . ex:A skos:closeMatch ex:Code .",
        "ex:p a owl:DatatypeProperty ; rdfs:range ex:Code . ex:A skos:closeMatch ex:Code .",
        "ex:Scheme skos:hasTopConcept ex:A . ex:A skos:topConceptOf ex:Scheme . ex:C a owl:Class .",
        "ex:near rdfs:subPropertyOf skos:closeMatch . ex:A ex:near ex:B . ex:C a owl:Class .",
        "ex:near rdfs:subPropertyOf rdfs:seeAlso . ex:A ex:near ex:C . ex:C a owl:Class .",
    )
    for text, count in [(text, 1) for text in wrong] + [(text, 0) for text in right]:
        found = _class_semantic_relations(Graph().parse(data=CLASS_LINK_PREFIXES + text, format="turtle"))
        if len(found) != count:
            raise AssertionError(f"check 6 found {len(found)} wrong links and not {count} in: {text}")


def self_test_class_link_files() -> None:
    """Check 6 must report a wrong link in each kind of file that it reads.

    Each file of this small ontology has a class of its own. The default build
    imports three files through the catalog of the small ontology, and no other
    file imports another. Two of the three have the extension .owl: one is in
    RDF/XML and one in Turtle. The check reports a link in one file to the class
    of another only if it tests all links against the classes of all files. The
    folder is a relative path, which the check must accept.
    """
    ontology = DEFAULT_BUILD_ROOT.parent
    good = {
        # The two classes with no name must not add to the number of classes that the check prints.
        DEFAULT_BUILD_ROOT: "ex:build owl:imports ex:turtle , ex:xml , ex:other . "
                            "ex:Main a owl:Class ; rdfs:subClassOf [ a owl:Class ] , [ ] . "
                            "ex:A skos:closeMatch ex:B .",
        ontology / "overlay.ttl": "ex:Overlay a owl:Class . ex:A skos:relatedMatch ex:B .",
        ontology / "modules" / "module.ttl": "ex:Module rdfs:subClassOf ex:Main .",
        ontology / "modules" / "part" / "nested.ttl": "ex:Part a owl:Class .",
        ontology / "views" / "view.ttl": "ex:View a owl:Class . ex:A rdfs:seeAlso ex:Main .",
        ontology / "views" / "part" / "nested.ttl": "ex:Nested a owl:Class .",
        ontology / "imports" / "imported.ttl": "ex:turtle a owl:Ontology . ex:Imported a owl:Class .",
        ontology / "imports" / "rdfxml.owl": "ex:xml a owl:Ontology . ex:Xml a owl:Class .",
        ontology / "imports" / "turtle.owl": "ex:other a owl:Ontology . ex:Other a owl:Class .",
    }
    class_names = (
        "ex:Main", "ex:Overlay", "ex:Module", "ex:Part", "ex:View", "ex:Nested", "ex:Imported", "ex:Xml", "ex:Other",
    )
    catalog = (
        f'<catalog xmlns="{CATALOG_NS[1:-1]}">'
        '<uri name="https://example.org/turtle" uri="imports/imported.ttl"/>'
        '<uri name="https://example.org/xml" uri="imports/rdfxml.owl"/>'
        '<uri name="https://example.org/other" uri="imports/turtle.owl"/></catalog>'
    )

    def run(files: dict) -> tuple[list[str], str]:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for name, text in files.items():
                data = CLASS_LINK_PREFIXES + text
                if name.name == "rdfxml.owl":
                    data = Graph().parse(data=data, format="turtle").serialize(format="xml")
                (base / name).parent.mkdir(parents=True, exist_ok=True)
                (base / name).write_text(data, encoding="utf-8")
            (base / ontology / "catalog-v001.xml").write_text(catalog, encoding="utf-8")
            return check_class_semantic_relations(Path(os.path.relpath(base)))

    if run(good) != ([], (
        "Check 6 tested 2 SKOS links against 9 classes (8 declared, 1 shown by an axiom only), "
        "in 2 build files, 2 module files and 2 view files (9 files with their imports)."
    )):
        raise AssertionError(f"check 6 rejected its good example, or miscounted: {run(good)}")
    for name, text in good.items():
        for class_name in class_names:
            links = f"ex:A skos:closeMatch {class_name} . {class_name} skos:closeMatch ex:A ."
            found = run({**good, name: f"{text} {links}"})[0]
            if len(found) != 2 or not all(line.startswith(f"{name}: SKOS link on a class") for line in found):
                raise AssertionError(
                    f"check 6 did not report the links from {name} to and from {class_name} once each: {found}"
                )
    for part in (DEFAULT_BUILD_ROOT.name, "overlay.ttl", "modules", "views", "imports"):
        place = ontology / part
        if not run({name: text for name, text in good.items() if place not in (name, *name.parents)})[0]:
            raise AssertionError(f"check 6 passed with no {place}")
    for text, what in (("ex:Main a owl:Class .", "SKOS link"), ("ex:A skos:closeMatch ex:B .", "class")):
        if not any("tested nothing" in line for line in run(dict.fromkeys(good, text))[0]):
            raise AssertionError(f"check 6 passed with no {what} to test")


# A small ontology that every check accepts. The default build imports a module that no list
# names, a document that declares no ontology, as a Darwin Core one does, and an outside ontology
# by its address with no # and by its version address with a # too many. The pair of
# alignment-research is the documented staging exception. Terms of two profiles have the label
# of the shared term.
EXAMPLE_PREFIXES = """
@prefix ex: <https://example.org/> .
@prefix smn: <https://w3id.org/smn/> .
@prefix a: <https://w3id.org/smn/profile/a/> .
@prefix b: <https://w3id.org/smn/profile/b/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
"""
OVERLAY = Path("ontology") / "overlay.ttl"
MODULE = MODULES / "11-new.ttl"
VIEW = VIEWS / "view.ttl"
EXAMPLE = {
    DEFAULT_BUILD_ROOT: "ex:build owl:imports ex:module , ex:alignment , ex:document , ex:outside , "
                        "<https://example.org/outside-v1#> . "
                        "ex:Main a owl:Class . ex:A skos:closeMatch ex:B .",
    OVERLAY: "ex:Overlay a owl:Class . ex:A skos:relatedMatch ex:B .",
    MODULE: 'ex:module a owl:Ontology . smn:Stock a owl:Class ; rdfs:label "Stock"@en . '
            'smn:OldStock a owl:Class ; owl:deprecated true ; rdfs:label "Stock"@en . '
            'smn:Basis a skos:Concept ; skos:prefLabel "Basis"@en . '
            'a:Basis a skos:Concept ; skos:prefLabel "Basis"@en ; skos:exactMatch smn:Basis . '
            'b:basis a skos:Concept ; skos:prefLabel "Basis"@en . '
            'ex:Stub a owl:Class ; rdfs:comment "A declaration stub."@en .',
    MODULES / "alignment-main.ttl": "ex:alignment a owl:Ontology . "
                                    "smn:Basis skos:exactMatch ex:Basis . ex:Stub rdfs:subClassOf ex:Main .",
    MODULES / "alignment-research.ttl": "smn:Basis skos:closeMatch ex:Basis .",
    VIEW: "ex:View a owl:Class . ex:Stub rdfs:seeAlso ex:Main .",
    Path("ontology") / "imports" / "document.ttl": "ex:document rdfs:seeAlso ex:Term .",
    Path("ontology") / "imports" / "outside.ttl": "<https://example.org/outside#> a owl:Ontology ; "
                                                  "owl:versionIRI ex:outside-v1 .",
}
EXAMPLE_CATALOG = f"""<catalog xmlns="{CATALOG_NS[1:-1]}">
<uri name="https://example.org/module" uri="modules/11-new.ttl"/>
<uri name="https://example.org/alignment" uri="modules/alignment-main.ttl"/>
<uri name="https://example.org/document" uri="imports/document.ttl"/>
<uri name="https://example.org/outside" uri="imports/outside.ttl"/>
<uri name="https://example.org/outside-v1#" uri="imports/outside.ttl"/>
<uri name="https://example.org/module-v1" uri="modules/11-new.ttl"/>
</catalog>"""


def _run(check, base: Path = ROOT) -> tuple[list[str], str]:
    """Run a check. A file that it cannot read is a failure too."""
    try:
        return check(base)
    except (FileNotFoundError, ValueError) as error:
        return [f"{check.__name__} cannot read all the files: {error}"], f"{check.__name__} did not finish."


def _failures_on(check, files: dict[Path, str], catalog: str = EXAMPLE_CATALOG) -> list[str]:
    """What a check reports on a small ontology."""
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory).resolve()
        (base / "ontology").mkdir()
        (base / "ontology" / "catalog-v001.xml").write_text(catalog, encoding="utf-8")
        for name, text in files.items():
            (base / name).parent.mkdir(parents=True, exist_ok=True)
            (base / name).write_text(EXAMPLE_PREFIXES + text, encoding="utf-8")
        return _run(check, base)[0]


def self_test_checks() -> None:
    """Each check must accept EXAMPLE, report each single error in it once, and fail when it reads nothing."""
    stock_and_concept = "IRI typed both as a class or property and as a SKOS concept: https://w3id.org/smn/Stock in"
    # Written out, and not read from SCHEMA_KINDS, so that a kind that is lost there is seen.
    schema_kinds = (
        "owl:Class rdfs:Class owl:DeprecatedClass owl:Restriction rdfs:Datatype owl:DataRange owl:ObjectProperty "
        "owl:DatatypeProperty owl:AnnotationProperty owl:OntologyProperty owl:DeprecatedProperty "
        "owl:FunctionalProperty owl:InverseFunctionalProperty owl:SymmetricProperty owl:AsymmetricProperty "
        "owl:ReflexiveProperty owl:IrreflexiveProperty owl:TransitiveProperty rdf:Property "
        "rdfs:ContainerMembershipProperty"
    ).split()
    # (the file that gets the error, the error, words that the report must have)
    wrong = {
        check_foreign_subjects: [
            (MODULE, "ex:Stub rdfs:subClassOf ex:Main .", f"{MODULE}: foreign-subject statement"),
            (VIEW, "ex:Stub ex:link ex:Main .", f"{VIEW}: foreign-subject statement"),
        ],
        check_foreign_subject_labels: [
            (MODULE, 'ex:Stub rdfs:label "Stub"@en .', f"{MODULE}: label on a foreign"),
            (MODULES / "alignment-main.ttl", 'ex:Stub skos:altLabel "Stub"@en .', "alignment-main.ttl: label on a foreign"),
            (VIEW, 'ex:Stub skos:prefLabel "Stub"@en .', f"{VIEW}: label on a foreign"),
        ],
        check_tier_mixing: [
            (MODULE, "smn:Basis skos:closeMatch ex:Basis .", "across the default build (tiers 2/3)"),
            (MODULES / "alignment-research.ttl", "smn:Basis skos:exactMatch ex:Basis .", "within one module (tiers 2/3)"),
            (VIEW, "smn:Stock owl:equivalentClass ex:Stock ; skos:closeMatch ex:Stock .", "within one module (tiers 1/3)"),
        ],
        check_dual_typing: [
            (MODULE, "smn:Stock a skos:Concept .", f"{stock_and_concept} {MODULE}"),
            (VIEW, "smn:Stock a skos:Concept .", f"{stock_and_concept} {MODULE}, {VIEW}"),
            *((VIEW, f"smn:Basis a {kind} .", f"smn/Basis in {MODULE}, {VIEW}") for kind in schema_kinds),
            (Path("ontology") / "examples" / "row.ttl", "smn:Stock a skos:ConceptScheme .", stock_and_concept),
        ],
        check_label_unambiguity: [
            (MODULE, 'smn:Stock rdfs:label "Stock unit"@en .', "smn/Stock has 2 rdfs:label values"),
            (MODULE, 'smn:Stock rdfs:label "Stock unit"@EN .', "smn/Stock has 2 rdfs:label values"),
            (MODULE, 'smn:Basis rdfs:label "basis"@en .', "differs from skos:prefLabel 'Basis' by case"),
            (MODULE, 'a:Basis skos:prefLabel "Basis of a"@en .', "profile/a/Basis has 2 skos:prefLabel values"),
            (MODULE, 'smn:Deme rdfs:label "Stock"@en .', "2 shared terms have the label 'stock'@en"),
            (MODULE, 'smn:Deme rdfs:label "Stock"@en-CA .', "2 shared terms have the label 'stock'@en"),
            (MODULE, 'smn:Deme rdfs:label "Stock"@EN-CA .', "2 shared terms have the label 'stock'@en"),
            (MODULE, 'smn:Deme rdfs:label "Stock" .', "2 shared terms have the label 'stock'@en"),
            (OVERLAY, 'smn:Deme rdfs:label "Deme"@en . smn:Run skos:prefLabel " deme"@en .', f"{OVERLAY}: 2 shared terms"),
        ],
        # Each file has a class of its own, and no build or view imports another. The check
        # reports a link in one file to the class of another only if it tests all links
        # against the classes of all files.
        check_class_semantic_relations: [
            (name, f"ex:A skos:closeMatch {class_name} .", f"{name}: SKOS link on a class")
            for name in (DEFAULT_BUILD_ROOT, OVERLAY, VIEW)
            for class_name in ("ex:Main", "ex:Overlay", "ex:View")
        ],
    }
    # A folder or file that a check may not miss.
    needed = {
        check_foreign_subjects: (MODULES, VIEWS),
        check_foreign_subject_labels: (MODULES, VIEWS),
        check_tier_mixing: (MODULES, VIEWS, DEFAULT_BUILD_ROOT),
        check_dual_typing: (Path("ontology"),),
        check_label_unambiguity: (Path("ontology"),),
        check_class_semantic_relations: (OVERLAY, MODULES, VIEWS, DEFAULT_BUILD_ROOT),
    }
    for check, examples in wrong.items():
        if found := _failures_on(check, EXAMPLE):
            raise AssertionError(f"{check.__name__} rejected the good example: {found}")
        for name, text, report in examples:
            found = _failures_on(check, {**EXAMPLE, name: f"{EXAMPLE.get(name, '')} {text}"})
            if len(found) != 1 or report not in found[0]:
                raise AssertionError(f"{check.__name__} did not report {text!r} in {name} once: {found}")
        for place in needed[check]:
            rest = {name: text for name, text in EXAMPLE.items() if place not in (name, *name.parents)}
            if not _failures_on(check, rest):
                raise AssertionError(f"{check.__name__} passed with no {place}")
    # The catalog names another file for the module, the document or the version of the outside ontology,
    # two files are the same module, or an import has the version address of a module.
    wrong_imports = [
        (EXAMPLE, EXAMPLE_CATALOG.replace("modules/11-new.ttl", "modules/alignment-main.ttl"), "module"),
        (EXAMPLE, EXAMPLE_CATALOG.replace("imports/document.ttl", "modules/alignment-main.ttl"), "document"),
        (EXAMPLE, EXAMPLE_CATALOG.replace('v1#" uri="imports/outside', 'v1#" uri="imports/document'), "outside-v1#"),
        ({**EXAMPLE, MODULES / "12-copy.ttl": "ex:module a owl:Ontology ."}, EXAMPLE_CATALOG, "module"),
        ({**EXAMPLE, MODULE: f"{EXAMPLE[MODULE]} ex:module owl:versionIRI ex:module-v1 .",
          DEFAULT_BUILD_ROOT: f"{EXAMPLE[DEFAULT_BUILD_ROOT]} ex:build owl:imports ex:module-v1 ."},
         EXAMPLE_CATALOG, "module-v1"),
    ]
    for check in (check_tier_mixing, check_label_unambiguity, check_class_semantic_relations):
        for files, catalog, name in wrong_imports:
            found = _failures_on(check, files, catalog)
            if not any(f"for https://example.org/{name}, but" in failure for failure in found):
                raise AssertionError(f"{check.__name__} did not report the wrong file for ex:{name}: {found}")
    no_link = dict.fromkeys((DEFAULT_BUILD_ROOT, OVERLAY, VIEW), "ex:Main a owl:Class .")
    if not _failures_on(check_class_semantic_relations, no_link):
        raise AssertionError("check 6 passed with no SKOS link to test")


def check_foreign_subject_labels(base: Path = ROOT) -> tuple[list[str], str]:
    """No smn source may name a term it does not own (CONVENTIONS 5b rule 3).

    Unlike check_foreign_subjects() this covers the alignment modules, because
    they are precisely where foreign subjects are allowed to appear — and so
    the only place a foreign label can hide. Declaring the term and annotating
    it with prose stays legal; only the lexical predicates are refused.
    """
    failures = []
    modules = sorted((base / MODULES).glob("*.ttl"))
    views = sorted((base / VIEWS).glob("*.ttl"))
    foreign = set()
    for path in modules + views:
        graph = Graph().parse(path, format="turtle")
        for subject, predicate, obj in _foreign(graph):
            foreign.add(subject)
            if predicate in LEXICAL_LABEL_PREDICATES:
                failures.append(
                    f"{path.relative_to(base)}: label on a foreign-namespace subject "
                    f"(upstream owns its own labels; declare the term, do not rename it): "
                    f"{subject.n3(graph.namespace_manager)} "
                    f"{predicate.n3(graph.namespace_manager)} {str(obj)!r}"
                    f"@{getattr(obj, 'language', None)}"
                )
    return _result(4, failures, {
        "module files": len(modules), "view files": len(views), "outside terms": len(foreign),
    })


def _catalog_index(base: Path) -> dict:
    """Map ontology IRI -> local file, from the catalog ROBOT itself resolves.

    Reusing the catalog rather than re-deriving the mapping keeps this check
    honest about what the reasoner gate actually merges, vendored upstream
    imports included.
    """
    index = {}
    catalog = base / "ontology" / "catalog-v001.xml"
    for entry in ET.parse(catalog).getroot().iter(f"{CATALOG_NS}uri"):
        index[entry.get("name")] = (catalog.parent / entry.get("uri")).resolve()
    return index


def _read_rdf(path: Path) -> Graph:
    """Read a file in the format of its extension, or else as Turtle.

    The extension .owl means RDF/XML to rdflib, but ROBOT also accepts Turtle
    in such a file.
    """
    try:
        return Graph().parse(path, format=guess_format(str(path)) or "turtle")
    except Exception:  # each parser of rdflib raises its own kind of error
        try:
            return Graph().parse(path, format="turtle")
        except Exception:
            pass
        raise  # the first error, which is about the format of the extension


def _ontology_files(base: Path) -> dict:
    """Map ontology IRI -> the files under ontology/ that declare it.

    build_flat_smn_ttl.py finds a module this way, by its exact address. It leaves
    out ontology/imports/, so there the version address counts too, and a # at the
    end makes no difference. A Darwin Core document there declares no ontology, so
    every subject counts.
    """
    files = defaultdict(list)
    for path in sorted(file for end in ("ttl", "owl") for file in (base / "ontology").rglob(f"*.{end}")):
        graph = _read_rdf(path)
        declared = set(graph.subjects(RDF.type, OWL.Ontology))
        if path.parent.name == "imports":
            declared = (declared | set(graph.objects(None, OWL.versionIRI))) or set(graph.subjects())
            declared = {iri.rstrip("#") + end for iri in declared for end in ("", "#")}
        for iri in declared:
            files[str(iri)].append(path.resolve())
    return files


def _import_closure(
    *root_paths: Path,
    base: Path,
    require_resolved_imports: bool = False,
    parsed: dict[Path, Graph] | None = None,
) -> Graph:
    """Merge the files at root_paths and all that they import, found in the catalog of base.

    Pass the same parsed dictionary to several calls to read each file only
    once, and to see afterwards which files were read.
    """
    parsed = {} if parsed is None else parsed
    index = _catalog_index(base)
    files = _ontology_files(base)
    graph = Graph()
    seen = set()

    def visit(path: Path) -> None:
        path = path.resolve()
        if path in seen:
            return
        if not path.exists():
            if require_resolved_imports:
                raise FileNotFoundError(f"ontology import file does not exist: {path}")
            return
        seen.add(path)
        if path not in parsed:
            parsed[path] = _read_rdf(path)
        local = parsed[path]
        for triple in local:
            graph.add(triple)
        for imported in sorted(local.objects(None, OWL.imports), key=str):
            target = index.get(str(imported))
            if target is None:
                if require_resolved_imports:
                    raise ValueError(f"unresolved owl:imports {imported} in {path}")
                continue
            if files[str(imported)] != [target]:
                declared = ", ".join(os.path.relpath(file, base) for file in files[str(imported)])
                raise ValueError(
                    f"the catalog has {os.path.relpath(target, base)} for {imported}, but the files "
                    f"that declare this ontology are: {declared or 'none'}"
                )
            visit(target)

    for root_path in root_paths:
        visit(root_path)
    return graph


def _collapse(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def check_label_unambiguity(base: Path = ROOT) -> tuple[list[str], str]:
    """One name per subject per language, and one shared smn term per name, in every build closure.

    Two equally-valid labels for one subject leave a renderer to choose, and
    nothing makes it choose the same way twice. Two shared terms with one label
    leave the reader to choose. A profile term is not compared: its label is the
    name that its agency uses, and CONVENTIONS section 6 keeps it beside the
    shared term that it maps to.
    """
    builds = defaultdict(list)  # a problem -> the build files that have it
    roots = sorted((base / DEFAULT_BUILD_ROOT).parent.glob("*.ttl"))
    names = set()
    parsed = {}
    for root in roots:
        graph = _import_closure(root, base=base, require_resolved_imports=True, parsed=parsed)
        problems = []
        by_name = defaultdict(set)
        for predicate in (RDFS.label, SKOS.prefLabel):
            by_subject_language = defaultdict(set)
            for subject, _, obj in graph.triples((None, predicate, None)):
                language = (getattr(obj, "language", None) or "").lower() or None  # @EN is @en
                by_subject_language[(subject, language)].add(str(obj))
                retired = (subject, OWL.deprecated, Literal(True)) in graph
                if SHARED_TERM.fullmatch(str(subject)) and not retired:
                    # A label with no language, or with a region such as en-CA, is compared as English.
                    by_name[(_collapse(str(obj)), (language or "en").split("-")[0])].add(str(subject))
            for (subject, language), values in by_subject_language.items():
                if len(values) > 1:
                    rendered = ", ".join(repr(v) for v in sorted(values))
                    problems.append(
                        f"{subject} has {len(values)} "
                        f"{predicate.n3(graph.namespace_manager)} values "
                        f"in @{language}: {rendered}"
                    )
        for (name, language), subjects in by_name.items():
            if len(subjects) > 1:
                problems.append(
                    f"{len(subjects)} shared terms have the label {name!r}@{language}: {', '.join(sorted(subjects))}"
                )
        names |= by_name.keys()
        for subject in set(graph.subjects(RDFS.label, None)) & set(graph.subjects(SKOS.prefLabel, None)):
            labels = {str(o) for o in graph.objects(subject, RDFS.label)}
            preferred = {str(o) for o in graph.objects(subject, SKOS.prefLabel)}
            for label, pref in product(sorted(labels), sorted(preferred)):
                if label != pref and _collapse(label) == _collapse(pref):
                    problems.append(
                        f"{subject} rdfs:label {label!r} differs from "
                        f"skos:prefLabel {pref!r} by case or whitespace only"
                    )
        for problem in problems:
            builds[problem].append(str(root.relative_to(base)))
    failures = [f"{', '.join(files)}: {problem}" for problem, files in sorted(builds.items())]
    return _result(5, failures, {"build files with their imports": len(roots), "labels of shared smn terms": len(names)})


def main() -> None:
    self_test_class_semantic_relations()
    self_test_checks()
    failures = []
    for check in (
        check_foreign_subjects,
        check_tier_mixing,
        check_dual_typing,
        check_foreign_subject_labels,
        check_label_unambiguity,
        check_class_semantic_relations,
    ):
        found, scope = _run(check)
        failures += found
        print(scope)
    if failures:
        for failure in failures:
            print(failure)
        raise SystemExit(1)
    print("Mapping policy verified: no foreign-subject axioms outside alignment "
          "modules, no tier-mixed pairs in the default build, no IRI that is both a "
          "class or property and a SKOS concept, "
          "no labels on foreign-namespace subjects, one label per subject per "
          "language and one shared smn term per label in every build closure, no SKOS "
          "link on a class in any build file, module or view.")


if __name__ == "__main__":
    main()
