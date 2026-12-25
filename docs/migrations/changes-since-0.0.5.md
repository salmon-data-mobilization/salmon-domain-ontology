# Changes since release 0.0.5

This note lists what changed for a user of the `smn:` terms between release 0.0.5 and the live file. When the next release is made, rename the file after it and check the lists again. `smn-internal-renames.csv` has the same retired and retyped terms in a form that a program can read.

No published term is gone. Release 0.0.5 has 151 terms, and the live file has the same 151 and one that came back.

## Retired terms

Each one keeps its address, label and parents, and is marked `owl:deprecated true`. "Same meaning" is `dcterms:isReplacedBy`, and "see" is `rdfs:seeAlso`.

| Retired term | Use now |
| --- | --- |
| `smn:Characteristic` | `sosa:ObservableProperty` (same meaning) |
| `smn:characteristicFor` | `ssn:isPropertyOf` (same meaning) |
| `smn:basedOn` | `sosa:usedProcedure` (same meaning) |
| `smn:ForkLengthMeasurementMethod` | `smn:FishForkLengthMeasurementMethod` (same meaning) |
| `smn:EscapementMeasurement` | `smn:EscapementEstimate` (same meaning). It was renamed in 0.0.3 and removed; it is back so that the old address says where to go. |
| `smn:NCBITaxon_8018` | `obo:NCBITaxon_8018` (same meaning) |
| `smn:fusiform` | `obo:PATO_0002400` (same meaning) |
| `smn:SalmonStockUnit` | see `smn:SalmonGroup` for the fish, and `smn:Stock` for the assessment or management unit |
| `smn:orbitalLength` | see `smn:FishLength`, or a more specific length |

## Terms that changed kind

| Term | Before | Now |
| --- | --- | --- |
| `smn:alevin` | a class under `smn:SalmonLifeStage` | a SKOS concept, a value of that characteristic |
| `smn:seiningEvent` | a class under `smn:FishingType`, labelled "Seining event" | a SKOS concept of the type `smn:FishingType`, labelled "Seining" |

Data that has an individual of the type `smn:alevin` or `smn:seiningEvent` must now point to the concept as a value.

## Corrected parents

The meaning of these terms is the same. A search that follows the hierarchy gives a different answer.

| Term | Parent in 0.0.5 | Parent now |
| --- | --- | --- |
| `smn:Escapement` | `obo:BFO_0000015` (process) | `smn:Abundance` |
| `smn:Abundance`, `smn:Life-HistoryCharacteristic`, `smn:MorphologicalCharacteristic`, `smn:SalmonLifeStage` | `smn:Characteristic` | `sosa:ObservableProperty` |
| `smn:BodyShape` | `smn:Characteristic` | `smn:MorphologicalCharacteristic` |
| `smn:FishWeight` | `smn:MorphologicalCharacteristic` | `sosa:ObservableProperty` |
| `smn:HabitatUnit` | `smn:Entity` | `smn:GeographicFeature`, which is now under `smn:Entity` |
| `smn:Population`, `smn:Deme`, `smn:ReportingOrManagementStratum`, `smn:GeographicFeature` | not under `smn:Entity` | also under `smn:Entity` |
| `smn:SalmonIndividual` | not under `dwc:Organism` | also under `dwc:Organism` |
| `smn:ForkLengthMeasurementFieldMethod`, `smn:ForkLengthMeasurementLabMethod` | `smn:ForkLengthMeasurementMethod` (`skos:broader`) | `smn:FishForkLengthMeasurementMethod` (`skos:broader`) |

`smn:Escapement` is no longer a process. A record that treats an escapement as an event, with a start and an end, does not agree with the term.

## Corrected domains and statements about data

| Term | In 0.0.5 | Now |
| --- | --- | --- |
| `smn:SamplingEvent` | its `sosa:resultTime` is a `time:Instant` | its `sosa:resultTime` is an `xsd:dateTime`, as W3C defines it |
| `smn:hasEventType` | domain `smn:SamplingEvent` | domain `dwc:Event` |
| `smn:hasMeasurement` | no parent property | under `sosa:isFeatureOfInterestOf` |
| `smn:Measurement` | observes an `smn:Characteristic` | observes a `sosa:ObservableProperty` |
| `smn:AggregatedMeasurement` | is `smn:basedOn` a procedure | has the procedure in `sosa:usedProcedure` |
| `smn:StandardLengthMeasurement`, `smn:TotalLengthMeasurement` | no statement about what they observe | observe `smn:standardLength` and `smn:totalLength` |

## Labels and definitions

- `smn:Run` is now labelled "Run timing" and has a definition. It is the season in which adults enter fresh water, not the fish that return.
- `smn:FishLengthMeasurementType` is now labelled "Fish length measurement".
- 39 terms that had no definition have one; four of them are retired. No definition of 0.0.5 changed.

## Links to other vocabularies

- `smn:AgeBasis`, `smn:AgeDimension` and `smn:AgeNotation` point to the gcdfo concepts of the same name with `skos:exactMatch`; before, it was `skos:closeMatch`.
- `smn:BroodYearBasis` points to the DataONE brood year with `rdfs:seeAlso`; before, it was `skos:closeMatch`. The DataONE term is a class.
- `iadopt:Property` points to `sosa:ObservableProperty`, `sosa:Procedure` to `dwc:Protocol` and `dwc:samplingProtocol`, with `rdfs:seeAlso`; before, they pointed to `sosa:Property` and to another Darwin Core address. `sosa:ObservingProcedure` no longer points to a Darwin Core term.
- `smn:Stock` and `smn:ReportingOrManagementStratum` no longer point to `sosa:FeatureOfInterest` with `rdfs:seeAlso`.
