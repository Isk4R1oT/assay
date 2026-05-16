"""Schema round-trip + the scored-vs-DRAFT rule (PROJECT.md §6)."""

import json

import pytest

from pydantic import ValidationError

from assay.dataset import parse_fixture
from assay.schema import Fixture

_BASE = {
    "id": "t1",
    "target": {"kind": "skill", "ref": "rust:rust-fix",
               "plugin": {"type": "local", "path": "/abs/rust-cc"}},
    "provenance": {"origin": "human_seed", "seed_id": "s",
                   "generator_model": "gpt-5", "human_verified_oracle": False},
    "trigger": {"input": "fix it", "mode": "nl_trigger"},
    "expected_regime": {"should_trigger": True},
    "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.4},
    "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
}


def test_round_trip():
    fx = Fixture.model_validate(_BASE)
    again = Fixture.model_validate(json.loads(json.dumps(fx.model_dump(mode="json"))))
    assert again.id == "t1"


def test_unknown_field_rejected():
    bad = {**_BASE, "surprise": 1}
    with pytest.raises(ValidationError):
        Fixture.model_validate(bad)


def test_unverified_agent_oracle_is_draft_only():
    # human_verified_oracle False + no deterministic command oracle => NOT scored.
    fx = Fixture.model_validate(_BASE)
    assert fx.scored is False


def test_deterministic_command_oracle_is_scored_without_human_verify():
    spec = {**_BASE, "assertions": {"T1": [
        {"op": "oracle", "type": "command", "cmd": ["rustcc", "eval", "validate"], "expect_exit": 0}
    ]}}
    fx = Fixture.model_validate(spec)
    assert fx.scored is True  # compiler oracle ⇒ CREDIBLE w/o human review (DECISIONS §9)


def test_human_verified_is_scored():
    spec = {**_BASE}
    spec["provenance"] = {**spec["provenance"], "human_verified_oracle": True}
    assert Fixture.model_validate(spec).scored is True


def test_plugin_flow_requires_flow():
    spec = {**_BASE}
    spec["target"] = {**spec["target"], "kind": "plugin_flow"}
    with pytest.raises(ValueError, match="plugin_flow requires"):
        Fixture.model_validate(spec)


def test_op_must_have_string_op():
    spec = {**_BASE, "assertions": {"T1": [{"equals": "x"}]}}
    with pytest.raises(ValueError, match="missing string 'op'"):
        Fixture.model_validate(spec)


def test_loader_rejects_bad_json():
    with pytest.raises(ValueError, match="invalid JSON"):
        parse_fixture("{not json", source="x", lineno=1)
