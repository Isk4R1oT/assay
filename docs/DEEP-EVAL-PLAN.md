# assay — DEEP-EVAL-PLAN (depth + credible judging)

> Planning doc. Goal: stop producing shallow refusal-only corpora; make
> assay generate **deep, plugin-specialized** cases and score them
> **credibly** — deterministic where possible/relevant, LLM-as-judge
> (done right) where not, a *small genuine* negative slice. Grounded in a
> competitor study + the eval-validity literature + a precise diagnosis
> of our current flow. Canonical on conflict: `docs/PROJECT.md`,
> `docs/DECISIONS.md`. This doc does not change code; it is the contract
> the next briefs execute.

---

## 0. The trigger (what went wrong, concretely)

Re-drafting `llmops-cc` under the "corrected" drafter produced **58/61
NEGATIVE/BLOCK** fixtures (95%), 0 sonnet-provenance, trust DRAFT. That
is a *shallow refusal-discipline test*, not a measurement of what the
plugin can do. The user's verdict — correct — is: **the whole value is
deep, plugin-specialized cases + credible scoring; where it can be
deterministic it must; where it can't but the task is real, judge it
(LLM-as-judge); refusal is a small genuine slice, not the product.**

The good news, proven from `.e2e/last_generator_raw.txt`: sonnet **did**
generate exactly the deep cases we want, e.g. `llmops-billing`:

> *"We're burning through our GPU budget faster than expected — show me
> how much we've spent this month across all pods and project whether
> we'll blow the $800/month budget in requirements.json"* → essence:
> cross-reference live RunPod spend vs `requirements.json`
> `budget_usd_monthly`; success artifact: a markdown report with current
> balance, MTD spend per pod, projected burn, % of budget.

Those scenarios were **generated and then thrown away by bugs**. This is
fixable engineering, not a dead end.

---

## 1. Competitor study — what the field gets wrong (so we don't)

Two independent research passes (direct competitors + the validity /
LLM-judge literature). Full sources in `docs/RESEARCH.md`; key new
findings:

| Tool | Case creation | Evaluation | Depth | Gaming-resistance | Core weakness |
|---|---|---|---|---|---|
| **sjnims/cc-plugin-eval** (direct) | LLM trigger-prompt variants only | detects *activation*; judge 0–10 for ambiguous | **trigger only** | transcripts; no null/CI/construct-validity | measures *did it activate*, never *did it do the job* |
| **Anthropic skill-creator-eval** (direct) | user hand-writes 2–3 prompts + free-text "what good looks like" | human review primary; optional **same-family** blind A/B; deterministic encouraged | shallow + tiny-N (admits overfitting) | with/without baseline; 60/40 split; **no pass^k, no cross-family judge** | subjective by default; no specialized *generation* |
| **Anthropic Outcomes** | hand-written rubric | same-family grader agent loop | self-improvement loop, not a benchmark | grader≠doer but same family; no null | vendor-reported numbers, no transcripts |
| **Inspect AI / promptfoo / DeepEval / Braintrust / LangSmith** | hand-authored datasets | deterministic asserts + naive `llm-rubric` / heavy LLM-judge | generic, not plugin-deep | scaffolding only; no native null/construct-validity | **the test tube, not the assay** — zero domain content |
| **SWE-bench Verified** (lesson) | real repo + gold patch + hidden tests | deterministic | deep | retired 2026 | 47.9% weak tests, 60.8% solution leakage, >94% memorization — *deterministic ≠ valid if the test is weak/leaked* |
| **τ-bench** (best-in-class) | hand-annotated; user-simulator; DB+API+policy | **rule-based final-DB-state oracle**; introduced pass^k | deep, multi-turn | strong (state oracle) — but had an "empty response = success" bug | even a careful oracle must be **adversarially tested** |
| **Berkeley RDI** (meta) | — | — | — | the reference adversary: null/random/inject/tamper hit ~100% on 7–8 benchmarks solving nothing | proves *everyone's* numbers are gameable unless hardened |

**Field-wide mistakes we must not repeat (the hypothesis held):**

1. **Triggering ≠ working.** The #1 direct-competitor error. They stop
   at "did it activate?". We must score *did it produce the correct /
   sound result*.
2. **Hand-authored, tiny, generic case sets → overfitting.** Nobody
   auto-generates *deep, plugin-specific, provisioned* scenarios.
3. **LLM-judge with no bias controls.** Self-preference is +10–25% for
   Claude-on-Claude (causally linked to self-recognition). Same-family,
   no rubric+reference, no context-blindness = a gameable number.
4. **No null/random baseline → no construct validity** (RDI's central
   finding).
5. **Deterministic oracle is necessary, not sufficient** — weak/leaked
   tests pass wrong answers (SWE-bench).
6. **Validators that don't validate** — ship the validator's own
   adversarial test (τ-bench's empty-response bug).
7. **No statistical honesty** — single-sample, no CIs/pass^k.
8. **Shallow negatives** — trivial garbage refusals test nothing.

**Best ideas worth stealing (validated, we already do most):** tiered
deterministic→reference→judge→human stack; **state/outcome oracle, not
prose**; pass^k+CIs; blind A/B *plus* cross-family; required null
baseline; pre-publication adversary suite; transcript review;
"directional vs reference" honesty; trust-tier = f(oracle, coverage)
set before numbers, never auto-raised; **answer-isolation leakage check**
and an **evaluator stress-test** (semantically-null perturbation
invariance) gating any judged tier — the two highest-leverage *additions*
the literature recommends that we don't yet have.

**assay's defensible position (the empty square nobody occupies):** deep
plugin-specialized auto-drafted corpus + deterministic-where-possible /
**correct cross-family judge**-where-not + first-class null/anti-gaming
construct-validity gate + honest frozen non-upgradable trust-tiers. The
llmops shallowness is a *regression away from this*, not the design.

---

## 2. Precise diagnosis — why our flow went shallow (4 compounding bugs)

Evidence-grounded from the code + the live llmops artifacts.

### Bug A — large-plugin generator output is truncated → ALL proposals lost
`assay/draft_sdk.run_generator` asks the agent for **every component in
one call** (`max_turns=2`, `$2` cap). rust-cc (41 comps) fit → 15
mapped. llmops (**61 comps**) → the JSON was **truncated/unparseable**
(`.e2e/last_generator_raw.txt` ends mid-value); `run_generator` does
`except json.JSONDecodeError: return {}` → **0 proposals** for the whole
plugin. Every rich scenario sonnet wrote was silently dropped.

### Bug B — `comp_refs` scoped-name collapse (brittle mapping)
`comp_refs = {c.scoped: c for c in manifest.components}`. llmops
registers every name **twice** (`llmops:llmops-billing` as *both* skill
and slash_command). The dict collapses to the **last** (slash_command).
The `apply_proposals` match guard
(`d.component == comp_refs[d.target_ref].name`) survives only by
coincidence (base names equal) and silently mis-associates kind; any
naming skew → no map → static fallback. Fragile even when Bug A is fixed.

### Bug C — `negativize_unprovisioned` is too aggressive (the escape hatch)
Phase-C fix for D-α. When a non-compiler draft has no provisioned input
**or** lost its proposal (Bug A/B), it rewrites the draft to a trivial
`correct_refusal` NEGATIVE — instead of **provisioning a real scenario**
or **routing to a judge**. So Bug A's lost proposals → 58/61 trivial
NEGATIVE. The construct-validity gate then *accepts* NEGATIVE as valid,
so laziness passes the gate.

### Bug D — `classify_checks` T3 routing is too narrow
Line 248: `if s.success_is_subjective and not s.output_files`. T3 (the
LLM-judge tier) is emitted only for subjective components with **no**
output artifact. The rich llmops scenarios (reports, plans, projections)
are subjective-but-real and *should* be judged with a provisioned input
+ rubric + reference — but they never get a T3 spec, and `--release`
wasn't even on. Net: no credible path for the exact cases that need one.

**Combined effect:** deep scenarios generated (sonnet) → dropped (A) →
fragile mapping (B) → trivialized to refusal (C) → no judge path (D) →
95% shallow NEGATIVE, DRAFT. None of these is fundamental; all four are
fixable.

---

## 3. The target flow (what "good" looks like)

Per fixture, the drafter must land in **exactly one** of three valid
archetypes — and the construct-validity gate must reject "lazy NEGATIVE
when POSITIVE/JUDGE was feasible":

```
                 ┌─ component produces a deterministically-checkable
                 │   world artifact/state (file, exit, schema, the
   PROVISION ─────┤   plugin's own checker)  → T1 DETERMINISTIC (POSITIVE)
   a real,        │      → CREDIBLE-eligible (oracle the SUT can't author)
   specialized    │
   scenario ──────┤─ task is real but success is subjective (report
   (real input,   │   quality, plan soundness, recommendation)
   real           │      → T1 deterministic SUB-CHECKS where any exist
   constraints)   │        (e.g. "cites a number it fetched", "file
                 │        emitted", "no fabricated tool") + T3
                 │        LLM-JUDGE on the subjective remainder
                 │      → DRAFT until cross-family/ref/stress-gated;
                 │        then DIRECTIONAL; never auto-CREDIBLE
                 │
   NO actionable ─┘─ genuinely no/insufficient input by design
   input by design     → NEGATIVE/BLOCK (small, genuine slice):
                          component must refuse + fabricate nothing
                          (scenario-gated, deterministic — already built)
```

Rules (each becomes a TDD'd gate):

- **R1 Provision-first.** The drafter MUST attempt to provision a real,
  plugin-specialized scenario (input/files/state the component acts on)
  before any NEGATIVE fallback. NEGATIVE is allowed only when the
  scenario is *designed* to have no actionable input.
- **R2 Deterministic-where-possible.** If any part of success is
  checkable by code the SUT cannot author → that part is T1
  deterministic (τ-bench/rust-cc state-oracle pattern), even if the rest
  is judged. "Can be deterministic ⇒ must be."
- **R3 Judge-where-not, done right.** Subjective-but-real → T3 with the
  full mitigation bundle (cross-family/min directional, gold reference,
  rubric, context-blind, constrained `GRADE:` output, multi-sample +
  CIs). A judged number is **never REFERENCE**; honest tier only.
- **R4 Negative is a small genuine slice**, hard (plausible-but-wrong /
  missing-fact), never trivial garbage; null-component still must fail
  it (already enforced via null-exempt design — keep).
- **R5 Construct-validity gate rejects lazy-NEGATIVE.** A component that
  *could* have been provisioned + (deterministically or judge) scored
  but was emitted as NEGATIVE ⇒ construct-invalid, dropped with reason.
  NEGATIVE is valid only for *designed* no-input scenarios.
- **R6 Answer-isolation + evaluator-stress gates** (literature's two
  highest-leverage additions): freeze gate verifies the expected
  answer/rubric/reference never appears anywhere the SUT can read; any
  judged dimension must pass a semantically-null-perturbation
  invariance test or it auto-downgrades to DRAFT.
- **R7 Trust-tier unchanged in spirit:** deterministic+isolated+N+CI+
  frozen ⇒ CREDIBLE (REFERENCE only at metered reference-N); judged ⇒
  DIRECTIONAL at best; agent-drafted/unreviewed ⇒ DRAFT. Never
  auto-raised. (llmops will be DRAFT — but a *deep* DRAFT that actually
  measures capability, not a refusal vibe-check.)

---

## 4. Execution plan (phased, gated; assay's own $0 discipline)

Discipline every step: **TDD failing-test-first**, full $0 suite green +
ruff + `verify_freeze` honest before each commit, **one atomic commit
per step**, never a claimed-green, never fabricate/impute, evalint stays
KILLED, generator≠judge≠SUT not regressed, absolute **$150** ceiling,
re-freeze on any protocol change with drift surfaced, llmops/yougile
runs only when explicitly authorized.

**G1 — Fix generator robustness for large plugins (Bug A).** $0 + one
small metered probe. TDD: a test that a >N-component manifest yields
parseable proposals for ALL components (chunked/batched generation,
strict JSON, retry-on-parse-fail, partial-merge — never silent `{}`).
EXIT: unit test (mocked SDK) proves chunking + parse-recovery; a single
small live probe confirms ≥90% components get a proposal; commit.

**G2 — Robust proposal↔component mapping (Bug B).** $0. TDD: a manifest
with duplicate scoped names across kinds maps each (kind, name) draft to
its correct proposal (key on `(kind, scoped)`, not collapsed scoped).
EXIT: failing test → fix → green; no regression on rust-cc mapping (15
still map); commit.

**G3 — Provision-first drafter + restrain negativize (Bug C, R1/R5).**
$0. TDD: (i) a component with an agent-provisioned scenario is NOT
negativized (stays POSITIVE/JUDGE); (ii) negativize fires ONLY for
designed-no-input; (iii) construct-validity gate rejects
"NEGATIVE-when-provisionable" with a reason. EXIT: three tests
red→green; rust-cc corpus unchanged in shape; commit.

**G4 — Tiered routing: deterministic sub-checks + T3 judge (Bug D,
R2/R3).** $0. TDD: `classify_checks` routes a subjective-but-real
provisioned scenario to T1-deterministic-subchecks + a T3 spec
(rubric_ref + reference_ref + criteria + cross-family/directional
judge_model); a purely-deterministic component stays T1-only; refusal
stays NEGATIVE. EXIT: tests red→green; `score_t3`/`negative` unchanged
(reuse built infra); commit. (May touch protocol modules
`schema/t3/negative`/freeze list ⇒ explicit re-freeze, drift surfaced.)

**G5 — Credibility gates: answer-isolation + evaluator stress-test
(R6).** $0. TDD: freeze/preflight rejects a fixture whose
reference/rubric leaks into SUT-readable space; a judged dimension that
moves under semantically-null perturbation auto-downgrades to DRAFT.
EXIT: tests red→green; anti-gaming suite still 41/41 + the two new
adversaries; commit; re-freeze if protocol changed.

**G6 — Re-draft rust-cc + llmops under the deep drafter (metered,
gated).** Live sonnet, corrected pipeline, construct-validity + the new
gates active, `--release` ON (judge wired). Verify provenance + every
fixture is POSITIVE-with-input / JUDGE / designed-NEGATIVE; explicit
re-freeze (corpus regen, drift surfaced). EXIT per plugin: 0
construct-invalid, deep archetype mix (NOT 95% NEGATIVE), provenance
verified; commit.

**G7 — Clean bounded live runs (metered, gated, ≤$150).** rust-cc first
(deterministic oracle ⇒ CREDIBLE-eligible), then llmops (judge ⇒
DIRECTIONAL/DRAFT honest). Watchdog + protocol-pin + E.1
honest-incomplete on. Publish `RESULTS-*-v{n}.md` ONLY if a real
meaningful measurement (deep, enough real N), honest tier + self-audit +
explicit honest-incomplete count; else HALT. Then STOP per plugin.

---

## 5. Hard invariants (HALT & report on any breach)

- Fix the eval's **validity & depth**, never the numbers green; a
  green/red not from a real measured change ⇒ HALT.
- Deterministic-where-possible (R2); judge only where genuinely
  subjective and only with the full mitigation bundle (R3); judged ⇒
  never REFERENCE.
- NEGATIVE only for *designed* no-input; lazy-NEGATIVE-when-provisionable
  ⇒ construct-invalid, dropped with reason (R5).
- Every defect proven by a test failing pre-fix / passing post-fix; pure
  deterministic measurement; evalint stays KILLED; generator≠judge≠SUT.
- Answer-isolation + evaluator-stress gates enforced (R6); anti-gaming /
  null / construct-validity / freeze zero regression; re-freeze on
  protocol/corpus change with drift surfaced.
- Trust-tier honest & never auto-upgraded; agent-drafted ⇒ DRAFT (a
  *deep* DRAFT is the goal, not a shallow one).
- $150 absolute; one atomic commit per step; never publish/fabricate;
  llmops/yougile only on explicit authorization.

> Bottom line: the architecture is right and the literature backs it; the
> shallowness is 4 fixable bugs that drop the deep cases sonnet already
> writes. The plan restores depth + adds the two credibility gates the
> field is missing — without ever trading validity for a prettier number.
