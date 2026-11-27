# Dataset profiles from the salmon metadata pilot

These thirteen experimental Turtle profiles document agent-assessed meanings in thirteen source datasets. Each file uses project-owned identifiers and cites evidence for its local vocabulary. Labels, units, denominators, time bases, qualifiers and aggregation can differ between records with related meanings. Source publishers retain responsibility for their original data. Independent scientific review of the profiles is pending.

| Profile | Source and interpretation |
| --- | --- |
| [Canadian coded-wire-tag releases](dfo-cwt-release.ttl) | Group-level release statistics and mark-specific counts. [DFO release record](https://open.canada.ca/data/en/dataset/09f0e153-4573-4e5d-9ba3-fd0238b4bb7a) |
| [California Chinook and ecosystem indicators](california-chinook-ecosystem-indicators.ttl) | Variable definitions depend on the stock and indicator. [Versioned data](https://doi.org/10.6084/m9.figshare.32086272.v1) · [Analysis code](https://doi.org/10.6084/m9.figshare.32086242.v1) |
| [Alaska salmon harvest by sector](sasap-alaska-harvest-sectors.ttl) | Reported fish numbers and the source-specific confidentiality indicator. [KNB deposit](https://doi.org/10.5063/F1HM56Q3) |
| [Prince William Sound stream surveys](pws-hatchery-origin-salmon.ttl) | Survey-specific measures in the pink and chum stream files. [KNB deposit](https://doi.org/10.5063/F1QV3JXF) · [Companion article](https://doi.org/10.1002/mcf2.10134) |
| [BC lake hydroacoustic targets](dfo-bc-lake-acoustic-targets.ttl) | Echo counts by transect and depth, the lake area at depth and historical species allocations. [DFO dataset and field dictionary](https://open.canada.ca/data/en/dataset/5b5d3312-12e6-4265-b07b-c69dcc17a566) |
| [Idaho juvenile steelhead snorkel surveys](idaho-juvenile-steelhead-snorkel.ttl) | Dated survey counts, transect length and source visibility. [Dataset](https://doi.org/10.6084/m9.figshare.28216205.v1) · [Study](https://doi.org/10.1139/cjfas-2025-0057) |
| [Northeast Pacific coho brood tables](sasap-ne-pacific-coho-broods.ttl) | Estimated recruits in alternative age breakdowns, including a disputed numeric age assignment. [KNB dataset](https://doi.org/10.5063/F1ZP44BP) |
| [Columbia River chum spawner series](nwfsc-columbia-chum-2020.ttl) | Origin basis, count year and population-specific distinctions between spawner estimates and passage. [Source CSV](https://github.com/nwfsc-math-bio/VRData/blob/1511807c895c5adfd1b146a92023a9f93bffde31/data-raw/CRchum2020.csv) · [NOAA status review](https://repository.library.noaa.gov/view/noaa/34363) |
| [Copper River Chinook escapement](adfg-copper-chinook-escapement.ttl) | Annual escapement, the harvest-rate denominator and the quantity to which uncertainty applies. [KNB dataset](https://doi.org/10.5063/F14F1P0T) · [ADF&G management report](https://www.adfg.alaska.gov/FedAidPDFs/FMS18-07.pdf) |
| [Elwha juvenile Chinook passage](elwha-chinook-outmigration.ttl) | Daily trap estimates, trapping dates and the scope of station-level passage. [Data supplement](https://doi.org/10.3389/fevo.2023.1240987.s001) · [Study methods](https://doi.org/10.3389/fevo.2023.1240987) |
| [Lower Granite adult steelhead](lower-granite-adult-steelhead.ttl) | Fork length, scale-derived ocean age and final ocean-year cohort of individual adult steelhead sampled at the trap. [Figshare dataset](https://doi.org/10.6084/m9.figshare.23233604.v2) · [Study](https://doi.org/10.1139/cjfas-2023-0374) |
| [DFO Pacific post-season commercial catches](dfo-pacific-postseason-catch.ttl) | Preliminary retained-catch estimates by gear, licence area, management area, species and fishing year, 1996–2004. [DFO dataset](https://open.canada.ca/data/en/dataset/82c7eaa7-7078-4d38-a880-25d53f00c579) · [DFO review of revised estimates](https://waves-vagues.dfo-mpo.gc.ca/library-bibliotheque/338513.pdf) |
| [Alaska regional commercial salmon weights](sasap-regional-salmon-weights.ttl) | Median, fifth and ninety-fifth percentiles of catch-stratum average landed pounds per fish, by species, region and harvest year. [KNB dataset and calculation](https://doi.org/10.5063/F1NC5ZGW) |

Load the files as separate named graphs. An I-ADOPT variable can link to a local property instance of the shared class smn:Abundance. Such a relationship supports a discovery query that retains the dataset and variable identity. It does not authorize pooling values. See the [worked abundance pattern](../../examples/fraser-stock-recruit-year-age.ttl) and the [namespace and mapping conventions](../../../CONVENTIONS.md).

## Cross-dataset comparison

The [Bristol Bay commercial sockeye comparison](comparisons/bristol-bay-commercial-sockeye.ttl) links two of these thirteen datasets for a specific question. It pairs annual reported commercial harvest in fish with the median of eligible catch-stratum weights in pounds per fish. Analysts choose the published-summary target and either retain all reported values with their disclosure flags or screen out direct-CFEC rows with positive flags. Different contributing records limit interpretations about the same catch, individual growth and causal effects. The [scope query](comparisons/bristol-bay-commercial-sockeye.rq) and [executable controls](comparisons/check_bristol_bay.py) check both source profiles and the comparison together. [Harvest compilation](https://doi.org/10.5063/F1HM56Q3) · [Weight calculation](https://doi.org/10.5063/F1NC5ZGW)

To reproduce the two 1975–2016 policies and the 1995–2016 screened sensitivity, run the comparison check with Python and RDFLib (tested with Python 3.13 and RDFLib 7.6.0), passing the two published CSVs. Its JSON output includes each year’s original disclosure flags, inclusion decision and the Spearman rank correlation for each panel.

```sh
python3 comparisons/check_bristol_bay.py --harvest-csv /path/to/Harvest_All_Sectors.csv --weights-csv /path/to/weights.csv
```
