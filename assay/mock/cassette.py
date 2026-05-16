"""Cassette record/replay (ARCHITECTURE.md: Mock layer).

assay OWNS a plain-JSON cassette so fixtures stay diffable text and we are not
coupled to any recorder tool's release cadence. Match strategy per
interaction: exact | method | method_and_params (default) | params_subset |
sequential. A miss is ALWAYS loud (`is_error`, "ASSAY: NO MOCK …") — never a
silent pass (memo 08 §1b / PROJECT.md §9).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from pydantic import JsonValue

_VOLATILE = {"timestamp", "request_id", "id", "_meta", "created", "trace_id"}


def _canon(obj: JsonValue) -> JsonValue:
    if isinstance(obj, dict):
        return {k: _canon(v) for k, v in sorted(obj.items()) if k not in _VOLATILE}
    if isinstance(obj, list):
        return [_canon(x) for x in obj]
    return obj


@dataclass(frozen=True)
class Interaction:
    method: str
    tool: str
    params_subset: dict[str, JsonValue]
    response: JsonValue
    is_error: bool
    latency_ms: int
    match: str  # strategy


@dataclass(frozen=True)
class Cassette:
    server: str
    schema_version: int
    interactions: tuple[Interaction, ...]
    initialize: JsonValue
    tools_list: tuple[JsonValue, ...]
    metadata: dict[str, JsonValue]

    def find(self, tool: str, params: dict[str, JsonValue], seq_idx: int) -> Interaction | None:
        cp = _canon(params)
        for i, ix in enumerate(self.interactions):
            if ix.tool != tool and ix.match != "sequential":
                continue
            if ix.match == "sequential":
                if i == seq_idx:
                    return ix
                continue
            if ix.match == "method":
                return ix
            sub = _canon(ix.params_subset)
            if ix.match == "params_subset":
                if all(cp.get(k) == v for k, v in sub.items()):  # type: ignore[union-attr]
                    return ix
            else:  # exact | method_and_params
                if cp == sub:
                    return ix
        return None


def load_cassette(path: Path) -> Cassette:
    d = json.loads(path.read_text())
    ix = tuple(
        Interaction(
            method=i["match"].get("method", "tools/call"),
            tool=i["match"].get("tool", ""),
            params_subset=i["match"].get("params_subset", {}),
            response=i["response"],
            is_error=bool(i.get("is_error", False)),
            latency_ms=int(i.get("latency_ms", 0)),
            match=i["match"].get("strategy", "method_and_params"),
        )
        for i in d.get("interactions", [])
    )
    return Cassette(
        server=d.get("metadata", {}).get("server", path.stem),
        schema_version=int(d.get("schema_version", 1)),
        interactions=ix,
        initialize=d.get("initialize"),
        tools_list=tuple(d.get("tools_list", [])),
        metadata=d.get("metadata", {}),
    )


def new_cassette_doc(server: str, sut_ref: str) -> dict[str, JsonValue]:
    return {
        "schema_version": 1,
        "metadata": {
            "recorded_at": datetime.now(UTC).isoformat(),
            "server": server,
            "sut_ref": sut_ref,
        },
        "initialize": None,
        "tools_list": [],
        "interactions": [],
    }


def cassette_age_days(cas: Cassette) -> float | None:
    ts = cas.metadata.get("recorded_at")
    if not isinstance(ts, str):
        return None
    try:
        rec = datetime.fromisoformat(ts)
    except ValueError:
        return None
    if rec.tzinfo is None:
        rec = rec.replace(tzinfo=UTC)
    return (datetime.now(UTC) - rec).total_seconds() / 86400.0
