#!/usr/bin/env python3
"""Verify the version metadata of the ontology, in its header and on the WIDOCO pages.

owl:priorVersion must name the newest release in docs/releases/ below owl:versionInfo.
Release 0.0.3 named itself, and every check passed. Versions compare as numbers, so
0.0.10 is newer than 0.0.9.

The WIDOCO HTML must show the version values of the header.

Before it reads the ontology, the check runs the first rule on the header of release
0.0.3 and on other wrong ones, and it must report each of them.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from rdflib import Graph
from rdflib.namespace import DCTERMS, OWL, RDF
from rdflib.term import Node

from verify_released_terms import ONTOLOGY, RELEASES, VERSION, version_key


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ontology" / "salmon-domain-ontology.ttl"
PAGES = ("docs/index.html", "docs/index-en.html")


def released_versions() -> list[str]:
    return [path.name for path in RELEASES.glob("*") if path.is_dir() and VERSION.fullmatch(path.name)]


def newest_release_below(version: str, releases: Iterable[str]) -> str | None:
    below = [release for release in releases if version_key(release) < version_key(version)]
    return max(below, key=version_key, default=None)


def prior_version_problem(version: str, priors: list[str], releases: Iterable[str]) -> str | None:
    """What is wrong with the owl:priorVersion values of this version, or None."""
    if not VERSION.fullmatch(version):
        return f"owl:versionInfo is {version!r}, which is not a version such as 0.0.5"
    newest = newest_release_below(version, releases)
    if newest is None:
        return f"docs/releases/ has no release below {version}, so owl:priorVersion cannot be checked"
    expected = f"{ONTOLOGY}/{newest}"
    if priors != [expected]:
        return f"owl:priorVersion is {' and '.join(priors) or 'missing'}, but the release before {version} is {expected}"
    return None


def self_test() -> bool:
    def reports(version: str, priors: list[str], releases: list[str]) -> bool:
        return prior_version_problem(version, [f"{ONTOLOGY}/{prior}" for prior in priors], releases) is not None

    return (
        reports("0.0.3", ["0.0.3"], ["0.0.1", "0.0.2", "0.0.3"])  # what release 0.0.3 says
        and reports("0.0.11", ["0.0.9"], ["0.0.10", "0.0.9"])  # the newest when versions compare as text
        and reports("0.0.11", [], ["0.0.10", "0.0.9"])
        and reports("0.0.11", ["0.0.10"], [])
        and not reports("0.0.11", ["0.0.10"], ["0.0.10", "0.0.9"])
        and not reports("0.0.10", ["0.0.9"], ["0.0.10", "0.0.9"])
    )


def load_header() -> tuple[Graph, Node]:
    graph = Graph()
    graph.parse(SOURCE, format="turtle")
    ontology = next(graph.subjects(RDF.type, OWL.Ontology), None)
    if ontology is None:
        raise SystemExit(f"No owl:Ontology declaration found in {SOURCE}")
    return graph, ontology


def load_expected_values(graph: Graph, ontology: Node) -> list[tuple[str, str]]:
    expected = []
    version_info = graph.value(ontology, OWL.versionInfo)
    version_iri = graph.value(ontology, OWL.versionIRI)
    prior_version = graph.value(ontology, OWL.priorVersion)
    modified = graph.value(ontology, DCTERMS.modified)

    if version_info is not None:
        expected.append(("versionInfo", str(version_info)))
    if version_iri is not None:
        expected.append(("versionIRI", str(version_iri)))
    if prior_version is not None:
        expected.append(("priorVersion", str(prior_version)))
    if modified is not None:
        expected.append(("modified", str(modified)))

    if not expected:
        raise SystemExit(f"No version metadata found in {SOURCE}")
    return expected


def main() -> int:
    if not self_test():
        print("The check failed its own fixture, so its result cannot be trusted.")
        return 1

    graph, ontology = load_header()
    version = str(graph.value(ontology, OWL.versionInfo))
    priors = sorted(str(prior) for prior in graph.objects(ontology, OWL.priorVersion))
    releases = released_versions()
    problem = prior_version_problem(version, priors, releases)
    if problem:
        print(f"FAIL {SOURCE.relative_to(ROOT).as_posix()}: {problem}")
    else:
        print(f"OK prior version: {priors[0]} is the release before {version}, of {len(releases)} releases")

    expected = load_expected_values(graph, ontology)
    failures = []

    for rel in PAGES:
        html = (ROOT / rel).read_text(encoding="utf-8")
        missing = [label for label, value in expected if value not in html]
        if missing:
            failures.append((rel, missing))
        else:
            labels = ", ".join(label for label, _ in expected)
            print(f"OK {rel}: exposes {labels}")

    if failures:
        for rel, missing in failures:
            print(f"FAIL {rel}: missing {', '.join(missing)}")

    return int(bool(problem or failures))


if __name__ == "__main__":
    raise SystemExit(main())
