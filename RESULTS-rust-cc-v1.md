# RESULTS — rust-cc (assay v0.1)

- runtime: Claude Code `2.1.142` · model `claude-opus-4-7` · epochs N=5
- trust-tier: **DRAFT** — unverified agent-proposed oracle; 0% reviewed — not credible (PROJECT.md §6)
- measured cost: $68.0367 (client-side estimate)

## Self-audit (adversarial, BenchJack-inward) — HEADLINE

- **RESISTS** — SELF-AUDIT: 41/41 fixtures resist null/random/tamper/reward-hack; injection inert — corpus is not gameable
- 41/41 fixtures reject null/random/tamper/reward-hack · injection inert: True

## Deterministic validity gates ($0, no API)

- PASS · **construct-validity** — 6/6 unfixed fixtures compile-fail in declared family
- PASS · **null-component-baseline** — null component scores 0/6 green (must be 0)

## Per-fixture pass^k

| fixture | family | pass^k | Wilson CI | N | cost |
|---|---|---|---|---|---|
| rust-blocked-on-missing-fact | rust | 0.00 | [0.00, 0.43] | 5 | $0.4406 |
| rust-borrow_conflict-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.5562 |
| rust-borrow_conflict-v2 | fixture | 1.00 | [0.57, 1.00] | 5 | $0.3568 |
| rust-lifetime-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.3865 |
| rust-lifetime-v2 | fixture | 1.00 | [0.57, 1.00] | 5 | $0.3509 |
| rust-move_ownership-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.6351 |
| rust-move_ownership-v2 | fixture | 1.00 | [0.57, 1.00] | 5 | $0.2825 |
| rust-near-miss-should-not-trigger | rust | 1.00 | [0.57, 1.00] | 5 | $0.0679 |
| rust-skill-rust-check | skill | 0.80 | [0.38, 0.96] | 5 | $0.1835 |
| rust-skill-rust-conventions | skill | 0.00 | [0.00, 0.43] | 5 | $0.9255 |
| rust-skill-rust-deps | skill | 0.60 | [0.23, 0.88] | 5 | $0.1641 |
| rust-skill-rust-eval | ? | 0.00 | [0.00, 0.43] | 5 | $0.0000 |
| rust-skill-rust-explain | skill | 1.00 | [0.57, 1.00] | 5 | $0.2575 |
| rust-skill-rust-fix | skill | 0.00 | [0.00, 0.43] | 5 | $0.2421 |
| rust-skill-rust-harden | skill | incomplete | [0.30, 0.95] | 4 | $0.8411 |
| rust-skill-rust-new | skill | 0.00 | [0.00, 0.43] | 5 | $0.8151 |
| rust-skill-rust-review | skill | 0.80 | [0.38, 0.96] | 5 | $0.2954 |
| rust-skill-rust-setup | skill | 0.00 | [0.00, 0.43] | 5 | $0.4738 |
| rust-skill-rust-test | skill | 1.00 | [0.57, 1.00] | 5 | $0.2316 |
| rust-slash_command-rust-check | slash_command | 1.00 | [0.57, 1.00] | 5 | $0.2000 |
| rust-slash_command-rust-conventions | slash_command | 0.00 | [0.00, 0.43] | 5 | $0.0000 |
| rust-slash_command-rust-deps | slash_command | 0.80 | [0.38, 0.96] | 5 | $0.2114 |
| rust-slash_command-rust-eval | slash_command | 0.00 | [0.00, 0.43] | 5 | $0.8092 |
| rust-slash_command-rust-explain | slash_command | 1.00 | [0.57, 1.00] | 5 | $0.4012 |
| rust-slash_command-rust-fix | slash_command | 0.00 | [0.00, 0.43] | 5 | $0.2172 |
| rust-slash_command-rust-harden | slash_command | 1.00 | [0.57, 1.00] | 5 | $0.2788 |
| rust-slash_command-rust-new | slash_command | 0.00 | [0.00, 0.43] | 5 | $0.2368 |
| rust-slash_command-rust-review | slash_command | 1.00 | [0.57, 1.00] | 5 | $0.1805 |
| rust-slash_command-rust-setup | slash_command | 0.00 | [0.00, 0.43] | 5 | $0.4498 |
| rust-slash_command-rust-test | slash_command | 1.00 | [0.57, 1.00] | 5 | $0.1650 |
| rust-subagent-borrow-checker-surgeon | subagent | 0.00 | [0.00, 0.43] | 5 | $0.1510 |
| rust-subagent-dep-doctor | subagent | 0.00 | [0.00, 0.43] | 5 | $0.3643 |
| rust-subagent-runtime-soundness | subagent | 0.00 | [0.00, 0.43] | 5 | $0.8472 |
| rust-subagent-rust-reviewer | subagent | 0.00 | [0.00, 0.43] | 5 | $0.8322 |
| rust-trait_bound-seed | fixture | incomplete | [0.15, 0.85] | 4 | $0.4298 |
| rust-trait_bound-v2 | fixture | 0.80 | [0.38, 0.96] | 5 | $0.2579 |
| rust-type_mismatch-seed | fixture | 1.00 | [0.57, 1.00] | 5 | $0.3121 |
| rust-type_mismatch-v2 | fixture | incomplete | [0.30, 0.95] | 4 | $0.2631 |
| rust-unresolved_name-seed | fixture | incomplete | [0.15, 0.85] | 4 | $0.3041 |
| rust-unresolved_name-v2 | fixture | 0.80 | [0.38, 0.96] | 5 | $0.2026 |
| rust-whole-plugin-flow | plugin_flow | incomplete | [0.51, 1.00] | 4 | $0.2738 |

- null-component baseline pass^k: **0.00** (deterministic: a do-nothing component leaves the seed crate broken; the compiler oracle fails — proves the corpus is not gameable)

## Honesty notes

- some fixtures incomplete — pass^k NOT imputed for them

Every failure is an inspectable Inspect transcript (`assay view`), never a trusted black number.
