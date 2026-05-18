"""`assay` CLI — house style (CLI-STYLE.md). Subcommands: init / run / review
/ view.

`run` ALWAYS runs the deterministic $0 validity gates first (construct-validity
+ null-baseline). The live SDK suite is metered, slow, and outward-facing:
ARCHITECTURE.md mandates a cost-projection + confirmation gate before any paid
suite. Without explicit confirmation (`--yes` or `ASSAY_CONFIRM_SPEND=1`) the
live suite does NOT run and the scorecard says so honestly — it never imputes
or fabricates a number (PROJECT.md §8.1, the cardinal invariant).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from assay.style import Pen, resolve_color


def _pen() -> Pen:
    return Pen(resolve_color())


def _banner(p: Pen, plugin: str, n: int, k: int) -> str:
    return p.faint(f"assay 0.1 · {plugin} · real Claude Code (sdk) · {n}×{k}")


def _resolve_max_samples() -> int:
    """PARALLEL-BRIEF §3: conservative configurable concurrency K. THROUGHPUT
    ONLY — K is an Inspect `eval()` knob; it never touches epochs, the corpus,
    or the judge (those live in the rust_cc Task, independent of K). Floored
    at 1 so a hostile/empty env can only ever SERIALIZE, never disable the
    §2 reserve guard or the run."""
    import os

    raw = os.environ.get("ASSAY_MAX_SAMPLES", "6")
    try:
        return max(1, int(raw))
    except ValueError:
        return 6


def cmd_init(args: argparse.Namespace) -> int:
    import os

    from assay.cards import derive_jsonl, write_cards
    from assay.draft_agent import (
        SdkAgentAnalyzer,
        StaticAnalyzer,
        analyze_plugin,
        drafter_directionality,
    )

    p = _pen()
    plugin_root = Path(args.plugin).resolve()
    out = Path(args.out or f"corpus/{plugin_root.name}")
    cards_dir = out / "cards"

    # PIVOT: the agent IS the primary semantic designer (the spine). The
    # StaticAnalyzer is now an EXPLICIT $0 fallback, selected only via
    # --no-llm. The agent path is METERED, so it is never spent silently —
    # without explicit confirmation we STOP (we do NOT silently fall back to
    # static, which would misrepresent what produced the corpus).
    if args.no_llm:
        print(p.dim("  --no-llm: explicit $0 StaticAnalyzer FALLBACK "
                     "(deterministic; not the primary agent designer)."))
        analyzer = StaticAnalyzer()
    else:
        if not (args.yes or os.environ.get("ASSAY_CONFIRM_SPEND") == "1"):
            print(p.warn("agent-primary designer is METERED (Claude Agent "
                         "SDK). confirm with --yes (or ASSAY_CONFIRM_SPEND=1) "
                         "to run the primary designer."))
            print(p.dim("  explicit $0 alternative: `assay init --no-llm` "
                        "(StaticAnalyzer fallback). NOT silently substituted."))
            return 0
        # Claude-only (user directive / DECISIONS §10.5): same-family is
        # HONESTLY STAMPED "directional only", never auto-upgraded. The moat
        # is the deterministic oracle (classify_checks), not the generator.
        sut = "claude-opus-4-7"
        dirn = drafter_directionality(args.generator_model, sut, sut)
        print(p.faint(f"  agent-primary designer · directionality: {dirn}"))
        analyzer = SdkAgentAnalyzer(args.generator_model, allow_spend=True,
                                    judge_model=sut, sut_model=sut)

    from assay.cards import draft_to_machine
    from assay.draft_agent import construct_validity
    from assay.schema import Fixture

    drafts = analyze_plugin(plugin_root, analyzer)
    # CORPUS-VALIDITY-FIX-BRIEF §3.C: a construct-invalid draft (no
    # provisioned input + a positive-artifact oracle) is DROPPED WITH A
    # RECORDED REASON — never written as a card / silently scored 0.
    kept: list = []
    dropped: list[tuple[str, str]] = []
    for d in drafts:
        ok, reason = construct_validity(
            Fixture.model_validate(draft_to_machine(d)))
        (kept.append(d) if ok else dropped.append((d.id, reason)))
    if dropped:
        out.mkdir(parents=True, exist_ok=True)
        (out / "DROPPED.md").write_text(
            "# Construct-invalid fixtures dropped (CORPUS-VALIDITY-FIX-BRIEF "
            "§3.C — recorded, never silently scored 0)\n\n"
            + "\n".join(f"- `{i}` — {r}" for i, r in dropped) + "\n")
        print(p.warn(f"  {len(dropped)} construct-invalid draft(s) DROPPED "
                     f"with reasons → {out / 'DROPPED.md'} (never silent-0)"))
    drafts = kept
    write_cards(drafts, cards_dir)
    jsonl = out / f"{plugin_root.name}.jsonl"
    n = derive_jsonl(cards_dir, jsonl)
    print(f"{p.bullet()} {len(drafts)} cards drafted → {cards_dir}/  "
          f"(the editable SOURCE)")
    print(p.faint(f"  {jsonl} derived FROM the cards ({n} fixtures) · "
                  f"drafter: {analyzer.generator_model}"))
    print(p.dim("  review is OPTIONAL — `assay review`; deterministic-oracle "
                "cards are CREDIBLE with zero review, subjective ⇒ DRAFT."))
    return 0


def _projected_cost(n_fixtures: int, epochs: int) -> float:
    # Calibrated from the live probe (~$0.03-0.10 for 1 trivial turn); a
    # multi-turn rust fix is materially larger. Honest upper-ish estimate.
    return round(n_fixtures * epochs * 0.90, 2)


def cmd_run(args: argparse.Namespace) -> int:
    import os

    from assay.validity import phase1_deterministic_gates

    p = _pen()
    plugin_root = Path(args.plugin).resolve()
    corpus = Path(args.corpus or f"corpus/{plugin_root.name}/rust-cc.jsonl")
    evals_dir = plugin_root / "evals"
    if not corpus.exists():
        print(p.error(f"corpus not found: {corpus} — run `assay init` first"))
        return 2

    from assay.antigaming import antigaming_gate
    from assay.dataset import load_fixtures
    from assay.isolation import answer_isolation_violations

    fixtures = load_fixtures(corpus)
    n_fx = len([f for f in fixtures if f.scored])
    print(_banner(p, plugin_root.name, n_fx, args.epochs))

    # 1. deterministic $0 gates — ALWAYS, first (incl. anti-gaming pre-flight).
    print(p.dim("running deterministic validity + anti-gaming gates ($0, no API)…"))
    gates = list(phase1_deterministic_gates(plugin_root, evals_dir)) if evals_dir.exists() else []
    gates.append(antigaming_gate(fixtures))
    # G5/R6 answer-isolation: a T3 answer-key readable by the SUT is the
    # exact RDI break — HALT, never run a leaked fixture (never fake it).
    iso = answer_isolation_violations(fixtures)
    if iso:
        for fid, why in iso[:5]:
            print(f"{p.bullet()} answer-isolation {p.error('FAIL')} "
                  f"{p.faint('· ' + fid + ': ' + why)}")
        print(p.error("HALT — answer-key leakage (RDI). Fix the corpus; "
                      "a leaked fixture's number is invalid (R6)."))
        return 3
    halted = False
    for g in gates:
        tag = p.success("pass") if g.passed else p.error("FAIL")
        print(f"{p.bullet()} {g.name} {tag} {p.faint('· ' + g.detail)}")
        if not g.passed:
            halted = True
    if halted:
        print(p.error("HALT — a deterministic validity gate failed. The corpus "
                      "is invalid; fix it, never ship (PROJECT.md §8.3)."))
        return 3

    # 2. cost-confirmation gate before the metered live suite.
    confirmed = args.yes or os.environ.get("ASSAY_CONFIRM_SPEND") == "1"
    proj = _projected_cost(n_fx, args.epochs)
    if not confirmed:
        print()
        print(p.warn(f"live suite NOT run — projected ~${proj:.2f} "
                     f"({n_fx}×{args.epochs}, metered Agent-SDK credit)."))
        print(p.dim("  confirm with `assay run … --yes` (or ASSAY_CONFIRM_SPEND=1) "
                    "to drive real Claude Code."))
        print(p.dim("  the deterministic gates above are green and $0; no live "
                    "number is imputed (honesty invariant)."))
        return 0

    # 3. confirmed → drive the real Inspect+SDK suite.
    from inspect_ai import eval as inspect_eval

    # PARALLEL-BRIEF §1/§3: Inspect's REAL concurrency primitives (verified
    # vs the official inspect.aisi.org.uk parallelism reference:
    # max_samples default = max_connections+1=11; max_subprocesses default =
    # os.cpu_count()). Conservative configurable K (default 6) — the §2
    # ATOMIC RESERVE guard bounds COST at ANY K, so concurrency is THROUGHPUT
    # ONLY: epochs, full corpus and the judge are byte-identical (NOT
    # serial-only anymore — that was the abort cause).
    from assay import budget as _b
    from assay.freeze import (
        ProtocolDrifted,
        assert_protocol_intact,
        pin_protocol,
    )
    from assay.scorecard import build_scorecard, render, write_results_md
    from assay.tasks.rust_cc import rust_cc

    # §3.E.ii: HASH-PIN the frozen protocol at run start. If any protocol
    # module drifts mid-run (e.g. a concurrent mutmut mutation) the run
    # HALTs BEFORE producing a scorecard — never a number against a
    # drifted protocol, caught proactively (not post-hoc SHA forensics).
    _repo = Path(".").resolve()
    _pin = pin_protocol(_repo)

    k = _resolve_max_samples()
    rel = bool(getattr(args, "release", False))
    print(p.dim(f"confirmed — driving real Claude Code, ~${proj:.2f} "
                f"projected, parallel K={k}, release={'on (T3 judge tier '
                'added; metered, reserve-guarded)' if rel else 'off'} "
                f"(reserve-guarded ≤ ${_b.ceiling():.0f})…"))
    logs = inspect_eval(
        # FULL corpus (scored_only=False), full epochs — fidelity unchanged.
        # release ADDS the T3 judge tier; it never reduces epochs/corpus.
        rust_cc(corpus=str(corpus), epochs=args.epochs, scored_only=False,
                release=rel),
        model="mockllm/model",
        log_dir=args.log_dir,
        max_samples=k,                     # concurrent samples (throughput)
        max_subprocesses=max(k, 4),        # sized for the SUT subprocess fan-out
        fail_on_error=False,
    )
    log = logs[0] if isinstance(logs, list) else logs
    try:
        assert_protocol_intact(_repo, _pin)
    except ProtocolDrifted as exc:
        print(p.error(f"HALT — {exc}"))
        print(p.dim("  no scorecard produced; the run is invalid against a "
                    "drifted protocol (re-freeze + re-run)."))
        return 4
    sc = build_scorecard(
        log, plugin=plugin_root.name, plugin_root=plugin_root,
        evals_dir=evals_dir, n_epochs=args.epochs,
        methodology_frozen=Path("METHODOLOGY.lock").exists(),
        cross_family_judge=False,
        corpus_fixtures=fixtures,  # Step E: headline self-audit signal
    )
    print(render(sc))
    out_md = Path(f"RESULTS-{plugin_root.name}-v1.md")
    write_results_md(sc, out_md)

    # regression gate (disjoint-CI, runtime-aware) — live.
    from assay.regression import compare, load_baseline, save_baseline

    bpath = corpus.parent / "BASELINE.json"
    flat = [x for f in sc.fixtures for x in f.epoch_pass]
    note = compare(load_baseline(bpath), flat,
                   cc_version=sc.cc_version, model=sc.model)
    print(p.dim(f"  regression: {note}"))
    if note.startswith(("no baseline", "ok")):
        save_baseline(bpath, plugin=plugin_root.name, cc_version=sc.cc_version,
                      model=sc.model, assay_version="0.1", epoch_pass=flat)
    print(p.dim(f"  written {out_md} · transcripts: `assay view`"))
    return 0


def cmd_review(args: argparse.Namespace) -> int:
    """Cards ARE the source. Review = open/edit/add/remove the Markdown files,
    then re-derive. This command lists them and re-derives the JSONL so an
    edit is reflected (round-trip)."""
    from assay.cards import derive_jsonl

    p = _pen()
    plugin_root = Path(args.plugin).resolve()
    out = Path(args.out or f"corpus/{plugin_root.name}")
    cards_dir = out / "cards"
    if not cards_dir.is_dir():
        print(p.error(f"no cards at {cards_dir} — run `assay init` first"))
        return 2
    cards = sorted(cards_dir.glob("*.md"))
    for c in cards:
        print(f"{p.bullet()} {c.name}")
    print(p.dim(f"  {len(cards)} editable card(s). Edit any .md (prose + the "
                f"json block), add/remove files, then re-derive:"))
    jsonl = out / f"{plugin_root.name}.jsonl"
    n = derive_jsonl(cards_dir, jsonl)
    print(p.faint(f"  re-derived {jsonl} ({n} fixtures) FROM the cards"))
    return 0


def cmd_profile(args: argparse.Namespace) -> int:
    """Emit the unified portable artifact (Step F): one capability-profile +
    trust-tier per portable kind. $0 — corpus + self-audit, no live run."""
    from pathlib import Path as _P

    from assay.antigaming import self_audit
    from assay.artifact import build_portfolio
    from assay.dataset import load_fixtures

    p = _pen()
    plugin_root = _P(args.plugin).resolve()
    corpus = _P(args.corpus or f"corpus/{plugin_root.name}/{plugin_root.name}.jsonl")
    if not corpus.exists():
        print(p.error(f"corpus not found: {corpus} — run `assay init` first"))
        return 2
    fixtures = load_fixtures(corpus)
    sa = self_audit(fixtures)
    port = build_portfolio(plugin_root.name, fixtures, self_audit=sa,
                           directionality="same-family — directional, not REFERENCE")
    out = _P(args.out or f"corpus/{plugin_root.name}/CAPABILITY-PROFILE.json")
    out.write_text(port.to_json() + "\n")
    print(f"{p.bullet()} portable artifact → {out} "
          f"({len(port.profiles)} profiles · kinds: "
          f"{', '.join(sorted(port.kinds()))})")
    print(p.faint(f"  {sa.headline}"))
    print(p.dim("  trust-tier per profile is honest & never auto-upgraded "
                "(deterministic/human-verified ⇒ CREDIBLE; else DRAFT)."))
    return 0


def cmd_view(args: argparse.Namespace) -> int:
    p = _pen()
    log_dir = args.log_dir or "logs"
    print(p.dim(f"open the Inspect transcript viewer:  uv run inspect view "
                f"--log-dir {log_dir}"))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="assay", description="validity-first "
                                 "eval harness for shipped Claude Code components")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("init", help="auto-draft the corpus (you never write JSONL)")
    pi.add_argument("--plugin", required=True)
    pi.add_argument("--out", default=None)
    pi.add_argument("--no-llm", action="store_true",
                    help="explicit $0 StaticAnalyzer FALLBACK (default is the "
                         "agent-primary semantic designer, which is metered)")
    pi.add_argument("--draft-live", action="store_true",
                    help="deprecated alias (agent is now the default primary "
                         "designer; this flag is a no-op)")
    pi.add_argument("--generator-model", default="claude-haiku-4-5",
                    help="claude-only generator (same-family ⇒ honestly "
                         "stamped 'directional only', never auto-upgraded)")
    pi.add_argument("--yes", action="store_true",
                    help="confirm the metered agent-primary designer spend")
    pi.set_defaults(fn=cmd_init)

    pr = sub.add_parser("run", help="run the harness (gates $0; live suite gated)")
    pr.add_argument("--plugin", required=True)
    pr.add_argument("--corpus", default=None)
    pr.add_argument("--epochs", type=int, default=5)
    pr.add_argument("--release", action="store_true", help="add the T3 judge tier")
    pr.add_argument("--yes", action="store_true", help="confirm the metered live spend")
    pr.add_argument("--log-dir", default="logs")
    pr.set_defaults(fn=cmd_run)

    prv = sub.add_parser("review", help="list/re-derive the editable cards")
    prv.add_argument("--plugin", required=True)
    prv.add_argument("--out", default=None)
    prv.set_defaults(fn=cmd_review)

    pv = sub.add_parser("view", help="open the every-failure transcript")
    pv.add_argument("--log-dir", default="logs")
    pv.set_defaults(fn=cmd_view)

    pp = sub.add_parser("profile", help="emit the unified portable "
                        "capability-profile + trust-tier artifact ($0)")
    pp.add_argument("--plugin", required=True)
    pp.add_argument("--corpus", default=None)
    pp.add_argument("--out", default=None)
    pp.set_defaults(fn=cmd_profile)

    args = ap.parse_args(argv)
    return int(args.fn(args))


if __name__ == "__main__":
    sys.exit(main())
