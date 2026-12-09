# Keturah — declared capability discovery

7 December 2026. This is the design basis for the product IOMR requested in gellsmore-svg/keturah#17. Keturah is an independently useful catalogue of declared capabilities. Abigail is a possible later consumer of that catalogue, not a required participant, and this model does not name an Abigail record or a federation link.

The candidate was prepared with SCL `af21cc797dc93dc046f793e422248b99ee95f909`, experimental `iomr-evolved` 2.1.0. Issue #17 names that main or a reviewed successor. `origin/main` is that commit. The project was created with `bootstrap_project`. Model id `keturah`, path `knowledge`.

Main was inspected at `8499f9ea374372fdde724681ca177153d8582a59`. PR #16 (`iomr/consumer-root` at `af48462406bd0f1b5d514f0da369773e2b01ed73`) stays unmerged. Its scaffold is `iomr-evolved` 2.0.0 at `meta/iomr-model`, with no `model_id`. `proposal-94868b5408ca9f901d86494c` is a proposed capture of 9 `capture_source` operations. This branch does not copy those captures, does not overwrite that proposal, and does not merge that PR.

SCL #90 is open and has no comments. On this pin, applying an `ai-inferred` proposal forces `original_basis` to `inferred`, stores basis `derived`, and turns a `proposed` record into `planned`. The change list is the text under review. This tranche does not approve the model and does not commit it, so that rewrite does not run.

The README, `src/keturah/manifest.py`, `src/keturah/registry.py`, `src/keturah/mcp.py` and `src/keturah/envelope.py` are evidence of behaviour. They are not copied in as a second contract. No runtime change and no model approval are authorised here.

## Owner purpose

Discover and inspect available declared capabilities, their versioned contracts, interface schemas and compatible invocation boundaries across independent products, and keep unavailable, denied and changed states explicit where this product already supports them or a later decision justifies them.

The sentence completes the purpose clause in issue #17. It is not a separate confirmation.

## Discovery boundary

Keturah discovers and inspects declared capabilities and the contracts those declarations carry. Discovery is not access, not authority to invoke, not execution, not a finding of semantic truth, not product intentionality, and not cognitive pertinence. A capability being offered does not permit its invocation. The catalogue itself does not require another product.

## Inspectable catalogue

A capability carries a name, a description, and JSON-Schema input and output. A manifest names a product and a version, and validation requires `schema_version` to equal the schema version this catalogue speaks. The current spoken version is `1.0`. That constant is evidence of the current check. The MCP tool list is a projection of capabilities whose kind is tool. Prompts and resources stay inspectable on the Keturah surface and are not presented as tools. `Registry.find` returns no capability when the name is absent.

## Invocation boundary

The stdio server lists a tool only when a handler is registered for it. `tools/call` for a name with no handler returns an error and does not run a tool (`src/keturah/mcp.py`). Inspecting the registry does not call the capability. This refusal is the server's missing-handler behaviour. It is not an organisational authority grant. This repository contains no per-tool fingerprint and no session pin.

## Contract states

Call evidence has a kind and a ref. Evidence with a ref and a kind other than note can be checked as pointing somewhere. A bare note is recorded and is not that check. Confidence keeps the dimensions evidence, inference and execution. `unassessed` stays distinct from `low`. The current kind list and band list are the vocabulary the code checks. They are not adopted here as a closed ontology. The catalogue does not define a state named unavailable, denied or changed beyond a missing find and a call with no handler.

## Significance stays outside

Abigail proposal `proposal-028ef4af4248ea7e0ab80439` is still `proposed`. Its canonical `records.json` is empty, so none of its intent ids is integrated. Those ids are `intent-evolving-understanding`, `intent-differentiate-meaning`, `intent-discover-intentionality`, `intent-continuity`, `intent-preserve-dissonance`, `intent-autonomous-understanding`, `intent-scope-authority`, `intent-visible-accessible-understanding` and `intent-reciprocal-understanding`. None is a record in this model. Tirzah and Mahalath are not participants. The optional family server may load handlers from other installed products. That load is not a dependency of the catalogue.

## First fixture

Two synthetic products, each declaring one tool with the same local name, plus one prompt capability. No organisational system. No call to Abigail. Namespaced lookup returns each tool separately. The prompt is inspectable and is absent from the MCP tool list. A tool with no handler is refused, and the refusal is not an authority to act. Evidence with a ref is distinguishable from a bare note. `unassessed` is not reported as `low`. A manifest whose schema version is not the version this catalogue speaks is rejected. Negative controls: invoking a tool because it is listed, treating a bare note as anchored evidence, and inventing a fingerprint or a session pin.

## Open questions

These stay open.

- Which of unavailable, denied and changed are product states beyond a missing find and a call with no handler?
- Are per-tool fingerprints or session pins a contract this catalogue must adopt? They are absent from this repository.
- Which of the proposed Abigail intent ids, once integrated, may this catalogue inform?
- Which evidence kinds and confidence bands are product guarantees rather than the current checked vocabulary?
