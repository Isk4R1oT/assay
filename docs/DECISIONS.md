# assay — decision log (anti-relitigation)

> Why each turn was taken. Before reviving a dead framing, read the matching "killed because" line.

## The journey

1. **Origin:** Igor's real pain — `llmops-cc` (a large CC plugin) is slow/expensive to test by hand; realized there's no native eval for CC components. Hypothesis: "build a generic eval harness; we'll be first even if Anthropic builds it; direct path to Anthropic."
2. **Gate — absorption (refuted the tool framing):** `sjnims/cc-plugin-eval` already exists (exact idea, forked); Anthropic shipped **Outcomes** (the decoupled-grader engine, May 2026) + owns/iterates **skill-creator-eval** monthly; Anthropic's published doctrine deprioritizes generic harnesses; ~75% native absorption in 6–12mo. → **"build a generic tool/harness" = durable-redux. KILLED.** "First even if they build it" = factually false (you're second, on their own feature = anti-signal).
3. **Gate — cost premise (broke):** since **2026-06-15** `claude -p`/Agent SDK draw a separate API-priced Agent-SDK credit ($20 Pro/$100 Max5x/$200 Max20x, no rollover), **not** free subscription headroom. "Cheap via the user's CC usage" as originally stated = **false now**. Reframed honestly (PROJECT.md §4).
4. **Reframe (what survives):** the only non-absorbable artifact = a **validity/anti-gaming standard + first credible reference results** (a vendor can't self-certify trust; credibility is the incumbent's structural blind spot). Tool→standard. Precedent rule in PROJECT.md §3.
5. **Concrete per-plugin verdict (agent read the real repos):** **NO** existing tool reliably+fully+trustworthily evals `llmops-cc`/`rust-cc`; best 3 = scaffold-only. Author must supply oracle/discipline-checks/mocks/corpus/anti-gaming. **Key asymmetry:** `rust-cc` ≈ evaluable (compiler = free objective oracle, already wired); `llmops-cc` not (contested math; its CONTRACT.md admits non-independent-verifiability; plan-checker shares the simulator = circular). Tests ≈703 not 940. → `rust-cc` is the first reference subject.
6. **Tech decisions:** Rust = **NO** (no Rust SDK; 95% orchestration glue; no hot loop — cargo-cult). → Python + Claude Agent SDK + Inspect AI + scipy; one documented non-Rust exception = engineering judgment. Runtime = **real Claude Code via the Agent SDK** (SDK = Claude Code from code; runtime never simulated; only external MCP mocked). Dataset = human-seeded → generator-expanded, generator≠judge≠SUT, null-component gate (ungated synthetic = confirmed-worthless, defect invisible to expert review).
7. **Decision:** build it, as `assay`, scoped per PROJECT.md. The one genuinely-open gate (RDI-absorption + 3 unverified CC behaviors) becomes **Phase 0** inside the project — de-risk before freezing architecture, not a reason to not start.

## 8. Phase 0 gate — PASSED-CONDITIONAL (2026-05-16)

The one genuinely-open gate cleared honestly (real ~10–15% risk, not rubber-stamped). RDI/BenchJack/HAL audit benchmark-measurement code / stay at model-granularity → the shipped-CC-component-validity slot is OPEN for a neutral solo. **KEEP the standard framing; do NOT de-scope to Option B.** Binding positioning sharpening: "first neutral, gaming-resistant reference results on real shipped CC components" (CORE-Bench shape), explicitly distinct from RDI's benchmark-code-audit register — never market as a generic "trustworthy benchmark". All 3 CC behaviors CONFIRMED (carry: absolute-path rule + 2 Phase-1 smoke-tests + the strict-MCP documented fallback). → GREEN to Phase 1 as specced. Do not relitigate the de-scope option.

## 9. UX ↔ validity tension resolved (2026-05-16)

Mandatory hand-authored golden fixtures = adoption wall (opaque JSONL, most users won't). But ungated agent-defined oracles = the killed-`evalint` snake-oil. **Resolution (not "auto-everything", not "must hand-write"):** the tool **auto-drafts the entire corpus** (user never writes JSONL; edits optional human-readable prose cards via `assay review`). Verification is **optional in action** but its consequence is **honest, not forbidden**: the scorecard carries a transparent **trust-tier** = f(oracle-type, verify-coverage) — `DRAFT` (unverified agent oracle) / `CREDIBLE` (human-verified OR deterministic oracle) / `REFERENCE` (`--release` + cross-family judge). Never hidden, never auto-upgraded. Key consequence: **deterministic-oracle plugins (rust-cc = compiler) reach CREDIBLE with zero human review** (machine IS ground truth) — so "leave it as is" works honestly for them; subjective plugins (llmops-cc) need the prose-review pass for a credible number. The Phase-5 reference artifact (the Anthropic-path) still requires the verified/REFERENCE tier — defensibility unaffected; only the everyday on-ramp fixed. evalint-ghost still blocked: an unverified number is never presented as trustworthy.

## 10. Best-practice review — 8 growth points resolved (2026-05-16)

Critical self-audit (requested). Findings → resolutions, all binding:

1. **Construct-validity ≠ scoring-validity.** "Deterministic oracle ⇒ CREDIBLE w/o review" was too strong. → For injection-style fixtures (rust-cc) construct-validity is *also* deterministic & free: the *unfixed* fixture must compile-fail with the declared `EXPECT` family, the *fixed* must pass — only then CREDIBLE-without-review is honest. Non-injection fixtures get no free construct-validity (need review/null-gate).
2. **Review must be stratified, not exhaustive.** Exhaustive prose review at llmops-cc scale (28 skills → 100s of cards) = the adoption wall one level up. → Trust-tier is **coverage-graded**: `DRAFT` / `PARTIAL (X% stratified-reviewed)` / `CREDIBLE` / `REFERENCE`; review = stratified sample, not all.
3. **Anti-p-hacking.** → New gate: methodology/protocol **frozen & versioned BEFORE numbers** (SWE-bench/CORE-Bench practice); numbers tuned-to-protocol, never protocol-tuned-to-numbers.
4. **N↔CI honesty.** N=5 ⇒ huge CIs; disjoint-CI regression barely fires at N=5. → Tiered N: screening N=3–5 (cheap), reference N≥10–20; CI width printed honestly per tier; a published number is reference-N only.
5. **"Cross-family judge" = real non-Claude dependency.** Same-family judge = self-preference bias (our own RESEARCH). → REFERENCE-tier requires a genuine non-Claude judge; else stamped "same-family — directional only" (+ honest key/cost note).
6. **Cassette-freshness gate.** Green on a stale cassette = false positive. → CREDIBLE requires cassette freshness within a window; age+last-verify on the scorecard as a gate, not just a note.
7. **CLI-style was undocumented (hole).** → Created `CLI-STYLE.md` adopting the canonical `caliper/docs/11-cli-design-system.md`; ROADMAP mock flagged non-conformant; conformance is a Phase-1 honesty-gate + release gate.
8. **llmops-cc vs rust-cc reframe (Igor's call + a real growth point).** Bigger value/volume is llmops-cc, but it must NOT be Phase 1 (circular oracle + mock-dependent + paid + mandatory human-verify first = the exact best-practice hole). → **rust-cc = proof-of-harness** (Phase 1: cheap/$0/fast — the harness's own unit test). **llmops-cc = the target & flagship**: Phases 2–5 centred on it, large corpus across its 28 skills/subagents/flows; its scorecard is THE reference result for the Anthropic path. Volume lives there; cheap proof lives on rust-cc. Do not relitigate (don't make llmops-cc Phase 1).

## Standing invariants (carry forward — see PROJECT.md §8)

- Reproducible protocol + transcripts, never a coefficient. Validity is the product, not a footnote. Real human corpus + null-gate, never fake breadth. generator≠judge≠SUT. Honest report always (human/synthetic %, null-pass, CIs, cost).
- Scope = shipped components, NOT models. Solo deliverable = method + open corpus + reference result as a citable paper/post, NOT "operate a live leaderboard forever".
- The killed `evalint` ghost resurrects if any invariant regresses → stop.

## Killed / not-to-relitigate

- Generic eval **tool/harness** as the artifact — durable-redux, absorbed, refuted (§2).
- "Free via the user's subscription" — false post-2026-06-15 (§3).
- Rust implementation — cargo-cult vs the project's physics (§6).
- "No credible numbers exist" unscoped — false at the model layer; scope to shipped components only.
- Single "effectiveness score/coefficient" — the evalint snake-oil; RDI breaks it.
