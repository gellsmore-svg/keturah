"""Opt-in checks for the M1 cognitive supplier example (needs pinned supplier roots)."""

import os
import sys
from pathlib import Path

import pytest

ROOTS = ("KETURAH_TIRZAH_ROOT", "KETURAH_MAHALATH_ROOT", "KETURAH_ABIGAIL_ROOT", "KETURAH_MILCAH_ROOT")
if not all(os.environ.get(name) for name in ROOTS):
    pytest.skip("set the four KETURAH_*_ROOT supplier checkouts", allow_module_level=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import cognitive_suppliers as example  # noqa: E402


def test_discovery_and_host_gate_over_real_stdio_mcp(tmp_path):
    result = example.run(tmp_path)
    assert result["supplier_calls_during_listing"] == []
    assert result["listed"] == sorted(example.SERVED)
    assert not set(example.UNAVAILABLE) & set(result["listed"])
    calls = result["invocations"]
    assert calls["resolve_verified"]["state"] == "existing"
    assert calls["page_audit_sources"]["refs"] == [["source", "restore-note", 1]]
    for refused in ("milcah_result_unapproved", "abigail_pre_turn_absent", "page_after_declaration_drift"):
        assert calls[refused] == {"unavailable": True}
    assert [reason for _, reason in result["host_decisions"]] == [
        "approved", "approved", "not-approved", "absent-or-unserved", "declaration-drift"]
    assert result["supplier_calls_total"] == ["mahalath.resolve_occurrence", "tirzah.page_latest"]
    for record in result["declarations"].values():
        assert record["commit"].startswith(example.SUPPLIERS[record["supplier"]][1])


def test_tirzah_grants_still_govern_after_host_approval(tmp_path):
    from tirzah.experimental.consumer import Unavailable, open_json

    example.pinned_roots()
    example.seed_store(tmp_path / "memory.json")
    engine = open_json(tmp_path / "memory.json", administrator="host-admin")
    _, handlers = example.catalogue(engine, "unknown-principal", "audit", "lexicon")
    assert handlers["tirzah.page_latest"](kind="source") == {"refs": [], "next": None}
    with pytest.raises(Unavailable):
        handlers["mahalath.resolve_occurrence"](source_key="turn-1", source_revision=1, expression="Verified")
    with pytest.raises(Unavailable):  # absent looks the same as denied
        handlers["mahalath.resolve_occurrence"](source_key="never", source_revision=1, expression="x")


def test_pins_are_enforced(monkeypatch, tmp_path):
    monkeypatch.setitem(example.SUPPLIERS, "milcah", ("KETURAH_MILCAH_ROOT", "0000000"))
    with pytest.raises(SystemExit):
        example.pinned_roots()
