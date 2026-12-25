# Migration and cutover docs

## Core migration artifacts

- `gcdfo-to-salmon-wave1.csv` — machine-readable old->new IRI map with migration status
- `gcdfo-to-salmon-year-age.csv` — machine-readable DFO->SMN migration map for year-basis concepts and promoted age vocabularies
- `smn-internal-renames.csv` — machine-readable old->new IRI map for `smn:` terms that were renamed, changed kind or were retired, with the reason for each; `new_iri` is empty for a retired term that has no exact replacement
- `changes-since-0.0.5.md` — what changed for a user since the last release: retired terms, changed kinds, corrected parents, domains and labels. Rename it after the next release when you make that release, and start a new one
- `year-age-basis-abundance-change-note.md` — `0.0.2` change note, modeling boundaries, and downstream migration guidance
- `wave1-term-inventory.md` — migrated vs deferred scope summary
- `rda-graph-concept-coverage.md` — RDA juvenile-condition graph coverage and bridge additions
- `nceas-salmon-comparison-and-alignment-note.md` — practical compare/contrast note and first-pass alignment posture for SMN vs NCEAS/DataONE SALMON
- `../publishing/namespace-decision.md` — canonical namespace decision + freeze rule before broad downstream cutover
- `../publishing/w3id-request-payload.md` — W3ID registration payload/template

## Phase 2 cutover operations

- `phase2-boundary-rules.md` — authoritative shared/profile boundary contract
- `phase2-adoption-checklist.md` — maintainer + downstream consumer adoption checklist
- `phase2-cutover-execution-runbook.md` — cutover timing, owner assignments, rollback triggers/procedure
- `phase2-downstream-smoke-run-templates.md` — concrete DFO + SPSR smoke-run templates and evidence format
- `phase2-dfo-live-smoke-runbook.md` — DFO provider-verification note template that supersedes the fictional final live-smoke gate and points route-contract evidence at merged SPSR PR #247
- `phase2-tier3-mapping-triage.md` — explicit Tier-3 mapping dispositions for production canonicalization policy
- `phase2-release-readiness-dfo-spsr.md` — release-readiness notes and current blockers for DFO/SPSR
