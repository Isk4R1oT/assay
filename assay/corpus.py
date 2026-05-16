"""Corpus authoring — DELEGATES to the plugin-agnostic card pipeline.

The previous hardcoded per-plugin templates here were the DEFECT (PROJECT.md
§6 violation, not plugin-agnostic). This module is now a thin
back-compatible facade over the real pipeline: analyse the plugin
(`draft_agent`) → write editable Markdown cards (the SOURCE) → derive the
JSONL FROM the cards (`cards`). No plugin names, no answer-templates.
"""

from __future__ import annotations

from pathlib import Path

from assay.cards import derive_fixtures, derive_jsonl, write_cards
from assay.draft_agent import CaseDraft, PluginAnalyzer, StaticAnalyzer, analyze_plugin
from assay.schema import Fixture


def draft(plugin_root: Path, analyzer: PluginAnalyzer | None = None) -> list[CaseDraft]:
    return analyze_plugin(plugin_root, analyzer or StaticAnalyzer())


def write_corpus(
    plugin_root: Path, out_dir: Path, analyzer: PluginAnalyzer | None = None
) -> tuple[int, list[str]]:
    """Cards are the SOURCE; the JSONL is DERIVED from them (round-trippable).
    Returns (n_fixtures, dropped) — `dropped` is empty here because the
    construct-validity gate now runs INSIDE the analyzer (drops there)."""
    plugin_root = plugin_root.resolve()
    drafts = draft(plugin_root, analyzer)
    cards_dir = out_dir / "cards"
    write_cards(drafts, cards_dir)
    jsonl = out_dir / f"{plugin_root.name}.jsonl"
    n = derive_jsonl(cards_dir, jsonl)
    return n, []


def draft_fixtures(plugin_root: Path) -> list[Fixture]:
    """Convenience: drafts → cards (in a temp dir) → derived Fixtures."""
    import tempfile

    drafts = draft(plugin_root)
    with tempfile.TemporaryDirectory(prefix="assay-corpus-") as tmp:
        cd = Path(tmp) / "cards"
        write_cards(drafts, cd)
        return derive_fixtures(cd)
