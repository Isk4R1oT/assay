"""Step F — full $0 flow end-state: derived corpora pass the $0 gates and
the freeze is EXPLICIT (re-frozen, never silently invalidated).
"""

import json
from pathlib import Path

import pytest

from assay.antigaming import antigaming_gate
from assay.dataset import load_fixtures
from assay.freeze import verify_freeze

ROOT = Path(__file__).resolve().parents[2]
RUST_JL = ROOT / "corpus/rust-cc/rust-cc.jsonl"
LLM_JL = ROOT / "corpus/llmops-cc/llmops-cc.jsonl"
pytestmark = pytest.mark.skipif(not RUST_JL.exists(), reason="derived corpus absent")


def test_derived_corpora_pass_dollar0_antigaming():
    assert antigaming_gate(load_fixtures(RUST_JL)).passed
    assert antigaming_gate(load_fixtures(LLM_JL)).passed


def test_freeze_is_explicit_and_green():
    """The invariant is: freeze is GREEN, EXPLICIT (a bumped versioned lock,
    never the silent state) and pins every corpus. The exact version bumps
    on each explicit re-freeze (drift surfaced) — assert the property, not a
    frozen literal."""
    d = verify_freeze(ROOT)
    assert d.frozen, f"freeze drifted/unset: {d.reason}"
    lock = json.loads((ROOT / "METHODOLOGY.lock").read_text())
    ver = lock["methodology_version"]
    # version-major-agnostic: an EXPLICIT bumped lock past the pre-correction
    # baseline (0.2). The major may progress (…0.9 → 1.0) on explicit
    # re-freeze — that IS explicit, not silent (assert the property).
    assert ver.startswith("assay-methodology-")
    num = tuple(int(x) for x in ver.rsplit("-", 1)[1].split("."))
    assert num >= (0, 2), f"freeze not bumped past baseline: {ver}"
    assert "corpus/rust-cc/rust-cc.jsonl" in lock["corpora"]
    assert "corpus/llmops-cc/llmops-cc.jsonl" in lock["corpora"]


def test_cards_are_the_source_on_disk():
    assert (ROOT / "corpus/rust-cc/cards").is_dir()
    assert list((ROOT / "corpus/rust-cc/cards").glob("*.md"))
    # the JSONL is a derived artifact next to the card source
    assert RUST_JL.exists()
