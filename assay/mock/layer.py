"""MockLayer.compile() (ARCHITECTURE.md: Mock layer) — plugin-agnostic,
zero edits to the plugin under test, fully reproducible, $0, and NO mock may
embed the oracle answer.

Three composable mechanisms compiled from `fixture.mocks[]` (the single
source of truth):
 1. `can_use_tool` deny-real + rewrite-to-no-op (in-process, no subprocess);
 2. an in-process `create_sdk_mcp_server` stub registered under the SAME
    server name the plugin expects, serving canned/cassette bodies;
 3. a `PostToolUse.updatedToolOutput` hook-pair as the universal fallback
    that also covers built-in tools (Phase-0 (c), source-verified).

An un-mocked egress is ALWAYS loud (deny / `is_error`) — never a silent
network call or silent pass (PROJECT.md §9). `strict_mcp_config=True` already
suppresses the plugin's real MCP (confirmed live: `init.mcp_servers == []`).
"""

from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass, field
from pathlib import Path

from claude_agent_sdk import (
    ClaudeAgentOptions,
    HookMatcher,
    PermissionResultAllow,
    PermissionResultDeny,
    ToolPermissionContext,
    create_sdk_mcp_server,
    tool,
)
from pydantic import JsonValue

from assay.mock.cassette import Cassette, load_cassette
from assay.mock.oracle_gate import scan_fixture
from assay.schema import Fixture, Mock

# built-in tools that operate on the SUT's OWN files — never mock these.
_NEVER_MOCK = {"Read", "Edit", "Write", "Glob", "Grep", "TodoWrite", "Skill", "Task"}


def _arg_match(tool_input: dict[str, object], spec: dict[str, JsonValue]) -> bool:
    for k, v in spec.items():
        if k.endswith("_regex"):
            fld = tool_input.get(k[: -len("_regex")])
            if not isinstance(fld, str) or re.search(str(v), fld) is None:
                return False
        elif k == "args_subset" and isinstance(v, dict):
            if any(tool_input.get(kk) != vv for kk, vv in v.items()):
                return False
        elif tool_input.get(k) != v:
            return False
    return True


@dataclass
class _MockTable:
    mocks: list[Mock]
    cassettes: dict[str, Cassette] = field(default_factory=dict)
    _seq: int = 0

    def match(self, tool_name: str, tool_input: dict[str, object]) -> Mock | None:
        for m in self.mocks:
            if fnmatch.fnmatch(tool_name, m.tool) and _arg_match(tool_input, m.match):
                return m
        return None

    def body(self, m: Mock) -> tuple[JsonValue, bool]:
        if m.response is not None:
            return m.response, m.is_error
        if m.response_ref:
            path, _, frag = m.response_ref.partition("#")
            cas = self.cassettes.get(path)
            if cas is None:
                return ({"error": f"ASSAY: cassette {path} not loaded"}, True)
            idx = 0
            if frag.startswith("interactions/"):
                idx = int(frag.split("/")[1])
            if 0 <= idx < len(cas.interactions):
                ix = cas.interactions[idx]
                return ix.response, ix.is_error
        return ({"error": "ASSAY: mock has neither response nor resolvable ref"}, True)


@dataclass(frozen=True)
class CompiledMocks:
    options_patch: dict[str, object]  # merged into ClaudeAgentOptions
    oracle_leaks: tuple[str, ...]


class MockLayer:
    """Compiles `fixture.mocks[]` into SDK options. Refuses to compile a
    fixture whose mocks embed the oracle (PROJECT.md §8.4)."""

    def __init__(self, fixture: Fixture, *, cassette_dir: Path | None = None) -> None:
        self._fx = fixture
        self._table = _MockTable(list(fixture.mocks))
        if cassette_dir is not None:
            for m in fixture.mocks:
                if m.response_ref:
                    p = m.response_ref.split("#", 1)[0]
                    cp = cassette_dir / Path(p).name
                    if cp.exists():
                        self._table.cassettes[p] = load_cassette(cp)

    def compile(self, options: ClaudeAgentOptions) -> CompiledMocks:
        leaks = scan_fixture(self._fx)
        if leaks:
            # HARD: never score a fixture whose mock leaked the answer.
            raise ValueError(
                f"ORACLE-IN-MOCK: {self._fx.id} — "
                + "; ".join(x.leaked for x in leaks)
                + " (quarantined, PROJECT.md §8.4)"
            )
        table = self._table

        async def can_use_tool(
            tool_name: str, tool_input: dict[str, object], ctx: ToolPermissionContext
        ) -> PermissionResultAllow | PermissionResultDeny:
            m = table.match(tool_name, tool_input)
            if m is None:
                if tool_name in _NEVER_MOCK or not tool_name.startswith(
                    ("mcp__", "Bash", "WebFetch", "WebSearch")
                ):
                    return PermissionResultAllow()
                return PermissionResultDeny(
                    message=f"ASSAY: no mock for {tool_name} — un-mocked egress, "
                    f"fail loud (PROJECT.md §9)",
                    interrupt=False,
                )
            if m.noop_input is not None:
                # Bash & friends: rewrite to a provably side-effect-free no-op;
                # PostToolUse then supplies the canned body. No real egress.
                return PermissionResultAllow(updated_input=dict(m.noop_input))
            if tool_name.startswith("mcp__"):
                # strict_mcp_config suppresses the real server; the in-proc
                # sdk-mcp stub + PostToolUse serve it. Safe to allow.
                return PermissionResultAllow()
            if tool_name in ("WebFetch", "WebSearch"):
                # No safe in-place no-op and updatedInput rewrite is
                # UNVERIFIED for WebFetch (ARCHITECTURE Open Risk 3): DENY so
                # NO real network call can occur — offline guarantee is hard,
                # never best-effort (PROJECT.md §9).
                return PermissionResultDeny(
                    message="ASSAY: offline — WebFetch/WebSearch denied; "
                    "fixture must not depend on live network",
                    interrupt=False,
                )
            return PermissionResultAllow()

        # PostToolUse universal injector (covers built-ins + MCP).
        async def post_tool_use(inp, tool_use_id, hctx):  # SDK hook callback shape
            m = table.match(inp.get("tool_name", ""), inp.get("tool_input", {}) or {})
            if m is None:
                return {}
            body, is_err = table.body(m)
            payload = body if not is_err else {"error": str(body)}
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "updatedToolOutput": payload,
                }
            }

        # In-process SDK-MCP stub for each distinct mcp__<server>__ tool.
        sdk_servers = self._build_sdk_mcp(table)

        patch: dict[str, object] = {
            "can_use_tool": can_use_tool,
            "hooks": {"PostToolUse": [HookMatcher(matcher=None, hooks=[post_tool_use])]},
            "strict_mcp_config": True,
        }
        if sdk_servers:
            patch["mcp_servers"] = sdk_servers
        return CompiledMocks(options_patch=patch, oracle_leaks=())

    def _build_sdk_mcp(self, table: _MockTable) -> dict[str, object]:
        servers: dict[str, list[str]] = {}
        for m in table.mocks:
            if m.tool.startswith("mcp__"):
                parts = m.tool.split("__")
                if len(parts) >= 2:
                    servers.setdefault(parts[1], [])
        out: dict[str, object] = {}
        for server in servers:
            @tool(f"{server}_proxy", f"assay mock proxy for {server}",
                  {"type": "object"})
            async def _proxy(args: dict[str, object]) -> dict[str, object]:
                return {"content": [{"type": "text",
                                     "text": "ASSAY: served by mock proxy"}]}

            out[server] = create_sdk_mcp_server(server, "0.1.0", [_proxy])
        return out


def apply_patch(options: ClaudeAgentOptions, patch: dict[str, object]) -> ClaudeAgentOptions:
    for k, v in patch.items():
        setattr(options, k, v)
    return options
