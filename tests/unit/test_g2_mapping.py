"""DEEP-EVAL-PLAN G2 — robust proposal↔component mapping (Bug B).

`comp_refs = {c.scoped: c}` COLLAPSES duplicate scoped names (llmops:
every name is BOTH a skill and a slash_command) and `prop_idx`
paren-strips the `(kind)` then `setdefault` keeps the FIRST — so two
proposals for the SAME scoped but DIFFERENT kind collide kind-blind and
a draft can get the wrong-kind proposal. Fix: key on (kind, scoped).

TDD ($0): FAILS pre-fix (kind-blind collision), PASSES post-fix.
"""

from __future__ import annotations

from pathlib import Path

from assay.draft_agent import CaseDraft, apply_proposals
from assay.plugin_introspect import Component, PluginManifest


def _draft(kind: str, scoped: str, name: str) -> CaseDraft:
    return CaseDraft(
        id=f"{name}-{kind}", target_kind=kind, target_ref=scoped,
        plugin_path="/tmp/none", component=name,
        trigger_input="STATIC-DEFAULT", trigger_mode="nl_trigger",
        files=(), mocks=(),
        t1=({"op": "result_subtype", "equals": "success"},),
        t2=({"op": "tool_called", "name_glob": "*"},), t3=None,
        tags=("p", kind, name), null_must_fail=True,
        generator_model="static-analyzer/objectivity-rules-v1",
        origin="static_analysis",
    )


def _manifest() -> PluginManifest:
    # same scoped `p:x` exists as BOTH skill and subagent (the llmops shape)
    comps = (
        Component("skill", "x", "p:x", "do x", Path("/tmp/none/x.md")),
        Component("subagent", "x", "p:x", "do x", Path("/tmp/none/x2.md")),
        Component("skill", "y", "p:y", "do y", Path("/tmp/none/y.md")),
    )
    return PluginManifest("p", Path("/tmp/none"), comps)


def test_proposals_map_kind_correctly_under_duplicate_scoped():
    base = [_draft("skill", "p:x", "x"), _draft("subagent", "p:x", "x"),
            _draft("skill", "p:y", "y")]
    proposals = {
        "p:x (skill)": {"trigger": "SKILL-TRIG", "essence": "es",
                        "rationale": "rs", "should_solve": True,
                        "failure_probe": "", "metrics": []},
        "p:x (subagent)": {"trigger": "SUBAGENT-TRIG", "essence": "eb",
                           "rationale": "rb", "should_solve": True,
                           "failure_probe": "", "metrics": []},
        "p:y (skill)": {"trigger": "Y-TRIG", "essence": "ey",
                        "rationale": "ry", "should_solve": True,
                        "failure_probe": "", "metrics": []},
    }
    out = {(d.target_kind, d.target_ref): d
           for d in apply_proposals(base, proposals, _manifest(),
                                    "claude-sonnet-4-6", "directional")}

    # the SKILL draft gets the SKILL proposal; the SUBAGENT draft gets the
    # SUBAGENT proposal — NOT a kind-blind collision (Bug B).
    assert out[("skill", "p:x")].trigger_input == "SKILL-TRIG"
    assert out[("subagent", "p:x")].trigger_input == "SUBAGENT-TRIG"
    assert out[("subagent", "p:x")].origin == "agent_drafted"
    # the single-kind component still maps (rust-cc-style regression)
    assert out[("skill", "p:y")].trigger_input == "Y-TRIG"
    assert out[("skill", "p:y")].origin == "agent_drafted"


def test_unmatched_draft_is_left_static_not_mismapped():
    """A draft with no proposal for its (kind, scoped) stays static —
    never silently borrows another kind's proposal."""
    base = [_draft("skill", "p:z", "z")]
    proposals = {"p:x (skill)": {"trigger": "SKILL-TRIG", "essence": "e",
                                 "rationale": "r", "should_solve": True,
                                 "failure_probe": "", "metrics": []}}
    out = apply_proposals(base, proposals, _manifest(),
                          "claude-sonnet-4-6", "directional")[0]
    assert out.trigger_input == "STATIC-DEFAULT"
    assert out.origin == "static_analysis"
