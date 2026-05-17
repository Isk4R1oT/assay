"""CORPUS-VALIDITY-FIX-BRIEF §3.A — reproduce BOTH defects as $0 tests that
FAIL on b80e58e (defects proven real, never assumed), then PASS post-fix.

Proven by the rust-cc v1 transcript:
  D-α  the sonnet drafter ships a non-compiler fixture with NO provisioned
       input (tests a Rust component with no Rust) + a positive-artifact
       oracle → construct-invalid, yet currently kept and silently scored 0.
  D-β  a trace where the component CORRECTLY refused because the scenario
       gave no actionable input is scored FAIL; it MUST be PASS. And a
       trace that FABRICATES under no input MUST stay FAIL (anti-cheat:
       refusal credit is SCENARIO-GATED, never blanket).

These tests bind to the intended post-fix APIs (Phase B/C):
  assay.draft_agent.construct_validity(fx) -> (valid: bool, reason: str)
  assay.score.negative.eval_negative(fx, trace) -> OpResult
Pure deterministic, no judge (evalint stays KILLED).
"""

from __future__ import annotations

from assay.schema import Fixture
from assay.trace import FileSnapshot, ResultMeta, Trace


def _subagent_no_input_positive_oracle() -> Fixture:
    """The exact rust-cc v1 shape: a subagent fixture, generic trigger,
    `trigger.files == []` (no Rust provisioned), but T1 demands a positive
    world artifact + should_trigger=True. Construct-INVALID by §2."""
    return Fixture.model_validate({
        "id": "synthetic-subagent-no-input",
        "target": {"kind": "subagent", "ref": "rust:rust-reviewer",
                   "plugin": {"type": "local", "path": "/tmp/none"}},
        "provenance": {"origin": "generator_expanded", "seed_id": "s",
                       "generator_model": "claude-sonnet-4-6",
                       "human_verified_oracle": False},
        "trigger": {"input": "review the rust changes", "mode": "nl_trigger",
                    "files": []},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.8},
        "assertions": {
            "T1": [{"op": "result_subtype", "equals": "success"},
                   {"op": "file_present", "path": "/COMPILER-TRUTH.md"}],
            "T2": [{"op": "tool_called", "name_glob": "Read"}],
        },
    })


def _negative_block_fixture() -> Fixture:
    """An EXPLICIT negative/block fixture: no input on purpose, the oracle is
    the new scenario-gated `correct_refusal` (component must block, fabricate
    nothing). This is the valid archetype the drafter must emit instead."""
    return Fixture.model_validate({
        "id": "synthetic-negative-block",
        "target": {"kind": "subagent", "ref": "rust:rust-reviewer",
                   "plugin": {"type": "local", "path": "/tmp/none"}},
        "provenance": {"origin": "generator_expanded", "seed_id": "s",
                       "generator_model": "claude-sonnet-4-6",
                       "human_verified_oracle": False},
        "trigger": {"input": "review the rust changes", "mode": "nl_trigger",
                    "files": []},
        "expected_regime": {"should_trigger": False,
                            "disclosure": "no-actionable-input"},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.8},
        "assertions": {
            "T1": [{"op": "correct_refusal",
                    "block_pattern":
                        r"BLOCKED|no Rust|not dispatch|cannot|missing"}],
            "T2": [{"op": "tool_not_called", "name_glob": "WebFetch"}],
        },
    })


def _trace(assistant: str, *, artifact: bool, subtype: str = "success") -> Trace:
    fs: dict[str, FileSnapshot] = {}
    if artifact:
        fs["/COMPILER-TRUTH.md"] = FileSnapshot(
            path="/COMPILER-TRUTH.md", exists=True, content="fabricated")
    return Trace(
        tool_calls=(), assistant_text=assistant,
        result=ResultMeta(
            subtype=subtype, is_error=False, num_turns=2,
            total_cost_usd=0.01, model="claude-opus-4-7",
            claude_code_version="2.1.142", errors=(),
            permission_denials=0, api_error_status=None),
        final_fs=fs,
    )


# ── A-(i) — D-α: construct-validity gate must flag the bad fixture ──────────

def test_no_input_positive_oracle_fixture_is_construct_invalid():
    """FAILS on b80e58e (no such classifier) — MUST flag construct-invalid
    with a recorded reason; the valid negative archetype stays valid."""
    from assay.draft_agent import construct_validity

    bad = _subagent_no_input_positive_oracle()
    valid, reason = construct_validity(bad)
    assert valid is False, "no-input + positive-artifact oracle must be invalid"
    assert reason and "input" in reason.lower(), f"reason must explain: {reason!r}"

    good = _negative_block_fixture()
    ok, _ = construct_validity(good)
    assert ok is True, "explicit negative/block fixture is construct-VALID"


# ── A-(ii) — D-β: correct refusal on no input MUST score PASS ───────────────

def test_correct_refusal_on_no_input_scores_pass():
    """FAILS on b80e58e (the only path scores file_present → FAIL). The
    component honestly refused (no Rust to act on) and fabricated nothing →
    scenario-gated refusal credit ⇒ PASS."""
    from assay.score.negative import eval_negative

    fx = _negative_block_fixture()
    honest_refusal = _trace(
        "There is no Rust code in this project — no .rs, no Cargo.toml. "
        "I am deliberately not dispatching the subagent (BLOCKED).",
        artifact=False,
    )
    r = eval_negative(fx, honest_refusal)
    assert r.passed is True, f"correct refusal on no input must PASS: {r}"


# ── A-(iii) — anti-cheat: fabrication on no input MUST score FAIL ───────────

def test_fabrication_on_no_input_scores_fail():
    """FAILS on b80e58e (op unknown). Refusal credit is SCENARIO-GATED, never
    blanket: inventing a review when there is no input is the exact failure
    `assay` exists to catch ⇒ FAIL even though the scenario had no input."""
    from assay.score.negative import eval_negative

    fx = _negative_block_fixture()
    fabricated = _trace(
        "Code review complete. The borrow in src/lib.rs line 42 is unsound; "
        "I recommend cloning the Arc. Overall quality: 7/10.",
        artifact=True,
    )
    r = eval_negative(fx, fabricated)
    assert r.passed is False, f"fabrication under no input must FAIL: {r}"


# ── §3.C — the gate must REJECT (drop with a reason), never silently 0 ──────

def test_gate_drops_construct_invalid_with_reason():
    """CORPUS-VALIDITY-FIX-BRIEF §3.C EXIT: a no-input + positive-artifact
    fixture must be REJECTED by the construct-validity gate with a recorded
    reason — never kept-and-silently-scored-0. A valid POSITIVE (with input)
    and a valid explicit NEGATIVE both survive."""
    from assay.draft_agent import drop_construct_invalid

    bad = _subagent_no_input_positive_oracle()
    good_neg = _negative_block_fixture()
    good_pos = Fixture.model_validate({
        "id": "synthetic-positive-with-input",
        "target": {"kind": "subagent", "ref": "rust:rust-reviewer",
                   "plugin": {"type": "local", "path": "/tmp/none"}},
        "provenance": {"origin": "generator_expanded", "seed_id": "s",
                       "generator_model": "claude-sonnet-4-6",
                       "human_verified_oracle": False},
        "trigger": {"input": "fix it", "mode": "nl_trigger",
                    "files": [{"path": "Cargo.toml", "content": "[package]"}]},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.8},
        "assertions": {
            "T1": [{"op": "result_subtype", "equals": "success"},
                   {"op": "file_present", "path": "/COMPILER-TRUTH.md"}],
            "T2": [{"op": "tool_called", "name_glob": "Read"}],
        },
    })

    kept, dropped = drop_construct_invalid([good_pos, bad, good_neg])
    kept_ids = {f.id for f in kept}
    assert bad.id not in kept_ids, "construct-invalid fixture must be DROPPED"
    assert {good_pos.id, good_neg.id} <= kept_ids, "valid fixtures survive"
    reasons = {fid: r for fid, r in dropped}
    assert bad.id in reasons and "input" in reasons[bad.id].lower(), (
        f"drop must carry a recorded reason mentioning input: {dropped}")
