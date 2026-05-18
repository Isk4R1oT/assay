"""DEEP-EVAL-PLAN G4 — tiered routing: deterministic sub-checks + T3 judge
(Bug D, R2/R3).

Bug D: classify_checks emitted a T3 judge ONLY `if success_is_subjective
and not s.output_files`. The rich agent scenarios (billing report, deploy
plan, projection) ARE subjective-but-real AND emit an artifact → they
got only a shallow "file exists" T1 and NEVER a quality judge. R2: keep
the deterministic sub-checks. R3: ALSO judge the subjective content,
with a claude-only / directional judge (never auto-CREDIBLE), reusing
the already-built score_t3 / negative unchanged.

TDD ($0): FAIL pre-fix, PASS post-fix.
"""

from __future__ import annotations

from pathlib import Path

from assay.draft_agent import Signals, classify_checks
from assay.plugin_introspect import Component


def _sig(*, output_files: tuple[str, ...], subjective: bool) -> Signals:
    return Signals(
        component=Component("skill", "billing", "p:billing", "show spend",
                            Path("/tmp/none/billing.md")),
        allowed_tools=("Bash",), trigger_phrase="show spend",
        output_files=output_files, shipped_outcome_checker=None,
        emits_numbers=True, safety_tier=False,
        success_is_subjective=subjective,
    )


def test_subjective_with_artifact_gets_BOTH_deterministic_and_judge():
    """The Bug-D case: a subjective-but-real scenario that DOES emit a
    report file must get deterministic sub-checks (R2) AND a T3 judge of
    the content (R3) — not just 'file exists'."""
    t1, t2, t3 = classify_checks(_sig(output_files=("REPORT.md",),
                                      subjective=True))
    assert t3 is not None, "subjective-with-artifact MUST be judged (Bug D)"
    assert {"rubric_ref", "reference_ref", "criteria", "judge_model"} <= set(t3)
    t1ops = {e["op"] for e in t1}
    t2ops = {e["op"] for e in t2}
    # R2 (corrected by G4b): deterministic sub-checks for a JUDGED fixture
    # live in T2 discipline (no provisioned file needed) — NOT a phantom
    # unprovisioned T1 file_present (that was the D-α-drop bug). T1 is the
    # bounded result gate; T3 owns correctness; T2 owns the discipline.
    assert "result_subtype" in t1ops
    assert "file_present" not in t1ops, \
        "no phantom unprovisioned file oracle on a judged fixture (G4b)"
    assert "tool_called" in t2ops, \
        "deterministic discipline sub-checks KEPT in T2 (R2)"


def test_subjective_without_artifact_still_judged_regression():
    _, _, t3 = classify_checks(_sig(output_files=(), subjective=True))
    assert t3 is not None  # unchanged behavior


def test_purely_deterministic_stays_T1_only_no_judge():
    _, _, t3 = classify_checks(_sig(output_files=("OUT.json",),
                                    subjective=False))
    assert t3 is None, "non-subjective ⇒ T1-only, no judge (R2)"


def test_judge_model_is_claude_only_and_role_distinct():
    """claude-only directive (DECISIONS §10.5) + generator≠judge≠SUT not
    regressed: the judge is a Claude model, NOT gemini, and a different
    model string than SUT (claude-opus-4-7) / generator (claude-sonnet-4-6)."""
    _, _, t3 = classify_checks(_sig(output_files=(), subjective=True))
    jm = str(t3["judge_model"])
    assert "claude" in jm and "gemini" not in jm, f"claude-only: {jm}"
    assert jm not in ("claude-opus-4-7", "claude-sonnet-4-6"), \
        f"judge must be role-distinct from SUT/generator: {jm}"
