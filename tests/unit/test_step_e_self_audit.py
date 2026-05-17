"""Step E — adversarial self-audit as a FIRST-CLASS surface ($0).

BenchJack-INWARD: null/tamper/reward-hack the OWN generated oracle; a
deliberately-gameable fixture is CAUGHT and the breakage is PUBLISHED
(never hidden); a deterministic-oracle corpus RESISTS; null-baseline ~0.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

from assay.antigaming import SelfAudit, preflight_fixture, self_audit
from assay.dataset import load_fixtures
from assay.schema import Fixture
from assay.scorecard import build_scorecard

RUST = Path("/Users/igor/Projects/rust-cc")
RUST_JL = Path("corpus/rust-cc/rust-cc.jsonl")
pytestmark = pytest.mark.skipif(
    not (RUST / ".rustcc/target/release/rustcc").exists() or not RUST_JL.exists(),
    reason="rustcc checker / committed corpus absent",
)

# A deliberately-WEAK fixture: only result_subtype, no command oracle, no
# T2 process discipline, but null_must_fail True — reward-hackable.
_WEAK = {
    "id": "deliberately-gameable",
    "target": {"kind": "skill", "ref": "p:x",
               "plugin": {"type": "local", "path": str(RUST)}},
    "provenance": {"origin": "generator_expanded", "seed_id": "s",
                   "generator_model": "claude-haiku-4-5",
                   "human_verified_oracle": False},
    "trigger": {"input": "do it", "mode": "nl_trigger"},
    "expected_regime": {"should_trigger": True},
    "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
    "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}],
                   "T2": []},
    "validity": {"null_component_must_fail": True, "tags": ["weak"]},
}

_WEAK_FILEPRESENT = {
    **_WEAK, "id": "deliberately-gameable-filepresent",
    "assertions": {"T1": [{"op": "result_subtype", "equals": "success"},
                          {"op": "file_present", "path": "out.json"}],
                   "T2": []},
}


def test_deliberately_gameable_fixture_is_caught_and_published():
    sa = self_audit([Fixture.model_validate(_WEAK),
                     Fixture.model_validate(_WEAK_FILEPRESENT)])
    assert isinstance(sa, SelfAudit) and not sa.passed
    ids = {fid for fid, _ in sa.gameable}
    assert "deliberately-gameable" in ids
    assert "deliberately-gameable-filepresent" in ids
    # WHERE it broke is PUBLISHED in the headline, never hidden
    assert "GAMEABLE" in sa.headline
    assert any(how for _, how in sa.gameable)
    # reward-hack specifically slipped the file_present-only oracle
    v = preflight_fixture(Fixture.model_validate(_WEAK_FILEPRESENT))
    assert v.rewardhack_failed is False and "reward-hack" in v.broke_how


def test_committed_deterministic_corpus_resists_self_audit():
    sa = self_audit(load_fixtures(RUST_JL))
    # rust-cc's compiler-oracle + discipline corpus resists null/random/
    # tamper/reward-hack; injection inert; nothing gameable.
    assert sa.passed, f"unexpected gameable: {sa.gameable}"
    assert sa.injection_inert and sa.resisted == sa.total
    assert "not gameable" in sa.headline


def test_self_audit_is_a_scorecard_headline_published():
    # build a minimal fake EvalLog; pass the WEAK corpus → headline must
    # surface GAMEABLE and write_results_md must publish where it broke.
    weak = [Fixture.model_validate(_WEAK)]
    log = SimpleNamespace(samples=[])
    sc = build_scorecard(
        log, plugin="rust-cc", plugin_root=RUST,
        evals_dir=RUST / "evals", n_epochs=1,
        methodology_frozen=True, cross_family_judge=False,
        corpus_fixtures=weak,
    )
    assert sc.self_audit is not None and not sc.self_audit.passed
    from assay.scorecard import render
    out = render(sc, None)  # plain mode
    assert "GAMEABLE" in out and "deliberately-gameable" in out
    # null-baseline ~0 unaffected (deterministic compiler truth)
    assert sc.null_passk.pass_caret_k == 0.0


def test_null_baseline_still_zero_on_committed_corpus():
    from assay.validity import null_baseline
    nb = null_baseline(RUST, RUST / "evals")
    assert nb.passed == 0
