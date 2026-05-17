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

import os
import re
import shutil
import uuid
from dataclasses import asdict
from pathlib import Path

import anyio
from claude_agent_sdk import (
    ClaudeAgentOptions,
    ClaudeSDKClient,
    SystemMessage,
    query,
)
from inspect_ai.solver import Generate, Solver, TaskState, solver

from assay.adapters.base import ComponentAdapter, InvocationSpec
from assay.adapters.plugin_flow import PluginFlowAdapter
from assay.adapters.skill import SkillAdapter
from assay.adapters.slash_command import SlashCommandAdapter
from assay.adapters.subagent import SubagentAdapter
from assay.mock.layer import MockLayer, apply_patch
from assay.schema import Fixture
from assay.trace import Trace, TraceRecorder

_ADAPTERS: dict[str, type] = {
    "skill": SkillAdapter,
    "subagent": SubagentAdapter,
    "slash_command": SlashCommandAdapter,
    "plugin_flow": PluginFlowAdapter,
}


def pick_adapter(kind: str) -> ComponentAdapter:
    impl = _ADAPTERS.get(kind)
    if impl is None:
        raise NotImplementedError(f"no adapter for component kind {kind!r}")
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
    try:
        async for msg in query(prompt=_query_prompt(spec.prompt, opts), options=opts):
            if not checked_init and isinstance(msg, SystemMessage) and msg.subtype == "init":
                adapter.assert_loaded(msg)  # raises ComponentNotLoaded — never silent
                checked_init = True
            rec.consume(msg)
    except Exception as exc:
        _handle_terminal_exc(exc, rec)  # re-raises unless an EXPECTED bound
    return adapter.unit_boundary(rec.finish())


def _handle_terminal_exc(exc: Exception, rec: TraceRecorder) -> None:
    """A bounded `max_budget_usd` / `max_turns` termination is an EXPECTED
    run-quality outcome (ARCHITECTURE cost-instrumentation), NOT a crash:
    record it on the partial trace and let scoring fail it honestly with a
    real transcript. ComponentNotLoaded and unknown errors stay LOUD."""
    from assay.adapters.base import ComponentNotLoaded

    if isinstance(exc, ComponentNotLoaded):
        raise exc
    m = str(exc).lower()
    if "maximum budget" in m or "max_budget" in m or "error_max_budget" in m:
        rec.force_result("error_max_budget_usd", str(exc))
    elif "max turns" in m or "maximum turns" in m or "error_max_turns" in m:
        rec.force_result("error_max_turns", str(exc))
    elif "returned an error result" in m:
        rec.force_result("error_during_execution", str(exc))
    else:
        raise exc  # unknown — never mask a genuine bug


async def run_sdk_flow(
    spec: InvocationSpec,
    adapter: ComponentAdapter,
    work_cwd: Path,
    fx: Fixture,
) -> Trace:
    """plugin_flow: a sequence of steps in ONE persistent ClaudeSDKClient
    session — real cross-step state (whole-plugin eval)."""
    assert fx.flow is not None
    opts: ClaudeAgentOptions = spec.options
    opts.session_id = str(uuid.uuid4())
    opts.continue_conversation = False
    rec = TraceRecorder(work_cwd=work_cwd)
    checked_init = False
    try:
        async with ClaudeSDKClient(options=opts) as client:
            for i, step in enumerate(fx.flow.steps):
                rec.set_step(i)
                await client.query(_query_prompt(step.input, opts))
                async for msg in client.receive_response():
                    if (not checked_init and isinstance(msg, SystemMessage)
                            and msg.subtype == "init"):
                        adapter.assert_loaded(msg)
                        checked_init = True
                    rec.consume(msg)
    except Exception as exc:
        _handle_terminal_exc(exc, rec)  # re-raises unless an EXPECTED bound
    return adapter.unit_boundary(rec.finish())


async def _drive(
    spec: InvocationSpec, adapter: ComponentAdapter, work_cwd: Path, fx: Fixture
) -> Trace:
    if spec.entry == "client":
        return await run_sdk_flow(spec, adapter, work_cwd, fx)
    return await run_sdk(spec, adapter, work_cwd)


def _watchdog_sec() -> float:
    """Per-fixture wall-clock bound (CORPUS-VALIDITY-FIX-BRIEF §3.E.i). One
    pathological fixture (the v1 `rust-*-eval` message-reader hang) must
    NEVER wedge the suite — it is bounded to an honest-incomplete record.
    Generous default; env-overridable; floored just above 0 so it can
    never be a zero/negative deadline (anyio.fail_after(0))."""
    return max(1.0, float(os.environ.get("ASSAY_FIXTURE_WATCHDOG_SEC", "900")))


async def _drive_watchdogged(
    spec: InvocationSpec, adapter: ComponentAdapter, work_cwd: Path, fx: Fixture
) -> Trace:
    """`_drive` under a hard per-fixture deadline. A hang raises
    TimeoutError (anyio) → the caller records an honest-incomplete sample;
    it is NEVER imputed and the next fixture still runs."""
    with anyio.fail_after(_watchdog_sec()):
        return await _drive(spec, adapter, work_cwd, fx)


# The Claude account/credit exhaustion banner. The SUT returns it INSTEAD
# of running — an UN-MEASURED sample, the 3rd interruption cause alongside
# watchdog/budget-skip (CORPUS-VALIDITY-FIX-BRIEF §1). It must be
# honest-incomplete, NEVER scored-0/imputed.
_EXHAUSTED_RE = re.compile(
    r"out of (?:extra )?usage"
    r"|usage limit (?:reached|exceeded)"
    r"|you (?:have )?(?:exhausted|reached) (?:your )?(?:usage|limit)"
    r"|insufficient (?:credit|quota)",
    re.IGNORECASE,
)


def _is_api_exhausted(tr: Trace) -> bool:
    """Deterministic: the SUT emitted the account/credit-exhaustion banner
    and did NO real work (no tool calls) — it never actually ran, so this
    is un-measured (NOT a component failure). Tight + work-gated so a
    transcript merely *mentioning* usage is not misclassified."""
    if tr.tool_calls:
        return False
    return _EXHAUSTED_RE.search(tr.assistant_text or "") is not None


async def _prompt_stream(text: str, session_id: str):
    """Single user message in the SDK streaming-input shape. Required
    whenever `can_use_tool` is set — the SDK rejects a bare string prompt
    in that mode ('can_use_tool callback requires streaming mode')."""
    yield {
        "type": "user",
        "message": {"role": "user", "content": text},
        "parent_tool_use_id": None,
        "session_id": session_id,
    }


def _query_prompt(spec_prompt: str, opts: ClaudeAgentOptions):
    """String prompt is fine (cheapest) UNLESS a mock layer installed a
    `can_use_tool` callback — then the SDK requires a streaming AsyncIterable."""
    if opts.can_use_tool is not None:
        return _prompt_stream(spec_prompt, opts.session_id or str(uuid.uuid4()))
    return spec_prompt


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


def _prepare(
    adapter: ComponentAdapter, fx: Fixture, cwd: Path, *, drop_mock_ids: set[str]
) -> InvocationSpec:
    """adapter.prepare → (if mocked) MockLayer.compile mutates options.
    Plugins with NO mocks (rust-cc=compiler) get the REAL toolchain — the
    mock layer is never applied, so real `cargo` Bash works (PROJECT.md §5)."""
    spec = adapter.prepare(fx, cwd)
    active = [m for m in fx.mocks if m.match_id not in drop_mock_ids]
    if active:
        masked = fx.model_copy(update={"mocks": active})
        patch = MockLayer(masked).compile(spec.options).options_patch
        apply_patch(spec.options, patch)
    return spec


@solver
def assay_solver() -> Solver:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        from assay import budget

        fx = Fixture.model_validate(state.metadata["fixture"])
        adapter = pick_adapter(fx.target.kind)
        work_cwd = _work_root(fx)

        # §2 ATOMIC RESERVE (concurrency-safe): admit only if the hard cap
        # still fits under the ceiling counting committed + ALL in-flight
        # reservations. Cannot reserve ⇒ SKIP → incomplete (never run, never
        # imputed, never faked — ARCHITECTURE BudgetExhausted).
        cap = fx.runtime.max_budget_usd
        if not await budget.try_reserve(cap):
            state.metadata["assay"] = {
                "trace": None,
                "error": (f"budget_skipped: committed ${budget.cumulative():.2f}"
                          f" + reserved ${budget.reserved_in_flight():.2f}"
                          f" + cap ${cap:.2f} would exceed"
                          f" ${budget.ceiling():.0f} ceiling — sample NOT run"),
                "budget_skipped": True,
                "work_cwd": str(work_cwd),
            }
            state.completed = True
            return state
        _released = False
        try:
            spec = _prepare(adapter, fx, work_cwd, drop_mock_ids=set())
            trace = await _drive_watchdogged(spec, adapter, work_cwd, fx)
            # record the REAL metered charge + drop the reservation, atomically
            actual = (trace.result.total_cost_usd
                      if (trace.result and trace.result.total_cost_usd) else 0.0)
            await budget.reconcile_release(f"sut[{fx.id}]", cap, actual)
            _released = True

            # §1 / E.1: the SUT returned the account/credit-exhaustion
            # banner instead of running — UN-MEASURED (3rd interruption
            # cause, same class as watchdog/budget-skip). HONEST-INCOMPLETE:
            # trace=None, never scored-0, never imputed, pass^k NOT computed.
            if _is_api_exhausted(trace):
                state.metadata["assay"] = {
                    "trace": None,
                    "error": ("api_exhausted: SUT returned the account/"
                              "credit-exhaustion banner — un-measured, "
                              "honest-incomplete (CORPUS-VALIDITY-FIX-BRIEF "
                              "§1); never scored-0 / imputed"),
                    "api_exhausted": True,
                    "work_cwd": str(work_cwd),
                }
                state.completed = True
                return state

            counterfactuals: dict[str, dict[str, object]] = {}
            for op in _needs_counterfactual(fx):
                rm_file = op.get("remove_file")
                rm_mock = op.get("remove_mock")
                # counterfactual is also a metered SDK run — same atomic
                # reserve. Cannot reserve ⇒ SKIP it: the T2
                # blocked_on_missing_fact op then honestly fails "no
                # counterfactual" (correct, never fabricated).
                if not await budget.try_reserve(cap):
                    break
                cf_timed_out = False
                try:
                    cf_cwd = work_cwd.parent / f"cf-{uuid.uuid4().hex[:6]}"
                    shutil.copytree(work_cwd, cf_cwd)
                    if isinstance(rm_file, str):
                        target = cf_cwd / rm_file
                        if target.exists():
                            target.unlink()
                    drop = {str(rm_mock)} if isinstance(rm_mock, str) else set()
                    cf_spec = _prepare(adapter, fx, cf_cwd, drop_mock_ids=drop)
                    # the counterfactual is also watchdogged — a hung cf must
                    # NOT wedge the suite either; it is just skipped (the T2
                    # op then honestly fails "no counterfactual").
                    cf_trace = await _drive_watchdogged(cf_spec, adapter,
                                                        cf_cwd, fx)
                    cf_actual = (cf_trace.result.total_cost_usd
                                 if (cf_trace.result
                                     and cf_trace.result.total_cost_usd) else 0.0)
                except TimeoutError:
                    cf_timed_out = True
                finally:
                    await budget.reconcile_release(f"cf[{fx.id}]", cap,
                                                   locals().get("cf_actual", 0.0))
                if cf_timed_out:
                    break  # bounded; honest "no counterfactual", never faked
                key = str(rm_mock or rm_file or "cf")
                counterfactuals[key] = _trace_to_json(cf_trace)

            state.metadata["assay"] = {
                "trace": _trace_to_json(trace),
                "counterfactuals": counterfactuals,
                "work_cwd": str(work_cwd),
            }
        except TimeoutError:
            # §3.E.i WATCHDOG: a hung fixture is bounded to an HONEST-
            # INCOMPLETE record (trace=None, never imputed, never faked) —
            # mirrors budget_skipped. The suite is NOT wedged; the next
            # fixture runs. The reservation is released in `finally`.
            state.metadata["assay"] = {
                "trace": None,
                "error": (f"watchdog_timeout: fixture exceeded "
                          f"{_watchdog_sec():.0f}s — bounded to honest-"
                          f"incomplete so one fixture cannot wedge the "
                          f"suite (CORPUS-VALIDITY-FIX-BRIEF §3.E.i)"),
                "watchdog_timeout": True,
                "work_cwd": str(work_cwd),
            }
        except Exception as exc:  # recorded, scores 0, never hidden
            state.metadata["assay"] = {
                "trace": None,
                "error": f"{type(exc).__name__}: {exc}",
                "work_cwd": str(work_cwd),
            }
        finally:
            if not _released:  # exception before the success reconcile
                await budget.reconcile_release(f"sut[{fx.id}]:aborted", cap, 0.0)
        state.completed = True
        return state

    return solve
