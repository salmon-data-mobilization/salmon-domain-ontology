ROBOT_VERSION := 1.9.8
ROBOT_JAR := tools/robot.jar
ROBOT_URL := https://github.com/ontodev/robot/releases/download/v$(ROBOT_VERSION)/robot.jar
WIDOCO_VERSION := 1.4.25
WIDOCO_JAR := tools/widoco.jar
WIDOCO_URL := https://github.com/dgarijo/Widoco/releases/download/v$(WIDOCO_VERSION)/widoco-$(WIDOCO_VERSION)-jar-with-dependencies_JDK-17.jar
ONTOLOGY_TTL := ontology/salmon-domain-ontology.ttl
FLAT_TTL := salmon-domain-ontology.ttl
COMPOSE_FLAT_TTL := $(FLAT_TTL)
WIDOCO_INPUT := release/tmp/widoco-input.ttl
PROFILE_QUESTIONS ?= ../smn-data-graph/competency/questions

.PHONY: verify-profile-rules test-profile-rules

.PHONY: help install-robot install-widoco check-robot check-widoco compose-case-study-modules compose-flat-ttl docs-widoco-input verify-ontology-parse verify-year-age-semantic-contract verify-term-definitions verify-released-terms verify-value-list-shapes verify-flat-ttl verify-doc-term-anchors verify-doc-version-metadata verify-superclass-declarations verify-source-commits test ci verify-generated-artifacts docs-widoco docs-serializations docs-postprocess docs-refresh snapshot-release release-snapshot release

help:
	@echo "Salmon Domain Ontology build targets"
	@echo "  install-robot    Download ROBOT JAR into tools/"
	@echo "  install-widoco   Download WIDOCO JAR into tools/"
	@echo "  compose-case-study-modules  Recompose split case-study profile modules"
	@echo "  compose-flat-ttl  Build flattened read-only root TTL from source imports"
	@echo "  docs-widoco-input Build the root-ontology-only input used by WIDOCO"
	@echo "  verify-ontology-parse  Parse all ontology Turtle files with rdflib"
	@echo "  verify-foreign-names  Fail on an undeclared smn name, a SOSA, PROV-O, Darwin Core, I-ADOPT or gcdfo name that its owner does not publish, or a prefix with two addresses"
	@echo "  verify-foreign-kinds  Fail on a SOSA, PROV-O, Darwin Core or I-ADOPT name that is used as another kind of term than its owner publishes, such as a class as a property, or a literal as the value of an object property"
	@echo "  verify-profile-rules  Check harness modules (PROFILE_QUESTIONS: pinned graph question directory)"
	@echo "  test-profile-rules  Exercise the profile verifier's invented fixtures"
	@echo "  verify-year-age-semantic-contract  Verify year, age, abundance, and example semantics"
	@echo "  verify-term-definitions  Fail on a local term with no definition, unless it is retired with a notice or has an exemption row, and on a retired term that has no dcterms:isReplacedBy or rdfs:seeAlso, or has one that ends on a retired smn term, or a dcterms:isReplacedBy to an address that is no term"
	@echo "  verify-released-terms  Fail on a released term that is gone or changed kind and has no recorded change"
	@echo "  verify-release-checksums  Fail on a release folder whose MANIFEST.sha256 is missing or disagrees with its files"
	@echo "  verify-mapping-policy  Fail on a misplaced or double mapping, a class or property that is also a SKOS concept, a SKOS link on a class, a label on an outside term, a second label on a term, a label that two shared smn terms have, or an import that the catalog finds in the wrong file"
	@echo "  verify-value-list-shapes  Fail on a value from outside the concept scheme that its property names"
	@echo "  verify-quantity-parents  Fail on a class that is defined as a quantity and sits under a process"
	@echo "  verify-questions  Fail when the default build gives another answer to one of three questions about kinds"
	@echo "  verify-flat-ttl  Verify committed flat TTL is in sync with source"
	@echo "  verify-term-structure  Fail on a second definition, domain or range, a loop, or a broader link into another scheme"
	@echo "  verify-doc-term-anchors  Verify WIDOCO HTML exposes stable #/Term anchors and the unknown-term message"
	@echo "  verify-doc-version-metadata  Verify the prior version and the version address, and that WIDOCO HTML exposes ontology version metadata"
	@echo "  verify-superclass-declarations  Fail on an asserted superclass IRI that nothing declares"
	@echo "  verify-source-commits  Fail on a source link that still has the all-zero placeholder commit"
	@echo "  verify-reasoner  Fail on a contradiction in the default build (first proves that the reasoner reports three known-bad classes)"
	@echo "  test            Run the fast validation bundle"
	@echo "  ci              Run the full local CI bundle (docs refresh + validation)"
	@echo "  verify-generated-artifacts  Rebuild publication artifacts and fail if git shows drift"
	@echo "  docs-widoco      Regenerate WIDOCO HTML docs into docs/"
	@echo "  docs-serializations Regenerate docs/smn.{ttl,owl,jsonld}"
	@echo "  docs-postprocess Apply project-specific WIDOCO HTML cleanup"
	@echo "  docs-refresh     Run full docs refresh pipeline"
	@echo "  snapshot-release VERSION=X.Y.Z   Write immutable docs/releases/X.Y.Z/ assets from current docs/"
	@echo "  release-snapshot VERSION=X.Y.Z   Refresh docs and write immutable docs/releases/X.Y.Z/ assets"
	@echo "  release VERSION=X.Y.Z [PRIOR_VERSION=A.B.C]  Update release metadata, rebuild, validate, and write the immutable snapshot"

install-robot:
	@echo "Downloading ROBOT..."
	@mkdir -p tools
	@if command -v curl >/dev/null 2>&1; then \
		curl -fL --retry 3 --retry-delay 2 $(ROBOT_URL) -o $(ROBOT_JAR); \
	elif command -v wget >/dev/null 2>&1; then \
		wget -O $(ROBOT_JAR) $(ROBOT_URL); \
	else \
		echo "Neither curl nor wget is available; please install one to fetch ROBOT."; \
		exit 1; \
	fi
	@echo "ROBOT installed at $(ROBOT_JAR)"

install-widoco:
	@echo "Downloading WIDOCO..."
	@mkdir -p tools
	@if command -v curl >/dev/null 2>&1; then \
		curl -fL --retry 3 --retry-delay 2 $(WIDOCO_URL) -o $(WIDOCO_JAR); \
	elif command -v wget >/dev/null 2>&1; then \
		wget -O $(WIDOCO_JAR) $(WIDOCO_URL); \
	else \
		echo "Neither curl nor wget is available; please install one to fetch WIDOCO."; \
		exit 1; \
	fi
	@echo "WIDOCO installed at $(WIDOCO_JAR)"

check-robot:
	@if [ ! -f "$(ROBOT_JAR)" ]; then \
		echo "ROBOT not found at $(ROBOT_JAR). Run 'make install-robot' first."; \
		exit 1; \
	fi
	@if ! command -v java >/dev/null 2>&1; then \
		echo "Java runtime not found. Install Java 17+ to run ROBOT."; \
		exit 1; \
	fi

check-widoco:
	@if [ ! -f "$(WIDOCO_JAR)" ]; then \
		echo "WIDOCO not found at $(WIDOCO_JAR). Run 'make install-widoco' first."; \
		exit 1; \
	fi
	@if ! command -v java >/dev/null 2>&1; then \
		echo "Java runtime not found. Install Java 17+ to run WIDOCO."; \
		exit 1; \
	fi

compose-case-study-modules:
	@echo "Rebuilding split case-study module 09 from fragments..."
	@python3 scripts/build_rda_case_study_modules.py

compose-flat-ttl:
	@echo "Building flattened root TTL: $(COMPOSE_FLAT_TTL)"
	@python3 scripts/build_flat_smn_ttl.py --source $(ONTOLOGY_TTL) --output $(COMPOSE_FLAT_TTL)

docs-widoco-input: compose-flat-ttl
	@echo "Building WIDOCO input: $(WIDOCO_INPUT)"
	@python3 scripts/build_widoco_input.py --input $(COMPOSE_FLAT_TTL) --output $(WIDOCO_INPUT)

verify-ontology-parse:
	@python3 scripts/verify_ontology_parse.py

.PHONY: verify-foreign-names
verify-foreign-names:
	@python3 scripts/verify_foreign_names.py

test: verify-foreign-names

.PHONY: verify-foreign-kinds
verify-foreign-kinds:
	@python3 scripts/verify_foreign_kinds.py

test: verify-foreign-kinds

verify-profile-rules:
	@python3 -I scripts/verify_profile_rules.py --questions "$(PROFILE_QUESTIONS)"

test-profile-rules:
	@python3 -I scripts/profile-rule-fixtures/check.py
	@python3 -I scripts/profile-rule-fixtures/check_register_pin.py

verify-year-age-semantic-contract:
	@python3 scripts/verify_year_age_semantic_contract.py

verify-term-definitions:
	@python3 scripts/verify_term_definitions.py

verify-released-terms:
	@python3 scripts/verify_released_terms.py

.PHONY: verify-release-checksums
verify-release-checksums:
	@python3 scripts/verify_release_checksums.py

test: verify-release-checksums

verify-case-study-modules:
	@python3 scripts/build_rda_case_study_modules.py --check

verify-mapping-policy:
	@python3 scripts/verify_mapping_policy.py

.PHONY: verify-term-structure
verify-term-structure:
	@python3 scripts/verify_term_structure.py

test: verify-term-structure

verify-method-shapes:
	@python3 scripts/verify_method_shapes.py

verify-value-list-shapes:
	@python3 scripts/verify_value_list_shapes.py

.PHONY: verify-quantity-parents
verify-quantity-parents:
	@python3 scripts/verify_quantity_parents.py

test: verify-quantity-parents

.PHONY: verify-questions
verify-questions:
	@python3 scripts/verify_questions.py

test: verify-questions

# The reasoner first gets a file of classes that must not be possible, and it must name
# each of them. The names are tested and not only the exit code, because a missing file
# or a Java error also gives a failure. Without this step the gate stays green when the
# statements that let it fail are deleted.
KNOWN_BAD_CLASSES := PopulationAndPlace PopulationAndStratum ObservedAndTarget

.PHONY: verify-reasoner
verify-reasoner: check-robot
	@echo "Running ELK reasoner over the modular build with the known-bad classes added..."
	@out=$$(java -jar $(ROBOT_JAR) merge --catalog ontology/catalog-v001.xml --input $(ONTOLOGY_TTL) \
	  --input scripts/reasoner-known-bad.ttl reason --reasoner ELK 2>&1); \
	found=0; missed=; \
	for name in $(KNOWN_BAD_CLASSES); do \
	  if echo "$$out" | grep -qx ".*unsatisfiable: https://example.org/reasoner-known-bad#$$name"; then \
	    found=$$((found + 1)); \
	  else \
	    missed="$$missed $$name"; \
	  fi; \
	done; \
	if [ "$$found" -eq 0 ] || [ -n "$$missed" ]; then \
	  echo "$$out"; \
	  echo "The reasoner reported $$found of the $(words $(KNOWN_BAD_CLASSES)) known-bad classes. Not reported:$$missed."; \
	  echo "The output of ROBOT is above. If it says that the ontology is inconsistent, look for an individual in two classes that cannot share a member."; \
	  echo "If it shows no error, or names only some of the classes, a statement in module 01 or 03 that two classes cannot share a member is gone."; \
	  exit 1; \
	fi; \
	echo "The reasoner reported all $$found known-bad classes."
	@echo "Running ELK reasoner over the modular build (catalog-resolved imports)..."
	@tmp=$$(mktemp -u).ttl; \
	java -jar $(ROBOT_JAR) merge --catalog ontology/catalog-v001.xml --input $(ONTOLOGY_TTL) \
	  reason --reasoner ELK --output $$tmp && rm -f $$tmp
	@echo "Reasoner gate passed: consistent, no unsatisfiable classes."

verify-flat-ttl:
	@tmp=$$(mktemp); \
	python3 scripts/build_flat_smn_ttl.py --source $(ONTOLOGY_TTL) --output $$tmp; \
	if ! cmp -s $(COMPOSE_FLAT_TTL) $$tmp; then \
		echo "Flat TTL is out of sync. Run 'make compose-flat-ttl' and commit the generated file."; \
		rm -f $$tmp; \
		exit 1; \
	fi; \
	rm -f $$tmp
	@echo "Flat TTL is up-to-date."

verify-doc-term-anchors:
	@python3 scripts/verify_widoco_term_anchors.py

verify-doc-version-metadata:
	@python3 scripts/verify_widoco_version_metadata.py

# Fails on any superclass IRI asserted in ontology/modules/ that neither those
# modules nor a vendored import declares. The reasoner gate does not cover this.
verify-superclass-declarations:
	@python3 scripts/verify_superclass_declarations.py

# A dcterms:source link to a commons card names the commit it was read at. While
# that card is unmerged, a branch may hold the all-zero commit in its place. The
# link is dead until it is replaced, and w3id.org serves the modules from main, so
# CI runs this check as its own step and both release targets need it. It is not in
# `make test`, so the rest of a branch can be checked while it waits for a card.
# grep exits 0 on a match, 1 on none and 2 on an error, and only 1 passes.
verify-source-commits:
	@hits=$$(grep -rnoE '0{40}[^>]*' ontology); \
	case $$? in \
	  0) echo "Source links with the all-zero placeholder commit:"; echo "$$hits"; \
	     echo "Replace it with the commit that has the card, then run: make ci"; exit 1;; \
	  1) echo "Source commits verified: no placeholder commit under ontology/.";; \
	  *) echo "Could not search ontology/ for the placeholder commit."; exit 1;; \
	esac

test: verify-ontology-parse verify-case-study-modules verify-year-age-semantic-contract verify-term-definitions verify-released-terms verify-mapping-policy verify-method-shapes verify-value-list-shapes verify-superclass-declarations verify-flat-ttl verify-doc-term-anchors verify-doc-version-metadata
	@echo "Validation bundle completed."

ci: docs-refresh test
	@echo "CI bundle completed."

verify-generated-artifacts: ci
	@if ! git diff --quiet -- docs/ $(COMPOSE_FLAT_TTL); then \
		echo "Generated publication artifacts are out of date."; \
		echo "Run: make ci"; \
		echo "and commit the regenerated docs/ files."; \
		git --no-pager diff -- docs/ $(COMPOSE_FLAT_TTL); \
		exit 1; \
	fi
	@echo "Generated publication artifacts are synchronized."

# WIDOCO also writes readme.md, the manual of the tool. It is not a document of this
# repository, so it is not copied into docs/.
docs-widoco: compose-case-study-modules docs-widoco-input check-widoco
	@echo "Regenerating WIDOCO docs..."
	@OUT="release/tmp/widoco"; \
	rm -rf "$$OUT"; \
	mkdir -p "$$OUT"; \
	java -jar $(WIDOCO_JAR) \
		-ontFile $(WIDOCO_INPUT) \
		-outFolder "$$OUT" \
		-uniteSections \
		-rewriteAll \
		-noPlaceHolderText; \
	if [ -f "$$OUT/index-en.html" ] && [ ! -f "$$OUT/index.html" ]; then \
		cp "$$OUT/index-en.html" "$$OUT/index.html"; \
	fi; \
	mkdir -p docs; \
	rsync -a --exclude "/ontology.*" --exclude "/readme.md" "$$OUT/" docs/; \
	rm -f docs/ontology.jsonld docs/ontology.nt docs/ontology.owl docs/ontology.ttl; \
	rm -rf "$$OUT"
	@echo "WIDOCO regenerated into docs/"

docs-serializations: compose-case-study-modules compose-flat-ttl check-robot
	@echo "Regenerating docs/ downloadable serializations..."
	@mkdir -p docs
	@java -jar $(ROBOT_JAR) convert --input $(COMPOSE_FLAT_TTL) --output docs/smn.ttl
	@java -jar $(ROBOT_JAR) convert --input $(COMPOSE_FLAT_TTL) --output docs/smn.owl
	@python3 scripts/convert_ttl_to_jsonld.py $(COMPOSE_FLAT_TTL) docs/smn.jsonld
	@echo "Wrote docs/smn.ttl, docs/smn.owl, docs/smn.jsonld"

docs-postprocess:
	@echo "Applying project-specific WIDOCO post-processing..."
	@python3 scripts/postprocess_widoco_html.py
	@echo "WIDOCO post-processing complete."

docs-refresh: compose-flat-ttl docs-widoco docs-serializations docs-postprocess
	@echo "Docs refresh complete."

snapshot-release: verify-source-commits
	@if [ -z "$(VERSION)" ]; then \
		echo "VERSION is required (e.g., make snapshot-release VERSION=0.0.1)"; \
		exit 1; \
	fi
	@DEST="docs/releases/$(VERSION)"; \
	if [ -d "$$DEST" ] && [ "$(FORCE)" != "1" ]; then \
		echo "Snapshot already exists: $$DEST (set FORCE=1 to overwrite)"; \
		exit 1; \
	fi; \
	mkdir -p "$$DEST"; \
	cp docs/smn.ttl "$$DEST/smn.ttl"; \
	cp docs/smn.owl "$$DEST/smn.owl"; \
	cp docs/smn.jsonld "$$DEST/smn.jsonld"; \
	printf '%s\n' \
		'<!DOCTYPE html>' \
		'<html lang="en">' \
		'<head>' \
		'  <meta charset="UTF-8" />' \
		'  <meta name="viewport" content="width=device-width, initial-scale=1" />' \
		'  <link rel="canonical" href="https://w3id.org/smn/$(VERSION)" />' \
		'  <title>Salmon Domain Ontology - Version $(VERSION)</title>' \
		'</head>' \
		'<body>' \
		'  <main>' \
		'    <h1>Salmon Domain Ontology - Version $(VERSION)</h1>' \
		'    <p>This is an immutable release snapshot hosted from GitHub Pages.</p>' \
		'    <h2>Download</h2>' \
		'    <ul>' \
		'      <li><a href="smn.ttl">Turtle (TTL)</a></li>' \
		'      <li><a href="smn.owl">RDF/XML (OWL)</a></li>' \
		'      <li><a href="smn.jsonld">JSON-LD</a></li>' \
		'    </ul>' \
		'    <h2>Links</h2>' \
		'    <ul>' \
		'      <li>Latest documentation: <a href="https://w3id.org/smn">https://w3id.org/smn</a></li>' \
		'      <li>Repository: <a href="https://github.com/salmon-data-mobilization/salmon-domain-ontology">https://github.com/salmon-data-mobilization/salmon-domain-ontology</a></li>' \
		'    </ul>' \
		'  </main>' \
		'</body>' \
		'</html>' \
		> "$$DEST/index.html"
	@if command -v sha256sum >/dev/null 2>&1; then sum="sha256sum"; else sum="shasum -a 256"; fi; \
	cd "docs/releases/$(VERSION)" && $$sum smn.ttl smn.owl smn.jsonld > MANIFEST.sha256
	@echo "Wrote snapshot: docs/releases/$(VERSION)/ (index.html + smn.{ttl,owl,jsonld} + MANIFEST.sha256)"

release-snapshot: docs-refresh snapshot-release

release: verify-source-commits
	@if [ -z "$(VERSION)" ]; then \
		echo "VERSION is required (e.g., make release VERSION=0.0.1)"; \
		exit 1; \
	fi
	@args="--version $(VERSION)"; \
	if [ -n "$(PRIOR_VERSION)" ]; then args="$$args --prior-version $(PRIOR_VERSION)"; fi; \
	python3 scripts/update_root_release_metadata.py $$args
	@$(MAKE) ci
	@$(MAKE) snapshot-release VERSION=$(VERSION) FORCE=$(FORCE)
	@echo "Release $(VERSION) prepared."
