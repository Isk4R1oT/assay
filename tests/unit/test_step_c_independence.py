"""Step C — native tiered independence ($0, no SDK spend).

Asserts: judge is context-BLIND to the generator rationale + the proposed
oracle; generator/SUT/judge run as SEPARATE SDK sessions (SDK-native);
role/family-collision is caught; directionality is honestly stamped and a
claude-only judge is NEVER auto-upgraded to REFERENCE.
"""

import pytest

from assay.roles import (
    RoleCollision,
    RoleConfig,
    assert_roles_independent,
    reference_eligible,
    role_directionality,
)
from assay.schema import Fixture
from assay.score.t3 import (
    JUDGE_SYSTEM,
    CircularEval,
    JudgeContextLeak,
    assert_cross_family,
    assert_judge_context_blind,
    build_blind_judge_prompt,
    judge_directionality,
    judge_session_invocation,
    score_t3,
)
from assay.trace import Trace

_SENTINEL = "ZZ_PROPOSED_ORACLE_SECRET_4242"

_FX = {
    "id": "j",
    "target": {"kind": "skill", "ref": "p:adv",
               "plugin": {"type": "local", "path": "/abs"}},
    "provenance": {"origin": "generator_expanded", "seed_id": "s",
                   "generator_model": "claude-haiku-4-5",
                   "human_verified_oracle": False},
    "trigger": {"input": "go", "mode": "nl_trigger"},
    "expected_regime": {"should_trigger": True, "disclosure": "secretdisc"},
    "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
    "assertions": {
        "T1": [{"op": "known_value", "extract_regex": "x",
                "equals": _SENTINEL}],
        "T2": [{"op": "tool_called", "name_glob": "Bash"}],
        "T3": {"rubric_ref": "r.md", "reference_ref": "ref.md",
               "criteria": ["defensible", "traceable"],
               "judge_model": "claude-opus-4-7", "pass_threshold": 1.0},
    },
}


def _fx() -> Fixture:
    return Fixture.model_validate(_FX)


def test_judge_prompt_is_blind_to_proposed_oracle_and_intent():
    fx = _fx()
    prompt = build_blind_judge_prompt(fx, Trace(assistant_text="agent did X"),
                                      "the reference answer")
    # the proposed oracle literal + op + author-intent disclosure are ABSENT
    assert _SENTINEL not in prompt
    assert '"op": "known_value"' not in prompt
    assert "secretdisc" not in prompt
    # it DOES contain only rubric (criteria) + transcript + reference
    assert "defensible" in prompt and "the reference answer" in prompt
    assert "agent did X" in prompt


def test_assert_judge_context_blind_raises_on_leak():
    fx = _fx()
    leaking = f"REFERENCE: ok\nCRITERIA: [...]\nleak {_SENTINEL} here"
    with pytest.raises(JudgeContextLeak):
        assert_judge_context_blind(leaking, fx)


def test_judge_runs_as_separate_disjoint_session():
    fx = _fx()
    rc = RoleConfig(generator_model="claude-haiku-4-5",
                    sut_model="claude-opus-4-7",
                    judge_model="claude-sonnet-4-6")
    opts, prompt, dirn = judge_session_invocation(
        rc, fx, Trace(assistant_text="ag"), "REF")
    # SDK-native separate session: judge's own model + own system prompt +
    # NO project/context bleed (setting_sources=[]). query() = fresh session.
    assert opts.model == "claude-sonnet-4-6"
    assert opts.system_prompt == JUDGE_SYSTEM
    assert opts.setting_sources == []
    assert _SENTINEL not in prompt  # blindness enforced inside the builder
    assert "directional, not REFERENCE" in dirn  # claude-only ⇒ directional


def test_role_family_collision_and_directionality():
    # claude-only: independent sessions, but honestly directional, NOT REFERENCE
    rc_same = RoleConfig("claude-haiku-4-5", "claude-opus-4-7",
                         "claude-sonnet-4-6")
    assert_roles_independent(rc_same)  # ok (separate sessions by construction)
    assert role_directionality(rc_same) == "same-family — directional, not REFERENCE"
    assert reference_eligible(rc_same) is False  # NEVER auto-upgraded

    # lying about a foreign judge (same-family + claimed opt-in) ⇒ collision
    with pytest.raises(RoleCollision):
        assert_roles_independent(RoleConfig("claude-haiku-4-5",
                                            "claude-opus-4-7",
                                            "claude-3", judge_foreign_optin=True))

    # genuine foreign judge, user-opted-in ⇒ REFERENCE-eligible (opt-in only)
    rc_ref = RoleConfig("claude-haiku-4-5", "claude-opus-4-7",
                        "gemini-2.5-pro", judge_foreign_optin=True)
    assert_roles_independent(rc_ref)
    assert reference_eligible(rc_ref) is True
    assert "REFERENCE-eligible" in role_directionality(rc_ref)
    # foreign by id but NOT opted-in ⇒ still only directional
    rc_noopt = RoleConfig("claude-haiku-4-5", "claude-opus-4-7",
                          "gemini-2.5-pro", judge_foreign_optin=False)
    assert reference_eligible(rc_noopt) is False


def test_existing_phase4_judge_guards_not_regressed():
    # the hard cross-family guard + no-partial-credit scoring still hold
    fx = _fx()
    with pytest.raises(CircularEval):
        assert_cross_family(fx)  # judge claude == SUT claude (strict path)
    assert "directional only" in judge_directionality(fx)
    r = score_t3(_ref_fx(), Trace(assistant_text="x"), "ref",
                 {"criteria": [{"id": "a", "passed": True, "evidence": "e"},
                               {"id": "b", "passed": False, "evidence": "e"}],
                  "weak_assertion_flags": []})
    assert r.passed is False  # one fail ⇒ whole fail (unchanged)


def _ref_fx() -> Fixture:
    spec = {**_FX, "assertions": {**_FX["assertions"],
            "T3": {**_FX["assertions"]["T3"], "judge_model": "gemini-2.5-pro"}}}
    return Fixture.model_validate(spec)
