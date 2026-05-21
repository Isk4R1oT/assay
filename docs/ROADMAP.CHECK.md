# ROADMAP.md — Independent Plan Review (assay project)

**Reviewed:** 2026-05-18
**Reviewer:** plan-checker (independent context)
**Plan under review:** /Users/igor/Projects/assay/docs/ROADMAP.md
**Adaptation note:** assay project, not an LLMOps deploy. No `.llmops/`, no
`PLAN.md`, no `llmops_calc`. Rubric adapted to plan-quality fundamentals:
assumptions, measurability, over-claim, consistency vs DECISIONS/PROJECT/CLAUDE.

---

## 1. VERDICT

**CONCERNS**

The Phase-1 task table (1.0–1.10) is well-structured, dependency-mapped, and
its done-when columns are mostly objectively measurable — that part is sound.
But ROADMAP.md is **materially stale relative to the repository it plans**.
Git history shows Phases 1–5 built, the methodology re-frozen multiple times
(0.1→0.2→1.1→1.4→1.5), and a real budget-truncated live run completed
(`RESULTS-rust-cc-v2.md`). ROADMAP still describes Phase 1 as the thing
"you build first" and points the gate at `RESULTS-rust-cc-v0.md`. This is
not a fatal design flaw (the plan's *logic* is intact and consistent with
DECISIONS.md invariants), but a planning document that contradicts the
CLAUDE.md status block and the on-disk artifacts will mislead any executor
and cannot be used as the source of truth. Fixable by a documentation
re-sync + resolving one real internal contradiction (methodology version).
Hence CONCERNS, not FAIL (no invariant is violated) and not PASS (the doc
cannot currently be trusted as the live plan).

---

## 2. ASSUMPTIONS AUDIT

| # | Load-bearing assumption (ROADMAP) | Status | Evidence |
|---|---|---|---|
| A1 | Phase 0 PASSED; carry = absolute-path rule + 2 smoke tests + strict-MCP fallback | **VERIFIED** | DECISIONS.md §8; `tests/smoke/test_cc_contract.py` exists; CLAUDE.md status confirms Phase 0 passed-conditional |
| A2 | Phase 1 is the next thing to build ("the only thing you build first", L5) | **CONTRADICTED** | CLAUDE.md: "ALL PHASES 1–5 BUILT & EXIT-GATED (2026-05-16)"; git log shows Phase 5, Phases A–F corpus-fix, e2e accept commits already landed |
| A3 | Phase-1 gate deliverable = `RESULTS-rust-cc-v0.md`, "the first reference scorecard" (L38) | **CONTRADICTED** | `RESULTS-rust-cc-v0.md` exists but is N=1, single fixture, $0.76; superseded by `RESULTS-rust-cc-v1.md` and `-v2.md`. v0 is not "the reference scorecard" — v2 explicitly supersedes it |
| A4 | rust-cc deterministic oracle ⇒ CREDIBLE with 0% review (L31, L78–79) | **VERIFIED** (design); **CONTRADICTED** (current live result) | Design matches DECISIONS §9/§10.1. But `RESULTS-rust-cc-v2.md` stamps trust-tier **DRAFT** ("unverified agent-proposed oracle; 0% reviewed"), the *opposite* of the ROADMAP UX mock at L78–79 which prints `trust ... CREDIBLE`. The corpus-validity fix (Phases A–E) changed this; ROADMAP not updated |
| A5 | Methodology frozen before numbers (anti-p-hacking), single version | **CONTRADICTED** | Three-way inconsistency: `METHODOLOGY.lock` = `assay-methodology-1.5`; `METHOD.md` (the citable artifact) still says frozen at `0.2`; `PARALLEL-BRIEF.md:19` says `1.1`. The freeze *discipline* held (re-freezes are git-ordered, surfaced by `verify_freeze`), but the citable doc's version string is wrong |
| A6 | `assay run --release` reference scorecard ≈ $8 (L89) | **UNVERIFIED / likely under-stated** | `RESULTS-rust-cc-v2.md`: a budget-truncated N≤5 T1/T2-only run already cost $49.12 client-side, cumulative ledger $147.65 against a $150 ceiling. The "~$8" figure in the UX mock has no citation and is contradicted by the only real measured run. PROJECT.md §4 itself says "~$10–20 per 50×N=5 suite" |
| A7 | 40 fixtures, null-gate drops 12 (UX mock L57) | **UNVERIFIED (illustrative)** | Real corpus `corpus/rust-cc/rust-cc.jsonl` resolves to 41 fixtures in v2 results. The "40 / dropped 12" numbers are mock illustration, acceptable as UX copy but not labelled as illustrative |
| A8 | pass^k@5 reportable for the corpus (UX mock L76 "pass^k@5 ... 0.74") | **CONTRADICTED** by real data | `RESULTS-rust-cc-v2.md`: only 4/41 fixtures reached full N=5; corpus-level clean N=5 pass^k explicitly **not** computable in the $150-bounded run. The mock's tidy `0.74` over-promises what the harness has actually produced |
| A9 | rust-cc = proof-of-harness only; llmops-cc = flagship (Phases 2–5) | **VERIFIED** | PROJECT.md §4/§7; DECISIONS §10.8 — ROADMAP L47 consistent |
| A10 | Generator ≠ judge ≠ SUT enforced | **VERIFIED** | `assay/roles.py`, `tests/unit/test_judge_distinct.py`, `test_step_c_independence.py` exist; invariant matches DECISIONS standing invariants |

---

## 3. ACCEPTANCE CRITERIA MEASURABILITY (per Phase/gate)

Phase-1 table "Done when" column — mostly objectively measurable:

- **1.0** MEASURABLE — `uv run python -c "import ..."` + `inspect --version` green (binary).
- **1.1** MEASURABLE — "3 smoke tests pass" (binary; file exists on disk).
- **1.2** MEASURABLE — "golden fixture round-trips; invalid rejected" (binary, has a test: `test_cards_roundtrip.py`, `test_schema.py`).
- **1.3** PARTIALLY VAGUE — ROADMAP.md:31 "null-gate fixtures defined; trust-tier stamped & shown; for rust-cc = `CREDIBLE`". The "= CREDIBLE" success condition is **contradicted in practice** (v2 = DRAFT after corpus-validity fix). The criterion is measurable but its asserted *expected value* is wrong post-fix.
- **1.4** MEASURABLE — "runs ... end-to-end ... structured trace JSON + measured total_cost_usd".
- **1.5** MEASURABLE — "two-stage result (trigger pass/fail + behavior trace)".
- **1.6** MEASURABLE — "T2 evaluates ...; blocked_on_missing_fact fixture scores correctly".
- **1.7** MEASURABLE — "T1 = compiler truth on all 6 families; $0; no judge".
- **1.8** MEASURABLE — "pass^k@5 + CI emitted; null-baseline computed".
- **1.9** MEASURABLE — "`inspect eval ...` produces the scorecard + transcripts".
- **1.10 — VAGUE / NOW-INCONSISTENT** — ROADMAP.md:38 "every fixture human-verified" is (a) **contradicted by DECISIONS §9/§10.1** which explicitly says deterministic-oracle plugins (rust-cc) reach CREDIBLE with **0% human review** — "every fixture human-verified" is the wrong gate for rust-cc and re-imports the adoption wall §9 killed; and (b) "numbers reproducible across runs" has no defined tolerance — temperature is not exposed in CC (PROJECT.md §5 statistics), so "reproducible" must mean "within pass^k CI", not bit-identical. Undefined ⇒ vague.

Phases 2–5 (L44–47) are **one-line gate overviews with an explicit "Exit:" each** — those Exit clauses are measurable (e.g. "llmops-cc runs fully offline, $0"; "one harness, 4 component kinds, proven on a 2nd unrelated plugin"; "anti-gaming first-class; pass^k+CI regression gate live"). Acceptable at this granularity for a roadmap. No vague Phase 2–5 exits.

---

## 4. UNREALISTIC / RISKY TARGETS

1. **`--release ~$8` (ROADMAP.md:89)** — UNFUNDED / under-stated. The only
   real measured run (`RESULTS-rust-cc-v2.md`) burned $49.12 client-side for a
   *T1/T2-only, judge-OFF, budget-truncated* pass and pushed the cumulative
   ledger to $147.65/$150. Adding the T3 judge tier (the thing `--release`
   does) makes "$8" implausible by ~6–18×. This is a one-way-door spend
   target presented without citation. PROJECT.md §4's own estimate (~$10–20
   per 50×N=5) already contradicts the $8 mock.
2. **UX scorecard mock (ROADMAP.md:66–82)** presents a clean
   `pass^k@5 ... 0.74`, `trust ... CREDIBLE`, `13 failures`, `$0.00`. The
   real artifact (`RESULTS-rust-cc-v2.md`) is: only 4/41 fixtures at full
   N=5, corpus pass^k **not** cleanly computable, trust-tier **DRAFT**, and
   cost non-zero once a real run executes. A reader will treat the mock as
   the deliverable shape; it over-claims relative to what shipped. Label it
   "illustrative — not a real run" or replace with a real truncated example.
3. **Phase-5 reference result is a metered, externally-gated one-way door**
   — ROADMAP L47/L89 treat the citable REFERENCE scorecard as in-reach, but
   DECISIONS §10.4/§10.5 require reference-N (≥10–20) **and** a genuine
   non-Claude judge, and CLAUDE.md/MEMORY both flag this as "metered spend
   requiring explicit cost authorization", with the $150 ceiling already at
   $147.65. The roadmap does not surface that the reference number is
   currently **blocked on budget authorization** — a material risk a plan
   must state.
4. Not over-claimed (clear): the Phase-1 dependency map (L9–24) is honest
   about sequential vs parallel; the `rust-cc = proof-of-harness, not the
   headline` framing (consistent with DECISIONS §10.8) correctly avoids the
   over-claim of treating the cheap harness test as the flagship result.

---

## 5. CONSISTENCY (ROADMAP vs DECISIONS / PROJECT / CLAUDE status)

- **C1 — Phase status drift (high).** ROADMAP frames Phase 1 as not-yet-built
  ("the only thing you build first", L5; future-tense "Do" column). CLAUDE.md
  status block: "ALL PHASES 1–5 BUILT & EXIT-GATED (2026-05-16)". Git log
  confirms (Phase 5 harvest `b80e58e`, Phases A–F corpus-fix, e2e-accept
  commits). ROADMAP is the only doc still in pre-build tense.
- **C2 — Trust-tier expectation contradicts post-fix reality (high).**
  ROADMAP L31/L78–79 assert rust-cc prints `CREDIBLE`. Post corpus-validity
  fix (DECISIONS §10.1; docs/CORPUS-VALIDITY-FIX-BRIEF.md; commits A–E),
  `RESULTS-rust-cc-v2.md` stamps **DRAFT**. The *invariant* (never
  auto-upgrade; deterministic-oracle path) is intact in DECISIONS — ROADMAP's
  hard-coded "= CREDIBLE" example is what's stale, not the principle.
- **C3 — Methodology version contradiction (high, real internal defect, not
  just staleness).** `METHODOLOGY.lock` = `assay-methodology-1.5`;
  `METHOD.md` (the *citable Anthropic-path artifact*, PROJECT §11) still
  states frozen at `assay-methodology-0.2` and narrates only the 0.1→0.2
  re-freeze; `docs/PARALLEL-BRIEF.md:19` says `1.1`. Three sources, three
  versions. DECISIONS §10.3 (anti-p-hacking) is *procedurally* satisfied
  (re-freezes are git-ordered and `verify_freeze`-surfaced), but the
  citable artifact advertising the wrong frozen version directly undermines
  the "credibility is the product" invariant (PROJECT §8.2). This one is a
  substantive inconsistency, not mere doc-lag.
- **C4 — `RESULTS-rust-cc-v0.md` named as "the first reference scorecard"
  (medium).** It exists but is N=1/1-fixture/$0.76 and is explicitly
  superseded by v2. ROADMAP L38 still points the Phase-1 gate at v0.
- **C5 — Consistent items (clear):** rust-cc-vs-llmops-cc roles (ROADMAP L47
  ↔ PROJECT §4/§7 ↔ DECISIONS §10.8) — consistent. generator≠judge≠SUT
  (ROADMAP corpus track ↔ DECISIONS standing invariants) — consistent.
  Anti-gaming/null-gate as first-class (ROADMAP L31,L76 ↔ PROJECT §8.3) —
  consistent. No coefficient/single-score regression anywhere in ROADMAP —
  the killed-evalint ghost is NOT resurrected. Stack/Rust=NO (implicit, not
  contradicted). These are genuinely sound — not rubber-stamped: each was
  cross-checked against the cited section.

---

## 6. SPECIFIC CONCERNS (numbered)

1. **[high · consistency] ROADMAP is pre-build tense; repo is post-Phase-5.**
   ROADMAP.md:5 ("the only thing you build first") and the entire Phase-1
   "Do" table read as not-yet-done, but CLAUDE.md status + git log
   (`b80e58e` Phase 5, Phases A–F, e2e-accept) show all phases built and a
   real run harvested. Required: re-sync ROADMAP to reflect actual state
   (mark Phase 1 done; point gate at the real superseding result), or add a
   prominent "STATUS: built — this is the historical build order" banner.
2. **[high · consistency] Methodology version is internally contradictory
   across the three docs that must agree.** `METHODOLOGY.lock`=1.5,
   `METHOD.md`=0.2, `PARALLEL-BRIEF.md:19`=1.1. METHOD.md is the citable
   trust artifact (PROJECT §11) — shipping it with the wrong frozen-version
   string is a credibility self-own given §8.2. Required: reconcile to the
   lock's `1.5` and update METHOD.md's re-freeze narrative through
   0.2→1.1→1.4→1.5.
3. **[high · unrealistic target] `--release ~$8` (ROADMAP.md:89) is
   uncited and contradicted by the only real run.** v2 = $49.12 client-side
   for judge-OFF and ledger at $147.65/$150; PROJECT §4 says $10–20/suite.
   Required: replace "~$8" with a measured/derived figure and explicitly
   flag that the REFERENCE run is gated on budget authorization (the $150
   ceiling is effectively exhausted — DECISIONS §10.4/§10.5, CLAUDE status).
4. **[high · over-claim] UX scorecard mock (ROADMAP.md:66–82) presents a
   clean CREDIBLE / pass^k@5=0.74 / 13-failures result that no real run has
   produced.** Real: trust=DRAFT, only 4/41 at N=5, corpus pass^k not
   cleanly computable (`RESULTS-rust-cc-v2.md`). Required: label the block
   "illustrative target shape, not a measured run" or swap in a real
   truncated example so the doc does not over-promise the deliverable.
5. **[medium · measurability] Step 1.10 gate "every fixture human-verified"
   (ROADMAP.md:38) contradicts DECISIONS §9/§10.1**, which deliberately
   establishes 0% human review for deterministic-oracle plugins (rust-cc).
   As written, 1.10 re-imports the adoption wall §9 killed and is the wrong
   exit criterion for the Phase-1 subject. Required: change to
   "construct-validity 6/6 + null-baseline ≈0 + reproducible-within-CI";
   drop "every fixture human-verified" for the compiler-oracle case.
6. **[medium · measurability] "numbers reproducible across runs" (1.10)
   has no tolerance.** Temperature/seed are not exposed in Claude Code
   (PROJECT §5) so bit-identical reproducibility is impossible by design;
   the criterion must be "stable within stated pass^k CI". Undefined ⇒
   unfalsifiable gate. Required: define the reproducibility tolerance.
7. **[medium · consistency] Phase-1 gate deliverable `RESULTS-rust-cc-v0.md`
   (ROADMAP.md:38) is superseded.** v0 = N=1/1-fixture; v2 explicitly
   "supersedes the invalidated pre-E.1 v2" and is the real artifact.
   Required: re-point the gate at the current canonical result and note v0
   was a screening seed.
8. **[low · clarity] UX mock fixture counts (40 / "null-gate dropped 12",
   L57; "13 failures", L83) are illustrative but unlabelled**, while the
   real corpus is 41 fixtures. Harmless as copy, but in a doc whose entire
   thesis is "trust the numbers", unlabelled fabricated-looking counts are
   an unforced risk. Required: mark mock numbers as illustrative.
9. **[clear · checked, no issue] No single-coefficient / harness-only /
   fake-breadth / agent-defined-oracle regression in ROADMAP.** Verified
   against DECISIONS "Killed / not-to-relitigate" and PROJECT §8: the plan
   keeps reproducible-protocol+transcripts, validity-as-product,
   generator≠judge≠SUT, null-gate, honest-report. The killed-evalint ghost
   is not resurrected. This is a genuine pass, not a rubber stamp — each
   invariant was individually cross-referenced.
10. **[clear · checked, no issue] Phase-1 dependency map (ROADMAP.md:9–24)
    is sound.** Sequential spine 1.0→1.4→1.5→1.9→1.10 with correctly
    identified parallel tracks; the join at 1.9 lists the right
    predecessors (1.2,1.4,1.5,1.6,1.7,1.8). Internally consistent; no
    ordering defect found.

---

## Summary for the executor

The plan's *engineering logic* is sound and does not violate any DECISIONS
invariant — but ROADMAP.md is a stale planning document describing a build
that already happened, and it contains one real internal contradiction
(methodology version across METHODOLOGY.lock / METHOD.md / PARALLEL-BRIEF)
plus an uncited, contradicted cost target ($8) and an over-claimed UX mock.
None of this is FAIL-grade (no invariant regression, no one-way-door damage
done), but the doc cannot be trusted as the live plan until concerns 1–7
are resolved. Fix the version contradiction first (it touches the citable
trust artifact), then re-sync status and the cost/UX claims.
