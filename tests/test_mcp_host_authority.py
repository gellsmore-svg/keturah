import io
import json

from keturah import Registry, capability, manifest
from keturah.mcp import run_stdio_server, tool_contract_revision


def test_scope_and_declaration_are_rechecked_after_discovery(monkeypatch):
    registry = Registry([manifest("memory", capabilities=[capability("recall", "Read a memory")])])
    tool = registry.to_mcp(namespaced=True)["tools"][0]
    approved = {"memory.recall": tool_contract_revision(tool)}
    requests = [
        {"id": 1, "method": "tools/list"},
        {"id": 2, "method": "tools/call", "params": {"name": "memory.recall"}},
        {"id": 3, "method": "tools/call", "params": {"name": "memory.recall"}},
        {"id": 4, "method": "tools/call", "params": {"name": "memory.absent"}},
        {"id": 5, "method": "tools/list"},
    ]
    monkeypatch.setattr("sys.stdin", io.StringIO("\n".join(map(json.dumps, requests))))
    output = io.StringIO()
    monkeypatch.setattr("sys.stdout", output)

    def recall():
        approved.clear()
        return []

    run_stdio_server(
        registry, handlers={"memory.recall": recall},
        authorize=lambda name, revision: approved.get(name) == revision,
    )
    listed, allowed, revoked, absent, after = map(json.loads, output.getvalue().splitlines())
    assert listed["result"]["tools"] == [tool]
    assert allowed["error"] == absent["error"]
    assert revoked["error"] == absent["error"]
    assert after["result"]["tools"] == []


def test_invalid_and_oversize_frames_leave_server_usable(monkeypatch):
    registry = Registry([manifest("memory", capabilities=[capability("recall", "Read a memory")])])
    name = "memory.recall"
    calls = []

    def recall(size):
        calls.append(size)
        return "x" * size

    requests = [
        {"id": 1, "method": "tools/call", "params": []},
        {"id": 2, "method": "tools/call", "params": {"name": name, "arguments": []}},
        {"id": 3, "method": "tools/call", "params": {"name": name, "arguments": {"size": 400}}},
        {"id": 4, "method": "tools/call", "params": {"name": name, "arguments": {"size": 1}}},
    ]
    monkeypatch.setattr("sys.stdin", io.StringIO("\n".join(map(json.dumps, requests))))
    output = io.StringIO()
    monkeypatch.setattr("sys.stdout", output)
    run_stdio_server(registry, handlers={name: recall}, authorize=lambda *_: True, max_result_bytes=150)
    invalid_params, invalid_args, excess, result = map(json.loads, output.getvalue().splitlines())
    assert invalid_params["error"] == invalid_args["error"] == {"code": -32602, "message": "Invalid params"}
    assert "size limit" in excess["error"]["message"]
    assert result["result"]["content"][0]["text"] == '"x"'
    assert calls == [400, 1]
