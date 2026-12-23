#!/usr/bin/env python3
"""Check harness builds offline (no import expansion or fetching question IRIs).

Use --questions with competency/questions from the graph revision pinned in CI.
A link to a question is not a reasoning grant: an active question must list the
term and the exact profile_reasoning triple for these exact profile bytes.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys
import tomllib
from xml.etree import ElementTree as ET

from rdflib import DCTERMS, Graph, Literal, OWL, RDF, RDFS, SKOS, URIRef

SMN = 'https://w3id.org/smn'
PROFILE = SMN + '/profile/'
MODULE = SMN + '/modules/'
HARNESS = URIRef(PROFILE + 'integration-harness')
TEN = URIRef(MODULE + '10-integration-harness')
CASE_STUDIES = {URIRef(MODULE + name) for name in (
    '08-rda-case-study-profile-bridges', '09-rda-neville-decomposition-profile-bridges')}
REGISTER = 'https://github.com/salmon-data-mobilization/smn-data-graph/blob/main/competency/questions/'
TEXT_SOURCE = URIRef('http://purl.obolibrary.org/obo/IAO_0000119')
STATUS = URIRef('http://www.w3.org/2003/06/sw-vocab-status/ns#term_status')
TYPES = {SKOS.Concept, SKOS.ConceptScheme, SKOS.Collection}
ANNOTATIONS = {RDFS.label, RDFS.comment, RDFS.isDefinedBy, RDFS.seeAlso}
STRUCTURE = {SKOS.inScheme, SKOS.topConceptOf, SKOS.hasTopConcept, SKOS.broader,
             SKOS.narrower, SKOS.related, SKOS.member, SKOS.broaderTransitive,
             SKOS.narrowerTransitive}
STRONG = {OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs, RDFS.subClassOf,
          RDFS.subPropertyOf, SKOS.exactMatch}


class Violation(ValueError):
    pass


def require(condition, rule, detail):
    if not condition:
        raise Violation(f'{rule}: {detail}')


def turtle(path):
    try:
        return Graph().parse(data=path.read_bytes(), format='turtle', publicID=path.as_uri())
    except Exception as exc:
        raise Violation(f'parse: {path.name}: {exc}') from exc


def check_module(path, module, ns, questions):
    graph = turtle(path)
    require((module, RDF.type, OWL.Ontology) in graph, 'wiring', f'{path.name}: missing {module}')
    digest = sha256(path.read_bytes()).hexdigest()
    def local(term):
        return isinstance(term, URIRef) and str(term).startswith(ns)

    grants = set()
    active = set()
    valid_refs = {ref for ref, q in questions.items() if q['profile']['file'] == 'ontology/modules/' + path.name}
    for ref, q in questions.items():
        pin = q['profile']
        if pin['file'] != 'ontology/modules/' + path.name:
            continue
        linked = set(graph.subjects(DCTERMS.isReferencedBy, ref))
        expected = {URIRef(t) for t in q['terms'] if local(URIRef(t))}
        require(linked <= expected, 'metadata', f'{ref}: linked subject not in question terms')
        # Active questions still need all their terms when the module changes.
        if pin['sha256'] == digest or q['status'] == 'active':
            require(linked == expected, 'metadata', f'{ref}: term/reference mismatch')
        if q['status'] != 'active':
            continue
        active.update(linked & expected)
        if pin['sha256'] == digest:
            for need in q.get('profile_reasoning', []):
                triple = tuple(URIRef(need[k]) for k in ('subject', 'predicate', 'object'))
                s = triple[0]
                require(s in linked & expected and triple in graph and
                        (s, RDF.type, SKOS.Concept) in graph and need['why'].strip(),
                        'reasoning', f'{ref}: unsupported reasoning declaration {triple}')
                grants.add(triple)

    for s, p, o in graph:
        if s == module:
            require((p, o) == (RDF.type, OWL.Ontology) or
                    (p in {DCTERMS.title, RDFS.label, RDFS.comment} and isinstance(o, Literal)),
                    'reasoning', f'unexpected ontology header: {p} {o}')
            continue
        require(local(s), 'namespace', s)
        if p == DCTERMS.isReferencedBy:
            require(o in valid_refs, 'metadata', f'{s}: unknown question {o}')
        if p in STRUCTURE:
            require(local(o), 'mapping', f'{s} {p} reaches outside profile: {o}')
        if p in STRONG and not local(o):
            raise Violation(f'mapping: {s} {p} {o} exceeds Tier 3')
        if (s, p, o) not in grants:
            if p == RDF.type:
                require(o in TYPES, 'reasoning', f'undeclared type: {s} {o}')
            for term in (p, o):
                if isinstance(term, URIRef) and (term == SKOS.exactMatch or
                                                 str(term).startswith((str(OWL), str(RDFS)))):
                    require(term == p and p in ANNOTATIONS, 'reasoning', f'undeclared: {s} {p} {o}')

    for s in set(graph.subjects()) - {module}:
        require((s, RDF.type, None) in graph, 'metadata', f'{s} untyped')
        languages = set()
        for label in graph.objects(s, SKOS.prefLabel):
            require(isinstance(label, Literal) and str(label).strip(), 'metadata', f'{s}: invalid prefLabel')
            lang = (label.language or '').lower()
            require(lang not in languages, 'metadata', f'{s}: duplicate prefLabel language {lang}')
            languages.add(lang)
        if (s, RDF.type, SKOS.Concept) not in graph:
            if (s, DCTERMS.isReferencedBy, None) in graph:
                require((s, RDF.type, SKOS.Collection) in graph and (s, SKOS.member, None) in graph,
                        'metadata', f'{s}: question-linked non-concept must be a populated collection')
            continue
        require(languages, 'metadata', f'{s}: missing prefLabel')
        for field in (SKOS.definition, STATUS):
            require(any(isinstance(o, Literal) and str(o).strip() for o in graph.objects(s, field)),
                    'metadata', f'{s}: missing literal {field}')
        require(any(isinstance(o, URIRef) for o in graph.objects(s, DCTERMS.source)) or
                any(isinstance(o, Literal) and str(o).strip() for o in graph.objects(s, TEXT_SOURCE)),
                'metadata', f'{s}: missing source')
        require(s in active, 'metadata', f'{s}: no active question lists this concept')


def verify(ontology, question_dir):
    questions = {}
    for file in sorted(question_dir.glob('*.toml')):
        q = tomllib.loads(file.read_text(encoding='utf-8'))
        require(q['id'] == file.stem, 'metadata', f'{file.name}: question ID mismatch')
        questions[URIRef(REGISTER + file.name)] = q
    require(questions, 'metadata', f'empty question register: {question_dir}')
    catalog = {}
    for row in ET.parse(ontology / 'catalog-v001.xml').iter('{urn:oasis:names:tc:entity:xmlns:xml:catalog}uri'):
        iri = URIRef(row.attrib['name'])
        require(iri not in catalog, 'wiring', f'duplicate catalog entry: {iri}')
        catalog[iri] = row.attrib['uri']

    seen = set()
    roots = {iri for iri in catalog if str(iri).startswith(PROFILE)} | {HARNESS}
    for path in ontology.glob('salmon-domain-ontology-*.ttl'):
        roots.update(iri for iri in turtle(path).subjects(RDF.type, OWL.Ontology)
                     if str(iri).startswith(PROFILE))
    for root in sorted(roots):
        slug = str(root).removeprefix(PROFILE)
        require(re.fullmatch(r'[a-z0-9-]+', slug), 'wiring', root)
        filename = f'salmon-domain-ontology-{slug}.ttl'
        require(catalog.get(root) == filename, 'wiring', f'{root}: expected {filename}')
        build = turtle(ontology / filename)
        for s, p, o in build:
            require(s == root and ((p, o) == (RDF.type, OWL.Ontology) or p == OWL.imports or
                    (p in {DCTERMS.title, RDFS.label, RDFS.comment} and isinstance(o, Literal))),
                    'namespace', f'{root}: composition root states {s} {p} {o}')
        imports = set(build.objects(root, OWL.imports))
        require((root, RDF.type, OWL.Ontology) in build and URIRef(SMN) in imports,
                'wiring', f'{root}: missing ontology header or shared core import')
        require(root != HARNESS or TEN in imports, 'wiring', f'{root}: missing module 10')
        for iri in sorted(imports - {URIRef(SMN)}):
            require(iri not in CASE_STUDIES, 'wiring', f'{root}: imports generated module {iri}')
            name = str(iri).removeprefix(MODULE)
            require(str(iri).startswith(MODULE) and re.fullmatch(r'[a-z0-9-]+', name),
                    'wiring', f'{root}: unexpected import {iri}')
            rel = f'modules/{name}.ttl'
            require(catalog.get(iri) == rel, 'wiring', f'{iri}: expected {rel}')
            # A numbered module in the integration build uses /profile/<slug>/;
            # a program-specific composition root owns its /profile/<program>/.
            ns = PROFILE + re.sub(r'^\d+-', '', name) + '/' if root == HARNESS else str(root) + '/'
            check_module(ontology / rel, iri, ns, questions)
            seen.add('ontology/' + rel)
            print(f'OK {rel}')
    for q in questions.values():
        require(q['profile']['file'] in seen, 'wiring', f"unwired registered profile: {q['profile']['file']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ontology', type=Path, default=Path(__file__).resolve().parents[1] / 'ontology')
    parser.add_argument('--questions', type=Path, required=True)
    args = parser.parse_args()
    try:
        verify(args.ontology.resolve(), args.questions)
    except (Violation, OSError, ET.ParseError, tomllib.TOMLDecodeError) as exc:
        sys.exit(str(exc))


if __name__ == '__main__':
    main()