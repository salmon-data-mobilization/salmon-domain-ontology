#!/usr/bin/env python3
"""Post-process WIDOCO output for project-specific publication defaults.

Current policy for this repo:
- normalize the displayed ontology title to "Salmon Domain Ontology"
- remove "Draft" wording from the default WIDOCO subtitle
- normalize generated schema.org run timestamps to committed ontology metadata
- remove the empty items and lists from the WIDOCO changelog
- stabilize WIDOCO changelog list ordering across regenerations
- keep WIDOCO's raw bracketed predicate IRIs visible in HTML changelog items
- link a term that has no entry on the page to its own IRI
- restore stable `#/Term` anchors for `smn:` terms
- inject the version IRI into the rendered metadata block
- show each creator's name from CITATION.cff instead of the bare ORCID IRI
- say "smn has no term Name in version X" when the address names no term
- build the table of contents also when the page opens at `#/Term`
- strip trailing whitespace from generated publication artifacts
"""

from __future__ import annotations

import json
import re
from html import escape as html_escape
from html.parser import HTMLParser
from pathlib import Path

from rdflib import Graph
from rdflib.namespace import DCTERMS, OWL, RDF


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ontology" / "salmon-domain-ontology.ttl"
CITATION = ROOT / "CITATION.cff"
SMN_ENTITY_PATTERN = re.compile(
    r'(?P<indent>\s*)<div class="entity" id="https://w3id\.org/smn/(?P<term>[A-Za-z0-9._-]+)">'
)
SMN_LINK_PATTERN = re.compile(r'href="#https://w3id\.org/smn/([A-Za-z0-9._-]+)"')
# WIDOCO writes deleted predicate IRIs as raw `<http://...>` in changelog
# items. Browsers treat those as tags and hide the predicate from readers.
CHANGE_IRI_PATTERN = re.compile(r"<(https?://[^<>\s]+)>")
# Where the list of changes is on the page, for the self tests.
CHANGE_SECTION = '<div id="changelog">{}</div>\n<div id="acknowledgments">'
REVISION_PATTERN = re.compile(r'<dt>Revision:</dt>\s*<dd>([^<"]+)</dd>')

# w3id.org sends each https://w3id.org/smn/Name to this page at #/Name, also when
# smn has no such term. The empty box is always on the page, because a screen reader
# announces text that is added to an alert that it knows. The box is sticky, so that
# a reader who is far down the page sees it too when the address changes.
UNKNOWN_TERM_MESSAGE = """<!-- unknown-term message -->
<style>
#unknown-term:not(:empty) {
  position: sticky; top: 0; z-index: 1; margin-bottom: 1em; padding: 0.8em 1em;
  border: 2px solid #8a5a00; background: #fff3cd; color: #4d3200;
  font-weight: bold; text-align: left; overflow-wrap: anywhere;
}
</style>
<div id="unknown-term" role="alert" data-version="@VERSION@"></div>
<script>
(function () {
  function showUnknownTerm() {
    var box = document.getElementById('unknown-term');
    var id = location.hash.slice(1);
    // A broken percent code stays as it is.
    try { id = decodeURIComponent(id); } catch (error) {}
    var name = id.slice(1);
    // Only #/Name is the address of a term. A section id has no slash in front.
    var unknown = id.charAt(0) === '/' && name && !document.getElementById(id);
    if (name.length > 100) { name = name.slice(0, 100) + '...'; }
    // The name comes from the address, so it must go in as text and never as HTML.
    box.textContent = unknown ? 'smn has no term ' + name + ' in version ' + box.dataset.version : '';
  }
  document.addEventListener('DOMContentLoaded', showUnknownTerm);
  window.addEventListener('hashchange', showUnknownTerm);
}());
</script>
<!-- end of unknown-term message -->
"""
UNKNOWN_TERM_PATTERN = re.compile(
    r"<!-- unknown-term message -->.*?<!-- end of unknown-term message -->\n", flags=re.S
)


# WIDOCO gives the address to jQuery as a selector. jQuery refuses "#/Name", so its
# script stopped before it built the table of contents, for each reader who came
# from https://w3id.org/smn/Name. The browser finds the element by its id instead.
WIDOCO_HASH_LINE = "\tvar hash = location.hash;\n"
SAFE_HASH_LINE = "\tvar hash = document.getElementById(location.hash.slice(1));\n"


GENERATED_ARTIFACTS = (
    "docs/index.html",
    "docs/index-en.html",
    "docs/smn.owl",
)


def _load_ontology_metadata() -> tuple[str | None, str | None]:
    graph = Graph()
    graph.parse(SOURCE, format="turtle")
    ontology = next(graph.subjects(RDF.type, OWL.Ontology), None)
    if ontology is None:
        return None, None
    version_iri = graph.value(ontology, OWL.versionIRI)
    modified = graph.value(ontology, DCTERMS.modified)
    return (
        str(version_iri) if version_iri is not None else None,
        str(modified) if modified is not None else None,
    )


def _drop_empty_changes(content: str) -> str:
    """Remove each item with no text, and each list with no item, from the list of changes.

    WIDOCO opens an item for a change of an OWL restriction, and writes no text and no
    end tag for it. Such an item stands alone in a list or before the next item. There it
    hides the start of the next item from the function below, which then cannot sort the list.
    """
    def _clean(section: re.Match[str]) -> str:
        items = re.sub(r"<li>\s*(?:</li>\s*|(?=<li>|</ul>))", "", section.group(0))
        return re.sub(r"<ul>\s*</ul>\s*", "", items)

    return re.sub(r'<div id="changelog">.*?(?=<div id="acknowledgments">)', _clean, content, flags=re.S)


def _canonicalize_change_lists(content: str) -> str:
    # Match innermost lists only. WIDOCO nests per-term change lists inside
    # class/property lists, so a broad ``.*?`` pattern can consume across a
    # nested ``<ul>`` and leave the actual change items nondeterministic.
    ul_pattern = re.compile(r"<ul>(?:(?!<ul>|</ul>).)*</ul>", flags=re.S)

    def _normalize_ul(match: re.Match[str]) -> str:
        block = match.group(0)
        items = re.findall(r"<li>.*?</li>", block, flags=re.S)
        if not items:
            return block

        # Escape only the raw IRI tokens inside change items. Ordinary HTML
        # links and markup elsewhere in the generated page stay untouched.
        items = [
            CHANGE_IRI_PATTERN.sub(
                lambda iri: f"&lt;{html_escape(iri.group(1), quote=False)}&gt;",
                item,
            )
            for item in items
        ]
        normalized = [re.sub(r"\s+", " ", item).strip() for item in items]
        if not all(
            item.startswith("<li>Added:") or item.startswith("<li>Deleted:")
            for item in normalized
        ):
            return block

        ordered = [raw for _, raw in sorted(zip(normalized, items), key=lambda t: t[0])]
        indent_match = re.search(r"\n(\s*)<li>", block)
        indent = indent_match.group(1) if indent_match else ""
        return "<ul>\n" + "\n".join(f"{indent}{item.strip()}" for item in ordered) + "\n</ul>"

    return ul_pattern.sub(_normalize_ul, content)


def _self_test_changelog_predicate_visibility() -> None:
    """A WIDOCO `<IRI>` in a change item must remain visible HTML text."""
    class TextCollector(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.text: list[str] = []

        def handle_data(self, data: str) -> None:
            self.text.append(data)

    iri = "http://www.w3.org/2004/02/skos/core#closeMatch"
    example = f"<ul><li>Deleted: <{iri}> https://example.org/Thing</li></ul>"
    collector = TextCollector()
    collector.feed(_canonicalize_change_lists(example))
    if f"<{iri}>" not in "".join(collector.text):
        raise AssertionError("WIDOCO change predicate IRI is hidden as an HTML tag")


def _self_test_change_order() -> None:
    """The same changes in another order, one after an empty item, give the same list."""
    one, two = "<li>Added: a</li>", "<li>Added: b</li>"
    first, second = (
        _canonicalize_change_lists(_drop_empty_changes(CHANGE_SECTION.format(f"<ul>\n<li>{changes}\n</ul>")))
        for changes in (f"{one}\n{two}", f"{two}\n{one}")
    )
    if first != second or "<li><li>" in first:
        raise AssertionError("the order of WIDOCO's change items is not fixed")


def _self_test_empty_changes() -> None:
    """Empty items and lists go, and the entry, its other list and the rest of the page stay."""
    entry, change = '<li><a href="#/Deme">Deme</a>\n', "<ul>\n<li>Added: a</li>\n</ul>\n"
    empties = ("<ul>\n<li></ul>\n", "<ul>\n<li></li>\n</ul>\n", "<ul>\n<li><li></ul>\n", "<ul>\n</ul>\n")
    for empty in empties:
        for lists, kept in ((empty * 2, ""), (empty + change, change), (change + empty, change)):
            # The part before the section must stay, because only the list of changes is known to have these.
            page = empty + CHANGE_SECTION.format(f"<ul>{entry}{lists}</li>\n</ul>")
            if _drop_empty_changes(page) != empty + CHANGE_SECTION.format(f"<ul>{entry}{kept}</li>\n</ul>"):
                raise AssertionError(f"the list of changes keeps an empty item or loses text: {page!r}")


def _link_terms_without_entry(content: str) -> str:
    """Give a link to a term the IRI of that term when the page has no entry for it.

    WIDOCO links each term in the list of changes to "#" and its IRI, also a term that it
    describes nowhere on the page. A link that finds its entry stays as it is.
    """
    ids = set(re.findall(r'\bid="([^"]+)"', content))
    return re.sub(
        r'href="#(https?://[^"]+)"',
        lambda link: link.group(0) if link.group(1) in ids else f'href="{link.group(1)}"',
        content,
    )


def _self_test_terms_without_entry() -> None:
    """A link to a term with no entry gets the IRI, and a link that works does not change."""
    one, two = "https://example.org/One", "https://example.org/Two"
    page = f'<div id="{one}"></div><a href="#{one}">{one}</a><a href="#toc">ToC</a>'
    if _link_terms_without_entry(f'{page}<a href="#{two}">{two}</a>') != f'{page}<a href="{two}">{two}</a>':
        raise AssertionError("a link to a term with no entry does not open, or a link that works changed")


def _restore_smn_term_anchors(content: str) -> str:
    content = SMN_LINK_PATTERN.sub(lambda match: f'href="#/{match.group(1)}"', content)

    def _inject_anchor(match: re.Match[str]) -> str:
        indent = match.group("indent")
        term = match.group("term")
        return f'{indent}<a id="/{term}"></a>\n{indent}<div class="entity" id="https://w3id.org/smn/{term}">'

    return SMN_ENTITY_PATTERN.sub(_inject_anchor, content)


def _inject_version_iri(content: str, version_iri: str | None) -> str:
    if not version_iri or version_iri in content or "<dt>Previous version:</dt>" not in content:
        return content

    injection = (
        f'<dt>Version IRI:</dt>\n<dd><a href="{version_iri}">{version_iri}</a></dd>\n<dt>Previous version:</dt>'
    )
    return content.replace("<dt>Previous version:</dt>", injection, 1)


def _normalize_schema_org_dates(content: str, modified: str | None) -> str:
    if not modified:
        return content
    return re.sub(r'"dateReleased":"[^"]+"', f'"dateReleased":"{modified}"', content, count=1)


def _load_author_names() -> dict[str, str]:
    """Map each ORCID IRI in CITATION.cff to that author's name."""
    # Line-based because CI installs no YAML parser; the author list is flat.
    names: dict[str, str] = {}
    for entry in re.split(r"^\s*- ", CITATION.read_text(encoding="utf-8"), flags=re.M):
        fields = dict(re.findall(r"^\s*(given-names|family-names|orcid):\s*(.+?)\s*$", entry, flags=re.M))
        if len(fields) == 3:
            names[fields["orcid"]] = f"{fields['given-names']} {fields['family-names']}"
    return names


def _name_creators(content: str, names: dict[str, str]) -> str:
    """Replace the displayed ORCID IRI with the name; the links keep the IRI."""
    for iri, name in names.items():
        html_name = html_escape(name, quote=False)
        content = content.replace(f'"name":"{iri}"', f'"name":{json.dumps(name)}')
        content = content.replace(f'<a href="{iri}">{iri}</a>', f'<a href="{iri}">{html_name}</a>')
        content = re.sub(
            r"<dt>Cite as:</dt>\s*<dd>.*?</dd>",
            lambda cite: cite.group(0).replace(iri, html_name),
            content,
            flags=re.S,
        )
    return content


def page_version(content: str) -> str | None:
    """The version that this page shows, or None if it shows none."""
    revision = REVISION_PATTERN.search(content)
    return revision.group(1).strip() or None if revision else None


def unknown_term_message(content: str) -> str | None:
    """The message block with the version that this page shows, or None if it shows none."""
    version = page_version(content)
    return UNKNOWN_TERM_MESSAGE.replace("@VERSION@", version) if version else None


def _inject_unknown_term_message(content: str) -> str:
    content = UNKNOWN_TERM_PATTERN.sub("", content)
    message = unknown_term_message(content)
    if message is None or content.count("<body>\n") != 1:
        raise SystemExit("The page has no Revision or no <body> line, so the unknown-term message has no place.")
    return content.replace("<body>\n", "<body>\n" + message)


def has_safe_hash_lookup(content: str) -> bool:
    """Whether the page finds the element of its address by id, one time, and never by a selector."""
    lines = content.splitlines(keepends=True)
    return lines.count(SAFE_HASH_LINE) == 1 and WIDOCO_HASH_LINE.strip() not in content


def _find_hash_target_by_id(content: str) -> str:
    content = content.replace(WIDOCO_HASH_LINE, SAFE_HASH_LINE)
    if not has_safe_hash_lookup(content):
        raise SystemExit("The WIDOCO script that reads the address has another form, so the table of contents can stay empty.")
    return content


def _strip_trailing_whitespace(path: Path) -> None:
    content = path.read_text(encoding="utf-8")
    stripped = "\n".join(line.rstrip() for line in content.splitlines()).rstrip("\n") + "\n"
    if stripped != content:
        path.write_text(stripped, encoding="utf-8")
        print(f"Stripped trailing whitespace from {path}")


def patch_html(path: Path) -> None:
    content = path.read_text(encoding="utf-8")
    original = content
    version_iri, modified = _load_ontology_metadata()

    content = content.replace("Salmon Domain Ontology (modular build)", "Salmon Domain Ontology")
    content = content.replace("Ontology Specification Draft", "Ontology Specification")
    content = _normalize_schema_org_dates(content, modified)
    content = _drop_empty_changes(content)
    content = _canonicalize_change_lists(content)
    content = _link_terms_without_entry(content)
    content = _restore_smn_term_anchors(content)
    content = _inject_version_iri(content, version_iri)
    content = _name_creators(content, _load_author_names())
    content = _inject_unknown_term_message(content)
    content = _find_hash_target_by_id(content)

    if content != original:
        path.write_text(content, encoding="utf-8")
        print(f"Patched {path}")
    else:
        print(f"No changes for {path}")


def main() -> None:
    _self_test_changelog_predicate_visibility()
    _self_test_change_order()
    _self_test_empty_changes()
    _self_test_terms_without_entry()
    for rel in ["docs/index.html", "docs/index-en.html"]:
        path = ROOT / rel
        if path.exists():
            patch_html(path)
    for rel in GENERATED_ARTIFACTS:
        path = ROOT / rel
        if path.exists():
            _strip_trailing_whitespace(path)


if __name__ == "__main__":
    main()
