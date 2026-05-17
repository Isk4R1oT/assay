# assay — PARALLEL-BRIEF (binding execution contract)

> BINDING for this work item. Adds the build sequence; does NOT restate
> the spec. On conflict, `docs/PROJECT.md` + `docs/ARCHITECTURE.md` are
> canonical. Goal: make the live runner PARALLEL **without** losing the
> provable $150 hard ceiling or any fidelity, switch the drafter to
> sonnet, then run rust-cc full & live. Build on HEAD `9a1a074`
> (Phases 1-5 + pivot A-G + the serial budget guard are DONE+CORRECT —
> extend, do NOT rebuild). First: discard any partial/failed
> sonnet-draft artifacts, confirm a CLEAN tree at `9a1a074`.

## 0. Source of truth (binding; obey, never contradict)

- `/Users/igor/Projects/assay/CLAUDE.md`
- `docs/PROJECT.md` (CANONICAL), `docs/ARCHITECTURE.md` (cost-
  instrumentation / `BudgetExhausted`), `docs/DECISIONS.md`
  (anti-relitigation), `docs/CLI-STYLE.md`.
- Existing: `assay/budget.py` (serial guard, commit `9a1a074`),
  self-audit, freeze `assay-methodology-1.1`. Extend, never regress.
- Anti-relitigate DECISIONS: evalint KILLED; trust-tier never
  auto-upgraded; generator≠judge≠SUT; build-now.

## 1. Research binding (do FIRST)

Before wiring concurrency, consult context7 `/websites/inspect_aisi_uk`
— `parallelism.html` + the `eval` reference. Use Inspect's REAL
primitives, never a hand-rolled scheduler:

- `max_samples` — concurrent samples per task (default
  `max_connections + 1`; default `max_connections = 10`). This is the
  parallelism lever.
- `max_connections` — concurrent model API connections.
- `max_subprocesses` — concurrent subprocesses (the SUT spawns real
  Claude Code subprocess sessions — size this for the SUT fan-out).
- `max_sandboxes` — if/when sandboxes are used.
- `max_tasks` / `eval_set` — multi-task concurrency (later; out of scope
  for this run, which is one plugin at a time, cheapest-first).

## 2. THE cardinal invariant that MUST survive parallelism

The $150 hard ceiling. The current `assay/budget.py` guard is a SERIAL
pre-check (`cumulative + next_cap <= ceiling`) and is provable ONLY
because `max_samples = 1`. With K concurrent samples, K runs each pass
the pre-check simultaneously and collectively breach $150 before the
ledger updates. **This is the entire reason it was sequential.**

Replace it with an **ATOMIC RESERVE guard**:

1. Before a sample starts, atomically RESERVE its `max_budget_usd`.
2. Admit the sample ONLY if
   `committed_spent + Σ(reserved_in_flight) + this_cap <= $150`.
3. On completion, reconcile `reserved → actual` and release the
   reservation (actual ≤ cap, since `max_budget_usd` is the SDK's hard
   per-run cap).
4. A sample that cannot reserve is **SKIPPED → incomplete** — never
   run, never imputed, never faked.

Provable property (must be asserted by a $0 test): at every instant,
`committed + Σ(reserved_in_flight) ≤ $150`, therefore even ALL in-flight
samples billing their full cap cannot exceed the ceiling. The reserve/
release path must be async/thread-safe with a single shared ledger
(extend `.e2e/SPEND.tsv` discipline; one source of truth).

## 3. NO fidelity loss (the forbidden compromise — unchanged rule)

Parallelism is **throughput only**. NEVER, to go faster or fit the cap:
fewer epochs · cut fixtures · drop the `--release` T3 judge · throttle
per-fixture budget · use the StaticAnalyzer instead of the live drafter.
Full corpus × N≥5 × `--release` stays exactly. Concurrency `K` is
configurable with a conservative default (~4–8), bounded by the reserve
guard AND model rate limits. The cap limits only how many plugins fully
complete, never how well each runs.

## 4. EXECUTE (sequential; each EXIT green before the next)

1. **Clean tree.** Discard failed/partial sonnet-draft artifacts;
   `git status` clean at HEAD `9a1a074`. EXIT: confirmed clean.
2. **Concurrency-safe reserve guard** in `assay/budget.py`: atomic
   reserve/release, async/thread-safe, single shared ledger; replace
   the serial `affordable()` usage on every metered path (solver SUT +
   counterfactual re-run + the live drafter). EXIT: a $0 deterministic
   test PROVES `committed + reserved + next` can never exceed the
   ceiling under simulated concurrency; an unaffordable sample becomes
   incomplete (never run); commit.
3. **Wire Inspect concurrency** per the context7 docs: `max_samples=K`
   (configurable, conservative default), `max_subprocesses` sized for
   the SUT subprocess fan-out, `--release` judge kept. EXIT: ≥99 $0
   tests green, ruff clean, fidelity provably unchanged (epochs /
   fixtures / judge identical), freeze intact; commit.
4. **Sonnet re-draft.**
   `assay init --plugin /Users/igor/Projects/rust-cc --draft-live
   --generator-model claude-sonnet-4-6` (metered, small; the prior
   manual attempt died on SIGTERM — run it clean). EXIT:
   `corpus/rust-cc/rust-cc.jsonl` `provenance.generator_model ==
   claude-sonnet-4-6` (NOT `claude-haiku-4-5`, NOT static) — verified;
   explicit re-freeze (corpus regen, drift SURFACED, protocol
   unchanged); commit.
5. **Full LIVE rust-cc run on the SONNET corpus**: full corpus × N≥5 ×
   `--release`, PARALLEL (`K`), reserve-guarded ≤ $150. First run
   `--release` WITHOUT `--yes` → prints the projection; proceed only if
   affordable; then `--yes`. EXIT: real scorecard + per-failure
   transcript + self-audit headline + portable artifact +
   `RESULTS-rust-cc-v1.md`; trust-tier HONEST (rust-cc may earn
   CREDIBLE via the compiler oracle); spend appended; commit. Then gate
   llmops-cc → yougile cheapest-first under the same reserve guard;
   HALT-and-report any that cannot fit.

## 5. HARD INVARIANTS — HALT & report (no proceed/fabricate/weaken/auto-upgrade) if ANY fails

- $150 NEVER exceeded — via the §2 atomic RESERVE guard, proven by a
  $0 concurrency test (`committed + reserved + next ≤ ceiling` at ALL
  times).
- Parallelism NEVER reduces fidelity (§3): no fewer epochs / cut
  fixtures / dropped judge / throttle / static-instead-of-live-drafter.
- Inspect's real concurrency primitives (context7-verified), never a
  hand-rolled scheduler.
- The SONNET drafter actually used (provenance == `claude-sonnet-4-6`,
  not haiku/static), proven; SUT stays `claude-opus-4-7`.
- rust-cc loop verified by artifact (RUSTCC-USAGE / digest evidence),
  per the existing project discipline.
- scored oracle NEVER agent-defined-as-CREDIBLE; trust-tier honest,
  never auto-upgraded (DRAFT for llmops/yougile is correct, not a bug).
- generator ≠ judge ≠ SUT + judge context-isolated — do NOT regress
  A-C.
- self-audit runs and is PUBLISHED even when it finds gameable
  fixtures.
- freeze re-bumped on any corpus/protocol change, drift SURFACED, never
  silently invalidated.
- do NOT rebuild A-G or the guard — extend.
- a sample that cannot reserve is incomplete, never run/imputed; never
  fabricate a green / number / trust-tier; one atomic commit per step;
  every HALT reports done / remaining / real cumulative spend.

> The plan = §0 docs + this brief. Execute §4 1→5 with the §2 reserve
> guard and §3 fidelity rule intact; make it parallel WITHOUT losing
> the provable $150 ceiling or any fidelity; halt honestly the moment
> the ceiling or an invariant would break.
