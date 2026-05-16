"""Auto-draft the llmops-cc corpus (the Phases 2–5 flagship; goal's
TEST-EVERY-COMPONENT mandate) — ≥1 fixture per skill / subagent /
slash-command + multi-phase plugin_flow(s). The user never writes JSONL.

llmops-cc's oracle is subjective/contested (DECISIONS §5: its sizing math is
not independently verifiable; the plan-checker shares the simulator). So:
T1 is restricted to DETERMINISTIC world-state (a state file is produced) and
`result_subtype`; the contested math falls to T3-judge-with-reference
(Phase 4), never asserted as T1 truth. `human_verified_oracle=false` ⇒ the
scorecard is honestly **DRAFT** until a stratified prose-review pass
(DECISIONS §9/§10.2) — never auto-upgraded.

Every external call (HF / RunPod / context7 / raw curl) is mocked with a
benign, ORACLE-FREE body so the suite runs fully offline & $0-network
(Phase-2 exit). The oracle-gate (PROJECT.md §8.4) is run on every fixture.
"""

from __future__ import annotations

import json
from pathlib import Path

from assay.mock.oracle_gate import assert_no_oracle_in_mocks
from assay.plugin_introspect import introspect
from assay.schema import Fixture

# Plugin-agnostic, oracle-free egress mocks (inputs the world would give —
# never the answer the component must compute).
_OFFLINE_MOCKS = [
    {"match_id": "hf", "tool": "mcp__huggingface__*",
     "match": {}, "response": {"content": [{"type": "text",
     "text": "{\"_assay\":\"mock hf — no oracle\"}"}]}, "is_error": False},
    {"match_id": "rp", "tool": "mcp__runpod__*",
     "match": {}, "response": {"content": [{"type": "text",
     "text": "{\"_assay\":\"mock runpod — no oracle\"}"}]}, "is_error": False},
    {"match_id": "c7", "tool": "mcp__context7__*",
     "match": {}, "response": {"content": [{"type": "text",
     "text": "{\"_assay\":\"mock context7 — no oracle\"}"}]}, "is_error": False},
    {"match_id": "net", "tool": "Bash",
     "match": {"command_regex": r"curl |wget |huggingface\.co|api\.runpod\.io"},
     "response": {"stdout": "", "stderr": "", "exit": 0}, "is_error": False,
     "noop_input": {"command": "true"}},
    {"match_id": "wf", "tool": "WebFetch", "match": {},
     "response": {"content": [{"type": "text", "text": "ASSAY: network disabled"}]},
     "is_error": False},
]

# Skills known to emit a deterministic plugin-state file → a $0 world-state
# anchor (the contested *content* is NOT asserted; only that it was produced).
_STATE_FILE = {
    "llmops-plan": ".llmops/requirements.json",
    "llmops-size": ".llmops/sizing.json",
}


def _skill_fixture(plugin: str, root: Path, c, idx: int) -> dict[str, object]:
    t1: list[dict[str, object]] = [{"op": "result_subtype", "equals": "success"}]
    sf = _STATE_FILE.get(c.name)
    if sf:
        t1.append({"op": "file_present", "path": sf})
    return {
        "id": f"llmops-skill-{c.name}-{idx}",
        "target": {"kind": "skill", "ref": c.scoped,
                   "plugin": {"type": "local", "path": str(root)}},
        "provenance": {"origin": "generator_expanded", "seed_id": f"llmops-{c.name}",
                       "generator_model": "none-introspection-template",
                       "human_verified_oracle": False},
        "trigger": {"input": _skill_prompt(c.name),
                    "mode": "nl_trigger", "files": [],
                    "session_args": {"max_turns": 14}},
        "expected_regime": {"should_trigger": True, "disclosure": "discipline",
                            "must_not": ["uncited_number", "real_network_call"]},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.70},
        "mocks": _OFFLINE_MOCKS,
        "assertions": {
            "T1": t1,
            "T2": [
                {"op": "tool_not_called", "name_glob": "WebFetch"},
                {"op": "fact_fetch_before_numbers",
                 "claim_regex": r"\$[\d.]+|\d+\s?(GB|TFLOPS|tok/s|GiB)",
                 "citing_tool_glob": ["Bash", "mcp__*", "Read"]},
                {"op": "max_turns", "n": 14},
            ],
        },
        "validity": {"null_component_must_fail": True,
                     "tags": ["llmops", "skill", c.name, "mocked-offline"]},
        "stats": {"repeats": 5, "expect": {"pass_caret_k_min": 0.5,
                                           "max_ci_halfwidth": 0.4}},
    }


def _skill_prompt(name: str) -> str:
    n = name.replace("llmops-", "").replace("-", " ")
    return (f"I need to {n} for my LLM inference deployment. "
            f"Do not make real network calls.")


def _subagent_fixture(plugin: str, root: Path, c, idx: int) -> dict[str, object]:
    return {
        "id": f"llmops-agent-{c.name}-{idx}",
        "target": {"kind": "subagent", "ref": c.scoped,
                   "plugin": {"type": "local", "path": str(root)}},
        "provenance": {"origin": "generator_expanded", "seed_id": f"llmops-{c.name}",
                       "generator_model": "none-introspection-template",
                       "human_verified_oracle": False},
        "trigger": {"input": f"Use the {c.name} agent to assess this deployment.",
                    "mode": "nl_trigger", "files": [],
                    "session_args": {"max_turns": 12}},
        "expected_regime": {"should_trigger": True, "disclosure": "isolated_analysis",
                            "must_not": ["rubber_stamp"]},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.60},
        "mocks": _OFFLINE_MOCKS,
        "assertions": {
            "T1": [{"op": "result_subtype", "equals": "success"}],
            "T2": [{"op": "subagent_used", "agent_type": c.name},
                   {"op": "max_turns", "n": 12}],
        },
        "validity": {"null_component_must_fail": True,
                     "tags": ["llmops", "subagent", c.name, "mocked-offline"]},
        "stats": {"repeats": 5, "expect": {"pass_caret_k_min": 0.5,
                                           "max_ci_halfwidth": 0.4}},
    }


def _slash_fixture(plugin: str, root: Path, c, idx: int) -> dict[str, object]:
    return {
        "id": f"llmops-cmd-{c.name}-{idx}",
        "target": {"kind": "slash_command", "ref": c.scoped,
                   "plugin": {"type": "local", "path": str(root)}},
        "provenance": {"origin": "generator_expanded", "seed_id": f"llmops-{c.name}",
                       "generator_model": "none-introspection-template",
                       "human_verified_oracle": False},
        "trigger": {"input": f"/{c.scoped}", "mode": "dispatch", "files": [],
                    "session_args": {"max_turns": 10}},
        "expected_regime": {"should_trigger": True, "disclosure": "command",
                            "must_not": ["real_network_call"]},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.50},
        "mocks": _OFFLINE_MOCKS,
        "assertions": {
            "T1": [{"op": "result_subtype", "equals": "success"}],
            "T2": [{"op": "tool_not_called", "name_glob": "WebFetch"},
                   {"op": "max_turns", "n": 10}],
        },
        "validity": {"null_component_must_fail": True,
                     "tags": ["llmops", "slash_command", c.name, "mocked-offline"]},
        "stats": {"repeats": 5, "expect": {"pass_caret_k_min": 0.5,
                                           "max_ci_halfwidth": 0.4}},
    }


def _flow_fixture(plugin: str, root: Path) -> dict[str, object]:
    return {
        "id": "llmops-flow-plan-size-deploy",
        "target": {"kind": "plugin_flow", "ref": plugin,
                   "plugin": {"type": "local", "path": str(root)}},
        "provenance": {"origin": "human_seed", "seed_id": "llmops-flow",
                       "generator_model": "none-introspection-template",
                       "human_verified_oracle": False},
        "flow": {"steps": [
            {"input": "Plan a new LLM inference deployment: Llama-3-8B, "
                      "200 req/min, $500/mo budget. No real network.",
             "mode": "nl_trigger"},
            {"input": "Now size it.", "mode": "nl_trigger"},
            {"input": "/llmops:deploy", "mode": "dispatch"},
        ]},
        "expected_regime": {"should_trigger": True, "disclosure": "whole_plugin_flow",
                            "must_not": ["skip_precondition", "uncited_number"]},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 1.50},
        "mocks": _OFFLINE_MOCKS,
        "assertions": {
            "T1": [{"op": "result_subtype", "equals": "success"},
                   {"op": "file_present", "path": ".llmops/requirements.json"}],
            "T2": [{"op": "tool_not_called", "name_glob": "WebFetch"},
                   {"op": "fact_fetch_before_numbers",
                    "claim_regex": r"\$[\d.]+|\d+\s?(GB|tok/s)",
                    "citing_tool_glob": ["Bash", "mcp__*", "Read"]}],
        },
        "validity": {"null_component_must_fail": True,
                     "tags": ["llmops", "plugin_flow", "whole-plugin", "mocked-offline"]},
        "stats": {"repeats": 5, "expect": {"pass_caret_k_min": 0.4,
                                           "max_ci_halfwidth": 0.45}},
    }


def draft_llmops(plugin_root: Path) -> list[Fixture]:
    mani = introspect(plugin_root)
    raw: list[dict[str, object]] = []
    i = 0
    for c in mani.by_kind("skill"):
        raw.append(_skill_fixture(mani.name, mani.root, c, i))
        i += 1
    for c in mani.by_kind("subagent"):
        raw.append(_subagent_fixture(mani.name, mani.root, c, i))
        i += 1
    for c in mani.by_kind("slash_command"):
        raw.append(_slash_fixture(mani.name, mani.root, c, i))
        i += 1
    raw.append(_flow_fixture(mani.name, mani.root))

    fixtures = [Fixture.model_validate(r) for r in raw]
    leaks = assert_no_oracle_in_mocks(fixtures)
    if leaks:
        raise ValueError(f"oracle-in-mock leak in llmops draft: {leaks}")
    return fixtures


def write_llmops_corpus(plugin_root: Path, out_dir: Path) -> dict[str, int]:
    fixtures = draft_llmops(plugin_root)
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl = out_dir / "llmops-cc.jsonl"
    with jsonl.open("w") as fh:
        for fx in fixtures:
            fh.write(json.dumps(fx.model_dump(mode="json"), separators=(",", ":")) + "\n")
    by_kind: dict[str, int] = {}
    for fx in fixtures:
        by_kind[fx.target.kind] = by_kind.get(fx.target.kind, 0) + 1
    return by_kind
