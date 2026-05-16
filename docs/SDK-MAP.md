# SDK-MAP.md — the Claude Agent SDK primitives assay MUST use

> Authoritative map from the **official** Claude Agent SDK docs. The
> re-architecture (agent-primary designer + native tiered independence) and
> all later steps MUST use these primitives — **no hand-rolled substitute
> where the SDK has a primitive** (goal SDK MANDATE). Every row cites the
> source. Cross-checked against the pinned installed SDK
> `claude-agent-sdk==0.2.82` (`.venv/.../claude_agent_sdk/types.py`), which
> is the binding ground truth when docs and code differ.

## Sources (accessed 2026-05-17)

- `https://code.claude.com/docs/en/agent-sdk/python` — Python API reference
  (canonical host; `docs.anthropic.com` / `docs.claude.com` /
  `platform.claude.com` 301/307-redirect here).
- `https://code.claude.com/docs/en/agent-sdk/subagents` — subagent
  definition + **context isolation** guarantees.
- `https://code.claude.com/docs/en/agent-sdk/sessions` — session model:
  `query()` is a fresh session each call; `resume`/`fork`/`continue` only
  *share* context.
- Secondary ground truth: installed `claude_agent_sdk` 0.2.82 source
  (`types.py`) — context7 `/anthropics/claude-agent-sdk-python` was 403 at
  access time; the pinned source is authoritative and was field-verified.

## The primitives (and the assay role each backs)

| SDK primitive | Exact API (verbatim) | assay role it MUST back |
|---|---|---|
| `query()` | `async def query(*, prompt: str \| AsyncIterable[dict], options: ClaudeAgentOptions \| None, transport=None) -> AsyncIterator[Message]` — **"Creates a new session each time."** | Each role invocation (generator / SUT / judge) is a **separate `query()`** ⇒ inherently DISJOINT context. The judge `query()` shares NOTHING with the generator `query()` except the prompt assay constructs. |
| Subagent **context isolation** | "Each subagent runs in its own fresh conversation. … The only channel from parent to subagent is the Agent tool's prompt string." Subagent **receives**: its own `AgentDefinition.prompt` + the Agent-tool prompt. **Does NOT receive**: the parent's conversation history, tool results, or system prompt. | The judge-isolation guarantee: a judge defined as an `AgentDefinition` (or a fresh `query()`) **cannot** see the generator's rationale or the proposed oracle — only what assay puts in its prompt (rubric + transcript + reference). |
| `AgentDefinition` | `@dataclass` fields (camelCase): `description:str` (req), `prompt:str` (req), `tools:list[str]\|None`, `disallowedTools`, `model:str\|None` (`'opus'\|'sonnet'\|'haiku'\|'inherit'\|<full id>`), `skills`, `mcpServers`, `maxTurns`, `background`, `effort`, `permissionMode`. Subagents **cannot** spawn subagents (no `Agent` in their `tools`). | Per-role agent with its own system prompt + **per-role model** + tool restriction. Generator/judge roles = distinct `AgentDefinition`s or distinct `query()` calls with distinct `options.model`. |
| Per-role model | `ClaudeAgentOptions.model` (whole session) **or** `AgentDefinition.model` (per subagent). | generator-model / SUT-model / judge-model selected independently; all-Claude ⇒ honest "same-family — directional, not REFERENCE" stamp; foreign-family judge = OPT-IN. |
| `ClaudeSDKClient` | `connect()/query(prompt, session_id="default")/receive_response()/receive_messages()/interrupt()/set_model()/disconnect()`; async context manager; **each `client.query()` continues the SAME session**. | Multi-step `plugin_flow` (one persistent session, real cross-step state) — already used by `run_sdk_flow`. NOT used for role isolation (it *shares* context — wrong for judge). |
| `can_use_tool` | `ClaudeAgentOptions.can_use_tool: CanUseTool` → `PermissionResultAllow(updated_input=…)` / `PermissionResultDeny(message,interrupt)`; **requires streaming prompt (`AsyncIterable[dict]`)**. | Mock layer deny+rewrite (already wired; streaming-prompt handled in `solver._query_prompt`). |
| `hooks` | `ClaudeAgentOptions.hooks: dict[HookEvent, list[HookMatcher]]`; `PostToolUse` → `hookSpecificOutput.updatedToolOutput`. | Mock injection / trace capture (already wired). |
| `create_sdk_mcp_server` | `create_sdk_mcp_server(name, version="1.0.0", tools=[SdkMcpTool]) -> McpSdkServerConfig`; `@tool(name, desc, schema)`. | In-process MCP stub for offline mocks (already wired). |
| `ResultMessage` | `subtype, duration_ms, is_error, num_turns, session_id, total_cost_usd: float\|None, usage: dict, model_usage: dict (per-model costUSD)`. | Honest measured cost / run-quality (`error_max_budget_usd` etc.); the **only** trusted cost source. |
| `setting_sources` | `ClaudeAgentOptions.setting_sources: list["user"\|"project"\|"local"] \| None` (`[]` disables). | Hermetic options use `["project"]`; subagent inherits project CLAUDE.md only via this. |
| Subagent detection | tool_use block `name == "Agent"` (renamed from `"Task"` v2.1.63; `system:init` tools list + `permission_denials[].tool_name` still say `"Task"` — check **both**); `parent_tool_use_id` non-null ⇒ inside a subagent. | `subagent` adapter trace slicing (already uses `parent_tool_use_id`). |

## Binding rules derived for the pivot

1. **Native independence = separate `query()` calls.** `query()` is a fresh
   session every time (cited). The generator run, the SUT run and the judge
   run are three independent `query()` invocations. There is no shared
   transcript; the *only* bytes the judge sees are the prompt assay builds.
   `resume`/`fork`/`continue` are the *context-sharing* primitives and MUST
   NOT be used between roles.
2. **Judge context-blindness is enforceable and SDK-native.** Either (a) a
   fresh `query()` whose prompt assay constructs from ONLY
   `rubric + transcript + reference`, or (b) an `AgentDefinition` judge
   (subagent context isolation guarantees no parent history/oracle leaks).
   The generator's rationale and the proposed oracle are NEVER placed in the
   judge prompt — asserted by a test.
3. **Per-role model is first-class** (`options.model` / `AgentDefinition.model`).
   All-Claude is allowed but honestly stamped "same-family — directional,
   not REFERENCE" and never auto-upgraded. A foreign-family judge is the
   OPT-IN path to REFERENCE, never required.
4. **No hand-rolled substitutes**: subagent isolation, per-role model,
   `can_use_tool`, hooks, `create_sdk_mcp_server`, `ResultMessage` cost are
   the SDK primitives — assay composes them, never re-implements them.
