#!/usr/bin/env python3
"""Verify the version metadata of the ontology, in its header and on the WIDOCO pages.

The header must have one owl:versionInfo, which is not older than a release in
docs/releases/. owl:versionIRI must be https://w3id.org/smn/ and that version, and
owl:priorVersion must be the IRI of the newest release below it. Release 0.0.3 named
itself as its prior version, and every check passed. Versions compare as numbers, so
0.0.10 is newer than 0.0.9. The same rules hold for the header of docs/smn.ttl, the file
that a release copies, and its three values must be those of the source. Each of the two
files must have one header, the one of https://w3id.org/smn.

The WIDOCO HTML must show the version values of the header.

Before it reads the ontology, the check runs the rules for the two files on the header of
release 0.0.3 and on other wrong ones, and it must report each of them.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from pathlib import Path

from rdflib import Graph
from rdflib.namespace import DCTERMS, OWL, RDF
from rdflib.term import Node, URIRef

from verify_released_terms import ONTOLOGY, RELEASES, VERSION, version_key


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ontology" / "salmon-domain-ontology.ttl"
PUBLISHED = ROOT / "docs" / "smn.ttl"
PAGES = ("docs/index.html", "docs/index-en.html")


def released_versions() -> list[str]:
    return [path.name for path in RELEASES.glob("*") if path.is_dir() and VERSION.fullmatch(path.name)]


def newest_release_below(version: str, releases: Iterable[str]) -> str | None:
    below = [release for release in releases if version_key(release) < version_key(version)]
    return max(below, key=version_key, default=None)


def newer_release(version: str, releases: Iterable[str]) -> str | None:
    """The newest release, if this version is older than it. A version that goes back is an error."""
    newest = max(releases, key=version_key, default=version)
    return newest if version_key(version) < version_key(newest) else None


def version_problem(
    versions: list[str], addresses: list[str], priors: list[str], releases: Iterable[str]
) -> str | None:
    """What is wrong with the owl:versionInfo, owl:versionIRI and owl:priorVersion values of the header, or None."""
    if len(versions) != 1 or not VERSION.fullmatch(versions[0]):
        return f"owl:versionInfo is {' and '.join(versions) or 'missing'}, which is not one version such as 0.0.5"
    version = versions[0]
    address = f"{ONTOLOGY}/{version}"
    if addresses != [address]:
        return f"owl:versionIRI is {' and '.join(addresses) or 'missing'}, but the address of version {version} is {address}"
    newer = newer_release(version, releases)
    if newer:
        return f"owl:versionInfo is {version}, but docs/releases/ already has {newer}"
    newest = newest_release_below(version, releases)
    if newest is None:
        return f"docs/releases/ has no release below {version}, so owl:priorVersion cannot be checked"
    expected = f"{ONTOLOGY}/{newest}"
    if priors != [expected]:
        return f"owl:priorVersion is {' and '.join(priors) or 'missing'}, but the release before {version} is {expected}"
    return None


def self_test() -> bool:
    def iris(versions: list[str]) -> list[str]:
        return [f"{ONTOLOGY}/{version}" for version in versions]

    def reports(version: str, priors: list[str], releases: list[str], addresses: list[str] | None = None) -> bool:
        versions = version.split()
        addresses = iris(versions[:1]) if addresses is None else addresses
        return version_problem(versions, addresses, iris(priors), releases) is not None

    def read(turtle: str) -> Graph:
        return Graph().parse(data=turtle, format="turtle")

    def header(turtle: str, link: URIRef) -> list[str]:
        return header_iris(read(turtle), URIRef(ONTOLOGY), link)

    def headers(*names: str) -> str | None:
        return header_problem(read("".join(f"<{name}> a <{OWL.Ontology}> . " for name in names)))

    def text(version: str, prior: str) -> str:
        return (
            f'<{ONTOLOGY}> a <{OWL.Ontology}> ; <{OWL.versionInfo}> "{version}" ; '
            f"<{OWL.versionIRI}> <{ONTOLOGY}/{version}> ; <{OWL.priorVersion}> <{ONTOLOGY}/{prior}> . "
        )

    def wrong_files(source: str, published: str) -> list[tuple[Path, bool]]:
        """The files with a problem, and whether the text says to build the file again."""
        found = problems(read(source), read(published), ["0.0.9", "0.0.10"])
        return [(file, "docs-refresh" in problem) for file, problem in found]

    good, older, wrong = text("0.0.11", "0.0.10"), text("0.0.10", "0.0.9"), text("0.0.11", "0.0.9")
    two_headers = f"{good} <{ONTOLOGY}/modules/01> a <{OWL.Ontology}> ."

    return (
        wrong_files(good, good) == wrong_files(older, older) == []
        and wrong_files(good, older) == wrong_files(older, good) == [(PUBLISHED, True)]  # two correct headers that differ
        and wrong_files(good, wrong) == wrong_files(good, two_headers) == [(PUBLISHED, True)]
        and wrong_files(wrong, good) == wrong_files(two_headers, good) == [(SOURCE, False)]
        and wrong_files(wrong, wrong) == wrong_files(two_headers, two_headers) == [(SOURCE, False), (PUBLISHED, False)]
        and reports("0.0.3", ["0.0.3"], ["0.0.1", "0.0.2", "0.0.3"])  # what release 0.0.3 says
        and reports("0.0.11", ["0.0.9"], ["0.0.10", "0.0.9"])  # the newest when versions compare as text
        and reports("0.0.11", [], ["0.0.10", "0.0.9"])
        and reports("0.0.11", ["0.0.10"], [])
        and reports("0.0.9", ["0.0.8"], ["0.0.10", "0.0.8"])  # goes back below a release
        and reports("0.0.10 0.0.11", ["0.0.9"], ["0.0.9"])  # two versions in one header
        and reports("", ["0.0.10"], ["0.0.10"]) and reports("draft", ["0.0.10"], ["0.0.10"])
        and reports("0.0.11", ["0.0.10"], ["0.0.10"], iris(["0.0.10"]))  # the address of the release before it
        and reports("0.0.11", ["0.0.10"], ["0.0.10"], [])  # no address
        and reports("0.0.11", ["0.0.10"], ["0.0.10"], iris(["0.0.10", "0.0.11"]))
        and reports("0.0.11", ["0.0.10"], ["0.0.10"], [f"{ONTOLOGY}#0.0.11"])
        and header(f'<{ONTOLOGY}> <{OWL.versionIRI}> "text" .', OWL.versionIRI) == ['"text"']
        and header(f'<{ONTOLOGY}> <{OWL.priorVersion}> "text" .', OWL.priorVersion) == ['"text"']
        and header(f"<{ONTOLOGY}/0.0.11> <{OWL.priorVersion}> <{ONTOLOGY}/0.0.10> .", OWL.priorVersion) == []  # not in the header
        and headers() and headers("https://example.org/wrong") and headers(ONTOLOGY, f"{ONTOLOGY}/modules/01")
        and not headers(ONTOLOGY)
        and not reports("0.0.11", ["0.0.10"], ["0.0.10", "0.0.9"])
        and not reports("0.0.10", ["0.0.9"], ["0.0.10", "0.0.9"])
    )


def header_iris(graph: Graph, ontology: Node, link: URIRef) -> list[str]:
    """The values of one link of the header. A text in place of an IRI keeps its quotes, so it is never the expected IRI."""
    return sorted(str(value) if isinstance(value, URIRef) else value.n3() for value in graph.objects(ontology, link))


def header_problem(graph: Graph) -> str | None:
    """What is wrong with the names that are typed owl:Ontology, or None."""
    names = sorted(graph.subjects(RDF.type, OWL.Ontology))
    return None if names == [ONTOLOGY] else f"the owl:Ontology is {' and '.join(names) or 'missing'}, but it must be {ONTOLOGY} only"


def version_values(graph: Graph) -> tuple[list[str], list[str], list[str]]:
    """The owl:versionInfo, owl:versionIRI and owl:priorVersion values of the header."""
    versions = sorted(map(str, graph.objects(ONTOLOGY, OWL.versionInfo)))
    return versions, header_iris(graph, ONTOLOGY, OWL.versionIRI), header_iris(graph, ONTOLOGY, OWL.priorVersion)


def problems(source: Graph, published: Graph, releases: list[str]) -> Iterator[tuple[Path, str]]:
    """(file, what is wrong) for the header of the source and of docs/smn.ttl, which the build makes from the source."""
    in_source, in_published = (
        header_problem(graph) or version_problem(*version_values(graph), releases) for graph in (source, published)
    )
    if in_source:
        yield SOURCE, in_source
    elif in_published or version_values(source) != version_values(published):
        in_published = (
            f"{in_published or 'the version is not the one of the source'}. Run 'make docs-refresh'. "
            f"If that does not repair it, a file in ontology/modules/ gives {ONTOLOGY} a version too"
        )
    if in_published:
        yield PUBLISHED, in_published


def load_expected_values(graph: Graph) -> list[tuple[str, str]]:
    expected = []
    version_info = graph.value(ONTOLOGY, OWL.versionInfo)
    version_iri = graph.value(ONTOLOGY, OWL.versionIRI)
    prior_version = graph.value(ONTOLOGY, OWL.priorVersion)
    modified = graph.value(ONTOLOGY, DCTERMS.modified)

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

    releases = released_versions()
    source, published = (Graph().parse(path, format="turtle") for path in (SOURCE, PUBLISHED))
    wrong = dict(problems(source, published, releases))
    for path, graph in ((SOURCE, source), (PUBLISHED, published)):
        file = path.relative_to(ROOT).as_posix()
        if path in wrong:
            print(f"FAIL {file}: {wrong[path]}")
        else:
            _, [address], [prior] = version_values(graph)
            print(f"OK {file}: {address} is the address of the version, and {prior} is the release before it, of {len(releases)} releases")

    expected = load_expected_values(source)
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

    return int(bool(failures or wrong))


if __name__ == "__main__":
    raise SystemExit(main())
