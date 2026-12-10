# M2.7 native retention permissions

An operator enables automatic retention for one mind's domain with
`abigail --mind … retention enable --domain …`. Keturah provides the
existing MCP registry and invocation path. Abigail checks the retention
setting and current turn at invocation. The native host still controls trust,
and the proposal projection keeps its separate short-lived grant.

## Verified Codex configuration

Abigail's launcher works in Codex 0.174.0 with these two overrides:

```text
-c 'mcp_servers.abigail.default_tools_approval_mode="prompt"'
-c 'mcp_servers.abigail.tools={"abigail.retain"={approval_mode="approve"}}'
```

The quoted tool key in the inline TOML table is literal. A dotted CLI
override for the same tool still prompted in the initial trial. In the
successful trial Codex made two retention calls without a prompt and asked
before the explicit recall call. The fresh session answered from the trusted
hook's context after the operator cancelled its explicit recall call.
`abigail.propose` inherits the prompt and still requires a valid Abigail
lease. The launch retains the normal sandbox and shell approval policy.

Abigail #7 records the synthetic interactive Codex trial. The earlier
Claude Code 2.1.341 evidence is preserved there. For a repeat of that trial,
Abigail's runner grants only the exact `mcp__abigail__abigail.retain` and
`mcp__abigail__abigail.recall` native tools in its synthetic profile. The
Claude trial used the earlier retention implementation.

- [Abigail PR #7 and the synthetic native evidence](https://github.com/gellsmore-svg/Abigail/pull/7)
- [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
