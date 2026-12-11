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


def test_revocation_masks_oversize_and_handler_failures(monkeypatch):
    name = "memory.recall"
    registry = Registry([manifest("memory", capabilities=[capability("recall", "Read a memory")])])
    granted = [True]

    def policy(*_):
        return granted[0]

    def handler(branch):
        granted[0] = False
        if branch == "exception":
            raise RuntimeError("private detail")
        return "x" * 500

    for branch in ("exception", "oversize"):
        granted[0] = True
        request = {"id": 1, "method": "tools/call", "params": {"name": name, "arguments": {"branch": branch}}}
        monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(request)))
        output = io.StringIO()
        monkeypatch.setattr("sys.stdout", output)
        run_stdio_server(registry, handlers={name: handler}, authorize=policy, max_result_bytes=100)
        assert json.loads(output.getvalue())["error"] == {"code": -32601, "message": "Tool unavailable"}


def test_declared_argument_validation_precedes_handler_and_policy_errors_fail_closed(monkeypatch):
    name = "memory.recall"
    registry = Registry([manifest("memory", capabilities=[capability("recall", "Read a memory")])])
    req = {"id": 1, "method": "tools/call", "params": {"name": name, "arguments": {"query": 1}}}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(req)))
    output = io.StringIO()
    monkeypatch.setattr("sys.stdout", output)

    def handler(**_):
        raise AssertionError("invalid arguments reached handler")

    run_stdio_server(
        registry, handlers={name: handler}, authorize=lambda *_: True,
        validate_arguments=lambda tool, args: tool["name"] == name and isinstance(args.get("query"), str),
    )
    assert json.loads(output.getvalue())["error"]["code"] == -32602

    def unavailable(*_):
        raise RuntimeError("private policy error")

    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(req)))
    output = io.StringIO()
    monkeypatch.setattr("sys.stdout", output)
    run_stdio_server(registry, handlers={name: handler}, authorize=unavailable)
    assert json.loads(output.getvalue())["error"] == {"code": -32601, "message": "Tool unavailable"}


def test_cognitive_write_policy_is_distinct_from_read_and_proposal(monkeypatch):
    registry = Registry([manifest("mind", capabilities=[
        capability("recall", "Read current evidence"),
        capability("retain", "Retain selected understanding"),
        capability("select_inquiry", "Retain an inquiry decision"),
        capability("propose", "Stage a governing proposal"),
    ])])
    approved = {tool["name"]: tool_contract_revision(tool) for tool in registry.to_mcp()["tools"]}
    names = ["mind.recall", "mind.retain", "mind.select_inquiry", "mind.propose"]
    calls = []

    def handler(name):
        calls.append(name)
        if name == "mind.select_inquiry":
            approved.pop("mind.retain")
            approved.pop("mind.select_inquiry")
        return name

    allowed = {"mind.recall", "mind.retain", "mind.select_inquiry"}
    requests = [{"id": 1, "method": "tools/list"}, *[
        {"id": i, "method": "tools/call", "params": {"name": name}}
        for i, name in enumerate([*names, "mind.retain", "mind.recall"], 2)
    ]]
    monkeypatch.setattr("sys.stdin", io.StringIO("\n".join(map(json.dumps, requests))))
    output = io.StringIO()
    monkeypatch.setattr("sys.stdout", output)
    run_stdio_server(registry, handlers={n: lambda n=n: handler(n) for n in names},
                     authorize=lambda n, revision: n in allowed and approved.get(n) == revision)
    listed, recall, retained, revoked, denied, stopped, subsequent = map(json.loads, output.getvalue().splitlines())
    assert {t["name"] for t in listed["result"]["tools"]} == allowed
    assert {"result"} <= recall.keys() & retained.keys() & subsequent.keys()
    assert revoked["error"] == denied["error"] == stopped["error"]
    assert calls == ["mind.recall", "mind.retain", "mind.select_inquiry", "mind.recall"]
