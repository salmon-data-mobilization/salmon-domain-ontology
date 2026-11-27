"""Test the Bristol Bay comparison with the two independently published source profiles."""
import argparse
import csv
import hashlib
import io
from decimal import Decimal
import json
from pathlib import Path
from statistics import correlation, mean

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, PROV, SKOS
from rdflib.plugins.sparql import prepareQuery

HERE = Path(__file__).resolve().parent
BRIDGE = HERE / "bristol-bay-commercial-sockeye.ttl"
QUERY = (HERE / "bristol-bay-commercial-sockeye.rq").read_text()
SCOPE_CHECK = prepareQuery(QUERY)
H = Namespace("urn:salmon-pilot:sasap-harvest:")
W = Namespace("urn:salmon-profile:sasap-regional-weights:")
B = Namespace("urn:salmon-comparison:bristol-bay-commercial-sockeye:")

HARVEST_DOI = URIRef("https://doi.org/10.5063/F1HM56Q3")
WEIGHT_DOI = URIRef("https://doi.org/10.5063/F1NC5ZGW")
# Exact public KNB objects, plus the verified native reserialization of the harvest CSV.
FINGERPRINTS = {
    "harvest": {
        "d06ff470cfa4bd67796e26c1583a9c50ab64de3bdff7e143e94f0885417c1d18": "KNB publisher CSV",
        "d70b29bcb260fa7cf945c1ef2f898565e44c550aeac6917ac90e95203d911922": "native harvest.csv",
    },
    "weights": {"bf153faf9cf3f6d83820b7dbc761a794ba2f89d0ff64674a69d79554a24d28d5": "KNB publisher and native weights.csv (identical bytes)"},
}


def load_profiles(bridge=True):
    g = Graph()
    for name in ("sasap-alaska-harvest-sectors.ttl", "sasap-regional-salmon-weights.ttl"):
        g.parse(HERE.parent / name, format="turtle")
    if bridge:
        g.parse(BRIDGE, format="turtle")
    return g


def request(graph, fields):
    graph.remove((B.request, None, None))
    for name, value in fields.items():
        if value is not None:
            graph.add((B.request, B[name], value))
    return bool(graph.query(SCOPE_CHECK).askAnswer)


# Synthetic inputs exercise the decision logic. They are never loaded as publisher data.
EXAMPLE = {
    "harvestDataset": HARVEST_DOI, "weightDataset": WEIGHT_DOI,
    "target": B.PublishedAnnualSummaries, "disclosureRule": B.NoPositiveProcessorFlag,
    "harvestRegion": H["code/SASAP.Region/Bristol%20Bay"], "weightRegion": W["code/SASAPRegion/Bristol%20Bay"],
    "harvestSpecies": H["code/species/sockeye"], "weightSpecies": W["code/Species/sockeye"],
    "harvestSector": H["code/sector/Commercial"], "harvestYear": Literal(2000), "weightYear": Literal(2000),
    "harvestField": H.reportedHarvest, "weightField": W["field/weights/median_wgt"],
    "sourceReport": Literal("Report"), "processorFraction": Literal("NA"),
    "harvestValue": Literal(100), "weightValue": Literal(Decimal("6.5")),
}


def bind_cells(g, harvested, weighed):
    """Bind one cell per source. The normal caller passes records from the same byte buffers it verified."""
    for subject, facts in ((B.harvestCell, harvested), (B.weightCell, weighed)):
        g.remove((subject, None, None))
        for predicate, value in facts.items():
            g.add((subject, B[predicate], value))


def synthetic_cells(g, changes=None):
    # Synthetic evidence for exercising scope rules, never used to authenticate either CSV.
    f = EXAMPLE | (changes or {})
    bind_cells(g, {
        "dataset": HARVEST_DOI, "field": EXAMPLE["harvestField"], "region": EXAMPLE["harvestRegion"],
        "species": EXAMPLE["harvestSpecies"], "sector": EXAMPLE["harvestSector"], "year": EXAMPLE["harvestYear"],
        "value": EXAMPLE["harvestValue"], "report": f["sourceReport"], "fraction": f["processorFraction"] if f["processorFraction"] is not None else Literal("missing"),
    }, {
        "dataset": WEIGHT_DOI, "field": EXAMPLE["weightField"], "region": EXAMPLE["weightRegion"],
        "species": EXAMPLE["weightSpecies"], "year": EXAMPLE["weightYear"], "value": EXAMPLE["weightValue"],
    })


def check(baseline):
    g = load_profiles(bridge=not baseline)
    synthetic_cells(g)
    initial = request(g, EXAMPLE)
    if baseline:
        assert not initial, "The two source profiles alone must not authorize this inference."
        return {"bridge_loaded": False, "bounded_comparison_authorized": initial}
    assert initial, "Positive management-report comparison was not authorized."
    cases = {
        "paired_direct_zero_flag": (True, {"sourceReport": Literal("NA"), "processorFraction": Literal(Decimal("0"))}),
        "as_reported_preserves_positive_flag": (True, {"disclosureRule": B.AsReportedWithFlags, "sourceReport": Literal("NA"), "processorFraction": Literal(Decimal("0.09"))}),
        "as_reported_retains_full_flag": (True, {"disclosureRule": B.AsReportedWithFlags, "sourceReport": Literal("NA"), "processorFraction": Literal(Decimal("1"))}),
        "as_reported_missing_direct_flag": (False, {"disclosureRule": B.AsReportedWithFlags, "sourceReport": Literal("NA"), "processorFraction": None}),
        "as_reported_fraction_out_of_range": (False, {"disclosureRule": B.AsReportedWithFlags, "sourceReport": Literal("NA"), "processorFraction": Literal(Decimal("1.1"))}),
        "unsupported_disclosure_rule": (False, {"disclosureRule": B.CertifiedComplete}),
        "partial_disclosure": (False, {"sourceReport": Literal("NA"), "processorFraction": Literal(Decimal("0.09"))}),
        "unqualified_direct_source": (False, {"sourceReport": Literal("NA"), "processorFraction": Literal("NA")}),
        "unknown_report_flag": (False, {"sourceReport": Literal("unresolved")}),
        "unselected_target": (False, {"target": None}),
        "unselected_disclosure_rule": (False, {"disclosureRule": None}),
        "individual_growth": (False, {"target": B.IndividualGrowth}),
        "identical_sampling_frame": (False, {"target": B.IdenticalContributorFrame}),
        "causal_effect": (False, {"target": B.CausalEffect}),
        "whole_population": (False, {"target": B.PopulationAbundance}),
        "nearby_harvest_region": (False, {"harvestRegion": H["code/SASAP.Region/Alaska%20Peninsula%20and%20Aleutian%20Islands"]}),
        "nearby_weight_region": (False, {"weightRegion": W["code/SASAPRegion/Alaska%20Peninsula%20and%20Aleutian%20Islands"]}),
        "other_sector": (False, {"harvestSector": H["code/sector/Subsistence"]}),
        "other_species": (False, {"weightSpecies": W["code/Species/pink"]}),
        "outside_verified_years": (False, {"harvestYear": Literal(1974), "weightYear": Literal(1974)}),
        "other_harvest_year": (False, {"weightYear": Literal(2001)}),
        "fifth_percentile": (False, {"weightField": W["field/weights/p05_wgt"]}),
        "caller_value_disagrees_with_source_cell": (False, {"weightValue": Literal(Decimal("99"))}),
        "caller_harvest_disagrees_with_source_cell": (False, {"harvestValue": Literal(Decimal("101"))}),
        "caller_swapped_datasets": (False, {"harvestDataset": WEIGHT_DOI, "weightDataset": HARVEST_DOI}),
        "missing_weight": (False, {"weightValue": None}),
    }
    unbridged = load_profiles(False)
    synthetic_cells(unbridged)
    result = {"schema_only_without_bridge": request(unbridged, EXAMPLE), "paired_management_report": initial}
    assert result["schema_only_without_bridge"] is False
    for name, (expected, changes) in cases.items():
        synthetic_cells(g, changes)
        result[name] = request(g, EXAMPLE | changes)
        assert result[name] == expected, name
    synthetic_cells(g)
    wrong = URIRef("https://doi.org/10.0000/unrelated")
    for label, subject, predicate, correct in [
        ("bridge_harvest_doi", B.comparison, DCTERMS.source, HARVEST_DOI),
        ("bridge_weight_doi", B.comparison, DCTERMS.source, WEIGHT_DOI),
        ("harvest_source_doi", H.profile, PROV.wasDerivedFrom, HARVEST_DOI),
        ("weight_source_doi", W.dataset, PROV.wasDerivedFrom, WEIGHT_DOI),
    ]:
        g.remove((subject, predicate, correct))
        g.add((subject, predicate, wrong))
        result["substituted_" + label] = request(g, EXAMPLE)
        assert not result["substituted_" + label]
        g.add((subject, predicate, correct))
        result["contradictory_" + label] = request(g, EXAMPLE)
        assert not result["contradictory_" + label]
        g.remove((subject, predicate, wrong))
    request(g, EXAMPLE)
    g.add((B.request, B.disclosureRule, B.AsReportedWithFlags))
    result["ambiguous_policy"] = bool(g.query(SCOPE_CHECK).askAnswer)
    assert not result["ambiguous_policy"]
    provenance = (B.NamedCommercialReportingRegion, B.weightLineage, B.CommercialAreaStrata)
    g.remove(provenance)
    result["missing_geographic_lineage"] = request(g, EXAMPLE)
    assert not result["missing_geographic_lineage"]
    g.add(provenance)
    unit = URIRef("http://qudt.org/vocab/unit/COUNT")
    binding = (H.FishNumberUnit, SKOS.broadMatch, unit)
    g.remove(binding)
    result["missing_harvest_unit"] = request(g, EXAMPLE)
    assert not result["missing_harvest_unit"]
    g.add(binding)
    for name, triple in [
        ("contradictory_alternate_harvest_source_predicate", (H.profile, DCTERMS.source, wrong)),
        ("contradictory_weight_identifier", (W.dataset, DCTERMS.identifier, wrong)),
        ("contradictory_cell_dataset", (B.weightCell, B.dataset, wrong)),
        ("conflicting_explicit_permission",(B.comparison, B.permits, B.IdenticalContributorFrame)),
        ("forced_individual_identity",(H.HarvestedSalmon, OWL.sameAs, W.HarvestedSalmon)),
        ("forced_regional_exact_match",(EXAMPLE["weightRegion"], SKOS.exactMatch, EXAMPLE["harvestRegion"])),
    ]:
        g.add(triple)
        result[name] = request(g, EXAMPLE)
        assert not result[name], name
        g.remove(triple)
    return {"bridge_loaded": True, "results": result}


def verified_rows(path, role):
    # Read once. The exact bytes checked here are the bytes parsed below.
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    packaging = FINGERPRINTS[role].get(digest)
    if packaging is None:
        raise ValueError(f"Unrecognized {role} CSV SHA-256 {digest}; expected a pinned publisher or native input.")
    with io.StringIO(content.decode("utf-8-sig"), newline="") as source:
        rows = list(csv.DictReader(source, strict=True))
    return [(i, row) for i, row in enumerate(rows, 1)], {"sha256": digest, "packaging": packaging}


def _midranks(values):
    # Spearman correlation uses the average rank for tied observations.
    positions = {}
    for rank, value in enumerate(sorted(values), start=1):
        positions.setdefault(value, []).append(rank)
    return [mean(positions[value]) for value in values]


def source_pair(graph, h, w, policy):
    """Project the two verified rows into source witnesses and a purpose-limited request."""
    fraction = h["p_conf"]
    harvested = {
        "dataset": HARVEST_DOI, "field": H.reportedHarvest,
        "region": H["code/SASAP.Region/" + h["SASAP.Region"].replace(" ", "%20")],
        "species": H["code/species/" + h["species"]], "sector": H["code/sector/" + h["sector"]],
        "year": Literal(int(h["year"])), "value": Literal(Decimal(h["harvest"])),
        "report": Literal(h["source_report"]), "fraction": Literal("NA") if fraction == "NA" else Literal(Decimal(fraction)),
    }
    weighed = {
        "dataset": WEIGHT_DOI, "field": W["field/weights/median_wgt"],
        "region": W["code/SASAPRegion/" + w["SASAP.Region"].replace(" ", "%20")],
        "species": W["code/Species/" + w["Species"]], "year": Literal(int(w["YEAR"])),
        "value": Literal(Decimal(w["median_wgt"])),
    }
    bind_cells(graph, harvested, weighed)
    return {
        "target": B.PublishedAnnualSummaries, "disclosureRule": policy,
        "harvestDataset": harvested["dataset"], "weightDataset": weighed["dataset"],
        "harvestField": harvested["field"], "weightField": weighed["field"],
        "harvestRegion": harvested["region"], "weightRegion": weighed["region"],
        "harvestSpecies": harvested["species"], "weightSpecies": weighed["species"], "harvestSector": harvested["sector"],
        "harvestYear": harvested["year"], "weightYear": weighed["year"],
        "harvestValue": harvested["value"], "weightValue": weighed["value"],
        "sourceReport": harvested["report"], "processorFraction": harvested["fraction"],
    }


def check_annual_pairs(harvest_path, weights_path):
    hrows, harvest_pin = verified_rows(harvest_path, "harvest")
    wrows, weight_pin = verified_rows(weights_path, "weights")
    harvest = [(i, r) for i, r in hrows if (r["SASAP.Region"], r["species"], r["sector"]) == ("Bristol Bay", "sockeye", "Commercial")]
    weights = [(i, r) for i, r in wrows if (r["SASAP.Region"], r["Species"]) == ("Bristol Bay", "sockeye")]
    by_year = {r["YEAR"]: (i, r) for i, r in weights}
    if len(by_year) != len(weights) or len({r["year"] for _, r in harvest}) != len(harvest):
        raise ValueError("A verified table has an ambiguous Bristol Bay annual key.")
    if {r["year"] for _, r in harvest} != set(by_year) or set(by_year) != {str(y) for y in range(1975, 2017)}:
        raise ValueError("Expected all and only the 42 paired Bristol Bay harvest years.")
    g = load_profiles()
    panels = [
        ("primary_as_reported_1975_2016", B.AsReportedWithFlags, 1975, 42, -0.5553034600),
        ("screened_1975_2016", B.NoPositiveProcessorFlag, 1975, 37, -0.4954954955),
        ("screened_1995_2016", B.NoPositiveProcessorFlag, 1995, 21, -0.4675324675),
    ]
    results = {}
    for name, policy, first_year, expected_n, expected_rho in panels:
        eligible = []
        decisions = []
        for h_ordinal, h in sorted(harvest, key=lambda item: item[1]["year"]):
            year = int(h["year"])
            if year < first_year:
                continue
            w_ordinal, w = by_year[h["year"]]
            count, weight = Decimal(h["harvest"]), Decimal(w["median_wgt"])
            fraction = h["p_conf"]
            candidate = source_pair(g, h, w, policy)
            use = request(g, candidate)
            expected_member = policy == B.AsReportedWithFlags or h["source_report"] == "Report" or Decimal(fraction) == 0
            if use != expected_member:
                raise ValueError(f"Scientific scope decision disagrees with the independent flag rule in {year} under {name}.")
            decisions.append({"harvest_source_row": h_ordinal, "weight_source_row": w_ordinal,
                              "harvest_lexeme": h["harvest"], "median_weight_lexeme": w["median_wgt"], "year": year, "source_report": h["source_report"], "p_conf": fraction, "included": use})
            if use:
                eligible.append((count, weight))
        rho = correlation(_midranks([a for a, _ in eligible]), _midranks([b for _, b in eligible]))
        assert len(eligible) == expected_n and abs(rho - expected_rho) < 1e-10, (name, len(eligible), rho)
        results[name] = {"policy": str(policy), "eligible": len(eligible), "candidate_years": len(decisions), "spearman_rho": rho, "decisions": decisions}
    return results, {"harvest": harvest_pin, "weights": weight_pin}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", action="store_true", help="simulate the two unbridged R1 source graphs")
    parser.add_argument("--harvest-csv", type=Path, help="published Harvest_All_Sectors.csv or the native harvest.csv")
    parser.add_argument("--weights-csv", type=Path, help="published or native regional weights.csv")
    args = parser.parse_args()
    if bool(args.harvest_csv) != bool(args.weights_csv) or (args.baseline and args.harvest_csv):
        parser.error("Supply both CSVs for the three annual-panel retests, or omit both.")
    output = check(args.baseline)
    if args.harvest_csv:
        try:
            output["panels"], output["verified_inputs"] = check_annual_pairs(args.harvest_csv, args.weights_csv)
        except ValueError as exc:
            parser.error(str(exc))
    print(json.dumps(output, indent=2))
