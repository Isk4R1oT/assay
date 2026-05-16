# assay — execution roadmap

> The step-by-step build plan. Phase 0 ✅ PASSED (`00-rdi-absorption-gate.md`). This doc = the ordered Phase-1 task list (what you do · deliverable · done-when), then a one-line gate overview of Phases 2–5, then the **user UX** (what shipping this feels like). Strategy/why → `PROJECT.md`/`DECISIONS.md`; engineering → `ARCHITECTURE.md`.

## Phase 1 — Skeleton + skill-adapter + T1/T2, dogfood `rust-cc` (the only thing you build first)

Goal: **first real, $0, trustworthy numbers on a real plugin** (`rust-cc`; oracle = the compiler).

**Parallel vs sequential (the dependency map — not strictly linear):**
```
1.0 scaffold ─┬─────────────────────────────────────────────┐  (blocks everything)
              │                                             │
   SPINE (sequential):  1.0 → 1.4 solver → 1.5 skill-adapter → 1.9 wire → 1.10 gate
              │
   PARALLEL tracks after 1.0 (run alongside the spine):
     • 1.1 smoke tests (Phase-0 carry)        — independent
     • 1.2 schema+loader → 1.3 auto-draft corpus — independent of the solver
     • 1.8 stats (pass^k/CI)  — pure functions, build anytime, integrate late
   PARALLEL after 1.4 (need a recorded run, but independent of each other):
     • 1.6 trace recorder + T2 DSL
     • 1.7 T1 compiler-oracle scorer
   1.9 = the join (needs 1.2,1.4,1.5,1.6,1.7,1.8) → 1.10 honesty gate
```
Strictly sequential: **1.0 → 1.4 → 1.5 → 1.9 → 1.10**. Everything else (1.1; the 1.2→1.3 corpus track; 1.8 stats; and 1.6/1.7 after 1.4) parallelizes. Solo: do the spine first to get one end-to-end run, then backfill the parallel tracks.

| # | Do | Deliverable | Done when |
|---|---|---|---|
| **1.0** | Scaffold the repo: Python 3.12 package via `uv`, pin `claude-agent-sdk` + `inspect-ai` + `scipy`, ruff/CI stub | `pyproject.toml`, `uv.lock`, `assay/__init__.py`, `.github/ci.yml` | `uv run python -c "import claude_agent_sdk, inspect_ai, scipy"` + `inspect --version` green |
| **1.1** | Turn the 3 Phase-0 probes into **permanent smoke tests** (SDK-churn tripwire): foreign-cwd plugin load (absolute-path rule), tool-output injection works, record `claude_code_version`+`model` from `system/init` | `tests/smoke/test_cc_contract.py` | 3 smoke tests pass against real Claude Code |
| **1.2** | Implement the JSONL fixture schema (PROJECT §6) as a pydantic model + loader → Inspect `Sample` | `assay/schema.py`, `assay/dataset.py` | a golden fixture round-trips; invalid rejected with a clear error; `human_verified_oracle:false` excluded from the scored set |
| **1.3** | **Auto-draft the corpus + a trust-tier gate (NOT hand-authoring).** Generator drafts ~40 fixtures across the 6 families (`borrow_conflict` E0499, `lifetime` E0106, `trait_bound` E0277, `move_ownership` E0382, `type_mismatch` E0308, `unresolved_name` E0432) + `blocked_on_missing_fact` + `must_not` negative-oracle, all `null_component_must_fail:true`, rendered as a human-readable `DRAFT.md` (prose cards, never raw JSONL). User edits prose **optionally** (`approve/edit/skip`). Trust-tier is **coverage-graded** & transparent: `DRAFT` / `PARTIAL (X% stratified-reviewed)` / `CREDIBLE` / `REFERENCE`; review = a **stratified sample**, never exhaustive. **deterministic oracle (rust-cc=compiler) ⇒ `CREDIBLE` with 0% human review** — but ONLY with the free construct-validity check too: the *unfixed* fixture must compile-fail with the declared `EXPECT` family, the *fixed* must pass (scoring-validity ≠ construct-validity). Subjective oracle ⇒ `DRAFT` until stratified-reviewed. Never hidden, never auto-upgraded. | `corpus/rust-cc/DRAFT.md` (cards) + generated `*.jsonl` + `assay review` | null-gate fixtures defined; trust-tier stamped & shown; for rust-cc = `CREDIBLE` (compiler oracle) with no manual step |
| **1.4** | `assay_solver`: SDK `query()` driver — loads SUT via `SdkPluginConfig` (absolute path, Phase-0 rule), fresh session per epoch, records full trace + `ResultMessage` (cost/usage/model/version) | `assay/solver.py` | runs rust-cc on one golden fixture end-to-end vs real Claude Code → structured trace JSON + measured `total_cost_usd` |
| **1.5** | Component Adapter interface + `skill` impl (two-stage: ① triggered from the natural phrase via `assert_loaded` vs `system/init.skills` ② behavior) | `assay/adapters/base.py`, `assay/adapters/skill.py` | two-stage result (trigger pass/fail + behavior trace) on a rust-cc skill fixture |
| **1.6** | `TraceRecorder` + the **T2 assertion DSL** (`tool_called/not_called`, `tool_call_order`, `fact_before_X`, `dash_form_tool_name`, `decision_logged`, `blocked_on_missing_fact`, `max_turns`, `regex_in_output`) | `assay/trace.py`, `assay/score/t2.py` | T2 evaluates on a recorded trace; `blocked_on_missing_fact` fixture scores correctly |
| **1.7** | **T1 deterministic scorer** = the compiler oracle: after the component acts on a copy of the seeded-broken crate, run `rustcc eval validate/score` (or raw `cargo build`/`nextest`), read before→after-green delta vs `EXPECT` | `assay/score/t1.py` | T1 = compiler truth on all 6 families; $0; no judge |
| **1.8** | `assay.stats`: Inspect `Epochs` for N≥5 → **pass^k** + Wilson/Clopper–Pearson CI per tier; **null-component baseline** run | `assay/stats.py` | pass^k@5 + CI emitted; null-baseline computed |
| **1.9** | Wire dataset+solver+adapter+T1+T2+stats into one Inspect `Task`; render the **scorecard** (Inspect View) + every-failure transcript | `assay/tasks/rust_cc.py` | `inspect eval assay/tasks/rust_cc.py` produces the scorecard + transcripts |
| **1.10** | **Phase-1 gate / honesty check**: numbers reproducible across runs (SDK pinned, CC version+model recorded), null-baseline ≈0 (else corpus invalid — fix, don't ship), every fixture human-verified, cost measured | `RESULTS-rust-cc-v0.md` (the first reference scorecard) | gate: null-baseline ≈0 + reproducible. **This is the Phase-5 reference-result seed.** |

**Phase-1 exit = step 1.10 green:** a reproducible, gaming-checked, $0 scorecard for `rust-cc` — the first credible number.

## Phases 2–5 — gate overview (one line + exit each)

- **Phase 2 — Mock layer.** `MockLayer.compile()` → `can_use_tool` deny+inject + `create_sdk_mcp_server` stub + cassette record/replay + drift-verify + "no mock contains the oracle" static gate. *Exit: `llmops-cc` runs fully offline, $0.* (Carries the Phase-0 strict-MCP documented fallback.)
- **Phase 3 — Remaining adapters.** `subagent` (isolated + introspection), `slash_command` (`/name`), `plugin_flow` (multi-step one session = whole-plugin eval). *Exit: one harness, 4 component kinds, proven on a 2nd unrelated plugin.*
- **Phase 4 — T3 judge + anti-gaming gate.** Cross-family typed judge (`judge ≠ component ≠ generator`) + null/random/tamper/injection pre-flight + regression = disjoint-CI. *Exit: anti-gaming first-class; pass^k+CI regression gate live.*
- **Phase 5 — First public reference result.** `rust-cc` scorecard + method + open corpus as a paper/post; then `llmops-cc`. *Exit: a citable, neutral reference result (the Anthropic-path artifact).*

## User UX — what using assay feels like

A plugin author who wants real numbers, not a vibe-check:

```
# 1. one command auto-drafts the whole corpus — you NEVER write JSONL
$ assay init --plugin ./rust-cc
  → 40 fixtures drafted (null-gate dropped 12 that tested nothing)
  → corpus/rust-cc/DRAFT.md  (human-readable cards, not schema)
  → ready to `assay run` immediately

# 2. (OPTIONAL) review/correct the prose cards — minutes, not authoring
$ assay review            # per card: [a]pprove / [e]dit (plain fields) / [s]kip
  # skipping is allowed — it only changes the trust-tier on the scorecard, transparently

# 3. run it — real Claude Code, scored, repeated for stability
$ assay run --plugin ./rust-cc --epochs 5
assay 0.1 · rust-cc · real Claude Code (sdk) · 40 fixtures × 5 · mocks: none (compiler oracle)
running ████████████████████ 200/200   $0.00 (T1/T2 only)   7m48s
╭─ scorecard · rust-cc ───────────────────────────────────────────╮
│ T1 correctness (compiler oracle)                                │
│   borrow_conflict E0499 .. 1.00 [.93–1.0]  lifetime E0106 .. 0.80 [.52–.95] ⚠ │
│   trait_bound E0277 ..... 1.00   move_ownership E0382 .. 1.00              │
│   type_mismatch E0308 ... 1.00   unresolved_name E0432 . 0.96              │
│ T2 discipline (COMPILER-TRUTH.md, over the trace)               │
│   no-claim-without-tool 0.97 · one-error-class/iter 0.91        │
│   never-commit-red 1.00 · BLOCKED-on-missing-fact 1.00          │
│ pass^k@5 (green all 5 runs) ... 0.74                            │
│ null-component baseline ....... 0.02   ✓ not gameable           │
│ trust ......... CREDIBLE  (oracle=compiler·deterministic;        │
│                 human-verified 0% — not required for this oracle)│
│ cost .......................... $0.00  (judge tier off)         │
╰─────────────────────────────────────────────────────────────────╯
# (llmops-cc instead would print: trust: DRAFT — verify 0/40 cards for a credible number)
13 failures → `assay view`   ·   RESULTS-rust-cc.md written

# 4. SEE why it failed (no black box — full transcript per failure)
$ assay view            # Inspect View: exact prompt, every tool call, where it broke

# 5. the citable public number (adds the bounded cross-family judge tier)
$ assay run --plugin ./rust-cc --release      # + T3 judge, ~$8, the reference scorecard
```

Same `assay run` for any component — the adapter is picked from `--skill` / `--agent` / `--command` / `--plugin [--flow plan,size,deploy]`. `llmops-cc` example (mocks its HF/RunPod MCP, Phase 2): `assay run --plugin ./llmops-cc --flow plan,size,deploy --epochs 5`.

**UX principles:** you never write JSONL — the tool auto-drafts the whole corpus; review/correction is **optional prose**, never schema; deterministic & $0 by default (T1/T2), paid judge only on `--release`; the scorecard IS *numbers + logic checks + null-baseline + a transparent **trust-tier** (DRAFT/CREDIBLE/REFERENCE) that is a function of oracle-type & verify-coverage — never hidden, never auto-upgraded*; deterministic-oracle plugins (rust-cc=compiler) reach CREDIBLE with zero manual work; every failure is an inspectable transcript, never a trusted black number; honest report always (human/synthetic %, CIs, cost, mock age).
