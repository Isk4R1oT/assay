"""DEEP-EVAL-PLAN G1 — generator robust for large plugins (Bug A).

Proven by the llmops failure: 61 components in ONE call → truncated JSON →
`json.loads` raises → `run_generator` returns `{}` → EVERY rich
agent-designed scenario silently lost → corpus collapses to trivial
NEGATIVE. Fix: CHUNK generation, parse per batch, retry-on-empty,
PARTIAL-MERGE — never a silent total `{}`.

TDD ($0, SDK mocked at the `_query_text` metered seam): these FAIL on
HEAD (no `_query_text`/`_batches`/`_parse_proposals`, single-call
run_generator) and PASS post-fix.
"""

from __future__ import annotations

import re
from pathlib import Path

import anyio

from assay.plugin_introspect import Component, PluginManifest


def _manifest(n: int) -> PluginManifest:
    # llmops-shaped: every name duplicated as skill AND slash_command.
    comps = []
    for i in range(n):
        for kind in ("skill", "slash_command"):
            comps.append(Component(kind=kind, name=f"c{i}",
                                   scoped=f"p:c{i}",
                                   trigger_phrase=f"do task {i}",
                                   path=Path(f"/tmp/none/c{i}.md")))
    return PluginManifest(name="p",
                          root=Path("/tmp/assay-nonexistent-plugin"),
                          components=tuple(comps))


def test_batches_and_parse_helpers_are_pure_and_correct():
    from assay.draft_sdk import _batches, _parse_proposals

    items = list(range(25))
    bs = _batches(items, 10)
    assert [len(b) for b in bs] == [10, 10, 5]  # chunked, no item lost
    assert sum(len(b) for b in bs) == 25

    ok = _parse_proposals('noise {"a:b (skill)": {"trigger": "t"}} tail')
    assert ok == {"a:b (skill)": {"trigger": "t"}}
    # a TRUNCATED batch parses to {} locally — it must NOT nuke the whole run
    assert _parse_proposals('{"a:b (skill)": {"trigger": ') == {}
    assert _parse_proposals("no json here") == {}


def test_run_generator_chunks_and_partial_merges(monkeypatch, tmp_path):
    """A many-component plugin is generated in MULTIPLE batched calls; if
    ONE batch's output is truncated, the others STILL land (partial-merge),
    and the result is NEVER a silent total {}. (Single-call HEAD returns {}
    on truncation ⇒ this fails pre-fix.)"""
    from assay import budget
    from assay import draft_sdk as ds

    monkeypatch.setattr(budget, "LEDGER", tmp_path / "SPEND.tsv")
    monkeypatch.setenv("ASSAY_BUDGET_CEILING", "100.0")
    budget._reset_reserved_for_tests()

    calls: list[str] = []

    async def fake_query_text(prompt: str, opts) -> tuple[str, float]:
        calls.append(prompt)
        ids = sorted(set(re.findall(r"p:c\d+", prompt)),
                     key=lambda s: int(s[3:]))
        # the batch that contains the FIRST component is "truncated"
        if "p:c0" in ids:
            return ('{"p:c0 (skill)": {"trigger": "x"', 0.01)  # broken
        body = ", ".join(
            f'"{sid} (skill)": {{"trigger": "t", "essence": "e", '
            f'"rationale": "r", "should_solve": true, '
            f'"failure_probe": "", "metrics": []}}' for sid in ids
        )
        return ("{" + body + "}", 0.02)

    monkeypatch.setattr(ds, "_query_text", fake_query_text)

    n = 30  # ⇒ 60 components ⇒ must be >1 batch
    result = anyio.run(ds.run_generator, _manifest(n), "claude-sonnet-4-6")

    assert len(calls) >= 2, "must CHUNK a large plugin, not one giant call"
    assert result, "PARTIAL-MERGE: never a silent total {} when batches parsed"
    # the truncated batch's first component is missing; later ones present
    assert not any(k.startswith("p:c0 ") for k in result), \
        "truncated batch dropped (logged), not faked"
    assert any(k.startswith("p:c29 ") for k in result), \
        "non-truncated batches still land"
    # coverage: well over half the components got a proposal
    covered = {re.match(r"(p:c\d+)", k).group(1) for k in result}
    assert len(covered) >= n * 0.6, f"too few covered: {len(covered)}/{n}"
    # budget honest: reservation released, some real cost recorded
    assert budget.reserved_in_flight() == 0.0
    assert budget.cumulative() > 0.0
