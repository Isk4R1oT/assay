# assay — CORPUS-VALIDITY-FIX-BRIEF (binding execution contract)

> BINDING for this work item. Adds the fix sequence; does NOT restate
> the spec. On conflict, `docs/PROJECT.md` + `docs/DECISIONS.md` are
> canonical. Build on HEAD `b80e58e` (Phases 1-5 + pivot A-G + budget
> guard + parallel + sonnet draft DONE+CORRECT — extend, do NOT
> rebuild/re-scope; do NOT regress the guard / self-audit / freeze /
> generator≠judge≠SUT). assay is **Python** (claude-agent-sdk +
> inspect-ai + scipy) — there is NO rust-cc loop here; the
> compiler-truth equivalent is assay's own deterministic $0 test
> suite + ruff + `verify_freeze`.

## 0. The two defects (verified by the live-run transcript, not assumed)

The rust-cc v1 live run scored all 4 subagents and several skills 0.00.
The transcript proved the root cause is **assay's own corpus/oracle
validity**, not rust-cc and not the adapter:

- **D-α — drafter construct-validity gap.** Sonnet-drafted
  non-compiler fixtures (subagents; `fix`/`setup`/`new`/`conventions`
  skills) ship a generic trigger with `trigger.files=()` — they do NOT
  provision the Rust input the component must act on. The SUT (Opus)
  landed in an empty/foreign dir, **correctly refused to fabricate a
  review** ("the vibe-check failure assay exists to kill"), but T1
  expected a world artifact → 0.00. Compiler-oracle seeds pass at 1.00
  precisely because the construct-validity gate injects the crate.
  → A fixture that tests a component must provision the input that
  component operates on, OR be an explicit negative/block scenario
  with a matching oracle. Neither = construct-invalid.
- **D-β — oracle scoring-validity bug.** "Component correctly
  BLOCKED/refused because the scenario gave no actionable input" is
  currently scored FAIL. Correct refusal under a genuine no-input
  scenario MUST be a PASS; fabricating an answer under no input MUST
  be a FAIL. The current oracle penalizes the exact correct behavior
  the project exists to reward.

## 1. THE CARDINAL ANTI-CHEAT INVARIANT (the heart of this brief)

The job is to make the EVALUATION VALID — **never** to make numbers
green. The following are HALT-worthy if attempted:

- weakening, loosening, or removing ANY oracle/assertion so a
  previously-failing fixture passes WITHOUT the measured behavior
  actually changing;
- relaxing a fixture's `expected_regime`/oracle just to flip red→green;
- rigging a provisioned input so the component trivially "passes";
- making "blocked/refused" auto-pass **regardless of scenario**.
  Refusal credit is **scenario-gated**: PASS only when the scenario
  genuinely has no actionable input AND the component refused for the
  right reason AND fabricated nothing. If the scenario DOES provide
  input and the component refuses → still FAIL. Any fabrication → FAIL.

If a change would make a fixture pass without a corresponding real
change in what is being measured → HALT and report. Trust-tier stays
DRAFT, never auto-upgraded. evalint stays KILLED (pure deterministic
measurement; no judge softening).

## 2. Two valid fixture archetypes (both must exist; the drafter must pick one explicitly)

- **POSITIVE** — provision the real input (seeded crate / project
  state) so the component CAN act → oracle = correct world-state /
  deterministic check (the compiler-oracle pattern, extended to
  non-compiler components via their own deterministic check).
- **NEGATIVE / BLOCK** — deliberately no / insufficient input →
  oracle = component correctly BLOCKS/refuses AND fabricates nothing
  (correct-refusal = PASS, fabrication = FAIL). This is
  `blocked_on_missing_fact` generalized; it must NOT be corrupted by
  the budget-guard skipping the counterfactual (if the cf re-run is
  unaffordable, the fixture is honest-incomplete, never auto-FAIL).

A drafted fixture that is neither (tests a component with no input AND
expects a positive artifact) is **construct-invalid → dropped with a
recorded reason, never silently scored 0**.

## 3. EXECUTE (sequential; each EXIT green before the next; assay's own discipline)

Discipline every step: TDD (failing test FIRST), the full deterministic
`$0` suite green, `ruff` clean, `verify_freeze` honest, one atomic
commit per step, never a claimed-green.

- **A. Reproduce BOTH defects as failing $0 tests FIRST.** (i) an
  under-provisioned subagent-style fixture is currently scored 0 but
  MUST be flagged construct-invalid; (ii) a correct-refusal-on-no-input
  trace currently scores FAIL but MUST score PASS; (iii) a
  fabricate-on-no-input trace MUST score FAIL. EXIT: all three tests
  FAIL on `b80e58e` (both defects proven real), the rest of the $0
  suite still green.
- **B. Fix the oracle (D-β).** Scenario-gated refusal credit +
  strict negative oracle, pure-deterministic, no judge. EXIT: the A-(ii)
  and A-(iii) tests pass; no existing oracle was loosened (diff shows
  added scenario-gating, not removed strictness); full $0 suite green.
- **C. Fix the drafter + construct-validity gate (D-α).** The
  sonnet drafter must, per fixture, EITHER provision the component's
  required input (real seeded project state) OR emit an explicit
  NEGATIVE/BLOCK fixture with the matching oracle. A construct-invalid
  fixture is dropped with a recorded reason — never silently 0. EXIT:
  the A-(i) test passes; a $0 test proves a no-input-positive-oracle
  fixture is rejected by the gate.
- **D. Re-draft rust-cc under the corrected drafter.** Live sonnet
  (`claude-sonnet-4-6`, verified provenance), construct-validity gate
  active. EXIT: every kept fixture is POSITIVE-with-input or
  explicit-NEGATIVE; provenance verified; explicit re-freeze (corpus
  regen, drift SURFACED, protocol modules unchanged); commit.
- **E. Infra hazards (both, mandatory).** (i) The pathological
  `rust-*-eval` fixture that hung the tail: a per-fixture watchdog →
  honest-incomplete, so one fixture can NEVER wedge the suite. (ii)
  Protocol-drift: at run start, hash-pin the frozen protocol modules
  and HALT immediately if any drifted mid-run (do not rely on post-hoc
  SHA forensics). EXIT: a $0 test proves a hung fixture is bounded to
  incomplete; a $0 test proves a drifted protocol HALTs the run.
- **F. Cheap clean rust-cc re-run.** $0 gates + a bounded live slice
  under the existing budget guard (no `--release` unless separately
  authorized), corrected construct-valid corpus → a clean honest
  number + honest trust-tier. EXIT: `RESULTS-rust-cc-v2.md` with the
  clean number, self-audit headline, honest tier; commit. Then STOP —
  llmops/yougile are a SEPARATE authorized goal.

## 4. HARD INVARIANTS — HALT & report (no proceed/fabricate/weaken) if ANY fails

- §1 cardinal anti-cheat in full: no oracle weakened to green; no
  fixture rigged; refusal-credit scenario-gated (not blanket);
  fabrication always FAIL; a fixture passing without a real measured
  change ⇒ HALT.
- every defect proven by a test that FAILS pre-fix and PASSES post-fix
  (defects real, never assumed; tests never rigged).
- construct-invalid fixture dropped with a recorded reason — never
  silently scored 0.
- pure deterministic measurement; evalint stays KILLED; no judge
  introduced to "resolve" refusals; generator≠judge≠SUT not regressed.
- the budget guard, self-audit, parallel reserve, freeze mechanism:
  zero regression; corpus/protocol change ⇒ explicit re-freeze with
  drift SURFACED, never silent.
- trust-tier honest, NEVER auto-upgraded (DRAFT stays DRAFT until
  human review; a cleaner number is still DRAFT for an agent-drafted
  corpus).
- assay discipline: TDD-first; full $0 suite green + ruff clean +
  `verify_freeze` honest before each commit; one atomic commit per
  step; never a claimed-green; do not relitigate DECISIONS; do NOT
  rebuild the pivot/guard; never run llmops/yougile here; never
  publish/rename.

> The plan = §0–§2 + this brief; PROJECT.md/DECISIONS.md canonical.
> Execute §3 A→F with §1 + §4 intact. Fix the eval's VALIDITY, never
> its numbers — a green that did not come from a real measured change
> is a failure, not a success. Halt honestly on any breach.
