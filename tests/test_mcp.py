"""Tests for the minimal Keturah stdio MCP server."""

from __future__ import annotations

import io
import json
import sys
from typing import Any

from keturah import Registry, capability, manifest, run_stdio_server


def _make_demo_manifest() -> Registry:
    m = manifest(
        "demo",
        version="0.0.1",
        description="demo product",
        capabilities=[
            capability(
                "echo",
                "Return the message",
                input_schema={
                    "type": "object",
                    "properties": {"message": {"type": "string"}},
                    "required": ["message"],
                },
            )
        ],
    )
    return Registry([m])


def _capture_stdio(run_callable, inputs: list[str]) -> list[dict]:
    """Run a function that reads stdin / writes stdout and capture the JSON lines written."""
    old_stdin = sys.stdin
    old_stdout = sys.stdout
    try:
        sys.stdin = io.StringIO("\n".join(inputs) + "\n")
        out = io.StringIO()
        sys.stdout = out
        run_callable()
        raw = out.getvalue().strip()
        if not raw:
            return []
        return [json.loads(line) for line in raw.splitlines() if line.strip()]
    finally:
        sys.stdin = old_stdin
        sys.stdout = old_stdout


def test_tools_list_from_registry(monkeypatch):
    reg = _make_demo_manifest()

    # Send initialize + tools/list
    responses = _capture_stdio(
        lambda: run_stdio_server(reg, handlers={"demo.echo": lambda **k: k}),
        [
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
        ],
    )

    # We should have at least the tools/list response
    list_resp = next((r for r in responses if r.get("id") == 2), None)
    assert list_resp is not None
    tools = list_resp["result"]["tools"]
    names = [t["name"] for t in tools]
    assert "demo.echo" in names
    assert any(t["name"] == "demo.echo" for t in tools)


def test_tools_list_hides_tools_without_handlers():
    reg = Registry([
        manifest(
            "demo",
            capabilities=[
                capability("echo", "Return the message"),
                capability("planned", "Declared but not executable yet"),
            ],
        )
    ])

    responses = _capture_stdio(
        lambda: run_stdio_server(reg, handlers={"demo.echo": lambda **k: k}),
        [
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}),
        ],
    )

    tools = responses[-1]["result"]["tools"]
    assert [tool["name"] for tool in tools] == ["demo.echo"]


def test_tool_call_executes_handler():
    reg = _make_demo_manifest()

    def echo_handler(message: str = "") -> dict[str, Any]:
        return {"received": message, "ok": True}

    responses = _capture_stdio(
        lambda: run_stdio_server(reg, handlers={"demo.echo": echo_handler}),
        [
            json.dumps({"jsonrpc": "2.0", "id": 10, "method": "initialize"}),
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 11,
                    "method": "tools/call",
                    "params": {"name": "demo.echo", "arguments": {"message": "hello from test"}},
                }
            ),
        ],
    )

    call_resp = next((r for r in responses if r.get("id") == 11), None)
    assert call_resp is not None
    assert "result" in call_resp
    content = call_resp["result"]["content"][0]
    assert content["type"] == "text"
    parsed = json.loads(content["text"])
    assert parsed["received"] == "hello from test"
    assert parsed["ok"] is True


def test_unknown_tool_returns_error():
    reg = _make_demo_manifest()

    responses = _capture_stdio(
        lambda: run_stdio_server(reg, handlers={}),
        [
            json.dumps({"jsonrpc": "2.0", "id": 99, "method": "tools/call", "params": {"name": "no.such.tool"}}),
        ],
    )

    err = responses[-1]
    assert "error" in err
    assert "not found" in err["error"]["message"].lower() or "Tool not found" in err["error"]["message"]


def test_malformed_frames_return_jsonrpc_errors():
    """Review M2: parse / invalid-request must not be silent."""
    reg = _make_demo_manifest()
    responses = _capture_stdio(
        lambda: run_stdio_server(reg, handlers={"demo.echo": lambda **k: k}),
        [
            "{not json",
            "42",
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}),
        ],
    )
    assert len(responses) == 3
    assert responses[0]["error"]["code"] == -32700  # Parse error
    assert responses[0]["id"] is None
    assert responses[1]["error"]["code"] == -32600  # Invalid Request
    assert responses[2]["id"] == 1 and "result" in responses[2]


def test_observe_contract_evolution_without_invoking():
    from keturah.mcp import tool_contract_revision

    invoked = []

    def local_lookup(format):
        invoked.append(format)
        return {"format": format}

    guides = manifest("guides", capabilities=[
        capability("lookup", "Find a guide"),
        capability("explain", "Explain a guide", kind="prompt"),
    ])

    def observe(formats, version):
        notes = manifest("notes", version=version, capabilities=[
            capability("lookup", "Find a note", input_schema={
                "type": "object",
                "properties": {"format": {"enum": formats}},
                "required": ["format"],
            }),
        ])
        registry = Registry([notes, guides])
        assert registry.find("guides.explain")[1].kind == "prompt"
        assert {tool["name"] for tool in registry.to_mcp()["tools"]} == {
            "notes.lookup", "guides.lookup",
        }
        response, = _capture_stdio(
            lambda: run_stdio_server(registry, handlers={"notes.lookup": local_lookup}),
            [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})],
        )
        tool, = response["result"]["tools"]
        return tool

    prior = observe(["text"], "1")
    compatible = observe(["text", "markdown"], "2")
    incompatible = observe(["markdown"], "2")
    assert prior["name"] == compatible["name"] == incompatible["name"] == "notes.lookup"
    assert tool_contract_revision(prior) == tool_contract_revision(observe(["text"], "2"))
    assert len({tool_contract_revision(tool) for tool in (prior, compatible, incompatible)}) == 3
    assert tool_contract_revision(prior) == tool_contract_revision(dict(reversed(list(prior.items()))))

    # A consumer compatibility check for this fixture's one required enum input.
    previous_inputs = set(prior["inputSchema"]["properties"]["format"]["enum"])
    assert previous_inputs <= set(compatible["inputSchema"]["properties"]["format"]["enum"])
    assert not previous_inputs <= set(incompatible["inputSchema"]["properties"]["format"]["enum"])
    assert invoked == []


def test_absent_denied_and_non_served_are_indistinguishable_to_caller():
    def should_not_run():
        raise AssertionError("Discovery and refusal must not invoke a handler")

    private = capability("lookup", "Search the private notes")
    requests = [
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                    "params": {"name": "notes.lookup"}}),
    ]

    def public_view(declarations, hosted, *, permitted):
        # The host applies its disclosure and invocation policy before serving.
        registry = Registry([manifest("notes", capabilities=declarations)])
        handlers = hosted if permitted else {}
        return _capture_stdio(lambda: run_stdio_server(registry, handlers=handlers), requests)

    absent = public_view([], {}, permitted=True)
    denied = public_view([private], {"notes.lookup": should_not_run}, permitted=False)
    non_served = public_view([private], {}, permitted=True)
    assert absent == denied == non_served
    assert absent[0]["result"] == {"tools": []}
    assert absent[1]["error"]["code"] == -32601


def test_installed_products_declare_themselves(capsys):
    from keturah import Registry, capability, manifest
    from keturah.mcp import discover_products

    class Point:
        def __init__(self, name, target):
            self.name, self._target = name, target

        def load(self):
            return self._target

    def good():
        product = manifest("ed", version="1", capabilities=[capability("explore_word", "Explore a word", input_schema={"type": "object"})])
        return product, {"explore_word": lambda **kw: {"ok": kw}}

    def broken():
        raise RuntimeError("no corpus configured")

    registry, handlers = Registry(), {}
    added = discover_products(registry, handlers, entry_points=[Point("ed", good), Point("bad", broken)])
    assert added == ["ed"] and registry.products() == ["ed"]
    assert set(handlers) == {"ed.explore_word"}
    assert "product 'bad' not loaded: no corpus configured" in capsys.readouterr().err
    assert discover_products(registry, handlers, entry_points=[Point("ed", good)]) == []
    tools = [tool["name"] for tool in registry.to_mcp(namespaced=True)["tools"]]
    assert tools == ["ed.explore_word"]
