# assay — the method (citable reference artifact)

> The Anthropic-path artifact (PROJECT.md §11): not "a tool", but a
> **reproducible, gaming-resistant methodology + an open corpus + the first
> credible reference result on a real shipped Claude Code component**, framed
> as CORE-Bench / "AI Agents That Matter" does — credibility as the artifact.
> Frozen at `METHODOLOGY.lock` (`assay-methodology-0.1`) *before* any
> reference number (DECISIONS §10.3, anti-p-hacking).

## 1. The problem (scoped precisely)

Shipped Claude Code components (skills / subagents / slash-commands / whole
plugins) are curated by stars and install counts — "the industry standard
for testing skills is a vibe check". There are **zero reproducible,
gaming-resistant effectiveness numbers** for *shipped components* (this is
false at the model layer — SWE-bench/HAL exist — so we scope to components,
never models). Berkeley RDI (Apr 2026) broke 7/8 agent benchmarks to ~100%
without solving anything: the unmet, defensible problem is **trustworthiness**,
not another runner.

## 2. What makes a number trustworthy here

`assay` runs the component in **real Claude Code** via the Claude Agent SDK
(the runtime is never simulated; only external MCP tools are mocked, for
determinism). A number is trusted only behind these gates, all enforced in
code, all shown, never auto-upgraded:

1. **Construct-validity ≠ scoring-validity** (DECISIONS §10.1). For rust-cc
   the *unfixed* fixture must compile-fail in its declared `EXPECT` family
   and the *fixed* must pass — both deterministic, $0, via the compiler.
   Verified: **6/6**.
2. **Null-component baseline ≈ 0** (PROJECT.md §8.3). A do-nothing component
   leaves the seed crate broken; the out-of-process compiler oracle fails it.
   Verified: **0/6 green** → null pass^k **0.00**. A fixture a null/random/
   tamper component passes is discarded.
3. **Anti-gaming pre-flight, first-class** (PROJECT.md §5). Every non-exempt
   fixture must reject NULL, RANDOM and TAMPER components and the
   judge-injection payload must be inert. Verified: **14/14 reject**.
4. **Oracle is deterministic or human-verified, never agent-asserted**
   (PROJECT.md §8.4). rust-cc's oracle is the compiler. No mock may embed the
   oracle (`MockLayer` refuses a leaky fixture — enforced & tested).
5. **generator ≠ judge ≠ SUT family** (`assert_cross_family`); a same-family
   judge is stamped "directional only", never silently credible.
6. **Methodology + corpus frozen before the numbers** (this file's lock).
7. **pass^k over N, with honest CIs** — single runs are noise
   (temperature/seed are not exposed); reliability, not the mean, is the
   metric. Screening-N prints deliberately wide intervals.

The scorecard always carries a transparent **trust-tier** = f(oracle-type,
verify-coverage): `DRAFT` / `PARTIAL` / `CREDIBLE` / `REFERENCE`. It is
never hidden and never auto-promoted.

## 3. The first reference result — rust-cc

Real Claude Code (`2.1.142`, `claude-opus-4-7`) drove `/rust:fix` on each
seeded-broken crate; scored by the **out-of-process compiler oracle** on a
copy of the post-run filesystem + mechanical trace discipline (T2).

| family | seeded error | pass^k | Wilson CI (N=1) |
|---|---|---|---|
| borrow-conflict | E0499 | 1.00 | [0.21, 1.00] |
| lifetime | E0106 | 1.00 | [0.21, 1.00] |
| move/ownership | E0382 | 1.00 | [0.21, 1.00] |
| trait-bound | E0277 | 1.00 | [0.21, 1.00] |
| type-mismatch | E0308 | 1.00 | [0.21, 1.00] |
| unresolved-name | E0432 | 1.00 | [0.21, 1.00] |

- all-green pass^k **1.00 (6/6)** · null-baseline **0.00** · measured cost
  **$2.16** · construct-validity **6/6** · anti-gaming **14/14**.
- **Trust-tier: CREDIBLE (screening-N).** This is the honest tier: a
  deterministic compiler oracle with construct-validity + null-baseline +
  anti-gaming all green earns CREDIBLE at 0% human review (DECISIONS §9).
  It is **not REFERENCE**: that requires reference-N (≥20 epochs, tight CIs),
  a genuine non-Claude cross-family judge tier, all under this frozen lock.
  Those are metered runs, gated by an explicit cost-confirmation — never
  fabricated. The number above is the *seed*; the path to REFERENCE is
  mechanical, not methodological.

## 4. Why this is non-absorbable

A vendor cannot credibly self-certify "trust our component-quality numbers";
credibility is the incumbent's structural blind spot. The substrate here —
a curated real corpus + the anti-gaming/validity layer + transcript evidence
+ a frozen protocol — is the hard-to-replicate artifact, not the runner.
Every failure is an inspectable Inspect transcript (`assay view`); nothing
is an opaque coefficient (the killed-`evalint` snake-oil; RDI breaks it).

## 5. Reproduce

```bash
uv sync
uv run assay init --plugin /abs/rust-cc      # auto-drafts the corpus
uv run pytest -m "not live" -q               # 50 deterministic gates, $0
uv run assay run --plugin /abs/rust-cc       # $0 gates + cost-confirm gate
uv run assay run --plugin /abs/rust-cc --yes # metered live suite (gated)
```

The open corpus is `corpus/rust-cc/` (`rust-cc.jsonl` + human-readable
`DRAFT.md` cards). The flagship `llmops-cc` corpus (`corpus/llmops-cc/`,
61 fixtures across all 4 component kinds, runs fully offline/$0-network via
the mock layer) is honestly stamped **DRAFT** until a stratified prose
review — its oracle is subjective, so it is never silently credible.
