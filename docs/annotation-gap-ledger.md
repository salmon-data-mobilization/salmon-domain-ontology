# Annotation Gap Ledger

Purpose: track unresolved annotation-completeness gaps in the Salmon Domain Ontology without inventing new definitions, sources, or ownership assertions.

## Ground rules

- Do **not** invent definitions or provenance just to satisfy a checklist.
- For migrated/shared terms, reuse existing wording exactly when authoritative text already exists.
- For imported external terms, prefer source-owned annotations or explicit exclusion from local completeness checks rather than hand-authoring local wording.
- `rdfs:comment` is for editorial scope notes, mapping rationale and the notice of a retired OWL term, not the primary definition field.

## Scope of this ledger

Current counts below cover **local typed terms in `ontology/modules/*.ttl`** with `smn:` / `smn/profile/...` IRIs:
- OWL classes / properties / annotation properties
- SKOS concepts / concept schemes

Imported external IRIs are intentionally out of scope for these counts.

## Current status (2026-12-25)

191 local terms, of which 9 are deprecated.

- Missing `rdfs:isDefinedBy`: **0**
- Missing definitions: **0**; see [Definition gaps](#definition-gaps)
- Missing provenance (`iao:0000119` / `dcterms:source`): **21**, of which 4 are deprecated terms that have no definition to source
- Meanings with no term, and lists not yet written: see [Open gaps in meaning](#open-gaps-in-meaning)

## 2026-05-13 backfill note

Source-backed provenance was backfilled only where the term could be tied to a prior GCDFO Salmon Ontology release, the RDA case-study source sheet, or the Hakai GraphML source already used by the profile bridge modules.

No new definition was added where the only available text was inferred, generalized beyond the source term, or not present in the checked GCDFO/RDA/Hakai sources.

## Definition gaps

There are none. The 43 terms that had no definition were closed on 2026-12-24. 39 have a definition: Brett ruled 36 of them, and `smn:forkLength`, `smn:standardLength` and `smn:totalLength` have the wording of the salmon-knowledge-commons card on length landmarks, which an agent wrote and no human has checked. The document that his ruling accepted lists those three apart from its ten decisions, as terms that need no ruling. The other 4 are retired with a notice and no definition (`smn:NCBITaxon_8018`, `smn:orbitalLength`, `smn:SalmonStockUnit` and `smn:ForkLengthMeasurementMethod`). Four of those 39 are also deprecated, and keep their definition as a record (`smn:Characteristic`, `smn:characteristicFor`, `smn:basedOn` and `smn:fusiform`).

`make verify-term-definitions`, part of `make test` and of CI, keeps it so. It fails on a local term that has no definition, unless the term is marked `owl:deprecated true` with a note that begins with "Deprecated", or has a row in `ontology/definition-exemptions.csv`. It also fails on a term, defined or not, that has only the mark or only the note, and on a retired term with no `dcterms:isReplacedBy` or `rdfs:seeAlso`, or with one that ends on another retired `smn:` term, or with a `dcterms:isReplacedBy` to an address that is no term. The definition must be in the property that CONVENTIONS section 10 names for the term's kind: `skos:definition` for a SKOS concept or scheme, `iao:0000115` for an OWL class or property.

The exemptions file exists only while it has rows, so it does not exist now. A new gap that cannot be closed at once brings it back: one row per term under the header `term,retired_by`, naming the item in the [metasalmon hub queue](https://github.com/salmon-data-mobilization/metasalmon/tree/main/queue/items) that will write the definition or retire the term. A new term gets no row: it needs its definition, and the source of it, before it is added (CONVENTIONS section 10). The check also fails on a row whose term now has a definition, is retired with a notice, or is no longer a local term, so a row cannot outlive its gap.

The ground rules above still govern how a gap is closed.

## Open gaps in meaning

These came from the rulings of 2026-12-24. Nothing here has a term yet, and nobody should use a nearby term in its place.

- **A run, as the fish.** `smn:Run` is the time of year when adults enter fresh water. The group of fish that returns, such as a spring run, has no term. It needs its own evidence first, for example a PSC or RMIS definition that makes the release run codes named groups of fish.
- **A shared list of life stages.** `smn:alevin` is a concept with no scheme. The list goes through the normal shared-term review; the PSC release stages with DFO's life-cycle page are candidate sources, and fry and smolt are the next proposals. It does not include maturity classes based on years at sea, such as jack.
- **A shared list of fishing types.** `smn:seiningEvent` is a concept with no scheme. The list goes through the normal shared-term review; FAO's classification of fishing gears is a candidate source. A fishing type is the gear or technique, not the fishery category.
- **Head length.** `smn:FishLength` is a length of the whole body, so the two PSC length codes that are head lengths have no property here.
- **Catch weight, as a full variable.** `smn:FishWeight` is the property only.
- **The condition of a measured fish**, such as fresh, frozen or preserved. The length methods say only where the fish was measured. The vocabulary is a gap in the salmon knowledge commons, not here.

Each of the two lists must follow a published list and explain every value that it leaves out (CONVENTIONS section 8b).

## Source notes that name no outside source

These terms have a source note, so the count above does not have them. The note says where the definition was written, which is not outside evidence for it.

- The definition is from GC DFO Salmon Ontology release 0.0.8, which gives no outside source (checked 2026-12-25 for each term, also in every revision of the DFO file up to that release): `CatchContext`, `Deme`, `InRiverPhase`, `LifePhase`, `LifePhaseScheme`, `MainstemPhase`, `MeasurementContext`, `MeasurementContextScheme`, `OceanPhase`, `Population`, `RunContext`, `SalmonOrigin` (adapted), `SpawnerStageContext`, `SurvivalOrMortalityContext`, `TerminalPhase`, `demeOf` and `hasDeme`.
- The definition was written for this ontology, and a decision record in `docs/adr/` has the reasons: `hasCycleLine`, `hasJuvenileFreshwaterResidenceDuration`, `hasJuvenileRearingHabitat` and `hasLifeHistory`.
- The source note names a DFO term, and the DFO release that it names gives no outside source for that term (checked 2026-12-25; deprecated terms are left out): `CatchYearBasis`, `EnumerationMethod`, `EscapementEstimate`, `EscapementSurveyEvent`, `ObservedRateOrAbundance`, `SalmonOriginScheme`, `TargetOrLimitRateOrAbundance`, `TotalExploitationRate` and `YearBasis`, and in the research module `hasFeatureOfInterest`, `hasObservationResult`, `isSampleOfStratum` and `usesObservationProcedure`.
- The source note names a DFO term with no release, or a DFO vocabulary, and the DFO file in its `dcterms:source` gives no outside source (checked 2026-12-25): `AgeAtMaturityBasis`, `AgeAtReturnBasis`, `AgeAtSamplingBasis`, `AgeBasis`, `AgeBasisScheme`, `AgeClassValue`, `AgeClassValue1` to `AgeClassValue7`, `AgeClassValueScheme`, `AgeDimension`, `AgeDimensionScheme`, `AgeNotation`, `AgeNotationScheme`, `FreshwaterAgeDimension`, `OceanAgeDimension`, `TotalAgeDimension`, `YearBasisScheme` and `catchYear`.

With the 17 terms of the first group, 53 terms that are not deprecated have the DFO ontology as their only source. `ReportingOrManagementStratum` is not one of them since 2026-12-25, but only the words about an area have another source. The words about a grouping of fish populations still come from the DFO ontology alone. The list does not cover the profile terms of modules 08 to 10, or a definition that was composed from other terms here.

An outside source is added one term at a time, from a card in the [salmon knowledge commons](https://github.com/salmon-data-mobilization/salmon-knowledge-commons). `Population` and `Deme` come first.

## Provenance gaps by module

Recounted 2026-12-25. The names are local terms with neither `iao:0000119` nor `dcterms:source`. Do not add a new term to this list: it needs the source of its definition (CONVENTIONS section 10).

### `ontology/modules/01-entity-systematics.ttl`
- `SalmonStockUnit` (deprecated, notice only)
- `hasPopulation`
- `populationOf`

### `ontology/modules/02-observation-measurement.ttl`
- `Measurement`
- `NCBITaxon_8018` (deprecated, notice only)
- `SamplingEvent`
- `orbitalLength` (deprecated, notice only)

### `ontology/modules/04-management-governance.ttl`
- `EventType`

### `ontology/modules/05-provenance-quality.ttl`
- `DataQualityAssessment`
- `MethodDocumentation`

### `ontology/modules/07-controlled-vocabularies.ttl`
- `CountStatisticalModifier`
- `ForkLengthMeasurementMethod` (deprecated, notice only)
- `MaximumStatisticalModifier`
- `MeanStatisticalModifier`
- `MedianStatisticalModifier`
- `MethodScheme`
- `MinimumStatisticalModifier`
- `PeakStatisticalModifier`
- `StatisticalModifierScheme`
- `TotalStatisticalModifier`

### `ontology/modules/10-integration-harness.ttl`
- `profile/integration-harness/HarnessScheme`
