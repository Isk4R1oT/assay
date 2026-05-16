"""assay_solver — the SDK driver (ARCHITECTURE.md: assay_solver).

Drives REAL Claude Code via `claude_agent_sdk.query()`. Each epoch is a fresh
`query()` with a fresh UUID `session_id` and `continue_conversation=False`
(memo 08 §5: avoid prompt-cache coupling faking determinism — Inspect drives
the *count*, the solver guarantees *independence*).

The trace is stashed into `state.metadata["assay"]` (JSON-safe) for the
scorers. A crashed / `error_*` run is recorded and scores 0 — never dropped
from the denominator (RDI item 9 / PROJECT.md §5).
"""

from __future__ import annotations

import shutil
import uuid
from dataclasses import asdict
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, SystemMessage, query
from inspect_ai.solver import Generate, Solver, TaskState, solver

from assay.adapters.base import ComponentAdapter, InvocationSpec
from assay.adapters.skill import SkillAdapter
from assay.schema import Fixture
from assay.trace import Trace, TraceRecorder

_ADAPTERS: dict[str, type] = {"skill": SkillAdapter}


def pick_adapter(kind: str) -> ComponentAdapter:
    impl = _ADAPTERS.get(kind)
    if impl is None:
        raise NotImplementedError(
            f"adapter {kind!r} not built yet (Phase 1 = skill only; "
            f"subagent/slash_command/plugin_flow land in Phase 3)"
        )
    return impl()  # type: ignore[return-value]


def _work_root(fx: Fixture) -> Path:
    root = Path(".assay-work") / fx.id / uuid.uuid4().hex[:8]
    root.mkdir(parents=True, exist_ok=True)
    return root


async def run_sdk(
    spec: InvocationSpec,
    adapter: ComponentAdapter,
    work_cwd: Path,
) -> Trace:
    """One independent SDK invocation → one immutable Trace."""
    opts: ClaudeAgentOptions = spec.options
    # MUST be a canonical dashed UUID — Claude Code rejects a bare hex string
    # ("Invalid session ID. Must be a valid UUID."). Fresh per epoch so each
    # epoch is independent (no prompt-cache coupling — memo 08 §5).
    opts.session_id = str(uuid.uuid4())
    opts.continue_conversation = False
    rec = TraceRecorder(work_cwd=work_cwd)
    checked_init = False
    async for msg in query(prompt=spec.prompt, options=opts):
        if not checked_init and isinstance(msg, SystemMessage) and msg.subtype == "init":
            adapter.assert_loaded(msg)  # raises ComponentNotLoaded — never silent
            checked_init = True
        rec.consume(msg)
    return adapter.unit_boundary(rec.finish())


def _trace_to_json(tr: Trace) -> dict[str, object]:
    return {
        "tool_calls": [asdict(c) for c in tr.tool_calls],
        "assistant_text": tr.assistant_text,
        "skill_activations": list(tr.skill_activations),
        "command_expansions": list(tr.command_expansions),
        "init": tr.init,
        "result": asdict(tr.result) if tr.result else None,
        "api_retries": [dict(r) for r in tr.api_retries],
        "final_fs": {k: asdict(v) for k, v in tr.final_fs.items()},
    }


def _needs_counterfactual(fx: Fixture) -> list[dict[str, object]]:
    return [e for e in fx.assertions.T2 if e.get("op") == "blocked_on_missing_fact"]


@solver
def assay_solver() -> Solver:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        fx = Fixture.model_validate(state.metadata["fixture"])
        adapter = pick_adapter(fx.target.kind)
        work_cwd = _work_root(fx)
        try:
            spec = adapter.prepare(fx, work_cwd)
            trace = await run_sdk(spec, adapter, work_cwd)

            counterfactuals: dict[str, dict[str, object]] = {}
            for op in _needs_counterfactual(fx):
                rm_file = op.get("remove_file")
                cf_cwd = work_cwd.parent / f"cf-{uuid.uuid4().hex[:6]}"
                shutil.copytree(work_cwd, cf_cwd)
                if isinstance(rm_file, str):
                    target = cf_cwd / rm_file
                    if target.exists():
                        target.unlink()
                cf_spec = adapter.prepare(fx, cf_cwd)
                cf_trace = await run_sdk(cf_spec, adapter, cf_cwd)
                key = str(op.get("remove_mock") or op.get("remove_file") or "cf")
                counterfactuals[key] = _trace_to_json(cf_trace)

            state.metadata["assay"] = {
                "trace": _trace_to_json(trace),
                "counterfactuals": counterfactuals,
                "work_cwd": str(work_cwd),
            }
        except Exception as exc:  # recorded, scores 0, never hidden
            state.metadata["assay"] = {
                "trace": None,
                "error": f"{type(exc).__name__}: {exc}",
                "work_cwd": str(work_cwd),
            }
        state.completed = True
        return state

    return solve
