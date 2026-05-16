"""Native TIERED independence (Step C) — generator / SUT / judge as three
SEPARATE SDK sessions with DISJOINT context.

SDK-native (SDK-MAP.md): `query()` creates a NEW session every call, so the
generator run, the SUT run and the judge run share NOTHING except the bytes
assay puts in each prompt. The strongest isolation primitive is a subagent
(`AgentDefinition`): "the only channel from parent to subagent is the Agent
tool's prompt string" — no parent history / system prompt / tool results.
The judge therefore CANNOT see the author's intent (the generator rationale)
or the proposed oracle unless assay puts it in the judge prompt — and it
provably does not (`assert_judge_context_blind`).

Per-role Claude model is allowed and HONESTLY stamped "same-family —
directional, not REFERENCE", never auto-upgraded. A genuine foreign-family
judge is OPT-IN only (the path to REFERENCE), never required.
"""

from __future__ import annotations

from dataclasses import dataclass

from assay.score.t3 import model_family


class RoleCollision(RuntimeError):
    """A role mapping that breaks independence (e.g. judge IS the generator
    session/model with no foreign opt-in claiming REFERENCE)."""


@dataclass(frozen=True)
class RoleConfig:
    generator_model: str
    sut_model: str
    judge_model: str
    judge_foreign_optin: bool = False  # user explicitly wired a foreign judge

    def families(self) -> tuple[str, str, str]:
        return (model_family(self.generator_model),
                model_family(self.sut_model),
                model_family(self.judge_model))


def assert_roles_independent(rc: RoleConfig) -> None:
    """generator / SUT / judge run as SEPARATE `query()` sessions by
    construction (SDK-MAP). This guard rejects a config that *claims*
    REFERENCE-grade independence it does not have: a same-family judge with
    `judge_foreign_optin=True` is a lie about cross-family independence."""
    g, s, j = rc.families()
    if rc.judge_foreign_optin and (j == s or j == g) and j != "unknown":
        raise RoleCollision(
            f"judge_foreign_optin=True but judge family {j!r} == "
            f"SUT/generator family — not a genuine foreign judge"
        )


def role_directionality(rc: RoleConfig) -> str:
    """Honest, never auto-upgraded. Same-family (claude-only) ⇒ DIRECTIONAL
    and explicitly NOT REFERENCE. REFERENCE-eligible requires a genuine
    foreign-family judge that the user OPTED IN to (never forced)."""
    g, s, j = rc.families()
    same = (j == s or j == g)
    if same or j == "unknown":
        return "same-family — directional, not REFERENCE"
    if rc.judge_foreign_optin:
        return "cross-family (opt-in) — REFERENCE-eligible"
    # foreign by model id but not user-opted-in → still only directional
    return "foreign judge present but not opted-in — directional, not REFERENCE"


def reference_eligible(rc: RoleConfig) -> bool:
    """REFERENCE tier is reachable ONLY with a genuine, user-opted-in
    foreign-family judge. Claude-only is forever directional (never
    auto-upgraded). The deterministic-oracle CREDIBLE path is independent of
    this and unaffected (the moat)."""
    g, s, j = rc.families()
    return rc.judge_foreign_optin and j not in (s, g) and j != "unknown"
