# Entrypoints (What Is Actually Used?)

Purpose: keep one short, reliable map of what starts the ontology builds, what is wired in, and where to edit things.

## Run (human-facing)

- Start command(s): none; this repo ships ontology artifacts and docs, not a running app/service.
- Local URL(s): none.
- Required environment variables (names only, no secrets): none for normal doc/ontology work.

## Build

- Install the Python packages of the checks and the docs build, in the versions that CI uses: `pip install -r scripts/requirements.txt`
- Canonical release path: `make release VERSION=X.Y.Z`. First bring the change note in `docs/migrations/` up to date (`docs/context/widoco.md`)
- Canonical publication refresh: `make docs-refresh`
- Compose split case-study fragments: `make compose-case-study-modules`
- Rebuild flattened master TTL: `make compose-flat-ttl`
- Build the root-ontology-only WIDOCO input: `make docs-widoco-input`
- Verify flat TTL is up-to-date: `make verify-flat-ttl`
- Verify ontology Turtle parses cleanly: `make verify-ontology-parse`
- Verify every SOSA, PROV-O, Darwin Core, I-ADOPT and gcdfo name in use is one that its owner publishes, and every `smn:` name is declared, except the module, profile, view and example addresses, which are not looked up. It also verifies that each prefix has one address in all the files, except a prefix such as `ex:` for the addresses of single files, and that no address has two spellings, such as `http` and `https`: `make verify-foreign-names`
- Verify no SOSA, PROV-O or I-ADOPT name, and neither `dwc:Event` nor `dwc:Organism`, is used as another kind of term than its owner publishes (a class, a property for links, a property for literal values), in the positions that the script names: `make verify-foreign-kinds`
- Verify year/age/abundance semantic contracts and the mixed-grain example: `make verify-year-age-semantic-contract`
- Verify every local term has a definition, is retired with a notice, or has a row in `ontology/definition-exemptions.csv` (a file that exists only while it has rows) naming the item that will define or retire it, and that each retired term has `dcterms:isReplacedBy` or `rdfs:seeAlso` and none that ends on a retired `smn:` term, and no `dcterms:isReplacedBy` to an address that is no term: `make verify-term-definitions`
- Verify no released term is gone or changed kind without a row in `ontology/released-term-changes.csv`: `make verify-released-terms`
- Verify each release folder has a `MANIFEST.sha256` that agrees with its files: `make verify-release-checksums`
- Released files stay as they are: a step in `.github/workflows/ci.yml` rejects a pull request that changes, renames or deletes an `smn.*` file or `MANIFEST.sha256` in a release folder that the base commit has. It has no make target. A new folder passes, and so does a change of `index.html`.
- Verify the mapping rules in `CONVENTIONS.md` section 5b: where statements about outside terms are, one mapping strength for each pair, no term that is both a class or property and a SKOS concept, one label for each term, no label that two shared `smn:` terms have, no SKOS link on a class, and no import that `ontology/catalog-v001.xml` finds in another file than the one that declares it: `make verify-mapping-policy`
- Verify each property that names one concept scheme takes its values from it, with the SHACL shapes in `ontology/shapes/value-list-shapes.ttl`: `make verify-value-list-shapes`
- Verify no class that is defined as a quantity (a number, a rate, a proportion) sits under a process: `make verify-quantity-parents`
- Verify the default build gives the exact expected names for three questions (kinds of salmon entity, kinds of abundance, kinds of measured data): `make verify-questions`
- Verify WIDOCO term anchors stay stable, and that both pages have the unknown-term message: `make verify-doc-term-anchors`
- Verify every term has at most one definition per language, one domain and one range, and that no parent link makes a loop or leaves its scheme: `make verify-term-structure`
- Verify `owl:versionIRI` ends with the version and `owl:priorVersion` names the newest release below it, in the source and in `docs/smn.ttl`, that the two files have the same version and one `owl:Ontology` each, and that WIDOCO version metadata renders from source: `make verify-doc-version-metadata`
- Verify every asserted superclass IRI is declared or vendored: `make verify-superclass-declarations`
- Verify no source link still has the all-zero placeholder commit (its own step in CI, and needed by both release targets, but not in `make test`): `make verify-source-commits`
- Verify the default build has no contradiction, after ROBOT reports the three known-bad classes in `scripts/reasoner-known-bad.ttl` (a CI job of its own, not in `make test`; needs Java and `make install-robot`): `make verify-reasoner`
- Run the fast validation bundle: `make test`
- Run the full local CI bundle: `make ci`
- CI drift gate for generated artifacts: `make verify-generated-artifacts`
- WIDOCO only: `make docs-widoco`
- Serializations only: `make docs-serializations`
- Immutable release snapshot from current docs: `make snapshot-release VERSION=X.Y.Z`
- Immutable release snapshot with refresh: `make release-snapshot VERSION=X.Y.Z`
- Main deliverables:
  - `ontology/salmon-domain-ontology-integration-harness.ttl` — optional core + project profile; edit `ontology/modules/10-integration-harness.ttl`; test with `make test` and the pinned graph competency register.
  - `ontology/salmon-domain-ontology.ttl` - primary modular build
  - `ontology/salmon-domain-ontology-research.ttl` - research overlay build
  - `ontology/salmon-domain-ontology-rda-case-study.ttl` - case-study/profile-bridge build (working integration pilot, profile-scoped by default)
  - `salmon-domain-ontology.ttl` - generated flattened, import-free master TTL artifact for one-file consumers
  - `docs/index.html` - latest generated HTML docs
  - `docs/smn.ttl` / `docs/smn.owl` / `docs/smn.jsonld` - latest downloadable serializations
  - `docs/releases/<version>/` - immutable release snapshot surface, with the checksums of its three data files in `MANIFEST.sha256`; a data package cites a release and not the latest files (`README.md`, "Which file to use")
  - `ontology/views/salmon-data-metamodel.ttl` - optional non-normative metamodel view (not part of default imports)
  - `ontology/examples/fraser-stock-recruit-year-age.ttl` - non-normative Data Cube/SOSA competency example (not part of default imports)

## Test

- Test command(s):
  - Parse all ontology Turtle files:
    ```bash
    make verify-ontology-parse
    ```
  - Verify every SOSA, PROV-O, Darwin Core, I-ADOPT and gcdfo name in use exists in the vendored copy or list of its owner's names, and every `smn:` name under `ontology/` is declared, except the module, profile, view and example addresses, and each prefix has one address:
    ```bash
    make verify-foreign-names
    ```
  - Verify no SOSA, PROV-O, Darwin Core or I-ADOPT name is used as another kind of term than the vendored copy of its owner's file says. It prints how many names have no kind there:
    ```bash
    make verify-foreign-kinds
    ```
  - Rebuild and verify the flat master artifact does not drift:
    ```bash
    make verify-flat-ttl
    ```
  - Verify year-basis, age-axis, abundance, mapping, and worked-example contracts:
    ```bash
    make verify-year-age-semantic-contract
    ```
  - Verify every local `smn:` term has a definition, a notice that retires it, or an exemption row that is not stale, and that each retired term has `dcterms:isReplacedBy` or `rdfs:seeAlso` and none that ends on a retired `smn:` term:
    ```bash
    make verify-term-definitions
    ```
  - Verify every `smn:` term in `docs/releases/` is still in the default build with the same kind, or has a recorded change:
    ```bash
    make verify-released-terms
    ```
  - Verify each folder in `docs/releases/` has a `MANIFEST.sha256` that lists its files with their checksums:
    ```bash
    make verify-release-checksums
    ```
  - Verify the mapping, kind and label rules of `CONVENTIONS.md` section 5b:
    ```bash
    make verify-mapping-policy
    ```
  - Verify the value list shapes report every value from the wrong scheme, and run them over the ontology's own statements:
    ```bash
    make verify-value-list-shapes
    ```
  - Verify no class that is defined as a quantity sits under a process:
    ```bash
    make verify-quantity-parents
    ```
  - Verify the default build gives the exact expected names for three questions about kinds:
    ```bash
    make verify-questions
    ```
  - Verify documented `smn:` terms still expose stable WIDOCO `#/Term` anchors, and that both pages have the message for a name that is not a term:
    ```bash
    make verify-doc-term-anchors
    ```
  - Verify no term has a second definition, domain or range, no hierarchy has a loop, and no `skos:broader` link goes into another scheme:
    ```bash
    make verify-term-structure
    ```
  - Verify `owl:versionIRI` is `https://w3id.org/smn/` and the version, and `owl:priorVersion` names the newest release in `docs/releases/` below it, in the source and in `docs/smn.ttl`, with the same version and one `owl:Ontology` in each, and the generated WIDOCO HTML still exposes ontology release metadata:
    ```bash
    make verify-doc-version-metadata
    ```
  - Verify no module asserts a superclass IRI that nothing declares or vendors.
    The reasoner gate does **not** cover this: ELK reads an un-axiomatised IRI
    as a class about which nothing is known, so the closure stays consistent
    and `make verify-reasoner` passes over the defect.
    ```bash
    make verify-superclass-declarations
    ```
  - Run the full fast validation bundle:
    ```bash
    make test
    ```
  - Regenerate fixture smoke evidence when the migration/evidence helper changes:
    ```bash
    python3 docs/migrations/evidence/run_phase2_smoke_fixture_checks.py
    ```
- Fastest smoke test: `make test` after any ontology/doc refresh.

## App Entry Points / Wiring

- Main entry file(s):
  - `knowledge/index.md` (OKF knowledge bundle: verified repo knowledge for agents/maintainers)
  - `ontology/salmon-domain-ontology.ttl`
  - `ontology/salmon-domain-ontology-research.ttl`
  - `ontology/salmon-domain-ontology-rda-case-study.ttl`
  - `salmon-domain-ontology.ttl` (generated, flattened one-file artifact)
- Routes / handlers / commands:
  - No app routes.
  - Publication-routing source of truth lives in:
    - `docs/publishing/namespace-decision.md`
    - `docs/publishing/w3id-request-payload.md`
    - `docs/publishing/w3id-smn-draft/.htaccess` (current live root + SemVer contract mirror)
    - `docs/publishing/w3id-term-dereference-draft/.htaccess` (term-path human-dereferencing contract now live upstream)
- Background jobs (if any): none.

## UI Styling

- Canonical styling system (repo-majority): not applicable.
- Style entry files / patterns: not applicable.
- Design tokens / CSS variables live in: not applicable.
- Inline styles policy: not applicable.

## Canonical Implementations (Per Feature)

- Shared ontology core -> `ontology/salmon-domain-ontology.ttl` importing modules `01`-`07` plus `ontology/modules/alignment-main.ttl` and `ontology/modules/alignment-upper.ttl`
- Flattened one-file build artifact -> `salmon-domain-ontology.ttl` (auto-generated from the canonical core source)
- WIDOCO docs input -> `release/tmp/widoco-input.ttl` (auto-generated from the flattened artifact with only the root ontology declaration retained)
- Research alignment overlay -> `ontology/salmon-domain-ontology-research.ttl` + `ontology/modules/alignment-research.ttl`
- Case-study/profile bridges -> `ontology/salmon-domain-ontology-rda-case-study.ttl` + modules `08` and `09` (RDA juvenile-condition pilot, explicit manual-to-automation mapping reference)
  - `08` and `09` are assembled from split files under `ontology/case-studies/rda-juvenile-condition/`.

- Optional metamodel view surface -> `ontology/views/salmon-data-metamodel.ttl` + supporting files under `ontology/views/` (kept out of the shared-core import spine by default)
- Year/age competency example -> `ontology/examples/fraser-stock-recruit-year-age.ttl` (non-normative and deliberately not imported)
- Closed proposal of `smn:SpawnerAbundance` and `smn:UnspawnedEggAdjustment` -> `docs/proposals/2026-10-28-efs-bridge/README.md`. It has the decision on both terms, what would change it, and a link to the deleted draft files. Neither term was minted.

- `https://w3id.org/smn` root, release, and canonical term-path routes are live via W3ID publication config; the term-dereferencing contract is mirrored under `docs/publishing/w3id-term-dereference-draft/`
- Modeling rules and boundary decisions -> `CONVENTIONS.md` + `docs/migrations/phase2-boundary-rules.md`
- Verified repo knowledge (import graph, conventions state, cross-vocabulary alignment) -> `knowledge/` OKF bundle; validate from `psc-data-systems` with `uv run psc-okf check <abs-path>/knowledge --tier capture`
- Migration/cutover status and evidence -> `docs/migrations/README.md` + `docs/migrations/phase2-*.md` + `docs/migrations/evidence/`
- Namespace/publication posture -> `docs/publishing/namespace-decision.md` + `docs/publishing/w3id-request-payload.md`

## What to read before editing

- Changing ontology terms/modules/build imports:
  - `knowledge/index.md` (verified findings that constrain conventions work)
  - `CONVENTIONS.md`
  - `ontology/modules/README.md`
  - `ontology/views/README.md` (if you are touching the optional metamodel view layer)
  - the relevant module(s) under `ontology/modules/`
- Changing migration/cutover docs:
  - `docs/migrations/README.md`
  - `docs/migrations/phase2-adoption-checklist.md`
  - `docs/migrations/phase2-cutover-execution-runbook.md`
  - `docs/migrations/phase2-tier3-mapping-triage.md`
- Changing namespace/publication docs:
  - `docs/context/widoco.md`
  - `docs/publishing/namespace-decision.md`
  - `docs/publishing/w3id-request-payload.md`
  - `docs/publishing/evidence/2026-03-13-w3id-live-redirect-check.md`
