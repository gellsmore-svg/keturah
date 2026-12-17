"""Minimal stdio MCP server for Keturah manifests.

Implements enough of the Model Context Protocol (stdio transport) for coding
agents (Codex CLI, Claude Code, Cursor, etc.) to discover and call family tools.

See the plan in Noa/docs/codex-integration-plan.md:
- Keturah is the linchpin: serves manifests as MCP tools.
- Thin adapter: the server uses Registry.to_mcp() for discovery and a dispatch
  table of handlers for execution.
- Reusable: the same server can back Codex, Claude Code, etc.

This module is pure stdlib + the existing keturah types. No extra dependencies.

Usage (example):
    from keturah import Registry, manifest, capability
    from keturah.mcp import run_stdio_server

    m = manifest("demo", capabilities=[capability("echo", "Echo back", input_schema=...)])
    reg = Registry([m])

    def echo_handler(text: str) -> dict:
        return {"echo": text}

    run_stdio_server(reg, handlers={"echo": echo_handler})
"""

from __future__ import annotations

import hashlib
import json
import sys
from typing import Any, Callable, Mapping

from .registry import Registry


def tool_contract_revision(tool: Mapping[str, Any]) -> str:
    """Fingerprint one already-visible MCP tool declaration.

    This identifies exact projected content, including schemas and metadata.
    Compare it against an earlier observation of the same namespaced tool.
    Compatibility and invocation authority require separate checks.
    """
    encoded = json.dumps(dict(tool), sort_keys=True, separators=(",", ":"), allow_nan=False)
    return "sha256:" + hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _write_json(obj: dict[str, Any]) -> None:
    """Write a single JSON-RPC message (one line, flushed)."""
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _error_response(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": code, "message": message},
    }


def _callable_tools_result(result: dict[str, Any], handlers: Mapping[str, Callable[..., Any]]) -> dict[str, Any]:
    """Restrict MCP tools/list to tools this server can actually execute."""
    handler_names = set(handlers)
    tools = [
        tool for tool in result.get("tools", [])
        if isinstance(tool, dict) and tool.get("name") in handler_names
    ]
    return {**result, "tools": tools}


def run_stdio_server(
    registry: Registry,
    *,
    handlers: Mapping[str, Callable[..., Any]] | None = None,
    server_name: str = "keturah-mcp",
    server_version: str | None = None,
    authorize: Callable[[str, str], bool] | None = None,
    max_result_bytes: int | None = None,
    validate_arguments: Callable[[Mapping[str, Any], dict], bool] | None = None,
) -> None:
    """Run a blocking stdio MCP server.

    - Listens on stdin for JSON-RPC requests (one per line).
    - Responds on stdout.
    - Uses the provided Registry for ``tools/list`` (namespaced by default).
    - Dispatches ``tools/call`` to the matching handler (keyed by the MCP tool name).

    handlers: mapping from tool name (as exposed by registry.to_mcp(), usually
              "product.name" when using Registry) to a callable that accepts
              **kwargs from the tool arguments and returns a JSON-serializable result.

    authorize: optional host policy consulted with the name and exact declaration
              fingerprint before discovery, invocation, and result publication.
              A refusal after invocation withholds the result. Handlers remain
              responsible for authorising any mutation at their own commit boundary.
    max_result_bytes: optional encoded byte limit for result content.
    validate_arguments: optional host validator for the tool's exact declaration
                        and incoming arguments, after admission.

    The server is intentionally minimal and synchronous. It is suitable for
    local stdio MCP clients. For production use, wrap in a small process manager.
    """
    if max_result_bytes is not None and (
        type(max_result_bytes) is not int or max_result_bytes <= 0
    ):
        raise ValueError("max_result_bytes must be a positive integer.")
    handlers = dict(handlers or {})
    if server_version is None:
        try:
            from importlib.metadata import version as _pkg_version

            server_version = _pkg_version("keturah")
        except Exception:
            server_version = "0.0.0+local"

    def allowed(tool):
        if authorize is None:
            return True
        try:
            return authorize(tool["name"], tool_contract_revision(tool)) is True
        except Exception:
            return False

    def visible_tools():
        result = _callable_tools_result(registry.to_mcp(namespaced=True), handlers)
        result["tools"] = [tool for tool in result["tools"] if allowed(tool)]
        return result

    def declaration(name):
        return next((tool for tool in visible_tools()["tools"] if tool["name"] == name), None)

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            # JSON-RPC 2.0 §4.2: Parse error, id null (review M2).
            _write_json(_error_response(None, -32700, "Parse error"))
            continue

        if not isinstance(req, dict):
            # JSON-RPC 2.0 §4.2: Invalid Request (review M2).
            _write_json(_error_response(None, -32600, "Invalid Request"))
            continue

        method = req.get("method")
        req_id = req.get("id")
        params = req.get("params")
        if params is None:
            params = {}

        # Notifications (no id) are fire-and-forget
        if req_id is None:
            continue

        if not isinstance(params, dict):
            _write_json(_error_response(req_id, -32602, "Invalid params"))
            continue

        if method == "initialize":
            _write_json(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {"listChanged": False},
                        },
                        "serverInfo": {
                            "name": server_name,
                            "version": server_version,
                        },
                    },
                }
            )
            continue

        if method == "tools/list":
            # Always return the current view from the registry
            result = visible_tools()
            _write_json({"jsonrpc": "2.0", "id": req_id, "result": result})
            continue

        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments")
            if arguments is None:
                arguments = {}
            if not isinstance(arguments, dict):
                _write_json(_error_response(req_id, -32602, "Invalid params"))
                continue

            if not name:
                _write_json(_error_response(req_id, -32602, "Missing tool name"))
                continue

            if not isinstance(name, str):
                _write_json(_error_response(req_id, -32602, "Invalid params"))
                continue

            admitted = None
            if authorize is not None or validate_arguments is not None:
                admitted = declaration(name)
                if admitted is None:
                    _write_json(_error_response(req_id, -32601, "Tool unavailable"))
                    continue
            handler = handlers.get(name)
            if handler is None:
                _write_json(
                    _error_response(req_id, -32601, f"Tool not found or no handler: {name}")
                )
                continue

            status = None
            content = None
            try:
                if validate_arguments is not None and validate_arguments(admitted, arguments) is not True:
                    status = (-32602, "Invalid params")
                else:
                    raw_result = handler(**arguments) if callable(handler) else handler
                    if isinstance(raw_result, dict) and "content" in raw_result:
                        content = raw_result["content"]
                        if not isinstance(content, list) or any(
                            not isinstance(block, dict) or not isinstance(block.get("type"), str)
                            or (block["type"] == "text" and not isinstance(block.get("text"), str))
                            for block in content
                        ):
                            raise ValueError("Invalid MCP content blocks")
                    else:
                        payload = json.dumps(raw_result, ensure_ascii=False, default=str, allow_nan=False)
                        content = [{"type": "text", "text": payload}]
                    size = len(json.dumps(content, ensure_ascii=False, allow_nan=False).encode("utf-8"))
                    if max_result_bytes is not None and size > max_result_bytes:
                        status = (-32603, "Tool response exceeds its size limit")
            except Exception as exc:
                message = "Tool execution failed" if authorize is not None else f"Tool execution failed: {exc}"
                status = (-32603, message)

            if admitted is not None and declaration(name) != admitted:
                status = (-32601, "Tool unavailable")
            if status is not None:
                _write_json(_error_response(req_id, *status))
            else:
                _write_json({"jsonrpc": "2.0", "id": req_id, "result": {"content": content}})
            continue

        # Unknown method
        if req_id is not None:
            _write_json(_error_response(req_id, -32601, f"Method not found: {method}"))


PRODUCT_GROUP = "keturah.products"


def discover_products(registry: Registry, handlers: dict[str, Callable[..., Any]], *, entry_points=None) -> list[str]:
    """Add every installed product that declares itself in the ``keturah.products`` group.

    Each entry point names a callable returning ``(manifest, handlers)``: the
    product's own manifest and a mapping of tool name to handler. Keturah does
    not import products by name, and a product that fails to load is reported
    on stderr and skipped. A product already in the registry is not added twice.
    Handlers are registered under the plain name and as ``product.name``.
    """
    if entry_points is None:
        from importlib.metadata import entry_points as _entry_points

        entry_points = _entry_points(group=PRODUCT_GROUP)
    added = []
    for point in entry_points:
        try:
            manifest, product_handlers = point.load()()
        except Exception as exc:  # a broken product must not stop the others
            print(f"keturah-mcp: product {point.name!r} not loaded: {exc}", file=sys.stderr)
            continue
        if manifest.product in registry.products():
            continue
        registry.add(manifest)
        for name, handler in (product_handlers or {}).items():
            short = name.split(".", 1)[1] if name.startswith(f"{manifest.product}.") else name
            handlers[f"{manifest.product}.{short}"] = handler
        added.append(manifest.product)
    return added


def main(argv: list[str] | None = None) -> None:
    """Entry point for the Keturah MCP stdio server.

    Run as:
        keturah-mcp                 # uses family tools if available
        keturah-mcp --demo          # self-contained demo only

    The server speaks Model Context Protocol over stdio so that Codex CLI,
    Claude Code, Cursor, etc. can discover (tools/list) and invoke family
    capabilities.
    """
    import argparse

    parser = argparse.ArgumentParser(description="Keturah MCP stdio server")
    parser.add_argument("--demo", action="store_true", help="Use only the built-in demo manifest (no real product imports)")
    parser.add_argument("--name", default="keturah-mcp", help="Server name reported to clients")
    args = parser.parse_args(argv)

    handlers: dict[str, Callable[..., Any]] = {}
    reg: Registry

    if not args.demo:
        try:
            from tirzah.manifest import family_registry

            reg = family_registry()

            # Tirzah's own MCP handlers (the "memory in" seam: search_memory, …).
            # Defensive by construction — no live DB needed to register.
            try:
                from tirzah.mcp_handlers import build_handlers as _tirzah_handlers

                handlers.update(_tirzah_handlers())
            except Exception:
                pass  # tirzah memory handlers not available

            # Hanani's reasoning-slice handlers (ingest_and_assess, corpus_summary).
            try:
                from hanani.mcp_handlers import build_handlers as _hanani_handlers

                handlers.update(_hanani_handlers())
            except Exception:
                pass  # hanani handlers not available

            # Try to provide real(ish) handlers for tools that can be called safely
            # Note: full "tirzah.ask" needs a configured Tirzah runtime + DB.
            # We wire the ones that are importable with minimal state.
            try:
                from tirzah.semantic import annotate as tirzah_annotate
                from tirzah.semantic import make_resolver  # may exist for default

                def semantic_handler(terms: list[str] | None = None, **_kw) -> dict[str, Any]:
                    terms = terms or []
                    # Best-effort default resolver (Mahalath if present)
                    try:
                        resolver = make_resolver()
                    except Exception:
                        # Fallback no-op resolver for demo environments
                        class _Noop:
                            def resolve(self, t):
                                return []
                        resolver = _Noop()
                    labels = tirzah_annotate("", " ".join(terms) if terms else "", resolver) or []
                    return {
                        "labels": [
                            {
                                "term": getattr(label, "term", ""),
                                "mpl_label": getattr(label, "mpl_label", ""),
                                "canonical_term": getattr(label, "canonical_term", ""),
                                "match_kind": getattr(label, "match_kind", ""),
                            }
                            for label in labels
                        ]
                    }

                # Register under both namespaced and short forms
                handlers["tirzah.semantic_annotate"] = semantic_handler
                handlers["semantic_annotate"] = semantic_handler
            except Exception:
                pass  # semantic not available

            # Placeholder / future: coherence_check, ask, etc. would be added here
            # with proper dependency injection (config, db, adapters).

        except Exception:
            if not args.demo:
                print(
                    "keturah-mcp: family registry not importable; starting the demo "
                    "echo server. Pass --demo to silence this, or pipx inject tirzah.",
                    file=sys.stderr,
                )
            reg = None  # fall through to demo

    if not args.demo:
        # Products that declare themselves, whether or not the family registry loaded.
        from .registry import Registry as _Registry

        target = reg if reg is not None else _Registry()
        if discover_products(target, handlers) and reg is None:
            reg = target

    if args.demo or reg is None:
        from . import capability, manifest, Registry

        demo = manifest(
            "demo",
            version="0.0.0+demo",
            description="Keturah demo MCP server (no real siblings loaded)",
            capabilities=[
                capability(
                    "echo",
                    "Echo the input (demo tool for testing MCP clients)",
                    input_schema={
                        "type": "object",
                        "properties": {"message": {"type": "string"}},
                        "required": ["message"],
                    },
                ),
                capability(
                    "list_tools",
                    "List tools known to this server (demo)",
                    input_schema={"type": "object"},
                ),
            ],
        )
        reg = Registry([demo])

        def demo_echo(message: str = "") -> dict[str, Any]:
            return {"echo": message, "note": "demo handler from keturah.mcp"}

        def demo_list_tools() -> dict[str, Any]:
            return {"tools": [t["name"] for t in reg.to_mcp()["tools"]]}

        handlers.update(
            {
                "echo": demo_echo,
                "demo.echo": demo_echo,
                "list_tools": demo_list_tools,
                "demo.list_tools": demo_list_tools,
            }
        )

    run_stdio_server(reg, handlers=handlers, server_name=args.name)


if __name__ == "__main__":
    main()
