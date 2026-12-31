# Tech Debt Log

This file tracks technical debt with rationale, impact, and remediation notes. Keep it current as debt is identified, addressed, or becomes obsolete.

## Active Technical Debt

### 2026-12-22 — Two undeclared foreign class IRIs the superclass check does not see

**Description**: `make verify-superclass-declarations` checks `rdfs:subClassOf` objects only, and it reads all modules together rather than one build at a time. Four IRIs got past it, and two are left:

| IRI | Where | Why the check misses it |
|---|---|---|
| `obo:IAO_0000104` | `rdfs:range` in `alignment-research.ttl` | not in superclass position |
| `dwc:MaterialEntity` | `rdfs:domain` in `alignment-research.ttl` | not in superclass position |

**Update 2026-12-25**: module 06 now declares the other two, `iadopt:Entity` and `time:Instant`. The two that are left are only in the research build. `skos:Concept`, the range of four `smn:` properties in every build, also has no declaration in `ontology/`. Nobody has decided if it needs one.

**Impact**: Low. A consumer resolving one of the two gets no declaration back.

**Remediation**: one declaration stub each, or a check per build and per position.

**Status**: Active

### 2026-03-15 — WIDOCO changelog rendering errors on complex restrictions

**Description**: `docs-widoco` can emit `OntologyDifferencesRenderer` errors for several `SubClassOf` restrictions whose fillers are property restrictions rather than OWL classes in import chain assertions.

**Rationale**: This currently does not fail generation, but it degrades changelog readability and creates recurring false signals in CI logs.

**Update 2026-12-30**: `scripts/postprocess_widoco_html.py` removes the empty items that these errors left on the page. The entry of such a term still does not say what changed, and the errors are still in the build log.

**Impact**:
- **Severity**: Low
- **Affected Areas**: changelog artifact and release-note quality
- **User Impact**: no functional breakage; reduced trust in automatically generated release diffs
- **Maintenance Cost**: ongoing log triage

**Remediation**:
- **Effort Estimate**: Medium
- **Approach**: keep changelog generation off by default or post-filter known-safe warnings once WIDOCO behavior is updated
- **Prerequisites**: decision whether changelog is required for this ontology's release rhythm
- **Risk**: low to medium

**Status**: Active

**Related Issues/PRs**:
- `Makefile`
- `docs/context/widoco.md`

## Resolved Technical Debt

### 2026-09-15 — Nine asserted superclass IRIs were neither declared nor vendored

**Resolved Date**: 2026-12-22
**Resolution**: B-107 replaced `sosa:Property`, a wrong term, with `sosa:ObservableProperty`. B-158 resolved the other eight as ruled on 2026-09-16: declaration stubs in module 06 for the six `obo:` and `geosparql:` IRIs, and the TDWG term documents for `dwc:Event` and `dwc:Organism` vendored under `ontology/imports/`. `make test` now runs the full `verify-superclass-declarations` check.
**Lessons Learned**: the reasoner stays green over an undeclared superclass, so a name that refers to nothing needs its own check.

### 2026-03-15 — External SOSA/DWC protocol bridge no longer emits docs-refresh serialization noise

**Resolved Date**: 2026-03-15
**Resolution**: replaced the `sosa:ObservingProcedure owl:equivalentClass dwc:Protocol` axiom in `ontology/modules/06-data-interoperability.ttl` with a documentation-level bridge (`rdfs:comment` + `rdfs:seeAlso` to `dwc:protocol` and `dwcdp:Protocol`). `make docs-refresh` now completes without the previous ROBOT conversion warning.
**Update 2026-12-24**: neither target and not even the subject was a term that its owner publishes. The bridge now goes from `sosa:Procedure` to `dwc:Protocol`, a Darwin Core class since 2026-05-26, and `dwc:samplingProtocol`. `make verify-foreign-names` checks this.
**Lessons Learned**: publication-oriented interoperability hints belong in documentation-level or annotation-level bridges unless both sides are clean OWL classes with compatible semantics.

### 2026-03-15 — Migration scaffolding for build/verify docs path is in place

**Resolved Date**: 2026-03-15
**Resolution**: build flow now has scripted split-module composition + flat TTL generation for deterministic source updates before docs refresh.
**Lessons Learned**: explicit composition scripts lower the risk of manual drift when the case-study modules are touched.
