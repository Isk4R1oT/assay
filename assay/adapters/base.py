"""Component Adapter — the "any component" abstraction (ARCHITECTURE.md).

One Protocol, four impls. The adapter is the ONLY component-type-specific
code; the Mock Layer, Trace Recorder and all three scorers are uniform.

`prepare()` always builds a HERMETIC `ClaudeAgentOptions` (ARCHITECTURE.md):
pinned full model ID, bounded `max_turns` + `max_budget_usd`,
`setting_sources=["project"]` (no user), `strict_mcp_config=True`, `env` with
`CLAUDECODE` stripped (so an assay run can nest inside an interactive Claude
Code session — skill-creator trick). The component is loaded via the SDK using
an ABSOLUTE plugin path (Phase-0 carry), never simulated (PROJECT.md §4).

ENGINEERING FINDING (verified live 2026-05-16, scripts/probe_sdk.py — a
documented fallback, not a re-scope): the ARCHITECTURE "fresh
`CLAUDE_CONFIG_DIR`" rule (bug #14490, `disabledMcpServers`) is a *Phase-2
mock-determinism* concern and is INCOMPATIBLE with auth — a pristine config
dir has no credentials and every API call fails. For Phase-1 rust-cc (no
mocks, compiler oracle, `strict_mcp_config=True` already suppresses the
plugin's inline MCP — confirmed live: `init.mcp_servers == []`) the harness
inherits the real `~/.claude` auth. `assay_config_dir` is opt-in for Phase 2.

ENGINEERING FINDING: `system/init.data` carries NO `skills`/`slash_commands`
arrays for plugin-loaded components — only `plugins` (`[{name,path,source}]`)
and `agents` (`["plugin:agent", ...]`). `assert_loaded` therefore gates on
the plugin's presence + empty `plugin_errors`; skill/command *activation* is a
scored T2 axis over the trace (matches ARCHITECTURE's two-stage design).
"""

from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol, runtime_checkable

from claude_agent_sdk import ClaudeAgentOptions, SdkPluginConfig, SystemMessage

from assay.schema import Fixture
from assay.trace import Trace


class ComponentNotLoaded(RuntimeError):
    """The component-under-test is not visible in system/init. NEVER proceed
    silently (PROJECT.md §8) — a missing component must fail loud."""


@dataclass(frozen=True)
class InvocationSpec:
    options: ClaudeAgentOptions
    prompt: str  # NL text OR "/name args"
    entry: Literal["query", "client"]  # one-shot vs persistent multi-step


def hermetic_options(
    fx: Fixture, work_cwd: Path, *, plugin_root: Path, fresh_config_dir: bool = False
) -> ClaudeAgentOptions:
    if not plugin_root.is_absolute():
        raise ValueError(
            f"plugin path must be ABSOLUTE (Phase-0 carry rule), got {plugin_root}"
        )
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    if fresh_config_dir:
        # Phase-2 opt-in only (mock determinism). Breaks auth unless the caller
        # has seeded credentials into the fresh dir — never the Phase-1 path.
        env["CLAUDE_CONFIG_DIR"] = tempfile.mkdtemp(prefix="assay-cfg-")
    max_turns = int(fx.trigger.session_args.get("max_turns", 16)) if fx.trigger else 24
    return ClaudeAgentOptions(
        model=fx.runtime.model,
        max_turns=max_turns,
        max_budget_usd=fx.runtime.max_budget_usd,
        cwd=str(work_cwd),
        setting_sources=["project"],
        strict_mcp_config=True,
        permission_mode="bypassPermissions",  # harness-controlled sandbox cwd
        plugins=[SdkPluginConfig(type="local", path=str(plugin_root))],
        skills="all",
        env=env,
        include_partial_messages=True,
        include_hook_events=True,
        continue_conversation=False,
    )


def init_data(init_msg: SystemMessage) -> dict[str, object]:
    if init_msg.subtype != "init":
        raise ComponentNotLoaded(f"expected system/init, got {init_msg.subtype!r}")
    return dict(init_msg.data)


def _is_nonfatal_plugin_error(e: object) -> bool:
    """A non-fatal plugin warning does NOT mean the component failed to load.
    Currently: a duplicate/already-loaded hooks-file dedup warning (a benign
    config redundancy IN THE PLUGIN — e.g. both an auto-loaded
    `hooks/hooks.json` and an explicit `"hooks":` ref). It is still SURFACED
    (the TraceRecorder captures init.data incl. plugin_errors) — never hidden
    — but it must not HALT a plugin that is genuinely loaded. Any other
    error type stays FATAL (never silently proceed — PROJECT.md §8)."""
    if not isinstance(e, dict):
        return False
    if e.get("type") != "hook-load-failed":
        return False
    msg = str(e.get("message", "")).lower()
    return "duplicate" in msg or "already-loaded" in msg or "already loaded" in msg


def assert_plugin_loaded(data: dict[str, object], plugin_root: Path) -> str:
    """Verify the plugin-under-test IS in `init.plugins`; HALT loud
    (ComponentNotLoaded) if it is genuinely not loaded or has a FATAL error.
    Non-fatal plugin warnings (e.g. a benign duplicate-hooks dedup) are
    surfaced via the recorded trace but do not block a loaded plugin
    (PROJECT.md §8 — never silently proceed on a real failure; never
    spuriously HALT on a benign one)."""
    plugins = data.get("plugins")
    if not isinstance(plugins, list):
        raise ComponentNotLoaded(f"no 'plugins' in system/init (keys={sorted(data)})")
    want = str(plugin_root)
    name = None
    for p in plugins:
        if isinstance(p, dict) and (p.get("path") == want or str(p.get("path", "")).rstrip("/") == want.rstrip("/")):
            name = str(p.get("name", ""))
            break
    if name is None:
        raise ComponentNotLoaded(
            f"plugin {want!r} not loaded; init.plugins={plugins!r}"
        )
    errors = data.get("plugin_errors") or []
    fatal = [e for e in errors if not _is_nonfatal_plugin_error(e)]
    if fatal:
        raise ComponentNotLoaded(f"FATAL plugin_errors at init: {fatal}")
    return name


def loaded_agent_names(data: dict[str, object]) -> set[str]:
    raw = data.get("agents")
    return {str(a) for a in raw} if isinstance(raw, list) else set()


@runtime_checkable
class ComponentAdapter(Protocol):
    kind: Literal["skill", "subagent", "slash_command", "plugin_flow"]

    def prepare(self, fx: Fixture, work_cwd: Path) -> InvocationSpec: ...

    def assert_loaded(self, init_msg: SystemMessage) -> None: ...

    def unit_boundary(self, trace: Trace) -> Trace: ...
