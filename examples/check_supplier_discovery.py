from copy import deepcopy

import pytest

from keturah.mcp import _callable_tools_result, tool_contract_revision
from supplier_discovery import supplier_catalogue
from tirzah.experimental.consumer import Unavailable, open_json


def test_real_suppliers_remain_host_authorised(tmp_path):
    store = open_json(tmp_path / "semantic.json", administrator="host")
    with store.edit("host", store.revision("host", "audit")) as tx:
        source = tx.source("fixture", "audit", "Restore observed.")
        tx.grant("reader", "audit", {"read"})

    registry, handlers = supplier_catalogue(store, "reader", source)
    calls = []

    def read(**params):
        calls.append(params)
        return handlers["tirzah.read_source"](**params)

    discovery = _callable_tools_result(registry.to_mcp(), {"tirzah.read_source": read})
    assert calls == []
    tool, = discovery["tools"]
    assert tool["name"] == "tirzah.read_source"
    broader = deepcopy(tool)
    broader["inputSchema"]["properties"]["source"]["enum"].append("other")
    assert tool_contract_revision(broader) != tool_contract_revision(tool)
    assert set(tool["inputSchema"]["properties"]["source"]["enum"]) <= set(
        broader["inputSchema"]["properties"]["source"]["enum"]
    )
    assert read(source="fixture")["text"] == "Restore observed."
    assert handlers["milcah.validate_request"](request={"query": "Readiness follows."}) == {"findings": []}
    assert handlers["milcah.validate_request"](request={})["findings"]

    denied_catalogue, denied_handlers = supplier_catalogue(store, "guest", source)
    assert _callable_tools_result(denied_catalogue.to_mcp(), {}) == {"tools": []}
    assert _callable_tools_result({"tools": []}, handlers) == {"tools": []}
    with pytest.raises(Unavailable):
        denied_handlers["tirzah.read_source"](source="fixture")
