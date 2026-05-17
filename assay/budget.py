"""Suite-level hard budget guard (ARCHITECTURE.md cost-instrumentation).

The cardinal invariant: cumulative metered Agent-SDK spend must NEVER exceed
the ceiling. The per-fixture `max_budget_usd` is the SDK's hard per-run cap,
so a PRE-CHECK `cumulative + next_run_cap <= ceiling` is a *provable*
guarantee the next run cannot breach the ceiling. On projected exhaustion
the solver STOPS before the next sample and marks it honestly `incomplete`
(never imputed, never a faked number — ARCHITECTURE: BudgetExhausted).

Shared, single source of truth = `.e2e/SPEND.tsv` (`cumulative_usd` line),
so the live drafter (`assay init --draft-live`) and the eval suite
(`assay run`) share ONE running total across processes. Runs strictly
sequential (the solver forces it) so the pre-check is race-free.
"""

from __future__ import annotations

import os
from pathlib import Path

LEDGER = Path(".e2e/SPEND.tsv")


def ceiling() -> float:
    return float(os.environ.get("ASSAY_BUDGET_CEILING", "150.0"))


def cumulative() -> float:
    if not LEDGER.exists():
        return 0.0
    last = 0.0
    for ln in LEDGER.read_text().splitlines():
        if ln.startswith("cumulative_usd\t"):
            try:
                last = float(ln.split("\t")[1])
            except (IndexError, ValueError):
                pass
    return last


def remaining() -> float:
    return ceiling() - cumulative()


def affordable(next_run_cap_usd: float) -> bool:
    """True iff a run whose HARD per-run cap is `next_run_cap_usd` cannot
    push cumulative past the ceiling (cumulative + cap <= ceiling)."""
    return cumulative() + max(0.0, next_run_cap_usd) <= ceiling()


def add_spend(label: str, usd: float) -> float:
    """Append a real metered charge + the new cumulative; return cumulative.
    The ONLY place spend is recorded — every metered call goes through here."""
    usd = float(usd or 0.0)
    new_cum = cumulative() + usd
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as fh:
        fh.write(f"{label}\t{usd:.4f}\n")
        fh.write(f"cumulative_usd\t{new_cum:.4f}\n")
    return new_cum
