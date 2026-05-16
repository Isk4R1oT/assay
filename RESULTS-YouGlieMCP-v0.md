# RESULTS — YouGlieMCP (assay v0.1)

- runtime: Claude Code `2.1.142` · model `claude-opus-4-7` · epochs N=1
- trust-tier: **DRAFT** — unverified agent-proposed oracle; 0% reviewed — not credible (PROJECT.md §6)
- measured cost: $0.7159 (client-side estimate)

## Deterministic validity gates ($0, no API)


## Per-fixture pass^k

| fixture | family | pass^k | Wilson CI | N | cost |
|---|---|---|---|---|---|
| yougile-skill-yougile-my-tasks | yougile | 0.00 | [0.00, 0.79] | 1 | $0.7159 |

- null-component baseline pass^k: **0.00** (deterministic: a do-nothing component leaves the seed crate broken; the compiler oracle fails — proves the corpus is not gameable)

## Honesty notes

- none

Every failure is an inspectable Inspect transcript (`assay view`), never a trusted black number.
