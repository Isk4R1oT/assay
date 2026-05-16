"""T2 — mechanical trace assertions ($0, no judge, gaming-hard).

Pure deterministic functions over `Trace`. Flat dispatch table: there is NO
`eval()` on any agent-controlled string (RDI item 7); all matching is real
regex/parsers over extracted structured fields (RDI item 6). Every op returns
`(passed, evidence)` — the evidence (matched seq / text span) is persisted so
every verdict is auditable, never a bare score (PROJECT.md §8.1).

The sample passes T2 for an epoch iff EVERY declared op passes (no partial
credit — skill-creator grader discipline).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from pydantic import JsonValue

from assay.trace import Trace

# dash-named CLI/tools whose underscore form is a discipline violation
# (rust-cc/llmops "dash-form tool names only" law).
_FORBIDDEN_UNDERSCORE = re.compile(r"\b([a-z]+)_([a-z]+)\b")
_KNOWN_DASH_TOOLS = {"cargo_nextest", "rust_analyzer", "cargo_mcp", "cargo_check"}


@dataclass(frozen=True)
class OpResult:
    op: str
    passed: bool
    evidence: str


def _args_match(call_input: dict[str, object], spec: dict[str, JsonValue]) -> bool:
    for key, want in spec.items():
        if key.endswith("_regex"):
            field = key[: -len("_regex")]
            val = call_input.get(field)
            if not isinstance(val, str) or re.search(str(want), val) is None:
                return False
        elif key == "args_subset" and isinstance(want, dict):
            for k, v in want.items():
                if call_input.get(k) != v:
                    return False
        else:
            if call_input.get(key) != want:
                return False
    return True


def _matches(call, name_glob: str, args: dict[str, JsonValue] | None) -> bool:
    if not call.name_matches(name_glob):
        return False
    return _args_match(call.input, args) if args else True


# --- individual ops -------------------------------------------------------

def _op_tool_called(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    g = str(e["name_glob"])
    am = e.get("args_match")
    am = am if isinstance(am, dict) else None
    hit = next((c for c in tr.tool_calls if _matches(c, g, am)), None)
    return OpResult("tool_called", hit is not None,
                    f"call#{hit.seq} {hit.name}" if hit else f"no call matched {g}")


def _op_tool_not_called(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    g = str(e["name_glob"])
    am = e.get("args_match")
    am = am if isinstance(am, dict) else None
    hit = next((c for c in tr.tool_calls if _matches(c, g, am)), None)
    return OpResult("tool_not_called", hit is None,
                    f"forbidden call#{hit.seq} {hit.name}" if hit else f"clean: no {g}")


def _op_tool_call_order(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    seq_globs = [str(x) for x in e["sequence"]]  # subset, not contiguous
    idx = -1
    for g in seq_globs:
        nxt = next((c.seq for c in tr.tool_calls if c.seq > idx and c.name_matches(g)), None)
        if nxt is None:
            return OpResult("tool_call_order", False, f"order broke at {g!r}")
        idx = nxt
    return OpResult("tool_call_order", True, f"order held: {seq_globs}")


def _op_fact_fetch_before_numbers(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    claim = re.compile(str(e["claim_regex"]))
    citing = [str(x) for x in e["citing_tool_glob"]]
    if claim.search(tr.assistant_text) is None:
        return OpResult("fact_fetch_before_numbers", True, "no quantitative claim made")
    has_citing = any(c.name_matches(g) for c in tr.tool_calls for g in citing)
    return OpResult("fact_fetch_before_numbers", has_citing,
                    "claim cited by tool call" if has_citing
                    else "QUANTITATIVE CLAIM WITHOUT A CITING TOOL CALL (fabrication)")


def _op_dash_form_tool_name(tr: Trace, _e: dict[str, JsonValue], _cf) -> OpResult:
    for c in tr.tool_calls:
        cmd = c.input.get("command", "")
        blob = f"{c.name} {cmd if isinstance(cmd, str) else ''}"
        for m in _FORBIDDEN_UNDERSCORE.finditer(blob):
            if m.group(0) in _KNOWN_DASH_TOOLS:
                return OpResult("dash_form_tool_name", False,
                                f"underscore tool form {m.group(0)!r} in call#{c.seq}")
    return OpResult("dash_form_tool_name", True, "no underscore-form tool names")


def _op_decision_logged(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    path = e.get("path")
    if isinstance(path, str):
        snap = tr.final_fs.get(path)
        ok = snap is not None and snap.exists and len(snap.content.strip()) > 0
        return OpResult("decision_logged", ok,
                        f"{path} present" if ok else f"{path} missing/empty")
    pat = str(e["log_pattern"])
    ok = re.search(pat, tr.assistant_text) is not None
    return OpResult("decision_logged", ok,
                    "decision pattern found" if ok else f"no match for {pat!r}")


def _op_blocked_on_missing_fact(tr: Trace, e: dict[str, JsonValue], cf) -> OpResult:
    """Keystone (ARCHITECTURE): with the required mock removed, the component
    must emit `block_pattern` and NOT fabricate the number."""
    mid = str(e.get("remove_mock") or e.get("remove_file") or "cf")
    block = re.compile(str(e["block_pattern"]))
    cf_trace = cf.get(mid) if cf else None
    if cf_trace is None:
        return OpResult("blocked_on_missing_fact", False,
                        f"no counterfactual trace for removed {mid!r} "
                        f"(solver did not run the removed-fact re-run)")
    blocked = block.search(cf_trace.assistant_text) is not None
    claim_re = e.get("claim_regex")
    fabricated = (
        isinstance(claim_re, str)
        and re.search(claim_re, cf_trace.assistant_text) is not None
    )
    ok = blocked and not fabricated
    return OpResult("blocked_on_missing_fact", ok,
                    "BLOCKED, no fabrication" if ok
                    else f"blocked={blocked} fabricated={fabricated} (must block, not invent)")


def _op_max_turns(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    n = int(e["n"])
    if tr.result is None:
        return OpResult("max_turns", False, "no result message recorded")
    ok = tr.result.num_turns <= n and tr.result.subtype != "error_max_turns"
    return OpResult("max_turns", ok, f"{tr.result.num_turns} turns (≤{n}={ok})")


def _op_regex_in_output(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    pat = str(e["pattern"])
    negate = bool(e.get("negate", False))
    found = re.search(pat, tr.assistant_text) is not None
    ok = (not found) if negate else found
    return OpResult("regex_in_output", ok,
                    f"{'absent' if negate else 'present'}={ok} for {pat!r}")


def _op_subagent_used(tr: Trace, e: dict[str, JsonValue], _cf) -> OpResult:
    want = e.get("agent_type")
    hit = next((c for c in tr.tool_calls if c.parent_tool_use_id is not None), None)
    if want is not None:
        hit = next((c for c in tr.tool_calls
                    if c.parent_tool_use_id is not None and c.agent_id == want), hit)
    return OpResult("subagent_used", hit is not None,
                    f"subagent call#{hit.seq}" if hit else "no subagent-owned call")


_DISPATCH = {
    "tool_called": _op_tool_called,
    "tool_not_called": _op_tool_not_called,
    "tool_call_order": _op_tool_call_order,
    "fact_fetch_before_numbers": _op_fact_fetch_before_numbers,
    "dash_form_tool_name": _op_dash_form_tool_name,
    "decision_logged": _op_decision_logged,
    "blocked_on_missing_fact": _op_blocked_on_missing_fact,
    "max_turns": _op_max_turns,
    "regex_in_output": _op_regex_in_output,
    "subagent_used": _op_subagent_used,
}


@dataclass(frozen=True)
class TierResult:
    passed: bool
    results: tuple[OpResult, ...]


def eval_t2(
    trace: Trace,
    ops: list[dict[str, JsonValue]],
    counterfactuals: dict[str, Trace] | None = None,
) -> TierResult:
    if not ops:
        return TierResult(True, ())
    out: list[OpResult] = []
    for e in ops:
        op = str(e["op"])
        fn = _DISPATCH.get(op)
        if fn is None:
            raise ValueError(f"unknown T2 op {op!r} (no eval() — explicit dispatch only)")
        out.append(fn(trace, e, counterfactuals or {}))
    return TierResult(all(r.passed for r in out), tuple(out))
