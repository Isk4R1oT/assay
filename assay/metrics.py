"""Two-layer metrics (Step D).

LAYER 1 — universal, deterministic, cross-plugin comparable ($0, no judge):
effectiveness (tier pass), cost $, turns, latency, tool-discipline,
failure-mode. Pure functions over the recorded `Trace` + the deterministic
T1/T2 tier results. These are the only numbers comparable ACROSS plugins.

LAYER 2 — agent-PROPOSED, task-specialized (see `schema.Metric`): the agent
PROPOSES a metric from the benchmark essence; it is written into the
editable card and is SCORED PER TIER (`metric_tier`): a metric is
CREDIBLE-eligible ONLY if it is deterministic / human-verified — an
agent-proposed (judge) metric is forever DRAFT, never auto-upgraded
(PROJECT.md §8 / DECISIONS §9 moat). The agent never makes a metric
credible by saying so.
"""

from __future__ import annotations

from dataclasses import dataclass

from assay.schema import Metric
from assay.score.t2 import TierResult
from assay.trace import Trace


@dataclass(frozen=True)
class UniversalMetrics:
    effectiveness: bool          # all declared deterministic tiers passed
    cost_usd: float | None
    turns: int | None
    latency_ms: int | None
    tool_discipline: float       # fraction of declared T2 process ops passed
    failure_mode: str            # ok | error_* | oracle_fail | discipline_fail | no_trace


def _tool_discipline(t2: TierResult | None) -> float:
    if t2 is None or not t2.results:
        return 1.0  # no process contract declared ⇒ vacuously disciplined
    return sum(1 for r in t2.results if r.passed) / len(t2.results)


def _failure_mode(trace: Trace, t1: TierResult | None, t2: TierResult | None) -> str:
    if trace.result is None:
        return "no_trace"
    sub = trace.result.subtype
    if sub != "success":
        return sub  # error_max_budget_usd / error_max_turns / error_during_execution
    if t1 is not None and not t1.passed:
        return "oracle_fail"
    if t2 is not None and not t2.passed:
        return "discipline_fail"
    return "ok"


def universal_metrics(
    trace: Trace, t1: TierResult | None, t2: TierResult | None
) -> UniversalMetrics:
    """LAYER 1 — deterministic, cross-plugin comparable. No model, no judge."""
    r = trace.result
    eff = bool((t1 is None or t1.passed) and (t2 is None or t2.passed)
               and r is not None and r.subtype == "success")
    return UniversalMetrics(
        effectiveness=eff,
        cost_usd=(r.total_cost_usd if r else None),
        turns=(r.num_turns if r else None),
        latency_ms=(r.latency_ms if r else None),
        tool_discipline=round(_tool_discipline(t2), 4),
        failure_mode=_failure_mode(trace, t1, t2),
    )


def metric_tier(m: Metric) -> str:
    """SCORING rule for a LAYER-2 task-specialized metric — obeys the moat:
    deterministic / human-verified ⇒ CREDIBLE-eligible; an agent-proposed
    (judge) metric is DRAFT, NEVER auto-upgraded by the agent's say-so."""
    if m.kind == "deterministic" or m.human_verified:
        return "CREDIBLE"
    return "DRAFT"


def metrics_block(metrics: list[Metric]) -> list[tuple[str, str, str]]:
    """(name, tier, essence) rows for the scorecard/report — every
    agent-proposed metric shown WITH its honest tier, never hidden."""
    return [(m.name, metric_tier(m), m.essence) for m in metrics]
