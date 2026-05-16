# assay — START HERE (master orientation)

> Lost / new session? Read **this**, then `docs/PROJECT.md` (the spec), then `docs/DECISIONS.md` (why — anti-relitigation). Full evidence: `docs/RESEARCH.md`. Deep tech: `docs/ARCHITECTURE.md`.

## What this is (one line)

**`assay` = the trustworthy, gaming-resistant way to measure whether a shipped Claude Code component (skill / subagent / slash-command / whole plugin) ACTUALLY works — in real numbers, with real logic checks — not a vibe-check.**

Not "another eval tool." A **validity-first eval harness + an emerging public standard**, whose differentiated, non-absorbable value is *you can trust the numbers* (anti-gaming, real ground truth, full transcripts). First credible public reference results on real plugins: **`rust-cc` first** (its oracle is the compiler — free & objective), then `llmops-cc`.

## Why it exists (the 30-second version)

Plugins/components scale geometrically; the market is pure demo-marketing with **zero reproducible, gaming-resistant effectiveness numbers**; testing a real plugin by hand is slow/expensive; **no native `claude eval` exists**; and Berkeley RDI (Apr 2026) broke 7/8 major agent benchmarks → the *valuable* artifact is a **trustworthy methodology**, not a runner. Existing tools (`sjnims/cc-plugin-eval`, skill-creator-eval, Outcomes, Inspect AI, promptfoo, DeepEval) = **scaffold only**; none contains the eval *of these specific plugins* (domain oracle, discipline-trace checks, MCP mocks, curated corpus, anti-gaming). That content can only be authored — that is the project.

## The disciplined frame (do NOT regress — see `DECISIONS.md`)

- It runs **inside real Claude Code**, driven via the **Claude Agent SDK** (the SDK *is* Claude Code controlled from code — same plugin/skill/hook/subagent/MCP loading). Only external MCP tools are mocked (for determinism). The runtime is never simulated.
- Stack: **Python 3.12 + Claude Agent SDK + Inspect AI + scipy**. Rust here would be cargo-culting the caliper brand against this project's physics (no Rust SDK; 95% orchestration glue; no hot loop). The single non-Rust repo is *engineering judgment*, documented — not sloppiness.
- The artifact is a **reproducible protocol + transcript evidence + numbers**, NEVER a single opaque "quality coefficient" (that is the killed-`evalint` snake-oil; RDI breaks it).
- Honest scope: **shipped CC components, NOT models** (SWE-bench/HAL already cover models; mis-scoping = instant dismissal).
- Solo-deliverable core = *method + open corpus + the first credible reference result as a paper/post*, NOT "operate a live leaderboard forever" (that is solo overreach).

## The flow (what it does)

tool **auto-drafts the whole corpus** (user never writes JSONL; optional prose review via `assay review`; null-gate drops non-discriminating fixtures) → run the component in real Claude Code (SDK, tools mocked, full trace recorded) → score 3 tiers, with a transparent **trust-tier** (DRAFT / CREDIBLE / REFERENCE) = f(oracle-type, verify-coverage), never hidden/auto-upgraded (deterministic oracle e.g. rust-cc=compiler ⇒ CREDIBLE with zero review): **T1** deterministic (right answer? $0), **T2** logic/discipline over the trace (Facts-Protocol-before-numbers? correct tool names? decision logged? BLOCKED-on-missing-fact? $0, no judge), **T3** judge (subjective soundness, bounded $, a *different* model) → repeat N (no temperature control → **pass^k**, with CIs) → **scorecard + every failure transcript + null-component baseline** (proves the tests aren't gameable).

## Folder map

```
assay/
├── CLAUDE.md                 ← this (orientation)
└── docs/
    ├── PROJECT.md            ← THE SPEC: identity, architecture, 3-tier, adapters, mock, anti-gaming, JSONL schema, roadmap, non-goals, honest limits
    ├── DECISIONS.md          ← decision log: the gate journey & invariants (anti-relitigation)
    ├── RESEARCH.md           ← full evidence base + sources (this session's 8 research memos + llmops-cc/.research 05-10)
    ├── ARCHITECTURE.md       ← deep tech: runner, Inspect integration, mock-hook contract, component adapters, pseudo-code
    ├── ROADMAP.md            ← execution plan: Phase-1 ordered tasks (do/deliverable/done) + Phase 2-5 gates + the user UX
    ├── CLI-STYLE.md          ← MANDATORY Claude Code house style (adopts caliper/docs/11-cli-design-system.md)
    └── 00-rdi-absorption-gate.md  ← PHASE 0 research: stress-test absorption vs Berkeley RDI + verify the 3 unverified CC behaviors (the one genuinely-open gate)
```

## Status

**ALL PHASES 1–5 BUILT & EXIT-GATED (2026-05-16).** Phase 0 ✅ PASSED-CONDITIONAL; carries verified live. Implementation complete: 50 deterministic $0 tests green, ruff clean, `METHODOLOGY.lock` frozen + `verify_freeze` green.

- **Phase 1 ✅** — skeleton + skill-adapter + T1(compiler)/T2; construct-validity 6/6, null-baseline 0.00; **live screening EXECUTED**: 6/6 rust-cc family seeds pass^k 1.00 @ N=1, $2.16, cc=2.1.142/opus-4-7, trust **CREDIBLE** (screening-N, CIs honestly wide; not REFERENCE).
- **Phase 2 ✅** — mock layer (can_use_tool deny+inject · sdk-mcp stub · cassette · no-oracle-in-mock gate); offline-$0 exit proven deterministically on llmops-cc.
- **Phase 3 ✅** — one harness, all 4 adapters; 2nd plugin (llmops-cc, 61 fixtures/4 kinds) loads.
- **Phase 4 ✅** — cross-family judge guard + first-class anti-gaming gate (14/14 reject null/random/tamper+injection) + disjoint-CI regression live.
- **Phase 5 ✅** — methodology+corpus FROZEN before numbers (git-ordered); `METHOD.md` = citable reference artifact; rust-cc screening = reference *seed* (REFERENCE upgrade = a metered reference-N + non-Claude-judge run under the lock, cost-gated, never fabricated).

**Correction (2026-05-16, HEAD post-ea6ba1e):** the corpus-drafting step was fixed from hardcoded per-plugin templates to a **plugin-agnostic analyzer** (`assay/draft_agent.py`): reads any plugin's real manifest/bodies, emits **editable Markdown cards as the SOURCE** (`corpus/<plugin>/cards/*.md`), JSONL **strictly derived** (round-trip proven). The scored T1 oracle stays deterministic / the plugin's own checker — **never agent-defined** (`classify_checks` is code; the agent only proposes the case shape). `SdkAgentAnalyzer` (real Claude Agent SDK generator) is built but never run without explicit spend authorization. Proven generic on rust-cc + llmops-cc + yougile. Moat intact: rust-cc construct-validity 6/6, null 0, anti-gaming 41/41; llmops 61/61, 0 scored (DRAFT). Explicit re-freeze **`METHODOLOGY.lock → assay-methodology-0.2`** (8 scoring modules byte-identical to 0.1 ⇒ scoring unchanged; only the regenerated corpus changed; drift surfaced, never silent).

Honest open items: REFERENCE-tier rust-cc number + the llmops-cc flagship live run are metered spends requiring explicit cost authorization (the architecture's confirmation gate); the llmops corpus is honestly DRAFT (subjective oracle) until stratified review. Name `assay` provisional (collision-check before publish). Engineering findings recorded in `assay/adapters/base.py` (pristine CLAUDE_CONFIG_DIR breaks auth → Phase-1 inherits ~/.claude; init has no skills[]/slash_commands[] arrays).
