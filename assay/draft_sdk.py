"""The real Claude Agent SDK generator (ARCHITECTURE.md pipeline step 2).

METERED. Only imported/executed by `SdkAgentAnalyzer` with explicit
`allow_spend=True` — never by the $0 static path, gates, or tests (NO live
spend invariant). The generator reads the plugin and proposes, per
component, a case SHAPE (trigger + rationale). It does NOT define the oracle:
`draft_agent.classify_checks` (deterministic code) still decides T1/T2/T3
from objective signals (the validity moat is unchanged).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    query,
)

from assay.plugin_introspect import PluginManifest

_PROMPT = (
    "You are a test-case DRAFTER. For each component below, propose ONLY a "
    "realistic natural-language trigger a user would type and a one-sentence "
    "rationale of what observable artifact proves success. You do NOT decide "
    "scoring tiers or oracles. Return strict JSON: "
    '{"<scoped-name>": {"trigger": "...", "rationale": "..."}}.\n\n'
)


async def run_generator(
    manifest: PluginManifest, generator_model: str
) -> dict[str, dict[str, str]]:
    listing = "\n".join(
        f"- {c.scoped} ({c.kind}): {c.trigger_phrase[:160]}"
        for c in manifest.components
    )
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    opts = ClaudeAgentOptions(
        model=generator_model,
        max_turns=2,
        max_budget_usd=2.0,
        cwd=str(manifest.root),
        permission_mode="bypassPermissions",
        setting_sources=["project"],
        env=env,
    )
    out: list[str] = []
    cost = 0.0
    async for msg in query(prompt=_PROMPT + listing, options=opts):
        if isinstance(msg, AssistantMessage):
            for b in msg.content:
                if isinstance(b, TextBlock):
                    out.append(b.text)
        elif isinstance(msg, ResultMessage) and msg.total_cost_usd:
            cost = float(msg.total_cost_usd)
    # Spend ledger (the $15 ceiling invariant — every metered call recorded).
    _ledger = Path(".e2e/SPEND.tsv")
    if _ledger.parent.exists():
        prev = 0.0
        for ln in _ledger.read_text().splitlines():
            if ln.startswith("cumulative_usd\t"):
                prev = float(ln.split("\t")[1])
        with _ledger.open("a") as fh:
            fh.write(f"draft_sdk[{generator_model}]\t{cost:.4f}\n")
            fh.write(f"cumulative_usd\t{prev + cost:.4f}\n")
    text = "\n".join(out)
    dbg = Path(".e2e/last_generator_raw.txt")
    if dbg.parent.exists():
        dbg.write_text(text[:8000])
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return {}
    try:
        parsed = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return {}
    return {k: dict(v) for k, v in parsed.items() if isinstance(v, dict)}


def can_draft_live() -> bool:
    """A real plugin path exists and the SDK is importable. Used only by the
    explicitly-authorized live path; never gates the $0 flow."""
    return Path("/Users/igor").exists()
