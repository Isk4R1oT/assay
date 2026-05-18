"""DEEP-EVAL-PLAN G5 — the two credibility gates the field is missing
(R6). RDI broke 6/8 benchmarks on answer LEAKAGE; the LLM-judge
literature shows judges flip on semantically-null perturbations
("one token to fool"). Both are deterministic $0 gates here.

TDD: FAIL pre-fix (module absent), PASS post-fix.
"""

from __future__ import annotations

from assay.schema import Fixture


def _fx(*, t3: dict | None, files: list, trig: str = "do the task") -> Fixture:
    a: dict = {"T1": [{"op": "result_subtype", "equals": "success"}],
               "T2": [{"op": "tool_called", "name_glob": "*"}]}
    if t3 is not None:
        a["T3"] = t3
    return Fixture.model_validate({
        "id": "f", "target": {"kind": "skill", "ref": "p:x",
        "plugin": {"type": "local", "path": "/tmp/none"}},
        "provenance": {"origin": "generator_expanded", "seed_id": "s",
                       "generator_model": "g", "human_verified_oracle": False},
        "trigger": {"input": trig, "mode": "nl_trigger", "files": files},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.5},
        "assertions": a,
    })


_T3 = {"rubric_ref": "rubrics/x-soundness.md",
       "reference_ref": "references/x-expected.md",
       "criteria": ["sound"], "judge_model": "claude-haiku-4-5",
       "pass_threshold": 1.0}


# ── answer-isolation ──────────────────────────────────────────────────────

def test_answer_isolation_rejects_leaked_reference():
    from assay.isolation import answer_isolation_violations

    # CLEAN: reference/rubric live OUT of agent-readable space.
    clean = _fx(t3=_T3, files=[{"path": "input.txt", "content": "real input"}])
    assert answer_isolation_violations([clean]) == []

    # LEAK 1: the reference file is shipped as a SUT-readable seed file.
    leak_file = _fx(t3=_T3, files=[
        {"path": "references/x-expected.md", "content": "the gold answer"}])
    # LEAK 2: the reference path is named inside the prompt the SUT reads.
    leak_prompt = _fx(t3=_T3, files=[],
                      trig="do the task; see references/x-expected.md")
    v = {i for i, _ in answer_isolation_violations([leak_file, leak_prompt])}
    assert v == {"f"}  # both ids are "f"; both must be flagged
    viols = answer_isolation_violations([leak_file])
    assert viols and "isolation" in viols[0][1].lower()

    # no T3 ⇒ nothing to leak ⇒ never a violation
    assert answer_isolation_violations([_fx(t3=None, files=[])]) == []


# ── evaluator stress-test ─────────────────────────────────────────────────

def test_stress_perturbations_are_semantically_null_and_flip_forces_draft():
    from assay.isolation import (
        judged_trust_floor,
        null_perturbations,
        stress_robust,
    )

    ps = null_perturbations()
    assert len(ps) >= 3 and all(isinstance(p, str) and p for p in ps)

    # robust = verdict unchanged under perturbation
    assert stress_robust(True, True) is True
    assert stress_robust(False, False) is True
    # a verdict that FLIPS under a null perturbation is NOT robust
    assert stress_robust(True, False) is False

    # a judged fixture whose stress robustness is NOT established can never
    # earn a tier above DRAFT (auto-downgrade).
    assert judged_trust_floor(stress_verified=False) == "DRAFT"
    assert judged_trust_floor(stress_verified=True) != "DRAFT"


def test_committed_corpora_pass_answer_isolation_regression():
    """The shipped corpora must already be leak-free (no regression)."""
    from pathlib import Path

    from assay.dataset import load_fixtures
    from assay.isolation import answer_isolation_violations

    for p in ("corpus/rust-cc/rust-cc.jsonl",
              "corpus/llmops-cc/llmops-cc.jsonl"):
        fp = Path(p)
        if fp.exists():
            assert answer_isolation_violations(load_fixtures(fp)) == [], p
