# Market-Pain Research & Strategic Conclusion — 2026-05-18

> Standalone research record. Goal: find a REAL unsolved pain in AI engineering
> (wanted by many, built by none, or solved badly) to anchor / refocus the project.
> Method: 4 non-overlapping background research agents (eval / observability /
> memory / frontier+meta), each blind to the others, mandated to demand hard
> evidence (reaction counts, thread sizes, "we built our own", tool graveyards)
> and to be skeptical; plus quantitative GitHub-MCP issue mining. Honesty over hype.

---

## 0. TL;DR

All four independent research fronts converged — without knowing about each
other — on a single root pain:

> **AI engineers cannot TRUST, REPRODUCE, or ATTRIBUTE the behavior of
> non-deterministic agent systems. The entire tooling industry is optimized for
> COLLECTING data (traces, dashboards, eval-runners) instead of ANSWERING the
> question: "did this change actually help, did something regress, and why?"**

Non-determinism is the root cause that makes every downstream pain
(skill attribution, memory diagnosis, regression detection, "why did it fail")
hard. The industry evaluates agents single-run, as if they were deterministic.
That gap is the entry point.

**Recommendation:** do NOT start a new project and do NOT discard `assay`.
**Refocus `assay`'s core** from "Claude-Code-specific trust-layer" →
**"non-determinism-native, vendor-neutral eval/regression primitive"**, with
CC-components + skill-lift attribution as the *first vertical* (not the product
boundary). Preserve the self-audit moat. Gate the rework behind a 1-week
falsification study.

---

## 1. Convergent evidence by domain

### Practitioner consensus (meta)
- **#1 named pain in AI engineering = evaluation**, specifically *building eval
  sets via error analysis* and *trusting the numbers* — NOT the eval runner.
  Sources: 2025 State of AI Engineering Survey (Amplify/PromptLayer); Hamel
  Husain & Shreya Shankar (evals-faq, "error analysis is your moat", "the #1 new
  skill"); Chip Huyen (*AI Engineering*, 2025); Bessemer State of AI 2025.
- Eval **runners are a red ocean** — Langfuse 27k★, Opik 19k★, Phoenix 9.7k★,
  deepeval, promptfoo, Braintrust, all actively maintained. **Do not build
  another runner/framework/dashboard.**

### Eval & testing
- HN "AGENTS.md outperforms skills in our agent evals" — **524 pts, 196 comments**;
  top comment: *"Non-falsifiable and non-deterministic results. All of this stuff
  is (at best) anecdotes and vibes presented as science."* (HN 46809708, 2026-01).
- SkillsBench (arXiv, Anthropic/Google/OpenAI authors, Feb 2026): existing
  benchmarks measure "how well model does task X", **not "how much does Skill Y
  improve task X"**; skill efficacy is confounded by the harness.
- deepeval #929 LLM-as-judge brittleness — OPEN since 2024-08, 21 months.
- `openai/evals` — 200 open issues, de-facto abandoned as a usable framework.
- Anthropic Eng "Demystifying evals for AI agents" (2026-01-09): agent eval is
  "still nascent"; the hard part is eval-task design, not infrastructure.
- Community standard known (≥5 trials, pass@k / pass^k; single-run 60% can drop
  to 25% under 8-run consistency) but **no OSS tool makes non-determinism a
  first-class CI primitive** — everyone hand-rolls retry loops.
- **Skills/subagent-eval sub-question (Igor's original "eval for skills"):**
  sharpest *fresh* (~4-month-old) badly-solved wedge — incumbents treat a skill
  as just-another-prompt, offer binary with/without, ignore (a) marginal-lift
  net of tokens, (b) "5–10% it won't even invoke the skill" retrieval failure,
  (c) harness confound, (d) cost-adjusted scoring. Caveat: niche + first-party
  absorption risk → good as a *vertical/demo*, not the whole product.

### Observability & reliability
- Trace *collection* = commodity (every incumbent + OTel). Unmet pain =
  *explanation*: "show me the ONE step where the good run and the bad run forked."
- Anthropic Eng (multi-agent research system): *"users would report agents 'not
  finding obvious information,' but we couldn't see why."* — a frontier lab
  admitting its trace UI didn't answer "why".
- Agent-issue reproduction: **50/201 reproduced, ~500 person-hours** (arXiv
  2505.20749) — LLM nondeterminism + volatile external state; no dominant OSS
  deterministic agent-trajectory replay.
- Silent prompt/model regressions: GPT-4o→4.1 dropped prompt-injection
  resistance 94%→71% (Promptfoo); "you edit a string, find out 3 days later."
- LangChain State of Agent Engineering: observability adoption **89%** vs evals
  **52%**; 60% cite lack of *why*-visibility as the #1 incident bottleneck.
- LangSmith "Polly" + Fetch (Dec 2025) moving into LLM-assisted root-cause —
  but vendor-locked, not replay/distribution-native → defensible seam =
  vendor-neutral + local-first + replay-capable.

### Memory / context / retrieval
- Memory **stores** are VC-saturated (mem0/Zep/Letta) — do NOT build another.
- Unmet pain = *can you measure/diagnose whether memory works*:
  - mem0 #4573: **97.8% junk** in a 32-day prod store, discovered only by a
    manual 8-batch audit; author: *"I pulled mem0 out within a few days."*
  - mem0 #2800: published LoCoMo scores **not reproducible locally** — 24
    reactions, 25 comments, open ~10 months.
  - Letta #3115: *"absence of standardized benchmarks is one of the biggest gaps
    in agent memory right now"* — and existing ones (LoCoMo/LongMemEval) are
    explicitly **obsolete** (Hindsight, 2026-03; 64% wrong answers accepted).
  - Letta benchmark: a plain *filesystem* (74.0% LoCoMo) beat Mem0's graph
    variant (68.5%) — "the best memory tool is a filesystem".

### Frontier-adjacent + meta
- **Karpathy: "RL environments are the key bottleneck to the next wave."**
  Epoch AI: "verifier quality / reward-hacking iteration is the #1 bottleneck."
  The Information: Anthropic reportedly discussed **>$1B on RL environments**.
  → No standalone OSS tool QAs verifier/reward quality (only env *libraries*
  like PrimeIntellect/verifiers exist).
- DSPy/GEPA: 34.5k★ but top HN thread is literally *"If DSPy is so great, why
  isn't anyone using it?"* (227 pts) — academically loud, practically stalled.
  **Do not build a prompt optimizer.**

### GitHub hard-signal mining (own, MCP)
- deepeval (most popular OSS eval lib): top OPEN issues are 1–2-year-old ignored
  complaints about **forced cloud-funnel + default telemetry even in sensitive
  envs** (#1417, #1419, #769) + LLM-judge brittleness (#929). Enterprise users
  actively resent it → **local-first / zero-telemetry is a positioning weapon.**
- `anthropics/claude-code#6235` (AGENTS.md) — ~5,100 reactions, still OPEN: the
  canonical standardization-pain signal.

---

## 2. Decision matrix (after skeptical filtering)

| Project | Pain | Incumbent weakness (higher=better) | Solo-winnable | Anthropic-portfolio fit | Key risk |
|---|---|---|---|---|---|
| **B. Non-determinism-native regression/eval harness** (pass^k as CI primitive, statistical trajectory-diff on prompt/model/skill swap) | 5 | 5 (architectural — incumbents are single-run dashboards) | 5 | 5 | eval = red ocean → must NOT become "another runner" |
| **C. Deterministic trace record/replay + first-divergence diff** ("git for agent runs") | 5 | 4 | 4 | 5 | LangSmith Polly entering the "explanation" side |
| **A. Skill/subagent marginal-lift evaluator** (Igor's "eval for skills") | 4 | 5 (nobody measures lift net of tokens + load-reliability) | 4 | 4 | ~4-month niche; first-party absorption risk |
| D. Verifier/reward-function quality auditor (reward-hacking) | 5 | 5 | 3 | 5 | needs RL-env depth; narrow audience; weak solo feedback loop |
| E. Memory-corpus junk auditor | 5 | 4 | 5 | 3 | bound to mem0/Zep failure ecosystem |

---

## 3. Recommendation: refocus `assay` (B core + A first vertical + C primitive)

**One project: a vendor-neutral, local-first, non-determinism-native regression
& attribution harness for agents.**

- **Why this (root, not symptom):** skill-lift can't be measured honestly
  without removing run-to-run variance; regression can't be caught without a
  distribution; "why did it fail" can't be answered without deterministic
  replay. Owning the root is more defensible and more general than owning one
  symptom.
- **Why this shape:**
  1. Distributions, not points — every metric is a distribution over k runs with
     CIs; pass^k/pass@k first-class; "consistency score" by default.
  2. Trajectory-level, not output-level — semantic diff of agent *trajectories*
     (tool calls, decisions); "many correct paths" breaks naive output diff
     (cosine-sim already tried & failed).
  3. Vendor-neutral + local-first + zero-telemetry — ingest raw OTel/GenAI
     spans; a deliberate counter to the #1 GitHub resentment, not just a nicety.
  4. First vertical = skill/subagent marginal-lift — revives Igor's "eval for
     skills" as the killer demo on the loudest, freshest, contested niche.
  5. Karpathy nano-X aesthetic — one tight hackable CLI, no SaaS.
- **Why now:** LangSmith Polly (Dec 2025) already moving on "explanation" but
  vendor-locked and not distribution/replay-native; Anthropic published on
  agent-eval + non-determinism in Jan 2026 — topic hot and legitimate, no honest
  vendor-neutral statistically-rigorous harness exists yet.
- **Why Igor (solo + Anthropic portfolio):** analysis/harness tooling over data
  people already emit (read-only OTel) — no infra to host, no model to train →
  feasible solo in 1–3 months. Maximally legible to Anthropic; direct extension
  of the `assay` / agent-eval portfolio thread.

### Reconciliation with current `assay` (the live strategic fork)

`assay` already exists (Phases 1–5 implemented; pivot 2026-05-17 = "trust-layer
on agentic-component benchmarks", headline = adversarial self-audit of own
oracle). This research **validates the direction** but argues the current scope
is too narrow:

| Current `assay` | Research argues | Tension |
|---|---|---|
| Scope = Claude-Code components | Sharpest universal, incumbent-unreachable wedge = non-determinism primitive over raw OTel, vendor-neutral | CC-scope narrows audience + raises first-party absorption risk |
| Headline = oracle self-audit | Loudest daily pain = error-analysis eval-set gen + pass^k-in-CI | self-audit is a real moat but not the felt-daily pain |
| llmops-cc/rust-cc as reference | First vertical with a ready loud audience = skill-lift attribution | revives "eval for skills" as demo, not boundary |

**Net:** keep all prior work + the self-audit moat; widen the core to the
non-determinism primitive; CC-components/skill-lift become vertical #1.
This is a **one-way-ish scope decision → Igor decides, not auto-applied.**

### Honest risks
- First-party absorption of the skills vertical → keep core general/vendor-neutral.
- Eval red ocean → discipline: never "another runner/dashboard"; only the narrow
  primitive (non-determinism + trajectory-diff + replay) incumbents can't bolt on.
- LangSmith Polly → defensible position = exactly what they won't do
  (vendor-neutral, local, statistically rigorous, replay-native).
- Solo feedback loop → pick skill-lift vertical first (live contested community
  = fast signal: HN 524-pt thread, SkillsBench, multiple fresh tools).

### Validation gate BEFORE any rework (per "verify the mechanism" discipline)
**1-week fingerprint study:** take ONE public agent (a SWE-style task or a
Claude skill), run it **20× on identical input**, quantitatively show the
variance single-run evals hide, and that current tools cannot surface it.
- Large variance + incumbent blindness → thesis validated → refocus assay.
- Otherwise → kill the refocus.

---

## Appendix A — Skills-as-MCP idea: CLOSED as commoditized

The earlier idea ("MCP server that serves Anthropic Agent Skills to any agent
with strong search") was investigated separately and is a **commoditized
dead-end — do not revisit**:
- Anthropic published Agent Skills as an OPEN standard (agentskills.io,
  2025-12-18); ~32 tools read SKILL.md natively from the filesystem, no server.
- Official MCP Working Group "Skills Over MCP" + SEP-2640 + LIVE reference
  `skillsovermcp.com` (v0.4.2, 12.4k skills) — exactly this idea, on the
  standards track.
- 15+ low-traction OSS attempts; `OpenSkills` ~10k★ is the de-facto winner and
  it is NOT MCP (AGENTS.md injection). Prevailing narrative: "you don't need
  MCP, you need Skills."
- Only seam = skill *retrieval/ranking quality* — but that is a feature that
  folds into the assay skill-lift vertical, not a standalone product.

## Appendix B — Source pointers (non-exhaustive)
HN 46809708 (AGENTS.md vs skills, 524pts) · arXiv SkillsBench 2602.12670 ·
arXiv 2505.20749 (agent issue repro) · mem0 #4573 / #2800 · Letta #3115 /
#3270 · Langfuse #12873 / #9179 · Phoenix #10746 · crewAI #5817 · openai-agents
#3447 · deepeval #929 / #1417 · anthropics/claude-code #6235 ·
anthropic.com/engineering (multi-agent, demystifying-evals) · hamel.dev
evals-faq · epoch.ai state-of-rl-envs · langchain.com/state-of-agent-engineering
· skillsovermcp.com · modelcontextprotocol experimental-ext-skills (SEP-2640).
