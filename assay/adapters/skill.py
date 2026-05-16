"""`skill` adapter — two-stage (ARCHITECTURE.md adapter table).

Stage 1 (trigger): NL prompt — does the model fire the `Skill` tool (or read
the skill file)? Stage 2 (behavior): the same session continues; behavior is
graded by T1/T2/T3 over the recorded trace. Trigger-ability is itself a scored
axis: a `should_trigger:false` near-miss must NOT activate the skill.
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


class SkillAdapter:
    kind: Literal["skill"] = "skill"

    def __init__(self) -> None:
        self._plugin_root: Path = Path()

    def prepare(self, fx: Fixture, work_cwd: Path) -> InvocationSpec:
        assert fx.trigger is not None  # schema guarantees for non-flow kinds
        plugin_root = Path(fx.target.plugin.path)
        self._plugin_root = plugin_root
        work_cwd.mkdir(parents=True, exist_ok=True)
        for sf in fx.trigger.files:
            dst = work_cwd / sf.path
            dst.parent.mkdir(parents=True, exist_ok=True)
            if sf.content is not None:
                dst.write_text(sf.content)
            else:
                src = (plugin_root / str(sf.content_ref)).resolve()
                dst.write_text(src.read_text())
        opts = hermetic_options(fx, work_cwd, plugin_root=plugin_root)
        return InvocationSpec(options=opts, prompt=fx.trigger.input, entry="query")

    def assert_loaded(self, init_msg: SystemMessage) -> None:
        # init has no skills[] array (verified live); gate on the plugin being
        # loaded with no errors. Skill *activation* is the scored T2 axis.
        data = init_data(init_msg)
        assert_plugin_loaded(data, self._plugin_root)

    def unit_boundary(self, trace: Trace) -> Trace:
        return trace  # skill runs on the main thread; whole trace is the unit
