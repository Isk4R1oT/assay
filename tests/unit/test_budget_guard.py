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
    return p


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
