"""`slash_command` adapter (ARCHITECTURE.md adapter table).

Pure dispatch: `query(prompt="/plugin:name args")`. ARCHITECTURE specified a
hard gate on `name ∈ init.slash_commands` — but the live init payload carries
NO `slash_commands` array (verified 2026-05-16; keys are plugins/agents/
mcp_servers/…). Documented engineering adaptation (not a re-scope): gate on
the plugin being loaded with no `plugin_errors`; whether the command actually
expanded/ran is the scored T2 axis over the trace (the same two-stage logic
as the skill adapter — trigger-ability is itself measured, never assumed).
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


class SlashCommandAdapter:
    kind: Literal["slash_command"] = "slash_command"

    def __init__(self) -> None:
        self._plugin_root = Path()

    def prepare(self, fx: Fixture, work_cwd: Path) -> InvocationSpec:
        assert fx.trigger is not None
        self._plugin_root = Path(fx.target.plugin.path)
        work_cwd.mkdir(parents=True, exist_ok=True)
        for sf in fx.trigger.files:
            dst = work_cwd / sf.path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(sf.content if sf.content is not None
                           else (self._plugin_root / str(sf.content_ref)).read_text())
        opts = hermetic_options(fx, work_cwd, plugin_root=self._plugin_root)
        prompt = fx.trigger.input
        if not prompt.lstrip().startswith("/"):
            prompt = f"/{fx.target.ref}"
        return InvocationSpec(options=opts, prompt=prompt, entry="query")

    def assert_loaded(self, init_msg: SystemMessage) -> None:
        assert_plugin_loaded(init_data(init_msg), self._plugin_root)

    def unit_boundary(self, trace: Trace) -> Trace:
        return trace
