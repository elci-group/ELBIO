# ELBIO

**East London ecology, in editable digital form.**

ELBIO is a source-led library of Blender flora and fauna assets and an experimental RUGID TexMat material workflow. It is designed to support believable ecological environments in TEEF, with explicit source provenance, distinct life stages and measurable quality gates.

## Catalogue status — 30 December 2026

| Milestone | Count |
|---|---:|
| Taxa in canonical programme | 100 |
| Planned physical variant slots | 1,000 |
| Staged physical candidate variants | 47 |
| Unique current Blender masters | 38 |
| Remaining planned slots | 953 |
| Production-qualified / live-integrated | 0 / 0 |

Each candidate is an editable asset, but staged does not mean production-ready. Some masters contain multiple named life-stage collections; they are stored once and referenced by their canonical IDs. Source-led specimen references and preliminary visual anatomy are distinct from complete fitted interiors or biological models.

## Downloads and structure

- [Canonical inventory](registry/asset-register.csv) — stable taxon and asset identities, status and source metadata.
- [Physical master inventory](registry/physical-masters.json) — exact model filenames, SHA-256 and collection-to-master relationships.
- [Models](models/) — original editable Blender master bytes or exact, reconstructable split files where transfer size requires.
- [Evidence and source proofs](proofs/) — source receipts, licensing notices, QA, authored scripts and test logs.
- [Supplementary masters and held references](supplementary/) — thirteen optional or reference-only models, excluded from the 47-candidate total.
- [Development history](registry/) — wave records and qualification status.

Large masters are stored as byte-exact numbered parts when necessary; reconstruct with python3 tools/reconstruct_assets.py. SHA-256 is checked automatically. No lossy conversion is performed.

## Quality and engine integration

ELBIO keeps mesh construction, reference evidence, authored TexMat optical roles, native proof, lifecycle/LOD validation and production admission separate. A model labelled HOLD is not approved for a shipping title, a surveyed location or a calibrated biological simulation. Some proofs use isolated RUGID and Luminar fixtures and require the authorised engine headers and banks referenced in their documentation.

## Licence

Copyright (c) 2026 **Rory Spring-Vanhorne**.

Original ELBIO project software, documentation and artwork owned by Rory Spring-Vanhorne are released under the [MIT License](LICENSE). Third-party or source-derived models retain their applicable attribution, CC BY, CC BY-SA or CC0 terms. See [Licensing and rights](LICENSING.md) and the per-asset notices. The project's MIT licence does not replace those terms.

ELBIO is managed by Rory Spring-Vanhorne under the ELCI Group account.
