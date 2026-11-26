# Dataset profiles from the salmon metadata pilot

These four experimental Turtle profiles document agent-assessed meanings in four versioned source datasets. Each file uses project-owned identifiers and cites evidence for its local vocabulary. Labels, units, denominators, time bases, qualifiers and aggregation can differ between records with related meanings. Source publishers retain responsibility for their original data. Independent scientific review of the profiles is pending.

| Profile | Source and interpretation |
| --- | --- |
| [Canadian coded-wire-tag releases](dfo-cwt-release.ttl) | Group-level release statistics and mark-specific counts. [DFO release record](https://open.canada.ca/data/en/dataset/09f0e153-4573-4e5d-9ba3-fd0238b4bb7a) |
| [California Chinook and ecosystem indicators](california-chinook-ecosystem-indicators.ttl) | Variable definitions depend on the stock and indicator. [Versioned data](https://doi.org/10.6084/m9.figshare.32086272.v1) · [Analysis code](https://doi.org/10.6084/m9.figshare.32086242.v1) |
| [Alaska salmon harvest by sector](sasap-alaska-harvest-sectors.ttl) | Reported fish numbers and the source-specific confidentiality indicator. [KNB deposit](https://doi.org/10.5063/F1HM56Q3) |
| [Prince William Sound stream surveys](pws-hatchery-origin-salmon.ttl) | Survey-specific measures in the pink and chum stream files. [KNB deposit](https://doi.org/10.5063/F1QV3JXF) · [Companion article](https://doi.org/10.1002/mcf2.10134) |

Load the files as separate named graphs. An I-ADOPT variable can link to a local property instance of the shared class smn:Abundance. Such a relationship supports a discovery query that retains the dataset and variable identity. It does not authorize pooling values. See the [worked abundance pattern](../../examples/fraser-stock-recruit-year-age.ttl) and the [namespace and mapping conventions](../../../CONVENTIONS.md).
