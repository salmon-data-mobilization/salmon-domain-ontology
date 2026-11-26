# Dataset profiles from the salmon metadata pilot

These seven experimental Turtle profiles document agent-assessed meanings in seven versioned source datasets. Each file uses project-owned identifiers and cites evidence for its local vocabulary. Labels, units, denominators, time bases, qualifiers and aggregation can differ between records with related meanings. Source publishers retain responsibility for their original data. Independent scientific review of the profiles is pending.

| Profile | Source and interpretation |
| --- | --- |
| [Canadian coded-wire-tag releases](dfo-cwt-release.ttl) | Group-level release statistics and mark-specific counts. [DFO release record](https://open.canada.ca/data/en/dataset/09f0e153-4573-4e5d-9ba3-fd0238b4bb7a) |
| [California Chinook and ecosystem indicators](california-chinook-ecosystem-indicators.ttl) | Variable definitions depend on the stock and indicator. [Versioned data](https://doi.org/10.6084/m9.figshare.32086272.v1) · [Analysis code](https://doi.org/10.6084/m9.figshare.32086242.v1) |
| [Alaska salmon harvest by sector](sasap-alaska-harvest-sectors.ttl) | Reported fish numbers and the source-specific confidentiality indicator. [KNB deposit](https://doi.org/10.5063/F1HM56Q3) |
| [Prince William Sound stream surveys](pws-hatchery-origin-salmon.ttl) | Survey-specific measures in the pink and chum stream files. [KNB deposit](https://doi.org/10.5063/F1QV3JXF) · [Companion article](https://doi.org/10.1002/mcf2.10134) |
| [BC lake hydroacoustic targets](dfo-bc-lake-acoustic-targets.ttl) | Echo counts by transect and depth, the lake area at depth and historical species allocations. [DFO dataset and field dictionary](https://open.canada.ca/data/en/dataset/5b5d3312-12e6-4265-b07b-c69dcc17a566) |
| [Idaho juvenile steelhead snorkel surveys](idaho-juvenile-steelhead-snorkel.ttl) | Dated survey counts, transect length and source visibility. [Dataset](https://doi.org/10.6084/m9.figshare.28216205.v1) · [Study](https://doi.org/10.1139/cjfas-2025-0057) |
| [Northeast Pacific coho brood tables](sasap-ne-pacific-coho-broods.ttl) | Estimated recruits in alternative age breakdowns, including a disputed numeric age assignment. [KNB dataset](https://doi.org/10.5063/F1ZP44BP) |

Load the files as separate named graphs. An I-ADOPT variable can link to a local property instance of the shared class smn:Abundance. Such a relationship supports a discovery query that retains the dataset and variable identity. It does not authorize pooling values. See the [worked abundance pattern](../../examples/fraser-stock-recruit-year-age.ttl) and the [namespace and mapping conventions](../../../CONVENTIONS.md).
