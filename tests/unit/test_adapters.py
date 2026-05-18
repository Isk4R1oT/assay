"""Phase-3: ONE harness, all 4 component kinds (deterministic, no API).

prepare() builds a well-formed InvocationSpec; assert_loaded raises
ComponentNotLoaded loudly (never silent); the 2nd unrelated plugin
(llmops-cc, all 4 kinds) loads into the Inspect task.
"""

from pathlib import Path

import pytest
from claude_agent_sdk import SystemMessage

from assay.adapters.base import ComponentNotLoaded
from assay.adapters.plugin_flow import PluginFlowAdapter
from assay.adapters.skill import SkillAdapter
from assay.adapters.slash_command import SlashCommandAdapter
from assay.adapters.subagent import SubagentAdapter
from assay.schema import Fixture
from assay.solver import pick_adapter

RUST = "/Users/igor/Projects/rust-cc"
LLMOPS = Path("/Users/igor/Projects/llmops-cc")


def _fx(kind, ref, **extra):
    base = {
        "id": f"t-{kind}",
        "target": {"kind": kind, "ref": ref,
                   "plugin": {"type": "local", "path": RUST}},
        "provenance": {"origin": "human_seed", "seed_id": "s",
                       "generator_model": "g", "human_verified_oracle": True},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.3},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
    }
    base.update(extra)
    return Fixture.model_validate(base)


def _init(data):
    return SystemMessage(subtype="init", data=data)


def test_pick_adapter_covers_all_four_kinds():
    assert isinstance(pick_adapter("skill"), SkillAdapter)
    assert isinstance(pick_adapter("subagent"), SubagentAdapter)
    assert isinstance(pick_adapter("slash_command"), SlashCommandAdapter)
    assert isinstance(pick_adapter("plugin_flow"), PluginFlowAdapter)


def test_skill_prepare_and_loaded(tmp_path):
    fx = _fx("skill", "rust:rust-fix",
             trigger={"input": "fix it", "mode": "nl_trigger"})
    a = SkillAdapter()
    spec = a.prepare(fx, tmp_path / "w")
    assert spec.entry == "query" and spec.prompt == "fix it"
    assert spec.options.plugins[0]["path"] == RUST
    a.assert_loaded(_init({"plugins": [{"name": "rust", "path": RUST}],
                           "plugin_errors": None}))
    with pytest.raises(ComponentNotLoaded):
        a.assert_loaded(_init({"plugins": [], "plugin_errors": ["boom"]}))


def test_subagent_boundary_and_gate(tmp_path):
    fx = _fx("subagent", "rust:rust-reviewer",
             trigger={"input": "review this", "mode": "nl_trigger"})
    a = SubagentAdapter()
    spec = a.prepare(fx, tmp_path / "w")
    assert "rust-reviewer" in spec.prompt
    a.assert_loaded(_init({"agents": ["rust:rust-reviewer"], "plugin_errors": None}))
    with pytest.raises(ComponentNotLoaded):
        a.assert_loaded(_init({"agents": ["other"], "plugin_errors": None}))


def test_slash_prepare_dispatch(tmp_path):
    fx = _fx("slash_command", "rust:rust-eval",
             trigger={"input": "/rust:rust-eval", "mode": "dispatch"})
    a = SlashCommandAdapter()
    spec = a.prepare(fx, tmp_path / "w")
    assert spec.prompt.startswith("/rust:")
    a.assert_loaded(_init({"plugins": [{"name": "rust", "path": RUST}],
                           "plugin_errors": None}))


def test_plugin_flow_prepare_client_entry(tmp_path):
    fx = _fx("plugin_flow", "rust",
             flow={"steps": [{"input": "step one", "mode": "nl_trigger"},
                             {"input": "/rust:review", "mode": "dispatch"}]})
    a = PluginFlowAdapter()
    spec = a.prepare(fx, tmp_path / "w")
    assert spec.entry == "client" and spec.prompt == "step one"
    assert spec.options.max_turns >= 16


@pytest.mark.skipif(not LLMOPS.exists(), reason="llmops-cc absent")
def test_second_unrelated_plugin_loads_all_kinds():
    from assay.dataset import load_corpus
    from assay.tasks.rust_cc import rust_cc

    # invariant = "one harness, a 2nd unrelated plugin loads, full corpus,
    # no cut" — NOT a pinned count (the corpus legitimately changes with
    # each deep re-draft; assert against the live JSONL, not a literal).
    cp = Path("corpus/llmops-cc/llmops-cc.jsonl")
    raw = len([ln for ln in cp.read_text().splitlines() if ln.strip()])
    ds = load_corpus(cp, scored_only=False)
    assert len(ds.samples) == raw and raw > 0
    t = rust_cc(corpus="corpus/llmops-cc/llmops-cc.jsonl", epochs=3,
                scored_only=False)
    assert len(t.dataset) == raw  # one harness, 2nd plugin, no fixture cut
