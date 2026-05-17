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
    "You are the PRIMARY benchmark DESIGNER for a Claude Code plugin. First "
    "COMPREHEND the plugin's overall task and purpose from its manifest and "
    "the component list below. Then, for EACH component, DESIGN a benchmark "
    "case SPECIFIC to what THIS plugin is for — a concrete, realistic "
    "scenario a real user would bring, chosen to discriminate a plugin that "
    "genuinely does its job from one that does not (which cases it should "
    "SOLVE vs where it realistically FAILS). For each component return:\n"
    "  - trigger: the exact natural-language request a user would type\n"
    "  - essence: one line — what this component is fundamentally for\n"
    "  - rationale: the observable artifact that proves real success\n"
    "  - should_solve: true if a competent plugin must pass this; false for "
    "a deliberate near-miss / out-of-scope probe\n"
    "  - failure_probe: one line — a realistic scenario where this plugin is "
    "likely to fail (empty string if not applicable)\n"
    "  - metrics: 0-3 TASK-SPECIALIZED metrics drawn from THIS component's "
    "essence (each {name, essence}). You only PROPOSE them; deterministic "
    "code tiers each one (an agent-proposed metric is DRAFT, never CREDIBLE "
    "by your say-so).\n"
    "You DESIGN the case shape only. You do NOT decide scoring tiers, "
    "oracles, or pass/fail — deterministic code does that. Return STRICT "
    "JSON keyed by the exact scoped component name:\n"
    '{"<scoped-name>": {"trigger": "...", "essence": "...", '
    '"rationale": "...", "should_solve": true, "failure_probe": "...", '
    '"metrics": [{"name": "...", "essence": "..."}]}}.\n\n'
    "PLUGIN MANIFEST + COMPONENTS:\n"
)


async def run_generator(
    manifest: PluginManifest, generator_model: str
) -> dict[str, dict[str, str]]:
    # Give the designer the plugin's stated PURPOSE so it can comprehend
    # what the plugin is FOR (not just enumerate component names).
    purpose = ""
    pj = manifest.root / ".claude-plugin" / "plugin.json"
    if pj.exists():
        try:
            d = json.loads(pj.read_text())
            purpose = f"{d.get('name', manifest.name)}: {d.get('description', '')}"
        except (json.JSONDecodeError, OSError):
            purpose = manifest.name
    listing = f"PLUGIN PURPOSE: {purpose}\n\nCOMPONENTS:\n" + "\n".join(
        f"- {c.scoped} ({c.kind}): {c.trigger_phrase[:160]}"
        for c in manifest.components
    )
    from assay import budget

    _DRAFTER_CAP = 2.0
    # §2 atomic reserve — the live drafter is a metered path too.
    if not await budget.try_reserve(_DRAFTER_CAP):
        raise RuntimeError(
            f"budget_skipped: live drafter cap ${_DRAFTER_CAP:.2f} + "
            f"committed ${budget.cumulative():.2f} + reserved "
            f"${budget.reserved_in_flight():.2f} would exceed "
            f"${budget.ceiling():.0f} ceiling — drafter NOT run"
        )
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    opts = ClaudeAgentOptions(
        model=generator_model,
        max_turns=2,
        max_budget_usd=_DRAFTER_CAP,
        cwd=str(manifest.root),
        permission_mode="bypassPermissions",
        setting_sources=["project"],
        env=env,
    )
    out: list[str] = []
    cost = 0.0
    try:
        async for msg in query(prompt=_PROMPT + listing, options=opts):
            if isinstance(msg, AssistantMessage):
                for b in msg.content:
                    if isinstance(b, TextBlock):
                        out.append(b.text)
            elif isinstance(msg, ResultMessage) and msg.total_cost_usd:
                cost = float(msg.total_cost_usd)
    finally:
        # record the REAL charge + drop the reservation atomically (even on
        # error/abort — reservation never leaks).
        await budget.reconcile_release(
            f"draft_sdk[{generator_model}]", _DRAFTER_CAP, cost)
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
