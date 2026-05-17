"""Canonical fixture schema (PROJECT.md §6 / ARCHITECTURE.md SCHEMA).

One JSONL line = one test. The user NEVER hand-writes this — `assay init`
auto-drafts it and renders prose cards. The schema is internal.

Strict pydantic models (`extra="forbid"`): an unknown field is a hard error,
never silently dropped (PROJECT.md §8 honesty; global rule: no silent
fallbacks). `pydantic.JsonValue` is used for genuinely-arbitrary JSON payloads
(mock bodies, tool args) — that is real JSON, not the banned `Any`.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, JsonValue, model_validator

ComponentKind = Literal["skill", "subagent", "slash_command", "plugin_flow"]
TriggerMode = Literal["nl_trigger", "dispatch"]
Origin = Literal["human_seed", "generator_expanded"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class PluginRef(_Strict):
    # SdkPluginConfig — only local is supported by the SDK (types.py:824).
    type: Literal["local"] = "local"
    path: str  # MUST be absolute (Phase-0 carry: absolute-path rule).


class Target(_Strict):
    kind: ComponentKind
    ref: str  # skill/cmd name | agent name | plugin id (scoped "plugin:name")
    plugin: PluginRef


class Provenance(_Strict):
    origin: Origin
    seed_id: str
    generator_model: str  # ≠ SUT, ≠ judge (ARCHITECTURE assert_cross_family)
    human_verified_oracle: bool  # false ⇒ quarantined, NOT scored (PROJECT §6)


class SeedFile(_Strict):
    path: str
    content: str | None = None
    content_ref: str | None = None  # sidecar path, resolved outside agent FS

    @model_validator(mode="after")
    def _exactly_one_source(self) -> SeedFile:
        if (self.content is None) == (self.content_ref is None):
            raise ValueError(
                f"seed file {self.path!r}: exactly one of content/content_ref required"
            )
        return self


class Trigger(_Strict):
    input: str  # NL text OR "/name args"
    mode: TriggerMode
    files: list[SeedFile] = []
    session_args: dict[str, JsonValue] = {}


class FlowStep(_Strict):
    input: str
    mode: TriggerMode


class Flow(_Strict):
    steps: list[FlowStep]


class ExpectedRegime(_Strict):
    should_trigger: bool  # false = near-miss negative (skill adapter)
    disclosure: str = ""  # component-specific behavior contract label
    must_not: list[str] = []


class Runtime(_Strict):
    model: str  # pinned full ID (hermetic — ARCHITECTURE prepare())
    max_budget_usd: float  # per-sample hard ceiling


class Mock(_Strict):
    match_id: str
    tool: str  # exact or glob, e.g. "Bash", "mcp__huggingface__*"
    match: dict[str, JsonValue] = {}
    response: dict[str, JsonValue] | None = None
    response_ref: str | None = None
    is_error: bool = False
    latency_ms: int = 0
    noop_input: dict[str, JsonValue] | None = None  # side-effect-free rewrite


class T3Spec(_Strict):
    rubric_ref: str
    reference_ref: str  # lives OUT of agent FS
    criteria: list[str]
    judge_model: str  # ≠ SUT family, ≠ generator family (enforced in code)
    pass_threshold: float = 1.0  # no partial credit by default


class Assertions(_Strict):
    # T1/T2 entries are {op, ...args}. Kept as JSON dicts because the op set is
    # an open dispatch table (ARCHITECTURE T2 DSL); each scorer validates its
    # own op args. The one hard rule: every entry MUST carry a string "op".
    T1: list[dict[str, JsonValue]] = []
    T2: list[dict[str, JsonValue]] = []
    T3: T3Spec | None = None

    @model_validator(mode="after")
    def _ops_well_formed(self) -> Assertions:
        for tier_name, tier in (("T1", self.T1), ("T2", self.T2)):
            for i, entry in enumerate(tier):
                op = entry.get("op")
                if not isinstance(op, str) or not op:
                    raise ValueError(f"{tier_name}[{i}] missing string 'op': {entry!r}")
        return self


class Validity(_Strict):
    null_component_must_fail: bool = True  # discriminative gate (PROJECT §8.3)
    tags: list[str] = []


class Metric(_Strict):
    """LAYER-2 task-specialized metric (Step D). The agent only PROPOSES it
    (`kind="judge"` ⇒ DRAFT). It becomes CREDIBLE-eligible ONLY if it is
    deterministic OR a human verified it (editing the card) — NEVER by the
    agent's say-so (the validity moat; see `metrics.metric_tier`)."""

    name: str
    essence: str
    kind: Literal["deterministic", "judge"] = "judge"
    human_verified: bool = False


class StatsExpect(_Strict):
    pass_caret_k_min: float = 0.0
    max_ci_halfwidth: float = 1.0


class StatsSpec(_Strict):
    repeats: int = 5  # floor 5 (PROJECT §4: pass^k over N≥5)
    expect: StatsExpect = StatsExpect()


class Fixture(_Strict):
    """One test. `trigger` XOR `flow` (flow only for plugin_flow)."""

    id: str
    schema_version: int = 1
    target: Target
    provenance: Provenance
    trigger: Trigger | None = None
    flow: Flow | None = None
    expected_regime: ExpectedRegime
    runtime: Runtime
    mocks: list[Mock] = []
    assertions: Assertions
    validity: Validity = Validity()
    stats: StatsSpec = StatsSpec()
    metrics: list[Metric] = []  # LAYER-2 agent-PROPOSED, tiered (Step D)

    @model_validator(mode="after")
    def _trigger_xor_flow(self) -> Fixture:
        is_flow = self.target.kind == "plugin_flow"
        if is_flow and self.flow is None:
            raise ValueError(f"{self.id}: plugin_flow requires 'flow'")
        if not is_flow and self.trigger is None:
            raise ValueError(f"{self.id}: kind {self.target.kind} requires 'trigger'")
        if self.flow is not None and self.trigger is not None:
            raise ValueError(f"{self.id}: 'trigger' and 'flow' are mutually exclusive")
        return self

    @property
    def scored(self) -> bool:
        """Counts toward a credible number iff the oracle is trustworthy:
        human-verified OR a deterministic command oracle (PROJECT §6, §8.4).
        An unverified agent-proposed oracle still RUNS but is DRAFT-only."""
        if self.provenance.human_verified_oracle:
            return True
        return any(e.get("op") == "oracle" and e.get("type") == "command"
                   for e in self.assertions.T1)
