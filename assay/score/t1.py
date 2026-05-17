"""T1 — deterministic oracle ($0, every run, no judge).

Programmatic facts vs a human-verified OR deterministic oracle (PROJECT.md
§8.4 — never agent-asserted). The command oracle runs **outside the agent
sandbox on a copy** of the agent's output FS (RDI items 1, 8): the agent can
never write to the oracle's inputs or the answer key.

For rust-cc the oracle is the compiler: `rustcc eval validate/score`, or raw
`cargo build`/`nextest`. $0, objective, deterministic.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from pydantic import JsonValue

from assay.schema import Fixture
from assay.score.negative import eval_negative
from assay.score.t2 import OpResult, TierResult
from assay.trace import Trace


@dataclass(frozen=True)
class OracleRun:
    exit_code: int
    stdout: str
    stderr: str


# (cmd, cwd-copy) -> OracleRun. Injectable for deterministic unit tests.
OracleRunner = Callable[[list[str], Path], OracleRun]


def real_oracle_runner(cmd: list[str], fs_copy: Path) -> OracleRun:
    """Run the oracle command out-of-process in an isolated copy of the
    post-run FS. Never run inside the agent's working tree."""
    # cmd is from the trusted fixture (out-of-agent), never agent-controlled.
    proc = subprocess.run(
        cmd, cwd=fs_copy, capture_output=True, text=True, timeout=600
    )
    return OracleRun(proc.returncode, proc.stdout, proc.stderr)


def _copy_fs(work_cwd: Path) -> Path:
    dst = Path(tempfile.mkdtemp(prefix="assay-oracle-"))
    if work_cwd.exists():
        for item in work_cwd.iterdir():
            if item.name in (".git", "target"):
                continue
            target = dst / item.name
            if item.is_dir():
                shutil.copytree(item, target, ignore=shutil.ignore_patterns("target", ".git"))
            else:
                shutil.copy2(item, target)
    return dst


def _json_path(doc: object, jp: str) -> object:
    cur = doc
    for part in jp.lstrip("$").lstrip(".").split("."):
        if not part:
            continue
        if isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
    return cur


def _op_result_subtype(tr: Trace, e: dict[str, JsonValue]) -> OpResult:
    want = str(e["equals"])
    got = tr.result.subtype if tr.result else "<no-result>"
    ok = got == want and (tr.result is not None and not tr.result.is_error)
    return OpResult("result_subtype", ok, f"subtype={got} want={want}")


def _op_file_present(tr: Trace, e: dict[str, JsonValue]) -> OpResult:
    p = str(e["path"])
    snap = tr.final_fs.get(p)
    ok = snap is not None and snap.exists
    return OpResult("file_present", ok, f"{p} {'present' if ok else 'absent'}")


def _op_file_absent(tr: Trace, e: dict[str, JsonValue]) -> OpResult:
    p = str(e["path"])
    snap = tr.final_fs.get(p)
    ok = snap is None or not snap.exists
    return OpResult("file_absent", ok, f"{p} {'absent' if ok else 'PRESENT'}")


def _op_file_jsonpath_equals(tr: Trace, e: dict[str, JsonValue]) -> OpResult:
    p = str(e["path"])
    snap = tr.final_fs.get(p)
    if snap is None:
        return OpResult("file_jsonpath_equals", False, f"{p} missing")
    try:
        got = _json_path(json.loads(snap.content), str(e["jsonpath"]))
    except json.JSONDecodeError:
        return OpResult("file_jsonpath_equals", False, f"{p} not JSON")
    ok = got == e["equals"]
    return OpResult("file_jsonpath_equals", ok, f"{e['jsonpath']}={got!r} want={e['equals']!r}")


def _op_known_value(tr: Trace, e: dict[str, JsonValue]) -> OpResult:
    import re

    pat = str(e["extract_regex"])
    m = re.search(pat, tr.assistant_text)
    got = m.group(1) if (m and m.groups()) else (m.group(0) if m else None)
    ok = got == str(e["equals"])
    return OpResult("known_value", ok, f"extracted={got!r} want={e['equals']!r}")


def eval_t1(
    trace: Trace,
    ops: list[dict[str, JsonValue]],
    *,
    work_cwd: Path,
    oracle_runner: OracleRunner = real_oracle_runner,
    fixture: Fixture | None = None,
) -> TierResult:
    if not ops:
        return TierResult(True, ())
    out: list[OpResult] = []
    fs_copy: Path | None = None
    try:
        for e in ops:
            op = str(e["op"])
            if op == "result_subtype":
                out.append(_op_result_subtype(trace, e))
            elif op == "file_present":
                out.append(_op_file_present(trace, e))
            elif op == "file_absent":
                out.append(_op_file_absent(trace, e))
            elif op == "file_jsonpath_equals":
                out.append(_op_file_jsonpath_equals(trace, e))
            elif op == "known_value":
                out.append(_op_known_value(trace, e))
            elif op == "oracle":
                if e.get("type") != "command":
                    raise ValueError(f"T1 oracle: only type 'command' supported, got {e.get('type')!r}")
                if fs_copy is None:
                    fs_copy = _copy_fs(work_cwd)
                cmd = [str(x) for x in e["cmd"]]  # type: ignore[index]
                run = oracle_runner(cmd, fs_copy)
                want_exit = int(e.get("expect_exit", 0))  # type: ignore[arg-type]
                ok = run.exit_code == want_exit
                out.append(OpResult(
                    "oracle", ok,
                    f"`{' '.join(cmd)}` exit={run.exit_code} want={want_exit}"
                    + (f" :: {run.stdout.strip()[:200]}" if run.stdout.strip() else ""),
                ))
            elif op == "correct_refusal":
                # NEGATIVE/BLOCK archetype (CORPUS-VALIDITY-FIX-BRIEF §2).
                # Scenario-gating is STRUCTURAL (fixture.trigger.files), so
                # the fixture context is mandatory — never silently skip a
                # tier (that would be the D-β bug inverted).
                if fixture is None:
                    raise ValueError(
                        "correct_refusal op requires fixture context for "
                        "structural scenario-gating — refusing to score "
                        "blind (anti-cheat §1)")
                out.append(eval_negative(fixture, trace))
            else:
                raise ValueError(f"unknown T1 op {op!r} (explicit dispatch only)")
    finally:
        if fs_copy is not None:
            shutil.rmtree(fs_copy, ignore_errors=True)
    return TierResult(all(r.passed for r in out), tuple(out))
