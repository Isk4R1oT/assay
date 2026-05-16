"""`plugin_flow` adapter (ARCHITECTURE.md adapter table) — whole-plugin eval.

A SEQUENCE of steps in ONE persistent `ClaudeSDKClient` session (real
cross-step state — the artifact skill-creator-eval / promptfoo do NOT have).
`entry="client"`; the solver's flow runner drives each step and tags every
trace event with its `step_index`. T1 oracle runs once on the final FS
(whole-plugin world-state); T2 ops may carry `step_index` to scope a check.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from claude_agent_sdk import SystemMessage

from assay.adapters.base import (
    InvocationSpec,
    assert_plugin_loaded,
    hermetic_options,
    init_data,
)
from assay.schema import Fixture
from assay.trace import Trace


class PluginFlowAdapter:
    kind: Literal["plugin_flow"] = "plugin_flow"

    def __init__(self) -> None:
        self._plugin_root = Path()

    def prepare(self, fx: Fixture, work_cwd: Path) -> InvocationSpec:
        assert fx.flow is not None and fx.flow.steps
        self._plugin_root = Path(fx.target.plugin.path)
        work_cwd.mkdir(parents=True, exist_ok=True)
        opts = hermetic_options(fx, work_cwd, plugin_root=self._plugin_root)
        # bound the whole multi-step session generously
        opts.max_turns = max(opts.max_turns or 24, 8 * len(fx.flow.steps))
        # prompt carries the first step; the solver iterates the rest in-session
        return InvocationSpec(options=opts, prompt=fx.flow.steps[0].input,
                              entry="client")

    def assert_loaded(self, init_msg: SystemMessage) -> None:
        assert_plugin_loaded(init_data(init_msg), self._plugin_root)

    def unit_boundary(self, trace: Trace) -> Trace:
        return trace  # whole-plugin: the entire multi-step trace is the unit
