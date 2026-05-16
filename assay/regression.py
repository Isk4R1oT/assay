"""Regression gate = non-overlapping CIs, never a point drop (ARCHITECTURE).

A change is a real regression only if the new aggregate pass^k Clopper–Pearson
CI is DISJOINT-below the stored baseline's, AND the runtime is unchanged. A
model / Claude-Code-version bump invalidates the baseline → forced
re-baseline, flagged, never reported as a regression (RDI: a model change
silently changes scores).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from assay.stats import PassK, pass_caret_k, regression


@dataclass(frozen=True)
class Baseline:
    plugin: str
    cc_version: str
    model: str
    assay_version: str
    epoch_pass: list[bool]


def save_baseline(path: Path, *, plugin: str, cc_version: str, model: str,
                  assay_version: str, epoch_pass: list[bool]) -> None:
    path.write_text(json.dumps({
        "plugin": plugin, "cc_version": cc_version, "model": model,
        "assay_version": assay_version, "epoch_pass": epoch_pass,
    }, indent=2))


def load_baseline(path: Path) -> Baseline | None:
    if not path.exists():
        return None
    d = json.loads(path.read_text())
    return Baseline(d["plugin"], d["cc_version"], d["model"],
                    d["assay_version"], list(d["epoch_pass"]))


def compare(baseline: Baseline | None, current_epoch_pass: list[bool], *,
            cc_version: str, model: str) -> str:
    if baseline is None:
        return "no baseline — this run establishes it (not a regression)"
    same_runtime = (baseline.cc_version == cc_version and baseline.model == model)
    b: PassK = pass_caret_k([bool(x) for x in baseline.epoch_pass])
    c: PassK = pass_caret_k(current_epoch_pass)
    v = regression(b, c, same_runtime=same_runtime)
    return ("REGRESSION — " + v.reason) if v.regressed else ("ok — " + v.reason)
