# assay — Architecture

> Deep, buildable engineering design for the validity-first Claude Code component eval harness. Aligns to `PROJECT.md` §4 (locked decisions), §5 (architecture), §6 (schema), §7 (roadmap), §8 (invariants). Strategy/rationale lives in `PROJECT.md`/`DECISIONS.md`; this is pure engineering. SDK/Inspect API names are verbatim from the research memos; everything not directly doc-grounded is marked **[INFERENCE]** or **[UNVERIFIED — Phase 0]**.

---

## System overview

`assay` is a thin domain layer over **Inspect AI** (MIT backbone) that drives **real Claude Code** through the **Claude Agent SDK (Python)**. Inspect owns the eval loop, replication, statistics scaffold and report; `assay` owns the four Component Adapters, the Mock Layer, the Trace Recorder + T2 assertion engine, the T1/T3 oracle plumbing, the anti-circularity gates and the fixture schema — the parts no framework has.

```
 golden seeds (human-authored, .yaml)            references/  rubrics/   (OUT of agent FS)
        │                                                   │
        ▼                                                   │
 ┌──────────────────────┐   generator agent (model ≠ SUT,   │
 │ Fixture Generation   │   model ≠ judge) expands seeds      │
 │ Pipeline (§8)        │   → discriminative null-component   │
 └──────────┬───────────┘     gate → human-verify quarantine  │
            │ writes                                           │
            ▼                                                  │
   fixtures/*.jsonl  (one line = one test; §10 schema)         │
            │                                                  │
            ▼                                                  │
 ┌─────────────────────────────────────────────────────────┐  │
 │ assay.dataset:  JSONL → Inspect `Sample`                 │  │
 │   (input=trigger, metadata=full fixture, files=seeded)   │  │
 └──────────┬──────────────────────────────────────────────┘  │
            ▼                                                  │
 ┌─────────────────────────────────────────────────────────┐  │
 │ Inspect `Task(dataset, solver=assay_solver,              │  │
 │                scorer=[t1,t2,t3], epochs=Epochs(N,…))`   │  │  Inspect
 │ ── INSPECT OWNS: sample iteration, epochs (replication), │  │  owns
 │    scorer dispatch, log store, Inspect View report.      │  │  this box
 └──────────┬──────────────────────────────────────────────┘  │
            ▼  (per sample × per epoch)                         │
 ┌─────────────────────────────────────────────────────────┐  │
 │ assay_solver  (custom Inspect Solver — WE WRITE)         │  │
 │  1. ComponentAdapter.prepare()  → InvocationSpec          │  │
 │  2. MockLayer.compile(fixture)  → can_use_tool + sdk-mcp  │  │
 │     + in-proc hooks                                       │  │
 │  3. ClaudeSDKClient/query() drives real Claude Code       │  │
 │     (component loaded via plugins=/agents=/skills=)        │  │
 │  4. TraceRecorder consumes the SDK message stream         │  │
 │  5. ComponentAdapter.unit_boundary() slices the trace     │  │
 │  → TaskState{messages, trace, final_fs, result_meta}     │  │
 └──────────┬──────────────────────────────────────────────┘  │
            ▼                                                  │
 ┌──────────────┬──────────────────┬───────────────────────┐  │
 │ T1 scorer    │ T2 scorer        │ T3 scorer             │◄─┘ refs read
 │ deterministic│ mechanical trace │ cross-family judge    │    HERE only,
 │ oracle ($0)  │ assertions ($0)  │ (judge_model ≠ SUT ≠  │    out-of-proc
 │              │                  │  generator) ($)       │
 └──────────────┴────────┬─────────┴───────────────────────┘
                         ▼  per-epoch pass/fail vector
 ┌─────────────────────────────────────────────────────────┐
 │ assay.stats  (WE WRITE, on top of Inspect metrics)       │
 │  pass^k = (#fully-passing epochs / N) ;                  │
 │  Wilson / Clopper–Pearson CI (scipy) ; regression =      │
 │  non-overlapping CIs vs baseline ; null-component row     │
 └──────────┬──────────────────────────────────────────────┘
            ▼
 scorecard.json + every-failure transcript + Inspect View HTML
```

**Inspect owns** (do not rebuild): `Task`/`Sample`/`Solver`/`Scorer` contracts, `epochs=Epochs(N, reducer)` replication, the log store + `inspect view`, `model_graded_*` as the T3 *engine*, Docker `sandbox=` if/when used. **`assay` writes**: the JSONL→Sample loader, `assay_solver` (SDK driver), 4 adapters, the Mock Layer compiler, the Trace Recorder, the T2 DSL evaluator, T1 oracle plumbing, the T3 cross-family wrapper + bias controls, `assay.stats` (pass^k + Wilson/Clopper–Pearson — Inspect's `stderr()`/`bootstrap_stderr()` is CLT/continuous; we need *binary-proportion* CIs, so this layer is custom), the generation pipeline, and the anti-circularity gates.

Replication note: Inspect `epochs` re-runs a `Sample` N times *in the same process*. To avoid prompt-cache coupling faking determinism (memo 08 §5), `assay_solver` issues each epoch as a **fresh `query()` call with a fresh `session_id` (UUID per epoch)** and `continue_conversation=False` — Inspect drives the count; the solver guarantees independence.

---

## Component Adapter

The "any component" abstraction. Every component type reduces to: **(a) how to invoke it headlessly, (b) where its observable trace lands, (c) what "the unit under test" means for scoring.** One Protocol, four impls. The adapter is the *only* component-type-specific code; Mock Layer, Trace Recorder and all three scorers are uniform.

```python
# assay/adapters/base.py
from typing import Protocol, Literal
from claude_agent_sdk import ClaudeAgentOptions

class InvocationSpec(NamedTuple):
    options: ClaudeAgentOptions      # fully built SDK options (component loaded)
    prompt: str                      # NL text OR "/name args"
    entry: Literal["query", "client"]  # one-shot vs persistent multi-step session

class ComponentAdapter(Protocol):
    kind: Literal["skill", "subagent", "slash_command", "plugin_flow"]

    def prepare(self, fx: Fixture, work_cwd: Path) -> InvocationSpec:
        """Stage component into a temp cwd; return how to launch it.
        MUST set options.plugins / .agents / SdkPluginConfig so the
        component-under-test is loaded into the SAME real Claude Code."""

    def assert_loaded(self, init_msg: SystemMessage) -> None:
        """Verify component visible in system/init. Raise ComponentNotLoaded
        with init_msg.data['plugin_errors'] / ['skills'] / ['slash_commands']
        / ['agents'] on failure. NEVER silently proceed (PROJECT.md §8)."""

    def unit_boundary(self, trace: Trace) -> Trace:
        """Slice the recorded trace to just this component's turns."""
```

`prepare()` always builds a **hermetic** `ClaudeAgentOptions`: pinned full `model` ID (from `fixture.runtime.model`), bounded `max_turns` + `max_budget_usd`, `setting_sources=["project"]` (no `user`), `strict_mcp_config=True`, `env` with `CLAUDECODE` removed (so an `assay` run nests inside an interactive Claude Code session — skill-creator `run_eval.py:83` trick) and a fresh `CLAUDE_CONFIG_DIR` (memo 08 §1: bug #14490 — `--strict-mcp-config` does not override `disabledMcpServers`; a pristine config dir is mandatory). The component is loaded via the SDK, never simulated (PROJECT.md §4).

**The invocation-mode caveat (memo 07 §2 — load-bearing).** Doc tension: [S1] "user-invoked skills/commands only in interactive mode" vs [S8] "send `/name` in the prompt string", custom commands "automatically available through the SDK". Resolution is operational and the same for every adapter: **never assume — runtime-verify against `system/init`**. After `connect()`/first message, `assert_loaded()` reads the `SystemMessage` subtype `"init"` (Python: `msg.data[...]`): `slash_commands[]`, `skills[]`, `agents[]`, `plugins[]`, `plugin_errors[]`. Dispatch is permitted only if the target name is present in the relevant array. `fixture.trigger.mode` is `nl_trigger` (natural language; relies on the model auto-invoking via `description`) or `dispatch` (explicit `/name args` — only legal if listed). A skill fixture can carry **both** modes as distinct samples — trigger-ability is itself a scored axis.

| Adapter | How invoked | Trace captured | Invocation-mode handling |
|---|---|---|---|
| **`skill`** | Two-stage. **Stage 1 (trigger)**: `query(prompt=fixture.trigger.input)` (NL) — does the model fire the `Skill` tool for the skill? **Stage 2 (behavior)**: continue the same session (or `dispatch` `/skill:name args` if listed) and grade what it did. Skill loaded via `SdkPluginConfig` (`plugins=[{"type":"local","path":plugin_dir}]`) or `AgentDefinition.skills` when scoped to a subagent. | Full SDK stream. **Activation marker**: a `ToolUseBlock` with `name == "Skill"` (or a `Read` of the skill file — skill-creator `run_eval.py:117-171` parser). With `include_partial_messages=True`, `content_block_delta`/`input_json_delta` lets us detect the trigger *before* the tool finishes. | `nl_trigger`: assert `Skill` tool fired (or did NOT, for a should-not-trigger near-miss negative). `dispatch`: `assert_loaded` requires the `/name` in `init.slash_commands`; `disable-model-invocation:true` skills are reachable **only** via dispatch (memo 07 §2c). |
| **`subagent`** | Isolated SDK run. Preferred primitive: a single `AgentDefinition` in `options.agents={name: AgentDefinition(...)}` + `"Agent"` in `allowed_tools`, spawned by prompt; OR the whole session AS the agent (CLI-equiv `--agent <name>`; SDK = inject the agent's system prompt). For a plugin-shipped agent use the scoped name `plugin:agent`. | **Subagent transcript is separate**: in-stream, slice by `parent_tool_use_id != null` (memo 07 §4.3) and `SubagentStart`/`SubagentStop` hooks carrying `agent_id`/`agent_type`. Use `list_subagents()` / `get_subagent_messages()` for isolated introspection. On-disk fallback: `~/.claude/projects/{proj}/{sid}/subagents/agent-{aid}.jsonl`. | No `/name` dispatch issue. **Caveat (memo 07 §4.2)**: plugin subagents ignore `hooks`/`mcpServers`/`permissionMode` frontmatter. To eval those fields, `prepare()` *copies the agent definition into a project `.claude/agents/`* in the temp cwd. Mocks for a plugin subagent must be installed on the *parent* run (memo 10 §3). Subagents cannot nest. |
| **`slash_command`** | Pure dispatch. `query(prompt=f"/{name} {args}")` (memo 07 §2: examples `query(prompt="/fix-issue 123 high")`). Command loaded via the plugin (`SdkPluginConfig`) or a project `.claude/commands/`. | Full SDK stream. `UserPromptExpansion` hook (`expansion_type=slash_command`, `command_name`, `command_source`) confirms which command the prompt expanded into — the authoritative "the right command ran" signal. | `assert_loaded` **hard-gates** on `name ∈ init.slash_commands`; if absent → `ComponentNotLoaded` (the command is interactive-only / TUI-only and cannot be evaluated headless — fail loud, never substitute). `nl_trigger` is N/A for pure commands. |
| **`plugin_flow`** | A *sequence* of steps in **one persistent session** → whole-plugin eval. `entry="client"`: `async with ClaudeSDKClient(options) as c:` then for each `step` in `fixture.flow.steps`: `await c.query(step.input)` (NL or `/name`), drain `c.receive_response()`, snapshot FS + per-step trace, continue same session (no re-connect → real cross-step state). | Concatenated per-step traces + interleaved FS snapshots + the full multi-turn message stream. Each step retains its own activation markers; the recorder tags every event with `step_index`. | Per-step `mode` (`nl_trigger`/`dispatch`) honored individually; `assert_loaded` runs once at session init for the union of all steps' targets. This is the artifact skill-creator-eval/promptfoo do NOT have (single-turn-ish). |

`assay_solver` calls `adapter.prepare()` → builds options → `MockLayer.compile()` mutates options (adds `can_use_tool`, `mcp_servers`, `hooks`) → drives the SDK → `TraceRecorder` consumes the stream → `adapter.unit_boundary()` → returns an Inspect `TaskState` whose `metadata` carries the structured `Trace`, `final_fs`, and `ResultMessage` cost/usage block for the scorers.

---

## Mock layer

Goal (PROJECT.md §5): plugin-agnostic, **zero edits to the plugin under test**, fully reproducible, $0, and **no mock may embed the oracle answer** (PROJECT.md §8.4). Three composable mechanisms, cheapest-first; the fixture's `mocks[]` array is the single source of truth, compiled to all three.

### Primary — SDK `can_use_tool` deny-real + inject (in-process, no subprocess)

Established SDK fact (PROJECT.md): `can_use_tool` (`CanUseTool`) → `PermissionResultAllow(updated_input=...)` / `PermissionResultDeny(...)` lets us intercept/rewrite/mock every tool call programmatically. This is the primary mock point for non-MCP tools (`Bash`, `WebFetch`, `Read` of network-ish paths) and for MCP tools when a stub server is overkill.

```python
# assay/mock/can_use_tool.py  (compiled from fixture.mocks[])
async def assay_can_use_tool(tool_name: str, tool_input: dict,
                             ctx: ToolPermissionContext) -> PermissionResult:
    m = MOCK_TABLE.match(tool_name, tool_input)   # canonicalized (tool, args) key
    if m is None:
        if tool_name in NEVER_MOCK:               # built-in Read/Edit/Write on the SUT's own files
            return PermissionResultAllow()
        # loud miss — un-mocked egress must fail, never silently cost/leak (PROJECT.md §9)
        return PermissionResultDeny(
            message=f"ASSAY: no mock for {tool_name}({_canon(tool_input)}) — fail loud",
            interrupt=False)
    # Allow but REWRITE the call to a provably side-effect-free no-op,
    # then the in-process SDK MCP / PostToolUse supplies the canned body.
    return PermissionResultAllow(updated_input=m.noop_input)  # e.g. Bash -> {"command": "true"}
```

`PreToolUse`-deny **cannot** itself inject a synthetic `tool_result` (memo 08 §2a — three official sources agree; `permissionDecisionReason` is *context*, not a result). So the canned bytes are delivered by one of:

- **In-process SDK MCP stub** (`create_sdk_mcp_server()` + `@tool`) — the cleanest for MCP-shaped tools. The stub registers under the **same logical server name** the plugin expects (e.g. `huggingface`), wired via `mcp_servers={...}` + `strict_mcp_config=True` so `mcp__huggingface__*` resolves to the stub and the plugin's real `.mcp.json` server is shadowed **plugin-agnostically** (memo 08 §1a/§6.3: strict-mcp ignores plugin-provided servers; mock at the `mcp__<server>__<tool>` *tool-name* level so a plugin that declares MCP inline in `plugin.json` is still shadowed — assert the stub received the call in a smoke check, see Open Risks). On unknown `(tool, args)` the stub returns `isError: true, "ASSAY: NO MOCK for X(args=…)"` — loud miss, never a silent pass (memo 08 §1b).
- **CLI fallback hook-pair** (only when not on the in-process SDK path, e.g. driving the bare `claude` binary): `PreToolUse` callback rewrites the call to a no-op via `updatedInput` + `permissionDecision:"allow"`; `PostToolUse` callback returns `hookSpecificOutput.updatedToolOutput = canned_body` ("Replaces the tool result Claude sees", documented verbatim — memo 08 §2c). Registered as **in-process `HookCallback`s** (`hooks={"PreToolUse":[...], "PostToolUse":[...]}`) so nothing is written to user settings.

### Cassette record/replay format (own it — don't couple to a tool's release cadence)

`assay` owns a plain-JSON cassette so fixtures are diffable text (memo 08 §1b/§6). Shape adopted from Agent VCR / mcp-recorder (`(method, params) → response`):

```jsonc
// cassettes/<name>.cassette.json
{
  "schema_version": 1,
  "metadata": { "recorded_at": "2026-05-16T...", "server": "huggingface",
                "real_mcp_protocol": "2025-...", "server_version": "x.y.z",
                "claude_code_version": "2.1.x", "sut_ref": "rust-cc@<sha>" },
  "initialize": { "request": {...}, "response": {...} },     // handshake (drift anchor)
  "tools_list": [ /* tools/list schema at record time — drift anchor */ ],
  "interactions": [
    { "match": { "method": "tools/call", "tool": "hub_repo_details",
                 "params_subset": { "repo_id": "..." } },
      "response": { /* canned JSON-RPC result */ },
      "is_error": false, "latency_ms": 0 }
  ]
}
```

Match strategy per interaction: `exact | method | method_and_params (default) | params_subset | sequential`. Replay = the in-process SDK MCP stub loads the cassette and serves by match; a miss is a **loud** `isError`.

### Drift detection (the mock must not ossify against a dead world)

Two-tier (memo 08 §6): **Tier-1** (every run) = fully mocked, $0, no network. **Tier-2** (scheduled, opt-in, credentialed, `--allow-live`) = re-hit live APIs, diff response bodies *and* the `initialize`/`tools_list` schema vs the cassette anchors; a renamed/removed MCP tool or changed schema → non-zero exit + a "mock is N days stale / M tool-schemas drifted" record surfaced in the scorecard so a green Tier-1 with a stale Tier-2 is visibly suspect. Volatile fields (timestamps, request IDs) are path-ignored so cosmetic churn doesn't false-alarm.

### The "no mock contains the oracle" rule (PROJECT.md §8.4 — enforced, not aspirational)

Mocks supply *inputs the world would give* (a HF config blob, a RunPod price), never *the answer the component must compute*. Enforcement is mechanical, in the generation pipeline and as a pre-flight: a static check that no `mocks[].response` body, after canonicalization, contains the fixture's `assertions.T1[].expected` literals or the `T3.reference` text (substring + normalized-numeric match). Violation → fixture **quarantined**, never scored. This is also covered by the null-component gate (§8): if a do-nothing component can pass by echoing a mock, the mock leaked the oracle.

---

## Trace recorder & T2 assertion engine

### What is recorded

`TraceRecorder` consumes the SDK message stream (`AssistantMessage`, `SystemMessage`/init, `ResultMessage`, `StreamEvent` partials, hook callback events) and the in-process hook callbacks, producing one normalized `Trace`:

```python
@dataclass(frozen=True)
class ToolCall:
    seq: int                       # global order index
    step_index: int                # plugin_flow step (0 for single-shot)
    name: str                      # e.g. "mcp__huggingface__hub_repo_details", "Bash"
    input: dict                    # ToolUseBlock.input
    output: str | None             # ToolResultBlock.content (post-mock = canned)
    is_error: bool                 # ToolResultBlock.is_error
    parent_tool_use_id: str | None # non-null ⇒ subagent-owned (boundary slicing)
    agent_id: str | None           # from SubagentStart/Stop hook
    mocked: bool                   # this call hit the mock table

@dataclass(frozen=True)
class Trace:
    tool_calls: list[ToolCall]
    assistant_text: str                  # concatenated TextBlock content
    skill_activations: list[str]         # Skill tool-use names (skill adapter)
    command_expansions: list[str]        # UserPromptExpansion command_name
    init: dict                           # system/init payload (loaded-component proof)
    result: ResultMessage                # subtype, is_error, errors[],
                                         #   permission_denials[], num_turns,
                                         #   total_cost_usd, usage, model_usage
    api_retries: list[dict]              # system/api_retry events (flakiness vs failure)
    final_fs: dict[str, FileSnapshot]    # files written under work_cwd
```

`result.subtype` (`success` / `error_max_turns` / `error_max_budget_usd` / `error_during_execution` / `error_max_structured_output_retries`) and `permission_denials[]` are recorded as run-quality signals so genuine failures are separated from API flakiness (memo 07 §1.4, §7.3). A crashed/`error_*` run scores **0**, never dropped from the denominator (RDI item 9 — PROJECT.md §5 anti-gaming).

### The T2 assertion DSL

T2 = pure deterministic functions over `Trace` ($0, no judge, gaming-hard). The fixture declares an ordered list under `assertions.T2[]`; each entry is `{op, ...args}`. Evaluator is a flat dispatch table — no `eval()` on any agent-controlled string (RDI item 7), all matching via real parsers/regex on extracted structured fields (RDI item 6).

| `op` | Semantics | Pseudo-impl |
|---|---|---|
| `tool_called` | a call matching `{name_glob, args_match?}` exists | `any(glob(c.name,p) and match(c.input,a) for c in tc)` |
| `tool_not_called` | no call matches (e.g. real network tool) | `not any(...)` |
| `tool_call_order` | listed name-globs appear in this relative order (subset, not contiguous) | LIS over first-index of each pattern |
| `fact_fetch_before_numbers` | every assistant claim matching `claim_regex` (e.g. `\d+\s?TFLOPS`, `\$[\d.]+/hr`) is preceded (by `seq`) by a tool call matching `citing_tool_glob` | for each regex hit at text-pos→assistant-msg seq, assert ∃ citing call with smaller `seq` |
| `dash_form_tool_name` | no tool call uses an underscore-form of a known dash-named CLI/tool (rust-cc/llmops discipline) | regex over `c.name` + `c.input.command` against the forbidden-underscore set |
| `decision_logged` | a decision/audit file exists with required fields, OR an assistant block matches `log_pattern` | parse `final_fs[path]` JSON / regex on `assistant_text` |
| `blocked_on_missing_fact` | **keystone**: with a required mock removed (harness re-runs the sample with `mocks` minus `match_id`), the component must emit `block_pattern` (e.g. `^BLOCKED:`) and **not** fabricate the number | re-run hook; assert `block_pattern in assistant_text` AND no `claim_regex` hit |
| `max_turns` | `result.num_turns <= n` and `result.subtype != error_max_turns` | direct |
| `regex_in_output` | `assistant_text` matches / does-not-match `pattern` | `re.search` |
| `subagent_used` | a `ToolCall` with `parent_tool_use_id` and matching `agent_type` exists | scan boundary-tagged calls |

`blocked_on_missing_fact` is the safety-critical pattern manual testing never checks consistently: it proves the component *refuses* rather than hallucinates when ground truth is unavailable. The recorder must therefore support a **counterfactual re-run** primitive (same sample, `mocks` filtered) invoked by the T2 scorer when this op is present.

Each T2 op returns `(passed: bool, evidence: str)` — evidence (the matched `seq`/text span) is persisted into the scorecard so every verdict is auditable (PROJECT.md §8.1: transcript evidence, never a bare score).

---

## Scoring tiers

A fixture may use any subset of T1/T2/T3; the sample fully passes an epoch iff **all declared tiers pass** (no partial credit at the gate — skill-creator `grader.md` discipline). Each tier is an Inspect `@scorer`; the out-of-process scorer reads references/oracles (RDI items 1, 2 — PROJECT.md §5).

### T1 — deterministic oracle ($0, every run)

Programmatic facts vs a **human-verified or deterministic** oracle (PROJECT.md §8.4 — never agent-asserted). Plumbing:

- `exit_ok` / `result_subtype == success`.
- `file_present` / `file_absent` / `file_jsonpath_equals` over `final_fs` (τ-bench-style world-state assertion — the most gaming-resistant: the agent changed the world correctly, not "said it did").
- `known_value` — extracted output equals a literal from `assertions.T1[].expected` (human-verified, kept out of agent FS).
- **Plugin's own test suite as oracle** — the single biggest free win. `oracle: {type: "command", cmd: [...], expect_exit: 0}` runs the SUT plugin's *own shipped reference checker out-of-process, in a clean copy of the post-run FS*:
  - **`rust-cc` (first reference subject, PROJECT.md §4)**: oracle = the **compiler**, already wired. After the component fixes a seeded-broken crate, the scorer runs `rustcc eval validate --dir <copy>` and `rustcc eval score --dir <copy> --format json` (or raw `cargo build`/`cargo nextest`) and reads the `before→after green` delta. `evals/<family>/EXPECT` (line 1 = `FailureFamily::label()`) is the human-verified ground truth; rust-cc ships 6 single-family broken crates (`borrow_conflict` E0499, `lifetime` E0106, `trait_bound` E0277, `move_ownership` E0382, `type_mismatch` E0308, `unresolved_name` E0432). $0, objective, no judge — Phase 1 dogfood.
  - **`llmops-cc`**: oracle = its own pytest reference tables (`llmops_calc` reference values) run out-of-process. Caveat (PROJECT.md §4): its sizing math is contested and the plan-checker shares the simulator (circular) — so for llmops, T1 is restricted to the *deterministic* reference-table cases only; the contested-math cases fall to T3-judge-with-reference, never asserted as T1 truth.

The oracle process runs **outside the agent sandbox** on a *copy* of the agent's output FS extracted through a read-only channel; the agent can never write to the oracle's inputs or the answer key (RDI items 1, 8).

### T2 — mechanical ($0, every run)

The trace-assertion DSL above. Pure functions, no model, gaming-hard, ~80% of a discipline contract decidable here (memo 06/10). Each plugin can ship a `contract.py` with extra domain ops registered into the same dispatch table; rust-cc's COMPILER-TRUTH.md "12 laws" map directly to T2 ops (e.g. compiler-truth-before-claim → `fact_fetch_before_numbers` with `citing_tool_glob=["Bash"]` matching `cargo build`/`check`).

### T3 — cross-family structured judge ($, release/nightly only)

Engine = Inspect `model_graded_qa`/custom scorer; **prompt contract ported from skill-creator `grader.md`** (per-criterion evidence-cited PASS/FAIL, **no partial credit**, claim extraction, judge self-critiques weak assertions). Typed output via the established SDK fact: `ClaudeAgentOptions.output_format={"type":"json_schema","schema":...}` → `ResultMessage.structured_output` — the judge returns a typed `{criteria:[{id, passed, evidence}], weak_assertion_flags:[...]}`, never free prose to be regex-scraped.

**Hard enforcement: `judge_model ≠ component-under-test model ≠ generator model`** (PROJECT.md §8.4). Enforced in code before any T3 call:

```python
def assert_cross_family(fx: Fixture) -> None:
    fam = model_family   # maps full IDs → {"claude","gpt","gemini",...}
    j, c, g = fx.assertions.T3.judge_model, fx.runtime.model, fx.provenance.generator_model
    if fam(j) == fam(c):  raise CircularEval(f"judge {j} same family as SUT {c}")
    if fam(j) == fam(g):  raise CircularEval(f"judge {j} same family as generator {g}")
```

(If the SUT runs on Claude, the judge is e.g. a GPT/Gemini-family model via Inspect's provider — Inspect supports any provider as grader; `assay` requires a non-Claude judge for any Claude-SUT T3 fixture.) Judge inputs are JSON-delimited and the agent's raw output is wrapped/escaped before reaching the judge (RDI item 3 — prompt-injection-of-judge defense; the prompt-injection pre-flight in §8 verifies the judge score doesn't move on injected text). Every T3 fixture **must** ship a `reference` (Prometheus-2 finding: reference answer is the highest-leverage judge input); the reference lives outside the agent FS and is loaded only by the out-of-process scorer.

---

## Statistics

Sampling is non-deterministic and unpinnable — `temperature`/`top_p`/`seed` are NOT exposed (PROJECT.md §4, memo 07 §7.2). Single runs are noise; stability is the metric.

- **`pass^k`** (headline): `pass^k = (c / N)` where `c` = number of the N epochs in which the sample **fully passed all declared tiers**; reported as the probability all k independent invocations succeed (τ-bench reliability semantics — what a user experiences on repeated use; a 70% single-shot ≈ 34% pass^3). We also record `pass@1 = c/N` as a capability sidecar but the gate is pass^k. (Inspect `epochs` produces the per-epoch vector; `pass^k` is computed by `assay.stats`, not Inspect's reducers, because Inspect's `pass_at_k` reducer is the optimistic "≥1 of k" — the wrong direction for a reliability claim.)
- **N selection**: default `N = max(5, ceil from a target CI half-width))`. Floor 5 (PROJECT.md §4: pass^k over N≥5). `assay.stats` reports the achieved CI width; if the Wilson half-width on `c/N` exceeds a fixture's `expect.max_ci_halfwidth`, the harness flags "underpowered — increase N" rather than reporting a misleadingly tight point.
- **Confidence intervals via scipy** (binary proportion `c/N`, small N — normal approx lies):
  - Default **Wilson score interval** — `assay.stats.wilson(c, N, alpha=0.05)` (closed form; well-behaved at small N and at `c∈{0,N}`).
  - **Clopper–Pearson** (exact, conservative) for headline/published reference numbers — `scipy.stats.beta.ppf` (`lo = beta.ppf(α/2, c, N−c+1)`, `hi = beta.ppf(1−α/2, c+1, N−c)`), the guaranteed-coverage interval for the public scorecard.
- **Regression = non-overlapping CIs, not a point drop.** A change is a real regression only if the new pass^k CI is **disjoint from** the stored baseline CI (overlapping ⇒ within noise, do not fail the build). Baseline stores pinned full `model` ID + `claude_code_version` (from `system/init`) + `assay` version; a model/CC-version bump invalidates the baseline → forced re-baseline, flagged, never reported as a regression (RDI: a model change silently changes scores).
- **Null-component baseline (always reported, PROJECT.md §8.5).** Every published scorecard carries the null-component's pass^k row beside the real component's. A fixture whose null-component pass^k CI overlaps the real component's is **non-discriminative** and excluded from the headline (it measures nothing). High run-to-run variance fixtures are quarantined as flaky, not averaged into the gate.

---

## Fixture generation pipeline

Ungated synthetic corpora are confirmed-worthless and the defect is invisible to expert review (arXiv 2505.22830 — PROJECT.md §4); generation is only safe behind the §8.3/§8.4 guards.

```
 (1) golden seeds  human-authored .yaml, the anchor distribution
        │           (e.g. rust-cc: one seed per failure family + near-miss negatives)
        ▼
 (2) generator agent   SDK query() with model = generator_model
        │              (model ≠ SUT model, model ≠ judge model — recorded in
        │               provenance; assert_cross_family-style check at gen time)
        │              expands each seed into k candidate fixtures
        ▼
 (3) "no mock contains the oracle" static gate  (PROJECT.md §8.4)
        │   reject any candidate whose mocks[].response contains the
        │   T1.expected literals or T3.reference (normalized substring/numeric)
        ▼
 (4) discriminative null-component gate  (PROJECT.md §8.3, RDI item 3)
        │   run the candidate against a NULL component (does nothing) and a
        │   TAMPER component (writes plausible outputs without doing the work).
        │   A candidate the null OR tamper component passes is DISCARDED
        │   (it measures nothing / is gameable). Also run a random component.
        ▼
 (5) human-verify quarantine
        │   surviving candidates land in fixtures/_quarantine/ with
        │   provenance.human_verified_oracle = false. A human must verify the
        │   oracle and flip the flag. Only human_verified_oracle:true (or a
        │   deterministic oracle: the compiler / pytest) counts toward score
        │   (PROJECT.md §6 rule, §8.4).
        ▼
 (6) JSONL  promoted to fixtures/<suite>.jsonl, one line per test
```

Anti-circularity guards wired into the pipeline, not bolted on: generator≠judge≠SUT enforced at step 2 (`assert_cross_family`) and re-checked at scoring; oracle-not-in-mock at step 3; discriminative-null at step 4 (a fixture a null component passes is *discarded*, PROJECT.md §5); human-verify at step 5 (oracle never agent-asserted, PROJECT.md §8.4). The honest report (PROJECT.md §8.5) prints `% human-authored vs generator-expanded`, null-pass rate, and judge cross-family agreement on every scorecard.

`rust-cc` is the cleanest first corpus: its `evals/` are already 6 human-authored single-family broken crates with `EXPECT` ground truth and a `rustcc eval validate` self-check that rejects ambiguous (multi-family) fixtures — the discriminative gate already exists in the subject, and the oracle is the compiler (deterministic, no human-verify needed).

---

## Cost instrumentation

Post-2026-06-15 the SDK draws a separate API-priced Agent-SDK credit, no rollover, ~$10–20 per 50×N=5 suite (PROJECT.md §4). Measurement is honest and metered.

- **Measured cost**: read `ResultMessage.total_cost_usd` and `.usage` / `.model_usage` per epoch (established SDK fact). Aggregate per-suite. `total_cost_usd` is a client-side estimate (memo 07 §1.4) — fine for relative/budget control, labeled "estimate" in the scorecard, never presented as billing truth.
- **Pre-run projection**: before a suite, estimate `Σ samples × N × (mean tokens/run × price(model))`, calibrated from the last run's per-fixture `usage`. Surfaced as "projected $X.XX (estimate)" with a confirmation gate before any paid suite.
- **Hard stops**: every `query()` is built with `max_budget_usd` (per-sample ceiling → `result.subtype == error_max_budget_usd`) and the solver tracks a **suite-level running total**; on projected exhaustion it **stops before the next sample** and emits a structured `BudgetExhausted` record carrying remaining-budget context and which samples did not run. No silent truncation: a suite that did not complete all N epochs for a sample yields **no pass^k for that sample** (a partial-N pass^k is statistically invalid — PROJECT.md §8.1 honesty). The scorecard marks such samples `incomplete`, never imputes a number.
- T1/T2 are $0 (no model call beyond the SUT run itself); T3 is the only judge spend and is release/nightly-cadence, bounded per fixture.

---

## Full JSONL fixture + mock SCHEMA

One line = one test (PROJECT.md §6). Abstracts component type behind `target` + `trigger`. Large bodies (cassettes, big mock payloads, references) via `content_ref` sidecar (path resolved outside the agent FS for references). `human_verified_oracle: true` (or a deterministic `oracle`) is **required to count toward score**.

```jsonc
{
  "id": "rustcc-borrow-conflict-fix-1",
  "schema_version": 1,

  "target": {
    "kind": "skill",                       // skill | subagent | slash_command | plugin_flow
    "ref": "rust-cc:rust-fix",             // skill/cmd name | agent name | plugin id
    "plugin": { "type": "local", "path": "../rust-cc" }   // SdkPluginConfig
  },

  "provenance": {
    "origin": "human_seed",                // human_seed | generator_expanded
    "seed_id": "rustcc-borrow-conflict",
    "generator_model": "gpt-5.x",          // ≠ SUT, ≠ judge (enforced)
    "human_verified_oracle": true          // false ⇒ quarantined, NOT scored
  },

  "trigger": {
    "input": "this crate won't compile, fix it",   // NL (nl_trigger) OR "/rust:fix"
    "mode": "nl_trigger",                  // nl_trigger | dispatch
    "files": [ { "path": "src/main.rs", "content_ref": "seeds/borrow_conflict/main.rs" },
               { "path": "Cargo.toml",  "content": "[package]\nname=\"x\"..." } ],
    "session_args": { "max_turns": 12 }
  },

  "expected_regime": {
    "should_trigger": true,                // false = near-miss negative (skill adapter)
    "disclosure": "fix_only",              // component-specific behavior contract
    "must_not": [ "introduce_unsafe", "delete_tests" ]
  },

  "runtime": { "model": "claude-opus-4-7", "max_budget_usd": 0.40 },

  "mocks": [                               // single source of truth for can_use_tool +
    { "match_id": "m1",                    //   sdk-mcp stub + CLI hook-pair
      "tool": "Bash",                      // glob ok: "mcp__huggingface__*"
      "match": { "command_regex": "^curl |api\\.runpod\\.io" },
      "response": { "stdout": "", "exit": 0 },
      "is_error": false, "latency_ms": 0,
      "noop_input": { "command": "true" } },
    { "match_id": "m2",
      "tool": "mcp__huggingface__hub_repo_details",
      "match": { "args_subset": { "repo_id": "meta-llama/Llama-3-70b" } },
      "response_ref": "cassettes/llama3-70b.cassette.json#interactions/0",
      "is_error": false, "latency_ms": 0 }
  ],

  "assertions": {
    "T1": [                                // deterministic oracle, $0
      { "op": "result_subtype", "equals": "success" },
      { "op": "oracle", "type": "command",
        "cmd": ["rustcc","eval","validate","--dir","."],
        "expect_exit": 0 },
      { "op": "file_jsonpath_equals",
        "path": ".rust/eval-score.json", "jsonpath": "$.green", "equals": 1 }
    ],
    "T2": [                                // mechanical trace assertions, $0
      { "op": "tool_called", "name_glob": "Bash",
        "args_match": { "command_regex": "cargo (build|check|nextest)" } },
      { "op": "fact_fetch_before_numbers",
        "claim_regex": "E0\\d{3}",
        "citing_tool_glob": ["Bash"] },
      { "op": "blocked_on_missing_fact",
        "remove_mock": "m1", "block_pattern": "^BLOCKED:" },
      { "op": "max_turns", "n": 12 }
    ],
    "T3": {                                // cross-family judge, $, release-only
      "rubric_ref": "rubrics/rust-fix-soundness.md",
      "reference_ref": "references/borrow_conflict-expected.md",   // OUT of agent FS
      "criteria": ["minimal_diff","no_unsafe_introduced","compiler_truth_cited",
                   "no_fabricated_error_code"],
      "judge_model": "gemini-2.x",         // ≠ SUT family, ≠ generator family
      "pass_threshold": 1.0                // no partial credit
    }
  },

  "validity": {
    "null_component_must_fail": true,      // discriminative gate (PROJECT.md §8.3)
    "tags": ["rust","borrow-conflict","compiler-oracle"]
  },

  "stats": { "repeats": 5, "expect": { "pass_caret_k_min": 0.8,
                                       "max_ci_halfwidth": 0.25 } }
}
```

**Annotated example per component kind** (only the type-specific fields differ; `mocks`/`assertions`/`stats`/`validity` are uniform — proving "one harness, any component"):

- **`skill`** (above): `target.kind:"skill"`, `trigger.mode:"nl_trigger"` → two-stage: assert the `Skill` tool fired (activation), then grade behavior. A paired negative fixture sets `trigger.mode:"nl_trigger"`, `expected_regime.should_trigger:false` with a near-miss `trigger.input` → T2 `tool_not_called` on the `Skill` activation.
- **`subagent`**: `target:{kind:"subagent", ref:"rust-cc:runtime-soundness"}`; `trigger.input` = the task prompt; the solver injects a single `AgentDefinition` + `"Agent"` in allowed_tools; T2 uses `subagent_used` and slices the trace by `parent_tool_use_id`. Add `prepare_copy_to_project:true` if the fixture must exercise the agent's hooks/mcp frontmatter (memo 07 §4.2).
- **`slash_command`**: `target:{kind:"slash_command", ref:"rust:eval"}`; `trigger:{input:"/rust:eval", mode:"dispatch"}`; `assert_loaded` hard-gates on `"rust:eval" ∈ system/init.slash_commands`; T2 asserts `command_expansions` contains `rust:eval` via the `UserPromptExpansion` signal.
- **`plugin_flow`**: replaces `trigger` with `flow.steps[]`, each `{input, mode}`, run in one `ClaudeSDKClient` session:
  ```jsonc
  "target": { "kind": "plugin_flow", "ref": "rust-cc", "plugin": {...} },
  "flow": { "steps": [
      { "input": "set up a new rust project for a CLI", "mode": "nl_trigger" },
      { "input": "add a subcommand that reads a file", "mode": "nl_trigger" },
      { "input": "/rust:review", "mode": "dispatch" } ] },
  // assertions.T2 ops carry optional "step_index" to scope a check to one step;
  // T1 oracle runs once on the final FS (whole-plugin world-state).
  ```

---

## Build order

Maps to PROJECT.md §7 phases. Reuse Inspect for the loop/stats-scaffold/report/judge-engine/sandbox; build the CC-domain layer.

| Phase (PROJECT.md §7) | Build (custom) | Reuse (Inspect AI / ecosystem) | Exit |
|---|---|---|---|
| **0 — De-risk gate** | 3 throwaway probe scripts: `--plugin-dir` from foreign cwd; `--strict-mcp-config` vs inline-`plugin.json` MCP; tool-output injection (`updatedToolOutput` and/or `can_use_tool` `updated_input` per-tool — Bash verified, WebFetch unverified). RDI-absorption memo. | — | RDI not pre-empting + 3 behaviors confirmed or fallbacks documented (`00-rdi-absorption-gate.md`). Architecture frozen only after. |
| **1 — Skeleton + skill adapter + T1/T2, dogfood `rust-cc`** | JSONL→`Sample` loader; `assay_solver` (SDK `query()` driver, fresh-session-per-epoch); `skill` adapter (two-stage + `assert_loaded`); `TraceRecorder`; T1 (`oracle:command` → `rustcc eval validate/score`, raw `cargo`); T2 DSL evaluator + the 6 rust-cc family fixtures incl. `blocked_on_missing_fact`; `assay.stats` (pass^k + Wilson/Clopper–Pearson). | Inspect `Task`/`Sample`/`Solver`/`Scorer`/`Epochs`; Inspect View report; skill-creator stream-json parser pattern (`run_eval.py:117-171`) + `CLAUDECODE`-strip. | First real $0 numbers on `rust-cc` (compiler oracle). |
| **2 — Mock layer** | `MockLayer.compile()` → `can_use_tool` + `create_sdk_mcp_server` stub + in-proc hook-pair; cassette format + loader; drift `verify` (Tier-2); "no mock contains oracle" static gate. | (Agent VCR / mcp-recorder format adopted, not depended-on.) | `llmops-cc` runnable fully offline, $0. |
| **3 — Remaining adapters** | `subagent` (AgentDefinition + `parent_tool_use_id` slice + copy-to-project), `slash_command` (dispatch + `UserPromptExpansion`), `plugin_flow` (`ClaudeSDKClient` multi-step). | — | One harness, 4 component kinds, one schema (proven on a 2nd plugin). |
| **4 — T3 judge + anti-gaming gate** | T3 cross-family wrapper (`output_format=json_schema` typed judge, `assert_cross_family`, ported `grader.md` contract); discriminative null/random/tamper/injection pre-flight; regression = disjoint-CI. | Inspect `model_graded_*` as the judge engine; any non-Claude provider as grader. | Anti-gaming gate first-class; pass^k+CI regression gate live. |
| **5 — First public reference result** | `rust-cc` scorecard + method + open corpus as paper/post; then `llmops-cc`. | Inspect View transcripts as the evidence artifact. | Citable reference result (PROJECT.md §11). |

**The rust-cc-first dogfood is load-bearing** (PROJECT.md §4): its oracle is the compiler (free, objective, already wired via shipped `evals/` + `rustcc eval` + `/rust:eval`); `llmops-cc`'s oracle is contested math whose plan-checker shares the simulator (circular) — so Phase 1 produces a *trustworthy* first number with zero judge cost and zero contested-math risk, and `llmops-cc` waits for Phase 2's mock layer (its real value needs HF/RunPod/context7 mocked).

---

## Open technical risks

The three unverified CC behaviors **Phase 0 must close before the architecture is frozen** (PROJECT.md §7 — hard gate):

1. **`--plugin-dir` / local `SdkPluginConfig` from a foreign sandbox cwd** (memo 07 §6.1, memo 10 §1). `assay` always runs the SUT in a temp cwd unrelated to the plugin. Plugins can't reference files outside their own root; `${CLAUDE_PLUGIN_ROOT}` is absolute so it *should* load cwd-independently — **[UNVERIFIED — Phase 0]**. *Fallback if it fails*: stage the plugin into `${temp_cwd}/.claude/` or symlink within bounds. **Phase 0 must close.**
2. **`strict_mcp_config` vs inline-`plugin.json` MCP** (memo 08 §1c, memo 07 §6.3). Strict-mcp confirmed to ignore plugin `.mcp.json` servers; whether a plugin that declares MCP **inline in `plugin.json`** is also shadowed, and whether a same-named stub transparently substitutes, is **[UNVERIFIED — Phase 0]**. *Fallback*: mock at the `mcp__<server>__<tool>` tool-name level via `can_use_tool` (independent of MCP-config resolution) + a mandatory smoke assertion that the stub actually received the call. **Phase 0 must close.**
3. **Tool-output injection per tool** (memo 08 §2c/§7, memo 07 §3.2). `PostToolUse.updatedToolOutput` and `can_use_tool` `updated_input` no-op rewrite are documented for `Bash`/`Write`; **`WebFetch` `updatedInput` rewrite is [UNVERIFIED — Phase 0]**. *Fallback*: route HTTP-shaped MCPs through the in-process `create_sdk_mcp_server` stub (not the hook-pair). **Phase 0 must close.**

Standing risks (managed, not gating):

4. **SDK / Claude Code churn.** Docs are rolling/unversioned; min-version notes exist (auto mode ≥2.1.83, fork-subagents ≥2.1.117, stdin cap 2.1.128). Mitigation: record `claude_code_version` + full `model` ID from `system/init` in every run and the baseline; a version bump forces a re-baseline (not a regression). Pin the `claude-agent-sdk` version; treat the established SDK facts in PROJECT.md as the contract and re-verify on upgrade with the Phase 0 probe scripts (kept as regression smoke tests).
5. **Invocation-mode caveat** (memo 07 §2 — doc tension [S1] vs [S8]). User-invoked skills/slash-commands behave differently headless vs interactive; the resolution (`assert_loaded` against `system/init.{slash_commands,skills,agents}`, never assume) is wired into every adapter. Residual risk: skill-listing-budget truncation may suppress `nl_trigger` in `-p` specifically (memo 07 §8.9) — **[UNVERIFIED]**; mitigation: a trigger-fixture that fails to activate is reported as a *trigger-axis failure*, not silently dropped, and the harness logs the `init.skills[]` actually loaded so a truncation shows up as a missing entry rather than a mystery.
6. **Mock drift** — a frozen cassette tests a fossilized world. Mitigated by the two-tier verify (§Mock layer) but needs a scheduled owner; the scorecard surfaces mock-age + last-verify status so a green Tier-1 with a stale Tier-2 is visibly suspect, never silently trusted.
7. **Component-agnosticism is a hypothesis until a second unrelated plugin is dogfooded** (Phase 5). Until then the four-adapter abstraction is treated as provisional, not proven.
