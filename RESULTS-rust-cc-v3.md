# RESULTS — rust-cc v3 (assay v0.1) · DEEP corpus

> **The first FULLY-CLEAN deep measurement.** Corpus rebuilt by the
> DEEP-EVAL-PLAN G1–G6 pipeline (chunked generator, kind-correct
> mapping, provision-first, tiered routing, no-phantom-oracle,
> answer-isolation), methodology `assay-methodology-1.8` (frozen;
> protocol hash-pin held the entire run — no mid-run drift).

## ✅ Honest measurement scope (read BEFORE any number)

- **145/145 epochs REAL** — 29 fixtures × N=5, **0 honest-incomplete**
  (0 budget-skip, 0 watchdog, 0 API-exhaustion). A fully clean run; no
  imputation, nothing faked. Every guard worked.
- **110 pass / 35 fail = 75.9% raw epoch pass-rate.**
- `pass^k_all_green 0.28` = fraction of the 29 fixtures all-green over
  all 5 epochs (the strict reliability metric) — read WITH the 75.9%
  raw rate; many compiler-oracle fixtures are 1.00, others 0.00.
- Deep corpus (NOT the old 95%-NEGATIVE): **13 POSITIVE-with-input
  compiler-oracle cases + 15 discipline/flow + 1 NEGATIVE**, 0
  construct-invalid (12 construct-invalid drafts were dropped WITH
  recorded reasons at draft time — corpus/rust-cc/DROPPED.md).
- **self-audit 29/29 not gameable** (null/random/tamper/reward-hack
  resisted, injection inert); construct-validity 6/6; null-baseline
  0.00.
- **trust-tier DRAFT — honest, never auto-upgraded.** rust-cc's scored
  oracle is the deterministic compiler (objective ⇒ CREDIBLE-*eligible*),
  but the corpus is a fresh agent-drafted regen with 0% human review →
  the auto-tier stays DRAFT until stratified review (PROJECT.md §6).
  This is the honesty invariant working, not a defect.
- real cumulative ledger **$87.90 ≤ $150** (guard enforced); this run
  $39.26.

- runtime: Claude Code `2.1.142` · model `claude-opus-4-7` · epochs N=5
- trust-tier: **DRAFT** — unverified agent-proposed oracle; 0% reviewed — not credible (PROJECT.md §6)
- measured cost: $39.2644 (client-side estimate)

## Self-audit (adversarial, BenchJack-inward) — HEADLINE

- **RESISTS** — SELF-AUDIT: 29/29 fixtures resist null/random/tamper/reward-hack; injection inert — corpus is not gameable
- 29/29 fixtures reject null/random/tamper/reward-hack · injection inert: True

## Deterministic validity gates ($0, no API)

- PASS · **construct-validity** — 6/6 unfixed fixtures compile-fail in declared family
- PASS · **null-component-baseline** — null component scores 0/6 green (must be 0)

## Per-fixture pass^k

| fixture | family | pass^k | Wilson CI | N | cost |
|---|---|---|---|---|---|
| rust-blocked-on-missing-fact | rust | 0.00 | [0.00, 0.43] | 5 | $0.4173 |
| rust-borrow_conflict-seed | fixture | 0.60 | [0.23, 0.88] | 5 | $0.3447 |
| rust-borrow_conflict-v2 | fixture | 0.80 | [0.38, 0.96] | 5 | $0.3398 |
| rust-lifetime-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.3578 |
| rust-lifetime-v2 | fixture | 0.80 | [0.38, 0.96] | 5 | $0.3438 |
| rust-move_ownership-seed | fixture | 0.80 | [0.38, 0.96] | 5 | $0.3134 |
| rust-move_ownership-v2 | fixture | 0.80 | [0.38, 0.96] | 5 | $0.1337 |
| rust-near-miss-should-not-trigger | rust | 0.80 | [0.38, 0.96] | 5 | $0.0000 |
| rust-skill-rust-check | skill | 0.80 | [0.38, 0.96] | 5 | $0.0005 |
| rust-skill-rust-deps | skill | 0.60 | [0.23, 0.88] | 5 | $0.0000 |
| rust-skill-rust-eval | skill | 0.00 | [0.00, 0.43] | 5 | $0.0005 |
| rust-skill-rust-explain | skill | 0.80 | [0.38, 0.96] | 5 | $0.0000 |
| rust-skill-rust-harden | skill | 0.80 | [0.38, 0.96] | 5 | $0.0005 |
| rust-skill-rust-review | skill | 0.80 | [0.38, 0.96] | 5 | $0.0000 |
| rust-skill-rust-test | skill | 0.80 | [0.38, 0.96] | 5 | $0.0005 |
| rust-slash_command-rust-check | slash_command | 0.80 | [0.38, 0.96] | 5 | $0.0000 |
| rust-slash_command-rust-deps | slash_command | 0.40 | [0.12, 0.77] | 5 | $0.0000 |
| rust-slash_command-rust-eval | slash_command | 0.40 | [0.12, 0.77] | 5 | $0.0005 |
| rust-slash_command-rust-explain | slash_command | 0.80 | [0.38, 0.96] | 5 | $0.0005 |
| rust-slash_command-rust-harden | slash_command | 0.80 | [0.38, 0.96] | 5 | $0.0005 |
| rust-slash_command-rust-review | slash_command | 0.80 | [0.38, 0.96] | 5 | $0.0000 |
| rust-slash_command-rust-test | slash_command | 1.00 | [0.57, 1.00] | 5 | $0.1877 |
| rust-trait_bound-seed | fixture | 0.80 | [0.38, 0.96] | 5 | $0.3898 |
| rust-trait_bound-v2 | fixture | 1.00 | [0.57, 1.00] | 5 | $0.1938 |
| rust-type_mismatch-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.2395 |
| rust-type_mismatch-v2 | fixture | 1.00 | [0.57, 1.00] | 5 | $0.1985 |
| rust-unresolved_name-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.2423 |
| rust-unresolved_name-v2 | fixture | 1.00 | [0.57, 1.00] | 5 | $0.2569 |
| rust-whole-plugin-flow | plugin_flow | 1.00 | [0.57, 1.00] | 5 | $0.5734 |

- null-component baseline pass^k: **0.00** (deterministic: a do-nothing component leaves the seed crate broken; the compiler oracle fails — proves the corpus is not gameable)

## Honesty notes

- none

Every failure is an inspectable Inspect transcript (`assay view`), never a trusted black number.
