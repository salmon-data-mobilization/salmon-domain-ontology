"""Replay the published and native CSVs, and attempt one rank-preserving edit and a role swap."""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from rdflib import Literal

from check_bristol_bay import B, check_annual_pairs, load_profiles, request, source_pair, verified_rows


def _records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def check_source_cells(panels, harvest_path, weights_path):
    hrows, wrows = _records(harvest_path), _records(weights_path)
    expected_years = set(range(1975, 2017))
    excluded = {1985, 1990, 1991, 1994, 1995}
    for name, panel in panels.items():
        decisions = panel["decisions"]
        years = expected_years if name != "screened_1995_2016" else set(range(1995, 2017))
        assert {r["year"] for r in decisions} == years and len(decisions) == len(years)
        included = {r["year"] for r in decisions if r["included"]}
        assert included == (years if name.startswith("primary_") else years - excluded)
        for r in decisions:
            h, w = hrows[r["harvest_source_row"]-1], wrows[r["weight_source_row"]-1]
            assert (h["year"], h["SASAP.Region"], h["species"], h["sector"]) == (str(r["year"]), "Bristol Bay", "sockeye", "Commercial")
            assert (w["YEAR"], w["SASAP.Region"], w["Species"]) == (str(r["year"]), "Bristol Bay", "sockeye")
            assert r["harvest_lexeme"] == h["harvest"] and r["median_weight_lexeme"] == w["median_wgt"]
            assert r["source_report"] == h["source_report"] and r["p_conf"] == h["p_conf"]


def single_cell_edit(weights, path):
    content = weights.read_bytes()
    lines = content.splitlines(keepends=True)
    index = next(i for i, ln in enumerate(lines) if ln.startswith(b'"sockeye","Bristol Bay",1975,'))
    old = next(csv.reader([lines[index].decode()]))[3]
    new = str(Decimal(old) + Decimal("0.000000000001"))
    lines[index] = lines[index].replace(b',' + old.encode() + b',', b',' + new.encode() + b',', 1)
    path.write_bytes(b"".join(lines))
    original, edited = _records(weights), _records(path)
    assert [(i,k) for i,(a,b) in enumerate(zip(original, edited, strict=True)) for k in a if a[k] != b[k]] == [(index-1,"median_wgt")]
    def rank_order(rows):
        return [r["YEAR"] for r in sorted((r for r in rows if r["SASAP.Region"] == "Bristol Bay" and r["Species"] == "sockeye"), key=lambda r: Decimal(r["median_wgt"]))]
    assert rank_order(original) == rank_order(edited)
    return old, new


def expect_rejection(harvest, weights, role):
    try:
        check_annual_pairs(harvest, weights)
    except ValueError as error:
        if not str(error).startswith(f"Unrecognized {role} CSV SHA-256 "):
            raise
        return str(error)
    raise AssertionError("The comparison accepted an unpinned or swapped file.")


def replay(ph, pw, nh, nw):
    publisher, raw_pins = check_annual_pairs(ph, pw)
    native, native_pins = check_annual_pairs(nh, nw)
    check_source_cells(publisher, ph, pw)
    check_source_cells(native, nh, nw)
    assert publisher == native
    # Exercise the bare query using actual authenticated 1975 witnesses, then try a substituted positive value.
    hrows, _ = verified_rows(ph, "harvest")
    wrows, _ = verified_rows(pw, "weights")
    first = publisher["primary_as_reported_1975_2016"]["decisions"][0]
    graph = load_profiles()
    fields = source_pair(graph, hrows[first["harvest_source_row"]-1][1], wrows[first["weight_source_row"]-1][1], B.AsReportedWithFlags)
    assert request(graph, fields)
    assert not request(graph, fields | {"weightValue": Literal(Decimal("99"))})
    swapped = expect_rejection(pw, ph, "harvest")
    wrong_right = expect_rejection(ph, nh, "weights")
    with TemporaryDirectory() as temp:
        altered = Path(temp) / "weights.csv"
        old, new = single_cell_edit(pw, altered)
        altered_rejection = expect_rejection(ph, altered, "weights")
    return {
        "publisher": raw_pins, "native": native_pins, "exact_panel_membership_and_cells": True, "changed_positive_request_rejected_against_genuine_witness": True,
        "swapped_inputs": swapped, "harvest_input_as_weights": wrong_right,
        "rank_preserving_weight_edit": {"original": old, "changed": new, "error": altered_rejection},
        "panels": {k:{f:r[f] for f in ("candidate_years","eligible","spearman_rho")} for k,r in publisher.items()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for role in ("publisher-harvest","publisher-weights","native-harvest","native-weights"):
        parser.add_argument("--"+role, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(replay(args.publisher_harvest,args.publisher_weights,args.native_harvest,args.native_weights), indent=2))
