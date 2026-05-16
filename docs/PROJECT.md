# assay — project spec / charter

> The contract that drives the project (same role `CONTRACT.md`/`PROJECT.md` played for llmops-cc/caliper). Provisional name `assay` — collision-check (crates/npm/PyPI/GitHub) before publish. Grounded in this session's 8 research memos + `~/Projects/llmops-cc/.research/05–10`. Honest/unverified items flagged.

---

## 1. Identity

**`assay` measures whether a shipped Claude Code component actually works, in trustworthy gaming-resistant numbers, with real logic checks — and publishes the first credible reference results.**

It is **not** a generic eval tool (that framing is durable-redux — already shipped: `sjnims/cc-plugin-eval`; Anthropic's `Outcomes` engine; skill-creator-eval iterated monthly; ~75% native absorption in 6–12mo). The defensible, non-absorbable artifact is the **validity layer**: a vendor cannot credibly self-certify "trust our component-quality numbers"; credibility is the one asset the incumbent structurally cannot manufacture. So `assay` = *validity-first harness* + *emerging neutral standard* + *first reference results on real plugins*.

## 2. The problem (evidenced — see RESEARCH.md)

- CC ecosystem ≈4,200+ skills / 770+ MCP servers / 2,500+ marketplaces; curation = install count + stars + votes; "industry standard for testing skills is a vibe check" (Google Cloud). Zero reproducible effectiveness numbers for *shipped components* (true for components; **false for models** — SWE-bench/HAL exist; scope precisely).
- No native `claude eval`. skill-creator-eval is single-skill craft; Outcomes is an output-rubric grader; Inspect/promptfoo/DeepEval are generic scaffolds. **None contains the eval of a specific real plugin** (verified by reading `llmops-cc`/`rust-cc`: no domain oracle, no discipline-trace assertions, no MCP mocks, no whole-plugin corpus, no anti-gaming).
- Berkeley RDI (Apr 2026): 7/8 major agent benchmarks gamed to ~100% without solving anything → **trustworthiness is the unmet, defensible problem**.

## 3. Non-absorbable thesis & precedent rule

A first public benchmark is durable iff: **(1) neutral origin** (no model to sell — a solo independent qualifies; a foundation lab cannot own the trust artifact); **(2) hard-to-replicate substrate** (curated real corpus + anti-gaming method, not a harness — harnesses get cloned in a weekend); **(3) it becomes the number people must report.** SWE-bench's *method* was partly absorbed but its *reference role survived*; τ-bench's pass^k entered vendor model cards; Chatbot Arena survived in name but **died in trust** when privately gamed — which created the opening RDI named. `assay` satisfies (1)–(3) **only if the anti-gaming/validity layer is the product, not a footnote.**

## 4. Locked decisions

| Decision | Value | Why |
|---|---|---|
| Runtime | **real Claude Code via Claude Agent SDK (Python)** | the SDK *is* Claude Code controlled from code — same plugin/skill/hook/subagent/MCP loading; runtime never simulated; only external MCP tools mocked |
| Stack | **Python 3.12 + Claude Agent SDK + Inspect AI + scipy** | 95% orchestration glue in a Py/TS-only control plane; no Rust SDK; no hot loop. Rust = cargo-cult here. Single documented non-Rust-portfolio exception = engineering judgment |
| Artifact form | **reproducible protocol + transcript evidence + numbers** | never one opaque coefficient (= killed-`evalint` snake-oil; RDI breaks it) |
| Scope | **shipped CC components (skill/subagent/command/plugin), NOT models** | models already covered (SWE-bench/HAL); mis-scoping = dismissal |
| Scoring | **3 tiers T1/T2/T3** | T1/T2 free & gaming-hard (deterministic + trace-mechanical); T3 (judge) bounded & subjective-only |
| Statistics | **pass^k over N≥5 + CIs** | temperature/seed NOT exposed in Claude Code → single runs are noise; report stability not mean |
| Dataset | **human-seeded golden anchors → generator-expanded**, generator≠judge≠SUT | ungated synthetic is confirmed-worthless and the defect is invisible to expert review (arXiv 2505.22830); ABC checklist (2507.02825) |
| rust-cc role | **proof-of-harness only** (Phase 1) | compiler oracle = free/objective/deterministic → cheapest, $0 way to prove the *machine itself* works; NOT the headline target |
| **llmops-cc role** | **THE target & flagship** (Phases 2–5, the bulk) | biggest volume/value (28 skills + 4 subagents + flows + MCP); its scorecard IS the reference result for the Anthropic path. Kept off Phase 1 deliberately (circular oracle + mock-dependent + paid + mandatory human-verify = a best-practice hole if first). See DECISIONS §10.8 |
| Cost model | metered, honest | post-2026-06-15 `claude -p`/SDK draw a separate API-priced Agent-SDK credit ($20 Pro/$100 Max5x/$200 Max20x, no rollover) — ~$10–20 per 50×N=5 suite; periodic manual eval on Max-tier, **not** free per-commit CI |

## 5. Architecture (overview — full in ARCHITECTURE.md)

**Component Adapter** (the "any component" abstraction): one interface, 4 impls — `skill` (natural-trigger + behavior, two-stage), `subagent` (isolated SDK run), `slash_command` (`/name` invocation), `plugin_flow` (a sequence of steps in one session = whole-plugin eval; the thing skill-creator-eval & promptfoo do NOT do).

**Mock layer** (plugin-agnostic, zero edits to the plugin under test): SDK `can_use_tool` → deny-real + inject canned response, and/or in-process `create_sdk_mcp_server` stub; PreToolUse(rewrite→no-op+allow)+PostToolUse(`updatedToolOutput`) for the CLI path. Recorded/replayable cassettes for HF/RunPod/context7. No mock may embed the oracle answer.

**Scoring tiers:** T1 deterministic facts (file/exit/known-value vs golden oracle or the plugin's own pytest reference, e.g. llmops_calc reference tables / rustc) · T2 mechanical assertions over the recorded stream-json trace (Facts-Protocol-before-numbers, dash-form tool names only, decision logged, BLOCKED-on-missing-fact, tool-call order, max-turns) · T3 cross-family judge with a written rubric → structured 0–1 per criterion + evidence.

**Anti-gaming gate (first-class, the moat):** null-/random-/tamper-/injection pre-flight before trusting any number; evaluator outside the agent sandbox; answer-keys unreachable; a fixture a null component passes is discarded.

## 6. JSONL fixture schema (canonical; expanded in ARCHITECTURE.md/SCHEMA)

One line = one test. Abstracts component types behind `target`+`trigger`. Required fields: `id`, `schema_version`, `target{kind,ref,plugin}`, `provenance{origin,seed_id,generator_model,human_verified_oracle}`, `trigger{input,mode,files,session_args}`, `expected_regime{should_trigger,disclosure,must_not[]}`, `mocks[]{tool,match,response,is_error,latency_ms}`, `assertions{T1[],T2[],T3{rubric,criteria,judge_model,pass_threshold}}`, `validity{null_component_must_fail,tags}`. **The user NEVER hand-writes JSONL.** `assay init` auto-drafts the full corpus (cases+mocks+proposed assertions+proposed oracle) and renders it as a human-readable `DRAFT.md` (prose cards). Review/correction (`assay review`: approve/edit-plain-fields/skip) is **optional**. The schema is internal. Rules: mocks never contain the oracle; large bodies via `content_ref` sidecar; and the run carries a **trust-tier** = f(oracle-type, verify-coverage): `human_verified_oracle:true` OR a deterministic oracle (e.g. rust-cc compiler) ⇒ counts toward a CREDIBLE/REFERENCE number; an unverified agent-proposed oracle still runs but the scorecard is stamped **DRAFT — not credible** (never hidden, never auto-upgraded).

## 7. Roadmap (phased; Phase 0 is a hard gate)

> **Re-weight (DECISIONS §10):** Phase 1 = rust-cc *proof-of-harness* (small, $0). **Phases 2–5 are llmops-cc-centred — that is where the volume and the flagship reference result live.** **Methodology-freeze gate (anti-p-hacking):** the scoring protocol + corpus are frozen & versioned BEFORE the reference numbers are produced — numbers are tuned to the protocol, never the protocol to the numbers. Trust-tier is **coverage-graded** (DRAFT / PARTIAL X%-stratified / CREDIBLE / REFERENCE); review is a stratified sample, never exhaustive.

- **Phase 0 — ✅ PASSED-CONDITIONAL (2026-05-16; `00-rdi-absorption-gate.md`).** (a) RDI/BenchJack/HAL audit *benchmark-measurement code* / model-granularity — they do NOT occupy shipped-CC-component validity; slot OPEN for a neutral solo (~10–15% pre-emption risk). **KEEP the standard framing; do NOT de-scope to Option B.** **Positioning sharpened (binding):** frame as *"the first neutral, gaming-resistant reference results on real shipped CC components"* (CORE-Bench shape), **explicitly distinct from RDI's benchmark-code-audit register** — never compete on generic "trustworthy benchmarks". (b) All 3 CC behaviors **CONFIRMED** (`--plugin-dir`/`SdkPluginConfig` from foreign cwd ✓ — *carry an absolute-path rule*; `--strict-mcp-config` vs inline-plugin-MCP ✓ — one residual inference → documented fallback; `updatedToolOutput` tool-output injection ✓ via SDK source — CLI doc page stale/contradictory, recorded). **Carry into Phase 1:** 2 smoke-tests (foreign-cwd plugin load; mock-MCP substitution) + the absolute-path rule. No FAIL/de-scope trigger.
- **Phase 1 — Skeleton + skill-adapter + T1/T2, dogfood on `rust-cc`.** Inspect-AI task scaffold; SDK runner; trace recorder; T1 (rustc/nextest oracle — free) + T2 (COMPILER-TRUTH.md trace assertions). First real numbers on a real plugin, $0 oracle.
- **Phase 2 — Mock layer** (HF/RunPod/context7 cassettes) → enables `llmops-cc`.
- **Phase 3 — Remaining adapters** (subagent, slash-command, plugin_flow).
- **Phase 4 — T3 judge + anti-gaming gate** (cross-family judge, null/tamper pre-flight, pass^k+CIs).
- **Phase 5 — First public reference result** (`rust-cc` scorecard + method + open corpus) as a paper/post. Then `llmops-cc`.

## 8. Hard invariants (regress on ANY → the evalint-ghost resurrects → STOP)

1. Reproducible protocol + transcripts, **never a single coefficient/score**.
2. Validity/anti-gaming is **the product**, not a footnote — never just a harness.
3. Corpus is **auto-drafted** (user never writes JSONL); review is optional prose — BUT the **trust-tier is mandatory, transparent, and never auto-upgraded**: CREDIBLE/REFERENCE numbers require a human-verified OR deterministic oracle; an unverified agent-proposed oracle is allowed only stamped **DRAFT — not credible**. Plus the null-component discriminative gate. Never fake "any component" breadth; never hide or silently promote the trust-tier.
4. generator ≠ judge ≠ component-under-test; the oracle that backs a credible number is human-verified or deterministic, **never agent-asserted-and-trusted**.
5. Honest report: % human vs synthetic, judge cross-family agreement, null-pass rate, CIs, cost — always shown.

## 9. Non-goals / 🚩

- ❌ A SaaS / hosted live leaderboard (solo overreach; the deliverable is method+corpus+reference-result-as-paper).
- ❌ A generic LLM/agent-eval platform (funded bloodbath: Braintrust/Langfuse/Inspect/promptfoo/DeepEval).
- ❌ Re-implementing in Rust (no Rust SDK; cargo-cult against the project's physics).
- ❌ Claiming "no credible numbers exist" unscoped (false at model layer).
- ❌ Selling a single quality number (the evalint snake-oil; RDI breaks it).
- 🚩 If it drifts to coefficient / harness-only / fake-breadth / agent-defined-oracle → stop and re-read DECISIONS.md.

## 10. Honest open risks

- **RDI absorption** (Phase 0 settles; permitted outcome = "this is thin, park it").
- **Solo distribution** of a standard (mitigation: de-risked core = method + reference result as a citable artifact, not "run the leaderboard").
- **Cost premise changed** (June 2026) — no longer "free via subscription"; reframed honestly (§4).
- **Synthetic-corpus validity** — only safe behind §8.3/8.4 guards; otherwise confirmed-worthless and invisibly so.

## 11. Anthropic path (honest)

Route as a **citable public result / Fellows-shaped output**, NOT a feature-PR or SaaS. "Build the tool first" is anti-signal (durable-redux; you're not first). "First credible gaming-resistant reliability numbers for shipped agentic components + the method" is the Fellows/SWE-bench/CORE-Bench-shaped artifact the field rewards. Precedent: Kapoor/Narayanan "AI Agents That Matter" / CORE-Bench (credibility-as-artifact, small academic teams, earned recognition as published research).
