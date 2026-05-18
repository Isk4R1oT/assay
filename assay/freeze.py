"""Methodology + corpus FREEZE (DECISIONS §10.3 — anti-p-hacking).

The scoring protocol + corpus are hashed and versioned BEFORE any reference
number is produced. Numbers are tuned to the protocol, never the protocol to
the numbers (SWE-bench / CORE-Bench practice). `verify_freeze` re-hashes and
HALTS if the protocol or corpus drifted after the lock — that drift would
invalidate any reference number computed against it.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

# The scoring protocol = these modules. Changing any of them after the freeze
# changes what the numbers MEAN → must re-freeze + re-baseline, never silent.
_PROTOCOL_MODULES = [
    "assay/schema.py",
    "assay/score/t1.py",
    "assay/score/t2.py",
    "assay/score/t3.py",
    "assay/score/negative.py",  # scenario-gated NEGATIVE oracle (decides
    #                             pass/fail ⇒ protocol; frozen + hashed)
    "assay/isolation.py",       # answer-isolation + evaluator-stress gates
    #                             (decide admissibility/trust floor ⇒ protocol)
    "assay/stats.py",
    "assay/trust.py",
    "assay/validity.py",
    "assay/antigaming.py",
]

LOCK_PATH = Path("METHODOLOGY.lock")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass(frozen=True)
class Freeze:
    methodology_version: str
    frozen_at: str
    protocol: dict[str, str]   # module → sha256
    corpora: dict[str, str]    # corpus path → sha256

    def to_json(self) -> str:
        return json.dumps({
            "methodology_version": self.methodology_version,
            "frozen_at": self.frozen_at,
            "protocol": self.protocol,
            "corpora": self.corpora,
            "rule": "numbers are tuned to THIS protocol; the protocol is "
                    "never tuned to numbers (DECISIONS §10.3). Any drift ⇒ "
                    "re-freeze + re-baseline, never a silent reference number.",
        }, indent=2, sort_keys=True)


def compute_freeze(repo_root: Path, corpora: list[Path], version: str) -> Freeze:
    proto = {m: _sha(repo_root / m) for m in _PROTOCOL_MODULES}
    corp = {str(c.relative_to(repo_root)): _sha(c) for c in corpora if c.exists()}
    return Freeze(version, datetime.now(UTC).isoformat(), proto, corp)


def write_freeze(repo_root: Path, corpora: list[Path], version: str) -> Freeze:
    fz = compute_freeze(repo_root, corpora, version)
    (repo_root / LOCK_PATH).write_text(fz.to_json() + "\n")
    return fz


@dataclass(frozen=True)
class DriftReport:
    frozen: bool
    drifted: tuple[str, ...]
    reason: str


def verify_freeze(repo_root: Path) -> DriftReport:
    lock = repo_root / LOCK_PATH
    if not lock.exists():
        return DriftReport(False, (), "no METHODOLOGY.lock — not frozen "
                           "(no reference number may be published)")
    d = json.loads(lock.read_text())
    drifted: list[str] = []
    for m, want in d.get("protocol", {}).items():
        p = repo_root / m
        if not p.exists() or _sha(p) != want:
            drifted.append(m)
    for c, want in d.get("corpora", {}).items():
        p = repo_root / c
        if not p.exists() or _sha(p) != want:
            drifted.append(c)
    if drifted:
        return DriftReport(False, tuple(drifted),
                           "PROTOCOL/CORPUS DRIFTED after freeze — any "
                           "reference number is invalid; re-freeze + "
                           "re-baseline (DECISIONS §10.3)")
    return DriftReport(True, (), f"frozen @ {d.get('methodology_version')} "
                       f"({d.get('frozen_at')}) — protocol+corpus intact")


# --- §3.E.ii run-start protocol HASH-PIN (proactive, not post-hoc) --------

class ProtocolDrifted(RuntimeError):
    """A FROZEN protocol module changed MID-RUN (e.g. a concurrent mutmut
    mutation). The run is HALTed immediately — any number it would produce
    is computed against a drifted protocol and is therefore invalid
    (DECISIONS §10.3). Caught proactively at the pin, never by post-hoc
    SHA forensics (CORPUS-VALIDITY-FIX-BRIEF §3.E.ii)."""


def pin_protocol(repo_root: Path) -> dict[str, str]:
    """Snapshot the sha256 of every protocol module AT RUN START. The run
    is valid only if this pin still holds when the numbers are produced."""
    return {m: _sha(repo_root / m) for m in _PROTOCOL_MODULES}


def assert_protocol_intact(repo_root: Path, pin: dict[str, str]) -> None:
    """HALT (raise ProtocolDrifted) the instant any pinned protocol module
    differs from its run-start hash. Returns None iff intact."""
    drifted = [
        m for m, want in pin.items()
        if not (repo_root / m).exists() or _sha(repo_root / m) != want
    ]
    if drifted:
        raise ProtocolDrifted(
            "FROZEN protocol modules changed mid-run — HALT (numbers "
            f"invalid, DECISIONS §10.3): {', '.join(sorted(drifted))}"
        )
