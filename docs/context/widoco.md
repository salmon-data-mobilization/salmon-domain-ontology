# WIDOCO in this repo

This file is the repo-specific guide for generating the Salmon Domain Ontology publication surface.

## Purpose

WIDOCO generates the HTML documentation site for the shared ontology.

This repo uses WIDOCO as part of a broader publication contract that also includes downloadable serializations and immutable release snapshots.

## Canonical source

- Main ontology source for release metadata and imports: `ontology/salmon-domain-ontology.ttl`
- Flattened source artifact: `salmon-domain-ontology.ttl`
- Direct WIDOCO input: `release/tmp/widoco-input.ttl` generated from the flattened artifact with only the root ontology declaration retained

## Canonical outputs

Latest publication surface under `docs/`:
- `docs/index.html` - latest HTML documentation
- `docs/index-en.html` - latest English HTML documentation
- `docs/smn.ttl` - latest Turtle serialization
- `docs/smn.owl` - latest RDF/XML serialization
- `docs/smn.jsonld` - latest JSON-LD serialization

Immutable version snapshots:
- `docs/releases/<version>/index.html`
- `docs/releases/<version>/smn.ttl`
- `docs/releases/<version>/smn.owl`
- `docs/releases/<version>/smn.jsonld`
- `docs/releases/<version>/MANIFEST.sha256` - checksums of the three data files

## Commands

- Download WIDOCO: `make install-widoco`
- Download ROBOT: `make install-robot`
- Generate HTML only: `make docs-widoco`
- Build the root-ontology-only WIDOCO input: `make docs-widoco-input`
- Generate serializations only: `make docs-serializations`
- Run full publication refresh: `make docs-refresh`
- Run the fast validation bundle: `make test`
- Run the local CI bundle: `make ci`
- Verify generated artifacts are committed: `make verify-generated-artifacts`
- Verify stable WIDOCO `#/Term` anchors and the unknown-term message: `make verify-doc-term-anchors`
- Verify WIDOCO version metadata rendering: `make verify-doc-version-metadata`
- Write immutable snapshot from current docs: `make snapshot-release VERSION=X.Y.Z`
- Refresh docs and then write immutable snapshot: `make release-snapshot VERSION=X.Y.Z`
- Full release path: `make release VERSION=X.Y.Z`

## Current behavior

- Java 17+ is required for both WIDOCO and ROBOT.
- W3ID now points the shared ontology root and SemVer release paths at the generated GitHub Pages publication surface using content negotiation.
- The WIDOCO HTML exposes stable term anchors such as `#/Escapement`, and live W3ID term paths now dereference to those anchors by default while preserving RDF serialization redirects through content negotiation.
- W3ID sends every name to the page, also a misspelled or invented one. When the address has `#/Name` and the page has no such term, the page says "smn has no term Name in version X" at the top. A small script that `scripts/postprocess_widoco_html.py` adds does this in the browser. A machine that asks for Turtle, RDF/XML or JSON-LD still gets the whole file for any name, and must look for the term in it.
- WIDOCO's own script gave `#/Name` to jQuery as a selector, which jQuery refuses, so the table of contents stayed empty for each reader who came from a term address. `scripts/postprocess_widoco_html.py` changes that one line, and stops when WIDOCO writes it in another form.
- WIDOCO does not print `rdfs:seeAlso` in the entry of a term. A pointer of that kind, such as the one from `smn:BroodYearBasis` to the DataONE brood year, is only in the Turtle, RDF/XML and JSON-LD files.
- WIDOCO writes an empty item under "Changes from last version" when an OWL restriction changes. `scripts/postprocess_widoco_html.py` removes these items, so the entry of a term can have only its name, as `smn:Measurement` and `smn:SamplingEvent` have in the list of changes since 0.0.4. Compare the Turtle files to see what changed.
- WIDOCO links each term in that list to an entry on the page, also when the page has none, as for `sosa:resultTime`. `scripts/postprocess_widoco_html.py` links such a term to its own address.
- Module / research / case-study / profile secondary surfaces remain Turtle-first.
- Ontology header metadata now carries `owl:versionInfo`, `owl:versionIRI`, `owl:priorVersion`, and `dcterms:modified` so WIDOCO can render release metadata directly from the canonical source ontology.

## Guardrails

- Treat `docs/index.html` and `docs/index-en.html` as generated output after WIDOCO is adopted.
- Keep project-specific HTML tweaks in `scripts/postprocess_widoco_html.py` rather than hand-editing generated HTML.
- Keep the `#/Term` fragment contract stable; run `make verify-doc-term-anchors` after WIDOCO refreshes or ontology doc-structure changes.
- Before `make release`, compare the lists in `docs/migrations/changes-since-<last release>.md` with the files, and rename the note after the new version. No check does this.
- Keep ontology release metadata in `ontology/salmon-domain-ontology.ttl`; update it through `make release VERSION=X.Y.Z` or `scripts/update_root_release_metadata.py` rather than patching generated docs by hand.
