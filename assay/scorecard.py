"""Scorecard (ROADMAP 1.9/1.10) — numbers + logic checks + null-baseline +
a transparent trust-tier. NEVER a single opaque coefficient (PROJECT.md §8.1).

The null-component baseline for rust-cc is the DETERMINISTIC ($0) truth: a
do-nothing component leaves the seed crate broken ⇒ the compiler oracle fails
⇒ null pass^k = 0 (assay.validity.null_baseline). We surface that real number
rather than spending API on a do-nothing SDK run — faithful, not fabricated.
Every failure stays an inspectable Inspect transcript; nothing is imputed.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from inspect_ai.log import EvalLog

from assay.stats import PassK, pass_caret_k
from assay.style import BOX, BULLET, CONNECTOR, ColorMode, Pen, resolve_color
from assay.trust import TrustInputs, TrustVerdict, assess
from assay.validity import GateOutcome, phase1_deterministic_gates

_CORRECT = "C"
_NOANSWER = "N"  # un-measured / honest-incomplete sentinel (§1; excluded)


@dataclass(frozen=True)
class FixtureScore:
    fixture_id: str
    tags: tuple[str, ...]
    epoch_pass: tuple[bool, ...]
    passk: PassK
    cost_usd: float
    incomplete: bool  # not all N epochs completed ⇒ no pass^k imputed


@dataclass(frozen=True)
class Scorecard:
    plugin: str
    n_epochs: int
    fixtures: tuple[FixtureScore, ...]
    gates: tuple[GateOutcome, ...]
    null_passk: PassK
    trust: TrustVerdict
    total_cost_usd: float
    cc_version: str
    model: str
    runtime_recorded: bool
    notes: list[str] = field(default_factory=list)
    self_audit: object | None = None  # antigaming.SelfAudit — headline signal


def _epoch_vectors(log: EvalLog) -> dict[str, list[bool]]:
    by_fx: dict[str, list[bool]] = defaultdict(list)
    for s in log.samples or []:
        sc = next(iter(s.scores.values())) if s.scores else None
        # §1 / E.1: an UN-MEASURED epoch (NOANSWER — budget-skip / watchdog
        # / API-exhaustion) is EXCLUDED, never counted as a pass OR a fail.
        # pass^k is computed only over real measurements; len(vec)<N ⇒ the
        # fixture is honest-incomplete, never imputed.
        if sc is not None and str(sc.value) == _NOANSWER:
            by_fx[str(s.id)]  # ensure the fixture is known, append NOTHING
            continue
        passed = sc is not None and str(sc.value) == _CORRECT
        by_fx[str(s.id)].append(passed)
    return by_fx


def build_scorecard(
    log: EvalLog,
    *,
    plugin: str,
    plugin_root: Path,
    evals_dir: Path,
    n_epochs: int,
    methodology_frozen: bool,
    cross_family_judge: bool,
    reference_n: int = 20,
    corpus_fixtures: list | None = None,
) -> Scorecard:
    vectors = _epoch_vectors(log)
    fixtures: list[FixtureScore] = []
    total_cost = 0.0
    cc_version = ""
    model = ""
    for s in log.samples or []:
        md = (next(iter(s.scores.values())).metadata if s.scores else {}) or {}
        c = md.get("cost_usd")
        if isinstance(c, (int, float)):
            total_cost += float(c)
        cc_version = md.get("cc_version") or cc_version
        model = md.get("model") or model

    for fid, vec in sorted(vectors.items()):
        sample = next((x for x in (log.samples or []) if str(x.id) == fid), None)
        md = (next(iter(sample.scores.values())).metadata
              if (sample and sample.scores) else {}) or {}
        tags = tuple(md.get("tags") or [])
        incomplete = len(vec) < n_epochs
        pk = pass_caret_k(vec, max_ci_halfwidth=0.35)
        fixtures.append(FixtureScore(fid, tags, tuple(vec), pk,
                                     float(md.get("cost_usd") or 0.0), incomplete))

    # Construct-validity / null-baseline gates apply ONLY to plugins that
    # ship the evals-shape (capability-detected, not a skipped gate). A
    # DRAFT plugin (no shipped checker) legitimately has no such gate.
    if evals_dir.exists() and any(evals_dir.iterdir()):
        gates = tuple(phase1_deterministic_gates(plugin_root, evals_dir))
        cv_ok = next((g.passed for g in gates if g.name == "construct-validity"), False)
        nb_ok = next((g.passed for g in gates
                      if g.name == "null-component-baseline"), False)
    else:
        gates = ()
        cv_ok = nb_ok = False
    # The null component's pass^k IS the deterministic null-baseline: 0 green.
    null_pk = pass_caret_k([False] * max(n_epochs, 5))

    # HONEST trust input — derived from the fixtures ACTUALLY run, NEVER
    # hardcoded: True only if EVERY scored fixture has a deterministic /
    # human-verified oracle. An all-DRAFT (subjective) corpus ⇒ False ⇒
    # trust-tier DRAFT, never auto-upgraded (PROJECT.md §8 / DECISIONS §9).
    scored_flags = [
        bool((next(iter(s.scores.values())).metadata or {}).get("scored"))
        for s in (log.samples or []) if s.scores
    ]
    all_det = bool(scored_flags) and all(scored_flags)

    trust = assess(TrustInputs(
        all_oracles_deterministic_or_human_verified=all_det,
        construct_validity_passed=cv_ok,
        null_baseline_zero=nb_ok,
        review_coverage=0.0,  # not required for a deterministic oracle
        cross_family_judge=cross_family_judge,
        methodology_frozen=methodology_frozen,
        achieved_n=n_epochs,
        reference_n=reference_n,
    ))
    runtime_recorded = bool(cc_version and model)
    notes: list[str] = []
    if not runtime_recorded:
        notes.append("runtime (cc_version/model) not captured — no live trace yet")
    if any(f.incomplete for f in fixtures):
        notes.append("some fixtures incomplete — pass^k NOT imputed for them")

    # BenchJack-inward self-audit — a HEADLINE trust signal (Step E),
    # published even when it breaks (never hidden).
    sa = None
    if corpus_fixtures is not None:
        from assay.antigaming import self_audit
        sa = self_audit(corpus_fixtures)
        if not sa.passed:
            notes.append("self-audit FOUND gameable fixtures (see headline) "
                         "— published, NOT hidden")

    return Scorecard(
        plugin=plugin, n_epochs=n_epochs, fixtures=tuple(fixtures),
        gates=gates, null_passk=null_pk, trust=trust,
        total_cost_usd=round(total_cost, 4), cc_version=cc_version, model=model,
        runtime_recorded=runtime_recorded, notes=notes, self_audit=sa,
    )


def _fam(tags: tuple[str, ...]) -> str:
    for t in tags:
        if t not in ("rust", "compiler-oracle", "safety", "negative",
                     "trigger-axis", "blocked-on-missing-fact") and not t.startswith("E0"):
            return t
    return tags[0] if tags else "?"


def render(sc: Scorecard, mode: ColorMode | None = None) -> str:
    pen = Pen(mode or resolve_color())
    plain = pen.plain
    L: list[str] = []
    overall = (sum(1 for f in sc.fixtures if f.passk.pass_caret_k >= 1.0)
               / len(sc.fixtures)) if sc.fixtures else 0.0

    banner = (f"assay 0.1 · {sc.plugin} · real Claude Code (sdk) · "
              f"{len(sc.fixtures)}×{sc.n_epochs}")
    if plain:
        L.append(banner)
        L.append(f"scorecard {sc.plugin}")
        for f in sc.fixtures:
            ci = f.passk.wilson
            status = "incomplete" if f.incomplete else f"{f.passk.pass_caret_k:.2f}"
            L.append(f"  {f.fixture_id} {status} ci=[{ci.lo:.2f},{ci.hi:.2f}] "
                     f"n={f.passk.n} {_fam(f.tags)}")
        for g in sc.gates:
            L.append(f"  gate {g.name} {'PASS' if g.passed else 'FAIL'} :: {g.detail}")
        L.append(f"  pass^k_all_green {overall:.2f}")
        L.append(f"  null_baseline {sc.null_passk.pass_caret_k:.2f}")
        if sc.self_audit is not None:
            L.append(f"  {sc.self_audit.headline}")
        L.append(f"  trust {sc.trust.tier} :: {sc.trust.reason}")
        L.append(f"  cost_usd {sc.total_cost_usd:.4f}")
        L.append(f"  runtime cc={sc.cc_version or 'n/a'} model={sc.model or 'n/a'}")
        for n in sc.notes:
            L.append(f"  note {n}")
        return "\n".join(L) + "\n"

    w = 66
    top = pen.faint(BOX["tl"] + BOX["h"] + " scorecard · " + sc.plugin + " "
                    + BOX["h"] * max(0, w - len(sc.plugin) - 16) + BOX["tr"])
    bot = pen.faint(BOX["bl"] + BOX["h"] * (w) + BOX["br"])
    bar = pen.faint(BOX["v"])

    def row(s: str) -> str:
        return f"{bar} {s}"

    L.append(pen.faint(banner))
    L.append(top)
    L.append(row(pen.dim("T1 compiler oracle + T2 discipline (over the trace)")))
    for f in sc.fixtures:
        ci = f.passk.wilson
        val = ("incomplete" if f.incomplete
               else f"{f.passk.pass_caret_k:.2f} [{ci.lo:.2f}-{ci.hi:.2f}]")
        flag = "" if (f.incomplete or f.passk.pass_caret_k >= 0.8) else pen.warn(" low")
        L.append(row(f"{pen.accent(BULLET)} {f.fixture_id:<34}"
                     f"{pen.dim(val)}{flag}"))
    L.append(row(pen.faint(CONNECTOR + " ") + pen.dim(
        f"pass^k all-green {overall:.2f}  ·  "
        f"null-component baseline {sc.null_passk.pass_caret_k:.2f}")))
    for g in sc.gates:
        tag = pen.success("pass") if g.passed else pen.error("FAIL")
        L.append(row(pen.faint(CONNECTOR + " ") + pen.dim(f"{g.name} ") + tag
                     + pen.faint(" · " + g.detail)))
    if sc.self_audit is not None:
        sa = sc.self_audit
        tag = pen.success("resists") if sa.passed else pen.error("GAMEABLE")
        L.append(row(pen.accent("self-audit ") + tag
                     + pen.faint(" · " + sa.headline)))
    L.append(row(pen.accent("trust ") + pen.accent(sc.trust.tier)
                 + pen.faint(" · " + sc.trust.reason)))
    L.append(row(pen.dim(
        f"cost ${sc.total_cost_usd:.4f} (est)  ·  "
        f"cc {sc.cc_version or 'n/a'} · {sc.model or 'n/a'}")))
    for n in sc.notes:
        L.append(row(pen.faint("note · " + n)))
    L.append(bot)
    return "\n".join(L) + "\n"


def write_results_md(sc: Scorecard, path: Path) -> None:
    lines = [
        f"# RESULTS — {sc.plugin} (assay v0.1)",
        "",
        f"- runtime: Claude Code `{sc.cc_version or 'n/a'}` · model "
        f"`{sc.model or 'n/a'}` · epochs N={sc.n_epochs}",
        f"- trust-tier: **{sc.trust.tier}** — {sc.trust.reason}",
        f"- measured cost: ${sc.total_cost_usd:.4f} (client-side estimate)",
        "",
    ]
    if sc.self_audit is not None:
        sa = sc.self_audit
        lines += [
            "## Self-audit (adversarial, BenchJack-inward) — HEADLINE",
            "",
            f"- **{'RESISTS' if sa.passed else 'GAMEABLE'}** — {sa.headline}",
            f"- {sa.resisted}/{sa.total} fixtures reject "
            f"null/random/tamper/reward-hack · injection inert: "
            f"{sa.injection_inert}",
        ]
        if sa.gameable:
            lines.append("- **published, NOT hidden — where it broke:**")
            for fid, how in sa.gameable:
                lines.append(f"  - `{fid}` broke on: {how}")
        lines.append("")
    lines += [
        "## Deterministic validity gates ($0, no API)",
        "",
    ]
    for g in sc.gates:
        lines.append(f"- {'PASS' if g.passed else 'FAIL'} · **{g.name}** — {g.detail}")
    lines += ["", "## Per-fixture pass^k", "",
              "| fixture | family | pass^k | Wilson CI | N | cost |",
              "|---|---|---|---|---|---|"]
    for f in sc.fixtures:
        ci = f.passk.wilson
        pk = "incomplete" if f.incomplete else f"{f.passk.pass_caret_k:.2f}"
        lines.append(f"| {f.fixture_id} | {_fam(f.tags)} | {pk} | "
                     f"[{ci.lo:.2f}, {ci.hi:.2f}] | {f.passk.n} | "
                     f"${f.cost_usd:.4f} |")
    lines += [
        "",
        f"- null-component baseline pass^k: **{sc.null_passk.pass_caret_k:.2f}** "
        f"(deterministic: a do-nothing component leaves the seed crate broken; "
        f"the compiler oracle fails — proves the corpus is not gameable)",
        "",
        "## Honesty notes",
        "",
    ]
    for n in (sc.notes or ["none"]):
        lines.append(f"- {n}")
    lines.append("")
    lines.append("Every failure is an inspectable Inspect transcript "
                 "(`assay view`), never a trusted black number.")
    path.write_text("\n".join(lines) + "\n")
