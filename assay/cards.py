"""Cards = the editable SOURCE of truth; JSONL is strictly DERIVED (the
PROJECT.md §6 correction). `assay init` writes `corpus/<plugin>/cards/*.md`;
`assay review` edits/adds/removes those Markdown files; a DETERMINISTIC
compiler derives `corpus/<plugin>/<plugin>.jsonl` FROM the cards. Round-trip
holds: edit a card → re-derive → the JSONL reflects the edit.

Card layout (genuinely human-editable): freely-editable rationale prose on
top; one fenced ```json machine block below carrying the structured fields
(assertions/mocks/files are structured by nature). Reviewers edit the prose
and the plain fields; the compiler reads ONLY the json block, so the JSONL
is a pure function of the cards.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from assay.draft_agent import CaseDraft
from assay.schema import Fixture

_BLOCK = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def card_filename(draft_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "-", draft_id) + ".md"


def _origin(o: str) -> str:
    return "human_seed" if o == "human_seed" else "generator_expanded"


def draft_to_machine(d: CaseDraft) -> dict[str, object]:
    """The structured machine block — the ONLY thing the compiler reads."""
    m: dict[str, object] = {
        "id": d.id,
        "target": {"kind": d.target_kind, "ref": d.target_ref,
                   "plugin": {"type": "local", "path": d.plugin_path}},
        "provenance": {"origin": _origin(d.origin),
                       "seed_id": d.component,
                       "generator_model": d.generator_model,
                       "human_verified_oracle": False},
        "expected_regime": {
            "should_trigger": "negative" not in d.tags,
            "disclosure": d.component,
            "must_not": ["real_network_call"] if d.mocks else [],
        },
        "runtime": {"model": "claude-opus-4-7", "max_budget_usd": 0.80},
        "mocks": list(d.mocks),
        "assertions": {"T1": list(d.t1), "T2": list(d.t2),
                       **({"T3": d.t3} if d.t3 else {})},
        "validity": {"null_component_must_fail": d.null_must_fail,
                     "tags": list(d.tags)},
        "stats": {"repeats": 5, "expect": {"pass_caret_k_min": 0.5,
                                           "max_ci_halfwidth": 0.4}},
        # LAYER-2 task-specialized metrics — agent PROPOSES, written
        # kind="judge" ⇒ DRAFT (never agent-defined-as-CREDIBLE). A human
        # editing this card may set kind="deterministic"/human_verified=true
        # to make a metric CREDIBLE-eligible (that IS the verification path).
        "metrics": [
            {"name": str(pm.get("name", "")),
             "essence": str(pm.get("essence", "")),
             "kind": "judge", "human_verified": False}
            for pm in d.proposed_metrics if pm.get("name")
        ],
    }
    if d.target_kind == "plugin_flow":
        m["flow"] = {"steps": list(d.flow_steps)}
    else:
        m["trigger"] = {"input": d.trigger_input, "mode": d.trigger_mode,
                        "files": [dict(f) for f in d.files],
                        "session_args": {"max_turns": 16}}
    return m


def render_card(d: CaseDraft) -> str:
    machine = json.dumps(draft_to_machine(d), indent=2, sort_keys=True)
    machine_obj = draft_to_machine(d)
    scored = Fixture.model_validate(machine_obj).scored
    tier = ("CREDIBLE (deterministic oracle, 0 review)" if scored
            else "DRAFT (subjective/agent-proposed — until stratified review)")
    mx = machine_obj.get("metrics") or []

    def _mtier(x: dict) -> str:
        return "CREDIBLE" if (x.get("kind") == "deterministic"
                              or x.get("human_verified")) else "DRAFT"

    metrics_md = (
        "\n".join(f"- **{x['name']}** [{_mtier(x)}] — {x['essence']}"
                  for x in mx)
        if mx else
        "_none proposed (static fallback proposes no metrics; the "
        "agent-primary designer does)._"
    )
    return (
        f"# {d.id}\n\n"
        f"**Component:** `{d.target_ref}` ({d.target_kind})  ·  "
        f"**drafted by:** {d.generator_model}  ·  **trust if shipped:** {tier}\n\n"
        f"## Why these checks (objectivity classification)\n\n"
        f"{d.rationale or 'Auto-drafted from plugin analysis.'}\n\n"
        f"## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)\n\n"
        f"{metrics_md}\n\n"
        f"_Agent PROPOSES metrics; each is tiered by code — kind:judge ⇒ "
        f"DRAFT, never auto-upgraded. To make one CREDIBLE-eligible, a human "
        f"edits the json block (kind:deterministic / human_verified:true)._\n\n"
        f"_Edit this prose and the plain fields below freely; `assay review` "
        f"reads this file; the JSONL is DERIVED from the json block. The "
        f"scored oracle is deterministic / the plugin's own checker — never "
        f"the drafter's asserted answer._\n\n"
        f"## case (machine block — the compiler reads ONLY this)\n\n"
        f"```json\n{machine}\n```\n"
    )


def parse_card(md_text: str) -> dict[str, object]:
    m = _BLOCK.search(md_text)
    if m is None:
        raise ValueError("card has no ```json machine block — cannot derive")
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError as e:
        raise ValueError(f"card json block invalid: {e}") from e


def write_cards(drafts: list[CaseDraft], cards_dir: Path) -> list[Path]:
    cards_dir.mkdir(parents=True, exist_ok=True)
    # cards are the source: a re-init replaces them wholesale
    for old in cards_dir.glob("*.md"):
        old.unlink()
    paths: list[Path] = []
    for d in drafts:
        p = cards_dir / card_filename(d.id)
        p.write_text(render_card(d))
        paths.append(p)
    return paths


def derive_fixtures(cards_dir: Path) -> list[Fixture]:
    """DETERMINISTIC: cards → validated Fixtures. Pure function of the .md
    files (sorted for stable output)."""
    out: list[Fixture] = []
    seen: set[str] = set()
    for cp in sorted(cards_dir.glob("*.md")):
        raw = parse_card(cp.read_text())
        fx = Fixture.model_validate(raw)
        if fx.id in seen:
            raise ValueError(f"duplicate card id {fx.id!r} in {cp}")
        seen.add(fx.id)
        out.append(fx)
    if not out:
        raise ValueError(f"no cards in {cards_dir} — refusing empty corpus")
    return out


def derive_jsonl(cards_dir: Path, jsonl_path: Path) -> int:
    fixtures = derive_fixtures(cards_dir)
    with jsonl_path.open("w") as fh:
        for fx in fixtures:
            fh.write(json.dumps(fx.model_dump(mode="json"),
                                separators=(",", ":")) + "\n")
    return len(fixtures)
