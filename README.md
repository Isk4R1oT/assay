# assay

> The trustworthy, gaming-resistant way to measure whether a shipped Claude Code
> component (skill / subagent / slash-command / whole plugin) **actually works** —
> in real numbers, with real logic checks, with full transcripts.

Not another eval tool: a **validity-first eval harness + an emerging public
standard**. The non-absorbable value is *you can trust the numbers* — anti-gaming,
real ground truth, full transcripts, a transparent trust-tier that is never hidden
and never auto-upgraded.

It runs **inside real Claude Code**, driven via the **Claude Agent SDK**. Only
external MCP tools are mocked (for determinism); the runtime is never simulated.

See `CLAUDE.md` (orientation) → `docs/PROJECT.md` (spec) → `docs/DECISIONS.md`
(why) → `docs/ARCHITECTURE.md` (engineering) → `docs/ROADMAP.md` (build plan).

## Quick start

```bash
uv sync
uv run assay init --plugin /abs/path/to/rust-cc     # auto-drafts the corpus
uv run assay run  --plugin /abs/path/to/rust-cc --epochs 5
uv run assay view                                   # every-failure transcript
```

You never hand-write JSONL. The scorecard always shows a `trust:` line
(`DRAFT` / `PARTIAL` / `CREDIBLE` / `REFERENCE`) that is a function of
oracle-type and verify-coverage — never an opaque quality coefficient.
