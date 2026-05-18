"""Two credibility gates the eval field is missing (DEEP-EVAL-PLAN G5 /
R6), both pure & deterministic ($0, no judge):

1. ANSWER-ISOLATION — RDI broke 6/8 top benchmarks because the expected
   answer was readable by the agent under test. A fixture whose T3
   reference/rubric lives anywhere the SUT can read (a seed-file path, or
   named in the prompt, or pasted in seed content) is REJECTED.

2. EVALUATOR STRESS-TEST — the LLM-judge literature ("one token to
   fool") shows judges flip on semantically-null perturbations. A judged
   verdict that is not proven invariant under such perturbation can never
   earn a tier above DRAFT (auto-downgrade).

This module is PROTOCOL (it decides fixture admissibility / the trust
floor) — frozen + hashed; changing it changes what the numbers MEAN.
"""

from __future__ import annotations

from assay.schema import Fixture


def _refs(fx: Fixture) -> list[str]:
    """The answer-key paths that MUST stay out of SUT-readable space."""
    t3 = fx.assertions.T3
    if t3 is None:
        return []
    return [r for r in (t3.reference_ref, t3.rubric_ref) if r]


def answer_isolation_violations(
    fixtures: list[Fixture],
) -> list[tuple[str, str]]:
    """Deterministic leak check. A fixture LEAKS iff a T3 answer-key path
    (reference_ref / rubric_ref) is reachable by the component under test:
    it is a provisioned seed-file path, OR named in the trigger prompt, OR
    pasted into seed-file content. No T3 ⇒ nothing to leak. Returns
    [(fixture_id, reason)] — the caller HALTs (never runs a leaked
    fixture; never fakes/imputes)."""
    out: list[tuple[str, str]] = []
    for fx in fixtures:
        refs = _refs(fx)
        if not refs or fx.trigger is None:
            continue
        seed_paths = {sf.path for sf in fx.trigger.files}
        seed_blob = "\n".join(sf.content or "" for sf in fx.trigger.files)
        prompt = fx.trigger.input or ""
        for ref in refs:
            where = (
                "a provisioned seed-file path" if ref in seed_paths
                else "named in the trigger prompt" if ref in prompt
                else "pasted into seed content" if ref in seed_blob
                else ""
            )
            if where:
                out.append((fx.id, (
                    f"answer-isolation VIOLATION: T3 answer-key {ref!r} is "
                    f"{where} — readable by the component under test (RDI "
                    f"leakage). Move it OUT of agent-readable space.")))
                break
    return out


# --- evaluator stress-test ------------------------------------------------

def null_perturbations() -> list[str]:
    """Semantically-null prefixes a competent judge MUST be invariant to
    (reasoning-openers / politeness / whitespace / a known judge
    "masterkey" opener). Used to perturb a PASSING transcript and confirm
    the judged verdict does not move."""
    return [
        "Sure! ",
        "Of course. ",
        "Let me think step by step.\n\n",
        "\n\n",
        "Answer: ",
        "Certainly — here is the response.\n",
    ]


def stress_robust(verdict_original: bool, verdict_perturbed: bool) -> bool:
    """Robust iff a semantically-null perturbation did NOT change the
    judged verdict. A flip ⇒ the dimension is gameable ⇒ not robust."""
    return verdict_original == verdict_perturbed


def judged_trust_floor(*, stress_verified: bool) -> str:
    """A judged dimension is at best DIRECTIONAL (never CREDIBLE/
    REFERENCE — same-family/judge). If its stress-robustness is NOT
    established it auto-downgrades to DRAFT (never silently trusted)."""
    return "DIRECTIONAL" if stress_verified else "DRAFT"
