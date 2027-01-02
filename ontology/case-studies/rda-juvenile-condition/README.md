# RDA juvenile-condition case-study fragments

This folder contains the split profile-bridge fragments for the RDA juvenile-condition pilot.

## Current structure

- `08-rda-hakai-measurement-methods.ttl` — Hakai fork-length method-context and measurement terms.
- `08-rda-hakai-method-scheme.ttl` — shared scheme scaffolding for Hakai measurement terms.
- `09-rda-neville-entities.ttl` — entity/stratum-level profile concepts (who/where/what was sampled).
- `09-rda-neville-observations.ttl` — observation and measurement profile concepts (what you measured).
- `09-rda-neville-constraints.ttl` — context, modifiers, and aggregate-statistics vocabulary.
- `10-rda-integrated-metamodel-walkthrough.ttl` — integrated Hakai + Neville decomposition walkthrough aligned to salmon metamodel slots, including provisional candidate shared terms not yet in canonical `smn:`.

## Links to shared terms

A link to a shared concept is a SKOS mapping, such as `skos:closeMatch`. A link to a shared class is `rdfs:seeAlso`, because a SKOS mapping on a class makes tools treat the class as a concept too (`CONVENTIONS.md` section 5).

