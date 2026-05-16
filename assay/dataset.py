"""JSONL fixture corpus → Inspect `Sample` (ARCHITECTURE.md: assay.dataset).

The full validated `Fixture` is carried in `Sample.metadata["fixture"]` so the
solver and every scorer see one immutable contract. `Sample.input` is the
trigger text (or the first flow step) purely for the Inspect log; the solver
re-derives invocation from the fixture via the adapter.

`load_corpus(..., scored_only=True)` enforces PROJECT.md §6: an unverified
agent-proposed oracle is excluded from the *scored* set (it still exists for a
DRAFT run; it never silently counts toward a credible number).
"""

from __future__ import annotations

import json
from pathlib import Path

from inspect_ai.dataset import MemoryDataset, Sample
from pydantic import ValidationError

from assay.schema import Fixture


def parse_fixture(line: str, *, source: str, lineno: int) -> Fixture:
    try:
        raw = json.loads(line)
    except json.JSONDecodeError as e:
        raise ValueError(f"{source}:{lineno}: invalid JSON — {e}") from e
    try:
        return Fixture.model_validate(raw)
    except ValidationError as e:
        raise ValueError(f"{source}:{lineno}: invalid fixture — {e}") from e


def load_fixtures(path: Path) -> list[Fixture]:
    if not path.exists():
        raise FileNotFoundError(f"corpus not found: {path}")
    out: list[Fixture] = []
    seen: set[str] = set()
    for i, line in enumerate(path.read_text().splitlines(), start=1):
        if not line.strip():
            continue
        fx = parse_fixture(line, source=str(path), lineno=i)
        if fx.id in seen:
            raise ValueError(f"{path}:{i}: duplicate fixture id {fx.id!r}")
        seen.add(fx.id)
        out.append(fx)
    if not out:
        raise ValueError(f"{path}: corpus is empty — refusing to score nothing")
    return out


def fixture_to_sample(fx: Fixture) -> Sample:
    first_input = (
        fx.trigger.input if fx.trigger is not None
        else fx.flow.steps[0].input if (fx.flow and fx.flow.steps)
        else ""
    )
    return Sample(
        id=fx.id,
        input=first_input,
        target=fx.expected_regime.disclosure or "see assertions",
        metadata={"fixture": fx.model_dump(mode="json")},
    )


def load_corpus(path: Path, *, scored_only: bool) -> MemoryDataset:
    fixtures = load_fixtures(path)
    if scored_only:
        fixtures = [fx for fx in fixtures if fx.scored]
        if not fixtures:
            raise ValueError(
                f"{path}: no scored fixtures (all unverified agent-proposed "
                f"oracles) — this corpus yields only a DRAFT number, never "
                f"a credible one (PROJECT.md §6)"
            )
    return MemoryDataset(
        samples=[fixture_to_sample(fx) for fx in fixtures],
        name=path.stem,
        location=str(path),
    )
