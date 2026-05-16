"""Scorecard build + CLI-STYLE render (deterministic; rust-cc compiler, $0)."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from assay.scorecard import build_scorecard, render
from assay.style import ColorMode
from assay.trust import Tier

RUST_CC = Path("/Users/igor/Projects/rust-cc")
pytestmark = pytest.mark.skipif(
    not (RUST_CC / ".rustcc/target/release/rustcc").exists(),
    reason="rustcc helper not built",
)


def _fake_log(passes_per_fx: dict[str, list[bool]]):
    samples = []
    for fid, vec in passes_per_fx.items():
        for ep, ok in enumerate(vec):
            score = SimpleNamespace(
                value="C" if ok else "I",
                # `scored` is emitted by the real scorer
                # (inspect_scorers.assay_tiers); a compiler-oracle fixture
                # is scored=True → the deterministic/CREDIBLE scenario.
                metadata={"tags": ["rust", "borrow_conflict", "E0499",
                                    "compiler-oracle"],
                          "scored": True,
                          "cost_usd": 0.42, "cc_version": "2.1.142",
                          "model": "claude-opus-4-7"},
            )
            samples.append(SimpleNamespace(
                id=fid, epoch=ep, scores={"assay_tiers": score}))
    return SimpleNamespace(samples=samples)


def test_build_scorecard_credible_with_compiler_oracle():
    log = _fake_log({"rustcc-borrow_conflict-seed": [True, True, True, False, True]})
    sc = build_scorecard(
        log, plugin="rust-cc", plugin_root=RUST_CC,
        evals_dir=RUST_CC / "evals", n_epochs=5,
        methodology_frozen=False, cross_family_judge=False,
    )
    # deterministic oracle + gates green, no judge/freeze ⇒ CREDIBLE (not REF).
    assert sc.trust.tier is Tier.CREDIBLE
    assert sc.null_passk.pass_caret_k == 0.0
    assert any(g.name == "construct-validity" and g.passed for g in sc.gates)
    assert any(g.name == "null-component-baseline" and g.passed for g in sc.gates)
    assert abs(sc.fixtures[0].passk.pass_caret_k - 0.8) < 1e-9


def test_render_plain_is_greppable_and_emoji_free():
    log = _fake_log({"fx-a": [True] * 5})
    sc = build_scorecard(log, plugin="rust-cc", plugin_root=RUST_CC,
                         evals_dir=RUST_CC / "evals", n_epochs=5,
                         methodology_frozen=False, cross_family_judge=False)
    plain = render(sc, ColorMode.NONE)
    assert "\x1b[" not in plain  # zero ANSI on the plain/pipe path
    assert "⏺" not in plain and "╭" not in plain  # no chrome when piped
    # NO EMOJI EVER (CLI-STYLE hard rule)
    for ch in plain:
        assert ord(ch) < 0x1F000, f"emoji-range char {ch!r} in plain output"
    assert "trust CREDIBLE" in plain and "null_baseline 0.00" in plain


def test_render_ansi_has_one_accent_and_box():
    log = _fake_log({"fx-a": [True, True, False, True, True]})
    sc = build_scorecard(log, plugin="rust-cc", plugin_root=RUST_CC,
                         evals_dir=RUST_CC / "evals", n_epochs=5,
                         methodology_frozen=False, cross_family_judge=False)
    ansi = render(sc, ColorMode.ANSI)
    assert "╭" in ansi and "╯" in ansi  # rounded faint box
    assert "\x1b[38;5;173m" in ansi  # the terracotta accent (xterm 173)
    assert "🚀" not in ansi and "✅" not in ansi  # never emoji
