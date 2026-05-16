"""Minimal bounded SDK liveness probe — diagnostics mode.

Tries two auth strategies and dumps the raw ResultMessage so we see WHY
(auth / credit / rate-limit / plugin-load) rather than a swallowed exception.
"""

import asyncio
import os
import sys
import tempfile
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, SystemMessage, query

RUST_CC = Path("/Users/igor/Projects/rust-cc")


async def attempt(label: str, *, fresh_config: bool, with_plugin: bool) -> int:
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    if fresh_config:
        env["CLAUDE_CONFIG_DIR"] = tempfile.mkdtemp(prefix="assay-probe-cfg-")
    with tempfile.TemporaryDirectory(prefix="assay-probe-cwd-") as cwd:
        kw = dict(
            model="claude-opus-4-7",
            cwd=cwd,
            max_turns=1,
            max_budget_usd=0.10,
            setting_sources=["project"],
            permission_mode="bypassPermissions",
            env=env,
        )
        if with_plugin:
            kw["plugins"] = [{"type": "local", "path": str(RUST_CC)}]
            kw["skills"] = "all"
            kw["strict_mcp_config"] = True
        opts = ClaudeAgentOptions(**kw)
        init = None
        result = None
        try:
            async for msg in query(prompt="Reply with the single word READY.", options=opts):
                if isinstance(msg, SystemMessage) and msg.subtype == "init":
                    init = dict(msg.data)
                if isinstance(msg, ResultMessage):
                    result = msg
        except Exception as exc:
            print(f"[{label}] EXC {type(exc).__name__}: {str(exc)[:300]}")
            if result is not None:
                print(f"[{label}] RESULT is_error={result.is_error} "
                      f"subtype={result.subtype} api_error_status={result.api_error_status} "
                      f"errors={result.errors} result={str(result.result)[:200]}")
            return 2
        if init is not None:
            import json
            print(f"[{label}] INIT keys={sorted(init)[:12]} "
                  f"cc={init.get('claude_code_version') or init.get('version')} "
                  f"model={init.get('model')} plugin_errors={init.get('plugin_errors')}")
            print(f"[{label}] PLUGINS {json.dumps(init.get('plugins'))[:600]}")
            print(f"[{label}] AGENTS {json.dumps(init.get('agents'))[:400]}")
            print(f"[{label}] MCP {json.dumps(init.get('mcp_servers'))[:300]}")
        if result is not None:
            print(f"[{label}] RESULT_OK subtype={result.subtype} "
                  f"cost={result.total_cost_usd} turns={result.num_turns} "
                  f"text={str(result.result)[:120]!r}")
        print(f"[{label}] OK")
        return 0


async def main() -> int:
    print("ANTHROPIC_API_KEY:", "set" if os.environ.get("ANTHROPIC_API_KEY") else "unset")
    print("default CLAUDE_CONFIG_DIR ~/.claude exists:",
          Path(os.path.expanduser("~/.claude")).exists())
    rc = await attempt("A inherited-auth no-plugin", fresh_config=False, with_plugin=False)
    if rc == 0:
        rc = await attempt("B inherited-auth +plugin", fresh_config=False, with_plugin=True)
    return rc


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
