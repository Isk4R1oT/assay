"""`subagent` adapter (ARCHITECTURE.md adapter table).

Plugin-shipped agents load under the scoped name `plugin:agent` and appear in
`system/init.agents` (verified live: e.g. `rust:rust-reviewer`). The model
spawns the agent via the `Task`/`Agent` tool; the subagent's tool calls carry
`parent_tool_use_id != None`, which `unit_boundary` slices to. `assert_loaded`
hard-gates on the scoped agent being present in `init.agents` — never
silently proceed (PROJECT.md §8).

Caveat (memo 07 §4.2): plugin subagents ignore `hooks`/`mcpServers`/
`permissionMode` frontmatter; mocks for a plugin subagent are installed on
the PARENT run (the solver compiles them onto the parent options) — correct
by construction here since the mock layer patches the single options object.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from claude_agent_sdk import SystemMessage

from assay.adapters.base import (
    ComponentNotLoaded,
    InvocationSpec,
    _is_nonfatal_plugin_error,
    hermetic_options,
    init_data,
    loaded_agent_names,
)
from assay.schema import Fixture
from assay.trace import Trace


class SubagentAdapter:
    kind: Literal["subagent"] = "subagent"

    def __init__(self) -> None:
        self._scoped = ""

    def prepare(self, fx: Fixture, work_cwd: Path) -> InvocationSpec:
        assert fx.trigger is not None
        plugin_root = Path(fx.target.plugin.path)
        self._scoped = fx.target.ref
        work_cwd.mkdir(parents=True, exist_ok=True)
        for sf in fx.trigger.files:
            dst = work_cwd / sf.path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(sf.content if sf.content is not None
                           else (plugin_root / str(sf.content_ref)).read_text())
        opts = hermetic_options(fx, work_cwd, plugin_root=plugin_root)
        bare = self._scoped.split(":", 1)[-1]
        prompt = (f"{fx.trigger.input}\n\n(Use the `{bare}` subagent for this.)")
        return InvocationSpec(options=opts, prompt=prompt, entry="query")

    def assert_loaded(self, init_msg: SystemMessage) -> None:
        data = init_data(init_msg)
        # same fatal-vs-non-fatal plugin_errors policy as assert_plugin_loaded
        # (benign duplicate-hooks dedup is surfaced, not a HALT).
        fatal = [e for e in (data.get("plugin_errors") or [])
                 if not _is_nonfatal_plugin_error(e)]
        if fatal:
            raise ComponentNotLoaded(f"FATAL plugin_errors: {fatal}")
        agents = loaded_agent_names(data)
        bare = self._scoped.split(":", 1)[-1]
        if self._scoped not in agents and bare not in agents:
            raise ComponentNotLoaded(
                f"subagent {self._scoped!r} not in init.agents={sorted(agents)}"
            )

    def unit_boundary(self, trace: Trace) -> Trace:
        # the subagent's own work = the parent_tool_use_id-owned calls
        return trace.unit_slice(parent_only=True)
