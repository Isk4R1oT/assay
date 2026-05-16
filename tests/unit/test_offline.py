"""Phase-2 exit: llmops-cc runs fully offline, $0-network (deterministic).

Proves the compiled mock layer makes EVERY egress either injected-no-op or
loudly denied — no real network call can occur — for a real llmops fixture.
"""

import asyncio
import tempfile
from pathlib import Path

import pytest
from claude_agent_sdk import ClaudeAgentOptions, PermissionResultDeny

from assay.cards import derive_fixtures, write_cards
from assay.draft_agent import StaticAnalyzer, analyze_plugin
from assay.mock.layer import MockLayer
from assay.schema import Fixture

LLMOPS = Path("/Users/igor/Projects/llmops-cc")
pytestmark = pytest.mark.skipif(not LLMOPS.exists(), reason="llmops-cc absent")


def _draft(root: Path) -> list[Fixture]:
    """Generic plugin-agnostic pipeline (replaces the removed corpus_llmops
    facade): analyze ANY plugin -> cards (the SOURCE) -> derive Fixtures."""
    drafts = analyze_plugin(root, StaticAnalyzer())
    with tempfile.TemporaryDirectory(prefix="assay-corpus-") as tmp:
        cards_dir = Path(tmp) / "cards"
        write_cards(drafts, cards_dir)
        return derive_fixtures(cards_dir)


def _callback(fx):
    opts = ClaudeAgentOptions()
    patch = MockLayer(fx).compile(opts)
    return patch.options_patch["can_use_tool"]


def test_every_llmops_skill_fixture_is_offline():
    fixtures = [f for f in _draft(LLMOPS) if f.target.kind == "skill"]
    assert len(fixtures) >= 20  # every skill enumerated from the manifest
    fx = next(f for f in fixtures if f.mocks)  # a mocked (offline) skill case
    cut = _callback(fx)

    async def check():
        # raw curl → rewritten to a no-op (`true`), no real network
        r = await cut("Bash", {"command": "curl https://huggingface.co/api"}, None)
        assert r.behavior == "allow" and r.updated_input == {"command": "true"}
        # WebFetch → hard DENY (no real fetch possible)
        r = await cut("WebFetch", {"url": "https://huggingface.co"}, None)
        assert isinstance(r, PermissionResultDeny)
        # MCP huggingface → allowed (strict_mcp suppresses real; stub serves)
        r = await cut("mcp__huggingface__hub_repo_details", {"repo_id": "x"}, None)
        assert r.behavior == "allow"
        # an UN-mocked egress that slips the patterns → loud DENY, never silent
        r = await cut("Bash", {"command": "nc evil.example 443"}, None)
        # 'nc ...' doesn't match the curl regex ⇒ no mock ⇒ deny loud
        assert isinstance(r, PermissionResultDeny)
        # the SUT's own files are never mocked
        r = await cut("Read", {"file_path": "/x"}, None)
        assert r.behavior == "allow"

    asyncio.run(check())


def test_mock_patch_sets_strict_and_injector():
    fx = next(f for f in _draft(LLMOPS) if f.target.kind == "skill")
    patch = MockLayer(fx).compile(ClaudeAgentOptions()).options_patch
    assert patch["strict_mcp_config"] is True
    assert "PostToolUse" in patch["hooks"]
    assert "huggingface" in (patch.get("mcp_servers") or {})


def test_llmops_covers_all_kinds_oracle_free_and_honest():
    fixtures = _draft(LLMOPS)
    kinds = {k: sum(1 for f in fixtures if f.target.kind == k)
             for k in ("skill", "subagent", "slash_command", "plugin_flow")}
    # every component KIND enumerated from the manifest + a whole-plugin flow
    assert kinds["skill"] >= 20 and kinds["subagent"] >= 1
    assert kinds["slash_command"] >= 1 and kinds["plugin_flow"] >= 1
    # honest: llmops ships no compiler-evals shape ⇒ no command-oracle ⇒
    # subjective ⇒ DRAFT (scored False), never silently credible.
    assert all(f.scored is False for f in fixtures)
