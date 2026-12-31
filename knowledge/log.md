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
- 2026-08-25 — ADR-0003 reworked on five rulings (Brett Johnson, 2026-08-24/25)
  plus a defect and a citation audit that were **not** asked for. Rulings:
  species is a `dwc:scientificName` literal plus a WoRMS `dwc:scientificNameID`
  and **smn mints no species concept or class, ever** (Q6-1); keep
  `dwc:scientificName` on life-history concepts (Q6-2); **three** life-history
  properties — `smn:hasLifeHistory`, `smn:hasJuvenileFreshwaterResidenceDuration`,
  `smn:hasJuvenileRearingHabitat` — and no generic axis-value property (Q6-3);
  **mint from the source vocabulary always** (Q6-4), now `CONVENTIONS.md` §8b
  with reach beyond this PR; the flat-TTL prefix rewrite stands (Q6-5).
  **Q6-8 (are the three Sockeye types flat peers) is NOT ruled** and nothing on
  the branch pre-empts it. (Correction, 2026-09-24: "ever" above is this entry's
  word, not the ruling's. Q6-1 reads "No minting species concepts or classes,
  but literal species annotations are definitely allowed.") (2026-12-22: the
  `dwc:scientificNameID` triple is removed; the `rdfs:seeAlso` WoRMS record IRI
  carries the ID. See the source-review note in ADR-0005.) (2026-12-22: Q6-8 now
  has a proposed answer. See the last 2026-12-22 entry.)
- 2026-08-25 — **`SER` is not a code for river-type sockeye, and the shared
  layer must not map it as one.** Verified against DFO's own published data:
  the Conservation Unit data dictionary glosses `SP_QUAL` `SER` as *"River or
  Ocean Type Sockeye Salmon"* (FR: *"type rivière ou océan"*), while the
  `LIFE_HISTORY_TYPE` field it accompanies offers only *"Lake Type, River
  Type"* — DFO's coded column cannot express the second half of DFO's own
  code. `WIDGEON` (`FULL_CU_IN` = `SER-02`) and `HARRISON RIVER` (`SER-03`) are
  filed under it and are the two populations Beacham & Withler (2017) study as
  **sea-type**, defined by lacking a freshwater annulus. DFO CSAS **SAR
  2022/003** says of DU24 Widgeon-RT that *"it is not a true river-type
  population; these fish migrate to sea in their first year"*. The mechanism is
  a residual rule in Holtby & Ciruna 2007 — lake-type if seen at/in/above a
  lake >≈50 ha, *"otherwise it was considered river-type"* — plus footnote 27,
  which records the Harrison assignment as an assumption (*"We have assumed the
  latter"*). Consequence for mapping: `SER` decomposes onto the species
  annotations plus `smn:RiverineRearingHabitat` **only**, never onto a named
  life-history type, and a `gcdfo:SER` concept must carry no `exactMatch` or
  `closeMatch` to `smn:SockeyeRiverTypeLifeHistory`. (Correction, 2026-09-24:
  footnote 27 of Holtby & Ciruna 2007, p. 63, concerns "the “Harrison” population
  sampled by Beacham et al. (2006a)", a genetic sample placed in the
  ecotypic-by-genetic crosswalk, not the Harrison River CU's code; the residual
  rule is the mechanism, and DFO CSAS Res. Doc. 2023/003, p. 6, names Widgeon
  Creek and the Harrison River as the Fraser's only confirmed ocean-type
  populations.) (2026-09-24: this finding is recorded in
  salmon-knowledge-commons, `concepts/sockeye-ser-code-scope.md`.) (2026-12-22:
  the proposed target for `SER` is now `smn:SockeyeSeaRiverTypeLifeHistory`, and
  the habitat value is renamed. See the last 2026-12-22 entry.)
- 2026-08-25 — **Citation audit of the ADR-0003 terms, three findings.**
  (1) Holtby & Ciruna 2007 contains "sea-type" **exactly once, in a
  reference-list entry** (p. 80, the Gustafson & Winans 1999 title); its own
  sockeye trio is lake / river-ocean / **kokanee**, and it excludes kokanee
  from CU definition. A full-text search for the term therefore *succeeds* and
  is misleading — a bibliography hit is indistinguishable from a real one until
  you open the page. (2) The same document contains "cycle line" **zero
  times**; its term is **broodline**, with a glossary definition (p. 327) whose
  conditional — *"if the age of reproduction is fixed or nearly so"* — is
  exactly the invariance condition `smn:hasCycleLine` vs
  `smn:stratifiedByCycleLine` splits over. Substance corroborated, label not.
  (3) **Burgner 1991 was mis-cited for sea-type** and for both axes; it is the
  customary citation for *lake-type* only, and could not be read (paywalled).
  Correct attributions now on the terms: the label "sea-type sockeye" to Wood,
  Riddell & Rutherford 1987; the scale term to Gilbert 1913 (read, and
  cross-checked against a second scan); "river-type" to Semko 1954 via Wood et
  al.; with Pavey et al. 2010's inverted attribution recorded as contested.
  (Correction, 2026-09-24: the Broodline glossary entry is on printed p. 328,
  PDF p. 336, not p. 327.) (Correction, 2026-12-22: finding (2) is right about
  that document only. DFO Stock Status Report D6-01 (1998) and the PSC Fraser
  River Panel reports use "cycle line", so the name has a source.) (2026-12-22:
  `smn:stratifiedByCycleLine` is held back. See the last 2026-12-22 entry.)
- 2026-08-25 — **The sea-type "homograph" in the 2026-08-17 draft was
  backwards.** Gilbert 1913 coined "sea type" **in his Sockeye section**
  (p. 8), applied it across five species, and his chinook section (p. 13)
  defines its types *by reference to sockeye*; his contrasting term is "stream
  type", and "lake type"/"river type" appear zero times. It was **chinook**
  that renamed — Healey 1991 p. 314 designates it *"ocean-type" ("sea-type" in
  Gilbert 1913)*. So the sockeye sense is the original and continuous one and
  there is no homograph on that string. **The genuinely ambiguous label is
  "ocean-type"**: DFO Res. Doc. 2017/074 p. 3 declares *"River-type is
  synonymous with ocean-type"* (broad) while Res. Doc. 2023/003 p. 5 opposes
  the two (narrow). Both current. Carried as an `skos:altLabel` flagged
  ambiguous, with the real discriminator — freshwater age zero, no freshwater
  annulus — in the `skos:definition` instead. (2026-09-24: the terminology
  finding is recorded in salmon-knowledge-commons,
  `concepts/sea-type-terminology.md`.) (2026-12-22: "Ocean Type" is no longer an
  `skos:altLabel`; the scope note keeps the string and its two senses.)
- 2026-08-25 — **WoRMS content-negotiates to RDF where NCBI did not.**
  `https://www.marinespecies.org/aphia.php?p=taxdetails&id=254569` under
  `Accept: application/rdf+xml` redirects to `authority/metadata.php?lsid=…`
  and returns `application/rdf+xml` describing the LSID with Darwin Core terms;
  AphiaID 254569 is `status: accepted`. This is the check that admits the one
  `rdfs:seeAlso` in the proposal, and the contrast with the NCBI OBO PURL
  (HTML under every RDF `Accept`, verified 2026-08-17) is why the earlier ones
  were removed. Re-running it is what would retire the link. (2026-09-24: the
  WoRMS finding is recorded in salmon-knowledge-commons,
  `concepts/pacific-salmonid-taxonomic-authorities.md`.)
- 2026-08-17 — SPSR-derived term proposal (branch
  `feat/spsr-shared-life-history-schemes`, ADR-0003, **not merged**): the DFO
  Conservation Unit species code is decomposed rather than minted whole. Four
  SKOS schemes for module 07 — two species-neutral life-history axes
  (juvenile freshwater residence, juvenile nursery habitat), one scheme of
  species-scoped named types defined as combinations of them, and cycle line
  — plus five object properties in modules 01/02. Cross-vocabulary card gains
  the verified psc→smn anchoring state (one released target, hard allow-list,
  wrong-kind and too-broad rejections, four recorded gaps). The conventions
  card's module-07 inventory is deliberately **left at 10 schemes / 49
  concepts**: it records what is released, and the proposal would make it
  14/62 only on merge. If ADR-0003 is accepted, bump that count in the same
  PR that merges it; if it is rejected or reshaped, nothing needs undoing.
- 2026-08-17 — Reproducibility defect found while proposing those terms. It
  was split out and merged on its own as PR 29; the 2026-08-21 entry below
  records it.
- 2026-08-17 — Three rulings recorded in ADR-0003 (Brett Johnson, 2026-08-17),
  which reshaped that proposal after a taxonomic-authority and life-history
  literature review. (1) **Steelhead is in scope**, and steelhead has no
  taxonomic identifier in ITIS, WoRMS, NCBI, GBIF, or Catalogue of Life — it
  is a vernacular of *O. mykiss* everywhere and is managed by NOAA as 11 DPSs.
  With four of the seven CU codes, kokanee, and steelhead absent from every
  taxonomic authority, and those authorities actively diverging (Lahontan and
  Rio Grande cutthroat elevated by WoRMS/COL/GBIF but not ITIS/NCBI;
  *Oncorhynchus lewisi* in none of the five), the proposed
  `smn:SalmonSpeciesScheme` and its five species concepts were **withdrawn**.
  (2) **Life-history type is asserted at CU / population / stock level, never
  for an individual fish.** (3) **If a species reference is needed later it
  goes in `smn`, never `gcdfo`** — `smn` is the shared all-agency layer. Also
  verified by request, not report: the NCBI Taxonomy OBO PURL serves
  `text/html` under `text/turtle`, `application/rdf+xml`, and
  `application/ld+json` alike, so the withdrawn scheme's five `rdfs:seeAlso`
  links resolved to documentation rather than data. (2026-09-25: the
  taxonomic-authority findings above, apart from the DPS count, are recorded
  in salmon-knowledge-commons, `concepts/pacific-salmonid-taxonomic-authorities.md`.)
- 2026-08-17 — Correction to a fact recorded on the open branch
  `fix/label-ambiguity-at-source` (PR 26), not yet on main: that branch's F9
  section calls the `make verify-generated-artifacts` changelog failure
  "environment- (likely network-) dependent". It is not. GitHub Actions
  produces the same populated `<div id="changelog">` block, byte-for-byte,
  that a local run produces — the local and CI diffs on PR 27 carry identical
  blob hashes (a4268f7..df5d5f4). The committed `null` on main is simply
  **stale**: it entered at `5279971`, the 0.0.3 re-cut, when WIDOCO could not
  download the `owl:priorVersion` `https://w3id.org/smn/0.0.3` because that
  snapshot had not yet reached Pages. Every branch that regenerates docs
  inherits the failure until it commits the real block; PR 27 commits it.
  **Resolved 2026-08-17:** PR 26 now carries the amended F9 paragraph and its
  own regenerated block, so the card and this entry agree. The one residual
  sensitivity, recorded there: an offline `make ci` still writes `null`, and
  that is the broken direction.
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
- 2026-12-22 — Source review of the five split parts of PR 27 (PRs 31 to 35). The open questions were checked against primary sources. Applied: the duration values are defined by the first freshwater winter (ADR-0004); the sockeye types lose `dwc:scientificNameID` and their bare source strings as `skos:altLabel` (ADR-0005); the cycle lines are defined by return year, and the note that called "cycle line" a coinage is corrected (ADR-0006). Each ADR has a source-review note with the reasons. No IRI, scheme or concept count changed. Five questions of meaning stay with Brett Johnson, in the pull request descriptions.
- 2026-12-22 — The five questions have proposed answers, one commit each in pull request 35, which now carries the whole of PR 27 and replaces PRs 31 to 34. Merging it accepts them. (1) `smn:SockeyeSeaRiverTypeLifeHistory` groups river-type and sea-type sockeye, and DFO's code `SER` maps to it (this answers Q6-8). (2) `smn:RiverineRearingHabitat` is renamed `smn:NonLakeRearingHabitat`. (3) The two axis properties may describe a Conservation Unit, population or stock, as well as a named type. (4) `smn:stratifiedByCycleLine` is held back, and `smn:hasCycleLine` asks for an age at return that is fixed or nearly fixed. (5) `CONVENTIONS.md` section 8b says that every value of a source enumeration is minted or explained. One correction does not depend on an answer: pink cycle lines are nearly closed under reproduction, not closed. Module 07 is at 14 schemes and 63 concepts. If an answer is undone, add an entry here that says so.
- 2026-12-23 — `smn:ExploitationRate` is now a subclass of `iao:0000109` (measurement datum) and not of `smn:TargetOrLimitRateOrAbundance` (proposed by an agent; merging the pull request accepts it). An exploitation rate can be observed or set as a target, so the general class takes neither side. With the DFO ontology loaded, the old parent put `gcdfo:ObservedExploitationRate` and `smn:TotalExploitationRate` under both `smn:ObservedRateOrAbundance` and `smn:TargetOrLimitRateOrAbundance`.
- 2026-12-23 — `smn:observedTaxonFamily` and `smn:observedTaxonSpecies` no longer have a range (part of metasalmon hub item B-108, approved by Brett 2026-12-23). The old ranges, `obo:NCBITaxon_8015` and `obo:NCBITaxon_8018`, made every value a member of Salmonidae or a chum salmon, whatever species was recorded. The rest of B-108, the `smn:NCBITaxon_8018` class and the definitions of the two properties, is still open.
- 2026-12-23 — Release 0.0.4 cut. No `smn:` term is added or removed since 0.0.3. `smn:Characteristic` and `smn:characteristicFor` use `sosa:ObservableProperty`, `smn:ExploitationRate` has a neutral parent, the two observed-taxon properties have no range, and mappings on classes are `rdfs:seeAlso`. `owl:priorVersion` now names an earlier release (0.0.3) and not the release itself, so the WIDOCO changelog has real content.
- 2026-12-23 — Two definitions in module 03 corrected (proposed by an agent; merging the pull request accepts them). `smn:LimitReferencePoint` now follows the DFO glossary that it already cited, "the stock status below which serious harm is occurring to the stock"; the old text named a management response and not serious harm. `smn:TargetOrLimitRateOrAbundance` no longer lists reference points as examples, which is the wording that the DFO ontology settled on in its issue 28. No axiom changes. The alignment-state card now names the PSC commit behind its `v0.1.0-alpha.3` check, because that release has no git tag.
- 2026-12-24 — Release 0.0.5 cut. It adds 22 `smn:` terms since 0.0.4 (4 schemes, 14 concepts and 4 properties for life-history types, juvenile rearing and cycle lines, from pull request 35) and removes none. The definitions of `smn:LimitReferencePoint` and `smn:TargetOrLimitRateOrAbundance` are the corrected ones from pull request 49, and `smn:Life-HistoryCharacteristic` gains a comment.
- 2026-12-24 — `smn:Escapement` is now a subclass of `smn:Abundance` and not of BFO process (proposed by an agent; merging the pull request accepts it). Its definition is a number of salmon, and a number is not a process. `smn:Abundance` is the characteristic for a quantity of salmon tied to an entity, a place and a time, so every escapement is one. `iao:0000109` (measurement datum) was not used, because it is the parent of `smn:EscapementEstimate`, the recorded value. A new check in `make test`, `make verify-quantity-parents`, fails when a class that is defined as a quantity sits under a process. gcdfo still repeats the old parent in its own file. No definition changed. Builds card and ADR-0002 updated.
- 2026-12-24 — The header of `<https://w3id.org/smn>` now states `dcterms:title`, `dcterms:creator` (the ORCID IRI) and `dcterms:license` (CC BY 4.0), with the values of `CITATION.cff` and `LICENSE`. Before this, no published file named a licence, and the WIDOCO page linked its placeholder licence address. No `smn:` term and no release metadata changed. The research, case-study and harness composition roots still state no licence; `verify_profile_rules.py` allows only a title, a label, comments and imports in a harness root.
- 2026-12-24 — Four outside names that nobody publishes are gone from the modules: `sosa:ObservingProcedure`, `sosa:Property`, `dwc:protocol` and the Darwin Core Data Package `Protocol`. Module 06 now points from `sosa:Procedure` to `dwc:Protocol`, which TDWG added on 2026-05-26 ("A method used during an action"), and to `dwc:samplingProtocol`. `alignment-main` points from `iadopt:Property` to `sosa:ObservableProperty`, the word that Brett ruled for smn under B-107. The year and age example, the case-study walkthrough and the method view follow. The new `make verify-foreign-names`, in `make test`, fails on a SOSA, PROV-O or Darwin Core name that is not in the owner's file; `ontology/imports/dwc-terms.ttl` is a byte copy of `http://rs.tdwg.org/dwc/terms.ttl` for it, and no build imports it. No `smn:` term changed. Builds card updated.
- 2026-12-24 — Two new checks in `make test`. `make verify-released-terms` fails when a term of any committed release is gone or changed kind with no row in `ontology/released-term-changes.csv`, and `CONVENTIONS.md` section 9 says how to retire a term. `make verify-value-list-shapes` fails when a property that names one scheme has a value from outside it, or has no shape in the new `ontology/shapes/value-list-shapes.ttl`. No module changed. Builds card updated.
- 2026-12-24 — `make verify-term-structure`, in `make test`, fails on a second definition in one language (`obo:IAO_0000115` and `skos:definition` count together), a second domain or range, a loop in a hierarchy, and a `skos:broader` link into another scheme. Each of these passed every check when it was planted. No module needed a change. `CONVENTIONS.md` section 10 has the rule. `make verify-doc-term-anchors` now takes its list of terms from the ontology; before, it took them from the page, so a page that kept the version text but had no terms passed. Builds card updated.
- 2026-12-24 — `smn:AgeBasis`, `smn:AgeDimension` and `smn:AgeNotation` are now `skos:exactMatch` to the gcdfo concepts they came from (they were `skos:closeMatch`), which is what the gcdfo mapping file already said. Ruled by Brett. The seven age-class values stay `skos:closeMatch`, and gcdfo changes its rows for them. No term or definition changed.
- 2026-12-25 — Each folder in `docs/releases/` has a `MANIFEST.sha256` with the checksums of its three files, `make snapshot-release` writes one, and `make verify-release-checksums`, in `make test`, checks them. No release file changed. `make verify-doc-version-metadata` now also fails when `owl:priorVersion` is not the newest release below the version, and `make release` stops on such a version. CI installs fixed package versions from `scripts/requirements.txt`, and a newer run of a pull request stops the older one. Builds card updated.
- 2026-12-25 — The documentation page now says "smn has no term Name in version X" when its address names no term. W3ID sends every name to that page, so before this a misspelled or invented name looked real. `make verify-doc-term-anchors`, in `make test`, fails when a page does not have the message. The answer for machines did not change. No `smn:` term changed. Builds card updated.
- 2026-12-25 — Review of the two check branches: the version check refuses a version below a release, two versions in one header, and a prior version that is not an IRI. The page check compares the version on the page with the ontology, and it also checks that the table of contents finds the element of its address.
- 2026-12-24 — The 43 terms with no definition are closed. Brett ruled 40 of them in ten decisions: 36 have a definition, and four are retired with a notice only. The other three, `smn:forkLength`, `smn:standardLength` and `smn:totalLength`, have the wording of their salmon-knowledge-commons card, which an agent wrote and no human has checked. (1) Eight terms are deprecated and none is deleted: `smn:Characteristic`, `smn:characteristicFor`, `smn:basedOn`, `smn:SalmonStockUnit`, `smn:ForkLengthMeasurementMethod`, `smn:NCBITaxon_8018`, `smn:orbitalLength` and `smn:fusiform`; `CONVENTIONS.md` section 9 has the pattern and `docs/migrations/smn-internal-renames.csv` says what to use instead. (2) A fish length measurement is an act, the method says where the fish was measured, and its condition is recorded apart from both. (3) A measurement gives a quantity, including a count; an aggregated measurement is about a group, and a model measurement starts where a model is fitted. (4) `smn:alevin` and `smn:seiningEvent` are SKOS concepts at the same IRIs, and any event may carry an event type. (5) Body form is size, shape and structure, so `smn:FishWeight` is no longer under it. (6) A place, a stratum, a population and a deme are each also a `smn:Entity`. (7) A salmon individual is one fish from the fertilized egg on, and a salmon group may count zero or one. (8) A record names its species or family by the record in an outside list, and a data set may use any named list; smn's own terms use WoRMS. This answers hub question Q48. (9) `smn:Run` is labelled "Run timing" and is a time of year. (10) An aggregated measurement may name a method from any agency's list, so the method shape changed. The shared lists of life stages and fishing types, and a run as the fish, are open gaps in `docs/annotation-gap-ledger.md`. The note in pull request 27 that run timing is modelled as `smn:Run` separately from `smn:LifeHistoryType` has lapsed: that pull request closed unmerged on 2026-12-23, and the wording never reached `main`. Conventions card and builds card updated.
- 2026-12-24 — Two gaps in the checks closed after a review of the ten-decision change. `make verify-term-definitions` now tests `owl:deprecated true` and the "Deprecated" note as a pair on every local term; before, a retired term that keeps a definition could lose either one unseen. The new `make verify-source-commits`, a step in CI and a condition of a release, fails while a source link has the all-zero placeholder commit. The property view also changed when `smn:Characteristic` was retired, which decision 1 did not ask for and the entry above does not say: its plain-language comment and its `skos:closeMatch` rows to `sosa:Property` and `iadopt:Property` are gone, because a retired term is no mapping anchor, and the comment's examples are now in the view header. No term, definition or axiom changed in this entry. Builds card updated.
- 2026-12-25 — The views, the research module, module 10 and the case-study files no longer have a SKOS link that ends on a class: 71 links are now `rdfs:seeAlso`, on the same pairs, as B-147 did for the default build. A SKOS mapping makes both its ends concepts, so a tool that reads one treats the class as a word-list entry too. Links between two concepts stay. No term, definition or axiom changed, and nothing in the default build changed. One link of this kind is left in the default build, `smn:BroodYearBasis` to the DataONE brood year class, because its change is not decided. Conventions card updated.
- 2026-12-25 — `make verify-mapping-policy` now fails on a SKOS link with a class at either end in any of the four build files in `ontology/`, in a module or in a view; before, it read only the default build. A class is a name that a file declares as one, also as a deprecated class, or that a class axiom shows to be one. It prints how many links, classes and files it read. No term, view or case-study file changed. Conventions card updated.
- 2026-12-25 — Errors that every check let through now fail in `make test`: a misspelled gcdfo, I-ADOPT or `smn:` name in any Turtle file under `ontology/` (module, profile, view and example addresses are not looked up); a retired term with no `dcterms:isReplacedBy` or `rdfs:seeAlso`, or with one that ends on another retired `smn:` term; a mapping in a new module that contradicts another module; a term that is both a property and a concept, or a class that a view calls a concept; and two shared `smn:` terms with one label. A profile term may have the label of a shared term. Since a review on 2026-12-30 they also fail on a misspelled SOSA, PROV-O, Darwin Core, I-ADOPT, gcdfo or `smn:` datatype (a misspelled `xsd:` datatype still passes), a `dcterms:isReplacedBy` to a namespace, an ontology, a module, a file or an `smn` address that no module declares, an import that `ontology/catalog-v001.xml` finds in another file than the one that declares it, and a label that two terms share, or a second label or definition of one term, when a language tag is in capitals. A step in `ci.yml` also rejects a pull request that changes a released file. The mapping, superclass and parse checks run first on wrong examples and fail when they read nothing. `ontology/imports/` has a copy of I-ADOPT 1.1.0 and a list of the gcdfo names at commit `9c05ffa`. The files had none of these errors, so no term, view or case-study file changed. Builds and conventions cards and `CONVENTIONS.md` sections 5b and 9 updated.
- 2026-12-25 — Four written rules (proposed by an agent; merging the pull request accepts them). `CONVENTIONS.md` section 9: a new meaning gets a new address, and a correction of a wrong definition, parent, domain or range keeps it. In the pattern for a retired term, `new_iri` is empty when no term has the same meaning; before, it was empty when no term replaced the old one. Section 10: a new term needs the source of its definition, and a copy of the term in smn or gcdfo is not a source. `AGENTS.md`: a pull request that changes a check and the content that it reads says what passes now that failed before, and an agent never approves its own term, mapping or check. `README.md`: a data package cites a release and not the live file. The issue forms, the modules README, the annotation ledger and `docs/entrypoints.md` agree with these rules. The form for a new term asks for the decision record of a definition that its author wrote, the form to retire a term separates a term with the same meaning from the other terms to use, and the ledger and the message of `make verify-term-definitions` say that a new term gets no exemption row; before, the message told a person to add one. Section 10, the modules README and the ledger now permit the notice of a retired OWL term in `rdfs:comment`, as section 9 requires, and the README no longer asks for a definition of a retired term with no recorded meaning. No term changed, and each check passes and fails on the same content as before. Conventions card updated.
- 2026-12-25 — Two statements that did not agree with the owners of outside terms are corrected, and one check now proves that it can fail. (1) `smn:SamplingEvent` asked for a `sosa:resultTime` that is a `time:Instant` object. W3C defines that property with an `xsd:dateTime` value, so no correct record could give the value that the statement asked for. It now asks for `xsd:dateTime`, and module 02 declares the property as a datatype property. Every other SOSA, PROV-O and OWL-Time property that the files in `ontology/` declare, restrict, extend or use has the kind that W3C gives it, a link or a literal value. (2) `smn:BroodYearBasis` points to the DataONE brood year with `rdfs:seeAlso` and not with `skos:closeMatch`, because DataONE types that term as a class; `alignment-main` declares the class. This was the last SKOS link on a class that the entry on the 71 links names. gcdfo has the same link on `gcdfo:BroodYear`, and its module check stops on it when it reads this version of smn, so gcdfo must change its link before, or together with, its next smn pin. Changed check: `make verify-year-age-semantic-contract` demanded the old link and now demands the new one and the declaration. The documentation page no longer shows this pointer, because WIDOCO does not print `rdfs:seeAlso`; the Turtle, RDF/XML and JSON-LD files have it. (3) The same check runs on 22 wrong examples first and stops if it accepts one. It now looks for the statements about shared terms only in the modules; before, the worked example, which no build publishes, could supply them. (4) `alignment-main` declares `obo:RO_0002351` (has member) as an object property, as the Relation Ontology does, so ROBOT no longer reads two links to it as annotation links in the optional builds. (5) The list of changes on the documentation page has no empty lists and no dead links: `scripts/postprocess_widoco_html.py` removes the empty items that WIDOCO writes for a change of an OWL restriction, and links a term that has no entry on the page to its own address. No definition changed. Builds card, conventions card, alignment card, the WIDOCO guide, the technical debt list and the change note of release 0.0.2 updated.
- 2026-12-25 — `docs/migrations/changes-since-0.0.5.md` lists what changed for a user since release 0.0.5: nine terms newly marked as retired, two with another kind, the corrected parents, domains and labels, the changed source links and links to other vocabularies, and the outside terms that the file declares in another way. The lists come from a comparison of every statement in `docs/releases/0.0.5/smn.ttl` with `docs/smn.ttl`. The note names the differences that it leaves out, and says that no check compares it with the files. The release instructions now ask for this note, because `CONVENTIONS.md` section 9 does. No term changed.
- 2026-12-30 — `make verify-foreign-kinds`, new in `make test`, fails when a SOSA, PROV-O, Darwin Core or I-ADOPT name is used as another kind of term than its owner publishes, such as an object property that W3C publishes for literal values. No file had this error, and no term changed. `make verify-doc-version-metadata` now also fails when `owl:versionIRI` does not end with the version, and when the header of `docs/smn.ttl` breaks a rule or gives another version than the source. Builds card updated.
- 2026-12-31 — `make verify-foreign-names` also fails when a prefix has two addresses in the files under `ontology/`, and when two addresses differ only in `http` or `https`, in `www`, or in the `/` or `#` at the end. Before, a cross-reference to `smn:Population` passed `make test` when the prefix had lost its last `/`. All 22 prefixes that the check reads have one address, so no ontology file changed. `CONVENTIONS.md` section 5b and the builds card updated.
- 2026-12-25 — The definitions of `smn:SalmonOriginScheme` and `smn:SalmonOrigin` no longer name a mixed origin, because the list never had that entry. A new scope note on `smn:SalmonOrigin` says what to give for a group: the proportion of hatchery-origin fish. No term is added or removed. dfo-salmon-ontology has copies of both old texts, which it changes when it moves its pinned smn version.
- 2026-12-25 — `smn:TargetOrLimitRateOrAbundance` and `smn:ExploitationRate` move from `iao:0000109` (measurement datum) to `iao:0000030` (information content entity), and `smn:TotalExploitationRate` moves with them. A target is set and not measured, and an exploitation rate can be either. Observed rates stay under `iao:0000109` through `smn:ObservedRateOrAbundance`. A search for measured data over smn and dfo-salmon-ontology together still returns `gcdfo:TargetOrLimitExploitationRate` until that repository removes the old parent from its own copies of the two classes.
- 2026-12-25 — builds card: new section on what the reasoner gate can catch, after module 01 got two lists of classes that cannot overlap and module 03 one pair. Alignment card: smn no longer states a link for `gcdfo:FisheriesReferencePointLower`, because gcdfo states it.
- 2026-12-25 — The definition of `smn:ReportingOrManagementStratum` now also allows an information-defined area, with Pacific fishery management areas as an example. The old text allowed only a grouping of fish populations. That was wrong for the use: dfo-salmon-ontology files each Pacific fishery management area and subarea under this class, and an area is water and not fish. It follows the ruling of 2026-12-24 that one area may be both a place and a reporting unit, and it makes a released definition wider. The address, the label and the parents did not change, and each group of populations that was a stratum still is one. dfo-salmon-ontology has a copy of the old text, and a retired term whose notice says "the same definition". It changes both when it moves its pinned smn version. Annotation gap ledger updated.
- 2026-12-25 — A new term may also have a printed work with no web address as the source of its definition, with the full citation and the page. Before, the written rule told a contributor to wait and ask. The new-term issue form says it too. No term changed. Conventions card updated.
- 2026-12-25 — A note on `smn:ReferencePoint` says when to use it and when to use `smn:TargetOrLimitRateOrAbundance`. Both definitions say "target or limit", so two people could choose different terms for one number. DFO issue 28 separated the two terms on purpose. No definition, address or axiom changed.
- 2026-12-25 — The 39 definitions that name a card of the Salmon Knowledge Commons as a source now name it in words, at the end of `iao:0000119`, and no longer link to it with `dcterms:source`. That repository is private, so the link answered "not found" for each reader outside. Each of the 39 keeps its other sources; `smn:ForkLengthMeasurement`, `smn:StandardLengthMeasurement` and `smn:TotalLengthMeasurement` have none, because their definitions were composed here. No definition changed.
- 2026-12-25 — `make verify-reasoner` now first adds the three known-bad classes in `scripts/reasoner-known-bad.ttl` to the default build, and stops unless ROBOT names all three. There is one class for each of the three statements that two classes cannot share a member, so the gate no longer stays green when one of them is deleted. No term changed. Builds card updated.
- 2026-12-25 — `make verify-questions`, in `make test`, asks the default build which kinds of salmon entity, of abundance and of measured data there are, and fails when an answer is not exactly the expected names. In release 0.0.5 all three answers were wrong and every check passed. The answers have no target or limit under measured data, because the entry above on targets and limits moved them. No term changed. Builds card updated.
