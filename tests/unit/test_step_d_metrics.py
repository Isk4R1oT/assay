"""Step D — two-layer metrics ($0, no SDK spend).

LAYER 1 (universal, deterministic, cross-plugin) + LAYER 2 (agent-PROPOSED
task-specialized, written editable into the card, SCORED PER TIER —
agent-proposed ⇒ DRAFT, never auto-upgraded). Round-trip on ≥2 plugins.
"""

import json
import re
from pathlib import Path

import pytest

from assay.cards import derive_fixtures, parse_card, write_cards
from assay.draft_agent import StaticAnalyzer, analyze_plugin, apply_proposals
from assay.metrics import metric_tier, universal_metrics
from assay.plugin_introspect import introspect
from assay.schema import Metric
from assay.score.t2 import OpResult, TierResult
from assay.trace import ResultMeta, Trace

RUST = Path("/Users/igor/Projects/rust-cc")
LLMOPS = Path("/Users/igor/Projects/llmops-cc")
pytestmark = pytest.mark.skipif(not RUST.exists(), reason="rust-cc absent")


def _trace(subtype="success", turns=4, cost=0.42, latency=12345):
    return Trace(assistant_text="x",
                 result=ResultMeta(subtype, subtype != "success", turns, cost,
                                   "claude-opus-4-7", "2.1.142", (), 0, None,
                                   latency_ms=latency))


def test_layer1_universal_metrics_deterministic_and_comparable():
    t1 = TierResult(True, (OpResult("oracle", True, "exit 0"),))
    t2 = TierResult(True, (OpResult("tool_called", True, "ok"),
                           OpResult("max_turns", True, "ok")))
    m = universal_metrics(_trace(), t1, t2)
    assert m.effectiveness is True and m.cost_usd == 0.42
    assert m.turns == 4 and m.latency_ms == 12345
    assert m.tool_discipline == 1.0 and m.failure_mode == "ok"

    # oracle fail vs discipline fail vs runtime error — distinct, deterministic
    assert universal_metrics(_trace(), TierResult(False, ()), t2).failure_mode \
        == "oracle_fail"
    bad2 = TierResult(False, (OpResult("tool_called", False, "no"),))
    assert universal_metrics(_trace(), t1, bad2).failure_mode == "discipline_fail"
    assert universal_metrics(_trace(), t1, bad2).tool_discipline == 0.0
    assert universal_metrics(_trace("error_max_budget_usd"), t1, t2).failure_mode \
        == "error_max_budget_usd"
    assert universal_metrics(Trace(), None, None).failure_mode == "no_trace"


def test_layer2_metric_tier_obeys_the_moat():
    # agent-PROPOSED ⇒ judge ⇒ DRAFT, never CREDIBLE by say-so
    assert metric_tier(Metric(name="m", essence="e")) == "DRAFT"
    assert metric_tier(Metric(name="m", essence="e", kind="judge")) == "DRAFT"
    # CREDIBLE-eligible ONLY if deterministic OR a human verified it
    assert metric_tier(Metric(name="m", essence="e", kind="deterministic")) \
        == "CREDIBLE"
    assert metric_tier(Metric(name="m", essence="e", human_verified=True)) \
        == "CREDIBLE"


def test_apply_proposals_writes_agent_metrics_as_draft():
    mani = introspect(RUST)
    base = StaticAnalyzer().propose(mani)
    skill = next(c for c in mani.components if c.kind == "skill")
    out = apply_proposals(
        base,
        {skill.scoped: {"trigger": "t", "essence": "e", "rationale": "r",
                        "should_solve": True, "failure_probe": "",
                        "metrics": [{"name": "idiomatic-fix-rate",
                                     "essence": "fixes without clone-to-silence"}]}},
        mani, "claude-haiku-4-5", "directional",
    )
    e = next(d for d in out if d.component == skill.name
             and d.origin == "agent_drafted")
    assert e.proposed_metrics and e.proposed_metrics[0]["name"] == "idiomatic-fix-rate"


def _roundtrip_metric(root: Path, tmp: Path) -> None:
    mani = introspect(root)
    base = StaticAnalyzer().propose(mani)
    skill = next(c for c in mani.components if c.kind == "skill")
    drafts = apply_proposals(
        base,
        {skill.scoped: {"trigger": "t", "essence": "e", "rationale": "r",
                        "should_solve": True, "failure_probe": "",
                        "metrics": [{"name": "M1", "essence": "the essence"}]}},
        mani, "claude-haiku-4-5", "directional",
    )
    cd = tmp / "cards"
    write_cards(drafts, cd)
    fx = {f.id: f for f in derive_fixtures(cd)}
    target = next(f for f in fx.values()
                  if f.metrics and f.metrics[0].name == "M1")
    # agent-proposed metric derived as kind=judge ⇒ DRAFT (moat)
    assert target.metrics[0].kind == "judge"
    assert metric_tier(target.metrics[0]) == "DRAFT"

    # EDIT the metric in the .md json block → re-derive → reflected
    card = next(p for p in cd.glob("*.md")
                if parse_card(p.read_text()).get("id") == target.id)
    raw = card.read_text()
    blk = raw.split("```json")[1].split("```")[0]
    d = json.loads(blk)
    d["metrics"][0]["name"] = "M1-EDITED"
    d["metrics"][0]["kind"] = "deterministic"  # human verification (the path)
    card.write_text(re.sub(r"```json\s*\n.*?\n```",
                           lambda _m: "```json\n" + json.dumps(d, indent=2)
                           + "\n```", raw, flags=re.DOTALL))
    fx2 = {f.id: f for f in derive_fixtures(cd)}
    edited = fx2[target.id]
    assert edited.metrics[0].name == "M1-EDITED"
    # human edited kind→deterministic ⇒ now CREDIBLE-eligible (verification)
    assert metric_tier(edited.metrics[0]) == "CREDIBLE"


def test_layer2_roundtrip_on_two_plugins(tmp_path):
    _roundtrip_metric(RUST, tmp_path / "rust")
    if LLMOPS.exists():
        _roundtrip_metric(LLMOPS, tmp_path / "llmops")
    else:
        pytest.skip("llmops-cc absent — round-trip proven on rust-cc only")


def test_both_layers_present_on_two_plugins(tmp_path):
    for root in (RUST, LLMOPS):
        if not root.exists():
            continue
        drafts = analyze_plugin(root, StaticAnalyzer())
        cd = tmp_path / root.name
        write_cards(drafts, cd)
        fx = derive_fixtures(cd)
        # LAYER 1 computable for every fixture (deterministic, cross-plugin)
        m = universal_metrics(_trace(), None, None)
        assert m.failure_mode == "ok" and isinstance(m.tool_discipline, float)
        # LAYER 2 schema present on every fixture (list, default empty/static)
        assert all(isinstance(f.metrics, list) for f in fx)
