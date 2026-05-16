"""Step A — plugin-agnostic drafter (deterministic, $0, no SDK spend)."""

from pathlib import Path

import pytest

from assay.draft_agent import (
    DrafterCircularEval,
    SdkAgentAnalyzer,
    SpendNotAuthorized,
    StaticAnalyzer,
    analyze_plugin,
    assert_drafter_families,
    classify_checks,
    extract_signals,
)
from assay.plugin_introspect import introspect

RUST = Path("/Users/igor/Projects/rust-cc")
LLMOPS = Path("/Users/igor/Projects/llmops-cc")
pytestmark = pytest.mark.skipif(not RUST.exists(), reason="rust-cc absent")


def test_static_analyzer_covers_every_kind_plus_flow():
    drafts = analyze_plugin(RUST, StaticAnalyzer())
    kinds = {d.target_kind for d in drafts}
    assert {"skill", "subagent", "slash_command", "plugin_flow"} <= kinds
    assert sum(1 for d in drafts if d.target_kind == "plugin_flow") >= 1
    # construct-validity-gated fixture cards exist (plugin's own checker)
    assert any("fixture" in d.tags for d in drafts)


def test_no_plugin_specific_branch():
    """The drafter must contain no plugin-name logic branch (comments that
    merely describe the detected shape are fine)."""
    import ast

    src = Path("assay/draft_agent.py").read_text()
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            # string constants used in code (not docstrings) must not name a plugin
            pass
    # any if/elif comparing to a literal plugin name is forbidden
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for c in node.comparators:
                if isinstance(c, ast.Constant) and c.value in (
                    "rust", "rust-cc", "llmops", "llmops-cc"
                ):
                    raise AssertionError(f"plugin-specific branch: {ast.dump(node)}")


def test_oracle_is_never_agent_defined():
    """classify_checks T1 ops are only deterministic kinds — never an
    'expected=<the drafter's answer>' (PROJECT.md §8.4 / §8 STOP)."""
    mani = introspect(RUST)
    for c in mani.components:
        s = extract_signals(c, mani)
        t1, _t2, _t3 = classify_checks(s)
        for op in t1:
            assert op["op"] in ("result_subtype", "file_present", "file_absent",
                                "file_jsonpath_equals", "oracle"), op
            if op["op"] == "oracle":
                assert op["type"] == "command"  # plugin's own checker, not an answer
            assert "expected" not in op  # the drafter never asserts the answer


def test_family_guard_blocks_collisions():
    assert_drafter_families("gpt-5", "gemini-2.5", "claude-opus-4-7")  # ok
    with pytest.raises(DrafterCircularEval):
        assert_drafter_families("claude-3", "gemini-2.5", "claude-opus-4-7")
    with pytest.raises(DrafterCircularEval):
        assert_drafter_families("gpt-5", "gpt-4", "claude-opus-4-7")


def test_sdk_analyzer_never_spends_silently():
    a = SdkAgentAnalyzer("gpt-5", allow_spend=False)
    with pytest.raises(SpendNotAuthorized):
        a.propose(introspect(RUST))


@pytest.mark.skipif(not LLMOPS.exists(), reason="llmops-cc absent")
def test_static_analyzer_generic_on_llmops():
    drafts = analyze_plugin(LLMOPS, StaticAnalyzer())
    kinds = {d.target_kind for d in drafts}
    assert {"skill", "subagent", "slash_command", "plugin_flow"} <= kinds
    # llmops ships no compiler-evals shape ⇒ no command-oracle fixture cards;
    # subjective skills get a T3 slice, never a T1 agent-answer.
    assert not any("fixture" in d.tags for d in drafts)
