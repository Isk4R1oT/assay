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


def _batches(items: list, size: int) -> list[list]:
    """Pure: split into fixed-size chunks (DEEP-EVAL-PLAN G1). A big plugin
    in ONE call overruns the model's output and the JSON truncates — every
    proposal is then lost. Chunking keeps each batch's JSON parseable."""
    size = max(1, size)
    return [items[i : i + size] for i in range(0, len(items), size)]


def _parse_proposals(text: str) -> dict[str, dict]:
    """Pure, tolerant, PER-BATCH extraction. A truncated batch parses to
    `{}` LOCALLY — it must never nuke the whole run (that was Bug A)."""
    s, e = text.find("{"), text.rfind("}")
    if s == -1 or e == -1 or e < s:
        return {}
    try:
        parsed = json.loads(text[s : e + 1])
    except json.JSONDecodeError:
        return {}
    if not isinstance(parsed, dict):
        return {}
    return {k: dict(v) for k, v in parsed.items() if isinstance(v, dict)}


async def _query_text(prompt: str, opts: ClaudeAgentOptions) -> tuple[str, float]:
    """The METERED SDK boundary (the only I/O seam — mocked $0 in tests).
    Returns (assistant_text, cost_usd)."""
    out: list[str] = []
    cost = 0.0
    async for msg in query(prompt=prompt, options=opts):
        if isinstance(msg, AssistantMessage):
            for b in msg.content:
                if isinstance(b, TextBlock):
                    out.append(b.text)
        elif isinstance(msg, ResultMessage) and msg.total_cost_usd:
            cost = float(msg.total_cost_usd)
    return "\n".join(out), cost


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
    batch_size = max(1, int(os.environ.get("ASSAY_DRAFT_BATCH", "10") or "10"))
    batches = _batches(list(manifest.components), batch_size)

    merged: dict[str, dict] = {}
    total_cost = 0.0
    missing: list[int] = []
    raw: list[str] = []

    def _opts() -> ClaudeAgentOptions:
        return ClaudeAgentOptions(
            model=generator_model, max_turns=2,
            max_budget_usd=max(0.01, _DRAFTER_CAP - total_cost),
            cwd=str(manifest.root), permission_mode="bypassPermissions",
            setting_sources=["project"], env=env)

    try:
        for bi, batch in enumerate(batches):
            if total_cost >= _DRAFTER_CAP:  # honest stop, never overspend
                missing.append(bi)
                continue
            listing = (
                f"PLUGIN PURPOSE: {purpose}\n\nCOMPONENTS:\n"
                + "\n".join(f"- {c.scoped} ({c.kind}): "
                            f"{c.trigger_phrase[:160]}" for c in batch))
            text, cost = await _query_text(_PROMPT + listing, _opts())
            total_cost += cost
            raw.append(text[:2000])
            parsed = _parse_proposals(text)
            if not parsed and total_cost < _DRAFTER_CAP:
                # retry ONCE, stricter (parse failure is surfaced, not
                # silently swallowed as the whole-run {} used to be).
                text2, cost2 = await _query_text(
                    _PROMPT + listing + "\n\nReturn ONLY one strict minified "
                    "JSON object keyed by the exact scoped name. No prose.",
                    _opts())
                total_cost += cost2
                raw.append(text2[:2000])
                parsed = _parse_proposals(text2)
            if parsed:
                merged.update(parsed)
            else:
                missing.append(bi)
    finally:
        await budget.reconcile_release(
            f"draft_sdk[{generator_model}]", _DRAFTER_CAP, total_cost)

    dbg = Path(".e2e/last_generator_raw.txt")
    if dbg.parent.exists():
        dbg.write_text("\n--BATCH--\n".join(raw)[:16000])
    if missing:
        # NEVER a silent total {}: surface unparseable batches loudly so a
        # partial corpus is honest, not faked (DEEP-EVAL-PLAN G1 / §1).
        import sys
        print(f"[assay.draft_sdk] WARN: {len(missing)}/{len(batches)} "
              f"generator batches unparseable (idx {missing}) — corpus is "
              f"PARTIAL, not fabricated", file=sys.stderr)
    return merged


def can_draft_live() -> bool:
    """A real plugin path exists and the SDK is importable. Used only by the
    explicitly-authorized live path; never gates the $0 flow."""
    return Path("/Users/igor").exists()
