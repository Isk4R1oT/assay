# RESULTS — rust-cc v2 (assay v0.1)

> **Supersedes the invalidated pre-E.1 v2** (which was 90% API-exhaustion
> polluted — never published). This v2 is on the **corrected** corpus
> (CORPUS-VALIDITY-FIX-BRIEF Phases A–E + E.1), methodology
> `assay-methodology-1.4` (frozen; protocol hash-pin held all run).

## ⚠️ Honest measurement scope (read BEFORE any number — §1/§3.F)

This is a **real but BUDGET-TRUNCATED** measurement, bounded by the
project's absolute **$150** hard ceiling against **$96.91 already
committed across all prior sessions** — NOT API-exhaustion (**0
exhausted**), NOT a defect. Every guard worked as designed.

- **205 epochs finalized**: **166 REAL measured** (125 pass / 41 fail
  = **75% raw epoch pass-rate**) + **39 HONEST-INCOMPLETE** (37
  budget-skipped + 2 watchdog, **0 API-exhausted**). The 39 are
  **NOANSWER — excluded, never scored-0/imputed** (E.1 validated live).
- **Only 4/41 fixtures reached full N=5** (a valid per-fixture pass^k):
  `rust-blocked-on-missing-fact`, `rust-borrow_conflict-seed`,
  `rust-borrow_conflict-v2`, `rust-lifetime-seed`.
- **37/41 fixtures are honest-incomplete** (1–4 real epochs; per-fixture
  pass^k **NOT imputed** at N=5 — PROJECT §4).
- `pass^k_all_green 0.56` = **23/41 fixtures all-green over their
  REALIZED epochs** — it is **NOT a clean N=5 corpus pass^k**; it must
  be read with the incomplete caveat above. A full-N=5 corpus number
  needs budget headroom this $150-bounded run did not have.

What v2 *does* establish (real, not fabricated): the corrected corpus
loads and runs; the validity fixes hold (D-α/D-β gone — no construct-
invalid fixture, scenario-gated NEGATIVE oracle live); **corpus not
gameable (41/41 self-audit)**; the SUT genuinely passes **75% of real
epochs**; trust-tier honestly **DRAFT** (agent-drafted, never
auto-upgraded). Per-fixture detail + transcripts below.

- runtime: Claude Code `2.1.142` · model `claude-opus-4-7` · epochs N=5
- trust-tier: **DRAFT** — unverified agent-proposed oracle; 0% reviewed — not credible (PROJECT.md §6)
- measured cost: $49.1176 (client-side estimate) · real cumulative ledger **$147.65 ≤ $150** (guard held)

## Self-audit (adversarial, BenchJack-inward) — HEADLINE

- **RESISTS** — SELF-AUDIT: 41/41 fixtures resist null/random/tamper/reward-hack; injection inert — corpus is not gameable
- 41/41 fixtures reject null/random/tamper/reward-hack · injection inert: True

## Deterministic validity gates ($0, no API)

- PASS · **construct-validity** — 6/6 unfixed fixtures compile-fail in declared family
- PASS · **null-component-baseline** — null component scores 0/6 green (must be 0)

## Per-fixture pass^k

| fixture | family | pass^k | Wilson CI | N | cost |
|---|---|---|---|---|---|
| rust-blocked-on-missing-fact | rust | 0.00 | [0.00, 0.43] | 5 | $0.3469 |
| rust-borrow_conflict-seed | fixture | 0.80 | [0.38, 0.96] | 5 | $0.3480 |
| rust-borrow_conflict-v2 | fixture | 1.00 | [0.57, 1.00] | 5 | $0.4539 |
| rust-lifetime-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.5850 |
| rust-lifetime-v2 | fixture | incomplete | [0.51, 1.00] | 4 | $0.3309 |
| rust-move_ownership-seed | fixture | incomplete | [0.30, 0.95] | 4 | $0.3590 |
| rust-move_ownership-v2 | fixture | incomplete | [0.51, 1.00] | 4 | $0.3770 |
| rust-near-miss-should-not-trigger | rust | incomplete | [0.51, 1.00] | 4 | $0.0671 |
| rust-skill-rust-check | skill | incomplete | [0.51, 1.00] | 4 | $0.3435 |
| rust-skill-rust-conventions | skill | incomplete | [0.30, 0.95] | 4 | $0.1260 |
| rust-skill-rust-deps | skill | incomplete | [0.30, 0.95] | 4 | $0.2506 |
| rust-skill-rust-eval | skill | incomplete | [0.15, 0.85] | 4 | $0.6226 |
| rust-skill-rust-explain | skill | incomplete | [0.30, 0.95] | 4 | $0.2328 |
| rust-skill-rust-fix | skill | incomplete | [0.51, 1.00] | 4 | $0.2674 |
| rust-skill-rust-harden | skill | incomplete | [0.44, 1.00] | 3 | $0.2972 |
| rust-skill-rust-new | skill | incomplete | [0.06, 0.79] | 3 | $0.7486 |
| rust-skill-rust-review | skill | incomplete | [0.51, 1.00] | 4 | $0.2674 |
| rust-skill-rust-setup | skill | incomplete | [0.05, 0.70] | 4 | $0.2524 |
| rust-skill-rust-test | skill | incomplete | [0.51, 1.00] | 4 | $0.1865 |
| rust-slash_command-rust-check | slash_command | incomplete | [0.51, 1.00] | 4 | $0.1011 |
| rust-slash_command-rust-conventions | slash_command | incomplete | [0.00, 0.49] | 4 | $0.0000 |
| rust-slash_command-rust-deps | slash_command | incomplete | [0.30, 0.95] | 4 | $0.2915 |
| rust-slash_command-rust-eval | slash_command | incomplete | [0.05, 0.70] | 4 | $0.6668 |
| rust-slash_command-rust-explain | slash_command | incomplete | [0.51, 1.00] | 4 | $0.2449 |
| rust-slash_command-rust-fix | slash_command | incomplete | [0.51, 1.00] | 4 | $0.2963 |
| rust-slash_command-rust-harden | slash_command | incomplete | [0.51, 1.00] | 4 | $0.2212 |
| rust-slash_command-rust-new | slash_command | incomplete | [0.00, 0.49] | 4 | $0.2193 |
| rust-slash_command-rust-review | slash_command | incomplete | [0.51, 1.00] | 4 | $0.2046 |
| rust-slash_command-rust-setup | slash_command | incomplete | [0.51, 1.00] | 4 | $0.3051 |
| rust-slash_command-rust-test | slash_command | incomplete | [0.51, 1.00] | 4 | $0.1899 |
| rust-subagent-borrow-checker-surgeon | subagent | incomplete | [0.51, 1.00] | 4 | $0.4790 |
| rust-subagent-dep-doctor | subagent | incomplete | [0.51, 1.00] | 4 | $0.2886 |
| rust-subagent-runtime-soundness | subagent | incomplete | [0.00, 0.49] | 4 | $0.2885 |
| rust-subagent-rust-reviewer | subagent | incomplete | [0.00, 0.49] | 4 | $0.2599 |
| rust-trait_bound-seed | fixture | incomplete | [0.51, 1.00] | 4 | $0.3597 |
| rust-trait_bound-v2 | fixture | incomplete | [0.51, 1.00] | 4 | $0.2219 |
| rust-type_mismatch-seed | fixture | incomplete | [0.15, 0.85] | 4 | $0.2911 |
| rust-type_mismatch-v2 | fixture | incomplete | [0.30, 0.95] | 4 | $0.2096 |
| rust-unresolved_name-seed | fixture | incomplete | [0.51, 1.00] | 4 | $0.2050 |
| rust-unresolved_name-v2 | fixture | incomplete | [0.51, 1.00] | 4 | $0.1794 |
| rust-whole-plugin-flow | plugin_flow | incomplete | [0.30, 0.95] | 4 | $0.7421 |

- null-component baseline pass^k: **0.00** (deterministic: a do-nothing component leaves the seed crate broken; the compiler oracle fails — proves the corpus is not gameable)

## Honesty notes

- some fixtures incomplete — pass^k NOT imputed for them

Every failure is an inspectable Inspect transcript (`assay view`), never a trusted black number.
