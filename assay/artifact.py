"""Unified portable artifact (Step F) — ONE capability-profile + trust-tier
format, identical across ALL 5 component kinds:
skill / subagent / slash_command / plugin (whole-plugin flow) / MCP.

This is the trust-layer's portable output: kind-agnostic, cross-plugin
comparable, JSON + human-readable. It carries LAYER-1 universal metrics
(when a live run exists), LAYER-2 task-specialized metrics WITH their tier,
the self-audit headline, the trust-tier and directionality — the trust-tier
is NEVER auto-upgraded (deterministic/human-verified only ⇒ CREDIBLE;
agent-proposed ⇒ DRAFT). $0 to emit (no model, no judge).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

from assay.metrics import UniversalMetrics, metric_tier
from assay.schema import Fixture

# The 5 portable kinds. The 4 schema kinds map directly; "MCP" is the
# MCP-backed capability surface of a plugin that ships an `.mcp.json`
# (detected via the fixture's mocks — never hardcoded per plugin).
PORTABLE_KINDS = ("skill", "subagent", "slash_command", "plugin", "MCP")


def portable_kind(fx: Fixture) -> str:
    """Map a fixture to one of the 5 portable kinds (plugin-agnostic)."""
    if fx.target.kind == "plugin_flow":
        return "plugin"
    if fx.mocks and any(str(m.tool).startswith("mcp__") for m in fx.mocks):
        return "MCP"
    return fx.target.kind


@dataclass(frozen=True)
class CapabilityProfile:
    schema_version: int
    plugin: str
    kind: str                       # one of PORTABLE_KINDS
    component: str
    trust_tier: str                 # CREDIBLE | DRAFT (never auto-upgraded)
    directionality: str             # same-family — directional / cross-family
    universal: dict | None          # LAYER-1 (None until a live run exists)
    task_metrics: tuple[dict, ...]  # LAYER-2 [{name, tier, essence}]
    self_audit: dict                # {resisted,total,gameable,headline}
    provenance: dict                # {origin, generator_model, scored}

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)

    def to_markdown(self) -> str:
        tm = "\n".join(
            f"- **{m['name']}** [{m['tier']}] — {m['essence']}"
            for m in self.task_metrics) or "_none_"
        u = self.universal or {}
        return (
            f"# capability-profile · {self.plugin} · {self.kind} · "
            f"{self.component}\n\n"
            f"- **trust-tier:** {self.trust_tier}  ·  directionality: "
            f"{self.directionality}\n"
            f"- **self-audit:** {self.self_audit.get('headline', 'n/a')}\n"
            f"- universal (LAYER-1): "
            + (", ".join(f"{k}={v}" for k, v in u.items()) if u
               else "_no live run ($0 / not authorized)_") + "\n\n"
            f"## task-specialized metrics (LAYER-2 — agent-proposed, tiered)\n\n"
            f"{tm}\n\n"
            f"_provenance: {self.provenance}. Trust-tier is a function of "
            f"oracle objectivity + self-audit; NEVER auto-upgraded._\n"
        )


def build_profile(
    fx: Fixture,
    *,
    plugin: str,
    self_audit_headline: str,
    self_audit_resisted: int,
    self_audit_total: int,
    self_audit_gameable: list[tuple[str, str]],
    directionality: str,
    universal: UniversalMetrics | None = None,
) -> CapabilityProfile:
    # trust-tier: deterministic/human-verified oracle ⇒ CREDIBLE; else DRAFT.
    # A fixture caught gameable by the self-audit can NEVER be CREDIBLE.
    gameable_ids = {g[0] for g in self_audit_gameable}
    credible = fx.scored and fx.id not in gameable_ids
    tier = "CREDIBLE" if credible else "DRAFT"
    task_metrics = tuple(
        {"name": m.name, "tier": metric_tier(m), "essence": m.essence}
        for m in fx.metrics
    )
    return CapabilityProfile(
        schema_version=1,
        plugin=plugin,
        kind=portable_kind(fx),
        component=fx.target.ref,
        trust_tier=tier,
        directionality=directionality,
        universal=(asdict(universal) if universal is not None else None),
        task_metrics=task_metrics,
        self_audit={
            "resisted": self_audit_resisted,
            "total": self_audit_total,
            "gameable": [list(g) for g in self_audit_gameable],
            "headline": self_audit_headline,
        },
        provenance={
            "origin": fx.provenance.origin,
            "generator_model": fx.provenance.generator_model,
            "scored": fx.scored,
        },
    )


@dataclass(frozen=True)
class PortfolioArtifact:
    """One artifact per plugin: a profile per portable kind present."""

    plugin: str
    profiles: tuple[CapabilityProfile, ...] = field(default_factory=tuple)

    def kinds(self) -> set[str]:
        return {p.kind for p in self.profiles}

    def to_json(self) -> str:
        return json.dumps(
            {"plugin": self.plugin,
             "profiles": [asdict(p) for p in self.profiles]},
            indent=2, sort_keys=True)


def build_portfolio(
    plugin: str,
    fixtures: list[Fixture],
    *,
    self_audit,
    directionality: str,
) -> PortfolioArtifact:
    """Emit ONE profile per portable kind present in the corpus — the
    unified artifact across all 5 kinds. $0: derived from the corpus +
    self-audit (no live run required)."""
    game = list(self_audit.gameable)
    by_kind: dict[str, Fixture] = {}
    for fx in fixtures:
        by_kind.setdefault(portable_kind(fx), fx)  # one representative / kind
    profiles = tuple(
        build_profile(
            fx, plugin=plugin,
            self_audit_headline=self_audit.headline,
            self_audit_resisted=self_audit.resisted,
            self_audit_total=self_audit.total,
            self_audit_gameable=game,
            directionality=directionality,
        )
        for fx in by_kind.values()
    )
    return PortfolioArtifact(plugin=plugin, profiles=profiles)
