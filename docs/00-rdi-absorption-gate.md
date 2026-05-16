# 00 — Phase-0 Gate Memo: RDI Absorption + 3 CC-Behavior Verifications

> The one genuinely-open gate before `assay`'s architecture is frozen. Brutally critical, de-scope permitted. Researched 2026-05-16. Sources dated; inferences flagged `[INFER]`.

---

## A) RDI / peer absorption verdict

### Question
Does Berkeley RDI (or an equivalent well-resourced academic/lab group) own or imminently extend to *trustworthy evaluation of shipped Claude Code components/plugins specifically* — such that a solo `assay` standard would be pre-empted or read as derivative?

### What RDI actually published & where it is going

- **RDI's "trustworthy benchmarks" work (Apr 2026)** audited **13** widely-used benchmarks (FrontierCS, BFCL, LiveBench, GAIA, WebArena, AGIEval, AgentBench, Terminal-Bench, τ-bench, MLE-bench, OSWorld, FieldWorkArena, CAR-bench); the follow-up post demonstrated end-to-end exploits on 8 agent benchmarks at ~100%. Authors: Hao Wang, Qiuyang Mang, Alvin Cheung, Koushik Sen, Dawn Song. (rdi.berkeley.edu/blog/trustworthy-benchmarks, /trustworthy-benchmarks-cont; moogician.github.io/blog/2026/trustworthy-benchmarks-cont, accessed 2026-05-16.)
- **Their artifact and trajectory is `BenchJack`** — now public at github.com/benchjack/benchjack (≈33 stars, 7 commits, "early preview", accessed 2026-05-16; also github.com/moogician/trustworthy-env, 2 commits, 51 stars). **Crucial scoping fact:** BenchJack is *strictly a benchmark-evaluation-code vulnerability scanner*. It audits the **measurement infrastructure** (scoring scripts, grader logic, isolation boundaries, answer leakage, unsafe `eval()`, judge prompt injection) — i.e. it attacks *the benchmark*, not *the component being measured*. The author's verbatim "what comes next" confines scope to "every benchmark should be adversarially tested before it's used to make decisions… run it before you publish, run it after every update." **No** signal toward shipped components, plugins, skills, Claude Code, or marketplace quality. (Note: BenchJack ships *as* a Claude Code skill — it consumes CC, it does not evaluate CC components.)
- **AgentBeats / AgentX** (RDI's evaluation infra, Phase 2 active through May 2026): research-agent competitions via the "benchmark-is-an-agent" (AAA) paradigm. Explicitly **not** about shipped developer components, plugins, or marketplace quality. (rdi.berkeley.edu/agentx-agentbeats, accessed 2026-05-16.)

### Peer groups — none occupying the slot

- **Kapoor/Narayanan — HAL (Holistic Agent Leaderboard), CORE-Bench** (ICLR 2026; hal.cs.princeton.edu, arXiv 2510.11977). HAL's *Reliability Dashboard* (consistency / predictability / robustness / safety / self-awareness) is the **closest adjacent work** and shares `assay`'s "don't trust raw accuracy, report stability" instinct. **But** HAL operates strictly at *agent-on-research-benchmark* granularity (SWE-bench Verified, USACO, AppWorld, CORE-bench, τ-bench), measuring **models/agents**, not **shipped CC skills/subagents/plugins**. No signal of moving to component/marketplace validity. `[INFER, high confidence]` — their published research-statement framing is benchmark/agent science, not developer-tool QA.
- **UK AISI — Inspect / Inspect Evals** (release 2026-05-08; inspect.aisi.org.uk). Inspect is the *scaffold* `assay` itself plans to build on; it can drive Claude Code as an external agent but ships **no** trustworthy-validity standard for *CC components*. Inspect Evals = a curated eval collection at the model/agent layer. Not a competitor for the component-validity slot — it's substrate.
- **Princeton SWE-bench / Scale SEAL (SWE-bench Pro)**: model/agent coding benchmarks; framework-attributed scores are about *agent scaffolds on SWE tasks*, not shipped CC plugin effectiveness. No move into CC-component validity found.
- **Anthropic in-house** (the real absorption pressure, already in DECISIONS.md but re-confirmed): `skill-creator-eval 2.0` (Create/Eval/Improve/Benchmark, blind A/B, version-pinned baselines). It is **vendor self-certification** — fails `assay`'s neutral-origin test by construction — and is **single-skill craft**: no whole-plugin corpus, no null-component discriminative gate, no anti-gaming pre-flight, no cross-family-judge disclosure, no public reference results on third-party shipped plugins. `SkillCheck` (getskillcheck.com, indie, Olga Safonova) is a **static linter** (SKILL.md / plugin.json / tools-list syntax), not runtime/trust. (All accessed 2026-05-16.)

### Verdict

**The CC-component-validity-standard slot is GENUINELY OPEN for a neutral solo.** RDI is **not** pre-empting it and shows **no** trajectory toward it: their entire credible-incumbent position is *auditing benchmark measurement code* (BenchJack), an orthogonal layer. The closest peer (HAL reliability) is one rung below in the same spirit but firmly at model/agent-on-benchmark granularity, not shipped-CC-component granularity. No well-resourced group has published trustworthy, gaming-resistant **reference results on real shipped CC plugins**.

**Probability RDI/peer pre-empts the specific CC-component-validity slot within ~12 months: ~10–15%** (`[INFER]`, reasoned: their published roadmap is explicitly elsewhere; component/marketplace QA is not a research-prestige target for these groups; the realistic absorber remains Anthropic's own non-neutral skill-creator-eval, which by design cannot occupy the *neutral trust* position — exactly `assay`'s thesis).

**Position: KEEP the standard framing** — with one sharpening, not a de-scope. The defensible artifact is **not** "a trustworthy benchmark methodology in the abstract" (RDI/BenchJack credibly own *that* phrase and could be read as the incumbent if `assay` frames itself there). It is the **first neutral, gaming-resistant reference results on specific real shipped CC components, with the method as the substrate** — the Kapoor/Narayanan "AI Agents That Matter" / CORE-Bench shape PROJECT.md §11 already names. Concretely: cite RDI as the *motivating incumbent for benchmark-integrity-in-general*, position `assay` as the *missing component-granularity, neutral-origin instantiation* with `rust-cc` first reference numbers as the irreducible artifact. Do **not** market `assay` as "a trustworthy-benchmark methodology" in RDI's generic register — that invites the derivative read; market it as "the first credible reliability numbers for shipped agentic CC components + the method that makes them un-gameable."

---

## B) The 3 unverified CC behaviors

Authoritative sources: Claude Agent SDK Python source (`anthropics/claude-agent-sdk-python` `src/claude_agent_sdk/types.py` + `CHANGELOG.md`, commit `c352a50`, accessed 2026-05-16), Claude Code CLI reference, SDK plugins/hooks/permissions docs (code.claude.com, accessed 2026-05-16).

### (a) Plugin under test loaded via `--plugin-dir` / `SdkPluginConfig` from a *foreign cwd* — do skills/subagents/hooks/.mcp.json load?

**CONFIRMED (clean).**
- SDK accepts `plugins=[{"type":"local","path":"..."}]`; **absolute paths are explicitly supported** ("Full file system paths, e.g. `/home/user/plugins/my-plugin`"). The path points at the plugin root (dir containing `.claude-plugin/plugin.json`); all components — skills, agents, hooks, **`.mcp.json`** — are loaded from the manifest, independent of the harness cwd. Relative paths resolve from cwd (so `assay` must pass **absolute** paths — a config rule, not a blocker).
- Portability is structurally guaranteed by **`CLAUDE_PLUGIN_ROOT`**, exported to hook processes and MCP/LSP subprocesses; well-built plugins reference their own assets via `${CLAUDE_PLUGIN_ROOT}`, so they run correctly from any foreign cwd. `--plugin-dir` plugins take session precedence over an installed same-name plugin; only managed-settings force-enable/disable can't be overridden (irrelevant to `assay`'s controlled harness).
- Caveat `[INFER]`: a plugin that hard-codes relative paths (ignoring `${CLAUDE_PLUGIN_ROOT}`) could misbehave from a foreign cwd — but that is a defect *in the plugin under test* and is itself a legitimate `assay` finding, not a harness limitation.
- **Workaround needed:** none. Rule: always pass absolute plugin paths; assert plugin presence via the `system/init` message `plugins` + `slash_commands` fields.

### (b) `--strict-mcp-config` / `--mcp-config` vs a plugin's *inline* `.mcp.json` — deterministic mock substitution?

**CONFIRMED (clean, with a precise mechanism).**
- CLI: `--strict-mcp-config` = "Only use MCP servers from `--mcp-config`, ignoring **all other** MCP configurations." SDK: `strict_mcp_config=True` on `ClaudeAgentOptions` — CHANGELOG #915 verbatim: *"the CLI only uses MCP servers passed via `mcp_servers`, ignoring project, user, and global MCP configurations for fully deterministic server sets."*
- Implication for `assay`: with `strict_mcp_config=True`, the plugin's inline `.mcp.json` servers are **not started**; only `assay`'s injected mock servers run. This is exactly the deterministic substitution the architecture wants. **Best practice (preferred):** use **in-process SDK MCP servers** via `create_sdk_mcp_server` registered in `mcp_servers` — same server *names* as the plugin's real ones, mock implementations — with `strict_mcp_config=True`. No subprocess, no real network, fully deterministic, replays cassettes.
- Residual `[INFER, medium confidence]`: CHANGELOG #915 enumerates "project, user, and global" sources; it does not *verbatim* enumerate "plugin-declared inline `.mcp.json`". Reasoned position: plugin MCP is loaded into the same MCP-server set those configs feed, and "ignoring all other MCP configurations" (CLI text) is categorical, so strict mode suppressing plugin MCP is the strongly-expected behavior. **This is the one item to smoke-test first in Phase 1** (trivial: load `rust-cc`-like plugin with an inline `.mcp.json`, run with `strict_mcp_config=True`, assert via `system/init` MCP-server list that only mocks are present).
- **Workaround if strict mode does NOT suppress plugin MCP:** name-collision override (register mock servers under the plugin's exact server names so they shadow), or `PreToolUse` rewrite→deny-real + `PostToolUse.updatedMCPToolOutput` injection (mechanism (c)). Either fully recovers determinism. Not architecture-blocking.

### (c) Tool-output injection — can a hook replace the tool result the model sees, incl. MCP tools?

**CONFIRMED (clean) — exact mechanism identified; one doc page is stale/contradictory.**
- **Exact field:** `PostToolUseHookSpecificOutput.updatedToolOutput` (SDK `types.py` ll. 422–437, verbatim docstring): *"Replaces the tool output before it is sent to the model. For built-in tools (Bash, Read, Edit, etc.) the value must match the tool's [shape]."* Plus `updatedMCPToolOutput` ("Replaces the output for MCP tools only. Prefer `updatedToolOutput`, which works for all tools.").
- **CHANGELOG #911 verbatim:** *"Added `updatedToolOutput` to `PostToolUseHookSpecificOutput` for replacing **any tool's output before it reaches the model, not just MCP tools**."* The SDK hooks guide (code.claude.com/docs/en/agent-sdk/hooks) corroborates: *"for `PostToolUse` hooks … `updatedToolOutput` to replace the tool's output entirely before Claude sees it."* Confirmed for arbitrary tools **including MCP tools** (MCP hooks match `mcp__<server>__<action>`).
- **Doc contradiction (record this risk):** the Claude Code *CLI* hooks reference page (code.claude.com/docs/en/hooks) currently documents PostToolUse as `additionalContext`-only with **no** `updatedToolOutput` field. The **SDK source code + SDK CHANGELOG + SDK hooks guide** all confirm the field exists and replaces output. `assay` uses the **SDK path**, where it is authoritative and source-verified. `[INFER]` the CLI-reference page lags the SDK; do not rely on `additionalContext` for replacement (it only *appends*).
- `can_use_tool` clarification: `PermissionResultAllow(updated_input=…)` modifies tool **input only**, not output (SDK example `tool_permission_callback.py` confirms). So the mock architecture is: PreToolUse rewrite/allow for input shaping if needed + **`PostToolUse.updatedToolOutput`** for the canned result the model sees. SDK MCP stub + `strict_mcp_config` is the cleaner primary path; `updatedToolOutput` is the universal fallback that also covers built-in tools.
- **Workaround needed:** none. Architecture note: prefer in-process SDK MCP stubs (b) for MCP tools; use `updatedToolOutput` for built-in tools and as the universal fallback.

---

## C) Phase-0 gate result

### **PASS — CONDITIONAL** (proceed to Phase 1 as specced, with two documented fallbacks)

- **A — RDI/peer absorption: CLEARS.** Slot genuinely open for a neutral solo (~10–15% pre-emption risk). KEEP standard framing, sharpened to "first neutral gaming-resistant *reference results on specific shipped CC components* + the method," explicitly distinct from RDI/BenchJack's benchmark-code-audit layer. No invariant in PROJECT.md §8 is threatened; §11 Anthropic path unchanged.
- **B — 3 behaviors: all CONFIRMED**, none blocks the architecture:
  - (a) plugin-from-foreign-cwd → **CONFIRMED**, rule: absolute paths + `${CLAUDE_PLUGIN_ROOT}`-aware plugins; assert via `system/init`.
  - (b) strict-MCP vs inline-plugin-MCP → **CONFIRMED** mechanism; one residual `[INFER]` (strict mode vs *plugin-declared* `.mcp.json` not verbatim-enumerated) → **documented fallback**: name-collision shadow or PreToolUse-deny + `updatedMCPToolOutput`. **Phase-1 first smoke test.**
  - (c) tool-output injection → **CONFIRMED** exact field `updatedToolOutput` (SDK source-verified); **documented risk**: the CLI hooks-reference doc page is stale and omits it — `assay` must use the SDK path and not regress to `additionalContext` (append-only).

### Conditions carried into Phase 1 (must be the first executable checks before architecture freeze)
1. Smoke-test (b): load a plugin with an inline `.mcp.json` + `strict_mcp_config=True`; assert via `system/init` MCP-server list that only mock servers are live. If plugin MCP leaks → apply name-collision/`updatedMCPToolOutput` fallback and record.
2. Smoke-test (c): register a `PostToolUse` hook returning `updatedToolOutput` for one built-in tool and one MCP tool; assert the model receives the canned bytes (verify against `tool_response` round-trip). Pin the exact SDK version (`updatedToolOutput` requires SDK PR #911; bundled CLI ≥ the version shipping it — check installed SDK CHANGELOG before relying on it).
3. Config rule (a): harness always passes absolute plugin paths; never relative.

If smoke-tests 1–2 fail in practice (contradicting source), the fallbacks above fully recover determinism — still no FAIL condition. **De-scope to Option B (single rust-cc reference-result paper, drop the standard framing) is NOT triggered**: RDI does not pre-empt and no behavior blocks.

---

## D) Sources (all accessed 2026-05-16)

**RDI / absorption**
- rdi.berkeley.edu/blog/trustworthy-benchmarks (13-benchmark audit, Apr 2026; authors Wang, Mang, Cheung, Sen, Song)
- rdi.berkeley.edu/blog/trustworthy-benchmarks-cont (8 agent-benchmark exploits; "Don't trust the number. Trust the methodology.")
- moogician.github.io/blog/2026/trustworthy-benchmarks-cont ("…And What Comes Next" — BenchJack scope = benchmark eval pipelines only)
- github.com/benchjack/benchjack (BenchJack public, early preview; benchmark-vuln scanner, V1–V8; ships as a CC skill)
- github.com/moogician/trustworthy-env (open-source tool, 8-stage audit pipeline)
- rdi.berkeley.edu/agentx-agentbeats (AgentBeats AAA paradigm; research-agent competitions only)
- hal.cs.princeton.edu + arXiv 2510.11977 (HAL, ICLR 2026; reliability dashboard — model/agent granularity)
- hal.cs.princeton.edu/reliability (consistency/predictability/robustness/safety/self-awareness)
- inspect.aisi.org.uk + UKGovernmentBEIS/inspect_ai, /inspect_evals (Inspect, release 2026-05-08; substrate, not competitor)
- swebench.com / SWE-bench/SWE-bench; SWE-bench Pro (Scale SEAL) — model/agent layer
- getskillcheck.com (SkillCheck — indie static linter, Olga Safonova)
- Anthropic skill-creator-eval 2.0 coverage: tessl.io/blog/anthropic-brings-evals-to-skill-creator…; anthropics/skills skill-creator/SKILL.md (vendor self-certification, single-skill)

**CC behaviors (authoritative)**
- github.com/anthropics/claude-agent-sdk-python `src/claude_agent_sdk/types.py` @ `c352a50` — `PostToolUseHookSpecificOutput.updatedToolOutput` / `updatedMCPToolOutput` (ll. 422–437)
- github.com/anthropics/claude-agent-sdk-python `CHANGELOG.md` — #911 (`updatedToolOutput` any tool), #915 (`strict_mcp_config`), #909 (`can_use_tool` context), #865 (defer)
- github.com/anthropics/claude-agent-sdk-python `examples/tool_permission_callback.py` (`PermissionResultAllow(updated_input=…)` = input only)
- code.claude.com/docs/en/cli-reference — `--plugin-dir`, `--mcp-config`, `--strict-mcp-config` (verbatim flag text)
- code.claude.com/docs/en/agent-sdk/plugins — `SdkPluginConfig`, absolute paths, `system/init` verification
- code.claude.com/docs/en/agent-sdk/hooks — PostToolUse `updatedToolOutput` "replace … before Claude sees it"; MCP matcher `mcp__<server>__<action>`
- code.claude.com/docs/en/agent-sdk/permissions — permission eval order; modes
- code.claude.com/docs/en/hooks — **STALE**: omits `updatedToolOutput` for PostToolUse (contradicts SDK source — recorded risk)
- code.claude.com/docs/en/plugins-reference — `CLAUDE_PLUGIN_ROOT` exported to hooks + MCP/LSP subprocesses
