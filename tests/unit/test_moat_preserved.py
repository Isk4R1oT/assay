"""Step C — the validity moat is preserved on the DERIVED-from-cards corpus.

Scored oracle is deterministic/human-verified, NEVER agent-defined; the
construct-validity + null-component gate still runs and still drops;
null-baseline ≈ 0; no-oracle-in-mocks enforced; trust-tier never
auto-upgraded.
"""

from pathlib import Path

import pytest

from assay.antigaming import antigaming_gate
from assay.dataset import load_fixtures
from assay.mock.oracle_gate import assert_no_oracle_in_mocks
from assay.validity import phase1_deterministic_gates

RUST = Path("/Users/igor/Projects/rust-cc")
RUST_JL = Path("corpus/rust-cc/rust-cc.jsonl")
LLMOPS_JL = Path("corpus/llmops-cc/llmops-cc.jsonl")
pytestmark = pytest.mark.skipif(
    not (RUST / ".rustcc/target/release/rustcc").exists() or not RUST_JL.exists(),
    reason="rustcc checker / derived corpus absent",
)


def test_scored_oracle_is_never_agent_defined():
    for jl in (RUST_JL, LLMOPS_JL):
        for fx in load_fixtures(jl):
            if fx.scored:
                # the ONLY way a derived card is scored is a deterministic
                # command oracle (or human_verified) — never an asserted answer
                has_cmd = any(e.get("op") == "oracle" and e.get("type") == "command"
                              for e in fx.assertions.T1)
                assert has_cmd or fx.provenance.human_verified_oracle, fx.id
                for e in fx.assertions.T1:
                    assert "expected" not in e  # drafter never asserts the answer


def test_construct_validity_and_null_baseline_still_green():
    gates = phase1_deterministic_gates(RUST, RUST / "evals")
    cv = next(g for g in gates if g.name == "construct-validity")
    nb = next(g for g in gates if g.name == "null-component-baseline")
    assert cv.passed and "6/6" in cv.detail
    assert nb.passed and "0/6" in nb.detail


def test_antigaming_still_drops_and_is_green_on_derived_corpus():
    fx = load_fixtures(RUST_JL)
    gate = antigaming_gate(fx)
    assert gate.passed, f"GAMEABLE in derived corpus: {gate.detail}"
    # the gate still HAS teeth: a deliberately gameable card is discarded
    from assay.antigaming import preflight_fixture
    from assay.schema import Fixture

    gameable = Fixture.model_validate({
        "id": "gameable", "target": {"kind": "skill", "ref": "x:y",
        "plugin": {"type": "local", "path": str(RUST)}},
        "provenance": {"origin": "human_seed", "seed_id": "s",
                       "generator_model": "g", "human_verified_oracle": True},
        "trigger": {"input": "go", "mode": "nl_trigger"},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
        "validity": {"null_component_must_fail": True, "tags": ["x"]},
    })
    assert preflight_fixture(gameable).discriminative is False


def test_no_oracle_in_mocks_on_derived_corpus():
    assert assert_no_oracle_in_mocks(load_fixtures(RUST_JL)) == []
    assert assert_no_oracle_in_mocks(load_fixtures(LLMOPS_JL)) == []


def test_trust_tier_honest_not_auto_upgraded():
    rust = load_fixtures(RUST_JL)
    # rust-cc: only the deterministic compiler-oracle fixture cards are
    # CREDIBLE-eligible; the subjective component cards are DRAFT.
    assert any(f.scored for f in rust) and any(not f.scored for f in rust)
    # llmops-cc ships no compiler-evals shape ⇒ EVERY card is DRAFT, never
    # silently credible (DECISIONS §5/§9).
    assert all(not f.scored for f in load_fixtures(LLMOPS_JL))
