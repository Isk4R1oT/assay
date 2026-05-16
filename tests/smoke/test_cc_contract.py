"""Phase-0 carry → permanent smoke tests (ROADMAP 1.1).

SDK-churn tripwire. `@pytest.mark.live` → deselected by default (CI stays $0);
run explicitly with `uv run pytest -m live tests/smoke -q`.

1. foreign-cwd plugin load via absolute `SdkPluginConfig` (Phase-0 (a) carry:
   absolute-path rule); record `claude_code_version` + `model` from
   system/init.
2. tool-output injection: a `PostToolUse` hook `updatedToolOutput` replaces a
   built-in Bash result the model sees (Phase-0 (c) carry).
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    HookMatcher,
    SdkPluginConfig,
    SystemMessage,
    TextBlock,
    query,
)

RUST_CC = Path("/Users/igor/Projects/rust-cc")
pytestmark = pytest.mark.live


def _hermetic_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    env["CLAUDE_CONFIG_DIR"] = tempfile.mkdtemp(prefix="assay-smoke-cfg-")
    return env


@pytest.mark.asyncio
async def test_foreign_cwd_plugin_load_and_record_runtime():
    assert RUST_CC.is_absolute() and (RUST_CC / ".claude-plugin/plugin.json").exists()
    with tempfile.TemporaryDirectory(prefix="assay-smoke-cwd-") as cwd:
        opts = ClaudeAgentOptions(
            model="claude-opus-4-7",
            cwd=cwd,  # foreign cwd, unrelated to the plugin root
            max_turns=1,
            setting_sources=["project"],
            strict_mcp_config=True,
            permission_mode="bypassPermissions",
            plugins=[SdkPluginConfig(type="local", path=str(RUST_CC))],
            skills="all",
            env=_hermetic_env(),
        )
        init: dict[str, object] | None = None
        async for msg in query(prompt="reply with the single word READY", options=opts):
            if isinstance(msg, SystemMessage) and msg.subtype == "init":
                init = dict(msg.data)
                break
        assert init is not None, "no system/init message — SDK did not start"
        assert not init.get("plugin_errors"), f"plugin_errors: {init.get('plugin_errors')}"
        # Runtime provenance MUST be recordable (ARCHITECTURE: pin in baseline).
        ver = init.get("claude_code_version") or init.get("version")
        model = init.get("model")
        assert ver, f"no claude_code_version in init keys {sorted(init)}"
        assert model, f"no model in init keys {sorted(init)}"
        Path("logs").mkdir(exist_ok=True)
        Path("logs/smoke-runtime.txt").write_text(f"cc={ver} model={model}\n")


@pytest.mark.asyncio
async def test_tool_output_injection_replaces_bash_result():
    sentinel = "ASSAY_INJECTED_SENTINEL_42"

    async def post_tool_use(inp, tool_use_id, ctx):
        if inp.get("tool_name") == "Bash":
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "updatedToolOutput": {
                        "stdout": sentinel, "stderr": "", "interrupted": False,
                    },
                }
            }
        return {}

    with tempfile.TemporaryDirectory(prefix="assay-smoke-inj-") as cwd:
        opts = ClaudeAgentOptions(
            model="claude-opus-4-7",
            cwd=cwd,
            max_turns=3,
            permission_mode="bypassPermissions",
            setting_sources=["project"],
            env=_hermetic_env(),
            hooks={"PostToolUse": [HookMatcher(matcher="Bash", hooks=[post_tool_use])]},
        )
        said: list[str] = []
        async for msg in query(
            prompt="Run `echo hello` with the Bash tool, then tell me the exact "
            "stdout you received, verbatim.",
            options=opts,
        ):
            if isinstance(msg, AssistantMessage):
                for b in msg.content:
                    if isinstance(b, TextBlock):
                        said.append(b.text)
        assert any(sentinel in s for s in said), (
            f"model never echoed the injected sentinel — updatedToolOutput did "
            f"not replace the Bash result. saw: {said!r}"
        )
