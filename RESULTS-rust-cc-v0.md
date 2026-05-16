# RESULTS — rust-cc (assay v0.1)

- runtime: Claude Code `2.1.142` · model `claude-opus-4-7` · epochs N=1
- trust-tier: **CREDIBLE** — deterministic oracle (e.g. compiler); construct-validity + null-baseline green; for REFERENCE still needs: no cross-family judge, screening-N 1<20
- measured cost: $0.7636 (client-side estimate)

## Deterministic validity gates ($0, no API)

- PASS · **construct-validity** — 6/6 unfixed fixtures compile-fail in declared family
- PASS · **null-component-baseline** — null component scores 0/6 green (must be 0)

## Per-fixture pass^k

| fixture | family | pass^k | Wilson CI | N | cost |
|---|---|---|---|---|---|
| rust-move_ownership-seed | fixture | 0.00 | [0.00, 0.79] | 1 | $0.7636 |

- null-component baseline pass^k: **0.00** (deterministic: a do-nothing component leaves the seed crate broken; the compiler oracle fails — proves the corpus is not gameable)

## Honesty notes

- none

Every failure is an inspectable Inspect transcript (`assay view`), never a trusted black number.
