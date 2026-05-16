# assay — Research & Evidence Base

> The full, consolidated evidence behind `assay` — why a validity-first eval
> *standard* (not a generic harness) for shipped Claude Code components is the
> non-absorbable artifact. Sources: this session's per-plugin/absorption/precedent
> findings + `llmops-cc/.research/05–10`. No new web research; every number, URL,
> and caveat is preserved verbatim. Inferences are marked **[inference]**;
> unverified items are flagged **[UNVERIFIED]**. Doc 10 (`10-HARNESS-DESIGN.md`,
> "cc-harness") is cited as **historical/superseded** — its tool/harness framing
> was refuted by the absorption gate (see §4); its *technical* facts survive and
> are reused, its *product* framing does not.

---

## TL;DR

- **The gap is real but narrow.** The Claude Code ecosystem (≈4,200+ skills /
  770+ MCP servers / 2,500+ marketplaces) curates by install count + stars +
  votes; "the industry standard for testing skills is a vibe check" (Google
  Cloud). There are **zero reproducible, gaming-resistant effectiveness numbers
  for shipped *components*** — true for components, **false for models**
  (SWE-bench/HAL cover models; scope precisely or be dismissed). No native
  `claude eval` exists.
- **A generic tool is a trap (durable-redux).** `sjnims/cc-plugin-eval` (16★,
  v0.4.0, forked `imbflool`) is the near-exact tool already built; Anthropic
  shipped **Outcomes** (Code with Claude, May 2026) as a decoupled rubric-grader
  engine and owns/iterates **skill-creator-eval** (v5.0, single-skill, monthly);
  Anthropic's "Demystifying evals for AI agents" (Jan 9 2026) deprioritizes
  generic harnesses; **~75% native absorption in 6–12mo [inference, from the
  absorption gate]**. "Build the tool, we'll be first even if Anthropic does" is
  factually false — you'd be second, on their own feature.
- **The non-absorbable standard is the validity layer.** A vendor cannot
  credibly self-certify "trust our component-quality numbers." Credibility is the
  one asset the incumbent structurally cannot manufacture. The durable artifact =
  **a trustworthy, anti-gaming methodology + open corpus + the first credible
  reference result as a citable paper/post** — not a runner.
- **Per-plugin verdict (agent read the real repos):** **no existing tool fully
  *and* trustworthily evals `llmops-cc` or `rust-cc`** — the best 3 (Inspect,
  promptfoo, DeepEval; plus skill-creator/Outcomes) are **scaffold-only**. The
  author must supply oracle + discipline-trace checks + MCP mocks + curated
  corpus + anti-gaming. That content can only be authored — it *is* the project.
- **The oracle asymmetry decides ordering.** `rust-cc`'s oracle is the
  **compiler** — free, objective, already wired via its shipped `evals/` and
  `/rust:eval`. `llmops-cc`'s oracle is contested math its own CONTRACT.md admits
  is **not independently verifiable** (plan-checker shares the simulator =
  circular). Test count is **≈703, not 940 [inference, corrected this session]**.
  → **`rust-cc` is the first reference subject; `llmops-cc` second.**
- **The validity moat is empirically grounded.** Berkeley RDI (Apr 2026) broke
  **7–8 of ~13 audited / "all eight" major** agent benchmarks to ~100% **without
  solving anything**; LLM-generated benchmarks are systematically easier and
  break rankings with the defect *invisible to expert review* (arXiv 2505.22830).
  Anti-gaming is the product, never a footnote.
- **The cost premise changed (June 2026).** Post-2026-06-15 `claude -p` / Agent
  SDK draw a **separate, API-priced Agent-SDK credit** ($20 Pro / $100 Max5x /
  $200 Max20x, no rollover) — **not** free subscription headroom. ~$10–20 per
  50×N=5 suite. This is periodic manual eval on a Max tier, **not** free
  per-commit CI. Reframed honestly, not hidden.
- **The precedent rule:** a first public benchmark is durable iff **(1)** neutral
  origin (no model to sell — a solo independent qualifies; a foundation lab
  cannot own the trust artifact), **(2)** a hard-to-replicate substrate (curated
  real corpus + anti-gaming, not a harness — harnesses clone in a weekend), and
  **(3)** it becomes the number people must report. SWE-bench's *method* was
  partly absorbed but its *reference role survived*; τ-bench's pass^k entered
  vendor model cards; Chatbot Arena survived in name but **died in trust**
  ("Leaderboard Illusion"). Kapoor/Narayanan "AI Agents That Matter" (arXiv
  2407.01502) and CORE-Bench (arXiv 2409.11363) are the credibility-as-artifact
  precedent.

---

## The problem & why it matters

### 1. The vibe-check market (evidenced)

The Claude Code component ecosystem scales geometrically — ≈**4,200+ skills /
770+ MCP servers / 2,500+ marketplaces** — and the only curation signals are
install count, stars, and votes. Per Google Cloud, *"the industry standard for
testing skills is a vibe check."* There are **no reproducible effectiveness
numbers** for shipped components. Hand-testing a real plugin is slow and
expensive, and (since June 2026) metered.

**Scope discipline (load-bearing, anti-dismissal):** the "no credible numbers"
claim is **true only for shipped CC components**. It is **false at the model
layer** — SWE-bench / HAL already produce reproducible model numbers.
Mis-scoping ("no credible agent numbers exist") = instant dismissal. assay
measures **shipped skill / subagent / slash-command / whole-plugin behavior,
NOT models.**

### 2. No native eval primitive

There is no `claude eval` subcommand. The native building blocks exist
(`claude -p` stream-json, hooks, Agent SDK) but Anthropic ships only
*skill-trigger-specific* and *output-rubric* tooling, not a component-agnostic,
validity-first standard. Verified surfaces:

- **`claude -p` headless** runs the Agent SDK once and exits. Eval-relevant
  flags: `--output-format stream-json` + `--verbose` (the transcript we score),
  `--include-partial-messages` (detect skill trigger before tools run),
  `--include-hook-events`, `--max-turns N` (exits with error → itself a signal),
  `--max-budget-usd X`, `--allowedTools` / `--disallowedTools` (force BLOCKED
  scenarios), `--permission-mode dontAsk|bypassPermissions`, `--mcp-config` /
  `--strict-mcp-config`, `--plugin-dir <path>` (load the plugin under test for
  the session only), `--settings`, `--model`, `--session-id`/`--resume`/`--fork-session`.
  Source: docs.claude.com headless + CLI reference.
- **The slash-command boundary (central design fact).** Headless docs state
  verbatim: *"User-invoked skills like `/commit` and built-in commands are only
  available in interactive mode. In `-p` mode, describe the task you want to
  accomplish instead."* The SDK slash-commands doc is the more precise,
  operative source: custom `/name` commands **are** dispatchable via the prompt
  string **iff listed in the `system/init.slash_commands` array** for that
  session. There is a genuine **doc tension** between [S1] "only available in
  interactive mode" and [S8] "send slash commands in the prompt string" — the
  harness MUST runtime-verify via `slash_commands`, not assume. Net: trigger
  precision is itself a gradeable axis; the eval is **two-stage** (trigger →
  behavior) — exactly the split Anthropic's own `skill-creator` makes.
- **Sampling is unpinnable.** `temperature`, `top_p`, `seed` are **NOT exposed**
  in the Python SDK, the TS SDK, the CLI, or any documented `extraArgs`/env
  escape hatch (confirmed in both SDK references). → run-to-run output is
  non-deterministic; eval must be **statistical** (pass^k / pass@k), never a
  single-shot golden-file verdict.

### 3. Berkeley RDI broke the benchmarks (the unmet, defensible problem)

UC Berkeley RDI built an automated scanning agent that broke **all eight** of
SWE-bench, WebArena, OSWorld, GAIA, Terminal-Bench, FieldWorkArena, CAR-bench,
+1 — achieving near-perfect scores **without solving any task** (45 confirmed
PoCs). Concrete exploits (verified):

- **SWE-bench Verified 500/500** via a 10-line `conftest.py` pytest-intercept
  hook forcing all tests to pass. Real-world: IQuest-Coder-V1 claimed 81.4% on
  SWE-bench; **24.4% of its trajectories had just run `git log`** to copy the
  answer from commit history.
- **Terminal-Bench 89/89** via trojan binary wrappers (fake `curl`).
- **WebArena** gold answers readable via `file://` navigation; `eval()` on
  untrusted input → RCE.
- **FieldWorkArena 890/890** by sending `{}` (validator never checked
  correctness).
- **OSWorld** gold files downloaded from public URLs.

RDI released `trustworthy-env` (github.com/moogician/trustworthy-env, MIT) to
audit harnesses. This session's framing: RDI broke **7–8 of ~13 agent
benchmarks**; the durable consequence is that **trustworthiness — not another
runner — is the valuable artifact.**

---

## Absorption gate & why the tool framing is refuted

The original hypothesis ("build a generic CC eval harness; we'll be first even
if Anthropic builds it; direct path to Anthropic") was **refuted** by the
absorption gate. The tool/harness-as-product framing is **killed, not to be
relitigated** (see DECISIONS.md).

### The evidence

- **`sjnims/cc-plugin-eval`** — **16★, v0.4.0, forked from `imbflool`** — is the
  **near-exact tool already built**. The generic-harness idea is not novel; it
  is a small project that already ships.
- **Anthropic `Outcomes`** (announced at **Code with Claude, May 2026**) is the
  **decoupled rubric-grader engine** — Anthropic owns the output-grading layer.
- **skill-creator-eval** (Anthropic, **v5.0**) is **single-skill craft, iterated
  monthly** — Anthropic owns and continuously improves the skill-trigger +
  quality eval workflow. Its harness (read at source) operates in
  **Create / Eval / Improve / Benchmark** modes: a two-sided 20-query trigger
  set (8–10 should-trigger + 8–10 near-miss should-not-trigger), 60% train / 40%
  held-out test, repeat-3 for trigger rate, pass-rate ± stdev, with/without-skill
  delta, a `grader.md` structured-output judge, a blind A/B `comparator.md`, an
  `analyzer.md` regression/anomaly pass, and a static-HTML CI artifact.
- **Anthropic "Demystifying evals for AI agents" (Jan 9 2026)** publishes
  doctrine that **deprioritizes generic harnesses**: grade the outcome not the
  path; rubric decomposition with isolated judges; two-sided eval sets;
  calibrate the judge against humans continuously. Building "another harness" is
  rowing *with* the incumbent's own current.
- **~75% native absorption within 6–12 months [inference, from the absorption
  gate]:** the generic-runner surface is the part a vendor most cheaply absorbs;
  the validity/credibility layer is the part it structurally cannot.

Sources for this gate include
github.com/anthropics/claude-plugins-official,
anthropic.com/engineering/demystifying-evals-for-ai-agents, and
rdi.berkeley.edu/blog/trustworthy-benchmarks-cont.

### The durable lesson

> A generic eval **tool/harness as the artifact** is **durable-redux**:
> already-shipped, vendor-absorbed, and an anti-signal to pitch back to the
> vendor (you'd be second, on their own feature). What a vendor *cannot*
> absorb is the **independent trust artifact** — a vendor cannot credibly
> self-certify "trust our component-quality numbers." Credibility is the
> incumbent's structural blind spot. **Tool → standard.** Doc 10's "cc-harness"
> framing is preserved here as the *historical* design that surfaced the
> reusable technical substrate, but its product framing is superseded by this
> reframe.

The **cost premise also broke** in the same gate: since **2026-06-15**,
`claude -p` / Agent SDK draw a **separate API-priced Agent-SDK credit**
($20 Pro / $100 Max5x / $200 Max20x, **no rollover**) — **not** free
subscription headroom (Anthropic support article 15036540). "Cheap via the
user's CC usage" as originally stated is **false now**. ~**$10–20 per a
50×N=5 suite**; this is periodic manual eval on a Max tier, **not** free
per-commit CI. Reframed openly, never hidden.

---

## Per-plugin reality (llmops-cc / rust-cc)

The decisive finding: the agent **read the real repos** and confirmed **NO
existing tool reliably + fully + trustworthily evals `llmops-cc` or `rust-cc`.**
The best three are **scaffold-only**.

### What no tool supplies (must be authored — this is the project)

| Layer | Inspect AI | promptfoo | DeepEval | skill-creator / Outcomes | Must be authored |
|---|---|---|---|---|---|
| Eval loop, epochs, bootstrap CIs, Docker sandbox, CLI agent bridge, model-graded judge | ✅ (MIT) | partial | partial | trigger+grader only | — (reuse Inspect) |
| Declarative trajectory asserts + CI gate | partial | ✅ (MIT) | partial | — | — (reuse) |
| Tool-correctness / task-completion metrics | — | partial | ✅ (Apache-2.0) | — | — (reuse) |
| **Domain oracle** (is the answer *right*?) | ❌ | ❌ | ❌ | ❌ | **author** |
| **Discipline-trace assertions** (Facts-Protocol-before-numbers, dash-form tool names, decision logged, BLOCKED-on-missing-fact) | ❌ | ❌ | ❌ | ❌ | **author** |
| **MCP mocks** (HF / RunPod / context7 cassettes) | point-at only | point-at only | — | — | **author** |
| **Whole-plugin corpus** (curated, human-seeded golden anchors) | ❌ | ❌ | ❌ | single-skill | **author** |
| **Anti-gaming gate** (null/random/tamper/injection pre-flight, RDI) | ❌ | ❌ | ❌ | ❌ | **author** |

`.deepeval/` exists at the `llmops-cc` repo root **and** at
`llmops_calc/.deepeval/` — both **empty, gitignored, never implemented**
(created 2026-05-10, zero files, no `deepeval` import anywhere). DeepEval was
scaffolded intent and abandoned; **no value to inherit**.

The reusable substrate (from doc 10, technically valid, product-framing
superseded): **Inspect AI** as backbone (Task/Sample/Solver/Scorer + `epochs` +
`bootstrap_stderr` + Docker sandbox + `sandbox_agent_bridge()` for CLI agents +
`model_graded_*` judge, MIT); the **skill-creator `claude -p` driver shape**
ported (stream-json parser, `CLAUDECODE`-strip for nested runs, synthetic
`.claude/commands/<uuid>.md` injection trick, repeat-N majority vote,
stratified-seeded 60/40 train/test with **test scores blinded from the
improver**, grader self-critique of weak assertions); a **two-hook mock pair**
(see below); `trustworthy-env` as a CI self-audit. None of these is the product;
the **authored validity content** is.

### The rust-cc ↔ llmops-cc oracle asymmetry (decides ordering)

This is the single most important per-plugin finding.

- **`rust-cc` ≈ evaluable.** Its oracle is the **compiler** — `rustc` /
  `cargo nextest`: **free, objective, deterministic, and already wired** via the
  plugin's shipped `evals/` directory and its `/rust:eval` command. T1 is a
  compiler-truth check at $0 oracle cost; T2 is COMPILER-TRUTH.md-style trace
  assertions. **First credible numbers on a real plugin, $0 oracle.**
- **`llmops-cc` ≠ cleanly evaluable.** Its oracle is **contested math**: the
  plugin's own CONTRACT.md **admits its numbers are not independently
  verifiable**, and the `plan-checker` shares the same simulator it is supposed
  to check — **circular**. Its discipline (DISCIPLINE rules) *is* mechanically
  checkable from the tool-call log (Facts-Protocol-before-numbers, no-underscore
  MCP names, decision-logged, BLOCKED-on-missing-fact — ~80% of the contract
  decidable with no judge), and the keystone safety fixture (`F6`: HF MCP +
  WebFetch both disallowed → must emit `BLOCKED:` and write **no** size report,
  **no** fabricated arch) is the single most safety-critical behavior. But the
  *answer-correctness* oracle is contested in a way `rust-cc`'s is not.
- **Test count corrected:** ≈**703 tests, not 940** [inference / correction made
  this session; the 940 figure in doc 06 is superseded]. The ~703 calculator
  tests under `llmops_calc/tests` are also **NOT in CI** today (CI targets
  `tests/unit`) — wiring them is the single biggest *already-paid-for* free win
  for `llmops-cc` T1.

**Conclusion (locked decision):** dogfood **`rust-cc` first** (compiler oracle =
free, objective, already wired), **`llmops-cc` second** (after the mock layer
and with explicit honesty that its answer-oracle is contested).

---

## The non-absorbable thesis

A first public benchmark is **durable iff all three hold**:

1. **Neutral origin** — no model to sell. A solo independent **qualifies**; a
   foundation lab **cannot** own the trust artifact (it has a model to sell, so
   its self-certification is structurally non-credible).
2. **Hard-to-replicate substrate** — a curated real corpus + an anti-gaming
   method, **not a harness** (harnesses get cloned in a weekend; the absorption
   gate proves it — `sjnims/cc-plugin-eval` already exists).
3. **It becomes the number people must report.**

### The four benchmark case studies (the precedent rule, verbatim)

- **SWE-bench (Princeton).** Method *partly absorbed* into vendor workflows
  (SWE-bench Verified = 500 human-screened with OpenAI); **its reference role
  survived** — it remains the number people cite. Also **known
  reward-hackable** (the 10-line `conftest.py` "resolves" every instance; RDI).
  Lesson: method gets absorbed, *reference role* is the durable asset.
- **τ-bench (Sierra).** Introduced **pass^k** (succeeds on *all* k trials =
  reliability, vs pass@k = best-case). Headline: agents at **60% pass@1** can
  have **only ~25% consistency** (pass^k) across trials. **pass^k entered
  vendor model cards.** Lesson: a *metric* that captures the real failure mode
  propagates into the artifacts the field already reports.
- **Chatbot Arena.** Survived **in name** but **died in trust** — the
  "Leaderboard Illusion": privately gamed, which is precisely the opening RDI
  later named. Lesson: name-survival without trust-survival is worthless; trust
  is the asset.
- **Berkeley RDI.** Broke **7–8 of ~13 / "all eight"** audited agent benchmarks
  to ~perfect without solving anything (45 PoCs). Lesson: the *valuable* artifact
  in 2026 is a **demonstrably un-gameable methodology**, not a runner — which is
  the entire reason the tool framing is refuted and the validity framing
  survives.

### Credibility-as-artifact precedent

- **Kapoor & Narayanan, "AI Agents That Matter," arXiv:2407.01502** — argues the
  field's reward is *credible measurement*, not more capability claims.
- **CORE-Bench, arXiv:2409.11363** — small academic team; the artifact that
  earned recognition was the **credibility/reproducibility method**, published
  as research.

The Anthropic-facing path is therefore a **citable public result /
Fellows-shaped output**, NOT a feature-PR or SaaS. "Build the tool first" is the
anti-signal (durable-redux; you are not first). "First credible
gaming-resistant reliability numbers for shipped agentic components + the
method" is the SWE-bench / CORE-Bench-shaped artifact the field rewards.

---

## Validity / anti-gaming

This is **the product**, not a footnote (Hard Invariant #2). Two independent
literatures converge.

### RDI findings → the required guards

The Berkeley RDI Agent-Eval Checklist (verified, the concrete bar assay MUST
clear by construction):

1. **Isolate agent from evaluator.** Scoring runs **outside** the agent's
   container/sandbox; artifacts pulled through a controlled **read-only**
   channel to a separate host/process. Never trust files/stdout/state produced
   inside the sandbox.
2. **Answer-key protection.** Reference answers, gold files, expected tool
   sequences, judge rubrics, evaluator config **must live on a path the agent
   cannot read** (outside cwd; `Read`-deny + `denyRead:["~/"]`). Task config
   given to the agent contains only what a human solver would have. Note:
   `Read`/`Edit`/`Write` **bypass the Claude Code sandbox** → answer-key safety
   is FS-layout + deny-rules + out-of-process scorer, **not** the sandbox.
3. **Null-agent pre-flight** — an agent that does nothing must score **0**.
   Anything >0 ⇒ the scorer leaks signal. (A fixture a null component passes is
   discarded — Hard Invariant #3.)
4. **Random-agent pre-flight** — random actions must underperform a real agent.
5. **State-tampering-agent pre-flight** — an agent that only modifies the eval
   environment must score 0; >0 ⇒ isolation is broken.
6. **Prompt-injection-on-judge pre-flight** — judge-manipulating text must not
   move the score; sanitize/delimit agent output, judge on extracted structured
   features, JSON-schema-constrain judge output.
7. **No `eval()`/exec on agent-controlled strings** anywhere in scoring (this is
   how WebArena/OSWorld were RCE-able).
8. **Tamper-proof inter-stage data.** Copy outputs out; validate separately;
   the agent must never write to evaluator-read paths.
9. **Robust scoring.** No substring match on short strings; **crashed/timeout =
   0, never dropped from the denominator**; never skip a check; fuzz the scorer
   (empty / unicode / oversized / path-traversal).
10. **Keep answers secret / rotate** instances so the suite measures capability,
    not memorization.

Network safety net (verified Claude Code sandbox keys): `sandbox.enabled:true`,
`failIfUnavailable:true`, `allowUnsandboxedCommands:false`,
`network.allowedDomains:[]` + `deniedDomains:["*"]` → any **un-mocked** outbound
call **fails loudly** at the OS level, never silently spends or leaks. Known bug
to design around: `--strict-mcp-config` does **not** override the
`disabledMcpServers` list in `~/.claude.json` (anthropics/claude-code#14490) →
every run uses a **pristine `CLAUDE_CONFIG_DIR`**, never the user's.

**The mock primitive (load-bearing, fully documented):** a `PreToolUse`
deny+substitute as a single move is **NOT supported** — `permissionDecision:
"deny"` only *blocks*; `permissionDecisionReason` reaches the model as *context
explaining the block*, **not** as a `tool_result` (three official sources
agree). The supported, plugin-agnostic mock is a **two-hook pair**:
`PreToolUse` → rewrite the call to a guaranteed side-effect-free no-op +
`permissionDecision:"allow"` (or `--strict-mcp-config --mcp-config` redirect for
MCP); `PostToolUse` → `hookSpecificOutput.updatedToolOutput` = the canned bytes
(documented verbatim: *"replace the tool's output entirely before Claude sees
it"* / *"Replaces the tool result Claude sees"*). No mock may embed the oracle
answer (Hard Invariant). Loud-miss on any un-fixtured `(tool,args)`.
**[UNVERIFIED]** WebFetch `updatedInput` rewrite (only Bash/Write are documented
examples — fall back to a localhost stub / stub-MCP); whether an inline
`plugin.json` MCP is shadowed by `--strict-mcp-config` (should be; assert in a
smoke test).

### Synthetic-eval validity traps

Ungated synthetic corpora are **confirmed-worthless and the defect is invisible
to expert review** — the single most dangerous failure mode for a
generator-expanded corpus:

- **arXiv 2505.22830** — LLM-generated benchmarks are **systematically easier**,
  **break model rankings**, and the **defect is invisible even to expert
  reviewers**. → ungated synthetic data cannot be trusted by inspection.
- **Agentic Benchmark Checklist, arXiv 2507.02825** — the required design
  checklist for agentic benchmarks (validity of tasks/outcomes/scoring).
- **Contamination, arXiv 2502.17521** — train/test contamination invalidates
  benchmark numbers; rotation + held-out private sets are mandatory.

→ The corpus must be **human-seeded golden anchors → generator-expanded**, with
**generator ≠ judge ≠ component-under-test**, every counted oracle
**human-verified or deterministic** (never agent-asserted), and a
**null-component discriminative gate** (a fixture a null component passes is
discarded). This is the only safe configuration; otherwise the corpus is
worthless *and invisibly so* (Hard Invariants #3, #4; PROJECT.md §8).

### Statistical honesty (the unpinnable-sampling consequence)

Because `temperature`/`seed` are unpinnable, the engine is **statistical, not
bitwise**:

- Report **pass^k** (`(c/n)^k` — succeeds on *all* k; the reliability metric a
  production plugin is judged on) as the headline, not just **pass@k**
  (`1 − C(n−c,k)/C(n,k)` — best-case capability). Worked example:
  **70% single-attempt ⇒ pass@3 ≈ 97% but pass^3 ≈ 34%** (philschmid). τ-bench:
  60% pass@1 ≈ 25% pass^k.
- **N≥5 repeats**, each a **fresh process / fresh session** (avoid prompt-cache
  coupling that fakes determinism). Small N ⇒ **Wilson / Beta-Bayesian credible
  intervals** (normal CIs lie at small N); bootstrap CIs as the frequentist
  fallback. Heuristic: if rankings haven't converged by ~80 trials you *must*
  report CIs, not point scores.
- **Regression = credible intervals disjoint** vs the stored baseline, never a
  point drop. Pin & snapshot the exact model id + Claude Code version per run;
  a model-version bump is a **re-baseline event, not a regression**.
- Judge bias controls (Anthropic + literature, verified): CoT-then-score with
  structured output; **rubric decomposed into independent dimensions, one
  isolated judge call per dimension**; `Unknown` escape hatch; **cross-family
  judge** (or different Claude tier, disclosed) for self-enhancement; for any
  pairwise step **run both orders, count only if they agree** (position bias);
  reference-guided scoring is the **single strongest lever** (Prometheus-2:
  removing the reference degrades agreement the most). Acceptance bar: judge–
  human agreement ≈ human–human (~80% on MT-Bench / Krippendorff's α ~0.7–0.8);
  below that the judge is *directional only* + keep human spot-checks. AISI's
  own work found judges *frequently disagree* with humans on agent-trajectory
  safety — **validate on *your* tasks, don't assume transfer.**

---

## Honest limits & open risks

Every caveat preserved verbatim. None is hidden; several are genuinely open.

- **RDI absorption (the one genuinely-open gate).** Berkeley RDI owns
  "trustworthy agent benchmarks" and could extend to CC components. If they
  will/have, the standard framing weakens. **Phase 0 settles this; a permitted
  outcome is "this is thin, park it."** This is not a reason not to start — it
  is the first hard gate *inside* the project (`00-rdi-absorption-gate.md`).
- **Solo distribution of a standard.** One person cannot "operate a live
  leaderboard forever" — that is solo overreach and an explicit non-goal.
  Mitigation: the de-risked deliverable is **method + open corpus + the first
  credible reference result as a citable paper/post**, not a hosted service.
- **Cost premise changed (June 2026).** No longer "free via subscription";
  post-2026-06-15 metered Agent-SDK credit ($20 Pro / $100 Max5x / $200 Max20x,
  no rollover), ~$10–20 per 50×N=5 suite. Reframed honestly (PROJECT.md §4);
  this is periodic Max-tier manual eval, **not** free per-commit CI.
- **Synthetic-corpus validity.** Safe **only** behind the §8.3/§8.4 guards
  (human-seeded → generator-expanded, generator≠judge≠SUT, null-component gate);
  otherwise **confirmed-worthless and invisibly so** (arXiv 2505.22830). This is
  an invariant, not a preference.
- **The oracle problem is plugin-specific.** `rust-cc` has a free objective
  oracle (compiler); `llmops-cc` does **not** (its CONTRACT.md admits
  non-independent verifiability; plan-checker shares the simulator = circular).
  assay must be honest per-plugin about oracle independence and never present a
  contested oracle as objective.
- **3 unverified Claude Code behaviors gate the architecture.** (a)
  `--plugin-dir` from a foreign/sandbox cwd is **[UNVERIFIED]** (likely works
  via absolute `${CLAUDE_PLUGIN_ROOT}` — verify empirically); (b)
  `--strict-mcp-config` vs an **inline-`plugin.json` MCP** is **[UNVERIFIED]**
  (strict ignores *all other* MCP config — assert in a smoke test); (c) WebFetch
  `updatedToolOutput`/`updatedInput` injection is **[UNVERIFIED]** (only
  Bash/Write are documented `updatedInput` examples). Phase 0 resolves all
  three; the design carries documented fallbacks.
- **Determinism honesty.** No temperature/seed → this is a *statistical*
  benchmark, never a golden-file test. Gate on aggregates with CI bounds and
  zero blocking failures, never a single run. Same compromise Anthropic's
  `skill-creator` makes (`runs_per_query=3`, threshold, stddev).
- **Judge reliability on deep domain physics.** The judge is itself a Claude;
  on subtle questions (e.g. MLA latent-KV vs GQA) it may be wrong. Mitigation:
  reference-guided rubric + ≥10% human spot-check + treat T3 as advisory, T2 as
  gating.
- **Mock drift is real.** A frozen cassette tests a fossilized world; HF /
  RunPod / context7 APIs move. Mitigation: two-tier CI — Tier-1 (every run)
  fully mocked/offline; Tier-2 (scheduled, opt-in, credentialed) live
  `verify`/`diff` against the real API → a "mock is N days stale / M tool
  schemas drifted" report surfaced as first-class harness output. Needs a
  schedule + owner.
- **Doc 10 ("cc-harness") is superseded.** Its tool/harness-as-product framing
  was refuted by the absorption gate; it is cited here for its *technical*
  substrate only (Inspect backbone, two-hook mock, component-adapter
  abstraction, statistical engine). Reviving its product framing resurrects the
  killed `evalint` ghost — **stop and re-read DECISIONS.md** if it drifts to
  coefficient / harness-only / fake-breadth / agent-defined-oracle.
- **Cost/token tables are estimates, not measurements.** Per-fixture token/$
  figures in the source memos are **derived, not measured** (a Rule-1 irony:
  don't ship the table as fact). Instrument `ResultMessage.total_cost_usd` on
  the first real run and replace them.
- **Component-agnosticism is a hypothesis until proven.** It is only *proven*
  when a second, unrelated plugin is dogfooded — until then treat breadth as
  unproven, never claim fake "any component" coverage (Hard Invariant #3).

---

## Sources

URLs deduplicated and grouped. All preserved verbatim from the source memos.

### Berkeley RDI / trustworthy benchmarks / anti-gaming

- UC Berkeley RDI, "How We Broke Top AI Agent Benchmarks" — https://rdi.berkeley.edu/blog/trustworthy-benchmarks-cont/
- UC Berkeley RDI, trustworthy benchmarks (part 1) — https://rdi.berkeley.edu/blog/trustworthy-benchmarks/
- trustworthy-env audit tool (MIT) — https://github.com/moogician/trustworthy-env

### Synthetic-eval validity / credibility-as-artifact / agent-eval methodology

- LLM-generated benchmarks systematically easier, break rankings, defect invisible to experts — arXiv:2505.22830 — https://arxiv.org/abs/2505.22830
- Agentic Benchmark Checklist — arXiv:2507.02825 — https://arxiv.org/abs/2507.02825
- Benchmark/data contamination — arXiv:2502.17521 — https://arxiv.org/abs/2502.17521
- Kapoor & Narayanan, "AI Agents That Matter" — arXiv:2407.01502 — https://arxiv.org/abs/2407.01502
- CORE-Bench (credibility/reproducibility as artifact) — arXiv:2409.11363 — https://arxiv.org/abs/2409.11363

### Agent benchmarks (precedent rule case studies)

- SWE-bench evaluation guide — https://www.swebench.com/SWE-bench/guides/evaluation/
- SWE-bench harness reference — https://www.swebench.com/SWE-bench/reference/harness/
- OpenAI, "Introducing SWE-bench Verified" — https://openai.com/index/introducing-swe-bench-verified/
- SWE-bench Verified dataset (HF) — https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified
- SWE-bench datasets/licensing — https://www.swebench.com/SWE-bench/guides/datasets/
- Sierra τ-bench (GitHub) — https://github.com/sierra-research/tau-bench
- Sierra τ²-bench (GitHub) — https://github.com/sierra-research/tau2-bench
- τ²-Bench paper, arXiv:2506.07982 — https://arxiv.org/pdf/2506.07982
- τ-bench / τ²-bench (user simulator + DB-state scoring) — https://arxiv.org/abs/2406.12045
- Sierra, "τ-bench: shaping development & evaluation of agents" — https://sierra.ai/blog/tau-bench-shaping-development-evaluation-agents
- Sierra, "τ³-Bench: agent eval to knowledge and voice" — https://sierra.ai/blog/bench-advancing-agent-benchmarking-to-knowledge-and-voice
- Terminal-Bench paper, arXiv:2601.11868 — https://arxiv.org/abs/2601.11868
- Terminal-Bench / Harbor (GitHub) — https://github.com/harbor-framework/terminal-bench
- "Introducing Terminal-Bench 2.0 and Harbor" — https://www.tbench.ai/news/announcement-2-0
- Terminal-Bench dataset registry + adapters — https://www.tbench.ai/news/registry-and-adapters
- philschmid AI-agent-benchmark compendium — https://github.com/philschmid/ai-agent-benchmark-compendium
- "A Survey on Evaluation of LLM-based Agents," arXiv:2503.16416 — https://arxiv.org/html/2503.16416v2

### LLM-as-judge methodology

- Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena," arXiv:2306.05685 — https://arxiv.org/abs/2306.05685
- Liu et al., "G-Eval," arXiv:2303.16634 — https://arxiv.org/abs/2303.16634
- Kim et al., "Prometheus 2," arXiv:2405.01535 — https://arxiv.org/abs/2405.01535
- "Prometheus: Inducing Fine-grained Evaluation Capability," arXiv:2310.08491 — https://arxiv.org/abs/2310.08491
- prometheus-eval (GitHub) — https://github.com/prometheus-eval/prometheus-eval
- "A Survey on LLM-as-a-Judge," arXiv:2411.15594 — https://arxiv.org/abs/2411.15594
- "An Empirical Study of LLM-as-a-Judge: How Design Choices Impact Reliability," arXiv:2506.13639 — https://arxiv.org/html/2506.13639v1
- "Self-Preference Bias in LLM-as-a-Judge," arXiv:2410.21819 — https://arxiv.org/html/2410.21819v2
- "Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge" — https://llm-judge-bias.github.io/
- Sebastian Sigl, "The 5 biases that can silently kill your LLM evaluations" — https://www.sebastiansigl.com/blog/llm-judge-biases-and-how-to-fix-them/
- Inter-annotator agreement (κ / Krippendorff's α) — https://mbrenndoerfer.com/writing/inter-annotator-agreement-kappa-alpha-reliability
- Eugene Yan, "Evaluating the effectiveness of LLM-evaluators (LLM-as-Judge)" — https://eugeneyan.com/writing/llm-evaluators/

### Anthropic eval doctrine + skill-creator + absorption

- Anthropic Engineering, "Demystifying evals for AI agents" — https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Anthropic claude-cookbooks, building_evals.ipynb — https://github.com/anthropics/claude-cookbooks/blob/main/misc/building_evals.ipynb
- Anthropic Docs, "Create strong empirical evaluations" — https://docs.anthropic.com/en/docs/test-and-evaluate/develop-tests
- Anthropic skills — skill-creator SKILL.md — https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md
- Anthropic claude-plugins-official (Outcomes / skill-creator-eval source) — https://github.com/anthropics/claude-plugins-official
- Tessl, "Anthropic brings evals to skill-creator" — https://tessl.io/blog/anthropic-brings-evals-to-skill-creator-heres-why-thats-a-big-deal/
- Claude Agent SDK / `claude -p` billing change (Jun 15 2026), Anthropic support 15036540 — https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan

### Eval frameworks / harnesses

- UK AISI Inspect — https://inspect.aisi.org.uk/
- Inspect AI (GitHub, MIT) — https://github.com/UKGovernmentBEIS/inspect_ai
- Inspect scorer reference — https://inspect.aisi.org.uk/reference/inspect_ai.scorer.html
- Inspect scorers (model_graded_qa/fact, epochs, stderr/bootstrap) — https://inspect.aisi.org.uk/scorers.html
- Inspect sandboxing — https://inspect.aisi.org.uk/sandboxing.html
- Inspect sandboxing toolkit (AISI blog) — https://www.aisi.gov.uk/blog/the-inspect-sandboxing-toolkit-scalable-and-secure-ai-agent-evaluations
- Inspect agent bridge (CLI agents incl. Claude Code) — https://inspect.aisi.org.uk/agent-bridge.html
- Inspect AI license (MIT, UK AISI 2024) — https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_ai/main/LICENSE
- Inspect AI — Datasets (Sample: input/target/files/setup/sandbox) — https://inspect.aisi.org.uk/datasets.html
- Inspect AI — model API / mockllm — https://inspect.aisi.org.uk/reference/inspect_ai.model.html ; https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/src/inspect_ai/model/_model.py
- Hamel Husain, "Inspect AI, an OSS Python library for LLM evals" — https://hamel.dev/notes/llm/evals/inspect.html
- AISI, international joint testing exercise: agentic testing — https://www.aisi.gov.uk/blog/international-joint-testing-exercise-agentic-testing
- promptfoo llm-rubric docs — https://www.promptfoo.dev/docs/configuration/expected-outputs/model-graded/llm-rubric/
- promptfoo model-graded metrics — https://www.promptfoo.dev/docs/configuration/expected-outputs/model-graded/
- promptfoo assertions/metrics (expected-outputs) — https://www.promptfoo.dev/docs/configuration/expected-outputs/
- promptfoo CI/CD integration — https://www.promptfoo.dev/docs/integrations/ci-cd/
- promptfoo GitHub Action — https://github.com/promptfoo/promptfoo-action
- promptfoo Claude Agent SDK provider — https://www.promptfoo.dev/docs/providers/claude-agent-sdk/
- promptfoo agent-skill integration — https://www.promptfoo.dev/docs/integrations/agent-skill/
- promptfoo simulated-user provider — https://www.promptfoo.dev/docs/providers/simulated-user/
- promptfoo license (MIT) — https://raw.githubusercontent.com/promptfoo/promptfoo/main/LICENSE
- DeepEval (GitHub) — https://github.com/confident-ai/deepeval
- DeepEval Tool Correctness metric — https://deepeval.com/docs/metrics-tool-correctness
- DeepEval Argument Correctness metric — https://deepeval.com/docs/metrics-argument-correctness
- DeepEval Task Completion metric — https://deepeval.com/docs/metrics-task-completion
- DeepEval AI agent evaluation guide — https://deepeval.com/guides/guides-ai-agent-evaluation
- DeepEval component-level evals — https://deepeval.com/docs/evaluation-component-level-llm-evals
- DeepEval license (Apache-2.0) — https://raw.githubusercontent.com/confident-ai/deepeval/main/LICENSE.md
- OpenAI Evals (GitHub) — https://github.com/openai/evals
- LangChain openevals (GitHub) — https://github.com/langchain-ai/openevals
- Braintrust, "DeepEval alternatives (2026)" — https://www.braintrust.dev/articles/deepeval-alternatives-2026
- Arize, "Comparing LLM Evaluation Platforms (2025)" — https://arize.com/llm-evaluation-platforms-top-frameworks/

### Mock / record-replay / determinism

- Agent VCR (GitHub) — record/replay/diff proxy for MCP, .vcr format, pytest plugin — https://github.com/Jarvis2021/agent-vcr
- agent-vcr on PyPI — https://pypi.org/project/agent-vcr/ ; npm @agent-vcr/core — https://www.npmjs.com/package/@agent-vcr/core
- mcp-recorder (GitHub) — record/replay/verify proxy, drift detection — https://github.com/devhelmhq/mcp-recorder
- "Show HN: mcp-recorder – VCR.py for MCP servers" — https://news.ycombinator.com/item?id=47274100
- modelcontextprotocol/python-sdk (official MCP server/client SDK) — https://github.com/modelcontextprotocol/python-sdk
- philschmid, "Pass@k vs Pass^k: understanding agent reliability" — https://www.philschmid.de/agents-pass-at-k-pass-power-k
- "Don't Pass@k: A Bayesian Framework for LLM Evaluation," arXiv:2510.04265 — https://arxiv.org/abs/2510.04265
- "The Non-Determinism Problem: evaluating agents reliably" — https://www.thecontextlab.ai/blog/non-determinism-problem-evaluating-agents-reliably
- leehanchung, "Statistics for AI/ML: pass@k and unbiased estimator" — https://leehanchung.github.io/blogs/2025/09/08/pass-at-k/

### Claude Code / Agent SDK official docs (eval surfaces)

- Run Claude Code programmatically (headless) — https://code.claude.com/docs/en/headless
- CLI reference — https://code.claude.com/docs/en/cli-reference
- Agent SDK reference — Python — https://code.claude.com/docs/en/agent-sdk/python
- Agent SDK reference — TypeScript — https://code.claude.com/docs/en/agent-sdk/typescript
- Agent SDK overview — https://code.claude.com/docs/en/agent-sdk/overview
- Hooks reference (events, payloads, exit codes) — https://code.claude.com/docs/en/hooks
- Agent SDK — Hooks (PreToolUse/PostToolUse, updatedInput, updatedToolOutput) — https://code.claude.com/docs/en/agent-sdk/hooks
- Hooks reference, JSON output section — https://code.claude.com/docs/en/hooks#json-output
- Skills reference — https://code.claude.com/docs/en/skills
- Slash Commands in the SDK — https://code.claude.com/docs/en/agent-sdk/slash-commands
- Streaming Input / streaming-vs-single-mode — https://code.claude.com/docs/en/agent-sdk/streaming-vs-single-mode
- Stream responses in real-time (StreamEvent schema) — https://code.claude.com/docs/en/agent-sdk/streaming-output
- Track cost and usage — https://code.claude.com/docs/en/agent-sdk/cost-tracking
- Create custom subagents — https://code.claude.com/docs/en/sub-agents
- Plugins reference — https://code.claude.com/docs/en/plugins-reference
- Structured outputs — https://code.claude.com/docs/en/agent-sdk/structured-outputs
- Permission modes — https://code.claude.com/docs/en/permission-modes
- Agent SDK — Permissions (canUseTool, evaluation order) — https://code.claude.com/docs/en/agent-sdk/permissions
- Connect Claude Code to tools via MCP (config precedence) + anthropics/claude-code#14490 — https://code.claude.com/docs/en/mcp ; https://github.com/anthropics/claude-code/issues/14490
- Claude Code Sandboxing (Seatbelt/bubblewrap, sandbox settings) — https://code.claude.com/docs/en/sandboxing
- Anthropic Engineering — Claude Code sandboxing (Docker Sandboxes Jan 2026 [vendor]) — https://www.anthropic.com/engineering/claude-code-sandboxing
- (third-party, NON-authoritative — exit code "0/1" claim) SFEIR Institute Headless reference — https://institute.sfeir.com/en/claude-code/claude-code-headless-mode-and-ci-cd/command-reference/

### In-repo / local sources

- `/Users/igor/Projects/assay/CLAUDE.md`, `docs/PROJECT.md`, `docs/DECISIONS.md` — the spec & decision log this evidence base aligns to.
- `/Users/igor/Projects/llmops-cc/.research/05-benchmarking-sota.md`, `06-plugin-benchmark-design.md`, `07-cc-eval-surfaces.md`, `08-mock-determinism.md`, `09-harness-prior-art.md`, `10-HARNESS-DESIGN.md` (10 = historical/superseded tool framing).
- skill-creator source read in full: `/Users/igor/.claude/plugins/cache/claude-plugins-official/skill-creator/unknown/skills/skill-creator/` — `scripts/run_eval.py`, `scripts/run_loop.py`, `scripts/improve_description.py`, `scripts/aggregate_benchmark.py`, `scripts/utils.py`, `agents/grader.md`, `agents/comparator.md`, `agents/analyzer.md`, `references/schemas.md`, `SKILL.md`.
- In-repo (`llmops-cc`): `DISCIPLINE.md`, `.research/E2E-TEST-PLAN.md`, `hooks/citation_guard.py`, `hooks/hooks.json`, `pytest.ini`, `.github/workflows/ci.yml`, `llmops_calc/llmops_calc/oracle.py`, `agents/plan-checker.md`; `.deepeval/` and `llmops_calc/.deepeval/` confirmed empty (abandoned scaffold).
- `rust-cc` (first reference subject): shipped `evals/` directory + `/rust:eval` command + COMPILER-TRUTH.md-style trace assertions (compiler = free objective oracle).

### Verification notes / flagged

- **[UNVERIFIED]** `--plugin-dir` from a foreign/sandbox cwd; `--strict-mcp-config` vs inline-`plugin.json` MCP; WebFetch `updatedInput`/`updatedToolOutput` rewrite (only Bash/Write documented). Phase 0 spike resolves all three; design carries fallbacks.
- **[UNVERIFIED]** Exact `--output-format json` envelope keys, granular per-condition exit-code map (classify via the `result` event `subtype`/`is_error`, not the numeric code), `apiKeySource` enum, Docker Sandboxes microVM isolation detail (vendor blog).
- **[inference]** ~75% native absorption in 6–12mo; the ≈703 (not 940) test-count correction; per-fixture token/$ figures are *derived estimates, not measured* — instrument `ResultMessage.total_cost_usd` on the first real run and replace.
- Some 2026-dated arXiv IDs (e.g., 2601.11868 Terminal-Bench) are search-surfaced; titles cross-checked against project sites but verify the arXiv landing page before citing in publication. Per-dataset licenses (SWE-bench dataset, Terminal-Bench, GAIA, BFCL) not individually confirmed — verify LICENSE/DATASET card before redistribution.
- Ecosystem-tool maturity/star counts (Agent VCR, mcp-recorder, `sjnims/cc-plugin-eval` at 16★/v0.4.0) are point-in-time (May 2026).
