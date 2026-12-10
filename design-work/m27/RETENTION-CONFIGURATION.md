# M2.7: the simplest configuration for one mind's automatic retention

10 December 2026. This covers Keturah's part of the M2.7 owner direction:
ordinary cognitive retention needs no per-contribution grant; native host
trust and permissions stay in force; there is no new identity or
intermediary machinery.

## What changed in Abigail (PR #7)

- `abigail.retain` is offered only when the operator has enabled
  retention for the mind's domain (`retention enable --domain …`). That
  domain-level opt-in is the only gate.
- The per-launch proposal lease is unchanged and still applies to
  `abigail.propose`. That is the right place for it: a proposal asks a
  human to adopt a change to a governing artefact. A retained record is
  the mind's own memory and is neither truth nor action.

## Host permissions: where per-item approval could creep back

| Host | Current Abigail launch setting | Effect on `retain` / `recall` | Status |
| --- | --- | --- | --- |
| Claude Code 2.1.341 (verified natively, Abigail `evidence/2026-12-10-m27`) | `--allowedTools mcp__abigail` | Run without prompting; other tools keep normal native permissions | Matches the direction |
| Codex 0.174.0 | `mcp_servers.abigail.default_tools_approval_mode = "prompt"` | **Every** MCP call, including each `retain`, asks the human to approve | Reintroduces per-item approval at the host level |

**Recommended Codex configuration, to verify on a real Codex session:**
- no prompt for `abigail.recall` and `abigail.retain`, which are ordinary
  cognition inside the enabled domain;
- keep the prompt for `abigail.propose` and any tool that writes outside
  the mind.

If Codex supports approval only per server, the simplest option is two
MCP server entries: a non-prompting one exposing `recall` and `retain`,
and a prompting one exposing `propose`. The Codex sandbox and the
`approval_policy` for shell and file actions stay as they are. Abigail
never needs them for retention.

**Not verified here.** Running Codex requires a separate provider, and
this session uses only its own authorised model. This is recorded as an
open question for a Codex-side check.

## Not added

No new identity infrastructure, signatures, participant grants or
capability intermediary. Keturah's discovery and host gate remain for
genuinely restricted or external operations.
