"""M1: discover actual cognitive supplier contracts and invoke them only with host approval.

Opt-in example (isolated CI does not need the suppliers). Point each root at a
checkout of the pinned commit; anything else is refused:

    KETURAH_TIRZAH_ROOT  KETURAH_MAHALATH_ROOT  KETURAH_ABIGAIL_ROOT  KETURAH_MILCAH_ROOT

    python examples/cognitive_suppliers.py      # runs a real stdio MCP session
    python -m pytest -q examples/check_cognitive_suppliers.py

Keturah only describes what each supplier actually implements at its pin.
Listing calls no supplier. Identity (namespaced tool name), contract revision
(fingerprint of the visible declaration), input compatibility (schema) and
invocation authority (the host's approval) are separate checks. Capabilities a
supplier does not implement, or that need host-held objects and so cannot be
served as tools, are reported as unavailable with the reason.
"""

from __future__ import annotations

import hashlib
import importlib
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
SUPPLIERS = {
    "tirzah": ("KETURAH_TIRZAH_ROOT", "0dddf755e022c4eed8d19cd2244ab8deef0d6e58"),
    "mahalath": ("KETURAH_MAHALATH_ROOT", "efdef76"),
    "abigail": ("KETURAH_ABIGAIL_ROOT", "533743b11ff1db7b35f9e0848570941a2171da4b"),
    "milcah": ("KETURAH_MILCAH_ROOT", "2ebb410"),
}
# (tool, module, attribute) for every operation Keturah serves.
SERVED = {
    "tirzah.page_latest": ("tirzah", "tirzah.experimental.semantic_engine", "SemanticEngine.page_latest"),
    "mahalath.resolve_occurrence": ("mahalath", "mahalath.tirzah_intake", "TirzahLexicon.resolve"),
    "milcah.validate_request": ("milcah", "milcah.contract", "validate_specialist_request"),
    "milcah.validate_result": ("milcah", "milcah.contract", "validate_specialist_result"),
}
# Reported, never served: what is missing and why.
UNAVAILABLE = {
    "abigail.pre_turn": "not implemented at the pin (no pre-turn hook in abigail.harness)",
    "abigail.during_turn": "not implemented at the pin (no during-turn hook in abigail.harness)",
    "abigail.reflection_turn": "library only: HarnessTurns.run needs host-held mind, gateway and reasoner objects",
    "abigail.quiet_worker": "library only: run_once needs host callbacks that own authority and publication",
    "mahalath.admit_or_evolve": "not served: writes meaning and needs the host's own authority, not a listed tool",
}
TEXT = {"type": "string", "minLength": 1, "maxLength": 200}


def pinned_roots() -> dict:
    """Check every supplier checkout against its pin and put it on the path."""
    roots = {}
    for name, (variable, pin) in SUPPLIERS.items():
        root = Path(os.environ[variable]).resolve()
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
        if not head.stdout.strip().startswith(pin):
            raise SystemExit(f"{name} checkout is at {head.stdout.strip()}, expected {pin}")
        roots[name] = head.stdout.strip()
        if str(root / "src") not in sys.path:
            sys.path.insert(0, str(root / "src"))
    return roots


def provenance(commits: dict) -> dict:
    """Exact declaration provenance: supplier commit, module, attribute and signature digest."""
    from tirzah.experimental.features import API_FEATURES

    if not {"discovery-paging", "work-records"} <= API_FEATURES:
        raise SystemExit("Tirzah at the pin lacks the declared features")
    records = {}
    for tool, (supplier, module, attribute) in SERVED.items():
        target = importlib.import_module(module)
        for part in attribute.split("."):
            target = getattr(target, part)
        signature = str(inspect.signature(target))
        records[tool] = {
            "supplier": supplier,
            "commit": commits[supplier],
            "module": module,
            "attribute": attribute,
            "signature_sha256": hashlib.sha256(signature.encode()).hexdigest()[:16],
        }
    return records


def catalogue(engine, principal, scope, lexicon_scope):
    """A Keturah registry plus handlers bound to the host's engine, principal and scopes."""
    from keturah import Registry, capability, manifest
    from mahalath.tirzah_intake import TirzahLexicon
    from milcah.contract import validate_specialist_request, validate_specialist_result
    from tirzah.experimental.consumer import Ref

    lexicon = TirzahLexicon(engine, principal, lexicon_scope)

    def page_latest(kind, after=None):
        page = engine.page_latest(principal, scope, kind, after=after, limit=8)
        return {"refs": [ref.data() for ref in page["refs"]], "next": page["next"]}

    def resolve_occurrence(source_key, source_revision, expression):
        source = Ref("source", lexicon.key(source_key), source_revision)
        found = lexicon.occurrences(source, expression, "mcp")
        if not found:
            return {"state": "not-found"}
        result = lexicon.resolve(found[0])
        return {"state": result.state, "candidates": [[c.meaning_id, c.revision] for c in result.candidates]}

    registry = Registry([
        manifest("tirzah", version="experimental-v1+m1", capabilities=[
            capability("page_latest", "Page visible latest references in the host's scope", input_schema={
                "type": "object",
                "properties": {"kind": {"enum": ["source", "entity", "assertion", "work"]}, "after": TEXT},
                "required": ["kind"], "additionalProperties": False}),
        ]),
        manifest("mahalath", version="tirzah-intake-m1", capabilities=[
            capability("resolve_occurrence", "Resolve an expression in a stored input to existing, ambiguous or deferred",
                       input_schema={"type": "object", "properties": {
                           "source_key": TEXT, "source_revision": {"type": "integer", "minimum": 1}, "expression": TEXT},
                           "required": ["source_key", "source_revision", "expression"], "additionalProperties": False}),
        ]),
        manifest("milcah", capabilities=[
            capability("validate_request", "Validate a specialist request (no model call)", input_schema={
                "type": "object", "properties": {"request": {"type": "object"}}, "required": ["request"],
                "additionalProperties": False}),
            capability("validate_result", "Validate a specialist result (no model call)", input_schema={
                "type": "object", "properties": {"result": {"type": "object"}}, "required": ["result"],
                "additionalProperties": False}),
        ]),
    ])
    handlers = {
        "tirzah.page_latest": page_latest,
        "mahalath.resolve_occurrence": resolve_occurrence,
        "milcah.validate_request": lambda request: {"findings": validate_specialist_request(request)},
        "milcah.validate_result": lambda result: {"findings": validate_specialist_result(result)},
    }
    return registry, handlers


class HostGate:
    """The host's own decision to invoke a discovered tool.

    A tool must be listed by the server, its visible declaration must match the
    contract revision the host approved, and the host must have approved it.
    The caller sees the same 'unavailable' for absent, unserved, unapproved
    and drifted tools; the host keeps the actual reason.
    """

    def __init__(self, approved: dict[str, str]):
        self.approved = dict(approved)
        self.log: list[tuple[str, str]] = []

    def decide(self, name: str, listing: list[dict]) -> bool:
        from keturah.mcp import tool_contract_revision

        listed = {tool["name"]: tool for tool in listing}
        if name not in listed:
            reason = "absent-or-unserved"
        elif name not in self.approved:
            reason = "not-approved"
        elif tool_contract_revision(listed[name]) != self.approved[name]:
            reason = "declaration-drift"
        else:
            reason = "approved"
        self.log.append((name, reason))
        return reason == "approved"


SERVER = """
import json, os, sys
from pathlib import Path
sys.path[:0] = json.loads(os.environ["KETURAH_EXAMPLE_PATHS"])
sys.path.insert(0, %r)
import cognitive_suppliers as example
from keturah.mcp import run_stdio_server
from tirzah.experimental.consumer import open_json
engine = open_json(Path(os.environ["KETURAH_EXAMPLE_STORE"]), administrator="host-admin")
registry, handlers = example.catalogue(engine, "host-reader", "audit", "lexicon")
log = Path(os.environ["KETURAH_EXAMPLE_CALLS"])
def counted(name, handler):
    def call(**arguments):
        with log.open("a") as out:
            out.write(name + "\\n")
        return handler(**arguments)
    return call
run_stdio_server(registry, handlers={n: counted(n, h) for n, h in handlers.items()})
""" % str(HERE.parent)


def seed_store(path: Path) -> None:
    """Host-side setup: grants, one audit source and one lexicon input with an admitted meaning."""
    from mahalath.tirzah_intake import TirzahLexicon
    from tirzah.experimental.consumer import open_json

    engine = open_json(path, administrator="host-admin")
    with engine.edit("host-admin", engine.revision("host-admin", "audit")) as change:
        change.grant("host-reader", "audit", {"read"})
        change.grant("host-reader", "lexicon", {"read"})
        change.grant("host-writer", "lexicon", {"read", "write", "configure"})
        change.source("restore-note", "audit", "Restore observed on a clean machine.")
    writer = TirzahLexicon(engine, "host-writer", "lexicon")
    writer.configure()
    source = writer.record_input("turn-1", "Verified means the restore succeeded on a clean machine.")
    writer.admit("verified", "a successful clean-machine restore", writer.occurrences(source, "verified", "t1"))


class Session:
    """A minimal MCP client over stdio, standing in for an existing harness."""

    def __init__(self, store: Path, calls: Path):
        env = {**os.environ, "KETURAH_EXAMPLE_STORE": str(store), "KETURAH_EXAMPLE_CALLS": str(calls),
               "KETURAH_EXAMPLE_PATHS": json.dumps([p for p in sys.path if p])}
        self.process = subprocess.Popen([sys.executable, "-c", SERVER], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, text=True, env=env)
        self.next_id = 0

    def request(self, method, params=None):
        self.next_id += 1
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.next_id, "method": method,
                                             "params": params or {}}) + "\n")
        self.process.stdin.flush()
        return json.loads(self.process.stdout.readline())

    def close(self):
        self.process.stdin.close()
        self.process.wait(timeout=10)


def run(directory: Path) -> dict:
    from keturah.mcp import tool_contract_revision

    commits = pinned_roots()
    declared = provenance(commits)
    store, calls = directory / "memory.json", directory / "calls.log"
    seed_store(store)
    calls.write_text("")
    session = Session(store, calls)
    try:
        session.request("initialize")
        listing = session.request("tools/list")["result"]["tools"]
        calls_after_listing = calls.read_text().split()
        revisions = {tool["name"]: tool_contract_revision(tool) for tool in listing}
        # The host approves two tools at the revisions it reviewed; it does not approve validate_result.
        gate = HostGate({"mahalath.resolve_occurrence": revisions["mahalath.resolve_occurrence"],
                         "tirzah.page_latest": revisions["tirzah.page_latest"]})

        def invoke(name, arguments, listed=listing):
            if not gate.decide(name, listed):
                return {"unavailable": True}
            reply = session.request("tools/call", {"name": name, "arguments": arguments})
            return json.loads(reply["result"]["content"][0]["text"]) if "result" in reply else {"error": reply["error"]["message"]}

        resolved = invoke("mahalath.resolve_occurrence",
                          {"source_key": "turn-1", "source_revision": 1, "expression": "Verified"})
        paged = invoke("tirzah.page_latest", {"kind": "source"})
        not_approved = invoke("milcah.validate_result", {"result": {}})
        absent = invoke("abigail.pre_turn", {})
        drifted_listing = [dict(tool, description=tool["description"] + " (changed)") if tool["name"] == "tirzah.page_latest" else tool
                           for tool in listing]
        drift = invoke("tirzah.page_latest", {"kind": "source"}, drifted_listing)
    finally:
        session.close()
    return {
        "suppliers": commits,
        "declarations": declared,
        "listed": sorted(revisions),
        "unavailable": UNAVAILABLE,
        "supplier_calls_during_listing": calls_after_listing,
        "invocations": {"resolve_verified": resolved, "page_audit_sources": paged,
                        "milcah_result_unapproved": not_approved, "abigail_pre_turn_absent": absent,
                        "page_after_declaration_drift": drift},
        "host_decisions": gate.log,
        "supplier_calls_total": calls.read_text().split(),
    }


if __name__ == "__main__":
    import tempfile

    sys.path.insert(0, str(HERE.parent))
    with tempfile.TemporaryDirectory(prefix="keturah-m1-") as directory:
        print(json.dumps(run(Path(directory)), indent=2))
