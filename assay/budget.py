"""Suite-level hard budget guard (ARCHITECTURE.md cost-instrumentation;
PARALLEL-BRIEF §2 atomic-reserve guard).

The cardinal invariant: cumulative metered Agent-SDK spend must NEVER exceed
the ceiling — and this must survive PARALLEL samples. The serial pre-check
`cumulative + cap <= ceiling` is provable ONLY at max_samples=1: K
concurrent samples each pass it and collectively breach the ceiling.

The §2 ATOMIC RESERVE guard makes it provable under concurrency. Under one
`asyncio.Lock` (Inspect runs samples as concurrent asyncio tasks in ONE
event loop): admit a sample ONLY if
`committed(ledger) + Σ(reserved_in_flight) + this_cap <= ceiling`, then
reserve `this_cap`; on completion record the REAL cost (actual ≤ cap, since
`max_budget_usd` is the SDK's hard per-run cap) and release the reservation
— atomically. A sample that cannot reserve is SKIPPED → incomplete (never
run, never imputed, never faked). Provable property (asserted by a $0
concurrency test): at EVERY instant `committed + Σ(reserved) <= ceiling`,
so even ALL in-flight runs billing their full cap cannot exceed it.

Shared single source of truth = `.e2e/SPEND.tsv` (`cumulative_usd` line);
the live drafter and the eval suite share ONE running total.
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

LEDGER = Path(".e2e/SPEND.tsv")

# In-flight reservations (one `assay run` process; Inspect samples are
# asyncio tasks in a single event loop → an asyncio.Lock makes the
# reserve/admit/release critical sections atomic across await points).
_reserved: float = 0.0
_lock = asyncio.Lock()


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
    The ONLY place spend is recorded — every metered call goes through here.
    (Call sites use the atomic `reconcile_release`; this stays the single
    append primitive.)"""
    usd = float(usd or 0.0)
    new_cum = cumulative() + usd
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as fh:
        fh.write(f"{label}\t{usd:.4f}\n")
        fh.write(f"cumulative_usd\t{new_cum:.4f}\n")
    return new_cum


# --- §2 ATOMIC RESERVE guard (concurrency-safe) ---------------------------

def reserved_in_flight() -> float:
    return _reserved


def committed_plus_reserved() -> float:
    """The provable quantity: it is held ≤ ceiling at every instant."""
    return cumulative() + _reserved


async def try_reserve(cap_usd: float) -> bool:
    """ATOMICALLY admit a sample iff its hard cap still fits under the
    ceiling counting committed spend + ALL in-flight reservations. Returns
    True (reserved — caller MUST later `reconcile_release`) or False (the
    caller MUST skip → incomplete; never run, never impute)."""
    global _reserved
    cap = max(0.0, float(cap_usd or 0.0))
    async with _lock:
        if cumulative() + _reserved + cap <= ceiling():
            _reserved += cap
            return True
        return False


async def reconcile_release(label: str, cap_usd: float, actual_usd: float) -> float:
    """ATOMICALLY record the REAL metered charge (actual ≤ cap) and drop the
    reservation. `committed + reserved` can only decrease here (actual ≤ cap)
    so the ceiling invariant is preserved. Returns the new cumulative."""
    global _reserved
    cap = max(0.0, float(cap_usd or 0.0))
    async with _lock:
        new_cum = add_spend(label, float(actual_usd or 0.0))
        _reserved = max(0.0, _reserved - cap)
        return new_cum


def _reset_reserved_for_tests() -> None:  # test hygiene only
    global _reserved
    _reserved = 0.0
