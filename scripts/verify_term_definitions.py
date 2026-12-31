#!/usr/bin/env python3
"""Fail the build when a local smn term has no definition, or a retired one leads nowhere.

A local term is an smn: IRI that a file in ontology/modules/ types as a class or
property, with any type in SCHEMA_KINDS of verify_mapping_policy.py except a
datatype, or as a SKOS concept or concept scheme. Its definition must be in the
property CONVENTIONS section 10 names for its kind: skos:definition for a SKOS
term, obo:IAO_0000115 for anything else.
definition_property() below is the only place that rule is written in code.
require_term_annotations() in verify_year_age_semantic_contract.py calls
has_definition() from here rather than keeping its own copy.

There are two exceptions. The first is a retired term: one marked
owl:deprecated true whose note begins with the word "Deprecated" needs no
definition, because nobody may use it for new data and nobody may invent a
meaning for it. The note is in the property for its kind that note_property()
names, skos:note or rdfs:comment (CONVENTIONS section 9, ruled 2026-12-24).
The mark and the notice go together on every local term, whether or not it has a
definition: a term with only one of the two fails. Some retired terms keep a
sourced definition, so asking for the pair only where a definition is missing
would let those terms lose their mark unseen. A term with the type
owl:DeprecatedClass or owl:DeprecatedProperty needs both too.

The second is a row in ontology/definition-exemptions.csv. Every row names the
queue item that will retire it, meaning the item that will write the definition
or retire the term; the ids are items in the metasalmon hub queue (queue/items/
in salmon-data-mobilization/metasalmon). A row retires with its gap, so this
check also fails on a stale row: one whose term now has a definition, is
retired with a notice, or is no longer a local term. The change that closes a
gap must therefore delete its row as well, so no row outlives its gap. The file
exists only while it has rows. The first 43 gaps closed on 2026-12-24 and the
file went with them, so today every local term has a definition or a notice. A
new gap that cannot be closed at once brings the file back, with the header
term,retired_by and one row. A new term gets no row: it needs its definition, and
the source of it, before it is added (CONVENTIONS section 10). The check cannot see
that a term is new and accepts such a row, so look for one when you review.

A marked term must also have a pointer to the term to use now, in
dcterms:isReplacedBy or rdfs:seeAlso, and no pointer to an smn term may end on
a term that is retired too. A program follows the pointer and cannot read the
note. dcterms:isReplacedBy may not name an address that is no term: a file (<>),
an smn address that ontology/modules/ does not declare as a term, a namespace or
an ontology. An outside address is refused as a namespace or an ontology when a
file under ontology/ has a prefix for it or declares it as an owl:Ontology, when
it ends with #, or when a module uses a name below it. A type for it in an
alignment module says that it is a term, such as a list of an outside vocabulary.
Any other outside address passes. An rdfs:seeAlso to an smn address that is no
term, or to a file, does not count. Any other rdfs:seeAlso counts, also a link to
a web page that the term had before it was retired, so read the pointer yourself
when you retire a term.
verify_foreign_names.py finds a pointer to an smn term that does not exist. Today
each retired term has a pointer, so there is no exception for a term that nothing
replaces. When the first one comes, name that term in an exception here. An empty
new_iri in docs/migrations/smn-internal-renames.csv is not enough: a term that has
only a rdfs:seeAlso pointer has an empty one too.

The check reads presence only. It judges no definition, so it decides nothing
about what a term means.

Before it reads the ontology, it runs against a built-in fixture. A planted
undefined term, a SKOS term defined only in the OWL property, three stale rows,
a mark with no notice and a notice with no mark, each on a term with a
definition and on one without, and a retired term with no pointer, or with a
pointer to another retired term or to an address that is no term, must be
reported. Nothing may be reported once
the undefined terms are defined, the retired ones have all their parts and the
stale rows are gone. The positive control is there because a check that cannot fail
looks exactly like one that passes.

Retires when: a gate shared with smn's sibling vocabularies enforces this
per-kind rule over smn's local terms, which would make this copy redundant.
"""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

from verify_mapping_policy import SCHEMA_KINDS

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "ontology" / "modules"
EXEMPTIONS = ROOT / "ontology" / "definition-exemptions.csv"

SMN = "https://w3id.org/smn/"
IAO_DEFINITION = URIRef("http://purl.obolibrary.org/obo/IAO_0000115")
SKOS_KINDS = frozenset({SKOS.Concept, SKOS.ConceptScheme})
LOCAL_KINDS = SKOS_KINDS | SCHEMA_KINDS - {RDFS.Datatype, OWL.DataRange}
# The shape of a hub queue id: a letter prefix, a hyphen and a number (B-232).
QUEUE_ID = re.compile(r"[A-Z]+-[0-9]+")
# An address on the web that is not one of smn.
OUTSIDE = re.compile(r"https?://(?!w3id\.org/smn(?:[/#]|$))")

PROPERTY_CURIES = {
    IAO_DEFINITION: "obo:IAO_0000115",
    SKOS.definition: "skos:definition",
    RDFS.comment: "rdfs:comment",
    SKOS.note: "skos:note",
}


def definition_property(*, skos_term: bool) -> URIRef:
    """Where a term's definition belongs: skos:definition for SKOS, IAO_0000115 otherwise."""
    return SKOS.definition if skos_term else IAO_DEFINITION


def has_definition(graph: Graph, term: URIRef, *, skos_term: bool) -> bool:
    """Whether the term carries the definition property for its kind. Presence only."""
    return (term, definition_property(skos_term=skos_term), None) in graph


def note_property(*, skos_term: bool) -> URIRef:
    """Where a retired term's notice belongs: skos:note for SKOS, rdfs:comment otherwise."""
    return SKOS.note if skos_term else RDFS.comment


def is_marked(graph: Graph, term: URIRef) -> bool:
    """Whether the term is marked owl:deprecated true."""
    return (term, OWL.deprecated, Literal(True)) in graph


def has_notice(graph: Graph, term: URIRef, *, skos_term: bool) -> bool:
    """Whether the term carries a note that says it is deprecated."""
    return any(
        str(note).startswith("Deprecated")
        for note in graph.objects(term, note_property(skos_term=skos_term))
    )


def curie(term: URIRef) -> str:
    return "smn:" + str(term)[len(SMN):] if str(term).startswith(SMN) else f"<{term}>"


def namespaces_and_ontologies(graph: Graph) -> set[str]:
    """The addresses that the graph has a prefix for or declares as an ontology, with no / or # at the end.

    Read the graph with bind_namespaces="none", or it also has the prefixes that rdflib knows.
    """
    addresses = [name for _, name in graph.namespaces()] + list(graph.subjects(RDF.type, OWL.Ontology))
    return {str(address).rstrip("/#") for address in addresses}


def is_no_term(graph: Graph, address: URIRef, no_terms: set[str]) -> bool:
    """Whether the address is a file (<>), an smn address that the graph does not declare, a namespace or an ontology.

    no_terms has the namespaces_and_ontologies() of every file under ontology/.
    """
    if (address, RDF.type, None) in graph:
        return (address, RDF.type, OWL.Ontology) in graph
    if not OUTSIDE.match(address) or address.endswith("#"):
        return True
    text = address.rstrip("/#")
    names = (str(name) for triple in graph for name in triple if isinstance(name, URIRef) and name != address)
    return text in no_terms or any(name.startswith((text + "/", text + "#")) for name in names)


def pointer_problem(graph: Graph, term: URIRef, no_terms: set[str]) -> str | None:
    """Why a retired term does not lead to a term that is in use, or None when it does."""
    replaced = {target for target in graph.objects(term, DCTERMS.isReplacedBy) if isinstance(target, URIRef)}
    if wrong := sorted(curie(target) for target in replaced if is_no_term(graph, target, no_terms)):
        return (f"has dcterms:isReplacedBy {', '.join(wrong)}, which is no term: it is a namespace, an ontology, "
                "a file or an smn address that no module declares")
    targets = replaced | {
        target for target in graph.objects(term, RDFS.seeAlso)
        if isinstance(target, URIRef) and (OUTSIDE.match(target) or not is_no_term(graph, target, no_terms))
    }
    if not targets:
        return "is marked, but has no dcterms:isReplacedBy and no rdfs:seeAlso to a term"
    retired = sorted(curie(t) for t in targets if str(t).startswith(SMN) and is_marked(graph, t))
    return f"points to {', '.join(retired)}, which is retired too" if retired else None


def local_terms(graph: Graph) -> dict[URIRef, bool]:
    """Every local term in the graph, mapped to whether it is a SKOS term."""
    terms: dict[URIRef, bool] = {}
    for kind in LOCAL_KINDS:
        for term in graph.subjects(RDF.type, kind):
            if isinstance(term, URIRef) and str(term).startswith(SMN):
                terms[term] = terms.get(term, False) or kind in SKOS_KINDS
    return terms


def read_exemptions(path: Path) -> tuple[dict[URIRef, tuple[int, str]], list[str]]:
    """The file's rows as {term: (line, queue id)}, and a problem for each malformed row."""
    rows: dict[URIRef, tuple[int, str]] = {}
    problems: list[str] = []
    if not path.exists():
        return rows, problems
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["term", "retired_by"]:
            return rows, [f"the header must be exactly 'term,retired_by', not {reader.fieldnames!r}"]
        for row in reader:
            line = reader.line_num
            if None in row or row["retired_by"] is None:
                problems.append(f"line {line}: a row has exactly two fields, term and retired_by")
                continue
            text, queue_id = row["term"].strip(), row["retired_by"].strip()
            if not text.startswith("smn:") or text == "smn:":
                problems.append(f"line {line}: {text!r} is not an smn: term")
                continue
            if not QUEUE_ID.fullmatch(queue_id):
                problems.append(
                    f"line {line}: {text} names {queue_id!r} to retire it, which is not a queue id"
                )
            term = URIRef(SMN + text[len("smn:"):])
            if term in rows:
                problems.append(f"line {line}: {text} already has a row, at line {rows[term][0]}")
                continue
            rows[term] = (line, queue_id)
    return rows, problems


def find_problems(graph: Graph, rows: dict[URIRef, tuple[int, str]], no_terms: set[str]) -> tuple[
    dict[URIRef, bool], list[URIRef], list[tuple[URIRef, str]], list[tuple[URIRef, str]]
]:
    """Return the local terms, the open gaps with no row, and with its reason each
    half-retired term and each stale row.

    An open gap is a term that has no definition and is not retired. A half-retired
    term has the mark or the notice but not both, or has a mark and no good pointer;
    it is reported as that, whether or not it has a definition or a row, and not also
    as an open gap.
    """
    terms = local_terms(graph)
    missing: list[URIRef] = []
    half_retired: list[tuple[URIRef, str]] = []
    retired: set[URIRef] = set()
    for term in sorted(terms, key=str):
        marked = is_marked(graph, term)
        notice = has_notice(graph, term, skos_term=terms[term])
        where = PROPERTY_CURIES[note_property(skos_term=terms[term])]
        if marked and notice:
            retired.add(term)
        elif marked:
            half_retired.append((term, f"is marked, but has no notice in {where}"))
        elif notice:
            half_retired.append((term, f"has a notice in {where}, but is not marked"))
        elif {OWL.DeprecatedClass, OWL.DeprecatedProperty}.intersection(graph.objects(term, RDF.type)):
            half_retired.append((term, "has a deprecated type, but is not marked and has no notice"))
        elif term not in rows and not has_definition(graph, term, skos_term=terms[term]):
            missing.append(term)
        if marked and (reason := pointer_problem(graph, term, no_terms)):
            half_retired.append((term, reason))
    stale: list[tuple[URIRef, str]] = []
    for term in sorted(rows, key=str):
        if term not in terms:
            stale.append((term, "is not a local term in ontology/modules/"))
        elif has_definition(graph, term, skos_term=terms[term]):
            where = PROPERTY_CURIES[definition_property(skos_term=terms[term])]
            stale.append((term, f"has a definition now, in {where}"))
        elif term in retired:
            stale.append((term, "is deprecated now, with a notice"))
    return terms, missing, half_retired, stale


FIXTURE = """
@prefix smn: <https://w3id.org/smn/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

smn:Defined a owl:Class ; obo:IAO_0000115 "A defined class." .
smn:Planted a owl:Class .
smn:PlantedRdfsClass a rdfs:Class .
smn:PlantedLink a rdf:Property .
smn:Datatype a rdfs:Datatype .
smn:WrongProperty a skos:Concept ; obo:IAO_0000115 "Defined in the OWL property." .
smn:Exempted a owl:ObjectProperty .
smn:ExemptedButDefined a skos:ConceptScheme ; skos:definition "A defined scheme." .
smn:Retired a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." .
smn:RetiredConcept a skos:Concept ; owl:deprecated true ; skos:note "Deprecated. Use another." .
smn:ExemptedButRetired a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. No use." .
smn:RetiredNoNotice a owl:Class ; owl:deprecated true ; rdfs:comment "An editorial comment." .
smn:NoticeNoMark a owl:Class ; owl:deprecated false ; rdfs:comment "Deprecated. Use smn:Defined." .
smn:DefinedRetired a owl:Class ; obo:IAO_0000115 "A defined class." ; owl:deprecated true ;
  rdfs:comment "Deprecated. Use smn:Defined." .
smn:DefinedNoNotice a owl:Class ; obo:IAO_0000115 "A defined class." ; owl:deprecated true .
smn:DefinedNoMark a skos:Concept ; skos:definition "A defined concept." ;
  skos:note "Deprecated. Use another." .
smn:DeprecatedType a owl:DeprecatedClass ; obo:IAO_0000115 "A defined class." .
smn:DeprecatedLink a owl:DeprecatedProperty ; obo:IAO_0000115 "A defined property." .
smn:NoPointer a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." .
smn:TextPointer a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  dcterms:isReplacedBy "smn:Defined" .
smn:ReplacedByRetired a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Retired." ;
  dcterms:isReplacedBy smn:Retired .
smn:SeeAlsoRetired a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Retired." ;
  rdfs:seeAlso smn:Defined , smn:Retired .

# Pointers that are no term: a namespace, the file itself, the ontology, a module, and a namespace
# and an ontology outside smn.
<https://w3id.org/smn/modules/02> a owl:Ontology ; rdfs:seeAlso <https://example.org/terms/Good> .
smn:ReplacedByNamespace a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  dcterms:isReplacedBy smn: .
smn:ReplacedByFile a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  dcterms:isReplacedBy <> ; rdfs:seeAlso smn:Defined .
smn:ReplacedByOntology a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  dcterms:isReplacedBy <https://w3id.org/smn> .
smn:ReplacedByModule a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  dcterms:isReplacedBy <https://w3id.org/smn/modules/02> .
smn:ReplacedByOutsideNamespace a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  dcterms:isReplacedBy <https://example.org/terms/> .
smn:ReplacedByOutsideOntology a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  dcterms:isReplacedBy <https://example.org/terms> .
smn:SeeAlsoNamespace a owl:Class ; owl:deprecated true ; rdfs:comment "Deprecated. Use smn:Defined." ;
  rdfs:seeAlso smn: , <> , <https://w3id.org/smn/modules/02> , <https://w3id.org/smn/views/other> .

# The pointers of the other retired terms are good. A term can have an address below it, one outside
# smn can end with / or be the first part of a longer name, a link to a namespace does no harm beside
# a good pointer, and an outside page with addresses below it counts.
<https://w3id.org/smn/Defined/Part> rdfs:seeAlso smn:Defined .
smn:Retired rdfs:seeAlso smn:Defined .
smn:RetiredConcept dcterms:isReplacedBy <https://example.org/concept/> , <https://example.org/terms/Go> ;
  rdfs:seeAlso smn: .
smn:ExemptedButRetired rdfs:seeAlso <https://example.org/terms> .
smn:RetiredNoNotice dcterms:isReplacedBy smn:Defined .
smn:DefinedRetired dcterms:isReplacedBy smn:Defined .
smn:DefinedNoNotice dcterms:isReplacedBy smn:Defined .

# A name below an address that has no prefix here, and a list with a type and a member below it.
smn:Defined <https://example.org/links/by> <https://example.org/list/a> .
<https://example.org/list/> a skos:Collection .
"""

# Another file under ontology/, which is no module.
FIXTURE_OTHER = """
@prefix iao: <http://purl.obolibrary.org/obo/IAO_> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
<https://w3id.org/smn/views/other> a owl:Ontology .
<https://example.org/other-ontology> a owl:Ontology .
<https://example.org/hash#> a owl:Ontology .
<https://w3id.org/smn/views/other#Term> a owl:Class .
"""
# An address -> whether dcterms:isReplacedBy may name it.
FIXTURE_ADDRESSES = {
    "https://w3id.org/smn/Defined": True,
    "http://purl.obolibrary.org/obo/IAO_0000109": True,
    "http://purl.org/dc/terms/title": True,
    "https://example.org/list/": True,
    "https://example.org/other-ontology-2": True,
    "http://purl.obolibrary.org/obo/IAO_": False,
    "http://purl.org/dc/terms/": False,
    "http://purl.org/dc/terms": False,
    "https://example.org/links/": False,
    "https://example.org/nothing-below#": False,
    "https://example.org/other-ontology": False,
    "https://example.org/hash": False,
    "https://w3id.org/smn/views/other": False,
    "https://w3id.org/smn/views/other#Term": False,
    "https://w3id.org/smn/modules/99-none": False,
    "https://w3id.org/smn/profile/x/Misspelled": False,
}


def self_test() -> list[str]:
    """Run the check on FIXTURE and return what it got wrong, which is nothing when it works."""
    graph = Graph(bind_namespaces="none").parse(data=FIXTURE, format="turtle")
    other = Graph(bind_namespaces="none").parse(data=FIXTURE_OTHER, format="turtle")
    no_terms = namespaces_and_ontologies(graph) | namespaces_and_ontologies(other)
    smn = {name: URIRef(SMN + name) for name in (
        "Planted", "PlantedRdfsClass", "PlantedLink", "WrongProperty", "Exempted", "ExemptedButDefined", "Gone",
        "ExemptedButRetired", "RetiredNoNotice", "NoticeNoMark", "DefinedNoNotice",
        "DefinedNoMark", "NoPointer", "TextPointer", "ReplacedByRetired", "SeeAlsoRetired",
        "Defined", "Retired", "DeprecatedType", "DeprecatedLink", "ReplacedByNamespace", "ReplacedByFile",
        "ReplacedByOntology", "ReplacedByModule", "ReplacedByOutsideNamespace", "ReplacedByOutsideOntology",
        "SeeAlsoNamespace",
    )}
    undefined = {smn[n] for n in ("Planted", "PlantedRdfsClass", "PlantedLink", "WrongProperty")}
    half = {smn[n] for n in (
        "RetiredNoNotice", "NoticeNoMark", "DefinedNoNotice", "DefinedNoMark",
        "NoPointer", "TextPointer", "ReplacedByRetired", "SeeAlsoRetired", "DeprecatedType", "DeprecatedLink",
        "ReplacedByNamespace", "ReplacedByFile", "ReplacedByOntology", "ReplacedByModule",
        "ReplacedByOutsideNamespace", "ReplacedByOutsideOntology", "SeeAlsoNamespace",
    )}
    outdated = {smn[n] for n in ("ExemptedButDefined", "ExemptedButRetired", "Gone")}
    rows = {term: (line, "B-1") for line, term in enumerate(
        [smn["Exempted"], *sorted(outdated)], start=2
    )}
    errors = [
        f"took {address} for {'no term' if is_term else 'a term'}" for address, is_term in FIXTURE_ADDRESSES.items()
        if is_no_term(graph, URIRef(address), no_terms) == is_term
    ]
    _, missing, half_retired, stale = find_problems(graph, rows, no_terms)
    if set(missing) != undefined:
        errors.append(f"reported {sorted(map(curie, missing))} as undefined, "
                      f"expected {sorted(map(curie, undefined))}")
    if {term for term, _ in half_retired} != half:
        errors.append(f"reported {sorted(curie(t) for t, _ in half_retired)} as half retired, "
                      f"expected {sorted(map(curie, half))}")
    if {term for term, _ in stale} != outdated:
        errors.append(f"reported {sorted(curie(t) for t, _ in stale)} as stale, "
                      f"expected {sorted(map(curie, outdated))}")
    for name in ("Planted", "PlantedRdfsClass", "PlantedLink"):
        graph.add((smn[name], IAO_DEFINITION, Literal("Now defined.")))
    graph.add((smn["WrongProperty"], SKOS.definition, Literal("Now defined.")))
    for name in ("RetiredNoNotice", "DefinedNoNotice", "DeprecatedType", "DeprecatedLink"):
        graph.add((smn[name], RDFS.comment, Literal("Deprecated. Use smn:Defined.")))
    for name in ("NoticeNoMark", "DefinedNoMark", "DeprecatedType", "DeprecatedLink"):
        graph.set((smn[name], OWL.deprecated, Literal(True)))
        graph.add((smn[name], RDFS.seeAlso, smn["Defined"]))
    for name in ("NoPointer", "TextPointer", "ReplacedByRetired", "ReplacedByNamespace", "ReplacedByFile",
                 "ReplacedByOntology", "ReplacedByModule", "ReplacedByOutsideNamespace",
                 "ReplacedByOutsideOntology", "SeeAlsoNamespace"):
        graph.set((smn[name], DCTERMS.isReplacedBy, smn["Defined"]))
    graph.remove((smn["SeeAlsoRetired"], RDFS.seeAlso, smn["Retired"]))
    for term in outdated:
        del rows[term]
    _, missing, half_retired, stale = find_problems(graph, rows, no_terms)
    if missing or half_retired or stale:
        errors.append("still reported problems after the fixture's terms were defined "
                      "or retired and its stale rows deleted")
    return errors


def main() -> int:
    errors = self_test()
    if errors:
        print("The term definition check failed its own fixture, so its verdict "
              "on the ontology cannot be trusted:")
        for error in errors:
            print(f"  {error}")
        return 1

    graph = Graph()
    typed_in: dict[URIRef, list[str]] = {}
    no_terms: set[str] = set()
    for path in sorted((ROOT / "ontology").rglob("*.ttl")):
        part = Graph(bind_namespaces="none").parse(path, format="turtle")
        no_terms |= namespaces_and_ontologies(part)
        if path.parent != MODULES:
            continue
        for term in local_terms(part):
            typed_in.setdefault(term, []).append(path.name)
        graph += part

    exemptions = EXEMPTIONS.relative_to(ROOT).as_posix()
    rows, malformed = read_exemptions(EXEMPTIONS)
    terms, missing, half_retired, stale = find_problems(graph, rows, no_terms)

    if not terms:
        print(f"Found no local terms in {MODULES.relative_to(ROOT).as_posix()}/. "
              "The check is not reading what it thinks it is, so it cannot pass.")
        return 1
    retired = {term for term in terms if is_marked(graph, term)}
    if not retired:
        print("Found no retired term, so no pointer was tested. A retired term stays in its "
              "module (CONVENTIONS section 9), so the check does not see the marks.")
        return 1

    if missing or half_retired or stale or malformed:
        print("Term definition check failed.")
        if missing:
            print(f"\nLocal terms with no definition and no row in {exemptions}: {len(missing)}")
            print("Write the definition. A new term gets no row: do not add it before it has "
                  "its definition and the source of it (CONVENTIONS section 10). If the term was "
                  "here before your change and its definition cannot be written yet, add a row naming "
                  "the queue item that will write it, under the header term,retired_by "
                  "if the file does not exist. A retired term may instead carry "
                  "owl:deprecated true and a note that begins with \"Deprecated\", in "
                  "rdfs:comment for an OWL term and skos:note for a SKOS term.")
            for term in missing:
                where = PROPERTY_CURIES[definition_property(skos_term=terms[term])]
                print(f"  {curie(term)} ({', '.join(typed_in[term])}) needs {where}")
        if half_retired:
            print(f"\nTerms that are only half retired: {len(half_retired)}")
            print("A retired term needs owl:deprecated true, a note that begins with "
                  "\"Deprecated\", and a pointer to the term to use now in dcterms:isReplacedBy "
                  "or rdfs:seeAlso (CONVENTIONS section 9). A term in use has no mark and no such note. "
                  "If a refused outside address is a term, give it a type in an alignment module.")
            for term, reason in half_retired:
                print(f"  {curie(term)} ({', '.join(typed_in[term])}) {reason}")
        if stale:
            print(f"\nStale rows in {exemptions}: {len(stale)}")
            print("A row retires with its gap, so delete it.")
            for term, reason in stale:
                line, queue_id = rows[term]
                print(f"  line {line}: {curie(term)} (retired by {queue_id}) {reason}")
        if malformed:
            print(f"\nMalformed rows in {exemptions}: {len(malformed)}")
            for problem in malformed:
                print(f"  {problem}")
        return 1

    by_item = Counter(queue_id for _, queue_id in rows.values())
    counts = ", ".join(f"{queue_id}: {n}" for queue_id, n in sorted(by_item.items()))
    defined = {term for term in terms if has_definition(graph, term, skos_term=terms[term])}
    print(f"Term definitions verified: {len(terms)} local terms in ontology/modules/, "
          f"{len(defined)} defined ({len(defined & retired)} of them retired), "
          f"{len(retired - defined)} retired with a notice and no definition, "
          f"{len(retired)} retired with a pointer to a term or a page, and none to a retired smn: term, "
          + (f"{len(rows)} exempted by {exemptions} ({counts})." if rows else "none exempted."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
