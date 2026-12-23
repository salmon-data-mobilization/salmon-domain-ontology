# Bundle log

- 2026-08-12 — Bundle seeded from step-0 recon of the ontology alignment pass
  (metasalmon roadmap S9). Five cards: domain, context, and three
  InformationObject cards carrying the verified builds/imports facts, the
  F1–F8 conventions findings, and the cross-vocabulary alignment state.
  All cards `status: draft`; sources cited inline as file:line against the
  commits named in each card. Validation: `psc-okf check --tier capture`.
- 2026-08-13 — Codex review fixes: corrected the module-02 card (class-level
  property assertions are legal OWL 2 DL punning, not OWL Full; remedy is a
  targeted SPARQL report plus axiom rewrite, not the DL gate) and registered
  the bundle in docs/entrypoints.md.
- 2026-08-13 — Portability pass: removed all absolute filesystem paths (new
  hub rule); validation command is now relative to a sibling psc-data-systems
  checkout. Cross-repo references updated for metasalmon's notes/ -> knowledge/
  migration.
- 2026-08-13 — S9 step 1 (alignment semantics): F1-F7 fixed, F8 property-side
  fixed; conventions cards updated to reflect the landed state.
- 2026-08-13 — S9 steps 2+5: methods-as-SKOS migration (smn:MethodScheme) and
  smn:StatisticalModifierScheme landed; cross-repo pun resolved; cards updated.
- 2026-08-13 — PR 22 review: added ontology/shapes/method-shapes.ttl (the
  enumeration-method value constraint, SKOS-native via skos:broader*,
  behaviourally tested with pyshacl) and refreshed the conventions card's
  module-07 inventory (10 schemes / 49 concepts).
- 2026-08-13 — S9 step 1b (tooling): verify targets are read-only, generated
  modules 08/09 gain a drift gate, CONVENTIONS 5b checks + method-shapes
  behavioural check wired into make test and CI, new ELK reasoner-gate CI job
  (passes: consistent, zero unsatisfiable classes), views documented as
  non-dereferenceable identifiers.
- 2026-08-13 — S9 step 3 (smn side): the two alignment rows referencing the
  never-declared smn:FisheriesReferencePointLower retarget the re-namespaced
  gcdfo:FisheriesReferencePointLower (gcdfo PR 78 carries the rename and the
  new gcdfo-to-smn SSSOM mapping set, 28 rows, pinned both sides).
- 2026-08-14 — Release 0.0.3 cut: first release carrying the alignment-pass
  state (imported W3C SOSA-PROV alignment, CONVENTIONS 5b + CI gates,
  methods-as-SKOS in smn:MethodScheme, smn:StatisticalModifierScheme,
  EscapementEstimate rename, step-3 boundary updates). PSC anchoring (S9
  step 4) pins against this release.
- 2026-08-21 — Reproducibility fix split out of PR 27 (found and fixed
  2026-08-17 on branch `feat/spsr-shared-life-history-schemes` while proposing
  the SPSR-derived terms; landed separately because the term proposal is
  contested and this half is not): the generated root flat TTL was
  **hash-order dependent**. The merged graph carried no prefix bindings, so
  rdflib invented `ns1:`/`ns2:`/... for predicate namespaces in
  store-iteration order; one such namespace was stable by luck, two were not.
  Eight generator runs on `main` gave one hash; eight on the branch gave four.
  `make verify-flat-ttl` would have flaked in CI with no source change behind
  it. Fixed by binding the prefixes the modules declare; see the builds card.
  The artifact now reads `smn:Term` instead of `<https://w3id.org/smn/Term>`,
  which is a large one-time diff in `salmon-domain-ontology.ttl` and
  `docs/smn.ttl` with no semantic content.
- 2026-09-15 — Referential-integrity gate for asserted superclasses (hub item
  B-143): `scripts/verify_superclass_declarations.py` plus CONVENTIONS 5b
  rule 7. The finding worth carrying forward is negative and is now on the
  builds card: **the ELK reasoner gate cannot see this defect and never
  could**, because an un-axiomatised IRI is a class about which nothing is
  known, so the closure stays consistent — demonstrated by running
  `make verify-reasoner` against a deliberately broken module and watching it
  pass green. The first run found **9 undeclared superclass IRIs**, not the 1
  the item was cut from: `sosa:Property` (a wrong term in a namespace that is
  vendored — item B-107) and eight in namespaces never vendored at all. Landed
  staged rather than enforcing, because a check that arrives red teaches its
  first reader to weaken it; the two-direction fixture and the
  new-violation half are enforced from day one, and the staged half fails on a
  stale baseline entry so the switch-on cannot be quietly skipped.
- 2026-09-24 — Definition gate (metasalmon hub item B-231): new
  `make verify-term-definitions`, in `make test` and so in CI, fails on a local
  smn term with no definition and no row in `ontology/definition-exemptions.csv`,
  and on a stale row. The file was seeded with the 43 terms undefined on
  `d45f8f7` (41 for B-232, `smn:Run` for B-237, `smn:NCBITaxon_8018` for
  B-108), and `docs/annotation-gap-ledger.md` now points at it instead of
  keeping its own list. Builds card and conventions card updated.
- 2026-12-22 — `smn:Characteristic` and the domain of `smn:characteristicFor` now name `sosa:ObservableProperty` in place of the undeclared `sosa:Property` (hub item B-107, ruled by Brett 2026-09-14). The chain from `smn:Abundance` now ends in declared terms: `smn:Characteristic`, `sosa:ObservableProperty`, `prov:Entity` (the last through the imported W3C SOSA–PROV alignment). Checked before and after over the default, research, case-study, harness, views, example and gcdfo-merged closures: the only new entailments are that the 15 characteristic classes are observable properties and `prov:Entity`; no class is unsatisfiable. One fact to know later: the vendored SOSA is the 2017 Recommendation, which has no `sosa:Property`, but the [2023 edition](https://www.w3.org/TR/vocab-ssn-2023/) (Working Draft, 2026-12-04) defines `sosa:Property` and deprecates `sosa:ObservableProperty`, so review this term if smn vendors that edition.
- 2026-12-22 — The superclass gate's staged list drops from nine IRIs to eight, because B-107 replaced `sosa:Property`. The other eight are ruled (Brett, 2026-09-16) and wait on hub item B-158: declaration stubs for the six `obo:` and `geosparql:` IRIs, a vendored Darwin Core for the two `dwc:` IRIs. The gate's fixture now runs the gate's own scan code. It ran a separate copy before, so breaking the real scan left the fixture green and the gate passing.
- 2026-12-22 — The superclass gate is switched on (hub item B-158). Module 06 gains declaration stubs for six `obo:` and `geosparql:` superclasses, and `alignment-upper` imports the TDWG term documents for `dwc:Event` and `dwc:Organism`, vendored under `ontology/imports/` (CC BY 4.0, term version 2026-05-26). The staged list and `--staged` are gone, and `make test` runs the full check. The builds card records that TDWG's own namespace list declares no classes, and that its RDF carries no axioms beyond the class typing.
- 2026-12-22 — SKOS mappings on classes (metasalmon hub item B-147): 16 of the 17 class rows in `alignment-main` become `rdfs:seeAlso`, the redundant `smn:IndicatorRiver` row is removed, and `make verify-mapping-policy` now fails on any SKOS semantic relation with a declared class at either end of the default build. `CONVENTIONS.md` sections 5 and 6 say to choose the predicate by resource kind first. Conventions card updated.
- 2026-12-23 — `smn:ExploitationRate` is now a subclass of `iao:0000109` (measurement datum) and not of `smn:TargetOrLimitRateOrAbundance` (proposed by an agent; merging the pull request accepts it). An exploitation rate can be observed or set as a target, so the general class takes neither side. With the DFO ontology loaded, the old parent put `gcdfo:ObservedExploitationRate` and `smn:TotalExploitationRate` under both `smn:ObservedRateOrAbundance` and `smn:TargetOrLimitRateOrAbundance`.
- 2026-12-23 — `smn:observedTaxonFamily` and `smn:observedTaxonSpecies` no longer have a range (part of metasalmon hub item B-108, approved by Brett 2026-12-23). The old ranges, `obo:NCBITaxon_8015` and `obo:NCBITaxon_8018`, made every value a member of Salmonidae or a chum salmon, whatever species was recorded. The rest of B-108, the `smn:NCBITaxon_8018` class and the definitions of the two properties, is still open.
- 2026-12-23 — Release 0.0.4 cut. No `smn:` term is added or removed since 0.0.3. `smn:Characteristic` and `smn:characteristicFor` use `sosa:ObservableProperty`, `smn:ExploitationRate` has a neutral parent, the two observed-taxon properties have no range, and mappings on classes are `rdfs:seeAlso`. `owl:priorVersion` now names an earlier release (0.0.3) and not the release itself, so the WIDOCO changelog has real content.
