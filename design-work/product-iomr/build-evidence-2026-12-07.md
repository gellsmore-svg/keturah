# Keturah independent build evidence

## Model revision for review

- SCL `89a44c2cde2594f5a8036c372a5b6222c925fea1` with `iomr-evolved` 2.1.0.
- Proposal `proposal-674a997896e658dc92b04e03`.
- Canonical base `3af8cf00e5b974a4823c30a4ab057866d1e509c8e1cb93ef7f885da8dca4549f`.
- Previous proposal revision `14ef03fb711c693a763355acf20fc482a70740801ca0b4eebc7b3c450548938d`.
- Amended proposal revision `0124931636a2d1add7e10ec090a1b8be68f1d714065600e1993891e6f854e76e`.
- SCL `validate_proposal` returned `valid` with zero findings. `validate_model` returned `valid` for the canonical base.

OQ-001 is resolved. OQ-002 is resolved. OQ-003 is open. OQ-004 is resolved. Coverage reports zero local open-question blockers. The collective integration question names the proposed contribution without tying local readiness to future federation. SCL traces all four intent rows in the candidate. The candidate still awaits approval and integration, so the coverage report shows all four rows as pending.

- `intent-checkable-contract` → `outcome-visible-contract-marks`
- `intent-declared-capability-discovery` via its three refinements
- `intent-inspectable-catalogue` → `outcome-readable-capability`
- `intent-invocation-boundary` → `outcome-call-without-handler-is-refused`

The owner's statements are anchored in [the owner direction](owner-direction-2026-12-07.md). The proposal records directly supported requirements with submitted basis `stated`. Experimental implementation choices below are engineering conclusions. In an SCL preview of this `ai-inferred` proposal, provenance retains the submitted `claimed_basis` and normalises `original_basis` to `inferred`, effective basis to `derived`, and proposed record status to `planned`. The proposal remains pending. Canonical records still contain zero model records.

## Observations

The two synthetic manifests both declare `lookup`. Namespaced identity separates the tools, and the guide prompt remains inspectable via the registry. The same `notes.lookup` identity retains its prior fingerprint after a product version bump with identical declaration content. Adding a valid enum input and replacing the prior allowed input both change the fingerprint. The consumer fixture tests backward input compatibility in this finite enum example by checking whether all previously valid inputs remain valid.

The optional `tool_contract_revision` helper fingerprints a visible, serialisable MCP declaration, including schema and metadata. It deterministically sorts object keys and leaves array order significant. The revision identifies declaration content only. Changes in implementation behaviour, general schema compatibility and invocation authority need independent checks. No pin is required.

Inspection through the public listing runs zero handlers. The same request receives the same empty discovery result and missing-handler refusal when the capability is absent, denied by the fixture host, or unserved. The host supplies a caller-specific handler map before the existing stdio server is run. An unfiltered internal registry remains a trusted catalogue. The fixture introduces no authentication service or per-caller policy inside the server.

Abigail and Deborah can consume the namespaced identity and visible declaration with its observed fingerprint, then assess compatibility for the inputs they intend to supply. The executing host supplies authority independently. This experiment used synthetic manifests and local stdio only.

## Verification

- Baseline `PYTHONPATH=src .venv/bin/python -m pytest -q` returned 44 passed.
- Focused `PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_mcp.py` returned 7 passed.
- Final `PYTHONPATH=src .venv/bin/python -m pytest -q` returned 46 passed.
