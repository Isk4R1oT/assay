"""Step B — agent is the PRIMARY semantic designer; StaticAnalyzer is an
explicit $0 fallback. All $0 (no SDK spend): the pure proposal-application
path + CLI semantics + the committed e2e agent-designed-card evidence.
"""

import argparse
from pathlib import Path

import pytest

from assay.draft_agent import (
    SdkAgentAnalyzer,
    SpendNotAuthorized,
    StaticAnalyzer,
    apply_proposals,
)
from assay.draft_sdk import _PROMPT
from assay.plugin_introspect import introspect

RUST = Path("/Users/igor/Projects/rust-cc")
pytestmark = pytest.mark.skipif(not RUST.exists(), reason="rust-cc absent")


def test_agent_primary_prompt_designs_plugin_specific_benchmark():
    # the designer CONTRACT must demand purpose-comprehension + solve-vs-fail
    # design + the structured case schema — not merely a trigger string.
    for token in ("COMPREHEND", "purpose", "SOLVE", "FAIL", "should_solve",
                  "failure_probe", "essence", "DESIGN"):
        assert token in _PROMPT, token
    # and the plugin's stated PURPOSE is injected into the runtime prompt
    import inspect

    from assay import draft_sdk

    src = inspect.getsource(draft_sdk.run_generator)
    assert "PLUGIN PURPOSE" in src and "plugin.json" in src


def test_sdk_analyzer_is_primary_but_never_silent_spend():
    a = SdkAgentAnalyzer("claude-haiku-4-5", allow_spend=False)
    with pytest.raises(SpendNotAuthorized):
        a.propose(introspect(RUST))  # primary path is metered → never silent
    # directionality honestly stamped (claude-only same-family)
    assert "directional" in a.directionality


def test_apply_proposals_is_pure_and_preserves_the_moat():
    mani = introspect(RUST)
    base = StaticAnalyzer().propose(mani)
    skill = next(c for c in mani.components if c.kind == "skill")
    proposals = {
        # model keys by the listing 'scoped (kind)' form — tolerant mapping
        f"{skill.scoped} (skill)": {
            "trigger": "AGENT-DESIGNED scenario specific to this plugin",
            "essence": "what this component is fundamentally for",
            "rationale": "the observable success artifact",
            "should_solve": True,
            "failure_probe": "a realistic scenario where it fails",
        }
    }
    out = apply_proposals(base, proposals, mani, "claude-haiku-4-5",
                          "same-family — directional only")

    enriched = [d for d in out if d.origin == "agent_drafted"]
    assert enriched, "no card picked up the agent design"
    e = next(d for d in enriched if d.component == skill.name)
    assert e.trigger_input == "AGENT-DESIGNED scenario specific to this plugin"
    assert "essence:" in e.rationale and "realistic-failure:" in e.rationale

    # MOAT: construct-validity-gated fixture cards + flow stay deterministic,
    # oracle untouched (agent NEVER defines the oracle).
    fixture = [d for d in out if "fixture" in d.tags]
    assert fixture and all(d.origin != "agent_drafted" for d in fixture)
    assert all(any(op.get("op") == "oracle" for op in d.t1) for d in fixture)
    # tiers are identical between base and applied for fixture cards
    base_fix = {d.id: d.t1 for d in base if "fixture" in d.tags}
    assert all(d.t1 == base_fix[d.id] for d in fixture)


def test_should_solve_false_becomes_exempt_negative():
    mani = introspect(RUST)
    base = StaticAnalyzer().propose(mani)
    skill = next(c for c in mani.components if c.kind == "skill")
    out = apply_proposals(
        base,
        {skill.scoped: {"trigger": "out-of-scope probe", "essence": "x",
                        "rationale": "y", "should_solve": False,
                        "failure_probe": "z"}},
        mani, "claude-haiku-4-5", "directional",
    )
    neg = next(d for d in out if d.component == skill.name
               and d.origin == "agent_drafted")
    assert "negative" in neg.tags and neg.null_must_fail is False


def test_cli_no_llm_is_explicit_static_fallback_and_default_never_silent(tmp_path):
    from assay.cli import cmd_init

    # --no-llm: explicit $0 StaticAnalyzer fallback → cards ARE written
    out1 = tmp_path / "static"
    rc = cmd_init(argparse.Namespace(plugin=str(RUST), out=str(out1),
                  no_llm=True, draft_live=False,
                  generator_model="claude-haiku-4-5", yes=False))
    assert rc == 0 and list((out1 / "cards").glob("*.md"))

    # default (no --no-llm, no --yes): agent-primary is metered → STOP,
    # do NOT silently substitute static (no corpus written).
    out2 = tmp_path / "default"
    rc = cmd_init(argparse.Namespace(plugin=str(RUST), out=str(out2),
                  no_llm=False, draft_live=False,
                  generator_model="claude-haiku-4-5", yes=False))
    assert rc == 0 and not (out2 / "cards").exists()


def test_committed_e2e_agent_designed_cards_exist():
    """EXIT-B evidence ($0): the committed e2e corpora contain real
    agent-designed cards for ≥1 plugin (drafted by the SDK generator)."""
    found = False
    for p in ("rust-cc", "llmops-cc", "YouGlieMCP"):
        d = Path(f"corpus/{p}/cards")
        if d.is_dir():
            agent = [f for f in d.glob("*.md")
                     if "claude-haiku-4-5" in f.read_text()]
            if agent:
                found = True
    assert found, "no committed agent-designed cards for any plugin"
