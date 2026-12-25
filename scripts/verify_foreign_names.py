#!/usr/bin/env python3
"""Fail on a SOSA, PROV-O or Darwin Core name that is not in our copy of its owner's file.

Until 2026-12-24 module 06 had a cross-reference from sosa:ObservingProcedure to
dwc:protocol and to a Protocol term of the Darwin Core Data Package, and
alignment-main pointed at sosa:Property. None of the four names a term that its
owner publishes: the SOSA Recommendation has no such terms, and both TDWG addresses
answered 404. make verify-superclass-declarations could not see it, because it reads
only the objects of rdfs:subClassOf.

The check reads every Turtle file under ontology/ except the copies in ontology/imports/.
It compares every IRI in these three families, as subject, predicate or object, with the
names in a byte copy of the owner's own file:

- SOSA: sosa.ttl, the 2017 Recommendation, which smn follows (hub item B-107);
- PROV-O: prov-o.ttl;
- Darwin Core: dwc-terms.ttl, from http://rs.tdwg.org/dwc/terms.ttl on 2026-12-24.
  Every other TDWG list fails, also a real one such as dwciri:, because smn uses none
  and has no copy. To use one, put its file in ontology/imports/ and name it in FAMILIES.

The object of owl:imports or dcterms:source is a document and not a term, so it is left
out. When an owner publishes a new term that smn wants, replace the copy with the
owner's new file. I-ADOPT, OBO and gcdfo have no copy here, so a wrong name from them
still passes.

Before it reads the ontology, the check runs on a built-in fixture that has the four
old names and some good ones.

Retires when: smn, gcdfo and the PSC vocabularies share one check that looks up every
outside term in a pinned list.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import DCTERMS, OWL

ROOT = Path(__file__).resolve().parents[1]
IMPORTS = ROOT / "ontology" / "imports"

# (file, name) pairs that may stay for now. The property view on main maps
# smn:Characteristic to sosa:Property, and the change that retires that class removes
# the line. The check says when an entry here is no longer needed.
KNOWN = {
    ("ontology/views/salmon-data-metamodel-property.ttl", "http://www.w3.org/ns/sosa/Property"),
}

# Links whose object is a document.
DOCUMENT_LINKS = {OWL.imports, DCTERMS.source}

# Address prefixes of one owner -> the copies of its files in ontology/imports/.
FAMILIES = {
    ("http://www.w3.org/ns/sosa/",): ("sosa.ttl",),
    ("http://www.w3.org/ns/prov#",): ("prov-o.ttl",),
    ("http://rs.tdwg.org/", "https://rs.tdwg.org/"): ("dwc-terms.ttl",),
}


def published_names() -> dict[tuple[str, ...], set[str]]:
    """The names that each owner's own files describe."""
    names = {}
    for prefixes, filenames in FAMILIES.items():
        names[prefixes] = set()
        for filename in filenames:
            graph = Graph().parse(IMPORTS / filename, format="turtle")
            found = {str(term) for term in graph.subjects() if str(term).startswith(prefixes)}
            if not found:
                raise SystemExit(f"ontology/imports/{filename} describes no term under {' or '.join(prefixes)}")
            names[prefixes] |= found
    return names


def names_used(graph: Graph) -> set[str]:
    """Every IRI in the graph except the namespaces and the addresses of imported documents."""
    return {
        str(term)
        for triple in graph
        if triple[1] not in DOCUMENT_LINKS
        for term in triple
        if isinstance(term, URIRef) and not str(term).endswith(("/", "#"))
    }


def owners_files(name: str) -> str:
    """The copies that a name of the three families is looked up in."""
    return next(" or ".join(files) for prefixes, files in FAMILIES.items() if name.startswith(prefixes))


def split_names(used: set[str], published: dict[tuple[str, ...], set[str]]) -> tuple[set[str], set[str]]:
    """Return (the names in the owner's file, the names that are not), for the three families only."""
    good, bad = set(), set()
    for name in used:
        for prefixes, known in published.items():
            if name.startswith(prefixes):
                (good if name in known else bad).add(name)
    return good, bad


FIXTURE = """
@prefix ex: <http://example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix dwc: <http://rs.tdwg.org/dwc/terms/> .

# Good names, and an import that is a document.
<http://example.org/file> owl:imports <http://rs.tdwg.org/dwc/terms/Event.ttl> , <http://www.w3.org/ns/sosa/prov> .
sosa:Procedure rdfs:seeAlso dwc:Protocol , dwc:samplingProtocol .
ex:property a sosa:ObservableProperty ; prov:wasDerivedFrom ex:source .

# Names that nobody publishes: subject, object, object in another TDWG list, class, predicate.
sosa:ObservingProcedure rdfs:seeAlso dwc:protocol , <https://rs.tdwg.org/dwc/dp/terms/Protocol> .
ex:other a sosa:Property ; prov:noSuchLink ex:source .
"""
FIXTURE_GOOD = {
    "http://www.w3.org/ns/sosa/Procedure",
    "http://www.w3.org/ns/sosa/ObservableProperty",
    "http://www.w3.org/ns/prov#wasDerivedFrom",
    "http://rs.tdwg.org/dwc/terms/Protocol",
    "http://rs.tdwg.org/dwc/terms/samplingProtocol",
}
FIXTURE_BAD = {
    "http://www.w3.org/ns/sosa/ObservingProcedure",
    "http://www.w3.org/ns/sosa/Property",
    "http://www.w3.org/ns/prov#noSuchLink",
    "http://rs.tdwg.org/dwc/terms/protocol",
    "https://rs.tdwg.org/dwc/dp/terms/Protocol",
}


def main() -> None:
    published = published_names()
    good, bad = split_names(names_used(Graph().parse(data=FIXTURE, format="turtle")), published)
    if good != FIXTURE_GOOD or bad != FIXTURE_BAD:
        raise SystemExit(
            "The built-in fixture failed, so the check does not work.\n"
            f"  passed by mistake: {sorted(FIXTURE_BAD - bad)}\n"
            f"  reported by mistake: {sorted(bad - FIXTURE_BAD)}"
        )

    used: set[str] = set()
    known = set()
    places = defaultdict(list)
    for path in sorted((ROOT / "ontology").rglob("*.ttl")):
        if IMPORTS in path.parents:
            continue
        file = path.relative_to(ROOT).as_posix()
        good, bad = split_names(names_used(Graph().parse(path, format="turtle")), published)
        used |= good
        for name in bad:
            if (file, name) in KNOWN:
                known.add((file, name))
            else:
                places[name].append(file)
    if places:
        lines = [
            f"{name} is not in ontology/imports/{owners_files(name)}: {', '.join(files)}"
            for name, files in sorted(places.items())
        ]
        raise SystemExit(
            "\n".join(lines) + "\nUse a name that the file has. If the owner does publish this one, update the copy, "
            "or add a copy of the list that has it and name it in FAMILIES in this script (CONVENTIONS 5b rule 7)."
        )
    if not used:
        raise SystemExit("Found no SOSA, PROV-O or Darwin Core name, so there is nothing to check.")
    print(
        f"Foreign names verified: {len(used)} SOSA, PROV-O and Darwin Core names in use are in the owners' files; "
        f"known exceptions: {len(known)}."
    )
    for file, name in sorted(set(KNOWN) - known):
        print(f"  Remove the entry for {file} from KNOWN: the file no longer names {name}.")


if __name__ == "__main__":
    main()
