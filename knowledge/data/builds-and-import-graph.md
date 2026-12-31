---
type: InformationObject
title: Builds and import graph
description: What each build variant buys, the exact import graph including its cycle and the views' relative imports, where generated output mixes with source, the w3id dereference gaps, and why the reasoner gate cannot see an undeclared superclass IRI.
status: draft
tags: [builds, imports, w3id, tooling, ci-gates]
psc:
  id: smn:data:builds-and-import-graph
  contexts: [smn:context:ontology-alignment-pass-2026]
---

Verified 2026-08-12 against the working tree at commit `3995a17` (main).

## Build artifacts

| Artifact | Nature | Imports |
|---|---|---|
| `ontology/salmon-domain-ontology.ttl` | hand-authored MAIN composition root (it imports `alignment-upper` since a change after the `3995a17` check above) | modules 01–07 + `alignment-main` + `alignment-upper`, by **absolute w3id IRIs** |
| `ontology/salmon-domain-ontology-research.ttl` | research root (9 lines) | `<https://w3id.org/smn>` + `alignment-research` |
| `ontology/salmon-domain-ontology-rda-case-study.ttl` | case-study root (10 lines) | `<https://w3id.org/smn>` + generated bridge modules 08/09 |
| [`ontology/salmon-domain-ontology-integration-harness.ttl`](../../ontology/salmon-domain-ontology-integration-harness.ttl) | optional project profile composition root (added after the `3995a17` check above) | `<https://w3id.org/smn>` + hand-authored module 10; neither the core nor the flat artifact imports it |
| `salmon-domain-ontology.ttl` (repo root) | **generated** import-stripped flattening of MAIN (`scripts/build_flat_smn_ttl.py`), drift-guarded by `make verify-flat-ttl` + CI | none |

The root flat artifact shares a basename with the modular source — only a
header comment distinguishes them, which invites wrong-file edits.

**The flat artifact was not reproducible, and now is (2026-08-17).**
`build_flat_smn_ttl.py` merges the modules by copying triples only, so the
merged graph inherited none of their prefix bindings. rdflib's Turtle
serializer then invented `ns1:`, `ns2:`, ... for each namespace it met in
**predicate** position — and only there, which is why subjects and objects
were written as full IRIs — numbering them in store-iteration order, which is
hash-randomized per process. With exactly one such namespace
(`http://purl.obolibrary.org/obo/`, reached through `iao:` annotation
predicates) the numbering was stable by luck, so `make verify-flat-ttl` passed
on every commit up to 0.0.3. Measured 2026-08-17: eight runs of the generator
on `main`'s content produced one hash; eight runs on a branch whose module 07
had gained an `smn:` and a `dwc:` predicate produced **four distinct hashes**.
The gate would have flaked in CI with no source change behind it.

Fixed by binding the prefixes the modules already declare
(`apply_stable_prefixes`), so nothing is auto-numbered and the artifact reads
`smn:hasCycleLine` rather than `ns3:hasCycleLine`. Anything the sources do not
name falls back to rdflib's numbering, applied in sorted IRI order so the
fallback is deterministic too. Consequence: the flat TTL and the ROBOT-derived
`docs/smn.ttl` rewrite every `<https://w3id.org/smn/Term>` as `smn:Term` and
`ns1:` as `obo:` — one large, semantically empty diff, taken once. Retire the
function only if the merge itself starts carrying the source bindings.

## Import-graph facts that surprise people

- **Cycle:** `<https://w3id.org/smn>` imports `alignment-main`
  (`ontology/salmon-domain-ontology.ttl:21`) and `alignment-main.ttl:14`
  imports `<https://w3id.org/smn>` back. Legal OWL, but the module cannot be
  loaded standalone without pulling the whole ontology.
- **Views are unreachable from every build**, the flat artifact, and both
  sibling repos; `views/README.md` states this is deliberate. The composite
  view `ontology/views/salmon-data-metamodel.ttl:7-14` is the **only** file
  using relative (filename) `owl:imports` — resolvable solely from a local
  checkout with siblings intact.
- ~~No catalog file exists~~ **Fixed 2026-08-13:** `ontology/catalog-v001.xml`
  and `ontology/views/catalog-v001.xml` now map every module, view, and the
  vendored W3C SOSA–PROV snapshot (`ontology/imports/sosa-prov.ttl`) to local
  files; the composite view imports by ontology IRI. The main build now also
  imports `modules/alignment-upper` (which imports the W3C alignment — the
  first remote import in the graph; offline loading resolves it via the
  catalog).

## Generated vs hand-authored mixing

- Bridge modules `08`/`09` under `ontology/modules/` are **generated**
  (concatenated from `ontology/case-studies/` fragments) beside
  hand-authored modules. ~~Drift-gate gap and verify-mutates-source~~
  **Fixed 2026-08-13 (step 1b):** `make test` runs
  `build_rda_case_study_modules.py --check` (compose in memory, diff, fail
  on drift) — verification is read-only and hand-edits to 08/09 now fail CI.
- ~~Phantom "auto-generated" markers~~ **Fixed 2026-08-13:** the markers
  (which never had a generator — authored in `2549f74`) are replaced with
  honest hand-authored markers in the fragments.
- **CI gates since step 1b:** `verify_mapping_policy.py` (CONVENTIONS §5b:
  foreign-subject statements, tier-mixing per-file and across the default
  build, dual typing), `verify_method_shapes.py` (pyshacl behavioural fixture),
  and an ELK reasoner-gate job over the catalog-resolved closure.
- **Mapping policy gate, three holes closed (2026-12-25):** the tier check read a fixed list of nine modules, and now it reads the import closure of the default build, so it sees a new module. The dual-typing check looked only for `owl:Class` with `skos:Concept` in the flat file. Now it compares classes and properties with concepts and schemes in every Turtle file under `ontology/`. The label check read two of the four build files and one term at a time. Now it reads all four, and it also fails when two shared `smn:` terms have the same label. A retired term is left out of that, because it keeps its label when another term replaces it. A profile term is left out too, because its label is the name that its agency uses, such as "Age" or "Survey Area", and it stays beside the shared term that it maps to. No file had one of these errors: 188 mapped pairs, 295 classes and properties, 133 concepts and schemes, and 149 labels of shared terms. **Update 2026-12-30:** these checks find an import in `ontology/catalog-v001.xml`, and `build_flat_smn_ttl.py` takes the file that declares the ontology. So a new module with a contradictory mapping passed when its catalog entry named another file, and the flat file had both mappings. The check now fails when the catalog does not name the one file that declares an imported ontology. The import of a module must have its exact address, because the flat file leaves the module out when the import has the version address. A copy in `ontology/imports/` is never in the flat file, so its import may have the version address too, and there a `#` at the end makes no difference. It also reads `@EN` as `@en`, and the dual-typing check knows every type of the OWL 2 RDF-Based Semantics whose members are classes, datatypes or properties. Before, a concept that was also an `owl:AsymmetricProperty`, `owl:ReflexiveProperty` or `owl:IrreflexiveProperty` passed.
- **Checks that read nothing fail (2026-12-25):** with a misspelled folder name, `verify_mapping_policy.py`, `verify_superclass_declarations.py` and `verify_ontology_parse.py` read no file and passed. Each now says how much it read and fails on zero. Each also runs first on a small built-in ontology with known errors, and all six mapping checks now have such an example. Before, only the SKOS link check had one, and the other five could return nothing without a failure.
- **Term structure gate (2026-12-24):** `verify_term_structure.py`, in `make test`, fails on a second definition in one language (`obo:IAO_0000115` and `skos:definition` count together), a second `rdfs:domain` or `rdfs:range`, a loop in `rdfs:subClassOf`, `rdfs:subPropertyOf` or `skos:broader`, and a `skos:broader` link between `smn:` concepts of different schemes. Before it, a second definition of `smn:Stock` about soup passed. It tests structure and not sense. `verify_widoco_term_anchors.py` changed on the same date: it takes the terms from the ontology and not from the page, so a page that leaves a term out now fails.
- **Unknown-term message (2026-12-25):** the last W3ID rule sends every name to the documentation page, so an invented name such as `https://w3id.org/smn/NoSuchTermXYZ` looked like a real term. `scripts/postprocess_widoco_html.py` now adds a script to `docs/index.html` and `docs/index-en.html` that says "smn has no term Name in version X" when the address has `#/Name` and the page has no element with that id. X is the Revision that the page shows. `verify_widoco_term_anchors.py` fails when a page does not have the script. It reads the script and does not run it, so test a change of the script in a browser. The answer for machines is the same as before: every name gets the whole file.
- **Table of contents at a term address (2026-12-25):** the page that WIDOCO writes kept its table of contents empty when it opened at `#/Name`, because its script gave the address to jQuery as a selector. The post-processing step now makes the script find the element by its id, and `verify_widoco_term_anchors.py` fails on a page with the old line.
- **`verify_superclass_declarations.py` (added 2026-09-15; full gate in
  `make test` since 2026-12-22).**
  See "What the reasoner gate does not cover" below for why it exists.
- **Foreign name gate (2026-12-24):** `verify_foreign_names.py`, in `make test`, fails when a Turtle file under `ontology/` uses a SOSA, PROV-O or Darwin Core name that the byte copy of the owner's file in `ontology/imports/` does not have. Before it, `sosa:Property`, `sosa:ObservingProcedure` and `dwc:protocol` passed every check. It has a list of known exceptions, which is empty: the last one, `sosa:Property` in the property view, went when `smn:Characteristic` was retired. A name from another TDWG list, such as `dwciri:`, fails until a copy of that list is added. **Update 2026-12-25:** the check now also covers I-ADOPT, gcdfo and `smn:` names. Before, a mapping to a misspelled gcdfo term, a cross-reference or a replacement pointer to a misspelled `smn:` term, and a shape with a misspelled target class all passed. `ontology/imports/iadopt.ttl` is a copy of I-ADOPT 1.1.0 (CC BY 4.0), and nothing imports it. `ontology/imports/gcdfo-names.txt` lists the names that `docs/gcdfo.ttl` declares at commit `9c05ffa` of `dfo-salmon-ontology`. It is a list because other checks read each Turtle file in that folder, and gcdfo gives some `smn:` terms parents of its own. Both have a checksum in the script. To use a gcdfo term that is newer than that commit, write the list again with the command in the first comment of the script. An `smn:` name counts as declared when a module types it as a class, a property, a concept, a scheme, a collection, a datatype or a named individual. The addresses of modules, profiles, views and examples are not looked up, so a misspelled `https://w3id.org/smn/profile/hakai/` name still passes. OBO, QUDT and other outside names still have nothing to compare with. **Update 2026-12-30:** the check also reads the datatype of a literal, and it fails on `smn:`, `gcdfo:` or `iadopt:` with the name left off. Both passed before. A name counts as declared with any class, property or datatype type, such as `rdfs:Class` or `rdf:Property`. The documentation page has no entry for a term with only the type `rdf:Property`, `owl:FunctionalProperty`, `owl:OntologyProperty`, `owl:DeprecatedClass` or `owl:DeprecatedProperty`, so `make verify-doc-term-anchors` stops such a term: give it `owl:Class`, `owl:ObjectProperty` or `owl:DatatypeProperty` too. It also has no entry for an `owl:AnnotationProperty`. The superclass check counts the classes of every file in `ontology/imports/`, so the I-ADOPT copy made four more classes pass there: `iadopt:System`, `iadopt:SymmetricSystem`, `iadopt:AsymmetricSystem` and `iadopt:VariableSet`. **Update 2026-12-31:** the check also compares the prefix lines of the Turtle files, because no name below a wrong address is looked up. With `@prefix smn: <https://w3id.org/smn> .`, which has no `/` at the end, or with `skos:` on an address with a spelling mistake, `make test` passed. A prefix must have one address in all the files, and an address must have one spelling. The check cannot see a wrong address when no other line has that prefix or nearly that address. The copies in `ontology/imports/` are left out, and so is a prefix such as `ex:` that stands only for addresses of our own modules, profiles, views, examples and shapes, of GitHub pages or of `example.org`.
- **Foreign kind gate (2026-12-30):** `verify_foreign_kinds.py`, in `make test`, fails when a Turtle file under `ontology/` uses an outside name as another kind of term than the owner's file in `ontology/imports/` says. It covers a wrong declaration, a literal as the value of an object property or an IRI or a blank node as the value of a datatype property, a class in the place of a property or a property in the place of a class, and a property under an outside property of another kind. A property of this repository that is joined to an outside property must have a declaration of its kind, so no property between two others can hide a wrong one. A restriction, a range or a shape that asks for a wrong value fails too. The tables at the top of the script name the positions and the SHACL words that it reads, and its first comment names the forms that it does not read, such as `sh:not`. The foreign name gate looks only at the name, so the old restriction of `smn:SamplingEvent`, which asked for a `time:Instant` as its `sosa:resultTime`, and a declaration of `sosa:resultTime` as an object property passed `make test`. A type of a value that nothing declares counts as a class, because `time:Instant` had no declaration in release 0.0.5: the check fails on the source files of that release. So an outside datatype, such as `geo:wktLiteral`, needs a declaration as `rdfs:Datatype` here before a restriction or a range of an outside datatype property can name it. No file had such an error on 2026-12-30: 33 names agree in 239 comparisons, and none of the 15 types that restrictions and ranges name for a value is undeclared. The check knows the kinds of SOSA, PROV-O and I-ADOPT names and of `dwc:Event` and `dwc:Organism`, and it fails when the copy gives no kind to a SOSA, PROV-O or I-ADOPT name in such a place. It prints how many names in such places it could not look up, for each vocabulary, 73 on that day: `dwc-terms.ttl` gives no kinds, and Dublin Core, SKOS, OBO, Data Cube, SHACL, GeoSPARQL, OWL-Time, DataONE and the vocabulary status terms have no copy here. So a wrong declaration of `RO_0002351` or of the DataONE brood year passes this check. `gcdfo-names.txt` has no kinds either, and no gcdfo name stands in a place that this check reads.
- **Definition gate (2026-09-24):** `verify_term_definitions.py`, in
  `make test`, fails when a local `smn:` term in `ontology/modules/` has no
  definition in the property CONVENTIONS §10 names for its kind
  (`skos:definition` for SKOS, `iao:0000115` otherwise) and no row in
  `ontology/definition-exemptions.csv`, and fails on a row whose term has since
  been defined or is no longer local. It seeded that file with the 43 terms
  undefined on `d45f8f7`, each row naming the hub queue item that will retire
  it. `verify_year_age_semantic_contract.py` now takes the same per-kind rule
  from it rather than stating its own copy. **Update 2026-12-24:** the 43 gaps
  are closed and the file went with its last row; a new gap brings it back. A
  term marked `owl:deprecated true` with a note that begins with "Deprecated"
  now passes with no definition, and any term with only one of the two fails,
  whether or not it has a definition.
  **Update 2026-12-25:** a retired term must also have `dcterms:isReplacedBy` or `rdfs:seeAlso`, and no pointer to an `smn:` term may end on a term that is retired too. Before, all checks passed when the pointer of `smn:EscapementMeasurement` was deleted. Nine terms are retired, seven with `dcterms:isReplacedBy` and two with `rdfs:seeAlso`. **Update 2026-12-30:** `dcterms:isReplacedBy` may not name a namespace, an ontology, a module, a file or an `smn` address that no module declares, and an `rdfs:seeAlso` to such an address of smn does not count. Before, `dcterms:isReplacedBy smn:`, `dcterms:isReplacedBy <>` and a pointer to a misspelled `https://w3id.org/smn/profile/` name passed. An outside address is refused only when a file under `ontology/` has a prefix for it or declares it as an ontology, when it ends with `#`, or when a module uses a name below it. So a pointer to an outside ontology that no file here names still passes. If a refused outside address is a term, such as a list of an outside vocabulary, give it a type in an alignment module. A term typed only `rdfs:Class`, `rdf:Property` or another class or property type now needs a definition too, and a term typed `owl:DeprecatedClass` or `owl:DeprecatedProperty` needs the mark and the notice.
- **Year and age gate (wrong examples added 2026-12-25):** `verify_year_age_semantic_contract.py`, in `make test`, first runs on 22 wrong examples and stops if it accepts one of them: empty graphs, an empty migration table, and copies of the real graphs with one statement removed, moved from the modules to the worked example, or added. Before, a copy of the script that could not fail also said "verified". It looks for each statement about a shared term in the five modules that it reads, and not in the worked example, which no build publishes. Before 2026-12-30 it read all six files as one graph, so it passed when only the example had the pointer to the DataONE brood year and the class declaration, and the flat file had the old mapping. It prints how many statements and migration rows it read.
- **Method shape (rewritten 2026-12-24):** `verify_method_shapes.py` checks `ontology/shapes/method-shapes.ttl`, which looks at the method of an `smn:AggregatedMeasurement` in `sosa:usedProcedure` and in the deprecated `smn:basedOn`. A method from any agency's list passes when it, or an entry above it by `skos:broader`, is typed `sosa:Procedure`; before, only a method in `smn:MethodScheme` passed. The shape sees a type only if the file that states it is loaded, so load the agency's method file with the data.
- **Released term gate (2026-12-24):** `verify_released_terms.py`, in `make test`, compares every `docs/releases/<version>/smn.ttl` in order, and then the default build, and fails when a published `smn:` term is gone or has another kind with no row in `ontology/released-term-changes.csv`. Before it, deleting `smn:Stock` passed. The file starts with the seven changes of release 0.0.3: `smn:EscapementMeasurement` removed, and six methods changed from class to concept.
- **Source commit gate (2026-12-24):** `make verify-source-commits` fails while any file under `ontology/` has the all-zero commit, which stands in for the commit of a commons card that is not merged yet. CI runs it as its own step, and `make release` and `make snapshot-release` need it. It is not in `make test`, so a branch that waits for a card can still run every other check. Before it, a trial release passed with 39 dead links.
- **Value list gate (2026-12-24):** `verify_value_list_shapes.py`, in `make test`, runs `ontology/shapes/value-list-shapes.ttl` with inference off. It covers the four properties that name one scheme (`smn:hasLifeHistory`, `smn:hasJuvenileFreshwaterResidenceDuration`, `smn:hasJuvenileRearingHabitat`, `smn:hasCycleLine`) and fails when a new property of that kind has no shape. The top concept of a scheme passes, because it is in the scheme.
- **Release checksum gate (2026-12-25):** `verify_release_checksums.py`, in `make test`, fails when a folder in `docs/releases/` has no `MANIFEST.sha256`, or when that file does not list every other file of the folder, except `index.html`, with its checksum. metasalmon compares a release file with this list, when the list exists, and stops when they differ. `make snapshot-release` writes it. The lists of releases 0.0.0 to 0.0.5 were added on 2026-12-25, and on that day they agreed with the files on GitHub Pages. The script compares two files of the same commit, so it passed when one change wrote a release file and its checksum again, as `make snapshot-release VERSION=0.0.5 FORCE=1` does. Since 2026-12-25 a step in `ci.yml` compares each pull request with its base commit, and fails when an `smn.*` file or a `MANIFEST.sha256` that the base has is changed, renamed or deleted. `FORCE=1` stays, to build a release again on a branch before its merge.
- **Prior version rule (2026-12-25):** `verify_widoco_version_metadata.py`, in `make test`, fails when `owl:priorVersion` does not name the newest folder in `docs/releases/` below `owl:versionInfo`, with versions compared as numbers. Release 0.0.3 names itself, and it stays as it is. `make release` takes the prior version from the same folders, and stops when `PRIOR_VERSION` names another one. Before, it took the version in the header, so a second `make release` for one version wrote that version as its own prior version. **Update 2026-12-30:** the check also fails when `owl:versionIRI` is not `https://w3id.org/smn/` and the value of `owl:versionInfo`, and it reads the header of `docs/smn.ttl` with the same rules, because a release copies that file. The version, its address and the prior version of the two files must be the same, and each file must have one `owl:Ontology`, `https://w3id.org/smn`. Before, `owl:versionIRI <https://w3id.org/smn/0.5.0>` in version 0.0.5 passed `make test` when the pages showed the same wrong address.
- **Quantity parent gate (2026-12-24):** `verify_quantity_parents.py`, in `make test`, reads the head noun of each `smn:` class definition and fails when it is a quantity (number, rate, proportion, datum and so on) and any class above is a process, through `ontology/imports/` too. Before it, `smn:Escapement`, "the number of mature salmon …", sat under BFO process from release 0.0.1 to 0.0.5. It reads only the opening phrase, so a definition that begins another way passes.
- **Question gate (2026-12-25):** `verify_questions.py`, in `make test`, asks the flat file three questions that follow `rdfs:subClassOf`: the kinds of salmon entity (10), of abundance (1) and of measured data (4). It fails on any other answer. A retired term is not in an answer. Each question first runs on a copy with the mistake that release 0.0.5 had. Before it, all checks passed when `smn:Population` lost its parent `smn:Entity`. The expected names are in the script, and a change of them is a change of meaning, so the merge approves it.

## What the reasoner gate can catch

**Three statements of classes that cannot overlap (2026-12-25).** No `smn:` module had such a statement before. The gate could find a clash only through PROV-O, where an activity is not an entity: it failed on a measurement that was also a population, a place or a reporting stratum. A planted class that was both a population and a survey event passed.

Module 01 now has two `owl:AllDisjointClasses` lists. Both have `smn:Population`, `smn:SurveyEvent` and `smn:Measurement`. The first adds `smn:GeographicFeature` and the second adds `smn:ReportingOrManagementStratum`. These two classes are not in one list, because one area can be both a place and a reporting unit. Module 03 says that `smn:ObservedRateOrAbundance` is disjoint with `smn:TargetOrLimitRateOrAbundance`. The gate fails when a class or an individual is in both classes of one of these pairs.

The gate first proves that it can fail. `make verify-reasoner` adds `scripts/reasoner-known-bad.ttl` to the build and stops unless ROBOT names all three classes in it: one that is both a population and a place, one that is both a population and a reporting stratum, and one that is both an observed and a target value. Each class breaks one of the three statements only, so the gate also stops when any one of them is deleted. Before this step, all checks passed with all three deleted. It does not see the loss of one member of a list, such as `smn:SurveyEvent`.

Checked with ELK and HermiT, and consistent: the default, research, case-study and harness builds, the year and age example, and the default and research builds merged with dfo-salmon-ontology `45627c1`.

## What the reasoner gate does not cover

Verified 2026-09-15 against the working tree at commit `d45f8f7` (main).

**A superclass IRI that nothing declares does not make the closure
inconsistent, so the reasoner gate passes over it.** ELK reads an
un-axiomatised IRI as a class about which nothing is known: nothing is
entailed, nothing contradicts, no class is unsatisfiable. Measured by adding
`smn:X rdfs:subClassOf <http://example.invalid/…/Undeclared>` to module 04 and
running `make verify-reasoner` — "Reasoner gate passed: consistent, no
unsatisfiable classes", exit 0. That is how `sosa:Property` sat under
`smn:Characteristic` from 2026-08-10 to 2026-09-14, through every CI run, with
the whole characteristic hierarchy hanging off an IRI SOSA does not publish.
(`smn:Characteristic` has been deprecated since 2026-12-24, and five live
classes now sit directly under `sosa:ObservableProperty`.)

The lesson generalises past this one check: **a consistency gate answers
"do these axioms contradict each other", never "does this name refer to
anything"**, and the second question needs its own gate. Before reaching for
the reasoner to cover a referential-integrity defect, check which of the two
questions you are actually asking.

`scripts/verify_superclass_declarations.py` asks the second one. Measured on
the same commit: **9 of the 35 distinct named superclass IRIs asserted in
`ontology/modules/` are undeclared** — 63 named `rdfs:subClassOf` objects
across 12 modules, plus 9 anonymous class expressions the check skips by
design, resolved against 109 class declarations in the modules and the 3
vendored imports. One of the nine (`sosa:Property`) is a wrong term in a
namespace that *is* vendored; the other eight are namespaces never vendored at
all (`obo:`/BFO/IAO/NCBITaxon, `dwc:`, `geosparql:`).

All nine are resolved as of 2026-12-22, and the full check runs in `make test`. `sosa:Property` was replaced (B-107), the six `obo:` and `geosparql:` IRIs have declaration stubs in module 06, and `dwc:Event` and `dwc:Organism` come from vendored Darwin Core (B-158). Since 2026-12-24 there are five stubs: `obo:NCBITaxon_8015` went with the chum salmon parent line, the only one that used it as a superclass. Since 2026-12-25 module 06 also has stubs for `iadopt:Entity`, the parent of `smn:Entity`, and `time:Instant`, which was then a restriction filler in module 02. The check did not report them: the research module declares the first, and the second is not a superclass. Later on the same day the restriction of `smn:SamplingEvent` on `sosa:resultTime` changed to `xsd:dateTime`, because W3C defines that property with a literal value. `time:Instant` keeps its stub because module 09 and the case-study walkthrough point to it with `rdfs:seeAlso`. Also since that day `alignment-main` declares `obo:RO_0002351` (has member) as an object property, as the Relation Ontology does. Before, ROBOT read the links of `smn:hasDeme` and `smn:hasPopulation` to it as annotation links in the three optional builds, so these two terms were properties of two kinds there.

**What vendoring Darwin Core does and does not buy (measured 2026-12-22).** TDWG publishes no single RDF file that declares the Darwin Core classes. The whole-namespace list, `http://rs.tdwg.org/dwc/terms.ttl`, types no term at all, while the per-term documents (`http://rs.tdwg.org/dwc/terms/Event.ttl`) do type their term, as `rdfs:Class`. So `alignment-upper` imports the two term documents smn needs, by document URL, and the catalog resolves them to byte copies in `ontology/imports/`. They bring labels, definitions and version history but no subclass, domain or disjointness axiom, so a reasoner concludes no more from them than from a stub.

## w3id dereference gaps (live-checked 2026-08-12)

- No rewrite rule matches `views/...` paths or the `smnv:` fragment
  namespace — view IRIs 404 (`docs/publishing/w3id-htaccess.example:66-84`
  mirrors the live rules).
- Module IRIs dereference to **mutable** `raw.githubusercontent.com`
  main-branch files, unlike the root/SemVer paths which hit the immutable
  Pages release surface.
- Profile **term** IRIs (e.g. `.../profile/hakai/...`) asserted in modules
  08/09 have no dereference route either.
