"""Step B — cards are the SOURCE; JSONL strictly DERIVED (round-trip)."""

import json
import re
from pathlib import Path

import pytest

from assay.cards import derive_fixtures, derive_jsonl, parse_card, write_cards
from assay.draft_agent import StaticAnalyzer, analyze_plugin

RUST = Path("/Users/igor/Projects/rust-cc")
pytestmark = pytest.mark.skipif(not RUST.exists(), reason="rust-cc absent")


def _cards(tmp_path: Path) -> Path:
    drafts = analyze_plugin(RUST, StaticAnalyzer())
    cd = tmp_path / "cards"
    write_cards(drafts, cd)
    return cd


def test_edit_card_reflects_in_derived_jsonl(tmp_path):
    cd = _cards(tmp_path)
    target = sorted(cd.glob("*.md"))[0]
    raw = target.read_text()
    machine = parse_card(raw)
    fid = machine["id"]
    machine["runtime"]["max_budget_usd"] = 0.123456  # a human edit
    machine["validity"]["tags"] = [*machine["validity"]["tags"], "edited-by-review"]
    block = "```json\n" + json.dumps(machine, indent=2, sort_keys=True) + "\n```"
    new = re.sub(r"```json\s*\n.*?\n```", lambda _m: block, raw, flags=re.DOTALL)
    target.write_text(new)

    jl = tmp_path / "x.jsonl"
    derive_jsonl(cd, jl)
    rows = [json.loads(li) for li in jl.read_text().splitlines() if li.strip()]
    edited = next(r for r in rows if r["id"] == fid)
    assert edited["runtime"]["max_budget_usd"] == 0.123456
    assert "edited-by-review" in edited["validity"]["tags"]


def test_add_and_remove_card_changes_corpus(tmp_path):
    cd = _cards(tmp_path)
    n0 = len(derive_fixtures(cd))

    # remove one card → corpus shrinks
    sorted(cd.glob("*.md"))[0].unlink()
    assert len(derive_fixtures(cd)) == n0 - 1

    # add a hand-written card → corpus grows and the new case appears
    new_card = cd / "human-added.md"
    machine = {
        "id": "human-added-case", "schema_version": 1,
        "target": {"kind": "skill", "ref": "rust:rust-fix",
                   "plugin": {"type": "local", "path": str(RUST)}},
        "provenance": {"origin": "human_seed", "seed_id": "h",
                       "generator_model": "human", "human_verified_oracle": True},
        "trigger": {"input": "fix it", "mode": "nl_trigger"},
        "expected_regime": {"should_trigger": True},
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.2},
        "assertions": {"T1": [{"op": "result_subtype", "equals": "success"}]},
    }
    new_card.write_text("# human\n\nprose\n\n```json\n"
                        + json.dumps(machine, indent=2) + "\n```\n")
    fixtures = derive_fixtures(cd)
    assert len(fixtures) == n0  # -1 +1
    assert any(f.id == "human-added-case" for f in fixtures)


def test_jsonl_is_pure_function_of_cards(tmp_path):
    cd = _cards(tmp_path)
    a = tmp_path / "a.jsonl"
    b = tmp_path / "b.jsonl"
    derive_jsonl(cd, a)
    derive_jsonl(cd, b)
    assert a.read_bytes() == b.read_bytes()  # deterministic, no hidden state
