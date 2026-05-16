"""Construct-validity gate teeth + null-baseline + trust-tier (deterministic).

These touch the rust-cc compiler ($0, no API) — the Phase-1 hard invariants.
"""

import json
import subprocess
import tempfile
from pathlib import Path

import pytest

from assay.trust import Tier, TrustInputs, assess
from assay.validity import construct_validity, null_baseline

RUST_CC = Path("/Users/igor/Projects/rust-cc")
EVALS = RUST_CC / "evals"
_BIN = RUST_CC / ".rustcc/target/release/rustcc"
_have_rustcc = _BIN.exists()
pytestmark = pytest.mark.skipif(not _have_rustcc, reason="rustcc helper not built")


def test_construct_validity_all_seeds_pass():
    rep = construct_validity(RUST_CC, EVALS)
    assert rep.total >= 6 and rep.passed == rep.total, (
        f"construct-validity FAILED: {rep.passed}/{rep.total} — "
        f"{[r.name for r in rep.fixtures if not r.ok]}"
    )


def test_null_baseline_is_zero():
    rep = null_baseline(RUST_CC, EVALS)
    assert rep.passed == 0, f"null component scored {rep.passed}/{rep.total} — corpus gameable"


def test_gate_has_teeth_drops_compiling_and_wrong_family():
    """A crate that COMPILES (not broken) and one broken in the WRONG family
    must both be dropped — the gate is not a rubber stamp."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "evals"
        cargo = ('[package]\nname="fx_x"\nversion="0.0.0"\nedition="2021"\n'
                 'publish=false\n\n[[bin]]\nname="fx"\npath="src/main.rs"\n')
        # (a) compiles fine but EXPECT says it should be broken
        good = root / "compiles_clean"
        (good / "src").mkdir(parents=True)
        (good / "Cargo.toml").write_text(cargo)
        (good / "src/main.rs").write_text("fn main() { println!(\"ok\"); }\n")
        (good / "EXPECT").write_text("borrow-conflict\n")
        # (b) broken, but in type-mismatch while EXPECT claims borrow-conflict
        wrong = root / "wrong_family"
        (wrong / "src").mkdir(parents=True)
        (wrong / "Cargo.toml").write_text(cargo)
        (wrong / "src/main.rs").write_text("fn main() { let _x: u32 = \"5\"; }\n")
        (wrong / "EXPECT").write_text("borrow-conflict\n")
        proc = subprocess.run(
            [str(_BIN), "eval", "score", "--dir", str(root), "--format", "json"],
            capture_output=True, text=True, timeout=300,
        )
        rows = {f["name"]: f for f in json.loads(proc.stdout)["fixtures"]}
        # construct-valid ⇔ not compiles AND observed == expected
        def cv(n):
            r = rows[n]
            return (not r["compiles"]) and r.get("observed_family") == r["expected_family"]
        assert cv("compiles_clean") is False  # it compiles → dropped
        assert cv("wrong_family") is False     # wrong family → dropped


def test_trust_tier_rules():
    # rust-cc: deterministic oracle + gates green, no judge, screening N ⇒ CREDIBLE
    v = assess(TrustInputs(True, True, True, 0.0, False, False, 5, 20))
    assert v.tier is Tier.CREDIBLE and "REFERENCE still needs" in v.reason

    # unverified agent oracle, nothing reviewed ⇒ DRAFT, never upgraded
    assert assess(TrustInputs(False, True, True, 0.0, False, False, 5, 20)).tier is Tier.DRAFT

    # gates not green ⇒ DRAFT regardless of oracle (corpus invalid)
    assert assess(TrustInputs(True, False, True, 1.0, True, True, 30, 20)).tier is Tier.DRAFT

    # full reference path
    assert assess(TrustInputs(True, True, True, 1.0, True, True, 25, 20)).tier is Tier.REFERENCE

    # subjective oracle, 30% stratified ⇒ PARTIAL
    assert assess(TrustInputs(False, True, True, 0.30, False, False, 10, 20)).tier is Tier.PARTIAL
