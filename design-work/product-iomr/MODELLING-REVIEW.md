# Keturah product IOMR: modelling review

Proposed model only. The runtime is unchanged. PR #16 is unmerged. The model is not approved.

## Tooling

SCL `af21cc797dc93dc046f793e422248b99ee95f909`, experimental `iomr-evolved` 2.1.0. Issue #17 names that main or a reviewed successor. `origin/main` is that commit. The service ran from an extract of that pin. The project was created with `bootstrap_project`.

Model id `keturah`, path `knowledge`. Among the `imk.json` files checked (`abigail`, `deborah`, `ellensuly`, `keturah`, `mahalath`, `milcah`, `tirzah-semantic-engine`) the id is unique. This repository's `main` had no `imk.json`.

## Provenance

SCL #90 is open and has no comments. On this pin, `apply_changes` of an `ai-inferred` proposal forces `original_basis` to `inferred`, stores basis `derived`, and turns `proposed` into `planned`. `get_intent_coverage` shows that candidate status as `planned`. The stored change list still says `proposed`, and the one stated decision is still `stated` there. This tranche does not approve or commit, so the canonical model is not rewritten. The origin was not changed to `human-authored`.

## Bootstrap

- `imk.json`: `iomr-evolved` 2.1.0, model path `knowledge`, `model_id` `keturah`.
- `knowledge/metamodel.json`: the shipped 2.1.0 metamodel.
- `knowledge/nodes/records.json` and `knowledge/relationships/links.json`: empty arrays. They are still empty after the proposal.
- `meta/open-questions.md`: the register header only. The four questions are in the proposal and compile on commit.

Base model revision `3af8cf00e5b974a4823c30a4ab057866d1e509c8e1cb93ef7f885da8dca4549f`. `validate_model` on this pin is valid.

## Reconciliation with PR #16

PR #16 remains open and unmerged at `af48462406bd0f1b5d514f0da369773e2b01ed73` on `iomr/consumer-root`. Its scaffold is `iomr-evolved` 2.0.0 at `meta/iomr-model`, with no `model_id`. `proposal-94868b5408ca9f901d86494c` holds 9 `capture_source` operations and stays on that branch, still proposed. This branch does not copy those captures and does not merge that PR.

This checkout has no per-tool fingerprint and no session pin. Those were not added as requirements. Evidence marks that do exist are the envelope `kind` and `ref`, and the confidence dimensions.

## Proposal

| | |
|---|---|
| Proposal | `proposal-674a997896e658dc92b04e03` |
| State | `proposed`; approval absent |
| Origin | `ai-inferred`; author claim `Grok` |
| Proposal revision | `14ef03fb711c693a763355acf20fc482a70740801ca0b4eebc7b3c450548938d` |
| Base model revision | `3af8cf00e5b974a4823c30a4ab057866d1e509c8e1cb93ef7f885da8dca4549f` |
| Validation | `valid`, 0 findings, `candidate_valid` true |
| Changes | 74: 25 records, 44 relationships, 1 source, 4 questions |
| Destructive changes | none |

The one `stated` record is `decision-discovery-boundary`. Its text is the Discovery boundary section, which restates the constraints in issue #17: discovery of declared capabilities and contracts, kept separate from access, authority, execution, semantic truth, product intentionality and cognitive pertinence. An offer is not permission to invoke. The catalogue does not require another product.

The root intent `intent-declared-capability-discovery` is `inferred`. Its sentence completes the purpose clause in issue #17. It is not a separate confirmation. Unavailable, denied and changed states stay an open question rather than new names for the missing find and the handler refusal.

Ten requirements are `derived` restatements of that boundary or of the design-basis sections that quote the manifest, registry, server and envelope. The three refinements, three outcomes, three interactions, the reader, both systems, and `requirement-catalogue-records-the-declaration` are `inferred`.

## Traceability

`get_intent_coverage` with this proposal id. Every leaf is covered. No untraced outcome. No cycle. `product_ready` is false because the chain records are uncommitted and four questions are open.

| Intent | Coverage | Open questions | Uncommitted chain records | product_ready |
|---|---|---|---|---|
| intent-declared-capability-discovery | descendant | 4 | 21 | false |
| intent-inspectable-catalogue | direct | 2 | 10 | false |
| intent-invocation-boundary | direct | 2 | 8 | false |
| intent-checkable-contract | direct | 2 | 7 | false |

## Open questions

All four stay open.

- OQ-001 blocks `requirement-call-without-handler-is-refused`. Which of unavailable, denied and changed are product states beyond a missing find and a call with no handler is unanswered. Risk level High. `Registry.find` returns no capability when the name is absent. `tools/call` with no handler returns an error and does not run the tool.
- OQ-002 blocks `requirement-catalogue-records-the-declaration`. Whether fingerprints or session pins must be adopted is unanswered. They are absent from this repository.
- OQ-003 blocks `requirement-keturah-does-not-judge-significance`. Which integrated Abigail intent this catalogue may inform is unanswered. The nine ids in `proposal-028ef4af4248ea7e0ab80439` are still unintegrated. None is a record here.
- OQ-004 blocks `requirement-anchored-evidence-is-distinguishable`. Which evidence kinds and confidence bands are product guarantees is unanswered. The current lists are the vocabulary the code checks.

## Reuse

| Class | What |
|---|---|
| Retain | Capability, manifest and registry. The schema-version check. The MCP tool list as a projection of tool capabilities, with prompts and resources kept off that list. A missing name returning no capability. The stdio server listing only tools that have handlers, and refusing `tools/call` when none is registered. Evidence with a ref kept distinct from a bare note. `unassessed` kept distinct from `low`. |
| Adapt | The spoken schema version `1.0`, the evidence-kind list, the confidence bands, and the optional load of handlers from other installed products. They are implementation evidence. They are not a closed ontology and not a catalogue dependency. |
| Create | This product IOMR. The rule that an offer is not permission to invoke. The record that this repository has no fingerprint and no session pin. The synthetic fixture below. |
| Unknown | Whether unavailable, denied and changed are further product states. Whether fingerprints or session pins must be adopted from elsewhere. Which evidence kinds are guarantees. Which integrated Abigail intents the catalogue may inform. |
| Retire | Nothing. |

## Fixture

Specified, and not run. Two synthetic products, each with one tool of the same local name, plus one prompt. Namespaced lookup returns each tool. The prompt is inspectable and is absent from the MCP tool list. A tool with no handler is refused, and the refusal is not an authority to act. Evidence with a ref is distinguishable from a bare note. `unassessed` is not reported as `low`. A manifest whose schema version is not the version this catalogue speaks is rejected. Negative controls: invoking a tool because it is listed, treating a bare note as anchored evidence, and inventing a fingerprint or a session pin. No call to Abigail.

## Contribution intents

No contribution intent id was created. Abigail's intent ids are not integrated, so no federation link was added.
