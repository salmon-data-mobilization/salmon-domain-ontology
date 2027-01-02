#!/usr/bin/env python3
"""Fail on a name that its owner does not publish, and on a prefix with two addresses.

The owners are SOSA, PROV-O, Darwin Core, I-ADOPT, gcdfo and smn.

Until 2026-12-24 module 06 had a cross-reference from sosa:ObservingProcedure to
dwc:protocol and to a Protocol term of the Darwin Core Data Package, and
alignment-main pointed at sosa:Property. None of the four names a term that its
owner publishes: the SOSA Recommendation has no such terms, and both TDWG addresses
answered 404. make verify-superclass-declarations could not see it, because it reads
only the objects of rdfs:subClassOf.

The check reads every Turtle file under ontology/ except the copies in ontology/imports/.
It compares every IRI in these families, as subject, predicate, object or datatype of a
literal, with the names that the owner publishes:

- SOSA: sosa.ttl, the 2017 Recommendation, which smn follows (hub item B-107);
- PROV-O: prov-o.ttl;
- Darwin Core: dwc-terms.ttl, from http://rs.tdwg.org/dwc/terms.ttl on 2026-12-24.
  Every other TDWG list fails, also a real one such as dwciri:, because smn uses none
  and has no copy. To use one, put its file in ontology/imports/ and name it in FAMILIES;
- I-ADOPT: iadopt.ttl, version 1.1.0, CC BY 4.0, which its authors name in the file. It
  is docs/ontology.ttl of github.com/i-adopt/ontology at commit
  604a560a5826d4c9102060a85eca00b15dc30ef9;
- gcdfo: gcdfo-names.txt, the names that docs/gcdfo.ttl of dfo-salmon-ontology declares.
  It is a list and not a copy, because other checks read every Turtle file in
  ontology/imports/, and gcdfo 0.0.9 has parents of its own for smn terms. A name that
  only another file of gcdfo declares, such as a subarea, fails;
- smn: the names that ontology/modules/ declares as one of SMN_KINDS, and each shape and
  ontology under ontology/. Another type is not a declaration: module 06 gives
  smn:broodYear, which module 02 declares, a second type, and a misspelled name there must
  fail. The addresses below smn/modules/, smn/profile/, smn/views/ and smn/example/ are not
  looked up, so a wrong name there passes.

A namespace is a name like any other. So gcdfo: with the name left off fails, and sosa: passes,
because sosa.ttl describes that address as its ontology.

The object of owl:imports, dcterms:source, owl:versionIRI or owl:priorVersion is a document
and not a term, so it is left out. When an owner publishes a new term that smn wants,
replace the copy with the owner's new file. For gcdfo, take the commit to pin and run:

  mkdir -p release/tmp
  git -C ../dfo-salmon-ontology show COMMIT:docs/gcdfo.ttl > release/tmp/gcdfo.ttl
  python3 scripts/verify_foreign_names.py --list-gcdfo release/tmp/gcdfo.ttl COMMIT > ontology/imports/gcdfo-names.txt

Then write the new checksum in CHECKSUMS. The checksum stops a change of a copy by hand.

OBO, QUDT and every other outside name are for later: they have no list here, so a wrong
one still passes.

A wrong address in a prefix line moves every name of that prefix to a place where nothing is
looked up. So the check also compares the prefix lines of the same files. A prefix must have the
same address in all of them, and two addresses must not differ only in http or https, in www, or
in the / or # at the end. It cannot see a wrong address when no other line has that prefix or
nearly that address. OWN_ADDRESSES are left out, because two files may use one prefix, such as
ex:, for two of them.

Before it reads the ontology, the check runs on a built-in fixture that has the four
old names, more wrong names and some good ones.

Retires when: smn, gcdfo and the PSC vocabularies share one check that looks up every
outside term in a pinned list.
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SH, SKOS

from verify_mapping_policy import SCHEMA_KINDS
from verify_term_definitions import LOCAL_KINDS

ROOT = Path(__file__).resolve().parents[1]
IMPORTS = ROOT / "ontology" / "imports"
MODULES = ROOT / "ontology" / "modules"

# (file, name) pairs that may stay for now, each with a comment that says what removes it.
KNOWN: set[tuple[str, str]] = set()

# Links whose object is a document.
DOCUMENT_LINKS = {OWL.imports, DCTERMS.source, OWL.versionIRI, OWL.priorVersion}

# Address prefixes of one owner -> its name, and the copy of its names in ontology/imports/.
FAMILIES = {
    ("http://www.w3.org/ns/sosa/", "https://www.w3.org/ns/sosa/"): ("SOSA", "sosa.ttl"),
    ("http://www.w3.org/ns/prov#", "https://www.w3.org/ns/prov#"): ("PROV-O", "prov-o.ttl"),
    ("http://rs.tdwg.org/", "https://rs.tdwg.org/"): ("Darwin Core", "dwc-terms.ttl"),
    ("https://w3id.org/iadopt/", "http://w3id.org/iadopt/"): ("I-ADOPT", "iadopt.ttl"),
    ("https://w3id.org/gcdfo/", "http://w3id.org/gcdfo/"): ("gcdfo", "gcdfo-names.txt"),
}
GCDFO = "https://w3id.org/gcdfo/"
# With no / at the end, so that https://w3id.org/smnStock, from a prefix that lost its /, is an smn name too.
SMN_PREFIXES = ("https://w3id.org/smn", "http://w3id.org/smn")
# The address of a module, profile, view or example, or a name below it, such as smn/modules/07-....
SMN_BELOW = re.compile(r"https://w3id\.org/smn/(modules|profile|views|example)/")
# Addresses of one file or page, and not of a vocabulary that files share. The last two are an
# address that begins with # or / and an empty one, which both depend on the file.
OWN_ADDRESSES = re.compile(
    SMN_BELOW.pattern + r"|https://w3id\.org/smn/shapes/|https://github\.com/|https?://(www\.)?example\.(org|com)/|[#/]|$"
)
# A prefix line in its two groups. The other parts take the strings, IRIs and comments, so that no
# prefix line is found in one of these.
PREFIX_LINE = re.compile(
    r'''"""(?:\\.|[^\\])*?"""|"(?:\\.|[^"\\])*"|<[^>]*>|#.*|'''
    r"""'''(?:\\.|[^\\])*?'''|'(?:\\.|[^'\\])*'|"""
    r"(?<![\w:.-])prefix(?:\s|#.*\n)+([^\s:]*):(?:\s|#.*\n)*<([^>]*)>",
    re.IGNORECASE,
)
# The types that declare an smn: name in ontology/modules/.
SMN_KINDS = LOCAL_KINDS | SCHEMA_KINDS | {SKOS.Collection, SKOS.OrderedCollection, OWL.NamedIndividual}

# The copies with a pinned checksum.
CHECKSUMS = {
    "iadopt.ttl": "a0294abe109305e5c7f74fe69a4bcecb74987e027c63fbff3c3d062a13a854aa",
    "gcdfo-names.txt": "87a2b73782166173d6ae6d03ba0eb220e0edccc225c7361cfdfead9d46c06e90",
}


def has_wrong_checksum(filename: str, data: bytes) -> bool:
    return filename in CHECKSUMS and sha256(data).hexdigest() != CHECKSUMS[filename]


def published_names() -> dict[tuple[str, ...], set[str]]:
    """The names that each owner's own file describes."""
    names = {}
    for prefixes, (_, filename) in FAMILIES.items():
        data = (IMPORTS / filename).read_bytes()
        if has_wrong_checksum(filename, data):
            raise SystemExit(
                f"ontology/imports/{filename} does not have the checksum in CHECKSUMS in this script. Restore it. "
                f"If it is a new copy from its owner, write {sha256(data).hexdigest()} there."
            )
        if filename.endswith(".txt"):
            subjects = {line for line in data.decode().splitlines() if not line.startswith("#")}
        else:
            subjects = set(map(str, Graph().parse(data=data, format="turtle").subjects()))
        names[prefixes] = {name for name in subjects if name.startswith(prefixes)}
        if not names[prefixes]:
            raise SystemExit(f"ontology/imports/{filename} describes no term under {' or '.join(prefixes)}")
    return names


def list_gcdfo(path: str, commit: str) -> None:
    """Print the names that a gcdfo Turtle file declares, one on each line."""
    data = Path(path).read_bytes()
    terms = set(map(str, Graph().parse(data=data, format="turtle").subjects(RDF.type)))
    print("# The names that dfo-salmon-ontology declares in docs/gcdfo.ttl, one on each line. CC BY 4.0.")
    print(f"# Commit {commit}, sha256 of docs/gcdfo.ttl {sha256(data).hexdigest()}")
    print("# Do not edit this list: the first comment of scripts/verify_foreign_names.py has the command that writes it.")
    print("\n".join(sorted(term for term in terms if term.startswith(GCDFO))))


def names_used(graph: Graph) -> set[str]:
    """Every IRI in the graph except the documents and what is below an address in SMN_BELOW."""
    return {
        str(term)
        for subject, predicate, obj in graph
        for term in (subject, predicate, getattr(obj, "datatype", None), None if predicate in DOCUMENT_LINKS else obj)
        if isinstance(term, URIRef) and not SMN_BELOW.match(term)
    }


def smn_names(modules: Graph, everything: Graph) -> set[str]:
    """The names that ontology/modules/ declares, and the shapes and ontologies in all the files."""
    others = (SH.NodeShape, SH.PropertyShape, OWL.Ontology)
    return {
        str(term)
        for graph, kinds in ((modules, SMN_KINDS), (everything, others))
        for kind in kinds
        for term in graph.subjects(RDF.type, kind)
    }


def owners_file(name: str) -> str:
    """The place where a name is looked up."""
    if name.startswith(SMN_PREFIXES):
        return "declared in ontology/modules/"
    return "in ontology/imports/" + next(file for prefixes, (_, file) in FAMILIES.items() if name.startswith(prefixes))


def split_names(used: set[str], published: dict[tuple[str, ...], set[str]]) -> tuple[set[str], set[str]]:
    """Return (the names that their owner publishes, the names that it does not), for these families only."""
    good, bad = set(), set()
    for name in used:
        for prefixes, known in published.items():
            if name.startswith(prefixes):
                (good if name in known else bad).add(name)
    return good, bad


def address_faults(texts: dict[str, str]) -> tuple[set[str], int]:
    """The prefixes with two addresses and the addresses with two spellings, and the number of prefixes."""
    prefixes, spellings = defaultdict(lambda: defaultdict(set)), defaultdict(lambda: defaultdict(set))
    for file, text in texts.items():
        # A string, an IRI or a comment gives two empty texts, which OWN_ADDRESSES leaves out.
        for prefix, address in PREFIX_LINE.findall(text):
            spelling = re.sub(r"^https?://(www\.)?", "", address, flags=re.IGNORECASE).rstrip("/#")
            if prefix:
                prefixes[prefix][spelling, address].add(file)
            if not OWN_ADDRESSES.match(address):
                spellings[spelling][address].add(file)
    # Two files can use one prefix, such as ex:, each for an address of its own.
    prefixes = {prefix: found for prefix, found in prefixes.items() if not all(OWN_ADDRESSES.match(address) for _, address in found)}

    def listed(addresses: dict[str, set[str]]) -> str:
        return " and ".join(
            f"<{address}> in {min(files)}" + f" and {len(files) - 1} other files" * (len(files) > 1)
            for address, files in sorted(addresses.items(), key=lambda pair: (-len(pair[1]), pair[0]))
        )

    faults = {
        f"One address has {len(addresses)} spellings: {listed(addresses)}"
        for addresses in spellings.values()
        if len(addresses) > 1
    } | {
        f"The prefix {prefix}: has {len(found)} addresses: "
        + listed({address: files for (_, address), files in found.items()})
        for prefix, found in prefixes.items()
        if len({spelling for spelling, _ in found}) > 1
    }
    return faults, len(prefixes)


FIXTURE = """
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix ex: <http://example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix dwc: <http://rs.tdwg.org/dwc/terms/> .
@prefix iadopt: <https://w3id.org/iadopt/ont/> .
@prefix gcdfo: <https://w3id.org/gcdfo/salmon#> .
@prefix qb: <http://purl.org/linked-data/cube#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix smn: <https://w3id.org/smn/> .

# Good names, an import that is a document, ontologies, and version, module, profile, view and
# example addresses.
<http://example.org/file> owl:imports <http://rs.tdwg.org/dwc/terms/Event.ttl> , <http://www.w3.org/ns/sosa/prov> .
sosa:Procedure rdfs:seeAlso dwc:Protocol , dwc:samplingProtocol .
ex:property a sosa:ObservableProperty ; prov:wasDerivedFrom ex:source .
smn:Good a owl:Class ; rdfs:seeAlso gcdfo:AgeAtReturnBasis , iadopt:Property .
smn:GoodShape a sh:NodeShape ; sh:targetClass smn:Good .
smn:GoodCollection a skos:Collection . smn:GoodList a skos:OrderedCollection .
smn:GoodDatatype a rdfs:Datatype . smn:GoodIndividual a smn:Good , owl:NamedIndividual .
smn:GoodRdfsClass a rdfs:Class . smn:GoodOldClass a owl:DeprecatedClass . smn:GoodLink a rdf:Property .
smn:GoodSymmetricLink a owl:SymmetricProperty . ex:row ex:field "3"^^smn:GoodDatatype .
smn:Good rdfs:isDefinedBy <https://w3id.org/smn> , sosa: , <https://w3id.org/gcdfo/salmon> .
<https://w3id.org/smn> a owl:Ontology ; owl:versionIRI smn:0.0.5 ; owl:priorVersion smn:0.0.4 .
<https://w3id.org/smn/modules/01> owl:imports <https://w3id.org/smn/modules/02> .
<https://w3id.org/smn/profile/ex/Term> rdfs:seeAlso <https://w3id.org/smn/views/ex#Term> , <https://w3id.org/smn/example/ex#row> .

# Names that nobody publishes: subject, object, object in another TDWG list, class, predicate.
sosa:ObservingProcedure rdfs:seeAlso dwc:protocol , <https://rs.tdwg.org/dwc/dp/terms/Protocol> .
ex:other a sosa:Property ; prov:noSuchLink ex:source .
# A misspelled mapping, cross-reference, pointer, class of a row, property of a row and target of
# a shape, a term that has a source and no type, a term with a type that declares nothing, an
# address with http, a wrong folder, and three addresses with a / or # that does not belong there.
# An address that lost its /, and SOSA and PROV-O names with https.
smn:Good rdfs:seeAlso <https://w3id.org/smnGood> , <https://www.w3.org/ns/sosa/Procedure> .
ex:other <https://www.w3.org/ns/prov#wasDerivedFrom> ex:source .
smn:Good rdfs:seeAlso gcdfo:AgeAtRetrunBasis , iadopt:Propertie , <http://w3id.org/smn/Good> .
smn:Good dcterms:isReplacedBy smn:Goood .
ex:row a smn:NoSuchMeasurement ; smn:broodYeer "2000" .
smn:GoodShape sh:targetClass smn:AgregatedMeasurement .
smn:SourceOnly dcterms:source ex:source .
smn:goood a qb:DimensionProperty .
smn:Good rdfs:seeAlso <https://w3id.org/smn/profil/ex/Term> , <https://w3id.org/smn/#Good> ,
  <https://w3id.org/smn/Good/> , <https://w3id.org/smn/Good#x> .
# Datatypes that nobody publishes, also in a source, and links with the name left off.
ex:row ex:field "3"^^smn:NoSuchDatatype , "3"^^gcdfo:NoSuchDatatype .
ex:row dcterms:source "3"^^iadopt:NoSuchDatatype .
smn:Good dcterms:isReplacedBy smn: ; skos:closeMatch gcdfo: , iadopt: .
"""
FIXTURE_GOOD = {
    "http://www.w3.org/ns/sosa/Procedure",
    "http://www.w3.org/ns/sosa/ObservableProperty",
    "http://www.w3.org/ns/prov#wasDerivedFrom",
    "http://rs.tdwg.org/dwc/terms/Protocol",
    "http://rs.tdwg.org/dwc/terms/samplingProtocol",
    "https://w3id.org/iadopt/ont/Property",
    "https://w3id.org/gcdfo/salmon#AgeAtReturnBasis",
    "https://w3id.org/gcdfo/salmon",
    "http://www.w3.org/ns/sosa/",
    "https://w3id.org/smn/Good",
    "https://w3id.org/smn/GoodShape",
    "https://w3id.org/smn/GoodCollection",
    "https://w3id.org/smn/GoodList",
    "https://w3id.org/smn/GoodDatatype",
    "https://w3id.org/smn/GoodIndividual",
    "https://w3id.org/smn/GoodRdfsClass",
    "https://w3id.org/smn/GoodOldClass",
    "https://w3id.org/smn/GoodLink",
    "https://w3id.org/smn/GoodSymmetricLink",
    "https://w3id.org/smn",
}
FIXTURE_BAD = {
    "http://www.w3.org/ns/sosa/ObservingProcedure",
    "http://www.w3.org/ns/sosa/Property",
    "http://www.w3.org/ns/prov#noSuchLink",
    "http://rs.tdwg.org/dwc/terms/protocol",
    "https://rs.tdwg.org/dwc/dp/terms/Protocol",
    "https://w3id.org/iadopt/ont/Propertie",
    "https://w3id.org/gcdfo/salmon#AgeAtRetrunBasis",
    "http://w3id.org/smn/Good",
    "https://w3id.org/smnGood",
    "https://www.w3.org/ns/sosa/Procedure",
    "https://www.w3.org/ns/prov#wasDerivedFrom",
    "https://w3id.org/smn/Goood",
    "https://w3id.org/smn/NoSuchMeasurement",
    "https://w3id.org/smn/broodYeer",
    "https://w3id.org/smn/AgregatedMeasurement",
    "https://w3id.org/smn/SourceOnly",
    "https://w3id.org/smn/goood",
    "https://w3id.org/smn/profil/ex/Term",
    "https://w3id.org/smn/#Good",
    "https://w3id.org/smn/Good/",
    "https://w3id.org/smn/Good#x",
    "https://w3id.org/smn/NoSuchDatatype",
    "https://w3id.org/gcdfo/salmon#NoSuchDatatype",
    "https://w3id.org/iadopt/ont/NoSuchDatatype",
    "https://w3id.org/smn/",
    "https://w3id.org/gcdfo/salmon#",
    "https://w3id.org/iadopt/ont/",
}

# A comment and each kind of string. A prefix line in one of them is only a text.
FIXTURE_TEXTS = ("# {}\n", r'"\" {}"', r"'\' {}'", r'''"""a " {0} \""" {0}"""''', r"""'''a ' {0} \''' {0}'''""")
# Five files of prefix lines. Good: a second prefix for one address, a prefix with no name, a wrong
# address in FIXTURE_TEXTS or after a name that ends in prefix, one prefix for two OWN_ADDRESSES of
# each kind, and an address with nothing after http://, because no other line is like it.
FIXTURE_PREFIXES = {
    "a": "@prefix smn: <https://w3id.org/smn/> . @prefix dcterms: <http://purl.org/dc/terms/> .\n"
    "@prefix : <http://purl.org/dc/terms/> . @prefix ex: <https://w3id.org/smn/example/a#> .\n"
    "@prefix time: <http://www.w3.org/2006/time#> . @prefix here: <#a> . @prefix s: <https://w3id.org/smn/shapes/a#> .\n"
    "@prefix root: </> . @prefix none: <http://> .\n"
    "@prefix q: <https://github.com/a/b/blob/main/> . @prefix eg: <http://example.org/a#> .\n"
    "@prefix prov: <http://www.w3.org/ns/prov#> . @prefix sosa: <http://www.w3.org/ns/sosa/> . @prefix qb: <http://purl.org/linked-data/cube#> .",
    "b": "@prefix smn: <https://w3id.org/smn/> .\n@prefix dct:<http://purl.org/dc/terms/> .\n"
    "@prefix : <https://w3id.org/smn/> .\n"
    "@prefix ex: <https://w3id.org/smn/example/b#> . @prefix here: <#b> . @prefix s: <https://w3id.org/smn/shapes/b#> .\n"
    "@prefix root: <> . ex:myprefix smn: <https://w3id.org/smn> .\n"
    "@prefix q: <https://github.com/a/b/blob/4e2/> . @prefix eg: <https://www.example.com/b#> .\n"
    "ex:n ex:text " + " , ".join(text.format("@prefix smn: <https://w3id.org/smn> .") for text in FIXTURE_TEXTS),
    "c": "<http://example.org/c#x> a <http://example.org/c#y> . @prefix smn: <https://w3id.org/smn> .\n@prefix t: <https://w3.org/2006/time/> .",
    "d": "PREFIX # a comment\n dcterms: # another\n <http://purl.org/dc/term/>\nprefix smn:<https://w3id.org/smn/> prefix eg: <http://example.com/c#>",
    "e": "@prefix p: <HTTPS://www.w3.org/ns/prov#> . @prefix sosa: <htps://www.w3.org/ns/sosa/> . @prefix qb: <https://w3id.org/smn/modules/01/> .\n"
    "@prefix eg: <https://example.org/a/> .",
}
FIXTURE_PREFIX_FAULTS = {
    "One address has 2 spellings: <https://w3id.org/smn/> in a and 2 other files and <https://w3id.org/smn> in c",
    "One address has 2 spellings: <http://www.w3.org/2006/time#> in a and <https://w3.org/2006/time/> in c",
    "One address has 2 spellings: <HTTPS://www.w3.org/ns/prov#> in e and <http://www.w3.org/ns/prov#> in a",
    "The prefix dcterms: has 2 addresses: <http://purl.org/dc/term/> in d and <http://purl.org/dc/terms/> in a",
    "The prefix sosa: has 2 addresses: <htps://www.w3.org/ns/sosa/> in e and <http://www.w3.org/ns/sosa/> in a",
    "The prefix qb: has 2 addresses: <http://purl.org/linked-data/cube#> in a and <https://w3id.org/smn/modules/01/> in e",
}


def main() -> None:
    published = published_names()
    fixture = Graph().parse(data=FIXTURE, format="turtle")
    good, bad = split_names(names_used(fixture), published | {SMN_PREFIXES: smn_names(fixture, fixture)})
    faults, _ = address_faults(FIXTURE_PREFIXES)
    changed = [name for name in CHECKSUMS if has_wrong_checksum(name, b"a changed copy")]
    if good != FIXTURE_GOOD or bad != FIXTURE_BAD or faults != FIXTURE_PREFIX_FAULTS or changed != list(CHECKSUMS):
        raise SystemExit(
            "The built-in fixture failed, so the check does not work.\n"
            f"  passed by mistake: {sorted(FIXTURE_BAD - bad)}\n"
            f"  reported by mistake: {sorted(bad - FIXTURE_BAD)}\n"
            f"  prefix faults that differ: {sorted(faults ^ FIXTURE_PREFIX_FAULTS)}\n"
            f"  copies where a change is not seen: {sorted(set(CHECKSUMS) - set(changed))}"
        )

    graphs = {
        path: Graph().parse(path, format="turtle")
        for path in sorted((ROOT / "ontology").rglob("*.ttl"))
        if IMPORTS not in path.parents
    }
    texts = {path.relative_to(ROOT).as_posix(): path.read_text(encoding="utf-8") for path in graphs}
    faults, prefixes = address_faults(texts)
    if faults:
        raise SystemExit("\n".join(sorted(faults)) + "\nUse the address that the owner publishes, in every file.")
    if not prefixes:
        raise SystemExit("Read no prefix line, so there is nothing to compare.")

    modules, everything = Graph(), Graph()
    for path, graph in graphs.items():
        everything += graph
        if path.parent == MODULES:
            modules += graph
    published[SMN_PREFIXES] = smn_names(modules, everything)

    used: set[str] = set()
    known = set()
    places = defaultdict(list)
    for path, graph in graphs.items():
        file = path.relative_to(ROOT).as_posix()
        good, bad = split_names(names_used(graph), published)
        used |= good
        for name in bad:
            if (file, name) in KNOWN:
                known.add((file, name))
            else:
                places[name].append(file)
    if places:
        lines = [f"{name} is not {owners_file(name)}: {', '.join(files)}" for name, files in sorted(places.items())]
        raise SystemExit(
            "\n".join(lines) + "\nUse a name that is there. If the owner does publish this one, update the copy, "
            "or add a copy of the list that has it and name it in FAMILIES in this script (CONVENTIONS 5b rule 7). "
            "A new smn: name needs a declaration in ontology/modules/, and an individual needs owl:NamedIndividual."
        )
    owners = {prefixes: owner for prefixes, (owner, _) in FAMILIES.items()} | {SMN_PREFIXES: "smn"}
    counts = {owner: sum(name.startswith(prefixes) for name in used) for prefixes, owner in owners.items()}
    if unused := [owner for owner, count in counts.items() if not count]:
        raise SystemExit(
            f"Found no {' and no '.join(unused)} name, so there is nothing to check. If smn no longer uses the "
            "terms of that owner, delete its line in FAMILIES."
        )
    print(
        f"Names verified: {len(used)} names in {len(graphs)} files under ontology/ are names that their owners publish "
        f"({', '.join(f'{owner} {count}' for owner, count in counts.items())}); known exceptions: {len(known)}. "
        f"{prefixes} prefixes have one address each."
    )
    for file, name in sorted(set(KNOWN) - known):
        print(f"  Remove the entry for {file} from KNOWN: the file no longer names {name}.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--list-gcdfo"]:
        list_gcdfo(*sys.argv[2:])
    else:
        main()
