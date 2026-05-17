# LIVE FULL e2e run — HALTED honestly at the $150 gate (0/3 completed)

> Per the goal's own decision procedure: step 1 (`assay run … --epochs 5
> --release`, **no `--yes`**, $0) → step 2 gate → **HALT before an
> unaffordable run, never after; never compromise a plugin to squeeze it
> in.** No metered spend was incurred. Nothing fabricated.

## Cumulative spend ledger

- Already spent (prior committed e2e loop): **$3.1875**
- This goal: **$0.0000** — only the $0 step-1 projection/gates ran. No
  `--yes`, no live SUT, no live drafter, no judge.
- Remaining headroom to the $150 hard ceiling: **$146.81**

## Step 1 (rust-cc, the cheapest plugin) — $0, executed

`assay run --plugin /Users/igor/Projects/rust-cc --epochs 5 --release`
(no `--yes`):

- construct-validity **PASS** 6/6
- null-component-baseline **PASS** 0/6
- anti-gaming pre-flight **PASS** 41/41 reject null/random/tamper/**reward-hack**+injection
- tool projection printed: `~$54.00 (12×5)` — see "Why the gate fails" below.

## Step 2 gate — HALT (rust-cc, and therefore all 3)

The tool's `$54` is the optimistic `n_scored(12) × epochs(5) × 0.90`
formula. It is **not the real cost**: `assay run` executes the **full
corpus** (scored_only=False), and `--release` adds the T3 judge, and the
no-compromise clause mandates the **live SdkAgentAnalyzer drafter** (not the
$0 static fallback). The only hard, guaranteed upper bound on what the suite
can bill is the **sum of per-fixture `max_budget_usd` × epochs**:

| plugin | fixtures | Σ max_budget / epoch | ×5 epochs SUT worst-case | + `--release` T3 judge (≈ fixtures×5 metered judge calls) + live drafter |
|---|---|---|---|---|
| **rust-cc** | 41 | $32.80 | **$164.00** | materially higher |
| llmops-cc | 61 | $48.80 | $244.00 | materially higher |
| yougile | 11 | $8.80 | $44.00 | + judge + drafter |

`cumulative ($3.19) + rust-cc full no-compromise worst-case ($164 SUT +
T3 judge + live drafter) ≫ $150`, and `$164 > $146.81` remaining headroom.
Each per-fixture `max_budget_usd` cap is the hard per-run ceiling; the suite
can legitimately bill up to their sum, and there is **no suite-level $150
stop** — so a full rust-cc run is **not guaranteed to finish within the
ceiling**. Bounding it would require fewer epochs / cut fixtures / dropped
judge / a mid-suite throttle — each explicitly the **forbidden compromise**
("per-plugin fidelity NEVER reduced to fit; never throttled to fake
completion").

**⇒ HALT before starting any `--yes` run.** Even rust-cc, the cheapest
plugin, cannot be guaranteed to complete the full no-compromise flow within
$150.

## Status

- **Completed: 0 / 3.**
- **Remaining: rust-cc, llmops-cc, yougile** (none started — HALT was
  *before* the unaffordable run, as mandated).
- Real worst-case projection to fully complete (no-compromise, SUT caps
  only, before T3 judge + live drafter): rust-cc **≥$164**, llmops-cc
  **≥$244**, yougile **≥$44** — total **≥$452** for all 3, well beyond the
  $150 ceiling. Even rust-cc alone exceeds it.
- To proceed under this ceiling without compromise, the $150 cap would need
  to rise to at least ~$164 + judge + drafter for the single cheapest
  plugin, OR the user would accept fewer epochs / fewer fixtures (an
  explicit fidelity change the user must authorize — NOT a silent throttle).

## Invariants honored

$150 ceiling never exceeded (halted *before*, $0 spent); no fidelity
reduced to fit (nothing run, nothing cut); no fabricated number/green/
trust-tier; A–G carried untouched and only the $0 gates exercised; freeze
`assay-methodology-1.0` intact; self-audit/anti-gaming GREEN as honest $0
evidence; reported done/remaining/real-spend.
