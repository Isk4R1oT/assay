"""Inspect `@scorer` adapter — one scorer, all declared tiers.

A sample passes an epoch IFF every declared tier passes (no partial credit —
skill-creator grader discipline). Each tier's per-op evidence is persisted to
`Score.metadata` so every verdict is an auditable transcript line, never a
bare number (PROJECT.md §8.1). A crashed/errored solver run scores INCORRECT
and is NEVER dropped from the denominator (RDI item 9 / PROJECT.md §5).
"""

from __future__ import annotations

from pathlib import Path

from inspect_ai.scorer import CORRECT, INCORRECT, Score, Target, accuracy, scorer
from inspect_ai.solver import TaskState

from assay.schema import Fixture
from assay.score.t1 import eval_t1
from assay.score.t2 import eval_t2
from assay.trace import trace_from_json


@scorer(metrics=[accuracy()])
def assay_tiers():
    async def score(state: TaskState, target: Target) -> Score:
        fx = Fixture.model_validate(state.metadata["fixture"])
        run = state.metadata.get("assay") or {}
        if run.get("trace") is None:
            return Score(
                value=INCORRECT,
                answer="<no trace>",
                explanation=f"solver error: {run.get('error', 'unknown')}",
                metadata={"tier_pass": {"run": False}, "error": run.get("error")},
            )
        trace = trace_from_json(run["trace"])
        work_cwd = Path(run.get("work_cwd", "."))
        cfs = {k: trace_from_json(v) for k, v in (run.get("counterfactuals") or {}).items()}

        t1 = eval_t1(trace, fx.assertions.T1, work_cwd=work_cwd)
        t2 = eval_t2(trace, fx.assertions.T2, counterfactuals=cfs)
        # T3 is release-only (Phase 4); absent ⇒ not gating here.
        all_pass = t1.passed and t2.passed

        ev = {
            "T1": [(r.op, r.passed, r.evidence) for r in t1.results],
            "T2": [(r.op, r.passed, r.evidence) for r in t2.results],
        }
        return Score(
            value=CORRECT if all_pass else INCORRECT,
            answer=f"T1={t1.passed} T2={t2.passed}",
            explanation="; ".join(
                f"{tier}:{op}={'ok' if ok else 'FAIL'}({evi})"
                for tier, rows in ev.items()
                for op, ok, evi in rows
            ) or "no assertions",
            metadata={
                "tier_pass": {"T1": t1.passed, "T2": t2.passed, "all": all_pass},
                "evidence": ev,
                "fixture_id": fx.id,
                "tags": fx.validity.tags,
                "scored": fx.scored,
                "null_must_fail": fx.validity.null_component_must_fail,
                "cost_usd": (trace.result.total_cost_usd if trace.result else None),
                "cc_version": (trace.result.claude_code_version if trace.result else ""),
                "model": (trace.result.model if trace.result else ""),
            },
        )

    return score
