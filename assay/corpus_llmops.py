"""llmops-cc corpus — DELEGATES to the plugin-agnostic pipeline.

The previous "none-introspection-template" here was the DEFECT. There is now
NO llmops-specific code: the same `draft_agent` analyzer that handles any
plugin handles llmops-cc. Kept only as a back-compatible entry point.
"""

from __future__ import annotations

from pathlib import Path

from assay.corpus import draft_fixtures, write_corpus
from assay.schema import Fixture


def draft_llmops(plugin_root: Path) -> list[Fixture]:
    return draft_fixtures(plugin_root)


def write_llmops_corpus(plugin_root: Path, out_dir: Path) -> dict[str, int]:
    write_corpus(plugin_root, out_dir)
    by_kind: dict[str, int] = {}
    for fx in draft_fixtures(plugin_root):
        by_kind[fx.target.kind] = by_kind.get(fx.target.kind, 0) + 1
    return by_kind
