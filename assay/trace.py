"""Normalized execution trace + recorder (ARCHITECTURE.md: Trace recorder).

The `Trace` dataclasses are pure stdlib so T1/T2/stats unit-test against
hand-built traces with **no SDK and no API**. `TraceRecorder` consumes the
real SDK message stream and produces one `Trace`.

Run-quality is recorded, never hidden: an `error_*` / crashed run scores 0 but
stays in the denominator (RDI item 9 / PROJECT.md §5 anti-gaming).
"""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass, field, replace
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    StreamEvent,
    SystemMessage,
    TextBlock,
    ToolResultBlock,
    ToolUseBlock,
)


@dataclass(frozen=True)
class FileSnapshot:
    path: str
    content: str
    exists: bool


@dataclass(frozen=True)
class ToolCall:
    seq: int
    step_index: int
    name: str
    input: dict[str, object]
    output: str | None
    is_error: bool
    parent_tool_use_id: str | None
    agent_id: str | None
    mocked: bool

    def name_matches(self, pattern: str) -> bool:
        return fnmatch.fnmatch(self.name, pattern)


@dataclass(frozen=True)
class ResultMeta:
    subtype: str
    is_error: bool
    num_turns: int
    total_cost_usd: float | None
    model: str
    claude_code_version: str
    errors: tuple[str, ...]
    permission_denials: int
    api_error_status: int | None
    latency_ms: int | None = None  # wall-clock of the SUT run (D.1 metric)


@dataclass(frozen=True)
class Trace:
    tool_calls: tuple[ToolCall, ...] = ()
    assistant_text: str = ""
    skill_activations: tuple[str, ...] = ()
    command_expansions: tuple[str, ...] = ()
    init: dict[str, object] = field(default_factory=dict)
    result: ResultMeta | None = None
    api_retries: tuple[dict[str, object], ...] = ()
    final_fs: dict[str, FileSnapshot] = field(default_factory=dict)

    def unit_slice(self, *, parent_only: bool | None = None) -> Trace:
        """Slice to a component boundary (adapter.unit_boundary helper)."""
        if parent_only is None:
            return self
        keep = [
            c for c in self.tool_calls
            if (c.parent_tool_use_id is not None) == parent_only
        ]
        return replace(self, tool_calls=tuple(keep))


def _block_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            b.get("text", "") if isinstance(b, dict) else str(b) for b in content
        )
    return "" if content is None else str(content)


def trace_from_json(d: dict[str, object]) -> Trace:
    """Rebuild an immutable Trace from the solver's JSON (scorer side)."""
    tc = tuple(
        ToolCall(
            seq=int(c["seq"]), step_index=int(c["step_index"]), name=str(c["name"]),
            input=dict(c["input"]), output=c["output"], is_error=bool(c["is_error"]),
            parent_tool_use_id=c["parent_tool_use_id"], agent_id=c["agent_id"],
            mocked=bool(c["mocked"]),
        )
        for c in d.get("tool_calls", [])  # type: ignore[union-attr]
    )
    r = d.get("result")
    result = (
        ResultMeta(
            subtype=str(r["subtype"]), is_error=bool(r["is_error"]),
            num_turns=int(r["num_turns"]), total_cost_usd=r["total_cost_usd"],
            model=str(r["model"]), claude_code_version=str(r["claude_code_version"]),
            errors=tuple(r["errors"]), permission_denials=int(r["permission_denials"]),
            api_error_status=r["api_error_status"],
            latency_ms=r.get("latency_ms"),
        )
        if isinstance(r, dict) else None
    )
    fs = {
        k: FileSnapshot(v["path"], v["content"], bool(v["exists"]))
        for k, v in (d.get("final_fs") or {}).items()  # type: ignore[union-attr]
    }
    return Trace(
        tool_calls=tc,
        assistant_text=str(d.get("assistant_text", "")),
        skill_activations=tuple(d.get("skill_activations", [])),  # type: ignore[arg-type]
        command_expansions=tuple(d.get("command_expansions", [])),  # type: ignore[arg-type]
        init=dict(d.get("init") or {}),
        result=result,
        api_retries=tuple(d.get("api_retries", [])),  # type: ignore[arg-type]
        final_fs=fs,
    )


class TraceRecorder:
    """Consumes the SDK stream; `finish()` returns the immutable `Trace`.

    `mocked_ids` is the set of tool_use_ids the mock layer intercepted, so the
    trace can prove which calls were canned vs real (PROJECT.md §8.5 honesty).
    """

    def __init__(self, *, work_cwd: Path) -> None:
        self._work_cwd = work_cwd
        self._seq = 0
        self._step = 0
        self._calls: list[ToolCall] = []
        self._pending: dict[str, ToolCall] = {}
        self._text: list[str] = []
        self._skills: list[str] = []
        self._commands: list[str] = []
        self._init: dict[str, object] = {}
        self._result: ResultMeta | None = None
        self._api_retries: list[dict[str, object]] = []
        self.mocked_ids: set[str] = set()

    def set_step(self, step_index: int) -> None:
        self._step = step_index

    def mark_mocked(self, tool_use_id: str) -> None:
        self.mocked_ids.add(tool_use_id)

    def consume(self, msg: object) -> None:
        if isinstance(msg, SystemMessage):
            if msg.subtype == "init":
                self._init = dict(msg.data)
            elif msg.subtype in ("api_retry", "api_error"):
                self._api_retries.append({"subtype": msg.subtype, **dict(msg.data)})
            return
        if isinstance(msg, AssistantMessage):
            self._consume_assistant(msg)
            return
        if isinstance(msg, StreamEvent):
            return  # partials are advisory; structured blocks are authoritative
        if isinstance(msg, ResultMessage):
            self._result = ResultMeta(
                subtype=msg.subtype,
                is_error=bool(msg.is_error),
                num_turns=int(msg.num_turns),
                total_cost_usd=msg.total_cost_usd,
                model=str(self._init.get("model", "")),
                claude_code_version=str(self._init.get("claude_code_version", "")),
                errors=tuple(msg.errors or ()),
                permission_denials=len(msg.permission_denials or []),
                api_error_status=msg.api_error_status,
                latency_ms=int(getattr(msg, "duration_ms", 0) or 0),
            )
            return

    def _consume_assistant(self, msg: AssistantMessage) -> None:
        for block in msg.content:
            if isinstance(block, TextBlock):
                self._text.append(block.text)
            elif isinstance(block, ToolUseBlock):
                if block.name == "Skill":
                    name = block.input.get("name") or block.input.get("command", "")
                    if name:
                        self._skills.append(str(name))
                self._seq += 1
                self._pending[block.id] = ToolCall(
                    seq=self._seq,
                    step_index=self._step,
                    name=block.name,
                    input=dict(block.input),
                    output=None,
                    is_error=False,
                    parent_tool_use_id=msg.parent_tool_use_id,
                    agent_id=None,
                    mocked=block.id in self.mocked_ids,
                )
            elif isinstance(block, ToolResultBlock):
                call = self._pending.pop(block.tool_use_id, None)
                if call is not None:
                    self._calls.append(
                        replace(
                            call,
                            output=_block_text(block.content),
                            is_error=bool(block.is_error),
                            mocked=block.tool_use_id in self.mocked_ids,
                        )
                    )

    def _snapshot_fs(self) -> dict[str, FileSnapshot]:
        snap: dict[str, FileSnapshot] = {}
        if not self._work_cwd.exists():
            return snap
        for p in sorted(self._work_cwd.rglob("*")):
            if p.is_file() and ".git" not in p.parts and "target" not in p.parts:
                rel = str(p.relative_to(self._work_cwd))
                try:
                    snap[rel] = FileSnapshot(rel, p.read_text(errors="replace"), True)
                except OSError:
                    continue
        return snap

    def force_result(self, subtype: str, message: str) -> None:
        """Synthesize a terminal result when the SDK raised before emitting a
        ResultMessage (e.g. bounded `max_budget_usd` / `max_turns` — an
        EXPECTED outcome per ARCHITECTURE cost-instrumentation, recorded as a
        run-quality signal, NOT a swallowed crash). Only set if none captured;
        the partial trace collected so far is preserved as the transcript."""
        if self._result is None:
            self._result = ResultMeta(
                subtype=subtype,
                is_error=True,
                num_turns=len(self._calls),
                total_cost_usd=None,
                model=str(self._init.get("model", "")),
                claude_code_version=str(self._init.get("claude_code_version", "")),
                errors=(message[:300],),
                permission_denials=0,
                api_error_status=None,
            )

    def finish(self) -> Trace:
        for call in self._pending.values():
            self._calls.append(call)  # tool with no result block (timed out)
        return Trace(
            tool_calls=tuple(self._calls),
            assistant_text="\n".join(self._text),
            skill_activations=tuple(self._skills),
            command_expansions=tuple(self._commands),
            init=self._init,
            result=self._result,
            api_retries=tuple(self._api_retries),
            final_fs=self._snapshot_fs(),
        )
