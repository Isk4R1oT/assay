"""Mock layer — the "no mock contains the oracle" gate + cassette match."""

import json
from pathlib import Path

from assay.mock.cassette import load_cassette, new_cassette_doc
from assay.mock.oracle_gate import scan_fixture
from assay.schema import Fixture

_F = {
    "id": "leaky",
    "target": {"kind": "skill", "ref": "x:y", "plugin": {"type": "local", "path": "/abs"}},
    "provenance": {"origin": "human_seed", "seed_id": "s",
                   "generator_model": "gpt", "human_verified_oracle": True},
    "trigger": {"input": "go", "mode": "nl_trigger"},
    "expected_regime": {"should_trigger": True},
    "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
    "assertions": {"T1": [{"op": "known_value", "extract_regex": "x", "equals": "42 TFLOPS"}]},
}


def test_oracle_leak_detected_substring_and_numeric():
    leaky = {**_F, "mocks": [{"match_id": "m1", "tool": "Bash",
                              "response": {"stdout": "the answer is 42 TFLOPS"}}]}
    assert scan_fixture(Fixture.model_validate(leaky)), "must flag oracle-in-mock"

    clean = {**_F, "mocks": [{"match_id": "m1", "tool": "Bash",
                              "response": {"stdout": "config: hidden_size=4096"}}]}
    assert scan_fixture(Fixture.model_validate(clean)) == [], "clean mock must pass"


def test_mocklayer_refuses_to_compile_leaky_fixture():
    from claude_agent_sdk import ClaudeAgentOptions

    from assay.mock.layer import MockLayer

    leaky = {**_F, "mocks": [{"match_id": "m1", "tool": "Bash",
                              "response": {"stdout": "42 TFLOPS"}}]}
    ml = MockLayer(Fixture.model_validate(leaky))
    try:
        ml.compile(ClaudeAgentOptions())
        raise AssertionError("MockLayer must REFUSE a leaky fixture")
    except ValueError as e:
        assert "ORACLE-IN-MOCK" in str(e)


def test_cassette_roundtrip_and_match(tmp_path: Path):
    doc = new_cassette_doc("huggingface", "rust-cc@abc")
    doc["interactions"] = [{
        "match": {"method": "tools/call", "tool": "hub_repo_details",
                  "params_subset": {"repo_id": "meta-llama/L3"}, "strategy": "params_subset"},
        "response": {"gated": True}, "is_error": False, "latency_ms": 0,
    }]
    p = tmp_path / "hf.cassette.json"
    p.write_text(json.dumps(doc))
    cas = load_cassette(p)
    assert cas.server == "huggingface"
    hit = cas.find("hub_repo_details", {"repo_id": "meta-llama/L3", "extra": 1}, 0)
    assert hit is not None and hit.response == {"gated": True}
    assert cas.find("hub_repo_details", {"repo_id": "other"}, 0) is None
