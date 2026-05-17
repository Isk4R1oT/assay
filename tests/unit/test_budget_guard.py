"""Suite-level hard budget guard ($0, deterministic) — the cardinal
'never exceed the ceiling' invariant is a provable PRE-CHECK, and an
unaffordable sample is SKIPPED (incomplete, never run, never imputed).
"""

import importlib
from pathlib import Path

import pytest

from assay import budget


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    p = tmp_path / "SPEND.tsv"
    monkeypatch.setattr(budget, "LEDGER", p)
    monkeypatch.setenv("ASSAY_BUDGET_CEILING", "10.0")
    budget._reset_reserved_for_tests()
    yield p
    budget._reset_reserved_for_tests()


def test_affordable_is_a_hard_precheck(ledger):
    assert budget.cumulative() == 0.0 and budget.ceiling() == 10.0
    budget.add_spend("a", 7.5)
    assert budget.cumulative() == 7.5 and budget.remaining() == 2.5
    # a run whose HARD cap is 2.0 cannot breach 10.0 (7.5+2.0 ≤ 10) → ok
    assert budget.affordable(2.0) is True
    # a run whose cap is 3.0 COULD breach (7.5+3.0 > 10) → not affordable
    assert budget.affordable(3.0) is False
    # exact-fit is allowed (<=, never a cent over)
    assert budget.affordable(2.5) is True


def test_add_spend_is_the_single_running_total(ledger):
    budget.add_spend("draft", 1.0)
    budget.add_spend("sut[x]", 2.25)
    budget.add_spend("cf[x]", 0.5)
    assert budget.cumulative() == 3.75
    # the ledger carries every line + the latest cumulative_usd
    txt = ledger.read_text()
    assert "draft\t1.0000" in txt and "sut[x]\t2.2500" in txt
    assert txt.strip().splitlines()[-1] == "cumulative_usd\t3.7500"


def test_solver_skips_unaffordable_sample_without_spending(tmp_path, monkeypatch):
    """When the next run's cap would breach the ceiling the solver returns
    a budget_skipped sample — trace=None, NOT run, NOT imputed."""
    p = tmp_path / "SPEND.tsv"
    monkeypatch.setattr(budget, "LEDGER", p)
    monkeypatch.setenv("ASSAY_BUDGET_CEILING", "1.0")
    budget.add_spend("seed", 0.95)  # only $0.05 headroom

    from assay import solver as sol
    importlib.reload(sol)  # rebind budget reference fresh

    solve = sol.assay_solver()
    fx = {
        "id": "x", "target": {"kind": "skill", "ref": "p:s",
        "plugin": {"type": "local", "path": "/abs"}},
        "provenance": {"origin": "human_seed", "seed_id": "s",
                       "generator_model": "g", "human_verified_oracle": True},
        "trigger": {"input": "go", "mode": "nl_trigger"},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.80},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
    }

    class _St:
        def __init__(self):
            self.metadata = {"fixture": fx}
            self.completed = False

    import anyio
    st = anyio.run(solve, _St(), None)
    assert st.completed is True
    a = st.metadata["assay"]
    assert a["trace"] is None and a.get("budget_skipped") is True
    assert "would exceed" in a["error"]
    # NOTHING was spent — cumulative unchanged (no SDK call made)
    assert budget.cumulative() == 0.95
    monkeypatch.setattr(budget, "LEDGER", Path(".e2e/SPEND.tsv"))


def test_real_ledger_state_is_honest():
    # the committed ledger is the single source of truth, ceiling 150
    assert budget.ceiling() == 150.0
    assert 0.0 <= budget.cumulative() <= 150.0
    assert budget.remaining() == 150.0 - budget.cumulative()


def test_atomic_reserve_holds_ceiling_under_concurrency(ledger):
    """PARALLEL-BRIEF §2 PROOF ($0): with K concurrent samples whose caps
    collectively exceed the headroom, the atomic reserve guard keeps
    `committed + Σ(reserved) <= ceiling` at EVERY instant; over-budget
    samples are REJECTED (caller skips → incomplete, never run)."""
    import anyio

    budget.add_spend("seed", 4.0)        # committed $4, ceiling $10 ⇒ $6 room
    caps = [2.0] * 8                     # 8 concurrent samples, $2 each ⇒ $16
    breached = {"hit": False}
    results: list[bool] = []

    async def monitor(stop: anyio.Event) -> None:
        # samples the provable quantity continuously during the storm
        while not stop.is_set():
            if budget.committed_plus_reserved() > budget.ceiling() + 1e-9:
                breached["hit"] = True
            await anyio.sleep(0)

    async def sample(cap: float) -> None:
        ok = await budget.try_reserve(cap)
        results.append(ok)
        if ok:
            await anyio.sleep(0.01)      # simulate the in-flight metered run
            # actual ≤ cap (the SDK hard per-run cap); reconcile + release
            await budget.reconcile_release("sut", cap, cap * 0.5)

    async def main() -> None:
        stop = anyio.Event()
        async with anyio.create_task_group() as tg:
            tg.start_soon(monitor, stop)
            async with anyio.create_task_group() as workers:
                for c in caps:
                    workers.start_soon(sample, c)
            stop.set()

    anyio.run(main)

    assert breached["hit"] is False, "ceiling breached under concurrency"
    # exactly the runs that fit were admitted: $4 committed + 3×$2 = $10
    assert sum(results) == 3 and results.count(False) == 5
    # all reservations released; final committed = 4 + 3*(2*0.5) = 7 ≤ 10
    assert budget.reserved_in_flight() == 0.0
    assert budget.cumulative() == 7.0 <= budget.ceiling()


def test_cannot_reserve_means_skip_never_run(ledger):
    import anyio
    budget.add_spend("seed", 9.5)                     # $0.5 room, ceiling $10
    assert anyio.run(budget.try_reserve, 0.8) is False  # 9.5+0.8 > 10 ⇒ reject
    assert budget.reserved_in_flight() == 0.0           # nothing reserved
    assert budget.cumulative() == 9.5                   # nothing spent/run
    assert anyio.run(budget.try_reserve, 0.5) is True   # exact-fit admitted
    assert budget.reserved_in_flight() == 0.5
