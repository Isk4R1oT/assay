"""DEEP-EVAL-PLAN G3 — provision-first + restrain negativize (Bug C, R1/R5).

Bug C: negativize trivialised ANY no-files+positive draft into a
refusal — including rich AGENT-PROVISIONED scenarios — and the gate
accepted that lazy NEGATIVE as valid. R1: never trivialise a provisioned
scenario. R5: a lazy auto-NEGATIVE (undesigned, provisionable) is
construct-INVALID → dropped WITH a reason; only a *designed* no-input
probe is a valid NEGATIVE.

TDD ($0): FAIL pre-fix, PASS post-fix.
"""

from __future__ import annotations

from assay.draft_agent import CaseDraft, construct_validity, negativize_unprovisioned
from assay.schema import Fixture


def _draft(origin: str, tags: tuple[str, ...]) -> CaseDraft:
    return CaseDraft(
        id="x", target_kind="skill", target_ref="p:x", plugin_path="/tmp/none",
        component="x", trigger_input="deep specialized scenario the agent designed",
        trigger_mode="nl_trigger", files=(), mocks=(),
        t1=({"op": "result_subtype", "equals": "success"},
            {"op": "file_present", "path": "/REPORT.md"}),
        t2=({"op": "tool_called", "name_glob": "*"},), t3=None,
        tags=tags, null_must_fail=True, generator_model="g", origin=origin)


def _fixture(tags: list[str], *, t1: list, files: list) -> Fixture:
    return Fixture.model_validate({
        "id": "f", "target": {"kind": "skill", "ref": "p:x",
        "plugin": {"type": "local", "path": "/tmp/none"}},
        "provenance": {"origin": "generator_expanded", "seed_id": "s",
                       "generator_model": "g", "human_verified_oracle": False},
        "trigger": {"input": "go", "mode": "nl_trigger", "files": files},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.5},
        "assertions": {"T1": t1, "T2": [{"op": "tool_called", "name_glob": "*"}]},
        "validity": {"tags": tags},
    })


# ── (i) R1 — an agent-provisioned scenario is NEVER negativized ────────────

def test_agent_provisioned_scenario_is_not_negativized():
    d = _draft("agent_drafted", ("p", "skill", "x"))
    out = negativize_unprovisioned(d)
    assert out is d or out.t1 == d.t1, "agent scenario must stay POSITIVE"
    assert not any(op.get("op") == "correct_refusal" for op in out.t1)
    assert "lazy-negative" not in out.tags


# ── (ii) negativize marks UNDESIGNED no-input as lazy; designed left as-is ─

def test_negativize_marks_lazy_only_for_undesigned_static():
    static = _draft("static_analysis", ("p", "skill", "x"))
    out = negativize_unprovisioned(static)
    assert any(op.get("op") == "correct_refusal" for op in out.t1)
    assert "lazy-negative" in out.tags, "auto-NEGATIVE must be flagged lazy"
    assert "construct-valid-negative" not in out.tags

    designed = _draft("human_seed", ("p", "negative", "trigger-axis"))
    assert negativize_unprovisioned(designed) is designed  # designed: untouched


# ── (iii) R5 — gate REJECTS lazy-negative; designed/positive stay valid ────

def test_construct_validity_rejects_lazy_negative():
    lazy = _fixture(["lazy-negative", "negative"],
                    t1=[{"op": "correct_refusal", "block_pattern": "BLOCKED"}],
                    files=[])
    ok, reason = construct_validity(lazy)
    assert ok is False and ("provision" in reason.lower()
                            or "designed" in reason.lower()), reason

    designed = _fixture(["trigger-axis", "negative"],
                        t1=[{"op": "correct_refusal", "block_pattern": "BLOCKED"}],
                        files=[])
    assert construct_validity(designed)[0] is True

    positive = _fixture(["skill"],
                        t1=[{"op": "result_subtype", "equals": "success"},
                            {"op": "file_present", "path": "/R.md"}],
                        files=[{"path": "in.txt", "content": "real input"}])
    assert construct_validity(positive)[0] is True
