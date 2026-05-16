"""pass^k + binary-proportion CIs (ARCHITECTURE.md: Statistics).

Sampling is unpinnable (temperature/seed not exposed — PROJECT.md §4); single
runs are noise, stability is the metric. These are pure functions over the
per-epoch pass/fail vector; Inspect owns epoch *iteration*, assay owns the
*reliability* maths (Inspect's `pass_at_k` is the optimistic "≥1 of k" — the
wrong direction for a reliability claim).
"""

from __future__ import annotations

from dataclasses import dataclass

from scipy.stats import beta


@dataclass(frozen=True)
class CI:
    lo: float
    hi: float

    @property
    def halfwidth(self) -> float:
        return (self.hi - self.lo) / 2.0

    def disjoint_from(self, other: CI) -> bool:
        return self.hi < other.lo or other.hi < self.lo


def wilson(c: int, n: int, alpha: float = 0.05) -> CI:
    """Wilson score interval — well-behaved at small N and at c∈{0,N}."""
    if n <= 0:
        return CI(0.0, 1.0)
    # z for two-sided alpha via the normal quantile (beta.ppf at 0.5 dof trick
    # avoids importing norm separately): use scipy norm-equivalent.
    from scipy.stats import norm

    z = float(norm.ppf(1.0 - alpha / 2.0))
    p = c / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    margin = (z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)) / denom
    return CI(max(0.0, centre - margin), min(1.0, centre + margin))


def clopper_pearson(c: int, n: int, alpha: float = 0.05) -> CI:
    """Exact (conservative) interval — the guaranteed-coverage interval for
    the published reference number (ARCHITECTURE.md)."""
    if n <= 0:
        return CI(0.0, 1.0)
    lo = 0.0 if c == 0 else float(beta.ppf(alpha / 2, c, n - c + 1))
    hi = 1.0 if c == n else float(beta.ppf(1 - alpha / 2, c + 1, n - c))
    return CI(lo, hi)


@dataclass(frozen=True)
class PassK:
    n: int
    passed: int
    pass_caret_k: float  # P(all k succeed) ≈ c/N (τ-bench reliability)
    pass_at_1: float  # capability sidecar
    wilson: CI
    clopper_pearson: CI
    underpowered: bool  # Wilson halfwidth > fixture's max_ci_halfwidth


def pass_caret_k(
    epoch_pass: list[bool], *, max_ci_halfwidth: float = 1.0, alpha: float = 0.05
) -> PassK:
    n = len(epoch_pass)
    c = sum(1 for p in epoch_pass if p)
    rate = (c / n) if n else 0.0
    w = wilson(c, n, alpha)
    return PassK(
        n=n,
        passed=c,
        pass_caret_k=rate,
        pass_at_1=rate,
        wilson=w,
        clopper_pearson=clopper_pearson(c, n, alpha),
        underpowered=(n < 5) or (w.halfwidth > max_ci_halfwidth),
    )


@dataclass(frozen=True)
class Discrimination:
    real: PassK
    null: PassK
    discriminative: bool  # null CI disjoint-below real CI AND real materially > null
    reason: str


def discriminates(real: PassK, null: PassK) -> Discrimination:
    """A fixture whose null-component pass^k CI overlaps the real one measures
    nothing (PROJECT.md §8.5) → excluded from the headline."""
    disjoint = real.wilson.disjoint_from(null.wilson)
    null_low = null.pass_caret_k <= 0.10
    real_high = real.pass_caret_k - null.pass_caret_k >= 0.30
    ok = disjoint and null_low and real_high
    if ok:
        reason = "null CI disjoint-below real; gap ≥ .30"
    elif not null_low:
        reason = f"null pass^k {null.pass_caret_k:.2f} > .10 — fixture is gameable"
    elif not disjoint:
        reason = "null/real CIs overlap — non-discriminative"
    else:
        reason = f"real-null gap {real.pass_caret_k - null.pass_caret_k:.2f} < .30"
    return Discrimination(real=real, null=null, discriminative=ok, reason=reason)


@dataclass(frozen=True)
class RegressionVerdict:
    regressed: bool
    reason: str


def regression(baseline: PassK, current: PassK, *, same_runtime: bool) -> RegressionVerdict:
    """Regression = non-overlapping CIs, not a point drop. A model/CC-version
    bump invalidates the baseline → forced re-baseline, never a regression
    (RDI: a model change silently changes scores)."""
    if not same_runtime:
        return RegressionVerdict(False, "runtime changed — baseline invalid, re-baseline (not a regression)")
    if not baseline.clopper_pearson.disjoint_from(current.clopper_pearson):
        return RegressionVerdict(False, "CIs overlap — within noise")
    if current.pass_caret_k < baseline.pass_caret_k:
        return RegressionVerdict(True, "current pass^k CI disjoint-below baseline")
    return RegressionVerdict(False, "disjoint but improved")
