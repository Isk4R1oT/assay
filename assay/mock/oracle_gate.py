"""The "no mock contains the oracle" static gate (PROJECT.md §8.4).

Mocks supply *inputs the world would give*, NEVER *the answer the component
must compute*. Enforcement is mechanical and a pre-flight: if any
`mocks[].response` body, after canonicalization, contains a fixture's
`assertions.T1[].expected`/`.equals` literal or its `T3.reference` text
(substring + normalized-numeric match), the fixture is QUARANTINED, never
scored. Also covered downstream by the null-component gate (a do-nothing
component that passes by echoing a mock means the mock leaked the oracle).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from assay.schema import Fixture

_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def _nums(s: str) -> set[str]:
    return {f"{float(m):g}" for m in _NUM.findall(s)}


def _blob(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, default=str) if not isinstance(obj, str) else obj


@dataclass(frozen=True)
class OracleLeak:
    fixture_id: str
    match_id: str
    leaked: str


def scan_fixture(fx: Fixture) -> list[OracleLeak]:
    secrets: list[str] = []
    for e in fx.assertions.T1:
        for key in ("expected", "equals"):
            if key in e and e[key] is not None:
                secrets.append(str(e[key]))
    if fx.assertions.T3 is not None:
        secrets.append(fx.assertions.T3.reference_ref)  # ref path is benign; text loaded out-of-FS

    leaks: list[OracleLeak] = []
    for m in fx.mocks:
        body = _norm(_blob(m.response) + " " + _blob(m.response_ref))
        body_nums = _nums(body)
        for sec in secrets:
            s = _norm(sec)
            if not s:
                continue
            substr = len(s) >= 3 and s in body
            numeric = bool(_nums(sec) & body_nums) and bool(_nums(sec))
            if substr or numeric:
                leaks.append(OracleLeak(fx.id, m.match_id,
                                        f"mock {m.match_id} contains oracle {sec!r}"))
    return leaks


def assert_no_oracle_in_mocks(fixtures: list[Fixture]) -> list[OracleLeak]:
    """Returns the list of leaking (fixture, mock) pairs. The caller MUST
    quarantine these (never score them) — PROJECT.md §8.4."""
    out: list[OracleLeak] = []
    for fx in fixtures:
        out.extend(scan_fixture(fx))
    return out
