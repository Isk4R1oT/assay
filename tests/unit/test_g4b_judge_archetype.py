"""DEEP-EVAL-PLAN G4b — the JUDGE archetype must NOT carry a phantom,
unprovisioned file oracle (the gap G6b exposed: llmops gutted to 3).

classify_checks stamped `file_present` for every filename the component
BODY merely mentions (`.llmops/requirements.json` etc. — files it READS,
not artifacts it PRODUCES). On a subjective/judge-routed fixture that
phantom positive op + empty trigger.files made construct_validity
D-α-DROP the very deep scenario we want. Fix: subjective ⇒ T1 is
result_subtype only (judge owns correctness, T2 owns discipline);
deterministic file_present stays ONLY for non-subjective components.

TDD ($0): FAIL pre-fix, PASS post-fix.
"""

from __future__ import annotations

from pathlib import Path

from assay.draft_agent import Signals, classify_checks, construct_validity
from assay.plugin_introspect import Component
from assay.schema import Fixture


def _sig(*, output_files, subjective):
    return Signals(
        component=Component("skill", "billing", "p:billing", "show spend",
                            Path("/tmp/none/billing.md")),
        allowed_tools=("Bash",), trigger_phrase="show spend",
        output_files=output_files, shipped_outcome_checker=None,
        emits_numbers=True, safety_tier=False,
        success_is_subjective=subjective)


def _fixture_from(t1, t3) -> Fixture:
    a = {"T1": list(t1), "T2": [{"op": "tool_called", "name_glob": "*"}]}
    if t3:
        a["T3"] = t3
    return Fixture.model_validate({
        "id": "f", "target": {"kind": "skill", "ref": "p:billing",
        "plugin": {"type": "local", "path": "/tmp/none"}},
        "provenance": {"origin": "generator_expanded", "seed_id": "s",
                       "generator_model": "claude-sonnet-4-6",
                       "human_verified_oracle": False},
        "trigger": {"input": "scenario the agent designed", "mode": "nl_trigger",
                    "files": []},  # judged-on-prompt, no provisioned file
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.5},
        "assertions": a})


def test_subjective_judge_fixture_has_no_phantom_file_oracle_and_survives():
    """A subjective component whose body NAMES files it reads must NOT get
    a file_present positive oracle — it must be a VALID POSITIVE+JUDGE
    fixture (T3 judges output, T2 discipline), NOT D-α-dropped."""
    t1, _t2, t3 = classify_checks(_sig(
        output_files=(".llmops/requirements.json", "../../DISCIPLINE.md"),
        subjective=True))
    assert t3 is not None, "subjective ⇒ judged"
    assert not any(e["op"] == "file_present" for e in t1), \
        "no phantom unprovisioned file oracle on a judged fixture (G4b)"
    ok, reason = construct_validity(_fixture_from(t1, t3))
    assert ok is True, f"deep judged scenario must SURVIVE, not drop: {reason}"


def test_non_subjective_keeps_deterministic_file_oracle():
    """Regression: a genuinely deterministic component still gets the
    file_present oracle (rust-cc-style); only the judge path drops it."""
    t1, _t2, t3 = classify_checks(_sig(output_files=("OUT.json",),
                                       subjective=False))
    assert t3 is None
    assert any(e["op"] == "file_present" for e in t1), \
        "non-subjective deterministic oracle UNCHANGED"
