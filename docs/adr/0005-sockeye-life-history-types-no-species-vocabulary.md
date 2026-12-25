# ADR-0005: Sockeye life-history types, and no species vocabulary

> **Split note (2026-09-24), not part of the original text.** This ADR is one
> of four into which ADR-0003, *Life-history axes, cycle lines, and no species
> vocabulary*, was split, one per part of salmon-domain-ontology pull request
> 27 (file `docs/adr/0003-life-history-axes-cycle-lines-no-species.md` at
> commit `949ed95`). It is the part that mints the Sockeye life-history types
> and `smn:hasLifeHistory`. It also carries, verbatim, the statements the
> combined ADR made about the whole proposal (its size, its open questions,
> its sources and its rulings), because they were written about all four parts
> at once and this is the part stacked on the most others. The split rewords
> nothing. Every paragraph that is not a split note is the original text,
> copied verbatim, and a passage that concerns more than one part is copied
> into each, except the passages the next note lists, which were corrected
> after the split without a ruling. The only additions are split notes like
> this one, and HTML comments that mark passages which are salmon-domain
> evidence rather than decisions. Most of the findings those comments mark are
> recorded, some of them corrected, in salmon-knowledge-commons, whose
> `concepts/index.md` lists the cards. Knowledge-log entries dated 2026-08-17
> and 2026-08-25 that cite ADR-0003 mean the combined ADR, not this file.
>
> Decision numbers are the combined ADR's, kept so that its cross-references
> still resolve. Each ADR travels with its own part, so a tree that carries
> only some of the parts does not contain all of them. Where each decision now
> lives:
>
> - 1, 3, 9a, 9b and 10, and the Q6-8 section: ADR-0005.
> - 2: the three-property table and the argument for the `hasLifeHistory` name
>   in ADR-0005; the argument for the two axis-property names in ADR-0004.
> - 4: the opening paragraphs in both ADR-0004 and ADR-0005; the paragraph on
>   the potamodromous vocabulary in ADR-0004; the named types, the
>   cross-classification and the chinook paragraphs in ADR-0005.
> - 5: ADR-0006.
> - 6: the rule in ADR-0003; its two applications in ADR-0005 and ADR-0006.
> - 7: copied into ADR-0004, ADR-0005 and ADR-0006, one copy per part's terms.
> - 8: ADR-0005; its `PKO`/`PKE` half also in ADR-0006.
> - 9c: ADR-0005; its table rows on the axis terms and on the cycle-line terms
>   also in ADR-0004 and ADR-0006.

> **Corrections after the split (2026-09-24), not part of the original text.**
> The passages below were corrected without a ruling, because each was an
> error of fact, citation or cross-reference that the research on the split
> found. The original wording is in the combined ADR at commit `949ed95`, whose
> line numbers are given here. The evidence for each correction is in the edit
> history of the descriptions of pull requests 31 to 34.
>
> - Status: the corrections are decision 9, not decision 8 (a stale
>   cross-reference). (line 24)
> - Decision 1: gcdfo issue #74 is the River Type term review, not a species
>   issue. (lines 166–167)
> - Decision 2: cycle lines are decision 5, not decision 4 (a stale
>   cross-reference). (line 184)
> - Decision 7: the instances of `smn:Life-HistoryCharacteristic`, not the
>   class, are `sosa:observedProperty` values. (lines 458–462)
> - Decision 7: five properties range on `skos:Concept`, not three, and the
>   omitted domains have three different reasons, only one with a retirement
>   condition. (lines 470–475)
> - Decision 8's heading: `SER` does not decompose onto a named type; it does
>   decompose onto the habitat value. (line 477)
> - Decision 9a item 7: footnote 27 of Holtby and Ciruna 2007 concerns a
>   genetic sample, not the Harrison River CU's code; DFO's CSAS Res. Doc.
>   2023/003 is cited instead. (lines 580–585)
> - Decision 9a: the river-type definition's substance is at least one year,
>   usually one or two. (line 604)
> - Decision 9b: the pre-release reversal is recorded here, not in a
>   `skos:historyNote` on a concept that was never released. (lines 654–656)
> - Decision 9c: the Broodline glossary entry is on printed p. 328, not p.
>   327. (line 665)
> - Negative consequences: the `SER` correction bears on issue #74 (River
>   Type), not #68 (Lake Type). (line 765)
> - Downstream: #68 is Lake Type and #74 is River Type, so it is #74 that
>   waits for the `SER` subtlety. (lines 808–812)
> - Q6-8 evidence: NOAA writes "river/sea-type" in 21 of 37 uses, not 20.
>   (line 865)
> - Sources read: the Broodline glossary entry is on printed p. 328, not p.
>   327. (line 1003)
> - Sources read: footnote 27 is about a genetic sample. (line 1005)
> - Other evidence: the corrected `PKO`/`PKE` counts, and no public source for
>   Fraser Pink's `Cyclic` value. (lines 1087–1089)

> **Source review (2026-12-22), not part of the original text.** An independent review checked the terms of this ADR against their sources and applied the changes below. Where the text below differs, this note is current. The review itself changed no IRI, preferred label or definition.
>
> - Decision 1: `dwc:scientificNameID` is removed from the three types. The Darwin Core RDF guide (version 2026-10-13, section 2.6) says that Darwin Core ID terms must not be used when data are expressed as RDF. The WoRMS ID that ruling Q6-1 allows is still there, in the `rdfs:seeAlso` WoRMS record IRI (AphiaID 254569), so no new property is needed. `dwc:scientificName` stays by rulings Q6-1 and Q6-2. The same guide says that this property should have a `dwc:Identification` as its subject; that is a recommendation, and the rulings take precedence over it.
> - Decision 9b and open question 3: the bare `skos:altLabel` strings "Lake Type", "River Type", "Sea Type" and "Ocean Type" are removed. The labels are now "Lake-type sockeye", "River-type sockeye" and "Sea-type sockeye", the usage of Wood, Riddell and Rutherford (1987). "Lake Type" names no species, "River Type" in DFO data is as broad as `SER`, and "Ocean Type" has two DFO senses. The scope notes keep each string and say how to map it.
> - The scope note on `smn:LifeHistoryType` no longer says how `smn:Run` is modelled, because that is a separate open question, and it now says why kokanee is not minted.
>
> The review left one question for Brett Johnson here: whether river-type and sea-type get a shared broader concept (question 1, which is Q6-8). This ADR now carries a proposed answer, in the note at Q6-8. Each answer is applied in its own commit, so that it can be undone on its own.

## Status

Accepted when the pull request that carries this ADR merges (decision-maker: Brett Johnson); a proposal until then. The next paragraph describes the state before that merge.

Date: 2026-08-17. Revised 2026-08-25. This ADR and the terms it describes are
a **proposal for review**, not an accepted decision. The terms are written into
modules 01, 02, and 07 so the proposal is concrete and reviewable rather than
prose about terms that do not exist.

**Revision history, because both revisions changed what the proposal mints.**

The first draft proposed three schemes — life-history type, cycle line, and
**salmon species** — with two life-history concepts and five species concepts.
Research on taxonomic authorities and on the life-history literature, plus
three rulings from Brett Johnson on 2026-08-17, withdrew the species scheme,
decomposed life-history type into axes, and redefined cycle line as a
year-series construct.

The 2026-08-25 revision applies five further rulings from Brett Johnson
(2026-08-24/25, recorded below as Q6-1 through Q6-5), and corrects **one
substantive defect and a set of mis-citations that the rulings did not ask
about and that nobody had questioned**. Those corrections are decision 9, and
they are the part of this revision worth reading first: a term in the previous
draft asserted two things that cannot both be true, and several `iao:0000119`
provenance notes cited sources that do not say what was attributed to them.
The reasoning that survived both revisions is kept, not rewritten.

**Q6-8 — whether the three Sockeye types are flat peers — is deliberately
NOT decided here.** The evidence gathered for this revision bears on it, and
runs against flat peers; it is set out at the end so it can be ruled on, and
the terms are shaped so either ruling is cheap. Nothing in this change mints
the hierarchy that ruling would settle.

## Context

A review of the Salmon Population Summary Repository (SPSR) extract raised
three held ontology-term requests, tracked as `dfo-salmon-ontology` issues
[#68](https://github.com/dfo-pacific-science/dfo-salmon-ontology/issues/68),
[#74](https://github.com/dfo-pacific-science/dfo-salmon-ontology/issues/74),
and [#70](https://github.com/dfo-pacific-science/dfo-salmon-ontology/issues/70).
The evidence pass recorded on those issues established four facts.

<!-- commons-evidence E01 begin: salmon-domain evidence, not a decision (SPSR LIFE_HISTORY_TYPE values and counts; the DFO Conservation Unit species-code list); a candidate for salmon-knowledge-commons -->

1. SPSR's `LIFE_HISTORY_TYPE` column mixes **two conceptual axes**: Sockeye
   juvenile rearing type (`Lake Type`, 1367 rows; `River Type`, 108) and Pink
   brood cycle (`Odd Year`, 33).
2. The column is **perfectly redundant** with the `CU_ID` prefix. The
   crosstab of prefix against value is diagonal: `SEL` → Lake Type, `SER` →
   River Type, `PKO` → Odd Year, and `CK`/`CM`/`CO` → null. *(Added
   2026-08-25: that diagonal is exactly what conceals the defect decision 8
   corrects. `SER` maps to `River Type` in the extract because DFO's
   `LIFE_HISTORY_TYPE` column has no other value it could map to — the
   dictionary documents the Sockeye values as `Lake Type, River Type` and
   nothing else — while the `SER` code itself covers a second life-history
   type the column cannot name. A perfect diagonal reads as confirmation and
   is here a symptom.)*
3. The DFO Conservation Unit species-code list is `SEL` = Sockeye (Lake
   Type), `SER` = Sockeye (River Type), `PKE` = Pink-Even, `PKO` = Pink-Odd,
   `CK` = Chinook, `CM` = Chum, `CO` = Coho. **`PKE` exists in that list**
   even though the SPSR extract contains no even-year rows — its 33 odd-year
   rows are a single Fraser Pink CU.
4. Neither `smn:` nor `gcdfo:` contains a lake-type, river-type, cycle-line,
   or species concept today. `smn:Life-HistoryCharacteristic` is an
   `owl:Class` whose only subclass is `smn:Run`, and `gcdfo:Species` is a
   bare field handle whose scope note says its values are common-name
   strings.

<!-- commons-evidence E01 end -->

A fifth fact was established on the consumer side. The PSC controlled
vocabulary (`psc-salmon-vocabularies`, `v0.1.0-alpha.3`: 4 schemes, 38
concepts) has **zero** concepts covering species, life-history type, run
timing, cycle line, or juvenile rearing. There is nothing to reconcile and no
supersession problem. Its only live `smn:` anchor is nine `skos:broadMatch`
rows onto `smn:EnumerationMethod`. Its governance file states that PSC "may
publish a one-way PSC assertion to an immutable `smn:` target, but it cannot
mint or approve `smn:` terms," and its candidate review files instruct that
gaps stay blank because "a broad or wrong-kind term is not a substitute."

The obvious economical option was a **single CU species-code vocabulary**
covering `CK`/`CM`/`CO`/`SEL`/`SER`/`PKE`/`PKO`, which would close all three
issues with one scheme. That option is rejected: the code is composite, and
minting it whole would publish the conflation into the shared layer where
every consumer inherits it. That much is unchanged from the first draft, and
it is the reason this ADR exists.

What changed is what the decomposition should produce.

## Decision

### 1. Species is a literal plus a WoRMS identifier, and smn mints no species term (Brett Johnson, 2026-08-24)

> "you can use dwc:scientificName literal and a WoRMS ID. No minting species
> concepts or classes, but literal species annotations are definitely
> allowed." — Brett Johnson, 2026-08-24 (Q6-1)

This settles what the 2026-08-17 draft left open. `smn:SalmonSpeciesScheme`
and its five species concepts stay **withdrawn**, and nothing replaces them —
now as a standing rule rather than as a scoping decision for one PR. Species
reference in `smn` is:

```turtle
dwc:scientificName    "Oncorhynchus nerka" ;
dwc:scientificNameID  "urn:lsid:marinespecies.org:taxname:254569" ;
rdfs:seeAlso          <https://www.marinespecies.org/aphia.php?p=taxdetails&id=254569> ;
```

<!-- commons-evidence E04 begin: salmon-domain evidence, not a decision (WoRMS AphiaID 254569 (Oncorhynchus nerka) and its RDF content negotiation); a candidate for salmon-knowledge-commons -->

carried on each of the three named life-history types. The WoRMS record was
checked by request on 2026-08-25: AphiaID 254569, *Oncorhynchus nerka*
(Walbaum, 1792), `status: accepted`, LSID
`urn:lsid:marinespecies.org:taxname:254569`.

**The `rdfs:seeAlso` is included because WoRMS passes the test NCBI failed.**
The first draft's five NCBI `rdfs:seeAlso` links were removed because the OBO
PURL served `text/html` under every RDF `Accept` header, so they resolved to
documentation rather than data. WoRMS, requested the same way on 2026-08-25,
redirects `Accept: application/rdf+xml` to
`.../authority/metadata.php?lsid=urn:lsid:marinespecies.org:taxname:254569`
and returns `application/rdf+xml` — an `rdf:Description` about the LSID itself,
using Darwin Core terms. The identifier is therefore actionable, not
decorative. That check is the reason this link is admitted where the earlier
ones were not, and re-running it is what would retire the link if WoRMS ever
stops.

<!-- commons-evidence E04 end -->

> **Note, 2026-12-24, not part of the original text (ruled by Brett; it answers the hub question Q48).** A record names the species or family that was observed by linking to that record in an outside list, with `smn:observedTaxonSpecies` or `smn:observedTaxonFamily`. The terms of `smn` use WoRMS and the scientific name as text, as above. A data set may use any named list, such as WoRMS or NCBI Taxonomy. `smn` still mints no species entry. Records coded as steelhead refer to *Oncorhynchus mykiss*.

The reasons the species *scheme* was withdrawn are unchanged and still hold,
so they are kept rather than rewritten:

<!-- commons-evidence E02 begin: salmon-domain evidence, not a decision (steelhead has no taxonomic identifier in ITIS, WoRMS, NCBI, GBIF or Catalogue of Life); a candidate for salmon-knowledge-commons -->

**Steelhead is in scope** (Brett Johnson, 2026-08-17), and steelhead has **no
taxonomic identifier in ITIS, WoRMS, NCBI, GBIF, or Catalogue of Life**. It is
a vernacular for the anadromous form of *Oncorhynchus mykiss* in every one of
them, and is managed by NOAA as eleven Distinct Population Segments. A
vocabulary that must be able to carry steelhead is not a species vocabulary;
calling it one guarantees that the first term it cannot represent is one of
the ones it was built for. Note that Q6-1 does not make steelhead expressible
either — it makes the gap **honest**, because a `dwc:scientificName` literal
can say `"Oncorhynchus mykiss"` and stop, where a minted `smn:Steelhead`
concept would have implied a taxon that no authority recognises.

<!-- commons-evidence E02 end -->

**The source data holds administrative codes, not taxa.** `SEL` is sockeye
crossed with a life-history type and `PKO` is pink crossed with a cycle line.
Four of the seven CU codes correspond to no taxon at all, and neither does
steelhead or kokanee. Building a *species* vocabulary to serve a *code* list
misdescribes what the codes are, which is the same error as minting the
composite code whole, one level down.

<!-- commons-evidence E03 begin: salmon-domain evidence, not a decision (taxonomic authorities disagree about cutthroat taxa); a candidate for salmon-knowledge-commons -->

**The authorities disagree, actively.** WoRMS, Catalogue of Life, and GBIF
have elevated Lahontan and Rio Grande cutthroat to species while ITIS and NCBI
still hold them as subspecies, and *Oncorhynchus lewisi* — the current
American Fisheries Society name for westslope cutthroat — appears in none of
the five. Minting an `smn:` species concept means picking a side in a live
nomenclatural dispute and then owning the divergence. Q6-1 avoids this rather
than resolving it: a literal plus an identifier records *what one authority
says*, attributably, and a consumer that prefers a different authority can
disagree with the identifier without disagreeing with `smn`.

<!-- commons-evidence E03 end -->

**The tension the first revision could not resolve is now resolved.** That
draft recorded two of Brett's statements pulling in different directions — a
species reference, if minted, goes in `smn` and never `gcdfo`; and the likely
future shape is a `gcdfo` **code** vocabulary carrying `dwc:scientificName`
plus a WoRMS `dwc:scientificNameID` directly — and asked which was intended.
Q6-1 answers it: **neither namespace mints a species concept**, so the
question of where it would live does not arise. The gcdfo codes carry the
literal and the identifier themselves and have no `smn:` species concept to
point at, which is exactly the condition under which the draft said the two
statements were compatible.

The species question can now be answered rather than left open (earlier drafts filed it under `dfo-salmon-ontology` issue #74, which is the River Type term review; corrected 2026-09-24):
the answer is that species is not a term, it is two annotations.

### 2. Life-history assertion takes three properties, not one and not five (Brett Johnson, 2026-08-24)

> "Take hasLifeHistory plus two specific axis properties." — Brett Johnson,
> 2026-08-24 (Q6-3)

Three properties for the life-history construct, and **the generic
`smn:hasLifeHistoryAxisValue` floated as an alternative in the first
revision's open question 3 is not minted**:

| Property | Module | What it says |
|---|---|---|
| `smn:hasLifeHistory` | 01 | assigns a named type to a Conservation Unit, population, or stock |
| `smn:hasJuvenileFreshwaterResidenceDuration` | 02 | decomposes a named type onto the duration axis |
| `smn:hasJuvenileRearingHabitat` | 02 | decomposes a named type onto the habitat axis |

The cycle-line property of decision 5 is a separate construct and is not part
of this count.

**The names, argued, because the ruling gives the first one and asks for the
other two to be named from what the axes are.**

`smn:hasLifeHistory` replaces the draft's `smn:hasLifeHistoryType`. Beyond
being the name in the ruling, it is the one that agrees with its own range:
the values are IRIs ending `…LifeHistory` — `smn:SockeyeLakeTypeLifeHistory`
and its siblings — so `smn:hasLifeHistory smn:SockeyeLakeTypeLifeHistory`
reads as a sentence, where `hasLifeHistoryType` named something the range does
not contain. Dropping "Type" also removes a term that a reader can mistake for
`rdf:type`.

> **Split note.** The argument for the two axis-property names, and for minting
> no generic axis-value property, is in ADR-0004, whose part mints those
> properties.

> **2026-12-22, not part of the original text.** With the proposed answer to question 3, the two axis properties may also describe a Conservation Unit, population or stock directly. See the note at the end of decision 2 in ADR-0004.

### 3. Life-history type is asserted at Conservation Unit, population, or stock level (Brett Johnson, 2026-08-17)

Not for individual fish. This collapses the level problem the first draft left
open — whether a life-history type is a property of a fish, a brood, or a
group — by ruling that the assertion is population-level, and the design
follows the ruling: `smn:hasLifeHistory` relates a CU, population, or stock to
a named type, and nothing in the scheme is shaped for an individual. The
2026-08-24 rename does not disturb this; the level ruling is carried on the
property's `rdfs:comment`.

### 4. Life-history type is decomposed into axes; named types are species-scoped combinations

The first draft's two flat concepts, `smn:LakeTypeLifeHistory` and
`smn:RiverTypeLifeHistory`, are replaced. They were too thin in two ways that
compound.

<!-- commons-evidence E05 begin: salmon-domain evidence, not a decision (sockeye's three life-history terms encode two axes; chinook's encode one plus an adult syndrome); a candidate for salmon-knowledge-commons -->

**Sockeye's three terms encode two axes, not one.** Sea-type, lake-type, and
river-type resolve into a *duration* axis (sea-type is under a year in fresh
water; lake- and river-type are a year or more) and a *rearing habitat* axis
(lake versus flowing water). Chinook's stream-type/ocean-type distinction is
the duration axis **only**, plus an adult behavioural syndrome that sockeye's
terms do not carry. A flat list of named types hides both facts and makes the
cross-species arithmetic look easy.

<!-- commons-evidence E05 end -->

<!-- commons-evidence E06 begin: salmon-domain evidence, not a decision (label hazards: sockeye river-type is not chinook stream-type; DFO uses ocean-type in two senses); a candidate for salmon-knowledge-commons -->

**And the names are actively dangerous** — though *which* name is dangerous
was got wrong in the first revision, and is corrected in decision 9. Sockeye
river-type is **not** chinook stream-type despite near-identical English. And
"ocean-type" is used by DFO in two mutually exclusive senses that are both
current. A flat cross-species enum of these strings produces silent errors,
which is the failure mode this decision exists to prevent.

<!-- commons-evidence E06 end -->

So: two species-neutral **axis schemes** hold the primitives, and
`smn:LifeHistoryTypeScheme` holds **named types, each scoped to one species**
and each defined as a combination of axis values.

| Scheme | Top concept | Narrower concepts |
|---|---|---|
| `smn:JuvenileFreshwaterResidenceDurationScheme` | `smn:JuvenileFreshwaterResidenceDuration` | `smn:SubyearlingFreshwaterResidence`, `smn:YearlingFreshwaterResidence` |
| `smn:JuvenileRearingHabitatScheme` | `smn:JuvenileRearingHabitat` | `smn:LakeRearingHabitat`, `smn:NonLakeRearingHabitat` |
| `smn:LifeHistoryTypeScheme` | `smn:LifeHistoryType` | `smn:SockeyeLakeTypeLifeHistory`, `smn:SockeyeRiverTypeLifeHistory`, `smn:SockeyeSeaTypeLifeHistory` |
| `smn:CycleLineScheme` | `smn:CycleLine` | `smn:OddYearCycleLine`, `smn:EvenYearCycleLine` |

> **Split note.** The table's last row is ADR-0006's scheme, minted by a
> separate part. This part, stacked on ADR-0004's, adds the third row.

> **2026-12-22, not part of the original text.** With the proposed answer to question 1, the third row gains `smn:SockeyeSeaRiverTypeLifeHistory`, with `smn:SockeyeRiverTypeLifeHistory` and `smn:SockeyeSeaTypeLifeHistory` narrower than it. It has the non-lake rearing-habitat value and no duration value. See the note at Q6-8 below.

The decomposition is machine-readable, not prose: each named type carries
`smn:hasJuvenileFreshwaterResidenceDuration` and
`smn:hasJuvenileRearingHabitat`.

| Named type | Duration | Rearing habitat |
|---|---|---|
| `smn:SockeyeLakeTypeLifeHistory` | yearling or older | lake |
| `smn:SockeyeRiverTypeLifeHistory` | yearling or older | non-lake |
| `smn:SockeyeSeaTypeLifeHistory` | subyearling | non-lake |

<!-- commons-evidence E07 begin: salmon-domain evidence, not a decision (the duration and rearing-habitat axes cross-classify the three sockeye types); a candidate for salmon-knowledge-commons -->

**The two axes cross-classify, and that is the evidence they are separable.**
The duration axis groups lake with river against sea; the habitat axis groups
river with sea against lake. Two axes that partition the same three types two
different ways cannot be one bundled type wearing a disguise. This replaces
the first revision's argument, which rested on
`smn:SockeyeSeaTypeLifeHistory` carrying *no* habitat value — "a group that
leaves in its first year has no freshwater nursery worth naming". That claim
is false and is withdrawn; see decision 9. Beacham and Withler (2017) report
that sea-type and river-type juveniles both rear in river habitats, with
sea-type juveniles rearing for several months in estuarine waters, so the
habitat value is now asserted. The replacement argument is stronger than the
one it replaces: an asymmetry is one term declining to answer, whereas a
cross-classification is both axes answering and disagreeing.

<!-- commons-evidence E07 end -->

It also does something the first revision's model could not: it makes **both**
answers to the still-open Q6-8 derivable from the axes without minting
anything. See the Q6-8 section below.

<!-- commons-evidence E08 begin: salmon-domain evidence, not a decision (the chinook ocean-/stream-type bundle is not stable across the species range); a candidate for salmon-knowledge-commons -->

**Chinook ocean-type and stream-type are deliberately not minted**, and the
reason is evidential rather than procedural. Healey's own model is two-level:
a race-defining bundle plus *tactical* variation within it, with age at
maturity and precocity explicitly not race-defining. He states he cannot
classify the Sacramento winter run, which pairs stream-type adult behaviour
with ocean-type juvenile behaviour — primary evidence that the axes come
apart. And the bundle is not stable across the range: in the interior Columbia
the split is a deep genetic division (G_ST ≈ 0.15), while coastally run timing
explains about 10% of G_ST and within-basin run types differ by G_ST < 0.02
(Waples et al. 2004), with Moran et al. (2013) finding the two-race model does
not hold coast-wide. Minting `smn:ChinookOceanType` as a primitive would assert
a bundle whose extension changes with latitude. The axes let such a group be
described exactly, one axis at a time, with no named type forced on it.

<!-- commons-evidence E08 end -->

<!-- commons-evidence E09 begin: salmon-domain evidence, not a decision (DFO declined to split chinook CUs by type because populations are mixtures); a candidate for salmon-knowledge-commons -->

**DFO reached the same conclusion, and its reasoning is now on record here
rather than inferred.** Holtby and Ciruna (2007, p. 9) considered separating
chinook into ocean- and stream-types at the ecotypic step of Conservation Unit
delimitation and declined: *"We decided not to make such a split in part
because many populations in Canada are mixtures of the two types and because
those situations where the two types are distinctive are fully captured in the
subsequent analysis."* Two things follow, and the second is easy to miss.
First, **mixture is the obstacle**, and nothing in this proposal's vocabulary
can express a mixture — a population that is 60% one type has no
representation here, and `smn:hasLifeHistory` would have to be asserted twice
or not at all. Second, the refusal was **local to that step**: the same
document partitions sockeye and pink there, and then uses the chinook
ocean/stream dichotomy heavily in the per-CU genetic analysis. So DFO's
position is not that the chinook types are unreal; it is that they are not a
*partition*. That is a warning about this scheme's shape, not about chinook.

<!-- commons-evidence E09 end -->

> **Split note.** Decision 4's paragraph on the potamodromous vocabulary
> (fluvial, adfluvial or lacustrine) is in ADR-0004, with the rearing-habitat
> scheme it concerns.

### 6. Mint from the source vocabulary, always (Brett Johnson, 2026-08-24)

> "Mint from the source vocabulary always." — Brett Johnson, 2026-08-24 (Q6-4)

The first draft argued for this position; the ruling settles it, **with reach
beyond this PR**. It is therefore written into `CONVENTIONS.md` as new section
**8b) Vocabulary extent — mint from the source vocabulary**, which is the
citable statement of it. Cite that section rather than re-deriving the
argument; this decision records only what it settles here.

- `smn:SockeyeSeaTypeLifeHistory` is minted although no coded value in the
  source data says "sea type". The literature documents the type, which under
  Q6-4 is sufficient on its own. **It also turns out to be in the source data
  after all, latently**: DFO's `SER` code covers it (decision 8), so declining
  to mint it would have left `SER` mapping to a concept that is wrong for two
  of its Conservation Units. The ruling and the defect point the same way,
  independently, which is the strongest argument available for the ruling.

> **Split note.** Decision 6's other application, the even-year cycle line, is
> in ADR-0006. Its paragraph on ADR-0002's age classes is in ADR-0003, with the
> rule.

### 7. The class/concept boundary is explicit, and no `skos:*Match` crosses it

All thirteen vocabulary terms are `skos:Concept`, in `skos:ConceptScheme`s, in
module 07. None is an `owl:Class`, and none reuses the IRI of one. The four new
object properties are `owl:ObjectProperty` in modules 01 and 02; none is a
concept.

`smn:Life-HistoryCharacteristic` stays an `owl:Class` — it is a characteristic
that can be observed, the parent of `smn:Run`, and its instances are legitimate
`sosa:observedProperty` values. It is **not** a vocabulary identifier for a
coded column, and this ADR adds an `rdfs:comment` saying so on the term itself,
because the SPSR inventory script currently uses it as one.

Withdrawing the species scheme removes the five `rdfs:seeAlso` links into NCBI
Taxonomy, and with them the question of whether a SKOS mapping predicate may
point at an `owl:Class`. None is asserted anywhere in this change, so the
smn closure adds no rows to the report `dfo-salmon-ontology`'s
`scripts/sparql/skos-match-on-owl-classes.rq` produces.

The four new properties that range on `skos:Concept` do so deliberately:
values come from a named scheme, pointed at with `rdfs:seeAlso`, in the same
way `smn:broodYear` points at `smn:BroodYearBasis`. `rdfs:domain` is omitted on
all four, for two reasons recorded in the module comments: for `smn:hasLifeHistory` and `smn:hasCycleLine`, the legitimate subjects have no common superclass in this build and an OWL 2 EL-safe union domain is not expressible (module 01, with a retirement condition);
and for the two axis properties, a `skos:Concept` domain
would be true of every concept in module 07 and so say nothing (module 02). Only the module-01 omission records a retirement condition.

> **Note, 2026-12-24, not part of the original text.** Populations and the reporting or management strata now share the superclass `smn:Entity` (ruled by Brett). `smn:hasLifeHistory` and `smn:hasCycleLine` still omit `rdfs:domain`, because `smn:Entity` also admits one fish. Module 01 has the current reason.

> **Split note.** The counts in this decision are the combined proposal's. With
> ADR-0004's part beneath it, this part's tree holds ten of the thirteen
> concepts and three of the four properties. The rest are ADR-0006's.

### 8. The composite DFO code list stays out of the shared layer, and one of its codes does not decompose onto a named type

`SEL`/`SER`/`PKE`/`PKO`/`CK`/`CM`/`CO` is a DFO Conservation Unit indexing
convention. Under CONVENTIONS section 2 it is Layer C — an agency code list —
and under section 8 it fails the "non-reliance on agency-specific policy
interpretation" criterion. It belongs in `gcdfo:`, where each code carries its
`skos:notation` and decomposes onto the shared terms.

No concept minted here carries a `skos:notation`, because no code in the DFO
list denotes any of these concepts alone. `SEL` is not a code for lake-type;
it is a code for sockeye-and-lake-type. That the composite codes are tempting
to attach is the clearest single symptom of the conflation.

**The decomposition table, corrected 2026-08-25.** The first revision said the
codes decompose as "life-history type for `SEL`/`SER`, cycle line for
`PKE`/`PKO`". That is right for three of the four and wrong for `SER`:

| Code | Species half | Other half decomposes onto |
|---|---|---|
| `SEL` | *O. nerka* | `smn:SockeyeLakeTypeLifeHistory` |
| `SER` | *O. nerka* | **`smn:NonLakeRearingHabitat` only** — the axis value, not a named type |
| `PKO` | *O. gorbuscha* | `smn:OddYearCycleLine` |
| `PKE` | *O. gorbuscha* | `smn:EvenYearCycleLine` |

> **Split note.** The `PKO` and `PKE` rows name ADR-0006's concepts, which a
> tree carrying only this part and the parts beneath it does not contain.

> **2026-12-22, not part of the original text.** With the proposed answer to question 1, the `SER` row has a named target: `smn:SockeyeSeaRiverTypeLifeHistory`, which carries the habitat value. This replaces "only" in that row, here and in "What would have to change downstream". `SER` still must not map to `smn:SockeyeRiverTypeLifeHistory`.

`SER` spans two named types that disagree on the duration axis, so no named
type is a correct target for it; the one thing it does assert about every
member is the rearing habitat. Decision 9 is the evidence. A `gcdfo:SER`
concept must therefore **not** carry `skos:exactMatch` or `skos:closeMatch` to
`smn:SockeyeRiverTypeLifeHistory` — the honest mapping is the species
annotations plus `smn:NonLakeRearingHabitat`, and anything narrower is a
claim DFO's own data contradicts for `SER-02` and `SER-03`.

**This is what the axes were for.** A design that minted only named types
would have had nothing correct to say about `SER` at all. The axis layer gives
the composite code somewhere true to land, which is an argument for the
two-level shape that was not available when the shape was chosen.

### 9. A defect and a provenance audit that nobody asked for (2026-08-25)

Neither of these was in scope for the 2026-08-24 rulings. Both are corrected
here because the terms are unmerged and the cost of correcting them now is a
diff.

#### 9a. `smn:SockeyeRiverTypeLifeHistory` asserted two things that cannot both be true

<!-- commons-evidence E17 begin: salmon-domain evidence, not a decision (SER covers river- and ocean-/sea-type sockeye: data dictionary, CU lookup, SAR 2022/003, the residual rule); a candidate for salmon-knowledge-commons -->

The first revision defined the concept as **yearling-or-older** river
residence, and its scope note called it *"One half of the composite DFO
Conservation Unit species code SER, whose other half is the species."* Those
two statements are not jointly satisfiable. Verified 2026-08-25 against DFO's
own published open data and the primary literature:

1. **DFO's Conservation Unit data dictionary** (sheet
   `Data_Dictionary_CU_20260210`, distributed with the Pacific salmon
   Conservation Unit datasets on `open.canada.ca`) glosses the `SP_QUAL`
   field's codes and gives: *"SER - River or Ocean Type Sockeye Salmon"*. The
   French column agrees: *"SER – saumon rouge de type rivière ou océan."* The
   code covers **two** life-history types.
2. **The same dictionary's `LIFE_HISTORY_TYPE` entry** documents the Sockeye
   values as *"(Lake Type, River Type)"* and nothing else. DFO's coded column
   therefore cannot express the second half of DFO's own code. This is why the
   extract's crosstab looked perfectly diagonal.
3. **DFO's CU lookup table** (`CULookuptable_EN.csv`, same distribution)
   renders the code with the shorter label `RIVER TYPE SOCKEYE SALMON`,
   dropping the "or Ocean" half, and files under it — among 20 `SER`
   Conservation Units — `WIDGEON` and `HARRISON RIVER`, whose `FULL_CU_IN`
   values are **`SER-02`** and **`SER-03`**, both `CU_TYPE = Current`.
   Confirmed independently in the dataset's own `SER_CU_SITES_En.csv` and
   `SER_CU_BOUNDARY_En.csv`. (Note for anyone matching on a column called "CU
   index": the field literally named `CU_INDEX` holds `R-02`/`R-03`; the
   `SER-` form is in `FULL_CU_IN`.)
4. **Those two are the sea-type populations.** Beacham & Withler (2017, PLOS
   ONE 12(9):e0183713) study exactly Harrison River and Widgeon Slough as
   sea-type — their Figure 1 caption states that *"Harrison and Widgeon Slough
   are two sea-type Sockeye Salmon populations"* — and give the discriminator:
   sea-type juveniles *"do not spend a winter in fresh water, and thus lack a
   freshwater annulus."* Wood et al. (2008) likewise name *"the small sea-type
   populations in the lower Fraser River (Widgeon Slough and Harrison
   Rapids)"*.
5. **DFO says so itself, in a published Science Advisory Report.** CSAS SAR
   2022/003 (*Recovery Potential Assessment for Fraser River Sockeye Salmon —
   Nine Designatable Units — Part 2*) states: *"DU24 (Widgeon-RT) is the only
   ocean-type population considered in this RPA. It is noted that while DU24 is
   referred to as a river-type population it is not a true river-type
   population; these fish migrate to sea in their first year and do not
   overwinter in freshwater stream habitat"*, and repeats it under Sources of
   Uncertainty: *"Despite being classified as a river-type population, this
   population is closer in life-history to ocean-type Sockeye Salmon in other
   regions"*. **DFO is disowning its own label in its own advice.** That
   single citation is sufficient on its own; the rest of this list is why it
   happened.
6. **The breadth is deliberate and traceable, not a typo.** Holtby & Ciruna
   (2007) — the framework DFO cites for its Conservation Units — names the
   second Sockeye life-history type *"The ocean-, stream- or river-type"*,
   says its juveniles *"rear in flowing water and may smolt soon after
   emergence"*, and glosses it in the document glossary under the heading
   *"River/ocean-types of sockeye"* as juveniles *"adapted to rearing in
   flowing water instead of lakes"*.
7. **And the mechanism is a residual rule, which is why nothing else could
   have happened.** `SER` is not a positive definition. Holtby & Ciruna
   assigned type by asking whether sockeye were seen at, in, or above a lake
   *"larger than approximately 50 ha, then the population was considered of
   the lake-type **otherwise it was considered river-type**."* Everything that
   fails the lake test lands in `SER` by default, so an age-`.0` population has
   nowhere else to go — no evidence about its duration is ever consulted.
   (Corrected 2026-09-24: this item used to cite the same document's footnote 27 as the Harrison case. That footnote, p. 63 in section 9.5, concerns *"the “Harrison” population sampled by Beacham et al. (2006a)"*
   — whether a genetic sample came from the lake-type Harrison (U/S) CU or a river-type population; the authors *"assumed the latter"* —
   and says nothing about the Harrison River CU's code.) DFO confirms the case
   directly: CSAS Res. Doc. 2023/003, p. 6, names Widgeon Creek (DU24) and the
   Harrison River (DU23) as the only confirmed ocean-type populations in the Fraser system.

So DFO's category is cut on the **rearing habitat** axis — flowing water
instead of lakes — and the literature's "river-type" is cut on the **duration**
axis. Same string, two different axes, both current. The concept's definition
was right about the literature and wrong about `SER`.

**One more datum, because it shows DFO is not confused about the word so much
as inconsistent about where it applies it.** In the same CU lookup
distribution, Chinook CU `CK-03` is `LOWER FRASER RIVER_FA_0.3` with the
COSEWIC designatable-unit name *"Lower Fraser, Ocean, Fall (Harrison)"* — where
the Gilbert–Rich `0.x` is precisely "no freshwater winter". DFO uses "Ocean"
to mean freshwater age zero, correctly, for chinook in the same file in which
it declines to use it for sockeye. The `SP_QUAL` gloss is the one place in the
CU metadata where the sockeye lump is admitted at all: the dataset title, the
`LIFE_HISTORY_TYPE` vocabulary, the CU names, and the COSEWIC DU names
(*"Harrison River (River-Type) population"*, DU 23; *"Widgeon (River-Type)
population"*, DU 24) all say River Type without qualification.

<!-- commons-evidence E17 end -->

**Fixed by:** keeping the definition's substance (at least one year, usually one or two, riverine,
at least one freshwater annulus) and replacing the scope note with the
above, stated as a mapping prohibition rather than a caveat. Decision 8's
table is the machine-facing half of the same correction.

#### 9b. The sea-type homograph story was backwards

<!-- commons-evidence E18 begin: salmon-domain evidence, not a decision (sea type originates in Gilbert 1913's sockeye section; ocean-type's broad and narrow DFO senses); a candidate for salmon-knowledge-commons -->

The first revision's scope note said sea-type *"was Gilbert's 1913 name for
what is now called ocean-type chinook, so the same altLabel denotes a chinook
race in the older literature and a sockeye type in current use."* Gilbert 1913
was read for this revision (Bulletin of the U.S. Bureau of Fisheries 32:1–22;
NOAA SPO scan, cross-checked against an independent archive.org OCR — both
give the same term counts, "sea type" ×19, "stream type" ×16):

- "sea type" first appears on **p. 8, inside the Sockeye section** (pp. 5–11).
  The chinook section does not begin until p. 11.
- Gilbert applies it across **all five species**, and the **chinook** section
  defines its types *by reference to sockeye*: *"king salmon scales exhibit
  the same two types characteristic of the sockeye"* (p. 13).
- Gilbert's contrasting term is **"stream type"**, not lake-type or
  river-type. "lake type" and "river type" appear **zero** times in the
  paper. (The first revision implied otherwise; river-type traces to Semko
  1954, via Wood et al. 2008.)
- It was **chinook that renamed.** Healey (1991, p. 314) designates the
  chinook form *"ocean-type" ("sea-type" in Gilbert 1913)*.

So the sockeye sense of "sea-type" is the **original and continuous** one, and
there is no sockeye/chinook homograph on that string to warn about. The
scope note is **replaced, not softened**.

**The real hazard is "ocean-type", and it is a live one.** DFO uses it in two
mutually exclusive senses:

- **Broad** — CSAS Res. Doc. 2017/074, p. 3: *"River-type is synonymous with
  ocean-type (Holtby and Ciruna, 2007)."* With only two anadromous categories
  in play, "ocean-type" there is the complement of lake-type.
- **Narrow** — CSAS Res. Doc. 2023/003, p. 5: *"'ocean-type' Sockeye migrate
  downstream as subyearlings"* and *"'river-type' Sockeye rear in riverine
  habitats for one to two years"* — two disjoint categories.

The demonstration that they are incompatible is 2023/003's own DU24 footnote
(item 5 above): under 2017/074's stated synonymy, nothing can be river-type
but not ocean-type, so that sentence is not expressible there.

<!-- commons-evidence E18 end -->

**Fixed by:** keeping `sea-type` as the `skos:prefLabel`; carrying
`skos:altLabel "Ocean Type"@en` because DFO does use it for this concept, but
flagged **AMBIGUOUS and not to be used as a matching key** in the first
sentences of the scope note, with both senses cited; and putting the real
discriminator — **freshwater age zero, no freshwater annulus** — in the
`skos:definition`, so a consumer that matches on meaning rather than string
gets the right answer. The reversal is recorded here and in the knowledge log
rather than in a `skos:historyNote`, which records significant changes to the meaning or form of a concept (SKOS Primer, section 2.4);
this concept was never released, so it has no such history (corrected 2026-09-24).

#### 9c. Provenance notes cited sources that do not say what was attributed to them

Every `iao:0000119` in the proposal was checked against its cited source.
Three distinct problems, all now fixed:

<!-- commons-evidence E19 begin: salmon-domain evidence, not a decision (provenance findings: cycle line absent from Holtby & Ciruna; Burgner cited for lake-type only); a candidate for salmon-knowledge-commons -->

| Term(s) | Was cited for | Finding |
|---|---|---|
| all four cycle-line terms | Holtby & Ciruna 2007, "cycle-line axis … which separates odd-year and even-year Pink Salmon" | **"cycle line" occurs zero times** in the 358-page document. Its term is **broodline**, defined in the glossary (printed p. 328). Substance corroborated, label not — see decision 5. |
| `smn:SockeyeSeaTypeLifeHistory` | Burgner 1991 for "Sockeye sea-type life history" | **Burgner is cited for lake-type, never for sea-type**, by every accessible source that cites him (Gustafson et al. 1997, which cites him 40+ times but not in the paragraph defining the three types; Wood et al. 2008; Beacham & Withler 2017; Hargrove et al. 2016). Replaced with the split attribution below. |
| both axis schemes and all six axis concepts, plus lake- and river-type | Burgner 1991 for the axis distinctions | Burgner 1991 is a paywalled UBC Press chapter that **could not be read**, so nothing in this change should have rested on it. Replaced throughout with sources that were read: Gilbert 1913, Beacham & Withler 2017, Wood et al. 2008. |
| `smn:LifeHistoryTypeScheme`, `smn:LifeHistoryType` | Holtby & Ciruna 2007 for life history as a CU-delimiting axis | **Stands.** DFO's own dataset descriptions state that Holtby and Ciruna aggregated the five species into CUs "based on three primary characteristics: ecotypology, life history and genetics". Wording tightened to claim only that. |

<!-- commons-evidence E19 end -->

> **Split note.** The first row of this table concerns ADR-0006's terms, and the
> third row concerns ADR-0004's axis terms as well as this part's.

<!-- commons-evidence E20 begin: salmon-domain evidence, not a decision (who coined the sea-type, river-type and lake-type labels; the bibliography-hit lesson); a candidate for salmon-knowledge-commons -->

**The corrected attributions, which are a split rather than a swap.** Three
different things were being conflated under one citation:

| What | Correct source |
|---|---|
| the scale-reading term "sea type", and the phrase itself | **Gilbert 1913**, p. 8, Sockeye section — read directly for this revision |
| the *ecotype label* "sea-type sockeye salmon" | **Wood, Riddell & Rutherford 1987**, Can. Spec. Publ. Fish. Aquat. Sci. 96:12–24, which introduces the three labels together in scare quotes and credits Gilbert and Semko separately |
| the label "river-type sockeye" | **Semko 1954** (translated 1960 — one work, two citation years), per Wood et al. 1987 and restated in Wood et al. 2008 |
| lake-type, the spawning-habitat classification, and European age notation | **Burgner 1991** — genuinely, which is why it is now cited on `smn:SockeyeLakeTypeLifeHistory` and nowhere else |

Two honesty notes carried into the terms themselves. Burgner 1991 is a
paywalled UBC Press chapter that **could not be read**, so its citation on
lake-type is recorded as the customary attribution rather than relied on, and
says so. And the pairing is **contested**: Pavey et al. 2010 inverts it,
crediting Semko with sea-type and Gilbert with river-type. Wood et al. 1987 is
earlier and is the coining paper, so it is followed — but the dispute is
recorded on the term rather than silently resolved, which is what a
provenance note is for.

The load-bearing lesson is narrower than "check citations". Holtby & Ciruna
2007 *does* contain the string "sea-type" — exactly once, on p. 80, inside a
**reference-list entry** for Gustafson & Winans 1999, whose title is
*"Distribution and population genetic structure of river- and sea-type sockeye
salmon"*. A full-text search for the term therefore **succeeds**, and a reader
who stops at the hit count concludes the document supports a lake/river/sea
trio. It does not: its sockeye trio is lake-type, river/ocean-type, and
**kokanee**, and it excludes kokanee from CU definition explicitly (footnote
19, p. 17), leaving two. A hit in a bibliography is a citation of someone
else's claim, and it is indistinguishable from a real hit until you look at
the page.

<!-- commons-evidence E20 end -->

### 10. The prefix rewrite stands (Brett Johnson, 2026-08-24)

> "Yeah fix that once and be done with it, accepting the ugly diff." — Brett
> Johnson, 2026-08-24 (Q6-5)

The generator fix in `scripts/build_flat_smn_ttl.py` and the resulting
one-time rewrite of `salmon-domain-ontology.ttl` and `docs/smn.ttl` from
`<https://w3id.org/smn/Term>` to `smn:Term` are confirmed rather than reduced
to a narrower fix. Details are in the Neutral consequences below and in
`knowledge/data/builds-and-import-graph.md`.

## Consequences

### Positive

- The label hazards are documented at term level, where a contributor or a
  matcher will encounter them, rather than in an ADR nobody reads at mapping
  time — and, after decision 9b, they are documented on the label that is
  actually hazardous.
- A consumer that maps DFO's `SER` code by string similarity now has a term
  that tells it not to. That is the single highest-value output of this
  change, and it is the one nobody asked for.
- The redundancy finding is resolvable at the source: once `CU_ID` decomposes,
  `LIFE_HISTORY_TYPE` carries no information the CU identifier does not, and
  SPSR can drop it rather than mint a term for it.
- No taxonomic-authority dispute is imported into `smn:`, and the one
  `rdfs:seeAlso` that is asserted was verified to content-negotiate to
  RDF/XML rather than to an HTML page.
- PSC can map to these without restructuring. Its pipeline requires SKOS
  targets — it recorded a rejection of `smn:ObservedRateOrAbundance` as
  `rejected_wrong_kind_and_too_broad` with `native_type: owl:Class` — and
  composes `skos:broadMatch` through documented `skos:broader*` chains, which
  every concept here has. Every concept has exactly one `skos:prefLabel`, one
  `skos:definition`, one `skos:inScheme`, and at most one `skos:broader`,
  which is what PSC's SHACL requires of a mapping target.

### Negative

- Twenty-two new shared terms — 4 schemes, 13 concepts, 5 properties — is the
  largest single admission to the shared layer since the age and year schemes,
  and CONVENTIONS section 1 sets a conservative default of keeping terms in a
  profile first. The count is larger than the first draft's 12 despite dropping
  five species concepts.
- Two levels are more work for a consumer than one flat list: a row that was
  one string becomes a named type plus, if the consumer wants the axes, a
  decomposition lookup.
- `smn:LifeHistoryTypeScheme` holds Sockeye types only, so it is broad in
  definition before it is broad in content — and deliberately stays that way
  until a species' bundle is shown to be stable enough to name.
- Anyone who needs a species **IRI** still has none from `smn:`, and under
  Q6-1 never will. A `dwc:scientificNameID` literal is not a graph node: you
  cannot traverse it, and a consumer wanting to reason over taxonomy must
  bring its own taxon graph and join on the LSID string.
- Species is now asserted on three concepts by repetition. If a fourth Sockeye
  type is minted the literal and the identifier are copied again, and nothing
  in the artifact stops the fourth copy from disagreeing with the first three.
  A validator, not a term, is the answer if that becomes real.
- The `SER` correction makes the vocabulary **less** able to close
  `dfo-salmon-ontology` issue #74 (River Type) cleanly than the first revision claimed: a
  `gcdfo:SER` code has no named type to point at, so the gcdfo work is larger
  than "decompose each code onto one shared term".

### Neutral

- `smn:Life-HistoryCharacteristic` and `smn:Run` are unchanged apart from an
  editorial comment. No released IRI is renamed, retired, or re-typed; the two
  concepts renamed in the first revision (`smn:LakeTypeLifeHistory` →
  `smn:SockeyeLakeTypeLifeHistory`, and its river counterpart) exist only on
  this unmerged branch. The same is true of everything the 2026-08-25 revision
  renames: `smn:hasLifeHistoryType` → `smn:hasLifeHistory`, the two axis
  properties, and the six axis scheme and concept IRIs. **No released IRI is
  touched by any of it**, which is the whole reason these corrections are
  cheap now and would not be after a release.
- Module 07 would go from 10 schemes / 49 concepts to 14 / 62.
  `knowledge/data/owl-skos-conventions-state.md` records the pre-merge figure
  and is updated when and if this merges, not before.
- Module 07 remains free of OWL declarations: the new properties are declared
  in modules 01 and 02 and only *used* on concepts in 07.
- Using `smn:` and `dwc:` in predicate position for the first time exposed a
  reproducibility defect in `scripts/build_flat_smn_ttl.py`: the merged graph
  carried no prefix bindings, so rdflib numbered predicate namespaces `ns1:`,
  `ns2:`, ... in hash-randomized order. One such namespace had been stable by
  luck; two were not, and eight runs of the generator on this branch produced
  four distinct files. Fixed in this change by binding the prefixes the modules
  declare, which also rewrites every `<https://w3id.org/smn/Term>` in the flat
  TTL and `docs/smn.ttl` as `smn:Term`. That is a large, semantically empty
  diff and it is unrelated to the terms proposed here; it is included because
  the proposal is what made the defect live. See
  `knowledge/data/builds-and-import-graph.md`.

> **Split note.** The counts in these consequences are the combined proposal's.
> On module 07, this part and ADR-0004's together take it from 10 schemes and 49
> concepts to 13 and 59; ADR-0006's part adds the fourteenth scheme and three
> more concepts.

## What would have to change downstream

**`gcdfo`** — mint the composite CU species-code vocabulary as a `gcdfo:`
scheme, each code carrying its `skos:notation` and a decomposition onto the
shared terms, **per decision 8's corrected table**. `SER` is the one that needs
care: it decomposes onto `smn:NonLakeRearingHabitat` and the species
annotations only, and must not carry an `exactMatch` or `closeMatch` to
`smn:SockeyeRiverTypeLifeHistory`. `gcdfo:Species` keeps its role as a WSP
output *field* handle. Its scope note asking for taxonomic IRIs is
**satisfied differently than it asks**: under Q6-1 the answer is
`dwc:scientificName` plus a WoRMS `dwc:scientificNameID` on the gcdfo codes
themselves, and there is no IRI to supply. Issue #70 closes by reference to
this ADR; **#68 (Lake Type) can close too**, answered by `smn:SockeyeLakeTypeLifeHistory`; #74 (River Type)
closes only once the `SER` subtlety is carried into the gcdfo code, since
closing it against a single named type would encode the defect this revision
removed. (Issue numbers corrected 2026-09-24 from the hub's S9 record, which checked the issues on 2026-08-18.)

> **Split note.** Issue #70 is the cycle-line request, answered by ADR-0006,
> which also carries the `PKO`/`PKE` half of decision 8's table.

<!-- commons-evidence E21 begin: salmon-domain evidence, not a decision (DFO's LIFE_HISTORY_TYPE labels every SER row River Type); a candidate for salmon-knowledge-commons -->

**`dfo-salmon-ontology` and DFO data stewardship** — the finding in decision 9a
is about DFO's published data, not about this ontology, and it outlives this
PR. DFO's `LIFE_HISTORY_TYPE` column cannot express a life-history type that
DFO's own `SP_QUAL` code admits, so every `SER` row in every downstream extract
is labelled `River Type` regardless of which type it is. Worth raising with the
CU data stewards independently of whether this ADR is accepted.

<!-- commons-evidence E21 end -->

**SPSR** — stop using `smn:Life-HistoryCharacteristic` as a `vocabulary_iri`
for SKOS codes (`spsr-inventory.r:842`); it is an `owl:Class`. Point
life-history codes at `smn:LifeHistoryTypeScheme` and cycle codes at
`smn:CycleLineScheme`. Given the redundancy finding, the better change is to
derive both from `CU_ID` and retire `LIFE_HISTORY_TYPE` — but note that
deriving life-history type from `CU_ID` is **not** correct for `SER`, and the
derivation must yield the rearing-habitat axis value rather than a named type
for those rows.

> **Split note.** `smn:CycleLineScheme` is ADR-0006's.

**PSC** — no change required, and nothing to retract. If PSC wants to map into
these schemes it appends the IRIs to `allowed_object_ids` in
`data/external-sources.json`, adds reviewed rows to
`data/external-mapping-review.csv`, and cuts a release.

## Q6-8 — are the three Sockeye types flat peers?

> **Proposed answer to question 1 (2026-12-22), not part of the original text.** This pull request applies option (b) below: it mints `smn:SockeyeSeaRiverTypeLifeHistory`, "Sea/river-type Sockeye life history", and puts river-type and sea-type under it. Wood et al. (2008) and Holtby and Ciruna (2007, glossary) both name this group, and DFO's code `SER` means exactly it. River-type and sea-type keep their values on both axes; the group has the rearing-habitat value only, so the scheme now says that a type is defined by one or more axis values, not by a combination. Module 07 goes to 14 schemes and 63 concepts, one more than the counts in these ADRs. The first of the two arguments for waiting is weaker than it was: with the proposed answer to question 3 (ADR-0004), a mixed population can carry both values of an axis. The section below is the original text, written before this answer, so "flat siblings", "deliberately left to Brett" and "No `smn:SockeyeSeaRiverTypeLifeHistory` is minted" are no longer current. Merging the pull request that carries this ADR accepts the answer.

This is the one open question that changes what the artifact contains, and it
is deliberately left to Brett. **As proposed, the three types are flat
siblings**, each `skos:broader smn:LifeHistoryType`. That is the status quo
carried forward from the first revision, not a finding — and the evidence
gathered for this revision says it is wrong. What it does **not** say is which
of two replacements is right.

### The evidence, and what it actually says

<!-- commons-evidence E22 begin: salmon-domain evidence, not a decision (sources group sea- and river-type against lake-type as a nesting; the sea/river ecotype); a candidate for salmon-knowledge-commons -->

Every source groups river with sea, against lake. But the grouping is stated as
a **nesting**, not as a pairing, and the difference matters:

- **Wood, Bickham, Nelson, Foote & Patton 2008** (Evolutionary Applications
  1:207–221): *"We consider the river-type form to be a special case of the
  sea-type life history because, by definition, neither sea-type nor
  river-type sockeye rear in lakes."* And then, in the same passage: *"For
  clarity, we will refer to them collectively as the 'sea/river ecotype'."*
  They run three ecotypes: lake, **sea/river**, kokanee.
- **Beacham & Withler 2017** restate it — *"The river-type form has been
  considered to be a special case of the sea-type form"* — and run three
  ecotypes with **no river-type**: sea-type, lake-type, kokanee. "river-type"
  appears 6 times against sea-type's 51, all in the definitional
  introduction.
- **DFO carries two values, not three:** `SEL` and `SER`, the latter glossed
  "River **or Ocean** Type", with Holtby & Ciruna's glossary heading
  *"River/ocean-types of sockeye"*, defined as rearing *"in flowing water
  instead of lakes"* — and assigned by the residual rule in decision 9a item
  7. The lake/non-lake cut is DFO's operative one.
- **NOAA** writes "river/sea-type" in 21 of 37 uses.

**The nesting is a terminological artifact, and the sources themselves fix
it.** Wood et al.'s sentence uses "sea-type" twice in two different senses: the
*broad* sense (anything not rearing in a lake), under which river-type is a
special case, and the *narrow* sense (rears weeks to months, no freshwater
winter), under which river-type is its opposite on the duration axis. That is
the same broad/narrow collapse that makes "ocean-type" unusable in decision 9b,
one species-term over. Wood et al. resolve it by coining a **third name** for
the broad sense — *"For clarity"*, in their words — rather than by nesting one
narrow term under another.

<!-- commons-evidence E22 end -->

This matters for what gets minted, because the literal nested encoding is
**incoherent given what the terms now assert**. `smn:SockeyeRiverTypeLifeHistory`
carries `smn:YearlingFreshwaterResidence`; `smn:SockeyeSeaTypeLifeHistory`
carries `smn:SubyearlingFreshwaterResidence`. Making the first
`skos:broader` the second would say every river-type fish is a sea-type fish
while the two disagree on the axis that defines them. **A `skos:broader` edge
between them would import the very ambiguity the sources coined a term to
escape.**

### What each answer costs, from here

**(a) Flat peers — confirm the status quo. Cost: nothing.** No IRI changes, no
regeneration. Delete the "pending a ruling" clause from
`smn:LifeHistoryType`'s scope note and the scheme is done. Consumers wanting
the sea/river grouping select on
`smn:hasJuvenileRearingHabitat smn:NonLakeRearingHabitat`, which is exact,
already present, and one triple pattern. **The honest argument for (a) is that
the grouping is already derivable and a named concept adds a level to every
query that does not want it.** The honest argument against is that no source
treats these as three coordinate peers, so the artifact would be asserting a
structure nobody uses.

**(b) Mint the group concept — the faithful encoding of the nesting. Cost: one
concept, two edited triples.** Mint
`smn:SockeyeSeaRiverTypeLifeHistory`, prefLabel "Sea/river-type Sockeye life
history" — Wood et al.'s own term, with a citation behind it — give it
`skos:broader smn:LifeHistoryType` and
`smn:hasJuvenileRearingHabitat smn:NonLakeRearingHabitat`, and re-point the
`skos:broader` on `smn:SockeyeRiverTypeLifeHistory` and
`smn:SockeyeSeaTypeLifeHistory` from `smn:LifeHistoryType` to it. Regenerate.
Module 07 goes 14 schemes / 62 concepts to 14 / 63. Consequences:

  - **PSC is unaffected.** Its pipeline composes `skos:broadMatch` through
    `skos:broader*` chains of any depth, and its SHACL requires *at most one*
    `skos:broader` per concept, which a three-level chain still satisfies.
  - **`gcdfo:SER` gains a named target**, which decision 8 says it currently
    lacks — `skos:closeMatch` to `smn:SockeyeSeaRiverTypeLifeHistory` becomes
    the cleanest available statement of what the code means. This argument did
    not exist before the `SER` defect was understood, and it is the strongest
    one for (b).
  - Decision 4's table, the `smn:LifeHistoryType` scope note, and decision 8's
    mapping row are edited to match. Roughly a 40-line ADR diff.

**(b′) The literal nesting — `river skos:broader sea`. Cost: one edited triple,
and a contradiction.** Cheapest of all in triples, and refused above: it
asserts that a yearling migrant is a subyearling migrant. If it is wanted
anyway, the axis assertions on `smn:SockeyeRiverTypeLifeHistory` would have to
be removed, which dismantles decision 4. Recorded so the option is visibly
considered rather than quietly skipped.

### The two things that argue for waiting

1. **Nothing in this vocabulary can say "mixed."** A population that is part
   one type and part another has no representation, and a named group makes
   that gap sharper rather than softer. Holtby & Ciruna (2007, p. 9) refused to
   split chinook CUs by life-history type for exactly this reason — *"many
   populations in Canada are mixtures of the two types"* — and the same
   objection is available against any partition this scheme asserts.
2. **(b) stays exactly as cheap later as it is today**, because no released IRI
   is involved either way, and it becomes easier to justify once `gcdfo`
   actually needs a target for `SER`.

**What is NOT prepared, deliberately.** No `smn:SockeyeSeaRiverTypeLifeHistory`
is minted, commented out, or referenced in the artifact. No mixture model is
proposed. Both are Brett's to call.

## Open questions still for review

1. **Layer.** These are proposed straight into shared `smn:`, not into a
   `smn/profile/<program>/` bridge. The justification is that two independently
   governed organizations (DFO and PSC) can use them, which is PSC's own
   promotion bar — but PSC has not asked for them, so the multi-agency reuse in
   CONVENTIONS section 8 criterion 1 is expected rather than demonstrated.

> **Split note.** Open question 2, the cycle-line scheme's name, is in ADR-0006.

3. **Is `"Ocean Type"` wanted as an `skos:altLabel` at all?** Decision 9b
   carries it because DFO uses it for this concept, flagged ambiguous in the
   scope note. The case against is that an `altLabel` is a matching key and a
   scope note is not, so flagging it in prose does not stop a lexical matcher
   from using it. Dropping it costs one line and loses the ability to find the
   concept from DFO's own word.

**Resolved since the first revision, and recorded here so the review does not
re-litigate them:** species (Q6-1, decision 1); `dwc:scientificName` on a
life-history concept (Q6-2 — *"OK yeah. I guess that makes sense so that it's
clear that some life histories only apply to certain species"*); two axis
properties rather than one generic one (Q6-3, decision 2); whether
`smn:SockeyeSeaTypeLifeHistory` is wanted (Q6-4, decision 6 — and decision 9a
shows it is in the source data after all); the prefix rewrite (Q6-5,
decision 10).

## More Information

### Sources read for the 2026-08-25 revision

<!-- commons-evidence E23 begin: salmon-domain evidence, not a decision (sources read and not read for the 2026-08-25 revision); a candidate for salmon-knowledge-commons -->

Everything in decisions 9 and Q6-8 rests on a source that was retrieved and
read for this revision, not on a report of one. Where that was not possible it
is said so explicitly.

**DFO published data** (all retrieved 2026-08-25 from the *River Type Sockeye
Salmon (Oncorhynchus nerka) Conservation Units, Sites & Status* dataset on
`open.canada.ca`, dataset id `6c8bc9b9-5f99-48fc-bd28-3c0af2ec379e`):

- `Data_Dictionary_CU_EN_FR.xlsx`, sheet `Data_Dictionary_CU_20260210` — the
  `SP_QUAL` gloss *"SER - River or Ocean Type Sockeye Salmon"* and the
  `LIFE_HISTORY_TYPE` value list *"Sockeye Salmon (Lake Type, River Type)"*.
  The same string appears in an archived July-2025 edition of the dictionary,
  so it is not a one-off.
- `CULookuptable_EN.csv`, `SER_CU_SITES_En.csv`, `SER_CU_BOUNDARY_En.csv` —
  `WIDGEON` / `SER-02` and `HARRISON RIVER` / `SER-03`, both `CU_TYPE =
  Current`, among 20 `SER` Conservation Units.
- `REFERENCE INFORMATION_SERiver.docx` — DFO's own reference list for the
  dataset, which names Holtby & Ciruna 2007 as the Conservation Unit
  framework.

**DFO advice and framework documents:**

- Holtby, L.B. and Ciruna, K.A. 2007. *Conservation Units for Pacific Salmon
  under the Wild Salmon Policy.* DFO Can. Sci. Advis. Sec. Res. Doc. 2007/070.
  **Read in full (358 pp.).** Verified in it: "sea-type" occurs exactly once,
  in a reference-list entry (p. 80); "cycle line" occurs zero times; the
  **Broodline** glossary entry (printed p. 328); the sockeye trio at §9.2 and the
  glossary heading *"River/ocean-types of sockeye"*; the 50-ha residual rule;
  footnote 27, on a genetic sample (see decision 9a item 7); and the chinook non-split at p. 9.
- DFO Can. Sci. Advis. Sec. **Sci. Advis. Rep. 2022/003.** *Recovery Potential
  Assessment for Fraser River Sockeye Salmon (Oncorhynchus nerka) — Nine
  Designatable Units — Part 2.* **Read.** The DU24 Widgeon-RT disavowal, in
  both the life-history section and Sources of Uncertainty.
- DFO Can. Sci. Advis. Sec. Res. Doc. **2017/074** (broad "ocean-type", p. 3:
  *"River-type is synonymous with ocean-type"*) and **2023/003** (narrow
  "ocean-type", p. 5). The pair is the evidence that the label is ambiguous
  in current DFO usage.

**Literature:**

- Gilbert, C.H. 1913. *Age at maturity of the Pacific coast salmon of the
  genus Oncorhynchus.* Bulletin of the United States Bureau of Fisheries
  32:1–22. **Read, and cross-checked against an independent OCR of the same
  volume**; both give the same counts ("sea type" ×19, "stream type" ×16,
  "lake type"/"river type" ×0). Note that two citations for this paper are in
  circulation — the U.S. Bulletin version above, and a British Columbia
  Commissioner of Fisheries reprint (1912 report, pp. 57–70). Only the
  Bulletin version was read.
- Wood, C.C., Riddell, B.E., and Rutherford, D.T. 1987. Can. Spec. Publ. Fish.
  Aquat. Sci. 96:12–24 — the paper that establishes the sea-type/river-type/
  lake-type *labels*.
- Wood, C.C., Bickham, J.W., Nelson, R.J., Foote, C.J., and Patton, J.C. 2008.
  *Recurrent evolution of life history ecotypes in sockeye salmon.*
  Evolutionary Applications 1:207–221. **Read.** The "sea/river ecotype"
  coinage and the special-case sentence.
- Beacham, T.D. and Withler, R.E. 2017. *Population structure of sea-type and
  lake-type sockeye salmon and kokanee in the Fraser River and Columbia River
  drainages.* PLOS ONE 12(9):e0183713. **Read.** The freshwater-annulus
  discriminator; Harrison and Widgeon Slough as the sea-type populations; and
  that both sea-type and river-type juveniles rear in river habitats.
- Semko 1954 (translated 1960) — the origin of "river-type", cited via Wood et
  al. 1987 and 2008, **not read**.
- Healey, M.C. 1991. *Life history of chinook salmon (Oncorhynchus
  tshawytscha).* In Groot, C. and Margolis, L. (eds.), *Pacific Salmon Life
  Histories*, UBC Press. **Read** (p. 314 for the ocean-type/sea-type gloss;
  also the source for tactical versus race-defining variation and the
  Sacramento winter run).
- Burgner, R.L. 1991. *Life history of sockeye salmon (Oncorhynchus nerka).*
  In the same volume, pp. 3–117. **NOT read** — paywalled. It is the customary
  citation for lake-type, recorded as such on one term and relied on nowhere.
  The first draft cited it for sea-type and for both axes; see decision 9c.
- Waples, R.S., Teel, D.J., Myers, J.M., and Marshall, A.R. 2004.
  *Life-history divergence in Chinook salmon: historic contingency and
  parallel evolution.* Evolution. Moran, P., Teel, D.J., Banks, M.A., et al.
  2013. *Divergent life-history races do not represent Chinook salmon
  coast-wide.* Canadian Journal of Fisheries and Aquatic Sciences.
- Rieman, B.E. and McIntyre, J.D. 1993. *Demographic and habitat requirements
  for conservation of bull trout.* USDA Forest Service GTR INT-302 — the
  potamodromous vocabulary refused in the rearing-habitat scope note.
- Pavey et al. 2010 (TAFS 139:1584–1594) — records the **inverted** attribution
  of "sea-type" to Semko and "river-type" to Gilbert. Noted as contested on
  `smn:SockeyeRiverTypeLifeHistory` rather than silently resolved.

**Identifier checks, by request rather than by report:**

- WoRMS, 2026-08-25: AphiaID 254569, *Oncorhynchus nerka* (Walbaum, 1792),
  `status: accepted`, LSID `urn:lsid:marinespecies.org:taxname:254569`. Under
  `Accept: application/rdf+xml` the taxon page redirects to
  `authority/metadata.php?lsid=…` and returns `application/rdf+xml`.
- NCBI Taxonomy OBO PURL, 2026-08-17: `text/html` under `text/turtle`,
  `application/rdf+xml`, and `application/ld+json` alike. This is the contrast
  that admits the WoRMS link and excluded the NCBI ones.

<!-- commons-evidence E23 end -->

### Rulings recorded in this ADR

- **2026-08-17 (Brett Johnson):** steelhead is in scope; life-history type is
  asserted at CU / population / stock level and not for individual fish; a
  species reference, if needed later, belongs in `smn` and never in `gcdfo`.
- **2026-08-24/25 (Brett Johnson):** Q6-1 species as literal + WoRMS ID, no
  minted species concepts or classes (decision 1); Q6-2 keep
  `dwc:scientificName` on life-history concepts (decision 1); Q6-3
  `hasLifeHistory` plus two specific axis properties (decision 2); Q6-4 mint
  from the source vocabulary always (decision 6, and `CONVENTIONS.md` §8b);
  Q6-5 the prefix rewrite stands (decision 10). **Q6-8 is not ruled.**

### Other evidence

<!-- commons-evidence E24 begin: salmon-domain evidence, not a decision (evidence pass on the gcdfo issues; CU individuation counts); a candidate for salmon-knowledge-commons -->

- `dfo-salmon-ontology` issues #68, #74, #70 (evidence pass 2026-08-16);
  taxonomic-authority and life-history literature review 2026-08-17.
- Source code list: SPSR data dictionary crosswalk, `demo_cu`/`CU_ID` notes
  column. CU individuation counts (19 `PKO` CUs, 13 current `PKE` CUs plus the
  Fraser even-year bin `PKE-9005`, which DFO marks "Not a CU"; no sockeye CU split by line)
  from the DFO Conservation Unit tables; no public source gives Fraser Pink's `Cyclic` value.

<!-- commons-evidence E24 end -->

## Related

- [ADR-0002](0002-year-age-basis-dimensions-and-abundance.md) — the
  orthogonal-schemes precedent, and the mint-from-evidence consequence that
  decision 6 scopes rather than reverses.
- `CONVENTIONS.md` **section 8b**, *Vocabulary extent — mint from the source
  vocabulary*, which decision 6 adds and which has reach beyond this ADR: it
  also governs `PKE` and the Pacific Fishery Management Area subareas. Cite it
  rather than re-deriving the argument.
- `CONVENTIONS.md` sections 2, 3, 4, 8, 10, and 11.
- `knowledge/data/builds-and-import-graph.md` — the flat-TTL determinism
  defect and its retirement condition (decision 10).
