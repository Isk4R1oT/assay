"""Inspect `@scorer` adapter — one scorer, all declared tiers.

A sample passes an epoch IFF every declared tier passes (no partial credit —
skill-creator grader discipline). Each tier's per-op evidence is persisted to
`Score.metadata` so every verdict is an auditable transcript line, never a
bare number (PROJECT.md §8.1). A crashed/errored solver run scores INCORRECT
and is NEVER dropped from the denominator (RDI item 9 / PROJECT.md §5).

`release=True` (PARALLEL-BRIEF §3/§4.5 `--release`) ADDS the T3 judge tier:
for any fixture that carries a subjective T3 slice the judge runs as its OWN
fresh, context-blind `query()` (SDK-MAP separate-session, judge never sees the
proposed oracle / author intent). That judge call is METERED, so it goes
through the §2 atomic-reserve guard exactly like the SUT — cannot reserve ⇒
the T3 tier is INCOMPLETE (fails closed, never imputed/fabricated). A fixture
with NO subjective slice (e.g. every rust-cc compiler-oracle case, t3=None)
is honestly T3-N/A: the judge does not run and does not gate — the trust-tier
rests on the deterministic oracle, never a same-family judge (DECISIONS
§10.5; never auto-upgraded).
"""

from __future__ import annotations

from pathlib import Path

from inspect_ai.scorer import (
    CORRECT,
    INCORRECT,
    NOANSWER,
    Score,
    Target,
    accuracy,
    scorer,
)
from inspect_ai.solver import TaskState

from assay.schema import Fixture
from assay.score.t1 import eval_t1
from assay.score.t2 import eval_t2
from assay.trace import Trace, trace_from_json

_JUDGE_CAP_USD = 0.50  # the judge is a bounded, single-turn metered call


def _load_reference(fx: Fixture) -> str:
    """The T3 reference lives OUT of the agent FS (schema). Read it if the
    plugin ships one; an absent reference is honestly an empty string (the
    blind judge then has rubric + transcript only) — never fabricated."""
    spec = fx.assertions.T3
    if spec is None:
        return ""
    p = Path(fx.target.plugin.path) / spec.reference_ref
    return p.read_text(errors="replace") if p.is_file() else ""


async def _run_t3_release(fx: Fixture, trace: Trace) -> dict[str, object] | None:
    """Metered, reserve-guarded, context-blind T3 judge. Returns None when
    the fixture has NO subjective slice (T3 N/A — does not gate). Otherwise
    a typed verdict dict; on a budget reservation miss the verdict is
    INCOMPLETE+failed (never imputed). t3.py (a PROTOCOL module) is reused,
    never modified — the freeze stays intact."""
    if fx.assertions.T3 is None:
        return None  # honest T3-N/A (compiler-oracle / process plugin)

    import json

    from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, query

    from assay import budget
    from assay.roles import RoleConfig, role_directionality
    from assay.score.t3 import judge_session_invocation

    rc = RoleConfig(
        generator_model=fx.provenance.generator_model,
        sut_model=fx.runtime.model,
        judge_model=fx.assertions.T3.judge_model,
    )
    reference = _load_reference(fx)
    # $0 + blindness ENFORCED inside (build_blind_judge_prompt); same-family
    # (claude-only) is permitted here and honestly stamped directional.
    opts, prompt, directionality = judge_session_invocation(rc, fx, trace, reference)

    if not await budget.try_reserve(_JUDGE_CAP_USD):
        return {
            "passed": False, "incomplete": True,
            "directionality": role_directionality(rc),
            "per_criterion": (),
            "weak_flags": ("judge budget_skipped — T3 INCOMPLETE, never "
                           "imputed (§2 reserve guard)",),
        }
    out: list[str] = []
    cost = 0.0
    try:
        async for msg in query(prompt=prompt, options=opts):
            if isinstance(msg, AssistantMessage):
                for b in msg.content:
                    if isinstance(b, TextBlock):
                        out.append(b.text)
            elif isinstance(msg, ResultMessage) and msg.total_cost_usd:
                cost = float(msg.total_cost_usd)
    finally:
        await budget.reconcile_release(
            f"judge[{fx.id}]", _JUDGE_CAP_USD, cost)

    text = "\n".join(out)
    s, e = text.find("{"), text.rfind("}")
    try:
        doc = json.loads(text[s : e + 1]) if s != -1 and e != -1 else {}
    except json.JSONDecodeError:
        doc = {}
    crits = doc.get("criteria") if isinstance(doc.get("criteria"), list) else []
    rows = tuple(
        (str(c.get("id", "")), bool(c.get("passed", False)),
         str(c.get("evidence", "")))
        for c in crits if isinstance(c, dict)
    )
    spec = fx.assertions.T3
    covered = len(rows) / max(len(spec.criteria), 1)
    passed = (bool(rows) and all(p for _, p, _ in rows)
              and covered >= spec.pass_threshold)
    return {
        "passed": passed, "incomplete": False,
        "directionality": directionality,
        "per_criterion": rows,
        "weak_flags": tuple(
            str(x) for x in doc.get("weak_assertion_flags", [])
            if isinstance(doc.get("weak_assertion_flags"), list)
        ),
        "cost_usd": cost,
    }


@scorer(metrics=[accuracy()])
def assay_tiers(release: bool = False):
    async def score(state: TaskState, target: Target) -> Score:
        fx = Fixture.model_validate(state.metadata["fixture"])
        run = state.metadata.get("assay") or {}
        if run.get("trace") is None:
            # §1 / E.1: an UN-MEASURED sample (budget-skip, watchdog, or
            # API-exhaustion) is HONEST-INCOMPLETE → NOANSWER, which
            # _epoch_vectors EXCLUDES so pass^k is NEVER imputed for it.
            # A genuine crash (no interruption flag) STAYS INCORRECT —
            # a real run that failed is never dropped (RDI item 9).
            interrupted = bool(
                run.get("budget_skipped")
                or run.get("watchdog_timeout")
                or run.get("api_exhausted")
            )
            return Score(
                value=NOANSWER if interrupted else INCORRECT,
                answer="<un-measured>" if interrupted else "<no trace>",
                explanation=(
                    ("honest-incomplete (un-measured, pass^k NOT imputed): "
                     if interrupted else "solver error: ")
                    + str(run.get("error", "unknown"))
                ),
                metadata={
                    "tier_pass": {"run": False},
                    "interrupted": interrupted,
                    "error": run.get("error"),
                },
            )
        trace = trace_from_json(run["trace"])
        work_cwd = Path(run.get("work_cwd", "."))
        cfs = {k: trace_from_json(v) for k, v in (run.get("counterfactuals") or {}).items()}

        t1 = eval_t1(trace, fx.assertions.T1, work_cwd=work_cwd, fixture=fx)
        t2 = eval_t2(trace, fx.assertions.T2, counterfactuals=cfs)
        all_pass = t1.passed and t2.passed

        ev = {
            "T1": [(r.op, r.passed, r.evidence) for r in t1.results],
            "T2": [(r.op, r.passed, r.evidence) for r in t2.results],
        }
        tier_pass: dict[str, object] = {"T1": t1.passed, "T2": t2.passed}
        t3meta: dict[str, object] | None = None

        # T3 ONLY in --release. Absent slice ⇒ honest N/A (does not gate);
        # present ⇒ the metered, reserve-guarded, context-blind judge gates.
        if release:
            t3 = await _run_t3_release(fx, trace)
            if t3 is None:
                tier_pass["T3"] = "n/a"
                ev["T3"] = [("judge", True, "n/a — no subjective slice "
                             "(deterministic oracle; not a same-family judge)")]
            else:
                t3_ok = bool(t3["passed"])
                all_pass = all_pass and t3_ok
                tier_pass["T3"] = t3_ok
                t3meta = t3
                ev["T3"] = [
                    (cid, ok, evi) for cid, ok, evi in t3["per_criterion"]
                ] or [("judge", t3_ok,
                       f"{'incomplete' if t3.get('incomplete') else 'verdict'}"
                       f" · {t3['directionality']}")]

        tier_pass["all"] = all_pass
        return Score(
            value=CORRECT if all_pass else INCORRECT,
            answer=(f"T1={t1.passed} T2={t2.passed}"
                    + (f" T3={tier_pass.get('T3')}" if release else "")),
            explanation="; ".join(
                f"{tier}:{op}={'ok' if ok else 'FAIL'}({evi})"
                for tier, rows in ev.items()
                for op, ok, evi in rows
            ) or "no assertions",
            metadata={
                "tier_pass": tier_pass,
                "evidence": ev,
                "fixture_id": fx.id,
                "tags": fx.validity.tags,
                "scored": fx.scored,
                "release": release,
                "t3": t3meta,
                "null_must_fail": fx.validity.null_component_must_fail,
                "cost_usd": (trace.result.total_cost_usd if trace.result else None),
                "cc_version": (trace.result.claude_code_version if trace.result else ""),
                "model": (trace.result.model if trace.result else ""),
            },
        )

    return score
