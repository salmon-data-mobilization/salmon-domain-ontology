#!/usr/bin/env python3
"""Verify WIDOCO HTML has a stable #/Term anchor for every smn: term.

The terms come from the generated one-file ontology, and not from the page. The
earlier check took them from the page, so a page with no terms passed with "0
documented smn terms". A term that a page names and the ontology does not have needs an anchor
too, because a link on the page points at it.

Before it reads the pages, the check runs on an empty page and on a page with one
anchor missing, and both must fail.
"""

from __future__ import annotations

import re
from pathlib import Path

from rdflib import Graph

from verify_term_definitions import SMN, local_terms

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = ROOT / "salmon-domain-ontology.ttl"
TERM_REF_PATTERN = re.compile(r'title="https://w3id\.org/smn/([A-Za-z0-9._-]+)"')
PAGES = ("docs/index.html", "docs/index-en.html")


def missing_anchors(html: str, terms: set[str]) -> list[str]:
    """The terms of the ontology, and the terms that the page names, with no anchor on the page."""
    return sorted(term for term in terms | set(TERM_REF_PATTERN.findall(html)) if f'id="/{term}"' not in html)


def self_test() -> bool:
    page = '<div id="/Stock"></div> <a href="#/Deme" title="https://w3id.org/smn/Deme">Deme</a>'
    return (
        missing_anchors("", {"Stock"}) == ["Stock"]
        and missing_anchors(page, {"Stock"}) == ["Deme"]
        and missing_anchors(page + '<div id="/Deme"></div>', {"Stock", "Deme"}) == []
    )


def main() -> int:
    if not self_test():
        print("The check failed its own fixture, so its result cannot be trusted.")
        return 1

    terms = {str(term)[len(SMN):] for term in local_terms(Graph().parse(ONTOLOGY, format="turtle"))}
    if not terms:
        print(f"FAIL {ONTOLOGY.name}: found no smn term")
        return 1

    failed = False
    for rel in PAGES:
        missing = missing_anchors((ROOT / rel).read_text(encoding="utf-8"), terms)
        if missing:
            failed = True
            print(f"FAIL {rel}: {len(missing)} smn terms have no HTML anchor: {', '.join(missing[:10])}")
        else:
            print(f"OK {rel}: all {len(terms)} smn terms have a stable #/Term anchor")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
