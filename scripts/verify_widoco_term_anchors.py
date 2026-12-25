#!/usr/bin/env python3
"""Verify WIDOCO HTML has a stable #/Term anchor for every smn: term, and the unknown-term message.

The terms come from the generated one-file ontology, and not from the page. The
earlier check took them from the page, so a page with no terms passed with "0
documented smn terms". A term that a page names and the ontology does not have needs an anchor
too, because a link on the page points at it.

Each page must also have, one time, the message that postprocess_widoco_html.py adds
for an address that names no term, with the version that the page itself shows. The
check reads the text of the script. It does not run it in a browser. The same is true
for the line that finds the element of the address: with the line that WIDOCO writes,
the table of contents stays empty on each page that opens at #/Term.

Before it reads the pages, the check runs on an empty page and on a page with one
anchor missing, and on pages with no message, two messages and the message of another
version, and on pages with the old address line, and all of them must fail.
"""

from __future__ import annotations

import re
from pathlib import Path

from rdflib import Graph

from postprocess_widoco_html import SAFE_HASH_LINE, WIDOCO_HASH_LINE, has_safe_hash_lookup, unknown_term_message
from verify_term_definitions import SMN, local_terms

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = ROOT / "salmon-domain-ontology.ttl"
TERM_REF_PATTERN = re.compile(r'title="https://w3id\.org/smn/([A-Za-z0-9._-]+)"')
PAGES = ("docs/index.html", "docs/index-en.html")


def missing_anchors(html: str, terms: set[str]) -> list[str]:
    """The terms of the ontology, and the terms that the page names, with no anchor on the page."""
    return sorted(term for term in terms | set(TERM_REF_PATTERN.findall(html)) if f'id="/{term}"' not in html)


def has_unknown_term_message(html: str) -> bool:
    """Whether the page has the message one time, with the version that the page shows."""
    message = unknown_term_message(html)
    return message is not None and html.count(message) == 1 and html.count('id="unknown-term"') == 1


def self_test() -> bool:
    page = '<div id="/Stock"></div> <a href="#/Deme" title="https://w3id.org/smn/Deme">Deme</a>'
    old, new = "<dt>Revision:</dt>\n<dd>1.0</dd>\n", "<dt>Revision:</dt>\n<dd>2.0</dd>\n"
    message, stale = unknown_term_message(new) or "", unknown_term_message(old) or ""
    return (
        missing_anchors("", {"Stock"}) == ["Stock"]
        and missing_anchors(page, {"Stock"}) == ["Deme"]
        and missing_anchors(page + '<div id="/Deme"></div>', {"Stock", "Deme"}) == []
        and has_unknown_term_message(new + message)
        and not any(map(has_unknown_term_message, ("", message, new, new + message * 2, old + message, new + stale + message)))
        and has_safe_hash_lookup(SAFE_HASH_LINE)
        and not any(map(has_safe_hash_lookup, ("", WIDOCO_HASH_LINE, SAFE_HASH_LINE + WIDOCO_HASH_LINE, SAFE_HASH_LINE * 2)))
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
        html = (ROOT / rel).read_text(encoding="utf-8")
        if has_unknown_term_message(html):
            print(f"OK {rel}: has the unknown-term message with the version of the page")
        else:
            failed = True
            print(f"FAIL {rel}: the unknown-term message is missing or old. Run 'make docs-postprocess'.")
        if has_safe_hash_lookup(html):
            print(f"OK {rel}: finds the element of its address by id")
        else:
            failed = True
            print(f"FAIL {rel}: the table of contents stays empty at #/Term. Run 'make docs-postprocess'.")
        missing = missing_anchors(html, terms)
        if missing:
            failed = True
            print(f"FAIL {rel}: {len(missing)} smn terms have no HTML anchor: {', '.join(missing[:10])}")
        else:
            print(f"OK {rel}: all {len(terms)} smn terms have a stable #/Term anchor")
    print(f"Looked at {len(PAGES)} pages")
    return int(failed or not PAGES)


if __name__ == "__main__":
    raise SystemExit(main())
