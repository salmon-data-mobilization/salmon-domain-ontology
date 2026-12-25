# /smn/ term-dereference contract

This folder captures the live W3ID term-dereferencing update for `https://w3id.org/smn/`.
It was merged upstream in `perma-id/w3id.org` PR #5881 and verified live on 2026-05-13.

**The `.htaccess` in this folder is ahead of the live file.** The rules for single profile terms, the integration harness profile and the shape files are prepared and not live. They wait for the owner's yes, and then for a pull request in `perma-id/w3id.org`. Until that is merged, these addresses answer 404. All other rules are the live ones.

## Why this contract exists

Canonical shared-term IRIs such as `https://w3id.org/smn/Escapement` should land humans on the term documentation while still giving machines serialization-specific redirects through content negotiation.

The WIDOCO publication surface already exposes stable term anchors such as:

- `https://salmon-data-mobilization.github.io/salmon-domain-ontology/#/Escapement`
- `https://salmon-data-mobilization.github.io/salmon-domain-ontology/#/Stock`

This contract covers only the **term-path dereferencing contract**:

- **default / browser request** for `/Term` → HTML docs at `/#/Term`
- `Accept: text/turtle` for `/Term` → latest Turtle serialization
- `Accept: application/rdf+xml` for `/Term` → latest RDF/XML serialization
- `Accept: application/ld+json` for `/Term` → latest JSON-LD serialization

Root `/`, SemVer release paths `/X.Y.Z`, and current Turtle-first module / profile / research / case-study surfaces keep their existing behavior.

## Profile terms and shape files (not live yet)

Each address goes to the raw file on `main` that declares the name, for every `Accept` header.

| Address below `https://w3id.org/smn/` | File in this repository |
|---|---|
| `profile/hakai/<term>` | `ontology/modules/08-rda-case-study-profile-bridges.ttl` |
| `profile/neville/<term>` | `ontology/modules/09-rda-neville-decomposition-profile-bridges.ttl` |
| `profile/rda-case-study/HakaiJSPMeasurementTermScheme` | `ontology/modules/08-rda-case-study-profile-bridges.ttl` |
| `profile/rda-case-study/NevilleDecompositionTermScheme` | `ontology/modules/09-rda-neville-decomposition-profile-bridges.ttl` |
| `profile/integration-harness` | `ontology/salmon-domain-ontology-integration-harness.ttl` |
| `profile/integration-harness/<term>` | `ontology/modules/10-integration-harness.ttl` |
| `shapes/<file name>` | `ontology/shapes/<file name>.ttl` |

- The other names below `profile/rda-case-study/` are only in the walkthrough file 10 of the case study, which no build uses. They have no rule and answer 404.
- A made-up term below `profile/hakai/`, `profile/neville/` or `profile/integration-harness/` also gets the file. An answer does not show that the term exists.
- The single shapes, such as `smn:LifeHistoryValueShape`, have shared-term addresses. The shared-term rules send them to the documentation page and to `smn.ttl`, and neither has them. Use the address of the shape file.

After the upstream merge, this command must print 200 three times:

```bash
for u in profile/integration-harness/ReportedCatch profile/hakai/Fork_Length_Field_Measurement shapes/value-list-shapes; do curl -sL -o /dev/null -w '%{http_code}\n' https://w3id.org/smn/$u; done
```

## Local verification

- Anchor-presence check: `make verify-doc-term-anchors`
- Browser check: open `https://salmon-data-mobilization.github.io/salmon-domain-ontology/#/Escapement`
- Browser check for a name that is not a term: open `#/NoSuchTermXYZ` on the same page. The page must say that smn has no such term. The redirect itself is the same for every name.
- Resolver contract reference: `.htaccess` in this folder

## Live behavior

```bash
curl -I https://w3id.org/smn/Escapement
curl -I -H 'Accept: text/turtle' https://w3id.org/smn/Escapement
curl -I -H 'Accept: application/rdf+xml' https://w3id.org/smn/Escapement
curl -I -H 'Accept: application/ld+json' https://w3id.org/smn/Escapement
```

Expected and observed:

- default → `303` to `https://salmon-data-mobilization.github.io/salmon-domain-ontology/#/Escapement`
- Turtle → `303` to `https://salmon-data-mobilization.github.io/salmon-domain-ontology/smn.ttl`
- RDF/XML → `303` to `https://salmon-data-mobilization.github.io/salmon-domain-ontology/smn.owl`
- JSON-LD → `303` to `https://salmon-data-mobilization.github.io/salmon-domain-ontology/smn.jsonld`

## Upstream status

The term-path update has been applied to `perma-id/w3id.org/smn/.htaccess` and merged in PR #5881. The rules for profile terms and shape files are not upstream yet.
