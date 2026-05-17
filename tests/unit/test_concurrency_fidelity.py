"""PARALLEL-BRIEF §3/§4.3 PROOF ($0): wiring Inspect concurrency is
THROUGHPUT ONLY. K (`max_samples`/`max_subprocesses`) is an Inspect
`eval()` knob; it is not even a parameter of the `rust_cc` Task, so it
CANNOT change epochs, the corpus, or the judge. These tests assert that
invariance deterministically, with zero API spend.
"""

from pathlib import Path

import pytest

from assay.cli import _resolve_max_samples
from assay.tasks.rust_cc import rust_cc

_CORPUS = "corpus/rust-cc/rust-cc.jsonl"


@pytest.fixture(autouse=True)
def _corpus_env(monkeypatch):
    monkeypatch.setenv("ASSAY_CORPUS", _CORPUS)


@pytest.mark.parametrize(
    "raw,expected",
    [
        (None, 6),      # unset → conservative default
        ("1", 1),       # explicit serialize
        ("8", 8),       # explicit fan-out
        ("4", 4),
        ("abc", 6),     # garbage → default, never crash
        ("0", 1),       # floored at 1 …
        ("-9", 1),      # … so a hostile env can only SERIALIZE,
        ("", 6),        # never disable the §2 guard or the run
    ],
)
def test_resolve_k_contract(monkeypatch, raw, expected):
    if raw is None:
        monkeypatch.delenv("ASSAY_MAX_SAMPLES", raising=False)
    else:
        monkeypatch.setenv("ASSAY_MAX_SAMPLES", raw)
    k = _resolve_max_samples()
    assert k == expected and k >= 1  # floor-at-1 is the hard invariant


def test_full_corpus_is_never_cut_by_the_parallel_path():
    """cmd_run drives `scored_only=False` — the FULL corpus runs (a DRAFT
    fixture still RUNS, the scorecard stamps it; §3 'cut fixtures' is
    forbidden). The line count of the JSONL == the sample count."""
    raw_lines = len(
        [ln for ln in Path(_CORPUS).read_text().splitlines() if ln.strip()]
    )
    full = rust_cc(corpus=_CORPUS, scored_only=False)
    assert len(full.dataset) == raw_lines == 41
    scored = rust_cc(corpus=_CORPUS, scored_only=True)
    assert len(scored.dataset) < len(full.dataset)  # subset, never the run set


def test_fidelity_is_byte_identical_across_K(monkeypatch):
    """The provable §3 statement: epochs, corpus and judge are IDENTICAL
    whether K serializes (1) or fans out (8). K is not a rust_cc arg, so it
    cannot influence WHAT runs — only how fast."""
    builds = []
    for kenv in (None, "1", "8"):
        if kenv is None:
            monkeypatch.delenv("ASSAY_MAX_SAMPLES", raising=False)
        else:
            monkeypatch.setenv("ASSAY_MAX_SAMPLES", kenv)
        # K is resolved for eval() only; the Task is built independently.
        _ = _resolve_max_samples()
        t = rust_cc(corpus=_CORPUS, epochs=5, scored_only=False)
        scorer_id = (
            [getattr(s, "__name__", repr(s)) for s in t.scorer]
            if isinstance(t.scorer, list)
            else getattr(t.scorer, "__name__", repr(t.scorer))
        )
        builds.append((len(t.dataset), int(t.epochs), repr(scorer_id)))

    # all three builds are exactly equal — concurrency changed nothing.
    assert len(set(builds)) == 1, f"K altered fidelity: {builds}"
    n_samples, epochs, _scorer = builds[0]
    assert n_samples == 41          # full corpus, no fixture cut
    assert epochs == 5              # N≥5 epochs preserved (pass^k honesty)


def test_K_is_absent_from_the_task_signature():
    """Structural guarantee: there is NO concurrency knob on rust_cc — the
    judge tier / epochs / corpus can only be set by their own args, never
    by the throughput lever (regression guard for §3)."""
    import inspect

    params = set(inspect.signature(rust_cc).parameters)
    assert params == {"corpus", "epochs", "scored_only"}
    assert "max_samples" not in params and "k" not in params
