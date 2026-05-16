"""Live Phase-1 screening (user-authorized ~$15): 6 family seeds x 1 epoch.

Drives REAL Claude Code via the SDK, builds the scorecard, writes
RESULTS-rust-cc-screening.md. Prints SCREENING_DONE / SCREENING_ERROR.
"""

import sys
import traceback
from pathlib import Path

from inspect_ai import eval as inspect_eval

from assay.scorecard import build_scorecard, render, write_results_md
from assay.tasks.rust_cc import rust_cc

RUST_CC = Path("/Users/igor/Projects/rust-cc")
CORPUS = "corpus/rust-cc/rust-cc-screening.jsonl"


def main() -> int:
    try:
        logs = inspect_eval(
            rust_cc(corpus=CORPUS, epochs=1),
            model="mockllm/model",
            log_dir="logs/screening",
            fail_on_error=False,
        )
        log = logs[0] if isinstance(logs, list) else logs
        sc = build_scorecard(
            log, plugin="rust-cc", plugin_root=RUST_CC,
            evals_dir=RUST_CC / "evals", n_epochs=1,
            methodology_frozen=False, cross_family_judge=False,
        )
        print(render(sc, None))
        write_results_md(sc, Path("RESULTS-rust-cc-screening.md"))
        n_ok = sum(1 for f in sc.fixtures if f.passk.pass_caret_k >= 1.0)
        print(f"SCREENING_DONE fixtures={len(sc.fixtures)} all_green={n_ok} "
              f"cost=${sc.total_cost_usd:.4f} trust={sc.trust.tier}")
        return 0
    except Exception:
        traceback.print_exc()
        print("SCREENING_ERROR")
        return 1


if __name__ == "__main__":
    sys.exit(main())
