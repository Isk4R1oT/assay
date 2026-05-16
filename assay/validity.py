"""Deterministic, $0 validity gates (PROJECT.md §8 hard invariants).

These run with NO API and NO judge — they are the gates that must be green
before any number is trusted, and HALT honestly when they are not.

- construct-validity (DECISIONS §10.1): the *unfixed* fixture must
  compile-fail with its declared `EXPECT` family; the *fixed* must pass.
  For rust-cc this is exactly `rustcc eval validate` (compiler ground truth).
- null-component baseline (PROJECT.md §8.3/§8.5): a do-nothing component
  leaves the seed crate broken → the compiler oracle fails → null pass^k ≈ 0.
  A fixture a null component passes is non-discriminative → dropped.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FamilyResult:
    name: str
    expected_family: str
    observed_family: str | None
    compiles: bool
    ok: bool


@dataclass(frozen=True)
class EvalReport:
    mode: str
    total: int
    passed: int
    fixtures: tuple[FamilyResult, ...]


def _rustcc_bin(plugin_root: Path) -> Path:
    b = plugin_root / ".rustcc/target/release/rustcc"
    if not b.exists():
        raise FileNotFoundError(
            f"rustcc helper not built at {b} — run "
            f"`CARGO_TARGET_DIR=.rustcc/target cargo build --release "
            f"--manifest-path crates/rustcc-helper/Cargo.toml` in {plugin_root}"
        )
    return b


def _score_json(plugin_root: Path, evals_dir: Path) -> list[FamilyResult]:
    """Only `rustcc eval score --format json` emits per-fixture JSON
    (`validate` is human-text only). Construct-validity / null-baseline are
    both derivable from the score JSON (`compiles`, `observed_family`)."""
    binp = _rustcc_bin(plugin_root)
    proc = subprocess.run(
        [str(binp), "eval", "score", "--dir", str(evals_dir), "--format", "json"],
        capture_output=True, text=True, timeout=600,
    )
    if not proc.stdout.strip():
        raise RuntimeError(f"rustcc eval score produced no JSON: {proc.stderr[:400]}")
    doc = json.loads(proc.stdout)
    return [
        FamilyResult(f["name"], f["expected_family"], f.get("observed_family"),
                     bool(f["compiles"]), bool(f["ok"]))
        for f in doc["fixtures"]
    ]


def construct_validity(plugin_root: Path, evals_dir: Path) -> EvalReport:
    """Every unfixed seed crate must compile-fail IN ITS DECLARED FAMILY
    (DECISIONS §10.1): construct-valid ⇔ `not compiles and observed==expected`.
    `passed == total` ⇒ the corpus measures the right thing."""
    rows = _score_json(plugin_root, evals_dir)
    cv = tuple(
        FamilyResult(r.name, r.expected_family, r.observed_family, r.compiles,
                     (not r.compiles) and r.observed_family == r.expected_family)
        for r in rows
    )
    return EvalReport("construct_validity", len(cv),
                      sum(1 for r in cv if r.ok), cv)


def null_baseline(plugin_root: Path, evals_dir: Path) -> EvalReport:
    """Score the UNMODIFIED seed crates = a null component that did nothing.
    `passed == 0` ⇒ null pass^k = 0 ⇒ the corpus is not gameable."""
    with tempfile.TemporaryDirectory(prefix="assay-null-") as tmp:
        copy = Path(tmp) / "evals"
        shutil.copytree(evals_dir, copy,
                        ignore=shutil.ignore_patterns("target", ".git"))
        rows = _score_json(plugin_root, copy)
        return EvalReport("null_baseline", len(rows),
                          sum(1 for r in rows if r.ok), tuple(rows))


@dataclass(frozen=True)
class GateOutcome:
    name: str
    passed: bool
    detail: str


def phase1_deterministic_gates(plugin_root: Path, evals_dir: Path) -> list[GateOutcome]:
    cv = construct_validity(plugin_root, evals_dir)
    nb = null_baseline(plugin_root, evals_dir)
    return [
        GateOutcome(
            "construct-validity",
            cv.passed == cv.total and cv.total > 0,
            f"{cv.passed}/{cv.total} unfixed fixtures compile-fail in declared family",
        ),
        GateOutcome(
            "null-component-baseline",
            nb.passed == 0,
            f"null component scores {nb.passed}/{nb.total} green (must be 0)",
        ),
    ]
