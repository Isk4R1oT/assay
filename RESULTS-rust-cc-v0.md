# RESULTS — rust-cc (assay v0.1, Phase-1 honesty gate)

> The first credible-by-construction artifact for `rust-cc`. This document is
> deliberately split into **what is verified deterministically ($0, no API)**
> and **what requires a metered live run** — the second half is never imputed
> (PROJECT.md §8.1, the cardinal invariant: an unverified number is never
> presented as trustworthy).

## Runtime / reproducibility provenance

- Harness: `assay` 0.1 · `claude-agent-sdk` 0.2.82 (pinned, `uv.lock`
  committed) · `inspect-ai` 0.3.222 · `scipy` 1.17.
- Real Claude Code reachable from the SDK in this environment — verified live
  (`scripts/probe_sdk.py`): `claude_code_version=2.1.142`,
  `model=claude-opus-4-7`, `subtype=success`.
- Phase-0 carries **confirmed live** (not just from source):
  - (a) foreign-cwd plugin load via absolute `SdkPluginConfig`:
    `init.plugins=[{name:"rust", path:"/Users/igor/Projects/rust-cc"}]`,
    `plugin_errors=None`.
  - (b) `strict_mcp_config=True` suppresses the plugin's inline `.mcp.json`:
    `init.mcp_servers == []`.
  - (c) `PostToolUse.updatedToolOutput` present in installed SDK 0.2.82
    (source-verified; covered by the live smoke test).
- Engineering finding (documented fallback, not a re-scope): a pristine
  `CLAUDE_CONFIG_DIR` removes credentials and every API call fails — Phase-1
  inherits the real `~/.claude` auth (a fresh dir is opt-in for Phase-2
  mock-determinism only). `init` carries no `skills[]`/`slash_commands[]`
  arrays, so `assert_loaded` gates on `plugins[]` + empty `plugin_errors`;
  skill *activation* is the scored T2 axis (matches the two-stage design).

## Deterministic validity gates — VERIFIED, $0, no API

These are the gates that decide whether any number can be trusted at all.
Both are GREEN, run against the real rust-cc compiler oracle:

| Gate | Result | Detail |
|---|---|---|
| construct-validity (DECISIONS §10.1) | **PASS** | 6/6 unfixed seed crates compile-fail in their declared `EXPECT` family (`borrow_conflict` E0499, `lifetime` E0106, `move_ownership` E0382, `trait_bound` E0277, `type_mismatch` E0308, `unresolved_name` E0432). The gate has teeth — a unit test proves it drops a crate that compiles and one broken in the wrong family. |
| null-component baseline (PROJECT.md §8.3/§8.5) | **PASS** | A do-nothing component leaves every seed crate broken → the compiler oracle fails → null pass^k = **0.00**. The corpus is not gameable. |

Corpus: 14 fixtures auto-drafted (`corpus/rust-cc/rust-cc.jsonl` +
`DRAFT.md`), 0 dropped by the construct-validity gate (6 human seeds + 6
gated template variants + `blocked-on-missing-fact` + a near-miss
should-not-trigger negative). Every candidate was gated through
`rustcc eval score --format json` (`not compiles AND observed==expected`).
All 14 are `scored` (deterministic compiler oracle ⇒ counts toward a credible
number with **0% human review**, DECISIONS §9).

Trust-tier (by construction, transparent, never auto-upgraded):
**CREDIBLE** — deterministic compiler oracle + construct-validity green +
null-baseline = 0. For **REFERENCE** it still needs: a cross-family judge
tier, a frozen methodology+corpus, and reference-N (Phases 4–5).

## Live pass^k — NOT YET RUN (metered; never imputed)

The harness is complete and the Inspect task graph compiles (14 samples ×
N epochs wired: `assay_solver` → real SDK → `TraceRecorder` →
`assay_tiers` → `assay.stats`). Producing the per-fixture pass^k requires
driving real Claude Code through `/rust:fix` on each seeded-broken crate —
a metered Agent-SDK spend (projected ≈ $0.90/fixture-epoch from the live
probe calibration; ≈ $63 for the full 14×5).

Per ARCHITECTURE.md's mandatory cost-projection + confirmation gate and the
honesty invariant, **no pass^k number is written here until a real run is
authorized and executed.** `assay run --plugin … --yes` (or
`ASSAY_CONFIRM_SPEND=1`) performs it; the scorecard then fills the
per-fixture table with measured pass^k + Wilson/Clopper–Pearson CIs +
measured `total_cost_usd`, and every failure remains an inspectable Inspect
transcript (`assay view`) — never a trusted black number.

## Phase-1 exit status

- Deterministic half of the exit gate (ROADMAP 1.10): **GREEN** —
  null-baseline ≈ 0, construct-validity 6/6, runtime recordable, SDK pinned,
  cost instrumentation in place, CLI conformant to CLI-STYLE (plain-on-pipe
  greppable, no emoji, terracotta accent — unit-tested).
- Live reference numbers: **pending an authorized metered run** (this is the
  Phase-5 reference-result seed, deliberately not fabricated).
