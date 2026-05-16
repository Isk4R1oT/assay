"""Step E — the drafter is plugin-agnostic across THREE unrelated shapes:
rust-cc (compiler-evals), llmops-cc (28-skill MCP), yougile (pure-skill,
no agents, no shipped checker). Same code path, zero shared hardcoding.
"""

import tempfile
from pathlib import Path

import pytest

from assay.antigaming import antigaming_gate
from assay.cards import derive_fixtures, derive_jsonl, write_cards
from assay.draft_agent import StaticAnalyzer, analyze_plugin
from assay.mock.oracle_gate import assert_no_oracle_in_mocks

PLUGINS = {
    "rust-cc": Path("/Users/igor/Projects/rust-cc"),
    "llmops-cc": Path("/Users/igor/Projects/llmops-cc"),
    "yougile": Path("/Users/igor/Projects/YouGlieMCP"),
}


@pytest.mark.parametrize("name", list(PLUGINS))
def test_drafter_generalises_and_passes_dollar0_gates(name):
    root = PLUGINS[name]
    if not root.exists():
        pytest.skip(f"{name} absent")
    drafts = analyze_plugin(root, StaticAnalyzer())  # SAME code path for all
    assert drafts, f"{name}: drafter produced nothing"
    # ≥1 whole-plugin flow card for any plugin
    assert any(d.target_kind == "plugin_flow" for d in drafts)

    with tempfile.TemporaryDirectory() as tmp:
        cd = Path(tmp) / "cards"
        n_cards = len(write_cards(drafts, cd))
        jl = Path(tmp) / f"{name}.jsonl"
        n_jsonl = derive_jsonl(cd, jl)
        assert n_cards == n_jsonl  # cards are the source; JSONL derived 1:1
        fixtures = derive_fixtures(cd)

    # $0 gate 1: anti-gaming pre-flight green (every non-exempt card rejects
    # null/random/tamper+injection) — the moat, on a 3rd unrelated plugin.
    gate = antigaming_gate(fixtures)
    assert gate.passed, f"{name} GAMEABLE: {gate.detail}"

    # $0 gate 2: no mock embeds the oracle (PROJECT.md §8.4).
    assert assert_no_oracle_in_mocks(fixtures) == []

    # honesty: a plugin with no shipped deterministic checker yields NO
    # command-oracle-scored cards (never silently credible).
    if name in ("llmops-cc", "yougile"):
        assert all(not f.scored for f in fixtures)
    if name == "rust-cc":
        assert any(f.scored for f in fixtures)  # the compiler-oracle cards


def test_same_analyzer_instance_handles_all_shapes():
    """One StaticAnalyzer, no per-plugin configuration, three shapes."""
    az = StaticAnalyzer()
    seen = set()
    for root in PLUGINS.values():
        if not root.exists():
            continue
        kinds = {d.target_kind for d in az.propose(__import__(
            "assay.plugin_introspect", fromlist=["introspect"]).introspect(root))}
        seen |= kinds
    assert "skill" in seen and "plugin_flow" in seen
