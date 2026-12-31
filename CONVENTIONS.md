# Conventions

This document defines how we model shared salmon semantics versus agency/profile-specific vocabularies.

## 1) Goal

Build a **shared interoperability layer** that supports precise cross-agency integration while still allowing each organization to maintain local policy/program vocabularies.

Conservative default: **if unsure, keep terms in a profile ontology first**. Promote to shared only when reuse is clear.

## 2) Layered model (authoritative)

### Layer A — Shared OWL semantic core (`smn:`)

Use for cross-agency concepts with stable semantics and reusable logical structure.

Examples:
- biological entities (`Population`, `Deme`)
- reusable monitoring/measurement semantics (`SurveyEvent`, `EscapementEstimate`)
- reusable quantitative semantics (`ExploitationRate`)

### Layer B — Shared SKOS interoperability layer (`smn:`)

A **small curated SKOS layer** for truly cross-agency controlled vocabularies.

Use for:
- shared codelists that are expected to be reused by multiple organizations
- concept labels/definitions that support operational data harmonization

### Layer C — Agency/profile ontologies (organization namespaces)

Use for policy/program-specific vocabularies that should remain local, including one-off project terms, local method taxonomies, and governance interpretation layers.

Examples:
- named policy schemes and statuses that are not broadly governed across agencies
- organization-specific method taxonomies and quality bins

A profile can start in a local namespace (recommended default), and only later be promoted to a shared collaboration namespace such as `https://w3id.org/smn/profile/<program>/` if needed for cross-organization reuse.
See [AGENTS.md](AGENTS.md) for the rule on when agents may mint and merge harness profile concepts.

## 2b) Profile publishing progression (practical)

Use this decision path to reduce namespace burden while still allowing formal semantics:

1. **Private/local draft (fastest):** define terms in your project repo or package as a simple TTL file.
   - No public namespace commitment required.
   - Link terms to shared anchors with provisional mappings for testing/integration.
2. **Project bridge (shared in collaboration):** if multiple teams need shared access, publish a profile artifact under `https://w3id.org/smn/profile/<program>/` only for bridge terms that are actively co-owned.
   - This is a *collaboration artifact*, not a guarantee of long-term canonical shared meaning.
   - Keep detailed provenance + mapping rationale in the profile module.
3. **Shared namespace promotion:** only move terms into `smn:` when reuse is stable across multiple agencies and semantics are policy-neutral.

### Layer D — Mapping/bridge artifacts

Machine-readable mappings that connect profile terms to shared domain terms.

Use these to support ingestion, search, and migration without collapsing distinct semantics.

## 3) OWL vs SKOS modeling rules

### Use OWL classes/properties when:
1. You need formal logical structure (subclass/property reasoning, restrictions, constraints).
2. The term represents a durable domain concept rather than a codelist entry.
3. Integration pipelines need deterministic canonicalization.

### Use SKOS concepts/schemes when:
1. You are modeling code values, method bins, status categories, or policy vocabulary.
2. Label hierarchy and human interpretation are primary.
3. Local governance of terms is expected to evolve quickly.

### Dual representation rule

A concept may exist as both OWL and SKOS **only with separate IRIs** and explicit mapping.

### Instance-typing rule (2026-08-13)

A SKOS concept MAY additionally be asserted an **instance** of a thin OWL
class — for example a method concept typed `sosa:Procedure` so that
`sosa:usedProcedure` remains type-correct. This is instance typing, not the
class/concept punning the dual-representation rule forbids: the IRI is never
both an `owl:Class` and a `skos:Concept`. This is the mechanism behind the
methods-as-SKOS migration and the statistical-modifier scheme (concepts
instance-typed `iadopt:StatisticalModifier`).

## 4) IRI strategy

1. Shared terms use `smn:` IRIs.
2. Default for local/project ontologies: use organization-owned namespaces first.
3. Optional collaboration publishing: `https://w3id.org/smn/profile/<program>/` only for curated bridge artifacts.
4. Do not overload a single IRI with incompatible roles.
5. OWL class IRIs and SKOS concept IRIs must remain distinct where both are needed.

### Profile artifact rule for publication

- **If terms are only for one team/project:** keep them in a local namespace.
- **If terms are needed across a specific collaborating group:** use the `smn/profile/<program>/` pattern as an agreed-on bridge container.
- **If terms are intended for broad cross-organization reuse:** propose promotion to shared `smn:` after evidence review.

## 5) Mapping strength policy

Choose a predicate by the kinds of resources it relates before comparing
evidence strengths. The OWL predicates below express class, property, or
identity-level commitments. SKOS semantic relations, including every SKOS
mapping predicate, have `skos:Concept` at both ends by entailment (SKOS
Reference S19–S22, S39–S42); a SKOS mapping on a class does not weaken an OWL
claim, it adds class/concept punning. In the published shared ontology, use an OWL axiom
only when its logical commitment is reviewed. Use `rdfs:seeAlso` for an
advisory class cross-reference, and keep SKOS mappings for concepts.

Within those kind-correct choices, treat mapping predicates as different
evidence strengths:

### Tier 1 (strict / automation-safe)
- `owl:equivalentClass`
- `owl:equivalentProperty`
- `owl:sameAs`
- `rdfs:subClassOf`
- `rdfs:subPropertyOf`

### Tier 2 (strong concept-to-concept)
- `skos:exactMatch`

### Tier 3 (advisory concept-to-concept)
- `skos:closeMatch`
- `skos:broadMatch`
- `skos:narrowMatch`
- `skos:relatedMatch`

Operational rule: Tier 3 links should not auto-canonicalize data into the production graph without review/promotion.
`rdfs:seeAlso` is a non-logical annotation, not a fourth mapping tier. It
retains a candidate pointer without encoding equivalence or direction.

## 5b) Mapping placement and coherence rules (2026-08-13)

These close the policy gaps the alignment pass found (findings F1/F2/F5/F7).

1. **One strongest mapping per pair.** A subject–object pair carries mapping
   predicates from exactly one tier. The single documented exception is the
   promotion-staging pattern: `alignment-main` may hold an advisory class
   annotation while `alignment-research` holds a stronger class candidate for
   the same pair; concept mappings may stage only between concepts. Nothing
   else may duplicate a pair across tiers, and
   never within one module. The overlays, the views and the case-study files follow section 5 as the default build does: a link to a class is `rdfs:seeAlso`, and a SKOS mapping joins two concepts. The first comment in `scripts/verify_mapping_policy.py` says which of these files CI checks.
2. **Foreign-subject axioms live only in alignment modules.** Logical axioms
   (`rdfs:subClassOf`, `rdfs:subPropertyOf`, `owl:equivalent*`, instance-level
   property assertions) whose **subject** is a term smn does not own are
   permitted only in `alignment-upper`, `alignment-main`, and
   `alignment-research`, each as a reviewed editorial commitment with a
   rationale comment. Core modules (01–07) and views never state them.
   Bare declaration stubs (`ex:Term a owl:Class .`) and documentation
   annotations (`rdfs:comment`, `rdfs:seeAlso`) are allowed anywhere.
3. **Import upstream alignments; do not restate them.** Where an upstream
   body publishes the alignment (e.g. the W3C SOSA–PROV alignment),
   `alignment-upper` imports it. Restating upstream axioms locally is how
   mirrors drift.
4. **Views are axiom-light.** The metamodel views are teaching surfaces:
   smn-/smnv-owned subjects only, advisory links at most, plus `subPropertyOf`
   bridges from `smnv:` properties to their native upstream counterparts.
5. **Reasoner-clean invariant.** The merged closure (smn + its imports +
   gcdfo) must stay OWL-consistent with zero unsatisfiable classes, and no
   IRI may be typed both `owl:Class` and `skos:Concept` anywhere in it.
   A DL-profile gate does not catch class-as-individual modelling mistakes
   (legal punning). Current gates cover narrower surfaces: `make
   verify-reasoner` merges the catalog-resolved smn default build but is not
   in `make test`; `scripts/verify_mapping_policy.py` checks that no
   IRI is typed both as a class or property and as a SKOS concept or scheme in
   any Turtle file under `ontology/`, and SKOS links on classes in every
   build file in `ontology/` and in every module and view.
   Two checks of `dfo-salmon-ontology` test this rule on smn and gcdfo together, and its CI runs both: `make check-modules` fails on an IRI that is both a class or property and a SKOS concept, and `make observed-target` fails on a class that is both an observed value and a target or limit. In CI they read the smn commit that gcdfo pins; to test a change here first, run `make compose-flat-ttl`, then run them in a checkout of `dfo-salmon-ontology` with `SMN_FLAT_TTL` set to the absolute path of the root `salmon-domain-ontology.ttl`. If no file is at that path, they do not stop: they read the pinned commit, and the output says so. Three more of its checks read both files, so run them too when a change here removes or retires a term: `make declared-terms` fails when a gcdfo shape, example or query names an smn term that is gone or retired, `make released-terms` fails when a gcdfo term sends its readers to such a term, and `make competency-questions` fails when one of its questions finds no answer. Its `make term-kinds` reads the gcdfo file only. CI in neither repository looks for an unsatisfiable class in the merged closure. Do not read a green local gate as proof of the wider invariant.
6. **One name per term, and only for terms we own (2026-08-16).** A subject
   carries at most one `rdfs:label` and one `skos:prefLabel` per language tag
   in every build closure, and where both are present they agree exactly —
   differing by case or whitespace alone is a defect, not a variant. Genuine
   synonyms are `skos:altLabel`; a capitalisation of the preferred label is
   not a synonym. smn never asserts `rdfs:label`, `skos:prefLabel`, or
   `skos:altLabel` on a foreign-namespace subject at all: declaring the term
   and annotating it with `rdfs:comment` is in scope, renaming it is rule 3's
   restatement problem in lexical form.

   No two shared `smn:` terms in one build have the same label, and a difference in case or spaces, in the case of a language tag, or between `en`, `en-CA` and no language tag, does not count. A retired term may keep the label that its replacement also has. A profile term may have the label of the shared term that it maps to (section 6), or of a term of another profile, because it keeps the words of its agency.

   The reason is downstream, not aesthetic. Given two equally-valid English
   labels for one subject a renderer must pick one, and nothing obliges it to
   pick the same one twice — so its output changes between runs with no
   semantic change behind it. That is what OWL2VOWL did to
   dfo-salmon-ontology's docs pipeline, which pinned to `skos:prefLabel` to
   work around it (its ADR-007). Enforced by
   `scripts/verify_mapping_policy.py` (checks 4 and 5), which carries the
   condition that would retire it.

7. **An asserted superclass names something (2026-09-15).** Every IRI a module
   asserts as the object of `rdfs:subClassOf` is **declared**: some file in
   `ontology/modules/` or `ontology/imports/` carries `rdf:type owl:Class`,
   `rdf:type rdfs:Class`, or `rdf:type owl:DeprecatedClass` for it. Either a
   vendored import or a bare declaration stub satisfies this — rule 2 permits
   a stub anywhere, so the cheap remedy is always available and the rule costs
   nothing to keep. Built-in classes of OWL and RDFS are outside it, being
   defined by their specifications rather than by anything shipped here.

   **Appearing as the object of `rdfs:subClassOf` is not itself a
   declaration.** That is the whole content of the rule: without it, every
   assertion vacuously justifies its own target.

   **The reasoner does not enforce this and cannot be asked to.** ELK reads an
   un-axiomatised IRI as a class about which nothing is known, so nothing is
   entailed, nothing contradicts, and `make verify-reasoner` passes — verified
   2026-09-15 by running the gate against a deliberately broken module and
   watching ELK report the closure consistent with zero unsatisfiable classes.
   A reasoner asks whether the axioms contradict each other; this rule asks
   whether a name refers to anything. Enforced by
   `scripts/verify_superclass_declarations.py`, which runs in `make test` and
   carries its own retirement condition.

   SOSA, PROV-O, Darwin Core, I-ADOPT, gcdfo and `smn:` names must exist in every position, also as the datatype of a value, and not only as a superclass. `scripts/verify_foreign_names.py`, in `make test`, compares the outside names with copies of the owners' files in `ontology/imports/` (for gcdfo, a list of names), and the `smn:` names in every Turtle file under `ontology/` with the names that the modules declare. It also fails on `smn:`, `gcdfo:` or `iadopt:` with the name left off. It does not look up the addresses of modules, profiles, views and examples (`https://w3id.org/smn/profile/` and so on). OBO and QUDT names have no list yet. A wrong name of these kinds passes. The same check fails when a prefix has two addresses in the files under `ontology/` (without `ontology/imports/`), or when two addresses differ only in `http` or `https`, in `www`, or in the `/` or `#` at the end, because no name below a wrong address is looked up. A prefix such as `ex:` may have two addresses when each of them is one of a single module, profile, view, example or shape file, a GitHub page or `example.org`.

## 6) Profile-to-domain bridge pattern

When a profile concept corresponds to a shared domain **concept**:

1. Keep the profile concept in profile namespace.
2. Link it to shared domain semantics using mapping predicates.
3. Prefer `skos:exactMatch` only when semantics are truly equivalent.
4. Use `skos:closeMatch`/`broadMatch` as provisional concept-to-concept links.
5. Attach provenance and reviewer metadata for each bridge.

If the shared target is an OWL class, use an annotation such as `rdfs:seeAlso`
until an explicit class-level commitment is reviewed; a SKOS relation to it
would entail that the class is also a SKOS concept.

Example (conceptual):
- `profile:SomeMethodConcept skos:closeMatch smn:EnumerationMethod .`
- `profile:SomeMethodConcept prov:wasDerivedFrom <source-doc> .`

## 7) LLM-assisted integration policy

LLMs may propose mappings, but production integration must follow approval gates.

### Required output from mapping assistants
1. proposed shared target
2. mapping predicate suggestion
3. confidence score
4. rationale text
5. recommended action (`accept`, `review`, `defer`, `new-term-request`)

### Ingestion gate

Only approved mappings (Tier 1/2 or explicitly promoted Tier 3) materialize into canonical graph integration transforms.

## 8) Shared-term admission policy

Expert judgment is allowed, but conservative.

Promotion to shared should include:
1. expected multi-agency reuse
2. semantic stability across contexts
3. non-reliance on agency-specific policy interpretation
4. practical integration benefit

If any criterion is weak, keep term in profile and map to shared anchors.

## 8b) Vocabulary extent — mint from the source vocabulary (2026-08-24)

Section 8 decides **whether** a vocabulary belongs in the shared layer. This
section decides **how much of it** to mint once that answer is yes.

> "Mint from the source vocabulary always." — Brett Johnson, 2026-08-24.

Take the enumeration the source publishes, not the values a particular extract
happens to contain. A concept documented by the source vocabulary is minted
whether or not the dataset in hand exercises it. Cite this section rather than
re-deriving the argument.

Taking the enumeration means accounting for every value in it. Mint the value, or say in a scope note why it is not minted: it is a composite code to split, it belongs to another layer, or it is outside the scheme's scope.

The reasoning, kept because it is what makes the rule hold rather than an
appeal to the ruling:

- A vocabulary minted from observed values matches one snapshot, and must be
  extended the first time an unremarkable, already-documented case appears.
  Each such extension is a version bump, a re-pin, and a mapping review for
  every downstream consumer.
- Absence from an extract is a property of the extract. It is not evidence
  about the code system, and the shared layer describes the code system.
- The gap is silent in the direction that matters: a consumer meeting an
  undocumented value cannot tell whether the vocabulary omits it deliberately
  or has not caught up.

**Scope.** This governs closed, enumerated code lists and named typologies —
where the source itself publishes the value set. It does **not** license
minting an open, unbounded value space in full: ADR-0002 mints age-class
values 1 through 7 as evidenced, and that stands, because integer ages are not
an enumeration anyone publishes the end of. Where the source enumerates its
own values, take the enumeration; where it does not, mint as evidenced.

**Applications on record.** `smn:EvenYearCycleLine`, for DFO's even-year Pink
code `PKE`, which the motivating SPSR extract contains no row of;
`smn:SockeyeSeaTypeLifeHistory`, which the source vocabulary documents and the
extract's coded column cannot express (ADR-0005); and Pacific Fishery
Management Area subareas, where every subarea that Schedule 2 of the Pacific
Fishery Management Area Regulations, 2007 (SOR/2007-77) names is minted, in
gcdfo (its ADR-009), rather than only the subareas a given catch extract touches.

## 9) Versioning and transition

Current posture:
1. migration mode can use direct replacement for alpha transitions when risk is low, but never to give an address a new meaning
2. publish machine-readable old→new mapping for each migration wave
3. maintain explicit migration notes per release in `docs/migrations/`, not in the release folder, and list in them each corrected parent, domain or range
4. endpoint cutover timing may be deferred until profile/shared boundary stabilizes
5. to retire a released term, follow the pattern below and do not delete it. If it must be removed or change kind instead, record that in a row of `ontology/released-term-changes.csv`, under the version of the next release; `make verify-released-terms`, in `make test`, fails until one of the two is done

### When a meaning changes

An address keeps its meaning. A new meaning gets a new address, and the old term stays, marked as replaced. If a definition described the intended meaning wrongly, correct it at the same address and say in the pull request and in `knowledge/log.md` what was wrong. A corrected parent, domain or range for the same meaning keeps the address and is listed in the release. That list is in the migration notes of the release (point 3 above).

Mark the old term as the pattern below says. Its pointer to the new term is `rdfs:seeAlso`, because the meaning is not the same. For the same reason, leave `new_iri` empty in its row of `docs/migrations/smn-internal-renames.csv`, and name the new term in the notes.

No check compares a definition with the released one, so a changed meaning can pass: `make verify-released-terms` compares only presence and kind.

### Pattern for a retired term (ruled by Brett Johnson, 2026-12-24)

1. Keep the term in its module with the same IRI, kind, label and parents, and mark it `owl:deprecated true`.
2. Point to the term to use now: `dcterms:isReplacedBy` only when the meaning is the same, otherwise `rdfs:seeAlso`. Point to a term, and not to a namespace (`smn:` with the name left off), an ontology, a module or a file (`<>`).
3. Put the notice in a note, never in the definition: `rdfs:comment` for an OWL term, `skos:note` for a SKOS term. It begins with "Deprecated." and says which term to use, or that there is none.
4. Keep a sourced definition if the term has one. A term with no recorded meaning gets the notice only: do not write a definition for a term that nobody may use. `make verify-term-definitions` accepts a deprecated term with a notice and no definition, and fails on any term, defined or not, that has only one of the mark and the notice. It also fails on a retired term with neither of the two links of point 2, on such a link to an `smn:` term that is retired too, and on a `dcterms:isReplacedBy` to an address that is no term. An outside address counts as no term only when a file under `ontology/` has a prefix for it or declares it as an ontology, when it ends with `#`, or when a module uses a name below it; if such an address is a term, give it a type in an alignment module. Any `rdfs:seeAlso` to an outside address passes, also an old link to a web page, so check yourself that it leads to the term to use. It has no exception yet for a retired term that nothing replaces, because no such term exists today.
5. Add a row to `docs/migrations/smn-internal-renames.csv`, with an empty `new_iri` when no term has the same meaning.

## 10) Term annotation completeness and rendering

This section is canonical for the annotation fields that make shared terms complete and render well in generated docs.

### Shared OWL terms (classes + properties)

Required:
- `rdfs:label "Human Name"@en`
- `iao:0000115 "1–2 sentence definition."@en`
- for a new term, the source of its definition: `dcterms:source` or `iao:0000119`, as [Source of a definition](#source-of-a-definition) says
- `rdfs:isDefinedBy <https://w3id.org/smn>`

Use `rdfs:comment` only for editorial notes, migration notes, scope notes, maintainer guidance, or the notice of a retired term (section 9). Do **not** use `rdfs:comment` as the primary definition field for OWL terms.

### Shared SKOS concepts and schemes

Required:
- `skos:prefLabel "Human Name"@en`
- `skos:definition "1–2 sentence definition."@en`
- for a new term, the source of its definition: `dcterms:source` or `iao:0000119`, as [Source of a definition](#source-of-a-definition) says
- `rdfs:isDefinedBy <https://w3id.org/smn>`

Concepts should include `skos:inScheme :SchemeName`.

### Source of a definition

A new term has at least one of these three:
- `dcterms:source <https://example.org/source>`, with an address that contains the meaning. `iao:0000119 "Citation text here."@en` can give the citation beside it.
- `iao:0000119` that says that the definition was written here and names the decision record, for example `iao:0000119 "Definition written for the Salmon Domain Ontology; see docs/adr/0005."@en`.
- `iao:0000119` with the full citation of a printed work that has no web address: the authors, the year, the title, the publisher and the page of the definition, for example `iao:0000119 "Author, A. 1991. Title of the book. Publisher, City, p. 12."@en`.

A copy of the term in smn or gcdfo is not a source. If none of the forms is possible, for example for a definition that only gcdfo has, do not add the term yet and ask in the pull request. A term that was here before this rule gets a source when one is found.

A retired term is the one exception to the lists above: with its notice it may have no definition (section 9).

`make verify-term-definitions`, in `make test`, fails on a term that has no definition, unless the term is retired or has a row in `ontology/definition-exemptions.csv`. No check requires the source of a shared term yet.

### At most one of each

A term has at most one definition per language, counting `obo:IAO_0000115` and `skos:definition` together, one `rdfs:domain` and one `rdfs:range`. Two ranges do not mean "one or the other": they mean that every value is both. To allow either, name one parent class or one `owl:unionOf`. No parent link makes a loop, and `skos:broader` stays inside one scheme. `make verify-term-structure`, in `make test`, checks this.

### Backfilling migrated terms

When a shared `smn:` term comes from another ontology or profile, now or before:
1. reuse the existing definition/provenance text exactly where possible
2. do **not** invent new IRIs, sources, or definitions during migration cleanup
3. if a field cannot be filled from existing written material, leave the term unresolved and track it in `docs/annotation-gap-ledger.md` for follow-up

A term that moves here now is also a new term. Rule 3 is not enough for it: it needs the source of its definition.

### Rendering rule of thumb

If you care how WIDOCO/docs render, put the definition on the term itself using `iao:0000115` (OWL) or `skos:definition` (SKOS), keep `rdfs:isDefinedBy` present, and attach provenance directly to that same term.

## 11) Current boundary decisions (working set)

### Keep in shared domain (current)
1. `Stock`
2. `IndicatorRiver`
3. core biological and measurement semantics that are policy-neutral

### Keep in profile layer (current)
1. WSP-specific status and confidence schemes/concepts
2. Enumeration method scheme (organization/program-specific)
3. Estimate method scheme (organization/program-specific)
4. Benchmark level scheme (organization/program-specific)
5. Policy framework scheme terms that are organization-specific
6. Estimate type and downgrade-criteria schemes/concepts

These decisions are revisited only with explicit governance review and evidence.

## 12) Year, age, abundance, and method composition

Keep these roles separate:

1. **Basis concept:** a SKOS value describing why a coordinate has its biological or assessment meaning, such as `BroodYearBasis` or `AgeAtReturnBasis`.
2. **Dimension property:** an RDF/table property carrying a row-varying coordinate, such as `smn:broodYear` with an `xsd:gYear` value.
3. **Coordinate value:** the literal or code at one observation, such as `"2020"^^xsd:gYear` or `smn:AgeClassValue4`.
4. **Notation:** the declared encoding convention needed to parse a source value, such as Gilbert–Rich notation.
5. **Procedure:** the method used to determine or estimate a result, represented with `sosa:Procedure` and linked from an observation with `sosa:usedProcedure`.

Operational rules:

- Never reuse one IRI as both a basis concept and a dimension property.
- Calendar representation is not a biological year basis.
- A row-varying year or age coordinate is a data dimension, not a fixed constraint on the entire measure column.
- A fixed basis, notation, or age component may qualify a standalone I-ADOPT variable description when useful, but the canonical data-shape binding remains explicit.
- A group summary may name a method from any agency's list, not only from `smn:MethodScheme`, and it need not be a counting method (ruled by Brett Johnson, 2026-12-24). The value is typed `sosa:Procedure`, or an entry above it on a `skos:broader` path is; `ontology/shapes/method-shapes.ttl` tests this.
- Use `smn:Abundance` for the reusable measured characteristic. State absolute/relative status, estimate semantics, units, statistical modifiers, contexts, and procedures separately.
- Keep compound dataset variables in profile/project SKOS, optionally typed as I-ADOPT variables. Promote only atomic, demonstrably reusable semantics to shared OWL.
- Mixed-grain tables must bind each measure to the dimensions that actually vary for it; row membership alone is insufficient.

See `docs/adr/0002-year-age-basis-dimensions-and-abundance.md` and `ontology/examples/fraser-stock-recruit-year-age.ttl` for the normative decision and a non-normative example.
