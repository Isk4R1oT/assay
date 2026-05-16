"""Step D — the T3 cross-family judge is an ADDED tier atop deterministic
T1/T2 (never a replacement); a generator/judge/SUT family collision FAILS.
"""

from pathlib import Path

import pytest

from assay.draft_agent import (
    DrafterCircularEval,
    Signals,
    assert_drafter_families,
    classify_checks,
)
from assay.plugin_introspect import Component
from assay.schema import Fixture
from assay.score.t3 import CircularEval, assert_cross_family, score_t3
from assay.trace import Trace


def _subjective_signals() -> Signals:
    c = Component("skill", "advisor", "p:advisor",
                  "recommend and advise on a strategy", Path("/dev/null"))
    return Signals(component=c, allowed_tools=("Read",),
                   trigger_phrase="recommend a strategy",
                   output_files=(),               # no deterministic artifact
                   shipped_outcome_checker=None,
                   emits_numbers=True, safety_tier=False,
                   success_is_subjective=True)     # → a T3 slice


def test_t3_is_additive_never_a_replacement():
    t1, t2, t3 = classify_checks(_subjective_signals())
    assert t3 is not None                                  # subjective slice
    assert any(o["op"] == "result_subtype" for o in t1)    # deterministic T1
    assert any(o["op"] == "tool_called" for o in t2)       # deterministic T2
    # T3 sits ON TOP — it does not remove the deterministic tiers.


def test_t3_never_makes_a_number_credible_by_itself():
    """A card with a T3 but NO deterministic command oracle and not
    human-verified stays DRAFT (scored False). Credibility is a
    deterministic/human oracle; the judge is an added OUTSIDE VIEW only."""
    fx = Fixture.model_validate({
        "id": "subjective-only",
        "target": {"kind": "skill", "ref": "p:advisor",
                   "plugin": {"type": "local", "path": "/abs"}},
        "provenance": {"origin": "generator_expanded", "seed_id": "s",
                       "generator_model": "gpt-5", "human_verified_oracle": False},
        "trigger": {"input": "advise", "mode": "nl_trigger"},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
        "assertions": {
            "T1": [{"op": "result_subtype", "equals": "success"}],
            "T2": [{"op": "tool_called", "name_glob": "*"}],
            "T3": {"rubric_ref": "r.md", "reference_ref": "ref.md",
                   "criteria": ["defensible"], "judge_model": "gemini-2.5-pro",
                   "pass_threshold": 1.0},
        },
    })
    assert fx.scored is False  # DRAFT — the judge alone never upgrades trust


def test_drafter_family_collision_fails():
    assert_drafter_families("gpt-5", "gemini-2.5-pro", "claude-opus-4-7")
    with pytest.raises(DrafterCircularEval):
        assert_drafter_families("claude-3-5", "gemini-2.5-pro", "claude-opus-4-7")
    with pytest.raises(DrafterCircularEval):
        assert_drafter_families("gpt-5", "gpt-4o", "claude-opus-4-7")


def test_existing_phase4_judge_guard_intact():
    base = {
        "id": "j", "target": {"kind": "skill", "ref": "x:y",
        "plugin": {"type": "local", "path": "/a"}},
        "provenance": {"origin": "human_seed", "seed_id": "s",
                       "generator_model": "gpt-5", "human_verified_oracle": True},
        "trigger": {"input": "go", "mode": "nl_trigger"},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}],
                       "T3": {"rubric_ref": "r", "reference_ref": "ref",
                              "criteria": ["a", "b"], "judge_model": "gemini-2.5",
                              "pass_threshold": 1.0}},
    }
    assert_cross_family(Fixture.model_validate(base))  # gemini vs claude — ok
    same = {**base, "assertions": {**base["assertions"],
            "T3": {**base["assertions"]["T3"], "judge_model": "claude-sonnet-4-6"}}}
    with pytest.raises(CircularEval):
        assert_cross_family(Fixture.model_validate(same))
    # no-partial-credit still holds (Phase-4 contract carried untouched)
    fx = Fixture.model_validate(base)
    r = score_t3(fx, Trace(assistant_text="x"), "ref",
                 {"criteria": [{"id": "a", "passed": True, "evidence": "e"},
                               {"id": "b", "passed": False, "evidence": "e"}],
                  "weak_assertion_flags": []})
    assert r.passed is False
