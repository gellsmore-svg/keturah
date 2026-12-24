# Cognitive supplier discovery and host-approved invocation (M1)

9 December 2026. Keturah's slice of collective milestone M1, from the first
CURRENT NEXT TRANCHE in [the earlier direction](../docs/history/BUILD-NEXT-to-2026-12-24.md). This is an
optional example. It is not a mandatory proxy, and it does not replace a
harness's own tool management.

```sh
KETURAH_TIRZAH_ROOT=... KETURAH_MAHALATH_ROOT=... KETURAH_ABIGAIL_ROOT=... KETURAH_MILCAH_ROOT=... \
  python examples/cognitive_suppliers.py
python -m pytest -q examples/check_cognitive_suppliers.py   # skips when the roots are unset
```

## Suppliers at their pins

Every root is checked against its pin, and any other revision is refused.
Each served operation records its supplier commit, module, attribute and a
digest of its signature.

| Supplier | Pin | Served | Verified source |
| --- | --- | --- | --- |
| Tirzah | `0dddf755e022` | `tirzah.page_latest` | `SemanticEngine.page_latest`; `API_FEATURES` includes `discovery-paging` and `work-records` |
| Mahalath | `efdef76` | `mahalath.resolve_occurrence` | `TirzahLexicon.resolve` |
| Milcah | `2ebb410` | `milcah.validate_request`, `milcah.validate_result` | `validate_specialist_request`, `validate_specialist_result` (no model call) |
| Abigail | `533743b11ff1` | none | see below |

**Reported as unavailable, and never listed:**

- `abigail.pre_turn` and `abigail.during_turn`: not implemented at the
  pin, because `abigail.harness` has no pre-turn or during-turn hook.
- `abigail.reflection_turn` (`HarnessTurns.run`) and `abigail.quiet_worker`
  (`run_once`): library only. They need host-held objects or callbacks
  that own authority and publication, so they cannot be served as
  self-contained tools. A host calls them directly, as Mahalath's M1
  continuity example does.
- `mahalath.admit_or_evolve`: not served. It writes meaning and needs the
  host's own authority, not a listed tool.

## What the run showed (a real stdio MCP session)

The server is `keturah.mcp.run_stdio_server` in a subprocess, and the client
sends JSON-RPC over stdin and stdout, standing in for an existing harness.

- **Listing called no supplier** (`supplier_calls_during_listing: []`).
  Exactly the four served tools were listed.
- **Approved calls.** The host approved two tools at the contract
  revisions it had reviewed. `mahalath.resolve_occurrence` resolved
  "Verified" as `existing` against the admitted meaning, and
  `tirzah.page_latest` paged the audit scope.
- **Refusals all look the same to the caller** (`unavailable`), while the
  host log keeps the actual reason:
  - `milcah.validate_result` is listed but not approved (`not-approved`);
  - `abigail.pre_turn` is not served (`absent-or-unserved`);
  - `tirzah.page_latest` with a changed declaration (`declaration-drift`).
- **Supplier calls in total:** only the two approved calls.
- **Supplier grants still apply after host approval.** For a principal
  without Tirzah grants, paging returns nothing, and resolving denied or
  absent material raises the same `Unavailable`.

Identity (the namespaced tool name), contract revision (a fingerprint of
the visible declaration), input compatibility (the schema) and invocation
authority (the host's approval list) are separate checks. Listing a tool
never grants authority to call it.

## Limits

- The served cognitive operations are deterministic. Mahalath's resolution
  and Milcah's validation call no model. Keturah discovers and gates
  capabilities; it does not run cognition.
- Abigail's pre/during/post lifecycle adapter is Abigail's own M1 item.
  When it exists at a pin, it can be declared here.
- Isolated CI runs without the suppliers, so this example is skipped there.
- OQ-003 remains a collective question.

## IOMR amendment through SCL

`update_proposal` through SCL main `a84347d`, which contains the reviewed
`13f11014`.

| Item | Value |
| --- | --- |
| Base model revision | `3af8cf00e5b974a4823c30a4ab057866d1e509c8e1cb93ef7f885da8dca4549f` (unchanged) |
| Proposal | `proposal-674a997896e658dc92b04e03` |
| Revision | `0124931636a2…` → `5c0fd6d5fb7fb16170e5e3d1d76aa9f7fab54d287a4e2d66c23452ee360736cf` |
| Preview | Valid with 0 findings, nothing destructive, 79 changes. Candidate `bb352de2c55441b1f5683882655be6b7941ac263bba589c9bf517c0bce3e0f9c`; digest `c9063f223ba301e531dd7b4a54960ed78423cf726452459dacb5e45d00fd5e6f` |
| State | `proposed`, `approval_verified: false`. Nothing was approved. |

The amendment made three kinds of change:

- **Two sources:** the M1 tranche at `cd08cc7`, and this file at `be5707c`.
- **Evidence on three existing requirements:** inspection does not invoke,
  an offer is not permission, and a call without a handler is refused.
  These are recorded as observed evidence, not as fulfilment of the
  requirements.
- **One new stated requirement**, `requirement-unimplemented-capability-is-not-advertised`,
  which `specifies` the catalogue inspection model.

OQ-003 stays open.
