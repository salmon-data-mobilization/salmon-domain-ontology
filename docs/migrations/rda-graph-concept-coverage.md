# RDA graph concept coverage (juvenile-condition case study)

## Source artifacts

- GraphML: `mapping-neville-observation.graphml`
  - Drive: <https://drive.google.com/file/d/1-WPKX6XwDiyLGZGT-bcF36N4ankpNi1o/view>
- Context doc: "Juvenile Salmon Condition Case-Study Description"
  - <https://docs.google.com/document/d/1myb-EsbtiJS7-x5wyuzMT9anrQyFC6zELy-WwykChRE/edit>
- Data decomposition folder:
  - <https://drive.google.com/drive/folders/1lM-qrgRib_vob-YEYzpqYqGCG_xBwo1V>

## Coverage result

The yEd graph contains 37 `smn:` node labels. After this pass, all 37 are represented in the Salmon Domain Ontology codebase as shared terms or profile bridges.

## Shared-layer additions made in this pass

Added to `ontology/modules/02-observation-measurement.ttl`:

1. `smn:EnumerationMethod` (OWL class)
2. `smn:NCBITaxon_8018` (OWL class proxy linked to `obo:NCBITaxon_8018`)
3. `smn:orbitalLength`
4. `smn:standardLength`
5. `smn:totalLength`
6. Taxonomy bridge axiom: `obo:NCBITaxon_8018 rdfs:subClassOf obo:NCBITaxon_8015`

Update, 2026-12-24: `smn:NCBITaxon_8018` and `smn:orbitalLength` are deprecated ([`smn-internal-renames.csv`](smn-internal-renames.csv) says what to use instead), and the bridge axiom is removed. A record names its species with `smn:observedTaxonSpecies` and the record in an outside list.

## Profile-bridge additions from graph and decomposition source terms

Added modules:

1. `ontology/modules/08-rda-case-study-profile-bridges.ttl` (Hakai bridge terms from graph)
2. `ontology/modules/09-rda-neville-decomposition-profile-bridges.ttl` (Neville decomposition bridge terms)

Mapped Hakai source terms to shared `smn:` terms using conservative `skos:closeMatch` links:

1. `hakai:Fork_Length_Measurement_Method` -> `smn:FishForkLengthMeasurementMethod`
2. `hakai:fork_length_measurement_field_method` -> `smn:ForkLengthMeasurementFieldMethod`
3. `hakai:fork_length_measurement_lab_method` -> `smn:ForkLengthMeasurementLabMethod`
4. `hakai:Fork_Length_Field_Measurement` -> `smn:ForkLengthMeasurement`
5. `hakai:Fork_Length_Lab_Measurement` -> `smn:ForkLengthMeasurement`

Update, 2026-12-25: links 4 and 5 end on a class, so they are now `rdfs:seeAlso`.

Added Neville decomposition bridge concepts (19 unique term concepts) with conservative mappings to shared anchors, including:

1. `neville:StandardSurvey`
2. `neville:Area`
3. `neville:Species`
4. `neville:SampleType`
5. `neville:Age`
6. `neville:Length_mm`
7. `neville:Weight_g`
8. `neville:AverageConditionFactor`
9. `neville:AverageLength_mm`
10. `neville:AverageWeight_g`

## Build wiring

Case-study build file:

- `ontology/salmon-domain-ontology-rda-case-study.ttl`
  - imports shared base build + modules 08 and 09 profile bridges

## Boundary posture retained

This pass keeps previously agreed conservative boundaries intact:

- DFO/policy-program specific schemes remain profile-scoped.
- Shared layer remains OWL-centric with a small curated SKOS layer.
- Source/profile terms can be bridged without promoting them into shared core by default.
