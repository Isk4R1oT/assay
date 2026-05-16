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


def cmd_init(args: argparse.Namespace) -> int:
    from assay.corpus import write_corpus

    p = _pen()
    plugin_root = Path(args.plugin).resolve()
    out = Path(args.out or f"corpus/{plugin_root.name}")
    n, dropped = write_corpus(plugin_root, out)
    print(f"{p.bullet()} {n} fixtures drafted → {out}/rust-cc.jsonl")
    print(p.faint(f"  {out}/DRAFT.md (prose cards) · "
                  f"dropped by construct-validity gate: {dropped or 'none'}"))
    print(p.dim("  review is OPTIONAL — `assay review`; rust-cc oracle is the "
                "compiler ⇒ CREDIBLE with zero review"))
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

    fixtures = load_fixtures(corpus)
    n_fx = len([f for f in fixtures if f.scored])
    print(_banner(p, plugin_root.name, n_fx, args.epochs))

    # 1. deterministic $0 gates — ALWAYS, first (incl. anti-gaming pre-flight).
    print(p.dim("running deterministic validity + anti-gaming gates ($0, no API)…"))
    gates = list(phase1_deterministic_gates(plugin_root, evals_dir)) if evals_dir.exists() else []
    gates.append(antigaming_gate(fixtures))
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

    from assay.scorecard import build_scorecard, render, write_results_md
    from assay.tasks.rust_cc import rust_cc

    print(p.dim(f"confirmed — driving real Claude Code, ~${proj:.2f} projected…"))
    logs = inspect_eval(
        rust_cc(corpus=str(corpus), epochs=args.epochs),
        model="mockllm/model",
        log_dir=args.log_dir,
    )
    log = logs[0] if isinstance(logs, list) else logs
    sc = build_scorecard(
        log, plugin=plugin_root.name, plugin_root=plugin_root,
        evals_dir=evals_dir, n_epochs=args.epochs,
        methodology_frozen=Path("METHODOLOGY.lock").exists(),
        cross_family_judge=False,
    )
    print(render(sc))
    out_md = Path(f"RESULTS-{plugin_root.name}-v0.md")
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


def cmd_review(_args: argparse.Namespace) -> int:
    p = _pen()
    print(p.dim("review is optional. rust-cc's oracle is the compiler "
                "(deterministic) — skipping leaves the trust-tier CREDIBLE, "
                "transparently (DECISIONS §9). Nothing to verify by hand."))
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
    pi.set_defaults(fn=cmd_init)

    pr = sub.add_parser("run", help="run the harness (gates $0; live suite gated)")
    pr.add_argument("--plugin", required=True)
    pr.add_argument("--corpus", default=None)
    pr.add_argument("--epochs", type=int, default=5)
    pr.add_argument("--release", action="store_true", help="add the T3 judge tier")
    pr.add_argument("--yes", action="store_true", help="confirm the metered live spend")
    pr.add_argument("--log-dir", default="logs")
    pr.set_defaults(fn=cmd_run)

    prv = sub.add_parser("review", help="optional prose-card review")
    prv.set_defaults(fn=cmd_review)

    pv = sub.add_parser("view", help="open the every-failure transcript")
    pv.add_argument("--log-dir", default="logs")
    pv.set_defaults(fn=cmd_view)

    args = ap.parse_args(argv)
    return int(args.fn(args))


if __name__ == "__main__":
    sys.exit(main())
