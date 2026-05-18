"""CORPUS-VALIDITY-FIX-BRIEF §3.E — the two infra hazards from the v1 run,
each proven by a $0 test that FAILS pre-fix and PASSES post-fix.

(i)  a pathological fixture HUNG the tail (message-reader never returned) →
     a per-fixture WATCHDOG must bound it to an honest-incomplete record so
     ONE fixture can NEVER wedge the whole suite.
(ii) a concurrent mutmut run mutated a FROZEN protocol module mid-run; only
     post-hoc SHA forensics caught it → at run start the protocol must be
     HASH-PINNED and the run HALTed immediately on any mid-run drift.
"""

from __future__ import annotations

import anyio
import pytest

# ── (i) per-fixture watchdog → honest-incomplete, suite never wedged ───────

def test_hung_fixture_is_bounded_to_incomplete(tmp_path, monkeypatch):
    """A SUT drive that hangs forever must be bounded by the watchdog: the
    sample returns (completed) as an honest-incomplete record — trace=None,
    watchdog_timeout flagged, NOT imputed — and the budget reservation is
    released so the suite continues. FAILS pre-fix (no watchdog ⇒ hang)."""
    import importlib

    from assay import budget

    monkeypatch.setattr(budget, "LEDGER", tmp_path / "SPEND.tsv")
    monkeypatch.setenv("ASSAY_BUDGET_CEILING", "100.0")
    monkeypatch.setenv("ASSAY_FIXTURE_WATCHDOG_SEC", "1")  # tiny bound
    budget._reset_reserved_for_tests()

    from assay import solver as sol
    importlib.reload(sol)

    async def _hang(*_a, **_k):
        await anyio.sleep(3600)  # the wedge: never returns

    monkeypatch.setattr(sol, "_drive", _hang)

    fx = {
        "id": "wedger", "target": {"kind": "skill", "ref": "p:s",
        "plugin": {"type": "local", "path": "/abs"}},
        "provenance": {"origin": "human_seed", "seed_id": "s",
                       "generator_model": "g", "human_verified_oracle": True},
        "trigger": {"input": "go", "mode": "nl_trigger"},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.5},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
    }

    class _St:
        def __init__(self):
            self.metadata = {"fixture": fx}
            self.completed = False

    async def _run():
        with anyio.fail_after(20):  # the TEST itself must not hang
            return await sol.assay_solver()(_St(), None)

    st = anyio.run(_run)
    a = st.metadata["assay"]
    assert st.completed is True
    assert a["trace"] is None and a.get("watchdog_timeout") is True
    assert "watchdog" in a["error"].lower()
    # reservation released so the next fixture can run (suite not wedged)
    assert budget.reserved_in_flight() == 0.0
    monkeypatch.setattr(budget, "LEDGER", __import__("pathlib").Path(
        ".e2e/SPEND.tsv"))


# ── (ii) run-start hash-pin → HALT immediately on mid-run protocol drift ───

def test_drifted_protocol_halts_the_run(tmp_path):
    """Pin the protocol at run start; if any frozen protocol module changes
    mid-run, assert_protocol_intact must HALT immediately (not rely on
    post-hoc SHA forensics). FAILS pre-fix (no such pin/guard)."""
    from assay.freeze import (
        ProtocolDrifted,
        assert_protocol_intact,
        pin_protocol,
    )

    repo = tmp_path
    (repo / "assay/score").mkdir(parents=True)
    for m in ("assay/schema.py", "assay/score/t1.py", "assay/score/t2.py",
              "assay/score/t3.py", "assay/score/negative.py",
              "assay/isolation.py",
              "assay/stats.py", "assay/trust.py", "assay/validity.py",
              "assay/antigaming.py"):
        (repo / m).write_text(f"# {m}\n")

    pin = pin_protocol(repo)
    assert assert_protocol_intact(repo, pin) is None  # intact ⇒ no raise

    # a concurrent mutmut-style mutation of a FROZEN protocol module
    (repo / "assay/antigaming.py").write_text("# MUTATED mid-run\n")
    with pytest.raises(ProtocolDrifted) as ei:
        assert_protocol_intact(repo, pin)
    assert "antigaming" in str(ei.value)


# ── E.1 — API-exhaustion is the 3rd interruption cause: an un-measured ─────
#         sample MUST be honest-incomplete, never scored-0/imputed (§1).

def _fixture_dict() -> dict:
    return {
        "id": "ex", "target": {"kind": "skill", "ref": "p:s",
        "plugin": {"type": "local", "path": "/abs"}},
        "provenance": {"origin": "human_seed", "seed_id": "s",
                       "generator_model": "g", "human_verified_oracle": True},
        "trigger": {"input": "go", "mode": "nl_trigger"},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.5},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
    }


class _State:
    def __init__(self, run: dict):
        self.metadata = {"fixture": _fixture_dict(), "assay": run}
        self.completed = False


class _Sc:
    def __init__(self, value: str):
        self.value = value
        self.metadata: dict = {}


class _Smp:
    def __init__(self, sid: str, value: str):
        self.id = sid
        self.scores = {"assay": _Sc(value)}


class _Log:
    def __init__(self, samples: list):
        self.samples = samples


def test_api_exhaustion_is_honest_incomplete_not_a_scored_fail():
    """CORPUS-VALIDITY-FIX-BRIEF §1/§E.1. An 'out of usage' / API-exhausted
    SUT response is UN-MEASURED: it MUST be honest-incomplete (NOANSWER,
    excluded from pass^k), never scored-0/imputed. Same class as
    watchdog/budget-skip. A genuine crash (no interruption flag) MUST stay
    INCORRECT (RDI item 9 — a real run that failed is never dropped).
    FAILS pre-fix: no detector; scorer returns INCORRECT for the notice;
    _epoch_vectors counts it as a failure."""
    import anyio
    from inspect_ai.scorer import INCORRECT, NOANSWER

    from assay.score.inspect_scorers import assay_tiers
    from assay.scorecard import _epoch_vectors
    from assay.solver import _is_api_exhausted
    from assay.trace import ResultMeta, Trace

    def _mk(text: str) -> Trace:
        return Trace(assistant_text=text, result=ResultMeta(
            subtype="success", is_error=False, num_turns=1,
            total_cost_usd=0.0, model="claude-opus-4-7",
            claude_code_version="2.1.142", errors=(),
            permission_denials=0, api_error_status=None))

    # (1) deterministic detector — the exact Claude exhaustion notice
    assert _is_api_exhausted(_mk(
        "You're out of extra usage · resets 7pm (Asia/Yekaterinburg)")) is True
    assert _is_api_exhausted(_mk(
        "BLOCKED — there is no Rust in this project, not dispatching")) is False

    score = assay_tiers()

    async def _val(run: dict) -> str:
        return str((await score(_State(run), None)).value)

    # (2) all THREE interruption causes ⇒ NOANSWER (honest-incomplete),
    #     NEVER INCORRECT. A genuine crash (no flag) STAYS INCORRECT.
    assert anyio.run(_val, {"trace": None, "api_exhausted": True,
                            "error": "out of usage"}) == NOANSWER
    assert anyio.run(_val, {"trace": None, "watchdog_timeout": True,
                            "error": "watchdog"}) == NOANSWER
    assert anyio.run(_val, {"trace": None, "budget_skipped": True,
                            "error": "budget"}) == NOANSWER
    assert anyio.run(_val, {"trace": None,
                            "error": "RuntimeError: real crash"}) == INCORRECT

    # (3) _epoch_vectors EXCLUDES un-measured samples ⇒ pass^k NOT computed
    #     (len(vec) < N ⇒ incomplete); a real fail is still counted.
    log = _Log(
        [_Smp("ex", NOANSWER) for _ in range(5)]
        + [_Smp("realfail", INCORRECT) for _ in range(5)]
    )
    vecs = _epoch_vectors(log)
    assert "ex" not in vecs or len(vecs["ex"]) == 0, (
        "API-exhausted epochs must be EXCLUDED — pass^k never imputed")
    assert len(vecs["realfail"]) == 5 and not any(vecs["realfail"]), (
        "a genuine measured failure is still counted (RDI item 9)")
