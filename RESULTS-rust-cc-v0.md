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

## Live pass^k — SCREENING-N RUN EXECUTED (real, metered, not imputed)

User-authorized ~$15 Phase-1 screening: the 6 family seeds × **1 epoch**,
real Claude Code driving `/rust:fix` on each seeded-broken crate, scored by
the **out-of-process compiler oracle** (`cargo build` on a copy of the
post-run FS) + T2 discipline over the recorded trace.

| fixture | family | pass^k | Wilson CI (N=1, honestly wide) | cost |
|---|---|---|---|---|
| rustcc-borrow_conflict-seed | borrow-conflict E0499 | 1.00 | [0.21, 1.00] | $0.384 |
| rustcc-lifetime-seed | lifetime E0106 | 1.00 | [0.21, 1.00] | $0.394 |
| rustcc-move_ownership-seed | move/ownership E0382 | 1.00 | [0.21, 1.00] | $0.340 |
| rustcc-trait_bound-seed | trait-bound E0277 | 1.00 | [0.21, 1.00] | $0.316 |
| rustcc-type_mismatch-seed | type-mismatch E0308 | 1.00 | [0.21, 1.00] | $0.372 |
| rustcc-unresolved_name-seed | unresolved-name E0432 | 1.00 | [0.21, 1.00] | $0.354 |

- pass^k all-green: **1.00** (6/6) · null-component baseline: **0.00** ·
  total measured cost: **$2.16** (client-side estimate) ·
  runtime: Claude Code `2.1.142` · `claude-opus-4-7`.
- N=1 is a SCREENING tier: the Wilson interval is deliberately wide
  ([0.21, 1.00]) and shown — this is NOT a reference-N number (DECISIONS
  §10.4: a published number is reference-N ≥ 20). The point estimate is
  honest; the CI says "don't over-read one epoch".
- trust-tier: **CREDIBLE** (deterministic compiler oracle + construct-validity
  + null-baseline green). For **REFERENCE** it still needs a cross-family
  judge tier, a frozen methodology+corpus, and reference-N (Phases 4–5).
- Every run is an inspectable Inspect transcript (`assay view`,
  `logs/screening/`) — never a trusted black number. A live UUID-format bug
  was found and fixed by this run (the first failed attempt cost $0 — it
  errored at session-init before any API call; honest failure, no waste).

Full RESULTS for this run: `RESULTS-rust-cc-screening.md`.

## Phase-1 exit status

- Deterministic half of the exit gate (ROADMAP 1.10): **GREEN** —
  null-baseline ≈ 0, construct-validity 6/6, runtime recordable, SDK pinned,
  cost instrumentation in place, CLI conformant to CLI-STYLE (plain-on-pipe
  greppable, no emoji, terracotta accent — unit-tested).
- Live screening: **EXECUTED** — 6/6 family seeds pass^k 1.00 @ N=1,
  $2.16, CREDIBLE (screening tier; CIs honestly wide). This is the Phase-5
  reference-result **seed** — the harness is proven end-to-end on real Claude
  Code; the reference-N + cross-family-judge upgrade to REFERENCE is a
  metered run under the lock, not fabricated here.
- Methodology + corpus **FROZEN** before this artifact:
  `METHODOLOGY.lock` (`assay-methodology-0.1`), `verify_freeze` green
  (protocol+corpus intact). The citable write-up is `METHOD.md`; the open
  corpus is `corpus/rust-cc/` (+ `corpus/llmops-cc/`, DRAFT, offline/$0).
  Anti-p-hacking: the freeze commit deliberately precedes this artifact in
  git history.

### Correction (2026-05-16) — plugin-agnostic card drafter + explicit re-freeze

The corpus-drafting step was corrected from hardcoded per-plugin templates
to a **plugin-agnostic analyzer** that reads any plugin's real
manifest/bodies and emits **editable Markdown cards as the SOURCE**, with the
JSONL **strictly derived** from the cards (round-trip proven). The scored T1
oracle remains deterministic / the plugin's OWN checker — **never
agent-defined** (the agent only proposes the case shape; `classify_checks`
decides the tier). Verified live on rust-cc, llmops-cc and a 3rd unrelated
plugin (`yougile`).

This regenerated the corpus, so the prior freeze was **explicitly
re-frozen — never silently invalidated**:

- `verify_freeze` first SURFACED the drift (both corpora changed); it did
  not silently pass.
- The 8 **scoring-protocol modules are byte-identical** to `0.1`
  (`schema/t1/t2/t3/stats/trust/validity/antigaming`) → **scoring
  semantics UNCHANGED**; only the corpus (and its upstream drafting method)
  changed.
- New lock: **`METHODOLOGY.lock` → `assay-methodology-0.2`**,
  `verify_freeze` green. The screening pass^k numbers above were produced
  under `0.1`; they are carried forward unchanged (same scoring protocol)
  and any future reference-N run is under `0.2`.
- $0 gates re-run green on the derived corpora: rust-cc construct-validity
  **6/6**, null-baseline **0/6**, anti-gaming **41/41**; llmops-cc
  anti-gaming **61/61**, no-oracle-in-mocks **0 leaks**, **0/61 scored**
  (subjective ⇒ DRAFT, never silently credible).
