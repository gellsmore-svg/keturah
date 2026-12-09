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
    assert "result" in allowed
    assert revoked["error"] == absent["error"]
    assert after["result"]["tools"] == []
