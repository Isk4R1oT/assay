"""Trust-tier — f(oracle-type, verify-coverage) (DECISIONS §9/§10, PROJECT §6).

Mandatory, transparent, NEVER hidden, NEVER auto-upgraded. The cardinal
invariant: an unverified number is never presented as trustworthy.

Coverage-graded:
  DRAFT      — unverified agent-proposed oracle, no deterministic backing
  PARTIAL    — subjective oracle, only an X% stratified sample reviewed
  CREDIBLE   — human-verified OR deterministic oracle + construct-validity
               + null-baseline ≈ 0  (rust-cc=compiler ⇒ here with 0% review)
  REFERENCE  — CREDIBLE + cross-family judge + methodology/corpus FROZEN
               + reference-N  (the Phase-5 / Anthropic-path artifact)
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Tier(StrEnum):
    DRAFT = "DRAFT"
    PARTIAL = "PARTIAL"
    CREDIBLE = "CREDIBLE"
    REFERENCE = "REFERENCE"


@dataclass(frozen=True)
class TrustInputs:
    all_oracles_deterministic_or_human_verified: bool
    construct_validity_passed: bool
    null_baseline_zero: bool
    review_coverage: float  # 0.0-1.0 stratified sample
    cross_family_judge: bool  # genuine non-Claude judge present
    methodology_frozen: bool
    achieved_n: int
    reference_n: int  # threshold for a published number (DECISIONS §10.4)


@dataclass(frozen=True)
class TrustVerdict:
    tier: Tier
    reason: str
    review_pct: int


def assess(t: TrustInputs) -> TrustVerdict:
    pct = round(t.review_coverage * 100)

    # No trustworthy oracle and nothing reviewed ⇒ DRAFT (never upgraded).
    if not t.all_oracles_deterministic_or_human_verified and t.review_coverage <= 0.0:
        return TrustVerdict(Tier.DRAFT,
                            "unverified agent-proposed oracle; 0% reviewed — "
                            "not credible (PROJECT.md §6)", pct)

    # Construct-validity / null-baseline are hard gates for any credible tier.
    if not (t.construct_validity_passed and t.null_baseline_zero):
        return TrustVerdict(Tier.DRAFT,
                            "construct-validity or null-baseline gate not green "
                            "— corpus invalid, never ship (PROJECT.md §8.3)", pct)

    deterministic = t.all_oracles_deterministic_or_human_verified

    if not deterministic and 0.0 < t.review_coverage < 1.0:
        return TrustVerdict(Tier.PARTIAL,
                            f"subjective oracle, {pct}% stratified-reviewed "
                            f"(DECISIONS §10.2)", pct)

    credible = deterministic or t.review_coverage >= 1.0
    if not credible:
        return TrustVerdict(Tier.DRAFT, "oracle not trustworthy", pct)

    if (t.cross_family_judge and t.methodology_frozen
            and t.achieved_n >= t.reference_n):
        return TrustVerdict(
            Tier.REFERENCE,
            f"deterministic/verified oracle + cross-family judge + frozen "
            f"methodology + N={t.achieved_n}≥{t.reference_n} (citable)", pct)

    why = "deterministic oracle (e.g. compiler)" if deterministic else f"{pct}% reviewed"
    missing = []
    if not t.cross_family_judge:
        missing.append("no cross-family judge")
    if not t.methodology_frozen:
        missing.append("methodology not frozen")
    if t.achieved_n < t.reference_n:
        missing.append(f"screening-N {t.achieved_n}<{t.reference_n}")
    tail = f"; for REFERENCE still needs: {', '.join(missing)}" if missing else ""
    return TrustVerdict(Tier.CREDIBLE,
                        f"{why}; construct-validity + null-baseline green{tail}", pct)
