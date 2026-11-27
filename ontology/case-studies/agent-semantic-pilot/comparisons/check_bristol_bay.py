"""Test the Bristol Bay comparison with the two independently published source profiles."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, SKOS

HERE = Path(__file__).resolve().parent
BRIDGE = HERE / "bristol-bay-commercial-sockeye.ttl"
QUERY = (HERE / "bristol-bay-commercial-sockeye.rq").read_text()
H = Namespace("urn:salmon-pilot:sasap-harvest:")
W = Namespace("urn:salmon-profile:sasap-regional-weights:")
B = Namespace("urn:salmon-comparison:bristol-bay-commercial-sockeye:")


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
    return bool(graph.query(QUERY).askAnswer)


# Synthetic inputs exercise the decision logic. They are never loaded as publisher data.
EXAMPLE = {
    "target": B.PublishedAnnualSummaries, "disclosureRule": B.NoPositiveProcessorFlag,
    "harvestRegion": H["code/SASAP.Region/Bristol%20Bay"], "weightRegion": W["code/SASAPRegion/Bristol%20Bay"],
    "harvestSpecies": H["code/species/sockeye"], "weightSpecies": W["code/Species/sockeye"],
    "harvestSector": H["code/sector/Commercial"], "harvestYear": Literal(2000), "weightYear": Literal(2000),
    "harvestField": H.reportedHarvest, "weightField": W["field/weights/median_wgt"],
    "sourceReport": Literal("Report"), "processorFraction": Literal("NA"),
    "harvestValue": Literal(100), "weightValue": Literal(Decimal("6.5")),
}


def check(baseline):
    g = load_profiles(bridge=not baseline)
    initial = request(g, EXAMPLE)
    if baseline:
        assert not initial, "The two source profiles alone must not authorize this inference."
        return {"bridge_loaded": False, "bounded_comparison_authorized": initial}
    assert initial, "Positive management-report comparison was not authorized."
    cases = {
        "paired_direct_zero_flag": (True, {"sourceReport": Literal("NA"), "processorFraction": Literal(Decimal("0"))}),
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
        "missing_weight": (False, {"weightValue": None}),
    }
    result = {"schema_only_without_bridge": request(load_profiles(False), EXAMPLE), "paired_management_report": initial}
    assert result["schema_only_without_bridge"] is False
    for name, (expected, changes) in cases.items():
        result[name] = request(g, EXAMPLE | changes)
        assert result[name] == expected, name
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
        ("conflicting_explicit_permission",(B.comparison, B.permits, B.IdenticalContributorFrame)),
        ("forced_individual_identity",(H.HarvestedSalmon, OWL.sameAs, W.HarvestedSalmon)),
        ("forced_regional_exact_match",(EXAMPLE["weightRegion"], SKOS.exactMatch, EXAMPLE["harvestRegion"])),
    ]:
        g.add(triple)
        result[name] = request(g, EXAMPLE)
        assert not result[name], name
        g.remove(triple)
    return {"bridge_loaded": True, "results": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", action="store_true", help="simulate the two unbridged R1 source graphs")
    print(json.dumps(check(parser.parse_args().baseline), indent=2))
