"""Step F — ONE unified portable capability-profile + trust-tier format,
emitted for ALL 5 kinds (skill/subagent/slash_command/plugin/MCP). $0.
"""

import argparse
import json
from pathlib import Path

import pytest

from assay.antigaming import self_audit
from assay.artifact import (
    PORTABLE_KINDS,
    build_portfolio,
    portable_kind,
)
from assay.schema import Fixture

RUST = Path("/Users/igor/Projects/rust-cc")
pytestmark = pytest.mark.skipif(not RUST.exists(), reason="rust-cc absent")

_BASE = {
    "provenance": {"origin": "generator_expanded", "seed_id": "s",
                   "generator_model": "claude-haiku-4-5",
                   "human_verified_oracle": False},
    "expected_regime": {"should_trigger": True},
    "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
    "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
    "validity": {"null_component_must_fail": False, "tags": ["t"]},
}


def _fx(kind, **extra):
    d = {**_BASE, "id": f"f-{kind}{extra.get('_s','')}",
         "target": {"kind": kind if kind != "MCP" and kind != "plugin"
                    else ("plugin_flow" if kind == "plugin" else "skill"),
                    "ref": f"p:{kind}",
                    "plugin": {"type": "local", "path": str(RUST)}}}
    if kind == "plugin":
        d["flow"] = {"steps": [{"input": "s", "mode": "nl_trigger"}]}
    else:
        d["trigger"] = {"input": "go", "mode": "nl_trigger"}
    if kind == "MCP":
        d["mocks"] = [{"match_id": "hf", "tool": "mcp__huggingface__x",
                       "match": {}, "response": {"k": "v"}}]
    d.update({k: v for k, v in extra.items() if not k.startswith("_")})
    return Fixture.model_validate(d)


def test_portable_kind_maps_all_five():
    assert portable_kind(_fx("skill")) == "skill"
    assert portable_kind(_fx("subagent")) == "subagent"
    assert portable_kind(_fx("slash_command")) == "slash_command"
    assert portable_kind(_fx("plugin")) == "plugin"
    assert portable_kind(_fx("MCP")) == "MCP"


def test_one_format_emitted_for_all_five_kinds():
    fxs = [_fx("skill"), _fx("subagent"), _fx("slash_command"),
           _fx("plugin"), _fx("MCP")]
    sa = self_audit(fxs)
    port = build_portfolio("rust-cc", fxs, self_audit=sa,
                           directionality="same-family — directional")
    assert port.kinds() == set(PORTABLE_KINDS)  # all 5, ONE format
    for pr in port.profiles:
        # identical schema across kinds; round-trips as JSON
        j = json.loads(pr.to_json())
        assert set(j) == {"schema_version", "plugin", "kind", "component",
                          "trust_tier", "directionality", "universal",
                          "task_metrics", "self_audit", "provenance"}
        assert j["kind"] in PORTABLE_KINDS
        assert "headline" in j["self_audit"]
        assert j["universal"] is None  # $0, no live run — honest
        assert pr.to_markdown().startswith("# capability-profile")


def test_trust_tier_never_auto_upgraded_in_artifact():
    # unscored agent-proposed fixture ⇒ DRAFT, even with no self-audit hit
    pr = build_portfolio("p", [_fx("skill")],
                         self_audit=self_audit([_fx("skill")]),
                         directionality="d").profiles[0]
    assert pr.trust_tier == "DRAFT"
    # a deterministic command-oracle fixture ⇒ CREDIBLE-eligible …
    det = _fx("skill", assertions={"T1": [
        {"op": "oracle", "type": "command", "cmd": ["true"], "expect_exit": 0}]})
    pr2 = build_portfolio("p", [det], self_audit=self_audit([det]),
                          directionality="d").profiles[0]
    assert pr2.trust_tier == "CREDIBLE"
    # … UNLESS the self-audit caught it gameable ⇒ forced DRAFT (never upgraded)
    weak = _fx("skill")  # null_must_fail False here ⇒ exempt; force gameable
    weak = Fixture.model_validate({**_BASE, "id": "g",
        "target": {"kind": "skill", "ref": "p:x",
                   "plugin": {"type": "local", "path": str(RUST)}},
        "trigger": {"input": "go", "mode": "nl_trigger"},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
        "validity": {"null_component_must_fail": True, "tags": ["t"]}})
    sa = self_audit([weak])
    pr3 = build_portfolio("p", [weak], self_audit=sa, directionality="d").profiles[0]
    assert not sa.passed and pr3.trust_tier == "DRAFT"


def test_cli_profile_emits_artifact_dollar0(tmp_path):
    from assay.cli import cmd_init, cmd_profile

    out = tmp_path / "rust"
    cmd_init(argparse.Namespace(plugin=str(RUST), out=str(out), no_llm=True,
             draft_live=False, generator_model="claude-haiku-4-5", yes=False))
    rc = cmd_profile(argparse.Namespace(
        plugin=str(RUST),
        corpus=str(out / "rust-cc.jsonl"),
        out=str(out / "CAPABILITY-PROFILE.json")))
    assert rc == 0
    doc = json.loads((out / "CAPABILITY-PROFILE.json").read_text())
    assert doc["plugin"] == "rust" or doc["plugin"] == "rust-cc"
    kinds = {p["kind"] for p in doc["profiles"]}
    # rust-cc corpus exercises multiple portable kinds with ONE format
    assert kinds and kinds <= set(PORTABLE_KINDS)
