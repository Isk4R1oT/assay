"""The rust-cc Inspect task (ROADMAP 1.9) — the join point.

Inspect OWNS: sample iteration, epochs (replication), scorer dispatch, the log
store and Inspect View. assay OWNS the solver (real SDK), the scorer (tiers)
and the pass^k/CI/null-baseline maths (assay.stats, in scorecard.py).

`model="mockllm/model"` satisfies Inspect's model requirement; the assay
solver drives the real Claude Code SDK directly and never calls Inspect's
model — so no Inspect model spend ever occurs (the only cost is the SUT run).
"""

from __future__ import annotations

import os
from pathlib import Path

from inspect_ai import Epochs, Task, task

from assay.dataset import load_corpus
from assay.score.inspect_scorers import assay_tiers
from assay.solver import assay_solver

_DEFAULT_CORPUS = Path("corpus/rust-cc/rust-cc.jsonl")


@task
def rust_cc(corpus: str | None = None, epochs: int = 5,
            scored_only: bool = True, release: bool = False) -> Task:
    path = Path(corpus or os.environ.get("ASSAY_CORPUS", _DEFAULT_CORPUS))
    dataset = load_corpus(path, scored_only=scored_only)
    return Task(
        dataset=dataset,
        solver=assay_solver(),
        # release ADDS the T3 judge tier (never removes epochs/corpus) —
        # fidelity-preserving by construction (PARALLEL-BRIEF §3).
        scorer=assay_tiers(release=release),
        # Inspect drives the COUNT; the assay solver guarantees independence
        # (fresh UUID session per epoch). pass^k is computed by assay.stats,
        # NOT an Inspect reducer (Inspect's pass_at_k is the optimistic
        # "≥1 of k" — the wrong direction for a reliability claim).
        epochs=Epochs(epochs, reducer="mean"),
        model="mockllm/model",
        name="assay-rust-cc",
    )
