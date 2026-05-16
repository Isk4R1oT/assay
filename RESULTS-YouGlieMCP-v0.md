# RESULTS — YouGlieMCP (assay v0.1)

- runtime: Claude Code `n/a` · model `n/a` · epochs N=1
- trust-tier: **DRAFT** — unverified agent-proposed oracle; 0% reviewed — not credible (PROJECT.md §6)
- measured cost: $0.0000 (client-side estimate)

## Deterministic validity gates ($0, no API)


## Per-fixture pass^k

| fixture | family | pass^k | Wilson CI | N | cost |
|---|---|---|---|---|---|
| yougile-skill-yougile-my-tasks | ? | 0.00 | [0.00, 0.79] | 1 | $0.0000 |

- null-component baseline pass^k: **0.00** (deterministic: a do-nothing component leaves the seed crate broken; the compiler oracle fails — proves the corpus is not gameable)

## Honesty notes

- runtime (cc_version/model) not captured — no live trace yet

Every failure is an inspectable Inspect transcript (`assay view`), never a trusted black number.
