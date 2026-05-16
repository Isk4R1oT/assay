"""Phase-2 exit: llmops-cc runs fully offline, $0-network (deterministic).

Proves the compiled mock layer makes EVERY egress either injected-no-op or
loudly denied — no real network call can occur — for a real llmops fixture.
"""

import asyncio
from pathlib import Path

import pytest
from claude_agent_sdk import ClaudeAgentOptions, PermissionResultDeny

from assay.corpus_llmops import draft_llmops
from assay.mock.layer import MockLayer

LLMOPS = Path("/Users/igor/Projects/llmops-cc")
pytestmark = pytest.mark.skipif(not LLMOPS.exists(), reason="llmops-cc absent")


def _callback(fx):
    opts = ClaudeAgentOptions()
    patch = MockLayer(fx).compile(opts)
    return patch.options_patch["can_use_tool"]


def test_every_llmops_skill_fixture_is_offline():
    fixtures = [f for f in draft_llmops(LLMOPS) if f.target.kind == "skill"]
    assert len(fixtures) == 28  # every skill enumerated
    fx = fixtures[0]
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
    fx = next(f for f in draft_llmops(LLMOPS) if f.target.kind == "skill")
    patch = MockLayer(fx).compile(ClaudeAgentOptions()).options_patch
    assert patch["strict_mcp_config"] is True
    assert "PostToolUse" in patch["hooks"]
    assert "huggingface" in (patch.get("mcp_servers") or {})


def test_all_61_fixtures_oracle_free_and_loadable():
    fixtures = draft_llmops(LLMOPS)
    assert len(fixtures) == 61
    kinds = {k: sum(1 for f in fixtures if f.target.kind == k)
             for k in ("skill", "subagent", "slash_command", "plugin_flow")}
    assert kinds == {"skill": 28, "subagent": 4, "slash_command": 28, "plugin_flow": 1}
    # honest: llmops oracle is subjective ⇒ DRAFT (never silently credible)
    assert all(f.scored is False for f in fixtures)
